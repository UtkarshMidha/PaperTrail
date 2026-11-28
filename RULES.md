# PaperTrail rule catalog — company-agnostic, deterministic

Every rule is written in terms of **document fields, roles, access rights and relationships** — never names, IDs,
amounts or accounts of a specific company. Thresholds come from the company's own records at run time (authority
matrix, policies, delegations, disclosures register, access rights, observed auto-approval limit).

**Levels:** **RED** = accusation-grade fact about one person · **AMBER** = lead (request the one entry that settles it)
· **GREEN** = known innocent look-alike or trap (clears that person for that pattern).

## Validation on practice

| | |
|---|---|
| Accusations we filed | **5 — all correct** (cited entries matched: 18/18, 7/7, 21/21, 3/3, 11/11) |
| Culprits found | 5 of 6 |
| `rules.py` RED output | exactly the 5 confirmed culprits, **no one else** (100 % precision on practice) |
| Teammate accusations built on patterns only | 2 — both wrong → now GREEN rules (W3, E3) |

Implemented in `scripts/rules.py` (document rules), `scripts/screens.py` (free ledger screens), `scripts/actions.py`
(change log × access rights), `scripts/links.py` (people ↔ outside parties).

---

## 0. Where the facts live — one PBC unit returns the whole chain

| Request this entry | You get | Key fields |
|---|---|---|
| **supplier invoice** (never the payment) | PO, invoice, AP voucher, goods receipt, payment instruction, payee setup, account holder, vendor master, registry extract, contract, vendor bank-change history, approval record, correspondence, change log, bank statement | PO *Requested by, terms*; voucher *duplicate check result / overridden by*; receipt *signed by, stores log*; payment *beneficiary account, keyed manually by*; payee *address as keyed, set up from, entered by*; holder *account holder, holder address*; vendor master *remittance account, registered address, onboarded on*; registry *owners, officers, address*; change log *supplier onboarded by*; approval *receipt confirmation signed by p-…* |
| **payroll payslip** | payslip, payee setup, account holder, personnel file, bank-change history, timesheet, change log | *paid to account*; personnel *home address, household (name, relationship, address), payroll/expense account, hire/leave date, HR actions*; change log *record created by* |
| **expense claim** | claim form, receipts (HTML / scanned PDF / JPG), reimbursement account + holder, personnel file, **full claims list** | claim lines *(merchant, date, claimed)*, *approved by*; receipt *receipt no., total* |
| **manual wire / journal** | journal voucher, wire instruction, payee setup, registry extract, approval record, correspondence, change log | voucher *approval route, approval recorded by*; change log *"approved as p-…"* |
| **sales invoice** | sales order (release record), invoice, dispatch record, receipt advice, customer master, registry, contract, rep's bonus plan + incentive statement | *billing release overridden by*; dispatch *shipped on*; contract *type, term*; incentive *target, booked, payout, credited after period* |
| **stock count adjustment** | count sheet, movements | *counted by*, book vs counted |

---

## 1. People / payroll

| ID | Level | Rule | Practice |
|---|---|---|---|
| P1 | RED | A record **created by an HR/payroll user with no HR hire action** is paid into an account whose holder is in **that creator's household / at the creator's home** | ✅ validated |
| P2 | RED | Such a record is paid into the **creator's own former payroll account** (creator's bank-change history: old account) | ✅ validated |
| P3 | AMBER | Record created in-system with no HR hire action (alone) | supporting |
| P4 | AMBER (free) | Monthly gross ≥ 1.3× the median of the same job title (ghosts 2.5× / 1.7×, next person 1.25×) | ✅ screen found both ghosts |
| P5 | GREEN | Pay after a leave date with an HR action: rehire, resignation withdrawn, accrued-leave payout | ✅ 4 look-alikes |
| P6 | GREEN | Two **genuine co-resident employees** (same home address, normal hire history) sharing an account | ✅ 5 look-alikes |
| P7 | GREEN | Own expense/payroll account in a household member's name, set by the employee | ✅ |

## 2. Payees and manual wires

| ID | Level | Rule | Practice |
|---|---|---|---|
| W1 | RED | Payee **address as keyed = home/household address of the employee who keyed the account** and ≠ the payee's registered address | ✅ validated |
| W2 | RED | A person records a journal approval **"approved as" someone else** (override route) | ✅ validated |
| W3 | GREEN | Self-approved / override wires to a payee whose keyed address **=** its registered address and whose owners are unrelated — *the finance manager whose name appears is the trap* | ✅ (teammate accusation was wrong) |
| W4 | AMBER | Keyed payee address ≠ registered address → find whose address it is | method |

## 3. Suppliers

| ID | Level | Rule | Practice |
|---|---|---|---|
| S1 | RED | Supplier **bank-change notice to an account held by a person** in the filer's household; "reissued" invoices (altered numbers, receipts signed by the filer) paid there while the vendor master keeps the real account | ✅ validated |
| S2 | RED | Two suppliers redirected to the **same** account | ✅ (same case) |
| S3 | RED | Supplier's **account on file has holder address = an employee's home**, and that employee **requested the orders and signed receipts with no stores log**, undeclared | ✅ validated |
| S4 | GREEN | Interest **declared** in the disclosures register (supplier column **or** entity named in the free text) | ✅ 3 look-alikes |
| S5 | GREEN | Receivables **assigned to a factor** (notice reason names factoring/assignment; holder not linked to staff) | ✅ 3 look-alikes |
| S6 | AMBER | Undeclared household/address link, **no role** in the party's transactions | 7 look-alikes |
| S7 | AMBER | Undeclared link; employee **only brought the supplier in** (often years earlier, even without the onboarding right) | 2 identical cases → not accusable |
| S8 | AMBER | Owner/officer has the same name as an employee, nothing else matches | 2 look-alikes |

## 4. Purchase-to-pay

| ID | Level | Rule | Practice |
|---|---|---|---|
| A1 | AMBER → **trap** | Duplicate check overridden without a documented reason — the AP clerk is the trap unless money was diverted; accuse whoever controls the destination account / signed the receipts | ✅ (clerk not a culprit) |
| A2 | GREEN | Override **with** correspondence explaining staged billing · duplicate **voided before payment** · supplier **refund** received · "correction of keying error" | ✅ |
| A3 | AMBER | Requester signed the receipt and stores logged nothing (goods) → RED only with an S3-type account/ownership link | ✅ (1 culprit, 2 look-alikes without link) |
| A4 | AMBER (free) | Goods invoice below the auto-approval line that still needed an approver = no stores match or duplicate flag | ✅ screen pointed at the culprit's invoices |
| A5 | AMBER (free) | Same supplier + amount, altered invoice number (suffix/prefix/transposed digits), **both paid** | ✅ screen |
| A6 | AMBER | "Please prioritise X in the next run" / "delivered direct, I signed the receipts myself" | supporting |
| A7 | — | Split purchases / price drift / fast payment alone | tested, no case in practice |

## 5. Expenses

| ID | Level | Rule | Practice |
|---|---|---|---|
| E1 | RED | **Claim line > receipt total**, repeated across claims, never queried or repaid, while peers' receipts match to the cent | ✅ validated |
| E2 | AMBER (free) | Claims just under the second-approval line **with cents** (receipted) — rank claimants, compare their receipts | ✅ screen ranked the culprit first |
| E3 | GREEN | Whole-dollar daily allowances just under the line (no receipt required), even several per day | ✅ (teammate accusation was wrong) |
| E4 | GREEN | Mismatch queried by AP and repaid ("repayment of overclaimed amount") | ✅ |
| E5 | GREEN | Executive self-approved claims whose receipts match | ✅ |

## 6. Sales

| ID | Level | Rule | Practice |
|---|---|---|---|
| SA1 | AMBER | Billing released before shipment under an **expired** advance-billing contract | found (2 invoices), not bonus-critical |
| SA2 | RED | Rep's Booked minus (billed-before-shipment shipped after period + credited after period) **< Target** while Payout > 0 | method |
| SA3 | AMBER | Customer receipt paid from an account the company itself pays (round trip). Shared owner alone = GREEN | tested, none |
| SA4 | GREEN | "Service credit agreed" credit notes (no stock back); "goods returned" credits with stock back; AR releasing holds on in-period manual invoices | ✅ |

## 7. Inventory / assets / one-offs

| ID | Level | Rule | Practice |
|---|---|---|---|
| I1 | — | Count vs movement listing reconciliation | **rejected**: listings omit movement types (every item fails) |
| I2 | — | "Counted at a site with no receipt" | **rejected**: 72 % of lines (opening stock) |
| I3 | AMBER | Fixed-asset invoice whose PO items are services/repairs | tested: all genuine equipment |
| I4 | GREEN | Property purchase / dividend paid to the registered counterparty per board resolution | ✅ |

## 8. Free reconciliations (records vs ledger — all clean in practice, keep them)

Insurance instalments = schedule · rent = lease (landlord, amount, renewal) · tax remittances = filings register ·
payroll funding = net pay · accruals reversed once · trial balance = ledger (excluding opening entry) · payment runs on
policy days · approvals within the authority matrix · self-approvals inside delegation windows · supplier refunds of
duplicates.

## 9. Accusation standard (all must hold)

1. **One person**, ≥ 2 **independent identifiers** (home address, household member, bank account, keyed / entered /
   created / recorded-by, registry ownership). Never a name match alone.
2. That person **acted** in the cited entries (created the record, keyed the account, filed the bank notice, requested,
   signed the receipt, claimed).
3. The pattern's look-alike and trap are ruled out (GREEN rules).
4. Cite **only the scheme's own entries** — precision of entries is scored.
5. 6–20 documents: the **act**, the **link**, the **who**.
6. Reasoning names documents and says why the innocent explanation fails.

**Accuse the person who controls where the money lands and performed the act** — not the clerk who keyed it, not the
approver whose name someone else recorded.
