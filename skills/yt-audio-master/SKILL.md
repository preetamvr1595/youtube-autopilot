---
name: yt-audio-master
description: One-command broadcast voice and podcast mastering pipeline using FFmpeg — highpass de-rumble, adaptive denoise, presence EQ, compression, true-peak limiter, and -16 LUFS loudness normalization with presets (shorts_punch, podcast_warm, hindi_clear, asmr_clean, broadcast_doc) plus before/after LUFS report JSON.
---

# Broadcast Audio Mastering Suite (`yt-audio-master`)

Turns raw mic recordings or TTS voiceovers into **studio-ready YouTube audio** with zero external plugins.

## Command
```bash
python skills/yt-audio-master/scripts/audio_master.py raw.wav mastered.mp3 --preset shorts_punch --report audio_report.json
python skills/yt-audio-master/scripts/audio_master.py --list-presets
```
