#!/usr/bin/env python3
"""Integration tests for v0.4.0 modules (24 skills, music composer, compliance, community, overlays, charts, batch, Studio v2)."""
import csv
import io
import json
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
sys.path.insert(0, str(SKILLS / "youtube-autopilot" / "scripts"))
sys.path.insert(0, str(SKILLS / "yt-voiceover" / "scripts"))
import studio  # noqa: E402
import dialogue_tts  # noqa: E402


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

        # 1. yt-music-sfx: compose_music.py (all moods + indian_drone + licences.json auto-log)
        run([sys.executable, SKILLS / "yt-music-sfx/scripts/compose_music.py", "--list-moods"], tmp)
        assets = tmp / "proj" / "assets"
        assets.mkdir(parents=True)
        for mood in ("lofi", "indian_drone", "cinematic", "corporate", "energetic", "ambient"):
            run([sys.executable, SKILLS / "yt-music-sfx/scripts/compose_music.py",
                 "--mood", mood, "--dur", "2.5", "--out", str(assets / f"music_{mood}.wav")], tmp)
            assert (assets / f"music_{mood}.wav").stat().st_size > 10000
        assert (assets / "licences.json").exists()
        lic = json.loads((assets / "licences.json").read_text(encoding="utf-8"))
        assert len(lic) == 6

        # 2. yt-compliance: safe project vs risky claim detection
        proj = tmp / "proj"
        ready = proj / "ready_to_upload"
        ready.mkdir(parents=True)
        (proj / "project.json").write_text(json.dumps({"title": "3 Study Tips", "format": "shorts", "lang": "en", "voice_engine": "auto"}), encoding="utf-8")
        (proj / "script.txt").write_text(
            "Stop rereading your notes for hours. Instead test yourself, space out your reviews, and work in focused twenty five minute sprints every single day to retain more.",
            encoding="utf-8",
        )
        (ready / "seo.md").write_text("# 3 Study Tips\nActive recall and spaced repetition tips.", encoding="utf-8")
        (ready / "captions.srt").write_text("1\n00:00:00,000 --> 00:00:02,000\nStop rereading notes.\n", encoding="utf-8")
        Image.new("RGB", (1080, 1920), (40, 80, 160)).save(assets / "scene_01.png")
        Image.new("RGB", (1080, 1920), (160, 60, 90)).save(assets / "scene_02.png")

        run([sys.executable, SKILLS / "yt-compliance/scripts/compliance.py", str(proj),
             "--out", str(proj / "out/compliance_report.json"), "--md-out", str(ready / "compliance_report.md")], tmp)
        comp = json.loads((proj / "out/compliance_report.json").read_text(encoding="utf-8"))
        assert comp["ai_disclosure_recommended"] is True and comp["risk_level"] in ("low", "medium")

        risky = tmp / "risky_proj"
        risky.mkdir()
        (risky / "script.txt").write_text("Guaranteed 100% profit overnight with this miracle cure.", encoding="utf-8")
        r_bad = subprocess.run(
            [sys.executable, str(SKILLS / "yt-compliance/scripts/compliance.py"), str(risky), "--strict"],
            capture_output=True, text=True,
        )
        assert r_bad.returncode == 1, "Expected strict compliance failure on high-risk claims"

        # 3. yt-community (English & Hindi)
        run([sys.executable, SKILLS / "yt-community/scripts/community.py", "--title", "3 Study Tips",
             "--script", str(proj / "script.txt"), "--out-dir", str(ready)], tmp)
        assert (ready / "community_pack.md").stat().st_size > 100
        run([sys.executable, SKILLS / "yt-community/scripts/community.py", "--title", "3 Study Tips",
             "--lang", "hi", "--out-dir", str(tmp / "comm_hi")], tmp)
        assert len(json.loads((tmp / "comm_hi/community_pack.json").read_text(encoding="utf-8"))["poll"]["options"]) == 4

        # 4. yt-edit/motion_overlay.py (progress bar + waveform + lower-third + CTA)
        run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "testsrc=duration=4:size=540x960:rate=24",
             "-f", "lavfi", "-i", "sine=frequency=440:duration=4", "-c:v", "libx264", "-c:a", "aac", str(tmp / "src.mp4")], tmp)
        run([sys.executable, SKILLS / "yt-edit/scripts/motion_overlay.py", "src.mp4", "overlaid.mp4",
             "--progress-bar", "--waveform", "--lower-third", "TIP #1", "--cta", "SUBSCRIBE"], tmp)
        assert (tmp / "overlaid.mp4").stat().st_size > 5000

        # 5. yt-edit/smart_reframe.py (saliency focus + crop preview PNG)
        run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "testsrc=duration=1.5:size=1280x720:rate=24",
             "-f", "lavfi", "-i", "sine=frequency=330:duration=1.5", "-c:v", "libx264", "-c:a", "aac", str(tmp / "wide.mp4")], tmp)
        run([sys.executable, SKILLS / "yt-edit/scripts/smart_reframe.py", "wide.mp4", "smart.mp4",
             "--normalize", "--preview", "reframe_prev.png"], tmp)
        assert (tmp / "smart.mp4").stat().st_size > 5000 and (tmp / "reframe_prev.png").stat().st_size > 1000

        # 6. yt-voiceover/dialogue_tts.py parser check
        turns = dialogue_tts.parse_dialogue("HOST: Hello world.\nGUEST: Great to be here!\nMore text.")
        assert len(turns) == 2 and turns[0]["speaker"] == "HOST" and "More text." in turns[1]["text"]

        # 7. yt-retention/retention_chart.py & yt-edl/storyboard.py
        words = [{"word": w, "start": round(i * 0.4, 2), "end": round(i * 0.4 + 0.3, 2)}
                 for i, w in enumerate("Hook line right here. Second point with steady pace. Final call to action save now.".split())]
        (tmp / "words.json").write_text(json.dumps(words), encoding="utf-8")
        (tmp / "edl.json").write_text(json.dumps([{"time": 2.4, "action": "cut"}]), encoding="utf-8")
        run([sys.executable, SKILLS / "yt-retention/scripts/retention_chart.py", "words.json", "--edl", "edl.json",
             "--out", str(proj / "out/pacing_chart.png")], tmp)
        assert (proj / "out/pacing_chart.png").stat().st_size > 5000

        run([sys.executable, SKILLS / "yt-edl/scripts/storyboard.py", str(proj), "--out-dir", str(proj / "out")], tmp)
        assert (proj / "out/storyboard.png").stat().st_size > 5000 and (proj / "out/storyboard.html").stat().st_size > 100

        # 8. batch.py --dry-run
        csv_p = tmp / "topics.csv"
        with open(csv_p, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["title", "script", "format", "lang", "mood", "caption_style"])
            w.writeheader()
            w.writerow({"title": "AI Tip 1", "script": "First tip.", "format": "shorts", "lang": "en", "mood": "lofi", "caption_style": "pill"})
            w.writerow({"title": "Hindi Story", "script": "नमस्ते दोस्तों।", "format": "shorts", "lang": "hi", "mood": "indian_drone", "caption_style": "pill"})
        run([sys.executable, SKILLS / "youtube-autopilot/scripts/batch.py", str(csv_p), "--out-root", "batch_out", "--dry-run"], tmp)
        b_sum = json.loads((tmp / "batch_out/batch_summary.json").read_text(encoding="utf-8"))
        assert len(b_sum) == 2 and b_sum[1]["mood"] == "indian_drone"

        # 9. Web Studio v2 (create project, render HTML with chart/storyboard/compliance, ZIP download bytes)
        created = studio.create_project_from_payload(tmp, {"title": "Browser Created Short", "format": "shorts", "lang": "kn", "music_mood": "indian_drone", "script": "Namaskara."})
        assert created["ok"] is True and (Path(created["path"]) / "project.json").exists()
        dash = studio.render_dashboard_html(tmp)
        assert "YouTube Autopilot Studio v2" in dash and "Browser Created Short" in dash and "pacing_chart.png" in dash and "storyboard.png" in dash
        zbytes = studio.build_ready_zip_bytes(proj)
        with zipfile.ZipFile(io.BytesIO(zbytes)) as zf:
            assert "seo.md" in zf.namelist() and "community_pack.md" in zf.namelist()

    print("ALL V0.4.0 FEATURE TESTS PASSED")


if __name__ == "__main__":
    main()
