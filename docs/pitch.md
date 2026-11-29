# PaperTrail: Pitch Scripts (Big Berlin Hack, Cortea track)

2026-11-28 · @Nodir

## Final pitch (3 min, for the €10k jury)

The Final pitch runs 2:55 and is built on two true moments from the practice case: the accusation we got wrong, and the rule we built because of it. Final results come back only after the event, so the scoreboard shows units, tokens and practice accuracy, never "fraudsters caught". Words in [brackets] come from Sunday's run (list under "Numbers to fill"). Nodir speaks; the demo driver clicks.

### 0:00 Hook (25 s)

_Screen: a finance manager's case card, stamped "Accused · wrong"._

"Last night we accused a finance manager of fraud. He had approved his own wires: €485,000 to three companies on no supplier list, one payment twice his approval limit. We cited nine documents."

"The answer came back: wrong."

"Every control was broken. That still didn't prove he took a cent."

### 0:25 Problem (20 s)

"Companies lose about 5% of their revenue to fraud, and a typical case runs a year before anyone notices."

"Auditors don't lack red flags: a million ledger lines throw up thousands. What's scarce is proof. Every document costs time, and a wrong accusation costs someone their career."

### 0:45 The rule (25 s)

_Screen: Screen → Rank → Prove → Sign._

"So PaperTrail has one rule it never breaks: no accusation without a document that ties the person to the money: ownership, a bank account, a household. Broken controls start an investigation. They never end one."

"It screens the whole ledger with code, follows each red flag past the clerk who typed it to the person who benefits, and buys only the documents that can settle the case."

### 1:10 Live demo (75 s)

1. Overview (10 s): "[1M] entries screened. Zero documents bought, zero AI tokens. [N] people ranked, [C] cleared from free records."
2. The look-alike (15 s): "[This accountant approved his own €85,000 wire.] Any red-flag tool accuses him. A free register shows the controller handed his team the month-end close that week. Cleared, without buying a document."
3. Behind the clerk (25 s): "[An accounts-payable clerk keyed this invoice. But a department manager ordered it, signed for the goods himself, and stores never logged them. Asked where they went, he wrote: 'I signed the receipts myself.']"
4. The bar (15 s): "Strong case. Not proof yet: nothing ties him to the supplier's owner. PaperTrail blocks the accusation and plans the one document that could settle it." _Screen: Sign-off, one red check._
5. Sign (10 s): "When every check is green, the auditor signs. The accusation goes out with every document attached."

### 2:25 Result (15 s)

_Screen: scoreboard._

"Final case: [A] accusations from [U] documents and [T] AI tokens, about $[x]. Plain screening of the same red flags would have cost [B] units and fed a model [TB] tokens."

### 2:40 Why now and close (15 s)

"The revised ISA 240 raises auditors' fraud duties for 2027 financial statements, and German bookkeeping already says: no booking without a document."

"PaperTrail adds: no accusation without one that reaches the money. We learned that on practice, so no auditor has to learn it on a real person."

_Over time? Cut the second Problem line first, then demo step 1. To open on a win instead, lead with demo step 2 as the hook and tell the wrong accusation under "The rule"._

## How PaperTrail works: technology and owners

Free records first, units only for documents that settle a case, tokens only where the text isn't structured. Each lead goes through four steps and ends in one of three outcomes; only a proven case reaches the auditor's signature.

_[Diagram in the doc: PaperTrail flow · 4 steps, 3 outcomes]_

Each lead buys 1–3 entries at a time until it is proven, cleared or handed to a person.

| Step | What happens | Technology: why and how | Cost | Owner |
| --- | --- | --- | --- | --- |
| 1. Screen | Scan the whole ledger plus the staff, supplier and customer records for red flags | SQL rules, no model: Spark SQL (PySpark) or DuckDB, decided Saturday night. One rule per pattern in Cortea's docs; each hit names an entry, a person, a role and a reason | 0 units, 0 tokens | Bhuvi |
| 2. Rank and free checks | Group hits by person across every role; clear look-alikes | Our own code: score = rules × money × link to one person. The disclosures register, delegations and authority matrix clear people for free | 0 units, 0 tokens | Utkarsh |
| 3. Ask for less | Buy the 1–3 entries most likely to settle a lead | Cortea document API through one shared client: cache (no entry bought twice), Idempotency-Key, at most 3 IDs per call. The first unit buys the entry whose paperwork names who ordered, received and onboarded | 1 unit per entry; downloads free | Utkarsh (which entry), Karthi (client and cache) |
| 4. Prove | Read each document into fields, then check the evidence bar | Code reads HTML and CSV (137 of 142 documents in Wave 1). Gemini Flash-Lite with a JSON schema reads PDFs and images; Gemini Pro only when fields conflict, and to draft the 50–4,000-character reasoning from a compact evidence packet. The bar is a code check: a document that ties the person to the money | about 1.5k tokens per PDF and 2k per case (estimates) | Nodir |
| Outcome: proven | The auditor signs; the accusation goes out with name, employee number, entries and documents | One confirm click, then the Cortea accuse API. No code path accuses without it | free, but wrong ones count | Karthi |
| Outcome: cleared or needs review | The lead is closed and shown on the Cleared list, or handed to the auditor | Streamlit review screen | 0 units, 0 tokens | Nodir |
| Under every step | Units, tokens, model and $ per step | Run log, checked against Cortea's usage counter | none | Karthi |

Cut: ClickHouse, Vonage 2FA, Aikido and Tavily. Cortea doesn't judge security, so the hours go to accuracy. Not used: Gradium and Distil Labs.

## Where PaperTrail fits in Cortea's audit process

PaperTrail works in fieldwork, where fraud is found, and feeds the planning and final review that Cortea already covers. Cortea's public website lists no fraud or journal-entry testing, so PaperTrail fills a gap rather than competing.

_[Diagram in the doc: Audit process map · Cortea today vs. PaperTrail, 4 stages]_

Read down a column to see what each side does at that stage; the highlighted box is where PaperTrail does its main work.

- **Planning:** Cortea's risk analysis is aligned with ISA 315. Our Screen and Rank steps feed fraud risks into it: the "fraud lens" the revised ISA 240 asks for.
- **Fieldwork:** Cortea tests document samples, validates figures and tracks file requests. PaperTrail decides which document to request and proves cases on suspects, not random samples.
- **Completion:** Cortea's Audit Quality Agents review the file before sign-off. PaperTrail hands them an evidence pack for every accusation.
- **Sign-off:** both follow the same rule, Cortea's own words: "AI supports. Auditors decide."

This map is built from Cortea's public pages ([cortea.ai](https://www.cortea.ai/), [Vestbee, June 2026](https://vestbee.com/blog/articles/cortea-raises-12-m)), which may not show everything. Ask Cortea whether they already test journal entries or fraud.

## Questions to clarify today

The first four Cortea answers change how we build, so ask them first: the scoring, how requests are ranked, what counts as correct, and whether cleared people count. Write each answer into the last column.

| Ask | Question | Why it matters | Who asks | Answer |
| --- | --- | --- | --- | --- |
| Cortea | How is the score built: weight of correct accusations, wrong accusations and the number of document requests? | Sets how many requests a lead may use before we stop | Nodir | Not published. Track owners said: few metered units with high accuracy first, then token efficiency and model choice, then the pitch. Assume a wrong accusation costs more than a few extra units. |
| Cortea | Is the request leaderboard ranked by total requests or by requests per case found? | Decides whether small cases are worth chasing | Karthi | Likely total metered_units on the Final (the API says fewer is better). Plan for total, so skip small cases that need many units. |
| Cortea | What counts as a correct accusation: the person only, or also the amount and the cited documents? | Decides what the Prove step must deliver | Utkarsh | Answered by the API docs: the person is responsible and at least one cited entry is part of what they did. Scheme and amount are not needed. |
| Cortea | The brief asks who is not committing fraud. How do we report people we cleared? | Our innocent-suspect story depends on it counting | Nodir | No API for it. Probably judged only in the demo, so show the Cleared list there; it doesn't add to the score. |
| Cortea | Can we send accusations more than once, or is the first one final? | Decides whether we accuse early or wait for more proof | Karthi | Answered by the API docs: resending the same accusation changes nothing. On the Final, GET lists ours and DELETE withdraws one before 14:00; assume a withdrawn wrong one no longer counts. |
| Cortea | Which document formats come back (PDF, image, scan), and are there API rate limits? | Decides how Gemini reads them and how fast we can run | Karthi | Answered: PDF, image, HTML or CSV (practice: 96% HTML/CSV). 60 requests a minute, 4 at once, at most 100 IDs and 50 documents per request. |
| Cortea | When is the practice solution published? | We validate against it before the main case | Bhuvi | Never: each practice accusation answers correct true or false at once. That is our validation (5 of 6 found). |
| Cortea | How long is the track demo, and who judges it? | Sets the length of the track script | Nodir | Unknown. Assume about 3 minutes, judged by the Cortea team; keep the track script at 2:40 with a 90-second cut. |
| Cortea | In a real audit, how many hours does one round of document requests cost? | Our economics answer to "Who pays?" | Nodir | Unknown. Say "days, not minutes": each request round waits on the client. Don't quote a number. |
| Cortea | Do you already test journal entries or fraud anywhere in your platform? | Decides whether we pitch PaperTrail as a new fraud module or as an investigation layer on top | Nodir | Probably not: their public site lists no fraud or journal-entry testing. Pitch PaperTrail as a fraud layer on top, and say we couldn't confirm it. |
| Organisers | Is code written before the hackathon allowed? | Decides what we may reuse | Karthi | Assume no. Say plainly that everything shown was built this weekend. |
| Organisers | How do we enter side challenges: a separate form or a box in the main submission? Can one project enter several? | We aim for Gemini, Aikido, ClickHouse and maybe Vonage | Nodir | Assume a box in the main submission; tick Gemini (and ClickHouse if it stays). Aikido and Vonage are cut. |
| Organisers | How long is the Final pitch, and can we use our own laptop and phone on stage? | The demo and the 2FA step need them | Nodir | Assume 3 minutes on our own laptop. No phone needed now that 2FA is cut. |
| Google (Gemini) | Which Gemini model and quota do the event credits cover? Does reading documents in our Prove step count as the live core path? | Gemini side prize, and the Prove step's speed | Nodir | Unknown; plan on Flash-Lite and Pro. Gemini reads PDFs and writes the reasoning, which counts as the live path. |
| ClickHouse | What do the judges look for in "best build"? Is a cloud trial fine? | Decides ClickHouse or DuckDB | Bhuvi | Not asked. The repo has load_clickhouse.py, so decide with Bhuvi whether to enter; DuckDB works as fallback. |
| Vonage | Which API counts for the 2FA challenge, and do codes reach German phone numbers on trial credits? | The signing step must work live on stage | Karthi | Not needed: Vonage 2FA is cut. |
| Aikido | What do we submit (scan report before and after)? Does a private repo work? | €1,000 cash prize | Karthi | Not needed: Aikido is cut; Cortea doesn't judge security. |
| Tavily | What are the requirement and the prize? The event page lists neither. | Only matters if the ledger lists real goods | Bhuvi | Not needed: Tavily is cut; the ledger lists no market-priced goods we check. |

## Cortea track pitch and live demo (2:40)

For the Cortea judges, open with the scoreboard and spend the time on what their scoring measures: where each unit and each token went, and why we accuse so rarely. Run the demo on the Final case; the practice cases in [brackets] are the backup. The length is assumed; ask Cortea how long the track demo is.

### 0:00 Scoreboard (20 s)

_Screen: Overview, run totals._

"Final case: [A] accusations from [U] metered units and [T] model tokens, about $[x]. Plain screening of the same red flags would have cost [B] units. Practice: [x] of 6 found, [w] wrong. Every unit and every token is in our run log, and we'll show you where they went."

### 0:20 Free first (25 s)

"Everything free comes first. SQL rules screen all [1M] entries: zero units, zero tokens. The records zip clears look-alikes for free: declared interests, delegations, approval limits. [C] people were cleared before we bought a single document."

### 0:45 Ask for less (35 s)

_Screen: Case, evidence trail._

"A red flag names whoever typed the ledger line. The culprit hides in the paperwork: who ordered, who signed for the goods, who brought the supplier in. So a lead's first unit buys the entry whose paperwork names them; an invoice brings its purchase order, goods receipt and supplier history. We stop the moment a case is proven or cleared: [units per accusation] units per accusation on the Final."

### 1:20 Read cheap (25 s)

_Screen: What runs where._

"On practice, 16 units bought 142 documents, and 137 of them were HTML or CSV. Code reads those for zero tokens. Gemini Flash-Lite reads PDFs and images. Gemini Pro sees only a short evidence packet and drafts the reasoning. Reading the final ledger itself with a model would cost about 60 million tokens."

### 1:45 The bar (35 s)

_Screen: Case, then Sign-off._

"On practice we accused a finance manager on broken controls: self-approved wires to payees on no supplier list. Wrong. So we raised the bar: no accusation without a document that ties the person to the money. [This manager signed for goods that stores never logged. Strong case, but nothing links him to the supplier's owner, so PaperTrail blocks the accusation and plans one more document.]"

"When every check is green, the auditor signs: one click, every document attached, every step logged."

### 2:20 Close (20 s)

"Your brief says suspicion isn't proof. Our wrong accusation showed us what ignoring that costs. PaperTrail won't accuse until the paper trail reaches the money, at [units per accusation] units and [tokens per case] tokens per case."

## Short versions

Two sentences (jury intro, submission text): "PaperTrail finds who is stealing in a company's books and proves it with as few documents and AI tokens as possible. It won't accuse anyone until a document ties the person to the money, and a human auditor signs every accusation."

One line: "No booking without a document, and with PaperTrail, no accusation without one that reaches the money."

Hallway, to sponsors and other teams: "We built an AI auditor that's proud of who it didn't accuse."

To the Cortea team: "Free records first, units only for documents that settle a case, tokens only where the text isn't structured."

## Q&A prep

Answer in two sentences, then stop. The person who knows the topic best takes the question.

| Likely question | Short answer | Who answers |
| --- | --- | --- |
| Every team flags round amounts. What's new? | Screening is table stakes and costs us nothing. Our edge is following the flag past the clerk to the person who benefits, and buying only the entry whose paperwork names them. | Utkarsh |
| Why was your first accusation wrong? | We accused on broken controls: self-approved wires to payees on no supplier list. Broken controls aren't theft, so now we need a document that ties the person to the money. | Nodir |
| How do you avoid accusing an innocent person? | Free records clear look-alikes first, and nothing reaches the auditor without a document that ties the person to the money. Anything less goes to Needs Review, and a human signs every accusation. | Nodir |
| Why not accuse the person on the ledger line? | Keying invoices is the clerk's job. Who ordered, received and onboarded is in the paperwork, so that's where we spend units. | Utkarsh |
| What if Gemini misreads a scan? | Most documents never reach a model: 137 of 142 were HTML or CSV, read by code. For PDFs, every field must match the ledger and the other documents, or the case goes to Needs Review. | Utkarsh |
| How did you validate it? | On the practice case, where every accusation is marked right or wrong at once: [x] of 6 found, [w] wrong. The first wrong one is why the evidence bar exists. | Bhuvi |
| Why so few document requests? | Each request costs the auditor and the client time, and it counts on your leaderboard. Fewer requests also means less personal data touched. | Karthi |
| Which models, and why? | Code where the data is structured, Gemini Flash-Lite for PDFs and images, Gemini Pro only for conflicts and the reasoning text, from a short packet. [tokens per case] tokens per case on the Final. | Nodir |
| Why not give the whole ledger to a model? | The final ledger alone is about 60 million tokens. SQL screens it for free in [x] seconds, and a model only ever sees small evidence packets, never the ledger. | Bhuvi |
| Isn't this profiling employees? | We follow the logic of § 26 BDSG: a documented red flag first, then only the documents needed for that person. The decision stays human (Art. 22 GDPR), and every step is logged. | Nodir |
| What about the EU AI Act? | AI that monitors workers is high-risk, with obligations from 2 December 2027. Human oversight and logging are already built in. | Nodir |
| Isn't software accusing people risky? | That's why PaperTrail never accuses on its own. In Germany, asserting a damaging fact you can't prove can be a criminal offence (§ 186 StGB). | Nodir |
| Who pays for this? | Audit firms first: the revised ISA 240 raises fraud duties for 2027 financial statements. Then internal audit and compliance teams, who face fines for weak supervision (§ 130 OWiG). | Nodir |
| What did you build this weekend? | [Everything shown, built since Saturday. Say exactly what existed before, if anything.] | Karthi |

## With and without PaperTrail: how we test it

We test PaperTrail against plain screening on the practice case: same ledger, same SQL rules, same evening. Only PaperTrail's run buys documents; the plain-screening arm is computed from the same rule hits, so the comparison costs no extra units. Practice answers are the only ground truth, so on the Final we show units and tokens side by side and quote accuracy from practice.

| Arm | What it does | Units | Tokens | Who it accuses, and accuracy | Where the numbers come from |
| --- | --- | --- | --- | --- | --- |
| Without: plain screening | Same SQL rules; buys every flagged entry's documents; a model reads them all; accuses the person on the ledger line | One per flagged entry: [B] (provisional: 795) | [TB] (provisional: about 1.3 million as text, about 13.7 million as delivered) | The 12 people who keyed flagged entries. The two of them the team has accused came back wrong | Computed from rule_hits.parquet and the Wave 1 document sample |
| Without: a model reads the ledger | Sends the whole ledger to a model and asks who did it | 0 | About 6 million on practice, 60 million on the Final | Not run | Computed from file size (estimate from the brief) |
| With: PaperTrail, rules only | Ranks by person, clears look-alikes for free, buys 1–3 entries per lead, checks the evidence bar in code; the auditor confirms | Measured | 0 | Measured on practice | Run log: units from each response's `metered` field; practice accuse answers |
| With: PaperTrail, routed models | Replays the same leads from the cache; Gemini Flash-Lite reads PDFs, Gemini Pro judges conflicts and drafts the reasoning | 0 extra | Measured | Measured, where it proposes different accusations | Run log: Gemini usage metadata × list price |

Provisional figures come from today's 10 exploratory rules and the 151 documents bought so far: 795 flagged entries, 8.9 documents per entry, about 145 tokens per HTML or CSV document as text (about 1,950 as delivered), PDFs at an estimated 1.5k each. Replace them with screen.py's count once the rules are final. Units are exact; the document count is an upper bound, because supplier records and registry extracts repeat across entries.

Why plain screening accuses the wrong people: 90% of the 795 flagged entries were keyed by five finance staff whose job is entering them (two AP specialists 47%, the finance manager 20%, two GL accountants 23%).

### What we measure

- People found: correct practice accusations, out of 6.
- Wrong accusations: practice answers marked wrong.
- Units: the sum of `metered.transaction_units` over the arm's own document requests. Not `GET /usage`, which also counts the team's exploration (875 units by Sat 18:34).
- Units per correct accusation, and tokens and $ per correct accusation.
- Successful units: the share of bought entries whose documents were cited in a correct accusation or cleared someone (target ≥ 70%).
- Innocents cleared, and the units spent clearing them.

### Run order (Saturday night)

1. Freeze the rules, the evidence bar and the commit.
2. Run screen.py once; its flagged-entry count is [B].
3. Run PaperTrail rules-only on practice: it buys documents, fills the run log and proposes accusations; the auditor confirms the ones above the bar.
4. Replay the same leads from the cache with routed models: no new units; log tokens; send only accusations that differ from step 3.
5. Compute the plain-screening arm from step 2 and the document sample, and fill the table.
6. Optional, team decision: send plain screening's top 3 accusations (the person on the ledger line) to measure the clerk trap directly. 0 units, but up to 3 more wrong practice answers.

### Rules for a fair comparison

- Same data, rules and evening for every arm; practice answers are the only truth; nothing is tuned on the Final.
- Count only the measured run's units, never the exploration already spent.
- Estimates stay labelled as estimates in the pitch.
- On the Final, run only PaperTrail with routed models; compute plain screening from the Final's screen.py count and show both side by side.

## Numbers to fill

Every bracket in the scripts maps to one row here. Fill them by 11:00 on 2026-11-29, when features freeze.

| Placeholder | Used in | Get it from | Owner | Status |
| --- | --- | --- | --- | --- |
| [A] accusations sent on the Final | Final result, track scoreboard | GET /api/final/accuse | Bhuvi | Open |
| [U] metered units on the Final | Final result, track scoreboard | GET /api/final/usage; must match the run log | Karthi | Open |
| [T] tokens and $[x] on the Final | Final result, track scoreboard | Run log | Nodir | Open |
| [B] units plain screening would spend | Final result, track scoreboard, test section | screen.py's flagged-entry count (practice, provisional: 795) | Bhuvi | Open |
| [TB] tokens plain screening would send to a model | Final result, test section | [B] × documents per entry × tokens per document (practice, provisional: about 1.3 million as text) | Nodir | Open |
| [units per accusation] and [tokens per case] | Track "Ask for less" and close, Q&A | Run log | Karthi | Open |
| [x] of 6 found, [w] wrong on practice | Track scoreboard, Q&A | Practice accuse answers (Sat 18:34: 0 of 6 found, 2 wrong) | Bhuvi | Open |
| [N] people ranked, [C] cleared for free | Final demo step 1, track "Free first" | Leads table after the free checks | Utkarsh | Open |
| [1M] entries and [x] seconds to screen them | Final demo step 1, Q&A | Our Final run | Bhuvi | Open |
| The look-alike in demo step 2 | Final demo step 2 | A Final-case lead cleared by a free check. Backup: the practice GL accountant's €85,435 wire, explained by the delegations register. Run the free check before any unit is spent | Utkarsh | Open |
| The case "behind the clerk" | Final demo steps 3–4, track "The bar" | A Final-case lead. Backup: the practice Pellwell case (a department manager signed for goods stores never logged; held for a missing ownership link) | Utkarsh | Open |
| Hours one document-request round costs in a real audit | Answer to "Who pays?" | Ask a Cortea engineer | Nodir | Open |
| Time limits for the Final pitch and the Cortea demo | Both scripts | Organisers and Cortea | Nodir | Open |

## Stage roles and demo checklist

One voice, one driver (suggested): Nodir speaks, Karthi drives the demo, and Utkarsh and Bhuvi take model and data questions.

- Demo runs from a pre-loaded state; every live API call has a cached fallback.
- Backup video of the full demo recorded by Sunday 11:00.
- Sign-off rehearsed: one case blocked by the evidence bar, one green case, the confirm click.
- Run-log totals match GET /usage for the Final before going on stage.
- Demo text readable from the back row: large font, high contrast, checked on the projector.
- Five timed rehearsals; if over 3:00, cut where the script says.
- Everyone knows their rows in the Q&A table.
- Submitted by 13:30 (deadline 14:00).

## Sources

The facts in the scripts come from these pages, checked on 28 Nov 2026. The legal lines are pitch backing, not legal advice.

- [Big Berlin Hack: tracks and challenges](https://hackathons.techeurope.io/events/big-berlin-hack-350-builders-from-all-over-europe): Cortea brief, scoring hints, side challenges
- [Audit Clue (Cortea): brief, docs and API](https://audit-clue.exe.xyz): the accusation rule, unit metering, document formats and API limits
- [Deloitte: The cost of fraud](https://www.deloitte.com/mt/en/services/consulting/perspectives/the-cost-of-fraud.html): ACFE 2026 figures, about 5% of revenue lost, fraud undetected for about 12 months
- [IAASB: ISA 240 (Revised)](https://www.iaasb.org/news-events/2025-07/iaasb-revises-fraud-standard-enhance-public-trust): effective for periods beginning on or after 15 Dec 2026
- [Lexware: GoBD](https://www.lexware.de/wissen/buchhaltung-finanzen/gobd): "Keine Buchung ohne Beleg"
- [§ 26 BDSG](https://www.gesetze-im-internet.de/bdsg_2018/__26.html): employee data for uncovering crimes only on documented suspicion
- [Art. 22 DSGVO (eRecht24)](https://www.e-recht24.de/dsgvo/12879-dsgvo-art22.html): no decisions based solely on automated processing
- [§ 186 StGB](https://www.gesetze-im-internet.de/stgb/__186.html): asserting a damaging fact that is not provably true
- [§ 130 OWiG](https://www.gesetze-im-internet.de/owig_1968/__130.html): fines for failing to supervise
- [National Law Review: AI Omnibus in force](https://natlawreview.com/article/eu-digital-omnibus-ai-enters-force): high-risk rules for employment AI from 2 Dec 2027

## Pitch deck (9 slides)

Deck: https://claude.ai/artifact/53rConv8uiFuExEJq6pd1b

1. Cover: "No accusation without a document that ties the person to the money."
2. Hook: the wrong accusation (€485,000 in self-approved wires, nine documents, wrong).
3. Problem: ~5% of revenue lost to fraud; ~12 months to detect; 90% of practice red flags sit on 5 finance staff.
4. The rule: the evidence bar.
5. How it works: "Read the free records first. Request only the documents that settle a case." Screen → Rank → Prove → Sign.
6. Results: 5 accusations, 5 correct, 5 of 6 culprits found.
7. With and without PaperTrail, including estimated cost:

| | Requested entries | Time | Cost |
| --- | --- | --- | --- |
| Normal auditor | 795 | ≈ 200 hours | ≈ €30,000 |
| PaperTrail | ~12 | ≈ 3 hours | ≈ €450 |
| PaperTrail, also clearing look-alikes | ~70 | ≈ 17 hours | ≈ €2,600 |

Cost assumes 15 minutes of client and auditor time per requested entry at €150 an hour (our assumption, not a sourced figure). The ratio (~65× fewer entries) holds at any rate.

8. Why it matters for Cortea: fewer requests, no unsupported accusations, auditor decides, cheap at scale.
9. Close: "Suspicion isn't proof." Final numbers [A], [U], [T] to fill on Sunday.

---

Saved from the live doc https://claude.ai/artifact/Rc29jdq8vyTx4EwDXVtwRw (rev 43, Sat 28 Nov 2026). The doc is the working copy; edit there.
