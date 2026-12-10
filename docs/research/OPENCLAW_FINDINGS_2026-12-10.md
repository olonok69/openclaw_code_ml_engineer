# OpenClaw findings — 10 December 2026

Every OpenClaw claim in this volume traces to this file. Markers:

- **[TESTED]** run locally on **OpenClaw 2026.12.7** (npm `openclaw@2026.12.7`, Node 24) with an isolated state
  directory (`OPENCLAW_STATE_DIR`), without a model call and without a running Gateway.
- **[docs]** the documentation shipped in the `openclaw/openclaw` repository (`docs/`), read on 2026-12-10.
- **[source]** the same repository at commit `3c9e8534d` (2026-12-10).
- **UNTESTED** described by the docs but not run here (needs a model provider, a running Gateway or a channel).
- **NOT DOCUMENTED** neither the docs nor the source say.

OpenClaw ships date-versioned releases (2026.12.7 stable; 2026.12.9 betas on the same day). Re-check before reuse.

## 0. What OpenClaw is (and why it changes the port)

OpenClaw is a self-hosted **personal agent Gateway**: one always-on process that owns chat channels (Slack,
Telegram, WhatsApp, Matrix…), sessions, a scheduler, memory and tools, and runs agents on top of them [docs]. It is
not a coding CLI first. For code it either uses its own tools (`exec`, file tools, managed git worktrees) or drives
external coding harnesses through **ACP** (Claude Code, Codex, Cursor, Copilot, Gemini CLI, OpenCode…) or the native
Codex app-server plugin [docs: `tools/acp-agents.md`].

Consequence for the methodology: the agent that needs the gates is the **orchestrator** — the one that can be woken
by a cron job or a chat message at 3 a.m. and that can start a coding harness in a worktree. The methodology moves
from "rules for the coding session" to **standing orders** for an autonomous agent.

## 1. Install, setup, modes

| Fact | Evidence |
|---|---|
| `npm i -g openclaw` installs the `openclaw` CLI; it warns on Node 22 (SQLite NUL truncation) and asks for 24.16+ / 26.1+ | [TESTED] |
| `openclaw setup --baseline` creates config, workspace and session folders; `openclaw onboard` is the guided path | [TESTED] |
| Config file: `<state-dir>/openclaw.json` (JSON5); `openclaw config set/get/validate` | [TESTED] `config validate` → "Config valid" |
| Surfaces: chat channels, Control UI (`openclaw dashboard`), terminal UI (`openclaw tui`, `openclaw chat`), `openclaw agent` (one turn via the Gateway, `--local` embedded), `openclaw agent exec` for CI | [TESTED] `--help`; [docs] |
| `--profile <name>` and `--dev` isolate state under `~/.openclaw-<name>` | [TESTED] help |
| `openclaw migrate <provider>` imports state from another agent system; the Control UI imports memory from Codex, Claude Code and Hermes into `memory/imports/` | [TESTED] help; [docs] `concepts/memory.md` |

## 2. Workspace and memory

| Fact | Evidence |
|---|---|
| The workspace (`~/.openclaw/workspace`) is the agent's home and default cwd, **not a sandbox** | [docs] `concepts/agent-workspace.md` |
| Bootstrap files injected every session: `AGENTS.md`, `SOUL.md`, `USER.md`, `IDENTITY.md`, `BOOTSTRAP.md` (first run), `MEMORY.md`; `BOOT.md` runs on Gateway start with the `boot-md` hook | [docs] |
| Daily notes `memory/YYYY-MM-DD.md` + curated `MEMORY.md`; `openclaw memory` (search, index, forget, promote); "dreaming" promotes short-term recalls | [docs]; [TESTED] `memory --help` |
| Recommended: keep the workspace in a **private git repo** as backup | [docs] |
| Secrets, config and sessions live under `~/.openclaw/`, outside the workspace | [docs] |
| A session that runs in another folder (a managed worktree of a project repo) adds **only that folder's `AGENTS.md`** as project context, after the agent's own files; `SOUL.md`, `USER.md` and `MEMORY.md` still come from the agent workspace | [docs] `concepts/system-prompt.md` |
| Standing orders go in the workspace `AGENTS.md` (always injected); arbitrary files in subfolders are not injected | [docs] `automation/standing-orders.md` |

## 3. Permissions

| Fact | Evidence |
|---|---|
| `tools.exec.mode`: `deny`, `allowlist`, `ask`, `auto` (allowlist + auto-reviewer on misses), `full` | [docs] `tools/permission-modes.md` |
| **Default on a fresh baseline: `full`, no approval prompts** | [TESTED] `openclaw exec-policy show` → "auto · full · no approval prompts · fallback deny" |
| After `openclaw config set tools.exec.mode ask`: "allowlist · ask on miss · fallback deny" | [TESTED] |
| Allowlist patterns match the **executable only, not its arguments** (`openclaw approvals allowlist add "/usr/bin/uname"`) | [docs] `cli/approvals.md` |
| Approvals can only tighten `tools.exec`, never loosen it; with no approval UI available, prompts resolve to the ask fallback (default `deny`) | [docs] `tools/exec-approvals.md` |
| Approvals "are not a per-user auth boundary or filesystem read-only policy" | [docs] |
| Sandboxing is off by default: `agents.defaults.sandbox.mode` (`off`/`non-main`/`all`), `workspaceAccess` (`none`/`ro`/`rw`); Docker, Podman, SSH, OpenShell backends | [docs]; [TESTED] keys accepted by `config validate` |
| ACPX harness permissions are separate: `plugins.entries.acpx.config.permissionMode` (`approve-reads`/`approve-all`/`deny-all`), `nonInteractivePermissions` (`fail`/`deny`) | [docs]; [TESTED] keys accepted (warning: plugin not installed) |
| `tools.exec.mode: auto` drives native Codex sessions to `on-request` + `auto_review` + `workspace-write` | [docs] |
| `openclaw security audit` checks config and state for foot-guns | [TESTED] help |

Because allowlists see only the executable, an allowlist cannot say "git yes, git push no". That rule needs a
plugin hook (§8).

## 4. Skills

| Fact | Evidence |
|---|---|
| AgentSkills spec; `name` + `description` required; unknown keys tolerated | [docs]; [TESTED] a skill with `version: 1` is eligible |
| Precedence: `<workspace>/skills` > `<workspace>/.agents/skills` > `~/.agents/skills` > `<state-dir>/skills` > workshop > bundled > `skills.load.extraDirs` | [docs] `tools/skills.md` |
| Gating with `metadata.openclaw.requires` (`bins`, `anyBins`, `env`, `config`), `os`, `always` | [docs]; [TESTED] a skill requiring a missing binary shows "Needs setup", not visible to the model |
| `user-invocable`, `disable-model-invocation`, `command-dispatch: tool` | [docs] |
| Reference a skill in a prompt with `$name` (up to eight per message); user-invocable skills are also slash commands | [docs] |
| A project repo's `skills/` is reachable for every session through `skills.load.extraDirs` (lowest precedence). The docs disagree on whether an execution workspace's own `skills/` is also loaded (`tools/skills.md` yes, `concepts/system-prompt.md` "anchored to the agent workspace"): the course uses `extraDirs` | [docs]; [TESTED] `extraDirs` skill eligible in `skills check` |
| With `skills.load.extraDirs` pointing at a repo `skills/` folder, the four course skills are eligible and "Visible to model"; a workspace skill of the same name shadows the extra-dir one | [TESTED] `skills check`, `skills info` |
| `openclaw skills check / info / install` (ClawHub, `git:`, local path) | [TESTED] check, info |
| 26 bundled skills eligible on a bare install, 34 more need setup | [TESTED] |

## 5. MCP

| Fact | Evidence |
|---|---|
| `openclaw mcp add/set/list/show` manage `mcp.servers` in `openclaw.json`; `transport: "streamable-http"` for HTTP | [docs] `cli/mcp.md`, `cli/mcp/registry.md` |
| `openclaw mcp set context7 '{"command":"npx","args":["-y","@upstash/context7-mcp"]}'` writes the entry; `mcp list` shows it | [TESTED] |
| `openclaw mcp serve` exposes OpenClaw conversations to an external MCP client (Claude Code, Codex) | [docs] |

## 6. Delegation: sub-agents, ACP, Codex

| Fact | Evidence |
|---|---|
| Sub-agents: `sessions_spawn`, own session, announce the result to the requester; no session or message tools by default; `agents.defaults.subagents.model` for a cheaper model; `context: "fork"` | [docs] `tools/subagents.md`; [TESTED] `agents.defaults.subagents.maxConcurrent` accepted |
| ACP sessions run external harnesses: `/acp spawn claude --bind here`, `/acp spawn codex --bind here`, `sessions_spawn({ runtime: "acp" })`; needs the `@openclaw/acpx` plugin | [docs] `tools/acp-agents/*` |
| Native Codex app-server plugin: `/codex bind`, `/codex threads` | [docs] |
| `openclaw attach` attaches Claude Code to a gateway session with scoped MCP tools | [TESTED] help |
| Managed worktrees: own branch and checkout per task, snapshots, `openclaw worktrees create/list/remove/restore/gc` | [docs]; [TESTED] help |
| `openclaw worktrees create <repo> --name demo` creates branch `openclaw/demo` in `<state-dir>/worktrees/<repo-fingerprint>/demo` from local `HEAD` | [TESTED] |

## 7. Automation

| Fact | Evidence |
|---|---|
| Automations (scheduler): `openclaw automations create/add/list/runs`; `openclaw cron` is an alias; `--cron`, `--tz`, `--session main|isolated`, `--message`, `--announce`, `--no-deliver` | [TESTED] help; [docs] |
| Standing orders: programs in `AGENTS.md` with scope, triggers, approval gates and escalation rules | [docs] `automation/standing-orders.md` |
| Webhooks and Gmail PubSub triggers | [docs] |
| `openclaw agent exec` for CI and scripts (still injects existing `AGENTS.md`) | [docs] |

## 8. Hooks

| Fact | Evidence |
|---|---|
| Internal hooks (`HOOK.md` + handler) react to events; bundled: `boot-md`, `bootstrap-extra-files`, `command-logger`, `compaction-notifier`, `session-memory` | [TESTED] `openclaw hooks list` (5/5 ready) |
| Internal hooks cannot block tools; **plugin hooks** can: `api.on("before_tool_call")` → `{ block: true, blockReason }` or `requireApproval` | [docs] `automation/hooks.md`, `plugins/hooks/tool-policy.md` |
| `exec` takes its shell string in `params.command` | [docs] `tools/exec.md` |
| `process` manages running exec sessions (poll, log, kill, write, send-keys, paste) and carries no command; Code Mode's outer `exec` carries JavaScript and is marked `toolKind: "code_mode_exec"` | [docs] `tools/exec.md`, `plugins/hooks/tool-policy.md` |
| Native plugins run in the Gateway process; local installs need `--force --accept-capabilities` | [TESTED] install refused without `--accept-capabilities` |
| The course plugin `git-gate` registers `before_tool_call` with 0 diagnostics | [TESTED] `openclaw plugins inspect git-gate --runtime --json` |
| Its policy (`guard.mjs`) passes 7 unit tests incl. a known-answer canary, the `process` write path and Code Mode `exec` | [TESTED] `node --test` |
| The plugin blocking a real `exec` inside a live session | UNTESTED (needs a model and a running Gateway) |

## 9. Not verified here

A live Gateway with a model provider, channels, ACP harnesses, sub-agent spawning, cron runs and the plugin hook
firing on a real tool call. Those rows say UNTESTED; rehearse them on the presenter's machine with
`DEMO_RUNBOOK.md`.
