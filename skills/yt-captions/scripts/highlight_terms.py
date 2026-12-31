#!/usr/bin/env python3
"""Auto-extract high-impact emphasis words from script.txt or words.json to feed captions.py --keywords.

  python highlight_terms.py --script script.txt [--top 10]
  python highlight_terms.py --words words.json --out keywords.txt
"""
import argparse
import json
import re
from pathlib import Path

POWER = {
    "stop", "never", "secret", "free", "fast", "mistake", "hours", "minutes", "seconds",
    "hack", "proven", "viral", "save", "growth", "money", "focus", "brain", "habit", "habits",
    "ai", "python", "ffmpeg", "whisper", "shorts", "youtube", "tips", "rule", "best", "first",
}
STOP = {
    "the", "and", "for", "with", "that", "this", "from", "your", "have", "will", "just", "they",
    "what", "when", "about", "there", "their", "them", "these", "into", "more", "most", "here",
    "only", "also", "very", "some", "then", "than", "make", "like", "been", "were", "your",
}


def extract_emphasis_words(text, top=10):
    scores = {}
    for raw in re.findall(r"[A-Za-z0-9\u0900-\u097f]+", text):
        tok = raw.lower()
        if tok in STOP or len(tok) < 3:
            continue
        sc = scores.get(tok, 0.0) + 1.0
        if tok in POWER:
            sc += 4.0
        if tok.isdigit() or re.search(r"\d", tok):
            sc += 3.0
        if len(tok) >= 8:
            sc += 0.8
        scores[tok] = sc
    return [k for k, _ in sorted(scores.items(), key=lambda kv: (-kv[1], kv[0]))[:top]]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--script")
    ap.add_argument("--words")
    ap.add_argument("--top", type=int, default=10)
    ap.add_argument("--out")
    a = ap.parse_args()

    txt = ""
    if a.words and Path(a.words).exists():
        txt = " ".join(w["word"] for w in json.loads(Path(a.words).read_text(encoding="utf-8")))
    elif a.script and Path(a.script).exists():
        txt = Path(a.script).read_text(encoding="utf-8")
    else:
        ap.error("provide --script or --words")

    kws = extract_emphasis_words(txt, a.top)
    csv_out = ",".join(kws)
    if a.out:
        Path(a.out).write_text(csv_out + "\n", encoding="utf-8")
    print(csv_out)


if __name__ == "__main__":
    main()
