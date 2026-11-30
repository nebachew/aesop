"""Stage: keyframes. FLUX on Cloudflare Workers AI, cached by hash of (model, full prompt, seed).

FLUX schnell on Workers AI takes text only and rejects a seed parameter (HTTP 400). Consistency comes
from repeating style_prompt + character_sheet in every prompt. reference.png is generated first so a
human can check the character before the rest of the quota is spent.

The request body sends only prompt, steps and (optionally) seed, so there is no negative prompt. The
black-and-white ink look is therefore stated positively in style_prompt, and colour or lighting words
(golden, sunset, amber) are kept out of character_sheet and image_prompt because they pull colour in.
"""
import base64
import sys
import time

from . import common as c


def _generate(url, headers, prompt, seed, steps):
    body = {"prompt": prompt, "steps": steps}
    if seed is not None:  # flux-1-schnell on Workers AI rejects "seed" (HTTP 400, code 5006)
        body["seed"] = seed
    r = c.post_json(url, headers, body)
    if r.headers.get("content-type", "").startswith("image/"):
        return r.content
    data = r.json()
    img = (data.get("result") or {}).get("image")
    if not img:
        raise RuntimeError(f"no image in response: {str(data)[:300]}")
    return base64.b64decode(img)


def main() -> None:
    sb = c.load_storyboard()
    account = c.env("CLOUDFLARE_ACCOUNT_ID", required=True)
    token = c.env("CLOUDFLARE_API_TOKEN", required=True)
    model = c.env("KEYFRAME_MODEL", "@cf/black-forest-labs/flux-1-schnell")
    steps = int(c.env("KEYFRAME_STEPS", "4"))
    # Set KEYFRAME_SEND_SEED=1 only for a model that accepts a seed (schnell does not).
    seed = sb["seed"] if c.env("KEYFRAME_SEND_SEED", "0") == "1" else None
    url = f"https://api.cloudflare.com/client/v4/accounts/{account}/ai/run/{model}"
    headers = {"Authorization": f"Bearer {token}"}
    outdir = c.OUT / "keyframes"
    outdir.mkdir(parents=True, exist_ok=True)
    style, char = sb["style"]["style_prompt"], sb["style"]["character_sheet"]

    jobs = [("reference", f"Character reference sheet, the same character shown front, side and three-quarter "
                          f"view on a plain background. {char}. {style}")]
    jobs += [(s["id"], f"{style}. {char}. {s['image_prompt']}") for s in sb["shots"]]
    failures = []

    for name, prompt in jobs:
        out = outdir / f"{name}.png"
        k = c.sha(model, prompt, seed, steps)
        if c.is_cached(out, k):
            print(f"[keyframes] {name} CACHE HIT")
            continue
        print(f"[keyframes] {name} REGENERATE")
        params = {"steps": steps, "prompt_chars": len(prompt)}
        t = time.time()
        try:
            out.write_bytes(_generate(url, headers, prompt, seed, steps))
            c.mark(out, k)
            c.log_run("keyframes", model, name, params, seed=seed, latency_s=time.time() - t,
                      cost_usd=0.0, list_price_usd=None)
        except Exception as e:
            c.log_run("keyframes", model, name, params, seed=seed, latency_s=time.time() - t,
                      status="error", error=str(e)[:400])
            failures.append(f"{name}: {e}")
            print(f"    FAILED {name}: {e}")
    if failures:
        sys.exit("keyframes finished with failures:\n" + "\n".join(failures))


if __name__ == "__main__":
    main()
