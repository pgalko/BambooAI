# ---- 0310 (docs/ARCHITECT_DESIGN.md §2.20): the draft of the figures - a model writes one cell, the host runs it where no data is, and what it drew is kept, a plot to a figure
_dq, (_df1, _df2) = "Did it work?", briefs.normalise(_fgb)["figures"]      # the figures as a brief holds them
_k1, _k2 = drafts.key(_dq, _df1), drafts.key(_dq, _df2)
_alone1, _alone2 = drafts.key("", _df1), drafts.key("", _df2)      # the keys the figures have alone: a draft on made-up numbers is kept there (0396)
_dv = briefs.version(briefs.version({}, {"question": _dq, "decision": "d"}), {**_fgb, "question": _dq}, by="architect")      # two versions: the second holds the two figures
_dk = drafts.keyed({**_dv, "versions": [{**_dv["versions"][0], "keys": ["stale"]}, _dv["versions"][1]]})
check("draft.key and draft.keyed (0310): a figure's key under a question is one of the question as it stands and the figure as it is described - the same again gives the same key, another wording or "
      "another description another; the framing carries the keys of each version's figures beside its brief, in the figures' order, and none where a version holds no figure; the framing passed "
      "in is not altered",
      bool(re.fullmatch(r"[0-9a-f]{12}", _k1)) and _k1 != _k2 and drafts.key(" Did it  work? ", dict(_df1)) == _k1 and drafts.key("Did it work at all?", _df1) != _k1
      and drafts.key(_dq, {**_df1, "note": "Another."}) != _k1 and drafts.key(_dq, {"title": "T"}) == drafts.key(_dq, {"title": "T"}) != drafts.key(_dq, {"title": "t"})
      and [v.get("keys") for v in _dk["versions"]] == [None, [_k1, _k2]] and _dk["versions"][1]["brief"] == _dv["versions"][1]["brief"] and "keys" not in _dv["versions"][1]
      and drafts.keyed({}) == {"versions": []} and drafts.keyed(None) == {"versions": []} and drafts.keyed({**_dv, "at": 1})["at"] == 1, _dk["versions"])
_due = lambda f: [k for k, _ in drafts.due(f)]      # noqa: E731
_moved = briefs.version({**_dv, "drafts": {_k1: {"basis": "computed"}, _k2: {"basis": "made up"}}}, {**_fgb, "question": "Did it work at all?"})
check("draft.due (0310): the figures of the brief in use that are to be drawn now - each one without a draft, with its key; one drawn is not drawn again; one whose draft could not be drawn is tried "
      "once more and then left; none while the Pathfinder goes on by itself, after its lookups, a reading or a part it opened - the reply after is the one that counts; the version the person went "
      "back to decides; under another wording of the question a figure whose draft is kept under the question - a computed one, or one kept before 0396 - is due again, and one on made-up numbers, "
      "kept under the figure alone, is not (0396)",
      _due(_dv) == [_k1, _k2] and drafts.due(_dv)[0] == (_k1, _df1) and _due({**_dv, "drafts": {_k1: {"basis": "computed"}}}) == [_k2]
      and _due({**_dv, "drafts": {_k1: {"basis": "made up"}, _k2: {"failed": "x", "tries": 1}}}) == [_k2] and _due({**_dv, "drafts": {_k1: {"basis": "made up"}, _k2: {"failed": "x"}}}) == [_k2]
      and _due({**_dv, "drafts": {_k1: {"basis": "made up"}, _k2: {"failed": "x", "tries": 2}}}) == [] and drafts.TRIES == 2
      and all(_due({**_dv, "turns": [{"who": "architect", "text": "t"}, {"who": w}]}) == [] for w in ("check", "memory", "opened"))
      and _due({**_dv, "turns": [{"who": "check"}, {"who": "architect", "text": "t"}]}) == [_k1, _k2] and _due({**_dv, "turns": [{"who": "draft"}]}) == [_k1, _k2]
      and _due({**_dv, "at": 1}) == [] and _due({}) == [] and _due(None) == []
      and _due(_moved) == [drafts.key("Did it work at all?", f) for f in (_df1, _df2)] and _due({**_moved, "at": 2}) == []
      and _due(briefs.version({**_dv, "drafts": {_k1: {"basis": "computed"}, _alone2: {"basis": "made up"}}}, {**_fgb, "question": "Did it work at all?"})) == [drafts.key("Did it work at all?", _df1)]
      and _due({**_dv, "drafts": {_k1: {"basis": "computed"}, _alone2: {"basis": "made up"}}}) == [], (_due(_dv), _due(_moved)))
_dp = drafts.prompt(" Did it work? ", [_df1, _df2])
check("draft.prompt and draft.cell (0310): the model that writes the cell reads the question as it stands and the figures in words, numbered - and, where there is one, the cell that last drew "
      "figures for the question, the code of the analyses the question follows (0395) and that of the saved analysis the brief builds on; the cell is the code of the reply's python block - of each, in order, where it holds more than one - and "
      "there is none in a reply without a block, with an empty one or with one that never ends",
      _dp == ('QUESTION:\nDid it work?\n\nFIGURES TO DRAW:\n1. "After against before" - bars; x: part; y: y; holds: before, after; to make clear: How far apart the two stand.\n'
              '2. "The rise in percent" - a line chart; holds: rise\n\nReply with the cell.')
      and drafts.prompt("q", [_df2], before=" x = 1\n", saved=" --- cell 1 ---\n") == ('QUESTION:\nq\n\nFIGURES TO DRAW:\n1. "The rise in percent" - a line chart; holds: rise\n\nTHE DRAFT BEFORE:\n'
                                                                                       '```python\nx = 1\n```\n\nA SAVED ANALYSIS THE QUESTION BUILDS ON:\n--- cell 1 ---\n\nReply with the cell.')
      and drafts.prompt("q", [_df2], before=" \n", saved="") == drafts.prompt("q", [_df2]) == drafts.prompt("q", [_df2], followed=" \n")
      and drafts.prompt("q", [_df2], before="x = 1", saved="--- cell 1 ---", followed=" --- cell 7 ---\n") == ('QUESTION:\nq\n\nFIGURES TO DRAW:\n1. "The rise in percent" - a line chart; holds: rise\n\nTHE DRAFT BEFORE:\n'
          '```python\nx = 1\n```\n\nTHE ANALYSES THE QUESTION FOLLOWS:\n--- cell 7 ---\n\nA SAVED ANALYSIS THE QUESTION BUILDS ON:\n--- cell 1 ---\n\nReply with the cell.')
      and drafts.cell("Here:\n```python\nx = 1\n```\nand\n```py\ny = 2\n\n```\n") == "x = 1\n\ny = 2" and drafts.cell("```\nz = 3\n```") == "z = 3" and drafts.cell("```python  \n  w = 4\n```") == "  w = 4"
      and drafts.cell("x = 1") == "" and drafts.cell("```python\nx = 1") == "" and drafts.cell(None) == "" and drafts.cell("```python\n\n```") == "", _dp)
_ok_cell = ("import numpy as np\nfrom scipy.integrate import solve_ivp\nimport plotly.graph_objects as go\nfrom plotly.subplots import make_subplots\nimport pandas as pd, math, random\n"
            "def load_curve(t):\n    return np.sin(t)\nd = pd.DataFrame({'load': [1, 2]})\nsaved = d.load.mean()\nspread = d.unloaded(0.5)\nvars = d.var()\ninput = vars + 1\n"
            "fig = go.Figure(go.Scatter(y=load_curve(np.arange(3)) + saved))\n"
            "fig.update_layout(title=f'T {1}', meta='computed')\nfig.show()")
_only = "a draft imports numpy, scipy, pandas, plotly and the standard maths modules, and nothing else"
_file = lambda name: f"it reads or writes a file ({name}): a draft has no data and loads none"      # noqa: E731
_uses = lambda name: f"it uses {name}: a draft computes and draws, and nothing else"      # noqa: E731
_refused = {"import os\nx = 1": f"it imports os: {_only}", "from pathlib import Path": f"it imports pathlib: {_only}", "import numpy as np, requests": f"it imports requests: {_only}",
            "from . import x": f"it imports .: {_only}", "from ..mod import x": f"it imports ..mod: {_only}", "import plotly, urllib.request": f"it imports urllib.request: {_only}",
            "import pandas as pd\nd = pd.read_csv('f.csv')": _file("read_csv"), "from numpy import loadtxt": _file("loadtxt"), "import numpy as np\nnp.load('x.npy')": _file("load"),
            "fig.write_html('x.html')": _file("write_html"), "d.to_csv('x.csv')": _file("to_csv"), "np.savetxt('f', a)": _file("savetxt"), "a.tofile('f')": _file("tofile"),
            "x = open('f').read()": _uses("open"), "eval('1')": _uses("eval"), "getattr(pd, 'x')": _uses("getattr"), "().__class__": _uses("__class__"), "__import__('os')": _uses("__import__"),
            "exec('x = 1')": _uses("exec"), "g = globals()": _uses("globals")}
check("draft.screen (0310): a cell is run only where it parses, imports nothing but numpy, scipy, pandas, plotly and the maths modules, calls nothing that reads or writes a file, and uses no "
      "name that leads out of the cell - the reason is said in words the model can act on. What only looks like it is let through: a function of the cell's own named like a loader, a column "
      "read as an attribute, a name that begins like one, a call whose name only holds such a word, a variable named vars or input. The cell is given no data; this keeps one that means "
      "well from reading the person's files",
      drafts.screen(_ok_cell) == "" and drafts.screen("x = 1") == "" and drafts.screen("") == ""
      and not {c: (drafts.screen(c), why) for c, why in _refused.items() if drafts.screen(c) != why}
      and drafts.screen("x = (").startswith("it does not parse - ") and drafts.screen("x = (").endswith(", line 1") and drafts.screen("def f(:\n  pass").startswith("it does not parse - ")
      and drafts.MODULES[:4] == ("numpy", "scipy", "pandas", "plotly") and "os" not in drafts.MODULES and "requests" not in drafts.MODULES,
      {c: (drafts.screen(c), why) for c, why in _refused.items() if drafts.screen(c) != why})
_png = {"data": "iVBOR", "format": "png"}
_pa, _pr = _plot("AFTER against  before", "computed"), _plot("The rise in percent (draft)")
_r1 = drafts.read([_pr, _png, _pa, _plot("One more")], [_df1, _df2])
_plain = {"data": json.dumps({"data": [{"type": "bar"}], "layout": {"title": "After against before", "meta": {"basis": "computed"}}}), "format": "json"}
_plain2 = {"data": json.dumps({"data": [{"type": "scatter"}], "layout": {"title": "The rise in percent"}}), "format": "json"}      # a title as a plain text, as an older Plotly writes one
_nothing = [{"data": json.dumps({"data": [], "layout": {"title": {"text": "After against before"}}}), "format": "json"}, {"data": "{not json", "format": "json"}, {"data": "[1]", "format": "json"},
            {"data": "<div>After against before</div>", "format": "html"}, {"data": json.dumps({"layout": {"title": {"text": "After against before"}}}), "format": "json"}, "x", None]
check("draft.read (0310): what a cell drew, a plot to a figure - a plot stands for the figure whose title it carries, whatever the order they were shown in, the case and the words around it; one "
      "under another title stands for the figure left only where as many plots as figures were drawn - in the order shown; otherwise nothing is guessed - and so does a second plot under a title that has its "
      "figure. A title may be a plain text. Only a Plotly figure with something drawn counts: a picture, "
      "a page, a plot without a trace and what does not parse are passed over, and one too long to keep is counted. A figure is computed only where its cell said so, in so many words: any "
      "other is made up",
      _r1 == ({0: {"plot": _pa["data"], "basis": "computed"}, 1: {"plot": _pr["data"], "basis": "made up"}}, 0)
      and drafts.read([_plot("Something else"), _plot("After against before")], [_df1, _df2])[0] == {0: {"plot": _plot("After against before")["data"], "basis": "made up"},
                                                                                                    1: {"plot": _plot("Something else")["data"], "basis": "made up"}}
      and drafts.read([_plot("Something else")], [_df1, _df2]) == ({}, 0) and drafts.read([_plot("Something else"), _plot("x"), _plot("y")], [_df1, _df2]) == ({}, 0)
      and drafts.read([_plot("Something else")], [_df1])[0] == {0: {"plot": _plot("Something else")["data"], "basis": "made up"}}
      and drafts.read([_plain], [_df1]) == ({0: {"plot": _plain["data"], "basis": "made up"}}, 0) and drafts.read([_plot("After against before", "Computed")], [_df1])[0][0]["basis"] == "made up"
      and drafts.read([_plain2, _plain], [_df1, _df2])[0] == {0: {"plot": _plain["data"], "basis": "made up"}, 1: {"plot": _plain2["data"], "basis": "made up"}}
      and drafts.read([_plot("One thing"), _plot("Another", "computed")], [_df1, _df2])[0] == {0: {"plot": _plot("One thing")["data"], "basis": "made up"},
                                                                                              1: {"plot": _plot("Another", "computed")["data"], "basis": "computed"}}
      and drafts.read([_plot("After against before"), _plot("After against before", "computed")], [_df1, _df2])[0] == {0: {"plot": _plot("After against before")["data"], "basis": "made up"},
                                                                                                                      1: {"plot": _plot("After against before", "computed")["data"], "basis": "computed"}}
      and drafts.read(_nothing, [_df1]) == ({}, 0) and drafts.read([_plot("After against before", pad=drafts.PLOT_CHARS)], [_df1]) == ({}, 1)
      and drafts.read(None, [_df1]) == ({}, 0) and drafts.read([_plot("no figure to stand for")], []) == ({}, 0) and (drafts.COMPUTED, drafts.MADE_UP) == ("computed", "made up")
      and drafts.PLOT_CHARS == 1_500_000, _r1)
_blk = lambda code: "```python\n" + code + "\n```"      # noqa: E731
_both = [_plot("After against before", "computed"), _plot("The rise in percent")]
_boom = 'Traceback (most recent call last):\n  File "<string>", line 1, in <module>\nZeroDivisionError: division by zero'
def _draft_run(replies, runs, usages=None, before=None, saved="", asked=None, followed=""):
    """One round on a framing run whose brief holds the two figures: the replies and what the cells gave are scripted. Returns the run, the round, what the model was sent and the cells run."""
    nb = Notebook("d"); r = nb.new_run(asked or _dq); r.status = "framing"; r.framing = drafts.keyed(_dv); r.drafts = list(before or [])
    seen, ran = [], []
    def llm(system, user, **kw):
        seen.append((system, user, kw))
        return replies[len(seen) - 1], (usages[len(seen) - 1] if usages else {"cost": 0.002})
    def run_cell(code):
        ran.append(code)
        return runs[len(ran) - 1]
    return r, drafts.draw(llm, run_cell, r, drafts.due(r.framing), saved, followed), seen, ran
_again = lambda why, shown="": "\n\nYOUR LAST REPLY DID NOT GIVE THE DRAFT: " + why + "." + shown + "\nReply with the whole cell again, corrected."      # noqa: E731
_ra, _ma, _sa, _na = _draft_run([_blk("c1")], [(_both, "")], before=[{"code": "an old cell", "keys": ["k"]}, {"code": "the cell before", "keys": ["k"]}], saved="--- cell 1 ---",
                                asked="What the run was first asked", followed="--- cell 4 (drew its figures) ---")
_rb, _mb, _sb, _nb = _draft_run(["I would rather not.", _blk("c2")], [(_both, "")], usages=[None, {"cost": 0.003}])
_rc, _mc, _sc, _nc = _draft_run([_blk("c1"), _blk("c2")], [([], _boom), (_both, None)])
check("draft.draw (0310): one round is one call where the cell runs and draws every figure - the draft's instructions, the question of the brief in use (whatever the run was first asked) and "
      "the figures, the code of the analyses the question follows (0395) and the saved analysis' "
      "code where there are any, at a low effort - and no cell of the run's record that no draft of the brief names (0396); each figure with its plot, what its numbers are, the key its draft is "
      "kept under - its own under the question where it was computed, the figure's alone where its numbers are made up - and which cell drew it; the cell that drew - its code and nothing "
      "else (0384). A reply without a cell, and a cell that fails, "
      "are asked for once more with what went wrong - the cell and its error shown - and the second reply's cell is the round's; what the calls cost is added up",
      _ma == {"drawn": {_k1: {"plot": _both[0]["data"], "basis": "computed", "place": _k1, "cell": 0}, _k2: {"plot": _both[1]["data"], "basis": "made up", "place": _alone2, "cell": 0}},
              "cells": [{"code": "c1"}], "failed": "", "calls": 1, "cost": 0.002}
      and _sa == [(drafts.SYSTEM, drafts.prompt(_dq, [_df1, _df2], "", "--- cell 1 ---", "--- cell 4 (drew its figures) ---"), {"effort": ("low",)})] and _na == ["c1"] and drafts.EFFORT == ("low",)
      and "THE DRAFT BEFORE" not in _sa[0][1]
      and _sa[0][1].endswith("\n\nTHE ANALYSES THE QUESTION FOLLOWS:\n--- cell 4 (drew its figures) ---\n\nA SAVED ANALYSIS THE QUESTION BUILDS ON:\n--- cell 1 ---\n\nReply with the cell.")
      and len(_sb) == 2 and _sb[1][1] == _sb[0][1] + _again("the reply held no python block") and _sb[0][1] == drafts.prompt(_dq, [_df1, _df2]) and _nb == ["c2"]
      and (_mb["cells"], _mb["failed"], _mb["calls"], _mb["cost"]) == ([{"code": "c2"}], "", 2, 0.003)
      and _sc[1][1] == _sc[0][1] + _again("the cell failed: ZeroDivisionError: division by zero", "\n```python\nc1\n```\nERROR:\n" + tools.condense_error(_boom, code="c1"))
      and _nc == ["c1", "c2"] and _mc["cells"] == [{"code": "c2"}] and _mc["calls"] == 2 and drafts.ATTEMPTS == 2 and _ra.framing == drafts.keyed(_dv) and len(_ra.drafts) == 2,
      (_ma["cells"], _sb[1][1][-200:], _sc[1][1][-300:]))
_rd, _md, _sd, _nd = _draft_run([_blk("c1"), _blk("c2")], [([_plot("After against before")], ""), ([], "Traceback (most recent call last):\nValueError: bad")])
_re2, _me, _se, _ne = _draft_run([_blk("c1"), _blk("c2")], [([_plot("After against before")], ""), ([_plot("The rise in percent", "computed")], "")])
_rf, _mf, _sf2, _nf = _draft_run([_blk("import os"), _blk("d = pd.read_csv('f')")], [])
_rg, _mg, _sg, _ng = _draft_run(["", _blk("c2")], [(_both, "")], usages=[{"declined": "safety", "cost": 0.001}, {}])
_rh, _mh, _sh, _nh = _draft_run(["```python\nx = 1", "Still nothing."], [], usages=[{"truncated": True}, {}])
_ri, _mi, _si, _ni = _draft_run([_blk("c1"), _blk("c2")], [([_plot("After against before"), _plot("The rise in percent", pad=drafts.PLOT_CHARS)], "")] * 2)
_rj, _mj, _sj, _nj = _draft_run([_blk("c1"), _blk("c2")], [([_plot("After against before")], _boom), ([], "Traceback (most recent call last):\nValueError: bad")])
_rk, _mk, _sk, _nk = _draft_run([_blk("c1"), _blk("c2")], [(_both, _boom)])
_rl, _ml, _sl, _nl = _draft_run([_blk("c1"), _blk("c2")], [(_both + [_plot("One more, too long", pad=drafts.PLOT_CHARS)], "")])
check("draft.draw, what goes wrong (0310): a cell that leaves a figure out is asked for once more, naming it; where the second cell fails, the figure the first drew keeps its plot and the other "
      "has none, with why. Where each cell drew one of two, each figure has its plot and both cells stand, each with its figure. A cell the screen refuses is not run - neither of two: no cell "
      "reached the sandbox. A reply the model declined is not asked for again; one cut off before its cell is said as such; a figure too large to keep is said, with what to do about it. "
      "What a cell drew before it failed counts: the figure it drew keeps that plot where the second cell fails too, and a cell that drew every figure before it failed is not asked for "
      "again - nor is one that drew every figure and one more that is too large",
      _sd[1][1] == _sd[0][1] + _again('the cell drew no figure under "The rise in percent"', "\n```python\nc1\n```") and list(_md["drawn"]) == [_k1] and _md["cells"] == [{"code": "c1"}]
      and (_md["failed"], _md["calls"]) == ("the cell failed: ValueError: bad", 2)
      and list(_me["drawn"]) == [_k1, _k2] and _me["cells"] == [{"code": "c1"}, {"code": "c2"}] and _me["failed"] == "" and _me["drawn"][_k2]["basis"] == "computed"
      and [(_me["drawn"][k]["place"], _me["drawn"][k]["cell"]) for k in (_k1, _k2)] == [(_alone1, 0), (_k2, 1)]
      and _nf == [] and _mf == {"drawn": {}, "cells": [], "failed": "the cell was not run: " + _file("read_csv"), "calls": 2, "cost": 0.004}
      and _sf2[1][1] == _sf2[0][1] + _again(f"the cell was not run: it imports os: {_only}", "\n```python\nimport os\n```")
      and (_mg["failed"], _mg["calls"], _mg["cost"], _ng) == ("the model declined to reply (safety)", 1, 0.001, [])
      and _sh[1][1] == _sh[0][1] + _again("the reply was cut off at the token limit before a cell arrived") and (_mh["failed"], _mh["calls"]) == ("the reply held no python block", 2)
      and _si[1][1] == _si[0][1] + _again("a figure the cell drew is too large to keep: it takes fewer points", "\n```python\nc1\n```") and list(_mi["drawn"]) == [_k1]
      and _mi["failed"] == "a figure the cell drew is too large to keep: it takes fewer points" and _mi["cells"] == [{"code": "c2"}]
      and _sj[1][1] == _sj[0][1] + _again("the cell failed: ZeroDivisionError: division by zero", "\n```python\nc1\n```\nERROR:\n" + tools.condense_error(_boom, code="c1"))
      and _mj == {"drawn": {_k1: {"plot": _plot("After against before")["data"], "basis": "made up", "place": _alone1, "cell": 0}}, "cells": [{"code": "c1"}], "failed": "the cell failed: ValueError: bad",
                  "calls": 2, "cost": 0.004}
      and (_nk, len(_sk), _mk["failed"], _mk["calls"], list(_mk["drawn"]), _mk["cells"]) == (["c1"], 1, "", 1, [_k1, _k2], [{"code": "c1"}])
      and (_nl, _ml["failed"], _ml["calls"], list(_ml["drawn"])) == (["c1"], "", 1, [_k1, _k2]),
      (_md, _me["cells"], _mf, _mg, _mh, _mi["cells"], _mj, _mk["cells"]))
_figs = drafts.due(_rd.framing)
_was = json.dumps(_rd.framing)
_nokeys = lambda framing: [{k: x for k, x in v.items() if k != "keys"} for v in framing["versions"]]      # noqa: E731
drafts.settle(_rd, _figs, _md, 7.26)
_t1 = _rd.framing["turns"][-1]
_due1 = drafts.due(_rd.framing)
drafts.settle(_rd, _due1, drafts.lost("the sandbox did not answer"), 20.04)
_t2 = _rd.framing["turns"][-1]
drafts.settle(_ra, drafts.due(_ra.framing), _ma, 3)
check("draft.settle and draft.line (0310): a round taken into its run - the framing says of each figure what its draft is: its basis and the number of the cell that drew it, under the key the "
      "draft is kept under - the figure's alone where its numbers are made up, and the keys beside the versions say so (0396) -, or why there is none and how often it was tried; the round is "
      "the conversation's last turn, with the figures drawn, the ones without a draft and why, the version, the seconds, the cost and the number of its last call; the cells that drew stand on "
      "the run's record, after the ones before - which stay as they were kept, a cell from before 0384 with the figures it named. A figure without a draft is due once more, and after a second round that came to nothing - a round that could not be made at all counts - no "
      "longer. The Pathfinder reads a round as one line of CONVERSATION: what was drawn, on what numbers, and what was not, with why",
      _rd.framing["drafts"] == {_alone1: {"basis": "made up", "cell": 1}, _k2: {"failed": "the sandbox did not answer", "tries": 2}} and _rd.framing["draft_calls"] == 2 and _rd.drafts == [{"code": "c1"}]
      and _rd.framing["versions"][1]["keys"] == [_alone1, _k2] and _ra.framing["versions"][1]["keys"] == [_k1, _alone2]
      and _t1 == {"who": "draft", "drawn": [{"title": "After against before", "basis": "made up"}], "missing": ["The rise in percent"], "failed": "the cell failed: ValueError: bad", "v": 2, "secs": 7.3,
                  "cost": 0.004, "call": 2}
      and _due1 == [(_k2, _df2)] and _t2 == {"who": "draft", "drawn": [], "missing": ["The rise in percent"], "failed": "the sandbox did not answer", "v": 2, "secs": 20.0, "cost": 0.0}
      and drafts.due(_rd.framing) == [] and [t["who"] for t in _rd.framing["turns"]] == ["draft", "draft"] and _nokeys(json.loads(_was)) == _nokeys(_rd.framing)
      and [(x["k"], x["turns"]) for x in _rd.framing.get("steps", [])] == [(1, 0), (2, 2)] and _rd.framing.get("step") == 2      # each round is counted into the step in use (0316)
      and _ra.framing["drafts"] == {_k1: {"basis": "computed", "cell": 3}, _alone2: {"basis": "made up", "cell": 3}} and _ra.drafts == [{"code": "an old cell", "keys": ["k"]}, {"code": "the cell before", "keys": ["k"]}, {"code": "c1"}]
      and _ra.framing["turns"][-1] == {"who": "draft", "drawn": [{"title": "After against before", "basis": "computed"}, {"title": "The rise in percent", "basis": "made up"}], "v": 2, "secs": 3, "cost": 0.002, "call": 1}
      and drafts.line(_t1) == 'Draft of the figures: drawn - "After against before" (on made-up numbers); not drawn - "The rise in percent": the cell failed: ValueError: bad'
      and drafts.line(_ra.framing["turns"][-1]) == 'Draft of the figures: drawn - "After against before" (computed), "The rise in percent" (on made-up numbers)'
      and drafts.line(_t2) == 'Draft of the figures: not drawn - "The rise in percent": the sandbox did not answer'
      and arch.conversation([{"who": "architect", "text": "A draft is being drawn."}, _t1]) == "CONVERSATION:\nPathfinder: A draft is being drawn.\n" + drafts.line(_t1)
      and drafts.lost("why") == {"drawn": {}, "cells": [], "failed": "why", "calls": 0, "cost": 0.0} and drafts.lost("why", 2)["calls"] == 2, (_rd.framing["drafts"], _t1, _t2))
# ---- 0396 (docs/ARCHITECT_DESIGN.md §2.28): a figure that stays keeps its draft, and a change starts from the draft in view
_n96 = Notebook("d96"); _x96 = _n96.new_run("Does it work?"); _x96.status = "framing"; _x96.framing = briefs.version({}, {"question": _x96.question})
_fa96, _fb96 = _fgb["figures"]                              # the two figures, as a reply gives them
def _turn96(text, reply, cell, plots, step=None):
    """One exchange and the round after it, both scripted: the Pathfinder's reply, then the cell of the model that drafts and what it drew. Returns the titles of the figures that were due and what
    that model was sent - None where no figure was."""
    llm, _ = _arch_llm([json.dumps(reply)])
    _x96.framing = drafts.keyed(arch.exchange(llm, _n96, _x96, text, data="d", step=step))
    figs, sent = drafts.due(_x96.framing), []
    if figs:
        drafts.settle(_x96, figs, drafts.draw(lambda system, user, **kw: (sent.append(user) or _blk(cell), {"cost": 0.001}), lambda code: (plots, ""), _x96, figs), 1)
    return [f["title"] for _, f in figs], (sent[0] if sent else None)
_before96 = lambda sent: sent.split("THE DRAFT BEFORE:\n```python\n")[1].split("\n```")[0] if "THE DRAFT BEFORE" in sent else None      # noqa: E731
_pa96, _pb96 = [_plot("After against before")], [_plot("The rise in percent", "computed")]
_t96a = _turn96(None, {"say": "A draft is being drawn.", "figures": [_fa96]}, "cell_one", _pa96)
_s96 = _x96.framing["step"]                                 # the step the first draft stands at
_ka96 = drafts.key("", briefs.latest(_x96.framing)["figures"][0])
_t96b = _turn96("Change it.", {"say": "Changed.", "brief": {"figures": [{**_fa96, "note": "Another way."}]}}, "cell_two", _pa96)      # the figure given under "brief"
_v96b = briefs.latest(_x96.framing)
_t96c = _turn96("No - this way.", {"say": "Changed.", "figures": [{**_fa96, "note": "A third way."}]}, "cell_three", _pa96, step=_s96)      # the person went back to the first draft
_t96d = _turn96("And a second one.", {"say": "Added.", "wording": "Does it work, in two views?", "figures": [1, _fb96]}, "cell_four", _pa96 + _pb96)
_v96d, _k96d = briefs.latest(_x96.framing), _x96.framing["versions"][-1]["keys"]
_t96e = _turn96("By part.", {"say": "Worded.", "wording": "Does it work, in two views, by part?"}, "cell_five", _pb96)
_v96e, _k96e = briefs.latest(_x96.framing), _x96.framing["versions"][-1]["keys"]
_t96f = _turn96("Good.", {"say": "Then start."}, "cell_six", _pa96)
_back96 = drafts.keyed(steps.go(_x96.framing, _s96))
_old96 = Notebook("o96").new_run("q"); _old96.framing = {**_dv, "drafts": {_k1: {"basis": "made up"}, _k2: {"basis": "computed"}}}; _old96.drafts = [{"code": "kept before"}]
check("a figure that stays keeps its draft, and a change starts from the draft in view (0396; the product owner's session: one draft came out wrong, each try after it was built on it - also "
      "from the step he went back to - and a second figure, asked for, had the first one drawn again, another way). Through the exchange and the round after it: a figure a reply gives under "
      "`brief` is taken - the top-level ones first; a change to a figure is drawn from the cell of the draft before; from the step gone back to, it is drawn from the cell of the draft that "
      "stands there, and nothing of the one drawn on the way left; a second figure asked for, the question worded anew for it: only the new one is due and listed, the first keeps its draft "
      "under the same key - the figure's alone -, and its cell is the one the round starts from; under another wording again only the computed figure is due, from the cells of both, each "
      "once, in the order written; a reply that changes nothing draws nothing. Each draft is kept with the number of its cell, a made-up one under its figure alone, a computed one under "
      "its question; the step gone back to still finds its own. A draft kept before 0396 names no cell: a round starts from none",
      _t96a == (["After against before"], drafts.prompt("Does it work?", [_df1]))
      and _t96b[0] == ["After against before"] and _v96b["figures"][0]["note"] == "Another way." and _before96(_t96b[1]) == "cell_one"
      and _t96c[0] == ["After against before"] and _before96(_t96c[1]) == "cell_one" and "cell_two" not in _t96c[1]
      and _t96d[0] == ["The rise in percent"] and _t96d[1].startswith('QUESTION:\nDoes it work, in two views?\n\nFIGURES TO DRAW:\n1. "The rise in percent" - a line chart; holds: rise\n\nTHE DRAFT BEFORE:\n')
      and _before96(_t96d[1]) == "cell_three" and _k96d == [drafts.key("", _v96d["figures"][0]), drafts.key("Does it work, in two views?", _v96d["figures"][1])]
      and _t96e[0] == ["The rise in percent"] and _before96(_t96e[1]) == "cell_three\n\ncell_four" and _k96e == [_k96d[0], drafts.key("Does it work, in two views, by part?", _v96e["figures"][1])]
      and _t96f == ([], None) and [c["code"] for c in _x96.drafts] == ["cell_one", "cell_two", "cell_three", "cell_four", "cell_five"]
      and [_x96.framing["drafts"][k] for k in (_ka96, _k96d[0], _k96d[1], _k96e[1])] == [{"basis": "made up", "cell": 1}, {"basis": "made up", "cell": 3}, {"basis": "computed", "cell": 4}, {"basis": "computed", "cell": 5}]
      and len(_x96.framing["drafts"]) == 5 and drafts.due(_back96) == [] and _back96["versions"][_back96["at"] - 1]["keys"] == [_ka96]
      and arch.parse(json.dumps({"say": "s", "figures": [1], "brief": {"figures": [2]}}))["figures"] == [1] and arch.parse(json.dumps({"say": "s", "brief": {"figures": "no"}}))["figures"] is None
      and drafts.starts_from(_old96) == "" and drafts.place({}, "q", _df1) == drafts.key("q", _df1)
      and drafts.place({_alone1: {"basis": "made up"}, _k1: {"failed": "x", "tries": 2}}, _dq, _df1) == _alone1 and drafts.place({_alone1: {"basis": "made up"}, _k1: {"basis": "computed"}}, _dq, _df1) == _k1
      and drafts.place({_alone1: {"failed": "x"}}, _dq, _df1) == _k1,
      (_t96a[0], _t96b, _before96(_t96c[1] or ""), _t96d, _before96(_t96e[1] or ""), _t96f, _x96.framing.get("drafts")))
_cn = Notebook("c"); _c1 = _cn.new_run("q1"); _c1.status = "answered"
_c1.turns = [Turn(kind="cell", code="a = 1\n", cell_no=1), Turn(kind="cell", code="1/0", error="boom"), Turn(kind="cell", code="fig = draw(a)\n", cell_no=2, step="figures", figures=[{"plotly": True, "title": "T"}])]
_c2 = _cn.new_run("q2", _c1.id); _c2.status = "answered"; _c2.turns = [Turn(kind="cell", code="b = a + 1", cell_no=3), Turn(kind="cell", code="c = b * 2", cell_no=4)]
_cb1, _cb2, _cb3, _cb4 = ("--- cell 1 ---\n```python\na = 1\n```", "--- cell 2 (drew its figures) ---\n```python\nfig = draw(a)\n```", "--- cell 3 ---\n```python\nb = a + 1\n```", "--- cell 4 ---\n```python\nc = b * 2\n```")
_cq3 = _cn.new_run("q3", _c2.id); _cq3.status = "framing"                 # a question being framed, which follows the two
_c0n = Notebook("c0"); _c0r = _c0n.new_run("alone"); _c0r.status = "framing"
check("draft.code_of (0310; saved_code() until 0395): the code a draft starts from - the cells along a run's path that ran, in order, each under its number, the one that drew its figures said so; a cell that "
      "failed is not there. Longer than its bound, it keeps what fits - the cell that drew first, then the others from the last back - and says how many it left out; the last cell that drew "
      "stays whatever its length. An analysis that is not on record gives nothing. Of a run being framed it is the code of the analyses its question follows (0395) - none where it follows none",
      drafts.code_of(_cn, _c2.id) == "\n\n".join([_cb1, _cb2, _cb3, _cb4]) and drafts.code_of(_cn, _c1.id) == "\n\n".join([_cb1, _cb2])
      and drafts.code_of(_cn, _c2.id, len(_cb2) + len(_cb4) + len(_cb3)) == "\n\n".join(["(1 cell left out)", _cb2, _cb3, _cb4])
      and drafts.code_of(_cn, _c2.id, len(_cb2) + len(_cb4) + len(_cb3) - 1) == "\n\n".join(["(2 cells left out)", _cb2, _cb4])
      and drafts.code_of(_cn, _c2.id, 1) == "\n\n".join(["(3 cells left out)", _cb2]) and drafts.code_of(_cn, "none") == "" and drafts.CODE_CHARS == 16_000
      and drafts.code_of(_cn, _cq3.id) == "\n\n".join([_cb1, _cb2, _cb3, _cb4]) and drafts.code_of(_c0n, _c0r.id) == "" and not hasattr(drafts, "saved_code") and not hasattr(drafts, "SAVED_CHARS"),
      drafts.code_of(_cn, _c2.id, 1))
_pdir = tempfile.mkdtemp(); _ps = drafts.Plots(_pdir)
_ps.put("7", "8", _k1, '{"data": [0]}'); _ps.put("7", "8", _k1, '{"data": [1]}'); _ps.put("../../x", "8/..", "a.b", "p")
check("draft.Plots (0310): a draft's plot is a file of its own beside the thread's record - <storage>/drafts/<thread>/<run>/<key>.json, the plot as it was given - written whole or not at all, "
      "the last one standing; one that is not there is none. A thread, a run and a key name a file under that folder and nowhere else, whatever they hold - and no file where one of them "
      "holds nothing to name it by",
      _ps.get("7", "8", _k1) == '{"data": [1]}' and os.path.isfile(os.path.join(_pdir, "drafts", "7", "8", _k1 + ".json")) and _ps.get("7", "8", "none") is None and _ps.get("9", "8", _k1) is None
      and _ps.get("x", "8", "ab") == "p" and sorted(os.listdir(os.path.join(_pdir, "drafts"))) == ["7", "x"] and os.listdir(_pdir) == ["drafts"]
      and os.listdir(os.path.join(_pdir, "drafts", "7", "8")) == [_k1 + ".json"]
      and _ps.get("..", "8", _k1) is None and _ps.get("7", "", _k1) is None and _ps.get("7", "8", "../..") is None and _ps._path("..", "8", "k") == "", os.listdir(os.path.join(_pdir, "drafts")))
# a branch's drafts (0331): those of the chains it went on from, kept under it too
_ln = Notebook("tl")
_la, _lb, _lc, _lo, _lx, _ly = (_ln.new_run("q") for _ in range(6))
_lb.branch, _lc.branch, _lo.branch = {"of": _la.id, "turn": 2}, {"of": _lb.id, "turn": 3}, {"of": "gone", "turn": 1}
_lx.branch, _ly.branch = {"of": _ly.id, "turn": 1}, {"of": _lx.id, "turn": 1}
_ps.put("7", _la.id, "k1", "p1"); _ps.put("7", _la.id, "k2", "p2"); _ps.put("7", _lb.id, "k2", "p2b")
open(os.path.join(_pdir, "drafts", "7", _la.id, "k3.json.part"), "w").write("half")      # a plot being written: no plot yet
_carried = _ps.carry("7", drafts.lineage(_ln, _lc.id)[1:], _lc.id)
check("draft.lineage and Plots.carry (0331): a run and the chains it went on from, nearest first, to a run that is no branch or one the record no longer has - a ring of branches is "
      "walked once; under a branch, every plot of those chains it has not - of a figure two of them have, the nearest's -, and how many; nothing where all are there already, "
      "where those chains have none, or where the run names no folder",
      drafts.lineage(_ln, _lc.id) == [_lc.id, _lb.id, _la.id] and drafts.lineage(_ln, _la.id) == [_la.id] and drafts.lineage(_ln, _lo.id) == [_lo.id, "gone"]
      and drafts.lineage(_ln, "none") == ["none"] and drafts.lineage(None, 5) == ["5"] and drafts.lineage(_ln, _lx.id) == [_lx.id, _ly.id]
      and _carried == 2 and _ps.get("7", _lc.id, "k1") == "p1" and _ps.get("7", _lc.id, "k2") == "p2b" and sorted(os.listdir(os.path.join(_pdir, "drafts", "7", _lc.id))) == ["k1.json", "k2.json"]
      and _ps.carry("7", [_la.id, _lb.id], _lc.id) == 0 and _ps.carry("7", ["nothing"], "x9") == 0 and not os.path.exists(os.path.join(_pdir, "drafts", "7", "x9"))
      and _ps.carry("7", [_la.id], "..") == 0, (_carried, drafts.lineage(_ln, _lc.id)))
_dsys = " ".join(drafts.SYSTEM.split())
_dtexts = {"the draft's instructions": drafts.SYSTEM, **{f"analyst/draft.py string {k}": t for k, t in enumerate(_authored_strings("analyst/draft.py"))}}
_dsaid = {"what it is": "You draw a draft of the figures a person asked to see, before their question is analysed.", "no result": "It is not a result.",
          "what it shows the person": "The draft shows what they will get - the kind of plot, its axes, its lines and their names - so that they can say what to change.",
          "the rest is a sketch": "The rest of its look is a sketch: the analysis draws the figure its own way.",
          "the reply": "Reply with one Python cell, as a ```python block, and nothing else.",
          "every figure, under its title": "It draws every figure under FIGURES TO DRAW, in the order given, with Plotly: one `fig.show()` for each, under its title, word for word.",
          "no data": "It has no data. Nothing is loaded, and it reads no file and no address.",
          "what it imports": "It imports " + ", ".join(drafts.MODULES[:4]) + " and the standard maths modules, and nothing else.",
          "light": "It ends within a few seconds: a draft takes no more points than its shape needs.",
          "a rule: computed, and said": 'Compute it in full, as the analysis will, and say so on the figure: `fig.update_layout(meta="computed")`.',
          "anything else: made up": "Draw the figure as it will stand - the same kind of traces, axes, units and names - on numbers you make up, in ranges that fit what is measured.",
          "no meta": "Give it no `meta`: the person is then told that the numbers are made up.",
          "no value printed": "Where the figure is to print a value - in a label, a legend or its title - print `?` in its place.",
          "in doubt": "When in doubt, it is the second kind.",
          "the draft before": "THE DRAFT BEFORE: the code that drew the figures before the change the person asked for: keep what the change does not touch.",
          "a figure not asked for": "A figure it drew that is not under FIGURES TO DRAW stays as it is: do not draw it.",
          "the saved analysis": "A SAVED ANALYSIS THE QUESTION BUILDS ON: the code of its cells.",
          "the analyses the question follows": "THE ANALYSES THE QUESTION FOLLOWS: the code of their cells.",
          "one rule for both": "Where such an analysis drew a figure asked for now, draw it the way it drew it: compute what its cells computed where that is a rule; where they read data, make the numbers up.",
          "once more": "A cell that fails comes back to you once, with what went wrong."}
check("the draft's instructions (0310): what the draft shows the person - the kind of plot, its axes, its lines and their names - and that the rest of its look is a sketch, which the analysis "
      "draws its own way (0381: the step that draws is given no draft, so the draft promises no look); one cell that draws every figure under its title; it has no data and imports what the "
      "screen lets through; a figure whose shape follows from a rule alone "
      "is computed and says so - the word the engine reads - and any other is drawn as it will stand on made-up numbers, says nothing, and prints no value; in doubt it is made up; the two things "
      "it may be given are named as the prompt names them - since 0395 a third, the code of the analyses the question follows, under the rule the saved analysis' code had. The standing rules hold: none of the tested tasks' vocabulary, no section named for thinking or reasoning - in the instructions and "
      "in every string of analyst/draft.py",
      not [k for k, s in _dsaid.items() if s not in _dsys] and all(h + ":\n" in drafts.prompt("q", [_df1], "x", "y", "z") for h in ("THE DRAFT BEFORE", "THE ANALYSES THE QUESTION FOLLOWS", "A SAVED ANALYSIS THE QUESTION BUILDS ON", "FIGURES TO DRAW"))
      and "Where it drew a figure asked for now" not in _dsys
      and f'meta="{drafts.COMPUTED}"' in drafts.SYSTEM and len(drafts.SYSTEM) < 2400 and drafts.SECONDS == 20 and "panels" not in drafts.SYSTEM
      and not {n: sorted({m.group(0) for m in _DOMAIN.finditer(t)}) for n, t in _dtexts.items() if _DOMAIN.search(t)}
      and not _re_c.search(r"(?i)\b(thinking|reasoning|scratchpad|memory|private)\b", drafts.SYSTEM),
      ([k for k, s in _dsaid.items() if s not in _dsys], {n: sorted({m.group(0) for m in _DOMAIN.finditer(t)}) for n, t in _dtexts.items() if _DOMAIN.search(t)}, len(drafts.SYSTEM)))
