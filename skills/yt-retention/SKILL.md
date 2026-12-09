---
name: yt-retention
description: Audit audience retention drop-offs from a YouTube Studio retention CSV or analyze speaking pace and dead-air density from Whisper words.json to locate where viewers click away. Use when diagnosing low watch time or tightening a video's pacing.
---

# Retention & Pacing Auditor

Audit either exported YouTube retention CSV or pre-publish `words.json` pacing:
```bash
python skills/yt-retention/scripts/retention.py --words captions/words.json --out retention_report.json
python skills/yt-retention/scripts/retention.py --csv retention_export.csv --out retention_report.json
```
Flags slow sections (< 110 WPM), long silent gaps (> 0.7s), or steep retention drops (> 8% in one segment).
