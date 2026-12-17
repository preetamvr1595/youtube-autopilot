#!/usr/bin/env python3
"""Create cross-platform social copy (Shorts, Reels, LinkedIn, X) and a UI safe-zone preview image.

  python repurpose.py video.mp4 --title "3 Study Tips" --out-dir crosspost/
"""
import argparse, subprocess
from pathlib import Path
from PIL import Image, ImageDraw


def make_safezone_preview(video, out_png):
    raw = out_png.with_suffix(".raw.png")
    r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "1.5", "-i", str(video), "-frames:v", "1", str(raw)])
    if r.returncode != 0 or not raw.exists():
        return False
    im = Image.open(raw).convert("RGBA")
    W, H = im.size
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    # Highlight right-side engagement buttons + bottom description overlay zone on 9:16 feeds
    d.rectangle((int(W * 0.82), int(H * 0.45), W, int(H * 0.88)), fill=(255, 60, 60, 75), outline=(255, 80, 80, 220), width=3)
    d.rectangle((0, int(H * 0.80), W, H), fill=(255, 60, 60, 75), outline=(255, 80, 80, 220), width=3)
    Image.alpha_composite(im, ov).convert("RGB").save(out_png)
    raw.unlink(missing_ok=True)
    return True


def export_square(video, out_mp4):
    """Render a 1080x1080 square clip suited for LinkedIn/Instagram feed carousels."""
    r = subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error", "-i", str(video),
        "-vf", "scale=1080:1080:force_original_aspect_ratio=increase,crop=1080:1080,setsar=1",
        "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-c:a", "aac", "-b:a", "192k", str(out_mp4),
    ])
    return r.returncode == 0 and Path(out_mp4).exists()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("--title", required=True)
    ap.add_argument("--link", default="")
    ap.add_argument("--out-dir", default="crosspost")
    ap.add_argument("--export-square", action="store_true", help="also render 1080x1080 1:1 MP4 for LinkedIn/Feed posts")
    a = ap.parse_args()

    out = Path(a.out_dir); out.mkdir(parents=True, exist_ok=True)
    posts = (
        f"# Cross-Platform Posts: {a.title}\n\n"
        f"## YouTube Shorts\n{a.title} #shorts\n\n{a.link}\n\n"
        f"## Instagram Reels\n{a.title} — save this for later! #reels #ai #productivity\n\n"
        f"## LinkedIn (put link in first comment)\nQuick demo: {a.title}.\n\nFirst comment: {a.link}\n\n"
        f"## Dev.to / Community Post\n### {a.title}\nBuilt with Python + FFmpeg + Whisper.\n\nLink: {a.link}\n\n"
        f"## X / Twitter\n{a.title}\n\n{a.link}\n"
    )
    (out / "posts.md").write_text(posts, encoding="utf-8")
    sz = out / "safezone_preview.png"
    ok = make_safezone_preview(a.video, sz)
    sq_ok = export_square(a.video, out / "square_1080x1080.mp4") if a.export_square else False
    print(f"Saved {out / 'posts.md'}" + (f" + {sz}" if ok else "") + (f" + square_1080x1080.mp4" if sq_ok else ""))


if __name__ == "__main__":
    main()
