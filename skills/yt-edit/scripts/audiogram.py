#!/usr/bin/env python3
"""Animated podcast / voiceover audiogram MP4 generator (Shorts 9:16, Square 1:1, or Long 16:9).

  python audiogram.py voice.mp3 out_audiogram.mp4 --title "Episode 1: AI Workflows" --format square --accent FFE600
"""
import argparse
import subprocess
import sys
import tempfile
import textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps


def _load_font(size):
    root = Path(__file__).resolve().parents[3]
    for c in (
        root / "assets" / "fonts" / "Anton-Regular.ttf",
        Path("C:/Windows/Fonts/arialbd.ttf"),
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
    ):
        if c.exists():
            try:
                return ImageFont.truetype(str(c), size)
            except Exception:
                pass
    return ImageFont.load_default()


def build_backdrop(W, H, title, subtitle, cover, accent_hex, out_png):
    acc = tuple(int(accent_hex.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4))
    img = Image.new("RGB", (W, H), (13, 17, 26))
    if cover and Path(cover).exists():
        img = ImageOps.fit(Image.open(cover).convert("RGB"), (W, H), Image.LANCZOS)
        dim = Image.new("RGBA", (W, H), (8, 10, 16, 175))
        img = Image.alpha_composite(img.convert("RGBA"), dim).convert("RGB")
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((48, 48, W - 48, H - 48), radius=32, outline=(42, 52, 76), width=3)
    f_t = _load_font(74 if H >= W else 62)
    f_s = _load_font(34)
    wrapped = "\n".join(textwrap.wrap(title.upper(), width=18 if H > W else 26)[:3])
    d.multiline_text((W // 2, int(H * 0.28)), wrapped, font=f_t, fill=(248, 250, 252), anchor="mm", align="center")
    if subtitle:
        d.text((W // 2, int(H * 0.44)), subtitle, font=f_s, fill=acc, anchor="mm")
    img.save(out_png)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("audio")
    ap.add_argument("out")
    ap.add_argument("--title", required=True)
    ap.add_argument("--subtitle", default="YOUTUBE AUTOPILOT AUDIOGRAM")
    ap.add_argument("--cover", help="optional background cover image")
    ap.add_argument("--format", choices=["shorts", "square", "long"], default="shorts")
    ap.add_argument("--accent", default="FFE600")
    a = ap.parse_args()

    dims = {"shorts": (1080, 1920), "square": (1080, 1080), "long": (1920, 1080)}
    W, H = dims[a.format]
    col = a.accent.lstrip("#")
    wv_w, wv_h = int(W * 0.80), 220 if H >= W else 180
    wv_y = int(H * 0.62)

    with tempfile.TemporaryDirectory() as td:
        bg_png = Path(td) / "bg.png"
        build_backdrop(W, H, a.title, a.subtitle, a.cover, col, bg_png)
        fc = (
            f"[1:a]showwaves=s={wv_w}x{wv_h}:mode=cline:colors=0x{col}:rate=30,format=rgba[wv];"
            f"[0:v][wv]overlay=x=(W-w)/2:y={wv_y}:shortest=1[v]"
        )
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        r = subprocess.run([
            "ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-i", str(bg_png), "-i", a.audio,
            "-filter_complex", fc, "-map", "[v]", "-map", "1:a",
            "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", a.out,
        ], capture_output=True, text=True)
        if r.returncode != 0:
            sys.exit(f"audiogram failed:\n{r.stderr[-1200:]}")
    print(f"Saved {a.format} audiogram ({W}x{H}) -> {a.out}")


if __name__ == "__main__":
    main()
