---
name: yt-ab-lab
description: Statistical A/B/C/D thumbnail and title experiment analyzer using Wilson 95% confidence intervals, two-proportion z-tests, and Bayesian Beta-posterior Monte Carlo win probability (pure Python stdlib). Use when evaluating YouTube Studio "Test & Compare" results.
---

# Statistical A/B Thumbnail & Title Lab (`yt-ab-lab`)

Stops creators from guessing off tiny sample sizes. Computes **exact win probabilities, 95% Wilson CTR confidence intervals, relative lift, and sample-size recommendations** across 2–4 variants.

## Command
```bash
python skills/yt-ab-lab/scripts/ab_lab.py test_results.json --out ab_report.json
```

Input JSON format:
```json
[
  {"name": "Variant A (Yellow Bold)", "impressions": 4200, "clicks": 310},
  {"name": "Variant B (Red Urgent)", "impressions": 4150, "clicks": 245}
]
```
