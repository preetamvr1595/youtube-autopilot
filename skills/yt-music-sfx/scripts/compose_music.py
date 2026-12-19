#!/usr/bin/env python3
"""Compose 100% offline, CC0 procedural background music beds by mood (pure Python stdlib).

  python compose_music.py --mood lofi --dur 30 --out assets/bgm.wav
  python compose_music.py --mood indian_drone --dur 45 --out assets/bgm.mp3
  python compose_music.py --list-moods
"""
import argparse
import json
import math
import random
import shutil
import struct
import subprocess
import tempfile
import wave
from pathlib import Path

SR = 44100
MOODS = {
    "lofi": "Warm Rhodes-style minor-9 chords + soft dusty groove (study, tech, tutorials)",
    "cinematic": "Slow evolving minor string pad + deep sub swell (stories, documentaries, hooks)",
    "corporate": "Bright plucked major-7th arpeggio + clean pulse (explainers, SaaS, reviews)",
    "energetic": "Upbeat pulsing synth bass + crisp kick/hat beat (lists, challenges, Shorts)",
    "ambient": "Airy harmonic slow-breathing drone pad (commentary, essays, calm narration)",
    "indian_drone": "Warm Sa-Pa-Sa tanpura-inspired harmonic drone (Hindi/Kannada/Indian storytelling)",
}

# Chord roots/intervals in Hz (A minor / C major family & Sa-Pa-Sa)
CHORDS = {
    "lofi": [[220.0, 261.63, 329.63, 392.0], [174.61, 220.0, 261.63, 329.63],
             [196.0, 246.94, 293.66, 392.0], [164.81, 196.0, 246.94, 329.63]],
    "cinematic": [[110.0, 164.81, 220.0, 261.63], [87.31, 130.81, 174.61, 220.0],
                  [98.0, 146.83, 196.0, 246.94], [82.41, 123.47, 164.81, 246.94]],
    "corporate": [[261.63, 329.63, 392.0, 493.88], [220.0, 261.63, 329.63, 392.0],
                  [174.61, 220.0, 261.63, 349.23], [196.0, 246.94, 293.66, 392.0]],
    "energetic": [[110.0, 220.0, 329.63], [130.81, 261.63, 392.0],
                  [146.83, 293.66, 440.0], [98.0, 196.0, 293.66]],
}


def _env_fade(i, n, sr=SR, fade_s=1.2):
    fi = min(n // 4, int(sr * fade_s))
    if fi <= 0:
        return 1.0
    if i < fi:
        return i / fi
    if i > n - fi:
        return max(0.0, (n - i) / fi)
    return 1.0


def synthesize_music(mood="lofi", dur=30.0, bpm=None, seed=7):
    """Return mono float samples in [-1, 1] for the requested mood and duration."""
    if mood not in MOODS:
        raise ValueError(f"Unknown mood '{mood}'. Choose from: {', '.join(MOODS)}")
    n = max(SR, int(SR * max(2.0, float(dur))))
    rng = random.Random(seed)
    out = [0.0] * n

    if mood == "ambient":
        freqs = (110.0, 164.81, 220.0, 261.63, 329.63)
        for i in range(n):
            t = i / SR
            lfo = 0.7 + 0.3 * math.sin(2.0 * math.pi * 0.11 * t)
            val = sum(math.sin(2.0 * math.pi * f * t + k * 0.6) * (0.85 - 0.1 * k) for k, f in enumerate(freqs))
            out[i] = (val / len(freqs)) * lfo * 0.55 * _env_fade(i, n)
        return out

    if mood == "indian_drone":
        # Warm Sa (C#3-ish 138.59Hz), Pa (207.65Hz), upper Sa (277.18Hz), lower Sa (69.3Hz)
        sa, pa, hi_sa, lo_sa = 138.59, 207.65, 277.18, 69.30
        cycle = max(2.2, 60.0 / (bpm or 72) * 3.0)
        for i in range(n):
            t = i / SR
            pos = t % cycle
            pluck_pa = math.exp(-((pos - 0.0) % cycle) * 1.4) if pos >= 0 else 0.0
            pluck_sa1 = math.exp(-((pos - cycle * 0.25) % cycle) * 1.3)
            pluck_sa2 = math.exp(-((pos - cycle * 0.50) % cycle) * 1.3)
            pluck_lo = math.exp(-((pos - cycle * 0.75) % cycle) * 1.1)
            # Jawari-inspired rich soft harmonic shimmer
            jawari = lambda f, tt: (
                0.55 * math.sin(2 * math.pi * f * tt)
                + 0.26 * math.sin(2 * math.pi * f * 2.002 * tt)
                + 0.12 * math.sin(2 * math.pi * f * 3.004 * tt)
                + 0.07 * math.sin(2 * math.pi * f * 4.006 * tt)
            )
            s = (0.38 * jawari(pa, t) * (0.45 + 0.55 * pluck_pa)
                 + 0.34 * jawari(hi_sa, t) * (0.45 + 0.55 * pluck_sa1)
                 + 0.32 * jawari(sa, t) * (0.55 + 0.45 * pluck_sa2)
                 + 0.30 * jawari(lo_sa, t) * (0.50 + 0.50 * pluck_lo))
            out[i] = s * 0.52 * _env_fade(i, n, fade_s=1.8)
        return out

    default_bpm = {"lofi": 76, "cinematic": 68, "corporate": 108, "energetic": 124}[mood]
    beat_sec = 60.0 / float(bpm or default_bpm)
    bar_sec = beat_sec * 4.0
    prog = CHORDS[mood]
    lp = 0.0

    for i in range(n):
        t = i / SR
        bar_idx = int(t / bar_sec)
        bar_t = t % bar_sec
        beat_t = t % beat_sec
        step_idx = int(t / (beat_sec / 2.0))
        step_t = t % (beat_sec / 2.0)
        chord = prog[bar_idx % len(prog)]
        val = 0.0

        if mood == "lofi":
            pad = sum(math.sin(2 * math.pi * f * t) + 0.2 * math.sin(4 * math.pi * f * t) for f in chord) / len(chord)
            chord_env = min(1.0, bar_t / 0.12) * math.exp(-bar_t * 0.35)
            # Soft muted kick on beats 0 & 2, subtle brushed noise on off-beats
            beat_in_bar = int(bar_t / beat_sec)
            kick = 0.35 * math.sin(2 * math.pi * (95 * math.exp(-beat_t * 18) + 42) * beat_t) * math.exp(-beat_t * 14) if beat_in_bar in (0, 2) else 0.0
            hat = rng.uniform(-1.0, 1.0) * math.exp(-step_t * 45) * 0.06
            crackle = rng.uniform(-1.0, 1.0) * 0.008
            raw = pad * chord_env * 0.65 + kick + hat + crackle
            lp = lp + 0.18 * (raw - lp)
            val = lp

        elif mood == "cinematic":
            swell = 0.55 + 0.45 * math.sin(math.pi * (bar_t / bar_sec))
            pad = sum(math.sin(2 * math.pi * f * t) + 0.25 * math.sin(2 * math.pi * (f * 1.003) * t) for f in chord) / len(chord)
            sub = 0.35 * math.sin(2 * math.pi * (chord[0] * 0.5) * t) * swell
            pulse = 0.08 * math.sin(2 * math.pi * chord[0] * t) * math.exp(-beat_t * 7.0)
            raw = pad * swell * 0.55 + sub + pulse
            lp = lp + 0.14 * (raw - lp)
            val = lp

        elif mood == "corporate":
            note = chord[step_idx % len(chord)]
            pluck = math.sin(2 * math.pi * note * t) * min(1.0, step_t / 0.008) * math.exp(-step_t * 8.5)
            bass = 0.22 * math.sin(2 * math.pi * (chord[0] * 0.5) * t) * math.exp(-beat_t * 3.5)
            shaker = rng.uniform(-1.0, 1.0) * math.exp(-step_t * 55) * 0.04
            val = (pluck * 0.45 + bass + shaker)

        elif mood == "energetic":
            bass_f = chord[0] * (1.0 if step_idx % 2 == 0 else 1.5)
            bass = (0.45 * math.sin(2 * math.pi * bass_f * t) + 0.15 * math.sin(4 * math.pi * bass_f * t)) * math.exp(-step_t * 7.0)
            kick = 0.48 * math.sin(2 * math.pi * (120 * math.exp(-beat_t * 24) + 46) * beat_t) * math.exp(-beat_t * 16)
            hat = rng.uniform(-1.0, 1.0) * math.exp(-step_t * 60) * (0.09 if step_idx % 2 == 1 else 0.03)
            lead_f = chord[(step_idx // 2) % len(chord)] * 2.0
            lead = 0.16 * math.sin(2 * math.pi * lead_f * t) * math.exp(-step_t * 10.0)
            val = (bass + kick + hat + lead) * 0.65

        out[i] = val * _env_fade(i, n, fade_s=1.0)
    return out


def save_audio(samples, out_path, sr=SR):
    dest = Path(out_path)
    dest.parent.mkdir(parents=True, exist_ok=True)
    peak = max((abs(s) for s in samples), default=1.0) or 1.0
    scale = min(1.0, 0.85 / peak)
    frames = bytearray()
    for s in samples:
        val = max(-32767, min(32767, int(s * scale * 32767)))
        frames += struct.pack("<h", val)

    if dest.suffix.lower() == ".wav":
        with wave.open(str(dest), "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(sr)
            wf.writeframes(bytes(frames))
        return dest

    if not shutil.which("ffmpeg"):
        fallback = dest.with_suffix(".wav")
        return save_audio(samples, fallback, sr)

    with tempfile.TemporaryDirectory() as td:
        tmp_wav = Path(td) / "music.wav"
        with wave.open(str(tmp_wav), "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(sr)
            wf.writeframes(bytes(frames))
        subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error", "-i", str(tmp_wav), "-c:a", "libmp3lame", "-b:a", "192k", str(dest)],
            check=True,
        )
    return dest


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--mood", choices=list(MOODS.keys()), default="lofi")
    ap.add_argument("--dur", type=float, default=30.0, help="duration in seconds")
    ap.add_argument("--bpm", type=int, help="optional tempo override")
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--out", default="assets/music_bg.wav")
    ap.add_argument("--list-moods", action="store_true")
    a = ap.parse_args()

    if a.list_moods:
        for k, desc in MOODS.items():
            print(f"{k:14s} — {desc}")
        return

    samples = synthesize_music(a.mood, a.dur, a.bpm, a.seed)
    saved = save_audio(samples, a.out)
    # Also log CC0 attribution automatically if saving inside an assets/ folder
    if saved.parent.name == "assets":
        lic_file = saved.parent / "licences.json"
        entries = json.loads(lic_file.read_text(encoding="utf-8")) if lic_file.exists() else []
        if not any(isinstance(e, dict) and e.get("file") == saved.name for e in entries):
            entries.append({"file": saved.name, "source": "YouTube Autopilot Procedural Composer", "license": "CC0 (Self-Generated)", "mood": a.mood})
            lic_file.write_text(json.dumps(entries, indent=2), encoding="utf-8")
    print(f"Composed {a.dur:.1f}s '{a.mood}' CC0 track -> {saved}")


if __name__ == "__main__":
    main()
