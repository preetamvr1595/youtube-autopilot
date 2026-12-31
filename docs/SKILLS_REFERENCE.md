# YouTube Autopilot — 30-Skill CLI & MCP Reference

YouTube Autopilot ships **30 modular skills** (`SKILL.md` guides + executable Python/FFmpeg scripts) plus a **built-in stdio MCP server** (`yt-mcp`) that work inside Claude Code, Claude Desktop, Cowork, Cursor, Google Colab, or directly from your terminal.

> Interactive project page: [https://preetamvr1595.github.io/youtube-autopilot/](https://preetamvr1595.github.io/youtube-autopilot/) • MCP: [MCP_SETUP.md](MCP_SETUP.md) • Recipes: [RECIPES.md](RECIPES.md) • Architecture: [ARCHITECTURE.md](ARCHITECTURE.md)

---

## New in v0.5.0 (Skills #25–#30 + Studio Engines)

| # | Skill | Primary CLI Command |
|---|---|---|
| 25 | `yt-mcp` | `python skills/yt-mcp/scripts/mcp_server.py [--list]` |
| 26 | `yt-ab-lab` | `python skills/yt-ab-lab/scripts/ab_lab.py examples/sample_ab_test.json --out ab.json` |
| 27 | `yt-sponsor` | `python skills/yt-sponsor/scripts/sponsor.py --channel "Tech" --avg-views 25000 --geo india` |
| 28 | `yt-competitor` | `python skills/yt-competitor/scripts/competitor.py niche.csv --out report.json` |
| 29 | `yt-series` | `python skills/yt-series/scripts/series.py --title "AI Shorts" --episodes "Hooks,Voice,Captions"` |
| 30 | `yt-audio-master` | `python skills/yt-audio-master/scripts/audio_master.py raw.wav out.mp3 --preset shorts_punch` |

### Extra v0.5.0 Power Engines
```bash
python skills/yt-edit/scripts/kinetic_text.py "Stop wasting hours" hook.mp4 --format shorts
python skills/yt-edit/scripts/audiogram.py voice.mp3 ag.mp4 --title "Ep 1" --format square
python skills/yt-edit/scripts/broll_mapper.py script.txt assets/ --duration 30 --out shots.json
python skills/yt-edit/scripts/jumpcut_zoom.py in.mp4 out.mp4 --interval 4.0 --zoom 1.12
python skills/yt-edit/scripts/intro_outro.py intro --channel "TECH" --out intro.mp4
python skills/yt-edit/scripts/color_grade.py in.mp4 out.mp4 --preset teal_orange --compare cmp.png
python skills/yt-edit/scripts/thumbnail_strip.py video.mp4 --out-dir best_frames/ --top 5
python skills/yt-thumbnail/scripts/thumb_preview_feed.py thumb_1_bold.jpg --title "3 AI Habits"
python skills/yt-captions/scripts/translate_srt.py audit captions.srt --max-cps 20
python skills/yt-captions/scripts/bilingual_ass.py en.srt hi.srt dual.ass --format shorts
python skills/yt-captions/scripts/highlight_terms.py --script script.txt --top 10
python skills/yt-research/scripts/trend_matrix.py topics.json --out-dir matrix/
python skills/yt-hooks/scripts/hook_rewrite.py "AI editing tips" --out hooks_10.json
python skills/yt-packaging/scripts/title_scorer.py "3 Free AI Habits That Save 10 Hours"
python skills/yt-seo/scripts/tag_dedup.py "python, Python, ffmpeg, whisper"
python skills/yt-analytics/scripts/revenue_est.py --monthly-views 50000 --niche tech --geo india
python skills/yt-localize/scripts/font_doctor.py
python skills/yt-brand/scripts/brand_kit_export.py brand.json --out-dir brand_kit/
python scripts/autopilot.py preset --list
python scripts/autopilot.py metrics --root .
python scripts/autopilot.py export my-short
python scripts/autopilot.py clean my-short
```

---

## New in v0.4.0 (Skills #22–#24 & Studio Modules)

### 22. `yt-compliance`
Audits licences (`assets/licences.json`), AI-disclosure flags, risky monetization/policy claims, Shorts length limits, and reused-content originality before upload.

```bash
python skills/yt-compliance/scripts/compliance.py my-short --format shorts --out out/compliance_report.json --md-out ready_to_upload/compliance_report.md
```

### 23. `yt-music-sfx`
Composes 100% offline, copyright-free (CC0) procedural background music across 6 moods (`lofi`, `cinematic`, `corporate`, `energetic`, `ambient`, `indian_drone`) and auto-logs attribution into `assets/licences.json`.

```bash
python skills/yt-music-sfx/scripts/compose_music.py --list-moods
python skills/yt-music-sfx/scripts/compose_music.py --mood indian_drone --dur 45 --out assets/music_drone.wav
```

### 24. `yt-community`
Generates YouTube Community tab 4-option polls, teaser posts, pinned comment hooks, and viewer reply templates (`en` & `hi`).

```bash
python skills/yt-community/scripts/community.py --title "3 AI Habits" --script script.txt --out-dir ready_to_upload/
```

### Additional v0.4.0 Standalone Power Scripts
```bash
# Viral motion overlays (progress bar, waveform, lower-third, CTA pill)
python skills/yt-edit/scripts/motion_overlay.py in.mp4 out.mp4 --progress-bar --waveform --lower-third "TIP #1" --cta "SUBSCRIBE"

# Saliency-aware 16:9 -> 9:16 subject reframing (+ optional OpenCV face cascade)
python skills/yt-edit/scripts/smart_reframe.py wide.mp4 short.mp4 --normalize --preview check_crop.png

# NotebookLM-style 2-host dialogue TTS
python skills/yt-voiceover/scripts/dialogue_tts.py dialogue.txt out/podcast.mp3 --lang en --pause 0.28

# Retention & pacing X-ray chart PNG
python skills/yt-retention/scripts/retention_chart.py words.json --edl edl.json --out out/pacing_chart.png

# Visual storyboard filmstrip PNG + HTML
python skills/yt-edl/scripts/storyboard.py my-short --out-dir my-short/out

# Batch faceless channel factory from CSV/JSON
python scripts/autopilot.py batch topics.csv --out-root weekly_shorts --sfx
```

---

## Pillar 1: Strategy, Research & Pre-Production (6 Skills)

### 1. `youtube-autopilot` (Master Orchestrator)
Runs environment diagnostics, scaffolds projects, builds complete exports into `ready_to_upload/`, and polishes recorded footage.

```bash
python skills/youtube-autopilot/scripts/autopilot.py doctor
python skills/youtube-autopilot/scripts/autopilot.py new my-video --format shorts --lang en
python skills/youtube-autopilot/scripts/autopilot.py build my-video [--from edit] [--resume] [--sfx]
python skills/youtube-autopilot/scripts/autopilot.py polish recording.mp4 --format shorts [--reframe auto]
python skills/youtube-autopilot/scripts/autopilot.py studio [--root .] [--port 8765]
```

### 2. `yt-research`
Mines live YouTube Autocomplete long-tail keywords and scores topic angles (no API key needed; supports `--offline` mode too).

```bash
python skills/yt-research/scripts/research.py "youtube automation" --lang en --out research.json
python skills/yt-research/scripts/research.py "study tips" --lang hi --offline --out research_hi.json
```

### 3. `yt-hooks`
Scores opening 3-second (`shorts`) or 15-second (`long`) hooks for filler greetings, word budget, numbers, and curiosity gaps, and outputs structured hook templates.

```bash
python skills/yt-hooks/scripts/hooks.py script.txt --format shorts --out hooks.json
python skills/yt-hooks/scripts/hooks.py --text "Stop wasting hours editing Shorts." --format shorts
```

### 4. `yt-script`
Skill specification (`skills/yt-script/SKILL.md`) for retention-optimized YouTube scripts, spoken word budgets (~2.5 words/sec), and scene-by-scene `shots.json` storyboards in any language, plus `rescale_shots.py` to sync shot timings to real `voice.mp3` length:

```bash
python skills/yt-script/scripts/rescale_shots.py shots.json --audio voice.mp3 --out shots.json
```

### 5. `yt-packaging`
Audits title + thumbnail pairings together: checks title truncation (<55 chars), thumbnail word count, non-redundancy between title and thumbnail copy, and mobile 320px legibility.

```bash
python skills/yt-packaging/scripts/package_lint.py \
  --title "3 Study Tips That Work" \
  --thumb-text "STOP REREADING" \
  --thumb-image thumb_1_bold.jpg \
  --out package_audit.json
```

### 6. `yt-edl`
Generates a time-coded Edit Decision List (`edl.json`) from Whisper `words.json` marking visual pattern interrupts every `--beat-sec` seconds.

```bash
python skills/yt-edl/scripts/edl.py words.json --beat-sec 4.0 --out edl.json
```

---

## Pillar 2: AI Production, Captions & Video Editing (7 Skills)

### 7. `yt-voiceover`
Generates AI narration with automatic engine fallback (`auto` -> `edge` -> `kokoro` offline neural -> `local` OS TTS, plus `piper` and optional `elevenlabs`) across 70+ languages including English, Hindi (`hi`), Kannada (`kn`), Marathi (`mr`), Tamil (`ta`), Telugu (`te`), Bengali (`bn`), Malayalam (`ml`), Gujarati (`gu`), Urdu (`ur`), and Spanish (`es`).

```bash
python skills/yt-voiceover/scripts/tts.py script.txt voice.mp3 --engine auto --lang en
python skills/yt-voiceover/scripts/tts.py script.txt voice.mp3 --engine kokoro --voice af_heart
python skills/yt-voiceover/scripts/tts.py --list-voices --lang hi
```

### 8. `yt-captions`
Transcribes audio with `faster-whisper` into `words.json` and balanced `.srt`, and renders styled `.ass` subtitles (`pill`, `pop`, `karaoke`, `classic`) burned in with `burn.py`.

```bash
python skills/yt-captions/scripts/captions.py voice.mp3 --out-dir cap/ --format shorts --style pill
python skills/yt-captions/scripts/captions.py --words-json cap/words.json --out-dir cap/ --style karaoke
python skills/yt-captions/scripts/burn.py raw.mp4 cap/captions.ass final.mp4 --fonts-dir assets/fonts
```

### 9. `yt-stock-media`
Fetches royalty-free photos and video clips from Pexels, Pixabay, or keyless Wikimedia Commons using `shots.json` or comma-separated queries, logging attribution into `assets/licences.json`.

```bash
python skills/yt-stock-media/scripts/stock.py "student studying, notebook" --out-dir assets/ --format shorts
python skills/yt-stock-media/scripts/stock.py --shots shots.json --out-dir assets/ --format shorts
```

### 10. `yt-edit`
Modular FFmpeg toolkit for faceless assembly, silence removal, 16:9->9:16 reframing, ducked background music, studio beat slides, and B-roll retrieval.

```bash
python skills/yt-edit/scripts/assemble.py voice.mp3 raw.mp4 --assets assets/ --format shorts [--edl edl.json] [--sfx]
python skills/yt-edit/scripts/assemble.py voice.mp3 raw.mp4 --script script.txt --format shorts --ambient
python skills/yt-edit/scripts/sfx.py generate --out-dir sfx/
python skills/yt-edit/scripts/sfx.py mix voice.mp3 voice_sfx.wav --edl edl.json
python skills/yt-edit/scripts/slides.py --script script.txt --out-dir slides/ --format shorts
python skills/yt-edit/scripts/silence_cut.py in.mp4 cut.mp4 --noise -35 --min-silence 0.45 --pad 0.08
python skills/yt-edit/scripts/reframe.py wide.mp4 short.mp4 --mode auto --normalize
python skills/yt-edit/scripts/mix_music.py raw.mp4 bgm.mp3 with_music.mp4 --music-vol 0.25
python skills/yt-edit/scripts/broll.py --shots shots.json --out-dir assets/ --format shorts
```

### 11. `yt-thumbnail`
Generates 4 high-contrast 1280x720 (<2 MB) JPG thumbnail variants for YouTube A/B testing (`Test & compare`), with optional subject cutout (`--subject` or `--remove-bg` via `rembg`).

```bash
python skills/yt-thumbnail/scripts/thumbnail.py --title "3 AI HABITS" --image bg.jpg --out-dir thumbs/
python skills/yt-thumbnail/scripts/thumbnail.py --title "5 AI TOOLS" --subject person.png --accent FFE600 --out-dir thumbs/
```

### 12. `yt-shorts-clipper`
Detects high-density transcript segments from `words.json` and renders vertical 9:16 captioned Shorts from long-form videos.

```bash
python skills/yt-shorts-clipper/scripts/candidates.py words.json --min 20 --max 55 --top 5 --out candidates.json
python skills/yt-shorts-clipper/scripts/clip_short.py long.mp4 --start 132.4 --end 171.0 --words words.json --out short_01.mp4 --mode blur --style pop
```

### 13. `yt-brand`
Creates and applies a reusable channel `brand.json` profile (accent hex color, font, caption style, voice, language).

```bash
python skills/yt-brand/scripts/brand.py init --out brand.json --channel "Tech Tips" --accent FFE600
python skills/yt-brand/scripts/brand.py apply my-video --brand brand.json
```

---

## Pillar 3: QA, Localization & Channel Growth (8 Skills)

### 14. `yt-qa`
Runs pre-upload checks on `ready_to_upload/` or standalone `.mp4` files: resolution, aspect ratio, duration, audio stream & `-16 LUFS` loudness, black frames, `.srt` validity, and thumbnail size (<2 MB).

```bash
python skills/yt-qa/scripts/qa.py ready_to_upload/ --format shorts
python skills/yt-qa/scripts/qa.py video.mp4 --format long
```

### 15. `yt-seo`
Generates repeatable `seo.md` + `tags.json` offline (`seo_pack.py`) and formats YouTube chapter timestamps (`chapters.py`), paired with SEO prompt guidance in `skills/yt-seo/SKILL.md`.

```bash
python skills/yt-seo/scripts/seo_pack.py --title "3 AI Habits" --script script.txt --out-dir ready_to_upload/
python skills/yt-seo/scripts/chapters.py chapters.json
```

### 16. `yt-upload`
Uploads video, thumbnail, captions, playlist assignment, `--ai-content` disclosure, and scheduled `--publish-at` via the official YouTube Data API v3 (`private` by default unless changed).

```bash
python skills/yt-upload/scripts/upload.py ready_to_upload/video.mp4 \
  --title "3 AI Habits" \
  --description-file ready_to_upload/seo.md \
  --thumbnail ready_to_upload/thumb_1_bold.jpg \
  --captions ready_to_upload/captions.srt \
  --lang en \
  --ai-content \
  --privacy private
```

### 17. `yt-localize`
Clones a project folder into a target language workspace (`hi`, `kn`, `mr`, `ta`, `te`, `es`, etc.), copying visual assets and configuring the localized voice and font in `project.json`.

```bash
python skills/yt-localize/scripts/localize.py my-short --lang kn --out-dir my-short-kn
```

### 18. `yt-repurpose`
Generates cross-platform copy for YouTube Shorts, Instagram Reels, LinkedIn, and X/Twitter plus UI safe-zone check frames.

```bash
python skills/yt-repurpose/scripts/repurpose.py ready_to_upload/video.mp4 --title "3 Study Tips" --out-dir crosspost/
```

### 19. `yt-calendar`
Scaffolds multi-day batch publishing plans (`calendar.json`) and generates RFC3339 UTC `--publish-at` slots compatible with `yt-upload`.

```bash
python skills/yt-calendar/scripts/calendar_plan.py init --topics "3 AI Habits,5 Python Tips,Hindi Workflow" --start 2026-12-10 --out calendar.json
python skills/yt-calendar/scripts/calendar_plan.py list calendar.json
```

### 20. `yt-retention`
Audits audience retention drop-offs from a YouTube Studio CSV export or measures speaking pace and dead-air risks from `words.json`.

```bash
python skills/yt-retention/scripts/retention.py --words words.json --out report.json
python skills/yt-retention/scripts/retention.py --csv retention.csv --out report.json
```

### 21. `yt-analytics`
Parses YouTube Studio Table CSV exports to rank top-performing vs. low-CTR videos and surface actionable next-video recommendations.

```bash
python skills/yt-analytics/scripts/analytics.py studio_export.csv --out analytics_summary.json
```
