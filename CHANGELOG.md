# Changelog

All notable changes to **YouTube Autopilot** are documented in this file.

## [v0.4.0] - 2026-12-19
### Added
- **3 New Original Skills (21 → 24 total):**
  - `yt-compliance` (`compliance.py`): offline monetization, licence attribution, AI-disclosure, risky-claim, Shorts length & originality score scanner.
  - `yt-music-sfx` (`compose_music.py`): 100% offline CC0 procedural music composer across 6 moods (`lofi`, `cinematic`, `corporate`, `energetic`, `ambient`, and `indian_drone` warm tanpura-inspired drone for Hindi/Kannada/Indian storytelling).
  - `yt-community` (`community.py`): Community tab polls, teaser posts, pinned comment options & bilingual reply templates.
- **Viral Motion Overlays (`skills/yt-edit/scripts/motion_overlay.py`):** Pure FFmpeg/Pillow animated top progress bar, live bottom audio waveform visualizer, opening lower-third badge, and final 3s CTA pill.
- **NotebookLM-Style 2-Host Dialogue TTS (`skills/yt-voiceover/scripts/dialogue_tts.py`):** Parses `HOST:` / `GUEST:` scripts into multi-voice audio + `dialogue_segments.json`.
- **Saliency-Aware Subject Reframing (`skills/yt-edit/scripts/smart_reframe.py`):** Edge-energy contrast saliency center tracking (with optional OpenCV Haar face cascade boost) + crop preview PNG.
- **Retention & Pacing X-Ray Chart (`skills/yt-retention/scripts/retention_chart.py`):** Renders 1280×540 dark-mode `pacing_chart.png` highlighting WPM pace bands, dead-air risks, and EDL pattern interrupts.
- **Visual Storyboard Sheet (`skills/yt-edl/scripts/storyboard.py`):** Outputs filmstrip contact sheet `storyboard.png` + `storyboard.html`.
- **Batch Faceless Channel Factory (`skills/youtube-autopilot/scripts/batch.py`):** Scaffolds & builds an entire week of Shorts from `topics.csv`/`topics.json` with mood-matched CC0 music.
- **Interactive Web Studio v2 (`skills/youtube-autopilot/scripts/studio.py`):** Adds `POST /api/new` browser scaffolding, `GET /api/projects`, one-click `/download/<idx>` ZIP export, plus chart/storyboard/compliance/community views.
- **Automated Release Workflow (`.github/workflows/release.yml`):** Tests, builds `dist/youtube-autopilot.zip`, and attaches it automatically to GitHub Releases on every `v*` tag push.
- **Creator Recipes (`docs/RECIPES.md`) & Favicon (`docs/favicon.svg`)** + full integration suite (`tests/test_v04_features.py`).
### Fixed
- Removed accidental stray text typo in `skills/yt-thumbnail/scripts/thumbnail.py`.

## [v0.3.0] - 2026-12-17
### Added
- **Local Web Studio UI (`studio.py` / `autopilot.py studio`):** Zero-dependency browser dashboard to inspect projects, stages, script, captions, QA JSON, 2x2 thumbnail comparison grid, and play `video.mp4`.
- **Resumable Pipeline (`autopilot.py build --resume`):** Tracks completed stages (`voice`, `edit`, `captions`, `thumbs`, `seo`, `qa`) in `project.json`.
- **Offline CC0 Synth SFX (`skills/yt-edit/scripts/sfx.py`):** Zero-dependency `whoosh`, `pop`, `chime`, `riser`, and `subdrop` generator plus `--sfx` / `--edl` cue mixing inside `assemble.py`.
- **Shot Timing Rescaler (`skills/yt-script/scripts/rescale_shots.py`):** Automatically scales `shots.json` cue durations to match exact `voice.mp3` length.
- **Auto Reframe & Loudness (`reframe.py --mode auto --normalize`):** Spatial active-area center estimation + `-16 LUFS` broadcast loudness normalization.
- **Keyword Highlighting (`captions.py --keywords --highlight`):** Highlight specific trigger words in bold accent colors across `pop` and `classic` captions.
- **2x2 A/B/C/D Thumbnail Grid (`thumbnail.py`):** Saves `thumbs_compare_grid.jpg` alongside all 4 1280x720 thumbnail variants.
- **Offline SEO Pack (`skills/yt-seo/scripts/seo_pack.py`):** Deterministic `seo.md` and `tags.json` export wired into `autopilot.py build`.
- **Offline Stock Fallback (`stock.py --fallback-cards`):** Renders styled visual cards cleanly when stock APIs or internet access are absent.
- **QA JSON Report (`qa.py --report-json`):** Emits machine-readable quality metrics for CI and Web Studio.
- **Upload Preflight & Multi-Captions (`upload.py --dry-run --extra-captions`):** Validates files/metadata/publish timestamps offline and uploads extra language tracks.
- **Batch Localization & Growth Tools:** Multi-language `--langs` scaffolding in `localize.py`, `mark`/`export-csv` in `calendar_plan.py`, and `--export-square` 1080x1080 clip rendering in `repurpose.py`.
- **Integration Test Suite (`tests/test_v03_features.py`):** Automated verification across all v0.3.0 scripts and Web Studio UI.

## [v0.2.0] - 2026-12-09
- Expanded from 12 to **21 original skills**, adding Strategy/Growth skills (`yt-research`, `yt-hooks`, `yt-packaging`, `yt-edl`, `yt-retention`, `yt-analytics`, `yt-localize`, `yt-repurpose`, `yt-calendar`), GitHub Pages SEO landing site, and 21-skill CLI reference.

## [v0.1.1] - 2026-12-02
- Added CapCut-style `pill` captions with keyword emoji pops (PR #6), Marathi README translation (PR #7), and 1-Click Google Colab demo notebook.

## [v0.1.0] - 2026-11-30
- Initial open-source release with 12 skills, `autopilot.py` CLI, Hindi README, smoke tests, and plugin packaging.
