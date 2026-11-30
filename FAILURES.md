# Failures

Format: what broke → what I tried → what fixed it or the workaround.

### F1: Ken Burns stage crashed with "Invalid too big or non positive size ... height '0'" (found by offline test, 26 Nov)
- Cause: the crop expression used `iw/1080/1920` instead of `iw/(1080/1920)`, so the height evaluated to 0.
- Fix: wrapped the aspect ratio in parentheses in `pipeline/shots.py`. `make test` now covers both aspect ratios so this cannot regress silently.

### F2: Cloudflare FLUX returned HTTP 400 for `/seed` on all 9 images, three times (26 Nov, 14:23, 14:26, 14:37)
- Cause: I sent a `seed` field assuming flux-1-schnell on Workers AI accepts one. It does not (`code 5006`).
- What I tried: re-running the same body twice more (27 error rows in `runs.jsonl`) before changing the request.
- Fix: `pipeline/keyframes.py` omits `seed` unless `KEYFRAME_SEND_SEED=1`. The first copy of this fix lived in a stray root `keyframes.py` that the pipeline never imported; the running module still sent `seed` until that was copied in.
- Consequence: no fixed seed, so consistency depends only on the repeated character sheet.

### F3: Cloudflare smoke returned HTTP 401 three times (26 Nov, 14:13–14:15)
- Cause: account id / API token mismatch (`code 10000 Authentication error`).
- What I tried: three smokes in two minutes; Gemini TTS kept working, so the failure was isolated to Workers AI.
- Fix: replaced the token. Next smoke at 14:18:27 succeeded in 2.47 s. `post_json` does not retry non-429 4xx, which was the right call (retrying a bad key wastes nothing useful but also does not magically fix auth).

### F4: `outputs` was committed as a one-byte file, not a directory
- Cause: GitHub "Add files via upload" created a file named `outputs` (`0x0a`), so `mkdir` of `outputs/keyframes` would fail on a clean clone.
- Fix: remove the file, add `outputs/.gitkeep`, gitignore generated media. Stages create subdirectories themselves.

### F5: No `.gitignore` or `.env.example` in the public repo
- Cause: secrets were loaded from `.env` in code, but a stranger cloning the repo had no template and nothing stopping `.env` from being committed.
- Fix: add both files. Keys stay out of git.

### F6: ACE-Step and Wan 2.2 never ran
- Cause: GPU notebooks were not executed; music therefore stayed on the synthetic pad, shots on Ken Burns.
- Workaround: this is the floor the brief allows ("a narrated, scored, subtitled sequence of stills is still a film"). The intended ceiling (three ACE-Step candidates, optional Wan hero shots) is still open. `pipeline.log_external` is the hook for those runs.

### F7: Subtitle font may be missing on macOS
- Cause: assemble burned in `FontName=DejaVu Sans`. Linux packages that font; macOS often does not.
- Workaround: Pillow end-card renderer now also looks in `/System/Library/Fonts/Supplemental/`. If subtitles render in a fallback font, install a DejaVu package or change the force_style. Not observed as a hard fail on 26 Nov (assemble returned `ok`).
