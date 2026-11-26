"""Call each provider once, log latency to runs.jsonl, and print what works.

Also lists the TTS-capable models your Gemini key can see, so you can set GEMINI_TTS_MODEL to a real id,
and speaks one Amharic word so you hear whether Amharic works before building on it.
"""
import base64
import time
import wave

from . import common as c


def gemini() -> None:
    key = c.env("GEMINI_API_KEY")
    if not key:
        print("GEMINI_API_KEY not set: skipped")
        return
    t = time.time()
    try:
        models = c.get_json("https://generativelanguage.googleapis.com/v1beta/models?pageSize=200",
                            {"x-goog-api-key": key})["models"]
        tts = [m["name"] for m in models if "tts" in m["name"].lower()]
        c.log_run("smoke", "gemini-list-models", latency_s=time.time() - t)
        print("TTS-capable models visible to your key:", tts or "none found")
    except Exception as e:
        c.log_run("smoke", "gemini-list-models", latency_s=time.time() - t, status="error", error=str(e)[:300])
        print("Gemini list models FAILED:", e)
        return
    model = c.env("GEMINI_TTS_MODEL", "gemini-3.8-flash-tts")
    t = time.time()
    try:
        r = c.post_json(
            f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
            {"x-goog-api-key": key},
            {"contents": [{"parts": [{"text": "ሰላም፣ እንዴት ነህ?"}]}],
             "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {"voiceConfig": {
                 "prebuiltVoiceConfig": {"voiceName": "Kore"}}}}})
        pcm = base64.b64decode(r.json()["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])
        out = c.OUT / "smoke"
        out.mkdir(parents=True, exist_ok=True)
        with wave.open(str(out / "amharic_tts.wav"), "wb") as w:
            w.setnchannels(1), w.setsampwidth(2), w.setframerate(24000), w.writeframes(pcm)
        c.log_run("smoke", model, params={"lang": "am"}, latency_s=time.time() - t)
        print(f"Gemini TTS OK ({model}), listen to outputs/smoke/amharic_tts.wav")
    except Exception as e:
        c.log_run("smoke", model, params={"lang": "am"}, latency_s=time.time() - t, status="error",
                  error=str(e)[:300])
        print(f"Gemini TTS FAILED ({model}):", e)


def cloudflare() -> None:
    acct, tok = c.env("CLOUDFLARE_ACCOUNT_ID"), c.env("CLOUDFLARE_API_TOKEN")
    if not (acct and tok):
        print("Cloudflare creds not set: skipped")
        return
    model = c.env("KEYFRAME_MODEL", "@cf/black-forest-labs/flux-1-schnell")
    t = time.time()
    try:
        c.post_json(f"https://api.cloudflare.com/client/v4/accounts/{acct}/ai/run/{model}",
                    {"Authorization": f"Bearer {tok}"}, {"prompt": "a clay teapot, soft light", "steps": 4})
        c.log_run("smoke", model, latency_s=time.time() - t)
        print(f"Cloudflare {model} OK in {time.time() - t:.1f}s")
    except Exception as e:
        c.log_run("smoke", model, latency_s=time.time() - t, status="error", error=str(e)[:300])
        print("Cloudflare FAILED:", e)


def main() -> None:
    gemini()
    cloudflare()
    print("Kaggle/Colab: check manually (phone verification, GPU toggle on). Log runs with pipeline.log_external.")


if __name__ == "__main__":
    main()
