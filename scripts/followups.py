"""Round 2: the payslip entry of every person whose OWN act shows up in round-1 documents, when their personnel file
(home, household, accounts) has not been received yet. One unit each settles most AMBER links (S3/SUP7, W1, P1, S1).

Usage: python scripts/followups.py <practice|final> [--file out.txt]     (free: findings.json + ledger)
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
ACTS = ("AP2", "PAY3", "WIR3", "WIR2", "SUP1a", "SUP3", "SUP6", "SUP7a", "SUP8", "AP3", "WIR5a", "SUP9", "PAY6", "PAY7")  # bonus-based cases (CAP1, K1) need no personnel file
lines = (D / "records" / "company" / "staff-directory.csv").read_text(encoding="utf-8-sig").splitlines()
staff = {r["Name"]: r for r in csv.DictReader(lines[next((i for i, l in enumerate(lines) if not l.strip()), -1) + 1:])}
have = {m.group(1) for p in (D / "pbc").glob("*.json") for d in json.loads(p.read_text())["documents"]
        for m in [re.match(r"personnel_file-(p-\d+)\.", d["filename"])] if m}
why = defaultdict(set)
for p in json.loads((D / "findings.json").read_text(encoding="utf-8")):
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
if "--file" in sys.argv:
    Path(sys.argv[sys.argv.index("--file") + 1]).write_text("\n".join(out))
print(f"{len(out)} follow-up payslips (1 unit each)")
