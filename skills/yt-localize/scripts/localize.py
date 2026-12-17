#!/usr/bin/env python3
"""Clone a YouTube Autopilot project into a target language workspace for dubbing & subtitles.

  python localize.py my-short --lang kn --out-dir my-short-kn
"""
import argparse, json, shutil
from pathlib import Path


def localize(src_dir, lang, out_dir, script_file=None):
    src, dst = Path(src_dir), Path(out_dir)
    (dst / "assets").mkdir(parents=True, exist_ok=True)
    if (src / "assets").exists():
        for f in (src / "assets").iterdir():
            if f.is_file():
                shutil.copy2(f, dst / "assets" / f.name)

    cfg = json.loads((src / "project.json").read_text(encoding="utf-8")) if (src / "project.json").exists() else {}
    cfg["lang"] = lang
    cfg["stages_done"] = []
    if lang in ("hi", "mr", "kn", "ta", "te", "bn", "ml", "gu"):
        cfg.pop("font", None)  # let HarfBuzz / system Indic fonts resolve per target script
    (dst / "project.json").write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")

    if (src / "shots.json").exists():
        shutil.copy2(src / "shots.json", dst / "shots.json")

    if script_file and Path(script_file).exists():
        shutil.copy2(script_file, dst / "script.txt")
    elif (src / "script.txt").exists():
        shutil.copy2(src / "script.txt", dst / "script.txt")
    return dst


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("project", help="source project folder")
    ap.add_argument("--lang", help="single target language code (hi, kn, mr, ta, te, es...)")
    ap.add_argument("--langs", help="comma-separated batch target languages (e.g. hi,kn,mr,es)")
    ap.add_argument("--out-dir", help="destination folder for single --lang (default: <project>-<lang>)")
    ap.add_argument("--script", help="optional pre-translated script.txt")
    a = ap.parse_args()

    langs = [x.strip() for x in (a.langs or "").split(",") if x.strip()]
    if not langs and a.lang:
        langs = [a.lang]
    if not langs:
        ap.error("provide --lang CODE or --langs CODE1,CODE2")

    for lang in langs:
        out = a.out_dir if (a.out_dir and len(langs) == 1) else f"{a.project}-{lang}"
        dst = localize(a.project, lang, out, a.script if len(langs) == 1 else None)
        print(f"Localized workspace ready -> {dst}/ (translate script.txt if needed, then run autopilot.py build {dst})")


if __name__ == "__main__":
    main()
