#!/usr/bin/env python3
"""Generate offline CC0 synthesized transition & emphasis SFX WAV files (no external assets needed).

  python sfx.py generate --out-dir sfx/
  python sfx.py cue whoosh out_whoosh.wav
  python sfx.py mix voice.mp3 out_sfx.mp3 --edl edl.json
"""
import argparse
import json
import math
import random
import struct
import subprocess
import tempfile
import wave
from pathlib import Path

SR = 44100
CUES = ("whoosh", "pop", "chime", "riser", "subdrop")


def _write_wav(samples, path, sr=SR):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    peak = max((abs(s) for s in samples), default=1.0) or 1.0
    scale = min(1.0, 0.92 / peak)
    frames = bytearray()
    for s in samples:
        val = max(-32767, min(32767, int(s * scale * 32767)))
        frames += struct.pack("<h", val)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(bytes(frames))


def synth_cue(kind, dur=None):
    """Synthesize a clean mono float sample list for a given SFX cue type."""
    rng = random.Random(42)
    if kind == "pop":
        d = dur or 0.14
        n = int(SR * d)
        out = []
        phase = 0.0
        for i in range(n):
            t = i / SR
            env = math.exp(-t * 36.0) * min(1.0, t / 0.004)
            freq = 620.0 * math.exp(-t * 14.0) + 140.0
            phase += 2.0 * math.pi * freq / SR
            out.append(math.sin(phase) * env * 0.85)
        return out

    if kind == "whoosh":
        d = dur or 0.42
        n = int(SR * d)
        out = []
        lp = 0.0
        for i in range(n):
            t = i / n
            env = math.sin(math.pi * t) ** 1.6
            alpha = 0.04 + 0.22 * math.sin(math.pi * t)
            lp = lp + alpha * (rng.uniform(-1.0, 1.0) - lp)
            tone = 0.18 * math.sin(2.0 * math.pi * (120.0 + 180.0 * t) * (i / SR))
            out.append((lp * 1.4 + tone) * env * 0.75)
        return out

    if kind == "chime":
        d = dur or 0.55
        n = int(SR * d)
        freqs = (523.25, 659.25, 783.99, 1046.50)
        return [
            sum(math.sin(2.0 * math.pi * f * (i / SR)) / len(freqs) for f in freqs)
            * min(1.0, (i / SR) / 0.008)
            * math.exp(-(i / SR) * 5.8)
            * 0.8
            for i in range(n)
        ]

    if kind == "riser":
        d = dur or 0.80
        n = int(SR * d)
        out, phase = [], 0.0
        for i in range(n):
            u = i / n
            freq = 130.0 * (4.0 ** u)
            phase += 2.0 * math.pi * freq / SR
            env = (u ** 2.2) * (1.0 - max(0.0, (u - 0.92) / 0.08))
            out.append((0.7 * math.sin(phase) + 0.2 * rng.uniform(-1.0, 1.0)) * env * 0.65)
        return out

    if kind == "subdrop":
        d = dur or 0.48
        n = int(SR * d)
        out, phase = [], 0.0
        for i in range(n):
            t = i / SR
            freq = 140.0 * math.exp(-t * 4.5) + 42.0
            phase += 2.0 * math.pi * freq / SR
            env = min(1.0, t / 0.005) * math.exp(-t * 5.5)
            out.append(math.sin(phase) * env * 0.9)
        return out

    raise ValueError(f"Unknown cue: {kind}")


def mix_sfx(voice_path, edl_path, out_path, vol=0.28):
    """Overlay pop/whoosh cues at EDL beat timestamps on top of voice audio."""
    edl = json.loads(Path(edl_path).read_text(encoding="utf-8"))
    cues = [item for item in edl if float(item.get("time", 0.0)) > 0.2]
    if not cues:
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(voice_path), str(out_path)], check=True)
        return 0

    with tempfile.TemporaryDirectory() as td:
        tdir = Path(td)
        cue_files = {}
        for kind in ("pop", "whoosh", "chime"):
            p = tdir / f"{kind}.wav"
            _write_wav(synth_cue(kind), p)
            cue_files[kind] = p

        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", str(voice_path)]
        chains = []
        mix_labels = ["[0:a]"]
        for idx, item in enumerate(cues[:24], 1):
            action = str(item.get("action", "")).lower()
            kind = "whoosh" if "cut" in action or "broll" in action else ("chime" if "hook" in action else "pop")
            delay_ms = max(0, int(round(float(item["time"]) * 1000)))
            cmd += ["-i", str(cue_files[kind])]
            chains.append(f"[{idx}:a]adelay={delay_ms}|{delay_ms},volume={vol:.2f}[sfx{idx}]")
            mix_labels.append(f"[sfx{idx}]")

        n_inputs = len(mix_labels)
        chains.append(f"{''.join(mix_labels)}amix=inputs={n_inputs}:duration=first:normalize=0,"
                      "alimiter=limit=0.95[aout]")
        subprocess.run(
            cmd + ["-filter_complex", ";".join(chains), "-map", "[aout]", str(out_path)],
            check=True,
        )
    return min(len(cues), 24)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    g = sub.add_parser("generate", help="generate all built-in CC0 synth SFX WAVs")
    g.add_argument("--out-dir", default="sfx")

    c = sub.add_parser("cue", help="generate one named SFX WAV")
    c.add_argument("kind", choices=CUES)
    c.add_argument("out")
    c.add_argument("--dur", type=float)

    m = sub.add_parser("mix", help="overlay EDL beat SFX cues onto a voice track")
    m.add_argument("voice")
    m.add_argument("out")
    m.add_argument("--edl", required=True)
    m.add_argument("--vol", type=float, default=0.28)

    a = ap.parse_args()
    if a.cmd == "generate":
        for kind in CUES:
            _write_wav(synth_cue(kind), Path(a.out_dir) / f"{kind}.wav")
        print(f"Generated {len(CUES)} CC0 SFX WAVs -> {a.out_dir}/")
    elif a.cmd == "cue":
        _write_wav(synth_cue(a.kind, a.dur), a.out)
        print(f"Saved {a.out} ({a.kind})")
    elif a.cmd == "mix":
        count = mix_sfx(a.voice, a.edl, a.out, a.vol)
        print(f"Mixed {count} SFX cues -> {a.out}")


if __name__ == "__main__":
    main()
