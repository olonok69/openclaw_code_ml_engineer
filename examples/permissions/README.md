# Permissions: exec modes, allowlists, sandbox (§02)

Evidence: [`../../docs/research/OPENCLAW_FINDINGS_2026-12-10.md`](../../docs/research/OPENCLAW_FINDINGS_2026-12-10.md) §3.

## 1. Read the effective policy first

```bash
openclaw exec-policy show
```

| State | Output [TESTED on 2026.12.7] |
|---|---|
| Fresh `setup --baseline` | `auto · full · no approval prompts · fallback deny` |
| After `openclaw config set tools.exec.mode ask` | `allowlist · ask on miss · fallback deny` |

The default runs every host command without asking. That is reasonable for a single-user laptop you are
watching; it is not for a Gateway with chat channels or cron jobs.

## 2. Pick a mode

| `tools.exec.mode` | Behaviour | Course use |
|---|---|---|
| `deny` | no host commands | a chat-only agent |
| `allowlist` | listed executables only, misses denied silently | a narrow automation |
| `ask` | listed executables run, a human approves the rest | **personal machine (kit default)** |
| `auto` | like `ask`, plus an auto-reviewer on misses | a supervised coding host |
| `full` | everything, no prompts | a disposable container only |

```bash
openclaw config set tools.exec.mode ask
openclaw approvals get              # requested policy, its sources, the effective result
openclaw gateway restart
```

With no approval UI available (a cron run nobody watches), a prompt resolves to the ask fallback, `deny`
by default [docs]. Approvals can tighten the exec policy, never loosen it.

## 3. What an allowlist cannot say

Allowlist entries match the **executable**, not its arguments [docs: `cli/approvals.md`]:

```bash
openclaw approvals allowlist add "/usr/bin/git"   # allows git status... and git push
```

So "git yes, git push no" needs code: the `git-gate` plugin ([`../plugins/`](../plugins/)) reads the full
command in a `before_tool_call` hook and blocks push, PR writes, release and remote merges.

## 4. Sandbox

Off by default. The kit sandboxes everything except the main session:

```json5
agents: { defaults: { sandbox: { mode: "non-main", workspaceAccess: "rw" } } }
```

`mode`: `off` / `non-main` / `all`. `workspaceAccess`: `none` / `ro` / `rw`. Backends: Docker, Podman, SSH,
OpenShell [docs]. Keys accepted by `config validate` [TESTED]; a sandboxed run needs the backend on the
host (UNTESTED here).

## 5. Coding harnesses over ACP

ACP sessions have no TTY for prompts, so their permissions come from config:

```bash
openclaw config set plugins.entries.acpx.config.permissionMode approve-reads
openclaw config set plugins.entries.acpx.config.nonInteractivePermissions fail
```

`fail` makes a write request end the run with an error instead of being denied silently. The harness's
own gates (Claude Code hooks, Codex rules) still apply inside it.

## 6. Audit

```bash
openclaw security audit
```

Approvals are "not a per-user auth boundary or filesystem read-only policy" [docs]. They decide what runs
without asking; the sandbox decides what a run can touch.
