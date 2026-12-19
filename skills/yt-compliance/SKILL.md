---
name: yt-compliance
description: Audit a YouTube video project for monetization safety, music/stock licence attribution, AI-generated content disclosure (containsSyntheticMedia), Shorts length limits, misleading claim risks, and reused/mass-produced originality before uploading. Use before publishing any video or checking channel policy compliance.
---

# YouTube Compliance & Monetization Risk Scanner

Runs an offline pre-publish policy checklist on a project folder (or `ready_to_upload/`) so creators catch copyright, attribution, AI-disclosure, and monetization risks **before** hitting Upload.

## Command
```bash
python skills/yt-compliance/scripts/compliance.py my-short --format shorts --out out/compliance_report.json
```

## What It Audits
1. **Asset & Music Licences:** Cross-checks every media file in `assets/` against `assets/licences.json` and flags unattributed audio/video/images.
2. **AI / Synthetic Media Disclosure:** Recommends `--ai-content` (`containsSyntheticMedia`) when AI TTS (`voice.mp3`) or generated cards are detected.
3. **Policy & Clickbait Claim Linter:** Scans `script.txt` and `seo.md` for absolute financial, medical, or guaranteed-result phrases that hurt trust or ad suitability.
4. **Format & Kids Safety:** Checks Shorts duration bounds (`<= 60s` classic / `<= 180s` extended) and prompts confirmation on Made-for-Kids classification.
5. **Originality / Reused-Content Score (0–100):** Scores script depth, visual variety, burned captions, custom thumbnails, and SEO completeness.

## Rules
- This is an automated checklist, not legal advice. Creators remain responsible for owning or licensing every asset they upload.
