"""Why each rule exists: the audit standard behind every rule family, looked up once with Tavily -> data/standards.json.

Usage: python scripts/standards.py          (needs TAVILY_API_KEY in .env; costs no PBC units)
Shown next to each finding in the UI. Explanation only: it never feeds a verdict.
"""
import json, sys, urllib.error, urllib.request
from pathlib import Path
from llm import env

ROOT = Path(__file__).resolve().parent.parent
FAMILIES = {
    "P payroll ghosts": "ISA 240 fictitious employees payroll fraud audit procedures ghost employee",
    "W payees and approvals": "ISA 240 journal entries approval override management fraud payments to fictitious vendor",
    "S supplier links": "ISA 550 related parties undisclosed related party transactions auditor responsibilities",
    "A purchase-to-pay": "duplicate payment vendor bank account change fraud audit procedures ISA 240",
    "E expenses": "expense reimbursement fraud overstated receipts audit procedures",
    "SA sales cut-off": "ISA 240 presumed risk revenue recognition cut-off ISA 560 subsequent events credit notes after year end",
    "K stock counts": "ISA 501 attendance at physical inventory counting audit evidence",
    "C capitalisation": "IAS 16 capitalisation criteria expenses recorded as assets fraud ISA 240 journal entry testing",
    "AUTH authority": "segregation of duties ISO 27001 Annex A 5.3 access control GoBD traceability of bookkeeping changes",
}


TRUSTED = ["iaasb.org", "ifac.org", "iasplus.com", "viewpoint.pwc.com", "pwc.com", "kpmg.com", "deloitte.com", "ey.com", "idw.de",
           "wpk.de", "bundesfinanzministerium.de", "iso.org", "acfe.com", "icaew.com", "accaglobal.com", "frc.org.uk", "cssf.lu", "ibr-ire.be"]


def search(query):  # standard-setters, regulators and audit firms only: the UI shows these to judges
    body = json.dumps({"query": query, "search_depth": "basic", "max_results": 3, "include_answer": True, "include_domains": TRUSTED}).encode()
    req = urllib.request.Request("https://api.tavily.com/search", body,
                                 {"Content-Type": "application/json", "Authorization": f"Bearer {env('TAVILY_API_KEY')}"})
    with urllib.request.urlopen(req, timeout=60) as r:
        j = json.loads(r.read())
    return {"query": query, "answer": j.get("answer", ""),
            "sources": [{"title": x.get("title", ""), "url": x.get("url", ""), "snippet": x.get("content", "")[:400]} for x in j.get("results", [])]}


if __name__ == "__main__":
    if not env("TAVILY_API_KEY"):
        sys.exit("TAVILY_API_KEY missing: add it to .env")
    out = {}
    for fam, q in FAMILIES.items():
        try:
            out[fam] = search(q)
            print(f"{fam:24s} {len(out[fam]['sources'])} sources")
        except urllib.error.HTTPError as e:
            print(f"{fam:24s} HTTP {e.code}: {e.read().decode()[:120]}")
    (ROOT / "data" / "standards.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print("wrote data/standards.json")
