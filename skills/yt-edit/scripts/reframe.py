#!/usr/bin/env python3
"""Convert 16:9 video to 9:16 (Shorts/Reels/TikTok) with optional loudness normalization.

  python reframe.py in.mp4 out.mp4 --mode blur         # full frame on blurred background (safe default)
  python reframe.py in.mp4 out.mp4 --mode auto         # auto-detect active area focus before cropping
  python reframe.py in.mp4 out.mp4 --mode crop --x 0.5 # manual crop focus; --x 0..1 moves left/right
"""
import argparse
import re
import subprocess
from _ff import run


def detect_crop_x(path):
    """Estimate horizontal active-content center (0..1) via FFmpeg cropdetect, falling back to 0.5."""
    info = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
         "-of", "csv=p=0:s=x", str(path)],
        capture_output=True, text=True,
    )
    try:
        iw, _ = (int(v) for v in info.stdout.strip().splitlines()[0].split("x"))
    except Exception:
        return 0.5
    cd = subprocess.run(
        ["ffmpeg", "-hide_banner", "-i", str(path), "-t", "5", "-vf", "cropdetect=24:16:0",
         "-f", "null", "-"],
        capture_output=True, text=True,
    )
    matches = re.findall(r"crop=(\d+):(\d+):(\d+):(\d+)", cd.stderr)
    if not matches or iw <= 0:
        return 0.5
    w, _, x, _ = (int(v) for v in matches[-1])
    if w >= iw:
        return 0.5
    cx = (x + w / 2.0) / iw
    return round(min(1.0, max(0.0, cx)), 3)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("inp")
    ap.add_argument("out")
    ap.add_argument("--mode", choices=["blur", "crop", "auto"], default="blur")
    ap.add_argument("--x", type=float, default=0.5, help="crop focus, 0=left 1=right")
    ap.add_argument("--w", type=int, default=1080)
    ap.add_argument("--h", type=int, default=1920)
    ap.add_argument("--normalize", action="store_true", help="normalize audio loudness to -16 LUFS")
    a = ap.parse_args()

    af = ["-af", "loudnorm=I=-16:TP=-1.5:LRA=11"] if a.normalize else []
    if a.mode in ("crop", "auto"):
        focus_x = detect_crop_x(a.inp) if a.mode == "auto" else a.x
        vf = f"crop=ih*{a.w}/{a.h}:ih:(iw-ih*{a.w}/{a.h})*{focus_x}:0,scale={a.w}:{a.h},setsar=1"
        cmd = ["ffmpeg", "-y", "-i", a.inp, "-vf", vf]
    else:
        g = (f"[0:v]split=2[bg][fg];"
             f"[bg]scale={a.w}:{a.h}:force_original_aspect_ratio=increase,crop={a.w}:{a.h},boxblur=30:5,eq=brightness=-0.08[b];"
             f"[fg]scale={a.w}:-2[f];[b][f]overlay=(W-w)/2:(H-h)/2,setsar=1[v]")
        cmd = ["ffmpeg", "-y", "-i", a.inp, "-filter_complex", g, "-map", "[v]", "-map", "0:a?"]
    run(cmd + [*af, "-c:v", "libx264", "-crf", "20", "-preset", "medium", "-pix_fmt", "yuv420p",
               "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", a.out])
    print("Saved", a.out)


if __name__ == "__main__":
    main()
