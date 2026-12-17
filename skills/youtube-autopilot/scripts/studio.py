#!/usr/bin/env python3
"""Zero-dependency local Web Studio UI to inspect built YouTube Autopilot projects in a browser.

  python skills/youtube-autopilot/scripts/studio.py --root . --port 8765
"""
import argparse
import html
import json
import mimetypes
import urllib.parse
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


def scan_projects(root_dir):
    """Discover project folders containing project.json under root_dir (depth <= 2)."""
    root = Path(root_dir).resolve()
    found = []
    candidates = [root] + [p for p in sorted(root.iterdir()) if p.is_dir() and not p.name.startswith(".")]
    for p in candidates:
        if (p / "project.json").exists():
            try:
                cfg = json.loads((p / "project.json").read_text(encoding="utf-8"))
            except Exception:
                cfg = {}
            ready = p / "ready_to_upload"
            qa_path = p / "out" / "qa_report.json"
            qa = json.loads(qa_path.read_text(encoding="utf-8")) if qa_path.exists() else None
            found.append({
                "name": p.name,
                "path": p,
                "cfg": cfg,
                "script": (p / "script.txt").read_text(encoding="utf-8") if (p / "script.txt").exists() else "",
                "seo": (ready / "seo.md").read_text(encoding="utf-8") if (ready / "seo.md").exists() else "",
                "has_video": (ready / "video.mp4").exists(),
                "has_grid": (ready / "thumbs_compare_grid.jpg").exists(),
                "thumbs": [t.name for t in sorted(ready.glob("thumb_*.jpg"))] if ready.exists() else [],
                "qa": qa,
            })
    return found


def render_dashboard_html(root_dir):
    """Render an interactive dark-mode HTML dashboard for all discovered projects."""
    projects = scan_projects(root_dir)
    cards = []
    for idx, proj in enumerate(projects):
        cfg = proj["cfg"]
        stages = cfg.get("stages_done", [])
        badges = "".join(
            f'<span class="badge {"done" if s in stages else ""}">{html.escape(s)}</span>'
            for s in ("voice", "edit", "captions", "thumbs", "seo", "qa")
        )
        vid_html = (
            f'<video controls preload="metadata" src="/file/{idx}/ready_to_upload/video.mp4"></video>'
            if proj["has_video"] else '<div class="empty">Build project to preview video.mp4</div>'
        )
        grid_html = (
            f'<img class="grid" src="/file/{idx}/ready_to_upload/thumbs_compare_grid.jpg" alt="A/B/C/D thumbnails" />'
            if proj["has_grid"] else "".join(
                f'<img class="thumb" src="/file/{idx}/ready_to_upload/{urllib.parse.quote(t)}" alt="{html.escape(t)}" />'
                for t in proj["thumbs"]
            )
        )
        qa_text = json.dumps(proj["qa"], indent=2) if proj["qa"] else "Run qa.py --report-json out/qa_report.json"
        qa_seo = (proj["seo"][:800] + "\n---\n" + qa_text)[:1400]
        cards.append(f"""
        <section class="card">
          <div class="head">
            <div>
              <h2>{html.escape(cfg.get("title") or proj["name"])}</h2>
              <small>{html.escape(proj["name"])} • {html.escape(cfg.get("format", "shorts"))} • lang={html.escape(cfg.get("lang", "en"))}</small>
            </div>
            <div class="badges">{badges}</div>
          </div>
          <div class="cols">
            <div>{vid_html}</div>
            <div>
              <h3>Thumbnails</h3>
              <div class="thumbs">{grid_html or '<div class="empty">No thumbnails generated yet</div>'}</div>
              <h3>Script</h3>
              <pre>{html.escape(proj["script"][:1200])}</pre>
              <h3>QA &amp; SEO</h3>
              <pre>{html.escape(qa_seo)}</pre>
            </div>
          </div>
        </section>""")

    body = "\n".join(cards) if cards else '<div class="card"><p>No projects with <code>project.json</code> found here. Run <code>autopilot.py new my-short</code> first.</p></div>'
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>YouTube Autopilot Studio</title>
<style>
  body{{margin:0;background:#0b0d12;color:#f3f5f9;font-family:-apple-system,Segoe UI,sans-serif;padding:24px}}
  .wrap{{max-width:1180px;margin:0 auto}}
  h1{{margin:0 0 6px}} .sub{{color:#9aa6be;margin:0 0 24px}}
  .card{{background:#131722;border:1px solid #283147;border-radius:14px;padding:20px;margin-bottom:20px}}
  .head{{display:flex;justify-content:space-between;flex-wrap:wrap;gap:12px;margin-bottom:16px}}
  .badges{{display:flex;gap:6px;flex-wrap:wrap;align-items:center}}
  .badge{{padding:4px 10px;border-radius:999px;font-size:12px;border:1px solid #2c3650;color:#8e9bb5}}
  .badge.done{{background:rgba(46,229,157,.16);border-color:#2ee59d;color:#2ee59d}}
  .cols{{display:grid;grid-template-columns:340px 1fr;gap:20px}}
  @media(max-width:860px){{.cols{{grid-template-columns:1fr}}}}
  video{{width:100%;max-height:540px;border-radius:10px;background:#000}}
  .grid{{width:100%;border-radius:10px;border:1px solid #283147}}
  .thumb{{width:48%;border-radius:8px;margin:2px}}
  pre{{background:#07090d;border:1px solid #283147;border-radius:8px;padding:10px;white-space:pre-wrap;font-size:12px;max-height:180px;overflow:auto}}
  .empty{{padding:18px;border:1px dashed #283147;border-radius:8px;color:#8e9bb5;text-align:center}}
</style></head><body><div class="wrap">
<h1>YouTube Autopilot Studio</h1>
<p class="sub">Workspace: {html.escape(str(Path(root_dir).resolve()))}</p>
{body}
</div></body></html>"""


def serve(root_dir=".", port=8765, open_browser=True):
    root = Path(root_dir).resolve()

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path == "/" or self.path.startswith("/?"):
                data = render_dashboard_html(root).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)
                return
            if self.path.startswith("/file/"):
                parts = urllib.parse.unquote(self.path[6:]).split("/", 1)
                try:
                    idx = int(parts[0])
                    rel = Path(parts[1])
                    projects = scan_projects(root)
                    base = projects[idx]["path"].resolve()
                    target = (base / rel).resolve()
                    if base not in target.parents or not target.is_file():
                        raise FileNotFoundError
                except Exception:
                    self.send_error(404)
                    return
                ctype = mimetypes.guess_type(str(target))[0] or "application/octet-stream"
                raw = target.read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", ctype)
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)
                return
            self.send_error(404)

        def log_message(self, fmt, *args):
            pass

    srv = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    url = f"http://127.0.0.1:{port}/"
    print(f"YouTube Autopilot Studio running at {url}  (Ctrl+C to stop)")
    if open_browser:
        webbrowser.open(url)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        srv.shutdown()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--root", default=".", help="folder containing project directories")
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--no-browser", action="store_true")
    a = ap.parse_args()
    serve(a.root, a.port, not a.no_browser)


if __name__ == "__main__":
    main()
