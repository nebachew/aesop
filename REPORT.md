# Report: The Lion and the Mouse (Heritage Short)

This is the written report for assignment 1. Evidence lives in `runs.jsonl`, DESIGN.md, EXPERIMENTS.md, FAILURES.md, and COSTS.md. I did not invent audience quotes.

## What I set out to make, and for whom
A 60–90 second illustrated retelling of Aesop's *Lion and the Mouse*, narrated in Amharic with English subtitles, for Ethiopian parents and children watching on a phone. They should leave with the proverb: a small kindness is never wasted. The film is the object their family sees. The pipeline is the object a stranger can clone: `storyboard.json` in, `make film` out.

## What I learned from the audience
Not enough. On 26 November the radio cut and both aspect-ratio exports were built (`runs.jsonl`: radio_cut 64.66 s; later `final_v` / `final_h`). I did not sit with three people from that audience and write down their words, so DESIGN.md's test tables are empty on purpose. The honest finding is that a playable cut is not the same as a tested cut. The next work is those two tests, then a storyboard diff driven by what they said.

## The hardest problem, and how I solved it
Cloudflare FLUX.1 schnell on Workers AI does not accept `seed`. I assumed it would, because every other image API I have used does, and I burned 27 HTTP 400s across three runs before changing the request body (FAILURES.md F2, EXPERIMENTS.md E3–E4). The fix is to omit `seed` unless `KEYFRAME_SEND_SEED=1`, and to treat character consistency as a prompt problem (repeated style + character sheet, reference image first). A second, quieter bug: the Ken Burns crop used `iw/1080/1920` so height became 0; the offline test caught it (F1). A third: the seed fix was written in a root `keyframes.py` that `python -m pipeline.keyframes` never imported. The running module still sent `seed` until those files were unified.

## Suggested practice that beat my instinct
**Log every call in `runs.jsonl` and fail 4xx immediately.** Instinct was to retry the keyframe job "until it works." The log shows that would have been 27 more identical 400s. `post_json` already refuses to retry non-429 4xx; the journal made the wasted runs visible. Caching (E9) also beat the instinct to regenerate the whole film after one prompt edit.

## Suggested practice that did not (yet) beat my instinct
**A radio-cut user test before pictures.** The brief says to play narration on black to three people before spending image quota. Instinct, with a deadline the same day, was to keep generating once TTS worked. I did generate the radio cut (14:20) and then spent FLUX quota at 14:38 without a written audience round in between. The practice is right; I did not follow it, and DESIGN.md shows the hole.

## Ceiling work
Not done. No second language, no ACE-Step lyric video, no Wan vs Ken Burns blind test, no LoRA, no family web app. The pipeline is packaged as `make film` / `python -m pipeline.run`, which is the floor "tool for others," not a new MCP server. The useful ceiling still available is: (1) three ACE-Step candidates with a written pick, (2) a five-person blind still-vs-Wan clip if GPU appears, (3) actually running the two audience tests.

## What I would build next
1. Three audience listens of the existing radio cut, then change the storyboard from their words.
2. ACE-Step on Kaggle; replace the sine pad; log GPU minutes with `pipeline.log_external`.
3. A native-speaker pass on the Amharic lines.
4. Optional: one Wan 2.2 hero shot (shot_07, the gnawing of the rope) to test whether motion earns the climax better than a zoom-in still.

## Reproducibility snapshot
- Public repo: https://github.com/nebachew/aesop
- One command: `make film` (after `cp .env.example .env` and `make setup`)
- Secrets: environment only
- 26 Nov measured cash cost: $0; FLUX list-price equivalent ≈ $0.019 for 10 images (COSTS.md)
