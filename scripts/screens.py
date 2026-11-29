"""Free ledger screens (0 PBC units) -> data/<ds>/screens.md and data/<ds>/plan.csv (ranked PBC requests).

Usage: python scripts/screens.py <practice|final>
Thresholds come from the company's own records and data (scripts/params.py), never from practice values.
Every screen is a lead list, not proof: RULES.md says what the requested documents must show before anyone is
accused. If data/<ds>/accusations/*.json exist (practice), the run also reports which known culprits the plan reaches.
"""
import csv, json, re, sys
from pathlib import Path
from ch import query
from params import load

ds = sys.argv[1]
ROOT = Path(__file__).resolve().parent.parent
P = load(ds)
A = P["acct"]
L, STAFF, SUP = f"{ds}.ledger", f"{ds}.company_staff_directory", f"{ds}.company_supplier_list"
EXP = P["expense_second_approval"] or 500  # shortcut: fallback only if the expenses policy cannot be read
LIMITS = P["authority_limit_values"] or [5000, 10000, 25000, 50000, 250000]
RUN_DAYS = P["payment_run_weekdays"] or [1, 2, 3, 4, 5]
FY = P["fiscal_year_end"]
LO = 1 - P["near_limit_band"]  # "just under a limit" = within 10 % below it
RATIO = P["pay_outlier_ratio"]
SERVICES = "contractor|professional|maintenance|freight|software|office|cleaning|legal|consult"  # POL-CAP: expensed

INV = f"""(SELECT entry, any(posting_date) AS d, any(document_number) AS doc, any(preparer) AS prep, any(approver) AS appr,
       trim(extract(any(memo), '^(?:.* - )?(.*?) inv ')) AS supplier, position(any(memo), ' - ') > 0 AS adj,
       round(sumIf(credit, account = '{A['ap']}') - sumIf(debit, account = '{A['ap']}'), 2) AS amt
  FROM {L} WHERE source = 'Accounts Payable' GROUP BY entry)"""
PAY = f"""(SELECT entry AS pay_entry, any(posting_date) AS pd, trim(extract(any(memo), 'pymt - (.*?) inv ')) AS supplier,
       trim(extract(any(memo), ' inv (.*)$')) AS doc FROM {L} WHERE source = 'Cash Disbursements' GROUP BY entry)"""
WIRE = f"""(SELECT entry, any(posting_date) AS d, any(memo) AS m, any(preparer) AS prep, any(approver) AS appr,
       trim(extract(any(memo), '^Wire payment - ((?:[A-Z0-9&][^ ]*(?: |$))+)')) AS payee, sumIf(credit, account = '{A['cash']}') AS amt
  FROM {L} WHERE memo LIKE 'Wire payment - %' GROUP BY entry)"""
CLAIM = f"""(SELECT entry, any(posting_date) AS d, any(preparer) AS who, extract(any(memo), 'employee ([0-9]+)') AS emp,
       round(sumIf(credit, account = '{A['cash']}') - sumIf(debit, account = '{A['cash']}'), 2) AS amt
  FROM {L} WHERE source = 'Expense Claims' AND memo LIKE 'Expense claim%' GROUP BY entry)"""
PAYROLL = f"""(SELECT entry, extract(any(memo), 'employee ([0-9]+)') AS emp, extract(any(memo), 'Payroll ([0-9-]+)') AS period, any(memo) AS m,
       sumIf(debit, account = '{A['wages']}') AS gross FROM {L} WHERE source = 'Payroll' GROUP BY entry)"""
DUPNUM = """(replaceRegexpAll(a.doc, '[^0-9]', '') = replaceRegexpAll(b.doc, '[^0-9]', '') OR position(b.doc, a.doc) > 0 OR position(a.doc, b.doc) > 0)"""

# Each screen: title, rules it feeds, SQL, and optionally a plan spec (which rows/entries to request, priority, what to check).
SCREENS = [
dict(id="S1", rules="S1 S2 A5", title="Same supplier + amount paid twice under an altered invoice number (suffix/prefix/separator)",
sql=f"""WITH inv AS {INV}, pay AS {PAY},
paid AS (SELECT i.*, p.pay_entry FROM inv i JOIN pay p ON p.supplier = i.supplier AND p.doc = i.doc WHERE NOT i.adj AND i.amt > 0),
pairs AS (SELECT a.supplier AS supplier, a.amt AS amt, b.doc AS alt, b.entry AS alt_entry, b.d AS d2, b.prep AS alt_prep
          FROM paid a JOIN paid b ON a.supplier = b.supplier AND a.amt = b.amt WHERE a.entry < b.entry AND a.doc != b.doc AND {DUPNUM}),
fix AS (SELECT trim(extract(memo, ' - (.*?) inv ')) AS supplier, count() AS voided FROM {L} WHERE source = 'Accounts Payable' AND line = 1 AND position(memo, ' - ') > 0 GROUP BY supplier)
SELECT p.supplier AS supplier, count() AS pairs, round(sum(amt)) AS total, groupUniqArray(alt_prep) AS keyed_by, any(f.voided) AS voids_or_corrections,
       arraySlice(groupArray(alt), 1, 4) AS altered_numbers, argMax(alt_entry, d2) AS request_this, min(d2) AS first, max(d2) AS last
FROM pairs p LEFT JOIN fix f ON f.supplier = p.supplier GROUP BY p.supplier ORDER BY pairs DESC, total DESC""",
plan=[dict(when=lambda r: int(r["pairs"]) >= 2, take=25, prio=1, subject="supplier",
           check="payment_instruction account vs vendor_master; vendor_change_history: who filed the bank notice, holder of the new account -> then the filer's payslip"),
      dict(when=lambda r: int(r["pairs"]) == 1, take=0, prio=5, subject="supplier", check="single pair: usually a caught duplicate")]),

dict(id="S1b", rules="A4 A3 S3", title="Goods invoices below the observed auto-approval line that still needed an approver (no stores match / duplicate flag)",
sql=f"""WITH inv AS {INV}
SELECT i.supplier AS supplier, countIf(i.appr != '' AND i.amt < {P['goods_auto_approval_limit'] or 0} AND NOT i.adj) AS approved_small, count() AS n,
       arraySlice(groupArrayIf(i.entry, i.appr != '' AND i.amt < {P['goods_auto_approval_limit'] or 0} AND NOT i.adj), 1, 3) AS request_these
FROM inv i JOIN {SUP} s ON s.name = i.supplier WHERE s.category = 'goods'
GROUP BY i.supplier HAVING approved_small > 0 ORDER BY approved_small / n DESC, approved_small DESC LIMIT 25"""),

dict(id="S2", rules="A2 (look-alike)", title="Voided / corrected AP entries per supplier (honest duplicates caught)",
sql=f"""SELECT trim(extract(memo, '- (.*?) inv ')) AS supplier, extract(memo, '^(.*?) - ') AS kind, count() AS n, groupUniqArray(preparer) AS by
FROM {L} WHERE source = 'Accounts Payable' AND line = 1 AND position(memo, ' - ') > 0 GROUP BY supplier, kind ORDER BY n DESC LIMIT 30"""),

dict(id="S3", rules="W1 W2 W4 W5", records_clear="payee", title="Recurring manual-wire payees outside the supplier list with a SINGLE preparer (normal recurring payees have many)",
sql=f"""WITH w AS {WIRE}
SELECT payee, count() AS n, round(sum(amt)) AS total, any(prep) AS preparer, groupUniqArray(appr) AS approvers, countIf(prep = appr) AS self_appr,
       extract(any(m), ' ((?:[a-z]+ ?)+)') AS kind, min(entry) AS request_this
FROM w WHERE payee NOT IN (SELECT name FROM {SUP}) AND payee NOT ILIKE '%Revenue%' AND payee NOT ILIKE '%Tax%' AND payee NOT ILIKE '%Treasurer%'
GROUP BY payee HAVING n >= 3 AND uniqExact(prep) = 1 ORDER BY n DESC""",
plan=[dict(when=lambda r: True, take=20, prio=1, subject="payee",
           check="payee_setup: address as keyed + entered by; registry_extract: real address/owners; journal_voucher: approval recorded by -> then the preparer's payslip")]),

dict(id="S4", rules="P1 P2 P3 P4", title=f"Pay above {RATIO}x the job-title median (new_in_year = record first paid after the ledger opens)",
sql=f"""WITH p AS {PAYROLL},
e AS (SELECT p.emp AS emp, any(s.name) AS name, any(s.title) AS title, median(gross) AS g, min(period) AS first, count() AS n, argMin(entry, period) AS first_entry
      FROM p JOIN {STAFF} s ON s.employee_no = p.emp WHERE m NOT LIKE '%final pay%' AND m NOT LIKE '%severance%' GROUP BY p.emp),
t AS (SELECT title, median(g) AS tm, count() AS k FROM e GROUP BY title),
f AS (SELECT min(period) AS p0 FROM p)
SELECT e.name AS name, e.title AS title, round(e.g) AS monthly_gross, round(t.tm) AS title_median, round(e.g / t.tm, 2) AS ratio, e.first AS first,
       e.first > (SELECT p0 FROM f) AS new_in_year, e.n AS payslips, e.first_entry AS request_this
FROM e JOIN t ON t.title = e.title WHERE t.k >= 5 AND e.g / t.tm >= {RATIO} ORDER BY new_in_year DESC, ratio DESC""",
plan=[dict(when=lambda r: str(r["new_in_year"]) in ("1", "true", "True"), take=40, prio=1, subject="name",
           check="personnel_file: record created by, HR hire action?, household; account_holder of the paid account; timesheet hours -> then the creator's payslip"),
      dict(when=lambda r: str(r["new_in_year"]) not in ("1", "true", "True"), take=3, prio=4, subject="name", check="pay change: HR action and approver")]),

dict(id="S4c", rules="P1 P3", title="In-year records with no footprint (never prepared or approved anything) and flat pay (no overtime/shift variation): ghost-like",
sql=f"""WITH p AS {PAYROLL},
f AS (SELECT min(period) AS p0 FROM p),
e AS (SELECT emp, min(period) AS first, count() AS slips, stddevPop(gross) / avg(gross) AS cv, argMin(entry, period) AS first_entry
      FROM p WHERE m NOT LIKE '%final pay%' AND m NOT LIKE '%severance%' GROUP BY emp),
act AS (SELECT DISTINCT preparer AS name FROM {L} WHERE source != 'Payroll' AND preparer != ''
        UNION DISTINCT SELECT DISTINCT approver AS name FROM {L} WHERE approver != '')
SELECT s.name AS name, s.title AS title, e.first AS first, e.slips AS payslips, round(e.cv, 5) AS pay_cv, e.first_entry AS request_this
FROM e JOIN {STAFF} s ON s.employee_no = e.emp
WHERE e.first > (SELECT p0 FROM f) AND e.slips >= 2 AND e.cv < 0.001 AND s.name NOT IN (SELECT name FROM act) ORDER BY e.first""",
plan=[dict(when=lambda r: True, take=80, prio=1, subject="name",
           check="personnel_file: record created by, HR hire action?, household; account_holder of the paid account -> then the creator's payslip")]),

dict(id="S4b", rules="(threshold check)", title="Distribution of pay / title median (the outlier line should sit in a natural gap)",
sql=f"""WITH p AS {PAYROLL},
e AS (SELECT p.emp AS emp, any(s.title) AS title, median(gross) AS g FROM p JOIN {STAFF} s ON s.employee_no = p.emp WHERE m NOT LIKE '%final pay%' AND m NOT LIKE '%severance%' GROUP BY p.emp),
t AS (SELECT title, median(g) AS tm FROM e GROUP BY title)
SELECT floor(e.g / t.tm * 10) / 10 AS ratio_bucket, count() AS employees FROM e JOIN t ON t.title = e.title GROUP BY ratio_bucket ORDER BY ratio_bucket"""),

dict(id="S5", rules="P5 (look-alike) / P1", title="Paid after a 'final pay' (rehire / withdrawn resignation have HR actions; several months later = ghost-like)",
sql=f"""WITH p AS {PAYROLL},
f AS (SELECT emp, min(period) AS fp FROM p WHERE m LIKE '%final pay%' GROUP BY emp)
SELECT p.emp AS emp, any(s.name) AS name, any(f.fp) AS final_pay, count() AS later_payslips, min(p.entry) AS request_this
FROM p JOIN f ON f.emp = p.emp LEFT JOIN {STAFF} s ON s.employee_no = p.emp WHERE p.period > f.fp AND p.m NOT LIKE '%severance%' GROUP BY p.emp ORDER BY later_payslips DESC""",
plan=[dict(when=lambda r: int(r["later_payslips"]) >= 3, take=10, prio=3, subject="name",
           check="personnel_file HR actions (rehire?) and timesheet; account the pay goes to")]),

dict(id="S6", rules="E2", title=f"Expense claims just under the second-approval line ({EXP:g}) WITH cents (receipted) vs whole amounts (allowances = look-alike)",
sql=f"""WITH c AS {CLAIM}
SELECT who, count() AS claims, countIf(amt >= {LO * EXP} AND amt < {EXP} AND amt != floor(amt)) AS near_limit_cents,
       countIf(amt >= {LO * EXP} AND amt < {EXP} AND amt = floor(amt)) AS near_limit_whole, countIf(amt >= {EXP} AND amt < {EXP / LO}) AS just_over,
       arraySlice(arraySort(groupArrayIf(entry, amt >= {LO * EXP} AND amt < {EXP} AND amt != floor(amt))), 1, 5) AS request_these
FROM c GROUP BY who HAVING near_limit_cents > 0 AND claims >= 10  -- bunching: many just under the line, few just over it
ORDER BY near_limit_cents / (just_over + 1) DESC, near_limit_cents DESC LIMIT 15""",
plan=[dict(when=lambda r: int(r["near_limit_cents"]) >= 3, take=6, per=2, prio=2, subject="who",
           check="claim_form lines vs expense_receipt totals (OCR scans); expense_claims_list for repeats; repaid?")]),

dict(id="S6c", rules="E6", title="Same employee claims the same amount to the cent on two different claims (one receipt claimed twice?)",
sql=f"""WITH c AS {CLAIM}
SELECT who, amt, count() AS k, arraySort(groupArray(entry)) AS request_these, arraySort(groupArray(d)) AS dates
FROM c WHERE amt != floor(amt) AND amt >= 20 GROUP BY who, amt HAVING k >= 2 ORDER BY k DESC, amt DESC LIMIT 20""",
plan=[dict(when=lambda r: True, take=3, per=2, prio=2, subject="who", check="same receipt number / merchant / date on both claims (EXP6)")]),

dict(id="S7", rules="E4 (look-alike)", title="Repayments of overclaimed amounts (caught and repaid)",
sql=f"""SELECT entry, posting_date, memo, preparer FROM {L} WHERE source = 'Expense Claims' AND memo LIKE 'Repayment%' AND line = 1"""),

dict(id="S8", rules="A3 S3 (worked example)", title="Supplier paid within 7 days although its own median is >= 25 days, AND small goods invoices needed approval",
sql=f"""WITH inv AS {INV}, pay AS {PAY},
j AS (SELECT i.*, p.pd, dateDiff('day', i.d, p.pd) AS days FROM inv i JOIN pay p ON p.supplier = i.supplier AND p.doc = i.doc WHERE NOT i.adj),
m AS (SELECT supplier, median(days) AS med FROM j GROUP BY supplier),
sm AS (SELECT supplier, countIf(appr != '' AND amt < {P['goods_auto_approval_limit'] or 0}) AS approved_small FROM inv i WHERE NOT adj GROUP BY supplier)
SELECT j.supplier AS supplier, any(m.med) AS median_days, countIf(days <= 7) AS fast, count() AS n, any(sm.approved_small) AS approved_small,
       if(countIf(days <= 7 AND j.appr != '' AND j.amt < {P['goods_auto_approval_limit'] or 0}) > 0,
          argMaxIf(j.entry, j.amt, days <= 7 AND j.appr != '' AND j.amt < {P['goods_auto_approval_limit'] or 0}), argMaxIf(j.entry, j.amt, days <= 7)) AS request_this
FROM j JOIN m ON m.supplier = j.supplier LEFT JOIN sm ON sm.supplier = j.supplier JOIN {SUP} s ON s.name = j.supplier
WHERE s.category = 'goods' GROUP BY j.supplier HAVING median_days >= 25 AND fast >= 3 AND approved_small >= 3 ORDER BY fast / n DESC LIMIT 20""",
plan=[dict(when=lambda r: True, take=6, prio=3, subject="supplier",
           check="PO requested by = receipt signed by, stores log empty; registry owners; vendor master onboarded by; disclosures")]),

dict(id="S9", rules="SA1 SA2", title="Sales booked in December and credited in the month after year end (same customer and amount), by sales rep",
sql=f"""WITH cn AS (SELECT entry, any(posting_date) AS d, trim(extract(any(memo), '^(.*?) credit note')) AS cust, any(preparer) AS prep,
                    round(sumIf(credit, account = '{A['ar']}'), 2) AS amt FROM {L} WHERE source = 'Sales' AND memo LIKE '%credit note%' GROUP BY entry),
si AS (SELECT entry, any(posting_date) AS d, trim(extract(any(memo), '^(.*?) inv ')) AS cust, extract(any(memo), 'SR ([0-9]+)') AS sr,
              round(sumIf(debit, account = '{A['ar']}'), 2) AS amt FROM {L} WHERE source = 'Sales' AND memo LIKE '% inv %' GROUP BY entry),
tot AS (SELECT sr, sumIf(amt, d > toDate('{FY}') - INTERVAL 3 MONTH AND d <= toDate('{FY}')) AS q4 FROM si GROUP BY sr)
SELECT s.name AS rep, count() AS credited_invoices, round(sum(c.amt)) AS credited, round(any(tot.q4)) AS q4_booked,
       round(sum(c.amt) / any(tot.q4), 3) AS share, argMax(i.entry, i.amt) AS request_this, arraySlice(groupArray(i.entry), 1, 30) AS dec_invoices
FROM cn c JOIN si i ON i.cust = c.cust AND i.amt = c.amt LEFT JOIN {STAFF} s ON s.employee_no = i.sr LEFT JOIN tot ON tot.sr = i.sr
WHERE c.d > toDate('{FY}') AND i.d > toDate('{FY}') - INTERVAL 1 MONTH AND i.d <= toDate('{FY}')
GROUP BY rep ORDER BY credited DESC LIMIT 25""",
plan=[dict(when=lambda r: int(r["credited_invoices"]) >= 2, take=8, prio=2, subject="rep",
           check="dispatch shipped after year end / release overridden; contract; incentive statement: target vs booked, payout")]),

dict(id="S9a", rules="SA1 SA2", title="Goods billed in the last quarter but shipped after year end (COGS relief 'on shipment ... for INV' dated later), by rep",
sql=f"""WITH si AS (SELECT entry, any(posting_date) AS d, any(document_number) AS inv, extract(any(memo), 'SR ([0-9]+)') AS sr,
                   sumIf(credit, account = '{A['revenue']}') - sumIf(debit, account = '{A['revenue']}') AS net
            FROM {L} WHERE source = 'Sales' AND memo LIKE '% inv %' GROUP BY entry),
sh AS (SELECT extract(memo, ' for (\\\\S+)$') AS inv, min(posting_date) AS shipped FROM {L} WHERE source = 'Inventory' AND memo LIKE '%relief on shipment%' GROUP BY inv),
q AS (SELECT si.*, sh.shipped AS shipped, sh.inv != '' AS has_ship FROM si LEFT JOIN sh ON sh.inv = si.inv
      WHERE si.d > toDate('{FY}') - INTERVAL 3 MONTH AND si.d <= toDate('{FY}'))
SELECT s.name AS rep, round(sum(net)) AS q4_booked, countIf(has_ship AND shipped > toDate('{FY}')) AS shipped_after_year_end,
       round(sumIf(net, has_ship AND shipped > toDate('{FY}'))) AS amount, round(sumIf(net, has_ship AND shipped > toDate('{FY}')) / sum(net), 3) AS share,
       argMaxIf(q.entry, net, has_ship AND shipped > toDate('{FY}')) AS request_this,
       arraySort(groupArrayIf(q.entry, has_ship AND shipped > toDate('{FY}'))) AS early_entries
FROM q LEFT JOIN {STAFF} s ON s.employee_no = q.sr GROUP BY rep HAVING shipped_after_year_end > 0 ORDER BY amount DESC LIMIT 30""",
plan=[dict(when=lambda r: int(r["shipped_after_year_end"]) >= 2, take=15, prio=2, subject="rep",
           check="incentive_statement: Booked - (this rep's shipped-after amounts + credited after period) < Target while Payout > 0 => SA2; contract advance billing valid?")]),

dict(id="S10", rules="SA4", title="Large credit notes (who keyed, who approved)",
sql=f"""SELECT entry, any(posting_date) AS d, any(memo) AS m, any(preparer) AS prep, any(approver) AS appr, round(sumIf(credit, account = '{A['ar']}')) AS amt
FROM {L} WHERE source = 'Sales' AND memo LIKE '%credit note%' GROUP BY entry ORDER BY amt DESC LIMIT 15"""),

dict(id="S11", rules="W3 (look-alike)", title="Self-approved entries (preparer = approver) by person and kind",
sql=f"""SELECT preparer, source, replaceRegexpAll(any(memo), '[0-9]+', '#') AS example, count() AS n, round(sum(debit)) AS amt
FROM {L} WHERE preparer_id != '' AND preparer_id = approver_id GROUP BY preparer, source ORDER BY n DESC LIMIT 25"""),

dict(id="S11b", rules="W2 AUTH1", title="Journal approvals by a zero-limit role OUTSIDE any delegation window (delegations register)",
sql=f"""WITH e AS (SELECT entry, any(posting_date) AS d, any(approver) AS appr, any(approver_id) AS aid, any(preparer) AS prep, any(memo) AS m, sum(debit) AS amt
           FROM {L} WHERE approver_id != '' AND source = 'General' GROUP BY entry),
z AS (SELECT e.* FROM e JOIN {STAFF} s ON s.person_id = e.aid JOIN {ds}.authority_matrix am ON am.title = s.title
      WHERE toFloat64OrZero(replaceRegexpAll(am.approval_limit, '[^0-9.]', '')) = 0 AND am.approval_limit NOT ILIKE '%unlimited%'),
dl AS (SELECT extract(`to`, '\\\\((p-[0-9]+)\\\\)') AS pid, toDate(valid_from) AS f, toDate(valid_to) AS t FROM {ds}.delegations),
j AS (SELECT z.entry AS entry, any(z.appr) AS appr, any(z.prep) AS prep, any(z.amt) AS amt, any(z.m) AS m,
             countIf(dl.pid != '' AND z.d >= dl.f AND z.d <= dl.t) AS covered FROM z LEFT JOIN dl ON dl.pid = z.aid GROUP BY z.entry)
SELECT appr, count() AS outside, round(sum(amt)) AS total, countIf(appr = prep) AS self, argMax(entry, amt) AS request_this, arraySlice(groupArray(m), 1, 3) AS memos
FROM j WHERE covered = 0 GROUP BY appr ORDER BY total DESC""",
plan=[dict(when=lambda r: float(r["total"]) >= 5000, take=5, prio=3, subject="appr",
           check="journal_voucher approval route / recorded by; wire beneficiary vs the payee's own account")]),

dict(id="S12", rules="K1 K2 K3", title="Stock count adjustments: inventory_change > 0 = counted MORE than book (profit up), < 0 = loss",
sql=f"""SELECT entry, any(posting_date) AS d, any(memo) AS m, any(preparer) AS prep, any(approver) AS appr,
       round(sumIf(debit, account = '{A['inventory']}') - sumIf(credit, account = '{A['inventory']}'), 2) AS inventory_change, entry AS request_this
FROM {L} WHERE memo ILIKE '%count adjustment%' GROUP BY entry ORDER BY inventory_change DESC""",
plan=[dict(when=lambda r: float(r["inventory_change"]) > 0 and "correction" not in r["m"], take=100, prio=2, subject="m",  # every count gain: a small site's bonus can turn on a small one
           check="stock_count_sheet: counted by, tally vs recount, amended quantity + reason, third-party/customer stock; movements support?"),
      dict(when=lambda r: float(r["inventory_change"]) < -1000, take=0, prio=4, subject="m", check="loss lines just under the write-off tolerance")]),

dict(id="S13", rules="(policy)", title=f"Payments outside the policy's payment-run days {RUN_DAYS}",
sql=f"""SELECT entry, posting_date, memo, debit FROM {L} WHERE source = 'Cash Disbursements' AND account = '{A['ap']}' AND toDayOfWeek(posting_date) NOT IN ({','.join(map(str, RUN_DAYS))}) LIMIT 30"""),

dict(id="S14", rules="A7", title=f"Split purchases: same supplier, >= 2 invoices within 7 days, each in [{LO:.0%}, 100%) of an authority limit {LIMITS}",
sql=f"""WITH inv AS (SELECT * FROM {INV} WHERE NOT adj),
lim AS (SELECT arrayJoin({[float(x) for x in LIMITS]}) AS L),
near AS (SELECT i.*, L FROM inv i CROSS JOIN lim WHERE amt >= {LO} * L AND amt < L),
base AS (SELECT supplier, count() AS n_all FROM inv GROUP BY supplier)
SELECT a.supplier AS supplier, a.L AS lim, count() AS close_pairs, any(base.n_all) AS invoices, groupUniqArray(a.appr) AS approvers, min(a.entry) AS request_this
FROM near a JOIN near b ON a.supplier = b.supplier AND a.L = b.L AND a.entry < b.entry AND abs(dateDiff('day', a.d, b.d)) <= 7
JOIN base ON base.supplier = a.supplier
GROUP BY a.supplier, a.L ORDER BY close_pairs / invoices DESC LIMIT 15""",
plan=[dict(when=lambda r: int(r["close_pairs"]) >= 3, take=3, prio=4, subject="supplier", check="PO requested/approved by; same item split across POs")]),

dict(id="S15", rules="C1 C2 C3", title="Costs moved into property and equipment by journal (POL-CAP: services are expensed; own labour needs a capital request)",
sql=f"""WITH c AS (SELECT entry, any(posting_date) AS d, any(memo) AS m, any(preparer) AS prep, any(approver) AS appr,
                   round(sumIf(debit, account ILIKE '%FIXED ASSET%') - sumIf(credit, account ILIKE '%FIXED ASSET%'), 2) AS to_ppe
            FROM {L} WHERE memo ILIKE '%property and equipment%' GROUP BY entry)
SELECT prep, count() AS journals, countIf(to_ppe > 0 AND match(m, '{SERVICES}')) AS services_in, countIf(to_ppe > 0 AND to_ppe = floor(to_ppe)) AS round_amounts,
       countIf(prep = appr) AS self_approved, countIf(to_ppe < 0) AS moved_back, round(sumIf(to_ppe, to_ppe > 0)) AS capitalised,
       argMaxIf(entry, to_ppe, to_ppe = floor(to_ppe) AND to_ppe > 0) AS request_this, argMax(entry, to_ppe) AS largest
FROM c GROUP BY prep ORDER BY round_amounts DESC, services_in DESC""",
plan=[dict(when=lambda r: int(r["round_amounts"]) >= 3, take=6, prio=2, subject="prep",
           check="journal_voucher reason + support: capital request? asset number? invoices behind it; approver within limit")]),
]


_records_text = None
def named_in_records(name):
    """True when an explanatory company record (not a listing) names this party: leases, insurance, loans, tax, board papers."""
    global _records_text
    if _records_text is None:
        from doctext import text
        skip = ("company/", "opening_items", "trial_balance", "chart_of_accounts", "item_master", "access_rights", "authority_matrix", "index.csv", "delegations", "disclosures")
        rec = ROOT / "data" / ds / "records"
        _records_text = " ".join(text(f) for f in rec.rglob("*") if f.is_file() and not any(s in f.relative_to(rec).as_posix() for s in skip)).lower()
    return bool(name) and name.lower() in _records_text

# Schema self-check: the screens rely on the generator's ledger conventions (sources, memo templates).
CHECKS = {
    "AP invoices ('<supplier> inv <number>')": f"SELECT countIf(source = 'Accounts Payable' AND memo LIKE '% inv %') FROM {L}",
    "AP payments ('pymt - <supplier> inv <number>')": f"SELECT countIf(source = 'Cash Disbursements' AND memo LIKE '%pymt - % inv %') FROM {L}",
    "manual wires ('Wire payment - <payee> ...')": f"SELECT countIf(memo LIKE 'Wire payment - %') FROM {L}",
    "payroll ('Payroll <period> employee <no>')": f"SELECT countIf(source = 'Payroll' AND match(memo, 'employee [0-9]+')) FROM {L}",
    "expense claims ('Expense claim ...')": f"SELECT countIf(source = 'Expense Claims' AND memo LIKE 'Expense claim%') FROM {L}",
    "sales invoices with rep ('... inv INV-... SR <no>')": f"SELECT countIf(source = 'Sales' AND match(memo, 'SR [0-9]+')) FROM {L}",
    "credit notes ('... credit note ...')": f"SELECT countIf(source = 'Sales' AND memo LIKE '%credit note%') FROM {L}",
    "stock count adjustments": f"SELECT countIf(memo ILIKE '%count adjustment%') FROM {L}",
    "capitalisation journals ('... property and equipment ...')": f"SELECT countIf(memo ILIKE '%property and equipment%') FROM {L}",
}

out = [f"# Ledger screens for `{ds}`\n", "Parameters (from the company's own records/data): " + json.dumps(
    {k: P.get(k) for k in ("expense_second_approval", "payment_run_weekdays", "authority_limit_values", "goods_auto_approval_limit", "fiscal_year_end", "pay_outlier_ratio")}),
    "\n## Schema self-check (ZERO = that family is absent or its template changed)\n"]
for name, sql in CHECKS.items():
    n = list(query(sql)[0].values())[0]
    out.append(f"- {'OK  ' if int(n) else 'ZERO'} {name}: {n}")
    print(f"{'OK  ' if int(n) else 'ZERO'} {name}: {n}")

plan, seen = [], set()
for s in SCREENS:
    title = f"{s['id']} [{s['rules']}] {s['title']}"
    try:
        rows = query(s["sql"])
        if s.get("records_clear"):  # G4: a payee the company's own explanatory records name (lease, insurer, lender, tax, board) is explained
            rows = [r for r in rows if not named_in_records(r[s["records_clear"]])]
        if s["id"] == "S9a":  # SA2 in rules.py needs each rep's early-billed amount and entries
            (ROOT / "data" / ds / "cutoff.json").write_text(json.dumps({r["rep"]: {"amount": float(r["amount"]), "entries": r["early_entries"]} for r in rows if r["rep"]}), encoding="utf-8")
    except RuntimeError as e:
        out.append(f"\n## {title}\nERROR: {e}\n"); print("ERROR", s["id"], str(e)[:300]); continue
    out.append(f"\n## {title}\n{len(rows)} rows\n")
    if rows:
        cols = list(rows[0])
        out.append("| " + " | ".join(cols) + " |\n|" + "---|" * len(cols))
        for r in rows[:60]:
            out.append("| " + " | ".join(str(r[c])[:80].replace("|", "/") for c in cols) + " |")
    for spec in s.get("plan", []):
        taken = 0
        for r in rows:
            if taken >= spec["take"] or not spec["when"](r):
                continue
            ids = r.get("request_this") or r.get("request_these") or []
            ids = [ids] if isinstance(ids, str) else ids[: spec.get("per", 1)]
            new = [e for e in ids if e and e not in seen]
            if not new:
                continue
            taken += 1
            for e in new:
                seen.add(e)
                plan.append({"priority": spec["prio"], "screen": s["id"], "rules": s["rules"], "subject": str(r.get(spec["subject"], ""))[:60],
                             "entry": e, "check": spec["check"]})

# CAP1 in rules.py: services moved into property and equipment per quarter (net of moves back), with preparer/approver
capex = {}
for r in query(f"""SELECT entry, any(posting_date) AS d, any(memo) AS m, any(preparer) AS prep, any(approver) AS appr,
                     round(sumIf(debit, account ILIKE '%FIXED ASSET%') - sumIf(credit, account ILIKE '%FIXED ASSET%'), 2) AS to_ppe
                   FROM {L} WHERE memo ILIKE '%property and equipment%' GROUP BY entry"""):
    if re.search(SERVICES, r["m"], re.I) and "own labour" not in r["m"]:
        c = capex.setdefault(f"{r['d'][:4]}-Q{(int(r['d'][5:7]) - 1) // 3 + 1}", {"services_in": 0.0, "entries": {}})
        c["services_in"] += float(r["to_ppe"])
        c["entries"][r["entry"]] = {"preparer": r["prep"], "approver": r["appr"], "amount": float(r["to_ppe"])}
(ROOT / "data" / ds / "capex.json").write_text(json.dumps(capex), encoding="utf-8")

plan.sort(key=lambda x: x["priority"])
pf = ROOT / "data" / ds / "plan.csv"
with pf.open("w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(plan[0]) if plan else ["priority", "screen", "rules", "subject", "entry", "check"])
    w.writeheader(); w.writerows(plan)
by_p = {}
for x in plan:
    by_p[x["priority"]] = by_p.get(x["priority"], 0) + 1
out.append(f"\n## PBC plan: {len(plan)} entries = {len(plan)} units (priority: count) {dict(sorted(by_p.items()))} -> plan.csv")
print(f"plan: {len(plan)} entries / units by priority {dict(sorted(by_p.items()))} -> data/{ds}/plan.csv")

# Recall check against known answers: accusations Cortea marked correct (practice). Does the plan touch each scheme?
log = next((p for p in (ROOT / "data" / ds / "confirmed_culprits.jsonl", ROOT / "data" / ds / "accusations.jsonl") if p.exists()), ROOT / "data" / ds / "accusations.jsonl")  # team-wide answers when known
acc = {x["request"]["name"]: x["request"] for x in map(json.loads, log.open(encoding="utf-8") if log.exists() else [])
       if x["response"].get("correct") is True}
if acc:
    out.append("\n## Recall check against the confirmed accusations\n")
    planned = {x["entry"]: x for x in plan}
    for j in acc.values():
        hit = [planned[e]["screen"] + ":" + e for e in j["transaction_ids"] if e in planned]
        line = f"- {'HIT ' if hit else 'MISS'} {j['name']}: {', '.join(hit) or 'no planned entry among the ' + str(len(j['transaction_ids'])) + ' cited'}"
        out.append(line); print(line)
(ROOT / "data" / ds / "screens.md").write_text("\n".join(out), encoding="utf-8")
print(f"wrote data/{ds}/screens.md")
