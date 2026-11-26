"""Offline test: no API calls. Fabricates keyframes + narration, then runs shots/music/assemble,
checks both aspect ratios, caching, and that changing one keyframe regenerates only that shot."""
import json
import math
import os
import struct
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

tmp = Path(tempfile.mkdtemp())
ROOT = Path(__file__).resolve().parent.parent
os.environ["OUTPUTS_DIR"] = str(tmp / "outputs")
os.environ["RUNS_FILE"] = str(tmp / "runs.jsonl")
os.environ["STORYBOARD"] = str(ROOT / "storyboard.example.json")

from PIL import Image, ImageDraw  # noqa: E402

from pipeline import assemble, common as c, music, shots  # noqa: E402


def fake_image(path, n, shade=0):
    img = Image.new("RGB", (1024, 1024))
    d = ImageDraw.Draw(img)
    for y in range(1024):
        d.line([(0, y), (1024, y)], fill=((n * 30 + y // 8 + shade) % 255, 120, 200 - y // 8))
    d.text((40, 40), f"shot {n}", fill=(255, 255, 255))
    img.save(path)


def fake_wav(path, secs=4.0):
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1), w.setsampwidth(2), w.setframerate(24000)
        w.writeframes(b"".join(struct.pack("<h", int(6000 * math.sin(i / 20))) for i in range(int(24000 * secs))))


def lines():
    return [json.loads(x) for x in c.RUNS.read_text().splitlines()]


def probe(p):
    o = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                 "stream=width,height", "-of", "csv=p=0", str(p)], text=True)
    return tuple(int(x) for x in o.strip().split(","))


sb = c.load_storyboard()
(c.OUT / "keyframes").mkdir(parents=True)
(c.OUT / "narration").mkdir(parents=True)
for i, s in enumerate(sb["shots"], 1):
    fake_image(c.OUT / "keyframes" / f"{s['id']}.png", i)
    fake_wav(c.OUT / "narration" / f"{s['id']}.wav")

shots.main()
music.main()
assemble.main()
v, h = c.OUT / "final" / "film_9x16.mp4", c.OUT / "final" / "film_16x9.mp4"
assert probe(v) == (1080, 1920), probe(v)
assert probe(h) == (1920, 1080), probe(h)
print("lengths:", round(c.duration(v), 1), round(c.duration(h), 1))

n0 = len([r for r in lines() if r["stage"] == "shots"])
shots.main()
assert len([r for r in lines() if r["stage"] == "shots"]) == n0, "re-run should be all cache hits"

fake_image(c.OUT / "keyframes" / "shot_03.png", 3, shade=90)
shots.main()
new = [r for r in lines() if r["stage"] == "shots"][n0:]
assert sorted(r["shot"] for r in new) == ["shot_03", "shot_03"], new
print("OK: both ratios render, re-run is cached, one changed keyframe regenerates only its shot")

assemble.sys.argv = ["assemble", "--radio"]
assemble.main()
assert (c.OUT / "final" / "radio_cut.mp4").exists()
print("OK: radio cut")
sys.exit(0)
