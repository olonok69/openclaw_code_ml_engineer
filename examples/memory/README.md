# Memory and context (§02, §03)

Evidence: [`../../docs/research/OPENCLAW_FINDINGS_2026-12-10.md`](../../docs/research/OPENCLAW_FINDINGS_2026-12-10.md) §2.

## How OpenClaw remembers

| Layer | Where | Who writes it |
|---|---|---|
| Daily notes | `<workspace>/memory/YYYY-MM-DD.md` | the agent, during the day |
| Curated memory | `<workspace>/MEMORY.md` (injected every session) | the agent, promoted from notes ("dreaming") |
| Imports | `<workspace>/memory/imports/` | Control UI import from Claude Code, Codex |

```bash
openclaw memory search "<topic>"     # find older notes
openclaw memory --help               # index, forget, promote [TESTED: help]
```

## Why it is not the record

It is one agent's view, on one machine, written by the model and reviewed by nobody. The methodology
keeps its two levels:

1. **Agent memory**: personal, in-flight state.
2. **Shared record**: `data/changes/` ledgers and knowledge items, written on purpose, read by everyone.

`$day end` (step 1b) and `knowledge-capture --tool openclaw` read `MEMORY.md` and the daily notes and
promote what someone else would be worse off not knowing. A rule found in memory moves to the workspace
`AGENTS.md`. Ask before trimming `MEMORY.md`, and back it up first.

## Context per turn

Every turn carries the workspace bootstrap files, the eligible skills' names and descriptions, the MCP
tool lists and the conversation. Keep `AGENTS.md` and `MEMORY.md` short; point to the ledgers.

For cheap scheduled runs, `openclaw automations create --light-context` uses a lightweight bootstrap
context [TESTED: help]. For CI, `agents.defaults.contextInjection: "never"` drops automatic workspace
injection in the embedded runtime [docs]; then the standing orders do not apply either, so use it only
for jobs that cannot touch the outside world.
