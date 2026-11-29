# PaperTrail — final-day runbook (Cortea track)

Goal: **find the people, cite only their entries, spend the fewest PBC units, accuse nobody innocent.**
Rules live in [RULES.md](RULES.md) (company-agnostic). This file is the order of work.

Practice with these rules: **all 6 culprits found (case closed); a fresh run of the pipeline reaches all 6 for 66 units,
and `rules.py` marks exactly those 6 RED and nobody else.**

---

## 0. Scoring facts

- `POST /pbc` costs **1 unit per transaction ID, every time** → `scripts/pbc.py` caches every answer; **one person runs
  PBC requests** (a teammate re-asking the same entry pays again).
- Downloads, usage, accusations, 422 rejections and Idempotency-Key replays are free; 60 requests/min **including
  downloads**. Gemini (`ocr.py`) costs no units.
- Final accusations stand until withdrawn (`DELETE /api/final/accuse/{id}`); wrong ones count against us. You only
  learn the result after the event. Withdraw anything you stop believing before 14:00.

## 1. Already done (Saturday night, 0 units)

The final ledger (1,077,766 lines, 460,795 entries) and records were downloaded, loaded into ClickHouse database
`final` (balanced), and screened. Output: `data/final/screens.md` and **`data/final/plan.csv` (124 entries)**.
All schema self-checks are OK: the final uses the practice templates, plus two new families (capitalisation
journals, stock count adjustments) and two new policies (`POL-CAP`, `POL-STK`).

At 09:00 (operator):
```powershell
git pull
python scripts/ch.py "SELECT count() FROM final.ledger"     # 1077766 — if not, re-run the two lines below
# python scripts/load_clickhouse.py final ; cd scripts ; python screens.py final ; cd ..
```

## 2. Unit plan (spend in this order)

| Step | Command | Units | What it settles |
|---|---|---|---|
| 1 | `python scripts/pbc.py final --plan 1` | 50 | 10 suppliers paid twice under altered invoice numbers · 10 single-preparer recurring payees · high-pay and ghost-like records created in-year (no ledger footprint, flat pay) |
| 2 | `python scripts/rules.py final` · `links.py final` · `actions.py final` | 0 | RED / AMBER per person |
| 3 | `python scripts/followups.py final --file fu.txt` then `pbc.py final --file fu.txt --only-these` | ~1 each (~15) | payslip of each person whose own act shows (home, household, accounts) and credited invoices of reversed-sales reps → RED or GREEN |
| 4 | `python scripts/pbc.py final --plan 2` | +62 | capitalisation (2 preparers) · every count gain (19) · cut-off reps (23) · claimants bunched under the approval line (6 × 2) |
| 5 | `ocr.py final` → `rules.py final` → `ocr.py final --confirm` | 0 | scans read once by Flash-Lite; second opinion only for scans behind a RED |
| 6 | `python scripts/review.py final` | 0 | Gemini Pro veto (innocent explanation?; two reads must agree), case value, one-line summary, drafts in `data/final/accusations/` |
| 6b | read the new families yourself: `python scripts/show.py final GJ-… -k journal_voucher,stock_count_sheet,incentive_statement` | 0 | C1/C2, K1–K3, SA2 (see §5) |
| 6c | `python server.py` → sign in → Accuse tab (Vonage code), or `accuse.py final x.json --confirm-final` | 0 | file only accuse-ready drafts you have read; withdraw doubtful ones before 14:00 |
| 7 | `python scripts/pbc.py final --plan 3` (and 4 if budget allows) | +10 (+2) | fast-paid suppliers, leavers paid for months, approvals outside delegation |

Expected total ≈ **124 plan entries + ~15 follow-ups ≈ 139 units** for 15 accuse-ready people (practice: all 6 culprits with 66).
Stop requesting a family as soon as it stops producing RED.

## 3. What the free screens found on the final (Saturday night)

| Screen | Finding | Plan |
|---|---|---|
| S1 altered numbers, both paid | 10 suppliers with ≥ 2 pairs (top: 61 pairs, all keyed by one AP clerk = the trap) | P1, 10 |
| S3 single-preparer recurring payees | 10 payees, 5–55 wires each, each owned by one GL accountant (normal recurring payees have 5–13 preparers) | P1, 10 |
| S4 pay outliers | 21 people at 1.4–2.5× the title median, **all first paid Feb–May 2025**; bulk ends at 1.3× | P1, 22 |
| S15 capitalisation | 87 journals; two preparers moved services into PP&E in **whole-euro amounts at quarter ends** (14 and 10), the second mostly self-approved, 3 above the €50k finance-manager limit | P2, 2 |
| S12 count adjustments | gains up to +€412k (quarter-end counts; same approver on the largest) | P2, 5 |
| S9a / S9 cut-off | 15 reps with Q4 goods shipped after year end; 8 reps with December invoices credited in January | P2, 23 |
| S6 / S6c expenses | claimants with up to 78 near-limit claims with cents; 7 people with the same amount claimed twice | P2, 23 |
| S8 / S5 / S11b | fast-paid goods suppliers needing approval; 3 leavers paid for months after final pay; 2 self-approved wires outside any delegation | P3, 10 |

## 4. Decision tree

```mermaid
flowchart TD
    S[plan.csv entry] --> R[pbc.py final --plan N]
    R --> E{rules.py}
    E -- RED for one person --> C{Accusation standard RULES.md section 10}
    E -- AMBER --> N[Request the ONE entry that supplies the missing link: usually the named person's payslip = personnel file]
    N --> E
    E -- GREEN only --> D[Drop: look-alike or trap]
    E -- new family C / K / SA --> M[show.py: read voucher / count sheet / incentive statement against the policy]
    M --> C
    C -- all hold --> A[Write JSON, accuse.py final x.json --confirm-final]
    C -- any fails --> N
```

## 5. Patterns (generic shape — names will differ)

From practice (validated):
1. **Ghost employees** — HR user created records with no hire action, paid ~2× the title median; salary to the
   creator's partner / own old account. *Look-alikes:* rehires, leave payouts, co-resident staff sharing an account.
2. **Payee with an employee's address** — GL accountant set up a payee keyed with his home address and recorded the
   approval in his manager's name. *Trap:* the manager; *look-alike:* the manager's own recurring payees (real firms).
3. **Reissued invoices paid to a partner** — manager filed bank-change notices to his partner's account; altered-number
   invoices paid there. *Trap:* the AP clerk who keyed and overrode duplicates.
4. **Employee-linked supplier** — manager brought a supplier in, requested every order, signed receipts with no stores
   log, paid in days; account at her home; undeclared. *Look-alike:* declared interests; buyers signing for real firms.
5. **Expense overclaims** — claim lines above receipts on many claims. *Look-alike:* whole-amount allowances.

New in the final (rules from the policies; read the documents before relying on them):
6. **Costs recorded as assets (C1/C2)** — open the journal voucher: reason, capital request reference, asset number,
   who approved and their limit. Services into PP&E with no capital request = policy breach; RED when one preparer
   did it repeatedly (round amounts, quarter ends) and it was not moved back. *Look-alike:* equipment accruals with an
   asset number; transfers moved back.
7. **Stock counted but isn't there (K1–K3)** — count sheet: who counted, tally vs recount, amended quantities and their
   reason, third-party/customer stock and its confirmation; movements for the gain. *Look-alike:* corrections with a
   reason on file (the "… correction" entries after quarter end).
8. **Sales in the wrong period (SA1/SA2)** — incentive statement: Booked − (that rep's goods shipped after year end +
   credits after the period) vs Target, and Payout. *Look-alike:* service orders (never ship), real returns.

## 6. Accusing (final)

1. `rules.py` shows RED for one person (or §5.6–8 read by hand) and the RULES.md §10 standard holds.
2. Copy the cited documents from the RED lines (`data/final/findings.json` has them per person); cite **only** the
   scheme's entries.
3. `python scripts/accuse.py final data/final/accusations/<name>.json --confirm-final` (validates documents were
   received and field limits, files, logs to `data/final/accusations.jsonl`).
4. Anything AMBER at 13:30 stays unfiled.

## 7. Tools

| Script | Purpose |
|---|---|
| `load_clickhouse.py <ds>` | ledger + record CSVs into ClickHouse, records unpacked to `data/<ds>/records` |
| `params.py <ds>` | thresholds and control accounts read from the company's own records/data |
| `screens.py <ds>` | free screens + schema self-check → `screens.md`, **`plan.csv`**, practice recall check |
| `pbc.py <ds> IDs \| --plan N \| --file f [--only kinds] [--only-these] [--no-index]` | cached PBC requests + downloads + text + index |
| `ocr.py <ds> [--kinds k1,k2]` | scanned receipts / PDFs via Gemini, kept only when two models agree → `data/<ds>/ocr/` |
| `rules.py <ds> [--person "Name"]` | the rule engine → console + `findings.json` |
| `links.py <ds>` / `actions.py <ds>` | people ↔ outside parties / change log × access rights |
| `show.py <ds> IDs [-k kinds]` | print an entry's documents |
| `accuse.py <ds> file.json [--confirm-final]` | validated accusation |
| `ch.py "SQL"` | ad-hoc ClickHouse |

Harness interface (e.g. the Gemini harness or a UI): read `plan.csv` (what to request and why), write OCR text to
`data/<ds>/ocr/<document_id>.txt`, read `findings.json` (person → level, rule, entry, fact, documents).

Secrets: `teamtoken.txt` and `.env` (ClickHouse key, Gemini key) are git-ignored — get them from the team, never
commit them.
