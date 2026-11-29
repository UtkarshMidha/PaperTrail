"""PaperTrail auditor UI. Run: python -m streamlit run app.py

Conclusion -> finding -> ledger entry -> document, with what each step cost (PBC units, model tokens).
Everything shown is read from the files the pipeline writes (plan.csv, findings.json, review.json, runlog.jsonl).
"""
import csv, json, subprocess, sys
from collections import defaultdict
from pathlib import Path
import streamlit as st

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts"))
st.set_page_config(page_title="PaperTrail", layout="wide")
ds = st.sidebar.radio("Dataset", ["final", "practice"])
D = ROOT / "data" / ds
jload = lambda p, d: json.loads(p.read_text(encoding="utf-8")) if p.exists() else d
jlines = lambda p: [json.loads(l) for l in p.open(encoding="utf-8") if l.strip()] if p.exists() else []
FAMILY = {"PAY": "P payroll ghosts", "WIR": "W payees and approvals", "SUP": "S supplier links", "AP": "A purchase-to-pay",
          "EXP": "E expenses", "SA": "SA sales cut-off", "K": "K stock counts", "C": "C capitalisation", "AUTH": "AUTH authority"}


def run(*args):
    """Run a pipeline step as a subprocess and show its output."""
    with st.spinner(" ".join(args)):
        r = subprocess.run([sys.executable, *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    st.code((r.stdout + r.stderr)[-4000:] or "(no output)")
    st.cache_data.clear()


@st.cache_data
def load(ds):
    D = ROOT / "data" / ds
    plan = list(csv.DictReader((D / "plan.csv").open(encoding="utf-8"))) if (D / "plan.csv").exists() else []
    cache = {}
    for p in (D / "pbc").glob("*.json") if (D / "pbc").exists() else []:
        j = json.loads(p.read_text())
        cache[j["entry"]] = j["documents"]
    return plan, cache, jload(D / "findings.json", []), {r["person"]: r for r in jload(D / "review.json", [])}, jlines(D / "runlog.jsonl")


plan, cache, findings, review, runlog = load(ds)
standards = jload(ROOT / "data" / "standards.json", {})
names = {d["document_id"]: d["filename"] for docs in cache.values() for d in docs}

st.sidebar.markdown("**Pipeline**")
if st.sidebar.button("Screens (free SQL on ClickHouse)"):
    run("scripts/screens.py", ds)
if st.sidebar.button("Rules (deterministic, 0 tokens)"):
    run("scripts/rules.py", ds)
if st.sidebar.button("OCR scanned documents (Gemini)"):
    run("scripts/ocr.py", ds)
if st.sidebar.button("Review RED cases (Gemini veto)"):
    run("scripts/review.py", ds)

t_over, t_plan, t_cases, t_acc, t_scr = st.tabs(["Overview", "Plan", "Cases", "Accuse", "Screens"])

with t_over:
    llm = [r for r in runlog if r["kind"] == "llm"]
    units = [r for r in runlog if r["kind"] == "pbc"]
    reds = [p for p in findings if any(f["level"] == "RED" for f in p["findings"])]
    ready = [r for r in review.values() if r.get("ready")]
    c = st.columns(6)
    c[0].metric("Plan entries", len(plan))
    c[1].metric("Entries in cache", len(cache))
    c[2].metric("Units logged", len(units))
    c[3].metric("People RED", len(reds))
    c[4].metric("Accuse-ready", len(ready))
    c[5].metric("Model cost (USD)", f"{sum(r['usd'] for r in llm):.3f}")
    if st.button("Live usage from Cortea (free)"):
        from pbc import _req
        st.json(_req("GET", f"/api/{ds}/usage"))
    agg = defaultdict(lambda: {"calls": 0, "tokens_in": 0, "tokens_out": 0, "usd": 0.0})
    for r in llm:
        a = agg[(r["purpose"], r["model"])]
        a["calls"] += 1; a["tokens_in"] += r["tokens_in"]; a["tokens_out"] += r["tokens_out"]; a["usd"] += r["usd"]
    st.subheader("What each step cost")
    st.dataframe([{"step": p, "model": m, **v, "tokens per call": (v["tokens_in"] + v["tokens_out"]) // max(1, v["calls"])} for (p, m), v in agg.items()])
    by = defaultdict(int)
    for r in units:
        by[r.get("purpose", "manual")] += 1
    st.dataframe([{"requested for": k, "units": v} for k, v in sorted(by.items(), key=lambda x: -x[1])])
    if ready:
        st.subheader("Accuse-ready cases")
        st.dataframe([{"person": r["person"], "value": r["value"], "basis": r["value_basis"], "entries": len(r["entries"]),
                       "documents": len(r["documents"]), "decided by": r["model"]} for r in ready])

with t_plan:
    st.caption("Ranked by expected yield per unit. 1 unit per entry; cached entries cost nothing again.")
    pmax = st.slider("Priority up to", 1, 5, 2)
    rows = [{**r, "cached": r["entry"] in cache} for r in plan if int(r["priority"]) <= pmax]
    st.dataframe(rows, width="stretch")
    todo = [r["entry"] for r in rows if not r["cached"]]
    n = st.number_input("Units to spend now", 0, len(todo), min(len(todo), 10))
    ok = st.checkbox(f"I approve spending {n} metered units on {ds}") if ds == "final" else True
    if st.button(f"Request {n} entries") and n and ok:
        run("scripts/pbc.py", ds, *todo[:n], "--only-these")
        run("scripts/rules.py", ds)

with t_cases:
    order = {"RED": 0, "AMBER": 1, "GREEN": 2}
    people = sorted(findings, key=lambda p: min(order[f["level"]] for f in p["findings"]))
    label = lambda p: f"{'RED' if any(f['level'] == 'RED' for f in p['findings']) else 'AMBER' if any(f['level'] == 'AMBER' for f in p['findings']) else 'GREEN'} · {p['person']} ({p['title']})"
    if not people:
        st.info("No findings yet: request plan entries, then run Rules.")
    else:
        p = people[[label(x) for x in people].index(st.selectbox("Person", [label(x) for x in people]))]
        r = review.get(p["person"])
        if r:
            st.markdown(f"**Gemini review ({r['model']}):** {'ACCUSE-READY' if r['ready'] else 'HOLD'} · value {r['value']:,.2f} ({r['value_basis']})")
            st.markdown(f"Identifiers: {', '.join(r['identifiers'])}")
            if r.get("innocent_explanation_found"):
                st.warning("Innocent explanation: " + r.get("innocent_explanation", ""))
            st.write(r["reasoning"])
        if st.button("Review this person with Gemini"):
            run("scripts/review.py", ds, "--person", p["person"])
        for f in sorted(p["findings"], key=lambda f: order[f["level"]]):
            with st.expander(f"{f['level']} {f['rule']} | {f['entry']} | {f['fact'][:120]}"):
                fam = next((v for k, v in FAMILY.items() if f["rule"].startswith(k)), None)
                if fam and fam in standards:
                    s = standards[fam]
                    st.caption("Why this rule: " + s["answer"][:400] + "  " + " · ".join(f"[{x['title'][:40]}]({x['url']})" for x in s["sources"]))
                for did in f["documents"]:
                    txt = next((x.read_text(encoding="utf-8") for x in (D / "ocr" / f"{did}.txt", D / "docs_text" / f"{did}.txt") if x.exists()), "")
                    st.markdown(f"`{did}` {names.get(did, '')}")
                    st.text(txt[:2500])

with t_acc:
    from accuse import send, validate
    drafts = sorted((D / "accusations").glob("*.json")) if (D / "accusations").exists() else []
    if not drafts:
        st.info("No drafts yet: Review RED cases writes them here.")
    else:
        f = drafts[[x.name for x in drafts].index(st.selectbox("Draft", [x.name for x in drafts]))]
        a = json.loads(st.text_area("Accusation (edit before sending)", f.read_text(encoding="utf-8"), height=320))
        errs = validate(ds, a)
        st.error("; ".join(errs)) if errs else st.success("Valid: every document was received by us; limits OK.")
        if ds == "final":
            import twofa
            sure = st.checkbox("I have read the documents and the look-alike checks. File this final accusation.")
            if twofa.configured():
                if st.button("Send code to the lead auditor's phone (Vonage)"):
                    st.session_state["rid"] = twofa.start()
                code = st.text_input("Code")
                verified = bool(code) and "rid" in st.session_state and twofa.check(st.session_state["rid"], code)
            else:
                st.caption("Vonage 2FA not configured (.env VONAGE_*); the checkbox is the only guard.")
                verified = True
            go = sure and verified
        else:
            go = True
        if st.button("File accusation", disabled=bool(errs) or not go):
            st.json(send(ds, a))
    st.subheader("Filed")
    st.dataframe([{"name": x["request"]["name"], "entries": len(x["request"]["transaction_ids"]), "response": json.dumps(x["response"])[:120]}
                  for x in jlines(D / "accusations.jsonl")])

with t_scr:
    p = D / "screens.md"
    st.markdown(p.read_text(encoding="utf-8") if p.exists() else "Run Screens first.")
