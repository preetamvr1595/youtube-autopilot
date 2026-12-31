#!/usr/bin/env python3
"""Deterministic click-psychology YouTube title scorer (0-100) for mobile & search CTR.

  python title_scorer.py "3 AI Habits That Save 10 Hours a Week"
  python title_scorer.py --file titles.txt --out scores.json
"""
import argparse
import json
import re
from pathlib import Path

POWER_WORDS = {"stop", "never", "secret", "free", "proven", "ultimate", "mistake", "save", "fast", "hack", "simple", "easy", "best", "truth", "actually"}


def score_title(title):
    t = title.strip()
    n = len(t)
    score = 50
    notes = []

    if 28 <= n <= 55:
        score += 20
    elif n <= 65:
        score += 8
    else:
        score -= 18
        notes.append(f"Too long ({n} chars) — may truncate on mobile (>55 chars).")

    if re.search(r"\d+", t):
        score += 12
    else:
        notes.append("Consider adding a specific number (e.g., 3 steps, 30s, 10x).")

    low = {w.lower() for w in re.findall(r"[A-Za-z]+", t)}
    pw = sorted(low & POWER_WORDS)
    if pw:
        score += min(15, 6 * len(pw))
    else:
        notes.append("No curiosity/power word detected.")

    if "?" in t or ":" in t or "(" in t:
        score += 6

    caps_words = [w for w in t.split() if len(w) >= 4 and w.isupper()]
    if len(caps_words) > 2:
        score -= 12
        notes.append("Too many ALL-CAPS words (reads spammy).")

    score = max(0, min(100, score))
    return {"title": t, "chars": n, "score": score, "power_words": pw, "notes": notes or ["Strong CTR structure."]}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("title", nargs="?")
    ap.add_argument("--file", help="text file with one title per line")
    ap.add_argument("--out")
    a = ap.parse_args()

    titles = [a.title] if a.title else (
        [l.strip() for l in Path(a.file).read_text(encoding="utf-8").splitlines() if l.strip()] if a.file else []
    )
    if not titles:
        ap.error("provide a title string or --file titles.txt")
    results = sorted([score_title(t) for t in titles], key=lambda x: -x["score"])
    for r in results:
        print(f"[{r['score']:3d}/100] ({r['chars']:2d}ch) {r['title']}")
    if a.out:
        Path(a.out).write_text(json.dumps(results, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
