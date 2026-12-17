#!/usr/bin/env python3
"""Rescale shots.json cue durations proportionally to match real voiceover length.

  python rescale_shots.py shots.json --audio voice.mp3 --out shots.json
  python rescale_shots.py shots.json --target-sec 31.5 --out shots_synced.json
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path


def probe_duration(media_path):
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(media_path)],
        capture_output=True, text=True,
    )
    if r.returncode != 0 or not r.stdout.strip():
        sys.exit(f"ffprobe failed to read duration from {media_path}")
    return float(r.stdout.strip())


def rescale_shots(shots, target_sec):
    """Return rescaled copy of shot entries totaling target_sec with rounded start/end fields."""
    if not shots:
        return []
    total = sum(max(0.1, float(s.get("duration", 0))) for s in shots) or 1.0
    factor = float(target_sec) / total
    out = []
    cursor = 0.0
    for idx, item in enumerate(shots):
        row = dict(item)
        if idx == len(shots) - 1:
            dur = round(max(0.2, target_sec - cursor), 3)
        else:
            dur = round(max(0.2, float(item.get("duration", 1.0)) * factor), 3)
        row["duration"] = dur
        row["start"] = round(cursor, 3)
        cursor += dur
        row["end"] = round(cursor, 3)
        out.append(row)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("shots", help="input shots.json")
    ap.add_argument("--audio", help="voice audio/video file to measure via ffprobe")
    ap.add_argument("--target-sec", type=float, help="explicit target duration in seconds")
    ap.add_argument("--out", help="destination path (defaults to overwriting shots.json)")
    a = ap.parse_args()

    if a.target_sec is None and not a.audio:
        ap.error("provide either --audio voice.mp3 or --target-sec SECONDS")

    target = a.target_sec if a.target_sec is not None else probe_duration(a.audio)
    shots = json.loads(Path(a.shots).read_text(encoding="utf-8"))
    scaled = rescale_shots(shots, target)
    dest = Path(a.out or a.shots)
    dest.write_text(json.dumps(scaled, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Rescaled {len(scaled)} shots to {target:.2f}s -> {dest}")


if __name__ == "__main__":
    main()
