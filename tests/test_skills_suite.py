#!/usr/bin/env python3
"""Verify all 30 skills: SKILL.md presence, --help CLI checks, and offline functional tests."""
import csv
import json
import py_compile
import subprocess
import sys
import tempfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"

EXPECTED_SKILLS = [
    "youtube-autopilot", "yt-ab-lab", "yt-analytics", "yt-audio-master", "yt-brand",
    "yt-calendar", "yt-captions", "yt-community", "yt-competitor", "yt-compliance",
    "yt-edit", "yt-edl", "yt-hooks", "yt-localize", "yt-mcp", "yt-music-sfx",
    "yt-packaging", "yt-qa", "yt-repurpose", "yt-research", "yt-retention",
    "yt-script", "yt-seo", "yt-series", "yt-shorts-clipper", "yt-sponsor",
    "yt-stock-media", "yt-thumbnail", "yt-upload", "yt-voiceover",
]


def run(cmd, cwd):
    r = subprocess.run([str(c) for c in cmd], cwd=cwd, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout)
        print(r.stderr, file=sys.stderr)
        sys.exit(r.returncode)
    return r


def main():
    # 1. Check all 24 skill folders and SKILL.md files exist, and all .py compile
    for sk in EXPECTED_SKILLS:
        assert (SKILLS / sk / "SKILL.md").exists(), f"Missing SKILL.md for {sk}"
    for py in SKILLS.rglob("*.py"):
        py_compile.compile(str(py), doraise=True)
    print(f"PASS {len(EXPECTED_SKILLS)} skills verified & compiled")

    # 2. Check --help on every standalone CLI script
    cli_scripts = [p for p in SKILLS.rglob("scripts/*.py") if p.name not in ("_ff.py", "chapters.py")]
    for s in cli_scripts:
        run([sys.executable, s, "--help"], ROOT)
    print(f"PASS --help OK on {len(cli_scripts)} CLI scripts")

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        # yt-research (--offline)
        run([sys.executable, SKILLS / "yt-research/scripts/research.py", "python tips", "--offline", "--out", "res.json"], tmp)
        assert len(json.loads((tmp / "res.json").read_text())["suggestions"]) >= 4

        # yt-hooks
        run([sys.executable, SKILLS / "yt-hooks/scripts/hooks.py", "--text", "Stop wasting 10 hours editing Shorts.", "--out", "hooks.json"], tmp)
        assert json.loads((tmp / "hooks.json").read_text())["score"] >= 70

        # yt-packaging
        Image.new("RGB", (1280, 720), (20, 20, 40)).save(tmp / "thumb.jpg")
        run([sys.executable, SKILLS / "yt-packaging/scripts/package_lint.py", "--title", "3 AI Habits That Save Time",
             "--thumb-text", "10 HOURS BACK", "--thumb-image", "thumb.jpg", "--preview-out", "prev.jpg", "--out", "pkg.json"], tmp)
        assert (tmp / "prev.jpg").stat().st_size > 0
        assert json.loads((tmp / "pkg.json").read_text())["score"] >= 80

        # yt-edl & yt-retention
        words = [{"word": w, "start": round(i * 0.45, 2), "end": round(i * 0.45 + 0.35, 2)}
                 for i, w in enumerate("First point about editing. Second point about captions. Final takeaway save now.".split())]
        (tmp / "words.json").write_text(json.dumps(words), encoding="utf-8")
        run([sys.executable, SKILLS / "yt-edl/scripts/edl.py", "words.json", "--beat-sec", "2.0", "--out", "edl.json"], tmp)
        assert len(json.loads((tmp / "edl.json").read_text())) >= 2
        run([sys.executable, SKILLS / "yt-retention/scripts/retention.py", "--words", "words.json", "--out", "ret.json"], tmp)
        assert (tmp / "ret.json").stat().st_size > 0

        # yt-analytics
        with open(tmp / "studio.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["Video title", "Views", "Impressions", "Impressions click-through rate (%)"])
            w.writerow(["Winner Short", "15000", "20000", "7.5%"])
            w.writerow(["Weak CTR Short", "400", "500", "2.1%"])
        run([sys.executable, SKILLS / "yt-analytics/scripts/analytics.py", "studio.csv", "--out", "ana.json"], tmp)
        ana = json.loads((tmp / "ana.json").read_text())
        assert ana["video_count"] == 2 and len(ana["low_ctr_packaging_opportunities"]) == 1

        # yt-localize
        src_p = tmp / "src_proj"
        src_p.mkdir()
        (src_p / "project.json").write_text(json.dumps({"title": "TEST", "lang": "en"}), encoding="utf-8")
        (src_p / "script.txt").write_text("Hello world.", encoding="utf-8")
        run([sys.executable, SKILLS / "yt-localize/scripts/localize.py", "src_proj", "--lang", "kn", "--out-dir", "dst_kn"], tmp)
        assert json.loads((tmp / "dst_kn/project.json").read_text())["lang"] == "kn"

        # yt-repurpose (posts.md)
        run([sys.executable, SKILLS / "yt-repurpose/scripts/repurpose.py", "missing.mp4", "--title", "3 AI Habits", "--out-dir", "cross"], tmp)
        assert (tmp / "cross/posts.md").stat().st_size > 0

        # yt-calendar
        run([sys.executable, SKILLS / "yt-calendar/scripts/calendar_plan.py", "init",
             "--topics", "One,Two,Three", "--start", "2026-12-10", "--out", "cal.json"], tmp)
        run([sys.executable, SKILLS / "yt-calendar/scripts/calendar_plan.py", "list", "cal.json"], tmp)
        assert len(json.loads((tmp / "cal.json").read_text())) == 3

    print(f"ALL {len(EXPECTED_SKILLS)}-SKILL SUITE TESTS PASSED")


if __name__ == "__main__":
    main()
