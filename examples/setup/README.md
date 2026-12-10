# Install and first setup (§01)

Verified on OpenClaw 2026.12.7 (npm `openclaw`), 2026-12-10. Evidence:
[`../../docs/research/OPENCLAW_FINDINGS_2026-12-10.md`](../../docs/research/OPENCLAW_FINDINGS_2026-12-10.md) §1.

## Install

```bash
node --version                 # 24.16+ or 26.1+; Node 22 runs with a SQLite warning [TESTED]
npm i -g openclaw
openclaw --version             # OpenClaw 2026.12.7 (717efdc)
```

## A safe first run: an isolated profile

`--profile <name>` (or `--dev`) keeps config, workspace and sessions in `~/.openclaw-<name>`, so the course
demos never touch your real agent. `OPENCLAW_STATE_DIR` does the same for scripts.

```bash
openclaw --profile course setup --baseline     # config, workspace and session folders [TESTED]
openclaw --profile course config validate      # "Config valid" [TESTED]
openclaw --profile course exec-policy show     # read this before anything else
```

On a fresh baseline `exec-policy show` prints **"auto · full · no approval prompts · fallback deny"**:
host commands run without asking. Fix it before connecting a channel ([`../permissions/`](../permissions/)).

`openclaw onboard` is the guided alternative (model provider, channels, daemon). It needs credentials and
was not run here.

## The surfaces

| Surface | Command | For |
|---|---|---|
| Control UI | `openclaw dashboard` | you, in a browser |
| Terminal | `openclaw tui`, `openclaw chat` | you, in a terminal |
| One turn | `openclaw agent --message "…"` (`--local` runs embedded) | scripts |
| CI | `openclaw agent exec` | pipelines; still injects `AGENTS.md` |
| Channels | Slack, Telegram, WhatsApp, Matrix… | other people |
| Scheduler | `openclaw automations` | time ([`../automation/`](../automation/)) |

## Coming from another agent

`openclaw migrate <provider>` imports state from another agent system; the Control UI imports Claude Code
and Codex memory into `memory/imports/` [docs]. Imported memory is recall, not rules: move any rule you
find there into the workspace `AGENTS.md`.

## Config basics

```bash
openclaw config get agents.defaults.workspace
openclaw config set tools.exec.mode ask
openclaw config validate
openclaw gateway restart        # config changes apply on restart
openclaw security audit         # foot-gun check after every change
```
