# MCP servers (§04)

OpenClaw keeps its MCP servers under `mcp.servers` in `openclaw.json` and manages them with
`openclaw mcp` [docs: `cli/mcp.md`].

```bash
openclaw mcp set context7 '{"command":"npx","args":["-y","@upstash/context7-mcp"]}'   # [TESTED]
openclaw mcp list                                                                     # [TESTED]
openclaw mcp show context7
openclaw gateway restart
```

[`mcp-servers.sh`](./mcp-servers.sh) registers the four servers of the methodology (CodeGraph, Serena,
Context7, Playwright). Edit `REPO` first: paths are absolute and re-pinned on every machine.

| Server | Role in the method | Notes |
|---|---|---|
| CodeGraph | survey, callers, blast radius | `--path` = absolute repo path ([`../codegraph/`](../codegraph/)) |
| Serena | references by class before rename/delete | `--context agent --project <repo>` ([`../serena/`](../serena/)) |
| Context7 | live library docs | stdio via `npx`, or HTTP with `transport: "streamable-http"` |
| Playwright | the consumer-visible contract | add it when the outbound gate needs it |

HTTP servers: `{"url":"https://…","transport":"streamable-http"}` [docs].

## The other direction

`openclaw mcp serve` exposes OpenClaw conversations to an external MCP client, so Claude Code or Codex can
read and answer them [docs]. `openclaw attach` connects Claude Code to a Gateway session with scoped MCP
tools [TESTED: help]. Neither is needed for the methodology.

`mcp list` shows only OpenClaw-managed entries, not `mcporter` servers from `config/mcporter.json`
[TESTED: the note it prints].
