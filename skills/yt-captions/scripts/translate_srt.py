#!/usr/bin/env python3
"""Offline SRT subtitle toolkit: time-shift, CPS readability audit, SRT->VTT/TXT export, cue diff check.

  python translate_srt.py shift captions.srt out.srt --ms 500
  python translate_srt.py audit captions.srt --max-cps 20
  python translate_srt.py convert captions.srt out.vtt
  python translate_srt.py diff captions_en.srt captions_hi.srt
"""
import argparse
import json
import re
from pathlib import Path

TS_RE = re.compile(r"(\d{2}):(\d{2}):(\d{2}),(\d{3})\s*-->\s*(\d{2}):(\d{2}):(\d{2}),(\d{3})")


def _to_ms(h, m, s, ms):
    return ((int(h) * 60 + int(m)) * 60 + int(s)) * 1000 + int(ms)


def _fmt_ms(ms, sep=","):
    ms = max(0, int(round(ms)))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d}{sep}{ms:03d}"


def parse_srt(path):
    blocks = re.split(r"\r?\n\r?\n+", Path(path).read_text(encoding="utf-8").strip())
    cues = []
    for b in blocks:
        lines = [l.strip() for l in b.splitlines() if l.strip()]
        if len(lines) >= 2:
            m = TS_RE.search(lines[1] if "-->" in lines[1] else lines[0])
            if not m:
                continue
            start = _to_ms(*m.groups()[:4])
            end = _to_ms(*m.groups()[4:])
            txt_lines = lines[2:] if "-->" in lines[1] else lines[1:]
            cues.append({"start": start, "end": end, "text": " ".join(txt_lines)})
    return cues


def write_srt(cues, path):
    out = [f"{i}\n{_fmt_ms(c['start'])} --> {_fmt_ms(c['end'])}\n{c['text']}\n" for i, c in enumerate(cues, 1)]
    Path(path).write_text("\n".join(out), encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    sh = sub.add_parser("shift")
    sh.add_argument("inp"); sh.add_argument("out"); sh.add_argument("--ms", type=int, required=True)

    au = sub.add_parser("audit")
    au.add_argument("inp"); au.add_argument("--max-cps", type=float, default=20.0)

    cv = sub.add_parser("convert")
    cv.add_argument("inp"); cv.add_argument("out")

    df = sub.add_parser("diff")
    df.add_argument("src"); df.add_argument("translated")

    a = ap.parse_args()
    if a.cmd == "shift":
        cues = parse_srt(a.inp)
        for c in cues:
            c["start"] = max(0, c["start"] + a.ms)
            c["end"] = max(c["start"] + 100, c["end"] + a.ms)
        write_srt(cues, a.out)
        print(f"Shifted {len(cues)} cues by {a.ms:+d}ms -> {a.out}")
    elif a.cmd == "audit":
        cues = parse_srt(a.inp)
        overlaps, fast = 0, 0
        for i, c in enumerate(cues):
            dur_s = max(0.1, (c["end"] - c["start"]) / 1000.0)
            if len(c["text"]) / dur_s > a.max_cps:
                fast += 1
            if i > 0 and c["start"] < cues[i - 1]["end"]:
                overlaps += 1
        print(json.dumps({"cues": len(cues), "overlaps": overlaps, "too_fast_cues": fast, "max_cps": a.max_cps}, indent=2))
    elif a.cmd == "convert":
        cues = parse_srt(a.inp)
        dest = Path(a.out)
        if dest.suffix.lower() == ".vtt":
            lines = ["WEBVTT\n"] + [f"{_fmt_ms(c['start'], '.')} --> {_fmt_ms(c['end'], '.')}\n{c['text']}\n" for c in cues]
            dest.write_text("\n".join(lines), encoding="utf-8")
        else:
            dest.write_text("\n".join(c["text"] for c in cues) + "\n", encoding="utf-8")
        print(f"Converted {len(cues)} cues -> {a.out}")
    elif a.cmd == "diff":
        c1, c2 = parse_srt(a.src), parse_srt(a.translated)
        print(json.dumps({"src_cues": len(c1), "translated_cues": len(c2), "aligned": len(c1) == len(c2)}, indent=2))


if __name__ == "__main__":
    main()
