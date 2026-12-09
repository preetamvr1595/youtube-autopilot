#!/usr/bin/env python3
"""Build a time-coded Edit Decision List (edl.json) from Whisper words.json for dynamic pacing.

  python edl.py words.json --beat-sec 4.0 --out edl.json
"""
import argparse, json
from pathlib import Path

ACTIONS = ("zoom_punch", "broll_cut", "text_callout", "pan_motion")


def build_edl(words, beat_sec=4.0):
    if not words:
        return []
    edl, cur_start, cur_words, idx = [], words[0]["start"], [], 0
    for w in words:
        cur_words.append(w)
        dur = w["end"] - cur_start
        punct = w["word"][-1] in ".?!।"
        if (dur >= beat_sec and punct) or dur >= beat_sec * 1.6:
            idx += 1
            action = "hook_card" if idx == 1 else ACTIONS[(idx - 2) % len(ACTIONS)]
            edl.append({
                "beat": idx,
                "start": round(cur_start, 2),
                "end": round(w["end"], 2),
                "duration": round(w["end"] - cur_start, 2),
                "action": action,
                "sfx": "pop" if idx == 1 else ("whoosh" if idx % 2 == 0 else None),
                "text": " ".join(x["word"] for x in cur_words),
            })
            cur_start = w["end"]
            cur_words = []
    if cur_words:
        idx += 1
        edl.append({
            "beat": idx,
            "start": round(cur_start, 2),
            "end": round(cur_words[-1]["end"], 2),
            "duration": round(cur_words[-1]["end"] - cur_start, 2),
            "action": "payoff_cta",
            "sfx": "ding",
            "text": " ".join(x["word"] for x in cur_words),
        })
    return edl


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("words", help="words.json from yt-captions")
    ap.add_argument("--beat-sec", type=float, default=4.0, help="target seconds between visual pattern interrupts")
    ap.add_argument("--out", default="edl.json")
    a = ap.parse_args()

    words = json.loads(Path(a.words).read_text(encoding="utf-8"))
    edl = build_edl(words, a.beat_sec)
    Path(a.out).write_text(json.dumps(edl, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Generated {len(edl)} paced EDL beats -> {a.out}")


if __name__ == "__main__":
    main()
