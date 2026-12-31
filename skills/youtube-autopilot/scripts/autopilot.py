#!/usr/bin/env python3
"""YouTube Autopilot - one-command pipeline runner (works in repo root and Claude Cowork).

  python skills/youtube-autopilot/scripts/autopilot.py doctor
  python skills/youtube-autopilot/scripts/autopilot.py new my-video --format shorts --lang en
  python skills/youtube-autopilot/scripts/autopilot.py build my-video [--from edit]
  python skills/youtube-autopilot/scripts/autopilot.py polish recording.mp4 --format shorts
"""
import argparse, importlib.util, json, os, shutil, subprocess, sys
from pathlib import Path

SK = Path(__file__).resolve().parents[2]
ROOT = SK.parent
PY = sys.executable
STAGES = ("voice", "edit", "captions", "thumbs", "seo", "community", "compliance", "qa")


def _skill_dir(name):
    for cand in (name, f"youtube-autopilot:{name}"):
        p = SK / cand
        if p.exists():
            return p
    return SK / name


def _fonts_dir():
    for cand in (ROOT / "assets/fonts", _skill_dir("youtube-autopilot") / "assets/fonts"):
        if cand.exists():
            return cand
    return None


def sh(*cmd):
    print("→", " ".join(str(c) for c in cmd))
    if subprocess.call([str(c) for c in cmd]):
        sys.exit(f"Step failed: {cmd[1] if len(cmd) > 1 else cmd[0]}")


def doctor(_):
    ok = True
    for tool in ("ffmpeg", "ffprobe"):
        found = shutil.which(tool)
        print(f"{'✓' if found else '✗'} {tool}" + ("" if found else "   → install: https://ffmpeg.org/download.html"))
        ok &= bool(found)
    for mod, pipname, need in [("PIL", "pillow", True), ("faster_whisper", "faster-whisper", True),
                               ("edge_tts", "edge-tts", True), ("kokoro_onnx", "kokoro-onnx", False),
                               ("googleapiclient", "google-api-python-client", False), ("rembg", "rembg", False)]:
        found = importlib.util.find_spec(mod) is not None
        print(f"{'✓' if found else ('✗' if need else '·')} {pipname}" + ("" if found else f"   → pip install {pipname}" + ("" if need else "  (optional)")))
        ok &= found or not need
    print("\nAll required pieces found." if ok else "\nInstall the ✗ items, then run doctor again.")


def new(a):
    p = Path(a.name)
    (p / "assets").mkdir(parents=True, exist_ok=True)
    (p / "script.txt").write_text("Paste your narration here. Plain text only, no stage directions.\n", encoding="utf-8")
    cfg = {"title": p.name.replace("-", " ").replace("_", " ").upper(), "format": a.format,
           "lang": a.lang, "caption_style": a.style or ("pop" if a.format == "shorts" else "classic"), "voice_engine": "auto",
           "voice": None, "accent": "FFE600", "ambient": not bool(a.mood), "music_mood": a.mood, "stages_done": []}
    bfile = next((b for b in (p / "brand.json", p.parent / "brand.json") if b.exists()), None)
    if bfile:
        brand = json.loads(bfile.read_text(encoding="utf-8"))
        for k in ("accent", "font", "caption_style", "voice_engine", "voice", "ambient"):
            if brand.get(k) is not None:
                cfg[k] = brand[k]
    (p / "project.json").write_text(json.dumps(cfg, indent=2), encoding="utf-8")
    if getattr(a, "preset", None):
        sh(PY, _skill_dir("youtube-autopilot") / "scripts/preset_apply.py", p, "--preset", a.preset)
    print(f"Created {p}/  → write script.txt, drop images/clips into assets/, then: autopilot.py build {p}")


def build(a):
    p = Path(a.project); cfg_path = p / "project.json"
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    bfile = next((b for b in (p / "brand.json", p.parent / "brand.json") if b.exists()), None)
    if bfile:
        brand = json.loads(bfile.read_text(encoding="utf-8"))
        for k in ("accent", "font", "caption_style", "voice_engine", "voice", "ambient"):
            cfg.setdefault(k, brand.get(k))
    out = p / "out"; out.mkdir(exist_ok=True)
    ready = p / "ready_to_upload"; ready.mkdir(exist_ok=True)
    start_idx = STAGES.index(a.from_stage) if a.from_stage else 0
    done = set(cfg.get("stages_done", []))
    voice = out / "voice.mp3"
    assets_dir = p / "assets"
    fonts = _fonts_dir()

    def mark(stage):
        if stage not in done:
            done.add(stage)
            cfg["stages_done"] = [s for s in STAGES if s in done]
            cfg_path.write_text(json.dumps(cfg, indent=2), encoding="utf-8")

    def should_run(idx, stage):
        if start_idx > idx:
            return False
        if a.resume and stage in done:
            print(f"↷ Skipping '{stage}' (already done)")
            return False
        return True

    if should_run(0, "voice"):
        cmd = [PY, _skill_dir("yt-voiceover") / "scripts/tts.py", p / "script.txt", voice,
               "--engine", cfg.get("voice_engine", "auto"), "--lang", cfg["lang"]]
        if cfg.get("voice"): cmd += ["--voice", cfg["voice"]]
        sh(*cmd); mark("voice")

    if should_run(1, "edit"):
        visuals = [f for f in assets_dir.iterdir() if f.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp", ".mp4", ".mov", ".mkv", ".webm"}] if assets_dir.exists() else []
        if not visuals and (os.environ.get("PEXELS_API_KEY") or os.environ.get("PIXABAY_API_KEY")) and (p / "shots.json").exists():
            sh(PY, _skill_dir("yt-stock-media") / "scripts/stock.py", "--shots", p / "shots.json", "--out-dir", assets_dir, "--format", cfg["format"], "--fallback-cards")
        music = next((f for f in sorted(assets_dir.iterdir()) if f.suffix.lower() in {".mp3", ".wav", ".m4a"}), None) if assets_dir.exists() else None
        mood = a.mood or cfg.get("music_mood")
        if not music and mood:
            comp = _skill_dir("yt-music-sfx") / "scripts/compose_music.py"
            if comp.exists():
                m_out = assets_dir / f"music_{mood}.wav"
                sh(PY, comp, "--mood", mood, "--dur", "45", "--out", m_out)
                music = m_out
        asm_cmd = [PY, _skill_dir("yt-edit") / "scripts/assemble.py", voice, out / "raw.mp4",
                   "--assets", assets_dir, "--script", p / "script.txt", "--format", cfg["format"]]
        if (p / "shots.json").exists() and visuals:
            asm_cmd += ["--shots", p / "shots.json"]
        if (p / "edl.json").exists():
            asm_cmd += ["--edl", p / "edl.json"]
        if a.sfx:
            asm_cmd += ["--sfx"]
        if music:
            asm_cmd += ["--music", music]
        elif cfg.get("ambient", True):
            asm_cmd += ["--ambient"]
        sh(*asm_cmd); mark("edit")

    if should_run(2, "captions"):
        sh(PY, _skill_dir("yt-captions") / "scripts/captions.py", voice, "--out-dir", out / "captions", "--format", cfg["format"],
           "--style", cfg["caption_style"], "--lang", cfg["lang"], *(["--font", cfg["font"]] if cfg.get("font") else []))
        sh(PY, _skill_dir("yt-captions") / "scripts/burn.py", out / "raw.mp4", out / "captions/captions.ass", out / "final.mp4",
           *(["--fonts-dir", fonts] if fonts else []))
        if a.progress_bar or a.waveform or a.cta:
            ov = _skill_dir("yt-edit") / "scripts/motion_overlay.py"
            if ov.exists():
                ov_out = out / "final_overlay.mp4"
                ov_cmd = [PY, ov, out / "final.mp4", ov_out, "--color", cfg.get("accent", "FFE600")]
                if a.progress_bar: ov_cmd.append("--progress-bar")
                if a.waveform: ov_cmd.append("--waveform")
                if a.cta: ov_cmd += ["--cta", a.cta]
                sh(*ov_cmd)
                shutil.move(str(ov_out), str(out / "final.mp4"))
        shutil.copy(out / "final.mp4", ready / "video.mp4"); shutil.copy(out / "captions/captions.srt", ready / "captions.srt")
        rc_script = _skill_dir("yt-retention") / "scripts/retention_chart.py"
        if rc_script.exists() and (out / "captions/words.json").exists():
            sh(PY, rc_script, out / "captions/words.json", "--out", out / "pacing_chart.png")
        sb_script = _skill_dir("yt-edl") / "scripts/storyboard.py"
        if sb_script.exists():
            sh(PY, sb_script, p, "--out-dir", out)
        mark("captions")

    if should_run(3, "thumbs"):
        bg_imgs = sorted(f for f in assets_dir.iterdir() if f.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"}) if assets_dir.exists() else []
        sh(PY, _skill_dir("yt-thumbnail") / "scripts/thumbnail.py", "--title", cfg["title"], "--accent", cfg["accent"], "--out-dir", out / "thumbnails",
           *(["--image", str(bg_imgs[0])] if bg_imgs else []))
        for t in (out / "thumbnails").glob("*.jpg"): shutil.copy(t, ready / t.name)
        mark("thumbs")

    if should_run(4, "seo"):
        seo_script = _skill_dir("yt-seo") / "scripts/seo_pack.py"
        if seo_script.exists():
            sh(PY, seo_script, "--title", cfg["title"], "--script", p / "script.txt",
               "--format", cfg["format"], "--lang", cfg["lang"], "--out-dir", ready)
        mark("seo")

    if should_run(5, "community"):
        cm_script = _skill_dir("yt-community") / "scripts/community.py"
        if cm_script.exists():
            sh(PY, cm_script, "--title", cfg["title"], "--script", p / "script.txt",
               "--lang", cfg["lang"], "--out-dir", ready)
        mark("community")

    if should_run(6, "compliance"):
        cp_script = _skill_dir("yt-compliance") / "scripts/compliance.py"
        if cp_script.exists():
            sh(PY, cp_script, p, "--format", cfg["format"],
               "--out", out / "compliance_report.json", "--md-out", ready / "compliance_report.md")
        mark("compliance")

    if should_run(7, "qa"):
        sh(PY, _skill_dir("yt-qa") / "scripts/qa.py", ready, "--format", cfg["format"], "--report-json", out / "qa_report.json")
        mark("qa")

    print(f"\n✓ Done. Review {ready}/ — or run `autopilot.py studio` to preview video, thumbnails & SEO in your browser.")


def polish(a):
    src = Path(a.video); out = Path(a.out_dir); out.mkdir(parents=True, exist_ok=True)
    cut = out / "01_cut.mp4"
    sh(PY, _skill_dir("yt-edit") / "scripts/silence_cut.py", src, cut)
    cur = cut
    if a.format == "shorts":
        cur = out / "02_vertical.mp4"; sh(PY, _skill_dir("yt-edit") / "scripts/reframe.py", cut, cur, "--mode", a.reframe, "--normalize")
    sh(PY, _skill_dir("yt-captions") / "scripts/captions.py", cut, "--out-dir", out / "captions", "--format", a.format,
       "--style", a.style, "--lang", a.lang)
    fonts = _fonts_dir()
    sh(PY, _skill_dir("yt-captions") / "scripts/burn.py", cur, out / "captions/captions.ass", out / "final.mp4",
       *(["--fonts-dir", fonts] if fonts else []))
    sh(PY, _skill_dir("yt-qa") / "scripts/qa.py", out / "final.mp4", "--format", a.format)
    print(f"\n✓ {out}/final.mp4 (+ captions/captions.srt)")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("doctor").set_defaults(fn=doctor)
    n = sub.add_parser("new"); n.add_argument("name"); n.add_argument("--format", choices=["shorts", "long"], default="shorts")
    n.add_argument("--lang", default="en"); n.add_argument("--style", choices=["pop", "pill", "karaoke", "classic"])
    n.add_argument("--mood", choices=["lofi", "cinematic", "corporate", "energetic", "ambient", "indian_drone"])
    n.add_argument("--preset", help="apply niche preset from presets/presets.json"); n.set_defaults(fn=new)
    b = sub.add_parser("build"); b.add_argument("project"); b.add_argument("--from", dest="from_stage", choices=STAGES)
    b.add_argument("--resume", action="store_true", help="skip stages already completed in project.json")
    b.add_argument("--sfx", action="store_true", help="overlay offline synthesized transition SFX cues")
    b.add_argument("--mood", choices=["lofi", "cinematic", "corporate", "energetic", "ambient", "indian_drone"], help="compose offline CC0 background music")
    b.add_argument("--progress-bar", action="store_true", help="overlay animated top retention progress bar")
    b.add_argument("--waveform", action="store_true", help="overlay bottom audio waveform visualizer")
    b.add_argument("--cta", default="", help="final 3s CTA badge text"); b.set_defaults(fn=build)
    s = sub.add_parser("polish"); s.add_argument("video"); s.add_argument("--out-dir", default="polished")
    s.add_argument("--format", choices=["shorts", "long"], default="shorts"); s.add_argument("--style", default="pop")
    s.add_argument("--lang", default="auto"); s.add_argument("--reframe", choices=["blur", "crop", "auto"], default="blur"); s.set_defaults(fn=polish)
    st = sub.add_parser("studio", help="launch local Web Studio v2 UI to preview & create projects")
    st.add_argument("--root", default="."); st.add_argument("--port", type=int, default=8765); st.add_argument("--no-browser", action="store_true")
    st.set_defaults(fn=lambda args: sh(PY, _skill_dir("youtube-autopilot") / "scripts/studio.py", "--root", args.root, "--port", str(args.port), *(["--no-browser"] if args.no_browser else [])))
    bt = sub.add_parser("batch", help="batch-build multiple videos from a topics.csv or topics.json manifest")
    bt.add_argument("manifest"); bt.add_argument("--out-root", default="batch_projects")
    bt.add_argument("--dry-run", action="store_true"); bt.add_argument("--sfx", action="store_true")
    bt.set_defaults(fn=lambda args: sh(PY, _skill_dir("youtube-autopilot") / "scripts/batch.py", args.manifest, "--out-root", args.out_root, *(["--dry-run"] if args.dry_run else []), *(["--sfx"] if args.sfx else [])))
    pr = sub.add_parser("preset", help="list or apply niche presets from presets/presets.json")
    pr.add_argument("project", nargs="?"); pr.add_argument("--name"); pr.add_argument("--list", action="store_true")
    pr.set_defaults(fn=lambda args: sh(PY, _skill_dir("youtube-autopilot") / "scripts/preset_apply.py", *(["--list"] if args.list else [args.project, "--preset", args.name])))
    mt = sub.add_parser("metrics", help="print workspace metrics across all projects")
    mt.add_argument("--root", default="."); mt.add_argument("--out")
    mt.set_defaults(fn=lambda args: sh(PY, _skill_dir("youtube-autopilot") / "scripts/metrics_report.py", "--root", args.root, *(["--out", args.out] if args.out else [])))
    ex = sub.add_parser("export", help="export SHA-256 verified upload ZIP bundle")
    ex.add_argument("project"); ex.add_argument("--out")
    ex.set_defaults(fn=lambda args: sh(PY, _skill_dir("youtube-autopilot") / "scripts/export_bundle.py", args.project, *(["--out", args.out] if args.out else [])))
    cl = sub.add_parser("clean", help="safely prune intermediate render caches")
    cl.add_argument("project"); cl.add_argument("--apply", action="store_true")
    cl.set_defaults(fn=lambda args: sh(PY, _skill_dir("youtube-autopilot") / "scripts/clean_cache.py", args.project, *(["--apply"] if args.apply else [])))
    ms = sub.add_parser("master", help="master voice/podcast audio to broadcast LUFS")
    ms.add_argument("inp"); ms.add_argument("out"); ms.add_argument("--preset", default="shorts_punch")
    ms.set_defaults(fn=lambda args: sh(PY, _skill_dir("yt-audio-master") / "scripts/audio_master.py", args.inp, args.out, "--preset", args.preset))
    mc = sub.add_parser("mcp", help="run local stdio JSON-RPC MCP server")
    mc.add_argument("--list", action="store_true")
    mc.set_defaults(fn=lambda args: sh(PY, _skill_dir("yt-mcp") / "scripts/mcp_server.py", *(["--list"] if args.list else [])))
    ft = sub.add_parser("fonts", help="check Indic & RTL script font readiness")
    ft.set_defaults(fn=lambda args: sh(PY, _skill_dir("yt-localize") / "scripts/font_doctor.py"))
    a = ap.parse_args(); a.fn(a)


if __name__ == "__main__":
    main()
