#!/usr/bin/env python3
"""Interactive Web Studio v2 UI (zero extra dependencies) for YouTube Autopilot projects.

Features:
  - Project cards with live video player, 2x2 A/B thumbnail grid, script, SEO, QA & compliance
  - Pacing X-ray chart (pacing_chart.png) & Storyboard filmstrip (storyboard.png) tabs
  - Browser form (POST /api/new) to scaffold a new project immediately
  - One-click ZIP download (GET /download/<idx>) for ready_to_upload/
  - JSON REST API (GET /api/projects)

  python skills/youtube-autopilot/scripts/studio.py --root . --port 8765
"""
import argparse
import html
import io
import json
import mimetypes
import re
import urllib.parse
import webbrowser
import zipfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ALL_STAGES = ("voice", "edit", "captions", "thumbs", "seo", "community", "compliance", "qa")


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
            out = p / "out"
            qa = json.loads((out / "qa_report.json").read_text(encoding="utf-8")) if (out / "qa_report.json").exists() else None
            comp = json.loads((out / "compliance_report.json").read_text(encoding="utf-8")) if (out / "compliance_report.json").exists() else None
            found.append({
                "name": p.name,
                "path": p,
                "cfg": cfg,
                "script": (p / "script.txt").read_text(encoding="utf-8") if (p / "script.txt").exists() else "",
                "seo": (ready / "seo.md").read_text(encoding="utf-8") if (ready / "seo.md").exists() else "",
                "community": (ready / "community_pack.md").read_text(encoding="utf-8") if (ready / "community_pack.md").exists() else "",
                "has_video": (ready / "video.mp4").exists(),
                "has_grid": (ready / "thumbs_compare_grid.jpg").exists(),
                "has_chart": (out / "pacing_chart.png").exists(),
                "has_storyboard": (out / "storyboard.png").exists(),
                "thumbs": [t.name for t in sorted(ready.glob("thumb_*.jpg"))] if ready.exists() else [],
                "qa": qa,
                "compliance": comp,
            })
    return found


def load_presets_map():
    pf = Path(__file__).resolve().parents[3] / "presets" / "presets.json"
    return json.loads(pf.read_text(encoding="utf-8")) if pf.exists() else {}


def build_ready_zip_bytes(proj_path):
    ready = Path(proj_path) / "ready_to_upload"
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        if ready.exists():
            for fp in sorted(ready.rglob("*")):
                if fp.is_file():
                    z.write(fp, fp.relative_to(ready))
    return buf.getvalue()


def create_project_from_payload(root_dir, payload):
    title = str(payload.get("title") or "Untitled Short").strip()
    slug = re.sub(r"[^a-z0-9]+", "-", (payload.get("slug") or title).lower()).strip("-")[:40] or "new-video"
    fmt = payload.get("format") if payload.get("format") in ("shorts", "long") else "shorts"
    lang = re.sub(r"[^a-zA-Z-]", "", str(payload.get("lang") or "en"))[:8] or "en"
    style = payload.get("caption_style") if payload.get("caption_style") in ("pill", "pop", "karaoke", "classic") else "pill"
    mood = payload.get("music_mood") if payload.get("music_mood") in ("lofi", "cinematic", "corporate", "energetic", "ambient", "indian_drone", "") else "lofi"
    preset_name = str(payload.get("preset") or "").strip()
    presets = load_presets_map()
    script = str(payload.get("script") or "Paste your narration script here.").strip()

    dest = (Path(root_dir).resolve() / slug).resolve()
    if Path(root_dir).resolve() not in dest.parents:
        raise ValueError("Invalid project slug")
    (dest / "assets").mkdir(parents=True, exist_ok=True)
    (dest / "script.txt").write_text(script + "\n", encoding="utf-8")
    cfg = {
        "title": title,
        "format": fmt,
        "lang": lang,
        "caption_style": style,
        "voice_engine": "auto",
        "voice": None,
        "accent": "FFE600",
        "ambient": not bool(mood),
        "music_mood": mood or None,
        "stages_done": [],
    }
    if preset_name in presets:
        for k, v in presets[preset_name].items():
            if k != "description":
                cfg[k] = v
        cfg["preset"] = preset_name
    (dest / "project.json").write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")
    return {"ok": True, "slug": slug, "path": str(dest)}


def render_dashboard_html(root_dir):
    """Render an interactive dark-mode HTML dashboard for all discovered projects."""
    projects = scan_projects(root_dir)
    cards = []
    for idx, proj in enumerate(projects):
        cfg = proj["cfg"]
        stages = cfg.get("stages_done", [])
        badges = "".join(
            f'<span class="badge {"done" if s in stages else ""}">{html.escape(s)}</span>'
            for s in ALL_STAGES
        )
        vid_html = (
            f'<video controls preload="metadata" src="/file/{idx}/ready_to_upload/video.mp4"></video>'
            f'<div class="actions"><a class="btn" href="/download/{idx}">Download ready_to_upload.zip</a></div>'
            if proj["has_video"] else '<div class="empty">Build project to preview video.mp4</div>'
        )
        grid_html = (
            f'<img class="grid" src="/file/{idx}/ready_to_upload/thumbs_compare_grid.jpg" alt="A/B/C/D thumbnails" />'
            if proj["has_grid"] else "".join(
                f'<img class="thumb" src="/file/{idx}/ready_to_upload/{urllib.parse.quote(t)}" alt="{html.escape(t)}" />'
                for t in proj["thumbs"]
            )
        )
        chart_html = (
            f'<h3>Retention &amp; Pacing X-Ray</h3><img class="grid" src="/file/{idx}/out/pacing_chart.png" alt="Pacing chart" />'
            if proj["has_chart"] else ""
        )
        sb_html = (
            f'<h3>Visual Storyboard</h3><img class="grid" src="/file/{idx}/out/storyboard.png" alt="Storyboard" />'
            if proj["has_storyboard"] else ""
        )
        comp_score = f"Compliance: {proj['compliance']['risk_level'].upper()} ({proj['compliance']['originality_score']}/100)" if proj["compliance"] else "Compliance: run compliance.py"
        qa_text = json.dumps(proj["qa"], indent=2) if proj["qa"] else "Run qa.py --report-json out/qa_report.json"
        qa_seo = (comp_score + "\n" + proj["seo"][:600] + "\n---\n" + qa_text)[:1400]
        comm_html = f"<h3>Community Pack</h3><pre>{html.escape(proj['community'][:700])}</pre>" if proj["community"] else ""
        cards.append(f"""
        <section class="card">
          <div class="head">
            <div>
              <h2>{html.escape(cfg.get("title") or proj["name"])}</h2>
              <small>{html.escape(proj["name"])} • {html.escape(cfg.get("format", "shorts"))} • lang={html.escape(cfg.get("lang", "en"))} • mood={html.escape(str(cfg.get("music_mood") or "ambient"))}</small>
            </div>
            <div class="badges">{badges}</div>
          </div>
          <div class="cols">
            <div>{vid_html}{chart_html}</div>
            <div>
              <h3>Thumbnails</h3>
              <div class="thumbs">{grid_html or '<div class="empty">No thumbnails generated yet</div>'}</div>
              {sb_html}
              <h3>Script</h3>
              <pre>{html.escape(proj["script"][:1200])}</pre>
              <h3>QA, Compliance &amp; SEO</h3>
              <pre>{html.escape(qa_seo)}</pre>
              {comm_html}
            </div>
          </div>
        </section>""")

    body = "\n".join(cards) if cards else '<div class="card"><p>No projects with <code>project.json</code> found yet. Create one using the form above!</p></div>'
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>YouTube Autopilot Studio v3</title>
<style>
  body{{margin:0;background:#0b0d12;color:#f3f5f9;font-family:-apple-system,Segoe UI,sans-serif;padding:24px}}
  .wrap{{max-width:1200px;margin:0 auto}}
  h1{{margin:0 0 6px}} .sub{{color:#9aa6be;margin:0 0 20px}}
  .card{{background:#131722;border:1px solid #283147;border-radius:14px;padding:20px;margin-bottom:20px}}
  .head{{display:flex;justify-content:space-between;flex-wrap:wrap;gap:12px;margin-bottom:16px}}
  .badges{{display:flex;gap:6px;flex-wrap:wrap;align-items:center}}
  .badge{{padding:4px 10px;border-radius:999px;font-size:12px;border:1px solid #2c3650;color:#8e9bb5}}
  .badge.done{{background:rgba(46,229,157,.16);border-color:#2ee59d;color:#2ee59d}}
  .cols{{display:grid;grid-template-columns:360px 1fr;gap:20px}}
  @media(max-width:860px){{.cols{{grid-template-columns:1fr}}}}
  video{{width:100%;max-height:540px;border-radius:10px;background:#000}}
  .actions{{margin-top:10px}}
  .btn{{display:inline-block;background:#ff2e4c;color:#fff;padding:8px 14px;border-radius:8px;text-decoration:none;font-weight:600;font-size:13px;border:0;cursor:pointer}}
  .grid{{width:100%;border-radius:10px;border:1px solid #283147;margin-top:6px}}
  .thumb{{width:48%;border-radius:8px;margin:2px}}
  pre{{background:#07090d;border:1px solid #283147;border-radius:8px;padding:10px;white-space:pre-wrap;font-size:12px;max-height:180px;overflow:auto}}
  .empty{{padding:18px;border:1px dashed #283147;border-radius:8px;color:#8e9bb5;text-align:center}}
  .form-grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:10px;margin-bottom:10px}}
  input,select,textarea{{width:100%;box-sizing:border-box;background:#0b0d12;color:#f3f5f9;border:1px solid #283147;border-radius:8px;padding:8px;font-family:inherit}}
</style></head><body><div class="wrap">
<h1>YouTube Autopilot Studio v3</h1>
<p class="sub">Workspace: {html.escape(str(Path(root_dir).resolve()))} • APIs: <code>/api/projects</code> · <code>/api/presets</code> · <code>/api/metrics</code> · <code>/api/mcp-info</code></p>
<section class="card">
  <h3>+ Create New Video Project</h3>
  <form id="newForm">
    <div class="form-grid">
      <input name="title" placeholder="Video title (e.g. 3 AI Habits)" required />
      <select name="preset"><option value="">Custom preset...</option>{''.join(f'<option value="{html.escape(k)}">{html.escape(k)}</option>' for k in load_presets_map())}</select>
      <select name="format"><option value="shorts">Shorts (9:16)</option><option value="long">Long (16:9)</option></select>
      <input name="lang" value="en" placeholder="Language (en, hi, kn, mr...)" />
      <select name="caption_style"><option value="pill">pill</option><option value="pop">pop</option><option value="karaoke">karaoke</option><option value="classic">classic</option></select>
      <select name="music_mood"><option value="lofi">lofi (CC0)</option><option value="indian_drone">indian_drone (CC0)</option><option value="cinematic">cinematic (CC0)</option><option value="corporate">corporate (CC0)</option><option value="energetic">energetic (CC0)</option><option value="ambient">ambient (CC0)</option></select>
    </div>
    <textarea name="script" rows="2" placeholder="Narration script text..."></textarea>
    <div class="actions"><button class="btn" type="submit">Scaffold Project</button> <span id="msg"></span></div>
  </form>
</section>
{body}
</div>
<script>
document.getElementById('newForm').addEventListener('submit', async (e) => {{
  e.preventDefault();
  const data = Object.fromEntries(new FormData(e.target).entries());
  const r = await fetch('/api/new', {{method:'POST', headers:{{'Content-Type':'application/json'}}, body: JSON.stringify(data)}});
  const j = await r.json();
  document.getElementById('msg').textContent = j.ok ? ('Created ' + j.slug + '/ — reloading...') : (j.error || 'Error');
  if (j.ok) setTimeout(() => location.reload(), 600);
}});
</script></body></html>"""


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
            if self.path == "/api/presets":
                raw = json.dumps(load_presets_map(), ensure_ascii=False, indent=2).encode("utf-8")
                self.send_response(200); self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(raw))); self.end_headers(); self.wfile.write(raw); return
            if self.path == "/api/metrics":
                import metrics_report
                raw = json.dumps(metrics_report.collect_metrics(root), ensure_ascii=False, indent=2).encode("utf-8")
                self.send_response(200); self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(raw))); self.end_headers(); self.wfile.write(raw); return
            if self.path == "/api/mcp-info":
                raw = json.dumps({"command": "python skills/yt-mcp/scripts/mcp_server.py", "protocol": "2024-11-05"}, indent=2).encode("utf-8")
                self.send_response(200); self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(raw))); self.end_headers(); self.wfile.write(raw); return
            if self.path == "/api/projects":
                items = [
                    {k: v for k, v in p.items() if k != "path"}
                    for p in scan_projects(root)
                ]
                raw = json.dumps(items, ensure_ascii=False, indent=2).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)
                return
            if self.path.startswith("/download/"):
                try:
                    idx = int(self.path[10:].strip("/"))
                    proj = scan_projects(root)[idx]
                    raw = build_ready_zip_bytes(proj["path"])
                    self.send_response(200)
                    self.send_header("Content-Type", "application/zip")
                    self.send_header("Content-Disposition", f'attachment; filename="{proj["name"]}_ready.zip"')
                    self.send_header("Content-Length", str(len(raw)))
                    self.end_headers()
                    self.wfile.write(raw)
                except Exception:
                    self.send_error(404)
                return
            if self.path.startswith("/file/"):
                parts = urllib.parse.unquote(self.path[6:]).split("/", 1)
                try:
                    idx = int(parts[0])
                    rel = Path(parts[1])
                    base = scan_projects(root)[idx]["path"].resolve()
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

        def do_POST(self):
            if self.path == "/api/new":
                try:
                    length = int(self.headers.get("Content-Length", 0))
                    payload = json.loads(self.rfile.read(length).decode("utf-8"))
                    res = create_project_from_payload(root, payload)
                    code = 200
                except Exception as exc:
                    res = {"ok": False, "error": str(exc)}
                    code = 400
                raw = json.dumps(res).encode("utf-8")
                self.send_response(code)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)
                return
            self.send_error(404)

        def log_message(self, fmt, *args):
            pass

    srv = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    url = f"http://127.0.0.1:{port}/"
    print(f"YouTube Autopilot Studio v2 running at {url}  (Ctrl+C to stop)")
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
