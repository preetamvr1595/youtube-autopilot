# Comparison: YouTube Autopilot v0.5.0 vs Alternatives

| Feature | Prompt-Only Skill Repos | Typical Paid SaaS Stack | **YouTube Autopilot v0.5.0** |
|---|---|---|---|
| Price to start | Free | \$30–\$120+/month | **\$0 (MIT, local-first)** |
| Strategy skills (research, hooks, packaging, retention) | Yes (text only) | Partial | **Yes (30 original skills + CLI math)** |
| Local AI voiceover (70+ languages incl. Hindi/Kannada/Marathi) | No | Paid API | **Yes (`edge-tts`, `kokoro`, OS, `piper`)** |
| NotebookLM-style 2-host dialogue audio | No | Paid | **Yes (`dialogue_tts.py`)** |
| Offline CC0 procedural music (incl. `indian_drone`) | No | Stock subscription | **Yes (`compose_music.py`)** |
| Broadcast audio mastering (`-16 LUFS`, EQ, denoise) | No | Paid plugin | **Yes (`audio_master.py`)** |
| Word-level Whisper captions + **Dual-Language Stacked ASS** | No | Paid | **Yes (`pill`/`pop`/`karaoke` + `bilingual_ass.py`)** |
| Kinetic typography, audiograms, motion overlays, LUT-free grading | No | CapCut/AE/Remotion | **Yes (pure Python + FFmpeg)** |
| Bayesian A/B thumbnail statistical winner analyzer | No | Enterprise | **Yes (`ab_lab.py`)** |
| Built-in stdio MCP Server + Interactive Web Studio v3 | No | No | **Yes (`mcp_server.py` + `studio.py`)** |
