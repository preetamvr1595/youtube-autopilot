#!/usr/bin/env python3
"""Check local system & bundled fonts for Indic (Hindi/Kannada/Tamil/Telugu/Marathi) & RTL (Arabic/Urdu) readiness.

  python font_doctor.py [--out font_report.json]
"""
import argparse
import json
from pathlib import Path
from PIL import features

FONT_DIRS = [
    Path("C:/Windows/Fonts"),
    Path("/usr/share/fonts"),
    Path("/System/Library/Fonts"),
    Path(__file__).resolve().parents[3] / "assets" / "fonts",
]

SCRIPT_HINTS = {
    "latin_display": ("anton", "impact", "arialbd", "dejavusans-bold"),
    "devanagari_hi_mr": ("devanagari", "nirmala", "mangal", "lohit-devanagari"),
    "kannada_kn": ("kannada", "nirmala", "tunga", "lohit-kannada"),
    "tamil_ta": ("tamil", "nirmala", "latha", "lohit-tamil"),
    "telugu_te": ("telugu", "nirmala", "gautami", "lohit-telugu"),
    "bengali_bn": ("bengali", "nirmala", "vrinda"),
    "arabic_urdu_rtl": ("arabic", "urdu", "naskh", "tahoma", "segoeui"),
}


def inspect_fonts():
    files = []
    for d in FONT_DIRS:
        if d.exists():
            for fp in d.rglob("*"):
                if fp.is_file() and fp.suffix.lower() in {".ttf", ".otf", ".ttc"}:
                    files.append(fp.name.lower())
    report = {
        "pillow_raqm_harfbuzz": bool(features.check("raqm")),
        "fonts_scanned": len(files),
        "scripts": {},
    }
    for script, hints in SCRIPT_HINTS.items():
        matched = sorted({fn for fn in files if any(h in fn for h in hints)})[:5]
        report["scripts"][script] = {"ready": bool(matched), "matches": matched}
    return report


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--out")
    a = ap.parse_args()
    rep = inspect_fonts()
    print(f"Pillow libraqm/HarfBuzz: {'YES' if rep['pillow_raqm_harfbuzz'] else 'NO (FFmpeg/libass fallback used)'}")
    for script, info in rep["scripts"].items():
        print(f"  {'✓' if info['ready'] else '!'} {script:20s}: {', '.join(info['matches'][:2]) or 'not found'}")
    if a.out:
        Path(a.out).write_text(json.dumps(rep, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
