# Costs and measurements

Generated from `runs.jsonl` with `python -m pipeline.costs_report` (82 lines, 26 Nov 2026).

| stage | model | calls | errors | total latency s | mean s | GPU min |
|---|---|---|---|---|---|---|
| assemble | ffmpeg | 9 | 0 | 181.7 | 20.2 | 0.0 |
| keyframes | @cf/black-forest-labs/flux-1-schnell | 36 | 27 | 30.3 | 0.8 | 0.0 |
| music | ffmpeg | 1 | 0 | 0.7 | 0.7 | 0.0 |
| narration | gemini-3.8-flash-tts | 8 | 0 | 57.7 | 7.2 | 0.0 |
| shots | ffmpeg | 16 | 0 | 80.1 | 5.0 | 0.0 |
| smoke | @cf/black-forest-labs/flux-1-schnell | 4 | 3 | 2.7 | 0.7 | 0.0 |
| smoke | gemini-3.8-flash-tts | 4 | 0 | 11.3 | 2.8 | 0.0 |
| smoke | gemini-list-models | 4 | 0 | 98.2 | 24.6 | 0.0 |

Successful FLUX images: 1 smoke + 9 keyframes. Successful TTS: 4 smokes + 8 shots. GPU minutes: 0 (no Kaggle/Colab jobs logged).

## Free-tier limits I actually observed (26 Nov 2026)
- Gemini TTS: model id `gemini-3.8-flash-tts`. 12 successful audio calls, 0 HTTP 429s. List-models first call 36 s (cold).
- Cloudflare Workers AI: 3× HTTP 401 (bad token), 27× HTTP 400 (`seed` rejected), then 10 successful images. No 429 / neuron-limit message. Mean success latency ~2.8 s at 4 steps.
- Kaggle: not used. GPU hours shown in the UI: not recorded.
- Colab backup: no.

## List-price equivalent
Cash spent: **$0** (free tiers).

FLUX.1 schnell on Workers AI, [Cloudflare pricing](https://developers.cloudflare.com/workers-ai/platform/pricing/) checked 30 Nov 2026: $0.0000528 per 512×512 tile and $0.0001056 per step. A 1024×1024 image is 4 tiles; at 4 steps that is `4 * 0.0000528 + 4 * 4 * 0.0001056 = $0.00190` per image. 10 successful images ≈ **$0.019**. Failed 400/401 calls are treated as $0 (they returned an error body, not an image). Workers AI also lists 10,000 Neurons/day free; 10 images at ~173 neurons each (4×4.8 + 16×9.6) ≈ 1,730 neurons, inside the daily grant.

Gemini 3.8 Flash TTS: used only on the AI Studio free tier. No public per-character list price for this exact model id was cited in the run log; cash spent $0. Local FFmpeg: $0.

ACE-Step 1.5 / Wan 2.2: 0 GPU minutes, so 0 list-price GPU cost. A T4-hour on paid clouds is typically a few dollars; unused here.

## Frontier comparison
No frontier access (Omni Flash, Nano Banana, Lyria 3.5) during this run.
