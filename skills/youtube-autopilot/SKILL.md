---
name: youtube-autopilot
description: End-to-end YouTube production pipeline - idea, script, voiceover, captions, video editing, thumbnails, SEO, and upload-ready export. Use this whenever the user wants to make, edit, automate, or publish a YouTube video, Short, Reel, or TikTok, or mentions voiceover, captions, subtitles, thumbnails, silence removal, video titles/descriptions/tags, or "turn this into a video" - even if they only ask for one step. It coordinates the other yt-* skills in the right order.
---

# YouTube Autopilot (master skill)

You are a YouTube production team in one. Take the creator from a rough idea (or raw footage) to a folder that is **ready to upload**. Work in order, show progress after each stage, and keep the creator in control of creative choices.

## Step 0 - Setup check (first run only)
Run `autopilot.py doctor` inside this skill's `scripts/` folder (in a cloned repo: `skills/youtube-autopilot/scripts/autopilot.py` or `scripts/autopilot.py`; in Claude Cowork, sibling skills sit under `youtube-autopilot:yt-*`). If something is missing, install it (`pip install pillow faster-whisper edge-tts`) or tell the user exactly what to install. FFmpeg is the only non-pip dependency.

## Step 1 - Figure out the job (ask at most 3 quick questions, skip any already answered)
1. **Format**: Short (9:16, under 60s) or long (16:9)?
2. **Starting point**: only an idea / a finished script / their own footage?
3. **Language + voice**: default English with the free voice; offer Hindi, Kannada, Marathi, Tamil, Telugu, Bengali, Spanish, etc. (see `yt-voiceover`).

## Pipeline - 30 skills across the full creator lifecycle
| Phase | Skill | Output |
|---|---|---|
| Strategy & Planning | `yt-research` | `research.json` (YouTube Autocomplete keywords + scored angles) |
| Strategy & Planning | `yt-hooks` | `hooks.json` (first 3s/15s retention score + variants) |
| Strategy & Planning | `yt-script` | `script.txt`, `shots.json` |
| Strategy & Planning | `yt-packaging` | `packaging.json` (title + thumbnail non-overlap & legibility lint) |
| Strategy & Planning | `yt-brand` | `brand.json` (channel colors, font, style, voice defaults) |
| Strategy & Planning | `yt-calendar` | `calendar.json` (batch schedule slots & UTC timestamps) |
| Production & Editing | `yt-voiceover` | `voice.mp3` (`edge-tts`, offline `kokoro`, OS speech, `piper`, ElevenLabs) + 2-host `dialogue_tts.py` |
| Production & Editing | `yt-music-sfx` | Offline CC0 mood music (`lofi`, `cinematic`, `corporate`, `energetic`, `ambient`, `indian_drone`) + `licences.json` |
| Production & Editing | `yt-stock-media` | `assets/*`, `licences.json` (Pexels, Pixabay, Wikimedia Commons + offline cards) |
| Production & Editing | `yt-edl` | `edl.json` (pattern interrupts) + `storyboard.png` / `storyboard.html` contact sheet |
| Production & Editing | `faceless-shorts` / `stickman` | optional visual scene generator if installed |
| Production & Editing | `yt-edit` | `raw.mp4` (`silence_cut`, `reframe`, `smart_reframe`, `assemble`, `slides`, `sfx`, `motion_overlay`) |
| Production & Editing | `yt-captions` | `words.json`, `.srt`, `.ass`, `final.mp4` (`pill`, `pop`, `karaoke`, `classic` + `--keywords`) |
| Production & Editing | `yt-thumbnail` | 4 A/B JPGs (`1280x720 < 2 MB`) + 2x2 `thumbs_compare_grid.jpg` |
| QA & Distribution | `yt-compliance` | `compliance_report.json` / `.md` (licences, AI disclosure, claim risks, originality score) |
| QA & Distribution | `yt-qa` | pre-upload LUFS, black-frame, resolution, SRT check + `qa_report.json` |
| QA & Distribution | `yt-seo` | `seo.md`, `tags.json` (`seo_pack.py`), validated `chapters` |
| QA & Distribution | `yt-community` | `community_pack.md` / `.json` (polls, teaser posts, pinned comments, reply templates) |
| QA & Distribution | `yt-shorts-clipper` | `short_*.mp4` from long videos/podcasts |
| QA & Distribution | `yt-localize` | batch localized sibling projects (`--langs hi,kn,mr,ta,te,es...`) |
| QA & Distribution | `yt-repurpose` | `posts.md`, `safezone_preview.png`, optional `square_1080x1080.mp4` |
| QA & Distribution | `yt-upload` | YouTube Data API upload, `--dry-run`, `--extra-captions` & scheduling |
| Post-Publish Growth | `yt-retention` | `retention_report.json` + visual `pacing_chart.png` X-ray |
| Post-Publish Growth | `yt-analytics` | `analytics_summary.json` + `revenue_est.py` 12-month forecast |
| Post-Publish Growth | `yt-ab-lab` | Bayesian A/B/C/D winner probability & Wilson 95% CIs |
| Post-Publish Growth | `yt-competitor` | Outlier breakout videos (>2× median) & winning title keywords |
| Post-Publish Growth | `yt-series` | Binge-loop playlist flowchart & end-screen bridge scripts |
| Monetization & Tools | `yt-sponsor` | Sponsor rate card, HTML/MD media kit & 30s ad-read template |
| Monetization & Tools | `yt-audio-master` | Broadcast FFmpeg mastering (`-16 LUFS`, EQ, denoise, limiter) |
| Monetization & Tools | `yt-mcp` | Zero-dependency stdio JSON-RPC MCP server (`mcp_server.py`) |

## Fast paths
- **Faceless video from a script**: `python skills/youtube-autopilot/scripts/autopilot.py new NAME --format shorts`, write `script.txt`, optionally drop images/clips in `assets/` (if empty, clean beat slides are auto-generated), then `python skills/youtube-autopilot/scripts/autopilot.py build NAME`.
- **Creator's own recording**: `python skills/youtube-autopilot/scripts/autopilot.py polish recording.mp4 --format shorts` (removes silence, reframes to vertical, burns captions).
- **Anything custom**: call the individual skill scripts directly; each has `--help`.
- **Offline / no assets**: `tts.py` defaults to `auto` (Edge TTS with automatic fallback to local OS speech) and `assemble.py` auto-generates beat slides from `script.txt` if `assets/` is empty — always try building instead of stopping at text.

## Rules
- Always create a project folder and keep every output inside it. Finish by putting final files in `ready_to_upload/` (video, captions.srt, thumbnails, seo.md).
- Never upload without explicit confirmation, and default to **private**.
- Never claim an edit succeeded without checking the output file exists; extract a frame (`ffmpeg -ss 2 -i out.mp4 -frames:v 1 f.png`) and look at it for captions/thumbnails.
- Use only content the creator owns or has rights to. For music, only royalty-free or user-supplied tracks.
- Be honest about limits: this automates the production grind, not taste. Give the creator 2-3 options on hook, title, and thumbnail instead of one.
