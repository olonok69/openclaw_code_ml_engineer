---
name: preview
version: 2026-12-06.3
description: >-
  See a processed document the way the user sees it: the real UI page, locally, with before (what a
  non-prod environment produced) next to after (this checkout, a fix branch, or the version a given
  customer deployment runs), plus an item-by-item compare. Use to see a fix the way QA will before
  merging, to look at a reported document without logging in, to check a branch changes (or does not
  change) a document, or when support asks to "run that customer's version on these files".
---

# /preview: a document in the real UI page, before and after (local)

Tool: `data/changes/tools/preview/preview.sh` in the project's shared record (not shipped in this
course; the procedure and the limits are what transfer). ⚠️ **It needs local setup**: Docker, the
service's image, the UI built locally, a read-only cloud profile (`PREVIEW_PROFILE`) and test
credentials for the model provider (`.env.test`). Without them it does not run — say so, do not
improvise a substitute.

```bash
cd <repo>/data/changes/tools/preview
bash ./preview.sh --doc <id>                                  # dev; after = this checkout
bash ./preview.sh --doc <id> --src <worktree of the fix>       # after = a fix branch
bash ./preview.sh --doc <id> --env stg --before-only           # just look (nothing re-run)
bash ./preview.sh --release <deployment> --file <path/outside/data/doc.docx>   # support case
bash ./preview.sh --stop                                       # always: containers, worktrees, --file run folders
```

- `--doc`: the `evidence` skill resolves an app URL to an id, or take it from `discover`.
- `--release` takes a deployment name or a tag. The tag comes from the deployment config, which
  records the version a deployment is *meant* to run, not proof of what is live: pull that config
  first and quote the tag and its commit in the report.
- Read `compare.txt` in the run folder: item by item; first line = verdict.

## Reading the result

1. **Identical** on a branch that should change the output: the change does not reach this
   document's path.
2. The before is what the environment ran **then**. If the run record says the image changed since
   the run, run once with `--src` on the environment's commit first: a difference may be the deploy,
   not your branch.
3. A **single** difference in an LLM-driven output can be variance: run it again before believing it.
4. "Processes fine" with `--release` rules out that version's code on that input, not the production
   runtime: the after runs in the **dev** image (memory, time limit and some pins differ). Say so.

## Hard rules

1. ⛔ **Client documents never go inside `data/`**: it is pushed to the shared store. Keep a support
   file outside the repo. The script refuses a `--file` or a run folder inside `data/`, and `--stop`
   deletes every `--file` run folder: always `--stop` after a support case.
2. Do not attach, upload or paste a client document or its output anywhere (ticket, chat, PR). Report
   counts and what you saw, and refer to the customer by role.
3. It spends real model calls and runs Docker: one document at a time, `--stop` after.
4. Re-login before drawing any conclusion from a cloud error.
5. It is a viewing aid, not a gate: it does not replace the contract-stage repro, the deployed-image
   check or the tests. It does cover the "look at the output" step in the real page.
6. Production *code* only, never production *access*: nothing reads from or writes to production.
