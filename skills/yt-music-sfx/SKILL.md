---
name: yt-music-sfx
description: Compose 100% offline, copyright-free (CC0) procedural background music beds by mood — lofi, cinematic, corporate, energetic, ambient, and indian_drone (warm tanpura-inspired fifth drone for Hindi/Kannada/Indian storytelling) — plus SFX pairing via yt-edit/sfx.py. Use whenever a video needs safe background music with zero copyright claims or API keys.
---

# Offline CC0 Procedural Music & SFX Composer

Generates original, royalty-free, loop-ready background music **100% offline** using pure Python math synthesis — zero external downloads, zero Content ID copyright claims, zero API keys.

## Commands
```bash
# List moods
python skills/yt-music-sfx/scripts/compose_music.py --list-moods

# Generate 30s background track matched to video mood (WAV or MP3 via FFmpeg)
python skills/yt-music-sfx/scripts/compose_music.py --mood lofi --dur 30 --out assets/music_bg.wav
python skills/yt-music-sfx/scripts/compose_music.py --mood indian_drone --dur 45 --bpm 72 --out assets/music_bg.mp3
python skills/yt-music-sfx/scripts/compose_music.py --mood cinematic --dur 60 --out assets/music_cinematic.wav
```

## Available Moods
| Mood | Vibe | Best For |
|---|---|---|
| `lofi` | Warm electric chords + dusty soft groove | Tutorials, study tips, coding Shorts |
| `cinematic` | Evolving minor string pad + deep sub swell | Stories, documentaries, dramatic hooks |
| `corporate` | Bright plucked major-7th arpeggio | Tech reviews, SaaS demos, explainers |
| `energetic` | Upbeat synth bass + soft kick/hat pulse | Lists, challenges, fast Shorts |
| `ambient` | Minimal airy harmonic drone | Focus, voiceovers, calm essays |
| `indian_drone` | Warm Sa–Pa–Sa tanpura-inspired harmonic drone | Hindi, Kannada, Marathi, Tamil, Telugu creators |

## Tip
Pair with `skills/yt-edit/scripts/sfx.py` (`whoosh`, `pop`, `chime`, `riser`, `subdrop`) and `mix_music.py` / `assemble.py --music ...` for auto-ducked broadcast audio!
