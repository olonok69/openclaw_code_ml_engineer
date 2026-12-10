---
name: knowledge-capture
version: 2026-12-06.3
description: >-
  One-off capture of the durable knowledge this machine holds locally (agent memory, unpublished
  files, unpushed commits) into the shared record as one file per item under
  data/changes/knowledge/<owner>/. Run once per machine, after day start, when asked to "capture my
  knowledge" or on first adoption of the shared knowledge record.
metadata: {"openclaw": {"requires": {"bins": ["python3", "git"]}}}
---

# knowledge-capture — move what this machine knows into the shared record

After this one-off run, `day end` (step 1b) does the same thing daily for that day's work. The tool it
drives (`knowledge_capture.py`: `owner`, `machine`, `inventory`, `verify`, `validate`, `names-check`,
`names-scan`) is a stdlib Python tool that lives in the project's shared record; it is not shipped in
this course — the procedure is what transfers.

**The rule.** Agent memory holds only personal, in-flight working state. Anything durable — a lesson,
a constraint, a design decision, a convention — is written once into the shared record. Test: would a
different person, on a different machine, with a different agent, be worse off not knowing it? Yes →
item. Only matters to my current task → stays local.

## Step 0 — locate, and do a dry run first

```bash
REPO="$(git rev-parse --show-toplevel)"
KC="$REPO/data/changes/tools/knowledge_capture/knowledge_capture.py"
python3 "$KC" owner                       # who you write as (git user.email; KNOWLEDGE_OWNER overrides)
python3 "$KC" machine                     # <machine> in every file name below (file-name-safe form)
python3 "$KC" inventory --dry-run --tool openclaw
```

Read the per-kind counts aloud. If a kind you know you have reads 0, STOP and report it — that is a
bug in the inventory, not an empty machine. Then the full inventory (adds unpublished `data/` files
and unpushed commits; the sync dry run takes a few minutes):

```bash
python3 "$KC" inventory --tool openclaw
```

`openclaw-memory` rows are the workspace `MEMORY.md` and the daily notes under `memory/` (workspace:
`$OPENCLAW_WORKSPACE`, else `$OPENCLAW_STATE_DIR/workspace`, default `~/.openclaw/workspace`). This
scanner exists in the course copy of the tool; a project copy without it needs those rows added by hand.

`_capture/` holds an inventory (paths + sha256, never contents) and a report skeleton. It is **never
synced** — it names memory files and branches.

## Step 1 — classify every row of the report

| disposition | when | target column |
|---|---|---|
| `personal` | in-flight state, preferences, this machine's setup | empty |
| `already-shared` | the fact is already in a common file (ticket doc, STATUS, PLAYBOOK, SHARP_EDGES, CONVENTIONS, FOLLOWUPS) — check by searching, do not assume | that file's path |
| `promote` | durable, and not in any common file | the item file(s) you write, `;`-separated |
| `publish-needed` | not knowledge but unpublished work: a local-only `data/` file, an unpushed commit | empty — list them to the user at the end |

Classify by **content**, not by file name: a project memory's status lines are `personal`, but a
decision or constraint recorded only there is `promote`.

## Step 2 — write the items

One file per item: `data/changes/knowledge/<owner>/<YYYY-MM-DD>-<slug>.md`, front matter `type`
(lesson / constraint / decision / convention), `title`, `tickets`, `areas`, `domain`, `owner`,
`origin_tool`, `origin_source`, `created`, `status: raw`. `domain:` is a required list —
`[product]`, `[methodology]`, or `[product, methodology]` only when a reader of EACH would be worse off
without it; `validate` rejects an item without it. **No client names** — refer to documents by role.
Only ever create or edit files in your own owner folder (one writer per file is what makes a
last-writer-wins store safe).

Client names you meet that are not yet in the list: propose them to the user; approved ones go one per
line into a new `data/changes/sanitise-names.d/<YYYY-MM-DD>-<machine>.txt`.

## Step 3 — gates (all must pass)

```bash
K="$REPO/data/changes/knowledge/$(python3 "$KC" owner)"
python3 "$KC" verify "$K"/_capture/report-*-"$(date +%F)".md     # counts reconcile
python3 "$KC" validate "$K"
python3 "$KC" names-check "$K" --names "$REPO/data/changes/sanitise-names.d"
```

`verify` fails when a row has no disposition, a `promote`/`already-shared` row has no target, or the
counts do not add up. Fix the report; never edit `inventoried:` to make it pass.

## Step 4 — review with the user

Items grouped by type, one line each: title + domain + source. The user approves, edits or drops —
the domain included. Re-run Step 3 after any change. Also list the `publish-needed` rows — the user
decides whether to publish or push them.

## Step 5 — trim memory

OpenClaw memory is plain Markdown in the agent workspace. Once an item is published, the matching line
in `MEMORY.md` becomes a one-line pointer to the item (or goes), and a required rule moves to the
workspace `AGENTS.md`. Daily notes under `memory/` stay as they are: they are the agent's diary, not the
record. Ask before each change; back up `MEMORY.md` first. A Claude Code memory folder on the same machine
is trimmed as in the Claude Code kit.

## Step 6 — record the run and publish

Append one line to `data/changes/knowledge/<owner>/CAPTURES-<machine>.md` (one file per machine), then
publish with `day end`. Its preview must list the items and `CAPTURES-<machine>.md`, and **no**
`_capture/` path — if one appears, STOP: the sync scripts on this machine are out of date.

## Hard rules

1. Never publish without the user's review of every item.
2. Never write into another owner's folder, nor edit a name-list file carrying another machine's name.
3. The publish is the user's `day end`, not a side effect of this skill.
