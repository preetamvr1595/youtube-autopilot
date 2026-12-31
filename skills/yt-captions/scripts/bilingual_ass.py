#!/usr/bin/env python3
"""Generate dual-language stacked ASS subtitles (e.g. English top + Hindi/Kannada/Spanish bottom).

  python bilingual_ass.py en.srt hi.srt out_bilingual.ass --format shorts --font-secondary "Nirmala UI"
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import translate_srt  # noqa: E402


def _ass_ts(ms):
    cs = max(0, int(round(ms / 10.0)))
    h, cs = divmod(cs, 360000)
    m, cs = divmod(cs, 6000)
    s, cs = divmod(cs, 100)
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def build_bilingual_ass(primary_cues, secondary_cues, fmt="shorts", font_a="Arial", font_b="Nirmala UI", accent_hex="FFE600"):
    W, H = (1080, 1920) if fmt == "shorts" else (1920, 1080)
    sz_a = 68 if fmt == "shorts" else 48
    sz_b = 54 if fmt == "shorts" else 40
    mv_a = 580 if fmt == "shorts" else 135
    mv_b = 490 if fmt == "shorts" else 72
    acc = accent_hex.lstrip("#")
    bgr = f"&H00{acc[4:6]}{acc[2:4]}{acc[0:2]}"
    head = (
        f"[Script Info]\nScriptType: v4.00+\nPlayResX: {W}\nPlayResY: {H}\nWrapStyle: 0\n\n"
        "[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, "
        "Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
        f"Style: Top,{font_a},{sz_a},&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,5,2,2,50,50,{mv_a},1\n"
        f"Style: Bot,{font_b},{sz_b},{bgr},{bgr},&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,4,2,2,50,50,{mv_b},1\n\n"
        "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    )
    events = []
    for i, c in enumerate(primary_cues):
        events.append(f"Dialogue: 0,{_ass_ts(c['start'])},{_ass_ts(c['end'])},Top,,0,0,0,,{c['text']}")
        if i < len(secondary_cues):
            s = secondary_cues[i]
            events.append(f"Dialogue: 0,{_ass_ts(c['start'])},{_ass_ts(c['end'])},Bot,,0,0,0,,{s['text']}")
    return head + "\n".join(events) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("primary_srt")
    ap.add_argument("secondary_srt")
    ap.add_argument("out_ass")
    ap.add_argument("--format", choices=["shorts", "long"], default="shorts")
    ap.add_argument("--font-primary", default="Arial")
    ap.add_argument("--font-secondary", default="Nirmala UI")
    ap.add_argument("--accent", default="FFE600")
    a = ap.parse_args()

    c1 = translate_srt.parse_srt(a.primary_srt)
    c2 = translate_srt.parse_srt(a.secondary_srt)
    ass = build_bilingual_ass(c1, c2, a.format, a.font_primary, a.font_secondary, a.accent)
    Path(a.out_ass).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out_ass).write_text(ass, encoding="utf-8")
    print(f"Saved dual-language ASS ({len(c1)}/{len(c2)} cues) -> {a.out_ass}")


if __name__ == "__main__":
    main()
