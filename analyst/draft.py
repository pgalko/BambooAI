"""The draft of the figures: what the person will get, drawn before their question is analysed
(docs/ARCHITECT_DESIGN.md §2.20).

A brief may hold figures the person asked to see (analyst/brief.py). After a reply of the Pathfinder's, each figure
of the brief in use that has no draft is due one (due()): a model writes one cell that draws them (prompt(),
cell()), the host runs it where no data is, and what it drew is read, a plot to a figure (read()). draw() is that
round - the cell asked for once more where it was not run or left a figure without a plot - and settle() takes it into
the run: what the page shows of each draft, found by the keys beside the brief's versions (keyed(), the framing's
`drafts`), with how it is laid out (panels()); the round as a turn of the conversation (line()); and the cell on the
run's record, where the next round finds the cell before.

The step that draws the figures of the analysis is given the panels of each draft (layouts()) and nothing else of it:
not its code, its look or its numbers. A draft is a sketch, and what was agreed is the least a figure carries (0376:
the step was given the cell and drew as it did, the draft's colours and all).

Two things are held in code. The cell is screened before it runs (screen()): it imports nothing a draft has no use
for and reads no file - a draft is computed from a rule or drawn on made-up numbers, and the host gives its cell
no data. And a figure counts as computed only where its cell said so: every other draft is shown as made up.

The plots are files beside the thread's record (Plots), a figure's under its key: the record and the framing hold
none of them. A branch runs under the brief of the chains it went on from (lineage()), and their plots are kept under
it too (Plots.carry; 0331).
"""
from __future__ import annotations

import ast
import hashlib
import json
import os
import re
from typing import Callable, Optional

from analyst import brief as briefs
from analyst import steps
from analyst import tools
from analyst.notebook import Notebook, Run

with open(os.path.join(os.path.dirname(__file__), "draft.md"), encoding="utf-8") as _fh:
    SYSTEM = _fh.read().strip()

EFFORT = ("low",)                # a short cell from a plain description: the seat's effort is lowered to this; a seat set lower stays lower
ATTEMPTS = 2                     # the cell, and one correction
TRIES = 2                        # rounds a figure gets: one that could not be drawn is tried once more, after the person next speaks
SECONDS = 20                     # what the cell may take: a draft is a look ahead, not the analysis
PLOT_CHARS = 1_500_000           # of one plot, as text: a longer one is not kept
SAVED_CHARS = 16_000             # of a saved analysis' code, as the model that writes the cell reads it
COMPUTED, MADE_UP = "computed", "made up"      # what a draft's numbers are: the first only where the cell said so (the figure's `meta`)
MODULES = ("numpy", "scipy", "pandas", "plotly", "math", "cmath", "random", "statistics", "itertools", "functools", "collections", "datetime",
           "calendar", "fractions", "decimal", "string")      # what a draft's cell may import
NAMES = ("open", "exec", "eval", "compile", "breakpoint", "globals", "locals", "getattr", "setattr", "delattr")      # names that lead out of the cell - none a cell is likely to give a variable of its own
FILES = re.compile(r"(open|read_\w+|load\w*|save\w*|write_\w+|to_(csv|excel|parquet|pickle|feather|hdf|sql|stata|clipboard)|fromfile|tofile|genfromtxt|memmap)")
NO_CELL = "the reply held no python block"
CUT = "the reply was cut off at the token limit before a cell arrived"
DECLINED = "the model declined to reply ({category})"
LEFT_OUT = "the cell drew no figure under {titles}"
TOO_LONG = "a figure the cell drew is too large to keep: it takes fewer points"
AGAIN = "YOUR LAST REPLY DID NOT GIVE THE DRAFT: {why}.{shown}\nReply with the whole cell again, corrected."
# how a draft is laid out, in words (panels()): what a trace draws, of the types that are not a scatter - another is named by
# its type -, the types drawn in a scene of their own where the trace names none, and how much is said
MARKS = {"bar": "bars", "histogram": "a histogram", "box": "box plots", "violin": "violins", "heatmap": "a heat map", "contour": "contours",
         "histogram2d": "a two-dimensional histogram", "histogram2dcontour": "density contours", "mesh3d": "a mesh", "pie": "a pie"}
THREE_D = ("scatter3d", "mesh3d")
PANELS = 9                       # of a draft, the panels said; any more are counted
PANEL_NAMES = 6                  # of a panel, the names said of what it draws; any more are counted


def key(question: str, figure: dict) -> str:
    """The name a figure's draft is kept under: one figure of one question - as it is described, under the question
    as it stands. Either changed, it is another draft."""
    text = json.dumps([briefs.wording(question), figure], sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:12]


def keyed(framing: dict) -> dict:
    """The framing with the key of each figure beside the brief of its version (`keys`, in the figures' order): the
    page finds a figure's draft by it."""
    versions = []
    for v in (framing or {}).get("versions") or []:
        brief = v.get("brief") or {}
        v = {k: x for k, x in v.items() if k != "keys"}
        versions.append({**v, "keys": [key(brief.get("question", ""), f) for f in brief["figures"]]} if brief.get("figures") else v)
    return {**(framing or {}), "versions": versions}


def due(framing: dict) -> list:
    """The figures of the brief in use that are to be drawn now, each (its key, the figure): one without a draft, and
    one whose draft could not be drawn, until it was tried TRIES times. None while the Pathfinder goes on by itself -
    after its lookups, a reading, a part it opened: the reply the person reads is the one after."""
    turns = (framing or {}).get("turns") or []
    if turns and turns[-1].get("who") in ("check", "memory", "opened"):
        return []
    brief, kept = briefs.latest(framing), (framing or {}).get("drafts") or {}
    out = []
    for f in brief.get("figures", []):
        k = key(brief.get("question", ""), f)
        if k not in kept or (kept[k].get("failed") and int(kept[k].get("tries") or 1) < TRIES):
            out.append((k, f))
    return out


def prompt(question: str, figures: list, before: str = "", saved: str = "") -> str:
    """What the model that writes the cell reads: the question as it stands, the figures in words (analyst/brief.py
    figure_lines()), the cell that last drew figures for the question, and the code of the saved analyses the brief
    builds on - each where there is one."""
    parts = [f"QUESTION:\n{question.strip()}", "FIGURES TO DRAW:\n" + "\n".join(f"{k}. {ln}" for k, ln in enumerate(briefs.figure_lines({"figures": figures}), 1))]
    parts += [f"THE DRAFT BEFORE:\n```python\n{before.strip()}\n```"] if before.strip() else []
    parts += [f"A SAVED ANALYSIS THE QUESTION BUILDS ON:\n{saved.strip()}"] if saved.strip() else []
    return "\n\n".join(parts + ["Reply with the cell."])


def cell(reply: str) -> str:
    """The cell a reply holds: the code of its python block - of each, in order, where it holds more than one; ''
    where it holds none."""
    blocks = re.findall(r"```(?:python|py)?[ \t]*\n(.*?)```", reply or "", re.S)
    return "\n\n".join(b.strip("\n") for b in blocks if b.strip())


def screen(code: str) -> str:
    """Why a cell is not run - '' where it may be: it does not parse, it imports a module a draft has no use for, it
    calls what reads or writes a file, or it uses a name that leads out of the cell. This is no sandbox - the
    executor is one: it keeps a cell that means well from the person's data."""
    try:
        tree = ast.parse(code)
    except SyntaxError as exc:
        return f"it does not parse - {exc.msg}, line {exc.lineno}"
    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            modules = [a.name for a in node.names] if isinstance(node, ast.Import) else [("." * node.level) + (node.module or "")]
            other = next((m for m in modules if m.split(".")[0] not in MODULES), None)
            if other is not None:
                return f"it imports {other}: a draft imports {', '.join(MODULES[:4])} and the standard maths modules, and nothing else"
        called = ([a.name for a in node.names] if isinstance(node, ast.ImportFrom)
                  else [node.func.attr] if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) else [])
        name = next((n for n in called if FILES.fullmatch(n)), None)
        if name:
            return f"it reads or writes a file ({name}): a draft has no data and loads none"
        name = node.id if isinstance(node, ast.Name) else node.attr if isinstance(node, ast.Attribute) else ""
        if name in NAMES or name.startswith("__"):
            return f"it uses {name}: a draft computes and draws, and nothing else"
    return ""


def _title(layout: dict) -> str:
    """The title a plot was drawn under, as its layout holds it: a text, or an object with one."""
    title = layout.get("title")
    return str(title.get("text") or "") if isinstance(title, dict) else title if isinstance(title, str) else ""


def _words(value, chars: int) -> str:
    """A text of a plot - a name, a title - on one line and without markup (a title may hold <br> or <b>), bounded."""
    return re.sub(r"\s+", " ", re.sub(r"<[^>]*>", " ", value if isinstance(value, str) else "")).strip()[:chars]


def _axis_of(layout: dict, name: str) -> dict:
    """The layout of the axis a trace names: "x2" is `xaxis2`."""
    axis = layout.get(name[:1] + "axis" + name[1:])
    return axis if isinstance(axis, dict) else {}


def _place(i: int, t: dict, layout: dict) -> tuple:
    """The panel a trace is drawn in, and where it stands: (a key, (left, right, bottom, top) as parts of the figure).
    A trace on axes is in the panel of its x axis and its y axis - one that overlays another is that one's -; a trace
    in three dimensions, on a map or on polar axes, in the scene or the subplot it names; one with a place of its own
    (`domain`: a pie, a table) on its own."""
    sub = str(t.get("scene") or t.get("geo") or t.get("subplot") or ("scene" if t.get("type") in THREE_D else ""))
    if sub or isinstance(t.get("domain"), dict):
        own = layout.get(sub) if sub and isinstance(layout.get(sub), dict) else t
        key, box = sub or f"place {i}", own.get("domain")
    else:
        x, y = str(t.get("xaxis") or "x"), str(t.get("yaxis") or "y")
        y = str(_axis_of(layout, y).get("overlaying") or y)
        key, box = (x, y), {"x": _axis_of(layout, x).get("domain"), "y": _axis_of(layout, y).get("domain")}
    box = box if isinstance(box, dict) else {}
    span = lambda v: v if isinstance(v, list) and len(v) == 2 and all(isinstance(n, (int, float)) for n in v) else [0, 1]      # noqa: E731
    return key, tuple(round(float(n), 3) for n in span(box.get("x")) + span(box.get("y")))


def _marks(t: dict, layout: dict) -> str:
    """What a trace draws, in a word or two: of a scatter, lines, points, both, a filled area or text, by its mode - and
    where, off the plane -; bars, stacked where the layout stacks them; any other by MARKS, or by its type."""
    kind = str(t.get("type") or "scatter")
    if kind.startswith("scatter"):
        mode = str(t.get("mode") or "lines")
        what = ("a filled area" if t.get("fill") not in (None, "none") else "lines with points" if "lines" in mode and "markers" in mode
                else "points" if "markers" in mode else "text" if mode == "text" else "lines")
        return what + (" in three dimensions" if kind == "scatter3d" else " on polar axes" if "polar" in kind else " on a map" if "geo" in kind or "map" in kind else "")
    return "stacked bars" if kind == "bar" and layout.get("barmode") in ("stack", "relative") else MARKS.get(kind, kind)


def _axis(word: str, axis) -> str:
    """An axis in words: its title, and that it is a log scale where it is one - '' where it has neither."""
    axis = axis if isinstance(axis, dict) else {}
    said = [x for x in (_words(_title(axis), briefs.FIGURE_CHARS["axis"]), "log scale" if axis.get("type") == "log" else "") if x]
    return f"{word}: {', '.join(said)}" if said else ""


def _panel(key, traces: list, layout: dict) -> str:
    """One panel in words: what it draws, each with the names it holds; its axes - of a panel on axes x, y and a second
    y, of a scene x, y and z -; and what its colour shows, where a colour bar says."""
    drawn = {}
    for t in traces:
        names, name = drawn.setdefault(_marks(t, layout), []), _words(t.get("name"), briefs.FIGURE_CHARS["name"])
        names += [name] if name and name not in names else []
    held = lambda names: ": " + ", ".join(names[:PANEL_NAMES]) + (f" and {len(names) - PANEL_NAMES} more" if len(names) > PANEL_NAMES else "") if names else ""      # noqa: E731
    parts = [what + held(names) for what, names in drawn.items()]
    if isinstance(key, tuple):
        second = [a for a in dict.fromkeys(str(t.get("yaxis") or "y") for t in traces) if a != key[1]]
        parts += [_axis(word, _axis_of(layout, name)) for word, name in [("x", key[0]), ("y", key[1])] + [("second y", a) for a in second]]
    else:
        scene = layout.get(key) if isinstance(layout.get(key), dict) else {}
        parts += [_axis(a, scene.get(a + "axis")) for a in ("x", "y", "z")]
    scales = [c for t in traces for c in (t.get("colorbar"), (t.get("marker") or {}).get("colorbar") if isinstance(t.get("marker"), dict) else None) if isinstance(c, dict)]
    parts += [_axis("colour", next((c for c in scales if _title(c)), None))]
    return "; ".join(p for p in parts if p)


def panels(plot) -> str:
    """How a draft is laid out, in words (0376): one panel, or how many and where - side by side, one above another, in
    rows -, and in each, its title where the plot gives its panels titles, what it draws with the names it holds, and its
    axes, each with its title and, where it is one, its log scale. Not its look - its colours, lines and markers - and
    none of its numbers: the draft was a sketch. `plot`: a plot as the executor gave it, or parsed. '' where it holds
    nothing drawn."""
    try:
        fig = json.loads(plot) if isinstance(plot, str) else plot
    except ValueError:
        return ""
    fig = fig if isinstance(fig, dict) else {}
    layout = fig.get("layout") if isinstance(fig.get("layout"), dict) else {}
    held = {}
    for i, t in enumerate(t for t in (fig.get("data") if isinstance(fig.get("data"), list) else []) if isinstance(t, dict)):
        key, box = _place(i, t, layout)
        held.setdefault(key, (box, []))[1].append(t)
    if not held:
        return ""
    boxes, n = [box for box, _ in held.values()], len(held)
    titles = [a for a in layout.get("annotations") or [] if isinstance(a, dict) and a.get("xref") == "paper" and a.get("yref") == "paper"
              and all(isinstance(a.get(c), (int, float)) for c in ("x", "y"))] if n > 1 else []      # a panel's title, as make_subplots places it: over its middle
    said = []
    for key, (box, traces) in sorted(held.items(), key=lambda kv: (-kv[1][0][3], kv[1][0][0]))[:PANELS]:
        title = next((_words(a.get("text"), briefs.FIGURE_CHARS["title"]) for a in titles if abs(a["x"] - (box[0] + box[1]) / 2) < 0.01 and abs(a["y"] - box[3]) < 0.01), "")
        said.append((f'"{title}" - ' if title else "") + _panel(key, traces, layout))
    if n == 1:
        return "one panel - " + said[0]
    rows, cols = len({b[3] for b in boxes}), len({b[0] for b in boxes})
    head = (f"{n} panels side by side, from the left" if rows == 1 else f"{n} panels one above the other, from the top" if cols == 1
            else f"{n} panels in {rows} rows of {cols}, row by row from the top left")
    return head + ": " + " ".join(f"({k}) {s}" for k, s in enumerate(said, 1)) + (f" - and {n - PANELS} more" if n > PANELS else "")


def read(plots: list, figures: list) -> tuple:
    """What a cell drew, a plot to a figure: {a figure's place among `figures`: {"plot": the plot as the executor
    gave it, "basis": COMPUTED where the cell said so, else MADE_UP}}, and how many plots were too long to keep.
    `plots`: the cell's, in the order shown ({"data", "format"}); only what parses as a Plotly figure with something
    drawn counts - a picture does not.
    A plot stands for the figure whose title it carries; where as many plots as figures were drawn, one under
    another title stands for the figure that is left, in order."""
    drawn, long = [], 0
    for p in plots or []:
        text = p.get("data") if isinstance(p, dict) else None
        if not isinstance(text, str):
            continue
        if len(text) > PLOT_CHARS:
            long += 1
            continue
        try:
            plot = json.loads(text)
        except ValueError:
            continue
        if isinstance(plot, dict) and isinstance(plot.get("data"), list) and plot["data"]:
            layout = plot.get("layout") if isinstance(plot.get("layout"), dict) else {}
            drawn.append((_title(layout), {"plot": text, "basis": COMPUTED if layout.get("meta") == COMPUTED else MADE_UP}))
    out, other = {}, []
    for title, got in drawn:
        at = next((i for i, f in enumerate(figures) if i not in out and briefs.carries(title, f["title"])), None)
        if at is None:
            other.append(got)
        else:
            out[at] = got
    if len(drawn) == len(figures):
        out.update(zip([i for i in range(len(figures)) if i not in out], other))
    return out, long


def draw(llm: Callable, run_cell: Callable, run: Run, figures: list, saved: str = "") -> dict:
    """One round: the cell that draws `figures` ([(key, figure)], as due() gives them) written, run and read - and
    asked for once more, with what went wrong, where it was not run or left a figure without a plot: it failed
    before it drew it, or drew none under its title. `run_cell(code)` runs a cell where no data is and gives (its
    plots, its error). What a cell drew before it failed counts, and a figure keeps the last plot drawn for it.
    Returns {"drawn": {key: {"plot", "basis"}}, "cells": [{"code", "keys": the figures whose plot is this cell's}],
    "failed": why a figure is without a draft - '' where each has one -, "calls", "cost"}."""
    question = briefs.latest(run.framing).get("question") or run.question
    user = prompt(question, [f for _, f in figures], run.drafts[-1]["code"] if run.drafts else "", saved)
    drawn, by, note, why, calls, cost = {}, {}, "", "", 0, 0.0
    for _ in range(ATTEMPTS):
        reply, usage = llm(SYSTEM, user + note, effort=EFFORT)
        usage = usage or {}
        calls, cost = calls + 1, cost + float(usage.get("cost") or 0.0)
        code, got, error = cell(reply), {}, ""
        if usage.get("declined"):
            why = DECLINED.format(category=usage["declined"])
            break
        if not code:
            why = CUT if usage.get("truncated") else NO_CELL
        else:
            refused = screen(code)
            why = f"the cell was not run: {refused}" if refused else ""
            if not refused:
                plots, error = run_cell(code)
                error = tools.condense_error(str(error), code=code) if error else ""
                got, long = read(plots, [f for _, f in figures])
                left = [f'"{f["title"]}"' for i, (_, f) in enumerate(figures) if i not in got]
                why = "" if not left else f"the cell failed: {tools.exception_line(error)[:200]}" if error else TOO_LONG if long else LEFT_OUT.format(titles=", ".join(left))
            for i, plot in got.items():
                drawn[figures[i][0]], by[figures[i][0]] = plot, code
        if not why:
            break
        shown = (f"\n```python\n{code.rstrip()}\n```" if code else "") + (f"\nERROR:\n{error}" if error else "")
        note = "\n\n" + AGAIN.format(why=why, shown=shown)
    cells = [{"code": code, "keys": [k for k, _ in figures if by.get(k) == code]} for code in dict.fromkeys(by.values())]
    return {"drawn": drawn, "cells": cells, "failed": why if len(drawn) < len(figures) else "", "calls": calls, "cost": cost}


def lost(why: str, calls: int = 0) -> dict:
    """A round that broke off, as draw() gives one: nothing drawn, why, and the calls it had made."""
    return {"drawn": {}, "cells": [], "failed": why, "calls": calls, "cost": 0.0}


def settle(run: Run, figures: list, made: dict, secs: float = 0.0) -> None:
    """A round taken into its run. The framing says of each figure what its draft is (`drafts`, by key: its basis and
    how it is laid out - its panels, where it drew any -, or why there is none and how often it was tried), and the
    round is the conversation's last turn: the figures drawn, each with its basis, the ones left without a draft and
    why, the seconds, the cost and the number of its last call among the draft's. The cells that drew stand on the
    run's record."""
    framing, kept = run.framing or {}, dict((run.framing or {}).get("drafts") or {})
    for k, _ in figures:
        got = made["drawn"].get(k)
        laid = panels(got["plot"]) if got else ""
        kept[k] = {"basis": got["basis"], **({"panels": laid} if laid else {})} if got else {"failed": made["failed"], "tries": int((kept.get(k) or {}).get("tries") or 0) + 1}
    calls = int(framing.get("draft_calls") or 0) + made["calls"]
    missing = [f["title"] for k, f in figures if k not in made["drawn"]]
    turn = {"who": "draft", "drawn": [{"title": f["title"], "basis": made["drawn"][k]["basis"]} for k, f in figures if k in made["drawn"]],
            **({"missing": missing, "failed": made["failed"]} if missing else {}),
            "v": briefs.latest(framing).get("version") or len(framing.get("versions") or []), "secs": round(secs, 1), "cost": round(made["cost"], 4),
            **({"call": calls} if made["calls"] else {})}
    run.drafts = list(run.drafts) + made["cells"]
    run.framing = steps.take({**framing, "drafts": kept, "draft_calls": calls, "turns": list(framing.get("turns") or []) + [turn]})


def line(turn: dict) -> str:
    """A round as a line of the Pathfinder's CONVERSATION block: the figures drawn, each by its title with what its
    numbers are, and the ones without a draft, with why."""
    drawn = [f"\"{d['title']}\" ({'computed' if d.get('basis') == COMPUTED else 'on made-up numbers'})" for d in turn.get("drawn", [])]
    missing = ", ".join(f'"{t}"' for t in turn.get("missing", []))
    return "Draft of the figures: " + "; ".join((["drawn - " + ", ".join(drawn)] if drawn else []) + ([f"not drawn - {missing}: {turn.get('failed', '')}"] if missing else []))


def layouts(run: Run) -> list:
    """What the step that draws the figures after the report is given of their drafts: the panels of each (panels()),
    in the order of the figures the run's brief holds - '' for one without a draft, or with none under the question
    the brief asks. The draft's code, its look and its numbers are not given (0376)."""
    kept, brief = (run.framing or {}).get("drafts") or {}, run.brief or {}
    return [(kept.get(key(brief.get("question") or run.question, f)) or {}).get("panels", "") for f in brief.get("figures", [])]


def saved_code(nb: Notebook, run_id: str, chars: int = SAVED_CHARS) -> str:
    """The code of an analysis a brief builds on, for the model that writes the cell: the cells along its path, in
    the order they ran, each under its number, the ones that drew figures said so. Where they are longer than
    `chars` together, the ones that fit stay: the cells that drew first, then the others, the last ones before the
    earlier - and how many were left out is said."""
    cells = nb.path_cells(str(run_id))
    block = lambda t: f"--- cell {t.cell_no}{' (drew its figures)' if t.figures else ''} ---\n```python\n{t.code.rstrip()}\n```"      # noqa: E731
    room, keep = chars, set()
    for t in [t for t in reversed(cells) if t.figures] + [t for t in reversed(cells) if not t.figures]:      # the last cell that drew, whatever its length
        room -= len(block(t))
        if room < 0 and keep:
            break
        keep.add(t.cell_no)
    left = len(cells) - len(keep)
    return "\n\n".join(([f"({left} cell{'s' if left != 1 else ''} left out)"] if left else []) + [block(t) for t in cells if t.cell_no in keep])


class Plots:
    """The plots of the drafts, a file each: <storage>/drafts/<thread>/<run>/<key>.json, the plot as the executor
    gave it. They go with the thread (web_app/cleanup.py)."""

    def __init__(self, storage_dir: str):
        self.dir = os.path.join(storage_dir, "drafts")

    def _path(self, thread, run, key) -> str:
        """Where a plot is kept: under the letters, digits, dashes and underscores of its thread, its run and its
        key - '' where one of them has none, which is no file."""
        parts = [re.sub(r"[^A-Za-z0-9_-]", "", str(s)) for s in (thread, run, key)]
        return os.path.join(self.dir, parts[0], parts[1], parts[2] + ".json") if all(parts) else ""

    def put(self, thread, run, key, plot: str) -> None:
        path = self._path(thread, run, key)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path + ".part", "w", encoding="utf-8") as fh:
            fh.write(plot)
        os.replace(path + ".part", path)

    def get(self, thread, run, key) -> Optional[str]:
        try:
            with open(self._path(thread, run, key), encoding="utf-8") as fh:
                return fh.read()
        except OSError:
            return None

    def carry(self, thread, runs, run) -> int:
        """The plots kept under `runs` kept under `run` too - of a figure two of them have, the first's; one `run` has
        already stays as it is. A branch's, from the chains it went on from (lineage()). Returns how many it kept."""
        if not self._path(thread, run, "k"):
            return 0
        kept = 0
        for src in runs:
            folder = os.path.dirname(self._path(thread, src, "k"))
            for name in sorted(os.listdir(folder)) if folder and os.path.isdir(folder) else []:
                key = name[:-len(".json")] if name.endswith(".json") else ""
                plot = self.get(thread, src, key) if key and self.get(thread, run, key) is None else None
                if plot is not None:
                    self.put(thread, run, key, plot)
                    kept += 1
        return kept


def lineage(notebook: Optional[Notebook], run_id) -> list:
    """A run and the chains it went on from, nearest first: a branch's `branch["of"]`, that one's, and so on to a run that
    is no branch, or one the record no longer has (2.9). A branch runs under their brief, whose figures were drafted
    before the first of them ran: their drafts are its drafts (0331)."""
    out, run = [str(run_id)], notebook.runs.get(str(run_id)) if notebook is not None else None
    while run is not None and run.branch and str(run.branch.get("of")) not in out:
        out.append(str(run.branch["of"]))
        run = notebook.runs.get(out[-1])
    return out
