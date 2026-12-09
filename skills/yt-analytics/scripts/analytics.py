#!/usr/bin/env python3
"""Parse YouTube Studio Table data CSV exports and rank top/bottom performers by CTR & views.

  python analytics.py studio_export.csv --out analytics_summary.json
"""
import argparse, csv, json
from pathlib import Path


def _num(v):
    if v is None:
        return 0.0
    s = str(v).strip().replace(",", "").rstrip("%")
    try:
        return float(s)
    except ValueError:
        return 0.0


def analyze(csv_path):
    rows = []
    with open(csv_path, encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            low = {k.lower(): v for k, v in r.items() if k}
            title = low.get("video title") or low.get("content") or next(iter(low.values()), "Untitled")
            if str(title).lower() == "total":
                continue
            views = _num(low.get("views"))
            ctr = _num(low.get("impressions click-through rate (%)") or low.get("ctr"))
            impr = _num(low.get("impressions"))
            rows.append({"title": title, "views": int(views), "impressions": int(impr), "ctr_pct": ctr})

    by_views = sorted(rows, key=lambda x: -x["views"])
    low_ctr = [r for r in rows if 0 < r["ctr_pct"] < 4.0 and r["impressions"] >= 100]
    return {
        "video_count": len(rows),
        "top_winners": by_views[:5],
        "low_ctr_packaging_opportunities": low_ctr[:5],
        "advice": [
            f"Double down on formats/topics similar to '{by_views[0]['title']}'." if by_views else "No rows parsed.",
            f"Retest title + thumbnail on {len(low_ctr)} video(s) with CTR < 4%." if low_ctr else "CTR looks healthy across sampled videos.",
        ],
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("csv", help="YouTube Studio CSV export")
    ap.add_argument("--out", default="analytics_summary.json")
    a = ap.parse_args()

    res = analyze(a.csv)
    Path(a.out).write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Analyzed {res['video_count']} videos -> {a.out}")
    for line in res["advice"]:
        print(" -", line)


if __name__ == "__main__":
    main()
