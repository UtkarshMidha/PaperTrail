# Ledger screens for `final`

Parameters (from the company's own records/data): {"expense_second_approval": 500.0, "payment_run_weekdays": [2, 4], "authority_limit_values": [5000.0, 10000.0, 25000.0, 50000.0, 250000.0], "goods_auto_approval_limit": 25000, "fiscal_year_end": "2025-12-31", "pay_outlier_ratio": 1.3}

## Schema self-check (ZERO = that family is absent or its template changed)

- OK   AP invoices ('<supplier> inv <number>'): 153442
- OK   AP payments ('pymt - <supplier> inv <number>'): 153042
- OK   manual wires ('Wire payment - <payee> ...'): 8064
- OK   payroll ('Payroll <period> employee <no>'): 120516
- OK   expense claims ('Expense claim ...'): 54594
- OK   sales invoices with rep ('... inv INV-... SR <no>'): 237759
- OK   credit notes ('... credit note ...'): 5459
- OK   stock count adjustments: 86
- OK   capitalisation journals ('... property and equipment ...'): 174

## S1 [S1 S2 A5] Same supplier + amount paid twice under an altered invoice number (suffix/prefix/separator)
31 rows

| supplier | pairs | total | keyed_by | voids_or_corrections | altered_numbers | request_this | first | last |
|---|---|---|---|---|---|---|---|---|
| Haviton Actuators LLC | 61 | 323010 | ['Yuki R. Pemmore'] | 0 | ['601087-1', '217553-1', '980746/2', '623860-A'] | GJ-2025-0392493 | 2025-01-31 | 2025-12-02 |
| Merrwood Radiation Electronics LLC | 7 | 63899 | ['Chloe P. Langman'] | 1 | ['A-SI-206984', 'SI-433860/2', 'SI-476319R', 'SI-522359R'] | GJ-2025-0205774 | 2025-02-04 | 2025-07-01 |
| Lumland Power Systems Inc | 6 | 30957 | ['Yuki W. Fairman'] | 0 | ['SI-894981/2', 'SI-165032/2', 'SI-980463-1', 'SI-648847-A'] | GJ-2025-0287517 | 2025-03-05 | 2025-09-15 |
| Merrbrook Power Systems Co | 6 | 18288 | ['Morgan C. Radfield'] | 0 | ['IN241680R', 'IN945876-A', 'A-IN469025', 'IN250319-1'] | GJ-2025-0351839 | 2025-03-27 | 2025-11-03 |
| Quixfield Castings Co | 3 | 61028 | ['Emil T. Fairwood'] | 0 | ['182571R', 'R-449097', '464740R'] | GJ-2025-0336152 | 2025-04-17 | 2025-10-23 |
| Galstone Castings Corp | 2 | 455993 | ['Emil T. Fairwood'] | 0 | ['147612/2', 'A-712211'] | GJ-2025-0289726 | 2025-03-24 | 2025-09-16 |
| Holstone Thermal Materials Corp | 2 | 165130 | ['Emil T. Fairwood'] | 1 | ['852801-A', '745111R'] | GJ-2025-0298282 | 2025-07-31 | 2025-09-23 |
| Quormont Radiation Electronics Co | 2 | 28245 | ['Emil T. Fairwood'] | 0 | ['CR-A234505', 'A265909-1'] | GJ-2025-0081963 | 2025-02-06 | 2025-03-20 |
| Ostway Bearings Inc | 2 | 13362 | ['Jude D. Keswell'] | 0 | ['R-A736011', 'A-A430257'] | GJ-2025-0232449 | 2025-03-03 | 2025-07-28 |
| Dorley Legal Services Co | 2 | 6286 | ['Petra C. Marlstead'] | 0 | ['CR-INV-685726', 'R-INV-984406'] | GJ-2025-0145951 | 2025-05-12 | 2025-05-13 |
| Junshire Castings Corp | 1 | 29023 | ['Yuki R. Pemmore'] | 5 | ['2025-400936/2'] | GJ-2025-0009008 | 2025-01-14 | 2025-01-14 |
| Camcrest Fasteners Co | 1 | 15814 | ['Yuki R. Pemmore'] | 0 | ['2025-743079R'] | GJ-2025-0361717 | 2025-11-10 | 2025-11-10 |
| Ulbridge Propellant Systems Co | 1 | 8389 | ['Yuki R. Pemmore'] | 0 | ['192320R'] | GJ-2025-0149171 | 2025-05-16 | 2025-05-16 |
| Elkway Thermal Materials LLC | 1 | 7307 | ['Yuki R. Pemmore'] | 0 | ['SI-757655/2'] | GJ-2025-0191203 | 2025-06-23 | 2025-06-23 |
| Estcrest Actuators Co | 1 | 6824 | ['Jamie V. Caldford'] | 0 | ['IN785730-1'] | GJ-2025-0134110 | 2025-05-02 | 2025-05-02 |
| Pellview Power Systems Co | 1 | 5904 | ['Morgan C. Radfield'] | 0 | ['INV-541288R'] | GJ-2025-0052869 | 2025-02-24 | 2025-02-24 |
| Iskburn Radiation Electronics LLC | 1 | 5193 | ['Bianca C. Greenwick'] | 0 | ['2025-974021/2'] | GJ-2025-0367513 | 2025-11-14 | 2025-11-14 |
| Merrmont Propellant Systems Inc | 1 | 5157 | ['Bianca C. Greenwick'] | 0 | ['INV-107601R'] | GJ-2025-0062075 | 2025-03-03 | 2025-03-03 |
| Orlbrook Alloys Corp | 1 | 4670 | ['Cyrus Y. Marlworth'] | 1 | ['A975876/2'] | GJ-2025-0375830 | 2025-11-21 | 2025-11-21 |
| Havcliff Actuators Corp | 1 | 4619 | ['Bianca C. Greenwick'] | 0 | ['IN233235-1'] | GJ-2025-0343317 | 2025-10-28 | 2025-10-28 |
| Iskmont Alloys LLC | 1 | 4098 | ['Petra C. Marlstead'] | 0 | ['INV-617907R'] | GJ-2025-0155398 | 2025-05-22 | 2025-05-22 |
| Grengate Power Systems Corp | 1 | 3461 | ['Chloe P. Langman'] | 0 | ['INV-212860R'] | GJ-2025-0136400 | 2025-05-05 | 2025-05-05 |
| Ulstone Seals Inc | 1 | 3331 | ['Jude D. Keswell'] | 0 | ['A818876-A'] | GJ-2025-0076405 | 2025-03-17 | 2025-03-17 |
| Nevley Optics LLC | 1 | 2715 | ['Chloe P. Langman'] | 0 | ['SI-441252/2'] | GJ-2025-0136285 | 2025-05-05 | 2025-05-05 |
| Merrland Propellant Systems Ltd | 1 | 2493 | ['Jude D. Keswell'] | 0 | ['A414427-1'] | GJ-2025-0421633 | 2025-12-29 | 2025-12-29 |
| Terncrest Propellant Systems Ltd | 1 | 1979 | ['Jude D. Keswell'] | 1 | ['SI-688841R'] | GJ-2025-0215236 | 2025-07-11 | 2025-07-11 |
| Rinley Thermal Materials Inc | 1 | 1810 | ['Jamie V. Caldford'] | 1 | ['A659098/2'] | GJ-2025-0110499 | 2025-04-15 | 2025-04-15 |
| Braxham Actuators Co | 1 | 1655 | ['Jude D. Keswell'] | 0 | ['535223R'] | GJ-2025-0243030 | 2025-08-05 | 2025-08-05 |
| Northcrest Radiation Electronics Ltd | 1 | 1416 | ['Jude D. Keswell'] | 0 | ['2025-335327R'] | GJ-2025-0266325 | 2025-08-26 | 2025-08-26 |
| Varshire Fasteners Inc | 1 | 859 | ['Morgan C. Radfield'] | 1 | ['242926-A'] | GJ-2025-0417062 | 2025-12-24 | 2025-12-24 |
| Orlbrook Thermal Materials Ltd | 1 | 314 | ['Kenji W. Greenstead'] | 0 | ['2025-143141-A'] | GJ-2025-0360704 | 2025-11-10 | 2025-11-10 |

## S1b [A4 A3 S3] Goods invoices below the observed auto-approval line that still needed an approver (no stores match / duplicate flag)
25 rows

| supplier | approved_small | n | request_these |
|---|---|---|---|
| Lumbrook Bearings Co | 65 | 81 | ['GJ-2025-0240058', 'GJ-2025-0251301', 'GJ-2025-0309943'] |
| Marham Actuators Corp | 52 | 75 | ['GJ-2025-0088837', 'GJ-2025-0178032', 'GJ-2025-0063851'] |
| Haviton Actuators LLC | 62 | 144 | ['GJ-2025-0107535', 'GJ-2025-0241248', 'GJ-2025-0134768'] |
| Varington Actuators Ltd | 3 | 15 | ['GJ-2025-0234818', 'GJ-2025-0426206', 'GJ-2025-0304747'] |
| Varshire Fasteners Inc | 3 | 21 | ['GJ-2025-0177709', 'GJ-2025-0417062', 'GJ-2025-0319470'] |
| Monmont Castings Corp | 2 | 14 | ['GJ-2026-0438540', 'GJ-2025-0396647'] |
| Braxside Seals LLC | 1 | 7 | ['GJ-2025-0356896'] |
| Marwood Optics Ltd | 1 | 7 | ['GJ-2026-0429910'] |
| Arbiton Fasteners Inc | 1 | 7 | ['GJ-2025-0270228'] |
| Paxmark Power Systems Corp | 2 | 15 | ['GJ-2025-0315515', 'GJ-2025-0304122'] |
| Ixway Power Systems Co | 3 | 23 | ['GJ-2025-0276998', 'GJ-2025-0393341', 'GJ-2025-0335724'] |
| Kelview Radiation Electronics Inc | 2 | 16 | ['GJ-2025-0164380', 'GJ-2025-0331453'] |
| Kilmere Actuators Co | 1 | 8 | ['GJ-2025-0417546'] |
| Raviton Actuators LLC | 4 | 33 | ['GJ-2025-0146095', 'GJ-2025-0089013', 'GJ-2025-0010663'] |
| Torridge Propellant Systems Corp | 3 | 25 | ['GJ-2025-0267681', 'GJ-2025-0367827', 'GJ-2025-0256678'] |
| Wexwell Propellant Systems Corp | 3 | 25 | ['GJ-2025-0317789', 'GJ-2025-0036933', 'GJ-2025-0403586'] |
| Merrbrook Power Systems Co | 6 | 51 | ['GJ-2026-0446818', 'GJ-2025-0127305', 'GJ-2025-0330617'] |
| Grenburn Fasteners Ltd | 2 | 17 | ['GJ-2025-0241865', 'GJ-2025-0066276'] |
| Quorstone Power Systems Co | 2 | 17 | ['GJ-2025-0077535', 'GJ-2025-0097684'] |
| Zimford Optics Inc | 3 | 26 | ['GJ-2025-0026381', 'GJ-2025-0094490', 'GJ-2025-0335293'] |
| Corside Alloys LLC | 1 | 9 | ['GJ-2025-0406075'] |
| Vexcliff Castings LLC | 1 | 9 | ['GJ-2025-0353349'] |
| Elkview Seals Co | 2 | 19 | ['GJ-2025-0015299', 'GJ-2025-0244410'] |
| Moniton Alloys Co | 2 | 19 | ['GJ-2025-0028594', 'GJ-2025-0258952'] |
| Iskham Bearings Corp | 2 | 19 | ['GJ-2025-0048951', 'GJ-2025-0067969'] |

## S2 [A2 (look-alike)] Voided / corrected AP entries per supplier (honest duplicates caught)
30 rows

| supplier | kind | n | by |
|---|---|---|---|
| Arbhaven Energy LLC | Void duplicate entry | 6 | ['Jude D. Keswell'] |
| Junshire Castings Corp | Correction of keying error | 5 | ['Yuki R. Pemmore'] |
| Zimford Castings Inc | Correction of keying error | 4 | ['Jamie V. Caldford'] |
| Ravgate Legal Services Ltd | Correction of keying error | 3 | ['Bianca C. Greenwick'] |
| Selmont Actuators Ltd | Correction of keying error | 3 | ['Jamie V. Caldford'] |
| Cormark Power Systems Co | Correction of keying error | 3 | ['Chloe P. Langman'] |
| Vexington Bearings Corp | Correction of keying error | 3 | ['Petra C. Marlstead'] |
| Norburn Radiation Electronics Inc | Correction of keying error | 2 | ['Petra C. Marlstead'] |
| Ternway Test Labs Co | Correction of keying error | 2 | ['Yuki W. Fairman'] |
| Rinbar Legal Services Co | Correction of keying error | 2 | ['Yuki W. Fairman'] |
| Alderbridge Alloys Inc | Correction of keying error | 2 | ['Rahul J. Northley'] |
| Ternway Propellant Systems LLC | Correction of keying error | 2 | ['Petra C. Marlstead'] |
| Dellburn Launch Brokers Corp | Correction of keying error | 2 | ['Emil T. Fairwood'] |
| Torham Thermal Materials Ltd | Correction of keying error | 2 | ['Emil T. Fairwood'] |
| Fenwell Power Systems Ltd | Correction of keying error | 2 | ['Bianca C. Greenwick'] |
| Iskbridge Launch Brokers Corp | Correction of keying error | 2 | ['Bianca C. Greenwick'] |
| Galley Castings Corp | Correction of keying error | 2 | ['Jamie V. Caldford'] |
| Elkmark Power Systems LLC | Correction of keying error | 2 | ['Jamie V. Caldford'] |
| Wexshire Launch Brokers Co | Correction of keying error | 2 | ['Yuki W. Fairman'] |
| Ulgate Radiation Electronics Inc | Correction of keying error | 2 | ['Jude D. Keswell'] |
| Fenwick Thermal Materials Inc | Correction of keying error | 2 | ['Bianca C. Greenwick'] |
| Braxhaven Propellant Systems LLC | Correction of keying error | 2 | ['Cyrus Y. Marlworth'] |
| Iskview Thermal Materials Co | Correction of keying error | 2 | ['Petra C. Marlstead'] |
| Cormill Fasteners Co | Correction of keying error | 2 | ['Cyrus Y. Marlworth'] |
| Seldale Seals Corp | Correction of keying error | 2 | ['Emil T. Fairwood'] |
| Rinington Energy Ltd | Correction of keying error | 2 | ['Emil T. Fairwood'] |
| Merrwell Alloys Ltd | Correction of keying error | 1 | ['Petra C. Marlstead'] |
| Ulcrest Staffing LLC | Correction of keying error | 1 | ['Yuki W. Fairman'] |
| Corwell Power Systems Ltd | Correction of keying error | 1 | ['Jamie V. Caldford'] |
| Ostgate Fasteners LLC | Correction of keying error | 1 | ['Cyrus Y. Marlworth'] |

## S3 [W1 W2 W4 W5] Recurring manual-wire payees outside the supplier list with a SINGLE preparer (normal recurring payees have many)
10 rows

| payee | n | total | preparer | approvers | self_appr | kind | request_this |
|---|---|---|---|---|---|---|---|
| Braxpoint Counsel | 55 | 740596 | Wei K. Greenton | ['Leila T. Elmley', 'Omar D. Hartridge', 'Zara H. Elmson', 'Odile S. Blackby', ' | 0 | payment  | GJ-2025-0012026 |
| Camvard Research | 40 | 446257 | Tariq P. Greenman | ['Leila T. Elmley', 'Omar D. Hartridge', 'Zara H. Elmson', 'Odile S. Blackby', ' | 0 | payment  | GJ-2025-0008188 |
| Jormere Ventures | 33 | 521871 | Kenji N. Aldwell | ['Leila T. Elmley', 'Omar D. Hartridge', 'Zara H. Elmson', 'Odile S. Blackby', ' | 0 | payment  | GJ-2025-0013224 |
| Northmont Associates | 26 | 428911 | Kenji N. Aldwell | ['Leila T. Elmley', 'Omar D. Hartridge', 'Zara H. Elmson', 'Odile S. Blackby', ' | 0 | payment  | GJ-2025-0012327 |
| Wexbar Advisors | 24 | 263455 | Fatima W. Cromman | ['Leila T. Elmley', 'Omar D. Hartridge', 'Zara H. Elmson', 'Odile S. Blackby', ' | 0 | payment  | GJ-2025-0016789 |
| Ravwick Valuers | 24 | 240146 | Petra S. Everworth | ['Leila T. Elmley', 'Omar D. Hartridge', 'Zara H. Elmson', 'Odile S. Blackby', ' | 0 | payment  | GJ-2025-0009584 |
| Galiton Ventures | 20 | 370526 | Petra S. Everworth | ['Leila T. Elmley', 'Omar D. Hartridge', 'Zara H. Elmson', 'Odile S. Blackby', ' | 0 | payment  | GJ-2025-0008996 |
| Holgate Engineering Society | 9 | 15134 | Casey A. Pemridge | ['Zara H. Elmson', 'Tessa A. Whitmore', 'Omar D. Hartridge', 'Odile S. Blackby'] | 0 | payment  | GJ-2025-0083931 |
| Yarland Laboratories | 6 | 39104 | Vera E. Elmley | ['Vera E. Elmley'] | 6 | payment  | GJ-2025-0066382 |
| Nevford Holdings | 5 | 21837 | Nora K. Everwell | ['Zara H. Elmson', 'Tessa A. Whitmore', 'Omar D. Hartridge', 'Odile S. Blackby'] | 0 | payment  | GJ-2025-0051755 |

## S4 [P1 P2 P3 P4] Pay above 1.3x the job-title median (new_in_year = record first paid after the ledger opens)
23 rows

| name | title | monthly_gross | title_median | ratio | first | new_in_year | payslips | request_this |
|---|---|---|---|---|---|---|---|---|
| Anya M. Caldton | Production technician | 10960 | 4440 | 2.46 | 2025-02 | 1 | 12 | GJ-2025-0054593 |
| Grace P. Hartwood | Process engineer | 9961 | 4335 | 2.29 | 2025-04 | 1 | 10 | GJ-2025-0123976 |
| Alex V. Fairmore | Production technician | 10038 | 4440 | 2.26 | 2025-04 | 1 | 10 | GJ-2025-0123423 |
| Hugo B. Ashford | Quality inspector | 10010 | 4502 | 2.22 | 2025-03 | 1 | 11 | GJ-2025-0087064 |
| Hannah D. Northman | Production technician | 9485 | 4440 | 2.13 | 2025-04 | 1 | 10 | GJ-2025-0123305 |
| Victor W. Kesridge | Machine operator | 9028 | 4464 | 2.02 | 2025-04 | 1 | 10 | GJ-2025-0124179 |
| Wei H. Whitmore | Mission-integration specialist | 8815 | 4374 | 2.01 | 2025-04 | 1 | 10 | GJ-2025-0124849 |
| Quinn L. Fenwick | Production technician | 8907 | 4440 | 2 | 2025-02 | 1 | 12 | GJ-2025-0055361 |
| Ines C. Carrford | Planner | 8629 | 4371 | 1.97 | 2025-03 | 1 | 11 | GJ-2025-0087601 |
| Grace B. Garridge | Process engineer | 8580 | 4335 | 1.97 | 2025-04 | 1 | 10 | GJ-2025-0125118 |
| Robin C. Garmore | Production technician | 8786 | 4440 | 1.97 | 2025-02 | 1 | 12 | GJ-2025-0055987 |
| Zara L. Elmbrook | Process engineer | 8520 | 4335 | 1.96 | 2025-04 | 1 | 10 | GJ-2025-0123649 |
| Bianca T. Bradman | Test and qualification engineer | 8385 | 4342 | 1.93 | 2025-04 | 1 | 10 | GJ-2025-0124057 |
| Mateo Y. Oakby | Production technician | 8370 | 4440 | 1.88 | 2025-05 | 1 | 9 | GJ-2025-0160550 |
| Priya Y. Stanton | Machine operator | 8389 | 4464 | 1.87 | 2025-05 | 1 | 9 | GJ-2025-0160895 |
| Priya H. Ashmore | Mission-integration specialist | 7614 | 4374 | 1.74 | 2025-05 | 1 | 9 | GJ-2025-0161340 |
| Nadia A. Aldson | Production technician | 7030 | 4440 | 1.58 | 2025-04 | 1 | 10 | GJ-2025-0124248 |
| Tariq A. Aldley | Test and qualification engineer | 6613 | 4342 | 1.52 | 2025-03 | 1 | 11 | GJ-2025-0086529 |
| Victor V. Ashford | Machine operator | 6732 | 4464 | 1.5 | 2025-05 | 1 | 9 | GJ-2025-0161545 |
| Idris Y. Northton | Quality inspector | 6767 | 4502 | 1.5 | 2025-05 | 1 | 9 | GJ-2025-0161040 |
| Tara H. Fenridge | Production technician | 6279 | 4440 | 1.41 | 2025-05 | 1 | 9 | GJ-2025-0160336 |
| Avery B. Halcombe | Process engineer | 6066 | 4335 | 1.39 | 2025-02 | 1 | 12 | GJ-2025-0055745 |
| Elena W. Hartstead | Payroll administrator | 6216 | 4655 | 1.33 | 2025-01 | 0 | 13 | GJ-2025-0023342 |

## S4c [P1 P3] In-year records with no footprint (never prepared or approved anything) and flat pay (no overtime/shift variation): ghost-like
30 rows

| name | title | first | payslips | pay_cv | request_this |
|---|---|---|---|---|---|
| Robin C. Garmore | Production technician | 2025-02 | 12 | 0 | GJ-2025-0055987 |
| Avery B. Halcombe | Process engineer | 2025-02 | 12 | 0 | GJ-2025-0055745 |
| Signe B. Wesby | Test and qualification engineer | 2025-02 | 12 | 0 | GJ-2025-0054827 |
| Quinn L. Fenwick | Production technician | 2025-02 | 12 | 0 | GJ-2025-0055361 |
| Anya M. Caldton | Production technician | 2025-02 | 12 | 0 | GJ-2025-0054593 |
| Tariq A. Aldley | Test and qualification engineer | 2025-03 | 11 | 0 | GJ-2025-0086529 |
| Ines C. Carrford | Planner | 2025-03 | 11 | 0 | GJ-2025-0087601 |
| Hugo B. Ashford | Quality inspector | 2025-03 | 11 | 0 | GJ-2025-0087064 |
| Hannah E. Kesman | Machine operator | 2025-03 | 11 | 0 | GJ-2025-0086758 |
| Nadia A. Aldson | Production technician | 2025-04 | 10 | 0 | GJ-2025-0124248 |
| Zara L. Elmbrook | Process engineer | 2025-04 | 10 | 0 | GJ-2025-0123649 |
| Grace B. Garridge | Process engineer | 2025-04 | 10 | 0 | GJ-2025-0125118 |
| Wei H. Whitmore | Mission-integration specialist | 2025-04 | 10 | 0 | GJ-2025-0124849 |
| Alex V. Fairmore | Production technician | 2025-04 | 10 | 0 | GJ-2025-0123423 |
| Nora G. Marlwick | Production technician | 2025-04 | 10 | 0 | GJ-2025-0124176 |
| Bianca T. Bradman | Test and qualification engineer | 2025-04 | 10 | 0 | GJ-2025-0124057 |
| Grace P. Hartwood | Process engineer | 2025-04 | 10 | 0 | GJ-2025-0123976 |
| Cyrus K. Hartbrook | Quality inspector | 2025-04 | 10 | 0 | GJ-2025-0123350 |
| Hannah D. Northman | Production technician | 2025-04 | 10 | 0 | GJ-2025-0123305 |
| Victor W. Kesridge | Machine operator | 2025-04 | 10 | 0 | GJ-2025-0124179 |
| Tara H. Fenridge | Production technician | 2025-05 | 9 | 0 | GJ-2025-0160336 |
| Priya Y. Stanton | Machine operator | 2025-05 | 9 | 0 | GJ-2025-0160895 |
| Priya H. Ashmore | Mission-integration specialist | 2025-05 | 9 | 0 | GJ-2025-0161340 |
| Freya D. Halstead | Test and qualification engineer | 2025-05 | 9 | 0 | GJ-2025-0160416 |
| Mateo Y. Oakby | Production technician | 2025-05 | 9 | 0 | GJ-2025-0160550 |
| Victor V. Ashford | Machine operator | 2025-05 | 9 | 0 | GJ-2025-0161545 |
| Idris Y. Northton | Quality inspector | 2025-05 | 9 | 0 | GJ-2025-0161040 |
| Kofi N. Northfield | Mission-integration specialist | 2025-09 | 5 | 0 | GJ-2025-0301267 |
| Amara N. Stanstead | Machine operator | 2025-10 | 4 | 0 | GJ-2025-0340410 |
| Wei G. Blackworth | Stores operative | 2025-10 | 4 | 0 | GJ-2025-0341701 |

## S4b [(threshold check)] Distribution of pay / title median (the outlier line should sit in a natural gap)
16 rows

| ratio_bucket | employees |
|---|---|
| 0.7 | 15 |
| 0.8 | 549 |
| 0.9 | 675 |
| 1 | 656 |
| 1.1 | 517 |
| 1.2 | 61 |
| 1.3 | 2 |
| 1.4 | 1 |
| 1.5 | 4 |
| 1.7 | 1 |
| 1.8 | 2 |
| 1.9 | 5 |
| 2 | 3 |
| 2.1 | 1 |
| 2.2 | 3 |
| 2.4 | 1 |

## S5 [P5 (look-alike) / P1] Paid after a 'final pay' (rehire / withdrawn resignation have HR actions; several months later = ghost-like)
7 rows

| emp | name | final_pay | later_payslips | request_this |
|---|---|---|---|---|
| 650883 | Tomas P. Cromstead | 2025-02 | 11 | GJ-2025-0087399 |
| 227225 | Aisha H. Greenson | 2025-03 | 10 | GJ-2025-0123316 |
| 888608 | Felix F. Winfield | 2025-03 | 7 | GJ-2025-0196982 |
| 730413 | Peter J. Northstead | 2025-03 | 1 | GJ-2025-0124593 |
| 304775 | Signe K. Northbrook | 2025-04 | 1 | GJ-2025-0160094 |
| 428474 | Cyrus H. Greenton | 2025-03 | 1 | GJ-2025-0123850 |
| 644126 | Hugo V. Cromley | 2025-08 | 1 | GJ-2025-0419792 |

## S6 [E2] Expense claims just under the second-approval line (500) WITH cents (receipted) vs whole amounts (allowances = look-alike)
15 rows

| who | claims | near_limit_cents | near_limit_whole | just_over | request_these |
|---|---|---|---|---|---|
| Amara M. Ashby | 84 | 32 | 0 | 0 | ['GJ-2025-0013709', 'GJ-2025-0018602', 'GJ-2025-0029747', 'GJ-2025-0033897', 'GJ |
| Dev B. Dunson | 128 | 78 | 0 | 2 | ['GJ-2025-0008532', 'GJ-2025-0011978', 'GJ-2025-0015151', 'GJ-2025-0020010', 'GJ |
| Bianca P. Fenmore | 55 | 21 | 0 | 0 | ['GJ-2025-0012232', 'GJ-2025-0028060', 'GJ-2025-0034605', 'GJ-2025-0043519', 'GJ |
| Ganthel the Destroyer | 22 | 13 | 0 | 0 | ['GJ-2025-0050437', 'GJ-2025-0076648', 'GJ-2025-0115149', 'GJ-2025-0117273', 'GJ |
| Quinn F. Halbrook | 67 | 24 | 0 | 1 | ['GJ-2025-0012529', 'GJ-2025-0015271', 'GJ-2025-0061945', 'GJ-2025-0078942', 'GJ |
| Grace N. Carrman | 56 | 21 | 0 | 1 | ['GJ-2025-0008902', 'GJ-2025-0019109', 'GJ-2025-0020721', 'GJ-2025-0028550', 'GJ |
| Mila K. Thornworth | 63 | 21 | 0 | 1 | ['GJ-2025-0011909', 'GJ-2025-0017785', 'GJ-2025-0019418', 'GJ-2025-0028232', 'GJ |
| Nico J. Ashfield | 66 | 26 | 1 | 2 | ['GJ-2025-0012615', 'GJ-2025-0029745', 'GJ-2025-0031441', 'GJ-2025-0035997', 'GJ |
| Chloe F. Stockwell | 79 | 23 | 2 | 2 | ['GJ-2025-0014436', 'GJ-2025-0017333', 'GJ-2025-0019160', 'GJ-2025-0028072', 'GJ |
| Tariq L. Cromson | 45 | 13 | 0 | 1 | ['GJ-2025-0016761', 'GJ-2025-0044723', 'GJ-2025-0061039', 'GJ-2025-0109928', 'GJ |
| Taylor R. Langbrook | 42 | 6 | 0 | 0 | ['GJ-2025-0008208', 'GJ-2025-0130921', 'GJ-2025-0242998', 'GJ-2025-0291242', 'GJ |
| Peter P. Ashbrook | 52 | 5 | 0 | 0 | ['GJ-2025-0001308', 'GJ-2025-0169153', 'GJ-2025-0290834', 'GJ-2025-0333912', 'GJ |
| Lena L. Bexwick | 43 | 4 | 0 | 0 | ['GJ-2025-0007817', 'GJ-2025-0134588', 'GJ-2025-0244364', 'GJ-2025-0299030'] |
| Dana R. Northwood | 42 | 4 | 0 | 0 | ['GJ-2025-0030030', 'GJ-2025-0265423', 'GJ-2025-0329797', 'GJ-2026-0460756'] |
| Priya B. Stockstead | 65 | 4 | 0 | 0 | ['GJ-2025-0122464', 'GJ-2025-0146431', 'GJ-2025-0189969', 'GJ-2025-0315565'] |

## S6c [E6] Same employee claims the same amount to the cent on two different claims (one receipt claimed twice?)
7 rows

| who | amt | k | request_these | dates |
|---|---|---|---|---|
| Amara M. Ashby | 487.75 | 3 | ['GJ-2025-0072047', 'GJ-2025-0267539', 'GJ-2025-0374049'] | ['2025-03-11', '2025-08-26', '2025-11-20'] |
| Amara M. Ashby | 498.64 | 2 | ['GJ-2025-0119579', 'GJ-2025-0304643'] | ['2025-04-23', '2025-09-26'] |
| Dev B. Dunson | 478.05 | 2 | ['GJ-2025-0089037', 'GJ-2025-0174775'] | ['2025-03-26', '2025-06-06'] |
| Sofia M. Thornton | 426.46 | 2 | ['GJ-2025-0107533', 'GJ-2025-0194473'] | ['2025-04-10', '2025-06-25'] |
| Alex R. Stockby | 69.98 | 2 | ['GJ-2025-0044180', 'GJ-2025-0363829'] | ['2025-02-14', '2025-11-11'] |
| Anya J. Carrwell | 57.85 | 2 | ['GJ-2025-0110299', 'GJ-2025-0134947'] | ['2025-04-14', '2025-05-02'] |
| Oskar S. Greenby | 33.03 | 2 | ['GJ-2025-0258746', 'GJ-2026-0435183'] | ['2025-08-20', '2026-01-08'] |

## S7 [E4 (look-alike)] Repayments of overclaimed amounts (caught and repaid)
3 rows

| entry | posting_date | memo | preparer |
|---|---|---|---|
| GJ-2025-0074738 | 2025-03-13 | Repayment of overclaimed amount EC-11011 employee 621684 | Freya V. Bradwood |
| GJ-2025-0253103 | 2025-08-14 | Repayment of overclaimed amount EC-18917 employee 878961 | Victor T. Everford |
| GJ-2025-0134654 | 2025-05-02 | Repayment of overclaimed amount EC-13460 employee 433603 | Fatima B. Winwell |

## S8 [A3 S3 (worked example)] Supplier paid within 7 days although its own median is >= 25 days, AND small goods invoices needed approval
14 rows

| supplier | median_days | fast | n | approved_small | request_this |
|---|---|---|---|---|---|
| Raviton Actuators LLC | 31 | 7 | 31 | 4 | GJ-2025-0089013 |
| Braxcliff Composites Corp | 31.5 | 11 | 66 | 4 | GJ-2025-0250323 |
| Torridge Propellant Systems Corp | 32 | 3 | 24 | 3 | GJ-2025-0367827 |
| Kelbrook Actuators Ltd | 47 | 3 | 53 | 4 | GJ-2025-0223299 |
| Varburn Bearings Corp | 32 | 8 | 191 | 4 | GJ-2025-0341942 |
| Merrwood Radiation Electronics LLC | 32 | 3 | 94 | 8 | GJ-2026-0443937 |
| Belham Optics Corp | 32 | 4 | 126 | 3 | GJ-2025-0372555 |
| Zimford Castings Inc | 47 | 10 | 355 | 9 | GJ-2025-0401720 |
| Vexington Bearings Corp | 32 | 4 | 157 | 3 | GJ-2025-0028303 |
| Arbham Seals Ltd | 47 | 4 | 186 | 4 | GJ-2025-0203288 |
| Camstone Power Systems Inc | 32 | 5 | 247 | 4 | GJ-2025-0028633 |
| Fenwell Power Systems Ltd | 47 | 9 | 644 | 5 | GJ-2025-0322100 |
| Selmont Actuators Ltd | 47 | 6 | 503 | 6 | GJ-2025-0007354 |
| Cormark Power Systems Co | 32 | 5 | 432 | 3 | GJ-2025-0165765 |

## S9 [SA1 SA2] Sales booked in December and credited in the month after year end (same customer and amount), by sales rep
25 rows

| rep | credited_invoices | credited | q4_booked | share | request_this | dec_invoices |
|---|---|---|---|---|---|---|
| Chloe A. Marlstead | 6 | 716456 | 5584603 | 0.12 | GJ-2025-0423372 | ['GJ-2025-0423372', 'GJ-2025-0417469', 'GJ-2025-0411567', 'GJ-2025-0412432', 'GJ |
| Sofia M. Thornton | 6 | 684334 | 6465552 | 0.1 | GJ-2025-0413264 | ['GJ-2025-0409153', 'GJ-2025-0416205', 'GJ-2025-0423443', 'GJ-2025-0413264', 'GJ |
| Dana R. Northwood | 18 | 272210 | 2936468 | 0.09 | GJ-2025-0396903 | ['GJ-2025-0401244', 'GJ-2025-0417994', 'GJ-2025-0398705', 'GJ-2025-0413016', 'GJ |
| Callum N. Drayson | 3 | 218103 | 6116008 | 0.03 | GJ-2025-0414173 | ['GJ-2025-0414173', 'GJ-2025-0405043', 'GJ-2025-0417899'] |
| Dev R. Dunfield | 2 | 162888 | 3609342 | 0.04 | GJ-2025-0418341 | ['GJ-2025-0418341', 'GJ-2025-0416613'] |
| Dana T. Northley | 1 | 72563 | 3829206 | 0.01 | GJ-2025-0417051 | ['GJ-2025-0417051'] |
| Elena C. Caldbrook | 8 | 71111 | 2860565 | 0.02 | GJ-2025-0417479 | ['GJ-2025-0401074', 'GJ-2025-0397349', 'GJ-2025-0409053', 'GJ-2025-0406676', 'GJ |
| Tomas L. Fairstead | 6 | 69729 | 2808667 | 0.02 | GJ-2025-0416318 | ['GJ-2025-0416318', 'GJ-2025-0414549', 'GJ-2025-0420977', 'GJ-2025-0416601', 'GJ |
| Tariq L. Cromson | 2 | 42705 | 3132817 | 0.01 | GJ-2025-0417653 | ['GJ-2025-0417653', 'GJ-2025-0408670'] |
| Rafael N. Thornfield | 1 | 29595 | 5501458 | 0 | GJ-2025-0422661 | ['GJ-2025-0422661'] |
| Sofia N. Northson | 1 | 19997 | 1970173 | 0.01 | GJ-2025-0420846 | ['GJ-2025-0420846'] |
| Nadia M. Carrby | 2 | 18035 | 3444333 | 0 | GJ-2025-0421719 | ['GJ-2025-0421719', 'GJ-2025-0426120'] |
| Arjun T. Bexson | 2 | 15651 | 7901081 | 0 | GJ-2025-0423354 | ['GJ-2025-0423354', 'GJ-2025-0411267'] |
| Tariq G. Thornwick | 2 | 12691 | 2431948 | 0 | GJ-2025-0410109 | ['GJ-2025-0410109', 'GJ-2025-0415017'] |
| Victor T. Everford | 2 | 11093 | 2103865 | 0 | GJ-2025-0418208 | ['GJ-2025-0413522', 'GJ-2025-0418208'] |
| Ivan R. Hartwick | 2 | 10771 | 2467622 | 0 | GJ-2025-0412613 | ['GJ-2025-0412613', 'GJ-2025-0410280'] |
| Pavel V. Cromcombe | 1 | 9555 | 2597652 | 0 | GJ-2025-0409072 | ['GJ-2025-0409072'] |
| Priya B. Radstead | 1 | 8170 | 2879145 | 0 | GJ-2025-0420874 | ['GJ-2025-0420874'] |
| Omar A. Draywick | 1 | 8164 | 2798809 | 0 | GJ-2025-0413964 | ['GJ-2025-0413964'] |
| Rafael E. Northwood | 2 | 6286 | 3035591 | 0 | GJ-2025-0416723 | ['GJ-2025-0404903', 'GJ-2025-0416723'] |
| Zara L. Halstead | 1 | 4958 | 3024021 | 0 | GJ-2025-0397574 | ['GJ-2025-0397574'] |
| Felix F. Dunfield | 1 | 4845 | 2956029 | 0 | GJ-2025-0417841 | ['GJ-2025-0417841'] |
| Yuki D. Merby | 1 | 4655 | 2143421 | 0 | GJ-2025-0405444 | ['GJ-2025-0405444'] |
| Maria V. Duncombe | 1 | 4304 | 13118722 | 0 | GJ-2025-0417323 | ['GJ-2025-0417323'] |
| Marcus L. Ashley | 1 | 3997 | 7157849 | 0 | GJ-2025-0397618 | ['GJ-2025-0397618'] |

## S9a [SA1 SA2] Goods billed in the last quarter but shipped after year end (COGS relief 'on shipment ... for INV' dated later), by rep
30 rows

| rep | q4_booked | shipped_after_year_end | amount | share | request_this | early_entries |
|---|---|---|---|---|---|---|
| Rafael N. Thornfield | 5037575 | 7 | 176513 | 0.03 | GJ-2025-0415013 | ['GJ-2025-0392898', 'GJ-2025-0415013', 'GJ-2025-0416125', 'GJ-2025-0417895', 'GJ |
| Kofi R. Winwell | 2619009 | 11 | 158156 | 0.06 | GJ-2025-0324915 | ['GJ-2025-0324915', 'GJ-2025-0329318', 'GJ-2025-0329723', 'GJ-2025-0337937', 'GJ |
| Amara M. Pemmore | 14537646 | 11 | 141010 | 0 | GJ-2025-0386980 | ['GJ-2025-0316213', 'GJ-2025-0319311', 'GJ-2025-0330061', 'GJ-2025-0338406', 'GJ |
| Rafael E. Northwood | 2774644 | 17 | 127848 | 0.04 | GJ-2025-0403426 | ['GJ-2025-0397934', 'GJ-2025-0400000', 'GJ-2025-0401308', 'GJ-2025-0403426', 'GJ |
| Victor T. Everford | 1912397 | 12 | 125642 | 0.06 | GJ-2025-0353076 | ['GJ-2025-0314490', 'GJ-2025-0316519', 'GJ-2025-0319744', 'GJ-2025-0322079', 'GJ |
| Jonas F. Ashwick | 7232225 | 9 | 112186 | 0.01 | GJ-2025-0414263 | ['GJ-2025-0396904', 'GJ-2025-0400275', 'GJ-2025-0412494', 'GJ-2025-0412564', 'GJ |
| Bianca M. Carrbrook | 2268916 | 12 | 103585 | 0.04 | GJ-2025-0372162 | ['GJ-2025-0315203', 'GJ-2025-0331555', 'GJ-2025-0345573', 'GJ-2025-0348822', 'GJ |
| Priya B. Radstead | 2565184 | 12 | 84276 | 0.03 | GJ-2025-0409131 | ['GJ-2025-0321780', 'GJ-2025-0334096', 'GJ-2025-0346901', 'GJ-2025-0350679', 'GJ |
| Grace N. Carrman | 2410572 | 13 | 72883 | 0.03 | GJ-2025-0388350 | ['GJ-2025-0335766', 'GJ-2025-0342004', 'GJ-2025-0343031', 'GJ-2025-0346582', 'GJ |
| Ines E. Elmwick | 2262859 | 5 | 70926 | 0.03 | GJ-2025-0318457 | ['GJ-2025-0318457', 'GJ-2025-0351132', 'GJ-2025-0384016', 'GJ-2025-0393243', 'GJ |
| Idris B. Wesson | 2445113 | 14 | 67494 | 0.02 | GJ-2025-0374316 | ['GJ-2025-0323190', 'GJ-2025-0344867', 'GJ-2025-0348491', 'GJ-2025-0355493', 'GJ |
| Jude G. Caldmore | 2676461 | 3 | 42533 | 0.01 | GJ-2025-0427275 | ['GJ-2025-0414131', 'GJ-2025-0423032', 'GJ-2025-0427275'] |
| Nadia M. Carrby | 3092624 | 2 | 42479 | 0.01 | GJ-2025-0409389 | ['GJ-2025-0409389', 'GJ-2025-0417862'] |
| Ivan R. Hartwick | 2205423 | 4 | 35837 | 0.01 | GJ-2025-0423849 | ['GJ-2025-0416624', 'GJ-2025-0421936', 'GJ-2025-0423849', 'GJ-2025-0425746'] |
| Odile V. Langbrook | 1985083 | 3 | 33202 | 0.01 | GJ-2025-0412115 | ['GJ-2025-0404507', 'GJ-2025-0412115', 'GJ-2025-0426915'] |
| Chloe A. Marlstead | 5026560 | 2 | 33159 | 0 | GJ-2025-0412438 | ['GJ-2025-0410102', 'GJ-2025-0412438'] |
| Tara G. Evercombe | 2404904 | 2 | 23483 | 0 | GJ-2025-0427209 | ['GJ-2025-0407900', 'GJ-2025-0427209'] |
| Tariq L. Cromson | 2816565 | 1 | 18415 | 0 | GJ-2025-0400336 | ['GJ-2025-0400336'] |
| Oskar S. Greenby | 3245188 | 3 | 13187 | 0 | GJ-2025-0398874 | ['GJ-2025-0398874', 'GJ-2025-0422374', 'GJ-2025-0426972'] |
| Petra R. Halworth | 2425373 | 1 | 9551 | 0 | GJ-2025-0413407 | ['GJ-2025-0413407'] |
| Leila S. Pemby | 2799264 | 1 | 8749 | 0 | GJ-2025-0405690 | ['GJ-2025-0405690'] |
| Petra B. Radwood | 2259754 | 1 | 8611 | 0 | GJ-2025-0401461 | ['GJ-2025-0401461'] |
| Sofia N. Northson | 1728715 | 4 | 8546 | 0 | GJ-2025-0396137 | ['GJ-2025-0396137', 'GJ-2025-0418042', 'GJ-2025-0421415', 'GJ-2025-0422309'] |
| Petra A. Elmwell | 2568715 | 1 | 6928 | 0 | GJ-2025-0421816 | ['GJ-2025-0421816'] |
| Mila M. Stockfield | 7976933 | 1 | 6905 | 0 | GJ-2025-0416258 | ['GJ-2025-0416258'] |
| Oskar M. Everridge | 1560173 | 1 | 6510 | 0 | GJ-2025-0400615 | ['GJ-2025-0400615'] |
| Tessa P. Aldcombe | 3749941 | 2 | 6087 | 0 | GJ-2025-0422965 | ['GJ-2025-0414365', 'GJ-2025-0422965'] |
| Tara M. Radridge | 1823076 | 2 | 4644 | 0 | GJ-2025-0414985 | ['GJ-2025-0414985', 'GJ-2025-0427571'] |
| Yuki A. Pemson | 2640556 | 1 | 4638 | 0 | GJ-2025-0421706 | ['GJ-2025-0421706'] |
| Robert C. Bradridge | 4933465 | 1 | 4179 | 0 | GJ-2025-0417398 | ['GJ-2025-0417398'] |

## S10 [SA4] Large credit notes (who keyed, who approved)
15 rows

| entry | d | m | prep | appr | amt |
|---|---|---|---|---|---|
| GJ-2025-0346548 | 2025-10-29 | Orlley Prospecting LLC credit note CN-92759 | Fatima N. Winby | Marcus Y. Fencombe | 482753 |
| GJ-2026-0453371 | 2026-01-26 | Zimburn Minerals Co credit note CN-110828 | Rafael K. Whitfield | Marcus Y. Fencombe | 256317 |
| GJ-2025-0093479 | 2025-03-31 | Ostwick Belt Resources Ltd credit note CN-48474 | Sofia N. Langwell | Marcus Y. Fencombe | 250767 |
| GJ-2026-0453593 | 2026-01-26 | Grenland Extraction LLC credit note CN-110869 | Priya L. Bexman | Maria S. Aldfield | 227572 |
| GJ-2026-0458681 | 2026-01-29 | Zimburn Minerals Co credit note CN-111809 | Rafael K. Whitfield | Maria S. Aldfield | 221647 |
| GJ-2025-0027554 | 2025-01-30 | Ixgate Orbital Resources LLC credit note CN-36849 | Sofia N. Langwell | Maria S. Aldfield | 204506 |
| GJ-2025-0028237 | 2025-01-30 | Selmark Prospecting Ltd credit note CN-37024 | Priya L. Bexman | Maria S. Aldfield | 188825 |
| GJ-2026-0453707 | 2026-01-26 | Falington Ore Processing Co credit note CN-110892 | Rafael K. Whitfield | Maria S. Aldfield | 186673 |
| GJ-2026-0457583 | 2026-01-29 | Selcrest Minerals Ltd credit note CN-111666 | Leila K. Fairfield | Maria S. Aldfield | 163309 |
| GJ-2025-0092899 | 2025-03-28 | Kelmark Deep Space Mining Co credit note CN-48342 | Rafael K. Whitfield | Maria S. Aldfield | 157066 |
| GJ-2026-0457400 | 2026-01-28 | Corhaven Orbital Resources Ltd credit note CN-111614 | Anton N. Aldridge | Maria S. Aldfield | 147773 |
| GJ-2025-0135945 | 2025-05-05 | Selside Mining Co credit note CN-55865 | Jude G. Radwick | Maria S. Aldfield | 147617 |
| GJ-2026-0444979 | 2026-01-19 | Braxbridge Ore Processing Ltd credit note CN-109734 | Leila K. Fairfield | Maria S. Aldfield | 135222 |
| GJ-2025-0042592 | 2025-02-12 | Kilcliff Deep Space Mining LLC credit note CN-39414 | Anton N. Aldridge | Maria S. Aldfield | 134898 |
| GJ-2025-0360738 | 2025-11-10 | Ulfield Metals Corp credit note CN-95442 | Rafael K. Whitfield | Maria S. Aldfield | 125959 |

## S11 [W3 (look-alike)] Self-approved entries (preparer = approver) by person and kind
22 rows

| preparer | source | example | n | amt |
|---|---|---|---|---|
| Emil Y. Langfield | General | Accrual - marketing #-# | 558 | 1731411 |
| Fatima W. Cromman | General | Wire payment - Kilshire Freight Inc settlement of account | 336 | 1091068 |
| Nora K. Everwell | General | Accrual - utilities #-# | 326 | 826477 |
| Petra S. Everworth | General | Accrual - marketing #-# | 296 | 686294 |
| Leila T. Elmley | General | Accrual - repairs and maintenance #-# | 290 | 856830 |
| Laura C. Carrwick | General | Accrual - professional fees #-# | 276 | 698463 |
| Odile S. Blackby | General | Reclass marketing per account review | 272 | 1137069 |
| Samuel G. Langwick | General | Wire payment - Marridge Test Labs LLC settlement of account | 264 | 979728 |
| Tessa A. Whitmore | General | Reclass rent and occupancy per account review | 260 | 745626 |
| Signe F. Elmridge | General | Accrual - office and supplies #-# | 258 | 698474 |
| Zara H. Elmson | General | Reclass professional fees per account review | 252 | 694277 |
| Omar D. Hartridge | General | Accrual - professional fees #-# | 238 | 689338 |
| Maria W. Fairwell | General | Reclass professional fees per account review | 232 | 635906 |
| Kenji N. Aldwell | General | Accrual - office and supplies #-# | 220 | 634199 |
| Vera E. Elmley | General | Wire payment - Marland Software LLC settlement of account | 172 | 713952 |
| Tariq P. Greenman | General | Transfer to property and equipment - Dorley Legal Services Co contractor and pro | 168 | 494359 |
| Helen C. Fairbrook | General | Wire payment - Vexbridge Facilities LLC settlement of account | 164 | 597792 |
| Cyrus K. Pemby | General | Accrual - insurance #-# | 150 | 530027 |
| Grace B. Crommore | General | Reclass repairs and maintenance per account review | 144 | 411360 |
| Jamie S. Oakman | General | Accrual - utilities #-# | 110 | 528889 |
| Casey A. Pemridge | General | Reclass per account review | 4 | 45610 |
| Wei K. Greenton | General | Wire payment - Estmere Cleaning Co settlement of invoice INV-# | 4 | 72241 |

## S11b [W2 AUTH1] Journal approvals by a zero-limit role OUTSIDE any delegation window (delegations register)
3 rows

| appr | outside | total | self | request_this | memos |
|---|---|---|---|---|---|
| Wei K. Greenton | 2 | 72241 | 2 | GJ-2025-0318063 | ['Wire payment - Estmere Cleaning Co settlement of invoice INV-138839', 'Wire pa |
| Cyrus K. Pemby | 1 | 3773 | 1 | GJ-2025-0337873 | ['Reclass per account review'] |
| Casey A. Pemridge | 1 | 1214 | 1 | GJ-2025-0232781 | ['Reclass per account review'] |

## S12 [K1 K2 K3] Stock count adjustments: inventory_change > 0 = counted MORE than book (profit up), < 0 = loss
43 rows

| entry | d | m | prep | appr | inventory_change | request_this |
|---|---|---|---|---|---|---|
| GJ-2025-0307697 | 2025-09-30 | Stock count adjustment SC-2025-Q3-SITE-05 | Fatima W. Cromman | Cyrus N. Ashmore | 411659.79 | GJ-2025-0307697 |
| GJ-2025-0427052 | 2025-12-31 | Stock count adjustment SC-2025-Q4-SITE-06 | Helen C. Fairbrook | Lucas W. Hartman | 216990.67 | GJ-2025-0427052 |
| GJ-2025-0427025 | 2025-12-31 | Stock count adjustment SC-2025-Q4-SITE-03 | Helen C. Fairbrook | Lucas W. Hartman | 204330.47 | GJ-2025-0427025 |
| GJ-2025-0094567 | 2025-03-31 | Stock count adjustment SC-2025-Q1-SITE-08 | Petra S. Everworth | Lucas W. Hartman | 95693.02 | GJ-2025-0094567 |
| GJ-2025-0427536 | 2025-12-31 | Stock count adjustment SC-2025-Q4-SITE-02 | Helen C. Fairbrook | Lucas W. Hartman | 80583.26 | GJ-2025-0427536 |
| GJ-2025-0201748 | 2025-06-30 | Stock count adjustment SC-2025-Q2-SITE-03 | Petra S. Everworth | Lucas W. Hartman | 80195.45 | GJ-2025-0201748 |
| GJ-2025-0308223 | 2025-09-30 | Stock count adjustment SC-2025-Q3-SITE-04 | Fatima W. Cromman | Lucas W. Hartman | 70031.46 | GJ-2025-0308223 |
| GJ-2025-0094082 | 2025-03-31 | Stock count adjustment SC-2025-Q1-SITE-05 | Petra S. Everworth | Odile S. Blackby | 47283.58 | GJ-2025-0094082 |
| GJ-2025-0201832 | 2025-06-30 | Stock count adjustment SC-2025-Q2-SITE-08 | Petra S. Everworth | Odile S. Blackby | 29547.33 | GJ-2025-0201832 |
| GJ-2025-0427157 | 2025-12-31 | Stock count adjustment SC-2025-Q4-SITE-04 | Helen C. Fairbrook | Tessa A. Whitmore | 21719.78 | GJ-2025-0427157 |
| GJ-2025-0094758 | 2025-03-31 | Stock count adjustment SC-2025-Q1-SITE-03 | Petra S. Everworth | Zara H. Elmson | 21349.45 | GJ-2025-0094758 |
| GJ-2025-0426925 | 2025-12-31 | Stock count adjustment SC-2025-Q4-SITE-09 | Helen C. Fairbrook | Jamie S. Oakman | 14030.02 | GJ-2025-0426925 |
| GJ-2025-0093213 | 2025-03-31 | Stock count adjustment SC-2025-Q1-SITE-04 | Petra S. Everworth | Leila T. Elmley | 6551.04 | GJ-2025-0093213 |
| GJ-2025-0308339 | 2025-09-30 | Stock count adjustment SC-2025-Q3-SITE-02 | Fatima W. Cromman | Zara H. Elmson | 3154.88 | GJ-2025-0308339 |
| GJ-2025-0309709 | 2025-09-30 | Stock count adjustment SC-2025-Q3-SITE-08 | Fatima W. Cromman | Jamie S. Oakman | 3003.13 | GJ-2025-0309709 |
| GJ-2025-0307521 | 2025-09-30 | Stock count adjustment SC-2025-Q3-SITE-07 | Fatima W. Cromman | Omar D. Hartridge | 1672.91 | GJ-2025-0307521 |
| GJ-2025-0093237 | 2025-03-31 | Stock count adjustment SC-2025-Q1-SITE-02 | Petra S. Everworth | Zara H. Elmson | 525.74 | GJ-2025-0093237 |
| GJ-2025-0202797 | 2025-06-30 | Stock count adjustment SC-2025-Q2-SITE-07 | Petra S. Everworth | Odile S. Blackby | 428.59 | GJ-2025-0202797 |
| GJ-2025-0307326 | 2025-09-30 | Stock count adjustment SC-2025-Q3-SITE-09 | Fatima W. Cromman | Omar D. Hartridge | 319.74 | GJ-2025-0307326 |
| GJ-2026-0433865 | 2026-01-07 | Stock count adjustment SC-2025-Q4-SITE-05 correction | Casey A. Pemridge | Tessa A. Whitmore | 61.43 | GJ-2026-0433865 |
| GJ-2025-0317692 | 2025-10-07 | Stock count adjustment SC-2025-Q3-SITE-10 correction | Cyrus K. Pemby | Odile S. Blackby | 52.88 | GJ-2025-0317692 |
| GJ-2026-0433445 | 2026-01-07 | Stock count adjustment SC-2025-Q4-SITE-09 correction | Casey A. Pemridge | Leila T. Elmley | 50.84 | GJ-2026-0433445 |
| GJ-2026-0433855 | 2026-01-07 | Stock count adjustment SC-2025-Q4-SITE-07 correction | Casey A. Pemridge | Zara H. Elmson | 23.49 | GJ-2026-0433855 |
| GJ-2025-0210331 | 2025-07-07 | Stock count adjustment SC-2025-Q2-SITE-07 correction | Nora K. Everwell | Odile S. Blackby | 23.13 | GJ-2025-0210331 |
| GJ-2025-0209810 | 2025-07-07 | Stock count adjustment SC-2025-Q2-SITE-10 correction | Nora K. Everwell | Omar D. Hartridge | -33.16 | GJ-2025-0209810 |
| GJ-2025-0093500 | 2025-03-31 | Stock count adjustment SC-2025-Q1-SITE-09 | Petra S. Everworth | Zara H. Elmson | -34.35 | GJ-2025-0093500 |
| GJ-2025-0101753 | 2025-04-07 | Stock count adjustment SC-2025-Q1-SITE-10 correction | Fatima W. Cromman | Odile S. Blackby | -50.6 | GJ-2025-0101753 |
| GJ-2025-0427011 | 2025-12-31 | Stock count adjustment SC-2025-Q4-SITE-07 | Helen C. Fairbrook | Jamie S. Oakman | -121.88 | GJ-2025-0427011 |
| GJ-2025-0427518 | 2025-12-31 | Stock count adjustment SC-2025-Q4-SITE-05 | Helen C. Fairbrook | Odile S. Blackby | -510.94 | GJ-2025-0427518 |
| GJ-2025-0095161 | 2025-03-31 | Stock count adjustment SC-2025-Q1-SITE-10 | Petra S. Everworth | Tessa A. Whitmore | -1486.21 | GJ-2025-0095161 |
| GJ-2025-0307431 | 2025-09-30 | Stock count adjustment SC-2025-Q3-SITE-06 | Fatima W. Cromman | Omar D. Hartridge | -2217.38 | GJ-2025-0307431 |
| GJ-2025-0307451 | 2025-09-30 | Stock count adjustment SC-2025-Q3-SITE-03 | Fatima W. Cromman | Omar D. Hartridge | -2292.96 | GJ-2025-0307451 |
| GJ-2025-0203144 | 2025-06-30 | Stock count adjustment SC-2025-Q2-SITE-04 | Petra S. Everworth | Tessa A. Whitmore | -2661.98 | GJ-2025-0203144 |
| GJ-2025-0308147 | 2025-09-30 | Stock count adjustment SC-2025-Q3-SITE-10 | Fatima W. Cromman | Leila T. Elmley | -3724.54 | GJ-2025-0308147 |
| GJ-2025-0093440 | 2025-03-31 | Stock count adjustment SC-2025-Q1-SITE-06 | Petra S. Everworth | Zara H. Elmson | -5023.26 | GJ-2025-0093440 |
| GJ-2025-0202997 | 2025-06-30 | Stock count adjustment SC-2025-Q2-SITE-05 | Petra S. Everworth | Leila T. Elmley | -6484 | GJ-2025-0202997 |
| GJ-2025-0202978 | 2025-06-30 | Stock count adjustment SC-2025-Q2-SITE-02 | Petra S. Everworth | Omar D. Hartridge | -6551.86 | GJ-2025-0202978 |
| GJ-2025-0202324 | 2025-06-30 | Stock count adjustment SC-2025-Q2-SITE-09 | Petra S. Everworth | Omar D. Hartridge | -6902.47 | GJ-2025-0202324 |
| GJ-2025-0426399 | 2025-12-31 | Stock count adjustment SC-2025-Q4-SITE-10 | Helen C. Fairbrook | Omar D. Hartridge | -6914.1 | GJ-2025-0426399 |
| GJ-2025-0202344 | 2025-06-30 | Stock count adjustment SC-2025-Q2-SITE-10 | Petra S. Everworth | Tessa A. Whitmore | -7027.66 | GJ-2025-0202344 |
| GJ-2025-0426322 | 2025-12-31 | Stock count adjustment SC-2025-Q4-SITE-08 | Helen C. Fairbrook | Zara H. Elmson | -7831.97 | GJ-2025-0426322 |
| GJ-2025-0094092 | 2025-03-31 | Stock count adjustment SC-2025-Q1-SITE-07 | Petra S. Everworth | Zara H. Elmson | -10997.24 | GJ-2025-0094092 |
| GJ-2025-0201717 | 2025-06-30 | Stock count adjustment SC-2025-Q2-SITE-06 | Petra S. Everworth | Tessa A. Whitmore | -17962.44 | GJ-2025-0201717 |

## S13 [(policy)] Payments outside the policy's payment-run days [2, 4]
0 rows


## S14 [A7] Split purchases: same supplier, >= 2 invoices within 7 days, each in [90%, 100%) of an authority limit [5000.0, 10000.0, 25000.0, 50000.0, 250000.0]
15 rows

| supplier | lim | close_pairs | invoices | approvers | request_this |
|---|---|---|---|---|---|
| Quorfield Vacuum Chambers Corp | 50000 | 1 | 8 | ['Leila T. Elmley'] | GJ-2025-0294327 |
| Elkland Radiation Electronics LLC | 5000 | 1 | 11 | [''] | GJ-2025-0376090 |
| Quixport Optics Co | 5000 | 1 | 14 | [''] | GJ-2025-0385309 |
| Ravfield Bearings Corp | 10000 | 1 | 14 | [''] | GJ-2025-0169230 |
| Holdale Composites Co | 10000 | 1 | 16 | [''] | GJ-2025-0000621 |
| Varington Legal Services LLC | 5000 | 1 | 18 | ['Rahul E. Aldmore'] | GJ-2025-0284542 |
| Varley Fasteners LLC | 10000 | 1 | 19 | [''] | GJ-2025-0131555 |
| Junshire Castings Corp | 5000 | 98 | 1876 | [''] | GJ-2025-0010855 |
| Ulley Test Labs Corp | 5000 | 1 | 21 | ['Rahul E. Aldmore'] | GJ-2025-0324567 |
| Ixley Power Systems Corp | 5000 | 1 | 21 | [''] | GJ-2025-0249081 |
| Belway Bearings LLC | 5000 | 1 | 22 | [''] | GJ-2025-0199907 |
| Junhaven Castings LLC | 5000 | 1 | 22 | [''] | GJ-2025-0364378 |
| Ostbar Fasteners Corp | 5000 | 1 | 24 | [''] | GJ-2025-0350403 |
| Dellway Power Systems Ltd | 5000 | 1 | 27 | ['Rahul E. Aldmore'] | GJ-2025-0089225 |
| Marpoint Composites Corp | 5000 | 1 | 27 | [''] | GJ-2025-0398118 |

## S15 [C1 C2 C3] Costs moved into property and equipment by journal (POL-CAP: services are expensed; own labour needs a capital request)
12 rows

| prep | journals | services_in | round_amounts | self_approved | moved_back | capitalised | request_this | largest |
|---|---|---|---|---|---|---|---|---|
| Kenji N. Aldwell | 30 | 22 | 14 | 0 | 2 | 889405 | GJ-2025-0090605 | GJ-2025-0426769 |
| Odile S. Blackby | 10 | 10 | 10 | 9 | 0 | 584544 | GJ-2025-0091863 | GJ-2025-0091863 |
| Wei K. Greenton | 10 | 5 | 0 | 0 | 2 | 258188 |  | GJ-2025-0202415 |
| Casey A. Pemridge | 7 | 4 | 0 | 1 | 3 | 125592 |  | GJ-2025-0427451 |
| Vera E. Elmley | 6 | 3 | 0 | 3 | 0 | 161609 |  | GJ-2025-0200483 |
| Fatima W. Cromman | 3 | 3 | 0 | 3 | 0 | 54471 |  | GJ-2025-0092622 |
| Emil Y. Langfield | 3 | 3 | 0 | 0 | 0 | 191184 |  | GJ-2025-0426191 |
| Cyrus K. Pemby | 2 | 2 | 0 | 2 | 0 | 34280 |  | GJ-2025-0307895 |
| Petra S. Everworth | 6 | 2 | 0 | 0 | 1 | 196302 |  | GJ-2025-0200716 |
| Tariq P. Greenman | 3 | 2 | 0 | 2 | 0 | 81372 |  | GJ-2025-0424257 |
| Laura C. Carrwick | 2 | 2 | 0 | 0 | 0 | 51298 |  | GJ-2025-0305989 |
| Grace B. Crommore | 5 | 0 | 0 | 0 | 0 | 142199 |  | GJ-2025-0423302 |

## PBC plan: 124 entries = 124 units (priority: count) {1: 50, 2: 62, 3: 10, 4: 2} -> plan.csv