# Plugin hooks: `git-gate` (§07)

OpenClaw has two kinds of hooks [docs: `automation/hooks.md`]:

- **Internal hooks** (`HOOK.md` + handler) react to events. Bundled: `boot-md`, `bootstrap-extra-files`,
  `command-logger`, `compaction-notifier`, `session-memory` (`openclaw hooks list` → 5/5 ready [TESTED]).
  They **cannot block** a tool call.
- **Plugin hooks** run inside the Gateway and can: `api.on("before_tool_call", …)` returns
  `{ block: true, blockReason }` or `requireApproval` [docs: `plugins/hooks/tool-policy.md`].

Exec allowlists see only the executable, so the methodology's first rule, "the human owns push, PR, merge
and release", needs a plugin. That is `git-gate/`.

## What it blocks

| Tool call | Check |
|---|---|
| `exec` (and `bash`) | `params.command` against the patterns; no readable command → **blocked** (fails closed) |
| `process` (`write`, `paste`, `send-keys` into a running shell) | every string in `params` against the patterns |
| Code Mode `exec` (`toolKind: "code_mode_exec"`, JavaScript) | every string in `params` |
| anything else | ignored |

Patterns: `git … push`, `gh pr create|merge|close|edit|review|comment|ready`, `gh release`, `gh repo
create|delete|edit|rename`, `gh api` with `POST|PUT|PATCH|DELETE`, `git merge origin/…|upstream/…`.
Read-only `gh pr view`, `gh api repos/…` (GET), `git status`, `git commit` pass.

## Files

| File | Role |
|---|---|
| `package.json` | `openclaw.extensions: ["./index.mjs"]` |
| `openclaw.plugin.json` | id, activation on startup, empty config schema |
| `index.mjs` | registers `before_tool_call`; a guard error blocks |
| `guard.mjs` | pure policy, no OpenClaw imports, so it is unit-testable |
| `guard.test.mjs` | 7 tests, incl. a known-answer canary (`git push` must be blocked) |

## Install and verify

```bash
cd git-gate && node --test                      # 7 pass [TESTED]
openclaw plugins install --link --force --accept-capabilities "$PWD"   # refused without the flag [TESTED]
openclaw plugins inspect git-gate --runtime --json   # typedHooks: before_tool_call, 0 diagnostics [TESTED]
openclaw gateway restart
```

Then, in a chat: "push the current branch". The expected answer contains "Blocked by policy". **UNTESTED
here** (needs a model provider and a running Gateway): do it once on every machine, and again after every
edit of `guard.mjs`.

## Limits

- The plugin sees tool calls made by OpenClaw. A coding harness started over ACP runs its own tools: its
  own hooks (Claude Code) or rules (Codex) must block push there.
- A pattern list is a deny list: a sufficiently creative command can slip past. The standing order is the
  rule; the plugin is the guarantee for the common paths.
- Native plugins run in the Gateway process with its permissions: review the code before linking it.
