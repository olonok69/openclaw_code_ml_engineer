# Examples for the OpenClaw volume

Same structure as the `examples/` folders of the sibling volumes, rewritten for **OpenClaw 2026.12.7**
(verified 2026-12-10). The methodology and the tool roles (CodeGraph, Serena, Playwright, graphify) stay;
the product surface changes. Every OpenClaw claim traces to
[`../docs/research/OPENCLAW_FINDINGS_2026-12-10.md`](../docs/research/OPENCLAW_FINDINGS_2026-12-10.md).

Full adaptation guide: [`../docs/ai-agents-code-methodology/OPENCLAW_ADAPTATION.md`](../docs/ai-agents-code-methodology/OPENCLAW_ADAPTATION.md).

## Index (mapped to the course sections)

| Folder | § | Claude Code topic | OpenClaw equivalent |
|---|---|---|---|
| [`setup/`](./setup/) | 01 | Install, surfaces | `npm i -g openclaw`, `setup --baseline`, profiles, Gateway surfaces |
| [`workspace/`](./workspace/) | 02–03 | `CLAUDE.md`, two tiers | Workspace bootstrap files; **standing orders** in `AGENTS.md`; repo `AGENTS.md` in worktrees |
| [`memory/`](./memory/) | 02–03 | Auto-memory, context | `MEMORY.md` + daily notes; context per turn |
| [`permissions/`](./permissions/) | 02 | Allowlist + approvals | `tools.exec.mode` (default `full`), allowlist of executables, sandbox, ACPX permissions |
| [`mcp/`](./mcp/) | 04 | `.mcp.json` | `mcp.servers` in `openclaw.json`, `openclaw mcp set` |
| [`skills-plugins/`](./skills-plugins/) | 05 | Skills, plugins | Same `SKILL.md` + `metadata.openclaw.requires` gating; `$name`; native plugins |
| [`delegation/`](./delegation/) | 06 | Subagents, worktrees | `sessions_spawn`, Claude Code / Codex over ACP, managed worktrees |
| [`plugins/`](./plugins/) | 07 | Hooks (`exit 2`) | `before_tool_call` plugin hook: `git-gate` (7 tests) |
| [`automation/`](./automation/) | 07 | `claude -p`, cron | `openclaw automations`, `openclaw agent exec` |
| [`methodology/`](./methodology/) | 08–11 | 11-stage flow | Same flow + OpenClaw surface; `tools/`, `s3-sync/` |
| [`codegraph/`](./codegraph/) · [`serena/`](./serena/) | 09 | MCP tools of the method | Same servers through OpenClaw MCP |
| [`gsd/`](./gsd/) | 09 | GSD plugin | Claude Code only; standing order + plan files, or GSD inside a harness |

## Live in this repo

`../skills/` (`audit`, `audit-python`, `deploy-staging`, `kg`), loaded by pointing
`skills.load.extraDirs` at it. Demo targets: `../ex_npm/`, `../ex_app/`, `../ex_staging/`. The repo
`../AGENTS.md` is what a worktree session of this repo sees.

## What differs from Claude Code — read before copying

| Claude Code | OpenClaw |
|---|---|
| A session a person opens | An always-on Gateway: channels, scheduler, sub-agents |
| `CLAUDE.md` + auto-memory | Workspace `AGENTS.md` (standing orders) + `MEMORY.md`; repo `AGENTS.md` in worktrees |
| `settings.json` allow/deny | `tools.exec.mode`; allowlists match the executable only; **default `full`** |
| Hooks block with `exit 2` | Internal hooks cannot block; a plugin `before_tool_call` can |
| `/name` for a skill | `$name` or `/name`; gating with `metadata.openclaw.requires` |
| Subagents | `sessions_spawn`; coding delegated to Claude Code / Codex over ACP |
| Plan mode | none: standing order + plan file + managed worktree |
| GSD | not supported natively |

What travels unchanged: `SKILL.md` files, MCP servers, the 11-stage discipline, `data/changes/` ledgers,
`_diag_*.py` oracles, Playwright for the contract, Docker for the outbound gate.
