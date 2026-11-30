# Architecture

## Contract
`storyboard.json` is the only input shared between stages. It is validated against `schema/storyboard.schema.json` (JSON Schema 2020-12) by `common.load_storyboard()`, which every stage calls first, so a bad storyboard fails before any model call. Shot ids (`shot_NN`) are the keys for every output file.

## Stages
`validate -> narration -> keyframes -> music -> shots -> assemble`, orchestrated by `pipeline/run.py`. Each stage is also runnable alone (`python -m pipeline.<stage>`) and reads only the storyboard plus files in `outputs/`.

## Caching
Each generated file `X` has a sidecar `X.key` holding a hash of exactly the inputs that affect it:
- narration: model, voice, language, narration text
- keyframes: model, full prompt (style + character sheet + shot prompt), seed, steps
- shots: hash of the source image (or Wan clip), motion, duration, frame size
A stage skips a file when it exists and its key matches. Editing one shot's prompt therefore regenerates that keyframe, and the shots stage then sees a new image hash and re-renders only that shot's two clips. Shot duration depends on narration length, so changing a narration line can also re-render that shot's clips. Assembly (mix, subtitles, end card, concat) is local and takes seconds, so it always re-runs and is not cached.

## Failure handling
- `common.post_json` retries 429 and 5xx responses and network errors with exponential backoff (5 s, 10 s, 20 s), and fails immediately on other 4xx (retrying a bad key or bad request wastes quota).
- Narration and keyframes catch errors per shot, log them with `status: error` in `runs.jsonl`, continue with the remaining shots, and exit non-zero at the end. Because of caching, re-running resumes where it stopped.
- If no keyframe exists for a shot, the shots stage stops and names the missing shots.
- If no `score.wav` exists, music falls back to a synthetic pad so a rough cut can still be assembled. The log marks it `placeholder_music`.
- GPU stages (ACE-Step, Wan 2.2) run in notebooks outside the repo. Their outputs are dropped into `outputs/music/score.wav` and `outputs/wan/<shot>.mp4`, and `pipeline.log_external` records the run and GPU minutes in `runs.jsonl`. If Wan quota runs out, those shots stay as Ken Burns clips.

## Consistency
FLUX schnell on Workers AI takes text only and rejects a `seed` parameter (HTTP 400, code 5006). The keyframes stage omits `seed` unless `KEYFRAME_SEND_SEED=1`. Character consistency comes only from repeating the character sheet and style prompt in every keyframe prompt (see FAILURES.md F2). `outputs/keyframes/reference.png` is generated first for a human check before the rest of the quota is spent.

## Secrets
Keys are read from environment variables or an untracked `.env` (see `.gitignore`).
