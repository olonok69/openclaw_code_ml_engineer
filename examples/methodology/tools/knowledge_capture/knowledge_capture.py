#!/usr/bin/env python3
"""Shared-knowledge capture: item format, inventory, reconciliation, name list.

Design: data/changes/knowledge-capture/design.md. Stdlib only — this runs on macOS system
python3 and on Windows+WSL without a venv.

Durable knowledge (lesson / constraint / decision / convention) lives as ONE FILE PER ITEM under
data/changes/knowledge/<owner>/<YYYY-MM-DD>-<slug>.md. One writer per file is what makes the
bucket's last-writer-wins sync safe. Agent memory keeps personal, in-flight state only.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import socket
import subprocess
import sys
from datetime import date
from pathlib import Path
from typing import NamedTuple

TYPES = ("lesson", "constraint", "decision", "convention")
TOOLS = ("claude-code", "cursor", "codex", "openclaw", "human")
STATUSES = ("raw", "superseded")
DOMAINS = ("product", "methodology")
DISPOSITIONS = ("personal", "already-shared", "promote", "publish-needed")
KEYS = ("type", "title", "tickets", "areas", "domain", "owner", "origin_machine", "origin_tool",
        "origin_source", "created", "status", "supersedes")
LIST_KEYS = ("tickets", "areas", "domain", "supersedes")
FILENAME_RE = re.compile(r"^(\d{4}-\d{2}-\d{2})-([a-z0-9-]{3,60})\.md$")


class Item(NamedTuple):
    path: Path
    meta: dict[str, str | list[str]]
    body: str


class Source(NamedTuple):
    kind: str
    path: str
    sha256: str
    note: str


class NamesMissing(Exception):
    """The client-name list is missing or empty. An empty list blocks nothing — never pass."""


# --- item format ----------------------------------------------------------------

def _read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig").replace("\r\n", "\n").replace("\r", "\n")


def _parse_value(key: str, raw: str) -> str | list[str]:
    raw = raw.strip()
    if key in LIST_KEYS:
        if not (raw.startswith("[") and raw.endswith("]")):
            raise ValueError(f"{key}: expected a [flow, list]")
        inner = raw[1:-1].strip()
        return [v.strip().strip("'\"") for v in inner.split(",") if v.strip()] if inner else []
    return raw.strip("'\"")


def parse_item(path: Path) -> Item:
    text = _read_text(path)
    lines = text.split("\n")
    if not lines or lines[0].strip() != "---":
        raise ValueError("no front matter (first line must be ---)")
    try:
        end = next(i for i in range(1, len(lines)) if lines[i].strip() == "---")
    except StopIteration:
        raise ValueError("front matter not closed (second --- missing)") from None
    meta: dict[str, str | list[str]] = {}
    for ln in lines[1:end]:
        if not ln.strip():
            continue
        if ":" not in ln:
            raise ValueError(f"front matter line without 'key: value': {ln!r}")
        k, v = ln.split(":", 1)
        meta[k.strip()] = _parse_value(k.strip(), v)
    return Item(path, meta, "\n".join(lines[end + 1:]))


def validate_item(path: Path) -> list[str]:
    errs: list[str] = []
    m = FILENAME_RE.match(path.name)
    if not m:
        errs.append(f"{path}: filename must be YYYY-MM-DD-<slug>.md, slug [a-z0-9-]{{3,60}}")
    try:
        it = parse_item(path)
    except ValueError as e:
        return errs + [f"{path}: {e}"]
    for k in it.meta:
        if k not in KEYS:
            errs.append(f"{path}: unknown key '{k}'")
    for k in KEYS:
        if k not in it.meta:
            errs.append(f"{path}: missing key '{k}'")
    if it.meta.get("type") not in TYPES:
        errs.append(f"{path}: type must be one of {TYPES}")
    dom = it.meta.get("domain")
    if not (isinstance(dom, list) and dom and set(dom) <= set(DOMAINS) and len(set(dom)) == len(dom)):
        errs.append(f"{path}: domain must be a non-empty list of distinct values from {DOMAINS}"
                    " — e.g. [product], [methodology] or [product, methodology]")
    if it.meta.get("origin_tool") not in TOOLS:
        errs.append(f"{path}: origin_tool must be one of {TOOLS}")
    if it.meta.get("status") not in STATUSES:
        errs.append(f"{path}: status must be one of {STATUSES}")
    if not str(it.meta.get("title", "")).strip():
        errs.append(f"{path}: title is empty")
    if m and it.meta.get("created") != m.group(1):
        errs.append(f"{path}: created ({it.meta.get('created')}) != filename date ({m.group(1)})")
    if not it.body.strip():
        errs.append(f"{path}: body is empty")
    return errs


# --- owner / machine ---------------------------------------------------------------

def _git_email() -> str:
    try:
        return subprocess.run(["git", "config", "user.email"], capture_output=True, text=True,
                              check=False).stdout.strip()
    except OSError:
        return ""


def owner() -> str:
    env = os.environ.get("KNOWLEDGE_OWNER", "").strip()
    if env:
        return env.lower()
    email = _git_email()
    if not email or "@" not in email:
        raise SystemExit("ABORT: cannot derive owner — set git user.email or KNOWLEDGE_OWNER")
    return email.split("@", 1)[0].lower()


def machine(cfg: Path | None = None) -> str:
    """MACHINE_NAME from the sync config (data/changes/s3-sync/config.env), else the hostname.
    The unfilled template placeholder (`<short-name-for-this-machine>`) counts as unset."""
    cfg = cfg or Path(__file__).resolve().parents[2] / "s3-sync" / "config.env"
    if cfg.exists():
        for ln in _read_text(cfg).split("\n"):
            mm = re.match(r'^MACHINE_NAME="?([^"#]+)"?', ln.strip())
            if mm and "<" not in mm.group(1) and mm.group(1).strip():
                return mm.group(1).strip()
    return socket.gethostname()


def machine_slug(name: str | None = None) -> str:
    """The machine name as it appears in FILE names: lowercase, every other character run → '-'.
    ("Carol Example's PC" → "carol-example-s-pc"). The activity ledger keeps the raw name."""
    return re.sub(r"[^a-z0-9]+", "-", (name if name is not None else machine()).lower()).strip("-") or "machine"


# --- client names ------------------------------------------------------------------

def load_names(names_dir: Path) -> list[str]:
    """The shared folder of `*.txt` files, or a single flat list file (`.sanitise-names`)."""
    if not names_dir.exists():
        raise NamesMissing(f"client-name list missing: {names_dir}")
    seen: dict[str, str] = {}
    for f in ([names_dir] if names_dir.is_file() else sorted(names_dir.glob("*.txt"))):
        for ln in _read_text(f).split("\n"):
            n = ln.strip()
            if n and not n.startswith("#") and n.lower() not in seen:
                seen[n.lower()] = n
    if not seen:
        raise NamesMissing(f"client-name list is empty: {names_dir}")
    return sorted(seen.values(), key=str.lower)


def name_hits(text: str, names: list[str]) -> list[str]:
    """Whole-word, case-insensitive. `_` and `-` count as separators, so a name inside a
    file stem (`project_<name>_x.md`) or written with hyphens is still found."""
    norm = re.sub(r"[_\-]+", " ", text)
    hits = []
    for n in names:
        words = re.sub(r"[_\-]+", " ", n).split()
        pat = r"(?<![A-Za-z0-9])" + r"\s+".join(re.escape(w) for w in words) + r"(?![A-Za-z0-9])"
        if words and re.search(pat, norm, flags=re.IGNORECASE):
            hits.append(n)
    return hits


def names_rebuild(names_dir: Path, out_file: Path, tag: str | None = None) -> int:
    """Rebuild the local list from the shared folder. Names that exist only in the local list
    are never dropped silently: they are seeded into `<date>-<tag>-local.txt` in the shared
    folder (published at the next push, for review) and kept in the rebuilt list."""
    names = load_names(names_dir)
    known = {n.lower() for n in names}
    extra: list[str] = []
    if out_file.exists():
        for ln in _read_text(out_file).split("\n"):
            n = ln.strip()
            if n and not n.startswith("#") and n.lower() not in known:
                known.add(n.lower())
                extra.append(n)
    if extra:
        seed = names_dir / f"{date.today().isoformat()}-{tag or machine_slug()}-local.txt"
        old = [l for l in _read_text(seed).split("\n") if l.strip()] if seed.exists() else [
            "# Names found only in this machine's local list at rebuild time — review, keep or delete."]
        seed.write_text("\n".join(old + extra) + "\n", encoding="utf-8")
        print(f"WARNING: {len(extra)} local-only name(s) kept and seeded into {seed}", file=sys.stderr)
        names = sorted(names + extra, key=str.lower)
    out_file.write_text("".join(f"{n}\n" for n in names), encoding="utf-8")
    return len(names)


# --- reconciliation ----------------------------------------------------------------

def verify_report(report: Path) -> list[str]:
    text = _read_text(report)
    errs: list[str] = []
    m = re.search(r"^inventoried:\s*(\d+)\s*$", text, flags=re.MULTILINE)
    if not m:
        return [f"{report}: no 'inventoried: N' line"]
    declared = int(m.group(1))
    fm = re.search(r"^Sources FAILED[^:]*:\s*(.+)$", text, flags=re.MULTILINE)
    if fm and fm.group(1).strip() != "none":
        errs.append(f"{report}: probe failed for {fm.group(1).strip()} — re-run the inventory (re-login first)")
    rows = []
    for ln in text.split("\n"):
        cells = [c.strip() for c in ln.strip().strip("|").split("|")] if ln.strip().startswith("|") else []
        if len(cells) != 3 or cells[0] in ("source", "") or set(cells[0]) <= {"-"}:
            continue
        rows.append(cells)
    counts = {d: 0 for d in DISPOSITIONS}
    for src, disp, target in rows:
        if disp not in DISPOSITIONS:
            errs.append(f"{report}: '{src}' has disposition '{disp}' (must be one of {DISPOSITIONS})")
            continue
        counts[disp] += 1
        if disp in ("promote", "already-shared") and not target:
            errs.append(f"{report}: '{src}' is {disp} but has no target")
    if len(rows) != declared:
        errs.append(f"{report}: {len(rows)} rows but inventoried: {declared}")
    if not errs and sum(counts.values()) != declared:
        errs.append(f"{report}: counts {counts} do not add up to {declared}")
    return errs


def report_started(report: Path) -> bool:
    """True once any row has a disposition — a restarted capture must not lose that work."""
    for ln in _read_text(report).split("\n"):
        cells = [c.strip() for c in ln.strip().strip("|").split("|")]
        if len(cells) == 3 and cells[1] in DISPOSITIONS:
            return True
    return False


def report_counts(report: Path) -> dict[str, int]:
    counts = {d: 0 for d in DISPOSITIONS}
    for ln in _read_text(report).split("\n"):
        cells = [c.strip() for c in ln.strip().strip("|").split("|")]
        if len(cells) == 3 and cells[1] in counts:
            counts[cells[1]] += 1
    return counts



# --- inventory (Phase 1) ---------------------------------------------------------------

def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _slug(path: Path) -> str:
    return str(path).replace("/", "-")


def _src(kind: str, path: Path) -> Source:
    return Source(kind, str(path), _sha(path), "")


def _absent(kind: str) -> Source:
    return Source(kind, "", "", "absent")


def windows_homes() -> list[Path]:
    """Windows-side user homes when running under WSL (Cursor runs on the Windows side)."""
    try:
        is_wsl = "microsoft" in Path("/proc/version").read_text().lower()
    except OSError:
        is_wsl = False
    base = Path("/mnt/c/Users")
    if not is_wsl or not base.is_dir():
        return []
    skip = {"Public", "Default", "Default User", "All Users"}
    out = []
    for p in sorted(base.iterdir()):
        try:
            if p.is_dir() and p.name not in skip and (p / ".cursor").is_dir():
                out.append(p)
        except OSError:          # a restricted profile (e.g. defaultuser0) must not abort the inventory
            continue
    return out


def _external(cmd: list[str], cwd: Path) -> tuple[int, str]:
    """(returncode, stdout); a command that cannot run reports rc 127."""
    try:
        r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, check=False, timeout=900)
        return r.returncode, r.stdout
    except (OSError, subprocess.TimeoutExpired):
        return 127, ""


def parse_dry_uploads(text: str) -> list[str]:
    """Local paths from `aws s3 sync --dryrun` upload lines; paths may contain spaces."""
    out = []
    for ln in text.split("\n"):
        mm = re.match(r"^\(dryrun\) upload: (.+?) to s3://", ln.strip())
        if mm:
            out.append(mm.group(1))
    return out


def inventory(repo: Path, home: Path, win_homes: list[Path], run_external: bool = True) -> list[Source]:
    out: list[Source] = []

    def add(kind: str, found: list[Source]) -> None:
        out.extend(found if found else [_absent(kind)])

    slugs = {_slug(repo), _slug(repo.parent)}
    mem: list[Source] = []
    for slug in sorted(slugs):
        d = home / ".claude" / "projects" / slug / "memory"
        mem += [_src("claude-memory", f) for f in sorted(d.glob("*.md"))] if d.is_dir() else []
    add("claude-memory", mem)

    # Codex memories (off by default; `[features] memories = true`) are generated files under
    # $CODEX_HOME (default ~/.codex): memories/ on older homes, memories_v2/ on fresh ones. The file
    # layout inside is not documented, so every Markdown file is listed for a human to review.
    codex_home = Path(os.environ.get("CODEX_HOME", str(home / ".codex")))
    add("codex-memory", [_src("codex-memory", f) for d in ("memories", "memories_v2")
                         for f in sorted((codex_home / d).rglob("*.md"))])

    # OpenClaw memory is plain Markdown in the agent workspace: the curated MEMORY.md and the daily
    # notes memory/YYYY-MM-DD.md. Workspace: $OPENCLAW_WORKSPACE, else <state-dir>/workspace, where the
    # state dir is $OPENCLAW_STATE_DIR (default ~/.openclaw).
    oc_state = Path(os.environ.get("OPENCLAW_STATE_DIR", str(home / ".openclaw")))
    oc_ws = Path(os.environ.get("OPENCLAW_WORKSPACE", str(oc_state / "workspace")))
    add("openclaw-memory", [_src("openclaw-memory", f) for f in
                            ([oc_ws / "MEMORY.md"] if (oc_ws / "MEMORY.md").is_file() else [])
                            + sorted((oc_ws / "memory").rglob("*.md"))])

    homes = [home, *win_homes]
    add("cursor-user-rule", [_src("cursor-user-rule", f) for h in homes
                             for f in sorted((h / ".cursor" / "rules").glob("*.mdc"))])
    # Plans live in the user's home AND in the repo's own .cursor/plans (measured 2026-11-02 on a
    # Mac: 21 repo plans the home-only scan missed).
    add("cursor-plan", [_src("cursor-plan", f) for h in homes
                        for f in sorted((h / ".cursor" / "plans").glob("*.plan.md"))]
                       + [_src("cursor-plan", f) for f in sorted((repo / ".cursor" / "plans").glob("*.md"))])

    # .mdc is not a synced extension: the kit ships `rules-sha256.txt` ("<sha256>  <name>" lines)
    # for the rules the methodology ships. A repo rule not listed with the same hash is local.
    shipped: set[tuple[str, str]] = set()
    lst = repo / "data" / "changes" / "ai-agent-methodology" / "agent-kit" / "cursor" / "rules-sha256.txt"
    if lst.exists():
        for ln in _read_text(lst).split("\n"):
            parts = ln.split()
            if len(parts) == 2:
                shipped.add((parts[0], parts[1]))
    local_rules = [_src("cursor-repo-rule", f) for f in sorted((repo / ".cursor" / "rules").glob("*.mdc"))
                   if (_sha(f), f.name) not in shipped]
    add("cursor-repo-rule", local_rules)

    if not run_external:
        out += [Source("unpublished-data", "", "", "skipped"), Source("unpushed-git", "", "", "skipped")]
        return out

    s3 = repo / "data" / "changes" / "s3-sync"
    rc, dry = _external(["bash", "./data-push.sh", "--root", "changes"], s3) if (s3 / "data-push.sh").exists() else (0, "")
    if rc != 0:
        out.append(Source("unpublished-data", "", "", "probe-failed"))
    else:
        unpub = []
        for rel in parse_dry_uploads(dry):
            lp = Path(rel) if Path(rel).is_absolute() else (s3 / rel).resolve()
            unpub.append(Source("unpublished-data", str(lp), _sha(lp) if lp.exists() else "", ""))
        add("unpublished-data", unpub)

    rc, log = _external(["git", "log", "--branches", "--not", "--remotes", "--format=%h %D %s"], repo)
    if rc != 0:
        out.append(Source("unpushed-git", "", "", "probe-failed"))
    else:
        add("unpushed-git", [Source("unpushed-git", ln.split(" ", 1)[0], "", ln.split(" ", 1)[-1][:120])
                             for ln in log.split("\n") if ln.strip()])
    return out


def write_report_skeleton(srcs: list[Source], report: Path, owner_: str, machine_: str, tool: str) -> None:
    present = [s for s in srcs if s.note not in ("absent", "skipped", "probe-failed")]
    lines = [
        f"# Capture report — {owner_} on {machine_} ({tool}), {date.today().isoformat()}",
        "",
        "LOCAL ONLY — `_capture/` is never synced. Fill the disposition of every row:",
        f"one of {', '.join(DISPOSITIONS)}. `promote` and `already-shared` need a target path.",
        "",
        "Sources not present on this machine: "
        + (", ".join(sorted({s.kind for s in srcs if s.note == 'absent'})) or "none"),
        "Sources skipped: " + (", ".join(sorted({s.kind for s in srcs if s.note == 'skipped'})) or "none"),
        "Sources FAILED (probe did not run — fix and re-run the inventory): "
        + (", ".join(sorted({s.kind for s in srcs if s.note == 'probe-failed'})) or "none"),
        "",
        f"inventoried: {len(present)}",
        "",
        "| source | disposition | target |",
        "|---|---|---|",
    ]
    lines += [f"| {s.kind}:{s.path}{(' — ' + s.note) if s.note else ''} |  |  |" for s in present]
    report.parent.mkdir(parents=True, exist_ok=True)
    report.write_text("\n".join(lines) + "\n", encoding="utf-8")


# --- consolidation overlay (publisher-only) ------------------------------------------

_DUP_RE = re.compile(r"^-\s+(.+?)\s+→\s+keep\s+(\S+)\s*$")
_CONFLICT_RE = re.compile(r"^-\s+(\S+)\s+<>\s+(\S+?):\s+(.+?)(?:\s+\|\s+decision:\s*(.*))?$")


def consolidate_check(overlay: Path, knowledge_root: Path) -> tuple[list[str], int]:
    """Check an overlay: every path exists, `keep` is a member, every conflict has a decision
    field. Returns (errors, number of conflicts still `pending`). Item files are never edited
    by consolidation — the verdicts live only here."""
    errs, pending = check_overlay(overlay, knowledge_root)
    return errs, len(pending)


def check_overlay(overlay: Path, knowledge_root: Path) -> tuple[list[str], list[str]]:
    """As consolidate_check, but returns the pending conflict lines themselves (the nightly gate
    lists them in its alert)."""
    errs: list[str] = []
    pending: list[str] = []
    section = ""
    for n, ln in enumerate(_read_text(overlay).split("\n"), 1):
        st = ln.strip()
        if st.startswith("## "):
            section = st[3:].strip().lower()
            continue
        if not st.startswith("- "):
            continue
        where = f"{overlay.name}:{n}"
        if section == "duplicates":
            m = _DUP_RE.match(st)
            if not m:
                errs.append(f"{where}: expected '- a == b [== c] → keep a'")
                continue
            members = [x.strip() for x in m.group(1).split("==")]
            if len(members) < 2:
                errs.append(f"{where}: a duplicate group needs at least two items")
            if m.group(2) not in members:
                errs.append(f"{where}: keep '{m.group(2)}' is not one of the group")
            paths = members
        elif section == "conflicts":
            m = _CONFLICT_RE.match(st)
            if not m:
                errs.append(f"{where}: expected '- a <> b: <contradiction> | decision: <pending|text>'")
                continue
            if m.group(4) is None:
                errs.append(f"{where}: conflict has no '| decision:' field")
            elif m.group(4).strip().lower() in ("", "pending"):
                pending.append(st)
            paths = [m.group(1), m.group(2)]
        else:
            continue
        for rel in paths:
            if not (knowledge_root / rel).is_file():
                errs.append(f"{where}: item not found: {rel}")
    return errs, pending


# --- CLI ---------------------------------------------------------------------------

def _items(root: Path) -> list[Path]:
    return sorted(p for p in root.glob("*.md") if not p.name.startswith("CAPTURES") and p.name != "README.md")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="knowledge_capture.py")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("validate", help="validate every item in an owner folder")
    s.add_argument("dir", type=Path)
    s = sub.add_parser("names-check", help="client-name check over an owner folder's items")
    s.add_argument("dir", type=Path)
    s.add_argument("--names", type=Path, required=True)
    s = sub.add_parser("names-scan", help="client-name check over text on stdin (e.g. a staged diff)")
    s.add_argument("--names", type=Path, required=True)
    s = sub.add_parser("verify", help="check a capture report's counts reconcile")
    s.add_argument("report", type=Path)
    s = sub.add_parser("names-rebuild", help="rebuild .sanitise-names from sanitise-names.d/")
    s.add_argument("names_dir", type=Path)
    s.add_argument("out_file", type=Path)
    sub.add_parser("owner", help="print the owner this machine writes as")
    sub.add_parser("machine", help="print this machine's name as used in file names (slug)")
    s = sub.add_parser("consolidate-check", help="check a consolidation overlay")
    s.add_argument("overlay", type=Path)
    s = sub.add_parser("inventory", help="inventory local knowledge sources (writes _capture/)")
    s.add_argument("--dry-run", action="store_true",
                   help="skip the slow external probes (sync dry run, git); write the inventory only")
    s.add_argument("--tool", choices=TOOLS[:4], default="claude-code")
    a = ap.parse_args(argv)

    if a.cmd == "validate":
        errs = [e for p in _items(a.dir) for e in validate_item(p)]
        print("\n".join(errs) if errs else f"OK: {len(_items(a.dir))} item(s) valid in {a.dir}")
        return 1 if errs else 0
    if a.cmd == "names-check":
        try:
            names = load_names(a.names)
        except NamesMissing as e:
            print(f"ABORT: {e} — client-name check did NOT run; items must not be published")
            return 2
        bad = [(p, h) for p in _items(a.dir) if (h := name_hits(p.name + "\n" + _read_text(p), names))]
        for p, h in bad:
            print(f"BLOCKED: {p}: {', '.join(h)}")
        if not bad:
            print(f"OK names: {len(_items(a.dir))} item(s), {len(names)} name(s) checked")
        return 1 if bad else 0
    if a.cmd == "names-scan":
        try:
            names = load_names(a.names)
        except NamesMissing as e:
            print(f"ABORT: {e} — client-name check did NOT run")
            return 2
        bad = 0
        for no, ln in enumerate(sys.stdin, 1):
            h = name_hits(ln, names)
            if h:
                bad += 1
                print(f"BLOCKED line {no}: {', '.join(h)}")
        print(f"OK names ({len(names)} checked)" if not bad else f"BLOCKED: {bad} line(s) carry a client name")
        return 1 if bad else 0
    if a.cmd == "verify":
        errs = verify_report(a.report)
        print("\n".join(errs) if errs else f"OK: counts reconcile {report_counts(a.report)}")
        return 1 if errs else 0
    if a.cmd == "names-rebuild":
        try:
            n = names_rebuild(a.names_dir, a.out_file)
        except NamesMissing as e:
            print(f"WARNING: {e} — {a.out_file} not rebuilt")
            return 2
        print(f"client-name list: {n} name(s) -> {a.out_file}")
        return 0
    if a.cmd == "owner":
        print(owner())
        return 0
    if a.cmd == "machine":
        print(machine_slug())
        return 0
    if a.cmd == "consolidate-check":
        errs, pending = consolidate_check(a.overlay, a.overlay.resolve().parents[1])
        print("\n".join(errs) if errs else f"OK: overlay valid, {pending} conflict(s) pending a decision")
        return 1 if errs else 0
    if a.cmd == "inventory":
        repo = Path(__file__).resolve().parents[4]
        who, where, today = owner(), machine_slug(), date.today().isoformat()
        srcs = inventory(repo, Path.home(), windows_homes(), run_external=not a.dry_run)
        cap = repo / "data" / "changes" / "knowledge" / who / "_capture"
        cap.mkdir(parents=True, exist_ok=True)
        inv = cap / f"inventory-{where}-{today}.json"
        inv.write_text(json.dumps([s._asdict() for s in srcs], indent=1), encoding="utf-8")
        rep = cap / f"report-{where}-{today}.md"
        if rep.exists() and report_started(rep):
            print(f"report exists and is partly classified — not overwritten: {rep}")
        else:
            write_report_skeleton(srcs, rep, who, where, a.tool)
        by_kind: dict[str, int] = {}
        for s_ in srcs:
            if s_.note not in ("absent", "skipped"):
                by_kind[s_.kind] = by_kind.get(s_.kind, 0) + 1
        print(f"owner={who} machine={where} inventory -> {inv}")
        for k in ("claude-memory", "codex-memory", "openclaw-memory", "cursor-user-rule", "cursor-plan", "cursor-repo-rule",
                  "unpublished-data", "unpushed-git"):
            st = next((s_.note for s_ in srcs if s_.kind == k and s_.note), "")
            print(f"  {k:18} {by_kind.get(k, 0):4}  {st}")
        return 0
    raise SystemExit(f"unknown command {a.cmd}")


if __name__ == "__main__":
    sys.exit(main())
