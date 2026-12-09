---
name: yt-packaging
description: Audit title and thumbnail pairing as a single click package — checks title length under 55 chars, thumbnail text word count, non-redundancy between title and thumbnail text, and mobile 320px thumbnail legibility. Use before publishing or when optimizing CTR.
---

# Title & Thumbnail Packaging Linter

Validate that your title and thumbnail complement each other instead of repeating the same phrase:
```bash
python skills/yt-packaging/scripts/package_lint.py --title "3 AI Habits That Save 10 Hours" --thumb-text "10 HOURS BACK" --thumb-image ready_to_upload/thumb_1_bold.jpg --preview-out phone_preview.jpg
```
Rules checked:
- **Title <= 55 chars** (avoids mobile truncation)
- **Thumbnail text <= 4 words** (readable at phone feed size)
- **Low word overlap** between title and thumbnail text (curiosity gap, not duplication)
- Generates a `320×180` phone-feed preview image when `--thumb-image` and `--preview-out` are provided
