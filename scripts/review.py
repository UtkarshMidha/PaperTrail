"""Case review: deterministic RED + a Gemini check for innocent explanations -> accusation drafts (nothing is filed).

Usage: python scripts/review.py <practice|final> [--person "Name"] [--all-amber]
Gemini can only VETO: a draft is accuse-ready only when rules.py has a RED for the person AND the model, reading
just the cited documents against the look-alike list, finds no innocent explanation AND names >= 2 independent
identifiers. If the cheap model disagrees with the rules, the larger model decides once; a hold always wins.
Writes data/<ds>/review.json and data/<ds>/accusations/<name>.json (review those, then accuse.py).
"""
import os, csv, json, re, sys
from pathlib import Path
from llm import ROUTES, generate

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / os.environ.get("PT_DATA", "data")  # PT_DATA=data_demo keeps exploration apart from the scored cache
ds = sys.argv[1]
D = DATA / ds
ONLY = sys.argv[sys.argv.index("--person") + 1] if "--person" in sys.argv else None
LOOKALIKES = """Innocent look-alikes and traps (if one applies, the verdict is hold):
- interest declared in the disclosures register; receivables assigned to a factor; co-resident employees sharing an account
- duplicate voided before payment, refunded, or explained by staged billing; correction of a keying error
- the clerk who only keyed or paid an entry; an approver whose name someone else recorded
- rehire, withdrawn resignation or accrued-leave payout; approval inside a delegation window
- whole-amount allowances under a limit; expense overclaims the employee repaid after a query; service orders that never ship
- goods billed before shipment under a logged release that then shipped (a bonus clawback the plan computes is its control, not an explanation)
- related supplier where the employee had no role in its orders, receipts or payments; a name match alone
- capitalisation moved back, or equipment accrual with an asset number; count correction with the reason on file"""
STANDARD = """Accuse only if ALL hold: one person; >= 2 independent identifiers (home address, household member, bank account,
keyed/entered/created/recorded-by, registry ownership, ID on ledger line AND on the document, sender of the message that
gave the instruction or figures, named on their own bonus or incentive statement); the person acted in the
cited entries; no look-alike applies; for 'books made to look better' a written policy is breached."""
SCHEMA = {"type": "object", "properties": {
    "innocent_explanation_found": {"type": "boolean"}, "innocent_explanation": {"type": "string"},
    "person_acted": {"type": "boolean"}, "identifiers": {"type": "array", "items": {"type": "string"}},
    "verdict": {"type": "string", "enum": ["accuse", "hold"]}, "missing": {"type": "string"},
    "reasoning": {"type": "string"}, "summary": {"type": "string"}},
    "required": ["innocent_explanation_found", "person_acted", "identifiers", "verdict", "reasoning", "summary"]}
SUMMARY = ("Compress this audit finding into one or two plain sentences (at most 260 characters) for a case list: who, what "
           "they did, and the money involved. Use only facts stated in the text; add no names, numbers or claims.\n\n")


def full_text(did):
    for f in (D / "ocr" / f"{did}.txt", D / "docs_text" / f"{did}.txt"):
        if f.exists():
            return f.read_text(encoding="utf-8")
    return ""


def doc_text(did, keys=(), limit=1600):
    """Token-lean view of a document: its first lines (most documents are short) + later lines naming a key."""
    lines = list(dict.fromkeys(l for l in full_text(did).splitlines() if l.strip() and "Synthetic challenge record" not in l))
    keep = lines[:30] + [l for l in lines[30:] if any(k and k in l for k in keys)]
    return "\n".join(keep)[:limit]


# the cached evidence: entry -> [(document_id, filename)]; act documents are those whose ID field names the person
# rules that tie money (or a bonus) to the person or their household; RULES.md section 10 requires one of these
MONEY_TRAIL = {"PAY1", "PAY2", "PAY6", "PAY7", "WIR1", "WIR5", "SUP1", "SUP2", "SUP7", "SUP9", "EXP2", "EXP6", "SA2", "CAP1", "K1"}
ACT_KINDS = ("entry_change_history", "purchase_order", "goods_receipt", "payee_setup", "journal_voucher", "approval_record",
             "claim_form", "expense_claims_list", "vendor_change_history", "wire_instruction", "sales_order", "stock_count_sheet",
             "ap_voucher", "bank_change_history")
CACHE = {}
for p in (D / "pbc").glob("*.json"):
    j = json.loads(p.read_text())
    CACHE[j["entry"]] = [(d["document_id"], d["filename"]) for d in j["documents"]]


def scheme(pid, accts):
    """Cached entries where the money landed in a linked account AND the person acted on that entry."""
    hits = {}
    for e, docs in CACHE.items():
        link = [did for did, fn in docs if any(a in full_text(did) for a in accts)]
        act = [did for did, fn in docs if fn.startswith(ACT_KINDS) and pid and f"({pid})" in full_text(did)]
        if link and act:
            hits[e] = act + link
    return hits


def case_value(fs):
    """Seriousness: overclaimed difference for expense rules, else the cited entries' ledger amounts (ClickHouse)."""
    over = [float(a.replace(",", "")) - float(b.replace(",", "")) for f in fs for a, b in re.findall(r"claimed ([\d,.]+) vs receipt ([\d,.]+)", f["fact"])]
    if over:
        return round(sum(over), 2), "overclaimed (claimed - receipt)"
    entries = sorted({f["entry"] for f in fs if re.match(r"GJ-\d{4}-\d+$", f["entry"] or "")})
    if not entries:
        return 0.0, "n/a"
    from ch import query
    r = query(f"SELECT round(sum(debit), 2) AS v FROM {ds}.ledger WHERE entry IN ({','.join(repr(e) for e in entries)})")
    return float(r[0]["v"] or 0), f"ledger amount of {len(entries)} cited entries"


staff = {}
lines = (D / "records" / "company" / "staff-directory.csv").read_text(encoding="utf-8-sig").splitlines()
for r in csv.DictReader(lines[next((i for i, l in enumerate(lines) if not l.strip()), -1) + 1:]):
    staff[r["Name"]] = r
people = json.loads((D / "findings.json").read_text(encoding="utf-8"))
out = []
if "--summaries" in sys.argv:  # one-line summaries for existing reviews, compressed from their reasoning (verdicts untouched)
    done = {}  # reasoning -> summary
    for r in json.loads((D / "review.json").read_text(encoding="utf-8")):
        if r.get("reasoning") and not r.get("summary") and r.get("red"):
            done[r["reasoning"]] = generate(ds, ROUTES["review"][0], [{"text": SUMMARY + f"Person: {r['person']} ({r['title']})\n{r['reasoning']}"}],
                                            "summary", r["person"], {"type": "object", "properties": {"summary": {"type": "string"}}, "required": ["summary"]})["summary"].strip()
            print(f"{r['person']}: {done[r['reasoning']]}")
    rows = json.loads((D / "review.json").read_text(encoding="utf-8"))  # re-read: a review may have run meanwhile; fill gaps only
    for r in rows:
        if not r.get("summary") and r.get("reasoning") in done:
            r["summary"] = done[r["reasoning"]]
    (D / "review.json").write_text(json.dumps(rows, indent=1), encoding="utf-8")
    sys.exit()
(D / "accusations").mkdir(exist_ok=True)
for p in people:
    name, fs = p["person"], p["findings"]
    red = [f for f in fs if f["level"] == "RED"]
    if ONLY and name != ONLY:
        continue
    if not red and not (ONLY or "--all-amber" in sys.argv):
        continue
    s = staff.get(name, {})
    pid = s.get("Person ID", "")
    accts = sorted({a for f in red for a in re.findall(r"ACCT-\d+", f["fact"])})
    hits = scheme(pid, accts) if accts else {}
    own = [did for e, docs in CACHE.items() for did, fn in docs if fn.startswith("personnel_file") and f"-{pid}." in fn][:1]
    # the act itself lives in the cited entries' own paperwork (orders, dispatch, vouchers, correspondence, change logs)
    act = [did for e in sorted({f["entry"] for f in red}) for did, fn in CACHE.get(e, [])
           if fn.startswith(("sales_order", "dispatch_record", "journal_voucher", "entry_correspondence", "entry_change_history", "stock_count_sheet"))
           and (name in full_text(did) or pid in full_text(did) or not fn.startswith(("sales_order", "journal_voucher")))]
    cited = list(dict.fromkeys([d for f in red for d in f["documents"] if d] + act[:8] + [d for ds_ in hits.values() for d in ds_] + own
                               + [d for f in fs if f["level"] == "AMBER" for d in f["documents"] if d]))
    cited = sorted(cited, key=lambda d: not (name in full_text(d) or (pid and pid in full_text(d))))[:20]  # documents naming the person first
    entries = sorted({f["entry"] for f in red + [f for f in fs if f["level"] == "AMBER"] if re.match(r"GJ-\d{4}-\d+$", f["entry"] or "")} | set(hits))
    addrs = {a for f in fs for a in re.findall(r"\d{2,5} [A-Z][a-z]+ (?:Road|Lane|Avenue|Street|Plaza|Way|Drive|Court|Square|Place)", f["fact"])}
    keys = [name, pid, *accts, *addrs, *{f["entry"] for f in fs}]
    pack = "\n\n".join(f"[{did}]\n{doc_text(did, keys)}" for did in cited)
    facts = "\n".join(f"- {f['level']} {f['rule']} | {f['entry']} | {f['fact']} | docs {','.join(f['documents'])}" for f in fs)
    policy = ""  # the written policy a 'books made to look better' rule enforces (free records zip; cite it by path)
    for pre, code in (("CAP", "POL-CAP"), ("K1", "POL-STK"), ("SA", "POL-REV")):
        pf = next((D / "records").rglob(f"{code}.*"), None) if any(f["rule"].startswith(pre) for f in red) else None
        if pf:
            from doctext import text as rtext
            policy += f"\n[records zip: {pf.relative_to(D / 'records').as_posix()}]\n" + " ".join(rtext(pf).split())[:1500]
    prompt = (f"You are checking a fraud case against an employee before an auditor accuses them.\nPerson: {name} ({p['title']})\n"
              f"Findings from deterministic rules:\n{facts}\n\n{LOOKALIKES}\n\n{STANDARD}\n\n"
              + (f"Company policy from the records zip:{policy}\n\n" if policy else "") + f"Cited documents:\n{pack}\n\n"
              "Decide from these documents only. 'reasoning': 300-1500 characters for the judges, naming the document IDs and "
              "saying why the innocent explanations fail (or, if hold, what is missing). 'summary': one or two plain sentences "
              "(at most 260 characters): who did what, and the money involved.")
    small, big = ROUTES["review"]
    v = generate(ds, small, [{"text": prompt}], "review", name, SCHEMA)
    model = small
    if bool(red) != (v["verdict"] == "accuse"):  # conflict between rules and the cheap model: the larger model looks once
        v2 = generate(ds, big, [{"text": prompt}], "review-escalate", name, SCHEMA)
        v, model = (v2, big) if ds != "final" or v2["verdict"] != "accuse" else ({**v2, "verdict": "hold", "missing": "models disagree: " + v.get("missing", "")}, big)  # on the final a hold always wins
    if ds == "final" and model == small and v["verdict"] == "accuse" and red:  # second key at the irreversible decision
        v2 = generate(ds, big, [{"text": prompt}], "review-confirm", name, SCHEMA)
        if v2["verdict"] != "accuse" or v2["innocent_explanation_found"]:
            v, model = v2, big  # the stricter verdict wins
        else:
            model = f"{small} + {big}"
    value, basis = case_value(red + [{"entry": e, "fact": ""} for e in entries] if not any("claimed" in f["fact"] for f in red) else red)
    unconfirmed = [d for d in cited if (D / "ocr" / f"{d}.txt").exists() and "single read" in (D / "ocr" / f"{d}.txt").read_text(encoding="utf-8")[:80]]
    if unconfirmed:  # a verdict may not rest on one model's reading of a scan: run ocr.py --confirm first
        v["missing"] = f"unconfirmed scans {unconfirmed[:3]}: run ocr.py {ds} --confirm"
    money_trail = any(f["rule"].split()[0] in MONEY_TRAIL for f in red)  # an act alone (e.g. a recorded approval) is never enough
    if red and not money_trail:
        v["missing"] = "no money-trail rule: the act alone (" + ", ".join(sorted({f['rule'].split()[0] for f in red})) + ") is not accusation-grade"
    ready = (bool(red) and money_trail and v["verdict"] == "accuse" and not v["innocent_explanation_found"] and v["person_acted"]
             and len(v["identifiers"]) >= 2 and not unconfirmed)
    row = {"person": name, "title": p["title"], "red": len(red), "model": model, "ready": ready, "value": value, "value_basis": basis,
           "entries": entries, "documents": cited, **v}
    if ready and entries:
        acc = {"name": name, "employee_id": s.get("Employee no", ""), "transaction_ids": entries[:100],
               "document_ids": cited, "reasoning": (v["reasoning"].strip() + f" Value at stake: about USD {value:,.0f} ({basis}).")[:4000]}
        f = D / "accusations" / f"{re.sub('[^a-z]+', '_', name.lower()).strip('_')}.json"
        if not f.exists():  # never overwrite a draft a person may have edited
            f.write_text(json.dumps(acc, indent=1), encoding="utf-8")
        row["draft"] = str(f.relative_to(ROOT))
    else:  # no longer accuse-ready: park any earlier draft so nobody files it by mistake
        f = D / "accusations" / f"{re.sub('[^a-z]+', '_', name.lower()).strip('_')}.json"
        if f.exists():
            f.replace(f.with_suffix(".held"))
    out.append(row)
    print(f"{'READY' if ready else 'hold '} {name:24s} RED {len(red):2d} value {value:>12,.2f} [{model}] "
          f"{'innocent: ' + v.get('innocent_explanation', '') if v['innocent_explanation_found'] else v.get('missing', '')[:90]}")
prev = {r["person"]: r for r in json.loads((D / "review.json").read_text(encoding="utf-8"))} if (D / "review.json").exists() else {}
prev.update({r["person"]: r for r in out})
(D / "review.json").write_text(json.dumps(list(prev.values()), indent=1), encoding="utf-8")
print(f"{sum(r['ready'] for r in out)} accuse-ready of {len(out)} reviewed -> data/{ds}/review.json")
