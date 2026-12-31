#!/usr/bin/env python3
"""Workspace-wide YouTube Autopilot metrics report across all project folders.

  python metrics_report.py --root . [--out workspace_metrics.json]
"""
import argparse
import json
from pathlib import Path


def collect_metrics(root_dir):
    root = Path(root_dir).resolve()
    candidates = [root] + [p for p in sorted(root.iterdir()) if p.is_dir() and not p.name.startswith(".")]
    projects = []
    langs = set()
    qa_pass, qa_total = 0, 0
    comp_scores = []
    built_videos = 0

    for p in candidates:
        if not (p / "project.json").exists():
            continue
        try:
            cfg = json.loads((p / "project.json").read_text(encoding="utf-8"))
        except Exception:
            cfg = {}
        langs.add(cfg.get("lang", "en"))
        has_vid = (p / "ready_to_upload" / "video.mp4").exists()
        if has_vid:
            built_videos += 1
        qa_p = p / "out" / "qa_report.json"
        if qa_p.exists():
            qa_total += 1
            if json.loads(qa_p.read_text(encoding="utf-8")).get("passed"):
                qa_pass += 1
        cp_p = p / "out" / "compliance_report.json"
        if cp_p.exists():
            sc = json.loads(cp_p.read_text(encoding="utf-8")).get("originality_score")
            if isinstance(sc, (int, float)):
                comp_scores.append(sc)
        projects.append({"name": p.name, "format": cfg.get("format", "shorts"), "lang": cfg.get("lang", "en"), "built": has_vid})

    return {
        "total_projects": len(projects),
        "built_videos": built_videos,
        "languages": sorted(langs),
        "qa_passed": qa_pass,
        "qa_checked": qa_total,
        "avg_originality_score": round(sum(comp_scores) / len(comp_scores), 1) if comp_scores else None,
        "projects": projects,
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--root", default=".")
    ap.add_argument("--out")
    a = ap.parse_args()
    m = collect_metrics(a.root)
    print(f"Projects: {m['total_projects']} | Built: {m['built_videos']} | Langs: {', '.join(m['languages']) or '-'} | QA: {m['qa_passed']}/{m['qa_checked']} | Avg originality: {m['avg_originality_score']}")
    if a.out:
        Path(a.out).write_text(json.dumps(m, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
