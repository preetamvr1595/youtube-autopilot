#!/usr/bin/env python3
"""Build a visual filmstrip contact-sheet storyboard (storyboard.png + storyboard.html) for a project.

  python storyboard.py my-short --out-dir my-short/out
"""
import argparse
import html
import json
import textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps

IMG_EXT = {".jpg", ".jpeg", ".png", ".webp"}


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


def collect_scenes(proj):
    p = Path(proj)
    assets_dir = p / "assets"
    imgs = sorted(f for f in assets_dir.iterdir() if f.suffix.lower() in IMG_EXT) if assets_dir.exists() else []
    if (p / "shots.json").exists():
        raw = json.loads((p / "shots.json").read_text(encoding="utf-8"))
        scenes = []
        t = 0.0
        for i, s in enumerate(raw):
            dur = float(s.get("duration", 4.0))
            img_p = p / s["file"] if s.get("file") and (p / s["file"]).exists() else (imgs[i % len(imgs)] if imgs else None)
            scenes.append({
                "index": i + 1,
                "start": round(t, 1),
                "end": round(t + dur, 1),
                "text": s.get("text") or s.get("visual") or s.get("narration") or "",
                "image": img_p,
            })
            t += dur
        return scenes

    script = (p / "script.txt").read_text(encoding="utf-8") if (p / "script.txt").exists() else ""
    parts = [s.strip() for s in script.replace("\n", " ").split(".") if s.strip()]
    if not parts:
        parts = ["Scene 1"]
    scenes = []
    for i, line in enumerate(parts[:12]):
        scenes.append({
            "index": i + 1,
            "start": round(i * 4.0, 1),
            "end": round((i + 1) * 4.0, 1),
            "text": line,
            "image": imgs[i % len(imgs)] if imgs else None,
        })
    return scenes


def build_storyboard(proj, out_dir):
    p, out = Path(proj), Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    scenes = collect_scenes(p)
    cols = min(3, max(1, len(scenes)))
    rows = (len(scenes) + cols - 1) // cols
    tw, th = 380, 260
    pad = 24
    W = cols * (tw + pad) + pad
    H = 96 + rows * (th + pad) + pad
    sheet = Image.new("RGB", (W, H), (11, 13, 18))
    d = ImageDraw.Draw(sheet)
    d.text((pad, 24), f"Storyboard — {p.name} ({len(scenes)} scenes)", fill=(243, 245, 249), font=_font(28, True))
    d.text((pad, 60), "Review pacing, visual variety, and hook clarity before rendering.", fill=(154, 166, 190), font=_font(16))

    html_cards = []
    f_cap = _font(14)
    f_idx = _font(15, True)
    for i, sc in enumerate(scenes):
        r, c = divmod(i, cols)
        x = pad + c * (tw + pad)
        y = 96 + r * (th + pad)
        d.rounded_rectangle((x, y, x + tw, y + th), radius=12, fill=(19, 23, 34), outline=(40, 49, 71), width=2)
        if sc["image"] and Path(sc["image"]).exists():
            tile = ImageOps.fit(Image.open(sc["image"]).convert("RGB"), (tw - 16, 152), Image.LANCZOS)
            sheet.paste(tile, (x + 8, y + 8))
        else:
            d.rounded_rectangle((x + 8, y + 8, x + tw - 8, y + 160), radius=8, fill=(28, 35, 52))
            d.text((x + tw // 2, y + 84), f"SCENE {sc['index']}", fill=(154, 166, 190), font=_font(20, True), anchor="mm")
        d.text((x + 14, y + 170), f"#{sc['index']}  •  {sc['start']:.1f}s – {sc['end']:.1f}s", fill=(255, 230, 0), font=f_idx)
        wrapped = "\n".join(textwrap.wrap(sc["text"] or "(no narration note)", width=42)[:3])
        d.multiline_text((x + 14, y + 194), wrapped, fill=(230, 237, 243), font=f_cap)
        html_cards.append(
            f'<div class="card"><h3>Scene #{sc["index"]} ({sc["start"]:.1f}s–{sc["end"]:.1f}s)</h3>'
            f'<p>{html.escape(sc["text"])}</p></div>'
        )

    png_p = out / "storyboard.png"
    sheet.save(png_p)
    html_p = out / "storyboard.html"
    html_p.write_text(
        "<!DOCTYPE html><html><head><meta charset='utf-8'><title>Storyboard</title>"
        "<style>body{background:#0b0d12;color:#f3f5f9;font-family:sans-serif;padding:24px}"
        ".grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:14px}"
        ".card{background:#131722;border:1px solid #283147;border-radius:10px;padding:14px}</style></head>"
        f"<body><h1>Storyboard — {html.escape(p.name)}</h1>"
        "<img src='storyboard.png' style='max-width:100%;border-radius:12px;margin-bottom:20px' />"
        f"<div class='grid'>{''.join(html_cards)}</div></body></html>",
        encoding="utf-8",
    )
    return png_p, html_p


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("project", help="project folder")
    ap.add_argument("--out-dir", help="output directory (default: <project>/out)")
    a = ap.parse_args()
    out_dir = a.out_dir or str(Path(a.project) / "out")
    png_p, html_p = build_storyboard(a.project, out_dir)
    print(f"Saved {png_p} + {html_p}")


if __name__ == "__main__":
    main()
