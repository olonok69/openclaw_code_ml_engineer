# OpenClaw — Technical implementation guide (course in three parts)

> Versión en español: [`GUIA_TECNICA.md`](./GUIA_TECNICA.md)

> Copy-paste reference for building each piece. It complements [`SPEAKER_GUIDE.md`](./SPEAKER_GUIDE.md) (the
> narrative thread) with the **how**. All runnable artifacts are in [`examples/`](./examples/); [`docs/`](./docs/)
> is reference material from a real installation. Sibling volumes, same structure and section numbering:
> [Claude Code](https://github.com/olonok69/claude_code_ml_engineer/blob/master/GUIA_TECNICA_EN.md) ·
> [Cursor](https://github.com/olonok69/cursor_code_ml_engineer/blob/main/GUIA_TECNICA_EN.md) ·
> [Pi](https://github.com/olonok69/pi_code_ml_engineer/blob/main/TECHNICAL_GUIDE.md) ·
> [GitHub Copilot](https://github.com/olonok69/copilot_code_ml_engineer/blob/main/TECHNICAL_GUIDE.md) ·
> [Codex CLI](https://github.com/olonok69/codex_code_ml_engineer/blob/main/TECHNICAL_GUIDE.md).
>
> **Verification note:** every OpenClaw claim was checked on **10 December 2026** against **OpenClaw 2026.12.7**
> (`npm i -g openclaw`, Node 24), the documentation shipped in the `openclaw/openclaw` repository and its source.
> Research notes: [`docs/research/OPENCLAW_FINDINGS_2026-12-10.md`](./docs/research/OPENCLAW_FINDINGS_2026-12-10.md).
> Markers: **[TESTED]** = run locally with an isolated state directory, without a model call and without a running
> Gateway (`exec-policy show`, `skills check`, `config validate`, `plugins inspect`, `worktrees create`, `mcp set`) ·
> **[docs]** · **[source]** · **UNTESTED** = needs a model provider, a running Gateway or a channel ·
> **NOT DOCUMENTED**. OpenClaw ships date-versioned releases (betas on the same day): re-check before reuse.

## Table of contents

**Part 1 — OpenClaw**

1. [Installation, setup and surfaces](#1-installation-and-cli)
2. [The workspace and memory](#2-memory)
3. [Permissions: exec modes, allowlists, sandbox](#3-permissions)
4. [Standing orders and sessions](#4-sessions)
5. [Context window and the plan gate](#5-context-window)
6. [Models and cost](#6-models-and-cost)
7. [MCP](#7-mcp)
8. [Skills and plugins](#8-skills-and-plugins)
9. [Sub-agents, ACP harnesses, worktrees](#9-subagents)
10. [Plugin hooks](#10-hooks)
11. [Automations and CI](#11-automation)

**Part 2 — The methodology**

12. [The workflow and the real example](#12-methodology)
13. [The tools: CodeGraph, Serena, GSD](#13-the-methods-tools)
14. [Transferring the methodology (from Claude Code to OpenClaw)](#14-transferring-the-methodology)
15. [Machine sync (tarball + S3)](#15-machine-sync)

**Part 3 — The ticket knowledge graph (graphify)**

16. [Ticket knowledge graph](#16-ticket-knowledge-graph)

**Appendix**

- [A. Equivalence table](#a-equivalence-table)
- [B. Gotchas checklist](#b-gotchas-checklist)
- [C. Sources](#c-sources)

---

# PART 1 — OpenClaw

What OpenClaw is, in one paragraph: an open-source, self-hosted **personal agent Gateway**
(`github.com/openclaw/openclaw`, npm `openclaw`). One always-on process owns chat channels (Slack, Telegram,
WhatsApp, Matrix…), sessions, a scheduler, memory and tools, and runs agents on top of them. It is not a coding
CLI first: for code it uses its own tools (`exec`, file tools, managed git worktrees) or drives the coding harnesses
of the other volumes (Claude Code, Codex) over ACP. That changes the shape of the port: the agent that needs the
gates is an orchestrator that can be woken by a cron job or a chat message, so the methodology becomes **standing
orders** for that agent, and its most important rule (the human owns everything external) becomes a **plugin hook**.

## 1. Installation and CLI

```bash
node --version                 # 24.16+ or 26.1+; Node 22 runs with a SQLite warning   [TESTED]
npm i -g openclaw
openclaw --version             # OpenClaw 2026.12.7 (717efdc)                            [TESTED]
openclaw setup --baseline      # config, workspace and session folders                  [TESTED]
openclaw onboard               # guided: model provider, channels, daemon (needs credentials)
```

### Isolated profiles

`--profile <name>` (or `--dev`) keeps state in `~/.openclaw-<name>`; `OPENCLAW_STATE_DIR` does the same for
scripts. Every demo in this course runs in a profile, never in your real agent. Details:
[`examples/setup/`](./examples/setup/).

### Surfaces

| Surface | Command | For |
|---|---|---|
| Control UI | `openclaw dashboard` | you, in a browser |
| Terminal | `openclaw tui`, `openclaw chat` | you, in a terminal |
| One turn | `openclaw agent -m "…"` (`--local` runs embedded) | scripts |
| CI | `openclaw agent exec` | pipelines; still injects `AGENTS.md` |
| Channels | Slack, Telegram, WhatsApp, Matrix… | other people |
| Scheduler | `openclaw automations` (alias `cron`) | time |

### Configuration

One file, `<state-dir>/openclaw.json` (JSON5; default `~/.openclaw/openclaw.json`):

```bash
openclaw config get agents.defaults.workspace
openclaw config set tools.exec.mode ask
openclaw config validate          # "Config valid"   [TESTED]
openclaw gateway restart          # changes apply on restart
openclaw security audit           # foot-gun check
```

`openclaw migrate <provider>` imports state from another agent system; the Control UI imports Claude Code and
Codex memory into `memory/imports/` [docs].

## 2. Memory

### The workspace — what OpenClaw injects

The workspace (`~/.openclaw/workspace`) is the agent's home and default working directory, **not a sandbox**
[docs]. These files are injected into every session of the agent, cron runs included:

```
AGENTS.md      operating rules            -> standing orders (§4)
SOUL.md        persona, tone              -> tone only, never a rule
USER.md        who the human is
IDENTITY.md    the agent's name
MEMORY.md      curated long-term memory   -> recall, not the record
BOOTSTRAP.md   first-run ritual
BOOT.md        runs on Gateway start (boot-md hook)
```

Files in subfolders are **not** injected [docs]. A session that runs in another folder, such as a managed
worktree of a project repo, adds **only that repo's `AGENTS.md`** as project context, after the agent's own files
[docs: `concepts/system-prompt.md`].

### Two-tier pattern (see [`examples/workspace/`](./examples/workspace/))

- **Workspace `AGENTS.md`:** what the agent may do on its own, what needs a human, when to stop (standing orders).
- **Repo `AGENTS.md`:** how to work on that code (gates, tool order, pointers to the ledgers).
- **Level 2, unchanged:** `data/changes/**` read on demand.

Keep the workspace in a **private** git repo (the docs recommend it as backup); config, secrets and sessions stay
in `~/.openclaw/`, outside it.

### Memory

Daily notes `memory/YYYY-MM-DD.md` plus the curated `MEMORY.md`; "dreaming" promotes short-term recalls;
`openclaw memory search|index|forget|promote` [docs; TESTED: help]. One agent, one machine, written by the
model: a recall layer. Rules go in `AGENTS.md`; lessons go to knowledge items (`$day end`,
`knowledge-capture --tool openclaw`). Details: [`examples/memory/`](./examples/memory/).

## 3. Permissions

Read the effective policy before anything else:

```bash
openclaw exec-policy show
# fresh setup --baseline:           auto · full · no approval prompts · fallback deny      [TESTED]
openclaw config set tools.exec.mode ask
openclaw exec-policy show
# after:                            allowlist · ask on miss · fallback deny                [TESTED]
```

### Exec modes

| `tools.exec.mode` | security / ask | Behaviour |
|---|---|---|
| `deny` | deny / off | no host commands |
| `allowlist` | allowlist / off | listed executables only; misses denied silently |
| `ask` | allowlist / on-miss | listed executables run; a human approves misses (**kit default**) |
| `auto` | allowlist / on-miss | as `ask`, plus an auto-reviewer on misses (coding hosts) |
| `full` | full / off | everything, no prompts (**fresh-install default**) |

With no approval UI available, a prompt resolves to the ask fallback (`deny` by default); approvals can tighten
`tools.exec`, never loosen it [docs]. `tools.byProvider["provider/model"].exec.mode` caps one model only [docs].

### What an allowlist cannot say

Allowlist entries match the **executable**, not its arguments [docs: `cli/approvals.md`]:

```bash
openclaw approvals allowlist add "/usr/bin/git"     # allows git status... and git push
openclaw approvals get
```

"git yes, git push no" therefore needs a plugin hook (§10).

### Sandbox

Off by default. `agents.defaults.sandbox.mode`: `off` / `non-main` / `all`; `workspaceAccess`: `none` / `ro` /
`rw`; backends Docker, Podman, SSH, OpenShell [docs; keys TESTED with `config validate`]. The kit uses `non-main`:
cron runs, sub-agents and channel sessions are sandboxed, the main session stays on the host.

### ACP harness permissions

```bash
openclaw config set plugins.entries.acpx.config.permissionMode approve-reads
openclaw config set plugins.entries.acpx.config.nonInteractivePermissions fail
```

ACP sessions have no TTY; `fail` ends the run on a write request instead of denying it silently. The harness's own
gates (Claude Code hooks, Codex rules and sandbox) keep running inside it. Details:
[`examples/permissions/`](./examples/permissions/).

## 4. Sessions

### Standing orders

The methodology's centre in this volume [docs: `automation/standing-orders.md`]. A program in the workspace
`AGENTS.md`, with four fields:

```markdown
## Program: ticket work

**Authority:** history first ($kg), status first (git, read-only gh), then a written plan ($methodology-plan).
**Trigger:** a human request only. Never pick a ticket on your own.
**Approval gate:** the plan. Implement only after the human agrees, in a managed worktree or a coding harness over ACP.
**Escalation:** a weakened test, a failing canary, or a change outside the agreed plan -> stop and ask.
```

The kit ([`examples/workspace/AGENTS.md`](./examples/workspace/AGENTS.md)) has four programs: start of day, ticket
work, end of day, knowledge-graph refresh (publisher only), plus delegation rules, the tool order and a "what NOT to
do" list. Every program says the same thing about external actions: the human owns push, PR, merge, release,
deploy and messages.

### Session kinds

| Kind | Where it comes from |
|---|---|
| main | you, on the host |
| channel sessions | one per conversation on a channel |
| isolated | an automation run with `--session isolated` |
| sub-agent | `sessions_spawn` (§9) |
| ACP | a coding harness started by OpenClaw (§9) |

The session is not the record: the plan, the evidence and the handoff go to `data/changes/`, where the next agent
(or person) finds them.

## 5. Context window

Every turn carries the workspace bootstrap files, the eligible skills' names and descriptions, the MCP tool lists
and the conversation. The bootstrap files ride on **every** turn of every session, cron runs included: keep
`AGENTS.md` and `MEMORY.md` short, made of pointers. Cheap scheduled runs: `--light-context` on an automation
[TESTED: help]. `agents.defaults.contextInjection: "never"` drops workspace injection in the embedded runtime
[docs]; then the standing orders do not apply either.

### The plan gate (no plan mode)

OpenClaw has no plan mode. The gate is built from three pieces:

1. The **"ticket work" standing order** stops after the plan.
2. **`$methodology-plan`** writes `data/changes/<id>/PLAN.md`; the human reads it and says yes, in words (a
   reaction in a channel is not a plan review).
3. A **managed worktree** keeps the implementation on its own branch:

```bash
openclaw worktrees create /path/to/repo --name tkt-123     # branch openclaw/tkt-123   [TESTED]
```

## 6. Models and cost

The model provider is configured at onboarding (not run here). Three levers matter for the methodology:

- `agents.defaults.subagents.model`: a cheaper model for read-only sub-agents [docs].
- `openclaw automations create --model <provider/model>`: a cheaper model for routine runs [TESTED: help].
- `tools.byProvider["provider/model"].exec.mode`: a stricter exec ceiling for a weaker model [docs].

Cost concentrates where it does in every volume: cheap fact-finding (stages 1–4, 9), expensive inference (5–7).
A Gateway that runs all day adds one more line: scheduled runs cost tokens every time; `--light-context` and a
cheaper model keep them small.

## 7. MCP

```bash
openclaw mcp set context7 '{"command":"npx","args":["-y","@upstash/context7-mcp"]}'   # [TESTED]
openclaw mcp list                                                                     # [TESTED]
openclaw mcp show context7
openclaw gateway restart
```

Servers live under `mcp.servers` in `openclaw.json`; HTTP servers use `{"url": "…", "transport":
"streamable-http"}` [docs]. Absolute paths, re-pinned per machine. [`examples/mcp/mcp-servers.sh`](./examples/mcp/mcp-servers.sh)
registers CodeGraph, Serena, Context7 and Playwright.

The other direction: `openclaw mcp serve` exposes OpenClaw conversations to an external MCP client (Claude Code,
Codex) [docs]; `openclaw attach` connects Claude Code to a Gateway session with scoped MCP tools [TESTED: help].

## 8. Skills and plugins

### Skills — the Agent Skills standard, plus gating

Same `SKILL.md` as the other volumes: `name` and `description` required, unknown keys tolerated (our `version:`
line included) [TESTED]. Precedence (highest first) [docs: `tools/skills.md`]:

```
<workspace>/skills > <workspace>/.agents/skills > ~/.agents/skills > <state-dir>/skills
  > workshop > bundled > skills.load.extraDirs (+ plugin skills)
```

Invoke with `$name` (up to eight per message) or `/name`; the model also picks a skill by its description.
Gating with `metadata.openclaw.requires` (`bins`, `anyBins`, `env`, `config`), `os`, `always`:

```yaml
metadata: {"openclaw": {"requires": {"bins": ["npm", "curl"]}}}
```

A skill whose requirement is missing shows under "Missing requirements" and is **not visible to the model**
[TESTED]. This repo's `skills/` loads through `extraDirs`:

```bash
openclaw config set skills.load.extraDirs '["/abs/path/openclaw_code_ml_engineer/skills"]' --strict-json
openclaw skills check     # audit, audit-python, deploy-staging, kg -> Ready and visible to model   [TESTED]
```

A same-named skill higher in the precedence shadows the extra-dir copy; `skills check` logs it [TESTED].

### Plugins

Native plugins run in the Gateway process and add tools, channels, skills and hooks. Local installs need
`--force --accept-capabilities` [TESTED]. The course plugin is `git-gate` (§10). Details:
[`examples/skills-plugins/`](./examples/skills-plugins/).

## 9. Subagents

### Sub-agents (`sessions_spawn`)

Own session, own context, own tokens; the result is announced back to the requester; no session or message tools
by default; `context: "fork"` when the child needs the transcript [docs: `tools/subagents.md`].

```json5
agents: { defaults: { subagents: { maxConcurrent: 4, model: "<provider>/<cheaper-model>" } } }
```

`maxConcurrent` accepted by `config validate` [TESTED]. Methodology use: read-only exploration and the
extraction step of `$kg-refresh`.

### Coding harnesses over ACP

```text
/acp spawn claude --bind here
/acp spawn codex --bind here
```

or `sessions_spawn({ runtime: "acp" })`; needs `openclaw plugins install npm:@openclaw/acpx` [docs]. Also the native
Codex plugin (`/codex bind`, `/codex threads`). The harness reads its own project file and keeps its own gates:
two layers, OpenClaw's outside and the harness's inside. UNTESTED live in this volume.

### Managed worktrees

```bash
openclaw worktrees create /path/to/repo --name tkt-123   # [TESTED]
#   branch openclaw/tkt-123, path <state-dir>/worktrees/<repo-fingerprint>/tkt-123
openclaw worktrees list
openclaw worktrees remove <id>                            # also: restore, gc
```

| | Sub-agent | Worktree + harness |
|---|---|---|
| Context | own session; result announced | own checkout and branch |
| Use it for | scout, review, KG extraction | implementing an agreed plan |
| Cleanup | ends with the task | `worktrees remove` / `gc` |

Details: [`examples/delegation/`](./examples/delegation/).

## 10. Hooks

Two kinds [docs: `automation/hooks.md`]. **Internal hooks** (`HOOK.md` + handler) react to events and cannot
block; bundled: `boot-md`, `bootstrap-extra-files`, `command-logger`, `compaction-notifier`, `session-memory`
(`openclaw hooks list` → 5/5 ready [TESTED]). **Plugin hooks** can block:

```js
// examples/plugins/git-gate/index.mjs
api.on("before_tool_call", (event, ctx) => {
  try {
    const reason = check(event.toolName, event.params, event.toolKind ?? ctx?.toolKind);
    return reason ? { block: true, blockReason: reason } : undefined;
  } catch (err) {
    return { block: true, blockReason: `Blocked by policy: git-gate error (${err})` };   // fail closed
  }
});
```

`guard.mjs` is the pure policy (no OpenClaw imports): `exec`/`bash` → `params.command`, fail closed when missing;
`process` (write, paste, send-keys into a running shell) and Code Mode `exec` (`toolKind: "code_mode_exec"`) → every
string in `params`. Blocked: `git … push`, `gh pr create|merge|close|edit|review|comment|ready`, `gh release`,
`gh repo create|delete|edit|rename`, mutating `gh api`, `git merge origin/…`.

```bash
cd examples/plugins/git-gate && node --test                         # 7 pass, incl. a known-answer canary   [TESTED]
openclaw plugins install --link --force --accept-capabilities "$PWD"
openclaw plugins inspect git-gate --runtime --json                  # typedHooks: before_tool_call, 0 diagnostics   [TESTED]
```

The hook blocking a real `exec` in a live session is **UNTESTED** here (needs a model and a running Gateway). It
covers OpenClaw's own tool calls; a harness started over ACP needs its own gate (Claude Code hook, Codex rules).
Details: [`examples/plugins/`](./examples/plugins/).

## 11. Automation

```bash
openclaw automations create --name day-start --cron "30 8 * * 1-5" --tz Europe/Madrid \
  --session isolated --announce --disabled \
  --message 'Run $day start in /path/to/repo and brief me.'
openclaw automations run <id>       # one supervised run
openclaw automations enable <id>
openclaw automations runs
```

Flags confirmed with `--help` [TESTED]; creating a job needs a running, authenticated Gateway (the offline attempt
failed with "requires credentials" [TESTED]). Rule for unattended runs: an automation **announces**; it never
publishes, pushes, opens a PR or messages a stakeholder. `$day end` stops at the push preview.

### CI

`openclaw agent exec` is the ephemeral entry point for scripts and pipelines; it still injects an existing
`AGENTS.md`, standing orders included [docs]. Give it no credentials that can push; a human-owned step decides
what to post. Details: [`examples/automation/`](./examples/automation/).

---

# PART 2 — The methodology

## 12. Methodology

All the deep material (11-stage workflow, real end-to-end example, tool-precedence) is in
[`examples/methodology/`](./examples/methodology/). Summary:

### The real workflow (see [`methodology/WORKFLOW.md`](./examples/methodology/WORKFLOW.md))
Agent = disciplined collaborator; autonomy is earned per-decision. 11 stages chained by **deterministic
gates**: orient (`$kg` + history+status) → inbound triage against the **output contract** →
regression vs pre-existing → investigate with a **deterministic oracle** (before the paid LLM call) →
**plan file** + agreement (the "ticket work" standing order stops here; the gate is the human's "yes" to the file) → TDD RED→GREEN → verify
(unit+scoped+regression+contract via the *wrapper* AND inside the deployed image) → document →
**sanitise** (`$sanitise-diff` on added lines) → handoff (the agent does **not** push/PR/deploy unless
explicitly asked — standing orders + the `git-gate` plugin; the human does it) → review +
persist (`$kg-refresh` if applicable — see §16).
Diagram: [`methodology/flow.png`](./examples/methodology/flow.png) (source `flow.mmd`, render
`render_flow.py`). Concrete case from start to finish:
[`methodology/REAL_EXAMPLE.md`](./examples/methodology/REAL_EXAMPLE.md).

> **The outbound gate is FIVE checks** (not just "the tests pass"):
> **(0) validate the measuring instrument before trusting it** — any `_diag_*`/`_sweep_*` that informs a ship
> decision is first run against a **known-answer case**, and that result recorded next to the finding; never
> wrap the measurement in your own `try/except → return False`;
> (1) reproduce at the **real output stage** — the *wrapper* that rebuilds the contract, not an internal
> `extract()` function; (2) the local JSON matches the contract, and **is verified on the member LIST,
> never on a total**; (3) verify it **inside the deployed image** (download/build the runtime image, mount
> the `src`, re-run); (4) **look at the output** rendered, by eye, before the PR — for geometry/highlight
> changes, before/after artifacts are **mandatory**.
> Green tests are not proof of what gets deployed. Identical in role to the Claude Code and Cursor gate —
> only which agent runs it changes.
>
> **Five ways a green gate proves nothing** — all five have bitten us:
> **Broken instrument.** Bypassing the constructor to probe a predicate cheaply leaves unset every attribute
> you didn't think to set; if the method reads one and has its own `try/except`, the error is swallowed and
> comes back as a plausible `False`. The probe then reports a confident, uniform "no" for **every** case.
> Canary against a known answer, always.
> **A total that matches.** A count that lands on the expectation is **not** a passing test: one item wrongly
> added and one wrongly dropped cancel exactly. Assert on **titles/ids**, not on `len(...)`; and where the fix
> has a known direction, measure a **delta** against a baseline (gained/lost), not two totals. The closer a
> number falls to the expected one, the **more** suspicious it should be, not less.
> **A gate that couldn't fail.** If the reference corpus holds no positive example of the shape you just
> touched, the clean run proves **no-regression and nothing else**. Say so explicitly, and name what carries
> the correctness evidence instead. (Real case: a detector that fires on **0 of 190** corpus documents —
> `fires=0` reads identically whether the code is correct or completely broken.)
> **A canary that never applied the real perturbation.** The instrument can be flawless and still prove
> nothing, because what it does to the data **is not what production does**. Real case: the synthetic test
> renamed the *containers* and churned 4% of the items, recovered **100%** of the mapping, and was reported
> as "verified"; the real rebuild changed something the test never touched — the **identifiers of the items
> themselves**, 88% of them — and recovery fell below **1%**. Before trusting a green canary, state in one
> sentence *what production does to this data* and check the canary does the same. If you can't, the gate is
> **unproven**: "the test I could build passed" is not "the risk is retired".
> **A structural gate read as a semantic one.** Checking that everything is present, unique and correctly
> wired says **nothing** about whether any of it is *right*. Real case: a migration reported a clean bill of
> health — every group matched, none lost, zero orphans — while **56%** of the carried-over names did not
> describe what they were attached to, because the matching had fallen back to a shallow proxy. A wrong name
> is **worse** than a missing one: the missing one asks a question, the wrong one answers it incorrectly and
> sends the next person to the wrong place. When a value's correctness is a matter of **meaning**, no
> automated check retires it — schedule the human read and say so in the gate's description.
>
> **The output contract is a living document.** When a change alters what is emitted, consult the governing
> rule **before** designing the fix and do exactly one of three things: **comply**, **revise** it as part of
> the same change, or **record** why it's out of scope. All three are valid; **silence is not**. Cite the
> rule by **stable identifier** (never by file path), and don't turn it into a CI gate: the decision is
> **three-valued**, and a binary check would block precisely the correct "revise the rule" outcome.
>
> **Where does the "expected" number come from?** "The other environment returns X" is evidence **about that
> environment**, never a specification — and if that environment runs the same code path you're fixing,
> matching it reproduces the bug. Derive the target from the document's structure and the contract, and say so
> plainly when the ticket's expectation is wrong (real case: the ticket said 12; the correct answer was 13).

> **The author does not move its own goalposts** (revision 2026-12-06.3). A session that writes the code
> *and* its test can also make the test pass by changing the test — drop an assert, loosen an expected value,
> mark it skip. So once a test is confirmed RED its assertions are **frozen**: record the RED commit, run
> [`scripts/test_integrity_gate.py`](./docs/ai-agents-code-methodology/scripts/test_integrity_gate.py)
> `--base <red-sha>` through OpenClaw's `exec` tool before claiming GREEN, and let **only the human** approve a
> weakening, with its reason, in `.test-integrity-allow`. The gate fails closed and was itself canaried on a
> gutted test file. For pure helpers over input *shapes*, add a property test whose generators deliberately
> include the boundaries (empty, one character, token at start/end, maximum length) — a full-range generator
> rarely finds the edge — then plant the bug and watch it go red before trusting the green.
>
> **Canary the negative, not just the positive.** A clean result ("nothing found", "no regressions") is the
> reading that must be proven capable of changing. The most expensive failures here are **instruments that
> report success while doing nothing** — a guard whose check never runs, a counter whose pattern never
> matches, a lock whose read failure becomes "unlocked". Code review cannot see them and tests assert the
> same wrong thing; only a known-answer case that *should* fail can. If you cannot build that case, you do
> not have a gate — you have a comment.
>
> **Persist = knowledge items.** Stage 11 writes each durable lesson / constraint / decision / convention
> once, as `data/changes/knowledge/<owner>/<date>-<slug>.md` with its **domain** (`[product]`,
> `[methodology]`, or both); agent memory — in OpenClaw, `MEMORY.md` and the daily notes — keeps only in-flight state.
> `$day end` asks for it every day.

### Tool-precedence (see [`methodology/tools.md`](./examples/methodology/tools.md))
`AGENTS.md` doesn't just say *what* to do, but **with which tool and in what order**
(cheap→expensive, deterministic→probabilistic):
```
Orient       -> $kg (ticket knowledge graph) · STATUS.md/ledgers · git · gh   (no inference)
Navigate     -> CodeGraph codegraph_explore (MCP): source+paths+blast radius (treat as ALREADY read)
Refactor-chk -> Serena find_referencing_symbols (MCP)  MANDATORY before renaming/deleting
Diagnose     -> deterministic oracle (parser/validator/_diag_*.py)  (no inference, reproducible)
Environment  -> cloud CLI (logs, function config, queues/DLQ)   (read-only profile)
Contract     -> Playwright (MCP, enabled for the gate) / browser against the output endpoint
Deployed     -> Docker: repro inside the runtime image (real stage = wrapper); green tests != what ships
Only at the end -> the agent turn, to VERIFY the fix (not to diagnose)
```

### Method permissions (different mechanism, same policy)
Claude Code: hand-curated allowlist in `settings.local.json`. Cursor: rules + approvals + hooks +
`permissions.json`. Pi: no prompts, an extension. Codex: sandbox, rules, hook. **OpenClaw: four
layers** — (1) **`tools.exec.mode ask`** instead of the default `full`; (2) the **`git-gate` plugin** blocks push and
PR mutations in `exec`, which an executable allowlist cannot express; (3) the **sandbox** for non-main sessions; (4)
**ACPX permissions** (`approve-reads`, `fail`) for coding harnesses, whose own gates run inside. The standing orders
carry the tool order and the "no push without asking" rule. Do not try to port the `allow` JSON — re-implement the *policy*.

---

## 13. The method's tools

**Setup / smoke of the tools in a demo repo:**
[`AGENT_SETUP_TOOLS.md`](./docs/ai-agents-code-methodology/AGENT_SETUP_TOOLS.md).

### CodeGraph ([`examples/codegraph/`](./examples/codegraph/)) — local code intelligence (via MCP)
Tree-sitter index → SQLite in `.codegraph/` (no API keys). Returns symbols + call paths + blast radius +
**test-coverage flags**.
```bash
codegraph init        # creates .codegraph/ and builds the index   codegraph sync   # incremental after editing
codegraph explore "<symbol|question>"       # source + paths + blast radius, in 1 round-trip
codegraph impact|callers|node <symbol>      # blast radius / callers / 1 symbol + trail
openclaw mcp set codegraph "{\"command\":\"codegraph\",\"args\":[\"serve\",\"--mcp\",\"--path\",\"$PWD\"]}"
```
It lands under `mcp.servers` in `openclaw.json`. It is the **first** navigation tool (before grep/read); treat
the source it prints as **already read**. Pin `--path` (absolute, re-pinned per machine; one entry per repo on a
Gateway that serves several). On WSL2 `/mnt` the watcher can miss changes → `codegraph sync` after editing. Details: [`examples/codegraph/`](./examples/codegraph/).

### Serena ([`examples/serena/`](./examples/serena/)) — semantic navigation via LSP (MCP)
```bash
openclaw mcp set serena '{"command":"uvx","args":["--from","git+https://github.com/oraios/serena","serena","start-mcp-server","--context","agent","--project","/absolute/repo/path"]}'
```
Not run under OpenClaw in this volume. `--context agent` is Serena's generic preset. Key tools: `find_symbol`,
`get_symbols_overview`, `search_for_pattern`, and above all **`find_referencing_symbols`** — the **precise**
check before renaming/deleting: it disambiguates same-named methods by class, where CodeGraph's flat `impact`
mixes them up. It complements CodeGraph, it does not replace it.

### GSD ([`examples/gsd/`](./examples/gsd/)) — the method turned into tooling
Phase-based cycle with versioned state in `.planning/` and specialised agents (`gsd-planner`, `gsd-plan-checker`,
`gsd-executor`, `gsd-code-reviewer`, `gsd-verifier`, …). The npm description of the official package lists
"Claude Code, OpenCode, Gemini and Codex" among its targets; no OpenClaw target. OpenClaw can run it inside Claude
Code started over ACP. **Not installed or tested in this volume.**

**Practical OpenClaw equivalent (no package needed):**
```
plan file in data/changes/<id>/  -> discuss gate -> plan (human approves before touching code)
"ticket work" standing order     -> stops at the plan; implementation in a managed worktree
$methodology-plan                -> fills the plan template
read-only sub-agent              -> plan-check and diff review (examples/delegation/)
data/changes/                    -> the same state as in Claude Code (not GSD's .planning/)
```
> **Honesty — do we use it here?** **No.** The real project uses the 11-stage workflow + `data/changes/`,
> tuned for per-ticket fixes on a service in production. GSD makes more sense in a **multi-component greenfield**.
> If you run it in a harness started by OpenClaw, keep the methodology's gates on top: GSD organises the work, it does not own the merge.

---

## 14. Transferring the methodology

Real material: [`docs/ai-agents-code-methodology/`](./docs/ai-agents-code-methodology/) —

- **OpenClaw:** [`OPENCLAW_ADAPTATION.md`](./docs/ai-agents-code-methodology/OPENCLAW_ADAPTATION.md) + surface
  [`openclaw/`](./docs/ai-agents-code-methodology/openclaw/) (`workspace/AGENTS.md.example` with the standing
  orders, `project-AGENTS.md.example`, `openclaw.json5.example`, `plugins/git-gate/` + tests, skills `day`,
  `atlassian`, `evidence`, `preview`, `kg`, `kg-refresh`, `methodology-plan`, `sanitise-diff`, `knowledge-capture`).
- Shared: [`TRANSFER_AND_BOOTSTRAP.md`](./docs/ai-agents-code-methodology/TRANSFER_AND_BOOTSTRAP.md),
  [`templates/`](./docs/ai-agents-code-methodology/templates/).
- The same pack still ships the Codex, Cursor, Pi and Copilot adaptations
  ([`CODEX_ADAPTATION.md`](./docs/ai-agents-code-methodology/CODEX_ADAPTATION.md),
  [`CURSOR_ADAPTATION.md`](./docs/ai-agents-code-methodology/CURSOR_ADAPTATION.md),
  [`PI_ADAPTATION.md`](./docs/ai-agents-code-methodology/PI_ADAPTATION.md),
  [`COPILOT_ADAPTATION.md`](./docs/ai-agents-code-methodology/COPILOT_ADAPTATION.md)).

**What travels unchanged:** plan→agreement→implement · verify against the consumer's contract · solve the
general class · durable trail · the human owns everything external.

**What changes — the surface (from Claude Code to OpenClaw):**
```
A session a person opens             -> an always-on Gateway: channels, scheduler, sub-agents
CLAUDE.md / ~/.claude/CLAUDE.md      -> workspace AGENTS.md (standing orders) + repo AGENTS.md in worktrees
Skills ~/.claude/skills/  (/kg)      -> skills.load.extraDirs or <workspace>/skills ($kg) — SAME SKILL.md + requires
.claude/commands/*.md                -> skills invoked as $name or /name
Allowlist settings.local.json        -> tools.exec.mode (default full!) + executable allowlist
Hooks (exit 0/2, stdin JSON)         -> plugin before_tool_call -> { block: true } (git-gate)
Plan mode                            -> standing order + plan file + managed worktree
Subagents (Task) + Agent Teams       -> sessions_spawn; coding via Claude Code / Codex over ACP
claude -p (headless)                 -> openclaw agent exec (still injects AGENTS.md)
/loop, external cron                 -> openclaw automations (--cron, --tz, --announce)
Auto-memory (MEMORY.md)              -> MEMORY.md + memory/YYYY-MM-DD.md + ledgers
MCP .mcp.json                        -> mcp.servers in openclaw.json, openclaw mcp set
GSD                                  -> not native; files + standing order + skills, or GSD in a harness
```

**Bootstrap (bash):** see the block in
[`openclaw/README.md`](./docs/ai-agents-code-methodology/openclaw/README.md) — standing orders into the workspace
`AGENTS.md`, project orientation into the repo `AGENTS.md`, `tools.exec.mode ask`, the skill folders in
`extraDirs`, the `git-gate` plugin linked, ACPX on `approve-reads` + `fail`. Then `openclaw exec-policy show`,
`openclaw skills check` and `openclaw plugins inspect git-gate --runtime --json`.

**Fallback without a ticket knowledge graph** (80% of the value, minimal setup): newest-first `STATUS.md` +
per-ticket folders · lexical search by symptom/symbol/contract field · commit history (file overlap) · a
short "danger zones" section.

**First-day checklist:** fill in `STATUS.md` · 3-5 invariants in `SHARP_EDGES.md` · define the output
contract in `AGENTS.md` · scoped test commands · prove the git gate fires once (`node --test` + a live "git push" request) · one complete issue with
RED→GREEN + contract verification.

---

## 15. Machine sync

Two mechanisms, and they do **not** compete: **(A)** tarball+USB for a *full machine bring-up*, and
**(B)** shared object storage (S3) for the *day-to-day engineering record*.

### A. Full bring-up: tarball + USB (asymmetric)

Real (sanitised) procedure — see [`methodology/machine-sync.md`](./examples/methodology/machine-sync.md);
runbooks from the real installation in [`docs/synchro/`](./docs/synchro/). The original runbook was born in
Claude Code — the adaptation table:
```
Claude Code                          OpenClaw
Pointer in CLAUDE.md                 Pointers in the workspace AGENTS.md and the repo AGENTS.md
Bundle ~/.claude (skills + memory)   The workspace travels as its own private git repo; kit skills + git-gate from the pack
                                     NEVER ~/.openclaw/ wholesale (credentials, channel tokens, sessions)
codegraph MCP in ~/.claude.json      Re-pin paths in openclaw.json (workspace, extraDirs, plugin, --path) on the laptop
/kg-refresh Claude skill             $kg-refresh + same kg_refresh.sh scripts (extraction step: see §16)
```
**Asymmetric:**

```bash
# OUTBOUND (main -> laptop): FULL COPY. -h dereferences symlinks (critical for a symlinked .aws);
# venvs/node_modules/caches are excluded.
WS=$(ls -d /mnt/*/WORKSPACE 2>/dev/null | head -1)        # DERIVE the root, don't assume it
tar -czhf ~/ws-migration-$(date +%Y%m%d).tar.gz \
  --exclude='*/node_modules' --exclude='*/.codegraph' --exclude='*/.venv' --exclude='*/__pycache__' --exclude='*.pyc' \
  -C "$(dirname "$WS")" "$(basename "$WS")" \
  -C /home/$USER .aws .ssh                  # the OpenClaw workspace travels through its own git repo
# USB: WSL does not auto-mount a USB plugged in after boot -> sudo mount -t drvfs F: /mnt/f ; copy, sync,
# and verify byte for byte (stat -c %s of source and destination match) before ejecting.
# On the target: target-setup.sh -> reinstall the CodeGraph CLI, fix the MCP --path to the laptop's
# real root, rebuild the index; then openclaw onboard (credentials did not travel) and re-pin openclaw.json.

# INBOUND (laptop -> main): DELTA ONLY. The code is already on the git host.
git fetch origin                                      # the only network op (read-only)
cp data/changes/STATUS.md data/changes/STATUS.md.mainbak   # backup FIRST
tar -xzf "$TARBALL" -C "$REPO"                         # only the gitignored docs under data/
diff data/changes/STATUS.md.mainbak data/changes/STATUS.md # additions only? keep. own edits? STOP
```

**Two gaps, two idempotent subcommands** (the workspace carries a `kg` graph — §16): on a new laptop,
`kg_refresh.sh bootstrap` installs the tooling that doesn't travel and pins the interpreter; and since
OpenClaw memory is per agent and per machine, decide explicitly what travels: `snapshot-memory` parks
memory notes under `data/` (so they travel) and `restore-memory` merges them back with a backup on the main
machine, before `kg-refresh`. Single entry point for the laptop's agent: `LAPTOP_START_HERE.md`. The graph is
a **derived** artifact: it is rebuilt wherever the corpus is. **But the curated names overlay does travel
both ways** — it lives inside the generated tree and nothing regenerates it (see §15B and Part 3).

Guardrails (the landing is driven **by an agent**, with an `INSTRUCTIONS.md` written *for* it): only
non-destructive actions (rename, don't delete; never two move ops at once on a Windows mount); no git
writes to remote (the global git gate enforces push/PR); STOP and ask when in doubt; the cloud CLI binary
does **not** travel in the bundle (reinstall + re-login) — same for the CodeGraph CLI and the `.codegraph/`
index. The human owns external actions; the agent prepares and reports with evidence.

### B. The shared record: `data/` over S3

The tarball solves **transport**, not **sharing**. Add a third machine and a second person and three costs
appear: the record is gitignored → it **can't be linked** from a ticket or PR; moving degenerates into
archiving everything; and every teammate ends up with **their own private index** of the same history. Full
runbook: [`docs/synchro/s3-sync/README.md`](./docs/synchro/s3-sync/README.md); scripts:
[`examples/methodology/s3-sync/`](./examples/methodology/s3-sync/).

```bash
# Dry-run is the DEFAULT: nothing transfers until --go
./data-pull.sh            # preview  ->  ./data-pull.sh --go
./data-push.sh            # preview  ->  ./data-push.sh --go
./mount-data.sh           # live shared view, READ-ONLY (~/s3-<name>-data)
./validate.sh             # a machine isn't set up until this prints MACHINE READY
```

| Rule | Why |
|---|---|
| Scope grows **in reviewed phases** | Started narrow (`changes/**/*.md` + the graph) and widened in reviewed phases, owner signing off each step. **Every widening is a security event**: scan first, **canary the scanner** (a "clean" scan counts for nothing until it has caught a planted secret), then **reconcile** — a clean transfer report only says *"what I was asked to send, I sent"*. |
| **Write via sync, read via read-only mount** | Object storage has no locking and no atomic rename: a writable mount corrupts, and you find out weeks later. |
| Dry-run by default; `--delete` is a separate opt-in | An exact mirror from a stale local view **erases** what a teammate just pushed. |
| **Deliberate deletion is a tool, with a tombstone** | `aws s3 sync` cannot tell "deleted on purpose" from "missing": a file deleted by hand **came back twice**. `delete.sh` (publisher only) deletes **one** file and appends a tombstone to `_deletions.jsonl`; every pull moves it aside (never `rm`) and every push excludes it. A push that **cannot read** the list refuses (`exit 5`). |
| Docs = source of truth; the graph is **derived** | Per-ticket files almost never collide. The generated graph is the **only** real contention point → **one** machine publishes it. |
| **"Derived" is a property of the file, not of the folder** | Inside the generated tree lives a **hand-authored** file (the curated community names) that nothing regenerates: on a rebuild, **<1%** survived. Classify per file — *source* / *derived* / *authored inside derived* — and treat the third as source. |
| **Pairs must move together** | Sync compares **object by object** → new graph + old names = names glued to the wrong community, **with no error**. Stamp the overlay with a **fingerprint of the graph** and make the health check fail loudly. |
| **Coordinate without locks** | Each contributor writes **their own file** in a queue (`kg_refresh.sh request` → `refresh_queue/<utc>-<machine>.request`). Distinct keys never collide. |
| **Recovery EXPIRES — and users own their own work** | Versioning usually comes with a lifecycle rule **expiring noncurrent versions after 30 days**. Say it in onboarding: *pull before you edit, push what you changed, and if something of yours disappears, say so within the month.* |
| **Shared ledgers are append-only** | `STATUS.md`, `FOLLOWUPS.md`… Last-writer-wins with no merge: **rewriting one silently drops somebody else's line**. A pull-time warning has essentially no false positives. |
| **The shared store wins on divergence** | *"I have it locally"* stops being an argument once someone else's version is the published one. |
| **Guard BOTH directions** | Measured: two machines edited the status ledger the same afternoon; the second push replaced the first — **11 lines gone, no conflict, no error**. Guard the push: if the stored copy moved since you last synced, **refuse (exit 4 / `REFUSED`)**. Escape hatch `--allow-clobber`, documented with the reason not to use it. |
| **A per-machine file needs exactly ONE writer, enforced in the tool** | Our tool uploaded every machine's copy of everyone's file, rolling a colleague's record back. **The first symptom was a wrong conclusion about a person.** |
| **A guard that cries wolf on day one teaches people to override it** | The guard now asks: *would this upload actually change the stored object?* **A guard's false-positive rate is a safety property.** |
| **Guard v2: every file, both directions** (2026-11-27) | The hub guard covered a handful of files; a machine that had not pulled pushed stale copies of a teammate's ticket docs back over his edits **three times in one week**. Now, per key: changed only in the store → take theirs (push: `stale … skipped`); only here → keep ours (pull: `keep …`); both → **pull exit 6 / push exit 4**, merge, then `--mark-merged`. A same-size edit is invisible to `aws s3 sync`, so the guard fetches it itself. |
| **Make an overwrite reversible before you make it** | Any bulk operation that can replace local work snapshots what it is about to replace, prints the list and states the undo command. The loss from a routine sync that "succeeded" is silent and found days later, if at all. |
| **A name is not an identity across system boundaries** | Before syncing two systems, ask whether each treats names identically — case, Unicode normalisation, path separators, length limits. A macOS file name carried U+202F before "PM"; a typed key never matched it. Build deletions from a listing (`delete.sh --find`), never from a typed path. |

**The agent-specific part — the machine has a role.** Each machine declares `MACHINE_NAME` /
`MACHINE_ROLE` in its `config.env`; `identity.sh --write` generates a **machine-local** `IDENTITY.md`, and
`AGENTS.md` **points at it**, so every OpenClaw session reads its own role first. `IDENTITY.md` is the one file that
must **not** be the same everywhere: gitignored, never synced, never packaged. (In OpenClaw the pointer can live in
the repo `AGENTS.md` or in the workspace `AGENTS.md` — the workspace is per agent already.)

**And the habit needs a mechanism, not a paragraph.** "Pull at the start, push at the end" sat in the
operations doc **for months and was not happening** on the very machine that published. The fix packages
the two moments into one callable, **role-aware** routine — `day start` / `day end` — invoked in OpenClaw as
**`$day start`** (or the `day-start` automation). Worked example:
[`docs/ai-agents-code-methodology/openclaw/skills/day/SKILL.md`](./docs/ai-agents-code-methodology/openclaw/skills/day/SKILL.md);
scripts (genericised but real): [`examples/methodology/s3-sync/`](./examples/methodology/s3-sync/). Start from
`config.env.example`: that one file is where the design lives. Every dangerous step is gated behind a
question it answers first, and where the answer is ambiguous it **stops and asks**.

> **Before the first shared push:** scrub embedded credentials from the records — investigation notes capture
> signed URLs and tokens **on purpose**, as evidence. Run `$sanitise-diff` over the **whole** record.
> Same for OpenClaw's own state: never sync `~/.openclaw/` (credentials, channel tokens), and treat an exported session as an outbound action.

> **A safety guard can silently disable the instrument that proves the habit.** A pre-pull snapshot
> installed its own `trap ... EXIT`; Bash keeps **one** EXIT trap, so it replaced the one that wrote the sync
> activity log. Dry runs kept logging and **every real pull went unrecorded for two days**. Ask what else
> claims the same single-slot resource; and remember **the real path and the rehearsal path are different
> code paths**.

> **Measure an optimisation before you quote it.** Predicted "two minutes to seconds"; measured
> **212s → 123s, about 40%**. Measure once, write the number down, date it.

---

# PART 3 — The ticket knowledge graph (graphify)

## 16. Ticket knowledge graph

**Technology: `graphify` — not CodeGraph.** CodeGraph is only the analogy: if CodeGraph indexes the *code*,
this graph indexes the **project's memory** — per-ticket writeups, "sharp edges", runbooks, memory notes.
All the real material is in [`docs/knowledge-graph/`](./docs/knowledge-graph/):
[`design.md`](./docs/knowledge-graph/design.md), scripts, tests, manifest and the real output (pseudonymised
for this course: ticket keys `TKT-1xx`, clients `ClientX`). Narrative summary:
[`docs/KNOWLEDGE_GRAPH.md`](./docs/KNOWLEDGE_GRAPH.md).

### The pieces

| Piece | What it is |
|---|---|
| `kg` (skill) | Query: `explain` / `path` / `find` — deterministic, **no LLM** — **works in OpenClaw unchanged** (`$kg`) |
| `kg-refresh` (skill) | Rebuilds the graph: `prepare` → semantic extraction → `finalize` — the extraction step uses subagents (see below) |
| [`kg_query.sh`](./docs/knowledge-graph/kg_query.sh) | Wrapper around `graphify explain`/`path` over `output/graph.json` + `find` |
| [`kg_refresh.sh`](./docs/knowledge-graph/kg_refresh.sh) | Deterministic bookends: `prepare` / `finalize` / `bootstrap` / `snapshot-memory` / `restore-memory` / `request` / `queue` |
| [`build_manifest.py`](./docs/knowledge-graph/build_manifest.py) / [`stage_corpus.py`](./docs/knowledge-graph/stage_corpus.py) | Enumerate and stage the corpus with provenance-preserving names |
| `test_kg_corpus.py` · `test_kg_query.py` · `test_kg_refresh.py` | The bookends are **tested** — the pipeline is infrastructure |
| [`manifest.txt`](./docs/knowledge-graph/manifest.txt) | The explicit, diffable corpus (~116 files, ~196k words) |

**Is `kg` a slash command or a skill? A skill** — it carries **assets** (the shell wrappers), it has a
**`description`** so the agent auto-selects it at the orient stage, and `kg-refresh` **orchestrates a step of
the agent itself**. In OpenClaw the definitions load from the kit folder through `skills.load.extraDirs` —
the **same `SKILL.md`** as in Claude Code, Cursor, Pi and Codex, plus a `metadata.openclaw.requires` line; OpenClaw
tolerates keys it does not know (our `version:` line) **[TESTED: Ready and visible to model]**, and you invoke it
as `$kg` instead of `/kg`.

### Building and querying

```bash
# build / refresh (the only agent step is semantic extraction, with parallel subagents)
kg_refresh.sh prepare        # manifest -> stage _corpus/ -> copy to a scratch OUTSIDE the repo
                             # node/edge extraction + clustering -> HTML/JSON/report   <- agent step
kg_refresh.sh finalize       # copy artifacts to output/ + leak-check (nothing outside data/)

# query (zero LLM: kg_query.sh reads output/graph.json directly)
kg explain <ticket|topic>    # a node's neighbours    <- the most common use
kg path <A> <B>              # shortest path A<->B
kg find <substr>             # discover a node's exact name
```

> **`kg-refresh` in OpenClaw.** `/graphify`'s extraction dispatches **general-purpose subagents**. OpenClaw has
> sub-agents built in, so the OpenClaw version of the skill spawns one per extraction chunk with `sessions_spawn`
> (capped by `agents.defaults.subagents.maxConcurrent`) and keeps the deterministic bookends unchanged. That path is **UNTESTED** with graphify (no live session here); the
> first real run should be checked against the last good graph. Fallback: run only the extraction step from
> Claude Code. The contributor path (`kg_refresh.sh request`) needs no subagents and works as-is.

**Gotcha that holds the pipeline together:** `graphify` honours `.gitignore` and all of `data/` is ignored →
running the detector in place finds 0 files; the corpus is staged in a scratch outside the repo and the
artifacts are copied back. That's why `kg-refresh` is a skill and not a script.

### The real output (see [`output/`](./docs/knowledge-graph/output/))

- [`graph.html`](./docs/knowledge-graph/output/graph.html) — interactive vis-network visualisation. The deck
  screenshot is regenerated with [`presentation/capture_kg_graph.py`](./presentation/capture_kg_graph.py) →
  `presentation/kg_graph.png`.
- `graph.json` — NetworkX node-link; **typed** edges (`relation`) with `confidence`
  (`EXTRACTED`/`INFERRED` + score). This is what `kg_query.sh` reads.
- [`GRAPH_REPORT.md`](./docs/knowledge-graph/output/GRAPH_REPORT.md) — **507 nodes · 672 edges · 35
  communities**; **92% `EXTRACTED`** · 7% `INFERRED`; god-nodes and "surprising connections". The communities
  map to real danger zones ("Letter-End & Run-in Titles", "Title Detection Failures", "PDF Extractor Cascade"…).

### Hook-in and lifecycle

Hooked into the **history-first** rule of `AGENTS.md` (stage 1, Orient): run `$kg <ticket|topic>`
*before* grepping `data/changes/`; one call surfaces the related tickets + the danger zone to read. Honesty:
the real gain is **recall in dense zones**; `EXTRACTED` = reliable, `INFERRED` = a lead to verify. It is a
**derived** artifact: rebuilt wherever the corpus is (§15).

> **Correction: "derived" is a property of the file, not of the folder.** Inside the generated tree lives a
> **hand-authored** file — the curated community names — that nothing regenerates. Measured on a real rebuild,
> **under 1% survived**, and even after fixing the cause only ~38% carried across. Classify **per file**:
> *source*, *derived*, and **"authored but living inside the derived tree"** — the third always travels. Stamp
> the overlay with a **fingerprint of the graph** it was built against; a per-file sync cannot express
> atomicity, so the check has to live in the data.

> **Cost — honest.** "No LLM at query time" is **not** "free": the expensive reasoning is paid **once** when
> building the graph; each `kg` query is then a deterministic algorithm over `graph.json` → **zero
> inference**, plus the cost of reading a short output. Paid once, collected on every use — from any agent.

---

# Appendix

## A. Equivalence table

| Concept | Claude Code | Codex CLI (0.175.0) | OpenClaw (2026.12.7) |
|---|---|---|---|
| What it is | coding agent, a session | coding agent, a session | always-on agent Gateway (channels, scheduler) |
| Install | `npm i -g @anthropic-ai/claude-code` / installer | `npm i -g @openai/codex` | `npm i -g openclaw` (Node 24) |
| Binary | `claude` | `codex` | `openclaw` |
| First run | `/login` | `codex login` | `openclaw setup --baseline` or `openclaw onboard` |
| Headless | `claude -p` | `codex exec` (read-only by default) | `openclaw agent -m`, `openclaw agent exec` |
| Agent instructions | `~/.claude/CLAUDE.md` | `~/.codex/AGENTS.md` | workspace `AGENTS.md` (standing orders), `SOUL.md`, `USER.md` |
| Project instructions | `CLAUDE.md` (+ nested, `@imports`) | git root → cwd, one per dir, 32 KiB | repo `AGENTS.md`, only in a managed worktree of that repo |
| Auto-memory | `MEMORY.md` | memories (off by default) | `MEMORY.md` + `memory/YYYY-MM-DD.md` |
| Sandbox | optional | always on (OS) | off by default; `off` / `non-main` / `all` |
| Command policy | `settings.json` allow/deny | `.rules` `prefix_rule` + approvals | `tools.exec.mode` (default `full`), executable allowlist |
| Plan mode | built in | `/plan` | none: standing order + plan file + worktree |
| MCP config | `.mcp.json`, `claude mcp add` | `[mcp_servers.<name>]`, `codex mcp add` | `mcp.servers` in `openclaw.json`, `openclaw mcp set` |
| Skills | `.claude/skills`, `/name` | `.agents/skills`, `$name` | workspace `skills/`, `extraDirs`, `$name` / `/name`, `requires` gating |
| Plugins | `/plugin install` | `codex plugin` | native plugins in the Gateway (`plugins install`) |
| Subagents | `.claude/agents/` | roles + `.codex/agents/*.toml` | `sessions_spawn`; Claude Code / Codex over ACP |
| Worktrees | `--worktree` | `/worktree`, `exec --worktree` | `openclaw worktrees create` (branch `openclaw/<name>`) |
| Hooks that block | `settings.json` hooks (exit 2) | `hooks.json` (exit 2), trusted per hash | plugin `before_tool_call` → `{ block: true }` |
| Scheduling | `/loop`, external cron | external cron / CI | `openclaw automations` (`--cron`, `--tz`, `--announce`) |
| Channels | none | none | Slack, Telegram, WhatsApp, Matrix… |
| GSD | supported | listed as a target; not tested | not native; through Claude Code over ACP |

## B. Gotchas checklist

1. A fresh install runs `exec` in **`full` mode, no prompts** (`exec-policy show`): set `ask` or `auto` before any channel or automation.
2. Allowlist entries match the **executable only**: an allowlisted `git` also allows `git push`. Use the `git-gate` plugin.
3. Internal hooks cannot block a tool call; only a plugin `before_tool_call` can.
4. Config changes apply after `openclaw gateway restart`.
5. Workspace files ride on every turn of every session: keep `AGENTS.md` and `MEMORY.md` short.
6. Files in workspace subfolders are not injected: rules belong in `AGENTS.md`, not in a side file.
7. A worktree session sees the repo's `AGENTS.md` only; `SOUL.md`, `USER.md` and `MEMORY.md` still come from the agent workspace.
8. The docs disagree on whether a worktree's own `skills/` loads: use `skills.load.extraDirs`.
9. A skill with a missing `requires` is invisible to the model: check `openclaw skills check` after moving machines.
10. A same-named skill in the workspace shadows the extra-dir copy.
11. Local plugin installs need `--force --accept-capabilities`; native plugins run with the Gateway's permissions, read them first.
12. `git-gate` covers OpenClaw's own tool calls, not the tools a harness runs over ACP: keep the harness's own gate.
13. `openclaw automations create` needs a running, authenticated Gateway; create jobs `--disabled` and run one supervised.
14. An automation announces; it never publishes. `$day end` stops at the push preview.
15. Node 22 warns about SQLite; use Node 24.16+ or 26.1+.
16. OpenClaw releases often (date-versioned, betas the same day): re-run `exec-policy show`, `skills check` and `plugins inspect` after every upgrade.

## C. Sources

Verified **2026-12-10, OpenClaw 2026.12.7** — re-check before reuse.

- OpenClaw documentation: <https://docs.openclaw.ai> (also in the repository's `docs/`; pages cited by path:
  `concepts/agent-workspace.md`, `concepts/system-prompt.md`, `concepts/memory.md`, `tools/permission-modes.md`,
  `tools/exec-approvals.md`, `tools/exec.md`, `tools/skills.md`, `tools/subagents.md`, `tools/acp-agents.md`,
  `cli/mcp.md`, `cli/approvals.md`, `automation/standing-orders.md`, `automation/hooks.md`,
  `plugins/hooks/tool-policy.md`)
- Source: <https://github.com/openclaw/openclaw> (commit `3c9e8534d`)
- npm: <https://www.npmjs.com/package/openclaw>
- Agent Client Protocol: <https://agentclientprotocol.com>
- Agent Skills spec: <https://agentskills.io>
- Research notes for this course: [`docs/research/OPENCLAW_FINDINGS_2026-12-10.md`](./docs/research/OPENCLAW_FINDINGS_2026-12-10.md)
