# Experiments

Format: hypothesis → change → result (from `runs.jsonl` or the offline test) → decision. Only observed results.

### E1: Amharic Gemini TTS is usable for a first radio cut
- Date/time: 2026-11-26 14:13 EAT
- Hypothesis: Gemini 3.8 Flash TTS on the free tier can speak one Amharic sentence without an extra language-code field.
- Change: `make smoke` with text `ሰላም፣ እንዴት ነህ?` and voice Kore.
- Result: four successful TTS smokes, latency 2.50–3.35 s. List-models was 36 s on the first call, then 0.6–0.8 s.
- Decision: keep `gemini-3.8-flash-tts` and Kore for the film. Do not add a language-code field unless a later line is unintelligible.

### E2: Cloudflare auth fails closed
- Date/time: 2026-11-26 14:13–14:15 EAT
- Hypothesis: the first Cloudflare token in `.env` is valid.
- Change: smoke against `@cf/black-forest-labs/flux-1-schnell`.
- Result: three HTTP 401s (`code 10000 Authentication error`), ~0.09 s each. At 14:18:27 the same model returned OK in 2.47 s after the token was replaced.
- Decision: fail smoke before spending narration quota on a full keyframe run. Log 401 as fatal (already: non-429 4xx is not retried).

### E3: Workers AI FLUX.1 schnell rejects `seed`
- Date/time: 2026-11-26 14:23, 14:26, 14:37 EAT
- Hypothesis: sending `seed` (storyboard value 42) will make the lion consistent across shots.
- Change: POST `{prompt, steps, seed}` three times for 9 images each.
- Result: 27 HTTP 400s, code 5006, `Additional or unevaluated properties '/seed' not allowed`. Latency ~0.2 s, so quota was probably not billed, but the run still failed closed.
- Decision: do not send `seed` for this model (`KEYFRAME_SEND_SEED=0`). Consistency has to come from the repeated character sheet (see E5).

### E4: After dropping `seed`, nine keyframes complete
- Date/time: 2026-11-26 14:38:40–14:39:02 EAT
- Hypothesis: the same prompts without `seed` will succeed at 4 steps.
- Change: omit `seed`; keep `steps=4`.
- Result: reference + 8 shots all `ok`. Latency 2.13–3.46 s (mean 2.84 s). Prompt lengths 333–379 characters.
- Decision: default `KEYFRAME_STEPS=4`. 8-step comparison was not run (quota).

### E5: Character sheet in every prompt, no seed
- Date/time: 2026-11-26 14:38 EAT
- Hypothesis: repeating `style_prompt` + `character_sheet` in every keyframe is enough for a recognisable lion and mouse.
- Change: every prompt is `{style}. {char}. {shot.image_prompt}`; reference sheet generated first.
- Result: all nine images returned. Visual consistency was not scored with a panel (outputs are local and not in git). This experiment is incomplete on the "recognisable" claim.
- Decision: keep the repeated sheet. A LoRA or image-conditioned model is the next test if the lion drifts.

### E6: Narration latency is usually ~4 s, with one long tail
- Date/time: 2026-11-26 14:19:25–14:20:19 EAT
- Hypothesis: eight Amharic lines of ~46–61 characters cost about the same.
- Change: full narration stage, voice Kore, `lang=am`.
- Result: shots 01–06: 3.81–4.47 s. shot_07: 23.10 s. shot_08: 9.68 s. All `ok`. Radio mix total 64.66 s.
- Decision: cache by (model, voice, language, text) so a re-run does not pay the long tail again. Do not treat 23 s as a failure.

### E7: Placeholder pad unblocks the radio cut
- Date/time: 2026-11-26 14:20:19–14:20:51 EAT
- Hypothesis: assembly can finish without ACE-Step.
- Change: no `outputs/music/score.wav`; music stage writes a 30 s sine pad.
- Result: placeholder logged, mix 2.37 s, radio_cut 27.81 s, `total_s=64.66`.
- Decision: keep the fallback. ACE-Step candidates (three seeds) are still required for the intended score; they were not generated.

### E8: Ken Burns, both aspect ratios, from stills
- Date/time: 2026-11-26 14:39:06–14:42:56 EAT
- Hypothesis: FFmpeg zoom/pan on FLUX stills is enough for a 60–90 s film if Wan is unavailable.
- Change: shots stage on 8 keyframes, then assemble with subtitles and end card.
- Result: 16 shot encodes (v+h), then `film_9x16` and `film_16x9`. Shot durations mostly 8.00 s; shot_07 stretched to 8.66 s to cover narration. Final assemble latencies: main_v 37.9 s, final_v 39.2 s, main_h 38.3 s, final_h 31.6 s.
- Decision: Ken Burns is the default; Wan 2.2 remains optional via `outputs/wan/<shot>.mp4`.

### E9: Cache keys isolate a single changed keyframe
- Date/time: offline test (`make test`)
- Hypothesis: hashing the source image means editing one PNG re-renders only that shot's two clips.
- Change: fabricate 8 images, run shots twice (expect 0 new ffmpeg logs), mutate `shot_03.png`, run again.
- Result: second run is all cache hits. Third run logs exactly two new `shots` rows, both `shot_03` (v and h).
- Decision: keep sidecar `.key` files. This is the walkthrough evidence path (no Wan required).

### E10: Shot duration follows narration length
- Date/time: 2026-11-26 14:40 EAT
- Hypothesis: `shot_duration()` will stretch a shot when the wav is longer than the planned 8 s.
- Change: planned duration 8 s for every shot; actual wavs from Gemini.
- Result: shot_07 clips logged `dur: 8.66`; others `dur: 8`. Radio mix `total_s: 64.66` (not 64.00).
- Decision: keep stretch-to-fit. Changing a narration line can therefore regenerate that shot's clips even if the image is unchanged.

### E11: Ducking + loudnorm on the mix
- Date/time: 2026-11-26 14:40:26 EAT
- Hypothesis: sidechain compress of the pad under narration plus `loudnorm=I=-16` produces a mix that assembles.
- Change: default threshold 0.02, ratio 10, attack 15, release 500.
- Result: mix `ok` in 2.25 s. No A/B of threshold/ratio was run; no audience score of "is the voice clear?"
- Decision: keep defaults until user test 2. An A/B of ducking is still open.
