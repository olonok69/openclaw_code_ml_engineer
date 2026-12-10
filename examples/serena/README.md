# Serena — semantic code navigation (MCP in OpenClaw) (§13)

[Serena](https://github.com/oraios/serena) gives the agent symbol-level understanding through LSP.
Same tool as in Claude Code and Cursor; only **how the server is registered** changes.

## Registering it in OpenClaw

```bash
openclaw mcp set serena '{"command":"uvx","args":["--from","git+https://github.com/oraios/serena","serena","start-mcp-server","--context","agent","--project","/absolute/repo/path"]}'
openclaw mcp list
openclaw gateway restart
```

`--context agent` is Serena's generic preset for agent clients (check the Serena README for the version
you install). Running Serena inside a live OpenClaw session: UNTESTED in this volume.

The methodology wants Serena for **navigation**. A per-server tool filter like Codex's `enabled_tools` is
not verified for OpenClaw here; if Serena's editing tools must be unavailable, block them by name in a
`before_tool_call` plugin hook, the same mechanism as [`../plugins/`](../plugins/) (the exact tool names
OpenClaw gives MCP tools: NOT VERIFIED).

## The tools that matter

| Tool | What it does | When |
|---|---|---|
| `find_symbol` | Locate a symbol (`body=true` → its body) | One method out of a 5k-line file |
| `get_symbols_overview` | File skeleton | First look |
| `find_referencing_symbols` | References disambiguated by class | **Mandatory before rename/delete** |

## Precedence (same as in Claude Code and Cursor)

1. CodeGraph `codegraph_explore` first.
2. Serena `find_referencing_symbols` before rename/delete.
3. grep/read only for literals.

A read-only scout: a sub-agent spawned with these tools first ([`../delegation/`](../delegation/)).

## Permissions

Claude Code used an allowlist (`mcp__serena__…` in `settings.local.json`); Cursor uses UI approvals +
`permissions.json`. In OpenClaw the exec approvals govern host `exec`, not MCP tools; a `before_tool_call` plugin hook
sees every tool call and is the code-level gate if you need one.
