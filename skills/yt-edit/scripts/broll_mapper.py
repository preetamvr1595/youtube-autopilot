#!/usr/bin/env python3
"""Auto-match narration sentences from script.txt against local media filenames in assets/ -> shots.json.

  python broll_mapper.py script.txt assets/ --duration 30 --out shots.json
"""
import argparse
import json
import re
from pathlib import Path

MEDIA_EXT = {".jpg", ".jpeg", ".png", ".webp", ".mp4", ".mov", ".mkv", ".webm"}
STOP = {"the", "and", "for", "with", "that", "this", "your", "from", "into", "then", "will", "you", "are"}


def _tokens(text):
    return {t for t in re.findall(r"[a-zA-Z0-9]{3,}", text.lower()) if t not in STOP}


def map_script_to_assets(script_text, assets_dir, total_sec=30.0):
    files = sorted(p for p in Path(assets_dir).iterdir() if p.is_file() and p.suffix.lower() in MEDIA_EXT)
    if not files:
        raise ValueError(f"No media files found in {assets_dir}")
    beats = [b.strip() for b in re.split(r"(?<=[.?!।])\s+|\n+", script_text.strip()) if b.strip()]
    if not beats:
        beats = ["Opening beat"]

    asset_tokens = [(f, _tokens(f.stem.replace("_", " ").replace("-", " "))) for f in files]
    word_counts = [max(1, len(b.split())) for b in beats]
    sum_w = sum(word_counts)
    shots, prev_file, cursor = [], None, 0.0

    for idx, (beat, wc) in enumerate(zip(beats, word_counts)):
        bt = _tokens(beat)
        best = None
        best_score = -1.0
        for fi, (fp, ft) in enumerate(asset_tokens):
            score = len(bt & ft) * 10.0 - (5.0 if fp == prev_file and len(files) > 1 else 0.0)
            # Round-robin tie-breaker
            if (fi == idx % len(files)):
                score += 0.5
            if score > best_score:
                best_score = score
                best = fp
        prev_file = best
        dur = round(max(1.0, total_sec - cursor), 3) if idx == len(beats) - 1 else round(max(0.8, total_sec * wc / sum_w), 3)
        shots.append({
            "file": f"{Path(assets_dir).name}/{best.name}",
            "duration": dur,
            "start": round(cursor, 3),
            "end": round(cursor + dur, 3),
            "text": beat,
            "match_score": round(max(0.0, best_score), 2),
        })
        cursor += dur
    return shots


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("script")
    ap.add_argument("assets_dir")
    ap.add_argument("--duration", type=float, default=30.0)
    ap.add_argument("--out", default="shots.json")
    a = ap.parse_args()

    shots = map_script_to_assets(Path(a.script).read_text(encoding="utf-8"), a.assets_dir, a.duration)
    Path(a.out).write_text(json.dumps(shots, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Mapped {len(shots)} beats -> {a.out}")


if __name__ == "__main__":
    main()
