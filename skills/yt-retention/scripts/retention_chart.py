#!/usr/bin/env python3
"""Render a visual 1280x540 retention & pacing X-ray chart PNG from words.json (+ optional edl.json).

  python retention_chart.py words.json --out out/pacing_chart.png [--edl edl.json]
"""
import argparse
import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W, H = 1280, 540


def _font(size, bold=False):
    cands = [
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for c in cands:
        if Path(c).exists():
            try:
                return ImageFont.truetype(c, size)
            except Exception:
                pass
    return ImageFont.load_default()


def build_buckets(words, bucket_sec=5.0):
    if not words:
        return [], 0.0
    total = max(float(w["end"]) for w in words)
    n_buckets = max(1, int(math.ceil(total / bucket_sec)))
    counts = [0] * n_buckets
    for w in words:
        idx = min(n_buckets - 1, max(0, int(float(w["start"]) / bucket_sec)))
        counts[idx] += 1
    buckets = []
    for i, c in enumerate(counts):
        span = min(bucket_sec, max(0.5, total - i * bucket_sec))
        wpm = round((c / span) * 60.0, 1)
        buckets.append({"start": round(i * bucket_sec, 1), "end": round(min(total, (i + 1) * bucket_sec), 1), "wpm": wpm, "words": c})
    return buckets, total


def render_chart(words, out_png, edl=None, title="Retention & Pacing X-Ray"):
    buckets, total = build_buckets(words, bucket_sec=5.0 if (words and words[-1]["end"] > 20) else 2.5)
    img = Image.new("RGB", (W, H), (11, 13, 18))
    d = ImageDraw.Draw(img)
    f_title = _font(28, bold=True)
    f_sub = _font(17)
    f_small = _font(14)

    pad_l, pad_r, pad_t, pad_b = 80, 48, 96, 78
    cw, ch = W - pad_l - pad_r, H - pad_t - pad_b
    max_wpm = max(220.0, max((b["wpm"] for b in buckets), default=180.0) * 1.15)

    avg_wpm = round(sum(b["wpm"] for b in buckets) / len(buckets), 1) if buckets else 0.0
    d.text((pad_l, 26), title, fill=(243, 245, 249), font=f_title)
    d.text((pad_l, 60), f"Duration: {total:.1f}s   •   Avg pace: {avg_wpm} WPM   •   Sweet spot: 130–185 WPM", fill=(154, 166, 190), font=f_sub)

    # Ideal sweet-spot band (130-185 WPM)
    y_hi = pad_t + ch * (1.0 - min(1.0, 185.0 / max_wpm))
    y_lo = pad_t + ch * (1.0 - min(1.0, 130.0 / max_wpm))
    d.rectangle((pad_l, y_hi, pad_l + cw, y_lo), fill=(26, 56, 48))

    # Grid lines
    for wpm in (0, 60, 120, 180, 240):
        if wpm > max_wpm:
            continue
        yy = pad_t + ch * (1.0 - wpm / max_wpm)
        d.line((pad_l, yy, pad_l + cw, yy), fill=(40, 49, 71), width=1)
        d.text((pad_l - 48, yy - 8), str(wpm), fill=(154, 166, 190), font=f_small)

    # Bars
    if buckets:
        bw = cw / len(buckets)
        for i, b in enumerate(buckets):
            x0 = pad_l + i * bw + 6
            x1 = max(x0 + 8, pad_l + (i + 1) * bw - 6)
            y_top = pad_t + ch * (1.0 - min(1.0, b["wpm"] / max_wpm))
            if b["wpm"] < 100:
                col = (255, 72, 92)     # slow / dead-air risk
            elif b["wpm"] <= 195:
                col = (46, 229, 157)    # strong retention pace
            else:
                col = (255, 230, 0)     # very fast / dense
            d.rounded_rectangle((x0, y_top, x1, pad_t + ch), radius=6, fill=col)
            d.text(((x0 + x1) / 2, pad_t + ch + 10), f"{b['start']:.0f}s", fill=(154, 166, 190), font=f_small, anchor="ma")
            d.text(((x0 + x1) / 2, max(pad_t + 2, y_top - 18)), f"{b['wpm']:.0f}", fill=(230, 237, 243), font=f_small, anchor="ma")

    # EDL pattern-interrupt markers
    if edl and total > 0:
        for ev in edl:
            tx = pad_l + min(1.0, max(0.0, float(ev.get("time", 0.0)) / total)) * cw
            d.line((tx, pad_t, tx, pad_t + ch), fill=(255, 230, 0), width=2)

    # Legend
    d.text((pad_l, H - 34), "■ Green: ideal (100–195 WPM)   ■ Red: dead-air / slow (<100 WPM)   ■ Yellow: rapid (>195 WPM)   |   Vertical lines: EDL cuts", fill=(154, 166, 190), font=f_small)
    Path(out_png).parent.mkdir(parents=True, exist_ok=True)
    img.save(out_png)
    return {"duration_sec": round(total, 2), "avg_wpm": avg_wpm, "buckets": buckets}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("words", help="words.json from yt-captions")
    ap.add_argument("--edl", help="optional edl.json pattern interrupts")
    ap.add_argument("--title", default="Retention & Pacing X-Ray")
    ap.add_argument("--out", default="pacing_chart.png")
    a = ap.parse_args()

    words = json.loads(Path(a.words).read_text(encoding="utf-8"))
    edl = json.loads(Path(a.edl).read_text(encoding="utf-8")) if a.edl and Path(a.edl).exists() else None
    meta = render_chart(words, a.out, edl, a.title)
    print(f"Saved {a.out} ({meta['duration_sec']}s, avg {meta['avg_wpm']} WPM)")


if __name__ == "__main__":
    main()
