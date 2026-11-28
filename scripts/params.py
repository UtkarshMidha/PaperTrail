"""Company parameters derived from the dataset itself (records + ledger) -- nothing hard-coded per company.

Usage: python scripts/params.py <practice|final>      (prints JSON; screens.py / plan.py import load())

Every threshold a rule needs is read from the company's own records (policies, authority matrix) or inferred
from the ledger, so the same rules run unchanged on a different company of a different size.
"""
import csv, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))


def _table(path):
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    start = next((i for i, l in enumerate(lines) if not l.strip()), -1) + 1
    return list(csv.DictReader(lines[start:]))


def _money(s):
    return float(re.sub(r"[^\d.]", "", s)) if s and re.search(r"\d", s) else None


def _policy_texts(rec):
    from doctext import text
    out = []
    for f in sorted(rec.rglob("*")):
        if f.suffix.lower() in (".html", ".htm", ".pdf") and ("polic" in f.as_posix().lower()):
            try:
                out.append(" ".join(text(f).split()))
            except Exception:
                pass
    return " || ".join(out)


def load(ds):
    rec = ROOT / "data" / ds / "records"
    p = {"dataset": ds}
    pol = _policy_texts(rec)
    m = re.search(r"Second approval from \|? ?(?:USD|EUR|GBP|€|\$)? ?([\d,.]+)", pol)
    p["expense_second_approval"] = _money(m.group(1)) if m else None
    m = re.search(r"Receipt required from \|? ?(?:USD|EUR|GBP|€|\$)? ?([\d,.]+)", pol)
    p["expense_receipt_required"] = _money(m.group(1)) if m else None
    m = re.search(r"Payment runs \|? ?([A-Za-z ,]+?)(?: \|\||  | Payroll| Duplicate|$)", pol)
    days = {"monday": 1, "tuesday": 2, "wednesday": 3, "thursday": 4, "friday": 5, "saturday": 6, "sunday": 7}
    p["payment_run_weekdays"] = sorted({v for k, v in days.items() if m and k in m.group(1).lower()}) or None
    # authority matrix: title -> limit (Unlimited -> None)
    am = rec / "authority_matrix" / "all.csv"
    if not am.exists():
        am = next(iter(rec.rglob("*authority*.csv")), None)
    lim = {}
    if am and am.exists():
        for r in _table(am):
            v = r.get("Approval limit", "")
            lim[r.get("Title", "")] = None if "unlimit" in v.lower() else _money(v)
    p["authority_limits"] = lim
    p["authority_limit_values"] = sorted({v for v in lim.values() if v})
    # from the ledger (ClickHouse): goods auto-approval line, fiscal year end, title pay medians
    try:
        from ch import query
        r = query(f"""
            WITH inv AS (SELECT entry, any(approver) AS appr, trim(extract(any(memo), '^(?:.* - )?(.*?) inv ')) AS supplier,
                                sumIf(credit, account LIKE '%AP 001%') - sumIf(debit, account LIKE '%AP 001%') AS amt
                         FROM {ds}.ledger WHERE source = 'Accounts Payable' AND position(memo, ' - ') = 0 GROUP BY entry)
            SELECT max(amt) AS unapproved_max FROM inv i JOIN {ds}.company_supplier_list s ON s.name = i.supplier
            WHERE i.appr = '' AND s.category = 'goods'""")
        mx = float(r[0]["unapproved_max"] or 0)
        # round up to the next 'nice' limit (e.g. 24,947.72 -> 25,000)
        nice = [1000, 2000, 2500, 5000, 10000, 15000, 20000, 25000, 30000, 50000, 75000, 100000, 250000]
        p["goods_auto_approval_limit"] = next((n for n in nice if n >= mx), mx) if mx else None
        # control accounts by role, weighted by amount (line counts pick tax lines): AP/cash/wages/revenue/AR/inventory
        roles = {"ap": ("Accounts Payable", "credit"), "cash": ("Cash Disbursements", "credit"), "wages": ("Payroll", "debit"),
                 "revenue": ("Sales", "credit"), "ar": ("Sales", "debit"), "inventory": ("Inventory", "credit")}
        p["acct"] = {k: query(f"SELECT argMax(account, s) AS a FROM (SELECT account, sum({side}) AS s FROM {ds}.ledger "
                              f"WHERE source = '{src}' GROUP BY account)")[0]["a"] for k, (src, side) in roles.items()}
        r = query(f"SELECT min(posting_date) AS lo, max(posting_date) AS hi FROM {ds}.ledger")
        p["ledger_from"], p["ledger_to"] = r[0]["lo"], r[0]["hi"]
        r = query(f"SELECT toString(toStartOfMonth(min(posting_date)) + INTERVAL 12 MONTH - INTERVAL 1 DAY) AS fy FROM {ds}.ledger")
        p["fiscal_year_end"] = r[0]["fy"]
    except Exception as e:  # ClickHouse not reachable: screens fall back to defaults
        p["ledger_error"] = str(e)[:200]
    # defaults used when a policy is silent (documented in RULES.md)
    p.setdefault("pay_outlier_ratio", 1.3)
    p["near_limit_band"] = 0.10  # "just under a limit" = within 10 % below it
    return p


if __name__ == "__main__":
    print(json.dumps(load(sys.argv[1]), indent=1, default=str))
