# Adapting the AI-agent methodology for OpenClaw

> Purpose: take the methodology from [`README.md`](README.md) / [`TECHNICAL.md`](TECHNICAL.md) and run it
> end to end with **OpenClaw** (npm `openclaw`), a self-hosted agent Gateway, keeping the same tool *roles*
> you use in Claude Code (CodeGraph, Serena, Playwright, graphify/`kg`, deterministic oracles).
>
> Companion pack (standing orders, project AGENTS.md, config, plugin, skills): [`openclaw/`](openclaw/).
> Sibling guides: [`CODEX_ADAPTATION.md`](CODEX_ADAPTATION.md), [`PI_ADAPTATION.md`](PI_ADAPTATION.md),
> [`CURSOR_ADAPTATION.md`](CURSOR_ADAPTATION.md), [`COPILOT_ADAPTATION.md`](COPILOT_ADAPTATION.md).
>
> **Verified 2026-12-10 against OpenClaw 2026.12.7.** Every OpenClaw fact comes from
> [`../research/OPENCLAW_FINDINGS_2026-12-10.md`](../research/OPENCLAW_FINDINGS_2026-12-10.md); markers:
> **[TESTED]** (run locally without a model call and without a running Gateway), **[docs]**, **UNTESTED**,
> **NOT DOCUMENTED**. Methodology revision **2026-12-06.3** ([`METHODOLOGY_REVISION.md`](METHODOLOGY_REVISION.md)).

---

## 0) The one thing to understand first

Every other volume adapts the methodology to a **coding session**: a person opens a terminal or an
editor, works with the agent, closes it. OpenClaw is different. It is an always-on Gateway that owns chat
channels, a scheduler, memory and tools, and runs an agent that can be woken by a cron job or by a message
at three in the morning. For code it uses its own tools (`exec`, file tools, managed git worktrees) or
drives the coding harnesses of the other volumes (Claude Code, Codex) over ACP.

So the question changes again. Pi asked "which part is discipline and which is mechanism?"; Codex asked
"which mechanism does the operating system enforce?". OpenClaw asks: **"what may this agent do when nobody
is watching?"** The methodology answers with **standing orders**: programs written in the workspace
`AGENTS.md`, each with its authority, trigger, approval gate and escalation rule.

| Gate | Strongest OpenClaw layer | Why |
|---|---|---|
| The human owns push / PR / merge / deploy | **Plugin hook** `before_tool_call` (`git-gate`) + standing order | Allowlists match the executable only, so they cannot say "git yes, git push no"; the hook reads the full command |
| Nothing runs unreviewed by default | `tools.exec.mode: ask` (or `auto`) | The fresh-install default is `full`, no prompts [TESTED] |
| Unattended sessions are contained | `agents.defaults.sandbox.mode: non-main` | Cron runs, sub-agents and channel sessions run in a sandbox; the main session stays on the host |
| Plan before code | Standing order "ticket work": plan file + human agreement, then a managed worktree | There is no plan mode; the gate is the order plus the worktree |
| Frozen RED | `scripts/test_integrity_gate.py` before claiming GREEN | Same script as every volume |

---

## 1) What transfers unchanged

1. Plan -> agree -> implement.
2. Verify via the consumer-visible output contract, not internal functions.
3. Solve the general class of issue, not one sample input.
4. Keep a durable decision trail (why, what changed, how verified).
5. Human owns irreversible external actions (merge, deploy, stakeholder comms).
6. **Canary the instrument before believing it**, the negative too.
7. **Read the machine/session role before writing shared state**: the project `AGENTS.md` points at a
   machine-local `IDENTITY.md`.

If you keep only five rules, keep **1–5**. Rule 5 matters more here than anywhere: an agent with a chat
channel can message people.

---

## 2) Claude Code → OpenClaw surface map

| Role in the methodology | Claude Code | OpenClaw (2026.12.7) |
|---|---|---|
| Always-loaded orientation | `CLAUDE.md` + `~/.claude/CLAUDE.md` | Workspace bootstrap files: `AGENTS.md`, `SOUL.md`, `USER.md`, `IDENTITY.md`, `MEMORY.md` [docs]. A managed worktree of a project adds **that repo's `AGENTS.md`** as project context [docs] |
| Standing authority | (none: the session ends) | **Standing orders** in the workspace `AGENTS.md` + automations [docs] |
| On-demand detail | `data/changes/**` | Same path, unchanged |
| Skills (`kg`, `day`, …) | `~/.claude/skills/` → `/kg` | AgentSkills `SKILL.md`; `$kg` in a prompt or `/kg` as a command; `skills.load.extraDirs` for a repo folder [TESTED]; gating with `metadata.openclaw.requires` [TESTED] |
| Hard gates (block push) | Hooks (`exit 2`) + allowlist | **Plugin hook** `before_tool_call` returning `{ block: true }` [registration TESTED, firing UNTESTED] |
| Permission prompts / allowlist | `settings.json` allow/deny | `tools.exec.mode` `deny`/`allowlist`/`ask`/`auto`/`full` [TESTED]; allowlist of executables [docs] |
| Sandbox | Optional | Off by default; `sandbox.mode` `off`/`non-main`/`all`, Docker/Podman/SSH backends [docs] |
| Plan gate | Plan mode | Standing order + plan file in `data/changes/<id>/`; no plan mode |
| Isolated work | Subagents / worktrees | Sub-agents (`sessions_spawn`) [docs]; managed worktrees `openclaw worktrees create` (branch `openclaw/<name>`) [TESTED] |
| Coding harness | itself | Claude Code or Codex over ACP (`/acp spawn claude --bind here`), native Codex (`/codex bind`) [docs] |
| Persistent memory | auto-memory + claude-mem | `memory/YYYY-MM-DD.md` + `MEMORY.md` in the workspace, `openclaw memory search` [docs]; a recall layer only |
| Scheduling | `/loop`, external cron | `openclaw automations create --cron … --tz …` [flags TESTED] |
| Headless / CI | `claude -p` | `openclaw agent exec` (still injects `AGENTS.md`) [docs] |
| GSD | Supported | Not native. Stance: GSD stays in Claude Code; OpenClaw can start that Claude Code over ACP |
| Moving from another agent | — | `openclaw migrate`; the Control UI imports Claude Code and Codex memory into `memory/imports/` [docs] |

---

## 3) The 11 stages in OpenClaw

| # | Stage | OpenClaw practice | Preferred tools |
|---|---|---|---|
| 1 | Orient | Standing orders load → `$day start` (automation or request) → `$kg` → `git`/`gh` live state | Skill `kg` · ledgers · `exec` |
| 2 | Inbound triage | Reproduce at the **output contract** before any edit | Playwright MCP · contract fixture |
| 3 | Provenance | Repro on the pre-change baseline in its own managed worktree | `openclaw worktrees create` |
| 4 | Investigate | Deterministic oracle first; a read-only sub-agent for wide reads | CodeGraph → Serena → `_diag_*.py` |
| 5 | Plan | `$methodology-plan` → plan file → **stop for agreement** (in the channel the human uses) | plan file · human |
| 6 | Implement | In a managed worktree, or delegated to Claude Code / Codex over ACP. TDD RED → GREEN; frozen RED | `exec` / ACP harness → gate |
| 7 | Verify | Unit + scoped + full suite; outbound gate ×5 | Tests · Playwright · Docker |
| 8 | Document | Write-once: issue note, STATUS pointer, QA, handover | Templates under `data/changes/` |
| 9 | Sanitise | Scan **added** staged lines | `$sanitise-diff` |
| 10 | Hand off | Branch + handover ready; **do not** push/PR/deploy; announce it to the human | `git-gate` + standing order |
| 11 | Review + persist | Ledgers; knowledge items with their domain; `$day end`; KG refresh request | `$day` · `kg_refresh.sh request` |

---

## 4) Tool prevalence (same order as Claude Code)

Encode it in both `AGENTS.md` files (workspace and project):

> For "what is this / who depends / what breaks", call **CodeGraph `codegraph_explore` first**. Use
> **Serena `find_referencing_symbols`** before rename/delete. Use grep/read only for literals. For
> history-first orientation, run `$kg` before grepping `data/changes/`.

The table of needs and tools is the same as in [`CODEX_ADAPTATION.md`](CODEX_ADAPTATION.md) §4; the
servers are declared under `mcp.servers` (`openclaw mcp set <name> '<json>'`) [TESTED].

---

## 5) Fast path — install the OpenClaw pack (30–60 minutes)

Steps and verification: [`openclaw/README.md`](openclaw/README.md). In short: standing orders into the
workspace `AGENTS.md`, project orientation into the repo `AGENTS.md`, `tools.exec.mode ask`, the two
skill folders in `skills.load.extraDirs`, the `git-gate` plugin linked, ACPX on `approve-reads` + `fail`,
then `openclaw exec-policy show`, `node --test`, `openclaw plugins inspect git-gate --runtime --json` and
`openclaw skills check`.

---

## 6) Context architecture in OpenClaw

| Layer | Where | Rule |
|---|---|---|
| Standing authority | workspace `AGENTS.md` | Programs: authority, trigger, approval gate, escalation. Every session, cron runs included |
| Personality and user | `SOUL.md`, `USER.md` | Tone and preferences, never rules |
| Project orientation | repo `AGENTS.md` | Loaded in managed worktrees of that repo; pointers, not copies |
| On demand | skills | Only name and description cost tokens until a skill is used |
| Durable record | `data/changes/**`, knowledge items | Written once, read by pointer |
| Recall aid | `MEMORY.md`, `memory/*.md` | Never the only home of a rule |

---

## 7) Skills: what ports and how

All nine methodology skills port with the same `SKILL.md` (see [`openclaw/skills/`](openclaw/skills/)).
Changes: a `metadata.openclaw.requires` line, so a machine without `python3`, `git` or `uv` does not
offer a skill that cannot run [TESTED]; `day end` step 1b sweeps the workspace memory (`MEMORY.md` and
today's daily note); `knowledge-capture inventory --tool openclaw` lists that memory (scanner added in the course copy of the
tool, with two tests); `kg-refresh` spawns its extraction sub-agents with `sessions_spawn` and caps them with
`agents.defaults.subagents.maxConcurrent` (UNTESTED with graphify: the first run is a rehearsal).

---

## 8) Governance policy (minimum)

- `tools.exec.mode: ask` for a personal machine, `auto` for a supervised coding host; never leave the
  default `full` on a Gateway that has chat channels.
- `git-gate` plugin linked and enabled on every Gateway; `node --test` after each edit of `guard.mjs`.
- `sandbox.mode: non-main` (or `all`) so unattended sessions run contained.
- ACPX harnesses: `permissionMode: approve-reads`, `nonInteractivePermissions: fail`; their own
  guardrails (Claude Code hooks, Codex rules) stay on inside them.
- Automations announce; they never publish. `$day end` stops at the push preview.
- `openclaw security audit` after every config change.

---

## 9) Folder structure

```text
~/.openclaw/openclaw.json              # exec mode, sandbox, skill dirs, plugins, MCP (not in any repo)
~/.openclaw/workspace/AGENTS.md        # standing orders (private git repo recommended)
~/.openclaw/workspace/MEMORY.md        # recall, never rules
<kit>/openclaw/plugins/git-gate/       # linked plugin
<kit>/openclaw/skills/<name>/SKILL.md  # methodology skills (extraDirs)
<repo>/AGENTS.md                       # project orientation, points to IDENTITY.md and the ledgers
<repo>/skills/<name>/SKILL.md          # project skills (extraDirs)
<repo>/data/changes/                   # the engineering record (gitignored)
<repo>/scripts/test_integrity_gate.py  # frozen-RED gate
```

---

## 10) 14-day rollout (OpenClaw)

| Days | Step |
|---|---|
| 1–2 | Install; `tools.exec.mode ask`; link `git-gate`; canary it with `node --test` and a live "git push" request |
| 3–4 | Standing orders in the workspace `AGENTS.md`; project `AGENTS.md` in the repo |
| 5–6 | MCP: CodeGraph + Serena + Playwright; skills folders in `extraDirs`; `openclaw skills check` |
| 7–8 | First ticket through the 11 stages in a managed worktree; then the same ticket delegated over ACP |
| 9–10 | `day-start` / `day-end` automations announcing to one channel; knowledge items; `IDENTITY.md` |
| 11–12 | Sandbox `non-main`; `openclaw security audit`; review which programs ran unattended |
| 13–14 | Retrospective: which gate fired, which never did (canary it) |

---

## 11) Honest gaps vs Claude Code

- The default is permissive: a fresh install runs `exec` in `full` mode with no prompts [TESTED].
- Allowlists see the executable, not its arguments: argument-level rules need a plugin.
- The plugin hook firing on a live `exec` call is UNTESTED in this volume (registration and policy are
  tested); rehearse it with [`../../DEMO_RUNBOOK.md`](../../DEMO_RUNBOOK.md).
- An agent on the host with write access can edit `openclaw.json` or the workspace: keep the main session
  supervised and put unattended work in the sandbox.
- No plan mode and no GSD. The plan gate is a standing order; GSD runs in Claude Code started over ACP.
- The docs disagree on whether a worktree's own `skills/` folder is loaded; the pack uses `extraDirs`.

---

## 12) Direct answer

The methodology runs in OpenClaw, but its centre of gravity moves. In the other volumes the gates protect
a session a person is watching; here they protect an agent that works on a schedule and talks on chat
channels. Standing orders turn the methodology into the agent's job description, the `git-gate` plugin
turns its most important rule into code, and the coding itself can still happen in Claude Code or Codex,
with their own gates, started by OpenClaw.
