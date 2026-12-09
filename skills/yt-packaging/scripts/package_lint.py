#!/usr/bin/env python3
"""Lint YouTube title + thumbnail pairing for truncation, word count, overlap, and mobile legibility.

  python package_lint.py --title "3 Study Tips That Work" --thumb-text "STOP REREADING" --thumb-image thumb_1_bold.jpg
"""
import argparse, json, re
from pathlib import Path
from PIL import Image

STOP = {"the", "a", "an", "to", "for", "of", "in", "on", "and", "or", "is", "that", "this", "with", "your"}


def tokens(s):
    return {w for w in re.findall(r"[a-z0-9]+", s.lower()) if w not in STOP}


def lint(title, thumb_text, thumb_image=None, preview_out=None):
    issues = []
    score = 100
    if len(title) > 55:
        score -= 20
        issues.append(f"Title is {len(title)} chars (>55 risks mobile truncation).")
    tw = thumb_text.split()
    if len(tw) > 4:
        score -= 20
        issues.append(f"Thumbnail text has {len(tw)} words (keep <= 4 big words).")

    t_set, th_set = tokens(title), tokens(thumb_text)
    overlap = sorted(t_set & th_set)
    ratio = len(overlap) / max(1, len(th_set))
    if ratio >= 0.5 and th_set:
        score -= 25
        issues.append(f"Thumbnail repeats title keywords ({', '.join(overlap)}); create a curiosity gap instead.")

    if thumb_image and Path(thumb_image).exists():
        im = Image.open(thumb_image)
        if im.size != (1280, 720):
            score -= 10
            issues.append(f"Thumbnail size is {im.size[0]}x{im.size[1]} (expected 1280x720).")
        if Path(thumb_image).stat().st_size >= 2_000_000:
            score -= 20
            issues.append("Thumbnail exceeds YouTube's 2 MB limit.")
        if preview_out:
            im.resize((320, 180), Image.LANCZOS).save(preview_out, "JPEG", quality=85)

    return {"score": max(0, score), "title_len": len(title), "thumb_words": len(tw), "overlap": overlap, "issues": issues}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--title", required=True)
    ap.add_argument("--thumb-text", required=True)
    ap.add_argument("--thumb-image")
    ap.add_argument("--preview-out")
    ap.add_argument("--out")
    a = ap.parse_args()

    res = lint(a.title, a.thumb_text, a.thumb_image, a.preview_out)
    if a.out:
        Path(a.out).write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(f"Packaging score: {res['score']}/100 (title {res['title_len']} chars, thumb {res['thumb_words']} words)")
    for i in res["issues"]:
        print(" !", i)
    if not res["issues"]:
        print(" ✓ Title & thumbnail complement each other cleanly.")


if __name__ == "__main__":
    main()
