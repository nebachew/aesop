"""Stage: assembly. Mix (narration + ducked score, loudness-normalised), English subtitles, end card,
export 9:16 and 16:9. `--radio` builds the narration-only radio cut (black screen) for user test 1.
Assembly is local and fast, so it always re-renders rather than caching.
"""
import sys

from . import common as c
from .music import ensure_music


def build_mix(sb: dict, durs: list[float]) -> tuple:
    total = round(sum(durs), 2)
    build = c.OUT / "build"
    build.mkdir(parents=True, exist_ok=True)
    music, is_placeholder = ensure_music()
    wavs = []
    for s in sb["shots"]:
        w = c.OUT / "narration" / f"{s['id']}.wav"
        if not w.exists():
            sys.exit(f"missing narration for {s['id']} (run the narration stage)")
        wavs.append(w)
    n = len(wavs)
    inputs = []
    for w in wavs:
        inputs += ["-i", w]
    inputs += ["-stream_loop", "-1", "-t", total, "-i", music]
    parts = [f"[{i}:a]aresample=48000,aformat=channel_layouts=mono,apad=whole_dur={d},atrim=0:{d}[n{i}]"
             for i, d in enumerate(durs)]
    parts.append("".join(f"[n{i}]" for i in range(n)) + f"concat=n={n}:v=0:a=1[narr]")
    parts.append("[narr]asplit=2[nsc][nmix]")
    parts.append(f"[{n}:a]aresample=48000,volume=0.6,afade=t=out:st={max(total - 2, 0)}:d=2[m]")
    parts.append("[m][nsc]sidechaincompress=threshold=0.02:ratio=10:attack=15:release=500[duck]")
    parts.append("[duck][nmix]amix=inputs=2:duration=first:normalize=0,"
                 "loudnorm=I=-16:TP=-1.5:LRA=11[out]")
    mix = build / "mix.wav"
    c.ffmpeg([*inputs, "-filter_complex", ";".join(parts), "-map", "[out]", "-ar", 48000, "-ac", 2, mix],
             "assemble", "mix", {"shots": n, "total_s": total, "placeholder_music": is_placeholder})
    return mix, total, is_placeholder


def srt_time(t: float) -> str:
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def write_srt(sb: dict, durs: list[float]):
    lines, t = [], 0.0
    for i, (s, d) in enumerate(zip(sb["shots"], durs), 1):
        lines += [str(i), f"{srt_time(t + 0.2)} --> {srt_time(t + d - 0.2)}", s["subtitle_en"], ""]
        t += d
    p = c.OUT / "build" / "subs.srt"
    p.write_text("\n".join(lines), encoding="utf-8")
    return p


def end_card(sb: dict, w: int, h: int, tag: str):
    from PIL import Image, ImageDraw, ImageFont

    img = Image.new("RGB", (w, h), (12, 12, 14))
    d = ImageDraw.Draw(img)

    def font(size):
        for f in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                  "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf",
                  "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
                  "/Library/Fonts/Arial Bold.ttf",
                  "DejaVuSans-Bold.ttf", "Arial.ttf"):
            try:
                return ImageFont.truetype(f, size)
            except OSError:
                continue
        return ImageFont.load_default(size)

    big, small = font(int(min(w, h) * 0.08)), font(int(min(w, h) * 0.035))
    sub = sb.get("end_card_text") or "Images, narration and music generated with AI models"
    for text, f, y in ((sb["title"], small, 0.38), ("Made with AI", big, 0.48), (sub, small, 0.60)):
        box = d.textbbox((0, 0), text, font=f)
        d.text(((w - (box[2] - box[0])) / 2, h * y), text, font=f, fill=(240, 240, 240))
    p = c.OUT / "build" / f"endcard_{tag}.png"
    img.save(p)
    return p


def main(radio: bool | None = None) -> None:
    if radio is None:
        radio = "--radio" in sys.argv
    sb = c.load_storyboard()
    durs = [c.shot_duration(s) for s in sb["shots"]]
    mix, total, _ = build_mix(sb, durs)
    final = c.OUT / "final"
    final.mkdir(parents=True, exist_ok=True)

    if radio:
        out = final / "radio_cut.mp4"
        c.ffmpeg(["-f", "lavfi", "-i", "color=c=black:s=1280x720:r=30", "-i", mix, "-t", total,
                  "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", out],
                 "assemble", "radio_cut", {"total_s": total})
        print(f"[assemble] radio cut: {out} ({total:.1f}s)")
        return

    srt = write_srt(sb, durs)
    build = c.OUT / "build"
    for tag, (w, h) in c.RATIOS.items():
        clips = [c.OUT / "shots" / f"{s['id']}_{tag}.mp4" for s in sb["shots"]]
        for p in clips:
            if not p.exists():
                sys.exit(f"missing clip {p.name} (run the shots stage)")
        lst = build / f"concat_{tag}.txt"
        lst.write_text("".join(f"file '{p.resolve()}'\n" for p in clips), encoding="utf-8")
        margin = 90 if tag == "v" else 40
        # The keyframes are black ink on white paper, so plain white text with a thin outline can vanish.
        # BorderStyle=3 draws an opaque dark box behind the text (libass takes the box colour from
        # OutlineColour), which stays readable over both white paper and solid black fills.
        # Alpha 00 = fully opaque. A translucent box would render grey and double up where lines overlap.
        style = ("FontName=DejaVu Sans,FontSize=13,BorderStyle=3,Outline=3,Shadow=0,Alignment=2,"
                 f"PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,BackColour=&H00000000,MarginV={margin}")
        main_mp4 = build / f"main_{tag}.mp4"
        c.ffmpeg(["-f", "concat", "-safe", 0, "-i", lst, "-i", mix,
                  "-vf", f"subtitles=subs.srt:force_style='{style}'",
                  "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                  "-pix_fmt", "yuv420p", "-r", c.FPS, "-c:a", "aac", "-ar", 48000, "-ac", 2,
                  "-shortest", main_mp4], "assemble", f"main_{tag}", {"subtitles": True}, cwd=build)
        card = end_card(sb, w, h, tag)
        end_mp4 = build / f"end_{tag}.mp4"
        c.ffmpeg(["-loop", 1, "-i", card, "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
                  "-t", c.END_CARD_SECONDS, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", c.FPS,
                  "-c:a", "aac", "-shortest", end_mp4], "assemble", f"end_{tag}")
        name = "film_9x16.mp4" if tag == "v" else "film_16x9.mp4"
        c.ffmpeg(["-i", main_mp4, "-i", end_mp4, "-filter_complex",
                  "[0:v][0:a][1:v][1:a]concat=n=2:v=1:a=1[v][a]", "-map", "[v]", "-map", "[a]",
                  "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
                  "-c:a", "aac", final / name], "assemble", f"final_{tag}")
        print(f"[assemble] {final / name}")
    length = total + c.END_CARD_SECONDS
    print(f"[assemble] total length {length:.1f}s")
    if not 60 <= length <= 90:
        print("  WARN: final length is outside the 60-90 s requirement")


if __name__ == "__main__":
    main()
