# The real workflow with OpenClaw

> Same 11-stage methodology as in Claude Code and Cursor; only the agent surface changes.
> Principle: **disciplined collaborator, not autopilot.** The human owns decisions and external actions.

## The project (sanitized context)

- Document extraction service (AWS Lambda, Python 3.12).
- Own repo + read-only context repos.
- **Output contract** = `status endpoint` JSON. Bugs are reproduced and verified there.

## The 11 stages

![Workflow — 11 stages](./flow.png)

> Diagram: [`flow.png`](./flow.png). Source: [`flow.mmd`](./flow.mmd) · `uv run --with pillow python render_flow.py`.

1. **Orient — history-first AND status-first.** Skill **`kg`** (or STATUS fallback) + `STATUS.md` +
   `git`/`gh`. In OpenClaw: the standing orders and the repo `AGENTS.md` point at these ledgers ([`../workspace/`](../workspace/)); invoke the graph with `$kg`.
2. **Inbound triage** — symptom on the contract (Playwright/F12). If not → push back, no code.
3. **Regression vs. pre-existing** — repro on prior baseline.
4. **Investigate** — CodeGraph → Serena → oracle `_diag_*.py` before spending the model on diagnosis.
5. **Plan** — the "ticket work" standing order stops here: write the plan to `data/changes/<ticket>/` (skill
   `methodology-plan`), get explicit human agreement, rejected options written down.
6. **Implement** — only after agreement, in a managed worktree or a harness over ACP; TDD RED → GREEN; minimal change. Once RED, the test is frozen:
   `scripts/test_integrity_gate.py --base <red-sha>` must be clean before GREEN, and only the human approves a
   weakening (with its reason, in `.test-integrity-allow`) — see `docs/ai-agents-code-methodology/scripts/`.
7. **Verify** — unit + scoped + regression; outbound (**five checks**): validate the instrument ·
   wrapper · local JSON (member list, not a total) · Docker image · look at the output.
8. **Document** — write-once under `data/changes/`.
9. **Sanitise** — skill `sanitise-diff` on **added** lines of the staged diff.
10. **Handoff** — the agent does **not** push/PR/deploy unless explicitly asked (the
    `git-gate` plugin blocks the git part [policy TESTED]). Prepares branch + handover and announces it.
11. **Bot review + persist** — triage findings; `FOLLOWUPS` / `PLAYBOOK`; each durable lesson / constraint /
   decision / convention as a **knowledge item** with its domain (`$day end`, step 1b); a KG refresh
   request if the corpus moved (the rebuild's extraction step can run with OpenClaw sub-agents).

## Cost per stage (same philosophy)

| # | Stage | Facts without a model call | Agent inference |
|---|---|---|---|
| 1 | Orient | `kg` · STATUS · git/gh | synthesize what to read |
| 2–3 | Triage / provenance | contract · baseline | classify |
| 4 | Investigate | CodeGraph · Serena · `_diag` | write diag + root cause |
| 5–7 | Plan / code / verify | pytest · Docker · Playwright | **expensive** (decide and create) |
| 8–11 | Docs / sanitise / handoff / persist | grep · bot · kg-refresh | write / triage |

## Two-level memory

**Level 1 — always-on:** workspace `AGENTS.md` (standing orders) + repo `AGENTS.md` (orientation, pointers). Both small.

**Level 2 — on-demand:** `data/changes/` (STATUS, SHARP_EDGES, PLAYBOOK, per-ticket, …).

Write-once: always-on **points**, does not copy. Ticket graph: skill `kg` over graphify artifacts
([`../../docs/KNOWLEDGE_GRAPH.md`](../../docs/KNOWLEDGE_GRAPH.md)).

Pack: [`../../docs/ai-agents-code-methodology/OPENCLAW_ADAPTATION.md`](../../docs/ai-agents-code-methodology/OPENCLAW_ADAPTATION.md).
