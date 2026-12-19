#!/usr/bin/env python3
"""Add viral animated retention overlays to any video (pure FFmpeg + Pillow, zero Node/Remotion).

Features:
  --progress-bar          Animated top retention progress bar synced to video duration
  --waveform              Live translucent audio waveform bar near bottom of frame
  --lower-third "TEXT"    Opening badge overlay (0.3s -> 3.6s) rendered cleanly with Pillow
  --cta "FOLLOW NOW"      End-screen CTA pill badge shown in the final 3.0 seconds

  python motion_overlay.py in.mp4 out.mp4 --progress-bar --color FFE600 --waveform --cta "SUBSCRIBE"
"""
import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


def _probe(path):
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(path)],
        capture_output=True, text=True,
    )
    if r.returncode != 0:
        sys.exit(f"ffprobe failed on {path}")
    info = json.loads(r.stdout)
    v = next((s for s in info.get("streams", []) if s.get("codec_type") == "video"), None)
    aud = next((s for s in info.get("streams", []) if s.get("codec_type") == "audio"), None)
    dur = float(info.get("format", {}).get("duration", 0.0))
    return (v["width"], v["height"]), dur, bool(aud)


def _load_font(size):
    root = Path(__file__).resolve().parents[3]
    cands = [
        root / "assets" / "fonts" / "Anton-Regular.ttf",
        Path("C:/Windows/Fonts/arialbd.ttf"),
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
    ]
    for p in cands:
        if p.exists():
            try:
                return ImageFont.truetype(str(p), size)
            except Exception:
                pass
    return ImageFont.load_default()


def _make_badge_png(text, color_hex, out_path, frame_w, max_ratio=0.84, text_dark=True):
    rgb = tuple(int(color_hex[i:i + 2], 16) for i in (0, 2, 4))
    font = _load_font(44 if frame_w >= 1000 else 32)
    dummy = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    tw = int(dummy.textlength(text.upper(), font=font))
    pad_x, pad_y = 34, 18
    bw = min(int(frame_w * max_ratio), tw + pad_x * 2)
    bh = 44 + pad_y * 2
    img = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, bw - 1, bh - 1), radius=bh // 2, fill=(*rgb, 240))
    fg = (15, 17, 23, 255) if text_dark else (255, 255, 255, 255)
    d.text((bw // 2, bh // 2), text.upper(), font=font, fill=fg, anchor="mm")
    img.save(out_path)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("inp")
    ap.add_argument("out")
    ap.add_argument("--progress-bar", action="store_true", help="add animated top progress bar")
    ap.add_argument("--bar-height", type=int, default=12)
    ap.add_argument("--color", default="FFE600", help="accent hex color (default FFE600)")
    ap.add_argument("--waveform", action="store_true", help="add live bottom audio waveform visualizer")
    ap.add_argument("--lower-third", default="", help="opening badge title text (0.3s-3.6s)")
    ap.add_argument("--cta", default="", help="final 3s CTA badge text (e.g. 'SUBSCRIBE')")
    a = ap.parse_args()

    if not any((a.progress_bar, a.waveform, a.lower_third, a.cta)):
        ap.error("enable at least one overlay: --progress-bar, --waveform, --lower-third, or --cta")

    (W, H), dur, has_aud = _probe(a.inp)
    color = a.color.lstrip("#")
    if len(color) != 6:
        color = "FFE600"

    with tempfile.TemporaryDirectory() as td:
        tdir = Path(td)
        inputs = ["-i", a.inp]
        chains = []
        cur_v = "[0:v]"
        next_idx = 1

        if a.progress_bar and dur > 0.1:
            chains.append(f"color=c=0x{color}:s={W}x{a.bar_height}:d={dur:.3f}[pbar]")
            chains.append(
                f"{cur_v}[pbar]overlay=x='-w+w*min(1,t/{dur:.3f})':y=0:shortest=1[vpbar]"
            )
            cur_v = "[vpbar]"

        if a.waveform and has_aud:
            wh = 110 if H > W else 84
            wy = int(H * 0.87) if H > W else H - wh - 24
            chains.append(
                f"[0:a]showwaves=s={int(W * 0.82)}x{wh}:mode=cline:colors=0x{color}@0.82:rate=30,format=rgba[wv]"
            )
            chains.append(f"{cur_v}[wv]overlay=x=(W-w)/2:y={wy}:shortest=1[vwv]")
            cur_v = "[vwv]"

        if a.lower_third:
            lt_png = tdir / "lower_third.png"
            _make_badge_png(a.lower_third, color, lt_png, W)
            inputs += ["-i", str(lt_png)]
            lt_y = int(H * 0.12)
            end_t = min(dur, 3.6)
            chains.append(
                f"{cur_v}[{next_idx}:v]overlay=x=(W-w)/2:y={lt_y}:enable='between(t,0.3,{end_t:.2f})'[vlt]"
            )
            cur_v = "[vlt]"
            next_idx += 1

        if a.cta:
            cta_png = tdir / "cta.png"
            _make_badge_png(a.cta, "FF2E4C", cta_png, W, text_dark=False)
            inputs += ["-i", str(cta_png)]
            cta_start = max(0.0, dur - 3.0)
            cta_y = int(H * 0.72) if H > W else int(H * 0.78)
            chains.append(
                f"{cur_v}[{next_idx}:v]overlay=x=(W-w)/2:y={cta_y}:enable='gte(t,{cta_start:.2f})'[vcta]"
            )
            cur_v = "[vcta]"
            next_idx += 1

        cmd = [
            "ffmpeg", "-y", "-loglevel", "error", *inputs,
            "-filter_complex", ";".join(chains),
            "-map", cur_v, "-map", "0:a?",
            "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p",
            "-c:a", "copy", "-movflags", "+faststart", a.out,
        ]
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode != 0:
            sys.exit(f"motion_overlay failed:\n{r.stderr[-1500:]}")
    print(f"Saved motion-overlaid video -> {a.out}")


if __name__ == "__main__":
    main()
