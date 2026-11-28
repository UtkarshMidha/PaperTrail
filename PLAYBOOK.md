# PaperTrail — final-day runbook (Cortea track)

Goal: **find the people, cite only their entries, spend the fewest PBC units, accuse nobody innocent.**
Rules live in [RULES.md](RULES.md) (company-agnostic). This file is the order of work.

Practice result with these rules: **5 accusations filed, 5 correct, every cited entry matched; `rules.py` flagged
exactly those 5 people and no one else.** Two pattern-only teammate accusations were wrong and are now GREEN rules.

---

## 0. Scoring facts

- `POST /pbc` costs **1 unit per transaction ID, every time** → `scripts/pbc.py` caches every answer; **one person runs
  PBC requests** (or everyone uses the same `data/final/pbc` cache) — a teammate re-asking pays again.
- Downloads, usage, accusations, 422 rejections and Idempotency-Key replays are free; 60 requests/min **including
  downloads**.
- Final accusations stand until withdrawn (`DELETE /api/final/accuse/{id}`) and wrong ones cost. Withdraw anything you
  stop believing before 14:00.

## 1. 09:00 — free (0 units)

```powershell
python scripts/load_clickhouse.py final          # ledger + record CSVs into ClickHouse
python scripts/screens.py final                  # schema self-check + all free screens -> data/final/screens.md
```
If the schema self-check prints **ZERO** for a family, the memo template changed: adapt that screen before trusting it.
Read the records (free): disclosures register, delegations, authority matrix, access rights, policies.

## 2. Unit plan — cheapest path per pattern (practice cost in brackets)

| # | Pattern | Free screen → what to request | Units in practice | Confirm with rule |
|---|---|---|---|---|
| 1 | Ghost employees | **S4** pay outliers → 1 payslip each; then the record creator's payslip | 3 | P1/P2 |
| 2 | Duplicates paid into an employee's household | **S1** altered-number pairs both paid → **later** entry, one per supplier; then the bank-notice filer's payslip | ~11 | S1/S2 |
| 3 | Employee-linked supplier with fake deliveries | **S1b** small goods invoices needing approval → one per supplier; then the requester's payslip | ~15 | S3 + A3 |
| 4 | Payee keyed with an employee's address | **S3** recurring single-preparer payees → one wire per payee; then preparers' payslips | ~25 | W1/W2 |
| 5 | Expense overclaims | **S6b** near-limit claims with cents → 3 claims for each of the top 3 claimants; compare receipts (OCR scans) | ~9 | E1 |
| 6 | Sales / bonus | **S9** → one sales entry per rep (incentive statement) | ~8 | SA2 |

Practice total for the 5 found schemes ≈ **70 units**. The final is ~10× larger with 20 people: expect **~250–350**,
spent in this order (highest yield per unit first). After **every** batch:

```powershell
python scripts/pbc.py final GJ-... GJ-...        # cached, one ID per call, idempotent, downloads + text
python scripts/rules.py final                    # RED / AMBER / GREEN per person
python scripts/links.py final                    # people <-> outside parties
python scripts/actions.py final                  # change-log actions vs access rights
```

## 3. Decision tree

```mermaid
flowchart TD
    S[Free screen hit] --> R[Request the one richest entry]
    R --> E{rules.py}
    E -- RED for one person --> C{Accusation standard RULES.md section 9}
    E -- AMBER --> N[Request the ONE entry that supplies the missing link: usually the person's payslip = personnel file]
    N --> E
    E -- GREEN only --> D[Drop: look-alike or trap]
    C -- all 6 hold --> A[Write JSON, python scripts/accuse.py final x.json --confirm-final]
    C -- any fails --> N
```

## 4. Worked patterns from practice (generic shape — names will differ)

1. **Ghost employees** — an HR user created two records with no HR hire action, paid ~2× the title median; one salary
   went to the creator's partner's account (same home address), the other to the creator's own old payroll account.
   *Look-alikes:* rehires, withdrawn resignations, leave payouts, co-resident employees sharing an account.
2. **Payee with an employee's address** — a GL accountant set up a payee whose keyed address was his own home (registry
   showed the real firm elsewhere) and recorded the approval in his manager's name. *Trap:* the manager whose name was
   used; *look-alike:* the manager's own self-approved wires to real firms (teammate accused him — wrong).
3. **Reissued invoices paid to a partner** — a department manager filed bank-change notices moving two suppliers to his
   partner's account, then "reissued" invoices (altered numbers, receipts signed by him) were paid there; the vendor
   master kept the real account. *Trap:* the AP clerk who keyed and overrode duplicates.
4. **Employee-linked supplier** — a department manager brought a supplier in, requested every order, signed three
   receipts with no stores log (paid in 1–4 days), and the supplier's account on file had her home address; undeclared.
   *Look-alikes:* buyers signing receipts for real suppliers with no ownership/account link; declared interests.
5. **Expense overclaims** — claim lines larger than the attached receipts on 11 claims, several pushed just under the
   second-approval line; peers' receipts matched exactly. *Look-alike:* whole-dollar daily allowances under the line
   (teammate accused — wrong); overclaims queried and repaid.

## 5. Accusing (final)

1. `rules.py` shows RED for one person and the §9 standard holds.
2. Copy the cited documents from the RED lines; cite **only** the scheme's entries.
3. `python scripts/accuse.py final data/final/accusations/<name>.json --confirm-final` (validates documents were received,
   field limits, then files and logs to `data/final/accusations.jsonl`).
4. Anything AMBER at 13:30 stays unfiled.

## 6. Tools

| Script | Purpose |
|---|---|
| `load_clickhouse.py <ds>` | load ledger + records into ClickHouse |
| `screens.py <ds>` | free screens + schema self-check |
| `pbc.py <ds> IDs [--only kinds] [--only-these] [--no-index]` | cached PBC requests + downloads + text + index |
| `rules.py <ds> [--person "Name"]` | the rule engine |
| `links.py <ds>` / `actions.py <ds>` | link finder / change-log × access rights |
| `show.py <ds> IDs [-k kinds]` | print an entry's documents |
| `accuse.py <ds> file.json [--confirm-final]` | validated accusation |
| `ch.py "SQL"` | ad-hoc ClickHouse |

Secrets: `teamtoken.txt` and `.env` (ClickHouse key) are git-ignored — get them from the team, never commit them.
