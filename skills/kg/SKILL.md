---
name: kg
description: >-
  Query the ticket knowledge graph for <your-repo> — the CodeGraph analog for tickets and lessons.
  Deterministic neighbours (explain), shortest path between two tickets (path) and node-name discovery
  (find) over data/knowledge-graph/output/graph.json. Use at session start, BEFORE designing a fix near a
  known area, or to answer "what tickets/lessons relate to X" and "how are A and B connected" — before
  grepping data/changes/.
trigger: $kg
version: 2026-12-06.3
metadata: {"openclaw": {"requires": {"bins": ["python3"]}}}
---

# kg — ticket knowledge graph query

Fast, deterministic lookup over the ticket/lessons knowledge graph (built by `kg-refresh`, lives under
the gitignored `data/knowledge-graph/`). No LLM — it reads `output/graph.json` directly. It is the
tickets-and-lessons analog of CodeGraph: reach for it BEFORE grepping `data/changes/`.

## When to use (proactively)

- Session start / orient stage, and whenever the user names a ticket id, a symptom area or a
  component, or asks "have we seen this before?".
- **Before designing a fix near a known area** — surface the related tickets and the danger-zone
  cluster you must not regress (an end-marker change → `kg "end-marker"` or `kg <function_name>`).
- **"What relates to X?"** — `kg TCK-1234` lists every neighbour with the edge type.
- **"How are A and B connected?"** — `kg TCK-A TCK-B` prints the shortest path.
- **Exact node name unknown** — `kg find <substring>`.

## Step 1 — locate the script

Walk up from the current folder (works when the agent was opened in a subfolder):

```bash
KG=""; d="$PWD"
while [ "$d" != "/" ]; do
  if [ -f "$d/data/knowledge-graph/kg_query.sh" ]; then KG="$d/data/knowledge-graph"; break; fi
  d="$(dirname "$d")"
done
[ -n "$KG" ] || echo "No knowledge graph in this repo (data/knowledge-graph/kg_query.sh not found)."
echo "KG=$KG"
```

If `KG` is empty, use the **Fallback** below and say so.

## Step 2 — run the query

```bash
bash "$KG/kg_query.sh" <ticket-or-topic>     # neighbours (explain)
bash "$KG/kg_query.sh" <A> <B>               # shortest path
bash "$KG/kg_query.sh" find <substring>      # discover node names
```

Windows PowerShell only (machine-local wrapper that shells into WSL, not part of the skill):
`.\scripts\kg_query.ps1 TCK-1234`.

- Tokens are fuzzy-matched (`TCK-1234`, `tck-1234`, `get_end_marker`, `"end-marker"` all work). Wrong
  node → `find` for the exact id, then re-query.
- Needs a **Python 3.10+** that can `import graphify`. The script tries the interpreter pinned in
  `$KG/graphify-out/.graphify_python` first, then `python3`. On a bare machine run
  `bash "$KG/kg_refresh.sh" bootstrap`, or by hand (never a bare `pip install` — PEP 668 refuses it,
  and stock macOS python3 is 3.9):

  ```bash
  python3.12 -m venv ~/.venvs/graphify && ~/.venvs/graphify/bin/pip install graphifyy
  mkdir -p "$KG/graphify-out" && echo ~/.venvs/graphify/bin/python3 > "$KG/graphify-out/.graphify_python"
  ```

  Without it the script exits with *"graphify package not importable"*; `find` mode still works (pure
  python3).
- Graph missing or stale: pull first (`day start`). Still stale → file a request
  (`bash "$KG/kg_refresh.sh" request "<why>"`) and push. Only the **publisher** runs `kg-refresh`
  (`IDENTITY.md`).

## Step 3 — use the result

1. Read **only** the ticket docs (`data/changes/<ticket>/`) and `SHARP_EDGES.md` entries the query
   points to. The graph tells you *what to read*; it does not replace reading them.
2. Status-first: `git branch -a`, `gh pr list` (read-only), skim `data/changes/STATUS.md`.
3. Summarise for the user in the output format below — **do not start coding**.

## Fallback (no graph, or the script fails)

1. Search `data/changes/STATUS.md`.
2. Open the newest matching `data/changes/<id>/<id>.md`.
3. Skim `data/changes/SHARP_EDGES.md`.
4. `git log --oneline -- <paths>` for file overlap.

State clearly that you used the fallback.

## Output format

```text
KG / history-first
- Query: …
- Related tickets: …
- Danger zones / sharp edges: …
- Live status (branch/PRs): …
- What to read next: …
- Recommendation: (base / constraints / whether to proceed to triage)
```

## Notes

- Freshness: the graph is only as current as the last refresh. A ticket filed this week may not be a
  node yet — say so if a lookup for a recent ticket comes up empty.
- The graph reads ticket folders, hub files, topic documents **and shared knowledge items** — not
  anyone's agent memory. Each knowledge item declares its domain (`[product]`, `[methodology]` or
  both), so a product question can leave the methodology out.
- Confidentiality: node labels can carry client names → internal only; everything stays under the
  gitignored `data/`.
- Related: `kg-refresh` (rebuild — publisher only); CodeGraph is the analog for *code*.
