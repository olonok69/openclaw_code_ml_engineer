#!/usr/bin/env python
"""Build `presentation/OpenClaw_Presentation.pptx` — the OpenClaw course deck (English).

    uv run --with python-pptx --with pillow python presentation/build_pptx_openclaw.py
    # or: pip install python-pptx pillow && python presentation/build_pptx_openclaw.py

37 slides 16:9 in three parts (1 OpenClaw · 2 methodology · 3 ticket knowledge graph).
Slide 35 embeds `presentation/kg_graph.png`, produced by `capture_kg_graph.py`.
Page numbers come from the slide's position in `SLIDES` (the `page` arguments of the
`slide_NN()` functions are historical names, not the printed number).

Adapted from the Codex volume's `build_pptx_codex.py`: the visual system and the components
are unchanged; only the content layer (one `slide_NN()` per slide) differs. Every OpenClaw
claim comes from `docs/research/OPENCLAW_FINDINGS_2026-12-10.md` (OpenClaw 2026.12.7,
verified 2026-12-10). OpenClaw ships date-versioned releases, re-check before reuse.

The file is organized in three layers:

1. **Visual system** — shared palette, type, and geometry (`CHROME`).
2. **Components** — `rect`, `tb`, `card`, `code_block`, `quote`… Each reproduces
   a pattern used across the deck; measurements match the original design.
3. **Content** — one `slide_NN()` function per slide. To edit the deck, change
   those: text lives in component calls, not in the components.
"""

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu, Inches, Pt

HERE = Path(__file__).resolve().parent
OUT = HERE / "OpenClaw_Presentation.pptx"
KG_IMAGE = HERE / "kg_graph.png"

# --------------------------------------------------------------------------- #
# 1. Visual system
# --------------------------------------------------------------------------- #

BG = "0F141A"       # slide background
PANEL = "1A212B"    # cards / panels
BORDER = "2E3948"   # panel border
CODE_BG = "0A0E13"  # code blocks
BAND = "222B38"     # quote band and highlights
TEXT = "E8EAED"     # primary text
MUTED = "9AA4B2"    # secondary text
DIM = "66707E"      # footer
ACCENT = "D97757"   # coral — Part 1 and gates
BLUE = "7AA2C7"     # Part 2
GREEN = "8CC28C"    # Part 3 and "this is good"

UI = "Segoe UI"
MONO = "Consolas"

SLIDE_W, SLIDE_H = 13.333, 7.5
FOOTER = "OpenClaw · Course / Workshop"

THIN = Pt(0.75)  # normal border
THICK = Pt(1.0)  # emphasis border


def In(v):
    """Inches → EMU, accepting fractions."""
    return Emu(int(round(v * 914400)))


def R(text, size, color, bold=False, font=UI):
    """Run spec: (text, size, color, bold, font)."""
    return (text, size, color, bold, font)


# --------------------------------------------------------------------------- #
# 2. Components
# --------------------------------------------------------------------------- #


def rect(slide, x, y, w, h, fill, border=None, border_w=THIN):
    """Rectangle with no shadow. `fill=None` => transparent."""
    sh = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, In(x), In(y), In(w), In(h))
    if fill is None:
        sh.fill.background()
    else:
        sh.fill.solid()
        sh.fill.fore_color.rgb = RGBColor.from_string(fill)
    if border is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = RGBColor.from_string(border)
        sh.line.width = border_w
    sh.shadow.inherit = False
    return sh


def tb(slide, x, y, w, h, paras, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP,
       sa=4, ls=1.0):
    """Text box with no margins. `paras` is a list of lists of `R(...)` runs."""
    box = slide.shapes.add_textbox(In(x), In(y), In(w), In(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    for i, runs in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(sa)
        p.space_before = Pt(0)
        p.line_spacing = ls
        for text, size, color, bold, font in runs:
            run = p.add_run()
            run.text = text
            run.font.name = font
            run.font.size = Pt(size)
            run.font.bold = bold
            run.font.color.rgb = RGBColor.from_string(color)
    return box


def line(slide, x, y, w, h, runs, **kw):
    """Shortcut for a single-paragraph text box."""
    return tb(slide, x, y, w, h, [runs], **kw)


# --- slide chrome ----------------------------------------------------------- #


def new_slide(prs, banded=False):
    """Background + side chrome. `banded` = top/bottom stripes (title and
    part dividers); otherwise left vertical bar (content slides)."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])  # Blank
    rect(slide, -0.1, -0.1, 13.53, SLIDE_H + 0.2, BG)
    if banded:
        rect(slide, 0, 0, SLIDE_W, 0.16, ACCENT)
        rect(slide, 0, SLIDE_H - 0.16, SLIDE_W, 0.16, ACCENT)
    else:
        rect(slide, 0, 0, 0.22, SLIDE_H, ACCENT)
    return slide


def page_number(slide, n):
    line(slide, 11.8, 7.02, 1.2, 0.35, [R(str(n), 9.5, DIM, True)], align=PP_ALIGN.RIGHT)


def chrome(prs, eyebrow, title, page=None):
    """Content slide: left bar, eyebrow, title, rule, and footer.
    The printed page number is the slide's position in the deck."""
    slide = new_slide(prs)
    line(slide, 0.7, 0.55, 11.0, 0.4, [R(eyebrow, 12, ACCENT, True)])
    line(slide, 0.68, 0.92, 12.0, 1.1, [R(title, 30, TEXT, True)])
    rect(slide, 0.72, 1.72, 1.1, 0.045, ACCENT)
    line(slide, 0.7, 7.02, 8.0, 0.35, [R(FOOTER, 9.5, DIM)])
    page_number(slide, len(prs.slides))
    return slide


def part_divider(prs, part, title, subtitle, chips, page=None):
    """Part divider: stripes, part number, large title, and index chips."""
    slide = new_slide(prs, banded=True)
    line(slide, 1.0, 1.3, 11.0, 0.5, [R(part, 16, ACCENT, True)])
    line(slide, 0.95, 1.8, 11.5, 1.2, [R(title, 44, TEXT, True)])
    rect(slide, 1.02, 2.85, 1.4, 0.05, ACCENT)
    line(slide, 1.0, 3.05, 11.3, 0.6, [R(subtitle, 15, MUTED)], ls=1.1)
    for i, text in enumerate(chips):
        x = 1.0 if i % 2 == 0 else 7.0
        y = 3.85 + 0.62 * (i // 2)
        rect(slide, x, y, 5.7, 0.52, PANEL, BORDER)
        line(slide, x + 0.25, y + 0.05, 5.3, 0.42, [R(text, 12.5, TEXT)],
             anchor=MSO_ANCHOR.MIDDLE)
    page_number(slide, len(prs.slides))
    return slide


# --- reusable blocks -------------------------------------------------------- #


def quote(slide, text, y=6.35):
    """Closing quote band at the foot of the slide."""
    rect(slide, 0.7, y, 11.95, 0.52, BAND, BORDER)
    rect(slide, 0.7, y, 0.09, 0.52, ACCENT)
    line(slide, 0.95, y + 0.03, 11.6, 0.46,
         [R("“ ", 13, ACCENT, True), R(text, 12.5, TEXT), R(" ”", 13, ACCENT, True)],
         anchor=MSO_ANCHOR.MIDDLE)


def panel(slide, x, y, w, h, border=BORDER, border_w=THIN, fill=PANEL):
    return rect(slide, x, y, w, h, fill, border, border_w)


def bullets(slide, x, y, w, h, items, color, size=11.5, ls=1.05):
    """List with ▸ marker in the section color."""
    paras = [[R("▸  ", size, color, True), R(t, size, TEXT)] for t in items]
    return tb(slide, x, y, w, h, paras, sa=6, ls=ls)


def card(slide, x, y, w, h, title, items, color, items_h, size=11.5):
    """Panel with colored header + bullet list."""
    panel(slide, x, y, w, h)
    line(slide, x + 0.3, y + 0.22, w - 0.5, 0.4, [R(title, 14, color, True)])
    bullets(slide, x + 0.3, y + 0.72, w - 0.55, items_h, items, color, size)


def num_card(slide, x, y, w, h, badge, title, desc, desc_h):
    """Card with square badge (number, letter, or icon) + title + description."""
    panel(slide, x, y, w, h)
    rect(slide, x + 0.22, y + 0.22, 0.5, 0.5, ACCENT)
    line(slide, x + 0.22, y + 0.24, 0.5, 0.46, [R(badge, 15, BG, True)],
         align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    line(slide, x + 0.9, y + 0.16, w - 1.05, 0.4, [R(title, 14.5, TEXT, True)])
    line(slide, x + 0.9, y + 0.5, w - 1.05, desc_h, [R(desc, 11, MUTED)], ls=1.02)


def code_block(slide, x, y, w, h, lines):
    """Code block: dark box + monospace lines.

    `lines` is a list of strings or `(text, color)` tuples — color is used
    for gray comments.
    """
    rect(slide, x, y, w, h, CODE_BG, BORDER)
    paras = []
    for item in lines:
        text, color = item if isinstance(item, tuple) else (item, TEXT)
        paras.append([R(text, 11.5, color, font=MONO)])
    tb(slide, x + 0.28, y + 0.2, w - 0.5, h - 0.35, paras, sa=2, ls=1.12)


def label(slide, x, y, w, text, color=BLUE, size=11):
    """Small label above a block."""
    return line(slide, x, y, w, 0.3, [R(text, size, color, True)])


def stack_row(slide, y, name, desc, note, x=0.7, w=7.6, h=0.48):
    """Stacked row (context anatomy): name · description · note on the right."""
    panel(slide, x, y, w, h)
    line(slide, x + 0.25, y + 0.04, 2.6, 0.4, [R(name, 11.5, BLUE, True)],
         anchor=MSO_ANCHOR.MIDDLE)
    line(slide, 3.6, y + 0.04, 4.0, 0.4, [R(desc, 10.5, TEXT)], anchor=MSO_ANCHOR.MIDDLE)
    line(slide, 7.35, y + 0.04, 0.85, 0.4, [R(note, 9.0, MUTED)],
         align=PP_ALIGN.RIGHT, anchor=MSO_ANCHOR.MIDDLE)


def flag_row(slide, y, verdict, headline, detail):
    """Wide row with colored left tab (green = good, coral = watch out)."""
    color = GREEN if verdict else ACCENT
    panel(slide, 0.7, y, 11.95, 0.58)
    rect(slide, 0.7, y, 0.08, 0.58, color)
    line(slide, 0.95, y + 0.05, 4.6, 0.48, [R(headline, 11.5, color, True)],
         anchor=MSO_ANCHOR.MIDDLE)
    line(slide, 5.7, y + 0.05, 6.8, 0.48, [R(detail, 11.5, TEXT)],
         anchor=MSO_ANCHOR.MIDDLE)


def step_row(slide, y, label_text, detail):
    """Real-example row: stage + what happened."""
    panel(slide, 0.7, y, 11.95, 0.48)
    rect(slide, 0.7, y, 0.08, 0.48, ACCENT)
    line(slide, 0.95, y + 0.04, 2.4, 0.4, [R(label_text, 11.5, BLUE, True)],
         anchor=MSO_ANCHOR.MIDDLE)
    line(slide, 3.5, y + 0.04, 9.0, 0.4, [R(detail, 11, TEXT)], anchor=MSO_ANCHOR.MIDDLE)


def tool_row(slide, y, phase, tool, note, highlight=False):
    """Tool-prevalence row: phase · tool · cost."""
    if highlight:
        panel(slide, 0.7, y, 11.95, 0.5, border=ACCENT, border_w=THICK, fill=BAND)
    else:
        panel(slide, 0.7, y, 11.95, 0.5)
    line(slide, 0.95, y + 0.05, 2.9, 0.4,
         [R(phase, 11.5, ACCENT if highlight else BLUE, True)], anchor=MSO_ANCHOR.MIDDLE)
    line(slide, 3.95, y + 0.05, 7.0, 0.4, [R(tool, 11.5, TEXT)], anchor=MSO_ANCHOR.MIDDLE)
    line(slide, 11.1, y + 0.05, 1.4, 0.4, [R(note, 9.5, MUTED)],
         align=PP_ALIGN.RIGHT, anchor=MSO_ANCHOR.MIDDLE)


def compare_row(slide, y, field, left, right):
    """Comparative table row: two options side by side."""
    panel(slide, 0.7, y, 11.95, 0.52)
    line(slide, 0.95, y + 0.05, 3.3, 0.42, [R(field, 11.5, TEXT, True)],
         anchor=MSO_ANCHOR.MIDDLE)
    line(slide, 4.6, y + 0.05, 3.7, 0.42, [R(left, 11, MUTED)],
         align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    line(slide, 8.6, y + 0.05, 3.7, 0.42, [R(right, 11, MUTED)],
         align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)


def flow_step(slide, x, y, number, text, gate=False):
    """Step in the 11-stage flow. Coral stages are gates."""
    panel(slide, x, y, 5.85, 0.56,
          border=ACCENT if gate else BORDER, border_w=THICK if gate else THIN)
    rect(slide, x + 0.14, y + 0.11, 0.34, 0.34, ACCENT if gate else BAND)
    line(slide, x + 0.14, y + 0.11, 0.34, 0.34,
         [R(number, 11, BG if gate else TEXT, True)],
         align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    line(slide, x + 0.62, y + 0.06, 5.1, 0.46, [R(text, 11.5, TEXT)],
         anchor=MSO_ANCHOR.MIDDLE)


def summary_card(slide, x, y, number, title, desc, color):
    """Compact closing card."""
    panel(slide, x, y, 5.85, 0.85)
    rect(slide, x + 0.2, y + 0.18, 0.44, 0.44, color)
    line(slide, x + 0.2, y + 0.19, 0.44, 0.42, [R(number, 13, BG, True)],
         align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    line(slide, x + 0.8, y + 0.1, 5.0, 0.35, [R(title, 12.5, TEXT, True)])
    line(slide, x + 0.8, y + 0.43, 5.0, 0.38, [R(desc, 10, MUTED)])


# --------------------------------------------------------------------------- #
# 3. Content — one function per slide
# --------------------------------------------------------------------------- #


def slide_01(prs):
    """Title slide."""
    slide = new_slide(prs, banded=True)
    line(slide, 1.0, 1.4, 11.0, 0.5,
         [R("COURSE / WORKSHOP · DEVELOPER TOOLING", 14, ACCENT, True)])
    tb(slide, 0.95, 2.0, 11.5, 2.0, [
        [R("OpenClaw", 60, TEXT, True)],
        [R("an agent that never logs off, ", 26, MUTED), R("the same discipline", 26, TEXT, True)],
    ], sa=10)
    rect(slide, 1.02, 4.2, 1.4, 0.05, ACCENT)
    tb(slide, 1.0, 4.45, 11.5, 1.7, [
        [R("PART 1 — ", 15, ACCENT, True),
         R("OpenClaw: install · the Gateway · workspace and memory · permissions · standing "
           "orders · MCP · skills · sub-agents, ACP and worktrees · plugin hooks · automations",
           13.5, MUTED)],
        [R("PART 2 — ", 15, BLUE, True),
         R("The methodology (tool-agnostic): gated flow · CodeGraph / Serena / GSD · "
           "transfer to OpenClaw · ops (machine-sync + S3)", 13.5, MUTED)],
        [R("PART 3 — ", 15, GREEN, True),
         R("The ticket knowledge graph, built with graphify: pipeline, "
           "skills kg / kg-refresh, and the real graph", 13.5, MUTED)],
    ], sa=8)
    line(slide, 1.0, 6.7, 11.0, 0.4,
         [R("Course volume 6, the last of the series (after Claude Code, Cursor, Pi, GitHub "
            "Copilot and Codex): verified on 2026-12-10 against OpenClaw 2026.12.7.", 11, DIM)])


def slide_02(prs):
    """Agenda."""
    slide = chrome(prs, "AGENDA", "One course, three parts", 2)

    def column(x, y0, heading, color, items):
        line(slide, x, y0, 5.85, 0.4, [R(heading, 14, color, True)])
        for i, text in enumerate(items):
            y = y0 + 0.45 + 0.56 * i
            panel(slide, x, y, 5.85, 0.48)
            line(slide, x + 0.25, y + 0.04, 5.5, 0.4, [R(text, 12, TEXT)],
                 anchor=MSO_ANCHOR.MIDDLE)

    column(0.7, 1.95, "PART 1 · OpenClaw", ACCENT, [
        "01  Install, the Gateway, a different kind of agent",
        "02  Workspace, memory, permissions",
        "03  Standing orders, sessions, the plan gate",
        "04  MCP",
        "05  Skills and plugins",
        "06  Sub-agents, ACP harnesses, worktrees",
        "07  Plugin hooks + automations",
    ])
    column(6.8, 1.95, "PART 2 · The methodology (tool-agnostic)", BLUE, [
        "08  The 11-stage flow + five-check gate",
        "09  The method's tools",
        "10  Transfer: from Claude Code to OpenClaw",
        "11  Ops: machine-sync + S3 record",
    ])
    column(6.8, 4.75, "PART 3 · The ticket graph (graphify)", GREEN, [
        "12  Design · pipeline · skills kg / kg-refresh · the real graph",
        "13  Close",
    ])


def slide_03(prs):
    part_divider(
        prs, "PART 1", "OpenClaw",
        "The tool: a self-hosted agent Gateway — always on, on your chat channels, on a schedule.",
        ["01 · Install, the Gateway", "02 · Workspace, memory, permissions",
         "03 · Standing orders and sessions", "04 · MCP",
         "05 · Skills and plugins", "06 · Sub-agents, ACP, worktrees",
         "07 · Plugin hooks + automations"],
        3)


def slide_04(prs):
    slide = chrome(prs, "PART 1 · 01 · INSTALL AND SETUP",
                   "Install in one line, then onboard", 4)
    cards = [
        ("1", "npm, on Node 24",
         "npm i -g openclaw · openclaw --version → 2026.12.7. Node 22 warns (SQLite) [TESTED]."),
        ("2", "Baseline or guided",
         "openclaw setup --baseline (config, workspace, sessions) · openclaw onboard (guided)."),
        ("3", "One config file",
         "<state-dir>/openclaw.json (JSON5) · config set / get / validate [TESTED]."),
        ("4", "Isolated profiles",
         "--profile <name> or --dev keeps state in ~/.openclaw-<name>: try it safely."),
    ]
    for i, (badge, title, desc) in enumerate(cards):
        x = 0.7 if i % 2 == 0 else 6.815
        y = 2.05 + 1.28 * (i // 2)
        num_card(slide, x, y, 5.835, 1.0, badge, title, desc, 0.45)

    label(slide, 0.7, 4.51, 5.9, "First minutes")
    code_block(slide, 0.7, 4.85, 5.9, 1.3, [
        "openclaw setup --baseline",
        "openclaw config validate",
        "openclaw exec-policy show   # read it!",
    ])
    card(slide, 6.9, 4.51, 5.75, 1.55, "Coming from another agent", [
        "openclaw migrate <provider> imports state",
        "Control UI imports Claude Code / Codex memory",
    ], BLUE, 0.65)
    quote(slide, "Install is trivial; the first command worth reading is exec-policy show.")


def slide_05(prs):
    slide = chrome(prs, "PART 1 · 01 · THE GATEWAY",
                   "One always-on process, many doors", 5)
    rows = [
        ("Chat channels", "Slack, Telegram, WhatsApp, Matrix… one agent", "people"),
        ("Control UI / TUI", "openclaw dashboard · openclaw tui · chat", "you"),
        ("One turn", "openclaw agent (via Gateway, --local embedded)", "scripts"),
        ("CI entry point", "openclaw agent exec — still injects AGENTS.md", "CI"),
        ("Scheduler", "openclaw automations (alias: cron)", "time"),
    ]
    for i, (name, desc, note) in enumerate(rows):
        stack_row(slide, 2.0 + 0.58 * i, name, desc, note)

    label(slide, 8.6, 2.01, 4.05, "Where things live")
    code_block(slide, 8.6, 2.35, 4.05, 2.55, [
        "~/.openclaw/openclaw.json",
        "~/.openclaw/workspace/",
        ("# the agent's home,", MUTED),
        ("# NOT a sandbox", MUTED),
        "~/.openclaw/worktrees/",
        "~/.openclaw/agents/",
    ])
    line(slide, 0.7, 5.05, 11.95, 0.9, [
        R("Config changes need a restart: ", 12, TEXT, True),
        R("openclaw gateway restart applies them. Secrets, config and sessions live under "
          "~/.openclaw/, outside the workspace, so the workspace can be a private git repo.",
          12, MUTED),
    ], ls=1.1)
    quote(slide, "Not a coding CLI: a Gateway that owns channels, a scheduler, memory and tools.")


def slide_05b(prs):
    """Why OpenClaw changes the question."""
    slide = chrome(prs, "PART 1 · 01 · A DIFFERENT KIND OF AGENT",
                   "Who is watching at 3 a.m.?")
    card(slide, 0.7, 1.95, 5.85, 2.4, "Volumes 1 to 5: a session", [
        "A person opens a terminal or an editor",
        "The agent works while someone watches",
        "The gates protect that session",
        "The session ends; the record stays",
    ], BLUE, 1.5)
    card(slide, 6.8, 1.95, 5.85, 2.4, "Volume 6: an orchestrator", [
        "Woken by a cron job or a chat message",
        "Can start Claude Code or Codex in a worktree",
        "Can message people on real channels",
        "Nobody may be watching",
    ], ACCENT, 1.5)
    rows = [
        (True, "The methodology moves up a level",
         "From rules for a session to standing orders for an agent"),
        (True, "The coding harness keeps its gates",
         "Claude Code hooks and Codex rules still run inside ACP"),
        (False, "Rule 5 matters most here",
         "The human owns every external action, including a message"),
    ]
    for i, (verdict, headline, detail) in enumerate(rows):
        flag_row(slide, 4.55 + 0.6 * i, verdict, headline, detail)


def slide_06(prs):
    slide = chrome(prs, "PART 1 · 02 · WORKSPACE",
                   "The workspace: files injected every session", 6)
    label(slide, 0.7, 1.81, 6.0, "~/.openclaw/workspace  [docs]")
    code_block(slide, 0.7, 2.15, 6.0, 2.35, [
        "AGENTS.md     # operating rules: standing orders",
        "SOUL.md       # persona and tone",
        "USER.md       # who you are, preferences",
        "IDENTITY.md   # the agent's name",
        "MEMORY.md     # curated long-term memory",
        "BOOT.md       # runs on Gateway start",
    ])
    card(slide, 7.0, 1.82, 5.65, 2.55, "Differences vs Claude Code / Codex", [
        "Files of the AGENT, not of a repo",
        "Arbitrary subfolder files are NOT injected",
        "A worktree adds the repo's AGENTS.md only",
        "agent exec still injects AGENTS.md",
    ], ACCENT, 1.65)
    card(slide, 0.7, 4.6, 11.95, 1.5,
         "The two-level pattern, one level higher", [
             "Workspace AGENTS.md: who the agent is allowed to be (standing orders). "
             "Repo AGENTS.md: how to work on that code (pointers, gates, tool order).",
             "Level 2 is unchanged: data/changes/** read on demand.",
         ], BLUE, 0.6)


def slide_07(prs):
    slide = chrome(prs, "PART 1 · 02 · MEMORY",
                   "Memory: written by the agent — and not the record", 7)
    card(slide, 0.7, 2.0, 5.85, 2.6, "How OpenClaw remembers", [
        "Daily notes: memory/YYYY-MM-DD.md",
        "Curated: MEMORY.md, injected every session",
        "openclaw memory search · index · promote",
        "\"Dreaming\" promotes short-term recalls",
    ], ACCENT, 1.7)
    card(slide, 6.8, 2.0, 5.85, 2.6, "Why it is still not the record", [
        "One agent, one machine",
        "Written by the model, reviewed by nobody",
        "Rules in MEMORY.md are rules nobody agreed",
        "Treat it as recall, never as decisions",
    ], BLUE, 1.7)
    card(slide, 0.7, 4.8, 11.95, 1.35, "The methodology's answer (unchanged)", [
        "STATUS.md · FOLLOWUPS.md · SHARP_EDGES.md under data/changes/ — durable, greppable. "
        "$day end and knowledge-capture --tool openclaw promote memory into knowledge items.",
    ], GREEN, 0.5)
    quote(slide, "Memory the agent writes is a hint; memory you write on purpose is the record.")


def slide_08(prs):
    slide = chrome(prs, "PART 1 · 02 · PERMISSIONS",
                   "Exec modes: the default is full", 8)
    card(slide, 0.7, 1.95, 5.85, 2.5, "tools.exec.mode", [
        "deny — no host commands",
        "allowlist — only listed executables",
        "ask — allowlist, ask a human on a miss",
        "auto — allowlist + an auto-reviewer",
        "full — everything, no prompts",
    ], ACCENT, 1.65)
    label(slide, 6.8, 1.95, 5.85, "openclaw exec-policy show  [TESTED]")
    code_block(slide, 6.8, 2.29, 5.85, 2.16, [
        ("# fresh setup --baseline:", MUTED),
        "auto · full · no approval prompts",
        "     · fallback deny",
        ("# after: config set tools.exec.mode ask", MUTED),
        "allowlist · ask on miss",
        "          · fallback deny",
    ])
    rows = [
        (False, "Fresh install = full",
         "Set ask (personal) or auto (supervised coding host) before any channel"),
        (True, "Approvals only tighten",
         "No approval UI available → the ask fallback (deny) answers"),
    ]
    for i, (verdict, headline, detail) in enumerate(rows):
        flag_row(slide, 4.65 + 0.64 * i, verdict, headline, detail)
    quote(slide, "First change on any new Gateway: tools.exec.mode ask.", y=6.05)


def slide_09(prs):
    slide = chrome(prs, "PART 1 · 02 · ALLOWLIST AND SANDBOX",
                   "What an allowlist can and cannot say", 9)
    label(slide, 0.7, 1.91, 6.2, "Allowlist entries match the executable")
    code_block(slide, 0.7, 2.25, 6.2, 2.1, [
        'openclaw approvals allowlist add "/usr/bin/git"',
        ("# allows git status… and git push", MUTED),
        ("# arguments are not part of the match", MUTED),
        "openclaw approvals get",
    ])
    label(slide, 7.1, 1.91, 5.55, "Sandbox (off by default)")
    code_block(slide, 7.1, 2.25, 5.55, 2.1, [
        "agents.defaults.sandbox:",
        '  mode: "non-main"',
        ("# off | non-main | all", MUTED),
        '  workspaceAccess: "rw"',
        ("# Docker · Podman · SSH", MUTED),
    ])
    rows = [
        (False, "\"git yes, git push no\"",
         "is not expressible in an allowlist: a plugin hook says it (slide 19)"),
        (True, "non-main", "sandboxes cron runs, sub-agents and channel sessions"),
        (True, "ACP harnesses", "approve-reads + nonInteractivePermissions fail"),
    ]
    for i, (verdict, headline, detail) in enumerate(rows):
        flag_row(slide, 4.55 + 0.62 * i, verdict, headline, detail)


def slide_10(prs):
    slide = chrome(prs, "PART 1 · 03 · STANDING ORDERS",
                   "Standing orders: the methodology as a job description", 10)
    label(slide, 0.7, 1.91, 6.4, "workspace AGENTS.md (course kit)")
    code_block(slide, 0.7, 2.25, 6.4, 3.0, [
        "## Program: ticket work",
        "**Authority:** history first ($kg),",
        "  status first, then a written plan",
        "**Trigger:** a human request only",
        "**Approval gate:** the plan; then a",
        "  managed worktree or ACP harness",
        "**Escalation:** weakened test, failing",
        "  canary, change outside the plan",
    ])
    card(slide, 7.35, 1.91, 5.3, 3.34, "Four fields per program", [
        "Authority — what it may do alone",
        "Trigger — schedule, event or request",
        "Approval gate — what waits for a human",
        "Escalation — when to stop and ask",
        "Plus: what NOT to do",
    ], ACCENT, 2.2)
    line(slide, 0.7, 5.42, 11.95, 0.8, [
        R("Kit programs: ", 12, TEXT, True),
        R("start of day · ticket work · end of day · KG refresh (publisher). Every one says "
          "who owns push, PR, merge, deploy and messages: the human.", 12, MUTED),
    ], ls=1.1)


def slide_11(prs):
    slide = chrome(prs, "PART 1 · 03 · SESSIONS AND CONTEXT",
                   "Sessions, and what every turn costs", 11)
    rows = [
        ("Bootstrap files", "AGENTS, SOUL, USER, IDENTITY, MEMORY", "every turn"),
        ("Project AGENTS.md", "Only inside a worktree of that repo", "scoped"),
        ("Skills list", "Name + description of eligible skills", "small"),
        ("MCP tools", "Every configured server's tool list", "can grow"),
        ("Conversation + results", "Channel history, tool output… grows", "grows"),
    ]
    for i, (name, desc, note) in enumerate(rows):
        stack_row(slide, 2.0 + 0.58 * i, name, desc, note)

    label(slide, 8.6, 2.01, 4.05, "Session kinds")
    code_block(slide, 8.6, 2.35, 4.05, 2.55, [
        "main       # you, host",
        "isolated   # cron job",
        "sub-agent  # own session",
        "acp        # harness",
        ("# --light-context for", MUTED),
        ("#   cheap cron runs", MUTED),
    ])
    line(slide, 0.7, 5.05, 11.95, 0.9, [
        R("Keep the workspace files small: ", 12, TEXT, True),
        R("they ride on every turn of every session, cron runs included. Standing orders "
          "point to the ledgers; they do not copy them.", 12, MUTED),
    ], ls=1.1)
    quote(slide, "Lean context is cheaper and sharper: Part 2's tool order is, at bottom, "
                 "context policy.")


def slide_12(prs):
    slide = chrome(prs, "PART 1 · 03 · THE PLAN GATE",
                   "No plan mode — the gate is a file and an order", 12)
    cards = [
        ("1", "Standing order",
         "\"Ticket work\": history, status, plan — and stop. Implementation needs the human's yes."),
        ("2", "The plan file",
         "$methodology-plan writes data/changes/<id>/PLAN.md; the channel shows it to the human."),
        ("3", "A worktree per task",
         "openclaw worktrees create <repo> --name <id> → branch openclaw/<id> [TESTED]."),
        ("4", "Explicit agreement",
         "A thumbs-up emoji in a channel is not a plan review: the human says yes in words."),
    ]
    for i, (badge, title, desc) in enumerate(cards):
        x = 0.7 if i % 2 == 0 else 6.815
        y = 2.0 + 1.46 * (i // 2)
        num_card(slide, x, y, 5.835, 1.18, badge, title, desc, 0.63)
    panel(slide, 0.7, 5.0, 11.95, 1.05, border=ACCENT, fill=BAND)
    line(slide, 0.95, 5.07, 11.5, 0.9, [
        R("Why it holds:  ", 12, ACCENT, True),
        R("the plan file survives the session and is what stage 6 implements against; the "
          "worktree keeps unapproved work on its own branch, away from the human's checkout.",
          12, TEXT),
    ], ls=1.08)


def slide_13(prs):
    slide = chrome(prs, "PART 1 · 04 · MCP",
                   "MCP: one JSON entry per server", 13)
    line(slide, 0.7, 1.9, 11.95, 0.6, [
        R("Same servers as the other volumes, different file: ", 12.5, MUTED),
        R("mcp.servers", 12.5, ACCENT, True, MONO),
        R(" in openclaw.json, managed with openclaw mcp.", 12.5, MUTED),
    ])
    cards = [
        ("S", "stdio", "command, args, env — CodeGraph, Serena, Playwright, Context7."),
        ("H", "HTTP", "transport: \"streamable-http\" + url for a remote server."),
        ("C", "CLI", "openclaw mcp set · list · show [TESTED: set + list]."),
        ("↔", "The other way", "openclaw mcp serve exposes OpenClaw chats to Claude Code / Codex."),
    ]
    for i, (badge, title, desc) in enumerate(cards):
        x = 0.7 if i % 2 == 0 else 6.785
        y = 2.55 + 1.07 * (i // 2)
        num_card(slide, x, y, 5.865, 0.85, badge, title, desc, 0.3)

    label(slide, 0.7, 4.62, 11.95,
          "Absolute paths, re-pinned per machine · restart the Gateway after a change")
    code_block(slide, 0.7, 4.96, 11.95, 1.1, [
        "openclaw mcp set context7 '{\"command\":\"npx\",\"args\":[\"-y\",\"@upstash/context7-mcp\"]}'",
        "openclaw mcp list            # → context7",
    ])


def slide_14(prs):
    slide = chrome(prs, "PART 1 · 05 · SKILLS AND PLUGINS",
                   "Skills: same SKILL.md, plus gating", 14)
    cards = [
        ("1", "Where OpenClaw looks",
         "<workspace>/skills > .agents/skills > ~/.agents/skills > managed > bundled > extraDirs."),
        ("2", "Invoke: $name",
         "Up to eight per message; user-invocable skills are also /commands."),
        ("3", "Gating  [TESTED]",
         "metadata.openclaw.requires: bins, anyBins, env, config. Missing → hidden from the model."),
        ("4", "Plugins",
         "Native plugins run in the Gateway: tools, hooks, channels, skills."),
    ]
    for i, (badge, title, desc) in enumerate(cards):
        x = 0.7 if i % 2 == 0 else 6.815
        y = 2.05 + 1.43 * (i // 2)
        num_card(slide, x, y, 5.835, 1.15, badge, title, desc, 0.6)

    line(slide, 0.7, 4.75, 11.95, 0.9, [
        R("openclaw skills check: ", 12.5, ACCENT, True),
        R("the four course skills (repo skills/ via extraDirs) and the nine kit skills show as "
          "\"Ready and visible to model\"; a skill needing a missing binary shows under "
          "\"Missing requirements\" [TESTED].", 12.5, MUTED),
    ], ls=1.05)
    quote(slide, "Same SKILL.md as the other volumes, plus one line that says what it needs to run.")


def slide_15(prs):
    slide = chrome(prs, "PART 1 · 06 · SUB-AGENTS",
                   "Sub-agents: sessions_spawn", 15)
    card(slide, 0.7, 2.0, 5.85, 2.2, "How OpenClaw behaves  [docs]", [
        "Own session, own context, own tokens",
        "Result announced back to the requester",
        "No session or message tools by default",
        "context: \"fork\" when it needs the transcript",
    ], ACCENT, 1.3)
    label(slide, 6.8, 2.01, 5.85, "openclaw.json (course kit)")
    code_block(slide, 6.8, 2.35, 5.85, 2.2, [
        "agents.defaults.subagents: {",
        "  maxConcurrent: 4,",
        '  model: "<provider>/<cheap>",',
        "}",
        ("# maxConcurrent accepted [TESTED]", MUTED),
    ])
    card(slide, 0.7, 4.75, 11.95, 1.4, "Use in the methodology", [
        "Read-only exploration and the extraction step of $kg-refresh — never push, PR or messages",
        "A sub-agent cannot message anyone: that is a feature, keep it",
    ], BLUE, 0.6)


def slide_16(prs):
    slide = chrome(prs, "PART 1 · 06 · CODING HARNESSES",
                   "OpenClaw starts Claude Code or Codex", 16)
    card(slide, 0.7, 2.0, 5.85, 2.6, "ACP harnesses (@openclaw/acpx)", [
        "/acp spawn claude --bind here",
        "/acp spawn codex --bind here",
        "sessions_spawn({ runtime: \"acp\" })",
        "No TTY: permissions from config",
    ], BLUE, 1.7)
    label(slide, 6.8, 1.81, 5.85, "plugins.entries.acpx.config")
    code_block(slide, 6.8, 2.15, 5.85, 1.9, [
        'permissionMode: "approve-reads"',
        'nonInteractivePermissions: "fail"',
        ("# fail loudly, never deny silently", MUTED),
    ])
    card(slide, 6.8, 4.25, 5.85, 1.9, "Also", [
        "Native Codex: /codex bind · /codex threads",
        "openclaw attach: Claude Code joins a session",
        "Harness reads its own CLAUDE.md / AGENTS.md",
    ], ACCENT, 1.0)
    line(slide, 0.7, 4.75, 5.85, 1.3, [
        R("Two layers of gates: ", 11.5, TEXT, True),
        R("OpenClaw's standing orders and git-gate outside; Claude Code hooks or Codex rules "
          "inside the harness. UNTESTED live here.", 11.5, MUTED),
    ], ls=1.1)
    quote(slide, "OpenClaw orchestrates; Claude Code or Codex codes — each with its own gates.")


def slide_17(prs):
    slide = chrome(prs, "PART 1 · 06 · ISOLATION",
                   "Sub-agent, harness or worktree?", 17)
    line(slide, 4.6, 2.0, 3.7, 0.4, [R("SUB-AGENT", 13, BLUE, True)],
         align=PP_ALIGN.CENTER)
    line(slide, 8.6, 2.0, 3.7, 0.4, [R("WORKTREE + HARNESS", 13, ACCENT, True)],
         align=PP_ALIGN.CENTER)
    rows = [
        ("Context", "Own session; result announced", "Own checkout and branch"),
        ("Isolation", "Session (+ sandbox if non-main)", "openclaw/<name> branch [TESTED]"),
        ("Orchestration", "The parent, on request", "The parent, one task each"),
        ("Use it for", "Scout, review, KG extraction", "Implementation of a plan"),
        ("Cleanup", "Ends with the task", "worktrees remove · gc · restore"),
    ]
    for i, (field, left, right) in enumerate(rows):
        compare_row(slide, 2.45 + 0.62 * i, field, left, right)
    line(slide, 0.7, 5.68, 11.95, 0.5, [
        R("Same rule as always: ", 11.5, GREEN, True),
        R("partition by branch before running in parallel; a human integrates the results.",
          11.5, MUTED),
    ])
    quote(slide, "Sub-agents so noise dies outside; worktrees so unapproved code lives apart.")


def slide_18(prs):
    slide = chrome(prs, "PART 1 · 07 · PLUGIN HOOKS",
                   "git-gate: the guarantee behind the order", 18)
    card(slide, 0.7, 2.0, 5.85, 3.1, "The hook contract", [
        "Internal hooks react; they cannot block",
        "Plugin hook before_tool_call can",
        "Reads event.toolName + event.params",
        "Returns { block: true, blockReason }",
        "Also: requireApproval for a human",
        "Fails closed if the guard throws",
    ], ACCENT, 2.2)
    label(slide, 6.8, 2.01, 5.85, "plugins/git-gate/index.mjs")
    code_block(slide, 6.8, 2.35, 5.85, 2.4, [
        'api.on("before_tool_call", (e, ctx) => {',
        "  const r = check(e.toolName,",
        "                  e.params, e.toolKind);",
        "  return r ? { block: true,",
        "               blockReason: r }",
        "           : undefined; });",
        ("# exec, process write, Code Mode", MUTED),
    ])
    rows = [
        (True, "Install it like this",
         "plugins install --link --force --accept-capabilities <kit>/plugins/git-gate"),
        (False, "Internal hooks are not enough",
         "boot-md, session-memory… react to events but cannot stop a tool call"),
    ]
    for i, (verdict, headline, detail) in enumerate(rows):
        flag_row(slide, 5.22 + 0.58 * i, verdict, headline, detail)
    quote(slide, "Policy unit-tested (7/7) and registered (plugins inspect) [TESTED]; "
                 "live firing UNTESTED.")


def slide_19(prs):
    slide = chrome(prs, "PART 1 · 07 · AUTOMATIONS",
                   "Automations: the routine runs itself", 19)
    cards = [
        ("a", "Scheduler built in",
         "openclaw automations create --cron … --tz Europe/Madrid (alias: cron)."),
        ("b", "Isolated sessions",
         "--session isolated: a clean session per run; sandboxed under non-main."),
        ("c", "Announce, never publish",
         "--announce sends the result to a channel; the push still waits for a human."),
        ("d", "CI entry point",
         "openclaw agent exec — ephemeral, but AGENTS.md (standing orders) still applies."),
    ]
    for i, (badge, title, desc) in enumerate(cards):
        x = 0.7 if i % 2 == 0 else 6.785
        y = 2.05 + 1.17 * (i // 2)
        num_card(slide, x, y, 5.865, 0.95, badge, title, desc, 0.4)

    label(slide, 0.7, 4.34, 11.95,
          "$day start every weekday, briefing to your channel  [flags TESTED; runs need a Gateway]")
    code_block(slide, 0.7, 4.68, 11.95, 1.3, [
        'openclaw automations create --name day-start --cron "30 8 * * 1-5" --tz Europe/Madrid \\',
        "  --session isolated --message 'Run $day start in <repo> and brief me.' --announce",
        ("# day-end stops at the push preview and waits for the human's OK", MUTED),
    ])


def slide_20(prs):
    part_divider(
        prs, "PART 2", "The methodology",
        "Tool-agnostic: demonstrated with OpenClaw, but the discipline travels.",
        ["08 · The 11-stage flow + five-check gate",
         "09 · The method's tools",
         "10 · Transfer: from Claude Code to OpenClaw",
         "11 · Ops: machine-sync + shared record (S3)"],
        20)


def slide_21(prs):
    slide = chrome(prs, "PART 2 · 08 · THE METHODOLOGY",
                   "The agent is a disciplined collaborator", 21)
    panel(slide, 0.7, 2.0, 11.95, 1.15, border=ACCENT, border_w=THICK, fill=BAND)
    line(slide, 1.0, 2.18, 11.4, 0.85,
         [R("“Autonomy is earned decision-by-decision, not granted in bulk.”", 17, TEXT,
            True)],
         anchor=MSO_ANCHOR.MIDDLE)
    card(slide, 0.7, 3.4, 5.85, 2.05, "The agent owns", [
        "Investigation and diagnosis",
        "Plans and implementation",
        "Tests and documentation",
    ], BLUE, 1.15)
    card(slide, 6.8, 3.4, 5.85, 2.05, "The human owns", [
        "Go/no-go decisions and scope",
        "Every external action: push, PR, deploy",
        "Plan approval",
    ], GREEN, 1.15)
    line(slide, 0.72, 5.62, 11.9, 0.5, [
        R("Tool-agnostic:  ", 11.5, ACCENT, True),
        R("this is not an OpenClaw flow — it is a way of working with ANY agent. OpenClaw "
          "makes it a job description: standing orders, exec approvals and the git-gate "
          "plugin.", 11, MUTED),
    ], ls=1.03)
    quote(slide, "The model does not earn trust for free: it earns it decision by decision, "
                 "with evidence.")


def slide_22(prs):
    slide = chrome(prs, "PART 2 · 08 · THE METHODOLOGY", "The real 11-stage flow", 22)
    steps = [
        ("1", "Orient: $kg + history-first + status-first", False),
        ("2", "Inbound triage: is the symptom in the contract?", True),
        ("3", "Regression vs. pre-existing (prove it)", True),
        ("4", "Investigate: cheap deterministic oracle", False),
        ("5", "Plan in data/changes/ → explicit human agreement", True),
        ("6", "Implement: TDD RED → GREEN; RED is frozen (test-integrity gate)", True),
        ("7", "Verify: outbound gate ×5 (instrument → list → image → look)", True),
        ("8", "Document — each thing once", False),
        ("9", "Sanitize — added lines ($sanitise-diff)", False),
        ("10", "Handoff: the human does push / PR", False),
        ("11", "Review + persist: knowledge items + $day end", True),
    ]
    for i, (number, text, gate) in enumerate(steps):
        x = 0.7 if i < 6 else 6.85
        y = 2.05 + 0.66 * (i if i < 6 else i - 6)
        flow_step(slide, x, y, number, text, gate)
    line(slide, 0.7, 6.02, 11.95, 0.3, [
        R("■ ", 11, ACCENT, True),
        R("Coral boxes are GATES. There is no plan mode: the plan gate is a FILE the "
          "human agrees in words.", 11, MUTED),
    ])
    quote(slide, "The agent orchestrates and is where inference lives; the expensive work "
                 "concentrates in plan/code/verify, not in search.")


def slide_23(prs):
    slide = chrome(prs, "PART 2 · 08 · THE METHODOLOGY",
                   "The outbound gate is five checks", 23)
    rows = [
        ("0 · Instrument",
         "Canary on a KNOWN-ANSWER case — the negative too: prove a clean result can change"),
        ("1 · Real stage",
         "Reproduce at the wrapper that builds the contract — not an internal extract()"),
        ("2 · Member list",
         "Assert on titles/ids, never on a total: +1 and -1 cancel exactly"),
        ("3 · Deployed image",
         "Re-run inside the runtime image — green tests ≠ what ships"),
        ("4 · Look at it",
         "Render the output and read it; before/after for geometry changes"),
    ]
    for i, (label_text, detail) in enumerate(rows):
        step_row(slide, 2.0 + 0.6 * i, label_text, detail)
    panel(slide, 0.7, 5.08, 11.95, 1.05, border=ACCENT, fill=BAND)
    line(slide, 0.95, 5.15, 11.5, 0.9, [
        R("Five ways a green gate proves nothing: ", 11.5, ACCENT, True),
        R("a broken instrument · a total that matches · a gate that couldn't fail · a canary "
          "that never applied the real perturbation · a structural gate read as a semantic "
          "one.", 11.5, TEXT),
    ], ls=1.08)
    quote(slide, "An instrument that cannot report a problem is indistinguishable from "
                 "one reporting there is none.")


def slide_24(prs):
    slide = chrome(prs, "PART 2 · 09 · METHOD TOOLS",
                   "Which tool the agent uses, and when", 24)
    line(slide, 0.7, 1.9, 11.95, 0.5, [
        R("Rule in both AGENTS.md files (workspace + repo): ", 12, MUTED),
        R("codegraph_explore FIRST · Serena find_referencing_symbols before rename. ",
          12, TEXT, True),
        R("Order: cheap → expensive, deterministic → probabilistic.", 12, MUTED),
    ])
    rows = [
        ("Orient",
         "$kg (ticket graph → danger zone) · STATUS.md · git · gh",
         "no inference", False),
        ("Navigate (survey)",
         "CodeGraph codegraph_explore (MCP) — source + blast radius",
         "1 call", False),
        ("Refactor-check",
         "Serena find_referencing_symbols (MCP) — disambiguates by class",
         "precise", False),
        ("Diagnose", "Deterministic oracle: parser / validator / _diag_*.py",
         "no inference", False),
        ("Environment (logs, config)",
         "Cloud CLI, read-only profile — logs · function config · queues", "read-only",
         False),
        ("Output contract", "Playwright MCP (enabled for the gate) against the consumer's endpoint",
         "reproduce", False),
        ("Only at the end",
         "The agent's roll — to VERIFY the fix, not to diagnose",
         "metered", True),
    ]
    for i, (phase, tool, note, highlight) in enumerate(rows):
        tool_row(slide, 2.5 + 0.6 * i, phase, tool, note, highlight)


def slide_25(prs):
    slide = chrome(prs, "PART 2 · 09 · METHOD TOOLS",
                   "CodeGraph in OpenClaw: one MCP entry", 25)
    card(slide, 0.7, 2.0, 5.85, 2.4, "tree-sitter → SQLite index (.codegraph/)", [
        "Symbols + edges (calls, imports, inheritance)",
        "Deterministic (from the AST), no API keys",
        "Returns: source + paths + blast radius + coverage",
        "Treat what it prints as ALREADY read",
    ], BLUE, 1.5)
    label(slide, 6.8, 1.86, 5.85, "Register + verify")
    code_block(slide, 6.8, 2.2, 5.85, 1.85, [
        "openclaw mcp set codegraph \\",
        "  '{\"command\":\"codegraph\",",
        "    \"args\":[\"serve\",\"--mcp\",",
        "    \"--path\",\"<repo>\"]}'",
        "openclaw mcp list",
        ("# then: openclaw gateway restart", MUTED),
    ])
    panel(slide, 6.8, 4.25, 5.85, 1.1)
    line(slide, 7.05, 4.38, 5.4, 0.95, [
        R("Why the rule matters:  ", 11, ACCENT, True),
        R("a server the model ignores is cost without benefit; the AGENTS.md rule says "
          "codegraph_explore first, before grep.", 11, TEXT),
    ], ls=1.03)
    tb(slide, 0.7, 4.6, 5.85, 1.4, [
        [R("No ${workspaceFolder} variable", 13, GREEN, True)],
        [R("— absolute --path in openclaw.json, re-pinned on every machine; one Gateway "
           "can serve several repos with one entry each.", 10.5, MUTED)],
    ])
    quote(slide, "One query instead of grep→open→follow-import→repeat — if the tool "
                 "is visible to the model.")


def slide_26(prs):
    slide = chrome(prs, "PART 2 · 09 · METHOD TOOLS",
                   "Serena: semantic navigation, precise check", 26)
    card(slide, 0.7, 2.0, 5.85, 2.6, "Semantic navigation via LSP (MCP)", [
        "Operates on SYMBOLS, not text: IDE precision",
        "find_symbol (body=true) — one method from a big file",
        "get_symbols_overview — skeleton of a file",
        "find_referencing_symbols — who references, BY CLASS",
        "search_for_pattern · activate_project (multi-repo)",
    ], BLUE, 1.7)
    label(slide, 6.8, 2.01, 5.85, "openclaw.json — not run under OpenClaw here")
    code_block(slide, 6.8, 2.35, 5.85, 1.35, [
        "mcp.servers.serena: {",
        '  command: "uvx", args: ["--from",',
        '  "git+https://github.com/oraios/serena",',
        '  "serena", "start-mcp-server", "--context", "agent", …] }',
    ])
    panel(slide, 6.8, 4.0, 5.85, 1.55, border=ACCENT)
    line(slide, 7.05, 4.15, 5.4, 1.3, [
        R("Why it is MANDATORY pre-rename:  ", 11, ACCENT, True),
        R("CodeGraph's flat impact mixes homonymous methods (Invoice.process vs "
          "Refund.process); Serena disambiguates by class. Complementary, "
          "not rivals.", 11, TEXT),
    ], ls=1.05)
    line(slide, 0.7, 4.85, 5.85, 0.9, [
        R("Serena's generic agent context ", 11.5, GREEN, True),
        R("(see examples/serena/); the server shape is the same as in the Cursor "
          "and Claude Code guides.", 11.5, MUTED),
    ], ls=1.05)
    quote(slide, "CodeGraph answers 'what breaks?'; Serena answers "
                 "'exactly who calls THIS process()?'")


def slide_27(prs):
    slide = chrome(prs, "PART 2 · 09 · METHOD TOOLS",
                   "GSD: the reference, not a dependency", 27)
    card(slide, 0.7, 2.0, 5.85, 3.3, "What GSD is", [
        "Born as a Claude Code setup for phased work",
        "Cycle: discuss → plan (gate) → execute → verify",
        "Agents gsd-planner, gsd-executor, gsd-verifier…",
        "Versioned state in .planning/",
        "No OpenClaw target: run it in Claude Code",
        "…which OpenClaw can start over ACP",
    ], ACCENT, 2.4)
    card(slide, 6.8, 2.0, 5.85, 3.3, "The same cycle with OpenClaw alone", [
        "Phase/plan files in data/changes/ (human agrees)",
        "The ticket-work standing order is the gate",
        "$methodology-plan fills the template",
        "A read-only sub-agent checks plan and diff",
        "Gates on top: GSD organises, it does not merge",
    ], BLUE, 2.4)
    quote(slide, "Same method, with or without the package: files + skills + a read-only "
                 "sub-agent replicate GSD's gates.")


def slide_28(prs):
    slide = chrome(prs, "PART 2 · 09 · METHOD TOOLS",
                   "Oracles, Playwright, Context7 — and kg", 28)
    cards = [
        ("Or", "Oracles → diagnose",
         "Own parsers/validators/_diag_*.py: cheap, reproducible answer before "
         "spending the agent's roll."),
        ("Pw", "Playwright (MCP) → triage and outbound",
         "Reproduce where the consumer sees it. Add the server when the gate "
         "needs it."),
        ("C7", "Context7 (MCP) → library docs",
         "Live docs instead of training-cutoff guesses. openclaw mcp set "
         "context7 [TESTED]."),
        ("kg", "$kg → orient",
         "Project MEMORY graph (graphify): tickets + sharp edges. History-first "
         "without LLM (Part 3)."),
        ("CG", "CodeGraph → investigate",
         "Survey in 1 call: source + callers + blast radius + coverage."),
        ("Se", "Serena → pre-refactor",
         "find_referencing_symbols disambiguates by class."),
    ]
    for i, (badge, title, desc) in enumerate(cards):
        x = 0.7 if i % 2 == 0 else 6.815
        y = 2.0 + 1.46 * (i // 2)
        num_card(slide, x, y, 5.835, 1.18, badge, title, desc, 0.63)
    quote(slide, "The classic inversion — the model diagnoses — is what this order "
                 "avoids: the model verifies; oracles diagnose.")


def slide_29(prs):
    slide = chrome(prs, "PART 2 · 10 · TRANSFER",
                   "The real proof: from Claude Code to OpenClaw", 29)
    card(slide, 0.7, 2.0, 5.85, 2.75, "Travels UNCHANGED (the 5 rules)", [
        "Plan → agree → implement",
        "Verify on the CONSUMER's contract",
        "Solve the general class, not one input",
        "Durable trail: why, what, how it was verified",
        "The human owns the external (merge, deploy)",
    ], GREEN, 1.85)
    card(slide, 6.8, 2.0, 5.85, 2.75, "What DOES change: the surface", [
        "CLAUDE.md → workspace AGENTS.md (standing orders)",
        "Skills → extraDirs (same SKILL.md, $name, gated)",
        "Allowlist → tools.exec.mode (default full!)",
        "Hooks → plugin before_tool_call (git-gate)",
        "Subagents → sessions_spawn; coding via ACP",
        "/loop, cron → openclaw automations",
    ], BLUE, 1.85)
    card(slide, 0.7, 4.95, 11.95, 1.25,
         "The starter kit: OPENCLAW_ADAPTATION.md (docs/ai-agents-code-methodology/)", [
             "Mapping + openclaw/ (standing orders, project AGENTS.md, openclaw.json5, git-gate "
             "plugin, 9 skills) + test_integrity_gate.py, ready to copy",
             "kg-refresh can run in OpenClaw: the extraction step spawns sub-agents "
             "(UNTESTED with graphify)",
         ], ACCENT, 0.35)
    quote(slide, "Sixth agent, same discipline: Claude Code → Cursor → Pi → Copilot → Codex "
                 "→ OpenClaw, and the gates did not move.")


def slide_30(prs):
    slide = chrome(prs, "PART 2 · 11 · OPS",
                   "From transporting (tarball) to sharing (S3)", 30)
    card(slide, 0.7, 2.0, 5.85, 2.55, "A · Bring-up: tarball + USB", [
        "Outbound = full copy; inbound = data/ delta only",
        "Add the workspace (private git repo) + the kit skills",
        "~/.openclaw config, secrets, sessions = machine-local",
        "Re-pin paths in openclaw.json on the target",
    ], BLUE, 1.65)
    card(slide, 6.8, 2.0, 5.85, 2.55, "B · Day to day: S3-backed record", [
        "Narrow scope: changes/**/*.md + graph (no client data)",
        "Write via sync; read via READ-ONLY mount",
        "Dry-run by default; guard v2: every file, both ways (pull exit 6 · push exit 4)",
        "ONE publisher. Derived is per file, not per folder",
    ], GREEN, 1.65)
    card(slide, 0.7, 4.7, 11.95, 1.5,
         "Agent-specific: machine-local IDENTITY.md", [
             "Each machine declares MACHINE_NAME + MACHINE_ROLE (publisher | contributor)",
             "AGENTS.md points to IDENTITY.md — role read BEFORE acting; "
             "$day start | end: kit check, knowledge items, KG due",
         ], ACCENT, 0.55)
    quote(slide, "When the durable trail moves from one machine to a team, the agent "
                 "must know which machine it is on before acting.")


def slide_31(prs):
    part_divider(
        prs, "PART 3", "The ticket graph",
        "A full case built with graphify — project memory, navigable "
        "from OpenClaw.",
        ["12a · The problem and the design (spike)",
         "12b · Pipeline and skills (kg, kg-refresh)",
         "12c · The real graph, visualized",
         "12d · Usage and how it hooks into the methodology"],
        31)


def slide_32(prs):
    slide = chrome(prs, "PART 3 · 12A · TICKET GRAPH",
                   "The problem, and why graphify", 32)
    card(slide, 0.7, 2.0, 5.85, 2.5, "The problem", [
        "~540 writeup files, sharp edges, runbooks, memory",
        "A 'new' bug almost always has prior context that constrains the fix",
        "Finding it by hand = remembering it exists + grep",
        "The graph makes it EXPLICIT and queryable in 1 call",
    ], ACCENT, 1.6)
    card(slide, 6.8, 2.0, 5.85, 2.5, "The corpus: manifest, not glob", [
        "DIFFABLE manifest.txt: ~116 files, ~196k words",
        "Per-ticket writeups · hubs · runbooks · memory",
        "Hard exclusions: binaries, repeated handovers, stale copies",
        "Density without new knowledge = noise",
    ], BLUE, 1.6)
    panel(slide, 0.7, 4.75, 11.95, 1.35, border=GREEN, fill=BAND)
    line(slide, 1.0, 4.92, 11.4, 1.05, [
        R("The technology is graphify — CodeGraph is only the analogy.  ", 12.5, GREEN,
          True),
        R("Same role (queryable graph before touching anything), different domain (tickets, not "
          "code), different tool. Built originally in Claude Code; query and refresh live "
          "as skills kg / kg-refresh — the same SKILL.md is Ready in OpenClaw [TESTED].", 11.5, TEXT),
    ], ls=1.12)
    quote(slide, "Full material (design, scripts, tests, real output): "
                 "docs/knowledge-graph/.")


def slide_33(prs):
    slide = chrome(prs, "PART 3 · 12B · TICKET GRAPH",
                   "Pipeline and skills — kg and kg-refresh in OpenClaw", 33)
    label(slide, 0.7, 1.91, 6.35, "Build ($kg-refresh)")
    code_block(slide, 0.7, 2.25, 6.35, 2.15, [
        "kg_refresh.sh prepare   # manifest -> stage",
        "                        # -> scratch OUTSIDE the repo",
        ("# semantic extraction — needs SUBAGENTS:", MUTED),
        ("#   OpenClaw sub-agents, or Claude Code", MUTED),
        "kg_refresh.sh finalize  # output/ + leak-check",
    ])
    card(slide, 7.35, 1.92, 5.3, 2.5, "In OpenClaw", [
        "$kg — works unchanged (deterministic scripts)",
        "$kg-refresh — bookends TESTED; extraction via sessions_spawn UNTESTED",
        "Fallback: run the extraction in Claude Code",
        "test_kg_*.py — the bookends, TESTED",
    ], BLUE, 1.6)
    panel(slide, 0.7, 4.62, 11.95, 1.5)
    tb(slide, 1.0, 4.78, 11.4, 1.2, [
        [R("The gotcha that holds it up:  ", 12, ACCENT, True),
         R("graphify respects .gitignore and all of data/ is gitignored → running the detector "
           "in place finds 0 files. So the corpus is staged in a scratch outside "
           "the repo and artifacts are copied back.", 11.5, TEXT)],
        [R("Honest status for OpenClaw:  ", 12, GREEN, True),
         R("queries and bookends are deterministic; the semantic step is new territory until "
           "a first real run. Knowledge items (with a domain) are now part of the corpus.", 11.5, TEXT)],
    ], sa=8, ls=1.12)
    quote(slide, "Staging with provenance: <ticket>__<ticket>.md, hub__STATUS.md, "
                 "memory__x.md — every node traces to its source.")


def slide_34(prs):
    slide = chrome(prs, "PART 3 · 12C · TICKET GRAPH",
                   "The real graph: 507 nodes, 35 communities", 34)
    rect(slide, 0.68, 1.93, 8.84, 4.99, None, BORDER, THICK)
    if not KG_IMAGE.exists():
        raise SystemExit(
            f"Missing {KG_IMAGE.name}: generate it with "
            "`uv run --with playwright python presentation/capture_kg_graph.py`."
        )
    slide.shapes.add_picture(str(KG_IMAGE), In(0.7), In(1.95), In(8.8), In(4.95))

    card(slide, 9.7, 1.95, 2.95, 3.4, "The real output", [
        "507 nodes · 672 edges",
        "35 communities",
        "92% EXTRACTED (reliable)",
        "7% INFERRED (conf. 0.7)",
        "116 files, ~196k words",
    ], GREEN, 2.5)
    tb(slide, 9.7, 5.5, 2.95, 0.8, [
        [R("Interactive graph.html:", 11, BLUE, True)],
        [R("node search, filter by community (vis-network). Names pseudonymised.", 10,
           MUTED)],
    ], ls=1.05)
    quote(slide, "Communities map to real danger zones; god-nodes are "
                 "the free onboarding list.")


def slide_35(prs):
    slide = chrome(prs, "PART 3 · 12D · TICKET GRAPH",
                   "How it is used — and where it hooks in", 35)
    label(slide, 0.7, 1.91, 6.35, "Query: ZERO LLM (kg_query.sh reads graph.json)")
    code_block(slide, 0.7, 2.25, 6.35, 2.0, [
        "kg_query.sh explain <ticket|topic>  # neighbors",
        "kg_query.sh path <A> <B>            # path",
        "kg_query.sh find <substr>           # exact name",
        ("# in OpenClaw: $kg explain <topic>", MUTED),
    ])
    card(slide, 7.35, 1.92, 5.3, 2.5, "Where it hooks in", [
        "Stage 1 (Orient) of the 11-stage flow",
        "history-first rule in AGENTS.md:",
        "$kg <ticket|topic> BEFORE grep",
        "Points to WHAT to read; does not replace reading",
    ], ACCENT, 1.6)
    line(slide, 0.7, 4.45, 6.35, 0.9, [
        R("Real example: kg explain get_letter_end ", 12, GREEN, True),
        R("→ the full danger zone instantly: the 5–6 tickets that share that "
          "code.", 11.5, MUTED),
    ], ls=1.1)
    card(slide, 0.7, 5.2, 11.95, 1.0, "Honesty and lifecycle", [
        "Recall in dense zones · EXTRACTED = reliable, INFERRED = hint · internal "
        "(data/) · derived rebuilds, but hand-authored travels",
    ], BLUE, 0.1)
    quote(slide, "One semantic step at build time, zero LLM at query time. The graph is "
                 "the map; the agent, the guide.")


def slide_36(prs):
    slide = chrome(prs, "CLOSE", "From assistant to system, in any agent", 36)
    line(slide, 0.7, 1.95, 5.85, 0.4, [R("PART 1 · the tool", 13, ACCENT, True)])
    left = [
        ("1", "Gateway, workspace, memory",
         "Always on; standing orders in AGENTS.md; memory is a hint, not the record."),
        ("2", "Permissions",
         "Default full: set ask; allowlists see executables; sandbox non-main."),
        ("3", "Plan gate, MCP, skills",
         "Plan file + worktree; mcp set; same SKILL.md, gated, invoked with $name."),
        ("4", "Delegation, hooks, automations",
         "Sub-agents, ACP harnesses; git-gate blocks push; cron announces."),
    ]
    for i, (number, title, desc) in enumerate(left):
        summary_card(slide, 0.7, 2.35 + 0.95 * i, number, title, desc, ACCENT)

    line(slide, 6.8, 1.95, 5.85, 0.4,
         [R("PART 2 + 3 · the method and the graph", 13, BLUE, True)])
    right = [
        ("5", "The 11-stage flow",
         "Deterministic gates; five-check outbound; the human owns the decisions."),
        ("6", "The method's tools",
         "CodeGraph · Serena · oracles: cheap→expensive; GSD is optional."),
        ("7", "Transferable, even in ops",
         "OPENCLAW_ADAPTATION.md + openclaw/; machine-sync + S3 with per-machine identity."),
        ("8", "The series",
         "Claude Code → Cursor → Pi → Copilot → Codex → OpenClaw: end of series."),
    ]
    for i, (number, title, desc) in enumerate(right):
        summary_card(slide, 6.8, 2.35 + 0.95 * i, number, title, desc, BLUE)

    line(slide, 0.7, 6.35, 12.0, 0.4, [
        R("References:  docs.openclaw.ai  ·  github.com/openclaw/openclaw  ·  "
          "github.com/colbymchenry/codegraph  ·  "
          "github.com/oraios/serena", 11, DIM)])


SLIDES = [
    slide_01, slide_02, slide_03, slide_04, slide_05, slide_05b, slide_06, slide_07, slide_08,
    slide_09, slide_10, slide_11, slide_12, slide_13, slide_14, slide_15, slide_16,
    slide_17, slide_18, slide_19, slide_20, slide_21, slide_22, slide_23, slide_24,
    slide_25, slide_26, slide_27, slide_28, slide_29, slide_30, slide_31, slide_32,
    slide_33, slide_34, slide_35, slide_36,
]


def build():
    prs = Presentation()
    prs.slide_width = Inches(SLIDE_W)
    prs.slide_height = Inches(SLIDE_H)
    for make in SLIDES:
        make(prs)
    prs.save(str(OUT))
    return len(SLIDES)


if __name__ == "__main__":
    n = build()
    print(f"OK  {OUT}  ({n} slides)")
