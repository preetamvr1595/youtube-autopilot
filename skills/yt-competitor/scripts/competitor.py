#!/usr/bin/env python3
"""Competitor YouTube outlier video & title-pattern gap analyzer (CSV/JSON, pure stdlib).

CSV columns: title,views[,duration_sec,channel]

  python competitor.py niche.csv --out report.json
"""
import argparse
import csv
import json
import re
import statistics
from pathlib import Path

STOP = {"the", "and", "for", "with", "that", "this", "from", "your", "how", "why", "you", "are", "was", "not", "all", "into", "more"}


def analyze_videos(rows):
    cleaned = []
    for r in rows:
        try:
            views = int(float(str(r.get("views", "0")).replace(",", "").strip()))
        except ValueError:
            views = 0
        try:
            dur = float(r.get("duration_sec") or 0)
        except ValueError:
            dur = 0.0
        cleaned.append({"title": str(r.get("title", "")).strip(), "views": views, "duration_sec": dur, "channel": str(r.get("channel", "")).strip()})

    if not cleaned:
        return {"video_count": 0, "median_views": 0, "outliers": [], "winning_tokens": [], "recommended_duration_sec": None}

    med = statistics.median(x["views"] for x in cleaned) or 1.0
    for x in cleaned:
        x["outlier_multiplier"] = round(x["views"] / med, 2)

    outliers = sorted([x for x in cleaned if x["outlier_multiplier"] >= 2.0], key=lambda x: -x["outlier_multiplier"])
    pool = outliers or sorted(cleaned, key=lambda x: -x["views"])[: max(1, len(cleaned) // 3)]
    tok_scores = {}
    for x in pool:
        for tok in set(re.findall(r"[a-zA-Z0-9]{3,}", x["title"].lower())):
            if tok not in STOP:
                tok_scores[tok] = tok_scores.get(tok, 0) + x["outlier_multiplier"]
    winning = [{"token": k, "score": round(v, 2)} for k, v in sorted(tok_scores.items(), key=lambda kv: -kv[1])[:12]]
    durs = [x["duration_sec"] for x in pool if x["duration_sec"] > 0]
    rec_dur = round(statistics.median(durs), 1) if durs else None
    has_num_pct = round(sum(1 for x in pool if re.search(r"\d", x["title"])) / len(pool) * 100, 1)

    return {
        "video_count": len(cleaned),
        "median_views": round(med, 1),
        "outliers_count": len(outliers),
        "outliers": outliers[:10],
        "winning_tokens": winning,
        "recommended_duration_sec": rec_dur,
        "outliers_with_numbers_pct": has_num_pct,
        "patterns": [
            f"Median channel views: {int(med):,}",
            f"{has_num_pct}% of top performers include a number in the title.",
            f"Top outlier keywords: {', '.join(w['token'] for w in winning[:5]) or 'n/a'}",
        ],
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("input", help="CSV or JSON list of competitor videos")
    ap.add_argument("--out", help="optional path to save JSON report")
    a = ap.parse_args()

    p = Path(a.input)
    if p.suffix.lower() == ".json":
        rows = json.loads(p.read_text(encoding="utf-8"))
    else:
        with open(p, newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
    rep = analyze_videos(rows)
    print(f"Analyzed {rep['video_count']} videos | median={rep['median_views']:,} | outliers={rep['outliers_count']}")
    for pat in rep["patterns"]:
        print("  •", pat)
    if a.out:
        Path(a.out).write_text(json.dumps(rep, indent=2), encoding="utf-8")
        print(f"Saved {a.out}")


if __name__ == "__main__":
    main()
