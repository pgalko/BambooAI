# ---- the loop over a real kernel, with a scripted analyst ----
df = pd.DataFrame({"unit": np.repeat(["a", "b", "c", "d"], 50), "arm": np.tile(["A", "B"], 100),
                   "x": np.random.default_rng(0).normal(size=200)})
df.loc[df.arm == "B", "x"] += 0.5
NOTE = "- Question as understood: is B higher than A\n- Best estimate so far: none yet\n- Held fixed: nothing\n- Open doubts: unit clustering\n- Plan: compute\n- Names: df"
SCRIPT = [
 "###NOTE###\n" + NOTE + "\n###ACTION###\nCELL\n```python\ng = df.groupby('arm')['x'].mean()\nprint('means', g.round(3).to_dict())\n```",
 "###NOTE###\n" + NOTE + "\n###ACTION###\nCELL\n```python\nbad_syntax(\n```",
 "###NOTE###\n" + NOTE + "\n###ACTION###\nNAMES",
 "###NOTE###\n" + NOTE + "\n###ACTION###\nCELL\n```python\ndiff = round(g['B'] - g['A'], 3)\nper_unit = df.groupby(['unit','arm'])['x'].mean().unstack()\nprint('diff', diff)\nprint('n units', per_unit.shape[0])\n```",
 "###NOTE###\n" + NOTE + "\n###ACTION###\nSHOW 1",
 "###NOTE###\n" + NOTE.replace("none yet", "B-A = see cell 2") + "\n###ACTION###\nREPORT\n# B is higher than A by a small margin.\n\n## Answer\nB exceeds A by {DIFF} units on average across 4 units [cell 2]; the group means are in [cell 1]. The spread 0.999 is a made-up number.\n\n| arm | mean |\n|---|---|---|\n| A | 1 |\n",
]
calls = {"n": 0, "prompts": []}
def fake_llm(system, user, **hints):
    calls["prompts"].append(user)
    if user.startswith("Rewrite the technical report"):      # the seat's scaffold around the text, the title line forgotten, a cell citation left bare (2026-10-17: as a live Rewriter wrote)
        return "###STEP###\nI will rewrite.\n###NOTE###\n**Question as understood:** rewrite\n###ACTION###\nREPORT\n\nB is higher than A by about {DIFF} units, see cell 2 and [cells 1, 2]; and 7.777 is invented.", {"cost": 0.01}
    if system.startswith("You are drawing the figures"): return "NONE", {"cost": 0}
    i = min(calls["n"], len(SCRIPT) - 1); calls["n"] += 1
    return SCRIPT[i], {"cost": 0.05, "prompt_tokens": 100, "completion_tokens": 50}
kernel = PersistentKernel(df=df); store = NotebookStore(tempfile.mkdtemp()); nb2 = Notebook("t2")
events = []
s = Session(kernel, nb2, fake_llm, store=store, emit=events.append, data_description="200 rows", kernel_factory=lambda: PersistentKernel(df=df))
# make the report's {DIFF} concrete after cell 2 runs: patch SCRIPT lazily via a closure
diff_value = {}
orig_run_cell = s.kernel.execute
run = None
try:
    # first two cells run; capture diff from cell 2's stdout then substitute in the report text
    class LLM:
        def __call__(self, system, user, **hints):
            text, usage = fake_llm(system, user)
            if "{DIFF}" in text:
                cells = nb2.path_cells(list(nb2.runs)[0])
                out = next((c.stdout for c in cells if "diff" in (c.stdout or "")), "diff 0.0")
                val = out.split("diff")[1].split()[0]
                text = text.replace("{DIFF}", val)
            return text, usage
    s.llm = LLM()
    run = s.run("Is B higher than A?", budget=Budget(turns=10, dollars=1.0))
finally:
    kernel.cleanup()
kinds = [t.kind for t in run.turns]
check("loop: every action kind ran and was recorded, in order",
      kinds == ["cell", "cell", "names", "cell", "show", "report"], kinds)
# 2026-11-28 (Palo): the plain version had been one more call at the end of every analysis, read or not. A run ends without it now;
# it is written when the person asks for it - the same call, made later (session.rewrite)
from analyst.session import rewrite as _rewrite, REWRITE_TASK as _TASK
_own, _under = run.report[:run.report_end], run.report[run.report_end:]
check("a run ends without a plain version: no call asks for one, none is on the record, no card or text of one is streamed; and the run says where its report ends - under it only the session's own lines",
      run.rewrite == "" and not any(p.startswith("Rewrite") for p in calls["prompts"]) and not any(e.get("turn") == "rewrite" or e.get("type") == "rewrite" for e in events)
      and _own.startswith("# B is higher than A by a small margin.\n") and _own.rstrip().endswith("| A | 1 |") and "CHECK" not in _own and "Replay" not in _own
      and [ln[:8] for ln in _under.split("\n\n") if ln] == ["> CHECK:", "> Replay"], (run.report_end, _under))
from analyst.session import contract_of as _contract_of, REWRITE_EMPTY as _EMPTY
from analyst.notebook import run_facts as _facts
_asked, _wall = len(calls["prompts"]), _facts(run)["wall"]
_blank = []
for _reply in ("", "  \n", "###STEP###\nI will rewrite.\n###ACTION###\nREPORT\n"):
    try:
        _rewrite(lambda system, user, **kw: (_reply, {"cost": 0.01}), run, s.system)
    except ValueError as exc:
        _blank.append(str(exc))
check("the plain version: a reply without a text - empty, blank, the seat's scaffold and nothing in it - is none: it is said, and nothing is kept of it, so it can be asked for again",
      _blank == [_EMPTY] * 3 and run.rewrite == "" and [t.kind for t in run.turns] == kinds, (_blank, run.rewrite))
_turn = _rewrite(s.llm, run, s.system)
_turn.created = run.created + 3 * 86400            # asked for three days after the run
store.save(nb2)
check("the plain version is no part of how long the run took - it may be written days later; and the contract it is written under is the run's own, as the loop built it",
      _facts(run)["wall"] == _wall > 0 and _contract_of(run, False, False) == s.system == CONTRACT and _contract_of(run, True, False) == contract(True) and _contract_of(run, False, True) == contract(False, context=True),
      (_wall, _facts(run)["wall"]))
_was = (run.report_end, run.rewrite, list(run.turns))
_old_seen = []
run.report_end = 0                                 # a run made before the report's end was kept: the plain version is made from all the record has under `report`
_rewrite(lambda system, user, **kw: (_old_seen.append(user), ("# T\n\nplain", {"cost": 0}))[1], run, s.system)
check("a run from before its report's end was marked gives the Rewriter the report as the record has it", _old_seen == [_TASK + run.report], _old_seen[0][-200:] if _old_seen else None)
run.report_end, run.rewrite, run.turns = _was
check("the plain version, when asked for: one call, under the contract the run worked under, of the task and the report itself - none of the lines the session put under it; its turn joins the record, "
      "with what the call cost and took",
      len(calls["prompts"]) == _asked + 1 and calls["prompts"][-1] == _TASK + _own and _turn is run.turns[-1] and _turn.kind == "rewrite" and _turn.text == run.rewrite
      and _turn.usage["cost"] == 0.01 and 0 <= _turn.usage["elapsed"] < 5 and [t.kind for t in run.turns] == kinds + ["rewrite"], (_turn.usage, calls["prompts"][-1][-200:]))
check("the report's title (2026-10-17): the report's first line, read without its marks or full stop, kept on the run and left in the report; the plain-language text has the seat's scaffold off, its cell citations out in any dress, and the same title as its first line",
      run.title == "B is higher than A by a small margin" and run.report.startswith("# B is higher than A by a small margin.\n") and run.rewrite.startswith("# B is higher than A by a small margin\n\nB is higher than A by about ")
      and "cell" not in run.rewrite.split("CHECK")[0] and "###" not in run.rewrite and "I will rewrite" not in run.rewrite and ", see; and 7.777" not in run.rewrite and run.turns[-1].text == run.rewrite, (run.title, run.rewrite[:160]))
cells = run.cells()
check("loop: only committed cells get numbers (the syntax error did not), numbering along the path",
      [c.cell_no for c in cells] == [1, 2] and run.turns[1].error and run.turns[1].cell_no is None)
check("loop: the kernel state persisted across cells (cell 2 used g from cell 1)", "n units 4" in cells[1].stdout)
check("loop: a committed cell's record names the kernel's state after it - which kernel, which step (2.9: the kernel goes back to it) - and a cell that failed, or a turn that ran none, names no state",
      [c.snap for c in cells] == [f"{kernel.uid}:1", f"{kernel.uid}:2"] and [t.snap for t in run.turns if t.cell_no is None] == [""] * 5, [t.snap for t in run.turns])
check("loop: SHOW re-opened cell 1 into the next prompt", any("SHOWN:" in p and "means" in p for p in calls["prompts"]))
check("loop: the prompt carries the contract's seven-heading note and collapses nothing while under the recent window",
      all("YOUR NOTE" in p for p in calls["prompts"][1:6]))
check("report: the technical guard flagged the invented 0.999 and nothing else",
      "CHECK: 1 number(s)" in run.report and "0.999" in run.report.split("CHECK")[1])
check("report: the table separator was repaired to the header's width", "|---|---|\n" in run.report and "|---|---|---|" not in run.report)
check("rewrite: the guard flagged the invented 7.777, in a line of its own under the plain version", "\n\n> CHECK:" in run.rewrite and "7.777" in run.rewrite.split("\n\n> CHECK:")[-1], run.rewrite[-200:])
check("replay: assembled the two cited cells and reproduced them in a fresh kernel",
      run.replay_status == "reproduced" and "# --- cell 1 ---" in run.replay_script and "# --- cell 2 ---" in run.replay_script, run.replay_status)
kinds_seen = [e.get("type") for e in events]
check("emit: the replay announces itself before it runs and reports when done (replay_start with the cell count, then replay_end with the line), in that order and before replay_status",
      "replay_start" in kinds_seen and "replay_end" in kinds_seen and kinds_seen.index("replay_start") < kinds_seen.index("replay_end") < kinds_seen.index("replay_status")
      and next(e for e in events if e.get("type") == "replay_start").get("cells") == 2 and "reproduced" in (next(e for e in events if e.get("type") == "replay_end").get("line") or ""),
      [k for k in kinds_seen if "replay" in str(k)])
check("emit: cells, show, names, report, replay_status all streamed",
      {e["type"] for e in events} >= {"cell", "names", "show", "report", "replay_status"})
saved = store.load("t2"); rr = saved.runs[run.id]
check("store: the run is on disk with its turns, reports, replay and title; a record carrying a key this version does not know loads all the same", rr.report == run.report and rr.replay_status == "reproduced" and len(rr.turns) == 7 and rr.title == run.title
      and Notebook.from_dict({"thread_id": "x", "runs": {"r": {"id": "r", "parent": None, "question": "q", "lead": "an old key", "turns": [{"kind": "cell", "stranger": 1}]}}}).runs["r"].question == "q")

# ---- error correction: the analyst SEES its failures; the namespace keeps pd/np/plt through a rollback ----
FAILS = ["###NOTE###\n" + NOTE + "\n###ACTION###\nCELL\n```python\nx = 1.5\nprint(x.round(2))\n```",           # fails: float has no round
         "###NOTE###\n" + NOTE + "\n###ACTION###\nCELL\n```python\nprint(pd.__version__ is not None, np.pi > 3)\n```",   # pd/np survive the rollback
         "###NOTE###\n" + NOTE + "\n###ACTION###\nCELL\n```python\nundefined_name + 1\n```",
         "###NOTE###\n" + NOTE + "\n###ACTION###\nCELL\n```python\nundefined_name + 2\n```",
         "###NOTE###\n" + NOTE + "\n###ACTION###\nREPORT\n## Answer\nDone [cell 1].\n"]
seen = {"prompts": []}
def fail_llm(system, user, **hints):
    seen["prompts"].append(user)
    if system.startswith("You are drawing the figures"): return "NONE", {"cost": 0}
    i = min(len(seen["prompts"]) - 1, len(FAILS) - 1); return FAILS[i], {"cost": 0.01}
k2 = PersistentKernel(df=df); nb3 = Notebook("t3")
s3 = Session(k2, nb3, fail_llm, data_description="d")
try:
    r3 = s3.run("q", budget=Budget(turns=8, dollars=1.0))
finally:
    k2.cleanup()
kinds3 = [(t.kind, bool(t.error)) for t in r3.turns]
check("kernel: pd/np/plt are in the namespace without an import, and survive the rollback of a failed cell",
      kinds3[0] == ("cell", True) and kinds3[1] == ("cell", False) and "True True" in r3.turns[1].stdout, (kinds3, r3.turns[1].stdout, r3.turns[1].error[-120:]))
check("a failed cell is fed back to the analyst with its code and traceback, marked rolled back",
      "YOUR LAST CELL FAILED" in seen["prompts"][1] and "has no attribute 'round'" in seen["prompts"][1] and "x.round(2)" in seen["prompts"][1])
check("two failures in a row are said - the fact, no advice; one failure is not",
      "attempts in a row have failed" in seen["prompts"][4] and "attempts in a row have failed" not in seen["prompts"][1])
check("failed attempts are listed in CELLS SO FAR for the rest of the run",
      "FAILED ATTEMPTS THIS RUN" in [p_ for p_ in seen["prompts"] if "TASK:" in p_][-1] and "undefined_name" in [p_ for p_ in seen["prompts"] if "TASK:" in p_][-1])
_fa = [p_ for p_ in seen["prompts"] if "TASK:" in p_][-1]
_fa = _fa[_fa.find("FAILED ATTEMPTS THIS RUN"):]
check("failed attempts are placed in time - the turn, and the last cell committed before it (2026-10-11: a failure at turn 1 listed after cell 2 read as a failure after cell 2)",
      "- turn 1, before any cell:" in _fa and "has no attribute 'round'" in _fa.split("- turn 3")[0] and "- turn 3, after cell 1:" in _fa and "- turn 4, after cell 1:" in _fa
      and _fa.index("turn 1,") < _fa.index("turn 3,") < _fa.index("turn 4,"), _fa)

# ---- error condensing: the exception line first, verbose tails cut ----
from analyst.tools import condense_error, exception_line
from analyst import tools
long_err = ("Traceback (most recent call last):\n  File \"/tmp/k.py\", line 378, in <module>\n    exec(_user_code, G)\n  File \"<string>\", line 153, in <module>\n"
            "  File \"/site/plotly/_box.py\", line 3638, in __init__\n    self._process_kwargs(**dict(arg, **kwargs))\n"
            "ValueError: Invalid property specified for object of type plotly.graph_objs.Box: 'points'\n\nDid you mean \"pointpos\"?\n\n    Valid properties:\n"
            + "".join(f"        prop{i}\n            a long description of prop{i}\n" for i in range(200)) + "\n[delv-e: the failed attempt was rolled back]")
c = condense_error(long_err)
check("condense: the exception line comes first, the cell line and the hint follow, the property list is cut",
      c.startswith("ValueError: Invalid property") and "in your cell, line 153" in c and 'Did you mean "pointpos"' in c and len(c) < 1500 and "prop150" not in c, c[:200])
check("exception_line: names the error, never the rollback notice", exception_line(long_err).startswith("ValueError:"))

# ---- assembly dependencies ----
from analyst.notebook import Turn
cs = [Turn(kind="cell", code="import numpy as np\nbase = 3", cell_no=1, stdout="3"),
      Turn(kind="cell", code="junk = 99\nprint(junk)", cell_no=2, stdout="99"),
      Turn(kind="cell", code="y = base * 2\nprint('y', y)", cell_no=3, stdout="y 6")]
script, order = replay.assemble(cs, "the answer is 6 [cell 3]")
check("assemble: the committed record up to the last cited cell, unpruned (hidden dependencies survive)", order == [1, 2, 3], order)
check("assemble: citing only an early cell stops the record there", replay.assemble(cs, "see [cell 1]")[1] == [1])
check("assemble: a figure reference counts as a citation", replay.assemble(cs, "see [fig 2]")[1] == [1, 2])
# figures of earlier runs are not this run's plots: the parent's cells run for state, their fig.show() is muted
parent = [Turn(kind="cell", cell_no=1, code="import plotly.graph_objects as go\nfig = go.Figure(); fig.show()", stdout="x"),
          Turn(kind="cell", cell_no=2, code="y = 2", stdout="x")]
child = [Turn(kind="cell", cell_no=3, code="fig2 = go.Figure(); fig2.show()\nprint(y)", stdout="2")]
script, order = replay.assemble(parent + child, "fixed: [cell 3] [fig 3]", own=child)
shown = []
import types, sys
fake_pio = types.SimpleNamespace(show=lambda fig, *a, **k: shown.append(fig))
class _Fig:
    def show(self): import plotly.io as pio; pio.show(self)
fake_go = types.SimpleNamespace(Figure=_Fig)
sys.modules['plotly'] = types.SimpleNamespace(io=fake_pio, graph_objects=fake_go); sys.modules['plotly.io'] = fake_pio; sys.modules['plotly.graph_objects'] = fake_go
ns = {}; exec(script, ns)
check("assemble: the parent's figure is not captured, the child's is; the parent's state (y) still reaches the child",
      order == [1, 2, 3] and len(shown) == 1 and ns.get("y") == 2, (order, len(shown)))
shown.clear(); script2, _ = replay.assemble(parent + child, "see the earlier [fig 1] and [cell 3]", own=child); exec(script2, {})
check("assemble: an earlier figure the report cites as [fig n] is captured again on request", len(shown) == 2)
for k in ('plotly', 'plotly.io', 'plotly.graph_objects'): sys.modules.pop(k, None)
