"""Stage: narration. One Gemini TTS call per shot, cached by hash of (model, voice, language, text)."""
import base64
import re
import sys
import time
import wave

from . import common as c


def main() -> None:
    sb = c.load_storyboard()
    key = c.env("GEMINI_API_KEY", required=True)
    model = c.env("GEMINI_TTS_MODEL", "gemini-3.8-flash-tts")
    voice = sb["voice"]
    lang = sb["language"]["code"]
    outdir = c.OUT / "narration"
    outdir.mkdir(parents=True, exist_ok=True)
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    failures = []

    for shot in sb["shots"]:
        sid = shot["id"]
        out = outdir / f"{sid}.wav"
        k = c.sha(model, voice, lang, shot["narration"])
        if c.is_cached(out, k):
            print(f"[narration] {sid} CACHE HIT")
            continue
        print(f"[narration] {sid} REGENERATE")
        body = {
            "contents": [{"parts": [{"text": shot["narration"]}]}],
            "generationConfig": {
                "responseModalities": ["AUDIO"],
                "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}},
            },
        }
        params = {"voice": voice, "lang": lang, "chars": len(shot["narration"])}
        t = time.time()
        try:
            r = c.post_json(url, {"x-goog-api-key": key}, body)
            part = r.json()["candidates"][0]["content"]["parts"][0]["inlineData"]
            pcm = base64.b64decode(part["data"])
            m = re.search(r"rate=(\d+)", part.get("mimeType", ""))
            rate = int(m.group(1)) if m else 24000
            with wave.open(str(out), "wb") as w:
                w.setnchannels(1)
                w.setsampwidth(2)
                w.setframerate(rate)
                w.writeframes(pcm)
            c.mark(out, k)
            c.log_run("narration", model, sid, params, latency_s=time.time() - t, cost_usd=0.0)
        except Exception as e:  # keep going so one bad shot does not block the rest
            c.log_run("narration", model, sid, params, latency_s=time.time() - t,
                      status="error", error=str(e)[:400])
            failures.append(f"{sid}: {e}")
            print(f"    FAILED {sid}: {e}")
    if failures:
        sys.exit("narration finished with failures:\n" + "\n".join(failures))


if __name__ == "__main__":
    main()
