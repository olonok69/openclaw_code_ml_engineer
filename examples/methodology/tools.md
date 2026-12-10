# Tool prevalence — what OpenClaw uses and when

The workspace and repo `AGENTS.md` do not only say *what* to do; they say **which tool**
and in what order. That turns "I have MCP installed" into "the agent pulls the right tool."

## The golden rule: graph navigation before reading files

> **"For 'what is this / who depends / what do I touch', a `codegraph_explore` **first** — source + call
> paths + blast radius + test-coverage flags in one call (treat the source it returns as ALREADY
> read; do not re-open it). Serena `find_referencing_symbols` for the **precise** check before renaming or
> deleting a helper (disambiguates by class). grep/Read only for literals."** — rule in
> both `AGENTS.md` files. In OpenClaw the servers are declared under `mcp.servers` in `openclaw.json`
> (`openclaw mcp set`).

> **Two graphs, two domains.** CodeGraph indexes the *code*; the **`kg`** skill (graphify) indexes
> *project memory* (tickets, sharp edges). Detail: [`../../docs/KNOWLEDGE_GRAPH.md`](../../docs/KNOWLEDGE_GRAPH.md).

## Prevalence table

| I need… | Preferred tool | Why / rule |
|---|---|---|
| Survey: what is / who depends / blast / tested? | **CodeGraph** `codegraph_explore` | 1 query; treat as ALREADY read |
| Precise check before rename/delete | **Serena** `find_referencing_symbols` | Mandatory; disambiguates by class |
| Body / overview of a large file | Serena `find_symbol` / `get_symbols_overview` | Or the source from `explore` |
| Output contract | **Playwright** / F12 | What the consumer sees |
| Deployed runtime | **Docker** (same image) | Green tests ≠ what was shipped |
| Cheap root cause | **Oracle** (`_diag_*.py` / parser) | No model call to diagnose |
| Cloud logs / config | **AWS CLI** (read-only) | First-class debugging |
| Library docs | **Context7** | Vs training cutoff |
| git / PRs | `gh`, `git` | status-first |
| Tickets / lessons in the area | **Skill `kg`** (or STATUS fallback) | history-first before grep |
| Live ticket status / a wiki page | **Skill `atlassian`** ([`tools/atlassian/`](./tools/atlassian/)) | GET only, enforced in code; tickets and Confluence are written by the person (Confluence: plan → diff → OK per page) |
| Evidence of a failed run | **Skill `evidence`** ([`tools/README.md`](./tools/README.md)) | The log line is the index; S3 version chosen by time window, not the current one; read-only |
| Independent parallel work | **OpenClaw sub-agents** (`sessions_spawn`) or a harness in a managed worktree | Without cluttering the main thread ([`../delegation/`](../delegation/)) |

## Install and smoke

Runbook to configure the 5 tools (CodeGraph, Serena, Playwright, Context7, kg) and try them:
[`../../docs/ai-agents-code-methodology/AGENT_SETUP_TOOLS.md`](../../docs/ai-agents-code-methodology/AGENT_SETUP_TOOLS.md)
(register the servers with `openclaw mcp set` — see [`../mcp/`](../mcp/)) · smoke: `openclaw mcp list`.

## The order (cheap → expensive)

1. Orientation: `STATUS.md` + `git`/`gh` + skill **`kg`**
2. Navigation: CodeGraph → Serena
3. Diagnosis: deterministic oracle
4. Environment: AWS CLI
5. Contract: Playwright
6. Outbound: wrapper + Docker
7. Only at the end: model call to verify the fix

## Skills vs oracles

| | **Skills / MCP** | **Oracles** (`_diag`, parser) |
|---|---|---|
| What it is | Registered capability (auto-select by `description`) | Code the agent writes and runs with `bash` |
| Where (OpenClaw) | `skills.load.extraDirs` · `<workspace>/skills/` · MCP | `data/changes/<ticket>/` (gitignored) or `src/`/`tests/` |
| Examples | `kg`, `sanitise-diff`, Serena, CodeGraph, Playwright | `_diag_pdf.py` |

In Claude Code `/kg` lived in `~/.claude/skills/`. In OpenClaw the **same `SKILL.md`** loads (unknown
frontmatter keys are tolerated, [TESTED]), gains a `metadata.openclaw.requires` line and is invoked as `$kg`.

## Permissions (different from Claude and Cursor)

Claude Code: hand-curated allowlist in `settings.local.json` (`mcp__serena__…`, etc.).
Cursor: rules + UI approvals + hooks + `permissions.json`.

OpenClaw: the *policy* lands on four layers:

1. **`tools.exec.mode`**: `ask` (kit default) instead of the fresh-install `full`; allowlist entries match
   the executable only.
2. The **`git-gate` plugin** (`before_tool_call`): blocks push / PR mutations / release in `exec`, in a
   `process` write and in Code Mode ([`../plugins/`](../plugins/)).
3. The **sandbox** for non-main sessions (cron runs, sub-agents, channel sessions).
4. **ACPX permissions** for harnesses: `approve-reads`, `nonInteractivePermissions: fail`; the harness's
   own hooks or rules inside.

Details: [`../permissions/`](../permissions/).
