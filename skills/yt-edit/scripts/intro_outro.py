#!/usr/bin/env python3
"""Generate branded animated channel intro bumper & end-screen outro MP4 clips (with CC0 chime).

  python intro_outro.py intro --channel "TECH BYTES" --tagline "Daily AI Workflows" --out intro.mp4
  python intro_outro.py outro --channel "TECH BYTES" --tagline "Subscribe for more" --out outro.mp4
"""
import argparse
import subprocess
import sys
import tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sfx  # noqa: E402


def _font(size):
    root = Path(__file__).resolve().parents[3]
    for p in (root / "assets/fonts/Anton-Regular.ttf", Path("C:/Windows/Fonts/arialbd.ttf"), Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")):
        if p.exists():
            try:
                return ImageFont.truetype(str(p), size)
            except Exception:
                pass
    return ImageFont.load_default()


def render_bumper(kind, channel, tagline, out_mp4, fmt="shorts", accent_hex="FFE600", dur=2.5):
    W, H = (1080, 1920) if fmt == "shorts" else (1920, 1080)
    acc = tuple(int(accent_hex.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4))
    with tempfile.TemporaryDirectory() as td:
        card = Path(td) / "card.png"
        chime = Path(td) / "chime.wav"
        img = Image.new("RGB", (W, H), (11, 13, 18))
        d = ImageDraw.Draw(img)
        d.rounded_rectangle((64, 64, W - 64, H - 64), radius=40, outline=acc, width=6)
        if kind == "outro":
            d.rounded_rectangle((W // 2 - 220, int(H * 0.62), W // 2 + 220, int(H * 0.62) + 86), radius=43, fill=(255, 46, 76))
            d.text((W // 2, int(H * 0.62) + 43), "SUBSCRIBE", font=_font(44), fill=(255, 255, 255), anchor="mm")
        d.text((W // 2, int(H * 0.42)), channel.upper(), font=_font(104 if fmt == "shorts" else 96), fill=(248, 250, 252), anchor="mm")
        d.text((W // 2, int(H * 0.52)), tagline, font=_font(42), fill=acc, anchor="mm")
        img.save(card)
        sfx._write_wav(sfx.synth_cue("chime" if kind == "intro" else "subdrop", dur=min(1.0, dur)), chime)

        fade_out_t = max(0.2, dur - 0.45)
        vf = f"fade=t=in:st=0:d=0.35,fade=t=out:st={fade_out_t:.2f}:d=0.45,format=yuv420p"
        Path(out_mp4).parent.mkdir(parents=True, exist_ok=True)
        r = subprocess.run([
            "ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-t", f"{dur:.2f}", "-i", str(card),
            "-i", str(chime), "-vf", vf, "-af", f"apad=whole_dur={dur:.2f}",
            "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-c:a", "aac", "-b:a", "192k",
            "-shortest", "-movflags", "+faststart", str(out_mp4),
        ], capture_output=True, text=True)
        if r.returncode != 0:
            sys.exit(f"intro_outro failed:\n{r.stderr[-1200:]}")
    return str(out_mp4)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("kind", choices=["intro", "outro"])
    ap.add_argument("--channel", required=True)
    ap.add_argument("--tagline", default="New videos every week")
    ap.add_argument("--format", choices=["shorts", "long"], default="shorts")
    ap.add_argument("--accent", default="FFE600")
    ap.add_argument("--dur", type=float, default=2.5)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    p = render_bumper(a.kind, a.channel, a.tagline, a.out, a.format, a.accent, a.dur)
    print(f"Saved {a.kind} bumper -> {p}")


if __name__ == "__main__":
    main()
