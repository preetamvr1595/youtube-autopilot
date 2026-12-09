---
name: yt-calendar
description: Plan and schedule a batch content calendar (calendar.json) across days and languages, generate UTC --publish-at timestamps for yt-upload, and track idea-to-published status across a week or month. Use when planning a series, batching videos, or scheduling uploads.
---

# Content Calendar & Batch Planner

Plan a week or month of uploads with UTC schedule slots ready for `yt-upload --publish-at`:
```bash
python skills/yt-calendar/scripts/calendar_plan.py init --topics "Topic 1,Topic 2,Topic 3" --start 2026-12-10 --hour-utc 14 --out calendar.json
python skills/yt-calendar/scripts/calendar_plan.py list calendar.json
```
Tracks `idea -> scripted -> built -> scheduled` per slot.
