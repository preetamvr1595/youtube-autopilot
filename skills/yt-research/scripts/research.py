#!/usr/bin/env python3
"""Mine YouTube Autocomplete long-tail keywords and score topic angles (no API key needed).

  python research.py "youtube automation" --lang en --out research.json
"""
import argparse, json, urllib.parse, urllib.request
from pathlib import Path

MODIFIERS = ("", "for beginners", "hindi", "free", "without", "mistakes", "2026", "vs", "how to")
UA = {"User-Agent": "youtube-autopilot/0.2"}


def suggest(query, lang="en"):
    u = (f"https://suggestqueries.google.com/complete/search?client=youtube&ds=yt"
         f"&hl={urllib.parse.quote(lang)}&q={urllib.parse.quote(query)}")
    req = urllib.request.Request(u, headers=UA)
    with urllib.request.urlopen(req, timeout=10) as r:
        raw = r.read().decode("utf-8", errors="replace")
    start, end = raw.find("("), raw.rfind(")")
    if start == -1 or end == -1:
        return []
    data = json.loads(raw[start + 1:end])
    return [item[0] for item in data[1] if isinstance(item, list) and item]


def score_topic(term):
    words = term.lower().split()
    score = min(len(words), 6) * 2
    if any(k in words for k in ("how", "why", "best", "free", "without", "mistakes", "stop", "vs")):
        score += 4
    if any(ch.isdigit() for ch in term):
        score += 3
    return score


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("seed", help="seed topic or keyword")
    ap.add_argument("--lang", default="en")
    ap.add_argument("--out", default="research.json")
    ap.add_argument("--offline", action="store_true", help="skip network and generate local angle templates")
    a = ap.parse_args()

    found = []
    if not a.offline:
        for mod in MODIFIERS:
            q = f"{a.seed} {mod}".strip()
            try:
                for s in suggest(q, a.lang):
                    if s not in found:
                        found.append(s)
            except Exception:
                break
    if not found:
        found = [f"{a.seed} {m}".strip() for m in ("for beginners", "mistakes to avoid", "free step by step", "without paid tools")]

    ranked = sorted(
        ({"query": q, "score": score_topic(q), "words": len(q.split())} for q in found),
        key=lambda x: (-x["score"], -x["words"])
    )[:20]
    Path(a.out).write_text(json.dumps({"seed": a.seed, "lang": a.lang, "suggestions": ranked}, ensure_ascii=False, indent=2), encoding="utf-8")
    for item in ranked[:8]:
        print(f"[{item['score']:2d}] {item['query']}")
    print(f"Saved {len(ranked)} topics -> {a.out}")


if __name__ == "__main__":
    main()
