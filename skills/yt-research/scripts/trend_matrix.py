#!/usr/bin/env python3
"""Score topic ideas into a 2x2 Effort-vs-Impact matrix (JSON + visual PNG chart).

  python trend_matrix.py topics.json --out-dir matrix/
"""
import argparse
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


def classify_topics(items):
    scored = []
    for it in items:
        demand = max(1, min(10, float(it.get("demand", 6))))
        effort = max(1, min(10, float(it.get("effort", 5))))
        if demand >= 6 and effort <= 5:
            quad = "QUICK_WIN"
        elif demand >= 6 and effort > 5:
            quad = "BIG_BET"
        elif demand < 6 and effort <= 5:
            quad = "FILL_IN"
        else:
            quad = "SKIP"
        scored.append({
            "topic": it["topic"],
            "demand": demand,
            "effort": effort,
            "priority_score": round(demand * 1.4 - effort * 0.6, 2),
            "quadrant": quad,
        })
    return sorted(scored, key=lambda x: -x["priority_score"])


def render_matrix_png(rows, out_png):
    W, H = 960, 680
    img = Image.new("RGB", (W, H), (11, 13, 18))
    d = ImageDraw.Draw(img)
    try:
        f_t = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 24)
        f_s = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 14)
    except Exception:
        f_t = f_s = ImageFont.load_default()
    pl, pr, pt, pb = 72, 40, 82, 68
    cw, ch = W - pl - pr, H - pt - pb
    mx, my = pl + cw // 2, pt + ch // 2

    d.text((pl, 24), "Effort vs. Demand Topic Matrix", fill=(243, 245, 249), font=f_t)
    d.rectangle((pl, pt, mx, my), fill=(20, 48, 38))
    d.rectangle((mx, pt, pl + cw, my), fill=(36, 40, 22))
    d.rectangle((pl, my, mx, pt + ch), fill=(24, 30, 46))
    d.rectangle((mx, my, pl + cw, pt + ch), fill=(48, 22, 28))
    d.text((pl + 12, pt + 10), "QUICK WINS", fill=(46, 229, 157), font=f_s)
    d.text((mx + 12, pt + 10), "BIG BETS", fill=(255, 230, 0), font=f_s)
    d.text((pl + 12, my + 10), "FILL-INS", fill=(154, 166, 190), font=f_s)
    d.text((mx + 12, my + 10), "SKIP", fill=(255, 80, 96), font=f_s)
    d.text((pl + cw // 2, H - 34), "Effort (Low -> High)", fill=(154, 166, 190), font=f_s, anchor="ma")

    for r in rows:
        px = int(pl + (r["effort"] - 0.5) / 10.0 * cw)
        py = int(pt + (1.0 - (r["demand"] - 0.5) / 10.0) * ch)
        col = {"QUICK_WIN": (46, 229, 157), "BIG_BET": (255, 230, 0), "FILL_IN": (120, 170, 255), "SKIP": (255, 80, 96)}[r["quadrant"]]
        d.ellipse((px - 8, py - 8, px + 8, py + 8), fill=col)
        d.text((px + 12, py - 8), r["topic"][:26], fill=(240, 244, 248), font=f_s)

    Path(out_png).parent.mkdir(parents=True, exist_ok=True)
    img.save(out_png)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("topics_json", help="JSON list of {topic, demand(1-10), effort(1-10)}")
    ap.add_argument("--out-dir", default="matrix")
    a = ap.parse_args()

    rows = classify_topics(json.loads(Path(a.topics_json).read_text(encoding="utf-8")))
    out = Path(a.out_dir); out.mkdir(parents=True, exist_ok=True)
    (out / "trend_matrix.json").write_text(json.dumps(rows, indent=2), encoding="utf-8")
    render_matrix_png(rows, out / "trend_matrix.png")
    print(f"Scored {len(rows)} topics -> {out}/trend_matrix.json + trend_matrix.png")


if __name__ == "__main__":
    main()
