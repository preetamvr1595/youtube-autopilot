#!/usr/bin/env python3
"""Rewrite any topic or flat opening line into 10 proven viral hook formulas & auto-score each.

  python hook_rewrite.py "AI video editing tips" --format shorts --out hooks_10.json
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hooks  # noqa: E402


def rewrite_hooks(topic, fmt="shorts"):
    t = topic.strip().rstrip(".?!")
    templates = [
        ("contrarian", f"Stop believing the worst advice about {t}."),
        ("numbered_payoff", f"3 {t} rules that save 5 hours every week."),
        ("mistake_warning", f"The #1 mistake ruining your {t} results."),
        ("curiosity_gap", f"Nobody talks about this secret inside {t}."),
        ("question", f"Why are 90% of creators still failing at {t}?"),
        ("speed_promise", f"Master {t} in 30 seconds — here is how."),
        ("before_after", f"I fixed {t} in 10 minutes and doubled output."),
        ("myth_buster", f"You actually don't need paid tools for {t}."),
        ("challenge", f"Try this one {t} change before your next upload."),
        ("blueprint", f"Steal this simple 3-step {t} system."),
    ]
    out = []
    for formula, line in templates:
        analysis = hooks.analyze_hook(line, fmt)
        out.append({"formula": formula, "hook": line, "score": analysis["score"], "est_seconds": analysis["est_seconds"]})
    return sorted(out, key=lambda x: -x["score"])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("topic")
    ap.add_argument("--format", choices=["shorts", "long"], default="shorts")
    ap.add_argument("--out")
    a = ap.parse_args()

    res = rewrite_hooks(a.topic, a.format)
    for r in res[:5]:
        print(f"[{r['score']:3d}/100] ({r['formula']:15s}) {r['hook']}")
    if a.out:
        Path(a.out).write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"Saved all {len(res)} variants -> {a.out}")


if __name__ == "__main__":
    main()
