#!/usr/bin/env python3
"""Extract the sharpest, best-exposed candidate thumbnail frames from any video (pure Pillow + FFmpeg).

  python thumbnail_strip.py video.mp4 --out-dir best_frames/ --top 5
"""
import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageOps, ImageStat


def score_frame(path):
    im = Image.open(path).convert("L")
    edges = im.filter(ImageFilter.FIND_EDGES)
    sharpness = ImageStat.Stat(edges).var[0]
    mean_b = ImageStat.Stat(im).mean[0]
    contrast = ImageStat.Stat(im).stddev[0]
    # Penalize overly dark (<45) or blown-out (>215) frames
    exposure_pen = 0.55 if (mean_b < 45 or mean_b > 215) else 1.0
    return round((sharpness * 0.7 + contrast * 1.4) * exposure_pen, 2)


def extract_best_frames(video, out_dir, samples=12, top=5):
    pr = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(video)],
        capture_output=True, text=True,
    )
    try:
        dur = float(pr.stdout.strip())
    except Exception:
        sys.exit(f"ffprobe failed on {video}")

    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    scored = []
    with tempfile.TemporaryDirectory() as td:
        for i in range(samples):
            ts = round(dur * (i + 0.5) / samples, 2)
            fp = Path(td) / f"cand_{i:02d}.jpg"
            subprocess.run(
                ["ffmpeg", "-y", "-loglevel", "error", "-ss", str(ts), "-i", str(video), "-frames:v", "1", str(fp)],
                check=False,
            )
            if fp.exists():
                scored.append((score_frame(fp), ts, fp))
        scored.sort(key=lambda x: -x[0])
        chosen = []
        for rank, (sc, ts, fp) in enumerate(scored[:top], 1):
            dest = out / f"frame_{rank:02d}_{int(ts)}s.jpg"
            Image.open(fp).convert("RGB").save(dest, quality=92)
            chosen.append({"rank": rank, "file": dest.name, "time_sec": ts, "score": sc})

    if chosen:
        tw, th = 320, 180
        strip = Image.new("RGB", (tw * len(chosen), th + 32), (14, 17, 24))
        d = ImageDraw.Draw(strip)
        for idx, item in enumerate(chosen):
            tile = ImageOps.fit(Image.open(out / item["file"]).convert("RGB"), (tw - 6, th - 6), Image.LANCZOS)
            strip.paste(tile, (idx * tw + 3, 3))
            d.text((idx * tw + 10, th + 8), f"#{item['rank']} {item['time_sec']}s (score {item['score']})", fill=(255, 230, 0))
        strip.save(out / "candidates_strip.jpg")
    (out / "frames_report.json").write_text(json.dumps(chosen, indent=2), encoding="utf-8")
    return chosen


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("--out-dir", default="best_frames")
    ap.add_argument("--samples", type=int, default=12)
    ap.add_argument("--top", type=int, default=5)
    a = ap.parse_args()
    res = extract_best_frames(a.video, a.out_dir, a.samples, a.top)
    print(f"Saved top {len(res)} crisp frames + candidates_strip.jpg -> {a.out_dir}/")


if __name__ == "__main__":
    main()
