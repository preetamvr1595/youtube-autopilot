---
name: yt-community
description: Generate YouTube Community tab polls, teaser posts, pinned comment variants, and viewer reply templates (including bilingual Hindi/English options) from a video script and title. Use when growing engagement after publishing a video or Short.
---

# YouTube Community & Engagement Pack

Creates ready-to-paste **Community tab posts, 4-option polls, pinned comments, and viewer reply templates** so every uploaded video sparks comments and repeat viewers.

## Command
```bash
python skills/yt-community/scripts/community.py --title "3 AI Habits" --script script.txt --out-dir ready_to_upload/
python skills/yt-community/scripts/community.py --title "3 Study Tips" --script script.txt --lang hi --out-dir ready_to_upload/
```

## Outputs
- `community_pack.md`: Poll, teaser post, 3 pinned comment hooks, and 5 viewer reply templates
- `community_pack.json`: Structured JSON ready for scheduling or CRM tools
