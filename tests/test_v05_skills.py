#!/usr/bin/env python3
"""Tests for the 6 new v0.5.0 skills: yt-mcp, yt-ab-lab, yt-sponsor, yt-competitor, yt-series, yt-audio-master."""
import csv
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
sys.path.insert(0, str(SKILLS / "yt-mcp" / "scripts"))
import mcp_server  # noqa: E402


def run(cmd, cwd):
    r = subprocess.run([str(c) for c in cmd], cwd=cwd, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout)
        print(r.stderr, file=sys.stderr)
        sys.exit(r.returncode)
    return r


def main():
    # 1. yt-mcp stdio JSON-RPC protocol checks
    init_resp = mcp_server.handle_message({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}})
    assert init_resp["result"]["serverInfo"]["name"] == "youtube-autopilot-mcp"
    tools_resp = mcp_server.handle_message({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
    tool_names = [t["name"] for t in tools_resp["result"]["tools"]]
    assert "score_hook" in tool_names and "compose_music" in tool_names and "analyze_ab_test" in tool_names

    hook_call = mcp_server.handle_message({
        "jsonrpc": "2.0", "id": 3, "method": "tools/call",
        "params": {"name": "score_hook", "arguments": {"text": "Stop wasting 10 hours editing Shorts.", "format": "shorts"}},
    })
    assert json.loads(hook_call["result"]["content"][0]["text"])["score"] >= 70
    assert mcp_server.handle_message({"jsonrpc": "2.0", "method": "notifications/initialized"}) is None

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)

        # 2. yt-ab-lab
        ab_in = tmp / "ab.json"
        ab_in.write_text(json.dumps([
            {"name": "A", "impressions": 6000, "clicks": 480},
            {"name": "B", "impressions": 6000, "clicks": 330},
        ]), encoding="utf-8")
        run([sys.executable, SKILLS / "yt-ab-lab/scripts/ab_lab.py", str(ab_in), "--out", "ab_out.json"], tmp)
        ab_rep = json.loads((tmp / "ab_out.json").read_text(encoding="utf-8"))
        assert ab_rep["recommended_winner"] == "A" and ab_rep["verdict"] == "DECLARE_WINNER"

        # 3. yt-sponsor
        run([sys.executable, SKILLS / "yt-sponsor/scripts/sponsor.py", "--channel", "Tech Lab",
             "--avg-views", "25000", "--niche", "tech", "--geo", "india", "--brand", "DevTool", "--out-dir", "mk"], tmp)
        assert (tmp / "mk/media_kit.html").stat().st_size > 200
        assert (tmp / "mk/media_kit.md").stat().st_size > 200

        # 4. yt-competitor
        comp_csv = tmp / "comp.csv"
        with open(comp_csv, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["title", "views", "duration_sec"])
            w.writeheader()
            w.writerow({"title": "Normal video", "views": 1000, "duration_sec": 300})
            w.writerow({"title": "Another clip", "views": 1200, "duration_sec": 280})
            w.writerow({"title": "3 AI Habits Breakout", "views": 9500, "duration_sec": 45})
        run([sys.executable, SKILLS / "yt-competitor/scripts/competitor.py", str(comp_csv), "--out", "comp.json"], tmp)
        comp_rep = json.loads((tmp / "comp.json").read_text(encoding="utf-8"))
        assert comp_rep["outliers_count"] == 1 and comp_rep["outliers"][0]["title"] == "3 AI Habits Breakout"

        # 5. yt-series
        run([sys.executable, SKILLS / "yt-series/scripts/series.py", "--title", "AI Shorts",
             "--episodes", "Hooks,Voice,Captions,Upload", "--out-dir", "ser"], tmp)
        ser_data = json.loads((tmp / "ser/series_graph.json").read_text(encoding="utf-8"))
        assert len(ser_data["episodes"]) == 4 and "flowchart LR" in ser_data["mermaid"]

        # 6. yt-audio-master
        run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "sine=frequency=440:duration=2", str(tmp / "raw.wav")], tmp)
        run([sys.executable, SKILLS / "yt-audio-master/scripts/audio_master.py", "raw.wav", "mastered.mp3",
             "--preset", "hindi_clear", "--report", "aud.json"], tmp)
        aud_rep = json.loads((tmp / "aud.json").read_text(encoding="utf-8"))
        assert (tmp / "mastered.mp3").stat().st_size > 1000 and aud_rep["after_lufs"] is not None

        # 7. MCP music tool check
        mc_call = mcp_server.handle_message({
            "jsonrpc": "2.0", "id": 4, "method": "tools/call",
            "params": {"name": "compose_music", "arguments": {"mood": "lofi", "duration_sec": 2.0, "out_path": str(tmp / "mcp_lofi.wav")}},
        })
        assert not mc_call["result"].get("isError") and (tmp / "mcp_lofi.wav").stat().st_size > 10000

    print("ALL V0.5.0 SKILL TESTS PASSED")


if __name__ == "__main__":
    main()
