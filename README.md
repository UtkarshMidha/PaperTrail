# PaperTrail

Fraud-investigation tooling for the **Cortea "Audit Clue" track** (Big Berlin Hack 2026).
Finds the people behind the fraud, proves it with cited documents, and spends as few metered PBC units as possible.

- **[RULES.md](RULES.md)** — the rule catalog (company-agnostic, validated on practice: 5 accusations filed, 5 correct)
- **[PLAYBOOK.md](PLAYBOOK.md)** — the final-day runbook and unit plan
- This README — setup, secrets, ClickHouse, and exactly what to run tomorrow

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
```

`scripts/ch.py` reads these (environment variables with the same names override the file).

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

## 4. Tomorrow — the final (Sun 09:00–14:00)

**Roles (important for units):**
- **PBC operator (one laptop only):** the only person who runs `scripts/pbc.py final …`. The cache lives in
  `data/final/pbc/` on that machine; a second machine asking for the same entry **pays again**.
- **Analysts:** work from ClickHouse (`final.ledger`, `final.docs`) and `data/final/screens.md`; send the operator
  lists of entry IDs to request.
- **Accuser (team lead):** the only person who runs `scripts/accuse.py final … --confirm-final`.

**09:00 — free, 0 units (operator):**

```powershell
git pull
python scripts/load_clickhouse.py final   # pulls the final ledger + records into ClickHouse, unpacks records to data/final/records
python scripts/screens.py final           # schema self-check + all free screens -> data/final/screens.md
```

- `load_clickhouse.py` must print `balanced=True`.
- `screens.py` prints a schema self-check; any **ZERO** line means the final ledger uses a different memo/account
  template for that family — fix that screen before trusting it.

**09:15 onwards — spend units in the order of PLAYBOOK.md §2 (operator):**

```powershell
python scripts/pbc.py final GJ-2025-0001234 GJ-2025-0005678     # cached, one ID per request, downloads + text + ClickHouse index
python scripts/rules.py final                                    # RED / AMBER / GREEN per person (reads data/final/)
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
5. Withdraw a final accusation you stop believing: `DELETE /api/final/accuse/{accusation_id}` (before 14:00).

**Never do:** request the payment entry of an invoice (the invoice entry already includes the payment), request
the same entry twice, accuse on a pattern alone (thresholds, volume, self-approval, timing, a shared surname).

## 5. Script reference

| Script | What it does | Units |
|---|---|---|
| `scripts/load_clickhouse.py <ds>` | load ledger + record CSVs into ClickHouse, unpack records to `data/<ds>/records` | 0 |
| `scripts/screens.py <ds>` | free ledger screens + schema self-check → `data/<ds>/screens.md` | 0 |
| `scripts/pbc.py <ds> IDs…` | request documents (cache, idempotency key, 1 ID/request), download, extract text, index | **1 per new ID** |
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
│       ├── accusations/*.json    # the 5 correct practice accusations (examples)
│       ├── screens.md            # practice screen output
│       └── pbc/ docs/ docs_text/ # PBC cache (git-ignored, local only)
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
| scanned receipts show `[scanned PDF …]` / `[.jpg file …]` | they need OCR/vision (e.g. Gemini) to read the amount |
| `rules.py` finds nothing | nothing fetched yet — rules run only on documents in `data/<ds>/` |
