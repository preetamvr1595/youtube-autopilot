#!/usr/bin/env python3
"""Batch Faceless Channel Factory: scaffold & build a whole week of YouTube videos from CSV/JSON.

CSV columns: title,script[,format,lang,mood,caption_style,slug]

  python batch.py topics.csv --out-root batch_out/ [--dry-run]
"""
import argparse
import csv
import json
import re
import subprocess
import sys
from pathlib import Path

SK = Path(__file__).resolve().parents[2]
AUTOPILOT = Path(__file__).resolve().parent / "autopilot.py"
COMPOSER = SK / "yt-music-sfx" / "scripts" / "compose_music.py"


def _slug(text):
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return s[:40] or "video"


def load_rows(path):
    p = Path(path)
    if p.suffix.lower() == ".json":
        return json.loads(p.read_text(encoding="utf-8"))
    with open(p, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("manifest", help="topics.csv or topics.json")
    ap.add_argument("--out-root", default="batch_projects")
    ap.add_argument("--dry-run", action="store_true", help="scaffold folders & config without rendering videos")
    ap.add_argument("--sfx", action="store_true", help="add offline CC0 transition SFX cues during build")
    a = ap.parse_args()

    rows = load_rows(a.manifest)
    out_root = Path(a.out_root)
    out_root.mkdir(parents=True, exist_ok=True)
    summary = []

    for i, row in enumerate(rows, 1):
        title = (row.get("title") or f"Video {i}").strip()
        slug = (row.get("slug") or _slug(title)).strip()
        fmt = (row.get("format") or "shorts").strip().lower()
        lang = (row.get("lang") or "en").strip().lower()
        mood = (row.get("mood") or "lofi").strip().lower()
        style = (row.get("caption_style") or ("pill" if fmt == "shorts" else "classic")).strip().lower()
        script = (row.get("script") or title).strip()

        proj = out_root / slug
        (proj / "assets").mkdir(parents=True, exist_ok=True)
        (proj / "script.txt").write_text(script + "\n", encoding="utf-8")
        cfg = {
            "title": title,
            "format": fmt,
            "lang": lang,
            "caption_style": style,
            "voice_engine": "auto",
            "voice": None,
            "accent": "FFE600",
            "ambient": False,
            "music_mood": mood,
            "stages_done": [],
        }
        (proj / "project.json").write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")

        status = "scaffolded"
        if not a.dry_run:
            if COMPOSER.exists() and not any((proj / "assets").glob("music_*")):
                subprocess.run(
                    [sys.executable, str(COMPOSER), "--mood", mood, "--dur", "35", "--out", str(proj / "assets" / f"music_{mood}.wav")],
                    check=False,
                )
            cmd = [sys.executable, str(AUTOPILOT), "build", str(proj), "--resume"]
            if a.sfx:
                cmd.append("--sfx")
            rc = subprocess.call(cmd)
            status = "built" if rc == 0 else "failed"

        summary.append({"index": i, "slug": slug, "title": title, "format": fmt, "lang": lang, "mood": mood, "status": status})
        print(f"[{i}/{len(rows)}] {slug} -> {status}")

    rep = out_root / "batch_summary.json"
    rep.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Batch complete ({len(summary)} items) -> {rep}")


if __name__ == "__main__":
    main()
