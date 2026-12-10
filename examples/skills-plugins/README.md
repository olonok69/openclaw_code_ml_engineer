# Skills and plugins in OpenClaw (§05)

OpenClaw reads the AgentSkills `SKILL.md` format: `name` and `description` are required, unknown keys are
tolerated (our `version:` line included) [docs; TESTED]. Evidence:
[`../../docs/research/OPENCLAW_FINDINGS_2026-12-10.md`](../../docs/research/OPENCLAW_FINDINGS_2026-12-10.md) §4.

## Where OpenClaw looks (highest precedence first)

| Where | Scope |
|---|---|
| `<workspace>/skills/` | this agent |
| `<workspace>/.agents/skills/` | this agent |
| `~/.agents/skills/` | you, every agent (shared with Codex) |
| `<state-dir>/skills/` | every agent on this Gateway (managed) |
| workshop skills | one agent, learned |
| bundled | shipped (26 eligible on a bare install, 34 need setup [TESTED]) |
| `skills.load.extraDirs` + plugin skills | folders you name, e.g. a repo's `skills/` |

The course points `extraDirs` at this repo's `../../skills/` and at the kit's skills. A same-named skill
higher up shadows the extra-dir copy; `openclaw skills check` logs it [TESTED].

```bash
openclaw config set skills.load.extraDirs '["/abs/path/openclaw_code_ml_engineer/skills"]' --strict-json
openclaw skills check          # audit, audit-python, deploy-staging, kg → "Ready and visible to model" [TESTED]
openclaw skills info audit-python
```

## Invoke

`$name` in a message (up to eight per message), or `/name` when the skill is user-invocable (the default).
The model also picks a skill when the request matches its description. `disable-model-invocation: true`
makes a skill explicit-only.

## Gating: a skill says what it needs

```yaml
metadata: {"openclaw": {"requires": {"bins": ["npm", "curl"]}}}
```

`requires` takes `bins`, `anyBins`, `env`, `config`; also `os` and `always`. A skill whose requirement is
missing shows under "Missing requirements" and is **not visible to the model** [TESTED]. Every course and
kit skill carries one, so a machine without `python3` or `uv` does not offer a skill that cannot run.

## The skills in this repo (`../../skills/`)

| Skill | Course section | What it does | Requires |
|---|---|---|---|
| `audit` | 05 demo | npm audit of `ex_npm/`, tests after the fix | `npm` |
| `audit-python` | 05 demo | pip-audit of `ex_app/`, smoke after | `python3` or `python` |
| `deploy-staging` | 05 demo | Test → build → **ask** → deploy `ex_staging/` | `npm`, `curl` |
| `kg` | Part 3 | Query the ticket graph | `python3` |

## The methodology skills (kit, `docs/ai-agents-code-methodology/openclaw/skills/`)

| Skill | Course section | What it does |
|---|---|---|
| `kg`, `kg-refresh` | Part 3 | Query / rebuild the ticket graph; `kg-refresh` spawns sub-agents for extraction (UNTESTED with graphify) |
| `day` | 11 | Start/end routine for the shared record (guard v2, kit check, knowledge items) |
| `sanitise-diff`, `methodology-plan` | 08 | Mechanical gate on added lines; the planning template |
| `atlassian`, `evidence`, `preview` | 09 | Read-only tracker/wiki, run evidence, the real preview page |
| `knowledge-capture` | 11 | One-off capture of local knowledge into items (`--tool openclaw` lists the workspace memory) |

## Install from elsewhere

`openclaw skills install` takes a ClawHub name, a `git:` URL or a local path [docs]. Read a third-party
skill before installing it: a skill is instructions the agent will follow, with the agent's permissions.

## Plugins

Native plugins run inside the Gateway and can add tools, channels, skills and hooks. The course ships one,
`git-gate` ([`../plugins/`](../plugins/)), which blocks external git and PR actions. Local installs need
`--force --accept-capabilities` [TESTED].
