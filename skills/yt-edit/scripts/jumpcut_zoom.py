#!/usr/bin/env python3
"""Apply alternating punch-in jump-cut zooms (1.0x <-> 1.12x) to static talking-head footage.

  python jumpcut_zoom.py in.mp4 out.mp4 --interval 4.0 --zoom 1.12
"""
import argparse
import subprocess
import sys


def build_zoom_filter(interval=4.0, zoom=1.12):
    # Toggle crop every `interval` seconds without resampling frame rate
    cond = f"mod(floor(t/{interval:.2f})\\,2)"
    cw = f"if({cond}\\,iw/{zoom:.3f}\\,iw)"
    ch = f"if({cond}\\,ih/{zoom:.3f}\\,ih)"
    return f"crop=w='{cw}':h='{ch}':x='(iw-ow)/2':y='(ih-oh)/2',scale=iw:ih,setsar=1"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("inp")
    ap.add_argument("out")
    ap.add_argument("--interval", type=float, default=4.0, help="seconds between punch-in toggles")
    ap.add_argument("--zoom", type=float, default=1.12, help="punch-in factor (1.05–1.25)")
    a = ap.parse_args()

    # Use explicit probe + scale back to original dimensions so libx264 gets fixed WxH
    pr = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
         "-of", "csv=p=0:s=x", a.inp],
        capture_output=True, text=True,
    )
    try:
        W, H = (int(v) for v in pr.stdout.strip().splitlines()[0].split("x"))
    except Exception:
        sys.exit(f"ffprobe failed to read video dimensions from {a.inp}")

    cond = f"eq(mod(floor(t/{max(0.5, a.interval):.2f})\\,2)\\,1)"
    zw, zh = int(W / max(1.02, a.zoom)) // 2 * 2, int(H / max(1.02, a.zoom)) // 2 * 2
    # Pad-safe expression via zoompan on constant-frame scale
    vf = (
        f"split=2[base][zin];"
        f"[zin]crop={zw}:{zh}:(iw-{zw})/2:(ih-{zh})/2,scale={W}:{H}[zc];"
        f"[base][zc]overlay=0:0:enable='{cond}',setsar=1"
    )
    r = subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error", "-i", a.inp, "-filter_complex", vf,
        "-map", "0:a?", "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p",
        "-c:a", "copy", "-movflags", "+faststart", a.out,
    ], capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"jumpcut_zoom failed:\n{r.stderr[-1200:]}")
    print(f"Applied {a.zoom:.2f}x punch-in zooms every {a.interval:.1f}s -> {a.out}")


if __name__ == "__main__":
    main()
