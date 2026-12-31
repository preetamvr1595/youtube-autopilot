#!/usr/bin/env python3
"""Tests for v0.5.0 visual, audio, caption & thumbnail engines."""
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"


def run(cmd, cwd):
    r = subprocess.run([str(c) for c in cmd], cwd=cwd, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout)
        print(r.stderr, file=sys.stderr)
        sys.exit(r.returncode)
    return r


def main():
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        # Base synthetic audio + video
        run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "sine=frequency=440:duration=2", str(tmp / "voice.wav")], tmp)
        run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "testsrc=duration=2.5:size=640x360:rate=24",
             "-f", "lavfi", "-i", "sine=frequency=330:duration=2.5", "-c:v", "libx264", "-c:a", "aac", str(tmp / "clip.mp4")], tmp)

        # 1. kinetic_text.py
        run([sys.executable, SKILLS / "yt-edit/scripts/kinetic_text.py", "Stop wasting hours", "kin.mp4", "--dur", "1.0", "--fps", "12"], tmp)
        assert (tmp / "kin.mp4").stat().st_size > 2000

        # 2. audiogram.py
        run([sys.executable, SKILLS / "yt-edit/scripts/audiogram.py", "voice.wav", "ag.mp4", "--title", "Episode 1", "--format", "square"], tmp)
        assert (tmp / "ag.mp4").stat().st_size > 5000

        # 3. broll_mapper.py
        assets = tmp / "assets"
        assets.mkdir()
        Image.new("RGB", (640, 360), (40, 90, 140)).save(assets / "coding_laptop.png")
        Image.new("RGB", (640, 360), (140, 50, 80)).save(assets / "coffee_timer.png")
        (tmp / "script.txt").write_text("Write Python on your laptop. Then run a focused timer.", encoding="utf-8")
        run([sys.executable, SKILLS / "yt-edit/scripts/broll_mapper.py", "script.txt", "assets", "--duration", "12", "--out", "shots.json"], tmp)
        shots = json.loads((tmp / "shots.json").read_text(encoding="utf-8"))
        assert len(shots) == 2 and "coding_laptop" in shots[0]["file"]

        # 4. jumpcut_zoom.py
        run([sys.executable, SKILLS / "yt-edit/scripts/jumpcut_zoom.py", "clip.mp4", "zoom.mp4", "--interval", "1.0", "--zoom", "1.14"], tmp)
        assert (tmp / "zoom.mp4").stat().st_size > 2000

        # 5. intro_outro.py
        run([sys.executable, SKILLS / "yt-edit/scripts/intro_outro.py", "intro", "--channel", "TECH", "--dur", "1.0", "--out", "intro.mp4"], tmp)
        assert (tmp / "intro.mp4").stat().st_size > 2000

        # 6. color_grade.py
        run([sys.executable, SKILLS / "yt-edit/scripts/color_grade.py", "clip.mp4", "graded.mp4", "--preset", "teal_orange", "--compare", "cmp.png"], tmp)
        assert (tmp / "graded.mp4").stat().st_size > 2000 and (tmp / "cmp.png").stat().st_size > 1000

        # 7. thumbnail_strip.py
        run([sys.executable, SKILLS / "yt-edit/scripts/thumbnail_strip.py", "clip.mp4", "--out-dir", "frames", "--samples", "4", "--top", "2"], tmp)
        assert (tmp / "frames/candidates_strip.jpg").stat().st_size > 1000

        # 8. thumb_preview_feed.py
        Image.new("RGB", (1280, 720), (20, 40, 80)).save(tmp / "thumb.jpg")
        run([sys.executable, SKILLS / "yt-thumbnail/scripts/thumb_preview_feed.py", "thumb.jpg", "--title", "Test Title", "--out", "feed.png"], tmp)
        assert (tmp / "feed.png").stat().st_size > 5000

        # 9. translate_srt.py
        (tmp / "en.srt").write_text("1\n00:00:00,000 --> 00:00:02,000\nHello creator world.\n", encoding="utf-8")
        (tmp / "hi.srt").write_text("1\n00:00:00,000 --> 00:00:02,000\nनमस्ते क्रिएटर्स।\n", encoding="utf-8")
        run([sys.executable, SKILLS / "yt-captions/scripts/translate_srt.py", "shift", "en.srt", "en_s.srt", "--ms", "500"], tmp)
        run([sys.executable, SKILLS / "yt-captions/scripts/translate_srt.py", "convert", "en.srt", "en.vtt"], tmp)
        run([sys.executable, SKILLS / "yt-captions/scripts/translate_srt.py", "audit", "en.srt"], tmp)
        df = run([sys.executable, SKILLS / "yt-captions/scripts/translate_srt.py", "diff", "en.srt", "hi.srt"], tmp)
        assert json.loads(df.stdout)["aligned"] is True and "WEBVTT" in (tmp / "en.vtt").read_text(encoding="utf-8")

        # 10. bilingual_ass.py
        run([sys.executable, SKILLS / "yt-captions/scripts/bilingual_ass.py", "en.srt", "hi.srt", "bi.ass"], tmp)
        assert "Style: Bot" in (tmp / "bi.ass").read_text(encoding="utf-8")

        # 11. highlight_terms.py
        hl = run([sys.executable, SKILLS / "yt-captions/scripts/highlight_terms.py", "--script", "script.txt", "--top", "4"], tmp)
        assert "python" in hl.stdout.lower()

    print("ALL V0.5.0 ENGINE TESTS PASSED")


if __name__ == "__main__":
    main()
