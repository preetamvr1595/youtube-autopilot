#!/usr/bin/env python3
"""Integration tests for v0.3.0 features (offline SFX, rescaler, grid, SEO, QA JSON, dry-run, Studio HTML)."""
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
sys.path.insert(0, str(SKILLS / "youtube-autopilot" / "scripts"))
import studio  # noqa: E402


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

        # 1. yt-edit/sfx.py generate + cue + mix
        run([sys.executable, SKILLS / "yt-edit/scripts/sfx.py", "generate", "--out-dir", "sfx"], tmp)
        for name in ("whoosh.wav", "pop.wav", "chime.wav", "riser.wav", "subdrop.wav"):
            assert (tmp / "sfx" / name).stat().st_size > 1000, f"Empty {name}"

        run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "sine=frequency=440:duration=2", str(tmp / "voice.wav")], tmp)
        (tmp / "edl.json").write_text(json.dumps([{"time": 0.6, "action": "cut"}, {"time": 1.4, "action": "pop"}]), encoding="utf-8")
        run([sys.executable, SKILLS / "yt-edit/scripts/sfx.py", "mix", "voice.wav", "voice_sfx.wav", "--edl", "edl.json"], tmp)
        assert (tmp / "voice_sfx.wav").stat().st_size > 1000

        # 2. yt-script/rescale_shots.py
        (tmp / "shots.json").write_text(json.dumps([
            {"file": "a.png", "duration": 2.0},
            {"file": "b.png", "duration": 2.0},
        ]), encoding="utf-8")
        run([sys.executable, SKILLS / "yt-script/scripts/rescale_shots.py", "shots.json", "--audio", "voice.wav", "--out", "shots_scaled.json"], tmp)
        scaled = json.loads((tmp / "shots_scaled.json").read_text())
        assert abs(sum(s["duration"] for s in scaled) - 2.0) < 0.05

        # 3. yt-edit/reframe.py --mode auto --normalize
        run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "testsrc=duration=1.2:size=1280x720:rate=24",
             "-f", "lavfi", "-i", "sine=frequency=330:duration=1.2", "-c:v", "libx264", "-c:a", "aac", str(tmp / "wide.mp4")], tmp)
        run([sys.executable, SKILLS / "yt-edit/scripts/reframe.py", "wide.mp4", "vert.mp4", "--mode", "auto", "--normalize"], tmp)
        assert (tmp / "vert.mp4").stat().st_size > 1000

        # 4. yt-captions keyword highlighting
        (tmp / "words.json").write_text(json.dumps([
            {"word": "Three", "start": 0.0, "end": 0.4},
            {"word": "secret", "start": 0.4, "end": 0.8},
            {"word": "habits.", "start": 0.8, "end": 1.2},
        ]), encoding="utf-8")
        run([sys.executable, SKILLS / "yt-captions/scripts/captions.py", "--words-json", "words.json",
             "--out-dir", "cap_kw", "--style", "classic", "--keywords", "secret"], tmp)
        ass_txt = (tmp / "cap_kw/captions.ass").read_text(encoding="utf-8")
        assert "\\1c" in ass_txt

        # 5. yt-thumbnail 2x2 comparison grid
        run([sys.executable, SKILLS / "yt-thumbnail/scripts/thumbnail.py", "--title", "3 AI HABITS", "--out-dir", "thumbs"], tmp)
        assert (tmp / "thumbs/thumbs_compare_grid.jpg").stat().st_size > 5000

        # 6. yt-seo/seo_pack.py + yt-stock-media --fallback-cards
        (tmp / "script.txt").write_text("Stop wasting ten hours every week on manual edits.", encoding="utf-8")
        run([sys.executable, SKILLS / "yt-seo/scripts/seo_pack.py", "--title", "3 AI Habits", "--script", "script.txt", "--out-dir", "ready"], tmp)
        assert (tmp / "ready/seo.md").stat().st_size > 100
        assert len(json.loads((tmp / "ready/tags.json").read_text())["titles"]) == 5

        run([sys.executable, SKILLS / "yt-stock-media/scripts/stock.py", "neon desk, timer", "--out-dir", "stock_assets", "--fallback-cards"], tmp)
        assert len(json.loads((tmp / "stock_assets/licences.json").read_text())) == 2

        # 7. yt-qa --report-json & yt-upload --dry-run
        Image.new("RGB", (1280, 720), (30, 40, 60)).save(tmp / "ready/thumb_1_bold.jpg")
        import shutil
        shutil.copy(tmp / "vert.mp4", tmp / "ready/video.mp4")
        shutil.copy(tmp / "cap_kw/captions.srt", tmp / "ready/captions.srt")
        run([sys.executable, SKILLS / "yt-qa/scripts/qa.py", "ready", "--format", "shorts", "--report-json", "qa.json"], tmp)
        qa_data = json.loads((tmp / "qa.json").read_text())
        assert qa_data["passed"] is True and qa_data["resolution_ok"] is True

        dry = run([sys.executable, SKILLS / "yt-upload/scripts/upload.py", "ready/video.mp4",
                   "--title", "3 AI Habits", "--description-file", "ready/seo.md",
                   "--thumbnail", "ready/thumb_1_bold.jpg", "--captions", "ready/captions.srt",
                   "--extra-captions", "hi:ready/captions.srt", "--publish-at", "2026-12-20T14:00:00Z", "--dry-run"], tmp)
        assert json.loads(dry.stdout)["dry_run"] is True

        # 8. yt-localize --langs & yt-calendar mark/export-csv & yt-repurpose --export-square
        proj = tmp / "proj"
        proj.mkdir()
        (proj / "project.json").write_text(json.dumps({"title": "DEMO", "lang": "en", "stages_done": ["voice", "qa"]}), encoding="utf-8")
        (proj / "script.txt").write_text("Three tips for focus.", encoding="utf-8")
        run([sys.executable, SKILLS / "yt-localize/scripts/localize.py", str(proj), "--langs", "hi,kn,mr"], tmp)
        for lc in ("hi", "kn", "mr"):
            assert (tmp / f"proj-{lc}/project.json").exists()

        run([sys.executable, SKILLS / "yt-calendar/scripts/calendar_plan.py", "init", "--topics", "A,B", "--start", "2026-12-18", "--out", "cal.json"], tmp)
        run([sys.executable, SKILLS / "yt-calendar/scripts/calendar_plan.py", "mark", "cal.json", "--slot", "1", "--status", "built"], tmp)
        run([sys.executable, SKILLS / "yt-calendar/scripts/calendar_plan.py", "export-csv", "cal.json", "--out", "cal.csv"], tmp)
        assert "built" in (tmp / "cal.csv").read_text()

        run([sys.executable, SKILLS / "yt-repurpose/scripts/repurpose.py", "vert.mp4", "--title", "3 Tips", "--out-dir", "xp", "--export-square"], tmp)
        assert (tmp / "xp/square_1080x1080.mp4").stat().st_size > 1000

        # 9. Studio HTML renderer
        html_out = studio.render_dashboard_html(tmp)
        assert "YouTube Autopilot Studio" in html_out and "DEMO" in html_out

    print("ALL V0.3.0 FEATURE TESTS PASSED")


if __name__ == "__main__":
    main()
