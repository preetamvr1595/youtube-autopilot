#!/usr/bin/env python3
"""Saliency-aware (plus optional OpenCV face-aware) 16:9 -> 9:16 smart subject reframe.

Samples frames across the clip, computes horizontal visual energy (edge/contrast saliency,
boosted by Haar face detection automatically if OpenCV is installed), and crops cleanly around
the true subject instead of blindly cutting the center.

  python smart_reframe.py wide.mp4 short.mp4 [--normalize] [--preview reframe_preview.png]
"""
import argparse
import subprocess
import sys
import tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter


def _sample_frames(video, out_dir, count=5):
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(video)],
        capture_output=True, text=True,
    )
    try:
        dur = float(r.stdout.strip())
    except Exception:
        return []
    frames = []
    for i in range(count):
        ts = max(0.0, dur * (i + 0.5) / count)
        fp = Path(out_dir) / f"f{i}.png"
        subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{ts:.2f}", "-i", str(video),
             "-frames:v", "1", "-vf", "scale=320:-2", str(fp)],
            check=False,
        )
        if fp.exists():
            frames.append(fp)
    return frames


def estimate_focus_x(frame_paths):
    """Return optimal horizontal focus center in [0.0, 1.0] across sampled frames."""
    if not frame_paths:
        return 0.5
    centers = []
    cv_cascade = None
    try:
        import cv2  # optional enhancement if user has opencv-python
        cas_path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
        det = cv2.CascadeClassifier(cas_path)
        if not det.empty():
            cv_cascade = (cv2, det)
    except Exception:
        pass

    for fp in frame_paths:
        if cv_cascade is not None:
            cv2, det = cv_cascade
            gray = cv2.imread(str(fp), cv2.IMREAD_GRAYSCALE)
            if gray is not None:
                faces = det.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=4, minSize=(24, 24))
                if len(faces) > 0:
                    x, y, w, h = max(faces, key=lambda b: b[2] * b[3])
                    centers.append((x + w / 2.0) / gray.shape[1])
                    continue

        im = Image.open(fp).convert("L").filter(ImageFilter.FIND_EDGES)
        W, H = im.size
        px = im.load()
        col_weights = [sum(px[x, y] for y in range(H)) for x in range(W)]
        total = sum(col_weights)
        if total > 0:
            com = sum(x * col_weights[x] for x in range(W)) / (total * W)
            centers.append(com)

    if not centers:
        return 0.5
    avg = sum(centers) / len(centers)
    return round(min(0.85, max(0.15, avg)), 3)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("inp")
    ap.add_argument("out")
    ap.add_argument("--w", type=int, default=1080)
    ap.add_argument("--h", type=int, default=1920)
    ap.add_argument("--normalize", action="store_true", help="apply -16 LUFS broadcast loudnorm")
    ap.add_argument("--preview", help="optional PNG showing detected vertical crop window")
    a = ap.parse_args()

    with tempfile.TemporaryDirectory() as td:
        frames = _sample_frames(a.inp, td, count=5)
        fx = estimate_focus_x(frames)
        if a.preview and frames:
            im = Image.open(frames[len(frames) // 2]).convert("RGB")
            W, H = im.size
            crop_w = int(H * a.w / a.h)
            x0 = int((W - crop_w) * fx)
            x0 = max(0, min(W - crop_w, x0))
            d = ImageDraw.Draw(im)
            d.rectangle((x0, 0, x0 + crop_w, H - 1), outline=(46, 229, 157), width=4)
            im.save(a.preview)

    vf = f"crop=ih*{a.w}/{a.h}:ih:(iw-ih*{a.w}/{a.h})*{fx}:0,scale={a.w}:{a.h},setsar=1"
    af = ["-af", "loudnorm=I=-16:TP=-1.5:LRA=11"] if a.normalize else []
    r = subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error", "-i", a.inp, "-vf", vf, *af,
        "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", a.out,
    ], capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"smart_reframe failed:\n{r.stderr[-1500:]}")
    print(f"Smart-reframed -> {a.out} (focus_x={fx})")


if __name__ == "__main__":
    main()
