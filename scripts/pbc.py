"""Request documents (PBC) for ledger entries, with a local cache so no transaction ID is ever paid twice.

Usage: python scripts/pbc.py <practice|final> <ENTRY> [<ENTRY> ...]     (or --file ids.txt)
       python scripts/pbc.py <practice|final> --index      (rebuild <ds>.docs in ClickHouse from the cache)

Cache layout under data/<ds>/:  pbc/<ENTRY>.json (document list per entry), docs/<document_id>.<ext>,
docs_text/<document_id>.txt. The team token is read from ./teamtoken.txt.
"""
import os, hashlib, http.client, json, sys, time, urllib.error, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / os.environ.get("PT_DATA", "data")  # PT_DATA=data_demo keeps exploration apart from the scored cache
BASE = "https://audit-clue.exe.xyz"
EXT = {"application/pdf": ".pdf", "image/jpeg": ".jpg", "image/png": ".png", "text/html": ".html", "text/csv": ".csv"}


def _req(method, path, body=None, key=None, raw=False):
    tok = os.environ.get("PT_TOKEN") or ("practicetoken.txt" if path.startswith("/api/practice/") and (ROOT / "practicetoken.txt").exists() else "teamtoken.txt")
    token = (ROOT / tok).read_text().strip()  # practice may run on its own key (practicetoken.txt)
    for attempt in range(6):
        req = urllib.request.Request(BASE + path, method=method, data=None if body is None else json.dumps(body).encode())
        req.add_header("Authorization", f"Bearer {token}")
        if body is not None:
            req.add_header("Content-Type", "application/json")
        if key:
            req.add_header("Idempotency-Key", key)
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                data = r.read()
                return (data, dict(r.headers)) if raw else json.loads(data)
        except urllib.error.HTTPError as e:
            if e.code in (429, 503) and attempt < 5:  # documented as safe to retry
                time.sleep(int(e.headers.get("Retry-After") or 2) + 1)
                continue
            raise RuntimeError(f"{method} {path} -> HTTP {e.code}: {e.read().decode()[:500]}") from None
        except (urllib.error.URLError, ConnectionError, TimeoutError, http.client.HTTPException):
            if attempt == 5:  # dropped connection: safe to retry (downloads are reads; paid POSTs carry an Idempotency-Key)
                raise
            time.sleep(2 * (attempt + 1))


def fetch(ds, entries, group=1):  # one ID per request: same units, exact entry->document mapping
    pbc_dir, doc_dir, txt_dir = (DATA / ds / d for d in ("pbc", "docs", "docs_text"))
    for d in (pbc_dir, doc_dir, txt_dir):
        d.mkdir(parents=True, exist_ok=True)
    todo = [e for e in dict.fromkeys(entries) if not (pbc_dir / f"{e}.json").exists()]
    print(f"{len(entries)} requested, {len(entries) - len(todo)} cached, {len(todo)} to fetch (= units)")
    for i in range(0, len(todo), group):
        ids = todo[i:i + group]
        key = "pbc-" + hashlib.sha256(("|".join(sorted(ids)) + ds).encode()).hexdigest()[:40]
        r = _req("POST", f"/api/{ds}/pbc", {"transaction_ids": ids}, key)
        docs = r["documents"]
        # a response does not say which entry a document belongs to; store the whole set under each entry
        for e in ids:
            (pbc_dir / f"{e}.json").write_text(json.dumps({"entry": e, "request_ids": ids, "request_id": r["request_id"],
                                                           "documents": docs, "unavailable": r.get("unavailable", [])}, indent=1))
        print(f"  {ids}: {len(docs)} docs, {len(r.get('unavailable', []))} unavailable, units so far {r['usage']['metered_units']}")
        from llm import log  # run log: one line per unit, tagged with the plan screen that asked for it
        for e in ids:
            log(ds, kind="pbc", ref=e, units=1, purpose=WHY.get(e, "manual"), metered_total=r["usage"]["metered_units"])
    sync_docs(ds, list(dict.fromkeys(entries)) if ONLY_THESE else None)


ONLY_THESE = False  # --only-these: download documents of the requested entries only (no full-cache sync)
WHY = {}  # entry -> plan screen (filled from plan.csv when it exists) for the run log
ONLY = None  # set of document kinds to download (None = all); downloads are free but rate-limited
ORDER = ["personnel_file", "account_holder", "payee_setup", "bank_change_history", "vendor_change_history", "vendor_master",
         "registry_extract", "payment_instruction", "bank_statement", "entry_change_history", "ap_voucher", "payslip", "timesheet",
         "goods_receipt", "purchase_order", "approval_record", "entry_correspondence", "journal_voucher", "wire_instruction",
         "claim_form", "expense_receipt", "expense_claims_list", "incentive_statement", "bonus_plan_statement"]


def sync_docs(ds, entries=None):
    """Download and extract every document referenced by the cache that is not on disk yet (downloads are free)."""
    sys.path.insert(0, str(ROOT / "scripts"))
    from doctext import text
    doc_dir, txt_dir = DATA / ds / "docs", DATA / ds / "docs_text"
    seen = {}
    pick = [DATA / ds / "pbc" / f"{e}.json" for e in entries] if entries else (DATA / ds / "pbc").glob("*.json")
    for p in pick:
        for d in json.loads(p.read_text())["documents"]:
            if ONLY is None or d["filename"].split("-")[0] in ONLY:
                seen[d["document_id"]] = d
    n = 0
    prio = {k: i for i, k in enumerate(ORDER)}  # most valuable kinds first, so analysis can start on partial data
    stop = time.time() + float(os.environ.get("PT_MINUTES", "0")) * 60  # PT_MINUTES: stop cleanly between documents (resume later)
    for d in sorted(seen.values(), key=lambda d: prio.get(d["filename"].split("-")[0], len(prio))):
        f = doc_dir / f"{d['document_id']}{EXT.get(d['content_type'], '.bin')}"
        if os.environ.get("PT_MINUTES") and time.time() > stop and not f.exists():
            print(f"stopped after {os.environ['PT_MINUTES']} minutes: run --sync again to continue")
            break
        if not f.exists():
            data, hdr = _req("GET", d["download_path"], raw=True)
            want = {k.lower(): v for k, v in hdr.items()}.get("x-content-sha256", "").lower()
            if want and hashlib.sha256(data).hexdigest() != want:
                raise RuntimeError(f"checksum mismatch for {d['document_id']}")
            f.write_bytes(data)
            n += 1
        t = txt_dir / f"{d['document_id']}.txt"
        if not t.exists():
            t.write_text(text(f), encoding="utf-8")
    print(f"documents: {len(seen)} referenced, {n} downloaded now")


def index(ds):
    """(Re)build <ds>.docs and <ds>.pbc_map in ClickHouse from the local cache."""
    sys.path.insert(0, str(ROOT / "scripts"))
    from ch import query
    pbc_dir, txt_dir = DATA / ds / "pbc", DATA / ds / "docs_text"
    rows, maps = {}, []
    for p in pbc_dir.glob("*.json"):
        j = json.loads(p.read_text())
        for d in j["documents"]:
            if not (txt_dir / f"{d['document_id']}.txt").exists():
                continue  # not downloaded (filtered by --only)
            rows[d["document_id"]] = d
            maps.append((j["entry"], ",".join(j["request_ids"]), d["document_id"]))
        for u in j.get("unavailable", []):
            maps.append((j["entry"], ",".join(j["request_ids"]), f"UNAVAILABLE:{u['status']}:{u['reference']}:{u['reason']}"))
    lit = lambda s: "'" + s.replace("\\", "\\\\").replace("'", "\\'") + "'"
    query(f"CREATE TABLE IF NOT EXISTS {ds}.docs (document_id String, filename String, kind String, content_type String, text String) ENGINE = ReplacingMergeTree ORDER BY document_id")
    query(f"CREATE TABLE IF NOT EXISTS {ds}.pbc_map (entry String, request_ids String, document_id String) ENGINE = ReplacingMergeTree ORDER BY (entry, document_id)")
    query(f"TRUNCATE TABLE {ds}.docs"); query(f"TRUNCATE TABLE {ds}.pbc_map")
    batch = []
    for d in rows.values():
        t = (txt_dir / f"{d['document_id']}.txt")
        txt = t.read_text(encoding="utf-8") if t.exists() else ""
        kind = d["filename"].split("-")[0]
        batch.append(f"({lit(d['document_id'])},{lit(d['filename'])},{lit(kind)},{lit(d['content_type'])},{lit(txt)})")
        if sum(len(b) for b in batch) > 150_000:
            query(f"INSERT INTO {ds}.docs VALUES {','.join(batch)}"); batch = []
    if batch:
        query(f"INSERT INTO {ds}.docs VALUES {','.join(batch)}")
    for i in range(0, len(maps), 2000):
        query(f"INSERT INTO {ds}.pbc_map VALUES " + ",".join(f"({lit(a)},{lit(b)},{lit(c)})" for a, b, c in maps[i:i + 2000]))
    print(f"indexed {len(rows)} documents, {len(maps)} entry-document links")


if __name__ == "__main__":
    ds, args = sys.argv[1], sys.argv[2:]
    assert ds in ("practice", "final")
    try:  # text extraction runs right after the paid request: fail before spending units, not after
        import lxml, pymupdf  # noqa: F401
    except ImportError as e:
        sys.exit(f"{e.name} is missing in {sys.executable}. Run: \"{sys.executable}\" -m pip install -r requirements.txt  (no units were spent)")
    pf = DATA / ds / "plan.csv"
    if pf.exists():
        import csv
        WHY.update({r["entry"]: f"{r['screen']} {r['rules']}" for r in csv.DictReader(pf.open(encoding="utf-8"))})
    if "--only" in args:  # e.g. --only payee_setup,registry_extract,journal_voucher
        i = args.index("--only"); ONLY = set(args[i + 1].split(",")); del args[i:i + 2]
    if "--only-these" in args:
        args.remove("--only-these"); ONLY_THESE = True
    if "--no-index" in args:
        args.remove("--no-index"); index = lambda ds: print("(index skipped)")
    if args == ["--index"]:
        index(ds)
    elif args == ["--sync"]:  # download whatever the cache references and is still missing (free)
        sync_docs(ds)
        index(ds)
    else:
        if args[:1] == ["--file"]:
            args = Path(args[1]).read_text().split()
        elif args[:1] == ["--plan"]:  # --plan N: every entry of data/<ds>/plan.csv (screens.py) with priority <= N
            import csv
            plan = list(csv.DictReader((DATA / ds / "plan.csv").open(encoding="utf-8")))
            n = int(args[1])
            args = [r["entry"] for r in plan if int(r["priority"]) <= n]
            print(f"plan priority <= {n}: {len(args)} entries")
        fetch(ds, args)
        index(ds)
