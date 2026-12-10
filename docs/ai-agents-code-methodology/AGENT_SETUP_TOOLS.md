# AGENT SETUP — day-to-day tools (OpenClaw / Part 2)

> Smoke checklist for the five tools the methodology leans on, wired into **OpenClaw**.
> Guides: [`../../SPEAKER_GUIDE.md`](../../SPEAKER_GUIDE.md) · [`../../TECHNICAL_GUIDE.md`](../../TECHNICAL_GUIDE.md)
> · [`OPENCLAW_ADAPTATION.md`](./OPENCLAW_ADAPTATION.md).

## The 5 tools

| # | Tool | Kind | Smoke test |
|---|---|---|---|
| 1 | **CodeGraph** | MCP + CLI | `codegraph explore "<known symbol>"` · `openclaw mcp list` shows `codegraph` |
| 2 | **Serena** | MCP (`uvx`) | `find_referencing_symbols` on a known method |
| 3 | **Playwright** | MCP (`npx`) | Open `https://example.com`, report the title |
| 4 | **Context7** | MCP (`npx`) | Library docs query (e.g. pytest fixtures) |
| 5 | **kg** | Skill + `kg_query.sh` | `$kg letter-end` or `bash data/knowledge-graph/kg_query.sh letter-end` |

All five are UNTESTED inside a live OpenClaw session in this volume; the configuration validates
(`openclaw config validate`, TESTED) and `openclaw mcp list` shows the servers (TESTED).

## Why they often look "not installed" in OpenClaw

1. The Gateway was not restarted after `openclaw config set` or `openclaw mcp set`: `openclaw gateway restart`.
2. CodeGraph `--path` or Serena `--project` still points at another machine's path.
3. Serena/Playwright need a first cold start (`uvx` / `npx` download).
4. The session runs in the sandbox (`sandbox.mode: non-main`): a CLI called from `exec` there needs to exist
   in the sandbox image, not only on the host.
5. A skill sits under "Missing requirements" in `openclaw skills check`: its `metadata.openclaw.requires`
   names a binary this machine lacks, so the model never sees it.
6. A workspace skill with the same name shadows the extra-dir copy (`openclaw skills info <name>` shows the path).

## Agent instructions (short)

When asked to configure tools on a Gateway:

1. Install host CLIs if missing (`codegraph`, `uvx`, `node`/`npx`).
2. Add the MCP servers from [`openclaw/openclaw.json5.example`](./openclaw/openclaw.json5.example) with
   `openclaw mcp set <name> '<json>'`, with this repo's absolute path.
3. Point `skills.load.extraDirs` at the kit skills and the repo skills; link the `git-gate` plugin
   ([`openclaw/README.md`](./openclaw/README.md)).
4. Ask the human to restart the Gateway.
5. Run all five smoke tests, `openclaw skills check` and `openclaw exec-policy show`; report a pass/fail
   table with evidence.

Do **not** push/PR unless asked.

## Pack paths

- Config example: [`openclaw/openclaw.json5.example`](./openclaw/openclaw.json5.example)
- Install block: [`openclaw/README.md`](./openclaw/README.md)
- Examples: [`../../examples/mcp/`](../../examples/mcp/), [`../../examples/codegraph/`](../../examples/codegraph/), [`../../examples/serena/`](../../examples/serena/)
