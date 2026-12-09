---
name: yt-hooks
description: Analyze, score, and generate high-retention opening hooks for the first 3 seconds (Shorts) or 15 seconds (long videos). Flags slow greetings ("Hi guys"), checks curiosity gaps, numbers, and word budget, and outputs scored hook variants. Use when writing or improving a video opening.
---

# Hook Lab & Scorer

Score a draft opening script before recording or TTS:
```bash
python skills/yt-hooks/scripts/hooks.py script.txt --format shorts --out hooks.json
```
Checks:
- **Opening speed:** flags throat-clearing intros (*"Hey guys welcome back"*, *"In this video today"*).
- **Word budget:** first beat `<= 12` words for Shorts (`~4s`), `<= 40` words for long (`~15s`).
- **Retention triggers:** curiosity question, contrarian claim, concrete number, or immediate outcome.
