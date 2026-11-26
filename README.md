# The Lion and the Mouse: an AI-made Heritage Short

A 60-90 s illustrated short film (9:16 and 16:9), narrated in Amharic with English subtitles, an original score ducked under the voice, and an "AI-made" end card. Everything is regenerated from one file, `storyboard.json`.

## Run it

```bash
git clone <this repo> && cd heritage-short
cp .env.example .env        # add GEMINI_API_KEY, CLOUDFLARE_ACCOUNT_ID, CLOUDFLARE_API_TOKEN
make setup                  # pip install -r requirements.txt  (needs ffmpeg with libass on PATH)
make smoke                  # calls each provider once, logs latency, lists TTS models, speaks one Amharic word
make film                   # validate -> narration -> keyframes -> music -> shots -> assemble
```

Outputs land in `outputs/final/film_9x16.mp4` and `film_16x9.mp4`. `make radio` builds the narration-only cut used for user test 1. `make test` runs an offline test (no API keys) that checks both aspect ratios, caching, and that one changed keyframe regenerates only its own shot.

## Stages

| stage | script | input | output | where it runs |
|---|---|---|---|---|
| validate | `pipeline/validate.py` | storyboard.json + schema | pass/fail | local |
| narration | `pipeline/narration.py` | shot.narration, voice | `outputs/narration/<shot>.wav` | Gemini TTS (free tier) |
| keyframes | `pipeline/keyframes.py` | style + character sheet + shot.image_prompt | `outputs/keyframes/*.png` | Cloudflare Workers AI, FLUX |
| music | `pipeline/music.py` | `outputs/music/score.wav` | score (placeholder pad if absent) | ACE-Step 1.5 on Kaggle/Colab, see `notebooks/README.md` |
| shots | `pipeline/shots.py` | keyframe (or `outputs/wan/<shot>.mp4`) | `outputs/shots/<shot>_{v,h}.mp4` | FFmpeg Ken Burns; Wan 2.2 optional |
| assemble | `pipeline/assemble.py` | all of the above | `outputs/final/*.mp4` | FFmpeg |

Every model call appends a line to `runs.jsonl` (model, params, seed, latency, cost, status). `python -m pipeline.costs_report` summarises it. See ARCHITECTURE.md, DESIGN.md, EXPERIMENTS.md, FAILURES.md, COSTS.md, ETHICS.md.

## Change one shot

Edit a `narration` or `image_prompt` in `storyboard.json`, run `make film`, and watch the log: only that shot prints `REGENERATE`, everything else prints `CACHE HIT`.

## Cost

All providers are used on free tiers: see COSTS.md for measured numbers and list-price equivalents.
