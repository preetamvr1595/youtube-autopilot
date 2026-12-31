#!/usr/bin/env python3
"""Tests for v0.5.0 growth analytics, brand/font diagnostics, presets, DX utilities, and Web Studio v3."""
import json
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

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

        # 1. yt-research/trend_matrix.py
        (tmp / "ideas.json").write_text(json.dumps([
            {"topic": "Whisper captions", "demand": 9, "effort": 3},
            {"topic": "Complex 3D rig", "demand": 4, "effort": 9},
        ]), encoding="utf-8")
        run([sys.executable, SKILLS / "yt-research/scripts/trend_matrix.py", "ideas.json", "--out-dir", "mat"], tmp)
        rows = json.loads((tmp / "mat/trend_matrix.json").read_text(encoding="utf-8"))
        assert rows[0]["quadrant"] == "QUICK_WIN" and (tmp / "mat/trend_matrix.png").stat().st_size > 2000

        # 2. yt-hooks/hook_rewrite.py
        run([sys.executable, SKILLS / "yt-hooks/scripts/hook_rewrite.py", "FFmpeg Shorts editing", "--out", "h10.json"], tmp)
        assert len(json.loads((tmp / "h10.json").read_text(encoding="utf-8"))) == 10

        # 3. yt-packaging/title_scorer.py
        run([sys.executable, SKILLS / "yt-packaging/scripts/title_scorer.py", "3 Free AI Habits That Save 10 Hours", "--out", "ts.json"], tmp)
        assert json.loads((tmp / "ts.json").read_text(encoding="utf-8"))[0]["score"] >= 75

        # 4. yt-seo/tag_dedup.py
        run([sys.executable, SKILLS / "yt-seo/scripts/tag_dedup.py", "python, Python, ffmpeg, whisper, shorts", "--out", "td.json"], tmp)
        td_out = json.loads((tmp / "td.json").read_text(encoding="utf-8"))
        assert len(td_out["tags"]) == 4 and td_out["char_count"] <= 500

        # 5. yt-analytics/revenue_est.py
        run([sys.executable, SKILLS / "yt-analytics/scripts/revenue_est.py", "--monthly-views", "50000", "--niche", "tech", "--geo", "india", "--out", "rev.json"], tmp)
        rev = json.loads((tmp / "rev.json").read_text(encoding="utf-8"))
        assert rev["scenarios"]["breakout"]["annual_total_usd"] > rev["scenarios"]["conservative"]["annual_total_usd"]

        # 6. yt-localize/font_doctor.py
        run([sys.executable, SKILLS / "yt-localize/scripts/font_doctor.py", "--out", "fonts.json"], tmp)
        assert json.loads((tmp / "fonts.json").read_text(encoding="utf-8"))["fonts_scanned"] >= 1

        # 7. yt-brand/brand_kit_export.py
        (tmp / "brand.json").write_text(json.dumps({"channel": "Studio Demo", "accent": "FFE600"}), encoding="utf-8")
        run([sys.executable, SKILLS / "yt-brand/scripts/brand_kit_export.py", "brand.json", "--out-dir", "bk"], tmp)
        assert (tmp / "bk/brand_kit.html").exists() and (tmp / "bk/palette_swatch.png").stat().st_size > 1000

        # 8. preset_apply.py
        run([sys.executable, SKILLS / "youtube-autopilot/scripts/preset_apply.py", "--list"], tmp)
        run([sys.executable, SKILLS / "youtube-autopilot/scripts/preset_apply.py", "demo_proj", "--preset", "indian_story_hi"], tmp)
        assert json.loads((tmp / "demo_proj/project.json").read_text(encoding="utf-8"))["music_mood"] == "indian_drone"

        # 9. export_bundle.py & clean_cache.py & metrics_report.py
        ready = tmp / "demo_proj" / "ready_to_upload"
        ready.mkdir(parents=True)
        (ready / "video.mp4").write_bytes(b"fake-video-bytes")
        (tmp / "demo_proj/out").mkdir(parents=True)
        (tmp / "demo_proj/out/raw.mp4").write_bytes(b"cache")
        run([sys.executable, SKILLS / "youtube-autopilot/scripts/export_bundle.py", "demo_proj", "--out", "bundle.zip"], tmp)
        with zipfile.ZipFile(tmp / "bundle.zip") as zf:
            assert "manifest.json" in zf.namelist() and "UPLOAD_CHECKLIST.md" in zf.namelist()

        run([sys.executable, SKILLS / "youtube-autopilot/scripts/clean_cache.py", "demo_proj"], tmp)
        assert (tmp / "demo_proj/out/raw.mp4").exists()  # dry-run preserves file
        run([sys.executable, SKILLS / "youtube-autopilot/scripts/clean_cache.py", "demo_proj", "--apply"], tmp)
        assert not (tmp / "demo_proj/out/raw.mp4").exists()

        run([sys.executable, SKILLS / "youtube-autopilot/scripts/metrics_report.py", "--root", str(tmp), "--out", "met.json"], tmp)
        assert json.loads((tmp / "met.json").read_text(encoding="utf-8"))["built_videos"] == 1

        # 10. Web Studio v3 preset integration
        created = studio.create_project_from_payload(tmp, {"title": "Kannada Short", "preset": "kannada_explainer", "script": "Namaskara."})
        assert json.loads((Path(created["path"]) / "project.json").read_text(encoding="utf-8"))["lang"] == "kn"
        dash = studio.render_dashboard_html(tmp)
        assert "YouTube Autopilot Studio v3" in dash and "kannada_explainer" in dash

    print("ALL V0.5.0 GROWTH & DX TESTS PASSED")


if __name__ == "__main__":
    main()
