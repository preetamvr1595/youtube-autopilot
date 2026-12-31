#!/usr/bin/env python3
"""Apply a curated channel niche preset from presets/presets.json onto a project folder.

  python preset_apply.py --list
  python preset_apply.py my-short --preset indian_story_hi
"""
import argparse
import json
from pathlib import Path

PRESETS_FILE = Path(__file__).resolve().parents[3] / "presets" / "presets.json"


def load_presets():
    return json.loads(PRESETS_FILE.read_text(encoding="utf-8")) if PRESETS_FILE.exists() else {}


def apply_preset(project_dir, preset_name):
    presets = load_presets()
    if preset_name not in presets:
        raise ValueError(f"Unknown preset '{preset_name}'. Available: {', '.join(presets)}")
    p = Path(project_dir)
    p.mkdir(parents=True, exist_ok=True)
    cfg_p = p / "project.json"
    cfg = json.loads(cfg_p.read_text(encoding="utf-8")) if cfg_p.exists() else {"title": p.name.upper(), "stages_done": []}
    for k, v in presets[preset_name].items():
        if k != "description":
            cfg[k] = v
    cfg["preset"] = preset_name
    cfg_p.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")
    return cfg


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("project", nargs="?")
    ap.add_argument("--preset", help="preset name from presets/presets.json")
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args()

    presets = load_presets()
    if a.list:
        for k, v in presets.items():
            print(f"{k:20s} — {v.get('description', '')}")
        return
    if not a.project or not a.preset:
        ap.error("provide project path and --preset NAME (or --list)")
    cfg = apply_preset(a.project, a.preset)
    print(f"Applied preset '{a.preset}' -> {a.project}/project.json (lang={cfg['lang']}, mood={cfg.get('music_mood')})")


if __name__ == "__main__":
    main()
