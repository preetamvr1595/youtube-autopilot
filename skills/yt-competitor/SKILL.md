---
name: yt-competitor
description: Analyze competitor YouTube channel exports (CSV/JSON of titles, views, durations) to uncover outlier breakout videos (>2.0x median views), winning title keywords, ideal duration sweet spots, and repeatable content gaps.
---

# Competitor Outlier & Gap Analyzer (`yt-competitor`)

Finds what actually overperformed in your niche by calculating **view outlier multipliers** (`views / channel_median`) rather than raw subscriber counts.

## Command
```bash
python skills/yt-competitor/scripts/competitor.py niche_videos.csv --out competitor_report.json
```
