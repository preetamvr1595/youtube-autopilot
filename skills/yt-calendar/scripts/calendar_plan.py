#!/usr/bin/env python3
"""Plan and track a batch YouTube publishing calendar with RFC3339 UTC slots for yt-upload.

  python calendar_plan.py init --topics "3 AI Habits,5 Python Tips,Hindi Workflow" --start 2026-12-10 --out calendar.json
  python calendar_plan.py list calendar.json
"""
import argparse, csv, json
from datetime import datetime, timedelta, timezone
from pathlib import Path


def init_cal(a):
    start = datetime.strptime(a.start, "%Y-%m-%d").replace(hour=a.hour_utc, minute=0, second=0, tzinfo=timezone.utc)
    topics = [t.strip() for t in a.topics.split(",") if t.strip()]
    items = []
    for i, topic in enumerate(topics):
        dt = start + timedelta(days=i * a.every_days)
        items.append({
            "slot": i + 1,
            "topic": topic,
            "format": a.format,
            "lang": a.lang,
            "publish_at": dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "status": "idea",
        })
    Path(a.out).write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Created {len(items)} scheduled slots -> {a.out}")


def list_cal(a):
    items = json.loads(Path(a.calendar).read_text(encoding="utf-8"))
    for it in items:
        print(f"#{it['slot']:02d} [{it['status']:9s}] {it['publish_at']} ({it['format']}/{it['lang']}) {it['topic']}")


def mark_cal(a):
    p = Path(a.calendar)
    items = json.loads(p.read_text(encoding="utf-8"))
    found = False
    for it in items:
        if it["slot"] == a.slot:
            it["status"] = a.status
            found = True
    if not found:
        raise SystemExit(f"Slot #{a.slot} not found in {a.calendar}")
    p.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Updated slot #{a.slot} -> {a.status}")


def export_csv(a):
    items = json.loads(Path(a.calendar).read_text(encoding="utf-8"))
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["slot", "topic", "format", "lang", "publish_at", "status"])
        w.writeheader()
        w.writerows(items)
    print(f"Exported {len(items)} rows -> {a.out}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    i = sub.add_parser("init")
    i.add_argument("--topics", required=True, help="comma-separated topic list")
    i.add_argument("--start", required=True, help="YYYY-MM-DD")
    i.add_argument("--hour-utc", type=int, default=14)
    i.add_argument("--every-days", type=int, default=2)
    i.add_argument("--format", choices=["shorts", "long"], default="shorts")
    i.add_argument("--lang", default="en")
    i.add_argument("--out", default="calendar.json")
    i.set_defaults(fn=init_cal)

    ls = sub.add_parser("list")
    ls.add_argument("calendar")
    ls.set_defaults(fn=list_cal)

    mk = sub.add_parser("mark", help="update status of a slot")
    mk.add_argument("calendar")
    mk.add_argument("--slot", type=int, required=True)
    mk.add_argument("--status", choices=["idea", "built", "scheduled", "published"], required=True)
    mk.set_defaults(fn=mark_cal)

    ex = sub.add_parser("export-csv", help="export calendar.json to CSV for Sheets/Notion")
    ex.add_argument("calendar")
    ex.add_argument("--out", default="calendar.csv")
    ex.set_defaults(fn=export_csv)

    a = ap.parse_args(); a.fn(a)


if __name__ == "__main__":
    main()
