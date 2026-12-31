#!/usr/bin/env python3
"""Simulate how your thumbnail & title look inside a realistic YouTube dark/light Home Feed.

  python thumb_preview_feed.py thumb_1_bold.jpg --title "3 AI Habits That Save 10 Hours" --channel "Tech Bytes" --out feed_sim.png
"""
import argparse
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps


def _font(size, bold=False):
    cands = [
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for p in cands:
        if Path(p).exists():
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


def render_feed_sim(thumb_path, title, channel, out_png, duration="0:42", theme="dark"):
    bg = (15, 15, 15) if theme == "dark" else (255, 255, 255)
    fg = (241, 241, 241) if theme == "dark" else (15, 15, 15)
    muted = (170, 170, 170) if theme == "dark" else (96, 96, 96)
    card_bg = (39, 39, 39) if theme == "dark" else (228, 228, 228)

    W, H = 1280, 760
    sheet = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(sheet)
    d.text((36, 20), f"YouTube Home Feed Preview ({theme.title()} Mode) — Spot Your Thumbnail in 0.5 Seconds", fill=fg, font=_font(22, True))

    tw, th = 580, 326
    positions = [(36, 68), (660, 68), (36, 434), (660, 434)]
    labels = [
        (True, title, channel, "24K views • 2 hours ago"),
        (False, "How Creators Edit 5x Faster This Year", "Creator Lab", "118K views • 1 day ago"),
        (False, "I Tried Automating My Channel for 30 Days", "Studio Notes", "82K views • 3 days ago"),
        (False, "Stop Making This Thumbnail Mistake", "Growth Hub", "210K views • 1 week ago"),
    ]
    f_t = _font(18, True)
    f_m = _font(14)

    for (x, y), (is_user, t_txt, ch, meta) in zip(positions, labels):
        if is_user:
            tile = ImageOps.fit(Image.open(thumb_path).convert("RGB"), (tw, th), Image.LANCZOS)
            sheet.paste(tile, (x, y))
            d.rounded_rectangle((x - 4, y - 4, x + tw + 4, y + th + 4), radius=12, outline=(255, 230, 0), width=4)
        else:
            d.rounded_rectangle((x, y, x + tw, y + th), radius=10, fill=card_bg)
            d.text((x + tw // 2, y + th // 2), "COMPETITOR VIDEO", fill=muted, font=_font(20, True), anchor="mm")
        # Timestamp pill
        d.rounded_rectangle((x + tw - 66, y + th - 32, x + tw - 8, y + th - 8), radius=4, fill=(0, 0, 0))
        d.text((x + tw - 37, y + th - 20), duration, fill=(255, 255, 255), font=_font(12, True), anchor="mm")
        # Avatar + title truncation at 55 chars
        d.ellipse((x, y + th + 12, x + 36, y + th + 48), fill=(255, 46, 76) if is_user else (90, 96, 110))
        shown = t_txt if len(t_txt) <= 55 else t_txt[:52] + "..."
        d.text((x + 48, y + th + 12), shown, fill=fg, font=f_t)
        d.text((x + 48, y + th + 36), f"{ch}  •  {meta}", fill=muted, font=f_m)

    Path(out_png).parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_png)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("thumbnail")
    ap.add_argument("--title", required=True)
    ap.add_argument("--channel", default="Your Channel")
    ap.add_argument("--duration", default="0:42")
    ap.add_argument("--theme", choices=["dark", "light"], default="dark")
    ap.add_argument("--out", default="feed_preview.png")
    a = ap.parse_args()
    render_feed_sim(a.thumbnail, a.title, a.channel, a.out, a.duration, a.theme)
    print(f"Saved YouTube feed simulator ({a.theme}) -> {a.out}")


if __name__ == "__main__":
    main()
