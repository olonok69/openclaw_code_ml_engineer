# GSD — "Get Stuff Done" (§13)

GSD is a phase-based project-management setup born in Claude Code: a discuss → plan → execute → verify
cycle with durable state in `.planning/` and specialised agents (`gsd-planner`, `gsd-plan-checker`,
`gsd-executor`, `gsd-verifier`, …). Repo referenced by the sibling volumes:
<https://github.com/tomascortereal/claude-code-setup>.

## Status in OpenClaw

| GSD piece | In OpenClaw? |
|---|---|
| Official package | The npm description of `get-shit-done-cc` lists "Claude Code, OpenCode, Gemini and Codex" (read for the Pi volume on 2026-10-17). No OpenClaw target. **Not installed or tested in this volume.** |
| Through a harness | OpenClaw can start Claude Code or Codex over ACP (`/acp spawn claude --bind here`); GSD then runs inside that harness, with its own gates. UNTESTED. |
| discuss → plan → execute → verify | **Yes, as a discipline**: standing orders, plan files, skills, sub-agents |

**Course stance:** teach GSD as the *reference* for the productised method; in this course the
methodology runs without it, in every volume:

1. **Phase/plan files in `data/changes/<ticket>/`** — the methodology's own durable state (not `.planning/`).
2. **The "ticket work" standing order** stops at the plan; the human agrees in words.
3. **Skills** as the commands: `$methodology-plan` writes the plan from the template.
4. **Sub-agents** for plan-check and review: a read-only sub-agent reads the plan or the diff and reports,
   without editing ([`../delegation/`](../delegation/)).

If you run GSD in a harness started by OpenClaw, keep the methodology's gates on top: GSD organises the
work, it does not own the merge.
