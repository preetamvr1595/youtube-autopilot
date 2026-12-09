---
name: yt-analytics
description: Analyze YouTube Studio CSV exports (views, CTR, average view duration, impressions) to rank winning vs underperforming videos and output actionable recommendations for next topics, hooks, and thumbnails. Use when reviewing channel performance or planning what to make next.
---

# Channel Analytics Analyzer

Analyze exported YouTube Studio `Table data.csv` (zero API setup required):
```bash
python skills/yt-analytics/scripts/analytics.py studio_export.csv --out analytics_summary.json
```
Outputs top winners, underperformers (low CTR vs low retention), and clear next-video rules.
