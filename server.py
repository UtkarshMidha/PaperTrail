"""PaperTrail API + UI server (Python standard library only).

Run:   python server.py            -> http://localhost:8765   (serves ui/dist and the JSON API)
Check: python server.py --selftest
Binds to 127.0.0.1 only: the UI can spend metered PBC units and file accusations.
The API reads the files the pipeline writes (plan.csv, findings.json, review.json, runlog.jsonl, ...) and runs
pipeline steps as subprocesses whose output streams to the UI as a job log.
"""
import csv, json, os, re, subprocess, sys, threading, uuid
from collections import defaultdict
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parent
DIST = (ROOT / "ui" / "dist").resolve()
sys.path.insert(0, str(ROOT / "scripts"))
DATASETS = ("practice", "final")
STEPS = {"load": ["scripts/load_clickhouse.py", "{ds}"], "screens": ["scripts/screens.py", "{ds}"], "rules": ["scripts/rules.py", "{ds}"], "ocr": ["scripts/ocr.py", "{ds}"],
         "confirm": ["scripts/ocr.py", "{ds}", "--confirm"], "review": ["scripts/review.py", "{ds}"], "standards": ["scripts/standards.py"]}
PATTERNS = [("payroll", "Payroll", ("S4", "S4b", "S5"), ("PAY",)), ("payees", "Payees & approvals", ("S3", "S11b"), ("WIR", "AUTH")),
            ("suppliers", "Supplier links", ("S8", "S1b"), ("SUP",)), ("duplicates", "Paid twice & splits", ("S1", "S14"), ("AP",)),
            ("expenses", "Expenses", ("S6", "S6c"), ("EXP",)), ("sales", "Sales cut-off", ("S9", "S9a"), ("SA",)),
            ("stock", "Stock & assets", ("S12", "S15"), ("K", "C"))]
ENTRY = re.compile(r"^GJ-\d{4}-\d{7}$")
DOC = re.compile(r"^doc-[0-9a-f]{20}$")
JOBS = {}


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
    review = {k: v for k, v in review.items() if k in {p["person"] for p in findings}}  # drop reviews of names no longer found
    reviewed = list(review.values())
    cheap = sum(v["calls"] for (p, m), v in llm.items() if "lite" in m or "flash" in m)
    filed = [{"name": x["request"]["name"], "correct": x["response"].get("correct"), "id": x["response"].get("accusation_id"),
              "entries": len(x["request"]["transaction_ids"])} for x in jlines(D / "accusations.jsonl")]
    drafts = {}  # newest draft per person (older hand-written files may name the same person)
    for f in sorted((D / "accusations").glob("*.json"), key=lambda f: f.stat().st_mtime) if (D / "accusations").exists() else []:
        a = jload(f, {})
        if a.get("name"):
            drafts[a["name"]] = {"file": f.name, "accusation": a}
    drafts = list(drafts.values())
    plan_entries = {r["entry"] for r in plan}
    recall = [{"name": x["request"]["name"], "hit": any(e in plan_entries for e in x["request"]["transaction_ids"])}
              for x in jlines(D / "accusations.jsonl") if x["response"].get("correct") is True]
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


def start_job(cmd, label):
    jid = uuid.uuid4().hex[:12]
    job = JOBS[jid] = {"id": jid, "label": label, "status": "running", "lines": [], "code": None}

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
    def send(self, code, body, ctype="application/json"):
        data = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *a):
        pass

    def do_GET(self):
        u = urlparse(self.path)
        q = {k: v[0] for k, v in parse_qs(u.query).items()}
        ds = q.get("ds", "practice")
        try:
            if u.path.startswith("/api/") and ds not in DATASETS:
                return self.send(400, {"error": "ds must be practice or final"})
            if u.path == "/api/state":
                return self.send(200, state(ds))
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
            body = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}")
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
                    return self.send(200, start_job(["scripts/pbc.py", ds, *entries, "--only-these"], f"Request {len(entries)} entries"))
                if step == "review_person":
                    return self.send(200, start_job(["scripts/review.py", ds, "--person", str(body.get("person", ""))], "Review with Gemini"))
                if step not in STEPS:
                    return self.send(400, {"error": f"unknown step {step}"})
                return self.send(200, start_job([a.format(ds=ds) for a in STEPS[step]], step))
            if u.path == "/api/validate":
                from accuse import validate
                return self.send(200, {"errors": validate(ds, body.get("accusation", {}))})
            if u.path == "/api/2fa/start":
                import twofa
                return self.send(200, {"request_id": twofa.start()})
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
        assert len(s["patterns"]) == 7 and s["counts"]["plan"] > 0, "patterns / plan"
        assert static_file("/../.env").name in ("index.html",) and static_file("/../../server.py").name == "index.html", "path traversal"
        assert not DOC.match("../x") and ENTRY.match("GJ-2025-0001234") and not ENTRY.match("GJ-1; rm"), "id validation"
        print("selftest ok:", s["counts"])
        sys.exit()
    srv = ThreadingHTTPServer(("127.0.0.1", 8765), Handler)
    print("PaperTrail UI on http://localhost:8765  (Ctrl+C to stop)")
    srv.serve_forever()
