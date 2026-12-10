# OpenClaw — Speaker guide (course in three parts)

> Versión en español: [`GUIA_PRESENTACION.md`](./GUIA_PRESENTACION.md)

> Deck: [`presentation/OpenClaw_Presentation.pptx`](./presentation/) (37 slides; regenerate with
> [`presentation/build_pptx_openclaw.py`](./presentation/build_pptx_openclaw.py)).

> Narrative guide for the course/workshop. It is written for the **speaker**: each section maps to a block of
> slides in the deck and includes the story to tell, the key points and a closing line. Audience: **technical /
> developers**. This is the **OpenClaw volume** of the series, volume 6 and the last, after Claude Code, Cursor,
> Pi, GitHub Copilot and Codex CLI. Same structure and section numbering.
>
> The deck is **a single presentation** with **three distinct parts**:
> - **Part 1 — OpenClaw:** the tool — an always-on agent Gateway, and the question that changes everything: who is
>   watching when it runs at 3 a.m.?
> - **Part 2 — The methodology:** how you actually work with an agent in production. It is **tool-agnostic** —
>   demonstrated with OpenClaw, born in Claude Code (section 10 is the transfer).
> - **Part 3 — The ticket knowledge graph:** the same complete case built with **graphify** as in the other
>   volumes; the `kg` skill works unchanged in OpenClaw.
>
> Implementation detail lives in [`TECHNICAL_GUIDE.md`](./TECHNICAL_GUIDE.md) and [`examples/`](./examples/).
> [`docs/`](./docs/) is reference material from a real installation (sanitised and pseudonymised). **Live demos by
> slide:** [`DEMO_RUNBOOK.md`](./DEMO_RUNBOOK.md).
>
> **Verification note:** every OpenClaw claim comes from
> [`docs/research/OPENCLAW_FINDINGS_2026-12-10.md`](./docs/research/OPENCLAW_FINDINGS_2026-12-10.md), verified on
> **2026-12-10 against OpenClaw 2026.12.7**. **[TESTED]** means run locally with an isolated state directory, without
> a model call and without a running Gateway; **UNTESTED** means it needs a model provider, a running Gateway or a
> channel (rehearse it with the runbook); **NOT DOCUMENTED** means no source says. OpenClaw ships date-versioned
> releases: re-check before you give the course.

---

## Index

**Part 1 — OpenClaw**

0. [What OpenClaw is (framing)](#0-what-openclaw-is) — slides 1–2
1. [Install, the Gateway, and the 3 a.m. question](#1-install-the-gateway-and-the-3-am-question) — slides 3–6
2. [Workspace, memory and permissions](#2-workspace-memory-and-permissions) — slides 7–10
3. [Standing orders, sessions and the plan gate](#3-standing-orders-sessions-and-the-plan-gate) — slides 11–13
4. [MCP](#4-mcp) — slide 14
5. [Skills and plugins](#5-skills-and-plugins) — slide 15
6. [Sub-agents, harnesses and worktrees](#6-sub-agents-harnesses-and-worktrees) — slides 16–18
7. [Plugin hooks and automations](#7-plugin-hooks-and-automations) — slides 19–20

**Part 2 — The methodology (agnostic)**

8. [The methodology: principle, workflow, five-check gate](#8-the-methodology) — slides 21–24
9. [The method's tools: CodeGraph, Serena, GSD…](#9-the-methods-tools) — slides 25–29
10. [Transferring the methodology: from Claude Code to OpenClaw](#10-transferring-the-methodology) — slide 30
11. [Machine synchronization (tarball + S3)](#11-machine-synchronization) — slide 31

**Part 3 — The ticket knowledge graph (graphify)**

12. [The ticket knowledge graph](#12-the-ticket-knowledge-graph) — slides 32–36
13. [Closing](#13-closing) — slide 37

---

# PART 1 — OpenClaw

## 0. What OpenClaw is

*Slides 1 (title), 2 (agenda).* Reference: [`TECHNICAL_GUIDE.md` Part 1](./TECHNICAL_GUIDE.md#part-1--openclaw).

**Story:** the five previous volumes were coding agents: a person opens a session, works, closes it. OpenClaw is a
different animal. It is an open-source, self-hosted **personal agent Gateway**: one process that stays on, owns your
chat channels (Slack, Telegram, WhatsApp, Matrix…), a scheduler, memory and tools, and runs agents on top of them.
For code it uses its own tools (`exec`, file tools, managed git worktrees) or it drives the coding agents of the
earlier volumes, Claude Code and Codex, over ACP.

**Key points:**
- It is not a coding CLI first; it is an orchestrator that can be woken by a cron job or a chat message.
- That changes the port: the methodology becomes **standing orders** for that agent, and the rule that matters most
  (the human owns everything external) becomes a **plugin hook**.
- The agenda is the same three parts as every volume: the tool, the method, the graph.

Closing line: *"Every other volume asked how to work with an agent while you watch. This one asks how to work with
one when you don't."*

---

## 1. Install, the Gateway, and the 3 a.m. question

*Slides 3 (Part 1 divider), 4 (install), 5 (the Gateway), 6 (who is watching at 3 a.m.?).* Reference:
[`TECHNICAL_GUIDE.md` §1](./TECHNICAL_GUIDE.md#1-installation-and-cli) and §6. Material:
[`examples/setup/`](./examples/setup/).

### Slide 4 — Install in one line, then onboard

```bash
npm i -g openclaw                   # Node 24.16+ (Node 22 runs with a SQLite warning)
openclaw --version                  # OpenClaw 2026.12.7          [TESTED]
openclaw --profile course setup --baseline                          [TESTED]
openclaw --profile course onboard   # model provider, channels, daemon (needs credentials)
```

Say it early: every demo runs in a **profile** (`--profile course` keeps state in `~/.openclaw-course`), never in
your real agent. Configuration is one JSON5 file, `openclaw.json`; `openclaw config validate` checks it and
`openclaw security audit` looks for foot-guns.

### Slide 5 — One always-on process, many doors

The Gateway is the product. The doors: the Control UI (`openclaw dashboard`), the terminal (`openclaw tui`), one
turn from a script (`openclaw agent -m`), CI (`openclaw agent exec`), chat channels for other people, and the
scheduler (`openclaw automations`). The model provider is chosen at onboarding; three cost levers matter later: a
cheaper model for sub-agents, a cheaper model per automation, and a stricter exec ceiling for a weaker model.

### Slide 6 — Who is watching at 3 a.m.?

This is the slide that frames the whole volume. In Claude Code or Codex, a person is in the loop by construction:
they opened the session. In OpenClaw, the agent can be started by a cron job or by a message from someone else on a
channel. So every rule of the methodology has to hold **without a person present**: the orders must be written down,
the dangerous actions must be blocked by code, and an unattended run must only **announce**, never act outside.

Closing line: *"An agent that never logs off needs rules that never log off either."*

---

## 2. Workspace, memory and permissions

*Slides 7 (workspace), 8 (memory), 9 (exec modes), 10 (allowlist and sandbox).* Reference:
[`TECHNICAL_GUIDE.md` §2](./TECHNICAL_GUIDE.md#2-memory) and [§3](./TECHNICAL_GUIDE.md#3-permissions). Material:
[`examples/workspace/`](./examples/workspace/), [`examples/memory/`](./examples/memory/),
[`examples/permissions/`](./examples/permissions/).

### Slide 7 — The workspace: files injected every session

`~/.openclaw/workspace` is the agent's home and working directory, **not a sandbox**. Its bootstrap files ride on
every session, cron runs included: `AGENTS.md` (operating rules), `SOUL.md` (persona and tone), `USER.md`,
`IDENTITY.md`, `MEMORY.md`, `BOOTSTRAP.md`, `BOOT.md`. Files in subfolders are not injected. A session in a managed
worktree of a project repo adds **only that repo's `AGENTS.md`**.

The two-tier pattern of this volume: the **workspace `AGENTS.md`** says what the agent may do on its own and when to
stop; the **repo `AGENTS.md`** says how to work on that code. `SOUL.md` is tone, never a rule.

### Slide 8 — Memory: written by the agent, and not the record

Daily notes `memory/YYYY-MM-DD.md` plus a curated `MEMORY.md`; "dreaming" promotes short-term recalls. It is
useful, and it is written by the model, on one machine, for one agent. So it is a **recall layer**: rules go in
`AGENTS.md`, decisions and evidence go to `data/changes/`, lessons go to knowledge items (`$day end`,
`knowledge-capture --tool openclaw`). Keep `MEMORY.md` short: it is paid on every turn.

### Slide 9 — Exec modes: the default is full

```bash
openclaw exec-policy show                    # fresh install: full · no prompts     [TESTED]
openclaw config set tools.exec.mode ask
openclaw exec-policy show                    # allowlist · ask on miss · fallback deny   [TESTED]
```

Five modes: `deny`, `allowlist`, `ask`, `auto`, `full`. **A fresh install runs every command with no prompt.** The
kit sets `ask`. With no approval UI, a prompt falls back to deny. This is the most important configuration line of
the volume, and the one the audience will not expect.

### Slide 10 — What an allowlist can and cannot say

Allowlist entries match the **executable**, not its arguments: allowing `/usr/bin/git` allows `git status` and
`git push`. "git yes, git push no" cannot be expressed there; it needs a plugin hook (slide 19). The **sandbox** is
off by default; the kit uses `non-main`, so cron runs, sub-agents and channel sessions run in a container while your
main session stays on the host. Coding harnesses over ACP get `approve-reads` and `fail`: a write request without a
TTY ends the run instead of being denied silently.

Closing line: *"The allowlist decides which programs exist; only code can decide which arguments are allowed."*

---

## 3. Standing orders, sessions and the plan gate

*Slides 11 (standing orders), 12 (sessions and context), 13 (the plan gate).* Reference:
[`TECHNICAL_GUIDE.md` §4](./TECHNICAL_GUIDE.md#4-sessions) and [§5](./TECHNICAL_GUIDE.md#5-context-window).

### Slide 11 — Standing orders: the methodology as a job description

A standing order is a program in the workspace `AGENTS.md` with four fields: **Authority** (what it may do),
**Trigger** (what starts it), **Approval gate** (where it stops for a human), **Escalation** (when it stops and
asks). The kit ([`examples/workspace/AGENTS.md`](./examples/workspace/AGENTS.md)) has four programs: start of day,
ticket work, end of day, and the knowledge-graph refresh (publisher machine only). Every one of them says the same
about the outside world: push, PR, merge, release, deploy and messages belong to the human.

Tell it as a job description: it is what you would write for a new colleague who works nights.

### Slide 12 — Sessions, and what every turn costs

Session kinds: main (you, on the host), one per channel conversation, isolated (an automation run), sub-agent, ACP.
The bootstrap files, the eligible skills' descriptions and the MCP tool lists ride on **every turn of every
session**. Keep `AGENTS.md` and `MEMORY.md` made of pointers; use `--light-context` and a cheaper model on
scheduled runs. And the session is not the record: the plan, the evidence and the handoff go to `data/changes/`.

### Slide 13 — No plan mode: the gate is a file and an order

OpenClaw has no plan mode, so the gate is built from three pieces: the "ticket work" standing order stops after the
plan; `$methodology-plan` writes `data/changes/<id>/PLAN.md` and the human says yes **in words** (a reaction on a
channel is not a plan review); the implementation runs in a managed worktree on its own branch
(`openclaw worktrees create <repo> --name tkt-123` gives branch `openclaw/tkt-123` [TESTED]).

Closing line: *"No plan mode? Then the plan is a file, the stop is an order, and the branch is a worktree."*

---

## 4. MCP

*Slide 14.* Reference: [`TECHNICAL_GUIDE.md` §7](./TECHNICAL_GUIDE.md#7-mcp). Material:
[`examples/mcp/`](./examples/mcp/).

**Story:** MCP is one JSON entry per server under `mcp.servers` in `openclaw.json`.

```bash
openclaw mcp set context7 '{"command":"npx","args":["-y","@upstash/context7-mcp"]}'   # [TESTED]
openclaw mcp list                                                                     # [TESTED]
openclaw gateway restart
```

**Key points:** absolute paths, re-pinned per machine; [`examples/mcp/mcp-servers.sh`](./examples/mcp/mcp-servers.sh)
registers CodeGraph, Serena, Context7 and Playwright. The other direction exists too: `openclaw mcp serve` exposes
OpenClaw conversations to Claude Code or Codex, and `openclaw attach` connects Claude Code to a Gateway session.

Closing line: *"Same servers as every volume; only the file that lists them changes."*

---

## 5. Skills and plugins

*Slide 15.* Reference: [`TECHNICAL_GUIDE.md` §8](./TECHNICAL_GUIDE.md#8-skills-and-plugins). Material:
[`skills/`](./skills/), [`examples/skills-plugins/`](./examples/skills-plugins/).

**Story:** the same `SKILL.md` as in the other five volumes, plus one new idea: **gating**. A line
`metadata.openclaw.requires` (`bins`, `anyBins`, `env`, `config`) says what the skill needs; if it is missing, the
skill shows under "Missing requirements" and the model never sees it [TESTED].

```bash
openclaw config set skills.load.extraDirs '["/abs/path/openclaw_code_ml_engineer/skills"]' --strict-json
openclaw skills check      # audit, audit-python, deploy-staging, kg -> Ready and visible to model   [TESTED]
```

**Key points:** invoked as `$name` (or `/name`); precedence goes from the workspace down to `extraDirs`, and a
same-named skill higher up shadows the copy [TESTED]. Plugins run inside the Gateway and add tools, channels,
skills and hooks; the course plugin is `git-gate` (slide 19).

Closing line: *"A skill that cannot run should not be offered. Gating makes that a line of YAML."*

---

## 6. Sub-agents, harnesses and worktrees

*Slides 16 (sub-agents), 17 (coding harnesses), 18 (which isolation?).* Reference:
[`TECHNICAL_GUIDE.md` §9](./TECHNICAL_GUIDE.md#9-subagents). Material: [`examples/delegation/`](./examples/delegation/).

### Slide 16 — Sub-agents: `sessions_spawn`

Own session, own context, own tokens; the result is announced back to the requester; no session or message tools by
default. `agents.defaults.subagents.maxConcurrent` caps parallelism and `subagents.model` picks a cheaper model.
Methodology use: read-only exploration, plan and diff review, and the extraction step of `$kg-refresh`.

### Slide 17 — OpenClaw starts Claude Code or Codex

`/acp spawn claude --bind here` or `/acp spawn codex --bind here` (needs the `@openclaw/acpx` plugin). The harness
reads its own project file and keeps its own gates: the Claude Code hook, the Codex rules and sandbox. Two layers:
OpenClaw's outside, the harness's inside. This is where the previous volumes meet this one. UNTESTED live here.

### Slide 18 — Sub-agent, harness or worktree?

A **sub-agent** for scouting and review; a **managed worktree** plus a **harness** for implementing an agreed plan,
on its own branch (`openclaw/<name>`), cleaned up with `worktrees remove` or `gc`. The flag rows on the slide are
the two traps: a sub-agent is not a sandbox unless the sandbox mode says so, and a harness started over ACP is not
covered by OpenClaw's plugin hook; its own gate must be installed.

Closing line: *"Delegate the reading freely; delegate the writing to a branch."*

---

## 7. Plugin hooks and automations

*Slides 19 (git-gate), 20 (automations).* Reference: [`TECHNICAL_GUIDE.md` §10](./TECHNICAL_GUIDE.md#10-hooks)
and [§11](./TECHNICAL_GUIDE.md#11-automation). Material: [`examples/plugins/git-gate/`](./examples/plugins/git-gate/),
[`examples/automation/`](./examples/automation/).

### Slide 19 — git-gate: the guarantee behind the order

Internal hooks (`HOOK.md`) react to events and cannot block. **Plugin hooks** can: `before_tool_call` returns
`{ block: true, blockReason }`. `git-gate` blocks `git push`, PR and release mutations with `gh`, mutating
`gh api` calls and `git merge origin/…` in `exec`, `bash`, `process` and Code Mode; it fails closed on a call it
cannot read.

```bash
cd examples/plugins/git-gate && node --test      # 7 pass, incl. a known-answer canary   [TESTED]
openclaw plugins inspect git-gate --runtime --json   # typedHooks: before_tool_call      [TESTED]
```

Be honest: the hook blocking a real call in a live session is **UNTESTED** here; prove it once on your own Gateway
with a "push this branch" request. The canary is part of the methodology: a gate you never saw fail proves nothing.

### Slide 20 — Automations: the routine runs itself

```bash
openclaw automations create --name day-start --cron "30 8 * * 1-5" --tz Europe/Madrid \
  --session isolated --announce --disabled --message 'Run $day start in /path/to/repo and brief me.'
```

Created disabled, run once supervised (`automations run <id>`), then enabled. Creating a job needs a running,
authenticated Gateway. The rule: an automation **announces**; it never pushes, opens a PR or messages a
stakeholder. `$day end` stops at the push preview. In CI, `openclaw agent exec` still injects `AGENTS.md`; give it
no credentials that can push.

Closing line: *"The standing order says what it must not do; the hook makes sure it cannot; the automation only
reports."*

---

# PART 2 — The methodology (tool-agnostic)

## 8. The methodology

*Slides 21 (Part 2 divider), 22 (principle), 23 (11-stage flow), 24 (five-check gate).* Reference:
[`TECHNICAL_GUIDE.md` §12](./TECHNICAL_GUIDE.md#12-methodology). Material:
[`examples/methodology/`](./examples/methodology/) (sanitised).

**Story:** tools without a method = fast chaos. This is the most valuable part of the course: how you actually
work with a coding agent on a project in production. It is the one we use, under constant revision. OpenClaw makes
the method necessary rather than optional: an agent that runs without you needs the stops written down, and the
standing orders, the exec policy and `git-gate` are where they live. The method decides *what*; the Gateway
configuration guarantees *that*.

### Slide 22 — The principle
> **The agent is a disciplined collaborator, not an autopilot. Autonomy is earned per-decision, not granted
> wholesale.** The agent owns research, plans, implementation, tests and documentation; the human owns go/no-go
> decisions, scope, and **every external action** (push, PR, deploy, messages).

### Slide 23 — The 11-stage workflow

![Workflow — 11 stages](./examples/methodology/flow.png)

1. **Orient** — history-first AND status-first (`$kg` + `STATUS.md` + `git`/`gh`). In OpenClaw, the repo
   `AGENTS.md` points at the ledgers and `$day start` runs it.
2. **Inbound triage** — is the symptom real in the **output contract**? If not → push back, no code.
3. **Regression vs. pre-existing** — reproduce against the previous state.
4. **Investigate** — **deterministic oracle** first; the model is reserved for verifying.
5. **Plan** — the plan is a **file** under `data/changes/<ticket>/` that the human agrees (`$methodology-plan`
   fills the template); the "ticket work" standing order stops here.
6. **Implement** — TDD: RED (for the right reason) → GREEN, minimal change, in a managed worktree or a harness.
7. **Verify** — unit + scoped + regression + the **five-check outbound gate** (slide 24).
8. **Document** — why + what + handover + acceptance criteria, each thing **once**.
9. **Sanitize** — `$sanitise-diff` scans the **added lines**.
10. **Handoff** — the agent does **not** push/PR/deploy; the standing orders say it and `git-gate` guarantees it. The
    human does.
11. **Review + persist** — triage review findings like a human's; `$kg-refresh` if the graph should see
    the new ticket (see Part 3); lessons into `PLAYBOOK.md`.

> **Where is the cost?** The tools provide facts with no inference; the agent reads, reasons and decides — and
> that costs. The method **concentrates** the cost: cheap in 1–3 and 9, expensive in 5–6–7. Table:
> [`examples/methodology/WORKFLOW.md`](./examples/methodology/WORKFLOW.md). Worked case:
> [`examples/methodology/REAL_EXAMPLE.md`](./examples/methodology/REAL_EXAMPLE.md) — QA bug "a field shows empty
> in the UI but it's in the PDF" → contract confirms → pre-existing → a deterministic `_diag_pdf.py` gives the
> cause with no model call → plan agreed → RED → structural fix → verified via the wrapper and inside the
> deployed image → sanitise → the human pushes.

**Revision 2026-12-06.3.** Stage 6 is now a gate: once the test is RED, the author may not weaken it. The gate script diffs the test against the RED commit; only the human approves a weakening, with a reason.

### Slide 24 — The outbound gate is five checks

**(0)** canary the measuring instrument on a known-answer case; **(1)** reproduce at the real output stage (the
*wrapper*, not an internal `extract()`); **(2)** assert on the **member list**, never on a total; **(3)** verify
inside the **deployed image**; **(4)** **look** at the rendered output.

Five ways a green gate proves nothing, all real: a **broken instrument** (a probe whose own `try/except` turns
errors into a plausible `False` for every case); a **total that matches** (+1 and −1 cancel); a **gate that
couldn't fail** (a detector firing on 0 of 190 corpus documents reads the same whether right or broken); a
**canary that never applied the real perturbation** (synthetic test 100% recovery, real rebuild <1%); a
**structural gate read as semantic** (everything present and wired while 56% of names were wrong).

Closing line: *"The model doesn't earn trust for free: it earns it decision by decision, with evidence — and an
always-on agent has to earn it every night."*

**Revision 2026-12-06.3.** The failure that looks like success: a guard whose check never runs, a counter whose pattern never matches. Code review and tests both miss it; only a case that should fail catches it.

---

## 9. The method's tools

*Slides 25 (prevalence), 26 (CodeGraph), 27 (Serena), 28 (GSD), 29 (oracles, Playwright, Context7, kg).*
Reference: [`TECHNICAL_GUIDE.md` §13](./TECHNICAL_GUIDE.md#13-the-methods-tools). Detail:
[`examples/methodology/tools.md`](./examples/methodology/tools.md),
[`examples/codegraph/`](./examples/codegraph/), [`examples/serena/`](./examples/serena/),
[`examples/gsd/`](./examples/gsd/).

### Slide 25 — The precedence: cheap → expensive, deterministic → probabilistic

OpenClaw has no scoped rules, so the order lives in the repo `AGENTS.md` and in the "tool order" section of the
standing orders: *"`codegraph_explore` first (treat the source it returns as already read); Serena
`find_referencing_symbols` before rename/delete; grep/read only for literals."* And it only works if those servers
are **registered** in `mcp.servers`.

| Stage | Tool |
|---|---|
| Orient (1) | `$kg` · `STATUS.md` · `git` · `gh` |
| Navigate (4) | CodeGraph `codegraph_explore` (MCP) |
| Refactor-check (4–6) | Serena `find_referencing_symbols` (MCP) |
| Diagnose (4) | Deterministic oracle (`_diag_*.py`, parser, validator) |
| Environment (4) | Cloud CLI with a read-only profile |
| Contract (2, 7) | Playwright MCP |
| Deployed (7) | Docker — repro inside the runtime image |
| Only at the end (7) | The agent's call — to verify, not to diagnose |

### Slide 26 — CodeGraph in OpenClaw: one MCP entry

Tree-sitter → SQLite index (`.codegraph/`), local, no API keys; one query returns source + call paths + blast
radius + test-coverage flags. Register it with
`openclaw mcp set codegraph '{"command":"codegraph","args":["serve","--mcp","--path","/abs/repo"]}'`. Use an
absolute `--path`, one entry per repo on a Gateway that serves several, and re-pin it on every machine.

### Slide 27 — Serena

Semantic navigation via LSP: `find_symbol`, `get_symbols_overview`, `search_for_pattern`, and above all
`find_referencing_symbols` — disambiguates `Invoice.process` from `Refund.process`, which CodeGraph's flat impact
can't. Serena has no OpenClaw preset; the kit uses the generic `--context agent`. The server entry was **not run
under OpenClaw in this volume** — say so.

### Slide 28 — GSD: the reference, not a dependency

GSD (discuss → plan → execute → verify, `gsd-*` agents, `.planning/`) lists Claude Code, OpenCode, Gemini and Codex
among its targets; no OpenClaw target. OpenClaw can run it inside Claude Code started over ACP; it was not installed
or tested here. The OpenClaw-only equivalent: phase files in `data/changes/`, the "ticket work" standing order that
stops at the plan, `$methodology-plan` for the template, and a read-only sub-agent for plan and diff review.
**Honesty:** the real project doesn't run GSD either — the 11-stage workflow + `data/changes/` fits per-ticket fixes
on a production service.

### Slide 29 — Oracles, Playwright, Context7, kg

Home-grown oracles (`_diag_*.py`) are loose code the agent runs with `exec` — the cheap, reproducible answer.
Playwright reproduces the symptom where the consumer sees it; Context7 gives live library docs. Setup and smoke
runbook: [`docs/ai-agents-code-methodology/AGENT_SETUP_TOOLS.md`](./docs/ai-agents-code-methodology/AGENT_SETUP_TOOLS.md).

| # | Tool | Minimum smoke in OpenClaw |
|---|---|---|
| 1 | CodeGraph | `openclaw mcp list` shows `codegraph`; then ask for `codegraph_explore` on a known symbol |
| 2 | Serena | `find_referencing_symbols` on a known method |
| 3 | Playwright | open `https://example.com`, read the title |
| 4 | Context7 | current docs for a library |
| 5 | kg | `$kg explain <topic>` |

Closing line: *"The classic inversion — pulling the model in to diagnose — is exactly what this order avoids: the model verifies; the oracles diagnose."*

---

## 10. Transferring the methodology

*Slide 30.* Reference: [`TECHNICAL_GUIDE.md` §14](./TECHNICAL_GUIDE.md#14-transferring-the-methodology). Kit:
[`docs/ai-agents-code-methodology/OPENCLAW_ADAPTATION.md`](./docs/ai-agents-code-methodology/OPENCLAW_ADAPTATION.md) +
ready-to-copy surface [`docs/ai-agents-code-methodology/openclaw/`](./docs/ai-agents-code-methodology/openclaw/).

**Story:** the proof that Part 2 is agnostic — the sixth agent in the series, and the first that is not a coding
CLI. Porting to Pi showed what was discipline; porting to Codex showed which product features can carry it; porting
to OpenClaw shows what the discipline needs when nobody is watching.

**What travels unchanged:** plan → agree → implement · verify on the consumer's contract · solve the general
class · durable trail · the human owns the external.

**What changes — the surface:**

| Claude Code | OpenClaw |
|---|---|
| a session a person opens | an always-on Gateway: channels, scheduler, sub-agents |
| `CLAUDE.md` (+ nested, `@imports`) | workspace `AGENTS.md` (standing orders) + repo `AGENTS.md` in worktrees |
| Skills `~/.claude/skills/` | `skills.load.extraDirs` or `<workspace>/skills` — same `SKILL.md` + `requires`, invoked `$name` |
| `settings.local.json` allowlist | `tools.exec.mode` (default full) + executable allowlist |
| Hooks (exit 2) | plugin `before_tool_call` → `{ block: true }` (`git-gate`) |
| Plan mode | standing order + plan file + managed worktree |
| Subagents / Agent Teams | `sessions_spawn`; coding via Claude Code or Codex over ACP |
| `claude -p` | `openclaw agent exec` (still injects `AGENTS.md`) |
| `/loop`, external cron | `openclaw automations` |
| auto-memory | `MEMORY.md` + daily notes — the ledgers stay the record |
| GSD | not native; files + standing order, or GSD inside a harness |

**The kit:** `OPENCLAW_ADAPTATION.md` plus `openclaw/` — `workspace/AGENTS.md.example` with the standing orders,
`project-AGENTS.md.example`, `openclaw.json5.example`, `plugins/git-gate/` with its tests, and skills `day`,
`atlassian`, `evidence`, `preview`, `kg`, `kg-refresh`, `methodology-plan`, `sanitise-diff`, `knowledge-capture`
with `requires` lines and invocation as `$name`. The pack also carries the Cursor, Pi, Copilot and Codex adaptations.

**`kg-refresh` in OpenClaw:** the extraction step spawns one sub-agent per chunk with `sessions_spawn`, capped by
`maxConcurrent`. That path is UNTESTED with graphify; the fallback is to run that one step in Claude Code.

Closing line: *"Claude Code → Cursor → Pi → Copilot → Codex → OpenClaw, and the gates didn't move. Tools get
replaced; the discipline travels."*

---

## 11. Machine synchronization

*Slide 31.* Reference: [`TECHNICAL_GUIDE.md` §15](./TECHNICAL_GUIDE.md#15-machine-sync). Material:
[`examples/methodology/machine-sync.md`](./examples/methodology/machine-sync.md),
[`docs/synchro/`](./docs/synchro/), scripts in [`examples/methodology/s3-sync/`](./examples/methodology/s3-sync/).

**Story:** the same principles applied to **ops**.

**A — Bring-up: tarball + USB (asymmetric).** Outbound = full copy; inbound = `data/` delta only (the code is on
GitHub). For OpenClaw, the **workspace** travels through its own private git repo; `~/.openclaw/` (config, sessions,
credentials) is **machine-local**, like `.aws`. On the target: `openclaw onboard` again, re-pin the MCP paths and
`extraDirs` in `openclaw.json`, re-link `git-gate`. WSL doesn't auto-mount a late USB; verify the copy byte by byte.

**B — The shared record over S3.** The tarball solves *transport*, not *sharing*:
- Narrow scope, widened in reviewed phases (every widening is a security event — canary the scanner first).
- **Write via sync, read via a read-only mount** — object storage has no locking.
- Dry-run by default; `--delete` a separate opt-in; deliberate deletion through `delete.sh` with a tombstone.
- **Guard both directions:** a pull clobbers you, a push clobbers your colleague (11 lines lost, no error).
- **One publisher** for the derived graph; "derived" is per file, not per folder; pairs move together. In OpenClaw
  the `$kg-refresh` standing order runs only on the publisher machine.
- Recovery **expires** (noncurrent versions after 30 days).
- **The machine has a role:** `MACHINE_NAME` / `MACHINE_ROLE` → the workspace `IDENTITY.md`, which OpenClaw injects
  on every turn. The habit is a routine, not a paragraph: **`$day start`** and **`$day end`**, which an automation
  can start but only a person closes.

Closing line: *"When the durable trail goes from one machine to a team, the agent has to know which machine it's on before it acts."*

**Revision 2026-12-06.3.** Guard v2 keeps your unpushed edit on a pull, skips a stale file on a push, and stops on a both-sides edit. Make an overwrite reversible before you make it, then make it unnecessary.

---

# PART 3 — The ticket knowledge graph (graphify)

## 12. The ticket knowledge graph

*Slides 32 (divider), 33 (12a), 34 (12b), 35 (12c), 36 (12d).* Reference:
[`TECHNICAL_GUIDE.md` §16](./TECHNICAL_GUIDE.md#16-ticket-knowledge-graph). Material:
[`docs/knowledge-graph/`](./docs/knowledge-graph/), summary [`docs/KNOWLEDGE_GRAPH.md`](./docs/KNOWLEDGE_GRAPH.md).

**Story:** the same complete case as in the other volumes. If CodeGraph indexes the *code*, this graph indexes
the **project's memory** — writeups, sharp edges, runbooks, memory notes — and answers *"what broke before near
here?"* in one call, **with no LLM**. Built with **graphify** (CodeGraph is only the analogy). The copy in this
repo is **pseudonymised**: ticket keys and client names were replaced consistently, so the structure is intact.

### 12a. The problem and the design (slide 33 — [`design.md`](./docs/knowledge-graph/design.md))
~540 writeup files; a "new" bug almost always has prior context that constrains the fix. A **diffable**
[`manifest.txt`](./docs/knowledge-graph/manifest.txt) (~116 files, ~196k words), hard exclusions (binaries,
repeated handovers, stale travel copies). Phase 1 was a spike with a keep/extend/replace decision — graphify was
enough.

### 12b. The pipeline and the skills in OpenClaw (slide 34)
```
kg_refresh.sh prepare   # manifest -> stage _corpus/ -> scratch OUTSIDE the repo
(semantic extraction)   # the only agent step — dispatches parallel SUB-AGENTS
kg_refresh.sh finalize  # artifacts to output/ + leak-check
```
- graphify honours `.gitignore` and all of `data/` is ignored → in place it finds 0 files; hence the scratch.
- **In OpenClaw:** `$kg` works unchanged — deterministic scripts, gated on `python3` [TESTED: visible to model].
  `$kg-refresh` keeps the tested bookends and spawns sub-agents with `sessions_spawn` for the extraction step; that
  step is **UNTESTED** with graphify until a first real run. Fallback: the semantic step in Claude Code.

### 12c. The real output (slide 35 — [`GRAPH_REPORT.md`](./docs/knowledge-graph/output/GRAPH_REPORT.md))
**507 nodes · 672 edges · 35 communities**; 92% `EXTRACTED`, 7% `INFERRED` (mean confidence 0.7). Communities
map to real danger zones ("Letter-End & Run-in Titles", "Title Detection Failures", "PDF Extractor Cascade"…);
god-nodes are a free onboarding list; "surprising connections" surface twin lessons nobody linked by hand. The
screenshot is [`presentation/kg_graph.png`](./presentation/kg_graph.png), re-captured from the pseudonymised
`graph.html`.

### 12d. Usage and hook-in (slide 36)
```bash
kg_query.sh explain <ticket|topic>   # neighbours  <- most common
kg_query.sh path <A> <B>             # shortest path
kg_query.sh find <substr>            # exact node name
# in OpenClaw: $kg explain <topic>
```
Hooks in at **stage 1 (Orient)** — the history-first rule in the repo `AGENTS.md` and the "start of day" standing
order: `$kg` before grepping `data/changes/`. It points to *what to read*; it doesn't replace reading. Derived parts
rebuild wherever the corpus is; hand-authored files inside the tree (the curated community names) always travel.

> "No LLM in the query" is not "free" — the expensive inference is paid once in `kg-refresh`; each query is a
> deterministic algorithm whose only cost is the agent reading a short output. Closing line: *"Reason once, retrieve a thousand times."*

Closing line: *"One semantic step at build time, zero LLM at query time. The graph is the map; the agent, the guide — whichever agent you ask from."*

---

## 13. Closing

*Slide 37.*

**Part 1 — the tool:** OpenClaw installs in one line and runs as an always-on Gateway: channels, scheduler, memory,
sub-agents, and coding harnesses over ACP. The workspace files ride on every turn; memory is recall, not the record;
the exec default is full, so the kit sets `ask`; an allowlist sees only the executable, so `git-gate` blocks push
and PR mutations; there is no plan mode, so the plan is a file, a standing order and a worktree; automations announce
and never act outside.

**Part 2 — the method:** the 11-stage workflow with deterministic gates and a five-check outbound gate; the
cheap→expensive tool order; GSD optional; the discipline transfers with `OPENCLAW_ADAPTATION.md` + `openclaw/`; the
durable trail goes from transport to sharing with per-machine identity.

**Part 3 — the graph:** 507 nodes, 672 edges, 35 communities — history-first with no LLM, queryable from OpenClaw
with the same skill.

**The series ends here:** Claude Code → Cursor → Pi → GitHub Copilot → Codex → **OpenClaw**. Six agents, the same
`SKILL.md`, the same gates, a different surface each time. The last one runs without you, which is the best test of
whether the method was written down.

Closing line: *"From chatting with an assistant to a system — in any agent, even one that never logs off."*

**References:** <https://docs.openclaw.ai> · <https://github.com/openclaw/openclaw> · CodeGraph
<https://github.com/colbymchenry/codegraph> · Serena <https://github.com/oraios/serena> · graphify
<https://graphify.net>. Verified 2026-12-10, OpenClaw 2026.12.7 — OpenClaw moves fast, re-check before reuse.
