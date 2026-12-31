#!/usr/bin/env python3
"""Pure-Python kinetic typography video engine (zero After Effects, zero Remotion, zero Node.js).

Renders smooth ease-out slide-up / fade / scale-pop animated quote or hook clips directly to MP4.

  python kinetic_text.py "Stop wasting 10 hours editing Shorts." out_hook.mp4 --format shorts --accent FFE600
"""
import argparse
import math
import subprocess
import sys
import tempfile
import textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


def _load_font(size):
    root = Path(__file__).resolve().parents[3]
    for c in (
        root / "assets" / "fonts" / "Anton-Regular.ttf",
        Path("C:/Windows/Fonts/impact.ttf"),
        Path("C:/Windows/Fonts/arialbd.ttf"),
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
    ):
        if c.exists():
            try:
                return ImageFont.truetype(str(c), size)
            except Exception:
                pass
    return ImageFont.load_default()


def _ease_out_cubic(t):
    t = max(0.0, min(1.0, t))
    return 1.0 - (1.0 - t) ** 3


def render_kinetic_video(text, out_mp4, fmt="shorts", dur=3.5, fps=24, accent_hex="FFE600", bg_hex="0B0D12"):
    W, H = (1080, 1920) if fmt == "shorts" else (1920, 1080)
    acc = tuple(int(accent_hex.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4))
    bg = tuple(int(bg_hex.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4))
    lines = textwrap.wrap(text.strip().upper(), width=14 if fmt == "shorts" else 24)[:5] or [text.upper()]
    font_size = 112 if fmt == "shorts" else 92
    f = _load_font(font_size)
    total_frames = max(12, int(round(dur * fps)))

    with tempfile.TemporaryDirectory() as td:
        tdir = Path(td)
        for fi in range(total_frames):
            t = fi / max(1, total_frames - 1)
            img = Image.new("RGB", (W, H), bg)
            d = ImageDraw.Draw(img)
            # Subtle animated accent progress bar at top
            bar_w = int(W * t)
            d.rectangle((0, 0, bar_w, 10), fill=acc)
            # Subtle glowing line beneath text block
            line_h = int(font_size * 1.18)
            block_h = len(lines) * line_h
            y0 = (H - block_h) // 2
            for idx, ln in enumerate(lines):
                appear = (fi / fps - idx * 0.22) / 0.42
                if appear <= 0:
                    continue
                e = _ease_out_cubic(appear)
                dy = int((1.0 - e) * 70)
                col = acc if idx == len(lines) - 1 else (246, 248, 252)
                if e < 1.0:
                    col = tuple(int(bg[k] + (col[k] - bg[k]) * e) for k in range(3))
                d.text((W // 2, y0 + idx * line_h + dy), ln, font=f, fill=col, anchor="mm")
            d.rectangle((W // 2 - int(180 * min(1.0, t * 2.2)), y0 + block_h + 24, W // 2 + int(180 * min(1.0, t * 2.2)), y0 + block_h + 32), fill=acc)
            img.save(tdir / f"f{fi:04d}.png")

        Path(out_mp4).parent.mkdir(parents=True, exist_ok=True)
        r = subprocess.run([
            "ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps),
            "-i", str(tdir / "f%04d.png"),
            "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p",
            "-movflags", "+faststart", str(out_mp4),
        ], capture_output=True, text=True)
        if r.returncode != 0:
            sys.exit(f"kinetic_text failed:\n{r.stderr[-1200:]}")
    return {"output": str(out_mp4), "frames": total_frames, "duration": dur, "resolution": f"{W}x{H}"}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("text")
    ap.add_argument("out")
    ap.add_argument("--format", choices=["shorts", "long"], default="shorts")
    ap.add_argument("--dur", type=float, default=3.5)
    ap.add_argument("--fps", type=int, default=24)
    ap.add_argument("--accent", default="FFE600")
    ap.add_argument("--bg", default="0B0D12")
    a = ap.parse_args()
    meta = render_kinetic_video(a.text, a.out, a.format, a.dur, a.fps, a.accent, a.bg)
    print(f"Rendered kinetic hook ({meta['resolution']}, {meta['duration']}s) -> {meta['output']}")


if __name__ == "__main__":
    main()
