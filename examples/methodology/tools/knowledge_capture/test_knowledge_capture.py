from pathlib import Path
import hashlib
import json

import pytest

import knowledge_capture as kc


def _item(tmp_path: Path, name: str = "2026-10-31-gates-call-real-code.md", **over: str) -> Path:
    meta = {
        "type": "lesson",
        "title": "Gates must call the real code",
        "tickets": "[TKT-1234]",
        "areas": "[review, testing]",
        "domain": "[methodology]",
        "owner": "alice",
        "origin_machine": "machine-a",
        "origin_tool": "claude-code",
        "origin_source": "memory/feedback_gate_must_call_real_code.md",
        "created": "2026-10-31",
        "status": "raw",
        "supersedes": "[]",
    }
    meta.update(over)
    lines = ["---", *(f"{k}: {v}" for k, v in meta.items() if v is not None), "---", "", "Body text."]
    p = tmp_path / name
    p.write_text("\n".join(lines) + "\n")
    return p


# --- Task 1: item format -----------------------------------------------------

def test_valid_item_passes(tmp_path: Path) -> None:
    assert kc.validate_item(_item(tmp_path)) == []


def test_parse_item_reads_lists(tmp_path: Path) -> None:
    it = kc.parse_item(_item(tmp_path))
    assert it.meta["tickets"] == ["TKT-1234"]
    assert it.meta["areas"] == ["review", "testing"]
    assert it.meta["supersedes"] == []
    assert it.body.strip() == "Body text."


def test_unknown_key_fails(tmp_path: Path) -> None:
    p = _item(tmp_path, colour="blue")
    errs = kc.validate_item(p)
    assert any("colour" in e for e in errs)


def test_missing_key_fails(tmp_path: Path) -> None:
    p = _item(tmp_path, owner=None)
    errs = kc.validate_item(p)
    assert any("owner" in e for e in errs)


def test_created_must_match_filename_date(tmp_path: Path) -> None:
    p = _item(tmp_path, created="2026-10-30")
    assert any("created" in e for e in kc.validate_item(p))


def test_bad_type_fails(tmp_path: Path) -> None:
    p = _item(tmp_path, type="rumour")
    assert any("type" in e for e in kc.validate_item(p))


def test_missing_domain_fails(tmp_path: Path) -> None:
    p = _item(tmp_path, domain=None)
    assert any("domain" in e for e in kc.validate_item(p))


def test_bad_domain_fails(tmp_path: Path) -> None:
    p = _item(tmp_path, domain="[product, tooling]")
    assert any("domain" in e for e in kc.validate_item(p))


@pytest.mark.parametrize("dom", ["[product]", "[methodology]", "[product, methodology]"])
def test_domain_list_values_pass(tmp_path: Path, dom: str) -> None:
    assert kc.validate_item(_item(tmp_path, domain=dom)) == []


def test_domain_is_a_list(tmp_path: Path) -> None:
    assert kc.parse_item(_item(tmp_path, domain="[product, methodology]")).meta["domain"] == [
        "product", "methodology"]
    assert any("domain" in e for e in kc.validate_item(_item(tmp_path, domain="product")))


def test_empty_domain_list_fails(tmp_path: Path) -> None:
    assert any("domain" in e for e in kc.validate_item(_item(tmp_path, domain="[]")))


def test_duplicate_domain_fails(tmp_path: Path) -> None:
    assert any("domain" in e for e in kc.validate_item(_item(tmp_path, domain="[product, product]")))


def test_bad_filename_fails(tmp_path: Path) -> None:
    p = _item(tmp_path, name="Gates.md")
    assert any("filename" in e for e in kc.validate_item(p))


def test_crlf_item_still_valid(tmp_path: Path) -> None:
    p = _item(tmp_path)
    p.write_bytes(p.read_bytes().replace(b"\n", b"\r\n"))
    assert kc.validate_item(p) == []


# --- owner -----------------------------------------------------------------------

def test_owner_from_env_overrides(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("KNOWLEDGE_OWNER", "Somebody")
    assert kc.owner() == "somebody"


def test_owner_from_git_email(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("KNOWLEDGE_OWNER", raising=False)
    monkeypatch.setattr(kc, "_git_email", lambda: "A.Person@Example.com")
    assert kc.owner() == "a.person"


# --- names -------------------------------------------------------------------------

def test_load_names_strips_crlf_and_blanks(tmp_path: Path) -> None:
    d = tmp_path / "names"
    d.mkdir()
    (d / "2026-10-31-a.txt").write_bytes(b"Acme\r\n\r\n  Zeta Fund  \r\n")
    (d / "2026-10-31-b.txt").write_text("acme\n")
    assert kc.load_names(d) == ["Acme", "Zeta Fund"]


def test_load_names_empty_raises(tmp_path: Path) -> None:
    d = tmp_path / "names"
    d.mkdir()
    (d / "x.txt").write_text("\n   \n")
    with pytest.raises(kc.NamesMissing):
        kc.load_names(d)


def test_load_names_missing_dir_raises(tmp_path: Path) -> None:
    with pytest.raises(kc.NamesMissing):
        kc.load_names(tmp_path / "nope")


def test_name_hits_case_insensitive_whole_word() -> None:
    assert kc.name_hits("the ACME fund", ["Acme"]) == ["Acme"]
    assert kc.name_hits("several acmes here", ["Acme"]) == []
    assert kc.name_hits("Zeta  Fund", ["Zeta Fund"]) == ["Zeta Fund"]


def test_names_rebuild_sorted_unique(tmp_path: Path) -> None:
    d = tmp_path / "names"
    d.mkdir()
    (d / "1.txt").write_text("Zeta\nacme\n")
    (d / "2.txt").write_text("Acme\n")
    out = tmp_path / ".sanitise-names"
    n = kc.names_rebuild(d, out)
    assert n == 2
    assert out.read_text() == "acme\nZeta\n"


# --- reconciliation ------------------------------------------------------------------

REPORT_OK = """# Capture report

inventoried: 3

| source | disposition | target |
|---|---|---|
| claude-memory:a.md | personal | |
| claude-memory:b.md | promote | knowledge/alice/2026-10-31-x.md |
| unpushed-git:abc123 | publish-needed | |
"""


def test_verify_counts_reconcile(tmp_path: Path) -> None:
    r = tmp_path / "report.md"
    r.write_text(REPORT_OK)
    assert kc.verify_report(r) == []


def test_verify_mismatch_fails(tmp_path: Path) -> None:
    r = tmp_path / "report.md"
    r.write_text(REPORT_OK.replace("inventoried: 3", "inventoried: 4"))
    assert kc.verify_report(r)


def test_verify_empty_disposition_fails(tmp_path: Path) -> None:
    r = tmp_path / "report.md"
    r.write_text(REPORT_OK.replace("| personal |", "|  |"))
    assert any("disposition" in e for e in kc.verify_report(r))


def test_verify_promote_needs_target(tmp_path: Path) -> None:
    r = tmp_path / "report.md"
    r.write_text(REPORT_OK.replace("knowledge/alice/2026-10-31-x.md", ""))
    assert any("target" in e for e in kc.verify_report(r))


# --- Task 2: inventory ---------------------------------------------------------------

def _tree(tmp_path: Path) -> tuple[Path, Path, Path]:
    repo = tmp_path / "ws" / "repo"
    (repo / "data" / "changes").mkdir(parents=True)
    home = tmp_path / "home"
    slug = str(repo.parent).replace("/", "-")
    mem = home / ".claude" / "projects" / slug / "memory"
    mem.mkdir(parents=True)
    (mem / "feedback_x.md").write_text("secret lesson text")
    (mem / "MEMORY.md").write_text("index")
    other = home / ".claude" / "projects" / "-some-other-project" / "memory"
    other.mkdir(parents=True)
    (other / "unrelated.md").write_text("not ours")
    win = tmp_path / "c" / "Users" / "Admin"
    (win / ".cursor" / "rules").mkdir(parents=True)
    (win / ".cursor" / "rules" / "mine.mdc").write_text("rule")
    (win / ".cursor" / "plans").mkdir(parents=True)
    (win / ".cursor" / "plans" / "p.plan.md").write_text("plan")
    return repo, home, win


def test_finds_claude_memory_for_workspace_only(tmp_path: Path) -> None:
    repo, home, win = _tree(tmp_path)
    srcs = kc.inventory(repo, home, [win], run_external=False)
    mem = [s for s in srcs if s.kind == "claude-memory"]
    assert sorted(Path(s.path).name for s in mem) == ["MEMORY.md", "feedback_x.md"]


def test_finds_openclaw_workspace_memory(tmp_path: Path, monkeypatch) -> None:
    repo, home, win = _tree(tmp_path)
    monkeypatch.delenv("OPENCLAW_STATE_DIR", raising=False)
    monkeypatch.delenv("OPENCLAW_WORKSPACE", raising=False)
    ws = home / ".openclaw" / "workspace"
    (ws / "memory").mkdir(parents=True)
    (ws / "MEMORY.md").write_text("curated")
    (ws / "memory" / "2026-12-10.md").write_text("daily note")
    (ws / "AGENTS.md").write_text("standing orders are not memory")
    srcs = kc.inventory(repo, home, [], run_external=False)
    found = sorted(Path(s.path).name for s in srcs if s.kind == "openclaw-memory" and s.note != "absent")
    assert found == ["2026-12-10.md", "MEMORY.md"]


def test_openclaw_memory_absent_is_reported(tmp_path: Path, monkeypatch) -> None:
    repo, home, win = _tree(tmp_path)
    monkeypatch.delenv("OPENCLAW_STATE_DIR", raising=False)
    monkeypatch.delenv("OPENCLAW_WORKSPACE", raising=False)
    srcs = kc.inventory(repo, home, [], run_external=False)
    assert [s.note for s in srcs if s.kind == "openclaw-memory"] == ["absent"]


def test_finds_cursor_rules_and_plans_on_windows_home(tmp_path: Path) -> None:
    repo, home, win = _tree(tmp_path)
    srcs = kc.inventory(repo, home, [win], run_external=False)
    kinds = {s.kind for s in srcs if s.note != "absent"}
    assert {"cursor-user-rule", "cursor-plan"} <= kinds


def test_finds_cursor_plans_in_the_repo(tmp_path: Path) -> None:
    repo, home, win = _tree(tmp_path)
    plans = repo / ".cursor" / "plans"
    plans.mkdir(parents=True)
    (plans / "a.plan.md").write_text("repo plan a")
    (plans / "b.md").write_text("repo plan b")
    srcs = kc.inventory(repo, home, [], run_external=False)
    found = sorted(Path(s.path).name for s in srcs if s.kind == "cursor-plan" and s.note != "absent")
    assert found == ["a.plan.md", "b.md"]


def test_repo_and_home_plans_both_found(tmp_path: Path) -> None:
    repo, home, win = _tree(tmp_path)
    (repo / ".cursor" / "plans").mkdir(parents=True)
    (repo / ".cursor" / "plans" / "r.plan.md").write_text("repo plan")
    srcs = kc.inventory(repo, home, [win], run_external=False)
    found = sorted(Path(s.path).name for s in srcs if s.kind == "cursor-plan" and s.note != "absent")
    assert found == ["p.plan.md", "r.plan.md"]


def test_unpublished_probe_runs_script_through_bash(tmp_path: Path, monkeypatch) -> None:
    """S3 keeps no file modes: after a pull the sync scripts may lack the execute bit."""
    repo, home, win = _tree(tmp_path)
    s3 = repo / "data" / "changes" / "s3-sync"
    s3.mkdir(parents=True)
    (s3 / "data-push.sh").write_text("#!/bin/bash\n")
    (s3 / "data-push.sh").chmod(0o644)
    calls = []
    monkeypatch.setattr(kc, "_external", lambda cmd, cwd: (calls.append(cmd), (0, ""))[1])
    kc.inventory(repo, home, [], run_external=True)
    push = next(c for c in calls if any("data-push.sh" in x for x in c))
    assert push[0] == "bash"


def test_absent_kinds_recorded(tmp_path: Path) -> None:
    repo, home, win = _tree(tmp_path)
    srcs = kc.inventory(repo, home, [], run_external=False)
    absent = {s.kind for s in srcs if s.note == "absent"}
    assert {"cursor-user-rule", "cursor-plan", "cursor-repo-rule"} <= absent


def test_inventory_stores_hash_not_content(tmp_path: Path) -> None:
    repo, home, win = _tree(tmp_path)
    srcs = kc.inventory(repo, home, [win], run_external=False)
    blob = json.dumps([s._asdict() for s in srcs])
    assert "secret lesson text" not in blob
    fx = next(s for s in srcs if s.path.endswith("feedback_x.md"))
    assert fx.sha256 == hashlib.sha256(b"secret lesson text").hexdigest()


def test_cursor_repo_rule_only_when_differs_from_kit(tmp_path: Path) -> None:
    repo, home, win = _tree(tmp_path)
    rules = repo / ".cursor" / "rules"
    rules.mkdir(parents=True)
    (rules / "same.mdc").write_text("shipped")
    (rules / "local.mdc").write_text("my own")
    kit = repo / "data" / "changes" / "ai-agent-methodology" / "agent-kit" / "cursor"
    kit.mkdir(parents=True)
    # .mdc is not a synced extension, so the kit ships a checksum list instead of the rule files
    (kit / "rules-sha256.txt").write_text(hashlib.sha256(b"shipped").hexdigest() + "  same.mdc\n")
    srcs = kc.inventory(repo, home, [], run_external=False)
    names = [Path(s.path).name for s in srcs if s.kind == "cursor-repo-rule" and s.note != "absent"]
    assert names == ["local.mdc"]


def test_report_skeleton_lists_every_source(tmp_path: Path) -> None:
    repo, home, win = _tree(tmp_path)
    srcs = kc.inventory(repo, home, [win], run_external=False)
    report = tmp_path / "report.md"
    kc.write_report_skeleton(srcs, report, owner_="alice", machine_="m1", tool="claude-code")
    text = report.read_text()
    present = [s for s in srcs if s.note not in ("absent", "skipped")]
    assert f"inventoried: {len(present)}" in text
    for s in present:
        assert s.path in text
    # skeleton has empty dispositions, so it must NOT verify yet
    assert kc.verify_report(report)


# --- Task 5: consolidation overlay -----------------------------------------------

def _kroot(tmp_path: Path) -> Path:
    root = tmp_path / "knowledge"
    for who, slug in (("alice", "a-lesson"), ("bob", "b-lesson"), ("carol", "c-rule")):
        d = root / who
        d.mkdir(parents=True, exist_ok=True)
        (d / f"2026-10-31-{slug}.md").write_text("x")
    return root


OVERLAY = """# Consolidation 2026-11-02

## Duplicates

- alice/2026-10-31-a-lesson.md == bob/2026-10-31-b-lesson.md → keep alice/2026-10-31-a-lesson.md

## Conflicts

- alice/2026-10-31-a-lesson.md <> carol/2026-10-31-c-rule.md: one says always X, the other never X | decision: pending
"""


def test_overlay_valid(tmp_path: Path) -> None:
    root = _kroot(tmp_path)
    ov = tmp_path / "ov.md"
    ov.write_text(OVERLAY)
    errs, pending = kc.consolidate_check(ov, root)
    assert errs == [] and pending == 1


def test_overlay_paths_must_exist(tmp_path: Path) -> None:
    root = _kroot(tmp_path)
    ov = tmp_path / "ov.md"
    ov.write_text(OVERLAY.replace("bob/2026-10-31-b-lesson.md", "bob/2026-10-31-gone.md"))
    errs, _ = kc.consolidate_check(ov, root)
    assert any("gone" in e for e in errs)


def test_keep_must_be_member(tmp_path: Path) -> None:
    root = _kroot(tmp_path)
    ov = tmp_path / "ov.md"
    ov.write_text(OVERLAY.replace("→ keep alice/2026-10-31-a-lesson.md", "→ keep carol/2026-10-31-c-rule.md"))
    errs, _ = kc.consolidate_check(ov, root)
    assert any("keep" in e for e in errs)


def test_conflict_needs_decision_field(tmp_path: Path) -> None:
    root = _kroot(tmp_path)
    ov = tmp_path / "ov.md"
    ov.write_text(OVERLAY.replace(" | decision: pending", ""))
    errs, _ = kc.consolidate_check(ov, root)
    assert any("decision" in e for e in errs)


def test_check_overlay_returns_the_pending_conflict_lines(tmp_path: Path) -> None:
    """The nightly gate names the undecided conflicts in its alert, so it needs the lines, not a count."""
    root = _kroot(tmp_path)
    ov = tmp_path / "ov.md"
    ov.write_text(OVERLAY)
    errs, pending = kc.check_overlay(ov, root)
    assert errs == []
    assert pending == ["- alice/2026-10-31-a-lesson.md <> carol/2026-10-31-c-rule.md: "
                       "one says always X, the other never X | decision: pending"]
    ov.write_text(OVERLAY.replace("decision: pending", "decision: keep alice's"))
    assert kc.check_overlay(ov, root) == ([], [])


def test_pending_conflicts_counted(tmp_path: Path) -> None:
    root = _kroot(tmp_path)
    ov = tmp_path / "ov.md"
    ov.write_text(OVERLAY.replace("decision: pending", "decision: keep alice's, owner of c to supersede"))
    errs, pending = kc.consolidate_check(ov, root)
    assert errs == [] and pending == 0


# --- review fix pass 2026-10-31 -------------------------------------------------------

def test_name_hits_through_underscores_and_hyphens() -> None:
    assert kc.name_hits("origin_source: memory/project_acme_corp_upload.md", ["Acme Corp"]) == ["Acme Corp"]
    assert kc.name_hits("see acme-corp notes", ["Acme Corp"]) == ["Acme Corp"]
    assert kc.name_hits("memory/project_acme_x.md", ["Acme"]) == ["Acme"]
    assert kc.name_hits("acmes are fine", ["Acme"]) == []


def test_names_check_flags_name_in_filename(tmp_path: Path) -> None:
    d = tmp_path / "items"
    d.mkdir()
    _item(d, name="2026-10-31-acme-upload-lesson.md")
    nd = tmp_path / "names"
    nd.mkdir()
    (nd / "a.txt").write_text("Acme\n")
    assert kc.main(["names-check", str(d), "--names", str(nd)]) != 0


def test_load_names_strips_utf8_bom(tmp_path: Path) -> None:
    (tmp_path / "a.txt").write_bytes("﻿Acme\nBeta\n".encode("utf-8"))
    assert kc.load_names(tmp_path) == ["Acme", "Beta"]


def test_names_rebuild_keeps_local_only_names(tmp_path: Path) -> None:
    nd = tmp_path / "names"
    nd.mkdir()
    (nd / "2026-10-31-m1.txt").write_text("Acme\n")
    out = tmp_path / ".sanitise-names"
    out.write_text("Acme\nLocalOnly\n")
    n = kc.names_rebuild(nd, out, tag="m2")
    assert n == 2
    assert "LocalOnly" in out.read_text()
    seeded = list(nd.glob("*-m2-local.txt"))
    assert len(seeded) == 1 and "LocalOnly" in seeded[0].read_text()


def test_parse_dry_uploads_keeps_paths_with_spaces() -> None:
    text = "(dryrun) upload: ../a b/c d.docx to s3://bkt/p/a b/c d.docx\n(dryrun) upload: x.md to s3://bkt/x.md\n"
    assert kc.parse_dry_uploads(text) == ["../a b/c d.docx", "x.md"]


def test_failed_probe_is_not_absent_and_verify_refuses(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    repo = tmp_path / "repo"
    s3 = repo / "data" / "changes" / "s3-sync"
    s3.mkdir(parents=True)
    (s3 / "data-push.sh").write_text("#!/bin/sh\nexit 2\n")
    monkeypatch.setattr(kc, "_external", lambda cmd, cwd: (2, ""))
    srcs = kc.inventory(repo, tmp_path / "home", [], run_external=True)
    probe = [s for s in srcs if s.kind == "unpublished-data"]
    assert probe and probe[0].note == "probe-failed"
    rep = tmp_path / "report.md"
    kc.write_report_skeleton(srcs, rep, "o", "m", "cursor")
    assert any("probe" in e for e in kc.verify_report(rep))


def test_per_machine_captures_file_is_not_an_item(tmp_path: Path) -> None:
    _item(tmp_path)
    (tmp_path / "CAPTURES-machine-a.md").write_text("# Knowledge captures\n")
    assert kc.main(["validate", str(tmp_path)]) == 0


def test_machine_slug_is_filename_safe() -> None:
    assert kc.machine_slug("Carol Example's PC") == "carol-example-s-pc"
    assert kc.machine_slug("dave-mac") == "dave-mac"
    assert kc.machine_slug("machine-a") == "machine-a"


def test_machine_rejects_placeholder(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    cfg = tmp_path / "config.env"
    cfg.write_text('MACHINE_NAME="<short-name-for-this-machine>"\n')
    monkeypatch.setattr(kc.socket, "gethostname", lambda: "Host-1")
    assert kc.machine(cfg) == "Host-1"
    cfg.write_text('MACHINE_NAME="machine-a"\n')
    assert kc.machine(cfg) == "machine-a"


def test_report_started_detects_filled_rows(tmp_path: Path) -> None:
    rep = tmp_path / "r.md"
    rep.write_text("inventoried: 1\n\n| source | disposition | target |\n|---|---|---|\n| claude-memory:/x.md |  |  |\n")
    assert kc.report_started(rep) is False
    rep.write_text("inventoried: 1\n\n| source | disposition | target |\n|---|---|---|\n| claude-memory:/x.md | personal |  |\n")
    assert kc.report_started(rep) is True


def test_cli_machine_prints_slug(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    monkeypatch.setattr(kc, "machine", lambda cfg=None: "Carol Example's PC")
    assert kc.main(["machine"]) == 0
    assert capsys.readouterr().out.strip() == "carol-example-s-pc"


def test_names_scan_stdin_whole_word_only(tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
                                          capsys: pytest.CaptureFixture[str]) -> None:
    import io
    nd = tmp_path / "names"
    nd.mkdir()
    (nd / "a.txt").write_text("Acmefirm\nZephyrcap\n")
    monkeypatch.setattr("sys.stdin", io.StringIO("+taking shares of logic\n"))
    assert kc.main(["names-scan", "--names", str(nd)]) == 0
    monkeypatch.setattr("sys.stdin", io.StringIO("+a fixture from acmefirm_gump\n"))
    assert kc.main(["names-scan", "--names", str(nd)]) == 1
    assert "Acmefirm" in capsys.readouterr().out


def test_names_scan_accepts_flat_list_file(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    import io
    f = tmp_path / ".sanitise-names"
    f.write_text("Zephyrcap\n")
    monkeypatch.setattr("sys.stdin", io.StringIO("Zephyrcap Capital\n"))
    assert kc.main(["names-scan", "--names", str(f)]) == 1
    (tmp_path / "empty").write_text("")
    assert kc.main(["names-scan", "--names", str(tmp_path / "empty")]) == 2
