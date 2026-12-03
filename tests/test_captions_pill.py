#!/usr/bin/env python3
"""Unit tests for the `pill` caption style in captions.py.

No network, no models, no ffmpeg: build_ass works on word timings alone.
Run: python3 tests/test_captions_pill.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills" / "yt-captions" / "scripts"))

from captions import STYLES, build_ass  # noqa: E402

WORDS = [{"word": w, "start": i * 0.4, "end": i * 0.4 + 0.35}
         for i, w in enumerate("this is a quick fire test of the pill style here".split())]

TAG_RE = re.compile(r"\{[^}]*\}")


def events(ass):
    return [l for l in ass.splitlines() if l.startswith("Dialogue:")]


def plain_text(ev):
    return " ".join(TAG_RE.sub("", ev.split(",,", 1)[1]).replace("🔥", "").split())


def test_style_registered():
    assert "pill" in STYLES, STYLES


def test_pill_style_line_is_opaque_box():
    ass = build_ass(WORDS, "shorts", "pill")
    pill = [l for l in ass.splitlines() if l.startswith("Style: Pill,")]
    assert len(pill) == 1, ass
    fields = pill[0].split(",")
    assert fields[15] == "3", f"BorderStyle should be 3 (opaque box): {pill[0]}"


def test_lines_are_two_to_four_words():
    ass = build_ass(WORDS, "shorts", "pill")
    seen = set()
    for ev in events(ass):
        text = plain_text(ev).replace("🔥", "").strip()
        n = len(text.split())
        assert 2 <= n <= 4, f"line has {n} words: {text!r}"
        seen.add(text)
    assert len(seen) == 4  # 11 words -> 3 + 3 + 3 + 2


def test_one_active_word_per_event():
    ass = build_ass(WORDS, "shorts", "pill")
    for ev in events(ass):
        assert ev.count("\\1c") == 1, ev
        assert "\\b1" in ev and "{\\r}" in ev, ev


def test_keyword_emoji_pop():
    ass = build_ass(WORDS, "shorts", "pill")
    with_emoji = [ev for ev in events(ass) if "🔥" in ev]
    assert len(with_emoji) == 1, with_emoji
    assert re.search(r"fire\{\\r\} 🔥", with_emoji[0]), with_emoji[0]


def test_per_line_override():
    ass = build_ass(WORDS, "shorts", "pill", per_line=2)
    counts = [len(plain_text(ev).replace("🔥", "").split()) for ev in events(ass)]
    assert all(n in (2, 3) for n in counts), counts  # tail line absorbs the 1-word orphan
    assert counts.count(2) >= 4


def test_other_styles_untouched():
    for style in ("pop", "karaoke", "classic"):
        ass = build_ass(WORDS, "shorts", style)
        assert "Style: Pill," not in ass, style
        assert "\\1c&H0000E6FF&\\b1" not in ass, style


if __name__ == "__main__":
    tests = [v for k, v in sorted(globals().items())
             if k.startswith("test_") and callable(v)]
    for t in tests:
        t()
        print(f"PASS {t.__name__}")
    print(f"{len(tests)} pill tests passed")
