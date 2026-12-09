#!/usr/bin/env python3
"""Score the opening hook of a script and generate structured hook angle templates.

  python hooks.py script.txt --format shorts --out hooks.json
  python hooks.py --text "Stop wasting hours editing Shorts." --format shorts
"""
import argparse, json, re
from pathlib import Path

CLICHE = re.compile(r"\b(hi guys|hey everyone|welcome back|in today'?s video|before we start|don'?t forget to subscribe)\b", re.I)
TRIGGERS = re.compile(r"\b(stop|never|secret|mistake|nobody|actually|why|how|free|hours?|minutes?|seconds?|percent|%|\d+)\b", re.I)


def analyze_hook(text, fmt="shorts"):
    sents = [s.strip() for s in re.split(r"(?<=[.?!।])\s+", text.strip()) if s.strip()]
    opening = " ".join(sents[:2]) if fmt == "long" and len(sents) > 1 else (sents[0] if sents else text.strip())
    words = opening.split()
    max_w = 14 if fmt == "shorts" else 42
    score = 50
    notes = []

    if CLICHE.search(opening):
        score -= 30
        notes.append("Remove greeting/filler intro ('hi guys' / 'welcome back') — start with the payoff.")
    if len(words) <= max_w and len(words) >= 4:
        score += 15
    elif len(words) > max_w:
        score -= 15
        notes.append(f"Opening is {len(words)} words; trim under {max_w} words for faster pacing.")
    hits = TRIGGERS.findall(opening)
    score += min(25, len(hits) * 8)
    if "?" in opening:
        score += 10
    if not hits and "?" not in opening:
        notes.append("Add a concrete number, question, or contrarian claim to raise curiosity.")

    score = max(0, min(100, score))
    return {
        "opening": opening,
        "word_count": len(words),
        "est_seconds": round(len(words) / 2.5, 1),
        "score": score,
        "triggers_found": sorted(set(h.lower() for h in hits)),
        "suggestions": notes or ["Strong opening — fast, concrete, and free of filler."],
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("script", nargs="?")
    ap.add_argument("--text", help="inline hook text")
    ap.add_argument("--format", choices=["shorts", "long"], default="shorts")
    ap.add_argument("--out")
    a = ap.parse_args()

    txt = a.text or (Path(a.script).read_text(encoding="utf-8") if a.script else "")
    if not txt.strip():
        ap.error("provide script.txt or --text")
    res = analyze_hook(txt, a.format)
    if a.out:
        Path(a.out).write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Hook score: {res['score']}/100 ({res['word_count']} words, ~{res['est_seconds']}s)")
    for s in res["suggestions"]:
        print(" -", s)


if __name__ == "__main__":
    main()
