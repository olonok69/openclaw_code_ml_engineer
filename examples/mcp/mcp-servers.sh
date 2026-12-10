#!/usr/bin/env bash
# Register the methodology's MCP servers in OpenClaw (mcp.servers in openclaw.json).
# Usage: REPO=/absolute/path/to/repo bash mcp-servers.sh
set -euo pipefail
REPO="${REPO:?set REPO to the absolute repo path}"

openclaw mcp set codegraph "{\"command\":\"codegraph\",\"args\":[\"serve\",\"--mcp\",\"--path\",\"$REPO\"]}"
openclaw mcp set serena "{\"command\":\"uvx\",\"args\":[\"--from\",\"git+https://github.com/oraios/serena\",\"serena\",\"start-mcp-server\",\"--context\",\"agent\",\"--project\",\"$REPO\"]}"
openclaw mcp set context7 '{"command":"npx","args":["-y","@upstash/context7-mcp"]}'
openclaw mcp set playwright '{"command":"npx","args":["-y","@playwright/mcp@latest"]}'

openclaw mcp list
echo "Restart the Gateway to load them: openclaw gateway restart"
