#!/usr/bin/env python3
"""LUT-free cinematic FFmpeg color grading presets + optional side-by-side comparison PNG.

  python color_grade.py in.mp4 out.mp4 --preset teal_orange --compare compare.png
  python color_grade.py --list-presets
"""
import argparse
import subprocess
import sys
import tempfile
from pathlib import Path
from PIL import Image, ImageDraw

PRESETS = {
    "teal_orange": "colorbalance=rs=0.06:gs=-0.02:bs=-0.08:rm=0.04:bm=-0.05:rh=0.08:bh=-0.06,eq=contrast=1.12:saturation=1.22,vignette=PI/6",
    "moody_dark": "eq=brightness=-0.05:contrast=1.20:saturation=0.82,colorbalance=rs=-0.03:bs=0.06,vignette=PI/5",
    "vivid_pop": "eq=contrast=1.14:saturation=1.35:brightness=0.03,unsharp=5:5:0.6",
    "vintage_film": "colorchannelmixer=.393:.769:.189:0:.349:.686:.168:0:.272:.534:.131,eq=contrast=1.06:saturation=0.72,vignette=PI/5",
    "clean_tech": "colorbalance=bs=0.05:bh=0.04,eq=contrast=1.08:saturation=1.08:brightness=0.02",
    "warm_gold": "colorbalance=rs=0.09:gs=0.03:bs=-0.07:rh=0.06,eq=contrast=1.10:saturation=1.18",
}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("inp", nargs="?")
    ap.add_argument("out", nargs="?")
    ap.add_argument("--preset", choices=list(PRESETS.keys()), default="teal_orange")
    ap.add_argument("--compare", help="optional before/after side-by-side PNG path")
    ap.add_argument("--list-presets", action="store_true")
    a = ap.parse_args()

    if a.list_presets:
        for k in PRESETS:
            print(f"{k:14s} — {PRESETS[k]}")
        return
    if not a.inp or not a.out:
        ap.error("provide input and output video paths (or --list-presets)")

    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    r = subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error", "-i", a.inp, "-vf", PRESETS[a.preset],
        "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p",
        "-c:a", "copy", "-movflags", "+faststart", a.out,
    ], capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"color_grade failed:\n{r.stderr[-1200:]}")

    if a.compare:
        with tempfile.TemporaryDirectory() as td:
            f1, f2 = Path(td) / "before.png", Path(td) / "after.png"
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "0.5", "-i", a.inp, "-frames:v", "1", str(f1)], check=False)
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "0.5", "-i", a.out, "-frames:v", "1", str(f2)], check=False)
            if f1.exists() and f2.exists():
                im1, im2 = Image.open(f1).convert("RGB"), Image.open(f2).convert("RGB")
                im2 = im2.resize(im1.size)
                sheet = Image.new("RGB", (im1.width * 2, im1.height))
                sheet.paste(im1, (0, 0)); sheet.paste(im2, (im1.width, 0))
                d = ImageDraw.Draw(sheet)
                d.text((16, 16), "BEFORE", fill=(255, 255, 255))
                d.text((im1.width + 16, 16), f"AFTER ({a.preset})", fill=(255, 230, 0))
                sheet.save(a.compare)
    print(f"Graded ({a.preset}) -> {a.out}")


if __name__ == "__main__":
    main()
