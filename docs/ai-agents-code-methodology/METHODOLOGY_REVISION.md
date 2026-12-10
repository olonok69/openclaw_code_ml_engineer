# Methodology revision

| | |
|---|---|
| **Revision** | **2026-12-06.3** |
| **Date** | 2026-12-06 |
| **Previous revision in this volume** | none: the OpenClaw volume starts at this revision (2026-12-10) |
| **Canonical source** | The internal shared record the methodology is maintained in (not public). This volume is a genericised **OpenClaw edition** of it: tool-specific wording, paths and mechanisms are this volume's own. |

## What changed since 2026-11-01 (in every volume)

1. **"The author does not move its own goalposts."** Once a test is confirmed RED its assertions are
   frozen; removing an assert, loosening an expected value or adding skip/xfail needs the human's
   explicit, recorded approval. New guardrail row in [`README.md`](README.md), new subsection in
   [`TECHNICAL.md`](TECHNICAL.md) §4, and a stage-6 line in every adaptation guide.
2. **Test-integrity gate** — [`scripts/test_integrity_gate.py`](scripts/test_integrity_gate.py) (stdlib, fails
   closed), 18 tests including a known-answer canary, and
   [`scripts/test_integrity_gate_USAGE.md`](scripts/test_integrity_gate_USAGE.md) (allow-list, pre-commit snippet,
   how to run it from OpenClaw).
3. **Property tests at the edges.** "Generic solutions only" now says how: for a pure helper over input
   shapes, a property test whose generators deliberately include boundary values, canaried with a planted bug.
4. **Three more guardrails:** *Validate the instrument* now says **canary the negative, not just the positive**;
   *Make an overwrite reversible before you make it*; *A name is not an identity across system boundaries*.
5. **New section "The failure that looks like success"** — instruments that report success while doing nothing,
   and the fifth failure mode of an agent loop that belongs to the *tools*.
6. **Step 11 Persist** now writes each durable lesson / constraint / decision / convention as a **knowledge
   item** with its **domain** (`[product]`, `[methodology]`, or both) in the shared record; agent memory keeps
   only in-flight state. Course copy of the tool: `examples/methodology/tools/knowledge_capture/` (accepts
   `origin_tool: openclaw` and lists the OpenClaw workspace memory with `--tool openclaw`); OpenClaw skill
   [`openclaw/skills/knowledge-capture/`](openclaw/skills/knowledge-capture/SKILL.md).
7. **Overwrite guard v2 (2026-11-27)** in the sync scripts (`examples/methodology/s3-sync/`, new
   `_sync_guard.py`): every file, both directions — a pull keeps local edits and exits 6 on a both-sides edit;
   a push skips stale files and refuses (exit 4) a both-sides edit; `--mark-merged` after a merge. Also:
   `delete.sh --find` / exact-key deletes, the activity ledger records **tool** events (tracker / evidence
   usage per machine), `validate.sh` checks the person's own tracker token.
8. **`day` skill refreshed to kit 2026-12-06.3**: kit check (OpenClaw: `openclaw skills check`), ticket groups, the knowledge step,
   KG-due and KG-request blocks, guard-v2 outcomes. `kg` is also in the course `skills/`.
9. **Read-only tools, with their limits, stated everywhere:** `atlassian` (GET only, each person's own token,
   writes stay with a person), `evidence` (read-only role; `discover --list` downloads nothing), `preview`
   (needs local setup; support files stay outside `data/`), `sanitise-diff` (common client-name list; ABORT
   when it is missing).
10. **OpenClaw specifics:** the methodology becomes **standing orders** in the workspace `AGENTS.md`; the
    KG rebuild's extraction step can run with `sessions_spawn` sub-agents (UNTESTED with graphify); the
    no-push guard is the `git-gate` plugin (`before_tool_call`), because exec allowlists see only the
    executable; an "OpenClaw" column in the `day` routine table
    ([`../synchro/s3-sync/README.md`](../synchro/s3-sync/README.md)).

The deck and both speaker guides were written at this revision. OpenClaw facts verified against OpenClaw
2026.12.7 on 2026-12-10 ([`../research/OPENCLAW_FINDINGS_2026-12-10.md`](../research/OPENCLAW_FINDINGS_2026-12-10.md)).
