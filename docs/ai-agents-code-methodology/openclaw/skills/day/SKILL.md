---
name: day
description: Start-of-day and end-of-day routine for the shared ticket record — role-aware pull, orientation briefing, end-of-day push, KG refresh request, and publisher-baton handover for travel. Use at the START of any working session on the repo that owns the shared record, at the END before stopping, and whenever asked "who has pulled/pushed recently" or "hand the publisher role to another machine".
trigger: $day
version: 2026-12-06.3
metadata: {"openclaw": {"requires": {"bins": ["bash", "git"]}}}
---

# $day

Packages the two moments the shared record depends on and that are otherwise forgotten:
**prepare the machine at the start**, **publish the work at the end**. Role-aware — a
contributor and the publisher do different things, and the machine states which it is.

```
$day start     # pull the team's latest, then a short orientation briefing
$day end       # publish today's work, and flag the KG if the corpus moved
$day status    # who pulled/pushed recently, across machines; who holds the KG baton
$day baton     # hand the publisher role to another machine (travel, leave, handover)
```

Default with no argument: `start` if no `pull --go` was recorded for this machine today,
otherwise `status`.

> **Why this is a skill and not just a doc.** The rule "pull at the start, push at the
> end" sat in `OPERATIONS.md` for months and was not being followed on the publisher
> machine — nothing recorded a sync, so nothing could show the drift. Documentation
> cannot enforce a habit; a callable routine can. Read this for the **shape**, not the
> commands: every dangerous step answers a question first, and where the answer is
> ambiguous it **stops and asks**.

Everything below runs on **macOS, Linux and WSL** — plain `bash`, no PowerShell.
Course copy of the scripts: `ejemplos/metodologia/s3-sync/` (start from
`config.env.example` — **never** ship a real `config.env`). Steps marked *(project tool)*
call a tool that lives in the project's own shared record and is not shipped in this course;
skip them where the project has no such tool.

---

## Step 1 — locate the repo and read this machine's role

Walk up from the cwd for the sync scripts, then read the identity card. **Do this before
any bucket write or KG action** — the role decides what is allowed.

```bash
S3=""
d="$PWD"
while [ "$d" != "/" ]; do
  if [ -f "$d/data/changes/s3-sync/data-pull.sh" ]; then S3="$d/data/changes/s3-sync"; break; fi
  d="$(dirname "$d")"
done
if [ -z "$S3" ]; then echo "No shared-record sync in this repo."; fi
echo "S3=$S3"
grep -E '^- \*\*(Machine|Role|S3 target)' "$S3/IDENTITY.md" 2>/dev/null
```

If `IDENTITY.md` is missing or its generated date is old, regenerate it — it is what
agents read to learn their role, and a stale card once named a profile that had been
deleted:

```bash
(cd "$S3" && ./identity.sh --write)
```

If `S3` is empty, tell the user this repo has no shared record and STOP.

---

## Step 2 — branch on the requested action

### `$day start`

1. **⚠️ FIRST check for unpublished local work.**

   Since the overwrite guard v2 (2026-11-27) a pull no longer overwrites a file edited here:
   it keeps your copy when the bucket's is older, and stops with exit 6 when both sides
   changed it. The check still matters — unpublished work is invisible to teammates, and a
   file renamed locally is still re-created under its old name. (Before v2, measured
   2026-09-16, a pull at that moment would have clobbered 20+ files edited the same day:
   `aws s3 sync` transfers whenever the **size differs**, not only when the remote is newer.)

   ```bash
   (cd "$S3" && ./data-push.sh --root changes)   # dry run: anything listed is local-only work
   ```

   `--root changes` limits the sweep to the only root that moves day to day (measured 212s → 123s:
   a trim, not an order of magnitude). Fine for this check; use the full sweep when publishing.

   ⚠️ **Publisher holding an unpublished graph build** (`knowledge-graph/` rebuilt or its scripts
   edited locally, not yet pushed): `changes` is then NOT the only root that moved. Check both —
   `./data-push.sh --root changes --root knowledge-graph` — and until the graph is published pull
   with `./data-pull.sh --go --root changes`. Measured: a full pull replaced a held rehearsal build
   and its edited scripts; the pre-pull snapshot (`data/_prepull/<ts>/`) was the only way back.

   - **Nothing listed** → the previous session ended properly; go to step 2.
   - **Something listed** → that is unpublished work from a previous session. Say what it
     is and offer to publish it first (`./data-push.sh --go`). Do **not** pull past it
     without the user's explicit go-ahead.

   This is why the day *ends* with a push: a properly-closed day makes the next morning's
   pull risk-free. The check exists for the days that were not closed properly.

2. **Pull.** Never `--delete`. The script protects you, but you must READ what it says.

   ```bash
   (cd "$S3" && ./data-pull.sh --go)
   ```

   Before applying anything it dry-runs, runs the **overwrite guard** on every file it would
   replace, **snapshots** those files into `data/_prepull/<timestamp>/`, and lists them. It then
   downloads only the files it checked. What to act on:

   - **"keep <file> (edited here; the bucket copy is older)"** — your unpushed edit was kept,
     not reverted. Nothing to do; it goes up at day end.
   - **"⚠️ N existing local file(s) will be REPLACED"** — files you did not edit here, replaced by
     a teammate's newer copy (snapshot kept). Read the list to the user; no merge is needed.
     To undo the whole pull: `cp -a data/_prepull/<ts>/. data/`
   - **"same-size update the sync could not see"** — a teammate's edit that kept the byte size
     (the CLI never downloads those); fetched one by one, snapshot first.
   - ⛔ **Exit 6, "edited BOTH here and in the bucket"** — everything else was pulled; the named
     files were left as yours. Read them out, diff each against the bucket copy, fold theirs
     into yours, then mark it merged when you publish:
     `aws s3 cp "s3://$BUCKET/$PREFIX/<root>/<path>" - --profile "$PROFILE" | diff - <local>` →
     merge → `./data-push.sh --go --mark-merged <root>/<path>`. Never `--allow-clobber` unasked:
     on a pull it takes theirs wholesale (yours goes to the snapshot).
   - ⛔ **Exit 4, "the overwrite guard could not run"** — almost always an expired token:
     re-login (below) and run it again.
   - **Exit code 3, "CASE-COLLIDING FILES"** — two bucket objects differ only in
     capitalisation and map to one file on this machine. **Stop.** The pull would pick a
     winner at random. Delete the wrong-cased key in the bucket first; canonical casing for
     ticket docs is lowercase `tck-NNNN.md` (placeholder pattern).

   ⚠️ If this fails on credentials, **re-login before drawing any conclusion** — an
   expired cached token reports as a permission error and has produced wrong findings
   here more than once:
   `aws sso logout && aws sso login`

2b. **Is this machine's skill kit current?** *(only if the team distributes its skills as a
   versioned kit inside the shared record)* The pull brings the canonical skills; it does not
   install them. Compare this skill's `version:` line with the kit's:

   ```bash
   KIT="$(dirname "$S3")/ai-agent-methodology/agent-kit"
   echo "kit: $(cat "$KIT/VERSION.txt" 2>/dev/null)"
   grep -m1 '^version:' ~/.openclaw/workspace/skills/day/SKILL.md 2>/dev/null   # or the copy in extraDirs
   ```

   Different (or no `version:` line) → tell the user to run the team's kit installer. Never
   install it silently. If the pull also rebuilt `.sanitise-names` from the shared list, quote
   its `client-name list: N name(s)` line in the briefing; a warning there means names are missing.

3. **Show what changed and who else is active.**

   ```bash
   (cd "$S3" && ./activity.sh)
   ```

   The table also shows each machine's **last tool run** (`tool:atl`, `tool:evidence`, …):
   adoption of the read-only tools is measured, not assumed. A non-zero exit is shown beside it.

3b. **Refresh the ticket status table** *(project tool; optional)* (seconds; prints ≤ 5 lines —
   paste them into the briefing). Only if the project keeps a status table generated from the
   tracker + Git host.

   ```bash
   (cd "$(dirname "$S3")/tools" && uv run -q --with openpyxl python ticket_status/sync.py)
   ```

   Publisher: rewrites the status workbook and the `.md` made from it, from the tracker (status,
   type, links) and the Git host (PR, merge date, first release). Contributor: same summary,
   **writes nothing** — a binary workbook with two writers is last-writer-wins. `skipped —
   workbook is open` → ask the user to close it and re-run. `CANARY FAILED` → nothing was
   written; read the run log before anything else.

3c. **Service failures in the last 24 h** (≈1 min; counts only, **downloads nothing** — paste the
   group lines into the briefing):

   ```bash
   T="$(dirname "$S3")/tools/evidence"
   (cd "$T" && uv run -q --with boto3 python evidence.py discover --env dev --since 24h --list; \
               uv run -q --with boto3 python evidence.py discover --env stg --since 24h --list)
   ```

   `--list` exists because the first live run found ~240 problem runs in 24 h on dev: a downloading
   discover would trip its own `--max-runs` guard every morning. Exit 2 → re-login first. Exit 6 → the
   bucket stopped keeping old versions: tell the user. To collect evidence for a group, use the
   `evidence` skill (`fetch --doc <id>`, or `discover --since 2h` without `--list`).

3d. **Ticket groups** *(project tool; optional)* (seconds; paste the two result lines into the
   briefing). Every ticket belongs to a group — e.g. product, platform or methodology — taken from
   its ticket card's `group:` front matter, else a `TICKET_GROUPS.tsv` table, else the repository of
   its PR. The knowledge graph reads it.

   ```bash
   TC="$(dirname "$S3")/tools/ticket_card/ticket_card.py"; C="$(dirname "$S3")"
   python3 "$TC" validate "$C" --table "$C/TICKET_GROUPS.tsv" | tail -1
   python3 "$TC" missing  "$C" --table "$C/TICKET_GROUPS.tsv" --status "$C/STATUS_Tickets.md"
   ```

   `FAIL` → run `validate` without `tail` and fix the named card or table line. `group missing: N`
   above 0 → for each ticket listed, ask the user its group and write it into the ticket's card (own
   tickets) or as a row in `TICKET_GROUPS.tsv` (`ticket<TAB>group<TAB>basis`). Never add a card to
   somebody else's ticket doc.

4. **Orient — history-first AND status-first.** Read, in this order:
   - the newest `data/changes/_RESUME_*.md` (the resume point; older days used `_PENDING_*.md`),
   - `data/changes/STATUS.md` rows for the area in play,
   - `git fetch --all --prune` then `git status -sb` (the written record does not know
     about today's branches), and `gh pr list` if PRs are in play.
   - the **`kg` skill** for prior art before designing anything — not a grep of
     `data/changes/`.

5. **If this machine is the PUBLISHER**, also:

   ```bash
   (cd "$S3" && ./publisher.sh status)                       # do we still hold the baton?
   bash "$(dirname "$S3")/../knowledge-graph/kg_refresh.sh" queue   # any refresh requests pending?
   (cd "$S3" && ./delete.sh --check)                       # deleted files that came back (report only)
   ```

   Report pending requests; do **not** start a refresh unasked — it is ~100 naming
   judgements and a full hour, and a half-named graph passes no gate.

5b. **Is a knowledge-graph refresh due?** Publisher only. Standing rule until a nightly refresh
   replaces it:

   ```bash
   KGQ="$(dirname "$S3")/../knowledge-graph/refresh_queue"
   echo "KG refresh requests: $(ls "$KGQ"/*.request 2>/dev/null | wc -l) · today: $(date +%A)"
   ```

   The refresh is **due** on the team's fixed weekday (ours: **Thursday**, run at day end) or when
   the queue holds **5 or more** requests (run it today). Due → say "KG refresh due: <weekday | N
   requests>" in the briefing and propose a slot; the user picks the time, never start it unasked
   (~1 h, ~100 naming judgements). Not due → one line: "KG: N request(s), next refresh <weekday>."

6. **Brief the user in a few lines**: what the pull brought in, who else has been active,
   the resume point, and anything the queue or baton says. Then stop and take direction —
   `$day start` prepares the machine, it does not pick the work.

### `$day end`

1. **Make sure today's thinking is written down** before it is published: the ticket doc
   (`data/changes/<ticket>/`), a `STATUS.md` row, any follow-up in `FOLLOWUPS.md`. If a
   piece of work has no written record, say so and offer to write it — an unpublished
   day is indistinguishable from a day that did not happen.

1b. **Capture today's durable knowledge.** The rule: agent memory holds only personal,
   in-flight state. Anything someone else would be worse off not knowing — a lesson, a
   constraint, a design decision, a convention — goes into the shared record, once, written by
   you, as **one file per item** under `data/changes/knowledge/<owner>/`.

   ```bash
   KC="$(dirname "$S3")/tools/knowledge_capture/knowledge_capture.py"   # (project tool)
   OWNER="$(python3 "$KC" owner)"; MACH="$(python3 "$KC" machine)"   # MACH = file-name-safe machine name
   K="$(dirname "$S3")/knowledge/$OWNER"; mkdir -p "$K"
   ```

   a. Ask the user: *"What did today produce that someone else would be worse off not
      knowing?"* Draft candidate items from the day's work — ticket docs touched, decisions
      taken in the conversation, a gate or tool that misled you. The user confirms, edits or
      drops each one. **Zero items is a valid answer**; say so in the closing summary.
   b. **Memory sweep.** OpenClaw writes its own memory into the agent workspace: today's daily
      note `<workspace>/memory/<YYYY-MM-DD>.md` and the curated `<workspace>/MEMORY.md` (default
      workspace `~/.openclaw/workspace`; `openclaw memory search <topic>` finds older notes). Read
      today's note and the `MEMORY.md` lines it touched. Anything durable is promoted as an item;
      required rules go to the workspace `AGENTS.md` (standing orders), never only to memory. Once an
      item is published, ask before trimming the memory line: `MEMORY.md` is the user's file too.
   c. Write each item as `$K/<YYYY-MM-DD>-<slug>.md` with front matter (`type`, `title`,
      `tickets`, `areas`, `domain`, `owner`, `origin_*`, `created`, `status`). **Only ever edit
      files in your own owner folder.** Every item carries `domain:`, a list — `[product]` (how
      the product, its inputs, the platform or the environments behave), `[methodology]` (how we
      work: agents, the shared record, gates, process), or `[product, methodology]` only when a
      reader of EACH would be worse off without it. Propose it per item; the user confirms it with
      the item. `validate` rejects an item without it.
   d. **Client names.** Ask: *"Did today's work meet a client name that is not in the list?"*
      New names go one per line into `$(dirname "$S3")/sanitise-names.d/<YYYY-MM-DD>-$MACH.txt`
      — append if today's file already exists (or add a `-b` suffix); never edit a file whose
      name carries another machine. The push only sends files carrying this machine's name.
   e. **Gates — both must pass before the preview push:**

      ```bash
      python3 "$KC" validate "$K"
      python3 "$KC" names-check "$K" --names "$(dirname "$S3")/sanitise-names.d"
      ```

      `BLOCKED` → rewrite the item by role ("a representative input document"), never by name.
      `ABORT` (name list missing) → do not publish items; pull first.

2. **Preview the push and read the file list out loud.** This is the sanitisation moment:
   secrets, keys, anything that should not enter the shared record. Keys live outside
   `data/`; scripts saved under `data/` carry placeholders.

   ```bash
   (cd "$S3" && ./data-push.sh)
   ```

   On a large record the preview of `changes/` alone can take **several minutes** (it lists every
   object) — not a hang; wait for it.

   ⚠️ Watch for **fixture files** (`.docx`/`.pdf` under fixture / issue / sample dirs).
   A processor run can re-save fixtures in place, and a re-saved fixture can keep its exact
   byte size while its hash changes. Do not push over the bucket's pristine copy — restore
   yours from the bucket instead.

3. **Publish.** Never `--delete` unless the user explicitly asks and this machine is the
   publisher.

   ```bash
   (cd "$S3" && ./data-push.sh --go)
   ```

   A contributor push that says it **skipped `knowledge-graph/`** is correct behaviour,
   not an error — only `refresh_queue/` goes up from a contributor.

   The overwrite guard v2 (2026-11-27) checks **every** file, not only the hub files:
   - **"stale … skipped"** — a teammate changed it since this machine last pulled and we did not
     touch it: our copy is old, so it is not uploaded. Correct; pull tomorrow morning as usual.
   - ⛔ **Exit 4 — "REFUSED"** — a file we edited was ALSO changed in the bucket since our last
     pull. `aws s3 sync` has no merge, so pushing would replace theirs. **Read the named files out
     to the user, diff each against the bucket copy, merge, then push with `--mark-merged`:**

   ```bash
   (cd "$S3" && source ./config.env && \
     aws s3 cp "s3://$BUCKET/$PREFIX/changes/STATUS.md" - --profile "$PROFILE" | diff - ../STATUS.md)
   # after merging theirs into ours:
   (cd "$S3" && ./data-push.sh --go --mark-merged changes/STATUS.md)
   ```

   Do NOT pass `--allow-clobber` on your own initiative — it uploads the refused files over
   theirs and is for "the user has confirmed ours supersedes theirs", nothing less. Exit 4 with
   "the overwrite guard could not run" is an expired token: re-login and retry.

   Measured 2026-09-18: a push four minutes after a colleague closed his day destroyed his entire
   `STATUS.md` section AND his activity ledger — and nothing on this machine looked wrong
   afterwards, so it went a full day unnoticed. The guard does not fire when our copy is
   byte-identical to the bucket's, so a file we just pulled is never a collision.

4. **Flag the graph if its inputs moved.** The graph reads ticket folders, the hub files, the
   main documents of topic folders **and knowledge items**. If today added or materially changed
   any of them — a knowledge item written in step 1b counts — file one request and push it:

   ```bash
   bash "$(dirname "$S3")/../knowledge-graph/kg_refresh.sh" request "<what changed, and why it matters>"
   (cd "$S3" && ./data-push.sh --go)
   ```

   One file per request, so two people never overwrite each other. Contributors never refresh.

4b. **Publisher only — is the refresh due today?** The fixed weekday, or 5+ requests in the queue
   (count as in `day start` step 5b). Due → ask the user: *"Run the KG refresh now (~1 h)?"*
   Yes → the `kg-refresh` skill; after its checks pass, `kg_refresh.sh queue --clear`, then push
   **all roots** (`knowledge-graph/` included). No → write "KG refresh overdue: <reason>" into
   the resume file so tomorrow's `day start` raises it again.

5. **Confirm the record landed**: `(cd "$S3" && ./activity.sh)` should now show this
   machine's push as minutes old.

### `$day status`

```bash
(cd "$S3" && ./activity.sh)          # last pull/push/tool run per machine
(cd "$S3" && ./activity.sh --log)    # the full event stream
(cd "$S3" && ./publisher.sh status)  # who may rebuild and publish the KG
```

Report it plainly. ⚠️ The ledger reports what was *recorded*: a machine that has never
run the instrumented scripts shows nothing, and absence of a record is **not** evidence
of no activity.

### `$day baton` — moving the publisher role (travel, leave, handover)

The KG publisher is a single machine because `aws s3 sync` is last-writer-wins with no
merge: two publishers silently destroy each other's hand-authored community names. The
baton is an advisory lock kept **in the bucket**, so either machine can check it rather
than both having to remember.

```bash
(cd "$S3" && ./publisher.sh status)              # who holds it
(cd "$S3" && ./publisher.sh release)             # outgoing machine hands it back
(cd "$S3" && ./publisher.sh claim "why")         # incoming machine takes it
```

**Order matters — release before claim.** The receiving machine must also set
`MACHINE_ROLE="publisher"` in its `config.env` and re-run `./identity.sh --write`, or its
agent will keep reading "CONTRIBUTOR" and decline the work it now owns.

⚠️ `claim --force` exists for a machine that is provably idle (lost, off, wiped). It is
the one command here that can cause the damage the baton prevents — confirm with the
user before using it, every time.

For a trip, the full procedure (what to copy, what **not** to run on the travelling
machine, and how to land the delta on return) is `s3-sync/TRAVEL_HANDOVER.md` and
`data/machine-sync/RUNBOOK.md`. Two standing rules from it: the travelling machine does
**not** run `data-pull.sh`, and it does **not** run `$kg-refresh`.

---

## Rules that hold in every branch

- **Never `--delete`** from this skill. It is publisher-only, deliberate, and only right
  after a fresh pull.
- **Deleting from the shared store** is `./delete.sh` (publisher), never `aws s3 rm` or
  `--delete` — otherwise the other machines upload it again on their next push.
- **Never push `knowledge-graph/` from a contributor.** The tool enforces it; do not work
  around it.
- **Never `--allow-clobber` unasked.** A push `exit 4` or a pull `exit 6` is a merge, then
  `--mark-merged`.
- **Re-login before diagnosing an access error.** The error describes the cached token,
  not the entitlement.
- **The human owns outward actions** — this skill syncs the shared record; it does not
  push branches, open PRs, deploy, or message anyone.
