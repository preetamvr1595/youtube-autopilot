#!/usr/bin/env python3
"""Bayesian & frequentist A/B/C/D YouTube thumbnail/title experiment analyzer (pure stdlib).

  python ab_lab.py results.json --out ab_report.json
"""
import argparse
import json
import math
import random
from pathlib import Path


def wilson_ci(clicks, imps, z=1.96):
    if imps <= 0:
        return (0.0, 0.0)
    p = clicks / imps
    denom = 1.0 + z * z / imps
    center = (p + z * z / (2 * imps)) / denom
    spread = z * math.sqrt((p * (1 - p) + z * z / (4 * imps)) / imps) / denom
    return (round(max(0.0, center - spread) * 100, 2), round(min(1.0, center + spread) * 100, 2))


def z_test_pvalue(c1, n1, c2, n2):
    if min(n1, n2) <= 0:
        return 1.0
    p_pool = (c1 + c2) / (n1 + n2)
    se = math.sqrt(max(1e-12, p_pool * (1 - p_pool) * (1 / n1 + 1 / n2)))
    z = abs((c1 / n1) - (c2 / n2)) / se
    return round(math.erfc(z / math.sqrt(2)), 5)


def analyze_variants(variants, trials=4000, seed=42):
    if len(variants) < 2:
        raise ValueError("Need at least 2 variants to compare.")
    rng = random.Random(seed)
    rows = []
    wins = [0] * len(variants)
    for v in variants:
        imps = max(0, int(v["impressions"]))
        clicks = max(0, min(imps, int(v["clicks"])))
        ctr = (clicks / imps * 100) if imps else 0.0
        lo, hi = wilson_ci(clicks, imps)
        rows.append({
            "name": v["name"],
            "impressions": imps,
            "clicks": clicks,
            "ctr_pct": round(ctr, 2),
            "ci_95_low_pct": lo,
            "ci_95_high_pct": hi,
        })

    # Bayesian Beta(1 + clicks, 1 + misses) posterior Monte Carlo win probability
    for _ in range(trials):
        draws = [rng.betavariate(1 + r["clicks"], 1 + (r["impressions"] - r["clicks"])) for r in rows]
        best_i = max(range(len(draws)), key=lambda i: draws[i])
        wins[best_i] += 1

    for i, r in enumerate(rows):
        r["win_probability_pct"] = round(wins[i] / trials * 100, 1)

    ranked = sorted(rows, key=lambda x: (-x["win_probability_pct"], -x["ctr_pct"]))
    winner, runner_up = ranked[0], ranked[1]
    p_val = z_test_pvalue(winner["clicks"], winner["impressions"], runner_up["clicks"], runner_up["impressions"])
    rel_lift = round(((winner["ctr_pct"] - runner_up["ctr_pct"]) / runner_up["ctr_pct"]) * 100, 1) if runner_up["ctr_pct"] > 0 else 0.0
    total_imps = sum(r["impressions"] for r in rows)

    if winner["win_probability_pct"] >= 95.0 and p_val < 0.05:
        verdict = "DECLARE_WINNER"
    elif total_imps < 1000:
        verdict = "COLLECT_MORE_IMPRESSIONS"
    else:
        verdict = "KEEP_RUNNING"

    return {
        "verdict": verdict,
        "recommended_winner": winner["name"],
        "winner_probability_pct": winner["win_probability_pct"],
        "relative_lift_pct": rel_lift,
        "p_value_vs_runner_up": p_val,
        "total_impressions": total_imps,
        "variants": ranked,
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("results_json", help="JSON list of {name, impressions, clicks}")
    ap.add_argument("--trials", type=int, default=4000)
    ap.add_argument("--out", help="optional path to write ab_report.json")
    a = ap.parse_args()

    variants = json.loads(Path(a.results_json).read_text(encoding="utf-8"))
    report = analyze_variants(variants, trials=a.trials)
    print(f"Verdict: {report['verdict']} | Winner: {report['recommended_winner']} ({report['winner_probability_pct']}%, +{report['relative_lift_pct']}% lift, p={report['p_value_vs_runner_up']})")
    if a.out:
        Path(a.out).write_text(json.dumps(report, indent=2), encoding="utf-8")
        print(f"Saved {a.out}")


if __name__ == "__main__":
    main()
