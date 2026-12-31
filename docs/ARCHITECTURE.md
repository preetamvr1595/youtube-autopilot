# Architecture Overview — YouTube Autopilot v0.5.0

```mermaid
flowchart TD
    A["Idea / CSV / Dialogue Script"] --> B["Strategy Layer: research, trend_matrix, hooks, hook_rewrite, competitor, series"]
    B --> C["Audio Layer: tts, dialogue_tts, compose_music (CC0), sfx, audio_master"]
    B --> D["Visual Layer: stock, broll_mapper, slides, kinetic_text, audiogram, color_grade"]
    C --> E["Edit & Assembly: silence_cut, smart_reframe, jumpcut_zoom, assemble, motion_overlay, intro_outro"]
    D --> E
    E --> F["Captions Layer: Whisper words.json, pill/pop/karaoke, bilingual_ass, translate_srt, burn"]
    F --> G["Packaging & QA: thumbnail 2x2 grid, feed simulator, seo_pack, tag_dedup, compliance, qa"]
    G --> H["Distribution & Studio: export_bundle, upload (--dry-run), repurpose, community, sponsor, ab_lab, revenue_est"]
    I["MCP Server (yt-mcp)"] -.-> B
    I -.-> C
    I -.-> G
    J["Web Studio v3 (studio.py)"] -.-> H
```

Every component runs locally via Python 3.10+ and FFmpeg, with zero mandatory paid API keys.
