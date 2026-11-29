"""Load a Cortea dataset into ClickHouse: <dataset>.ledger plus one table per CSV in the records zip.

Usage: python scripts/load_clickhouse.py practice|final     (safe to re-run: tables are rebuilt)
"""
import csv, io, json, re, sys, time, urllib.request, zipfile
from pathlib import Path
from ch import query

BASE = "https://audit-clue.exe.xyz/api"
ds = sys.argv[1] if len(sys.argv) > 1 else "practice"
assert ds in ("practice", "final"), "dataset must be 'practice' or 'final'"


def ident(s):
    return re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")


def lit(s):
    return "'" + s.replace("\\", "\\\\").replace("'", "\\'") + "'"


query(f"CREATE DATABASE IF NOT EXISTS {ds}")

# Ledger: ClickHouse pulls the free download itself. Dates are US-style (MM/DD/YYYY); read them as
# text first, or schema inference parses 01/02/2026 day-first.
query(f"DROP TABLE IF EXISTS {ds}.ledger")
query(f"""
CREATE TABLE {ds}.ledger ENGINE = MergeTree ORDER BY (entry, line) AS
SELECT `Entry number` AS entry, toUInt32(`Line`) AS line, `Line ID` AS line_id, `Parent line ID` AS parent_line_id,
       toDate(parseDateTimeBestEffortUS(`Posting date`)) AS posting_date, `Source` AS source,
       `Document number` AS document_number, `Memo` AS memo, `Account` AS account,
       toDecimal64OrZero(`Debit`, 2) AS debit, toDecimal64OrZero(`Credit`, 2) AS credit,
       `Preparer` AS preparer, `Approver` AS approver, `Status` AS status, `Company` AS company,
       `Company code` AS company_code, `Preparer ID` AS preparer_id, `Approver ID` AS approver_id
FROM url('{BASE}/{ds}/downloads/ledger', 'CSVWithNames', auto, 'gzip')
SETTINGS schema_inference_make_columns_nullable = 0,
         schema_inference_hints = '`Posting date` String, `Preparer ID` String, `Approver ID` String, `Debit` String, `Credit` String'
""")
s = query(f"SELECT count() AS n, uniqExact(entry) AS e, min(posting_date) AS lo, max(posting_date) AS hi, "
          f"sum(debit) = sum(credit) AS ok FROM {ds}.ledger")[0]
print(f"ledger: {s['n']:,} lines, {s['e']:,} entries, {s['lo']} .. {s['hi']}, balanced={bool(s['ok'])}")
assert s["ok"], "debits != credits: ledger load is wrong"
(Path(__file__).resolve().parent.parent / "data" / ds).mkdir(parents=True, exist_ok=True)
(Path(__file__).resolve().parent.parent / "data" / ds / "loaded.json").write_text(json.dumps(  # what the UI shows for step 1
    {"lines": s["n"], "entries": s["e"], "from": s["lo"], "to": s["hi"], "balanced": bool(s["ok"]), "at": time.strftime("%Y-%m-%d %H:%M")}))

# Records: every CSV is metadata lines, a blank line, then the table (index.csv has no metadata).
# All columns are stored as String; cast in queries.
raw = urllib.request.urlopen(f"{BASE}/{ds}/downloads/records", timeout=300).read()
# Also unpack to disk: rules.py / links.py / actions.py read the records from data/<ds>/records/.
# (zipfile.extractall strips absolute paths and '..' components.)
rec_dir = Path(__file__).resolve().parent.parent / "data" / ds / "records"
rec_dir.mkdir(parents=True, exist_ok=True)
with zipfile.ZipFile(io.BytesIO(raw)) as z:
    z.extractall(rec_dir)
print(f"records unpacked to {rec_dir}")
groups = {}  # table name -> (columns, rows)
with zipfile.ZipFile(io.BytesIO(raw)) as z:
    for name in sorted(n for n in z.namelist() if n.lower().endswith(".csv")):
        lines = z.read(name).decode("utf-8-sig").splitlines()
        blank = next((i for i, l in enumerate(lines) if not l.strip()), None)
        rows = [r for r in csv.reader(lines[blank + 1 if blank is not None else 0:]) if any(r)]
        if not rows:
            continue
        cols = [ident(h) or f"col{i}" for i, h in enumerate(rows[0])]
        parts = name[:-4].split("/")
        table = "records_index" if name == "index.csv" else ident("_".join(parts) if parts[0] == "company" or len(parts) == 1 else parts[0])
        if table in groups and groups[table][0] != cols:  # same folder, different layout: own table
            table = ident("_".join(parts))
        groups.setdefault(table, (cols, []))[1].extend(r[:len(cols)] + [""] * (len(cols) - len(r)) + [name] for r in rows[1:])

for table, (cols, rows) in groups.items():
    all_cols = cols + ["source_file"]
    structure = ", ".join(f"`{c}` String" for c in all_cols)
    query(f"DROP TABLE IF EXISTS {ds}.{table}")
    query(f"CREATE TABLE {ds}.{table} ({structure}) ENGINE = MergeTree ORDER BY tuple()")
    for i in range(0, len(rows), 400):  # keep each statement well under max_query_size
        buf = io.StringIO()
        csv.writer(buf).writerows(rows[i:i + 400])
        query(f"INSERT INTO {ds}.{table} SELECT * FROM format(CSV, {lit(structure)}, {lit(buf.getvalue())})")
    n = query(f"SELECT count() AS n FROM {ds}.{table}")[0]["n"]
    assert int(n) == len(rows), f"{table}: loaded {n} rows, expected {len(rows)}"
    print(f"{table:<34} {len(rows):>6,} rows  {', '.join(cols)[:90]}")
