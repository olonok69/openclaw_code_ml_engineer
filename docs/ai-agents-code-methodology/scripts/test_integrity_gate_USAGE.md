# Test-integrity gate — usage and wiring

`test_integrity_gate.py` (stdlib only, Python 3.12) compares test files between the RED
commit and the working tree or index and fails when a test was weakened: an assert /
`self.assert*` / `pytest.raises` removed, an assert's literal changed, a skip/skipif/xfail
added, or a `def test_*` deleted. Exit 0 clean, 1 findings, 2 usage or git error (fails
closed). Its own tests: `uv run -q --with pytest pytest scripts/test_test_integrity_gate.py -q`
(18 cases on throwaway git repos, including a known-answer canary: a gutted test file must fail).

Limits: line-based, not AST; an assert rewritten with the same literals is treated as a refactor.
The default base is `merge-base HEAD origin/development` — pass `--base` (or edit the default)
if your integration branch has another name.

```bash
# against the RED commit you recorded in the ticket doc
python3 scripts/test_integrity_gate.py --base <red-sha>
# what you are about to commit, against the branch point
python3 scripts/test_integrity_gate.py --staged          # base = merge-base HEAD origin/development
```

A weakening the human has agreed to goes in `.test-integrity-allow` at the repo root, one per
line, with the reason (the file is committed, so the approval is reviewable in the PR):

```text
tests/test_markers.py::test_end_marker_found  marker list changed by agreement; expected 4 not 3
```

or, for one run, `--allow tests/test_markers.py::test_end_marker_found:<reason>`. Approved items
print `approved: <reason>` and do not fail. An entry without a reason is an error (exit 2).

## Pre-commit hook (snippet — add to the repo's `.pre-commit-config.yaml` via a PR)

If this methodology folder lives in a gitignored tree (e.g. `data/`), the PR must also copy the
script into the repo, e.g. `tools/test_integrity_gate.py`.

```yaml
  - repo: local
    hooks:
      - id: test-integrity
        name: test integrity (no weakened tests since branch point)
        entry: python3 tools/test_integrity_gate.py --staged
        language: system
        pass_filenames: false
        files: '(^tests/.*\.py$|(^|/)test_[^/]*\.py$|_test\.py$)'
```

In CI the default base needs `origin/development` fetched (`fetch-depth: 0` or an explicit
fetch); without it the gate exits 2, which is the intended fail-closed behaviour.

## Note for agent sessions (OpenClaw, Codex, Pi, Claude Code, Cursor, Copilot)

Once a test is confirmed RED, record the RED commit sha in the ticket doc and run the gate
with `--base <red-sha>` before claiming GREEN. A finding is not something to work around:
restore the test, or stop and ask the human. Only the human adds an allow-list line, and the
session says out loud which test is being weakened and why before it is added. Never edit
`.test-integrity-allow` on the agent's own initiative.

**In OpenClaw** the gate is a step the `methodology-plan` checklist and the "ticket work" standing order
name, plus the optional pre-commit hook above. The `git-gate` plugin could also run it on `git commit`
in a `before_tool_call` handler; not shipped here, untested.

**In Codex** the gate is a step the `methodology-plan` checklist names, plus the optional pre-commit hook
above. A `PreToolUse` hook matching `git commit` could run the gate and `exit 2` on findings; not shipped
here, untested.

**In Pi** there is no hook that fires on "claiming GREEN", so the gate is a step you run through
the `bash` tool (the `methodology-plan` checklist names it), plus the optional pre-commit hook
above. A Pi extension could block `git commit` while the gate fails — not shipped here, untested.
