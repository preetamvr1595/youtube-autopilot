#!/usr/bin/env python3
"""Zero-dependency stdio JSON-RPC 2.0 MCP Server for YouTube Autopilot.

Allows Claude Desktop, Cursor, Windsurf, and any MCP client to call YouTube Autopilot tools directly.

  python mcp_server.py          # runs stdio JSON-RPC loop
  python mcp_server.py --list   # print registered tool names & exit
"""
import argparse
import json
import shutil
import sys
from pathlib import Path

SKILLS = Path(__file__).resolve().parents[2]
for rel in (
    "yt-hooks/scripts",
    "yt-seo/scripts",
    "yt-compliance/scripts",
    "yt-music-sfx/scripts",
    "yt-community/scripts",
    "yt-ab-lab/scripts",
    "yt-analytics/scripts",
):
    p = SKILLS / rel
    if p.exists() and str(p) not in sys.path:
        sys.path.insert(0, str(p))

TOOLS = [
    {
        "name": "autopilot_doctor",
        "description": "Check local FFmpeg/FFprobe and optional Python package availability.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "score_hook",
        "description": "Score an opening YouTube hook (0-100) for curiosity gap, word budget, and filler greetings.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "text": {"type": "string", "description": "Opening hook text"},
                "format": {"type": "string", "enum": ["shorts", "long"], "default": "shorts"},
            },
            "required": ["text"],
        },
    },
    {
        "name": "generate_seo",
        "description": "Generate an offline YouTube SEO pack (5 titles, description, tags, hashtags, pinned comment).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "title": {"type": "string"},
                "script": {"type": "string", "default": ""},
                "format": {"type": "string", "enum": ["shorts", "long"], "default": "shorts"},
                "lang": {"type": "string", "default": "en"},
            },
            "required": ["title"],
        },
    },
    {
        "name": "audit_compliance",
        "description": "Audit a project directory for monetization risk, licences, AI disclosure & originality score.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "project_dir": {"type": "string"},
                "format": {"type": "string", "enum": ["shorts", "long"], "default": "shorts"},
            },
            "required": ["project_dir"],
        },
    },
    {
        "name": "compose_music",
        "description": "Generate an offline CC0 procedural background music track by mood.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "mood": {"type": "string", "enum": ["lofi", "cinematic", "corporate", "energetic", "ambient", "indian_drone"]},
                "duration_sec": {"type": "number", "default": 30},
                "out_path": {"type": "string"},
            },
            "required": ["mood", "out_path"],
        },
    },
    {
        "name": "generate_community",
        "description": "Generate a YouTube Community poll, teaser post, pinned comments, and reply templates.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "title": {"type": "string"},
                "script": {"type": "string", "default": ""},
                "lang": {"type": "string", "default": "en"},
            },
            "required": ["title"],
        },
    },
    {
        "name": "analyze_ab_test",
        "description": "Run statistical Beta-posterior winner analysis on A/B thumbnail or title variants.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "variants": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "name": {"type": "string"},
                            "impressions": {"type": "integer"},
                            "clicks": {"type": "integer"},
                        },
                        "required": ["name", "impressions", "clicks"],
                    },
                }
            },
            "required": ["variants"],
        },
    },
]


def _run_tool(name, args):
    import importlib.util

    if name == "autopilot_doctor":
        checks = {t: bool(shutil.which(t)) for t in ("ffmpeg", "ffprobe")}
        for mod in ("PIL", "faster_whisper", "edge_tts", "kokoro_onnx", "googleapiclient", "rembg"):
            checks[mod] = importlib.util.find_spec(mod) is not None
        return checks

    if name == "score_hook":
        import hooks
        return hooks.analyze_hook(args["text"], args.get("format", "shorts"))

    if name == "generate_seo":
        import seo_pack
        md, meta = seo_pack.generate_seo(args["title"], args.get("script", ""), fmt=args.get("format", "shorts"), lang=args.get("lang", "en"))
        return {"metadata": meta, "markdown": md}

    if name == "audit_compliance":
        import compliance
        return compliance.audit_project(args["project_dir"], args.get("format", "shorts"))

    if name == "compose_music":
        import compose_music
        samples = compose_music.synthesize_music(args["mood"], float(args.get("duration_sec", 30)))
        saved = compose_music.save_audio(samples, args["out_path"])
        return {"saved": str(saved), "mood": args["mood"], "license": "CC0 (Self-Generated)"}

    if name == "generate_community":
        import community
        md, data = community.generate_community_pack(args["title"], args.get("script", ""), lang=args.get("lang", "en"))
        return {"data": data, "markdown": md}

    if name == "analyze_ab_test":
        import ab_lab
        return ab_lab.analyze_variants(args["variants"])

    raise ValueError(f"Unknown tool: {name}")


def handle_message(msg):
    method = msg.get("method")
    mid = msg.get("id")
    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": mid,
            "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "youtube-autopilot-mcp", "version": "0.5.0"},
            },
        }
    if method == "notifications/initialized":
        return None
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": mid, "result": {"tools": TOOLS}}
    if method == "tools/call":
        params = msg.get("params") or {}
        try:
            out = _run_tool(params.get("name", ""), params.get("arguments") or {})
            return {
                "jsonrpc": "2.0",
                "id": mid,
                "result": {"content": [{"type": "text", "text": json.dumps(out, ensure_ascii=False, indent=2)}]},
            }
        except Exception as exc:
            return {
                "jsonrpc": "2.0",
                "id": mid,
                "result": {"isError": True, "content": [{"type": "text", "text": str(exc)}]},
            }
    if method == "ping":
        return {"jsonrpc": "2.0", "id": mid, "result": {}}
    if mid is None:
        return None
    return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": f"Method not found: {method}"}}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--list", action="store_true", help="print registered MCP tool names and exit")
    a = ap.parse_args()
    if a.list:
        for t in TOOLS:
            print(f"{t['name']:20s} — {t['description']}")
        return

    for line in sys.stdin:
        raw = line.strip()
        if not raw:
            continue
        try:
            msg = json.loads(raw)
        except json.JSONDecodeError:
            continue
        resp = handle_message(msg)
        if resp is not None:
            sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
