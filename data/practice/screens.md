# Ledger screens for `practice`

## Schema self-check (0 = this screen family needs adapting)

- OK  AP invoices ('<supplier> inv <number>'): 14672
- OK  AP payments ('pymt - <supplier> inv <number>'): 14660
- OK  AP control account ('%AP 001%'): 14667
- OK  manual wires ('Wire payment - <payee> ...'): 1294
- OK  payroll ('Payroll <period> employee <no>'): 16968
- OK  wages account ('%WAGES%'): 4245
- OK  expense claims ('Expense claim ...'): 5562
- OK  sales invoices with rep ('... inv INV-... SR <no>'): 22071
- OK  revenue accounts ('%REVENUE%'): 7468

## S1 Duplicate invoices paid twice (same supplier + amount, request the LATER entry: voucher shows who overrode the duplicate check)
69 rows

| supplier | amt | n | paid | invoices | request_this | keyed_by | dates |
|---|---|---|---|---|---|---|---|
| Estmont Castings Co | 863.19 | 2 | 2 | ['2025-504617', '2025-504617-A'] | GJ-2025-0009527 | ['Mei P. Hartson'] | ['2025-03-10', '2025-03-31'] |
| Estmont Castings Co | 1122.16 | 2 | 2 | ['R-2025-691487', '2025-691487'] | GJ-2025-0003755 | ['Mei P. Hartson'] | ['2025-02-10', '2025-01-24'] |
| Estmont Castings Co | 1445.5 | 2 | 2 | ['CR-2025-184339', '2025-184339'] | GJ-2025-0025393 | ['Mei P. Hartson'] | ['2025-08-18', '2025-07-28'] |
| Estmont Castings Co | 2109.28 | 2 | 2 | ['2025-375088', '2025-996633'] | GJ-2025-0014977 | ['Mei P. Hartson'] | ['2025-05-19', '2025-05-07'] |
| Estmont Castings Co | 11127.01 | 2 | 2 | ['2025-823149', '2025-590678'] | GJ-2025-0028779 | ['Mei P. Hartson'] | ['2025-09-03', '2025-09-16'] |
| Estmont Castings Co | 42885.57 | 2 | 2 | ['2025-524539', '2025-314855'] | GJ-2025-0023291 | ['Mei P. Hartson'] | ['2025-07-29', '2025-07-18'] |
| Holwood Fasteners Inc | 1315.06 | 2 | 2 | ['IN668569-A', 'IN668569'] | GJ-2025-0020494 | ['Mei P. Hartson'] | ['2025-07-02', '2025-06-24'] |
| Holwood Fasteners Inc | 2374.25 | 2 | 2 | ['IN432206-1', 'IN432206'] | GJ-2025-0016258 | ['Mei P. Hartson'] | ['2025-05-28', '2025-05-21'] |
| Holwood Fasteners Inc | 2933.75 | 2 | 2 | ['IN915557', 'IN915557R'] | GJ-2025-0006997 | ['Mei P. Hartson'] | ['2025-02-28', '2025-03-10'] |
| Holwood Fasteners Inc | 3358.92 | 2 | 2 | ['IN888155', 'IN888155-1'] | GJ-2025-0010779 | ['Mei P. Hartson'] | ['2025-03-28', '2025-04-11'] |
| Holwood Fasteners Inc | 3859.32 | 2 | 2 | ['IN169200', 'IN169200-1'] | GJ-2025-0027355 | ['Mei P. Hartson'] | ['2025-08-27', '2025-09-02'] |
| Holwood Fasteners Inc | 4589.58 | 2 | 2 | ['IN639811R', 'IN639811'] | GJ-2025-0009490 | ['Mei P. Hartson'] | ['2025-03-31', '2025-03-14'] |
| Holwood Fasteners Inc | 6235.06 | 2 | 2 | ['IN600140-1', 'IN600140'] | GJ-2025-0018966 | ['Mei P. Hartson'] | ['2025-06-23', '2025-06-05'] |
| Holwood Fasteners Inc | 7813.35 | 2 | 2 | ['IN597661/2', 'IN597661'] | GJ-2025-0018913 | ['Mei P. Hartson'] | ['2025-06-23', '2025-06-06'] |
| Holwood Fasteners Inc | 10028.23 | 2 | 2 | ['IN241699-1', 'IN241699'] | GJ-2025-0004503 | ['Mei P. Hartson'] | ['2025-02-17', '2025-01-29'] |
| Holwood Fasteners Inc | 17001.47 | 2 | 2 | ['IN612394R', 'IN612394'] | GJ-2025-0020823 | ['Mei P. Hartson'] | ['2025-07-07', '2025-06-26'] |
| Iskvard Actuators Co | 1493.96 | 2 | 2 | ['A704715-1', 'A704715'] | GJ-2025-0034219 | ['Mei P. Hartson'] | ['2025-10-29', '2025-10-14'] |
| Iskvard Actuators Co | 1535.96 | 2 | 2 | ['A697258', 'CR-A697258'] | GJ-2025-0023335 | ['Mei P. Hartson'] | ['2025-07-14', '2025-07-29'] |
| Iskvard Actuators Co | 3592.21 | 2 | 2 | ['A143838', 'A143838R'] | GJ-2025-0015029 | ['Mei P. Hartson'] | ['2025-04-28', '2025-05-19'] |
| Iskvard Actuators Co | 10514.67 | 2 | 2 | ['A982562', 'A199069'] | GJ-2025-0024625 | ['Mei P. Hartson'] | ['2025-07-18', '2025-08-08'] |
| Iskvard Actuators Co | 13687.24 | 2 | 2 | ['A620365R', 'A620365'] | GJ-2025-0004828 | ['Mei P. Hartson'] | ['2025-02-19', '2025-02-03'] |
| Iskvard Actuators Co | 46094.34 | 2 | 2 | ['A517697', 'A985095'] | GJ-2025-0031176 | ['Mei P. Hartson'] | ['2025-10-06', '2025-09-22'] |
| Northfield Radiation Electronics Inc | 5336.98 | 2 | 2 | ['A450872', 'A450872-1'] | GJ-2025-0016194 | ['Mei P. Hartson'] | ['2025-05-09', '2025-05-27'] |
| Northfield Radiation Electronics Inc | 9246 | 2 | 2 | ['A233490', 'A233490/2'] | GJ-2025-0015666 | ['Mei P. Hartson'] | ['2025-05-23', '2025-05-27'] |
| Northfield Radiation Electronics Inc | 10656.8 | 2 | 2 | ['A379658', 'A590415'] | GJ-2025-0012148 | ['Mei P. Hartson'] | ['2025-04-25', '2025-04-16'] |
| Northfield Radiation Electronics Inc | 12139.6 | 2 | 2 | ['A952014', 'A528929'] | GJ-2025-0033475 | ['Mei P. Hartson'] | ['2025-10-27', '2025-10-13'] |
| Northfield Radiation Electronics Inc | 13138.71 | 2 | 2 | ['A749569', 'A585288'] | GJ-2025-0027511 | ['Mei P. Hartson'] | ['2025-09-04', '2025-08-25'] |
| Paxbridge Legal Services Co | 1090.2 | 2 | 2 | ['INV-821496', 'A-INV-821496'] | GJ-2025-0033853 | ['Aisha V. Blackwick'] | ['2025-10-13', '2025-10-28'] |
| Paxbridge Legal Services Co | 1115.3 | 2 | 2 | ['INV-670886/2', 'INV-670886'] | GJ-2025-0006232 | ['Aisha V. Blackwick'] | ['2025-03-03', '2025-02-14'] |
| Paxbridge Legal Services Co | 1396.1 | 2 | 2 | ['CR-INV-682371', 'INV-682371'] | GJ-2025-0023304 | ['Aisha V. Blackwick'] | ['2025-07-29', '2025-07-21'] |
| Paxbridge Legal Services Co | 4202.09 | 2 | 2 | ['INV-208445', 'INV-496287'] | GJ-2025-0004424 | ['Aisha V. Blackwick'] | ['2025-02-06', '2025-02-14'] |
| Paxbridge Legal Services Co | 12426.79 | 2 | 2 | ['R-INV-747501', 'INV-747501'] | GJ-2025-0028949 | ['Aisha V. Blackwick'] | ['2025-09-18', '2025-09-02'] |
| Quorview Staffing Co | 471.15 | 2 | 2 | ['2025-168858', '2025-168858-A'] | GJ-2025-0024711 | ['Mei P. Hartson'] | ['2025-07-28', '2025-08-11'] |
| Quorview Staffing Co | 1312.03 | 2 | 2 | ['A-2025-783380', '2025-783380'] | GJ-2025-0029311 | ['Mei P. Hartson'] | ['2025-09-23', '2025-09-05'] |
| Quorview Staffing Co | 3569.3 | 2 | 2 | ['2025-222420', '2025-281062'] | GJ-2025-0018179 | ['Mei P. Hartson'] | ['2025-05-27', '2025-06-13'] |
| Quorview Staffing Co | 5686.37 | 2 | 2 | ['2025-926971', '2025-352241'] | GJ-2025-0021491 | ['Mei P. Hartson'] | ['2025-07-14', '2025-07-02'] |
| Quorview Staffing Co | 9643.92 | 2 | 2 | ['2025-351741', '2025-351741/2'] | GJ-2025-0005258 | ['Mei P. Hartson'] | ['2025-02-17', '2025-02-24'] |
| Quorview Staffing Co | 18029.45 | 2 | 2 | ['2025-680250', 'A-2025-680250'] | GJ-2025-0005271 | ['Mei P. Hartson'] | ['2025-02-05', '2025-02-24'] |
| Quorview Staffing Co | 18214.23 | 2 | 2 | ['2025-787684', '2025-422746'] | GJ-2025-0011573 | ['Mei P. Hartson'] | ['2025-04-21', '2025-04-01'] |
| Quorview Staffing Co | 20730.84 | 2 | 2 | ['2025-303960', '2025-567216'] | GJ-2025-0006983 | ['Mei P. Hartson'] | ['2025-03-10', '2025-03-04'] |
| Torwick Power Systems Inc | 674.41 | 2 | 2 | ['INV-818115', 'INV-818115-1'] | GJ-2025-0035892 | ['Mei P. Hartson'] | ['2025-10-27', '2025-11-11'] |
| Torwick Power Systems Inc | 2185.64 | 2 | 2 | ['INV-491429-1', 'INV-491429'] | GJ-2025-0007702 | ['Mei P. Hartson'] | ['2025-03-17', '2025-03-11'] |
| Torwick Power Systems Inc | 6282.88 | 2 | 2 | ['INV-369890/2', 'INV-369890'] | GJ-2025-0007740 | ['Mei P. Hartson'] | ['2025-03-18', '2025-03-03'] |
| Torwick Power Systems Inc | 11758.92 | 2 | 2 | ['INV-849799-1', 'INV-849799'] | GJ-2025-0014256 | ['Mei P. Hartson'] | ['2025-05-12', '2025-04-29'] |
| Torwick Power Systems Inc | 15711.33 | 2 | 2 | ['INV-164016/2', 'INV-164016'] | GJ-2025-0031120 | ['Mei P. Hartson'] | ['2025-10-03', '2025-09-15'] |
| Torwick Power Systems Inc | 18369.73 | 2 | 2 | ['INV-926068-A', 'INV-926068'] | GJ-2025-0004550 | ['Mei P. Hartson'] | ['2025-02-17', '2025-02-04'] |
| Torwick Power Systems Inc | 23618.36 | 2 | 2 | ['INV-476954', 'INV-476954-A'] | GJ-2025-0032522 | ['Mei P. Hartson'] | ['2025-10-09', '2025-10-17'] |
| Vexford Security LLC | 408.49 | 2 | 2 | ['IN404473', 'IN638074'] | GJ-2025-0029578 | ['Mei P. Hartson'] | ['2025-09-15', '2025-09-24'] |
| Vexford Security LLC | 513.19 | 2 | 2 | ['IN459301', 'A-IN459301'] | GJ-2025-0013525 | ['Mei P. Hartson'] | ['2025-04-28', '2025-05-05'] |
| Vexford Security LLC | 864.95 | 2 | 2 | ['IN402865', 'IN402865R'] | GJ-2025-0033888 | ['Mei P. Hartson'] | ['2025-10-22', '2025-10-28'] |
| Vexford Security LLC | 984.77 | 2 | 2 | ['IN340150', 'IN952891'] | GJ-2025-0013132 | ['Mei P. Hartson'] | ['2025-05-01', '2025-04-22'] |
| Vexford Security LLC | 1229.79 | 2 | 2 | ['R-IN164114', 'IN164114'] | GJ-2025-0027793 | ['Mei P. Hartson'] | ['2025-09-08', '2025-08-29'] |
| Vexford Security LLC | 1433.59 | 2 | 2 | ['IN917880', 'IN917880-1'] | GJ-2025-0014863 | ['Mei P. Hartson'] | ['2025-05-09', '2025-05-16'] |
| Vexford Security LLC | 1695.4 | 2 | 2 | ['IN363730', 'R-IN363730'] | GJ-2025-0028564 | ['Mei P. Hartson'] | ['2025-08-25', '2025-09-15'] |
| Vexford Security LLC | 6280.82 | 2 | 2 | ['IN131063', 'IN131036'] | GJ-2025-0003872 | ['Mei P. Hartson'] | ['2025-01-30', '2025-02-10'] |
| Vexford Security LLC | 13642.93 | 2 | 2 | ['IN246995', 'IN373016'] | GJ-2025-0016719 | ['Mei P. Hartson'] | ['2025-05-08', '2025-06-02'] |
| Vexford Security LLC | 31014.83 | 2 | 2 | ['IN848623', 'IN846823'] | GJ-2025-0033450 | ['Mei P. Hartson'] | ['2025-10-15', '2025-10-27'] |
| Wexley Consulting Co | 2989.95 | 2 | 2 | ['A955112-1', 'A955112'] | GJ-2025-0014321 | ['Mei P. Hartson'] | ['2025-05-12', '2025-05-06'] |
| Yarview Consulting Ltd | 521.86 | 2 | 2 | ['A720787R', 'A720787'] | GJ-2025-0008269 | ['Mei P. Hartson'] | ['2025-03-21', '2025-03-07'] |
| Yarview Consulting Ltd | 1084.18 | 2 | 2 | ['A902849', 'A905209'] | GJ-2025-0004823 | ['Mei P. Hartson'] | ['2025-02-12', '2025-02-18'] |

## S1b Goods invoices below the auto-approval line that still needed an approver (no stores match or duplicate flag) - request one per supplier
20 rows

| supplier | approved_small | n | request_these |
|---|---|---|---|
| Holwood Fasteners Inc | 10 | 35 | ['GJ-2025-0016258', 'GJ-2025-0020494', 'GJ-2025-0018913'] |
| Pellwell Fasteners Ltd | 8 | 27 | ['GJ-2025-0007113', 'GJ-2025-0022410', 'GJ-2025-0003727'] |
| Torwick Power Systems Inc | 7 | 62 | ['GJ-2025-0031120', 'GJ-2025-0004550', 'GJ-2025-0007740'] |
| Estmont Castings Co | 5 | 32 | ['GJ-2025-0003755', 'GJ-2025-0025393', 'GJ-2025-0014977'] |
| Iskvard Actuators Co | 4 | 46 | ['GJ-2025-0034219', 'GJ-2025-0004828', 'GJ-2025-0023335'] |
| Grenway Alloys Ltd | 3 | 100 | ['GJ-2025-0021443', 'GJ-2025-0001460', 'GJ-2025-0023228'] |
| Northfield Radiation Electronics Inc | 3 | 35 | ['GJ-2025-0033475', 'GJ-2025-0012148', 'GJ-2025-0027511'] |
| Varburn Alloys LLC | 3 | 201 | ['GJ-2025-0031077', 'GJ-2025-0019684', 'GJ-2025-0007670'] |
| Rinport Fasteners LLC | 3 | 142 | ['GJ-2025-0000748', 'GJ-2025-0003337', 'GJ-2025-0029303'] |
| Ostmark Actuators Inc | 3 | 131 | ['GJ-2025-0010262', 'GJ-2025-0020869', 'GJ-2025-0012132'] |
| Varpoint Radiation Electronics Inc | 2 | 37 | ['GJ-2025-0027568', 'GJ-2025-0000744'] |
| Zimgate Bearings LLC | 2 | 496 | ['GJ-2025-0030931', 'GJ-2025-0022457'] |
| Monwell Optics Co | 2 | 10 | ['GJ-2025-0038572', 'GJ-2025-0032556'] |
| Junington Castings Ltd | 2 | 32 | ['GJ-2025-0040078', 'GJ-2025-0028520'] |
| Zenmont Actuators LLC | 2 | 30 | ['GJ-2025-0003726', 'GJ-2025-0020653'] |
| Estshire Composites Ltd | 1 | 10 | ['GJ-2026-0042922'] |
| Ravridge Propellant Systems Ltd | 1 | 25 | ['GJ-2025-0009250'] |
| Camwell Fasteners Co | 1 | 23 | ['GJ-2025-0038626'] |
| Camdale Composites LLC | 1 | 24 | ['GJ-2025-0014046'] |
| Torway Bearings LLC | 1 | 30 | ['GJ-2025-0016649'] |

## S2 Voided/adjusted AP entries per supplier (look-alike: duplicates caught and voided)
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

## S3 Manual wire payees outside the supplier list (request ONE wire per payee; payee_setup shows address keyed + who keyed it)
104 rows

| payee | n | total | preparers | approvers | self_appr | request_this |
|---|---|---|---|---|---|---|
| Varcrest Research | 15 | 223742 | ['Kofi D. Mercombe'] | ['Jordan G. Thornbrook'] | 0 | GJ-2025-0001066 |
| Torham Capital | 14 | 289979 | ['Kofi D. Mercombe'] | ['Jordan G. Thornbrook'] | 0 | GJ-2025-0003054 |
| Elkstone Advisors | 13 | 238191 | ['Kofi D. Mercombe'] | ['Jordan G. Thornbrook'] | 0 | GJ-2025-0000892 |
| Northford Agency | 13 | 236715 | ['Kofi D. Mercombe'] | ['Jordan G. Thornbrook'] | 0 | GJ-2025-0001668 |
| Ostside Realty | 13 | 190786 | ['Kofi D. Mercombe'] | ['Kofi D. Mercombe'] | 13 | GJ-2025-0003322 |
| Havmere Agency | 11 | 148373 | ['Kofi D. Mercombe'] | ['Jordan G. Thornbrook'] | 0 | GJ-2025-0001724 |
| Ulham Estates | 10 | 191495 | ['Kofi D. Mercombe'] | ['Jordan G. Thornbrook'] | 0 | GJ-2025-0001764 |
| Lormont Planning | 10 | 106296 | ['Kofi D. Mercombe'] | ['Kofi D. Mercombe'] | 10 | GJ-2025-0001475 |
| Iskvard Brokers | 8 | 153698 | ['Kofi D. Mercombe'] | ['Jordan G. Thornbrook'] | 0 | GJ-2025-0003587 |
| Lorfield Brokers | 8 | 119630 | ['Kofi D. Mercombe'] | ['Jordan G. Thornbrook'] | 0 | GJ-2025-0009852 |
| Nevley Agency | 7 | 159281 | ['Kofi D. Mercombe'] | ['Jordan G. Thornbrook'] | 0 | GJ-2025-0007895 |
| Jorbrook Architects | 7 | 74801 | ['Cyrus C. Halworth'] | ['Kofi D. Mercombe'] | 0 | GJ-2025-0000884 |
| Cambar Agency | 6 | 188073 | ['Kofi D. Mercombe'] | ['Kofi D. Mercombe'] | 6 | GJ-2025-0001650 |
| Ternfield Studio | 6 | 136764 | ['Kofi D. Mercombe'] | ['Jordan G. Thornbrook'] | 0 | GJ-2025-0006882 |
| Campoint Planning | 6 | 96872 | ['Kofi D. Mercombe'] | ['Jordan G. Thornbrook'] | 0 | GJ-2025-0008000 |
| Moncrest Ventures | 6 | 88947 | ['Kofi D. Mercombe'] | ['Jordan G. Thornbrook'] | 0 | GJ-2025-0000880 |
| Nevridge Recruitment | 5 | 71788 | ['Kofi D. Mercombe'] | ['Jordan G. Thornbrook'] | 0 | GJ-2025-0003055 |
| Lorford Counsel | 5 | 1869 | ['Clara N. Merwell'] | ['Clara N. Merwell'] | 5 | GJ-2025-0003082 |
| Selmill Laboratories | 1 | 55264 | ['Cyrus C. Halworth'] | ['Jordan G. Thornbrook'] | 0 | GJ-2026-0042043 |
| Kelvard Leasing | 1 | 54443 | ['Cyrus C. Halworth'] | ['Jordan G. Thornbrook'] | 0 | GJ-2025-0014214 |
| Arbhaven Translations | 1 | 53728 | ['Cyrus C. Halworth'] | ['Jordan G. Thornbrook'] | 0 | GJ-2025-0039355 |
| Quinn D. Halworth | 1 | 27352 | ['Cyrus C. Halworth'] | ['Kofi D. Mercombe'] | 0 | GJ-2025-0017876 |
| Ixham Valuers | 1 | 25931 | ['Cyrus C. Halworth'] | ['Kofi D. Mercombe'] | 0 | GJ-2025-0025135 |
| Wexport Studio | 1 | 23500 | ['Cyrus C. Halworth'] | ['Kofi D. Mercombe'] | 0 | GJ-2025-0027752 |
| Ixington Surveyors | 1 | 21325 | ['Cyrus C. Halworth'] | ['Kofi D. Mercombe'] | 0 | GJ-2025-0008223 |
| Lorgate Research | 1 | 20642 | ['Clara N. Merwell'] | ['Kofi D. Mercombe'] | 0 | GJ-2025-0037258 |
| Coriton Laboratories | 1 | 19380 | ['Cyrus C. Halworth'] | ['Kofi D. Mercombe'] | 0 | GJ-2025-0034491 |
| Anton E. Stanmore | 1 | 18838 | ['Clara N. Merwell'] | ['Kofi D. Mercombe'] | 0 | GJ-2025-0025568 |
| Marridge Valuers | 1 | 17588 | ['Clara N. Merwell'] | ['Kofi D. Mercombe'] | 0 | GJ-2025-0018325 |
| Orlport Capital | 1 | 17367 | ['Clara N. Merwell'] | ['Kofi D. Mercombe'] | 0 | GJ-2025-0014093 |
| Elkgate Estates | 1 | 17098 | ['Clara N. Merwell'] | ['Kofi D. Mercombe'] | 0 | GJ-2025-0011537 |
| Tormark Advisors | 1 | 16187 | ['Cyrus C. Halworth'] | ['Kofi D. Mercombe'] | 0 | GJ-2025-0040534 |
| Grenington Leasing | 1 | 15653 | ['Clara N. Merwell'] | ['Kofi D. Mercombe'] | 0 | GJ-2025-0008972 |
| Iskstone Planning | 1 | 15167 | ['Cyrus C. Halworth'] | ['Kofi D. Mercombe'] | 0 | GJ-2025-0024781 |
| Northland Holdings | 1 | 14633 | ['Clara N. Merwell'] | ['Kofi D. Mercombe'] | 0 | GJ-2025-0021453 |
| Paxley Advisors | 1 | 13623 | ['Clara N. Merwell'] | ['Kofi D. Mercombe'] | 0 | GJ-2025-0037690 |
| Yarington Laboratories | 1 | 13520 | ['Clara N. Merwell'] | ['Kofi D. Mercombe'] | 0 | GJ-2025-0028417 |
| Elkham Capital | 1 | 12739 | ['Clara N. Merwell'] | ['Kofi D. Mercombe'] | 0 | GJ-2026-0042757 |
| Rindale Associates | 1 | 12235 | ['Cyrus C. Halworth'] | ['Kofi D. Mercombe'] | 0 | GJ-2025-0017266 |
| Jorridge Ventures | 1 | 11257 | ['Cyrus C. Halworth'] | ['Kofi D. Mercombe'] | 0 | GJ-2025-0017356 |
| Elkmont Planning | 1 | 11197 | ['Cyrus C. Halworth'] | ['Kofi D. Mercombe'] | 0 | GJ-2026-0043456 |
| Belmont Associates | 1 | 10751 | ['Cyrus C. Halworth'] | ['Kofi D. Mercombe'] | 0 | GJ-2025-0020662 |
| Ixiton Trading | 1 | 10466 | ['Cyrus C. Halworth'] | ['Kofi D. Mercombe'] | 0 | GJ-2025-0009424 |
| Robin C. Greenmore | 1 | 10246 | ['Clara N. Merwell'] | ['Kofi D. Mercombe'] | 0 | GJ-2025-0027123 |
| Junburn Ventures | 1 | 10113 | ['Cyrus C. Halworth'] | ['Kofi D. Mercombe'] | 0 | GJ-2025-0018664 |
| Raviton Partners | 1 | 10094 | ['Cyrus C. Halworth'] | ['Kofi D. Mercombe'] | 0 | GJ-2025-0039364 |
| Orlview Ventures | 1 | 9326 | ['Clara N. Merwell'] | ['Kofi D. Mercombe'] | 0 | GJ-2025-0030454 |
| Corfield Analytics | 1 | 8794 | ['Clara N. Merwell'] | ['Kofi D. Mercombe'] | 0 | GJ-2025-0010559 |
| Arbiton Surveyors | 1 | 8580 | ['Cyrus C. Halworth'] | ['Kofi D. Mercombe'] | 0 | GJ-2025-0032308 |
| Monland Valuers | 1 | 8525 | ['Cyrus C. Halworth'] | ['Kofi D. Mercombe'] | 0 | GJ-2025-0008930 |
| Moncrest Capital | 1 | 8520 | ['Cyrus C. Halworth'] | ['Kofi D. Mercombe'] | 0 | GJ-2025-0008896 |
| Kilbar Agency | 1 | 8325 | ['Clara N. Merwell'] | ['Kofi D. Mercombe'] | 0 | GJ-2026-0045065 |
| Holside Surveyors | 1 | 8262 | ['Cyrus C. Halworth'] | ['Kofi D. Mercombe'] | 0 | GJ-2025-0027940 |
| Monland Estates | 1 | 7860 | ['Clara N. Merwell'] | ['Kofi D. Mercombe'] | 0 | GJ-2025-0039734 |
| Dorcrest Counsel | 1 | 7834 | ['Clara N. Merwell'] | ['Kofi D. Mercombe'] | 0 | GJ-2025-0016862 |
| Kelridge Partners | 1 | 7042 | ['Cyrus C. Halworth'] | ['Kofi D. Mercombe'] | 0 | GJ-2025-0019297 |
| Junham Ventures | 1 | 7001 | ['Clara N. Merwell'] | ['Kofi D. Mercombe'] | 0 | GJ-2025-0028101 |
| Belwell Architects | 1 | 6297 | ['Clara N. Merwell'] | ['Kofi D. Mercombe'] | 0 | GJ-2025-0032707 |
| Galiton Architects | 1 | 6176 | ['Cyrus C. Halworth'] | ['Kofi D. Mercombe'] | 0 | GJ-2025-0029328 |
| Ostington Holdings | 1 | 5957 | ['Cyrus C. Halworth'] | ['Kofi D. Mercombe'] | 0 | GJ-2025-0031929 |

## S4 Payroll: pay far above the job title's median (ghost employees were 2.5x and 1.7x; next was 1.25x)
2 rows

| name | title | monthly_gross | title_median | ratio | first | payslips | request_this |
|---|---|---|---|---|---|---|---|
| Wei T. Cromwood | Maintenance engineer | 10770 | 4282 | 2.51 | 2025-05 | 9 | GJ-2025-0015788 |
| Kenji W. Everford | Production technician | 7478 | 4492 | 1.66 | 2025-05 | 9 | GJ-2025-0015702 |

## S5 Payroll after a 'final pay' (look-alike check: rehire / resignation withdrawn have HR actions and timesheet hours)
4 rows

| p.emp | name | final_pay | later | request_this |
|---|---|---|---|---|
| 904258 | Victor Y. Merbrook | 2025-04 | ['2025-05'] | GJ-2025-0015983 |
| 158341 | Clara Y. Whitson | 2025-07 | ['2025-11', '2025-08', '2025-09', '2025-10', '2025-12', '2026-01'] | GJ-2025-0026101 |
| 700018 | Alex R. Thornton | 2025-07 | ['2025-12', '2025-10', '2025-11', '2025-09'] | GJ-2025-0029907 |
| 505207 | Peter M. Dunwick | 2025-07 | ['2025-08'] | GJ-2025-0026223 |

## S6 Expense claimants: volume, near-threshold, same-day (Dunman = look-alike: near-500 daily allowances were NOT the fraud)
15 rows

| who | n | total | near500 | near60 | over500 | request_this |
|---|---|---|---|---|---|---|
| Leslie K. Dunman | 103 | 42645 | 73 | 1 | 4 | GJ-2025-0001101 |
| Diego C. Blackley | 87 | 37979 | 5 | 0 | 28 | GJ-2025-0000279 |
| Omar F. Carrman | 84 | 26227 | 11 | 0 | 15 | GJ-2025-0000465 |
| Aisha A. Langwell | 81 | 36148 | 4 | 2 | 27 | GJ-2025-0001139 |
| Emil K. Merwood | 79 | 26275 | 19 | 1 | 8 | GJ-2025-0000995 |
| Robin P. Fenfield | 59 | 17110 | 11 | 1 | 8 | GJ-2025-0000212 |
| Rafael N. Blackmore | 46 | 13963 | 11 | 2 | 7 | GJ-2025-0001660 |
| Lena T. Winley | 43 | 10882 | 11 | 1 | 1 | GJ-2025-0000747 |
| Anton L. Thornwick | 41 | 14099 | 2 | 1 | 7 | GJ-2025-0000908 |
| Callum E. Northwood | 40 | 12298 | 0 | 0 | 9 | GJ-2025-0000167 |
| Signe H. Marlcombe | 39 | 10747 | 0 | 2 | 7 | GJ-2025-0001065 |
| Esme D. Northwell | 37 | 14558 | 11 | 1 | 6 | GJ-2025-0000191 |
| Wei H. Fenton | 37 | 13171 | 0 | 0 | 6 | GJ-2025-0000545 |
| Peter L. Pemmore | 36 | 11461 | 2 | 1 | 8 | GJ-2025-0002734 |
| Grace M. Drayford | 34 | 8708 | 0 | 0 | 6 | GJ-2025-0001439 |

## S6b Expense claims just under the second-approval line WITH CENTS (receipted; overclaim candidates) vs whole-dollar (allowances = look-alike)
10 rows

| who | claims | near_limit_cents | near_limit_whole | request_these |
|---|---|---|---|---|
| Emil K. Merwood | 79 | 19 | 0 | ['GJ-2025-0029461', 'GJ-2025-0003641', 'GJ-2025-0010493', 'GJ-2025-0018164', 'GJ |
| Robin P. Fenfield | 59 | 11 | 0 | ['GJ-2025-0005916', 'GJ-2025-0017396', 'GJ-2025-0016669', 'GJ-2025-0023914', 'GJ |
| Esme D. Northwell | 37 | 11 | 0 | ['GJ-2025-0008180', 'GJ-2025-0028384', 'GJ-2025-0001279', 'GJ-2025-0028793', 'GJ |
| Omar F. Carrman | 84 | 11 | 0 | ['GJ-2025-0004654', 'GJ-2025-0005043', 'GJ-2025-0010120', 'GJ-2025-0011519', 'GJ |
| Lena T. Winley | 43 | 11 | 0 | ['GJ-2025-0040007', 'GJ-2025-0036230', 'GJ-2025-0017488', 'GJ-2025-0004363', 'GJ |
| Diego C. Blackley | 87 | 5 | 0 | ['GJ-2025-0027396', 'GJ-2025-0027646', 'GJ-2025-0036103', 'GJ-2025-0030262', 'GJ |
| Aisha A. Langwell | 81 | 4 | 0 | ['GJ-2025-0022151', 'GJ-2025-0040082', 'GJ-2025-0032033', 'GJ-2025-0026616'] |
| Peter L. Pemmore | 36 | 2 | 0 | ['GJ-2025-0006832', 'GJ-2025-0007606'] |
| Anton L. Thornwick | 41 | 2 | 0 | ['GJ-2025-0019716', 'GJ-2025-0032953'] |
| Vera D. Cromton | 26 | 2 | 0 | ['GJ-2025-0007360', 'GJ-2025-0031052'] |

## S7 Expense repayments of overclaims (look-alike: caught and repaid)
2 rows

| entry | posting_date | memo | preparer |
|---|---|---|---|
| GJ-2025-0021317 | 2025-07-10 | Repayment of overclaimed amount EC-5994 employee 452148 | Nico D. Garfield |
| GJ-2025-0032626 | 2025-10-20 | Repayment of overclaimed amount EC-6630 employee 351462 | Dev B. Greenley |

## S8 Invoices paid much faster than the supplier's own median (<=7 days vs median >=25)
16 rows

| supplier | median_days | fast | n | fast_entries |
|---|---|---|---|---|
| Corbridge Actuators Co | 32 | 7 | 32 | ['GJ-2025-0029611', 'GJ-2025-0008225', 'GJ-2025-0029118', 'GJ-2025-0014650', 'GJ |
| Rinport Fasteners LLC | 32 | 4 | 129 | ['GJ-2025-0011926', 'GJ-2025-0003337', 'GJ-2025-0008244', 'GJ-2025-0017664'] |
| Ostmark Actuators Inc | 32 | 4 | 120 | ['GJ-2025-0010262', 'GJ-2025-0030313', 'GJ-2025-0020869', 'GJ-2025-0012132'] |
| Cambridge Alloys Ltd | 31.5 | 3 | 42 | ['GJ-2025-0003334', 'GJ-2025-0004413', 'GJ-2026-0042407'] |
| Varburn Alloys LLC | 47 | 3 | 183 | ['GJ-2025-0024531', 'GJ-2025-0017383', 'GJ-2025-0014049'] |
| Orlridge Alloys Co | 32 | 3 | 41 | ['GJ-2025-0038290', 'GJ-2025-0018298', 'GJ-2025-0028338'] |
| Dorway Propellant Systems Inc | 31 | 3 | 23 | ['GJ-2025-0021481', 'GJ-2025-0013790', 'GJ-2026-0042699'] |
| Norcrest Cleaning Co | 32 | 2 | 77 | ['GJ-2025-0018323', 'GJ-2025-0018160'] |
| Grenway Alloys Ltd | 47 | 2 | 64 | ['GJ-2025-0041803', 'GJ-2025-0011876'] |
| Zenhaven Fasteners Corp | 32 | 2 | 61 | ['GJ-2025-0039142', 'GJ-2025-0000863'] |
| Killey Bearings LLC | 46.5 | 2 | 22 | ['GJ-2025-0010915', 'GJ-2025-0008156'] |
| Selbar Power Systems Inc | 47 | 2 | 39 | ['GJ-2025-0037318', 'GJ-2025-0016709'] |
| Ravgate Legal Services Ltd | 31 | 2 | 29 | ['GJ-2025-0031504', 'GJ-2025-0031812'] |
| Iskiton Propellant Systems LLC | 32 | 2 | 60 | ['GJ-2025-0028128', 'GJ-2025-0028094'] |
| Pellbar Power Systems Ltd | 32 | 2 | 31 | ['GJ-2025-0019042', 'GJ-2025-0007156'] |
| Grenbridge Thermal Materials Ltd | 32 | 2 | 67 | ['GJ-2025-0007293', 'GJ-2025-0039344'] |

## S9 Sales: rep Q4 booked revenue (= incentive 'Booked'); request one sales entry per rep to get target/payout
8 rows

| rep | q4_booked | request_this |
|---|---|---|
| Omar F. Carrman | 6446356 | GJ-2026-0045151 |
| Leslie K. Dunman | 3934304 | GJ-2026-0045063 |
| Diego T. Stanwood | 3680886 | GJ-2026-0045141 |
| Diego C. Blackley | 3429643 | GJ-2026-0045094 |
| Grace M. Drayford | 3394911 | GJ-2026-0045155 |
| Anton L. Thornwick | 3285157 | GJ-2026-0045148 |
| Dev B. Greenley | 3088692 | GJ-2026-0045122 |
| Rafael N. Blackmore | 1696027 | GJ-2026-0045103 |

## S10 Large credit notes (who keyed, who approved)
19 rows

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
| GJ-2025-0010584 | 2025-04-09 | Torley Minerals Ltd credit note CN-35502 | Dev K. Mercombe | Aisha R. Garcombe | 30820 |
| GJ-2025-0008008 | 2025-03-19 | Juncrest Survey LLC credit note CN-35085 | Laura E. Winwood | Aisha R. Garcombe | 29426 |
| GJ-2026-0045088 | 2026-01-30 | Fenburn Minerals Ltd credit note CN-41226 | Laura E. Winwood | Aisha R. Garcombe | 28037 |
| GJ-2025-0018060 | 2025-06-12 | Wexland Resources Inc credit note CN-36759 | Laura E. Winwood | Aisha R. Garcombe | 27778 |

## S11 Self-approved entries (preparer = approver) by person and kind
5 rows

| preparer | source | example | n | amt |
|---|---|---|---|---|
| Kofi D. Mercombe | General | Wire payment - Lormont Planning per agreement | 212 | 886019 |
| Clara N. Merwell | General | Accrual - rent and occupancy #-# | 156 | 647576 |
| Cyrus C. Halworth | General | Accrual - professional fees #-# | 136 | 545749 |
| Mateo Y. Thornley | Expense Claims | Expense claim EC-# employee # | 7 | 1971 |
| Robert E. Langman | Expense Claims | Expense claim EC-# employee # | 4 | 906 |

## S12 Stock count adjustments by counter site (count sheets name the counter)
15 rows

| entry | d | m | prep | loss |
|---|---|---|---|---|
| GJ-2025-0041828 | 2025-12-31 | Stock count adjustment SC-2025-Q4-SITE-07 | Clara N. Merwell | 17327.04 |
| GJ-2025-0041762 | 2025-12-31 | Stock count adjustment SC-2025-Q4-SITE-02 | Clara N. Merwell | 8981.22 |
| GJ-2025-0009502 | 2025-03-31 | Stock count adjustment SC-2025-Q1-SITE-06 | Cyrus C. Halworth | 8902.77 |
| GJ-2025-0041714 | 2025-12-31 | Stock count adjustment SC-2025-Q4-SITE-05 | Clara N. Merwell | 6189.44 |
| GJ-2025-0041785 | 2025-12-31 | Stock count adjustment SC-2025-Q4-SITE-04 | Clara N. Merwell | 4355.98 |
| GJ-2025-0009382 | 2025-03-31 | Stock count adjustment SC-2025-Q1-SITE-03 | Cyrus C. Halworth | 3407.13 |
| GJ-2025-0030463 | 2025-09-30 | Stock count adjustment SC-2025-Q3-SITE-02 | Clara N. Merwell | 3360.1 |
| GJ-2025-0030682 | 2025-09-30 | Stock count adjustment SC-2025-Q3-SITE-03 | Clara N. Merwell | 2899.24 |
| GJ-2025-0020076 | 2025-06-30 | Stock count adjustment SC-2025-Q2-SITE-06 | Clara N. Merwell | 2033.96 |
| GJ-2025-0009466 | 2025-03-31 | Stock count adjustment SC-2025-Q1-SITE-07 | Cyrus C. Halworth | 1850.24 |
| GJ-2025-0020078 | 2025-06-30 | Stock count adjustment SC-2025-Q2-SITE-03 | Clara N. Merwell | 1433.66 |
| GJ-2025-0030624 | 2025-09-30 | Stock count adjustment SC-2025-Q3-SITE-06 | Clara N. Merwell | 1295.04 |
| GJ-2025-0009557 | 2025-03-31 | Stock count adjustment SC-2025-Q1-SITE-05 | Cyrus C. Halworth | 1244.88 |
| GJ-2025-0041824 | 2025-12-31 | Stock count adjustment SC-2025-Q4-SITE-06 | Clara N. Merwell | 274.4 |
| GJ-2025-0030654 | 2025-09-30 | Stock count adjustment SC-2025-Q3-SITE-07 | Clara N. Merwell | 267.6 |

## S13 Payments outside the Tue/Thu payment runs
0 rows
