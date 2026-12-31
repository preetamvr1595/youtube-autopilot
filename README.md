
<div align="center">

# 🎬 YouTube Autopilot

**30-Skill End-to-End YouTube Production, MCP Server & Growth Studio for Claude Code, Desktop & Cowork.**

**Research → Hooks → Script → AI Voice → Whisper Captions → FFmpeg Edit → Thumbnails → QA → Upload → Analytics.**

Free by default · Runs locally on Windows, macOS & Linux · Shorts + long videos · Hindi, Kannada, Marathi, Tamil, Telugu, English & 90+ languages

[![CI](https://github.com/preetamvr1595/youtube-autopilot/actions/workflows/ci.yml/badge.svg)](https://github.com/preetamvr1595/youtube-autopilot/actions)
[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/preetamvr1595/youtube-autopilot/blob/main/notebooks/youtube_autopilot_colab.ipynb)
![Version](https://img.shields.io/badge/version-v0.5.0-red)
![Skills](https://img.shields.io/badge/skills-30-blue)
![MCP](https://img.shields.io/badge/MCP-stdio%20server-purple)
![License](https://img.shields.io/badge/license-MIT-green)
![PRs welcome](https://img.shields.io/badge/PRs-welcome-brightgreen)

🌐 **[Project Website](https://preetamvr1595.github.io/youtube-autopilot/)** • 🔌 **[MCP Setup](docs/MCP_SETUP.md)** • ⚖️ **[Comparison](docs/COMPARISON.md)** • 🏗️ **[Architecture](docs/ARCHITECTURE.md)** • 🧪 **[Recipes](docs/RECIPES.md)** • 📖 **[30-Skill Reference](docs/SKILLS_REFERENCE.md)** • 📝 **[Changelog](CHANGELOG.md)**

[🌐 हिंदी में पढ़ें (Hindi README)](README.hi.md) · [🌐 मराठीत वाचा (Marathi README)](README.mr.md)

![demo](docs/demo.gif)

</div>

## What makes YouTube Autopilot different

Most YouTube skill packs stop at writing prompts or checklists. **YouTube Autopilot** gives you **both** creator strategy/analytics **and** real local media production (`FFmpeg` + `faster-whisper` + free AI TTS + Pillow)—turning a 1-line idea or raw video into a `ready_to_upload/` folder for **\$0/month**.

## 21 Skills Included

### 1. Strategy, Research & Packaging
| Skill | What it does |

|---|---|
| 🔍 **`yt-research`** | Mines real YouTube Autocomplete long-tail keywords (no API key) & scores topic ideas |
| 🪝 **`yt-hooks`** | Scores first 3s/15s hooks for filler intros, curiosity gaps & pacing |
| 📝 **`yt-script`** | Retention-tuned scripts, hook options & scene-by-scene `shots.json` |
| 🎯 **`yt-packaging`** | Lints title + thumbnail pairing for truncation, keyword overlap & `320px` phone legibility |
| 🎨 **`yt-brand`** | Reusable `brand.json` channel kit (accent color, font, caption style, voice) |
| 📅 **`yt-calendar`** | Batch content planner generating UTC `--publish-at` schedule slots |

### 2. Production & Editing
| Skill | What it does |
|---|---|
| 🎙️ **`yt-voiceover`** | Free AI voices (`edge-tts`), offline neural (`kokoro`), OS speech, `piper`, or ElevenLabs across Hindi, Kannada, Marathi, Tamil, Telugu, Bengali, Spanish & 70+ languages |
| 🎞️ **`yt-stock-media`** | Royalty-free B-roll from Pexels, Pixabay, or zero-key Wikimedia Commons + `licences.json` |
| 📋 **`yt-edl`** | Converts `words.json` into a time-coded Edit Decision List (`edl.json`) with pattern interrupts every 3–5s |
| ✂️ **`yt-edit`** | Silence & hesitation-filler removal, 16:9→9:16 reframe, auto-ducked music/ambient pad, `-16 LUFS` loudness, Ken Burns motion + `xfade` transitions, studio beat slides when `assets/` is empty |
| 💬 **`yt-captions`** | Whisper word-level timing → CapCut-style *pill* (with emoji pops), bounce *pop*, *karaoke*, or *classic* + `.srt` (HarfBuzz Indic & RTL support) |
| 🖼️ **`yt-thumbnail`** | 4 A/B variants (`1280×720`, `< 2 MB`), bundled `Anton` bold font, optional subject cutout |

### 3. QA, Distribution & Growth Analytics
| Skill | What it does |
|---|---|
| ✅ **`yt-qa`** | Automated pre-upload checks: resolution, duration, `-16 LUFS`, black frames, SRT & thumbnails |
| 🔎 **`yt-seo`** | Click-worthy titles, description, tags, validated chapters & pinned comment |
| 📱 **`yt-shorts-clipper`** | Long video/podcast → scored highlight candidates → captioned vertical Shorts |
| 🌍 **`yt-localize`** | Clones & preps multi-language dub/subtitle projects (`hi`, `kn`, `mr`, `ta`, `te`, `es`...) |
| 🔁 **`yt-repurpose`** | Cross-platform captions (Shorts, Reels, LinkedIn, X) + `safezone_preview.png` |
| 🚀 **`yt-upload`** | Official YouTube Data API v3 upload, scheduling, playlists & `--ai-content` disclosure |
| 📉 **`yt-retention`** | Audits YouTube retention CSV drop-offs & `words.json` speaking-pace / dead-air risks |
| 📊 **`yt-analytics`** | Parses YouTube Studio CSV exports to rank winners & low-CTR packaging opportunities |
| 🤖 **`youtube-autopilot`** | Master coordinator (`autopilot.py`: `doctor`, `new`, `build --from`, `polish`) |

## Install

**Try in browser (no install):** click the **Open in Colab** badge above.

**Claude Code**
```text
/plugin marketplace add preetamvr1595/youtube-autopilot
/plugin install youtube-autopilot@youtube-autopilot
```

**Claude Desktop / Cowork:** download `youtube-autopilot.zip` from [Releases](../../releases), add it as a plugin, and open a local workspace folder *(note: runs FFmpeg & Python locally, so use **Claude Code** or **Cowork**, not plain `claude.ai` web chat)*.

**Then, once (anywhere on your computer):**
```bash
pip install pillow faster-whisper edge-tts   # + install FFmpeg: https://ffmpeg.org/download.html
```

## Use it

Just talk to Claude:
- *"Make a 45-second Short in Hindi about 3 habits of rich people."*
- *"Score my hook, research keywords for 'python automation', and build a Short with pill captions."*
- *"Here's my recording. Cut silences and fillers, make it vertical, run QA, and check packaging."*
- *"Turn this 40-minute podcast into 5 Shorts."*

Or run the CLI directly:
```bash
python scripts/autopilot.py new my-video --format shorts --lang en --style pill
# write my-video/script.txt (assets/ is optional — auto-generates studio motion cards if empty)
python scripts/autopilot.py build my-video          # → my-video/ready_to_upload/
python scripts/autopilot.py polish recording.mp4    # your own footage → cut + vertical + captions + QA
```

Every script across all 21 skills works standalone and supports `--help`.

## Roadmap
- [x] Auto b-roll from free stock APIs (Pexels/Pixabay/Wikimedia)
- [x] Studio motion-graphic beat slides + `xfade` transitions + ambient pad
- [x] Active-word `pill` captions + emoji pops (thanks `@zaytrillinaudio`)
- [x] Pre-upload QA (`yt-qa`), brand kit (`yt-brand`), research, hooks, packaging lint, EDL, retention & analytics
- [ ] Face-tracking reframe for Shorts ([Issue #1](../../issues/1))
- [ ] Transition SFX (`whoosh`, `pop`, `ding`) ([Issue #3](../../issues/3))
- [ ] More regional README translations ([Issue #5](../../issues/5))

See [CONTRIBUTING.md](CONTRIBUTING.md) and our `good first issue` tickets in [Issues](../../issues).

## Responsible use
Only use footage, images, and music you have rights to. Disclose realistic AI-generated content per YouTube's policy (`--ai-content`). Don't clone voices without consent.

## License
MIT — Preetham V R
