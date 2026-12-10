# openclaw_code_ml_engineer — course / workshop repo

Lean always-on orientation for an agent working on this repo. Detail lives in the guides and `examples/`.

## What this repo is

Material for the **OpenClaw** volume of the course (volume 6, 3 parts): guides, PPTX and runnable
examples under `examples/`. Not an application codebase: it demos the OpenClaw surface (workspace and
standing orders, exec approvals, skills with gating, the `git-gate` plugin hook, sub-agents, ACP
harnesses, managed worktrees, MCP, automations).

OpenClaw adds this file as project context when a session runs in a managed worktree of this repo. The
agent's own rules come from its workspace `AGENTS.md` (standing orders; template in
`examples/workspace/AGENTS.md`).

## Demo surface

| Piece | Path | How to try |
|---|---|---|
| Skills | `skills/audit`, `audit-python`, `deploy-staging`, `kg` | point `skills.load.extraDirs` here; `openclaw skills check`; `$audit ex_npm` |
| Plugin hook | `examples/plugins/git-gate/` | `node --test`; `openclaw plugins install --link --force --accept-capabilities <path>` |
| Standing orders | `examples/workspace/AGENTS.md` | copy into the workspace `AGENTS.md` |
| Exec policy | `examples/permissions/` | `openclaw config set tools.exec.mode ask` · `openclaw exec-policy show` |
| MCP | `examples/mcp/mcp-servers.sh` | `openclaw mcp list` |
| Automations | `examples/automation/automations.sh` | needs a running Gateway |

Canonical teaching copies live under `examples/*` and `docs/ai-agents-code-methodology/openclaw/`; keep
them in sync if you edit one of them.

## Rules for any agent working here

- The human owns every external action: no push, PR, merge, release, deploy or message unless explicitly
  asked.
- OpenClaw claims must trace to `docs/research/OPENCLAW_FINDINGS_2026-12-10.md`; if it says NOT
  DOCUMENTED or UNTESTED, say so.
- Sanitised content only: no client names, ticket IDs, account IDs, emails or secrets.

## Pointers

- Talk track: `SPEAKER_GUIDE.md` · copy-paste reference: `TECHNICAL_GUIDE.md` · demos: `DEMO_RUNBOOK.md`
- Methodology pack: `docs/ai-agents-code-methodology/` (`OPENCLAW_ADAPTATION.md`, `openclaw/`)
