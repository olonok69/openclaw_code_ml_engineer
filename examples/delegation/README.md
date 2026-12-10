# Delegation: sub-agents, coding harnesses, worktrees (§06)

OpenClaw has three ways to hand work off. They solve different problems.

Evidence: [`../../docs/research/OPENCLAW_FINDINGS_2026-12-10.md`](../../docs/research/OPENCLAW_FINDINGS_2026-12-10.md) §6.

## 1. Sub-agents (`sessions_spawn`)

A sub-agent runs in its own session with its own context and tokens, and announces its result back to the
requester [docs: `tools/subagents.md`]. By default it has no session or message tools: it cannot talk to
anyone. That is the property the methodology wants for a scout.

```json5
agents: { defaults: { subagents: { maxConcurrent: 4, model: "<provider>/<cheaper-model>" } } }
```

`maxConcurrent` is accepted by `config validate` [TESTED]. Use `context: "fork"` only when the child really
needs the requester's transcript.

**Methodology use:** read-only exploration ("map the callers of `parse_header`, CodeGraph first, report,
do not edit") and the extraction step of `$kg-refresh`. Never push, PR or messages.

## 2. Coding harnesses over ACP

OpenClaw can start Claude Code, Codex and other coding agents as ACP sessions [docs: `tools/acp-agents.md`]:

```text
/acp spawn claude --bind here
/acp spawn codex --bind here
```

or `sessions_spawn({ runtime: "acp", ... })` from the agent. Needs the plugin:

```bash
openclaw plugins install npm:@openclaw/acpx
openclaw config set plugins.entries.acpx.config.permissionMode approve-reads
openclaw config set plugins.entries.acpx.config.nonInteractivePermissions fail
```

The harness loads its own project file (Claude Code `CLAUDE.md`, Codex `AGENTS.md`) and its own gates
(Claude Code hooks, Codex rules and sandbox). Two layers: OpenClaw's standing orders and `git-gate`
outside, the harness's guardrails inside. UNTESTED live in this volume.

Also: the native Codex plugin (`/codex bind`, `/codex threads`) and `openclaw attach`, which connects a
Claude Code session to a Gateway session [TESTED: help].

## 3. Managed worktrees

A managed worktree is a separate checkout on its own branch, owned by OpenClaw [docs]:

```bash
openclaw worktrees create /path/to/repo --name tkt-123     # [TESTED]
#  → branch openclaw/tkt-123
#    path   <state-dir>/worktrees/<repo-fingerprint>/tkt-123
openclaw worktrees list
openclaw worktrees remove <id>      # also: restore, gc
```

A session that runs inside the worktree gets the repo's `AGENTS.md` as project context. Unapproved work
stays on `openclaw/<name>`, away from the human's checkout; the human decides what merges.

## Which one

| | Sub-agent | Worktree + harness |
|---|---|---|
| Context | own session, result announced | own checkout and branch |
| Use it for | scout, review, KG extraction | implementing an agreed plan |
| Can message people | no (by default) | through the parent only |
| Cleanup | ends with the task | `worktrees remove` / `gc` |

Partition by branch before running in parallel; a human integrates.
