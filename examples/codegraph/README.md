# CodeGraph — local code intelligence, via MCP in OpenClaw (§09)

A *local-first* tool that indexes your code with **tree-sitter** into a **SQLite graph** and exposes it
as an MCP server (and a CLI). Repo: <https://github.com/colbymchenry/codegraph> · Docs:
<https://colbymchenry.github.io/codegraph/>.

## What it indexes (deterministic, from the AST — not summarised by an LLM)

- **Symbols:** functions, classes, methods, types, routes, components.
- **Edges:** calls, imports, inheritance, references, framework relations.
- **Files:** structure + full-text search.

Everything lives in `.codegraph/` (local SQLite). **No external services, no API keys.** Add
`.codegraph/` to `.gitignore`.

## CLI (same as in the other volumes)

```bash
codegraph init        # create .codegraph/ and build the index
codegraph sync        # incremental re-index (do this after editing on WSL /mnt — the watcher can miss changes)
codegraph explore "<symbol or question>"
codegraph serve --path <repo> --mcp
codegraph status
```

## Connect it to OpenClaw

```bash
openclaw mcp set codegraph '{"command":"codegraph","args":["serve","--mcp","--path","/absolute/repo/path"]}'
openclaw mcp list
openclaw gateway restart
```

The entry lands under `mcp.servers` in `openclaw.json` ([`../mcp/mcp-servers.sh`](../mcp/mcp-servers.sh)
registers all four servers of the method).

- Use the absolute path and re-pin it per machine. One Gateway that serves several repos needs one entry
  per repo (`codegraph-<repo>`).
- In a sandboxed session (`sandbox.mode: non-main`) a `codegraph` CLI call from `exec` runs inside the
  sandbox image; the MCP server runs on the Gateway host.
- No MCP at all? The CLI works from the shell: `codegraph explore "<symbol>"` prints the same output.
- Connecting CodeGraph inside a live OpenClaw session: UNTESTED in this volume (`mcp set` and `mcp list`
  TESTED with Context7).

Treat the source `codegraph_explore` prints as **already read** — do not re-open that file.

## CodeGraph vs. Serena vs. grep

| Question | Tool |
|---|---|
| Survey: source + callers + blast radius + tested? | **CodeGraph** `codegraph_explore` |
| Precise check before rename/delete | **Serena** `find_referencing_symbols` |
| Overview / body of one symbol | Serena, or the source `explore` already returned |
| Literal / string | grep |

Methodology stage 4: CodeGraph first, Serena before touching. See
[`../methodology/REAL_EXAMPLE.md`](../methodology/REAL_EXAMPLE.md).

## Blast radius

The ripple of touching a symbol: transitive callers + coverage flags. CodeGraph's blast radius is *flat*
(it mixes same-named symbols); the fine-grained pre-rename verdict comes from Serena.
