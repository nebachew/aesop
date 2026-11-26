# Experiments

Format: hypothesis -> change -> result (numbers from `runs.jsonl` or what you saw) -> decision and reason. Write each entry right after you run it. About ten is the target. Do not write results you did not observe.

## Entry template
### E<N>: <short title>
- Date/time:
- Hypothesis:
- Change (what differed between A and B, same seed otherwise):
- Result (latency, quota used, what the output looked like, who judged):
- Decision and why:

## Cheap experiments you can run with this pipeline (candidates, not results)
1. Amharic TTS vs English TTS on the same shot: how intelligible, how fast? (`make smoke` plus one shot)
2. Two or three Gemini TTS voices on the same line.
3. FLUX schnell 4 steps vs 8 steps: quality vs latency.
4. FLUX.2 klein vs FLUX.1 schnell on the same prompt and seed.
5. Character sheet in every prompt vs only in some: does the lion stay recognisable?
6. Fixed seed vs per-shot seed for consistency.
7. Three ACE-Step candidates; pick one and say why.
8. Ducking threshold/ratio A vs B: is the voice clear?
9. Ken Burns motion types vs one Wan 2.2 hero shot: viewer preference, GPU minutes.
10. Draft 480p vs 720p Wan clip: time vs quality.
