#!/usr/bin/env python3
"""Deduplicate & pack YouTube tags strictly inside YouTube Studio's 500-character limit.

  python tag_dedup.py "ai, AI tools, python, youtube shorts, python, ffmpeg" --out tags_clean.json
"""
import argparse
import json
import re
from pathlib import Path


def optimize_tags(raw_tags, max_chars=500):
    seen = set()
    kept, dropped = [], []
    total_len = 0
    for item in raw_tags:
        clean = re.sub(r"\s+", " ", item.replace("#", "")).strip()
        if not clean:
            continue
        key = clean.lower()
        if key in seen:
            dropped.append(clean)
            continue
        seen.add(key)
        cost = len(clean) + (2 if kept else 0)
        if total_len + cost <= max_chars:
            kept.append(clean)
            total_len += cost
        else:
            dropped.append(clean)
    return {"tags": kept, "tag_string": ", ".join(kept), "char_count": len(", ".join(kept)), "dropped": dropped}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("tags", help="comma-separated raw tags string")
    ap.add_argument("--max-chars", type=int, default=500)
    ap.add_argument("--out")
    a = ap.parse_args()

    res = optimize_tags(a.tags.split(","), a.max_chars)
    print(f"Packed {len(res['tags'])} tags ({res['char_count']}/{a.max_chars} chars, dropped {len(res['dropped'])})")
    print(res["tag_string"])
    if a.out:
        Path(a.out).write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
