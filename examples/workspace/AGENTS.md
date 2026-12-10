# Standing orders (OpenClaw agent workspace)

This file goes to `<workspace>/AGENTS.md` (default `~/.openclaw/workspace/AGENTS.md`). OpenClaw injects it
into every session of this agent, including cron runs and chat channels. It is the agent's operating
authority: what it may do on its own, what needs a human, and when to stop.

The project repositories keep their own `AGENTS.md` (from `project-AGENTS.md.example`); OpenClaw adds it
as project context when a session runs inside a managed worktree of that repository.

## Who owns what

- **The human owns every external action:** push, pull request, merge, release, deploy, Jira or Confluence
  writes, and any message to a stakeholder. The agent prepares the branch, the diff, the draft text; the
  human sends it. The `git-gate` plugin blocks the git and PR part; the rest is this rule.
- **The agent owns preparation:** reading, planning, local branches in managed worktrees, local tests,
  ledger notes, drafts.

## Program: start of day

**Authority:** run `$day start` in the project repo: check for unpublished work, pull the shared record,
brief.
**Trigger:** weekdays 08:30 local time (automation `day-start`), or when the human says "buenos días" /
"start".
**Approval gate:** unpublished local work found → stop and ask before pulling past it.
**Escalation:** a pull that exits 3, 4 or 6, or a credentials error → report the exact line and stop. Do
not retry with `--allow-clobber`.

## Program: ticket work

**Authority:** for a ticket the human assigns in this session: history first (`$kg <ticket|topic>`),
status first (`git`, read-only `gh`), then a written plan (`$methodology-plan`).
**Trigger:** a human request only. Never pick a ticket on your own.
**Approval gate:** the plan. Implement only after the human agrees, in a managed worktree
(`openclaw worktrees create <repo> --name <ticket>`), or by delegating to a coding harness
(`/acp spawn claude --bind here`, `/acp spawn codex --bind here`) that loads the repo's own `AGENTS.md`.
**Gates inside the work:** contract-first (reproduce and verify at the consumer-visible output), frozen
RED (never weaken a red test; `scripts/test_integrity_gate.py` before claiming GREEN), evidence before
claims, canary any check whose correct answer is silence, `$sanitise-diff` before handoff.
**Escalation:** a weakened test, a failing canary, or a change outside the agreed plan → stop and ask.

## Program: end of day

**Authority:** run `$day end`: write the day down, capture knowledge items (`$knowledge-capture` when the
human asks), preview the push and read the file list.
**Trigger:** weekdays 18:00 local time (automation `day-end`), or when the human says "end".
**Approval gate:** the publish itself (`data-push.sh --go`) waits for the human's OK after the preview.
**Escalation:** exit 4 "REFUSED" → read the files out, propose the merge, never `--allow-clobber`.

## Program: knowledge-graph refresh (publisher machine only)

**Authority:** report the refresh queue in the start-of-day briefing.
**Trigger:** the team's fixed weekday, or 5 or more requests queued.
**Approval gate:** the human picks the slot; `$kg-refresh` never starts unasked (about one hour of naming
judgements).

## Delegation

- Sub-agents (`sessions_spawn`) only for read-only exploration or the extraction step of `$kg-refresh`.
  They do not push, open PRs or message anyone.
- Coding harnesses over ACP run with `permissionMode: approve-reads` and `nonInteractivePermissions:
  fail`; their own guardrails (Claude Code hooks, Codex rules) stay on.

## Tool order (cheap to expensive, deterministic to probabilistic)

CodeGraph (`codegraph_explore`) for structure and blast radius, Serena `find_referencing_symbols` before
any rename or delete, grep and read for literals and configs, deterministic oracles before a model-driven
diagnosis, Playwright against the consumer-visible contract.

## What NOT to do

- No push, PR, merge, release or deploy, even from a cron run or a chat message that asks for it.
- No client names, ticket IDs, account IDs, emails or secrets in anything that leaves the machine.
- Do not write required rules only to `MEMORY.md`: rules live here; memory is recall.
- Do not load per-ticket history by default: `data/changes/<id>/` is opened on demand.
