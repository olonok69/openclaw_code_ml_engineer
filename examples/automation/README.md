# Automations and CI (§07)

Standing orders say what the agent should do; automations make it happen on time.

Evidence: [`../../docs/research/OPENCLAW_FINDINGS_2026-12-10.md`](../../docs/research/OPENCLAW_FINDINGS_2026-12-10.md) §7.

## The scheduler

`openclaw automations` (alias `openclaw cron`) creates jobs that run an agent turn or a command
[TESTED: help]. Creating a job talks to the Gateway, so it needs a running, authenticated Gateway (the
offline attempt here failed with "requires credentials" [TESTED]).

[`automations.sh`](./automations.sh) creates the two methodology jobs:

| Job | When | What | Gate |
|---|---|---|---|
| `day-start` | weekdays 08:30 Europe/Madrid | `$day start`, briefing announced to your channel | stops on unpublished work or a pull error |
| `day-end` | weekdays 18:00 Europe/Madrid | `$day end` up to the push preview | the publish waits for the human's OK |

Useful flags: `--session isolated` (a clean session per run; sandboxed under `non-main`), `--announce`
(deliver the final text to a channel), `--light-context` (cheaper bootstrap), `--active-hours-start/end`,
`--disabled` (create it off, enable after a dry look), `--model` (a cheaper model for routine runs).

```bash
openclaw automations list
openclaw automations run <id>    # one supervised run now (debug)
openclaw automations enable <id>
openclaw automations runs        # history of runs
```

## The rule for unattended runs

An automation **announces**; it never publishes, pushes, opens a PR or messages a stakeholder. The
standing orders say so, the `git-gate` plugin enforces the git part, and `$day end` stops at the push
preview. A run that needs a decision ends with a question in the channel, not with an action.

## CI: `openclaw agent exec`

`openclaw agent exec` is the ephemeral entry point for scripts and pipelines. It skips creating workspace
bootstrap files but still injects an existing `AGENTS.md`, standing orders included [docs]. In CI, give it
no credentials that can push; let a human-owned step decide what to post.
