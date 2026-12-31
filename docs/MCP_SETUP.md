# MCP Server Setup Guide (`yt-mcp`)

YouTube Autopilot v0.5.0 includes a **zero-dependency stdio JSON-RPC 2.0 MCP server** (`skills/yt-mcp/scripts/mcp_server.py`) compatible with Claude Desktop, Cursor, Windsurf, and any MCP client.

## 1. Claude Desktop (`claude_desktop_config.json`)
```json
{
  "mcpServers": {
    "youtube-autopilot": {
      "command": "python",
      "args": ["/ABSOLUTE/PATH/TO/youtube-autopilot/skills/yt-mcp/scripts/mcp_server.py"]
    }
  }
}
```

## 2. Claude Code CLI
```bash
claude mcp add youtube-autopilot -- python /ABSOLUTE/PATH/TO/youtube-autopilot/skills/yt-mcp/scripts/mcp_server.py
```

## 3. List Registered Tools
```bash
python skills/yt-mcp/scripts/mcp_server.py --list
```
Registered tools: `autopilot_doctor`, `score_hook`, `generate_seo`, `audit_compliance`, `compose_music`, `generate_community`, `analyze_ab_test`.
