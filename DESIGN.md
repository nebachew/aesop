# Design

## Audience and intent (written before generating)

- Audience: Ethiopian parents and children watching together on a phone (Telegram, YouTube Shorts). Vertical first; sound is usually on.
- They should feel: a small kindness is never wasted, even when the strong laugh at the weak.
- Why this story: Aesop's *Lion and the Mouse* is a fable many Ethiopian families already tell. Retelling it in Amharic, with English subtitles, lets a child follow the pictures and a parent forward it without a language barrier.

`storyboard.json` carries the same audience and intent strings so the contract file matches this document.

## Why each shot exists

See the `reason` field on every shot in `storyboard.json`. Arc: calm (1) → accident (2) → danger (3) → promise (4) → mercy (5) → reversal (6) → payoff (7) → moral (8).

| shot | reason |
|---|---|
| shot_01 | Establish the forest and the sleeping lion, calm opening |
| shot_02 | The accident that starts the story, small scale vs large |
| shot_03 | Danger peaks: the power imbalance |
| shot_04 | The promise, the emotional hinge of the whole story |
| shot_05 | Mercy: the lion's choice makes the later payoff earned |
| shot_06 | Reversal: the strong becomes helpless |
| shot_07 | Payoff: the small one acts, the climax |
| shot_08 | Land the moral in a warm, quiet image |

## User test 1: radio cut (narration + placeholder music, black screen)

Evidence that the radio cut was built (not that it was tested with people): `runs.jsonl` on 26 Nov 2026 at 14:20:51, `assemble` / `radio_cut`, `total_s: 64.66`, after eight Gemini TTS shots and a synthetic pad.

| who (first name / relation) | date + time | what they said (their words) | what I changed |
|---|---|---|---|
| — | — | Not recorded. The radio cut exists in the log; three audience reactions were not written down. | — |

Storyboard diff caused by this test: none documented. Filling this table with invented quotes would fail the brief's rule: "Only record what people actually said."

## User test 2: near-final cut

A full assemble of both aspect ratios is in the log (26 Nov 14:41–14:43, `final_v` and `final_h`), still on placeholder music and Ken Burns.

| who | date + time | what they said | what I changed |
|---|---|---|---|
| — | — | Not recorded. | — |

Storyboard diff caused by this test: none documented.

This is the largest remaining design-thinking gap: the pipeline and a playable cut exist; the two tests with at least three people from the audience do not.
