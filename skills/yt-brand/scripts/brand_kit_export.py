#!/usr/bin/env python3
"""Export a channel brand.json into a shareable brand_kit.html + palette_swatch.png with WCAG contrast check.

  python brand_kit_export.py brand.json --out-dir brand_kit/
"""
import argparse
import html
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


def _hex_to_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def _rel_lum(rgb):
    def ch(c):
        x = c / 255.0
        return x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4
    return 0.2126 * ch(rgb[0]) + 0.7152 * ch(rgb[1]) + 0.0722 * ch(rgb[2])


def contrast_ratio(hex_a, hex_b):
    l1, l2 = sorted((_rel_lum(_hex_to_rgb(hex_a)), _rel_lum(_hex_to_rgb(hex_b))), reverse=True)
    return round((l1 + 0.05) / (l2 + 0.05), 2)


def export_kit(brand_data, out_dir):
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    name = brand_data.get("channel") or "My Channel"
    accent = brand_data.get("accent", "FFE600").lstrip("#")
    bg = "0B0D12"
    fg = "FFFFFF"
    cr_dark = contrast_ratio(accent, bg)
    cr_white = contrast_ratio(accent, fg)

    sw = Image.new("RGB", (900, 240), (19, 23, 34))
    d = ImageDraw.Draw(sw)
    try:
        f = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 22)
    except Exception:
        f = ImageFont.load_default()
    for i, (label, hx) in enumerate((("BG", bg), ("ACCENT", accent), ("TEXT", fg), ("ALERT", "FF2E4C"))):
        x0 = 24 + i * 216
        d.rounded_rectangle((x0, 24, x0 + 196, 168), radius=14, fill=_hex_to_rgb(hx), outline=(70, 82, 108), width=2)
        d.text((x0, 184), f"{label} #{hx.upper()}", fill=(240, 244, 248), font=f)
    sw.save(out / "palette_swatch.png")

    page = (
        f"<!DOCTYPE html><html><head><meta charset='utf-8'><title>{html.escape(name)} Brand Kit</title>"
        "<style>body{background:#0b0d12;color:#f3f5f9;font-family:sans-serif;padding:32px;max-width:860px;margin:auto}"
        ".card{background:#131722;border:1px solid #283147;border-radius:14px;padding:20px;margin:16px 0}</style></head><body>"
        f"<h1>{html.escape(name)} — Brand Kit</h1>"
        "<img src='palette_swatch.png' style='max-width:100%;border-radius:12px' />"
        f"<div class='card'><strong>WCAG Contrast:</strong> Accent vs Dark BG = <code>{cr_dark}:1</code> ({'AA Pass' if cr_dark >= 4.5 else 'Use outline/shadow'})"
        f" • Accent vs White = <code>{cr_white}:1</code></div>"
        f"<div class='card'><pre>{html.escape(json.dumps(brand_data, indent=2))}</pre></div></body></html>"
    )
    (out / "brand_kit.html").write_text(page, encoding="utf-8")
    return {"contrast_accent_vs_bg": cr_dark, "contrast_accent_vs_white": cr_white}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("brand_json")
    ap.add_argument("--out-dir", default="brand_kit")
    a = ap.parse_args()
    res = export_kit(json.loads(Path(a.brand_json).read_text(encoding="utf-8")), a.out_dir)
    print(f"Exported brand kit -> {a.out_dir}/ (contrast vs dark BG: {res['contrast_accent_vs_bg']}:1)")


if __name__ == "__main__":
    main()
