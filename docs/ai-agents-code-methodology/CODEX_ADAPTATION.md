# Adapting the AI-agent methodology for Codex CLI

> Purpose: take the methodology from [`README.md`](README.md) / [`TECHNICAL.md`](TECHNICAL.md) and run it
> end to end in **Codex CLI** (`codex`, npm `@openai/codex`), with the same tool *roles* you use in Claude
> Code (CodeGraph, Serena, Playwright, graphify/`kg`, deterministic oracles).
>
> Companion pack (copy-ready AGENTS.md, config, hook, rules, subagent, skills): [`codex/`](https://github.com/olonok69/codex_code_ml_engineer/blob/main/docs/ai-agents-code-methodology/codex/).
> Sibling guides: [`PI_ADAPTATION.md`](PI_ADAPTATION.md), [`CURSOR_ADAPTATION.md`](CURSOR_ADAPTATION.md),
> [`COPILOT_ADAPTATION.md`](COPILOT_ADAPTATION.md).
>
> **Verified 2026-12-10 against Codex CLI 0.175.0.** Every Codex fact comes from
> [`../research/CODEX_FINDINGS_2026-12-10.md`](https://github.com/olonok69/codex_code_ml_engineer/blob/main/docs/research/CODEX_FINDINGS_2026-12-10.md); markers:
> **[TESTED]** (run locally without a model call), **[docs]**, **UNTESTED**, **NOT DOCUMENTED**.
> Methodology revision **2026-12-06.3** ([`METHODOLOGY_REVISION.md`](METHODOLOGY_REVISION.md)).

---

## 0) The one thing to understand first

Codex is the closest sibling to Claude Code in this series. It has an always-loaded instruction file
(`AGENTS.md`), skills with the same `SKILL.md` format, lifecycle hooks with the same `exit 2` contract,
subagents, a plan mode, MCP and a headless mode. Where Pi made us ask "which part was discipline and which
was mechanism?", Codex asks a different question: **"which mechanism is enforced by the operating system,
and which only by the model?"**

Codex runs every shell command inside an OS sandbox (Seatbelt on macOS, bubblewrap on Linux, a dedicated
sandbox on Windows). On top of that it has three policy layers: approval policy (when to ask),
execution rules (`prefix_rule`, evaluated before a command runs) and hooks (your code, run on events). The
methodology maps its gates onto those layers deliberately:

| Gate | Strongest Codex layer | Why |
|---|---|---|
| The human owns push / PR / merge / deploy | **Rules** `forbidden` + **hook** `PreToolUse` | Rules are cheap and exact on prefixes; the hook catches `git -C repo push` and `bash -c` wrappers |
| The agent cannot edit its own guard rails | **Sandbox** (`:workspace` keeps `.git`, `.agents`, `.codex` read-only) | The OS refuses the write, whatever the model decides |
| Plan before code | **Plan mode** (`/plan`) + a plan file the human agrees to | Plan mode is a mode, not a lock: the agreement is still the human's |
| Frozen RED | `scripts/test_integrity_gate.py` before claiming GREEN (optionally a `Stop` hook) | Same script as every volume |

---

## 1) What transfers unchanged

1. Plan -> agree -> implement.
2. Verify via the consumer-visible output contract, not internal functions.
3. Solve the general class of issue, not one sample input.
4. Keep a durable decision trail (why, what changed, how verified).
5. Human owns irreversible external actions (merge, deploy, stakeholder comms).
6. **Canary the instrument before believing it**, the negative too.
7. **Read the machine/session role before writing shared state**: `AGENTS.md` points at a machine-local
   `IDENTITY.md`.

If you keep only five rules, keep **1–5**. Add **6–7** as soon as you share a durable trail.

---

## 2) Claude Code → Codex surface map

| Role in the methodology | Claude Code | Codex CLI (0.175.0) |
|---|---|---|
| Always-loaded orientation | `CLAUDE.md` (+ nested, `@imports`) + `~/.claude/CLAUDE.md` | `AGENTS.md` from the Git root **down to the cwd**, one file per directory (`AGENTS.override.md` > `AGENTS.md` > fallbacks), plus `~/.codex/AGENTS.md`. Cap 32 KiB. No `@imports` (NOT DOCUMENTED) [TESTED] |
| Scoped rules | `.claude/rules/` with `paths` | Nested `AGENTS.md` in the sub-directory (loaded when the cwd is inside it), or a skill whose description names the paths |
| On-demand detail | `data/changes/**` | Same path, unchanged |
| Skills (`kg`, `day`, …) | `~/.claude/skills/` → `/kg` | `.agents/skills/` (cwd up to the repo root), `~/.agents/skills/` → **`$kg`** or `/skills`. Same `SKILL.md`; the `version:` line is ignored [TESTED] |
| Slash commands | `.claude/commands/*.md` | Skills; `/presets` runs or saves reusable prompts [source] |
| Hard gates (block push) | Hooks (`exit 2`) + allowlist | **Hook** `PreToolUse` (`exit 2`) [script TESTED] + **rules** `prefix_rule(decision="forbidden")` [TESTED with `codex execpolicy check`] |
| Permission prompts / allowlist | `settings.json` allow/deny | `approval_policy` (`untrusted`, `on-request`, `never`, granular) + rules (`allow`/`prompt`/`forbidden`) + permission profiles |
| Sandbox | Optional (`/sandbox`) | **Always on**: `read-only` / `workspace-write` / `danger-full-access`; `codex exec` defaults to read-only |
| Plan gate | Plan mode | `/plan` (Plan mode) + plan file in `data/changes/<id>/` |
| Parallel / isolated exploration | Subagents / Agent Teams | Subagents (`default`, `worker`, `explorer`) + custom TOML agents in `.codex/agents/` [TESTED]; no Agent Teams |
| Persistent memory | auto-memory + claude-mem | Memories (off by default; `[features] memories = true`), a recall layer only [docs] |
| Headless / CI | `claude -p` | `codex exec` (`--json`, `--output-schema`, `-o`), `openai/codex-action` |
| Review | `/review`, bot | `/review` and `codex review`; auto review (Guardian) can answer approval prompts — not a substitute for the human gate |
| GSD | Supported | Not supported. Stance: GSD stays Claude-Code-only |
| Moving from Claude Code | — | `/import` brings setup, the project and recent chats from Claude Code [source] |

Tools are fungible; discipline is not. CodeGraph / Serena / Playwright / graphify fill the same roles; they
speak MCP in Codex through `[mcp_servers.<name>]`.

---

## 3) The 11 stages in Codex

| # | Stage | Codex practice | Preferred tools |
|---|---|---|---|
| 1 | Orient | AGENTS.md loads → read `IDENTITY.md`, `STATUS.md` → `$kg` → `git`/`gh` live state | Skill `kg` · ledgers · shell |
| 2 | Inbound triage | Reproduce the symptom at the **output contract** before any edit | Playwright MCP · contract fixture |
| 3 | Provenance | Repro on the pre-change baseline; regression vs pre-existing (`/worktree` or `codex exec --worktree` keeps it separate) | shell + git |
| 4 | Investigate | Cheap deterministic oracle before model diagnosis; delegate a wide read to the `explorer` or `explorer_readonly` subagent | `codegraph_explore` → Serena → `_diag_*.py` |
| 5 | Plan | `/plan` → `$methodology-plan` → plan written to `data/changes/<id>/` → **stop for agreement** | Plan mode · plan file · human |
| 6 | Implement | TDD RED → GREEN; minimal diff. Once RED, the test is **frozen**: run `scripts/test_integrity_gate.py --base <red-sha>` before claiming GREEN; only the human approves a weakening | `apply_patch` · test runner → gate |
| 7 | Verify | Unit + scoped + full suite; outbound gate ×5 | Tests · Playwright · Docker |
| 8 | Document | Write-once: issue note, STATUS pointer, QA, handover | Templates under `data/changes/` |
| 9 | Sanitise | Scan **added** staged lines | `$sanitise-diff` |
| 10 | Hand off | Prepare branch + handover; **do not** push/PR/deploy | rules `forbidden` + hook + AGENTS.md |
| 11 | Review + persist | Triage bot findings (`/review` for a second read); update ledgers; each durable lesson becomes a **knowledge item** with its domain; `$day end`; file a KG refresh request | `gh` (read) · `$day` · `kg_refresh.sh request` |

Cost concentration is unchanged: cheap fact-finding in 1–4 and 9; expensive inference in 5–7. Use `/fork` or
`/side` for side quests so the main thread stays lean; `/compact` when it grows.

---

## 4) Tool prevalence (same order as Claude Code)

Encode this in `AGENTS.md`:

> For "what is this / who depends / what breaks", call **CodeGraph `codegraph_explore` first** (treat
> returned source as already read). Use **Serena `find_referencing_symbols`** before rename/delete. Use
> grep/read only for literals. For history-first orientation, run `$kg` before grepping `data/changes/`.

| Need | Tool | Stage |
|---|---|---|
| Related prior tickets / danger zone | `$kg` → graphify index (or STATUS fallback) | 1 |
| Symbol + callers + blast radius | `codegraph_explore` | 4 |
| Precise refs before rename/delete | Serena `find_referencing_symbols` (navigation tools only via `enabled_tools`) | 4–6 |
| Consumer-visible contract | Playwright MCP | 2, 7 |
| Deployed runtime parity | Docker (same image as prod) | 7 |
| Root cause without LLM diagnosis | `_diag_*.py` / parser / schema check | 4 |
| Live library docs | Context7 MCP | 4 |
| Branch / PR state | `git`, `gh` (read; rules `allow` for `gh pr view/list/diff/checks`) | 1, 10–11 |

### No-knowledge-graph fallback

1. `data/changes/STATUS.md` newest-first + per-issue folders.
2. Lexical search by symptom / contract fields / symbols.
3. Commit/PR history by file overlap.

---

## 5) Fast path — install the Codex pack (30–60 minutes)

```bash
REPO=/path/to/your/repo; KIT=docs/ai-agents-code-methodology/codex
mkdir -p "$REPO/.codex/hooks" "$REPO/.codex/rules" "$REPO/.codex/agents" "$REPO/.agents/skills"
cp "$KIT/AGENTS.md.example"            "$REPO/AGENTS.md"           # then edit the triggers
cp "$KIT/config.toml.example"          "$REPO/.codex/config.toml"  # re-pin the absolute paths
cp "$KIT/hooks.json.example"           "$REPO/.codex/hooks.json"
cp "$KIT/hooks/block_external_git.py"  "$REPO/.codex/hooks/"
cp "$KIT/rules/default.rules"          "$REPO/.codex/rules/"
cp "$KIT/agents/explorer-readonly.toml" "$REPO/.codex/agents/"
cp -r "$KIT/skills/"*                  "$REPO/.agents/skills/"
# The safety-critical gate also goes global, where a repo cannot remove it:
mkdir -p ~/.codex/rules && cp "$KIT/rules/default.rules" ~/.codex/rules/methodology.rules
```

Then, in the repo: `codex` → trust the folder → `/hooks` → review and trust `block_external_git.py` →
`codex mcp list` → `codex execpolicy check --rules .codex/rules/default.rules -- git push` must print
`forbidden`. Full checklist: [`codex/README.md`](https://github.com/olonok69/codex_code_ml_engineer/blob/main/docs/ai-agents-code-methodology/codex/README.md).

---

## 6) MCP setup notes (Codex-specific)

- Config lives in TOML, not JSON: `[mcp_servers.codegraph]` with `command` and `args`. A project scope
  (`.codex/config.toml`) loads only in a trusted project.
- Pin absolute paths per machine (CodeGraph `--path`, Serena `--project`): nothing like
  `${workspaceFolder}` is documented.
- Narrow Serena to navigation with `enabled_tools`; edits go through `apply_patch`, where hooks and review
  see them.
- `required = true` on a server the methodology cannot work without makes `codex exec` fail fast instead
  of silently running without it.
- MCP tool calls are approval-gated per tool (`tools.<tool>.approval_mode`) — keep destructive tools on
  `prompt` or out of `enabled_tools`.

---

## 7) Context architecture in Codex

| Layer | Where | Rule |
|---|---|---|
| Always on | `AGENTS.md` (root) + `~/.codex/AGENTS.md` | 30-second onboarding, pointers not copies; under 32 KiB combined |
| Directory-scoped | nested `AGENTS.md` | Loaded only when Codex runs inside that directory |
| On demand | skills (`.agents/skills/`) | Only name + description cost tokens until a skill is selected |
| Durable record | `data/changes/**`, knowledge items | Written once, read by pointer |
| Recall aid | Codex memories (optional) | Never the only home of a rule |

---

## 8) Skills: what ports and how

All nine methodology skills port with the same `SKILL.md` (see [`codex/skills/`](https://github.com/olonok69/codex_code_ml_engineer/blob/main/docs/ai-agents-code-methodology/codex/skills/)). Changes:
invocation `$name` instead of `/name`; skill paths `~/.agents/skills/`; `day end` step 1b sweeps Codex
memories (if enabled) instead of `~/.claude/projects/*/memory/`; `knowledge-capture inventory --tool codex`
lists `$CODEX_HOME/memories*/`. **`kg-refresh` can run fully in Codex** because Codex has subagents: the
skill asks for one `worker` per extraction chunk. That path is UNTESTED with graphify: the first run is a
rehearsal against the last Claude Code build.

---

## 9) Planning template (issue start)

`$methodology-plan` fills the planning template embedded in [`codex/skills/methodology-plan/SKILL.md`](https://github.com/olonok69/codex_code_ml_engineer/blob/main/docs/ai-agents-code-methodology/codex/skills/methodology-plan/SKILL.md) after inbound
triage and cheap investigation. In Codex, run it inside `/plan` so the session cannot start editing while
you agree the plan.

---

## 10) Governance policy (minimum)

- Global `~/.codex/rules/methodology.rules` with `forbidden` for push / PR mutations / release.
- Project hook `block_external_git.py`, trusted with `/hooks`; managed copy in `requirements.toml` for a
  team (managed hooks cannot be disabled by users).
- `approval_policy = "on-request"` + `sandbox_mode = "workspace-write"` for interactive work;
  `danger-full-access` only in a disposable container.
- `codex exec` in CI: read-only by default; a job that writes gets `--sandbox workspace-write` and no
  credentials that can push. `openai/codex-action` with the two-job pattern (generate patch / open PR).
- Auto review (Guardian) may answer approval prompts; it never replaces the human merge.

---

## 11) Folder structure (target repo)

```text
AGENTS.md                      # always-on orientation, points to IDENTITY.md and the ledgers
IDENTITY.md                    # machine-local, gitignored (MACHINE_NAME, MACHINE_ROLE)
.codex/config.toml             # sandbox, approvals, MCP, agents (trusted projects only)
.codex/hooks.json              # PreToolUse → hooks/block_external_git.py
.codex/hooks/block_external_git.py
.codex/rules/default.rules     # prefix_rule: forbidden / prompt / allow
.codex/agents/*.toml           # custom subagents
.agents/skills/<name>/SKILL.md # kg, day, sanitise-diff, methodology-plan, …
data/changes/                  # the engineering record (gitignored)
scripts/test_integrity_gate.py # frozen-RED gate
```

---

## 12) 14-day rollout (Codex)

| Days | Step |
|---|---|
| 1–2 | Install the pack; trust the repo; `codex execpolicy check` for push/merge; trust the hook |
| 3–4 | Write `AGENTS.md` (triggers, pointers); move scoped guidance into nested `AGENTS.md` |
| 5–6 | MCP: CodeGraph + Serena (navigation) + Playwright; `required = true` where the method depends on it |
| 7–8 | Skills `kg`, `sanitise-diff`, `methodology-plan`; first ticket through all 11 stages |
| 9–10 | `day start` / `day end`; knowledge items; `IDENTITY.md` per machine |
| 11–12 | `codex exec` in CI (read-only review, then a patch job); two-job pattern for PRs |
| 13–14 | Retrospective: which gate fired, which never did (canary it) |

---

## 13) Honest gaps vs Claude Code

- No Agent Teams; subagents only.
- No `@imports` and no path-scoped rules: nested `AGENTS.md` is the substitute.
- Hooks need explicit trust per content hash: a changed hook silently stops running until re-trusted. Make
  `/hooks` part of `day start` after a pull that touched `.codex/`.
- `PreToolUse` cannot answer `ask` yet (0.175.0): a hook either allows or denies; "ask" stays with rules
  (`prompt`) and the approval policy.
- GSD does not run in Codex.
- Everything that needs a live session (hook firing, subagent spawn, memories) is UNTESTED in this volume:
  rehearse it with [`../../DEMO_RUNBOOK.md`](../../DEMO_RUNBOOK.md).

---

## 14) Direct answer

The methodology runs in Codex with less adaptation than in any other volume: same skills, same hook contract,
same plan gate. What Codex adds is the part the methodology always wanted and other tools could not give:
an OS sandbox that makes "the agent cannot touch its own guard rails" a fact, not a request.
