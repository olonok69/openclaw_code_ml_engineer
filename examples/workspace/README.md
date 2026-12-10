# The agent workspace and standing orders (§02, §03)

The workspace (`~/.openclaw/workspace` by default) is the agent's home and default working directory. It
is **not a sandbox** [docs]. OpenClaw injects these files into every session of the agent, cron runs and
channel sessions included:

| File | Holds | Methodology use |
|---|---|---|
| `AGENTS.md` | operating rules | **standing orders** (this folder's `AGENTS.md`) |
| `SOUL.md` | persona, tone, boundaries | tone only; never a rule |
| `USER.md` | who the human is | name, time zone, how to reach them |
| `IDENTITY.md` | the agent's name and look | — |
| `MEMORY.md` | curated long-term memory | recall; see [`../memory/`](../memory/) |
| `BOOTSTRAP.md` | first-run ritual, then deleted | — |
| `BOOT.md` | runs on Gateway start (`boot-md` hook) | optional: "read STATUS.md, say what is pending" |

Files in subfolders are **not** injected [docs]. Keep the rules in `AGENTS.md` and point to the rest.

## Two AGENTS.md files

- **Workspace `AGENTS.md`**: what the agent may do on its own, what needs a human, when to stop. Applies
  to everything the agent does.
- **Repo `AGENTS.md`**: how to work on that code (gates, tool order, pointers to the ledgers). OpenClaw
  adds it as project context when a session runs in a managed worktree of that repo [docs]; Codex started
  over ACP reads it too. Template: [`../../docs/ai-agents-code-methodology/openclaw/project-AGENTS.md.example`](../../docs/ai-agents-code-methodology/openclaw/project-AGENTS.md.example).

## Standing orders

A standing order is a program with four fields [docs: `automation/standing-orders.md`]:

1. **Authority**: what the agent may do alone.
2. **Trigger**: a schedule, an event or a human request.
3. **Approval gate**: what waits for a human.
4. **Escalation**: when to stop and ask.

[`AGENTS.md`](./AGENTS.md) in this folder is the course kit's version: start of day, ticket work, end of
day and the knowledge-graph refresh, each with the human owning push, PR, merge, deploy and messages.

```bash
WS=$(openclaw config get agents.defaults.workspace)
cp AGENTS.md "$WS/AGENTS.md"          # merge by hand if yours already has content
cp SOUL.md.example "$WS/SOUL.md"      # optional
```

Keep the workspace in a **private** git repository: it is the agent's memory and job description, and the
docs recommend it as backup. Secrets and config stay in `~/.openclaw/`, outside it.

## Size

These files ride on every turn of every session. Pointers, not copies: the ledgers live in
`data/changes/`, the procedures in skills.
