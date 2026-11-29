# Ledger screens for `practice`

Parameters (from the company's own records/data): {"expense_second_approval": 500.0, "payment_run_weekdays": [2, 4], "authority_limit_values": [5000.0, 10000.0, 25000.0, 50000.0, 250000.0], "goods_auto_approval_limit": 25000, "fiscal_year_end": "2025-12-31", "pay_outlier_ratio": 1.3}

## Schema self-check (ZERO = that family is absent or its template changed)

- OK   AP invoices ('<supplier> inv <number>'): 14672
- OK   AP payments ('pymt - <supplier> inv <number>'): 14660
- OK   manual wires ('Wire payment - <payee> ...'): 1294
- OK   payroll ('Payroll <period> employee <no>'): 16968
- OK   expense claims ('Expense claim ...'): 5562
- OK   sales invoices with rep ('... inv INV-... SR <no>'): 22071
- OK   credit notes ('... credit note ...'): 535
- OK   stock count adjustments: 48
- ZERO capitalisation journals ('... property and equipment ...'): 0

## S1 [S1 S2 A5] Same supplier + amount paid twice under an altered invoice number (suffix/prefix/separator)
10 rows

| supplier | pairs | total | keyed_by | voids_or_corrections | altered_numbers | request_this | first | last |
|---|---|---|---|---|---|---|---|---|
| Holwood Fasteners Inc | 10 | 59509 | ['Mei P. Hartson'] | 0 | ['IN915557R', 'IN668569-A', 'IN600140-1', 'IN888155-1'] | GJ-2025-0027355 | 2025-02-17 | 2025-09-02 |
| Torwick Power Systems Inc | 7 | 78601 | ['Mei P. Hartson'] | 0 | ['INV-476954-A', 'INV-818115-1', 'INV-369890/2', 'INV-849799-1'] | GJ-2025-0035892 | 2025-02-17 | 2025-11-11 |
| Yarview Consulting Ltd | 6 | 11481 | ['Mei P. Hartson'] | 0 | ['A493425-1', 'A872268R', 'R-A212923', 'A684927/2'] | GJ-2025-0028954 | 2025-03-10 | 2025-09-18 |
| Vexford Security LLC | 5 | 5737 | ['Mei P. Hartson'] | 0 | ['A-IN459301', 'IN402865R', 'IN917880-1', 'R-IN363730'] | GJ-2025-0033888 | 2025-05-05 | 2025-10-28 |
| Quorview Staffing Co | 4 | 29457 | ['Mei P. Hartson'] | 0 | ['2025-351741/2', 'A-2025-680250', 'A-2025-783380', '2025-168858-A'] | GJ-2025-0029311 | 2025-02-24 | 2025-09-23 |
| Iskvard Actuators Co | 4 | 20309 | ['Mei P. Hartson'] | 0 | ['A143838R', 'CR-A697258', 'A620365R', 'A704715-1'] | GJ-2025-0034219 | 2025-02-19 | 2025-10-29 |
| Paxbridge Legal Services Co | 4 | 16028 | ['Aisha V. Blackwick'] | 0 | ['A-INV-821496', 'R-INV-747501', 'INV-670886/2', 'CR-INV-682371'] | GJ-2025-0033853 | 2025-03-03 | 2025-10-28 |
| Estmont Castings Co | 3 | 3431 | ['Mei P. Hartson'] | 0 | ['2025-504617-A', 'R-2025-691487', 'CR-2025-184339'] | GJ-2025-0025393 | 2025-02-10 | 2025-08-18 |
| Northfield Radiation Electronics Inc | 2 | 14583 | ['Mei P. Hartson'] | 0 | ['A233490/2', 'A450872-1'] | GJ-2025-0015666 | 2025-05-27 | 2025-05-27 |
| Wexley Consulting Co | 1 | 2990 | ['Mei P. Hartson'] | 0 | ['A955112-1'] | GJ-2025-0014321 | 2025-05-12 | 2025-05-12 |

## S1b [A4 A3 S3] Goods invoices below the observed auto-approval line that still needed an approver (no stores match / duplicate flag)
25 rows

| supplier | approved_small | n | request_these |
|---|---|---|---|
| Pellwell Fasteners Ltd | 8 | 27 | ['GJ-2025-0007113', 'GJ-2025-0022410', 'GJ-2025-0003727'] |
| Holwood Fasteners Inc | 10 | 35 | ['GJ-2025-0016258', 'GJ-2025-0020494', 'GJ-2025-0018913'] |
| Monwell Optics Co | 2 | 10 | ['GJ-2025-0038572', 'GJ-2025-0032556'] |
| Estmont Castings Co | 5 | 32 | ['GJ-2025-0003755', 'GJ-2025-0025393', 'GJ-2025-0014977'] |
| Torwick Power Systems Inc | 7 | 62 | ['GJ-2025-0031120', 'GJ-2025-0004550', 'GJ-2025-0007740'] |
| Estshire Composites Ltd | 1 | 10 | ['GJ-2026-0042922'] |
| Iskvard Actuators Co | 4 | 46 | ['GJ-2025-0034219', 'GJ-2025-0004828', 'GJ-2025-0023335'] |
| Northfield Radiation Electronics Inc | 3 | 35 | ['GJ-2025-0033475', 'GJ-2025-0012148', 'GJ-2025-0027511'] |
| Ravmark Optics Ltd | 1 | 14 | ['GJ-2025-0024040'] |
| Zenmont Actuators LLC | 2 | 30 | ['GJ-2025-0003726', 'GJ-2025-0020653'] |
| Junington Castings Ltd | 2 | 32 | ['GJ-2025-0040078', 'GJ-2025-0028520'] |
| Kilview Radiation Electronics Co | 1 | 17 | ['GJ-2025-0002614'] |
| Varpoint Radiation Electronics Inc | 2 | 37 | ['GJ-2025-0027568', 'GJ-2025-0000744'] |
| Lorland Castings LLC | 1 | 20 | ['GJ-2025-0011893'] |
| Jundale Power Systems Ltd | 1 | 21 | ['GJ-2025-0021737'] |
| Grenwell Radiation Electronics Co | 1 | 21 | ['GJ-2025-0016038'] |
| Braxley Bearings Co | 1 | 21 | ['GJ-2025-0020461'] |
| Coriton Seals Ltd | 1 | 21 | ['GJ-2025-0025228'] |
| Northmill Seals LLC | 1 | 22 | ['GJ-2025-0035389'] |
| Monwick Actuators LLC | 1 | 22 | ['GJ-2025-0004991'] |
| Belwell Seals Co | 1 | 22 | ['GJ-2025-0040499'] |
| Ternport Composites Co | 1 | 23 | ['GJ-2025-0013288'] |
| Jorbar Power Systems Co | 1 | 23 | ['GJ-2025-0021151'] |
| Camwell Fasteners Co | 1 | 23 | ['GJ-2025-0038626'] |
| Elkham Castings LLC | 1 | 24 | ['GJ-2025-0011175'] |

## S2 [A2 (look-alike)] Voided / corrected AP entries per supplier (honest duplicates caught)
15 rows

| supplier | kind | n | by |
|---|---|---|---|
| Grenway Alloys Ltd | Void duplicate entry | 14 | ['Mei P. Hartson'] |
| Grenwick Facilities Ltd | Correction of keying error | 2 | ['Mei P. Hartson'] |
| Fenshire Seals Ltd | Correction of keying error | 2 | ['Mei P. Hartson'] |
| Grenwell Radiation Electronics Co | Void duplicate entry | 1 | ['Mei P. Hartson'] |
| Havway Optics Ltd | Correction of keying error | 1 | ['Mei P. Hartson'] |
| Nevstone Legal Services Ltd | Correction of keying error | 1 | ['Mei P. Hartson'] |
| Grenstone Energy Corp | Correction of keying error | 1 | ['Aisha V. Blackwick'] |
| Iskiton Propellant Systems LLC | Correction of keying error | 1 | ['Mei P. Hartson'] |
| Braxhaven Thermal Materials Inc | Correction of keying error | 1 | ['Aisha V. Blackwick'] |
| Rinport Fasteners LLC | Correction of keying error | 1 | ['Aisha V. Blackwick'] |
| Ulwell Alloys Inc | Correction of keying error | 1 | ['Mei P. Hartson'] |
| Kilbridge Freight Corp | Correction of keying error | 1 | ['Mei P. Hartson'] |
| Grencliff Optics Ltd | Correction of keying error | 1 | ['Aisha V. Blackwick'] |
| Moncliff Cleaning Ltd | Correction of keying error | 1 | ['Aisha V. Blackwick'] |
| Yargate Seals Ltd | Correction of keying error | 1 | ['Mei P. Hartson'] |

## S3 [W1 W2 W4 W5] Recurring manual-wire payees outside the supplier list with a SINGLE preparer (normal recurring payees have many)
18 rows

| payee | n | total | preparer | approvers | self_appr | kind | request_this |
|---|---|---|---|---|---|---|---|
| Varcrest Research | 15 | 223742 | Kofi D. Mercombe | ['Jordan G. Thornbrook'] | 0 | payment  | GJ-2025-0001066 |
| Torham Capital | 14 | 289979 | Kofi D. Mercombe | ['Jordan G. Thornbrook'] | 0 | payment  | GJ-2025-0003054 |
| Northford Agency | 13 | 236715 | Kofi D. Mercombe | ['Jordan G. Thornbrook'] | 0 | payment  | GJ-2025-0001668 |
| Ostside Realty | 13 | 190786 | Kofi D. Mercombe | ['Kofi D. Mercombe'] | 13 | payment  | GJ-2025-0003322 |
| Elkstone Advisors | 13 | 238191 | Kofi D. Mercombe | ['Jordan G. Thornbrook'] | 0 | payment  | GJ-2025-0000892 |
| Havmere Agency | 11 | 148373 | Kofi D. Mercombe | ['Jordan G. Thornbrook'] | 0 | payment  | GJ-2025-0001724 |
| Ulham Estates | 10 | 191495 | Kofi D. Mercombe | ['Jordan G. Thornbrook'] | 0 | payment  | GJ-2025-0001764 |
| Lormont Planning | 10 | 106296 | Kofi D. Mercombe | ['Kofi D. Mercombe'] | 10 | payment  | GJ-2025-0001475 |
| Lorfield Brokers | 8 | 119630 | Kofi D. Mercombe | ['Jordan G. Thornbrook'] | 0 | payment  | GJ-2025-0009852 |
| Iskvard Brokers | 8 | 153698 | Kofi D. Mercombe | ['Jordan G. Thornbrook'] | 0 | payment  | GJ-2025-0003587 |
| Nevley Agency | 7 | 159281 | Kofi D. Mercombe | ['Jordan G. Thornbrook'] | 0 | payment  | GJ-2025-0007895 |
| Jorbrook Architects | 7 | 74801 | Cyrus C. Halworth | ['Kofi D. Mercombe'] | 0 | payment  | GJ-2025-0000884 |
| Cambar Agency | 6 | 188073 | Kofi D. Mercombe | ['Kofi D. Mercombe'] | 6 | payment  | GJ-2025-0001650 |
| Ternfield Studio | 6 | 136764 | Kofi D. Mercombe | ['Jordan G. Thornbrook'] | 0 | payment  | GJ-2025-0006882 |
| Moncrest Ventures | 6 | 88947 | Kofi D. Mercombe | ['Jordan G. Thornbrook'] | 0 | payment  | GJ-2025-0000880 |
| Campoint Planning | 6 | 96872 | Kofi D. Mercombe | ['Jordan G. Thornbrook'] | 0 | payment  | GJ-2025-0008000 |
| Lorford Counsel | 5 | 1869 | Clara N. Merwell | ['Clara N. Merwell'] | 5 | payment  | GJ-2025-0003082 |
| Nevridge Recruitment | 5 | 71788 | Kofi D. Mercombe | ['Jordan G. Thornbrook'] | 0 | payment  | GJ-2025-0003055 |

## S4 [P1 P2 P3 P4] Pay above 1.3x the job-title median (new_in_year = record first paid after the ledger opens)
2 rows

| name | title | monthly_gross | title_median | ratio | first | new_in_year | payslips | request_this |
|---|---|---|---|---|---|---|---|---|
| Wei T. Cromwood | Maintenance engineer | 10770 | 4282 | 2.51 | 2025-05 | 1 | 9 | GJ-2025-0015788 |
| Kenji W. Everford | Production technician | 7478 | 4492 | 1.66 | 2025-05 | 1 | 9 | GJ-2025-0015702 |

## S4c [P1 P3] In-year records with no footprint (never prepared or approved anything) and flat pay (no overtime/shift variation): ghost-like
2 rows

| name | title | first | payslips | pay_cv | request_this |
|---|---|---|---|---|---|
| Kenji W. Everford | Production technician | 2025-05 | 9 | 0 | GJ-2025-0015702 |
| Wei T. Cromwood | Maintenance engineer | 2025-05 | 9 | 0 | GJ-2025-0015788 |

## S4b [(threshold check)] Distribution of pay / title median (the outlier line should sit in a natural gap)
8 rows

| ratio_bucket | employees |
|---|---|
| 0.7 | 5 |
| 0.8 | 60 |
| 0.9 | 101 |
| 1 | 100 |
| 1.1 | 74 |
| 1.2 | 8 |
| 1.6 | 1 |
| 2.5 | 1 |

## S5 [P5 (look-alike) / P1] Paid after a 'final pay' (rehire / withdrawn resignation have HR actions; several months later = ghost-like)
4 rows

| emp | name | final_pay | later_payslips | request_this |
|---|---|---|---|---|
| 158341 | Clara Y. Whitson | 2025-07 | 6 | GJ-2025-0026101 |
| 700018 | Alex R. Thornton | 2025-07 | 4 | GJ-2025-0029907 |
| 904258 | Victor Y. Merbrook | 2025-04 | 1 | GJ-2025-0015983 |
| 505207 | Peter M. Dunwick | 2025-07 | 1 | GJ-2025-0026223 |

## S6 [E2] Expense claims just under the second-approval line (500) WITH cents (receipted) vs whole amounts (allowances = look-alike)
15 rows

| who | claims | near_limit_cents | near_limit_whole | just_over | request_these |
|---|---|---|---|---|---|
| Lena T. Winley | 43 | 11 | 0 | 0 | ['GJ-2025-0002721', 'GJ-2025-0004363', 'GJ-2025-0004841', 'GJ-2025-0011889', 'GJ |
| Esme D. Northwell | 37 | 11 | 0 | 0 | ['GJ-2025-0001279', 'GJ-2025-0008180', 'GJ-2025-0011919', 'GJ-2025-0013393', 'GJ |
| Emil K. Merwood | 79 | 19 | 0 | 1 | ['GJ-2025-0001704', 'GJ-2025-0003641', 'GJ-2025-0010493', 'GJ-2025-0010834', 'GJ |
| Robin P. Fenfield | 59 | 11 | 0 | 1 | ['GJ-2025-0005916', 'GJ-2025-0007445', 'GJ-2025-0011326', 'GJ-2025-0011449', 'GJ |
| Omar F. Carrman | 84 | 11 | 0 | 2 | ['GJ-2025-0004654', 'GJ-2025-0005043', 'GJ-2025-0007373', 'GJ-2025-0008107', 'GJ |
| Nora L. Oakford | 26 | 2 | 0 | 0 | ['GJ-2025-0010537', 'GJ-2026-0044140'] |
| Mateo D. Garwick | 34 | 2 | 12 | 0 | ['GJ-2025-0024577', 'GJ-2025-0028776'] |
| Vera D. Cromton | 26 | 2 | 0 | 0 | ['GJ-2025-0007360', 'GJ-2025-0031052'] |
| Diego C. Blackley | 87 | 5 | 0 | 4 | ['GJ-2025-0021300', 'GJ-2025-0027396', 'GJ-2025-0027646', 'GJ-2025-0030262', 'GJ |
| Aisha A. Langwell | 81 | 4 | 0 | 3 | ['GJ-2025-0022151', 'GJ-2025-0026616', 'GJ-2025-0032033', 'GJ-2025-0040082'] |
| Peter L. Pemmore | 36 | 2 | 0 | 1 | ['GJ-2025-0006832', 'GJ-2025-0007606'] |
| Anton L. Thornwick | 41 | 2 | 0 | 1 | ['GJ-2025-0019716', 'GJ-2025-0032953'] |
| Bruno L. Caldworth | 23 | 1 | 0 | 0 | ['GJ-2025-0002849'] |
| Mei G. Drayford | 31 | 1 | 0 | 0 | ['GJ-2025-0008951'] |
| Fatima D. Oakby | 31 | 2 | 0 | 2 | ['GJ-2025-0029101', 'GJ-2025-0034196'] |

## S6c [E6] Same employee claims the same amount to the cent on two different claims (one receipt claimed twice?)
0 rows


## S7 [E4 (look-alike)] Repayments of overclaimed amounts (caught and repaid)
2 rows

| entry | posting_date | memo | preparer |
|---|---|---|---|
| GJ-2025-0021317 | 2025-07-10 | Repayment of overclaimed amount EC-5994 employee 452148 | Nico D. Garfield |
| GJ-2025-0032626 | 2025-10-20 | Repayment of overclaimed amount EC-6630 employee 351462 | Dev B. Greenley |

## S8 [A3 S3 (worked example)] Supplier paid within 7 days although its own median is >= 25 days, AND small goods invoices needed approval
3 rows

| supplier | median_days | fast | n | approved_small | request_this |
|---|---|---|---|---|---|
| Ostmark Actuators Inc | 32 | 4 | 120 | 3 | GJ-2025-0020869 |
| Rinport Fasteners LLC | 32 | 4 | 129 | 3 | GJ-2025-0003337 |
| Varburn Alloys LLC | 47 | 3 | 183 | 3 | GJ-2025-0014049 |

## S9 [SA1 SA2] Sales booked in December and credited in the month after year end (same customer and amount), by sales rep
3 rows

| rep | credited_invoices | credited | q4_booked | share | request_this | dec_invoices |
|---|---|---|---|---|---|---|
| Omar F. Carrman | 4 | 42775 | 6865367 | 0 | GJ-2025-0041383 | ['GJ-2025-0040585', 'GJ-2025-0040464', 'GJ-2025-0041383', 'GJ-2025-0040125'] |
| Rafael N. Blackmore | 1 | 4137 | 1806268 | 0 | GJ-2025-0039804 | ['GJ-2025-0039804'] |
| Diego T. Stanwood | 1 | 4101 | 3920143 | 0 | GJ-2025-0040193 | ['GJ-2025-0040193'] |

## S9a [SA1 SA2] Goods billed in the last quarter but shipped after year end (COGS relief 'on shipment ... for INV' dated later), by rep
1 rows

| rep | q4_booked | shipped_after_year_end | amount | share | request_this | early_entries |
|---|---|---|---|---|---|---|
| Rafael N. Blackmore | 1614638 | 2 | 27594 | 0.01 | GJ-2025-0041419 | ['GJ-2025-0040369', 'GJ-2025-0041419'] |

## S10 [SA4] Large credit notes (who keyed, who approved)
15 rows

| entry | d | m | prep | appr | amt |
|---|---|---|---|---|---|
| GJ-2025-0024102 | 2025-08-04 | Orlcliff Prospecting Corp credit note CN-37698 | Laura E. Winwood | Robert E. Langman | 357612 |
| GJ-2025-0041417 | 2025-12-29 | Ternwood Deep Space Mining LLC credit note CN-40594 | Dev K. Mercombe | Aisha R. Garcombe | 236998 |
| GJ-2025-0003634 | 2025-02-06 | Estside Mining Consortium LLC credit note CN-34391 | Dev K. Mercombe | Aisha R. Garcombe | 82503 |
| GJ-2025-0025475 | 2025-08-19 | Quorbar Mining LLC credit note CN-37942 | Dev K. Mercombe | Aisha R. Garcombe | 54245 |
| GJ-2025-0010728 | 2025-04-10 | Ixwell Metals Ltd credit note CN-35535 | Laura E. Winwood | Aisha R. Garcombe | 50253 |
| GJ-2025-0039118 | 2025-12-08 | Paxland Resources Inc credit note CN-40237 | Laura E. Winwood | Aisha R. Garcombe | 49226 |
| GJ-2025-0011563 | 2025-04-21 | Paxland Extraction LLC credit note CN-35695 | Dev K. Mercombe | Aisha R. Garcombe | 47936 |
| GJ-2025-0018072 | 2025-06-12 | Belwood Extraction Co credit note CN-36762 | Dev K. Mercombe | Aisha R. Garcombe | 45774 |
| GJ-2025-0024763 | 2025-08-11 | Vexmark Survey Inc credit note CN-37828 | Dev K. Mercombe | Aisha R. Garcombe | 45695 |
| GJ-2025-0034040 | 2025-10-28 | Junvard Metals Co credit note CN-39348 | Laura E. Winwood | Aisha R. Garcombe | 44530 |
| GJ-2025-0013347 | 2025-05-02 | Junvard Metals Co credit note CN-35971 | Laura E. Winwood | Aisha R. Garcombe | 42332 |
| GJ-2025-0019301 | 2025-06-25 | Northstone Prospecting Inc credit note CN-36981 | Dev K. Mercombe | Aisha R. Garcombe | 34628 |
| GJ-2025-0021115 | 2025-07-09 | Fenridge Metals Inc credit note CN-37229 | Dev K. Mercombe | Aisha R. Garcombe | 32700 |
| GJ-2025-0006441 | 2025-03-04 | Havstone Extraction Inc credit note CN-34824 | Laura E. Winwood | Aisha R. Garcombe | 32439 |
| GJ-2025-0004649 | 2025-02-18 | Estridge Mining LLC credit note CN-34548 | Dev K. Mercombe | Aisha R. Garcombe | 31925 |

## S11 [W3 (look-alike)] Self-approved entries (preparer = approver) by person and kind
5 rows

| preparer | source | example | n | amt |
|---|---|---|---|---|
| Kofi D. Mercombe | General | Wire payment - Lormont Planning per agreement | 212 | 886019 |
| Clara N. Merwell | General | Accrual - rent and occupancy #-# | 156 | 647576 |
| Cyrus C. Halworth | General | Accrual - professional fees #-# | 136 | 545749 |
| Mateo Y. Thornley | Expense Claims | Expense claim EC-# employee # | 7 | 1971 |
| Robert E. Langman | Expense Claims | Expense claim EC-# employee # | 4 | 906 |

## S11b [W2 AUTH1] Journal approvals by a zero-limit role OUTSIDE any delegation window (delegations register)
1 rows

| appr | outside | total | self | request_this | memos |
|---|---|---|---|---|---|
| Clara N. Merwell | 5 | 1869 | 5 | GJ-2025-0009923 | ['Wire payment - Lorford Counsel monthly retainer', 'Wire payment - Lorford Coun |

## S12 [K1 K2 K3] Stock count adjustments: inventory_change > 0 = counted MORE than book (profit up), < 0 = loss
24 rows

| entry | d | m | prep | appr | inventory_change | request_this |
|---|---|---|---|---|---|---|
| GJ-2025-0030641 | 2025-09-30 | Stock count adjustment SC-2025-Q3-SITE-05 | Clara N. Merwell | Kofi D. Mercombe | 1948.84 | GJ-2025-0030641 |
| GJ-2025-0020055 | 2025-06-30 | Stock count adjustment SC-2025-Q2-SITE-05 | Clara N. Merwell | Kofi D. Mercombe | 1929.67 | GJ-2025-0020055 |
| GJ-2025-0030606 | 2025-09-30 | Stock count adjustment SC-2025-Q3-SITE-04 | Clara N. Merwell | Kofi D. Mercombe | 1183.65 | GJ-2025-0030606 |
| GJ-2025-0020161 | 2025-06-30 | Stock count adjustment SC-2025-Q2-SITE-07 | Clara N. Merwell | Kofi D. Mercombe | 841.56 | GJ-2025-0020161 |
| GJ-2025-0020039 | 2025-06-30 | Stock count adjustment SC-2025-Q2-SITE-04 | Clara N. Merwell | Kofi D. Mercombe | 182.16 | GJ-2025-0020039 |
| GJ-2025-0020102 | 2025-06-30 | Stock count adjustment SC-2025-Q2-SITE-02 | Clara N. Merwell | Kofi D. Mercombe | -31.9 | GJ-2025-0020102 |
| GJ-2025-0041788 | 2025-12-31 | Stock count adjustment SC-2025-Q4-SITE-03 | Clara N. Merwell | Kofi D. Mercombe | -92.4 | GJ-2025-0041788 |
| GJ-2025-0009508 | 2025-03-31 | Stock count adjustment SC-2025-Q1-SITE-02 | Cyrus C. Halworth | Kofi D. Mercombe | -92.74 | GJ-2025-0009508 |
| GJ-2025-0009511 | 2025-03-31 | Stock count adjustment SC-2025-Q1-SITE-04 | Cyrus C. Halworth | Kofi D. Mercombe | -92.88 | GJ-2025-0009511 |
| GJ-2025-0030654 | 2025-09-30 | Stock count adjustment SC-2025-Q3-SITE-07 | Clara N. Merwell | Kofi D. Mercombe | -267.6 | GJ-2025-0030654 |
| GJ-2025-0041824 | 2025-12-31 | Stock count adjustment SC-2025-Q4-SITE-06 | Clara N. Merwell | Kofi D. Mercombe | -274.4 | GJ-2025-0041824 |
| GJ-2025-0009557 | 2025-03-31 | Stock count adjustment SC-2025-Q1-SITE-05 | Cyrus C. Halworth | Kofi D. Mercombe | -1244.88 | GJ-2025-0009557 |
| GJ-2025-0030624 | 2025-09-30 | Stock count adjustment SC-2025-Q3-SITE-06 | Clara N. Merwell | Kofi D. Mercombe | -1295.04 | GJ-2025-0030624 |
| GJ-2025-0020078 | 2025-06-30 | Stock count adjustment SC-2025-Q2-SITE-03 | Clara N. Merwell | Kofi D. Mercombe | -1433.66 | GJ-2025-0020078 |
| GJ-2025-0009466 | 2025-03-31 | Stock count adjustment SC-2025-Q1-SITE-07 | Cyrus C. Halworth | Kofi D. Mercombe | -1850.24 | GJ-2025-0009466 |
| GJ-2025-0020076 | 2025-06-30 | Stock count adjustment SC-2025-Q2-SITE-06 | Clara N. Merwell | Kofi D. Mercombe | -2033.96 | GJ-2025-0020076 |
| GJ-2025-0030682 | 2025-09-30 | Stock count adjustment SC-2025-Q3-SITE-03 | Clara N. Merwell | Kofi D. Mercombe | -2899.24 | GJ-2025-0030682 |
| GJ-2025-0030463 | 2025-09-30 | Stock count adjustment SC-2025-Q3-SITE-02 | Clara N. Merwell | Kofi D. Mercombe | -3360.1 | GJ-2025-0030463 |
| GJ-2025-0009382 | 2025-03-31 | Stock count adjustment SC-2025-Q1-SITE-03 | Cyrus C. Halworth | Kofi D. Mercombe | -3407.13 | GJ-2025-0009382 |
| GJ-2025-0041785 | 2025-12-31 | Stock count adjustment SC-2025-Q4-SITE-04 | Clara N. Merwell | Kofi D. Mercombe | -4355.98 | GJ-2025-0041785 |
| GJ-2025-0041714 | 2025-12-31 | Stock count adjustment SC-2025-Q4-SITE-05 | Clara N. Merwell | Kofi D. Mercombe | -6189.44 | GJ-2025-0041714 |
| GJ-2025-0009502 | 2025-03-31 | Stock count adjustment SC-2025-Q1-SITE-06 | Cyrus C. Halworth | Kofi D. Mercombe | -8902.77 | GJ-2025-0009502 |
| GJ-2025-0041762 | 2025-12-31 | Stock count adjustment SC-2025-Q4-SITE-02 | Clara N. Merwell | Kofi D. Mercombe | -8981.22 | GJ-2025-0041762 |
| GJ-2025-0041828 | 2025-12-31 | Stock count adjustment SC-2025-Q4-SITE-07 | Clara N. Merwell | Kofi D. Mercombe | -17327.04 | GJ-2025-0041828 |

## S13 [(policy)] Payments outside the policy's payment-run days [2, 4]
0 rows


## S14 [A7] Split purchases: same supplier, >= 2 invoices within 7 days, each in [90%, 100%) of an authority limit [5000.0, 10000.0, 25000.0, 50000.0, 250000.0]
15 rows

| supplier | lim | close_pairs | invoices | approvers | request_this |
|---|---|---|---|---|---|
| Ostmill Seals Co | 10000 | 1 | 15 | [''] | GJ-2025-0007495 |
| Rinmill Seals Corp | 50000 | 1 | 22 | ['Kofi D. Mercombe'] | GJ-2025-0025081 |
| Junington Castings Ltd | 5000 | 1 | 32 | [''] | GJ-2025-0029523 |
| Zimgate Bearings LLC | 25000 | 15 | 496 | [''] | GJ-2025-0005773 |
| Corbridge Actuators Co | 5000 | 1 | 35 | [''] | GJ-2025-0023785 |
| Northfield Radiation Electronics Inc | 10000 | 1 | 35 | [''] | GJ-2025-0015596 |
| Zimgate Bearings LLC | 50000 | 10 | 496 | ['Kofi D. Mercombe'] | GJ-2025-0000745 |
| Quorview Staffing Co | 10000 | 1 | 54 | ['Morgan T. Fairbrook'] | GJ-2025-0004547 |
| Zimiton Bearings Ltd | 5000 | 1 | 61 | [''] | GJ-2025-0013367 |
| Zenhaven Fasteners Corp | 5000 | 1 | 61 | [''] | GJ-2025-0036340 |
| Zenhaven Fasteners Corp | 10000 | 1 | 61 | [''] | GJ-2025-0011608 |
| Rinport Fasteners LLC | 5000 | 2 | 141 | [''] | GJ-2025-0033913 |
| Ostmark Actuators Inc | 5000 | 1 | 131 | [''] | GJ-2025-0023088 |
| Varburn Alloys LLC | 10000 | 1 | 201 | [''] | GJ-2025-0007271 |
| Varburn Alloys LLC | 5000 | 1 | 201 | [''] | GJ-2025-0004904 |

## S15 [C1 C2 C3] Costs moved into property and equipment by journal (POL-CAP: services are expensed; own labour needs a capital request)
0 rows


## PBC plan: 55 entries = 55 units (priority: count) {1: 29, 2: 19, 3: 5, 4: 2} -> plan.csv

## Recall check against the confirmed accusations

- HIT  Lucas K. Fairmore: S4:GJ-2025-0015702, S4:GJ-2025-0015788
- HIT  Cyrus C. Halworth: S3:GJ-2025-0000884
- HIT  Callum E. Northwood: S1:GJ-2025-0028954, S1:GJ-2025-0033888
- HIT  Nora S. Keston: S8:GJ-2025-0020869
- HIT  Emil K. Merwood: S6:GJ-2025-0001704, S6:GJ-2025-0003641
- HIT  Clara N. Merwell: S3:GJ-2025-0003082