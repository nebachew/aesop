"""Stage: moving shots, one clip per shot per aspect ratio.

Default is a Ken Burns move (zoom/pan) on the keyframe with FFmpeg. If outputs/wan/<shot>.mp4 exists
(rendered on Kaggle with Wan 2.2) it replaces the Ken Burns clip for that shot. Cached by hash of
(source file, motion, duration, size), so changing one keyframe re-renders only that shot.
"""
import sys

from . import common as c


def kenburns_filter(motion: str, w: int, h: int, dur: float) -> str:
    n = max(int(dur * c.FPS), 1)
    ar = f"({w}/{h})"
    crop = (f"crop=w='if(gt(iw/ih,{ar}),ih*{ar},iw)':h='if(gt(iw/ih,{ar}),ih,iw/{ar})',"
            f"scale={w * 2}:{h * 2}")
    cy = "y='ih/2-(ih/zoom/2)'"
    z = {
        "zoom_in": f"z='1+0.18*on/{n}':x='iw/2-(iw/zoom/2)':{cy}",
        "zoom_out": f"z='1.18-0.18*on/{n}':x='iw/2-(iw/zoom/2)':{cy}",
        "pan_right": f"z=1.18:x='(iw-iw/zoom)*on/{n}':{cy}",
        "pan_left": f"z=1.18:x='(iw-iw/zoom)*(1-on/{n})':{cy}",
    }[motion]
    return f"{crop},zoompan={z}:d={n}:s={w}x{h}:fps={c.FPS},format=yuv420p"


def main() -> None:
    sb = c.load_storyboard()
    outdir = c.OUT / "shots"
    outdir.mkdir(parents=True, exist_ok=True)
    missing = []

    for shot in sb["shots"]:
        sid = shot["id"]
        dur = c.shot_duration(shot)
        wan = c.OUT / "wan" / f"{sid}.mp4"
        img = c.OUT / "keyframes" / f"{sid}.png"
        src = wan if wan.exists() else img
        if not src.exists():
            missing.append(sid)
            continue
        for tag, (w, h) in c.RATIOS.items():
            out = outdir / f"{sid}_{tag}.mp4"
            k = c.sha(c.file_sha(src), shot["motion"], dur, w, h, "wan" if src == wan else "kb")
            if c.is_cached(out, k):
                print(f"[shots] {sid}_{tag} CACHE HIT")
                continue
            print(f"[shots] {sid}_{tag} REGENERATE ({'wan' if src == wan else 'ken-burns'}, {dur}s)")
            enc = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
                   "-r", c.FPS, "-an", out]
            if src == wan:
                vf = f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},format=yuv420p"
                args = ["-stream_loop", "-1", "-i", src, "-t", dur, "-vf", vf, *enc]
            else:
                args = ["-i", src, "-vf", kenburns_filter(shot["motion"], w, h, dur), "-frames:v",
                        int(dur * c.FPS), *enc]
            c.ffmpeg(args, "shots", sid, {"ratio": tag, "source": src.name, "dur": dur,
                                          "motion": shot["motion"]})
            c.mark(out, k)
    if missing:
        sys.exit(f"missing keyframes for: {', '.join(missing)} (run the keyframes stage)")


if __name__ == "__main__":
    main()
