"""Round 2: the payslip entry of every person whose OWN act shows up in round-1 documents, when their personnel file
(home, household, accounts) has not been received yet. One unit each settles most AMBER links (S3/SUP7, W1, P1, S1).

Usage: python scripts/followups.py <practice|final> [--file out.txt] [--fetch]   (--fetch: request them (1 unit each), then re-run the rules)
Run rules.py first. Then: python scripts/pbc.py <ds> --file out.txt --only-these
"""
import csv, json, os, re, sys
from collections import defaultdict
from pathlib import Path
from ch import query

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / os.environ.get("PT_DATA", "data")
ds = sys.argv[1]
D = DATA / ds
# findings that name the person's own act on a suspicious lead (the link to money is what the payslip settles)
ACTS = ("AP2", "PAY3", "WIR3", "WIR2", "SUP1a", "SUP3", "SUP6", "SUP7a", "SUP8", "AP3", "WIR5a", "SUP9", "SUP9a", "PAY6", "PAY7",
        "WIR6")  # bonus-based cases (CAP1, K1) need no personnel file
lines = (D / "records" / "company" / "staff-directory.csv").read_text(encoding="utf-8-sig").splitlines()
staff = {r["Name"]: r for r in csv.DictReader(lines[next((i for i, l in enumerate(lines) if not l.strip()), -1) + 1:])}
have = {m.group(1) for p in (D / "pbc").glob("*.json") for d in json.loads(p.read_text())["documents"]
        for m in [re.match(r"personnel_file-(p-\d+)\.", d["filename"])] if m}
why = defaultdict(set)
findings = json.loads((D / "findings.json").read_text(encoding="utf-8"))
for p in findings:
    s = staff.get(p["person"])
    if not s or s["Person ID"] in have:
        continue
    for f in p["findings"]:
        if f["level"] != "GREEN" and f["rule"].split()[0] in ACTS:
            why[p["person"]].add(f["rule"].split()[0])
out = []
for name, rules in sorted(why.items(), key=lambda kv: -len(kv[1])):
    emp = staff[name]["Employee no"]
    r = query(f"""SELECT argMax(entry, posting_date) AS e FROM {ds}.ledger WHERE source = 'Payroll' AND line = 1
                  AND extract(memo, 'employee ([0-9]+)') = '{emp}' AND memo NOT LIKE '%final pay%' AND memo NOT LIKE '%severance%'""")
    if r and r[0]["e"]:
        out.append(r[0]["e"])
        print(f"{r[0]['e']}  {name} ({staff[name]['Title']}): {', '.join(sorted(rules))}")
# year-end sales: the bonus rests on sales reversed after year end but the rep's own act is not on file yet -> the paperwork
# of their largest December invoices credited after year end (the order thread shows who pushed them out)
from params import load
P = load(ds)
A, FY, fetched = P["acct"], P["fiscal_year_end"], {p.stem for p in (D / "pbc").glob("*.json")}
for p in findings:
    if p["person"] not in staff or not any(f["level"] == "RED" and f["rule"].startswith("SA2") for f in p["findings"]) \
            or any(f["rule"].startswith("SA3") for f in p["findings"]):
        continue
    rows = query(f"""WITH cn AS (SELECT entry, any(posting_date) AS d, trim(extract(any(memo), '^(.*?) credit note')) AS cust,
                     round(sumIf(credit, account = '{A['ar']}'), 2) AS amt FROM {ds}.ledger WHERE source = 'Sales' AND memo LIKE '%credit note%' GROUP BY entry),
        si AS (SELECT entry, any(posting_date) AS d, trim(extract(any(memo), '^(.*?) inv ')) AS cust, extract(any(memo), 'SR ([0-9]+)') AS sr,
               round(sumIf(debit, account = '{A['ar']}'), 2) AS amt FROM {ds}.ledger WHERE source = 'Sales' AND memo LIKE '% inv %' GROUP BY entry)
        SELECT DISTINCT i.entry AS entry, i.amt AS amt FROM cn c JOIN si i ON i.cust = c.cust AND i.amt = c.amt
        WHERE i.sr = '{staff[p['person']]['Employee no']}' AND c.d > toDate('{FY}') AND i.d > toDate('{FY}') - INTERVAL 1 MONTH AND i.d <= toDate('{FY}')
        ORDER BY amt DESC LIMIT 10""")
    for e in [r["entry"] for r in rows if r["entry"] not in fetched][:3]:
        out.append(e)
        print(f"{e}  {p['person']} ({staff[p['person']]['Title']}): SA2 invoice credited after year end")
if "--file" in sys.argv:
    Path(sys.argv[sys.argv.index("--file") + 1]).write_text("\n".join(out))
print(f"{len(out)} follow-up entries (1 unit each)")
if "--fetch" in sys.argv and out:  # the UI's round-2 step: request, then apply the rules to what arrived
    import subprocess
    subprocess.run([sys.executable, str(ROOT / "scripts" / "pbc.py"), ds, *out, "--only-these", "--no-index"], check=True)
    subprocess.run([sys.executable, str(ROOT / "scripts" / "rules.py"), ds], check=True)
    print("round 2 done: run it again until it lists 0 entries")
