# PaperTrail

Fraud-investigation tooling for the **Cortea "Audit Clue" track** (Big Berlin Hack 2026).
Finds the people behind the fraud, proves it with cited documents, and spends as few metered PBC units as possible.

- **[RULES.md](RULES.md)** — the rule catalog (company-agnostic; practice: all 6 culprits found, case closed)
- **[PLAYBOOK.md](PLAYBOOK.md)** — the final-day runbook and unit plan
- This README — setup, secrets, ClickHouse, and exactly what to run tomorrow

## Launch the UI

```powershell
python server.py          # -> open http://localhost:8765  (Overview, Plan, Cases, Accuse, Pipeline)
```

**Sign-in.** With a reviewer configured, every page and API call needs a session: name + password, then a one-time
code by SMS (Vonage Verify), then an httpOnly cookie for 12 hours. Add yourself once (asks for the password and stores
only its scrypt hash in `.env`):

```powershell
python server.py --add-reviewer "Your Name" +4915112345678
```

Set `VONAGE_ENABLED=false` in `.env` for a password-only demo. With no reviewer configured the header shows
*Sign-in off*. Login and code attempts are rate-limited, POSTs need the UI's own header (CSRF guard), and every
response carries security headers (CSP, no framing, no sniffing).

**Demo path (conclusion back to source):** Overview → strongest case → Cases (one-line summary, the full reasoning and
each rule's finding) → click a ledger entry → its ledger lines and every document we received for it → open a
document. The Accuse tab files (SMS code on the final) and withdraws.

The built app is committed in `ui/dist`, so no Node is needed to run it. To change the UI: `cd ui`, then
`aikido-npm install` (or `npm install`), `npm run dev` for live reload on http://localhost:5173 (with `python server.py`
running for the API), and `npm run build` when done. The server binds to localhost only: the UI can spend units.

## How it works

```mermaid
flowchart LR
    L[Ledger + records<br/>free download] --> CH[(ClickHouse)]
    CH --> SC[screens.py<br/>SQL, thresholds from the<br/>company's own policies]
    SC --> PL[plan.csv<br/>ranked requests]
    PL --> PBC[pbc.py<br/>1 unit per entry, cached]
    PBC --> TXT[code reads HTML/CSV/PDF<br/>0 tokens]
    PBC --> OCR[ocr.py: Gemini Flash-Lite<br/>reads scans once]
    TXT --> RU[rules.py<br/>RED / AMBER / GREEN]
    OCR --> RU
    RU --> FU[followups.py<br/>round 2: payslips of people<br/>whose own act shows]
    FU --> PBC
    RU --> CF[ocr.py --confirm<br/>2nd read only for scans<br/>a RED depends on]
    CF --> RV[review.py: Gemini Pro veto<br/>two reads on the final]
    RV --> UI[server.py auditor UI<br/>sign-in: password + SMS<br/>Tavily: standard behind each rule]
    UI --> AC[accuse.py<br/>Vonage 2FA, then file]
```

| Partner | Where it sits in the core path |
|---|---|
| **ClickHouse** | the ledger (1M lines), records and full-text document index; every free screen is SQL on ClickHouse |
| **Gemini** | Flash-Lite reads scanned receipts (a second model re-reads only scans a verdict depends on); Pro reviews every RED case for an innocent explanation (two independent Pro reads must agree on the final, a hold wins) and writes the reasoning and a one-line summary; every call's tokens and cost are logged per case |
| **Vonage** | Verify SMS code at sign-in, and again to the lead auditor's phone before a final accusation is filed |
| **Tavily** | looks up the audit standard behind each rule (ISA 240/501/550/560, GoBD, ISO 27001) for the UI; never a verdict input |
| **Aikido** | dependencies installed through Aikido Safe Chain (malware check); repo scanned in the Aikido dashboard |

**Numbers.** *Practice* (Cortea answers each accusation): a fresh run of today's pipeline (plan + round-2 follow-ups)
spends **66 units** and accuses **6 of 6** culprits with **0 wrong**; Flash-Lite read 89 of 89 practice scans exactly.
*Final* (no verdicts until after the event): **15 accuse-ready cases**, each resting on a RED money-trail rule and on
documents our team token received; **144 metered units** in total (about 9.6 per case). The model log
(`data/final/runlog.jsonl`, Pipeline and Cases tabs) shows tokens and dollars per case. Code reads every HTML, CSV and
text-PDF document for free; models read only scans and judge cases.

---

## 1. One-time setup

```powershell
git clone https://github.com/UtkarshMidha/PaperTrail.git
cd PaperTrail
python --version                 # 3.11+ (we use 3.12)
pip install -r requirements.txt  # lxml (HTML text) + pymupdf (PDF text)
```

The repo is private — ask Utkarsh to add you as a collaborator if the clone fails.

## 2. Secrets (never commit these — both are git-ignored)

Get both values from Utkarsh **privately** (not in chat channels that are public, not in git).

### `teamtoken.txt` (repo root)

One line: the team's Audit Clue JWT (`eyJhbGciOi...`). One token per team, valid 48 hours from registration
(the current one expires **Mon 30 Nov 15:59 CET**). If the team re-registers, replace the file contents.

### `.env` (repo root)

```dotenv
CLICKHOUSE_CLOUD_API_KEY=<key id from the ClickHouse Cloud API key>
CLICKHOUSE_CLOUD_API_SECRET=<key secret>
CLICKHOUSE_SERVICE_ID=dfc4c3d7-9743-43d9-b013-63d8be722660
GEMINI_API_KEY=<Gemini Developer API key>   # scans + case review (scripts/llm.py)
VONAGE_API_KEY= / VONAGE_API_SECRET= / VONAGE_TO=   # 2FA before final accusations (optional)
TAVILY_API_KEY=                               # standards panel in the UI (optional)
```

The full template with comments is **`.env.example`** — copy it to `.env`.

`scripts/ch.py` and `scripts/ocr.py` read these (environment variables with the same names override the file).

### Check both work (free, no units)

```powershell
python scripts/ch.py "SELECT version(), count() FROM practice.ledger"
#  -> {"version()": "26.6...", "count()": "107930"}
python -c "import pathlib,urllib.request as u;t=pathlib.Path('teamtoken.txt').read_text().strip();r=u.Request('https://audit-clue.exe.xyz/api/practice/usage',headers={'Authorization':'Bearer '+t});print(u.urlopen(r).read().decode())"
#  -> {"bytes_downloaded":...,"metered_units":...}
```

## 3. ClickHouse

| | |
|---|---|
| Service | `PaperTrail` (ClickHouse Cloud, AWS Frankfurt `eu-central-1`), organisation *TU Braunschweig* |
| Access | **Query API** with the API key in `.env` (read **and** write). The service setting *Allow use of Query API Endpoints* + *Enable generic query API Endpoint* must stay on. |
| Browser | ClickHouse Cloud console → service `PaperTrail` → **SQL console** (for ad-hoc analysis; needs an invite to the org) |
| Databases | `practice` and, from 09:00, `final` |
| Tables | `<ds>.ledger` (typed: `entry, line, posting_date, source, document_number, memo, account, debit, credit, preparer, approver, preparer_id, approver_id, …`), one table per record CSV (`company_staff_directory`, `company_supplier_list`, `authority_matrix`, `access_rights`, `delegations`, `disclosures`, `trial_balance`, …), and after PBC requests `<ds>.docs` (`document_id, filename, kind, content_type, text`) + `<ds>.pbc_map` (`entry, document_id`) |
| Idle | The service sleeps after 15 min idle; the first query wakes it (a few seconds). |

To create your own API key instead of sharing one: ClickHouse Cloud → organisation **Settings → API keys → New key**
(needs an org invite from Utkarsh), then put its id/secret in `.env`.

Example queries (any teammate can run them in the SQL console or with `python scripts/ch.py "..."`):

```sql
-- who approves their own entries
SELECT preparer, source, count() FROM final.ledger WHERE preparer_id != '' AND preparer_id = approver_id GROUP BY 1, 2 ORDER BY 3 DESC;
-- full-text search across every document we have paid for
SELECT filename, substring(text, 1, 300) FROM final.docs WHERE text ILIKE '%bank details%' LIMIT 20;
```

## 4. The final (Sun 09:00–14:00)

**Roles (important for units):**
- **PBC operator (one laptop only):** the only person who runs `scripts/pbc.py final …`. The cache lives in
  `data/final/pbc/` on that machine; a second machine asking for the same entry **pays again**.
- **Analysts:** work from ClickHouse (`final.ledger`, `final.docs`) and `data/final/screens.md`; send the operator
  lists of entry IDs to request.
- **Accuser (team lead):** the only person who runs `scripts/accuse.py final … --confirm-final`.

**Already done Saturday night (free, 0 units):** the final dataset was released early as a free download. It is
loaded into ClickHouse (`final` database, 1,077,766 lines, balanced), its records are in `data/final/records/`,
and the screens have run: `data/final/screens.md` and **`data/final/plan.csv`** (124 entries to request, ranked by priority).
To redo it from scratch (e.g. a teammate's fresh clone):

```powershell
git pull
python scripts/load_clickhouse.py final   # final ledger + records into ClickHouse, records unpacked to data/final/records
cd scripts; python screens.py final; cd ..   # schema self-check + free screens -> data/final/screens.md + plan.csv
```

- `load_clickhouse.py` must print `balanced=True`.
- `screens.py` prints a schema self-check; any **ZERO** line means that family is absent or its memo template
  changed — fix that screen before trusting it.

**09:00 onwards — spend units in the order of PLAYBOOK.md §2 (operator):**

```powershell
python scripts/pbc.py final --plan 4                             # all 124 plan entries (or --plan 1, 2, 3 for higher priorities first)
python scripts/rules.py final                                    # first pass of the rules over what arrived
python scripts/followups.py final --file fu.txt                  # round 2: payslips of people whose own act shows; credited invoices of reversed-sales reps
python scripts/pbc.py final --file fu.txt --only-these           # request them (repeat rules + followups until it lists 0)
python scripts/ocr.py final                                      # scanned documents: one cheap Gemini read each (0 units)
python scripts/rules.py final                                    # RED / AMBER / GREEN per person -> also data/final/findings.json
python scripts/ocr.py final --confirm                            # second opinion only for scans behind a RED
python scripts/review.py final                                   # Gemini Pro veto + accusation drafts in data/final/accusations/
python scripts/review.py final --summaries                       # one-line summaries for reviews that lack one (verdicts untouched)
python server.py                                                 # the auditor UI -> http://localhost:8765 (sign-in, file, withdraw)
python scripts/links.py final                                    # employee <-> supplier/payee links (addresses, households, accounts)
python scripts/actions.py final                                  # change-log actions vs access rights
python scripts/show.py final GJ-2025-0001234 -k purchase_order,goods_receipt   # read an entry's documents
```

Useful flags for `pbc.py`: `--only kind1,kind2` (download only those document kinds — saves rate limit),
`--only-these` (download documents of these entries only), `--no-index` (skip the ClickHouse re-index; run
`python scripts/pbc.py final --index` later).

**Accusing (lead only):**
1. `rules.py` shows **RED** for one person **and** the 6-point standard in RULES.md §9 holds.
2. Write `data/final/accusations/<name>.json`:
   ```json
   {"name": "First M. Last", "employee_id": "123456", "transaction_ids": ["GJ-..."],
    "document_ids": ["doc-..."], "reasoning": "50-4000 chars naming the documents"}
   ```
3. `python scripts/accuse.py final data/final/accusations/<name>.json --confirm-final`
   (checks every document was received by us and the field limits before sending; logs to `data/final/accusations.jsonl`).
4. Cite **only** the scheme's own entries. Anything still AMBER at 13:30 is **not** filed.
5. Withdraw a final accusation you stop believing, before 14:00: Accuse tab → *Withdraw accusation* (logged in `accusations.jsonl`).

**Never do:** request the payment entry of an invoice (the invoice entry already includes the payment), request
the same entry twice, accuse on a pattern alone (thresholds, volume, self-approval, timing, a shared surname).

## 5. Script reference

| Script | What it does | Units |
|---|---|---|
| `scripts/load_clickhouse.py <ds>` | load ledger + record CSVs into ClickHouse, unpack records to `data/<ds>/records` | 0 |
| `scripts/params.py <ds>` | thresholds + control accounts from the company's own policies, authority matrix and ledger | 0 |
| `scripts/screens.py <ds>` | free ledger screens + schema self-check → `screens.md` + ranked `plan.csv` (+ recall check on practice) | 0 |
| `scripts/pbc.py <ds> IDs… / --plan N` | request documents (cache, idempotency key, 1 ID/request), download, extract text, index | **1 per new ID** |
| `scripts/ocr.py <ds> [--confirm] [--eval model]` | scans read once by the cheapest model; `--confirm` = second opinion for scans behind a RED → `data/<ds>/ocr/` | 0 |
| `scripts/followups.py <ds> [--file f]` | round 2: one payslip per person whose own act shows on a lead; credited invoices of reps whose bonus rests on reversed sales | 0 (lists entries) |
| `scripts/payslip.py <ds> "Name"` | latest payslip entry of a person (their personnel file comes with it) | 0 |
| `scripts/review.py <ds> [--person] [--all-amber] [--summaries]` | Gemini Pro veto on RED cases (innocent explanation?), case value, one-line summary, accusation drafts | 0 |
| `scripts/llm.py` / `twofa.py` / `standards.py` | Gemini routing + run log / Vonage Verify / Tavily standards lookup | 0 |
| `server.py` + `ui/` | auditor UI (React + Framer Motion) with sign-in: `python server.py` → http://localhost:8765; `--add-reviewer "Name"`; self-check `--selftest` | 0 (requests only on click) |
| `app.py` | fallback UI: `python -m streamlit run app.py --server.address localhost` | 0 (requests only on click) |
| `scripts/rules.py <ds> [--person "Name"]` | rule engine over cached documents | 0 |
| `scripts/links.py <ds>` | links between employees and outside parties | 0 |
| `scripts/actions.py <ds>` | change-log census vs access rights | 0 |
| `scripts/show.py <ds> IDs [-k kinds] [-x kinds]` | print an entry's documents | 0 |
| `scripts/accuse.py <ds> file.json [--confirm-final]` | validated accusation | 0 |
| `scripts/ch.py "SQL"` | run SQL on ClickHouse | 0 |
| `scripts/doctext.py files…` | text of HTML / PDF / CSV documents | 0 |

## 6. Repo layout

```
PaperTrail/
├── README.md  RULES.md  PLAYBOOK.md  requirements.txt
├── scripts/                      # all tooling (Python stdlib + lxml + pymupdf)
├── data/
│   └── practice/
│       ├── ledger.csv, records/  # practice data (committed)
│       ├── accusations/*.json    # practice accusation drafts (examples)
│       ├── screens.md, plan.csv  # practice screen output + request plan
│       └── pbc/ docs/ docs_text/ ocr/ findings.json   # PBC cache + derived text (git-ignored, local only)
│   └── final/
│       ├── records/              # final company records (committed; free download)
│       ├── screens.md, plan.csv  # free screens and the ranked request plan (124 entries)
│       └── ledger.csv.gz         # 26 MB free download (git-ignored; ClickHouse has it)
├── teamtoken.txt                 # git-ignored — you create it
└── .env                          # git-ignored — you create it
```

## 7. Troubleshooting

| Symptom | Fix |
|---|---|
| `HTTP 401` from audit-clue | `teamtoken.txt` missing/expired — get the current token |
| `HTTP 429` | rate limit (60/min incl. downloads) — scripts wait and retry automatically |
| `HTTP 400 BAD_BODY` on pbc | a malformed ID list — pass IDs separated by spaces |
| ClickHouse `HTTP 401/403` | wrong key in `.env`, or Query API endpoints switched off in the service settings |
| ClickHouse slow first query | service waking from idle — retry |
| `screens.py` shows `ZERO` | the final ledger uses different memo/account wording — adapt that screen's pattern |
| scanned receipts show `[scanned PDF …]` / `[.jpg file …]` | run `python scripts/ocr.py <ds>`; a `<id>.disagree.txt` in `data/<ds>/ocr/` means the two models read different amounts — open the image yourself |
| `ocr.py` HTTP 403/401 | `GEMINI_API_KEY` missing or not a Gemini Developer API key (it uses generativelanguage.googleapis.com) |
| `rules.py` finds nothing | nothing fetched yet — rules run only on documents in `data/<ds>/` |
