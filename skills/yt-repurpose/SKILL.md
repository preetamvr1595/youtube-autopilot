---
name: yt-repurpose
description: Repurpose one finished Short or video for YouTube Shorts, Instagram Reels, LinkedIn, X/Twitter, and Dev.to — exports platform-ready copies, generates safe-zone overlay check frames, and writes platform-tailored social captions. Use when cross-posting a video across multiple platforms.
---

# Multi-Platform Repurpose & Safe Zones

Generate platform-ready social captions and optional safe-zone check overlays from a finished Short:
```bash
python skills/yt-repurpose/scripts/repurpose.py ready_to_upload/video.mp4 --title "3 AI Habits" --repo "https://github.com/..." --out-dir crosspost/
```
Outputs `crosspost/posts.md` (YouTube Shorts, Instagram Reels, LinkedIn, X) and `crosspost/safezone_preview.png` showing UI button margins.
