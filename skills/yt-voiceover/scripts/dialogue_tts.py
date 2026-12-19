#!/usr/bin/env python3
"""Render NotebookLM-style 2-speaker podcast/explainer dialogue audio from a tagged script.

Input script format (one turn per line or block):
  HOST: Why are most Shorts losing viewers in 2 seconds?
  GUEST: Because they open with "Hi guys" instead of a curiosity gap.

  python dialogue_tts.py dialogue.txt out/dialogue.mp3 --lang en --engine auto
  python dialogue_tts.py dialogue.txt out/dialogue.mp3 --lang hi --pause 0.30
"""
import argparse
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

TTS_SCRIPT = Path(__file__).resolve().parent / "tts.py"

VOICE_PAIRS = {
    "en": ("en-US-AndrewNeural", "en-US-AvaNeural"),
    "hi": ("hi-IN-MadhurNeural", "hi-IN-SwaraNeural"),
    "kn": ("kn-IN-GaganNeural", "kn-IN-SapnaNeural"),
    "mr": ("mr-IN-ManoharNeural", "mr-IN-AarohiNeural"),
    "ta": ("ta-IN-ValluvarNeural", "ta-IN-PallaviNeural"),
    "te": ("te-IN-MohanNeural", "te-IN-ShrutiNeural"),
    "es": ("es-ES-AlvaroNeural", "es-ES-ElviraNeural"),
}


def parse_dialogue(text):
    """Parse SPEAKER: line entries into [{'speaker': ..., 'text': ...}, ...]."""
    turns = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        m = re.match(r"^([A-Za-z0-9_ ]{2,20}):\s*(.+)$", line)
        if m:
            turns.append({"speaker": m.group(1).strip().upper(), "text": m.group(2).strip()})
        elif turns:
            turns[-1]["text"] += " " + line
        else:
            turns.append({"speaker": "HOST", "text": line})
    return turns


def _probe_dur(path):
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        capture_output=True, text=True,
    )
    return float(r.stdout.strip()) if r.returncode == 0 and r.stdout.strip() else 0.0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("script", help="dialogue script file with HOST:/GUEST: lines")
    ap.add_argument("out", help="output audio file (.mp3 or .wav)")
    ap.add_argument("--lang", default="en")
    ap.add_argument("--engine", choices=["auto", "edge", "kokoro", "local", "piper", "elevenlabs"], default="auto")
    ap.add_argument("--voice-a", help="override speaker 1 voice")
    ap.add_argument("--voice-b", help="override speaker 2 voice")
    ap.add_argument("--pause", type=float, default=0.28, help="silence gap between speaker turns (sec)")
    ap.add_argument("--segments-out", help="optional JSON log of speaker turn timestamps")
    a = ap.parse_args()

    turns = parse_dialogue(Path(a.script).read_text(encoding="utf-8"))
    if not turns:
        sys.exit("No dialogue lines found. Use 'HOST: ...' and 'GUEST: ...' lines.")

    va, vb = VOICE_PAIRS.get(a.lang, VOICE_PAIRS["en"])
    if a.voice_a:
        va = a.voice_a
    if a.voice_b:
        vb = a.voice_b
    speakers = {}
    for t in turns:
        if t["speaker"] not in speakers:
            speakers[t["speaker"]] = va if len(speakers) % 2 == 0 else vb

    with tempfile.TemporaryDirectory() as td:
        tdir = Path(td)
        seg_files = []
        timeline = []
        cursor = 0.0
        pause_wav = tdir / "pause.wav"
        subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi",
             "-i", f"anullsrc=r=44100:cl=mono:d={a.pause:.2f}", str(pause_wav)],
            check=True,
        )

        for idx, turn in enumerate(turns):
            txt_f = tdir / f"turn_{idx:03}.txt"
            raw_f = tdir / f"turn_{idx:03}.wav"
            txt_f.write_text(turn["text"], encoding="utf-8")
            voice = speakers[turn["speaker"]]
            cmd = [sys.executable, str(TTS_SCRIPT), str(txt_f), str(raw_f),
                   "--engine", a.engine, "--lang", a.lang]
            if a.engine in ("edge", "auto"):
                cmd += ["--voice", voice]
            r = subprocess.run(cmd, capture_output=True, text=True)
            if r.returncode != 0 or not raw_f.exists():
                sys.exit(f"Dialogue turn {idx + 1} failed:\n{r.stderr or r.stdout}")
            norm_f = tdir / f"norm_{idx:03}.wav"
            subprocess.run(
                ["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw_f),
                 "-ar", "44100", "-ac", "1", str(norm_f)],
                check=True,
            )
            d = _probe_dur(norm_f)
            timeline.append({
                "index": idx + 1,
                "speaker": turn["speaker"],
                "voice": voice,
                "start": round(cursor, 3),
                "end": round(cursor + d, 3),
                "text": turn["text"],
            })
            cursor += d
            seg_files.append(norm_f)
            if idx < len(turns) - 1 and a.pause > 0:
                seg_files.append(pause_wav)
                cursor += a.pause

        lst = tdir / "concat.txt"
        lst.write_text("\n".join(f"file '{f.as_posix()}'" for f in seg_files), encoding="utf-8")
        out_p = Path(a.out)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), str(out_p)],
            check=True,
        )

    seg_out = Path(a.segments_out) if a.segments_out else out_p.with_suffix(".segments.json")
    seg_out.write_text(json.dumps(timeline, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Saved {len(turns)}-turn dialogue ({cursor:.1f}s) -> {out_p} + {seg_out}")


if __name__ == "__main__":
    main()
