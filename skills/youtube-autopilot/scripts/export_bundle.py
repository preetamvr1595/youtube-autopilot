#!/usr/bin/env python3
"""Package ready_to_upload/ into a SHA-256 verified ZIP bundle + manifest.json + UPLOAD_CHECKLIST.md.

  python export_bundle.py my-short --out my-short_upload_bundle.zip
"""
import argparse
import hashlib
import json
import zipfile
from pathlib import Path


def _sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def export_bundle(project_dir, out_zip=None):
    p = Path(project_dir)
    ready = p / "ready_to_upload" if (p / "ready_to_upload").exists() else p
    files = sorted(f for f in ready.rglob("*") if f.is_file())
    if not files:
        raise ValueError(f"No files found in {ready}")

    manifest = {
        "project": p.name,
        "files": [{"path": f.relative_to(ready).as_posix(), "bytes": f.stat().st_size, "sha256": _sha256(f)} for f in files],
    }
    checklist = (
        f"# Upload Checklist — {p.name}\n\n"
        "- [ ] Watch `video.mp4` start to finish (hook, captions, audio loudness)\n"
        "- [ ] Upload `captions.srt` (and any localized tracks)\n"
        "- [ ] Pick top thumbnail variant from `thumb_*.jpg` / `thumbs_compare_grid.jpg`\n"
        "- [ ] Paste title, description, tags & pinned comment from `seo.md`\n"
        "- [ ] Confirm `compliance_report.md` (AI disclosure & Made-for-Kids toggle)\n"
    )
    zip_path = Path(out_zip) if out_zip else p / f"{p.name}_upload_bundle.zip"
    zip_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
        for f in files:
            z.write(f, f.relative_to(ready).as_posix())
        z.writestr("manifest.json", json.dumps(manifest, indent=2))
        z.writestr("UPLOAD_CHECKLIST.md", checklist)
    return {"bundle": str(zip_path), "file_count": len(files), "bytes": zip_path.stat().st_size}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("project")
    ap.add_argument("--out")
    a = ap.parse_args()
    res = export_bundle(a.project, a.out)
    print(f"Exported verified bundle ({res['file_count']} files, {res['bytes']:,} bytes) -> {res['bundle']}")


if __name__ == "__main__":
    main()
