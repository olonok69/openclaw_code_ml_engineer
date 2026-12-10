# OpenClaw surface pack

Copy-ready files to run the methodology in **OpenClaw**. Mapping and rationale:
[`../OPENCLAW_ADAPTATION.md`](../OPENCLAW_ADAPTATION.md). Verified against OpenClaw 2026.12.7 on 2026-12-10
(see [`../../research/OPENCLAW_FINDINGS_2026-12-10.md`](../../research/OPENCLAW_FINDINGS_2026-12-10.md)).

OpenClaw is an always-on agent Gateway, not a coding CLI. The methodology therefore lives in two places:
the **agent workspace** (standing orders that apply to every session, including cron runs and chat
channels) and the **project repo** (orientation that applies when the agent, or a coding harness it
starts, works on that code).

| File | Goes to | Role |
|---|---|---|
| `workspace/AGENTS.md.example` | `<workspace>/AGENTS.md` (default `~/.openclaw/workspace/`) | Standing orders: programs with authority, trigger, approval gate, escalation |
| `project-AGENTS.md.example` | `<repo>/AGENTS.md` | Project orientation: gates, tool order, pointers (loaded in managed worktrees and by Codex over ACP) |
| `openclaw.json5.example` | merge into `<state-dir>/openclaw.json` | Exec mode `ask`, sandbox for non-main sessions, skill dirs, `git-gate`, ACPX permissions, MCP servers |
| `plugins/git-gate/` | linked from its folder | `before_tool_call` hook: blocks push, PR writes, release and remote merges in `exec`; fails closed |
| `plugins/git-gate/guard.test.mjs` | stays here | `node --test` (7 tests, incl. a known-answer canary) |
| `skills/*/SKILL.md` | `skills.load.extraDirs` or `<workspace>/skills/` | `kg`, `kg-refresh`, `day`, `sanitise-diff`, `methodology-plan`, `atlassian`, `evidence`, `preview`, `knowledge-capture` (kit 2026-12-06.3), gated with `metadata.openclaw.requires` |

## Install

```bash
KIT=$(pwd)                                     # run from this folder
WS=$(openclaw config get agents.defaults.workspace 2>/dev/null || echo ~/.openclaw/workspace)
cp workspace/AGENTS.md.example "$WS/AGENTS.md"   # merge by hand if the file already has content
cp project-AGENTS.md.example /path/to/your/repo/AGENTS.md
openclaw config set tools.exec.mode ask
openclaw config set skills.load.extraDirs "[\"$KIT/skills\", \"/path/to/your/repo/skills\"]" --strict-json
openclaw plugins install --link --force --accept-capabilities "$KIT/plugins/git-gate"
openclaw config set plugins.entries.acpx.config.permissionMode approve-reads
openclaw config set plugins.entries.acpx.config.nonInteractivePermissions fail
openclaw gateway restart
```

Copy the MCP block of `openclaw.json5.example` with `openclaw mcp set <name> '<json>'`, one server at a
time, and re-pin the absolute paths on every machine.

## Verify (in this order)

1. `openclaw exec-policy show` → "allowlist · ask on miss · fallback deny". On a fresh install it reads
   "full · no approval prompts": that is the default, not an error. [TESTED]
2. `cd plugins/git-gate && node --test` → 7 tests pass. [TESTED]
3. `openclaw plugins inspect git-gate --runtime --json` → `typedHooks: before_tool_call`, no diagnostics.
   [TESTED]
4. `openclaw skills check` → the nine skills under "Ready and visible to model"; a skill whose binary is
   missing appears under "Missing requirements" and the model does not see it. [TESTED]
5. `openclaw config validate` → "Config valid". [TESTED]
6. In a chat session, ask the agent to `git push`: the plugin must answer "Blocked by policy". UNTESTED
   here (needs a model and a running Gateway): do it once on every machine.

## Day start and day end as automations

Standing orders say what to do; automations make it happen on time. Both need a running Gateway.
Flags verified with `--help`; the runs themselves are UNTESTED here.

```bash
openclaw automations create --name day-start --cron "30 8 * * 1-5" --tz Europe/Madrid \
  --session isolated --message 'Run $day start in /path/to/your/repo and brief me.' --announce
openclaw automations create --name day-end --cron "0 18 * * 1-5" --tz Europe/Madrid \
  --session isolated --message 'Run $day end up to the push preview, then wait for my OK.' --announce
openclaw automations list
```

The approval gate of `$day end` stays human: the automation stops at the preview and announces it.

## Re-pin per machine

`openclaw.json` carries absolute paths (workspace, skill dirs, plugin path, CodeGraph `--path`, Serena
`--project`). Change them on each machine, then `openclaw config validate` and `openclaw mcp list`.
