"""The entry number of a person's latest payslip: requesting it (1 unit) returns their personnel file (home, household,
payroll account, HR actions) and bank-change history, which settle most AMBER links.

Usage: python scripts/payslip.py <practice|final> "First M. Last" ["Another Name" ...]     (free: ledger only)
"""
import sys
from ch import query

ds = sys.argv[1]
assert ds in ("practice", "final")
for name in sys.argv[2:]:
    safe = name.replace("\\", "").replace("'", "\\'")
    r = query(f"""SELECT s.employee_no AS emp, argMax(l.entry, l.posting_date) AS entry
                  FROM {ds}.company_staff_directory s JOIN {ds}.ledger l
                    ON l.source = 'Payroll' AND l.line = 1 AND extract(l.memo, 'employee ([0-9]+)') = s.employee_no
                  WHERE s.name = '{safe}' AND l.memo NOT LIKE '%final pay%' AND l.memo NOT LIKE '%severance%' GROUP BY s.employee_no""")
    print(f"{name}: {r[0]['entry'] if r else 'no payslip found'}")
