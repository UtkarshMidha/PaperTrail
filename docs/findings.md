# PaperTrail findings: practice case (Sat 28 Nov 2026)

## Results

Rules in `scripts/rules.py` found 5 of the 6 practice culprits with 5 accusations, all correct. The 2 wrong accusations on record were pattern-only ones sent before the rules existed.

| Culprit | Scheme | Cited entries counted by Cortea |
| --- | --- | --- |
| Lucas K. Fairmore | Two invented employees on payroll | 18 of 18 |
| Cyrus C. Halworth | Outside payee set up with his own home address | 7 of 7 |
| Callum E. Northwood | Reissued invoices paid to his partner's account | 21 of 21 |
| Nora S. Keston | Supplier banking at her home; deliveries never received | 3 of 3 |
| Emil K. Merwood | Expense claims higher than the receipts | 11 of 11 |

Wrong (pattern only, before the rules): Kofi D. Mercombe (self-approved wires), Leslie K. Dunman (claims just under €500).

## With and without PaperTrail (practice, 6 culprits)

| Metric | Normal auditor (no PaperTrail) | PaperTrail, rules replayed | Team's actual record |
| --- | --- | --- | --- |
| PBC units | 795 (one per flagged entry) | ~12 to confirm; ~70 with clearing look-alikes | 1,982 |
| PBC requests (≤3 IDs each) | ~265 | ~4–24 | 1,967 |
| Accuse requests | 12 | 5 | 7 |
| Correct / wrong | at most 2 / at least 10 | 5 / 0 | 5 / 2 |
| Precision (correct ÷ accused) | ≤ 17% | 100% | 71% |
| Recall (found ÷ 6) | ≤ 33% | 83% | 83% |
| Units per correct accusation | ≥ 398 | ~2.4 (~14 with clearing) | 396 |

- Normal auditor = calculated, not run: screen the ledger (10 exploratory rules flag 795 entries), buy documents for every flagged entry, accuse whoever keyed the line (12 people; 90% of flags sit on 5 finance staff). Of those 12, only Halworth is a confirmed culprit; Mercombe and Dunman came back wrong.
- PaperTrail replayed = estimate (one free-screen-flagged entry plus the person's payslip per case), not a timed run.
- Team record = from the API (`GET /usage`, `GET /accuse`); most units were deliberate bulk fetching to build the rules.
- Caveat: the 100% precision is on the same practice data used to build the rules. The Final is the first unseen test.

## Rules in the repo (29 checks, 28 codes)

RED = enough to accuse (always a personal link to the money), AMBER = lead, GREEN = clears a look-alike.

| Area | RED | AMBER | GREEN | Total |
| --- | --- | --- | --- | --- |
| Payroll | PAY1, PAY2 | PAY1a, PAY1b, PAY2a, PAY3 | PAY1g, PAY2g, PAY5 | 9 |
| Suppliers | SUP1, SUP2, SUP7 | SUP1a, SUP3, SUP4n, SUP6, SUP7a, SUP8 | SUP1g, SUP7 (declared) | 11 |
| Wires and payees | WIR1, WIR2 | WIR3 | WIR1g | 4 |
| Accounts payable | — | AP1 (GREEN if reason documented), AP2, AP3 | — | 3 |
| Expenses | EXP2 | EXP1 | — | 2 |
| Total | 8 | 15 | 6 | 29 |

## Benefit for Cortea

1. Fewer document requests: ~12 units for 5 correct cases vs ~795 for at most 2. It tells the auditor which file to ask for next, inside Cortea's file-request tracking.
2. No unsupported accusations: 0 wrong with the rules vs 2 pattern-only. Matches revised ISA 240 documentation and avoids § 186 StGB risk.
3. Fits "AI supports. Auditors decide.": every finding cites its source documents; only the auditor's click accuses.
4. Cheap at scale: plain code over structured documents, no model tokens.

Note: the repo has `load_clickhouse.py`; the pitch doc lists ClickHouse as cut. Confirm with the team.
