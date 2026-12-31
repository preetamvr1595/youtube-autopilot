#!/usr/bin/env python3
"""One-command FFmpeg broadcast voice & podcast mastering with before/after LUFS metrics.

  python audio_master.py raw.wav mastered.mp3 --preset shorts_punch [--report audio_report.json]
  python audio_master.py --list-presets
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

PRESETS = {
    "shorts_punch": "highpass=f=85,afftdn=nf=-25,equalizer=f=220:width_type=o:w=1.2:g=2.0,equalizer=f=3600:width_type=o:w=1.4:g=3.2,acompressor=threshold=-20dB:ratio=4:attack=8:release=140,loudnorm=I=-14:TP=-1.2:LRA=8,alimiter=limit=0.95",
    "podcast_warm": "highpass=f=75,afftdn=nf=-28,equalizer=f=160:width_type=o:w=1.0:g=3.0,equalizer=f=4200:width_type=o:w=1.6:g=2.0,acompressor=threshold=-22dB:ratio=3:attack=15:release=220,loudnorm=I=-16:TP=-1.5:LRA=11,alimiter=limit=0.95",
    "hindi_clear": "highpass=f=90,afftdn=nf=-26,equalizer=f=280:width_type=o:w=1.1:g=1.5,equalizer=f=2900:width_type=o:w=1.3:g=3.5,acompressor=threshold=-21dB:ratio=3.5:attack=10:release=160,loudnorm=I=-15:TP=-1.5:LRA=9,alimiter=limit=0.95",
    "asmr_clean": "highpass=f=60,afftdn=nf=-32,equalizer=f=6500:width_type=o:w=1.5:g=1.8,acompressor=threshold=-26dB:ratio=2:attack=25:release=280,loudnorm=I=-18:TP=-1.8:LRA=12,alimiter=limit=0.95",
    "broadcast_doc": "highpass=f=80,afftdn=nf=-24,equalizer=f=190:width_type=o:w=1.0:g=2.2,equalizer=f=3800:width_type=o:w=1.2:g=2.5,acompressor=threshold=-20dB:ratio=3.2:attack=12:release=190,loudnorm=I=-16:TP=-1.0:LRA=10,alimiter=limit=0.95",
}


def measure_lufs(path):
    r = subprocess.run(
        ["ffmpeg", "-i", str(path), "-af", "ebur128=framelog=quiet", "-f", "null", "-"],
        capture_output=True, text=True,
    )
    m = re.findall(r"I:\s*(-?[\d.]+)\s*LUFS", r.stderr)
    return round(float(m[-1]), 2) if m else None


def master_audio(inp, out, preset="shorts_punch"):
    if preset not in PRESETS:
        raise ValueError(f"Unknown preset: {preset}")
    before = measure_lufs(inp)
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    r = subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-i", str(inp), "-af", PRESETS[preset], str(out)],
        capture_output=True, text=True,
    )
    if r.returncode != 0:
        sys.exit(f"audio_master failed:\n{r.stderr[-1200:]}")
    after = measure_lufs(out)
    return {"input": str(inp), "output": str(out), "preset": preset, "before_lufs": before, "after_lufs": after}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("inp", nargs="?")
    ap.add_argument("out", nargs="?")
    ap.add_argument("--preset", choices=list(PRESETS.keys()), default="shorts_punch")
    ap.add_argument("--report", help="optional JSON report path")
    ap.add_argument("--list-presets", action="store_true")
    a = ap.parse_args()

    if a.list_presets:
        for k in PRESETS:
            print(f"{k:16s} — {PRESETS[k][:72]}...")
        return
    if not a.inp or not a.out:
        ap.error("provide input and output audio paths (or --list-presets)")

    rep = master_audio(a.inp, a.out, a.preset)
    print(f"Mastered ({a.preset}): {rep['before_lufs']} -> {rep['after_lufs']} LUFS  -> {a.out}")
    if a.report:
        Path(a.report).write_text(json.dumps(rep, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
