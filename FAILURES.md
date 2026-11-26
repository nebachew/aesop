# Failures

Format: what broke -> what I tried -> what fixed it or the workaround. Add an entry the moment something breaks (quota, memory, consistency, language, signup, model id).

### F1: Ken Burns stage crashed with "Invalid too big or non positive size ... height '0'" (found by offline test, 26 Nov)
- Cause: the crop expression used `iw/1080/1920` instead of `iw/(1080/1920)`, so the height evaluated to 0.
- Fix: wrapped the aspect ratio in parentheses in `pipeline/shots.py`. `make test` now covers both aspect ratios so this cannot regress silently.

### F2: TODO
