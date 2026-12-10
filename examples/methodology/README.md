# The real working methodology — with OpenClaw as the agent (§08, §11)

How the **same** 11-stage course methodology (born in Claude Code, carried to Cursor, Pi, Copilot and Codex)
runs with **OpenClaw** as the agent. Not an ideal template: the production flow, with the adapted surface
(standing orders in the workspace `AGENTS.md`, a repo `AGENTS.md`, skills, exec approvals, the `git-gate`
plugin, sub-agents, ACP harnesses, MCP). The method is unchanged; only the surface moves.

| File | What it is |
|---|---|
| [`WORKFLOW.md`](./WORKFLOW.md) | The 11 stages + two-level memory, with OpenClaw tools. |
| [`REAL_EXAMPLE.md`](./REAL_EXAMPLE.md) | A concrete case (empty field) through the 11 stages. |
| [`tools.md`](./tools.md) | Prevalence: CodeGraph, Serena, Playwright, skill `kg`, oracles. |
| [`machine-sync.md`](./machine-sync.md) | Ops runbook (tarball bring-up + evolution to S3); OpenClaw adaptation note at the top. |
| [`s3-sync/`](./s3-sync/) | The shared-record scripts (genericised but real). Start from `config.env.example`. |
| [`tools/`](./tools/) | **Two real read-only tools**, genericised, with offline tests: a Jira/Confluence client that only sends GET (plus the one write path, to Confluence, with a human OK per page) and the evidence-capture core (which S3 version a run actually used). |
| [`../../docs/synchro/s3-sync/README.md`](../../docs/synchro/s3-sync/README.md) | Shared engineering record on S3 (sync vs mount, roles, identity, guard both directions). |
| [`../../docs/KNOWLEDGE_GRAPH.md`](../../docs/KNOWLEDGE_GRAPH.md) | Ticket graph (graphify) — same scripts; skill `kg` works unchanged in OpenClaw. |
| [`../../docs/ai-agents-code-methodology/OPENCLAW_ADAPTATION.md`](../../docs/ai-agents-code-methodology/OPENCLAW_ADAPTATION.md) | Full adaptation pack (+ ready-to-copy `openclaw/` surface). |
| [`flow.png`](./flow.png) | Flow diagram (render: `uv run --with pillow python examples/methodology/render_flow.py`). |

![Workflow — 11 stages](./flow.png)

## Central idea

> **The agent is a disciplined collaborator, not an autopilot. Autonomy is earned decision-by-decision.**

Deterministic gates (contract, oracle, tests, sanitise, human on externals) — same as in Claude Code
and Cursor. In OpenClaw the agent may run unattended, so the gates are written as **standing orders**
(authority, trigger, approval gate, escalation) and the push rule is enforced by the `git-gate` plugin
before `exec` runs. The rest is discipline.

## OpenClaw surface (what lives where)

| Role | Claude Code | Cursor | OpenClaw |
|---|---|---|---|
| Always-on orientation | `CLAUDE.md` | `AGENTS.md` + `.cursor/rules/` | workspace `AGENTS.md` (standing orders) + repo `AGENTS.md` in worktrees |
| Always-on gates | `CLAUDE.md` / rules | `.mdc` `alwaysApply` | standing orders + `tools.exec.mode ask` |
| Skills `kg`, sanitise… | `~/.claude/skills/` (`/kg`) | `.cursor/skills/` | `skills.load.extraDirs`, `<workspace>/skills/` (`$kg`) |
| MCP | `.mcp.json` / `claude mcp add` | `.cursor/mcp.json` | `mcp.servers` in `openclaw.json` / `openclaw mcp set` |
| Hard gates | hooks + allowlist | `.cursor/hooks.json` | `git-gate` plugin (`before_tool_call`, policy TESTED) + sandbox for non-main sessions |
| Plan gate | Plan mode | Plan mode | ticket-work standing order + plan file + human OK + managed worktree |
| External handoff | human | human (rules/hooks block push) | human (plugin blocks push; automations only announce) |

## How it fits with the tools

- **GSD** ([`../gsd/`](../gsd/)) — **Claude Code only**; in OpenClaw use plan files + the standing order + skills, or start Claude Code over ACP.
- **Skill `kg`** — same graphify scripts; ports unchanged. **`kg-refresh`** needs subagents for the
  semantic-extraction step — OpenClaw has them (`sessions_spawn`; UNTESTED with graphify).
- **CodeGraph / Serena / Playwright / Context7** — MCP in `openclaw.json` ([`../mcp/`](../mcp/)).
- **Docker** — outbound in the deployed image (same).

## Portability

Starter kit: [`../../docs/ai-agents-code-methodology/`](../../docs/ai-agents-code-methodology/)
(`OPENCLAW_ADAPTATION.md` + the `openclaw/` surface).
