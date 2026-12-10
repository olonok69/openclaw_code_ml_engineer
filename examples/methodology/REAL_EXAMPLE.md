# A real example, end to end (OpenClaw)

> Same sanitized case as in the Claude Code course; the orchestrating agent is **OpenClaw**, and the code
> change runs in a managed worktree (or in Claude Code / Codex started over ACP).
> MCP tools and gates identical in role.

## The symptom

QA: *"The **'applicable law'** field shows empty in the UI, but it is written in the PDF."*
Attaches document + JSON from the `status endpoint`.

---

### 1 · Orient

**OpenClaw, first, without touching code** (the QA report arrives in the team channel):
- `$kg` with topic `"end of provision"` (or `kg_query.sh` / STATUS fallback) → danger zone +
  sharp edge *"the cut is applied in 3 places; do not unify."*
- Reads the pointed writeup and `STATUS.md`.
- `git branch -a` + `gh pr list` → correct base, no duplicate PR.

### 2 · Inbound triage

Contract JSON: field **empty** → Lambda's responsibility. Playwright confirms on the real UI.

### 3 · Provenance

Repro on prior baseline → **pre-existing**. Changes the story to QA; the fix is still worth doing.

### 4 · Investigate

- CodeGraph `codegraph_explore` (survey + blast radius) — do not open the entire 5k-line extractor.
- Serena for precise symbols / refs.
- `_diag_pdf.py` (oracle): layout without LLM → overflow into 2nd column. **Zero model calls to diagnose.**

### 5 · Plan

**Plan (the ticket-work standing order stops here; written to `data/changes/<ticket>/` and shown in the channel):** options + trade-offs; fix keyed on a structural property (multi-column), not on the
client's string. Human approves. Rejected option documented.

### 6 · Implement

After agreement, in `openclaw worktrees create <repo> --name <ticket>` (branch `openclaw/<ticket>`): RED test → minimal code → GREEN.

### 7 · Verify

Scoped + byte-identical regression (no-op) + outbound in **five checks**: validate the instrument ·
wrapper · local JSON (member list, not a total) · Docker image · look at the output.

### 8 · Document

Write-once: ticket note, STATUS, QA acceptance, handover.

### 9 · Sanitise

Skill `sanitise-diff` on added lines of the staged diff.

### 10 · Handoff

Branch + handover ready. **No** push/PR unless the human asks explicitly
(standing order + `git-gate` plugin). The plugin refuses `git push` in `exec` before it runs, including a
push typed into a running shell; the human gate remains mandatory. The agent announces "branch ready" in
the channel and stops.

### 11 · Bot review + persist

Bot triage; extra test; lesson → `PLAYBOOK.md`; `kg-refresh` if the graph should see the new ticket.

---

## Tool per stage

| Stage | Tool |
|---|---|
| Orient | Skill **`kg`** · STATUS · git · gh |
| Triage | Playwright / F12 |
| Investigate | CodeGraph · Serena · `_diag_*.py` |
| Plan | standing order + plan file + human OK (`methodology-plan` skill) |
| Implement / verify | pytest · wrapper · Docker |
| Sanitise / handoff | `sanitise-diff` · human (+ `git-gate` plugin) |

## Takeaway

No stage is “ask the LLM to fix it.” Deterministic gates channel the model.
The product (Claude Code, Cursor, Pi, Copilot, Codex, OpenClaw) changes; the discipline does not.
