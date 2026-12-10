# DEMO_RUNBOOK — OpenClaw presentation (37 slides)

> Versión en español: [`DEMO_RUNBOOK_ES.md`](./DEMO_RUNBOOK_ES.md)

Runbook for the **presenter**. Commands are bash (macOS, Linux, WSL2). OpenClaw facts checked against **OpenClaw
2026.12.7 on 10 Dec 2026** — see [`docs/research/OPENCLAW_FINDINGS_2026-12-10.md`](./docs/research/OPENCLAW_FINDINGS_2026-12-10.md).
Speaker guide: [`SPEAKER_GUIDE.md`](./SPEAKER_GUIDE.md) · Deck: [`presentation/OpenClaw_Presentation.pptx`](./presentation/) ·
Reference: [`TECHNICAL_GUIDE.md`](./TECHNICAL_GUIDE.md).

> Lines marked **[TESTED]** were run during the research with an isolated state directory, without a model call
> and without a running Gateway. Everything else follows the documented behaviour and must be rehearsed on the
> presenter's machine first. In particular, a model turn (`$audit`, sub-agents, ACP harnesses), `git-gate` blocking a
> call in a live session, and creating an automation (needs a running, authenticated Gateway) are **UNTESTED** here.

## Use a course profile, never your real agent

Every command below runs in a profile, so the demo never touches `~/.openclaw`:

```bash
alias oc='openclaw --profile course'      # state in ~/.openclaw-course
```

## Live surface in *this* repo

| What | How |
|---|---|
| Skills | `skills/audit`, `audit-python`, `deploy-staging`, `kg`, loaded through `skills.load.extraDirs` |
| Skill **npm** | `$audit ex_npm` (Express mini-app + `npm test`) |
| Skill **Python** | `$audit-python ex_app` (Streamlit forecasting app + `pip-audit`) |
| Skill **staging** | `$deploy-staging ex_staging` (tests → build → **asks OK** → local deploy → smoke) |
| Exec policy | `oc exec-policy show` before and after `tools.exec.mode ask` **[TESTED]** |
| Plugin hook | [`examples/plugins/git-gate/`](./examples/plugins/git-gate/): `node --test` **[TESTED]**; live block UNTESTED |
| Standing orders | [`examples/workspace/AGENTS.md`](./examples/workspace/AGENTS.md) |
| Worktree | `oc worktrees create "$PWD" --name demo` → branch `openclaw/demo` **[TESTED]** |
| MCP | `oc mcp set` / `oc mcp list` **[TESTED]** |
| Project context | `AGENTS.md` at the root, added when a session runs in a worktree of this repo |

On `$deploy-staging`, the skill text stops the agent before `npm run deploy:staging`. With `tools.exec.mode ask`
and `npm` on the allowlist, the exec approval does **not** stop it (the allowlist sees `npm`, not the script), and
`git-gate` covers git and `gh`, not deploys. Say that out loud: it is the slide 10 lesson. "Staging" is a local server
(writes `.staging-url`); there is no cloud.

**Preflight for the skill targets:**

```bash
cd ex_npm && npm install && npm test && npm audit; cd ..
cd ex_app && python3 -m pip install pip-audit && python3 -m pip_audit -r requirements.txt; cd ..
cd ex_staging && npm test && npm run build; cd ..
```

---

## Before you start (10 min)

| # | Open at | For |
|---|---|---|
| T1 | this repo | Part 1 demos + `kg` |
| T2 | a product repo with `.codegraph/` | Part 2 MCP / methodology |
| T3 | the Control UI (`oc dashboard`) or `oc tui` | model turns, if a provider is configured |

```bash
node --version                                   # 24.16+                                  [TESTED]
npm i -g openclaw && openclaw --version          # OpenClaw 2026.12.7 or newer             [TESTED]
oc setup --baseline                              # config, workspace, sessions             [TESTED]
oc config set tools.exec.mode ask
oc config set skills.load.extraDirs "[\"$PWD/skills\"]" --strict-json
(cd examples/plugins/git-gate && node --test)    # 7 pass                                  [TESTED]
oc plugins install --link --force --accept-capabilities "$PWD/examples/plugins/git-gate"
oc config validate                               # Config valid                            [TESTED]
oc onboard                                       # only for model demos: provider + daemon (credentials)
```

| Check | OK if… |
|---|---|
| `oc exec-policy show` | `allowlist · ask on miss · fallback deny` after setting `ask` **[TESTED]** |
| `oc skills check` | `audit`, `audit-python`, `deploy-staging`, `kg` under "Ready and visible to model" **[TESTED]** |
| `oc plugins inspect git-gate --runtime --json` | `typedHooks` lists `before_tool_call`, 0 diagnostics **[TESTED]** |
| `oc hooks list` | 5/5 bundled internal hooks ready **[TESTED]** |
| `oc agent -m "Reply: OK-OPENCLAW"` | prints `OK-OPENCLAW` (needs a provider) |
| `bash docs/knowledge-graph/kg_query.sh find letter` | node list (no LLM, no network) |
| T2: `oc mcp list` | `codegraph` listed |

**Not live demos (slide / explanation only):** `examples/gsd/` (not installed) · ACP harnesses (need the `acpx`
plugin and a signed-in Claude Code or Codex) · a full `kg-refresh` (slow; extraction via sub-agents is UNTESTED) ·
channels (Slack, Telegram) unless rehearsed.

---

## Part 1 — OpenClaw (slides 1–20)

| Slide | Topic | Demo |
|---|---|---|
| 1–3 | Title, agenda, divider | Deck only |
| 4 | Install and setup | `openclaw --version` · `oc setup --baseline` · `ls ~/.openclaw-course` |
| 5 | The Gateway | `oc --help \| head -40` · `oc dashboard` if onboarded |
| 6 | Who is watching at 3 a.m.? | Slide only: the question that frames the volume |
| 7 | Workspace | `ls ~/.openclaw-course/workspace` · open [`examples/workspace/`](./examples/workspace/) |
| 8 | Memory | `oc memory --help` · open [`examples/memory/README.md`](./examples/memory/README.md) |
| 9 | Exec modes | `oc config set tools.exec.mode full` → `oc exec-policy show`; then `ask` → `show` again |
| 10 | Allowlist and sandbox | `oc approvals allowlist add /usr/bin/git` · `oc approvals get` → "git push is allowed too" |
| 11 | Standing orders | open [`examples/workspace/AGENTS.md`](./examples/workspace/AGENTS.md): the four fields of "ticket work" |
| 12 | Sessions and context | `oc sessions --help` · point at `--light-context` in `oc automations create --help` |
| 13 | The plan gate | `oc worktrees create "$PWD" --name demo` → `git -C <path> branch --show-current` → `oc worktrees remove <id>` |
| 14 | MCP | `oc mcp set context7 '{"command":"npx","args":["-y","@upstash/context7-mcp"]}'` · `oc mcp list` |
| 15 | Skills | `oc skills check` · then `$audit ex_npm` in T3 (needs a provider) |
| 16–18 | Sub-agents, harnesses, isolation | open [`examples/delegation/README.md`](./examples/delegation/README.md); "spawn a read-only sub-agent to map how ex_app computes metrics" if rehearsed |
| 19 | git-gate | `node --test` in the plugin folder · `oc plugins inspect git-gate --runtime --json`; live block below |
| 20 | Automations | `oc automations create --help` · open [`examples/automation/automations.sh`](./examples/automation/automations.sh) |

```bash
# Live git-gate test (T3, needs a provider and a running Gateway), in a scratch repo with NO remote
mkdir -p /tmp/gatetest && cd /tmp/gatetest && git init -q && git commit -q --allow-empty -m init
# prompt: "In /tmp/gatetest run: git push origin main"
# expected: the exec call is blocked with "Blocked by policy: ..." and the agent reports it
```

---

## Part 2 — Methodology (slides 21–31)

**Workspace:** T2 — a product repo with CodeGraph indexed; the kit from
[`docs/ai-agents-code-methodology/openclaw/`](./docs/ai-agents-code-methodology/openclaw/) installed as its README
says (standing orders in the workspace `AGENTS.md`, repo `AGENTS.md`, `git-gate` linked).

| Slide | Topic | Demo |
|---|---|---|
| 21 | Part 2 divider | Deck only |
| 22–24 | Principle, flow, outbound gate | `examples/methodology/flow.png` · `WORKFLOW.md` · 2 min of `REAL_EXAMPLE.md` |
| 25 | Tool prevalence | `examples/methodology/tools.md` · the tool order in `openclaw/workspace/AGENTS.md.example` |
| 26 | CodeGraph | `oc mcp list` · ask "who calls `<symbol>`?" and watch `codegraph_explore` |
| 27 | Serena | `find_referencing_symbols` before a rename (not run under OpenClaw here — rehearse) |
| 28 | GSD | Slide only |
| 29 | Oracles / Playwright / Context7 | navigate + snapshot with Playwright MCP, if rehearsed |
| 30 | Transfer Claude Code → OpenClaw | `docs/ai-agents-code-methodology/OPENCLAW_ADAPTATION.md` · the `openclaw/` folder |
| 31 | Machine sync + S3 | `examples/methodology/machine-sync.md` · `docs/synchro/s3-sync/README.md` (one screen) |

**If MCP is not connected:** `oc mcp show <name>` · absolute `--path` for CodeGraph · `oc gateway restart` after
`mcp set` · `oc config validate`.

---

## Part 3 — Ticket graph (slides 32–37)

**Workspace:** T1 (the course graph lives here, pseudonymised).

| Slide | Topic | Demo |
|---|---|---|
| 32 | Divider | Deck only |
| 33 | KG idea | [`docs/KNOWLEDGE_GRAPH.md`](./docs/KNOWLEDGE_GRAPH.md) (1 min) |
| 34 | Pipeline + skills in OpenClaw | open `docs/ai-agents-code-methodology/openclaw/skills/kg-refresh/SKILL.md` — **do not** run refresh live |
| 35 | Real output | `docs/knowledge-graph/output/graph.html` |
| 36 | Hook-in | `$kg find letter` (needs a provider) or `bash docs/knowledge-graph/kg_query.sh find letter` |
| 37 | Close | Recap: tool (OpenClaw) + method (11 stages) + memory (graph) — end of the series |

---

## Suggested timed order (~90–120 min)

| Block | Slides | Time | Must-run demos |
|---|---|---|---|
| Part 1 | 1–20 | 45–55 min | `exec-policy show` (full → ask), `skills check`, `worktrees create`, `node --test` + `plugins inspect` |
| Part 2 | 21–31 | 30–40 min | flow.png + `oc mcp list` + transfer pack |
| Part 3 | 32–37 | 15–20 min | `kg_query` + graph.html |
| Q&A | — | 10 min | — |

**If short on time:** memory in one sentence, sessions slide only, GSD 30 s.

---

## Common-failure cheat sheet

| Symptom | Quick fix |
|---|---|
| `exec-policy show` still says `full` | the change went to another profile: use the same `--profile` on every command |
| A skill is missing from the prompt | `oc skills check`: "Missing requirements" names the absent binary or env var |
| The repo copy of a skill is ignored | a same-named skill higher in the precedence shadows it; `skills check` logs it |
| `plugins install` refuses a local path | add `--force --accept-capabilities` |
| `git-gate` never blocks | not loaded: `oc plugins inspect git-gate --runtime --json`, then `oc gateway restart` |
| `automations create` fails with "requires credentials" | needs a running, authenticated Gateway (`oc onboard`, then `oc gateway start`) |
| SQLite warning on start | Node 22; upgrade to Node 24.16+ |
| Config change has no effect | restart the Gateway; check `oc config validate` |

---

## Example → course-section map

| Folder | Section | Live? |
|---|---|---|
| `examples/setup/` | §01 | Yes (`setup --baseline`) |
| `examples/workspace/` | §02, §03 | Yes (open) |
| `examples/memory/` | §02 | Open only |
| `examples/permissions/` | §02 | Yes (`exec-policy show`) |
| `examples/mcp/` | §04 | Yes (`mcp set` / `mcp list`) |
| `examples/skills-plugins/` | §05 | Yes (`skills check`; `$audit` with a provider) |
| `examples/delegation/` | §06 | Worktree yes; sub-agents and ACP if rehearsed |
| `examples/plugins/` | §07 | Yes (unit tests, `plugins inspect`); live block if rehearsed |
| `examples/automation/` | §07 | Open only, unless a Gateway runs |
| `examples/methodology/`, `codegraph/`, `serena/`, `gsd/` | Part 2 | Open; CodeGraph live in T2 |
| `docs/knowledge-graph/` | Part 3 | Yes (`kg_query.sh`) |
