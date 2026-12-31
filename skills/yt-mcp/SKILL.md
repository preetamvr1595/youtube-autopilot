---
name: yt-mcp
description: Run YouTube Autopilot as a local, zero-dependency Model Context Protocol (MCP) stdio JSON-RPC server so Claude Desktop, Cursor, Windsurf, and MCP clients can invoke YouTube production tools natively (doctor, hook scoring, SEO pack, compliance scan, CC0 music composition, community pack, A/B math, and revenue estimator).
---

# YouTube Autopilot MCP Server (`yt-mcp`)

Exposes YouTube Autopilot's core engines as a **zero-dependency stdio JSON-RPC 2.0 MCP server** — no extra pip packages required.

## Run
```bash
python skills/yt-mcp/scripts/mcp_server.py
```

## Tools Exposed
- `autopilot_doctor` — Checks FFmpeg, Pillow, Whisper, and TTS availability
- `score_hook` — Grades a 3s/15s opening hook
- `generate_seo` — Produces title variants, tags, hashtags, and pinned comment
- `audit_compliance` — Scans a project directory for licence, claim, AI-disclosure & originality risks
- `compose_music` — Synthesizes offline CC0 background music by mood (`lofi`, `cinematic`, `corporate`, `energetic`, `ambient`, `indian_drone`)
- `generate_community` — Creates polls, teasers, pinned comments, and bilingual reply templates
- `estimate_revenue` — Forecasts AdSense + sponsor revenue across conservative/realistic/breakout tiers
- `analyze_ab_test` — Computes statistical winner & confidence intervals for YouTube A/B tests

See `docs/MCP_SETUP.md` for Claude Desktop / Cursor / Windsurf JSON config snippets.
