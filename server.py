"""PaperTrail API + UI server (Python standard library only).

Run:   python server.py            -> http://localhost:8765   (serves ui/dist and the JSON API)
Check: python server.py --selftest
Binds to 127.0.0.1 only: the UI can spend metered PBC units and file accusations.
The API reads the files the pipeline writes (plan.csv, findings.json, review.json, runlog.jsonl, ...) and runs
pipeline steps as subprocesses whose output streams to the UI as a job log.
"""
import csv, getpass, hashlib, hmac, json, os, re, secrets, subprocess, sys, threading, time, uuid
from collections import defaultdict
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parent
DIST = (ROOT / "ui" / "dist").resolve()
sys.path.insert(0, str(ROOT / "scripts"))
DATASETS = ("practice", "final")
STEPS = {"load": ["scripts/load_clickhouse.py", "{ds}"], "screens": ["scripts/screens.py", "{ds}"], "rules": ["scripts/rules.py", "{ds}"], "ocr": ["scripts/ocr.py", "{ds}"],
         "confirm": ["scripts/ocr.py", "{ds}", "--confirm"], "review": ["scripts/review.py", "{ds}"], "standards": ["scripts/standards.py"],
         "followups": ["scripts/followups.py", "{ds}", "--fetch"]}
PATTERNS = [("payroll", "Payroll", ("S4", "S4b", "S5"), ("PAY",)), ("payees", "Payees & approvals", ("S3", "S11b"), ("WIR", "AUTH")),
            ("suppliers", "Supplier links", ("S8", "S1b"), ("SUP",)), ("duplicates", "Paid twice & splits", ("S1", "S14"), ("AP",)),
            ("expenses", "Expenses", ("S6", "S6c"), ("EXP",)), ("sales", "Sales cut-off", ("S9", "S9a"), ("SA",)),
            ("stock", "Stock & assets", ("S12", "S15"), ("K", "C"))]
ENTRY = re.compile(r"^GJ-\d{4}-\d{7}$")
DOC = re.compile(r"^doc-[0-9a-f]{20}$")
JOBS = {}
LAST = {}  # (ds, step) -> job id of the newest run, so a page reload or tab switch shows it again

# ---------- auditor login: password (scrypt) then a one-time SMS code (Vonage Verify) -> session cookie ----------
# .env: PAPERTRAIL_REVIEWERS="Name:+4915...:scrypt$<salt>$<hash>,..."   (add one: python server.py --add-reviewer "Name")
# No reviewers configured: sign-in is name + SMS code to the lead auditor's phone (VONAGE_TO), with what .env already has.
# VONAGE_ENABLED=false = password only (needs reviewers). Neither = sign-in off.
SCRYPT = {"n": 2 ** 14, "r": 8, "p": 1, "dklen": 32}
SESSION_SECONDS, COOKIE = 12 * 3600, "pt_session"
SESSIONS, PENDING, TRIES, FAILS = {}, {}, defaultdict(list), defaultdict(int)  # token / request -> (name, expiry); limits
LOCK = threading.Lock()
SECURITY = {"X-Content-Type-Options": "nosniff", "X-Frame-Options": "DENY", "Referrer-Policy": "no-referrer",
            "Permissions-Policy": "camera=(), microphone=(), geolocation=(), payment=()", "Cross-Origin-Opener-Policy": "same-origin"}
CSP_UI = ("default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
          "font-src https://fonts.gstatic.com; img-src 'self' data:; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'")


def hash_password(pw):
    salt = secrets.token_bytes(16)
    return "scrypt$" + salt.hex() + "$" + hashlib.scrypt(pw.encode(), salt=salt, **SCRYPT).hex()


def verify_password(pw, stored):
    try:
        algo, salt, digest = stored.split("$")
        return algo == "scrypt" and hmac.compare_digest(hashlib.scrypt(pw.encode(), salt=bytes.fromhex(salt), **SCRYPT).hex(), digest)
    except (ValueError, TypeError):
        return False


_DUMMY = hash_password(secrets.token_urlsafe(12))  # unknown names are hashed too: no timing hint about who exists


def reviewers():
    from llm import env
    out = {}
    for part in (env("PAPERTRAIL_REVIEWERS") or "").strip("'\"").split(","):
        bits = part.split(":")
        if len(bits) == 3:
            out[" ".join(bits[0].split()).lower()] = (" ".join(bits[0].split()), bits[1].strip(), bits[2].strip())
    return out


def sms_enabled():
    from llm import env
    return (env("VONAGE_ENABLED") or "true").lower() != "false"


def auth_on():
    import twofa
    return bool(reviewers()) or (sms_enabled() and twofa.configured())


def limited(key, n, window=600):
    """True when `key` already made n attempts in the window (password guessing, SMS cost)."""
    now = time.time()
    with LOCK:
        TRIES[key] = [t for t in TRIES[key] if now - t < window]
        if len(TRIES[key]) >= n:
            return True
        TRIES[key].append(now)
    return False


def jload(p, default):
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else default


def jlines(p):
    return [json.loads(l) for l in p.open(encoding="utf-8") if l.strip()] if p.exists() else []


def state(ds):
    D = ROOT / "data" / ds
    cache = {p.stem for p in (D / "pbc").glob("*.json")} if (D / "pbc").exists() else set()
    plan = list(csv.DictReader((D / "plan.csv").open(encoding="utf-8"))) if (D / "plan.csv").exists() else []
    for r in plan:
        r["priority"], r["cached"] = int(r["priority"]), r["entry"] in cache
    findings = jload(D / "findings.json", [])
    review = {r["person"]: r for r in jload(D / "review.json", [])}
    runlog = jlines(D / "runlog.jsonl")
    llm = defaultdict(lambda: {"calls": 0, "tokens_in": 0, "tokens_out": 0, "usd": 0.0})
    units = defaultdict(int)
    for r in runlog:
        if r["kind"] == "llm":
            a = llm[(r["purpose"], r["model"])]
            a["calls"] += 1; a["tokens_in"] += r["tokens_in"]; a["tokens_out"] += r["tokens_out"]; a["usd"] += r["usd"]
        elif r["kind"] == "pbc":
            units[r.get("purpose", "manual")] += 1
    level = lambda p: min(({"RED": 0, "AMBER": 1, "GREEN": 2}[f["level"]] for f in p["findings"]), default=2)
    ocr = [f.read_text(encoding="utf-8")[:120] for f in (D / "ocr").glob("doc-*.txt")] if (D / "ocr").exists() else []
    agree = sum("agree" in t for t in ocr)
    cleared = {p["person"] for p in findings if all(f["level"] == "GREEN" for f in p["findings"])}
    red_now = {p["person"] for p in findings if any(f["level"] == "RED" for f in p["findings"])}
    review = {k: v for k, v in review.items() if k in red_now}  # drop reviews of people the rules no longer mark RED
    fetched = {r["ref"] for r in runlog if r["kind"] == "pbc"}
    for name, row in review.items():  # what this one case cost: its own entries' units, and the model calls about this person
        calls = [r for r in runlog if r["kind"] == "llm" and r.get("ref") == name]
        row["cost"] = {"units": len(set(row.get("entries", [])) & fetched), "tokens": sum(r["tokens_in"] + r["tokens_out"] for r in calls),
                       "usd": round(sum(r["usd"] for r in calls), 4)}
    reviewed = list(review.values())
    cheap = sum(v["calls"] for (p, m), v in llm.items() if "lite" in m or "flash" in m)
    log = jlines(D / "accusations.jsonl")
    withdrawn = {x["withdrawn"] for x in log if "withdrawn" in x}
    filed = [{"name": x["request"]["name"], "correct": x["response"].get("correct"), "id": x["response"].get("accusation_id"),
              "entries": len(x["request"]["transaction_ids"])} for x in log
             if "request" in x and x["response"].get("accusation_id") and x["response"]["accusation_id"] not in withdrawn]
    drafts = {}  # newest draft per person (older hand-written files may name the same person)
    for f in sorted((D / "accusations").glob("*.json"), key=lambda f: f.stat().st_mtime) if (D / "accusations").exists() else []:
        a = jload(f, {})
        if a.get("name"):
            drafts[a["name"]] = {"file": f.name, "accusation": a}
    drafts = list(drafts.values())
    plan_entries = {r["entry"] for r in plan}
    recall = [{"name": x["request"]["name"], "hit": any(e in plan_entries for e in x["request"]["transaction_ids"])}
              for x in log if "request" in x and x["response"].get("correct") is True]
    import twofa
    return {
        "ds": ds,
        "loaded": jload(D / "loaded.json", None),
        "plan": plan,
        "findings": sorted(findings, key=level),
        "review": review,
        "drafts": drafts,
        "filed": filed,
        "recall": recall,
        "standards": jload(ROOT / "data" / "standards.json", {}),
        "twofa": twofa.configured(),
        "patterns": [{"key": k, "label": lab, "plan": sum(r["screen"] in scr for r in plan),
                      "findings": sum(1 for p in findings for f in p["findings"] if f["rule"].startswith(pre))} for k, lab, scr, pre in PATTERNS],
        "counts": {"plan": len(plan), "plan_cached": sum(r["cached"] for r in plan), "cache": len(cache),
                   "units_logged": sum(units.values()), "people": len(findings),
                   "red": sum(level(p) == 0 for p in findings), "ready": sum(1 for r in reviewed if r.get("ready")),
                   "hold": sum(1 for r in reviewed if not r.get("ready") and r["person"] not in cleared), "cleared": len(cleared),
                   "filed": len(filed)},
        "gemini": {"scans_confirmed": agree, "scans_total": len(ocr), "reviews_agree": sum(1 for r in reviewed if (r["red"] > 0) == (r["verdict"] == "accuse")),
                   "reviews_total": len(reviewed), "cheap_calls": cheap, "calls": sum(v["calls"] for v in llm.values())},
        "economics": {"llm": [{"purpose": p, "model": m, **v} for (p, m), v in sorted(llm.items())],
                      "usd": round(sum(v["usd"] for v in llm.values()), 4), "tokens": sum(v["tokens_in"] + v["tokens_out"] for v in llm.values()),
                      "units_by_purpose": [{"purpose": k, "units": v} for k, v in sorted(units.items(), key=lambda x: -x[1])]},
    }


def doc(ds, did):
    D = ROOT / "data" / ds
    name = next((d["filename"] for p in (D / "pbc").glob("*.json") for d in json.loads(p.read_text())["documents"] if d["document_id"] == did), "")
    for f in (D / "ocr" / f"{did}.txt", D / "docs_text" / f"{did}.txt"):
        if f.exists():
            return {"id": did, "filename": name, "text": f.read_text(encoding="utf-8"), "ocr": f.parent.name == "ocr"}
    return {"id": did, "filename": name, "text": "", "ocr": False}


def start_job(cmd, label, ds="", step=""):
    jid = uuid.uuid4().hex[:12]
    job = JOBS[jid] = {"id": jid, "label": label, "status": "running", "lines": [], "code": None, "ds": ds, "step": step, "started": time.time()}
    if step:
        LAST[(ds, step)] = jid

    def run():
        p = subprocess.Popen([sys.executable, *cmd], cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                             encoding="utf-8", errors="replace", env={**os.environ, "PYTHONUNBUFFERED": "1"})
        for line in p.stdout:
            job["lines"].append(line.rstrip())
        job["code"] = p.wait()
        job["status"] = "done" if job["code"] == 0 else "failed"
    threading.Thread(target=run, daemon=True).start()
    return job


def static_file(path):
    """Built UI file for a URL path; anything unknown (or outside ui/dist) gets index.html (single-page app)."""
    f = (DIST / path.lstrip("/")).resolve()
    if not f.is_relative_to(DIST) or not f.is_file():
        f = DIST / "index.html"
    return f


class Handler(BaseHTTPRequestHandler):
    def send(self, code, body, ctype="application/json", cookie=None):
        data = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        for k, v in SECURITY.items():
            self.send_header(k, v)
        self.send_header("Content-Security-Policy", CSP_UI if ctype == "text/html" else "default-src 'none'; frame-ancestors 'none'")
        if cookie is not None:
            self.send_header("Set-Cookie", f"{COOKIE}={cookie}; HttpOnly; SameSite=Strict; Path=/; Max-Age={SESSION_SECONDS if cookie else 0}")
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *a):
        pass

    def user(self):
        tok = next((c.split("=", 1)[1] for c in (self.headers.get("Cookie") or "").split("; ") if c.startswith(COOKIE + "=")), "")
        with LOCK:
            s = SESSIONS.get(tok)
            if s and s[1] > time.time():
                return s[0]
            SESSIONS.pop(tok, None)
        return None

    def locked_out(self, path):
        """Every API route except the login ones needs a verified session once reviewers are configured."""
        return path.startswith("/api/") and not path.startswith("/api/auth/") and auth_on() and not self.user()

    def auth(self, path, body):
        ip = self.client_address[0]
        if path == "/api/auth/logout":
            tok = next((c.split("=", 1)[1] for c in (self.headers.get("Cookie") or "").split("; ") if c.startswith(COOKIE + "=")), "")
            with LOCK:
                SESSIONS.pop(tok, None)
            return self.send(200, {"ok": True}, cookie="")
        if limited(f"ip:{ip}", 10):
            return self.send(429, {"error": "too many attempts from this address; wait 10 minutes"})
        if path == "/api/auth/start":
            name = " ".join(str(body.get("name", "")).split()).lower()[:80]
            if reviewers():
                display, phone, stored = reviewers().get(name, ("", "", ""))
                ok = verify_password(str(body.get("password", ""))[:200], stored or _DUMMY)
                if not (stored and phone and ok):  # one answer for an unknown name and a wrong password
                    return self.send(403, {"error": "wrong name or password"})
            else:  # no reviewer list: the code goes to the lead auditor's phone, so only its holder can sign in
                from llm import env
                if not auth_on() or len(name) < 2:
                    return self.send(400, {"error": "enter your name"})
                display, phone = " ".join(str(body.get("name", "")).split())[:80], env("VONAGE_TO")
            if not sms_enabled():
                return self.new_session(display, {"user": display, "sms": "skipped (VONAGE_ENABLED=false)"})
            if limited(f"sms:{name}", 3):
                return self.send(429, {"error": "too many codes requested; wait 10 minutes"})
            import twofa
            rid = twofa.start("PaperTrail sign-in", to=phone)
            with LOCK:
                PENDING[rid] = (display, time.time() + 600)
            return self.send(200, {"request_id": rid, "sent_to": f"SMS to the phone ending {phone[-3:]}"})
        if path == "/api/auth/check":
            rid, code = str(body.get("request_id", ""))[:64], str(body.get("code", ""))
            with LOCK:
                p = PENDING.get(rid)
            if not p or p[1] < time.time():
                return self.send(400, {"error": "the code expired: start again"})
            import twofa
            if not re.fullmatch(r"\d{4,10}", code) or not twofa.check(rid, code):
                with LOCK:
                    FAILS[rid] += 1
                    if FAILS[rid] >= 3:
                        PENDING.pop(rid, None)
                return self.send(401, {"error": "wrong code"})
            with LOCK:
                PENDING.pop(rid, None)
            return self.new_session(p[0], {"user": p[0]})
        return self.send(404, {"error": "unknown endpoint"})

    def new_session(self, name, body):
        tok = secrets.token_urlsafe(32)
        with LOCK:
            SESSIONS[tok] = (name, time.time() + SESSION_SECONDS)
        return self.send(200, body, cookie=tok)

    def do_GET(self):
        u = urlparse(self.path)
        q = {k: v[0] for k, v in parse_qs(u.query).items()}
        ds = q.get("ds", "practice")
        try:
            if u.path == "/api/auth/status":
                return self.send(200, {"enabled": auth_on(), "user": self.user(), "sms": sms_enabled(), "password": bool(reviewers())})
            if self.locked_out(u.path):
                return self.send(401, {"error": "sign in first"})
            if u.path.startswith("/api/") and ds not in DATASETS:
                return self.send(400, {"error": "ds must be practice or final"})
            if u.path == "/api/jobs":  # newest run of each pipeline step on this dataset
                return self.send(200, {step: {**JOBS[j], "lines": JOBS[j]["lines"][-300:]} for (d, step), j in LAST.items() if d == ds})
            if u.path == "/api/state":
                return self.send(200, state(ds))
            if u.path == "/api/entry":  # a ledger entry: its lines (ClickHouse) and the documents we hold for it
                if not ENTRY.match(q.get("id", "")):
                    return self.send(400, {"error": "bad entry id"})
                from ch import query
                lines = query(f"SELECT line, posting_date, source, account, debit, credit, memo, preparer, approver, document_number "
                              f"FROM {ds}.ledger WHERE entry = '{q['id']}' ORDER BY line")  # id matched ENTRY above
                pf = ROOT / "data" / ds / "pbc" / f"{q['id']}.json"
                docs = [{"id": d["document_id"], "filename": d["filename"]} for d in jload(pf, {}).get("documents", [])]
                return self.send(200, {"id": q["id"], "lines": lines, "documents": docs, "requested": pf.exists()})
            if u.path == "/api/doc":
                if not DOC.match(q.get("id", "")):
                    return self.send(400, {"error": "bad document id"})
                return self.send(200, doc(ds, q["id"]))
            if u.path == "/api/job":
                job = JOBS.get(q.get("id", ""))
                return self.send(200, job) if job else self.send(404, {"error": "no such job"})
            if u.path == "/api/usage":
                from pbc import _req
                return self.send(200, _req("GET", f"/api/{ds}/usage"))
            if u.path.startswith("/api/"):
                return self.send(404, {"error": "unknown endpoint"})
            if not DIST.exists():
                return self.send(503, b"UI not built: cd ui && npm install && npm run build", "text/plain")
            f = static_file(u.path)
            ctype = {".js": "text/javascript", ".css": "text/css", ".html": "text/html", ".svg": "image/svg+xml",
                     ".woff2": "font/woff2", ".png": "image/png", ".ico": "image/x-icon"}.get(f.suffix, "application/octet-stream")
            return self.send(200, f.read_bytes(), ctype)
        except Exception as e:  # the UI shows this message
            return self.send(500, {"error": f"{type(e).__name__}: {e}"})

    def do_POST(self):
        u = urlparse(self.path)
        try:
            body = json.loads(self.rfile.read(min(int(self.headers.get("Content-Length") or 0), 1_000_000)) or b"{}")
            if self.headers.get("X-PaperTrail-UI") != "1":  # a cross-site form cannot set this header (CSRF guard)
                return self.send(403, {"error": "missing X-PaperTrail-UI header"})
            if u.path.startswith("/api/auth/"):
                return self.auth(u.path, body)
            if self.locked_out(u.path):
                return self.send(401, {"error": "sign in first"})
            ds = body.get("ds", "practice")
            if ds not in DATASETS:
                return self.send(400, {"error": "ds must be practice or final"})
            if u.path == "/api/run":
                step = body.get("step")
                if step == "pbc":
                    entries = [e for e in body.get("entries", []) if ENTRY.match(e)]
                    if not entries:
                        return self.send(400, {"error": "no valid entry numbers"})
                    if ds == "final" and body.get("confirm") is not True:
                        return self.send(400, {"error": "final requests spend metered units: confirm first"})
                    if any(d == ds and JOBS[j]["status"] == "running" for (d, s), j in LAST.items()):
                        return self.send(409, {"error": f"wait: another step is still running on {ds}"})
                    return self.send(200, start_job(["scripts/pbc.py", ds, *entries, "--only-these"], f"Request {len(entries)} entries", ds, "pbc"))
                if step == "review_person":
                    return self.send(200, start_job(["scripts/review.py", ds, "--person", str(body.get("person", ""))], "Review with Gemini"))
                if step not in STEPS:
                    return self.send(400, {"error": f"unknown step {step}"})
                busy = [s for (d, s), j in LAST.items() if d == ds and JOBS[j]["status"] == "running"]
                if busy and step != "standards":  # steps read each other's output: one at a time per dataset
                    return self.send(409, {"error": f"wait: {busy[0]} is still running on {ds}"})
                if step == "followups" and ds == "final" and body.get("confirm") is not True:
                    return self.send(400, {"error": "round 2 spends metered units: confirm first"})
                return self.send(200, start_job([a.format(ds=ds) for a in STEPS[step]], step, ds, step))
            if u.path == "/api/validate":
                from accuse import validate
                return self.send(200, {"errors": validate(ds, body.get("accusation", {}))})
            if u.path == "/api/2fa/start":
                import twofa
                return self.send(200, {"request_id": twofa.start()})
            if u.path == "/api/withdraw":
                from accuse import withdraw
                aid = str(body.get("id", ""))
                if ds != "final" or not re.fullmatch(r"[A-Za-z0-9_-]{4,80}", aid) or body.get("confirm") is not True:
                    return self.send(400, {"error": "withdrawal is final-only and needs the accusation id and a confirmation"})
                return self.send(200, withdraw(ds, aid))
            if u.path == "/api/accuse":
                from accuse import send, validate
                a = body.get("accusation", {})
                errors = validate(ds, a)
                if errors:
                    return self.send(400, {"error": "; ".join(errors)})
                if ds == "final":
                    import twofa
                    if body.get("confirm") is not True:
                        return self.send(400, {"error": "confirm that you read the documents"})
                    if twofa.configured() and not twofa.check(body.get("request_id", ""), str(body.get("code", ""))):
                        return self.send(400, {"error": "the code is wrong or expired: send a new one"})
                return self.send(200, send(ds, a))
            return self.send(404, {"error": "unknown endpoint"})
        except Exception as e:
            return self.send(500, {"error": f"{type(e).__name__}: {e}"})


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        s = state("practice")
        assert {"plan", "findings", "review", "counts", "patterns", "economics"} <= set(s), "state keys"
        assert len(s["patterns"]) == 7 and s["counts"]["plan"] >= 0, "patterns / plan"
        assert static_file("/../.env").name in ("index.html",) and static_file("/../../server.py").name == "index.html", "path traversal"
        assert not DOC.match("../x") and ENTRY.match("GJ-2025-0001234") and not ENTRY.match("GJ-1; rm"), "id validation"
        h = hash_password("pw-test")
        assert verify_password("pw-test", h) and not verify_password("pw-tesT", h) and not verify_password("x", "junk"), "password hash"
        assert not any(limited("selftest", 3) for _ in range(3)) and limited("selftest", 3), "rate limit"
        print("selftest ok:", s["counts"])
        sys.exit()
    if sys.argv[1:2] == ["--add-reviewer"]:  # python server.py --add-reviewer "Name" [+49phone]  -> writes PAPERTRAIL_REVIEWERS in .env
        from llm import env
        name, phone = " ".join(sys.argv[2].split()), (sys.argv[3] if len(sys.argv) > 3 else env("VONAGE_TO"))
        pw = getpass.getpass(f"password for {name}: ")
        if len(pw) < 10 or pw != getpass.getpass("again: "):
            sys.exit("passwords differ or shorter than 10 characters")
        keep = [p for p in (env("PAPERTRAIL_REVIEWERS") or "").strip("'\"").split(",") if p and p.split(":")[0].strip().lower() != name.lower()]
        line = "PAPERTRAIL_REVIEWERS='" + ",".join(keep + [f"{name}:{phone}:{hash_password(pw)}"]) + "'"
        envf = ROOT / ".env"
        rest = [l for l in envf.read_text(encoding="utf-8-sig").splitlines() if not l.startswith("PAPERTRAIL_REVIEWERS=")] if envf.exists() else []
        envf.write_text("\n".join(rest + [line]) + "\n", encoding="utf-8")
        sys.exit(f"reviewer {name} saved in .env (SMS to the phone ending {phone[-3:]}); restart the server")
    port = int(os.environ.get("PT_PORT", "8765"))
    srv = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print(f"PaperTrail UI on http://localhost:{port}  (Ctrl+C to stop)")
    srv.serve_forever()
