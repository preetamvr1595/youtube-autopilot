---
name: yt-localize
description: Prepare multi-language versions of a finished video project (Hindi, Kannada, Marathi, Tamil, Telugu, Spanish, etc.) — clones assets, configures target voice/font in project.json, and scaffolds translated script_<lang>.txt ready for localized build and multi-track SRT subtitles. Use when dubbing or localizing a video for regional audiences.
---

# Multi-Language Dub & Subtitle Prep

Scaffold a localized sibling project from an existing English/source project:
```bash
python skills/yt-localize/scripts/localize.py my-short --lang hi --out-dir my-short-hi
# translate my-short-hi/script.txt, then build:
python skills/youtube-autopilot/scripts/autopilot.py build my-short-hi
```
Supports Hindi (`hi`), Kannada (`kn`), Marathi (`mr`), Tamil (`ta`), Telugu (`te`), Bengali (`bn`), Malayalam (`ml`), Gujarati (`gu`), Urdu (`ur`), Spanish (`es`), and more.
