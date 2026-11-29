# 🧾 PaperTrail

> Who cooked the books? Follow the paper trail.

**Built by [Utkarsh Midha (@UtkarshMidha)](https://github.com/UtkarshMidha), [Nodirbek Saidov (@NodrrS)](https://github.com/NodrrS), [Karthikeyan Rajendran (@krkzero9)](https://github.com/krkzero9) and [Bhuvanesh Samidurai (@Bhuvanesh-samidurai)](https://github.com/Bhuvanesh-samidurai)** · 🏛️ **Big Berlin Hack, Cortea track "Audit Clue: Who Cooked the Books?"** (28–29 November 2026)

**[🎬 Demo video](docs/media/demo.mp4)** · **[📸 Walkthrough](#-walkthrough)** · **[📚 Rule catalog](RULES.md)** · **[🛠️ Setup and runbook](SETUP.md)**

## 💭 Imagine this

You are the auditor. The company's ledger has **a million lines**. Somewhere in it,
a handful of employees knowingly took money: a payroll clerk paying "employees" who
never existed into her husband's account, a buyer who quietly changed a supplier's
bank details, a sales rep who shipped nothing at year end to hit a bonus.

**Now imagine every document costs you.** You can ask the client for the paper trail
behind any entry, but each request is metered. Ask for everything and the audit is
over budget; ask for too little and you accuse the clerk who only typed the entry in.
And a wrong accusation is worse than none.

**PaperTrail does that legwork.** It screens the whole ledger for free, buys only the
documents that settle a case, reads them, applies deterministic fraud rules, lets
Gemini look for an innocent explanation, and hands an auditor a draft where every
claim opens to its ledger entry and source document.

![PaperTrail: the overview of leads and cases, a case traced to its ledger entry and source document, and an accusation draft](docs/media/demo.gif)

*From the overview to the strongest case, down to the ledger entry and the incentive statement behind it, then to an accusation draft. Step-by-step tour: **[Walkthrough](#-walkthrough)**.*

## 🎬 Demo video

**[▶ Watch the full demo (docs/media/demo.mp4, 1:23, no audio)](docs/media/demo.mp4)**: overview, request plan, case evidence chain, accusation drafts and per-step costs.

## 📊 Results

Cortea scores two things: the right people, each proven with entries and documents, and as few metered document requests as possible.

| Dataset | Ledger | Metered units | Accusations | Model tokens / cost |
| :-- | --: | --: | :-- | --: |
| **Practice** (Cortea confirms each accusation) | 107,930 lines | **66** (fresh run) | **6 of 6 culprits, 0 wrong** from the end-of-event pipeline | 61,827 tokens · **$0.24** |
| **Final** (no feedback until after the event) | 1,077,766 lines | **143** (about 9.5 per case) | **15 accuse-ready**, 2 held by Gemini, 3 cleared | 432,214 tokens · **$3.25** |

- On practice the rule engine's RED output is exactly the 6 confirmed culprits and nobody else, also after about 1,300 extra entries were fetched to try to break it.
- Gemini Flash-Lite read 89 of 89 practice scans exactly; on the final only 3 of 20 scans needed a second read, because only scans a RED finding depends on get one.
- Honest record: during the practice round two early pattern-only accusations by teammates were wrong. Both patterns are now GREEN look-alike rules (W3, E3), and the engine refuses to accuse on a pattern alone.

Details per rule and per check: [`RULES.md`](RULES.md).

## ✨ Key features

- **Free first.** The ledger and company records are free downloads; SQL screens over every journal line rank the few entries worth paying for.
- **Never pays twice.** Every PBC request goes through a cache and carries an Idempotency-Key; one entry brings its whole paper trail.
- **Company-agnostic rules.** Thresholds come from the company's own policies, authority matrix and delegations, never hard-coded names or amounts.
- **Knowing involvement, not just a pattern.** RED needs a money trail to the person or their household, a self-approval, a concealment or an altered document. The clerk who only processed the entry is cleared.
- **Look-alikes clear people.** GREEN rules encode the traps: honest mistakes, legitimate overrides, allowances under the receipt line.
- **The model can only veto.** Gemini Pro reads the cited documents and looks for an innocent explanation. It can hold a case back, never accuse. On the final two independent reads must agree.
- **Every conclusion is traceable.** Case → finding → ledger entry → the exact document, in two clicks.
- **Costs in plain sight.** Units, tokens and dollars per case and per pipeline step.
- **A person files.** Auditor sign-in by SMS code (Vonage Verify), and a second code before a final accusation is sent.

## ⚙️ How it works

**The rules accuse, the model can only veto, and a person files.**

![How PaperTrail works: screen the books, request the paper trail, read the documents, apply the rules, Gemini looks for an innocent explanation, an auditor files](docs/media/how-it-works.png)

## 🏗️ Architecture

![PaperTrail architecture: Cortea's Audit Clue API feeds a nine-step Python pipeline on ClickHouse and local case files, which feeds the auditor UI](docs/media/architecture.png)

| Job | Model / service |
| :-- | :-- |
| Read scanned receipts, once | Gemini Flash-Lite (`gemini-3.5-flash-lite`) |
| Second read of a scan a RED finding depends on | Gemini Flash (`gemini-3.8-flash`), Pro on a tie |
| Veto review, case value, reasoning and one-line summary | Gemini Pro (`gemini-3.1-pro-preview`), two reads on the final |
| Ledger, records, full-text index of every paid document | ClickHouse Cloud |
| Auditor sign-in and filing confirmation | Vonage Verify |
| Audit standard behind each rule (ISA 240, 501, 550, 560; GoBD; ISO 27001) | Tavily, display only, never a verdict input |
| Dependency malware check and repo scan | Aikido |

## 📸 Walkthrough

**1. Overview.** Where the leads are, the strongest case, model spend and the verdict split.

![Overview: leads by pattern, strongest case, model spend and case verdicts](docs/media/01-overview.gif)

**2. Request plan.** The free screens rank the entries worth one metered unit each.

![Plan: the ranked request plan with what each entry should prove](docs/media/02-plan.gif)

**3. A case, down to the source.** Gemini's check, the full reasoning, each rule's finding, the ledger entry and the document itself.

![Case: reasoning, findings, ledger entry and the cited document](docs/media/03-case.gif)

**4. Accusation drafts.** Validated against the API limits; only documents we actually received can be cited.

![Accuse: drafts with reasoning and validation checklist](docs/media/04-accuse.gif)

**5. Pipeline and costs.** Each step's result and what it cost in units, tokens and dollars.

![Pipeline: nine steps and the cost table per model](docs/media/05-pipeline.gif)

## 🧱 Technology stack

- **Pipeline:** Python 3.12 (standard library + lxml + PyMuPDF), ClickHouse Cloud Query API, Gemini REST
- **Auditor UI:** React 19, Framer Motion, Vite; served by a standard-library Python server (`server.py`, localhost only)
- **Integrations:** Cortea Audit Clue API, Vonage Verify, Tavily, Aikido Safe Chain

## 📁 Repository structure

```text
.
├── scripts/            pipeline: load, params, screens, pbc, doctext, ocr, rules, followups, review, accuse
├── server.py           auditor UI server and JSON API (sign-in, CSRF guard, security headers)
├── ui/                 React app; the built app is committed in ui/dist
├── data/
│   ├── practice/       practice ledger, company records, screens and request plan
│   └── final/          final company records, screens and the ranked request plan
├── RULES.md            company-agnostic rule catalog with practice validation
├── PLAYBOOK.md         final-day unit plan
├── SETUP.md            setup, secrets, ClickHouse and the full command reference
└── docs/media/         demo GIFs, video and diagrams
```

## 🚀 Quick start

```bash
git clone https://github.com/UtkarshMidha/PaperTrail.git
cd PaperTrail
pip install -r requirements.txt
python server.py            # http://localhost:8765  (the built UI is committed, no Node needed)
```

To run the pipeline you need an Audit Clue team token (`teamtoken.txt`), a ClickHouse Cloud API key and a
Gemini API key in `.env` (template: `.env.example`). Then, per dataset:

```bash
python scripts/load_clickhouse.py practice
cd scripts && python screens.py practice && cd ..
python scripts/pbc.py practice --plan 4      # spends metered units
python scripts/rules.py practice
python scripts/ocr.py practice
python scripts/review.py practice
```

Full order, flags and troubleshooting: [`SETUP.md`](SETUP.md).

## 🧪 Testing

```bash
python server.py --selftest      # state, path traversal, id validation, password hashing, rate limits
```

## 🚧 Known limits

- Synthetic data: two fictional companies from the challenge. It has not been tested on real company books.
- Final verdicts were not known at the end of the event; the 15 final cases are accuse-ready by our own standard, not confirmed.
- A fresh clone shows empty pages until the pipeline has run: the document cache and findings are git-ignored. The recording shows our hackathon run.
- The ledger-entry view queries ClickHouse, so it needs the ClickHouse key.
- Drafts need an auditor's judgement. PaperTrail proposes; a person decides.

## 📜 Provenance

Built in one weekend at **Big Berlin Hack**, 28–29 November 2026, for the **Cortea** track "Audit Clue: Who Cooked
the Books?", by **[Utkarsh Midha](https://github.com/UtkarshMidha)**, **[Nodirbek Saidov](https://github.com/NodrrS)**,
**[Karthikeyan Rajendran](https://github.com/krkzero9)** and **[Bhuvanesh Samidurai](https://github.com/Bhuvanesh-samidurai)**.
All companies, people and records are invented by the challenge.
