"""Shared helpers: storyboard loading + validation, hashing/caching, logging, retries, ffmpeg."""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _load_dotenv() -> None:
    p = ROOT / ".env"
    if not p.exists():
        return
    for line in p.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


_load_dotenv()


def env(name: str, default: str | None = None, required: bool = False) -> str | None:
    v = os.environ.get(name, default)
    if required and not v:
        sys.exit(f"Missing env var {name}. Copy .env.example to .env and fill it in.")
    return v


OUT = Path(env("OUTPUTS_DIR", str(ROOT / "outputs")))
RUNS = Path(env("RUNS_FILE", str(ROOT / "runs.jsonl")))
RATIOS = {"v": (1080, 1920), "h": (1920, 1080)}  # 9:16 and 16:9
FPS = 30
END_CARD_SECONDS = 3.0


# ---------- storyboard ----------
def storyboard_path() -> Path:
    return Path(env("STORYBOARD", str(ROOT / "storyboard.json")))


def load_storyboard() -> dict:
    import jsonschema

    sb = json.loads(storyboard_path().read_text(encoding="utf-8"))
    schema = json.loads((ROOT / "schema" / "storyboard.schema.json").read_text(encoding="utf-8"))
    jsonschema.validate(sb, schema)
    ids = [s["id"] for s in sb["shots"]]
    if len(set(ids)) != len(ids):
        sys.exit("Storyboard has duplicate shot ids")
    return sb


def shot_duration(shot: dict) -> float:
    """Planned duration, stretched to fit the narration clip if one exists."""
    wav = OUT / "narration" / f"{shot['id']}.wav"
    if wav.exists():
        return round(max(shot["duration"], duration(wav) + 0.8), 2)
    return float(shot["duration"])


# ---------- hashing / cache ----------
def sha(*parts) -> str:
    blob = json.dumps(parts, sort_keys=True, ensure_ascii=False, default=str).encode("utf-8")
    return hashlib.sha256(blob).hexdigest()[:16]


def file_sha(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()[:16]


def _keyfile(path: Path) -> Path:
    return Path(str(path) + ".key")


def is_cached(path: Path, key: str) -> bool:
    k = _keyfile(path)
    return path.exists() and k.exists() and k.read_text() == key


def mark(path: Path, key: str) -> None:
    _keyfile(path).write_text(key)


# ---------- logging ----------
def log_run(stage: str, model: str, shot: str | None = None, params: dict | None = None,
            seed: int | None = None, latency_s: float | None = None, cost_usd: float | None = 0.0,
            status: str = "ok", **extra) -> None:
    rec = {
        "ts": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "stage": stage, "model": model, "shot": shot, "params": params or {},
        "seed": seed, "latency_s": None if latency_s is None else round(latency_s, 3),
        "cost_usd": cost_usd, "status": status, **extra,
    }
    RUNS.parent.mkdir(parents=True, exist_ok=True)
    with RUNS.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")


# ---------- HTTP with retry ----------
class HTTPFatal(Exception):
    """4xx other than 429: retrying will not help."""


def post_json(url: str, headers: dict, body: dict, tries: int = 4, timeout: int = 180):
    import requests

    last = ""
    for i in range(tries):
        try:
            r = requests.post(url, headers=headers, json=body, timeout=timeout)
            if r.status_code == 429 or r.status_code >= 500:
                last = f"HTTP {r.status_code}: {r.text[:200]}"
            elif r.status_code >= 400:
                raise HTTPFatal(f"HTTP {r.status_code}: {r.text[:400]}")
            else:
                return r
        except (requests.ConnectionError, requests.Timeout) as e:
            last = str(e)
        if i < tries - 1:
            wait = min(5 * 2 ** i, 60)
            print(f"    retry {i + 1}/{tries - 1} in {wait}s ({last})")
            time.sleep(wait)
    raise RuntimeError(f"gave up after {tries} tries: {last}")


def get_json(url: str, headers: dict, timeout: int = 60):
    import requests

    r = requests.get(url, headers=headers, timeout=timeout)
    r.raise_for_status()
    return r.json()


# ---------- ffmpeg ----------
def ffmpeg(args: list, stage: str, shot: str | None = None, params: dict | None = None,
           cwd: Path | None = None) -> float:
    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", *map(str, args)]
    t = time.time()
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    dt = time.time() - t
    if p.returncode != 0:
        log_run(stage, "ffmpeg", shot, params, latency_s=dt, status="error", error=p.stderr[-500:])
        raise RuntimeError(f"ffmpeg failed ({stage} {shot}):\n{p.stderr[-1500:]}")
    log_run(stage, "ffmpeg", shot, params, latency_s=dt)
    return dt


def duration(path: Path) -> float:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
        text=True)
    return float(out.strip())
