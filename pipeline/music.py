"""Stage: music.

ACE-Step 1.5 runs on Kaggle/Colab (see notebooks/README.md). Put the chosen track at
outputs/music/score.wav (or .mp3/.flac) and record the GPU run with `python -m pipeline.log_external`.
If no score exists yet, a quiet synthetic pad is generated so the radio cut and rough cuts still work.
"""
from . import common as c


def find_score():
    d = c.OUT / "music"
    for ext in ("wav", "mp3", "flac"):
        p = d / f"score.{ext}"
        if p.exists():
            return p
    return None


def ensure_music():
    d = c.OUT / "music"
    d.mkdir(parents=True, exist_ok=True)
    score = find_score()
    if score:
        return score, False
    pad = d / "placeholder.wav"
    k = c.sha("placeholder-pad-v1")
    if not c.is_cached(pad, k):
        inputs = []
        for f in (220.0, 277.18, 329.63):
            inputs += ["-f", "lavfi", "-i", f"sine=f={f}:d=30:r=48000"]
        c.ffmpeg([*inputs, "-filter_complex",
                  "amix=inputs=3:normalize=0,volume=0.25,lowpass=f=900,tremolo=f=0.3:d=0.4",
                  "-ac", "2", pad], "music", "placeholder", {"kind": "synthetic pad"})
        c.mark(pad, k)
    return pad, True


def main() -> None:
    path, is_placeholder = ensure_music()
    if is_placeholder:
        print(f"[music] no score.wav yet, using PLACEHOLDER pad ({path.name}). Generate ACE-Step candidates "
              f"and save the chosen one as outputs/music/score.wav")
    else:
        print(f"[music] using score {path.name}")


if __name__ == "__main__":
    main()
