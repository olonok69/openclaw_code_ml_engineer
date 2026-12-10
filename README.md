# OpenClaw — A course in three parts (deck + guides)

> **Versión en español:** [`README_ES.md`](./README_ES.md) · [`GUIA_PRESENTACION.md`](./GUIA_PRESENTACION.md) ·
> [`GUIA_TECNICA.md`](./GUIA_TECNICA.md) · [`DEMO_RUNBOOK_ES.md`](./DEMO_RUNBOOK_ES.md). The deck is English only.

> **The OpenClaw volume of a course series, and the last one.** Same course, same method, different tool:
>
> | Volume | Tool | Folder |
> |---|---|---|
> | 1 | Claude Code | [`../claude_code_ml_engineer`](https://github.com/olonok69/claude_code_ml_engineer/blob/master/README_EN.md) |
> | 2 | Cursor | [`../cursor_code_ml_engineer`](https://github.com/olonok69/cursor_code_ml_engineer/blob/main/README_EN.md) |
> | 3 | Pi | [`../pi_code_ml_engineer`](https://github.com/olonok69/pi_code_ml_engineer/blob/main/README.md) |
> | 4 | GitHub Copilot | [`../copilot_code_ml_engineer`](https://github.com/olonok69/copilot_code_ml_engineer/blob/main/README.md) |
> | 5 | Codex CLI | [`../codex_code_ml_engineer`](https://github.com/olonok69/codex_code_ml_engineer/blob/main/README.md) |
> | 6 | **OpenClaw** | this repo |
>
> Links to sibling volumes assume the folders sit side by side.

Material for a **course/workshop** on **OpenClaw**, the open-source, self-hosted agent Gateway (npm package
`openclaw`, source `github.com/openclaw/openclaw`). A single presentation (`.pptx`) with **three distinct parts**, two
written guides, a demo runbook and real, runnable examples. Aimed at **developers**. Every OpenClaw claim was checked
against **OpenClaw 2026.12.7 on 10 December 2026** and is traceable to
[`docs/research/OPENCLAW_FINDINGS_2026-12-10.md`](./docs/research/OPENCLAW_FINDINGS_2026-12-10.md).

Why OpenClaw closes the series: the first five volumes adapt the methodology to a **coding session** that a person
opens and watches. OpenClaw is an always-on agent that lives on chat channels, runs on a schedule and can start Claude
Code or Codex in a worktree by itself. The question changes from "how do I keep this session disciplined?" to "what may
this agent do when nobody is watching?". The answer is the same methodology, written as **standing orders**.

- **Part 1 — OpenClaw:** install and the Gateway (channels, Control UI, TUI, `openclaw agent`, `agent exec`) · why an
  orchestrator changes the question · the **workspace** (`AGENTS.md`, `SOUL.md`, `USER.md`, `MEMORY.md`) and memory ·
  **permissions** (`tools.exec.mode`, default `full` [TESTED]; allowlists match the executable only; sandbox) ·
  **standing orders** · sessions and context · the plan gate without a plan mode (plan file + managed worktree) · MCP
  (`openclaw mcp set`) · skills with gating (`metadata.openclaw.requires`) and plugins · sub-agents, **Claude Code and
  Codex over ACP**, managed worktrees · the **`git-gate` plugin hook** (`before_tool_call`) · automations.
- **Part 2 — The methodology (tool-agnostic):** the real 11-stage workflow with gates · tool prevalence (CodeGraph,
  Serena, oracles) · the five-check outbound gate · the transfer — **from Claude Code to OpenClaw**
  ([`OPENCLAW_ADAPTATION.md`](./docs/ai-agents-code-methodology/OPENCLAW_ADAPTATION.md) + a ready-to-copy
  [`openclaw/`](./docs/ai-agents-code-methodology/openclaw/) surface) · machine sync **and the shared engineering
  record over S3**.
- **Part 3 — The ticket knowledge graph:** the same case built with **graphify** — corpus with manifest, `kg-refresh`
  pipeline, zero-LLM `kg` query, the real graph (507 nodes · 35 communities, pseudonymised). The `kg` skill is Ready in
  OpenClaw [TESTED]; `kg-refresh` spawns sub-agents in its extraction step (UNTESTED with graphify).

## Contents

| File | What it is |
|---|---|
| [`SPEAKER_GUIDE.md`](./SPEAKER_GUIDE.md) · ES [`GUIA_PRESENTACION.md`](./GUIA_PRESENTACION.md) | Speaker guide: narrative per slide, closing lines and links to the code. |
| [`TECHNICAL_GUIDE.md`](./TECHNICAL_GUIDE.md) · ES [`GUIA_TECNICA.md`](./GUIA_TECNICA.md) | Copy-paste implementation reference, sections 1–16 + the **Claude Code → Codex → OpenClaw** equivalence table. |
| [`DEMO_RUNBOOK.md`](./DEMO_RUNBOOK.md) · ES [`DEMO_RUNBOOK_ES.md`](./DEMO_RUNBOOK_ES.md) | Live-demo cheatsheet: preflight, command per slide, timings, common failures. |
| [`presentation/OpenClaw_Presentation.pptx`](./presentation/) | The deck (16:9, 37 slides), same visual system as the sibling decks. |
| [`presentation/build_pptx_openclaw.py`](./presentation/build_pptx_openclaw.py) | Generator for the deck (regenerable). |
| [`AGENTS.md`](./AGENTS.md) + [`skills/`](./skills/) | This repo's project orientation (seen by worktree sessions) and its live skills. |
| [`examples/`](./examples/) | Real artifacts adapted for OpenClaw, grouped by course section. |
| [`docs/`](./docs/) | **Reference**: the methodology pack (with the OpenClaw adaptation), the knowledge graph, sync runbooks, and the research notes. |

The English files use plain names and the four main documents have Spanish copies, as in the Pi, Copilot and Codex
volumes. The deck and the `examples/` / `docs/` material are English only.

## Examples (by course section)

**Part 1:**
- [`examples/setup/`](./examples/setup/) — install, an isolated profile, the surfaces, config basics (§01).
- [`examples/workspace/`](./examples/workspace/) — the workspace bootstrap files and the course's **standing orders**
  (`AGENTS.md`) (§02–03).
- [`examples/memory/`](./examples/memory/) — `MEMORY.md`, daily notes, and what every turn carries (§02–03).
- [`examples/permissions/`](./examples/permissions/) — exec modes, allowlists, sandbox, ACPX permissions (§02).
- [`examples/mcp/`](./examples/mcp/) — `openclaw mcp set` for CodeGraph, Serena, Context7, Playwright (§04).
- [`examples/skills-plugins/`](./examples/skills-plugins/) — skill precedence, `$name`, gating with
  `metadata.openclaw.requires`, the methodology skills; their tools are in
  [`examples/methodology/tools/`](./examples/methodology/tools/) (§05).
  **Live in this repo:** [`skills/`](./skills/) (`audit`, `audit-python`, `deploy-staging`, `kg`).
  **Demo targets:** [`ex_npm/`](./ex_npm/) (`$audit`) · [`ex_app/`](./ex_app/) (`$audit-python`) ·
  [`ex_staging/`](./ex_staging/) (`$deploy-staging`).
- [`examples/delegation/`](./examples/delegation/) — sub-agents, Claude Code / Codex over ACP, managed worktrees (§06).
- [`examples/plugins/`](./examples/plugins/) — the `git-gate` plugin (`before_tool_call`) and its 7 tests (§07).
- [`examples/automation/`](./examples/automation/) — `day-start` / `day-end` automations, `openclaw agent exec` (§07).

**Part 2:**
- [`examples/methodology/`](./examples/methodology/) — the 11-stage flow, one end-to-end example, tool prevalence, the
  five-check outbound gate, the ops runbook (machine sync → shared record), the flow diagram; plus the real `tools/`
  (atlassian, evidence, knowledge_capture with an OpenClaw memory scanner) and `s3-sync/` scripts (overwrite guard v2)
  (§08, §11).
- [`examples/gsd/`](./examples/gsd/) · [`examples/codegraph/`](./examples/codegraph/) ·
  [`examples/serena/`](./examples/serena/) — the method's tools in OpenClaw (§09).
- [`docs/ai-agents-code-methodology/`](./docs/ai-agents-code-methodology/) — the portable starter kit:
  [`OPENCLAW_ADAPTATION.md`](./docs/ai-agents-code-methodology/OPENCLAW_ADAPTATION.md) +
  [`openclaw/`](./docs/ai-agents-code-methodology/openclaw/) (workspace standing orders, project `AGENTS.md`,
  `openclaw.json5.example`, the `git-gate` plugin, nine skills), the test-integrity gate in `scripts/`. The Codex, Pi,
  Cursor and Copilot adaptations ship in the same pack (§10).
- **Methodology revision: 2026-12-06.3** — [`METHODOLOGY_REVISION.md`](./docs/ai-agents-code-methodology/METHODOLOGY_REVISION.md).
- [`docs/synchro/`](./docs/synchro/) — sync runbooks: `machine-sync/`, `laptop-to-main/`, and `s3-sync/` (§11).

**Part 3:**
- [`docs/knowledge-graph/`](./docs/knowledge-graph/) — design, scripts (`kg_query.sh`, `kg_refresh.sh`,
  `build_manifest.py`, `stage_corpus.py`), tests, manifest and the real output (`output/graph.html` +
  `GRAPH_REPORT.md`) (§12).
- [`docs/KNOWLEDGE_GRAPH.md`](./docs/KNOWLEDGE_GRAPH.md) — narrative summary.
- [`presentation/kg_graph.png`](./presentation/) — the graph capture used in the deck.

## Regenerating the deck and diagrams

```bash
uv run --with python-pptx --with pillow python presentation/build_pptx_openclaw.py   # -> presentation/OpenClaw_Presentation.pptx
uv run --with pillow python examples/methodology/render_flow.py                      # -> examples/methodology/flow.png
uv run --with playwright python presentation/capture_kg_graph.py                     # -> presentation/kg_graph.png
```

## Verifying the OpenClaw surface without a model call

```bash
openclaw --profile course setup --baseline
openclaw --profile course exec-policy show                        # fresh install: full, no prompts
openclaw --profile course config set tools.exec.mode ask
openclaw --profile course config set skills.load.extraDirs "[\"$PWD/skills\"]" --strict-json
openclaw --profile course skills check                            # the four course skills: Ready
(cd examples/plugins/git-gate && node --test)                     # 7 pass
python3 -m pytest -q examples/methodology/tools/knowledge_capture # incl. the OpenClaw memory scanner
```

## Technology documentation

| Technology | Role in the course | Documentation |
|---|---|---|
| **OpenClaw** | The tool (Part 1) | <https://docs.openclaw.ai> · [source](https://github.com/openclaw/openclaw) · [npm](https://www.npmjs.com/package/openclaw) |
| **ACP** | How OpenClaw drives Claude Code and Codex (§06) | <https://agentclientprotocol.com> |
| **Agent Skills** | Skill format OpenClaw implements (§05) | <https://agentskills.io> |
| **MCP** | The connection standard (§04) | <https://modelcontextprotocol.io> |
| **CodeGraph** | The code graph (§09) | <https://colbymchenry.github.io/codegraph/> · [repo](https://github.com/colbymchenry/codegraph) |
| **Serena** | Semantic LSP navigation (§09) | <https://github.com/oraios/serena> |
| **GSD** | The productised method (§09) | <https://github.com/tomascortereal/claude-code-setup> |
| **graphify** | The ticket knowledge graph (Part 3) | <https://graphify.net> · [repo](https://github.com/Graphify-Labs/graphify) |
| **Playwright MCP** | Contract verification (§09) | <https://github.com/microsoft/playwright-mcp> |
| **Context7** | Up-to-date library docs (§09) | <https://context7.com> |

## Sources

OpenClaw docs <https://docs.openclaw.ai> (also shipped in the repository's `docs/`), source
<https://github.com/openclaw/openclaw> (commit `3c9e8534d`), npm <https://www.npmjs.com/package/openclaw> — **verified
2026-12-10, OpenClaw 2026.12.7. OpenClaw ships date-versioned releases, with betas on the same day; re-check before
reuse.** Markers used throughout: **[TESTED]** (run locally without a model call and without a running Gateway),
**[docs]**, **[source]**, **UNTESTED** (needs a model provider, a running Gateway or a channel), **NOT DOCUMENTED**.
Full notes: [`docs/research/OPENCLAW_FINDINGS_2026-12-10.md`](./docs/research/OPENCLAW_FINDINGS_2026-12-10.md).

> Examples derived from a real professional project are **sanitised**: ticket keys are pseudonymised (`TKT-1xx`),
> client names replaced (`ClientX`), no account IDs, bucket names, emails or secrets.
