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

    if script_file and Path(script_file).exists():
        shutil.copy2(script_file, dst / "script.txt")
    elif (src / "script.txt").exists():
        shutil.copy2(src / "script.txt", dst / "script.txt")
    return dst


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("project", help="source project folder")
    ap.add_argument("--lang", required=True, help="target language code (hi, kn, mr, ta, te, es...)")
    ap.add_argument("--out-dir", help="destination folder (default: <project>-<lang>)")
    ap.add_argument("--script", help="optional pre-translated script.txt")
    a = ap.parse_args()

    out = a.out_dir or f"{a.project}-{a.lang}"
    dst = localize(a.project, a.lang, out, a.script)
    print(f"Localized workspace ready -> {dst}/ (translate script.txt if needed, then run autopilot.py build {dst})")


if __name__ == "__main__":
    main()
