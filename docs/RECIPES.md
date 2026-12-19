# YouTube Autopilot — 1-Line Creator Recipes

Copy-paste recipes that work **100% locally with zero paid API keys**.

## 1. Faceless English Short (Progress Bar + Waveform + CC0 Lo-Fi + Pill Captions)
```bash
python scripts/autopilot.py new ai-habits --format shorts --lang en --style pill --mood lofi
# Edit ai-habits/script.txt, then:
python scripts/autopilot.py build ai-habits --sfx --progress-bar --waveform --cta "SUBSCRIBE" --resume
```

## 2. Hindi / Kannada / Marathi Story Short (Warm Indian Drone Music!)
```bash
python scripts/autopilot.py new study-hi --format shorts --lang hi --style pill --mood indian_drone
python scripts/autopilot.py build study-hi --sfx --progress-bar --resume
```
*(Swap `--lang hi` for `kn`, `mr`, `ta`, `te`, `bn`, `ml`, `gu`, or `es`.)*

## 3. NotebookLM-Style 2-Host AI Podcast Audio
```bash
# dialogue.txt contains:
# HOST: Why do most Shorts lose viewers in 2 seconds?
# GUEST: Because they open with "Hi guys" instead of a curiosity gap.
python skills/yt-voiceover/scripts/dialogue_tts.py dialogue.txt out/podcast.mp3 --lang en --pause 0.28
```

## 4. Compose Copyright-Free CC0 Background Music by Mood
```bash
python skills/yt-music-sfx/scripts/compose_music.py --list-moods
python skills/yt-music-sfx/scripts/compose_music.py --mood cinematic --dur 60 --out assets/music_bg.mp3
python skills/yt-music-sfx/scripts/compose_music.py --mood indian_drone --dur 45 --out assets/music_drone.wav
```

## 5. Saliency-Aware 16:9 → 9:16 Reframe + Preview
```bash
python skills/yt-edit/scripts/smart_reframe.py wide_podcast.mp4 short_vertical.mp4 --normalize --preview check_crop.png
```

## 6. Batch Faceless Channel Factory (Whole Week From 1 CSV!)
```bash
# topics.csv columns: title,script,format,lang,mood,caption_style
python scripts/autopilot.py batch topics.csv --out-root weekly_shorts --sfx
```

## 7. Interactive Web Studio v2 (Create, Preview & Download ZIP in Browser)
```bash
python scripts/autopilot.py studio --root . --port 8765
```

## 8. Pre-Upload Monetization, Copyright & AI-Disclosure Audit
```bash
python skills/yt-compliance/scripts/compliance.py ai-habits --format shorts --out out/compliance_report.json --md-out ready_to_upload/compliance_report.md
```
