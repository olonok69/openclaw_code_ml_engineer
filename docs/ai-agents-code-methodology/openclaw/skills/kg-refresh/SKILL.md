---
name: kg-refresh
description: >-
  Rebuild the ticket knowledge graph — the deterministic prepare/finalize bookends around a graphify
  semantic-extraction pass, then community re-naming. Use when tickets have landed and the KG under
  data/knowledge-graph/ is stale, or the day skill says a refresh is due. PUBLISHER MACHINE ONLY — on a
  contributor it files a refresh request instead.
trigger: $kg-refresh
version: 2026-12-06.3
metadata: {"openclaw": {"requires": {"bins": ["python3", "bash"]}}}
---

# kg-refresh — rebuild the ticket knowledge graph (publisher only)

The KG lives under the gitignored `data/knowledge-graph/`. Course copy of the scripts and the design:
`docs/knowledge-graph/` — ⚠️ an earlier snapshot: its `kg_refresh.sh` has `prepare` / `finalize` /
`bootstrap` but not the `request` / `queue` / `check-seed` subcommands, nor `kg_labels.py`, which this
skill describes as the project runs them today. Read those steps for the procedure, not as runnable
course code.

## What this does

`kg_refresh.sh prepare` (manifest → stage → out-of-repo scratch, dodging the `.gitignore`-detect gotcha)
→ `$graphify` on the scratch corpus (detect → subagent extraction → cluster with `PYTHONHASHSEED=0` →
label → HTML)
→ `kg_refresh.sh finalize` (check the hash seed, copy artifacts to `output/`, leak-check that nothing
escaped `data/`).

## When to use (publisher)

- Tickets or lessons have landed and the graph is stale, or the `day` skill says a refresh is due (the
  fixed weekday, or 5+ requests in the queue).
- The user asks to refresh the graph **on the publisher**. On a contributor this skill only files a
  request (Step 1b).
- Budget it: about an hour and ~100 naming judgements. Only a third to a half of the hand-authored
  community names survive a rebuild even with stable ids, so a refresh is a naming cost, not free.
  Never start one unasked.

## Steps — do these in order, do not skip

### Step 1 — locate the script

```bash
KG=""; d="$PWD"
while [ "$d" != "/" ]; do
  if [ -f "$d/data/knowledge-graph/kg_refresh.sh" ]; then KG="$d/data/knowledge-graph"; break; fi
  d="$(dirname "$d")"
done
[ -n "$KG" ] || echo "No knowledge graph in this repo (data/knowledge-graph/kg_refresh.sh not found)."
echo "KG=$KG"
```

If `KG` is empty, tell the user this repo has no knowledge graph and STOP.

### Step 1b — role gate (publisher only). Do this before anything else.

Only the machine holding the publisher baton rebuilds. `aws s3 sync` is last-writer-wins: a second
machine's rebuild publishes a different labels file and silently destroys the hand-authored names. The
push script refuses `knowledge-graph/` from a contributor, but only after an hour of naming work has
been spent.

```bash
S3="$KG/../changes/s3-sync"
grep -E '^- \*\*(Machine|Role)' "$S3/IDENTITY.md" 2>/dev/null
(cd "$S3" && ./publisher.sh status)
```

- **Role is `contributor`, or the baton names another machine** → do NOT run `prepare`. File a request
  and push it, then tell the user it is queued for the publisher:
  ```bash
  bash "$KG/kg_refresh.sh" request "<what changed, and why the graph needs it>"
  (cd "$S3" && ./data-push.sh --go)   # "refresh_queue/ only" on knowledge-graph/ is SUCCESS here
  ```
- **`IDENTITY.md` missing or the baton unreadable** → STOP and say so (re-login first:
  `aws sso login`). Do not assume publisher.
- **Publisher and this machine holds the baton** → read `bash "$KG/kg_refresh.sh" queue`, then continue.

### Step 2 — prepare

Run `bash "$KG/kg_refresh.sh" prepare`. Read the printed `Next: run /graphify <path>` line and capture
the scratch corpus path.

### Step 3 — graphify

Invoke the **graphify** skill with that path (e.g. `$graphify ~/.cache/<kg>/_corpus`; the printed line says `/graphify`, the Claude Code spelling). It dispatches
extraction subagents itself — this is why kg-refresh is a skill and not a shell script, and why it
needs a tool with subagents. In OpenClaw a sub-agent is a `sessions_spawn` call: spawn one per
extraction chunk with the Step 3b prompt, cap the fan-out with `agents.defaults.subagents.maxConcurrent`,
and point `agents.defaults.subagents.model` at a cheaper model if the naming quality holds. Each result
is announced back to this session. If the graphify skill already runs inside a coding harness (Claude
Code over ACP), let that harness spawn its own subagents instead. UNTESTED with graphify in OpenClaw: the
first run is a rehearsal, compare its node count with the last Claude Code build before publishing. Do NOT re-implement graphify's steps here.

**Hash seed (MANDATORY).** Put `export PYTHONHASHSEED=0` as the first line of every graphify Bash
block, in the same Bash call as the Python. graphify splits big communities by iterating sets of node
ids, so without a fixed seed the partition changes from run to run (194–197 communities from one
extraction). Each Bash call starts a new shell, so an export in an earlier call does not carry over;
setting `os.environ` inside Python is too late; `python -I` ignores the variable.

### Step 3b — node id convention (MANDATORY, append to every extraction subagent prompt)

graphify's stock prompt specifies node ids only loosely, so each set of subagents invents its own
scheme and **ids are not reproducible between refreshes**. Measured: only **12.6% of node ids and 6.3%
of labels survived** one refresh, which destroyed all carried community names. Pin the scheme:

```
NODE ID CONVENTION — follow exactly; ids must be reproducible across runs.
Derive the id from WHAT THE ENTITY IS, never from the file or chunk that happened to mention it:
  ticket                 -> ticket_<key>_NNNN          (e.g. ticket_tck_1234)
  code symbol / function -> sym_<snake_name>
  config file            -> cfg_<file_stem>
  hub / reference doc    -> hub__<file_stem>_<slug>
  shared knowledge item  -> knowledge__<owner>_<item_file_stem>
  rationale / decision   -> rationale_<slug>
  anything else          -> concept_<slug>
<slug> is the entity name lowercased with every non-alphanumeric run replaced by a single underscore.
The SAME entity must get the SAME id in every chunk and every future run. Never add chunk numbers or
file prefixes. A ticket mentioned in five files is ONE node with ONE id.
```

### Step 3c — check the seed

`bash "$KG/kg_refresh.sh" check-seed` re-clusters the new `graph.json` with `PYTHONHASHSEED=0` and
compares. Exit 4 → re-run graphify's cluster-only step with the seed exported, then continue. Do this
before naming anything.

### Step 4 — finalize

`bash "$KG/kg_refresh.sh" finalize`. Aborts if `graph.json` is missing (graphify did not complete) or
with exit 4 if the seed check fails — nothing is overwritten in either case.

### Step 4b — re-anchor the community names (MANDATORY)

graphify does not persist community names, and the clustering renumbers community ids on every
refresh. Keep the names in a hand-authored labels file keyed by **anchor sets**, not ids, and re-anchor:

```bash
python3 "$KG/kg_labels.py" remap --write
```

New clusters → name each (2–5 words, the **subject matter**, not the ticket number) and re-run.

⚠️ **Audit the names `remap` DID carry** — a match is not a fit. When the id axis fails it falls back
to source-file overlap, which pairs communities that merely share documents. Measured: **18 of 32
carried names (56%) did not describe their community.** A wrong name is worse than none — it sends the
next fix to the wrong prior art, and `check` cannot detect it.

Then write the names into the regenerated viewer and gate:

```bash
python3 "$KG/kg_labels.py" inject-html --write
python3 "$KG/kg_labels.py" check      # must report 0 unnamed and 0 lost
```

### Step 4c — clear the queue, publish, smoke-test

Only after `check` passed:

```bash
bash "$KG/kg_refresh.sh" queue --clear     # must also delete the consumed keys in the bucket
(cd "$S3" && ./data-push.sh --go)          # ALL roots, knowledge-graph/ included
bash "$KG/kg_query.sh" TCK-1234            # smoke-test with a known ticket id (the kg skill)
```

`--clear` must remove the consumed requests from the bucket, not only archive them locally —
otherwise the next pull resurrects the queue on every machine. Never use a contributor `--delete`.

### Step 5 — report

Node / edge / community counts (compare with the previous build — a drop is a defect to explain, not
a tidier result), the path to `output/graph.html`, and what this refresh added.

## Gotchas

- Some graphify setups respect `.gitignore` and see **0 files** inside the gitignored `data/` — that
  is why `prepare` stages the corpus in out-of-repo scratch.
- `refresh_queue/` lives under `knowledge-graph/` but is the contributor mailbox; the push's baton
  gate exempts it.

## If graphify is not installed, or this is not the publisher

Do not fail the methodology. Make sure instead that `data/changes/STATUS.md` and the ticket writeup
are current, `SHARP_EDGES.md` / `PLAYBOOK.md` carry any reusable lesson, and (contributor) a refresh
request is filed and pushed. Tell the user the rebuild was skipped and the STATUS record remains
authoritative.

## Notes

- Everything stays under gitignored `data/` (node labels can carry client names → internal only).
- Full rebuild each run (not `--update`). Scratch is auto-wiped by `prepare`.
- To just QUERY the existing graph: the `kg` skill.
