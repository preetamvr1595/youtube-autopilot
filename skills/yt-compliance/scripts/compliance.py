#!/usr/bin/env python3
"""Offline YouTube compliance, licence attribution, AI-disclosure & monetization risk scanner.

  python compliance.py my-short --format shorts --out my-short/out/compliance_report.json
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

AUDIO_EXT = {".mp3", ".wav", ".m4a", ".aac", ".ogg", ".flac"}
VISUAL_EXT = {".jpg", ".jpeg", ".png", ".webp", ".mp4", ".mov", ".mkv", ".webm"}

RISKY_PATTERNS = [
    (r"\b(guaranteed|100%\s*profit|get rich quick|instant millionaire|double your money)\b", "financial_claim", "Absolute financial claim — may trigger ad-suitability review or mislead viewers."),
    (r"\b(cure[sd]?\s+cancer|guaranteed\s+cure|replaces?\s+your\s+doctor|miracle\s+cure)\b", "medical_claim", "Absolute medical claim — violates YouTube medical misinformation policy."),
    (r"\b(free\s+full\s+movie|leaked\s+episode|cracked\s+software|pirated)\b", "copyright_risk", "High copyright-strike risk keyword detected."),
    (r"\b(hack\s+anyone|steal\s+passwords|bypass\s+paywall)\b", "harmful_content", "Potentially harmful/illegal instruction phrasing."),
]


def _probe_duration(path):
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        capture_output=True, text=True,
    )
    try:
        return float(r.stdout.strip())
    except Exception:
        return None


def audit_project(project_dir, fmt="shorts"):
    p = Path(project_dir)
    warnings = []
    checks = []
    score = 100

    cfg = {}
    if (p / "project.json").exists():
        try:
            cfg = json.loads((p / "project.json").read_text(encoding="utf-8"))
        except Exception:
            warnings.append({"category": "config", "severity": "medium", "message": "project.json could not be parsed as JSON."})
            score -= 5

    # 1. Script & SEO risky claim scan
    script_text = (p / "script.txt").read_text(encoding="utf-8") if (p / "script.txt").exists() else ""
    ready = p / "ready_to_upload" if (p / "ready_to_upload").exists() else p
    seo_text = (ready / "seo.md").read_text(encoding="utf-8") if (ready / "seo.md").exists() else ""
    combined = f"{script_text}\n{seo_text}"

    claim_hits = []
    for pat, cat, msg in RISKY_PATTERNS:
        m = re.search(pat, combined, re.IGNORECASE)
        if m:
            claim_hits.append(f"{cat}: '{m.group(0)}'")
            warnings.append({"category": cat, "severity": "high", "message": f"{msg} (matched: '{m.group(0)}')"})
            score -= 20
    checks.append({"check": "policy_claim_scan", "ok": not claim_hits, "hits": claim_hits})

    # 2. Asset & music licence attribution audit
    assets_dir = p / "assets"
    licensed_files = set()
    lic_path = assets_dir / "licences.json"
    if lic_path.exists():
        try:
            for item in json.loads(lic_path.read_text(encoding="utf-8")):
                if isinstance(item, dict) and item.get("file"):
                    licensed_files.add(item["file"])
        except Exception:
            warnings.append({"category": "licences", "severity": "medium", "message": "assets/licences.json is malformed."})
            score -= 5

    unattributed = []
    visual_count = 0
    if assets_dir.exists():
        for f in sorted(assets_dir.iterdir()):
            if not f.is_file():
                continue
            ext = f.suffix.lower()
            if ext in VISUAL_EXT:
                visual_count += 1
            if ext in AUDIO_EXT | VISUAL_EXT and f.name not in licensed_files:
                unattributed.append(f.name)
    if unattributed:
        warnings.append({
            "category": "licences",
            "severity": "medium",
            "message": f"{len(unattributed)} asset(s) lack entries in assets/licences.json (verify you own rights or they are CC0): {', '.join(unattributed[:6])}",
        })
        score -= min(15, 3 * len(unattributed))
    checks.append({"check": "asset_licence_log", "ok": not unattributed, "unattributed_count": len(unattributed)})

    # 3. AI / Synthetic Media disclosure check
    has_tts = (p / "out" / "voice.mp3").exists() or (p / "out" / "voice.wav").exists() or bool(cfg.get("voice_engine"))
    ai_disclosure_recommended = bool(has_tts)
    checks.append({
        "check": "ai_disclosure",
        "ok": True,
        "recommended_flag": "--ai-content" if ai_disclosure_recommended else "review_manually",
        "note": "Use --ai-content in yt-upload when realistic altered/synthetic voice or visuals are included.",
    })

    # 4. Duration compliance for Shorts
    vid = ready / "video.mp4"
    dur = _probe_duration(vid) if vid.exists() else None
    dur_ok = True
    if dur is not None and fmt == "shorts":
        if dur > 180.0:
            dur_ok = False
            warnings.append({"category": "duration", "severity": "high", "message": f"Video is {dur:.1f}s (>180s Shorts max). Upload as long-form or trim."})
            score -= 15
        elif dur > 60.0:
            warnings.append({"category": "duration", "severity": "low", "message": f"Video is {dur:.1f}s (61–180s). Eligible for extended Shorts, though <=60s performs best."})
    checks.append({"check": "duration_limit", "ok": dur_ok, "duration_sec": round(dur, 2) if dur is not None else None})

    # 5. Reused / mass-produced originality heuristics
    word_count = len(script_text.split())
    has_srt = (ready / "captions.srt").exists() and (ready / "captions.srt").stat().st_size > 0
    thumb_count = len(list(ready.glob("thumb_*.jpg")))
    if script_text and word_count < 25:
        warnings.append({"category": "originality", "severity": "low", "message": f"Short script ({word_count} words); add richer commentary to avoid low-value/reused flags."})
        score -= 8
    if not has_srt:
        warnings.append({"category": "accessibility", "severity": "low", "message": "Missing captions.srt in ready_to_upload/."})
        score -= 5
    if not seo_text:
        warnings.append({"category": "metadata", "severity": "low", "message": "Missing seo.md description/tags pack."})
        score -= 5
    if visual_count == 1:
        warnings.append({"category": "originality", "severity": "low", "message": "Only 1 static asset found; add varied scenes/B-roll or motion overlays for higher originality."})
        score -= 6

    score = max(0, min(100, score))
    risk_level = "low" if score >= 80 and not claim_hits else ("medium" if score >= 55 else "high")
    return {
        "project": str(p),
        "format": fmt,
        "originality_score": score,
        "risk_level": risk_level,
        "ai_disclosure_recommended": ai_disclosure_recommended,
        "made_for_kids_reminder": "Explicitly confirm whether content targets children (<13) before setting --made-for-kids.",
        "word_count": word_count,
        "visual_assets": visual_count,
        "captions_srt_present": has_srt,
        "thumbnails_present": thumb_count,
        "checks": checks,
        "warnings": warnings,
    }


def render_markdown(report):
    lines = [
        f"# Compliance Report — {Path(report['project']).name}",
        "",
        f"- **Risk Level:** `{report['risk_level'].upper()}`",
        f"- **Originality Score:** `{report['originality_score']}/100`",
        f"- **AI Disclosure Recommended:** `{'Yes (--ai-content)' if report['ai_disclosure_recommended'] else 'Review manually'}`",
        f"- **Made-for-Kids:** {report['made_for_kids_reminder']}",
        "",
        "## Warnings",
    ]
    if not report["warnings"]:
        lines.append("- None found. Ready for manual final review before upload.")
    else:
        for w in report["warnings"]:
            lines.append(f"- **[{w['severity'].upper()}] {w['category']}:** {w['message']}")
    return "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("project", help="project folder or ready_to_upload/ directory")
    ap.add_argument("--format", choices=["shorts", "long"], default="shorts")
    ap.add_argument("--out", help="optional path to write compliance_report.json")
    ap.add_argument("--md-out", help="optional path to write compliance_report.md")
    ap.add_argument("--strict", action="store_true", help="exit 1 if risk_level is high")
    a = ap.parse_args()

    report = audit_project(a.project, a.format)
    print(f"Compliance: risk={report['risk_level'].upper()} | score={report['originality_score']}/100 | warnings={len(report['warnings'])}")
    for w in report["warnings"]:
        print(f"  ! [{w['severity']}] {w['category']}: {w['message']}")

    if a.out:
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(json.dumps(report, indent=2), encoding="utf-8")
        print(f"Saved {a.out}")
    if a.md_out:
        Path(a.md_out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.md_out).write_text(render_markdown(report), encoding="utf-8")
        print(f"Saved {a.md_out}")

    if a.strict and report["risk_level"] == "high":
        sys.exit(1)


if __name__ == "__main__":
    main()
