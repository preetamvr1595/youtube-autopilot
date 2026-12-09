#!/usr/bin/env python3
"""Audit retention drop-offs (YouTube CSV) or speaking-pace/dead-air risks (words.json).

  python retention.py --words words.json --out report.json
  python retention.py --csv retention.csv --out report.json
"""
import argparse, csv, json
from pathlib import Path


def audit_words(words, bucket=15.0):
    if not words:
        return {"buckets": [], "warnings": ["No words found."]}
    total = words[-1]["end"]
    buckets, t = [], 0.0
    while t < total:
        seg = [w for w in words if t <= w["start"] < t + bucket]
        wpm = round(len(seg) / (bucket / 60.0), 1)
        gaps = sum(1 for a, b in zip(seg, seg[1:]) if b["start"] - a["end"] > 0.7)
        buckets.append({"start": round(t, 1), "end": round(min(total, t + bucket), 1), "wpm": wpm, "long_gaps": gaps})
        t += bucket
    warnings = []
    for b in buckets:
        if b["wpm"] < 105:
            warnings.append(f"Slow pace ({b['wpm']} WPM) at {b['start']}-{b['end']}s — tighten cuts or speed up.")
        if b["long_gaps"] > 0:
            warnings.append(f"{b['long_gaps']} long pause(s) >0.7s at {b['start']}-{b['end']}s — run silence_cut.py.")
    return {"duration": round(total, 1), "buckets": buckets, "warnings": warnings}


def audit_csv(csv_path):
    rows = []
    with open(csv_path, encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            vals = list(row.values())
            if len(vals) >= 2:
                try:
                    rows.append((vals[0], float(str(vals[1]).rstrip("%"))))
                except ValueError:
                    pass
    drops = []
    for (t1, r1), (t2, r2) in zip(rows, rows[1:]):
        if r1 - r2 >= 8.0:
            drops.append({"from": t1, "to": t2, "drop_pct": round(r1 - r2, 1)})
    return {"points": len(rows), "steep_drops": drops}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--words", help="words.json from yt-captions")
    ap.add_argument("--csv", help="YouTube Studio retention CSV export")
    ap.add_argument("--out", default="retention_report.json")
    a = ap.parse_args()
    if not (a.words or a.csv):
        ap.error("provide --words or --csv")

    report = {}
    if a.words:
        report["pacing"] = audit_words(json.loads(Path(a.words).read_text(encoding="utf-8")))
        for w in report["pacing"]["warnings"]:
            print(" !", w)
    if a.csv:
        report["csv"] = audit_csv(a.csv)
        for d in report["csv"]["steep_drops"]:
            print(f" ! Drop of -{d['drop_pct']}% between {d['from']} and {d['to']}")
    Path(a.out).write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"Saved retention audit -> {a.out}")


if __name__ == "__main__":
    main()
