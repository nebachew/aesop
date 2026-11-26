# Failures

Format: what broke -> what I tried -> what fixed it or the workaround. Add an entry the moment something breaks (quota, memory, consistency, language, signup, model id).

### F1: Ken Burns stage crashed with "Invalid too big or non positive size ... height '0'" (found by offline test, 26 Nov)
- Cause: the crop expression used `iw/1080/1920` instead of `iw/(1080/1920)`, so the height evaluated to 0.
- Fix: wrapped the aspect ratio in parentheses in `pipeline/shots.py`. `make test` now covers both aspect ratios so this cannot regress silently.

### F2: Cloudflare FLUX returned HTTP 400 "Additional or unevaluated properties '/seed' not allowed" for all 9 images (26 Nov, ~14:20)
- Cause: I sent a `seed` field assuming flux-1-schnell on Workers AI accepts one. It does not.
- Fix: the keyframes stage no longer sends a seed (opt-in with `KEYFRAME_SEND_SEED=1` for other models). Consequence: no fixed seed, so consistency depends only on the repeated character sheet, which is worth testing as an experiment.

### F3: TODO
