# PaperTrail demo video: concept

## Context
The checklist asks for a backup video of the full demo by Sun 11:00. Judges (Cortea) score units, accuracy, tokens and "can an auditor follow it from conclusion back to source". The video must work as the live-demo fallback and as a standalone submission asset.

## Format
- 2:30 max, 1920×1080, screen recording with voice-over (Nodir), captions burned in.
- Recorded from a pre-loaded state (cached PBC responses), so no live API wait. Show the real unit counter, not a mock.
- One story, one case end to end, then the scoreboard. No feature tour.

## Storyboard
| Time | Screen | Voice-over (short) | Proves |
| --- | --- | --- | --- |
| 0:00–0:12 | Black → "Accused · wrong" card (Mercombe) | "We accused a finance manager. Nine documents. Wrong." | The stakes |
| 0:12–0:25 | Rule slide | "Now: no accusation without a document that ties the person to the money." | The principle |
| 0:25–0:45 | Overview: ledger screened, unit counter 0, suspects ranked, Cleared list | "45,165 entries screened. Zero units, zero tokens. Look-alikes cleared for free." | Free first |
| 0:45–1:25 | Case: Callum E. Northwood (21/21 entries). Ledger line → request 1–2 entries (counter ticks +2) → reissued invoice → bank account held by his partner → RED rule fires | "A clerk keyed it. The paperwork shows whose account got paid." | Ask for less + trail to source |
| 1:25–1:40 | Click a cited document: open the real file | "Every claim opens its source." | Auditor can follow it |
| 1:40–1:55 | Held case (AMBER): strong suspicion, Sign blocked | "Suspicion isn't enough, so it waits." | Discipline |
| 1:55–2:10 | Sign-off: auditor clicks, API answers `correct: true` | "The auditor signs. Cortea confirms." | Human decides |
| 2:10–2:30 | Scoreboard: 5/5 correct, 0 wrong, ~12 units vs 795, ≈€450 vs ≈€30k | "Same red flags. 65× fewer requests." | Economics |

Why Northwood: largest clean case (21/21), partner's account is a clear personal link, needs ~2 units. Backup: Fairmore (payroll ghosts).

## Production steps
1. Script the voice-over to the table (~250 words), time it.
2. Pre-load practice state; run the Northwood flow twice to rehearse clicks.
3. Record screen (OBS or QuickTime, 60 fps), voice separately.
4. Edit: cut waits, add captions and 3 callouts (unit counter, source link, RED tag).
5. Swap in Final-case numbers on the scoreboard Sunday if ready; otherwise label "practice".

## Verification
- Watch at 1× with sound off: captions alone tell the story.
- Every number on screen matches `findings.md` / API (`GET /usage`, `GET /accuse`).
- Under 2:30; exported MP4 plays on the stage laptop.
