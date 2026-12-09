---
name: yt-edl
description: Generate a time-coded Edit Decision List (edl.json) from Whisper words.json — marks pattern interrupts every 3-5 seconds, suggests zoom-ins, B-roll cutaways, and SFX hits so videos never stay visually static. Use before editing or assembling footage.
---

# Edit Decision List (EDL) Planner

Convert word timestamps into a paced editing plan (`edl.json`):
```bash
python skills/yt-edl/scripts/edl.py captions/words.json --beat-sec 4.0 --out edl.json
```
Outputs time-coded beats with suggested visual actions (`hook_card`, `zoom_punch`, `broll_cut`, `callout`, `payoff`) ready for `yt-edit`.
