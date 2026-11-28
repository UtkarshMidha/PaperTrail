"""Free ledger screens (no PBC units). Writes a leads report to data/<ds>/screens.md.

Usage: python scripts/screens.py <practice|final>
Every screen is a lead list, not proof: see PLAYBOOK.md for what to request next and how to clear look-alikes.
"""
import sys
from pathlib import Path
from ch import query

ds = sys.argv[1]
ROOT = Path(__file__).resolve().parent.parent
L = f"{ds}.ledger"
STAFF = f"{ds}.company_staff_directory"
SUP = f"{ds}.company_supplier_list"
INV = f"""(SELECT entry, any(posting_date) AS d, any(document_number) AS doc, any(preparer) AS prep, any(approver) AS appr,
               trim(extract(any(memo), '^(?:.* - )?(.*?) inv ')) AS supplier, position(any(memo), ' - ') > 0 AS adjustment,
               round(sumIf(credit, account LIKE '%AP 001%') - sumIf(debit, account LIKE '%AP 001%'), 2) AS amt
        FROM {L} WHERE source = 'Accounts Payable' GROUP BY entry)"""
PAY = f"""(SELECT entry AS pay_entry, any(posting_date) AS pd, trim(extract(any(memo), 'pymt - (.*?) inv ')) AS supplier,
               trim(extract(any(memo), ' inv (.*)$')) AS doc FROM {L} WHERE source = 'Cash Disbursements' GROUP BY entry)"""

SCREENS = {
"S1 Duplicate invoices paid twice (same supplier + amount, request the LATER entry: voucher shows who overrode the duplicate check)": f"""
WITH inv AS {INV}, pay AS {PAY},
j AS (SELECT i.*, p.pay_entry FROM inv i LEFT JOIN pay p ON p.supplier = i.supplier AND p.doc = i.doc WHERE NOT i.adjustment AND i.amt > 0)
SELECT supplier, amt, count() AS n, countIf(pay_entry != '') AS paid, groupArray(doc) AS invoices, argMax(entry, d) AS request_this,
       groupUniqArray(prep) AS keyed_by, groupArray(d) AS dates
FROM j GROUP BY supplier, amt HAVING n >= 2 AND paid >= 2 AND n <= 3 ORDER BY supplier, amt""",

"S1b Goods invoices below the auto-approval line that still needed an approver (no stores match or duplicate flag) - request one per supplier": f"""
WITH inv AS {INV},
auto AS (SELECT max(amt) AS lim FROM inv WHERE appr = '' AND NOT adjustment)
SELECT i.supplier, countIf(i.appr != '' AND i.amt < (SELECT lim FROM auto) AND NOT i.adjustment) AS approved_small, count() AS n,
       arraySlice(groupArrayIf(i.entry, i.appr != '' AND i.amt < (SELECT lim FROM auto) AND NOT i.adjustment), 1, 3) AS request_these
FROM inv i JOIN {SUP} s ON s.name = i.supplier WHERE s.category = 'goods'
GROUP BY i.supplier HAVING approved_small > 0 ORDER BY approved_small DESC LIMIT 20""",

"S2 Voided/adjusted AP entries per supplier (look-alike: duplicates caught and voided)": f"""
SELECT trim(extract(memo, '- (.*?) inv ')) AS supplier, extract(memo, '^(.*?) - ') AS kind, count() AS n, groupUniqArray(preparer) AS by
FROM {L} WHERE source = 'Accounts Payable' AND line = 1 AND position(memo, ' - ') > 0 GROUP BY supplier, kind ORDER BY n DESC""",

"S3 Manual wire payees outside the supplier list (request ONE wire per payee; payee_setup shows address keyed + who keyed it)": f"""
WITH w AS (SELECT entry, any(posting_date) AS d, any(memo) AS m, any(preparer) AS prep, any(approver) AS appr, sumIf(credit, account LIKE '%CASH%') AS amt
           FROM {L} WHERE source IN ('General','Property','Treasury') AND memo LIKE 'Wire payment - %' GROUP BY entry)
SELECT trim(extract(m, 'Wire payment - (.*?) (?:settlement|membership|per agreement|rent|service fee|monthly retainer|relocation|premium|sales tax|payroll)')) AS payee,
       count() AS n, round(sum(amt)) AS total, groupUniqArray(prep) AS preparers, groupUniqArray(appr) AS approvers, countIf(prep = appr) AS self_appr,
       min(entry) AS request_this
FROM w GROUP BY payee HAVING payee NOT IN (SELECT name FROM {SUP}) AND payee NOT LIKE '%Department of Revenue%' AND payee NOT LIKE '%Tax Deposit%'
ORDER BY (length(preparers) = 1) DESC, n DESC, total DESC""",

"S4 Payroll: pay far above the job title's median (ghost employees were 2.5x and 1.7x; next was 1.25x)": f"""
WITH p AS (SELECT entry, extract(any(memo), 'employee ([0-9]+)') AS emp, extract(any(memo), 'Payroll ([0-9-]+)') AS period, any(memo) AS m,
                  sumIf(debit, account LIKE '%WAGES%') AS gross FROM {L} WHERE source = 'Payroll' GROUP BY entry),
e AS (SELECT p.emp AS emp, any(s.name) AS name, any(s.title) AS title, median(gross) AS g, min(period) AS first, count() AS n, argMin(entry, period) AS first_entry
      FROM p JOIN {STAFF} s ON s.employee_no = p.emp WHERE m NOT LIKE '%final pay%' AND m NOT LIKE '%severance%' GROUP BY p.emp),
t AS (SELECT title, median(g) AS tm, count() AS k FROM e GROUP BY title)
SELECT e.name, e.title, round(e.g) AS monthly_gross, round(t.tm) AS title_median, round(e.g / t.tm, 2) AS ratio, e.first, e.n AS payslips, e.first_entry AS request_this
FROM e JOIN t ON t.title = e.title WHERE t.k >= 5 AND e.g / t.tm >= 1.3 ORDER BY ratio DESC""",

"S5 Payroll after a 'final pay' (look-alike check: rehire / resignation withdrawn have HR actions and timesheet hours)": f"""
WITH p AS (SELECT entry, extract(any(memo), 'employee ([0-9]+)') AS emp, extract(any(memo), 'Payroll ([0-9-]+)') AS period, any(memo) AS m FROM {L} WHERE source = 'Payroll' GROUP BY entry),
f AS (SELECT emp, min(period) AS fp FROM p WHERE m LIKE '%final pay%' GROUP BY emp)
SELECT p.emp, any(s.name) AS name, any(f.fp) AS final_pay, groupArray(p.period) AS later, min(p.entry) AS request_this
FROM p JOIN f ON f.emp = p.emp LEFT JOIN {STAFF} s ON s.employee_no = p.emp WHERE p.period > f.fp AND p.m NOT LIKE '%severance%' GROUP BY p.emp""",

"S6 Expense claimants: volume, near-threshold, same-day (Dunman = look-alike: near-500 daily allowances were NOT the fraud)": f"""
WITH c AS (SELECT entry, any(posting_date) AS d, any(preparer) AS who, sumIf(credit, account LIKE '%CASH%') - sumIf(debit, account LIKE '%CASH%') AS amt
           FROM {L} WHERE source = 'Expense Claims' AND memo LIKE 'Expense claim%' GROUP BY entry)
SELECT who, count() AS n, round(sum(amt)) AS total, countIf(amt >= 450 AND amt < 500) AS near500, countIf(amt >= 55 AND amt < 60) AS near60,
       countIf(amt >= 500) AS over500, min(entry) AS request_this FROM c GROUP BY who ORDER BY n DESC LIMIT 15""",

"S6b Expense claims just under the second-approval line WITH CENTS (receipted; overclaim candidates) vs whole-dollar (allowances = look-alike)": f"""
WITH c AS (SELECT entry, any(preparer) AS who, sumIf(credit, account LIKE '%CASH%') - sumIf(debit, account LIKE '%CASH%') AS amt
           FROM {L} WHERE source = 'Expense Claims' AND memo LIKE 'Expense claim%' GROUP BY entry),
lim AS (SELECT quantileExact(0.99)(amt) AS hi FROM c)
SELECT who, count() AS claims, countIf(amt >= 450 AND amt < 500 AND amt != floor(amt)) AS near_limit_cents,
       countIf(amt >= 450 AND amt < 500 AND amt = floor(amt)) AS near_limit_whole,
       arraySlice(groupArrayIf(entry, amt >= 450 AND amt < 500 AND amt != floor(amt)), 1, 5) AS request_these
FROM c GROUP BY who HAVING near_limit_cents > 0 ORDER BY near_limit_cents DESC LIMIT 10""",

"S7 Expense repayments of overclaims (look-alike: caught and repaid)": f"""
SELECT entry, posting_date, memo, preparer FROM {L} WHERE source = 'Expense Claims' AND memo LIKE 'Repayment%' AND line = 1""",

"S8 Invoices paid much faster than the supplier's own median (<=7 days vs median >=25)": f"""
WITH inv AS {INV}, pay AS {PAY},
j AS (SELECT i.*, p.pd, dateDiff('day', i.d, p.pd) AS days FROM inv i JOIN pay p ON p.supplier = i.supplier AND p.doc = i.doc WHERE NOT i.adjustment),
m AS (SELECT supplier, median(days) AS med FROM j GROUP BY supplier)
SELECT j.supplier, any(m.med) AS median_days, countIf(days <= 7) AS fast, count() AS n, groupArrayIf(j.entry, days <= 7) AS fast_entries
FROM j JOIN m ON m.supplier = j.supplier GROUP BY j.supplier HAVING median_days >= 25 AND fast >= 2 ORDER BY fast DESC""",

"S9 Sales: rep Q4 booked revenue (= incentive 'Booked'); request one sales entry per rep to get target/payout": f"""
WITH lim AS (SELECT toStartOfMonth(min(posting_date)) + INTERVAL 12 MONTH - INTERVAL 1 DAY AS fy_end FROM {L}),
inv AS (SELECT entry, any(posting_date) AS pd, extract(any(memo), 'SR ([0-9]+)') AS sr,
               sumIf(credit, account LIKE '%REVENUE%') - sumIf(debit, account LIKE '%REVENUE%') AS net
        FROM {L} WHERE source = 'Sales' AND memo LIKE '% inv INV-%' GROUP BY entry)
SELECT s.name AS rep, round(sumIf(net, pd > (SELECT fy_end FROM lim) - INTERVAL 3 MONTH AND pd <= (SELECT fy_end FROM lim))) AS q4_booked,
       argMax(inv.entry, pd) AS request_this FROM inv LEFT JOIN {STAFF} s ON s.employee_no = inv.sr GROUP BY rep ORDER BY q4_booked DESC""",

"S10 Large credit notes (who keyed, who approved)": f"""
SELECT entry, any(posting_date) AS d, any(memo) AS m, any(preparer) AS prep, any(approver) AS appr, round(sumIf(credit, account LIKE '%AR 001%')) AS amt
FROM {L} WHERE source = 'Sales' AND memo LIKE '%credit note%' GROUP BY entry HAVING amt > 25000 ORDER BY amt DESC LIMIT 20""",

"S11 Self-approved entries (preparer = approver) by person and kind": f"""
SELECT preparer, source, replaceRegexpAll(any(memo), '[0-9]+', '#') AS example, count() AS n, round(sum(debit)) AS amt
FROM {L} WHERE preparer_id != '' AND preparer_id = approver_id GROUP BY preparer, source ORDER BY n DESC""",

"S12 Stock count adjustments by counter site (count sheets name the counter)": f"""
SELECT entry, any(posting_date) AS d, any(memo) AS m, any(preparer) AS prep, round(sumIf(debit, account LIKE '%INVENTORY ADJ%') - sumIf(credit, account LIKE '%INVENTORY ADJ%'), 2) AS loss
FROM {L} WHERE source = 'Inventory' AND preparer != 'SYSTEM' GROUP BY entry ORDER BY loss DESC LIMIT 15""",

"S13 Payments outside the Tue/Thu payment runs": f"""
SELECT entry, posting_date, memo, debit FROM {L} WHERE source = 'Cash Disbursements' AND account LIKE '%AP 001%' AND toDayOfWeek(posting_date) NOT IN (2, 4) LIMIT 30""",
}

# Schema self-check: the screens rely on this generator's ledger conventions (source names, memo templates, account
# names). If the final dataset changes them, a screen silently returns nothing -- so count each pattern first.
CHECKS = {
    "AP invoices ('<supplier> inv <number>')": f"SELECT countIf(source = 'Accounts Payable' AND memo LIKE '% inv %') FROM {L}",
    "AP payments ('pymt - <supplier> inv <number>')": f"SELECT countIf(source = 'Cash Disbursements' AND memo LIKE '%pymt - % inv %') FROM {L}",
    "AP control account ('%AP 001%')": f"SELECT countIf(account LIKE '%AP 001%') FROM {L}",
    "manual wires ('Wire payment - <payee> ...')": f"SELECT countIf(memo LIKE 'Wire payment - %') FROM {L}",
    "payroll ('Payroll <period> employee <no>')": f"SELECT countIf(source = 'Payroll' AND match(memo, 'employee [0-9]+')) FROM {L}",
    "wages account ('%WAGES%')": f"SELECT countIf(account LIKE '%WAGES%') FROM {L}",
    "expense claims ('Expense claim ...')": f"SELECT countIf(source = 'Expense Claims' AND memo LIKE 'Expense claim%') FROM {L}",
    "sales invoices with rep ('... inv INV-... SR <no>')": f"SELECT countIf(source = 'Sales' AND match(memo, 'SR [0-9]+')) FROM {L}",
    "revenue accounts ('%REVENUE%')": f"SELECT countIf(account LIKE '%REVENUE%') FROM {L}",
}
out = [f"# Ledger screens for `{ds}`\n", "## Schema self-check (0 = this screen family needs adapting)\n"]
for name, sql in CHECKS.items():
    n = list(query(sql)[0].values())[0]
    out.append(f"- {'OK ' if int(n) else 'ZERO'} {name}: {n}")
    print(f"{'OK  ' if int(n) else 'ZERO'} {name}: {n}")
for title, sql in SCREENS.items():
    try:
        rows = query(sql)
    except RuntimeError as e:
        out.append(f"\n## {title}\nERROR: {e}\n"); continue
    out.append(f"\n## {title}\n{len(rows)} rows\n")
    if rows:
        cols = list(rows[0])
        out.append("| " + " | ".join(cols) + " |\n|" + "---|" * len(cols))
        for r in rows[:60]:
            out.append("| " + " | ".join(str(r[c])[:80].replace("|", "/") for c in cols) + " |")
(ROOT / "data" / ds / "screens.md").write_text("\n".join(out), encoding="utf-8")
print(f"wrote data/{ds}/screens.md")
