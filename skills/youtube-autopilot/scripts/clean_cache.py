#!/usr/bin/env python3
"""Safely clean intermediate render caches (raw.mp4, tmp frames) without touching ready_to_upload/.

Defaults to --dry-run unless --apply is passed!

  python clean_cache.py my-short
  python clean_cache.py my-short --apply
"""
import argparse
from pathlib import Path

CACHE_NAMES = {"raw.mp4", "final_overlay.mp4", "01_cut.mp4", "02_vertical.mp4"}


def find_caches(project_dir):
    p = Path(project_dir)
    out = p / "out"
    hits = []
    if out.exists():
        for f in sorted(out.rglob("*")):
            if f.is_file() and (f.name in CACHE_NAMES or f.suffix.lower() == ".tmp"):
                hits.append(f)
    return hits


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("project")
    ap.add_argument("--apply", action="store_true", help="actually delete listed cache files")
    a = ap.parse_args()

    hits = find_caches(a.project)
    total = sum(f.stat().st_size for f in hits)
    for f in hits:
        print(f"  {'DELETE' if a.apply else 'DRY-RUN'}: {f} ({f.stat().st_size:,} bytes)")
        if a.apply:
            f.unlink(missing_ok=True)
    print(f"{'Deleted' if a.apply else 'Reclaimable'}: {len(hits)} file(s), {total:,} bytes")


if __name__ == "__main__":
    main()
