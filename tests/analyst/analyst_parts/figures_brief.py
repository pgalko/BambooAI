# ---- 0309, 0310 (docs/ARCHITECT_DESIGN.md §2.19, §2.20): the figures the person asks to see are a part of the brief. The Pathfinder describes each one, a draft of it is drawn before the
# ---- run, the analyst computes for it and the step that draws is given it in words - and, since 0379, nothing of its draft
_FIG = {"title": "  Two paths  on the curve ", "kind": "line3d", "x": "x", "y": "y", "z": "z", "note": "They run together, then part.",
        "series": [{"name": "start A", "points": [[0, 50], [7.123456, 66], [14, 38.5]]}, "start B", {"name": "start A"}, {"name": ""}]}
_fb = briefs.normalise({"question": "q", "figures": [_FIG, {"title": "two paths on the CURVE"}, {"kind": "line"}, "no figure", {"title": "Spread", "kind": "violin", "series": list("abcdefghij")},
                                                       {"title": "T3", "kind": ["line"]}, {"title": "T4"}]})
_long = briefs.normalise({"figures": [{"title": "t" * 300, "x": "x" * 300, "note": "n" * 700, "series": ["s" * 300, {"name": "many", "points": [[k, k] for k in range(40)]}, {"name": "one"}]}]})["figures"][0]
_layout = "Two panels side by side: on the left the full run with the five paths in five colours; on the right, on the same axes and in the same colours, its first stretch only. " * 2 + "To make clear how soon the paths part."
check("brief.normalise, the figures (0309-0311): a figure is its title - without one it is none, and a title names one figure whatever its case - with its kind where it is one the engine knows, what is on "
      "each axis, the lines it holds by name, eight at most (0380: a live figure of five lost its fifth) and none named twice, and its note; three figures at most, every text bounded - the note as a line of the brief is: one that says how "
      "two panels are laid out and what they are to make clear is kept whole (0311: a live note was cut in the middle of a word at 240 characters). A brief that holds only figures is a brief; "
      "agreed() and working() keep them. A line is its name and nothing else: points a reply gives with it are not kept - a model's numbers draw no figure (0310)",
      _fb["figures"] == [{"title": "Two paths on the curve", "kind": "line3d", "x": "x", "y": "y", "z": "z", "series": [{"name": "start A"}, {"name": "start B"}],
                          "note": "They run together, then part."}, {"title": "Spread", "series": [{"name": n} for n in "abcdefgh"]}, {"title": "T3"}]
      and briefs.MAX["figures"] == 3 and briefs.SERIES == 8 and not hasattr(briefs, "POINTS") and list(briefs.KINDS) == ["line", "scatter", "bar", "histogram", "box", "heatmap", "line3d"]
      and [len(x) for x in (_long["title"], _long["x"], _long["series"][0]["name"], _long["note"])] == [120, 80, 60, 600] and _long["series"][1:] == [{"name": "many"}, {"name": "one"}]
      and 240 < len(_layout) < 600 and briefs.normalise({"figures": [{"title": "T", "note": _layout}]})["figures"][0]["note"] == _layout and briefs.FIGURE_CHARS["note"] == briefs.TEXT_CHARS == 600
      and briefs.normalise({"figures": [{"title": "T"}]}) == {"figures": [{"title": "T"}], "version": 1}
      and briefs.agreed(_fb)["figures"] == _fb["figures"] and briefs.working(_fb)["figures"] == _fb["figures"]
      and briefs.normalise({"figures": "none"}) == {} and briefs.normalise({"figures": [{"title": " "}, 7, None]}) == {} and "points" not in json.dumps(_fb), (_fb, _long))
_s0 = {"question": "q", "decision": "d"}
_s1, _c1s = briefs.sketch(_s0, [_FIG, {"title": "Spread", "kind": "box", "series": ["a", "b"]}])
_s2, _c2s = briefs.sketch(_s1, [2, 1])
_s3, _c3s = briefs.sketch(_s1, [1, 2])
_s4, _c4s = briefs.sketch(_s1, [1])
_s5, _c5s = briefs.sketch(_s1, [])
_s6, _c6s = briefs.sketch(_s1, [1, {"title": "spread", "kind": "bar"}, 7, 0, True, "x", {"title": "New"}, {"title": "One too many"}])
_s7, _c7s = briefs.sketch(_s1, [{"title": "two paths on the curve", "kind": "line", "series": ["start A", {"name": "start B", "points": [[9, 9], [8, 8]]}, "start C"]}, 2])
_s8, _c8s = briefs.sketch(_s1, [{"title": "Two paths on the curve", "series": [{"name": "start A"}]}])
check("brief.sketch (0309): the brief with its figures as a reply gives them - every figure as it is to stand, in order: one that stays by its number among the brief's, a new or changed one in full. "
      "The same set changes nothing; another order, a figure changed, one more or one fewer is said by its place - `figures` where fewer stand; [] takes them all out and the part falls away. A number "
      "the brief does not have, a yes, a word and a figure without a title are passed over, and three are kept. The rest of the brief stays, and the brief passed in is not altered",
      _c1s == ["figures.0", "figures.1"] and [f["title"] for f in _s1["figures"]] == ["Two paths on the curve", "Spread"] and _s1["decision"] == "d" and "figures" not in _s0
      and _c2s == ["figures.0", "figures.1"] and [f["title"] for f in _s2["figures"]] == ["Spread", "Two paths on the curve"] and (_s3, _c3s) == (_s1, [])
      and _c4s == ["figures"] and len(_s4["figures"]) == 1 and _c5s == ["figures"] and _s5 == _s0
      and _c6s == ["figures.1", "figures.2"] and [(f["title"], f.get("kind")) for f in _s6["figures"]] == [("Two paths on the curve", "line3d"), ("spread", "bar"), ("New", None)]
      and _c7s == ["figures.0"] and _s7["figures"][0]["series"] == [{"name": "start A"}, {"name": "start B"}, {"name": "start C"}]
      and _s7["figures"][0]["kind"] == "line" and _s7["figures"][1] == _s1["figures"][1]
      and _s8["figures"] == [{"title": "Two paths on the curve", "series": [{"name": "start A"}]}] and _c8s == ["figures.0", "figures"]
      and briefs.sketch(None, [{"title": "T"}]) == ({"figures": [{"title": "T"}]}, ["figures.0"]) and briefs.sketch(_s1, "all") == (_s0, ["figures"])
      and briefs.sketch(_s1, [0]) == (_s0, ["figures"]) and briefs.sketch(_s1, [True]) == (_s0, ["figures"]) and briefs.sketch(_s1, [3]) == (_s0, ["figures"])
      and len(_s1["figures"]) == 2 and _s1["figures"][0]["series"] == [{"name": "start A"}, {"name": "start B"}], (_c1s, _c2s, _c4s, _c6s, _c7s, _c8s))
_fblock = briefs.render({**_s1, "fixed": {"measure": "m"}, "saved": [dict(_KEPT[0], accepted=True)]})
check("brief.figure_lines and brief.render (0309): a figure in words, a line each - the title, the kind as the analyst reads it, what is on each axis, what it holds by name, what it is to make clear; "
      "a part it does not have is not there. The analyst's BRIEF block lists the figures, numbered, after what is fixed and before the saved analyses; the record of a brief keeps them too",
      briefs.figure_lines(_s1) == ['"Two paths on the curve" - a line in three dimensions; x: x; y: y; z: z; holds: start A, start B; to make clear: They run together, then part.', '"Spread" - box plots; holds: a, b']
      and briefs.figure_lines({"figures": [{"title": "T"}]}) == ['"T"'] and briefs.figure_lines({}) == [] and briefs.figure_lines(None) == []
      and '\nFixed before the run:\n- measure: m\nFigures agreed with the person:\n1. "Two paths on the curve" - a line in three dimensions; x: x; ' in _fblock
      and '\n2. "Spread" - box plots; holds: a, b\nSaved analyses the person chose' in _fblock
      and briefs.render(_s1, record=True) == 'What the answer is for: d\nFigures agreed with the person:\n1. ' + briefs.figure_lines(_s1)[0] + '\n2. "Spread" - box plots; holds: a, b'
      and "Figures agreed" not in briefs.render(_s0), _fblock)
check("architect.parse and architect.block (0309): a reply's `figures` is a list as given - None where the reply does not say, or says it in another shape; the BRIEF block lists the figures the brief "
      "holds, each under the number a reply keeps it by, in words; a brief without figures has no such lines",
      arch.parse('{"say": "x", "figures": [1, {"title": "t"}]}')["figures"] == [1, {"title": "t"}] and arch.parse('{"say": "x"}')["figures"] is None
      and arch.parse('{"say": "x", "figures": "all"}')["figures"] is None and arch.parse('{"say": "x", "figures": []}')["figures"] == []
      and arch.block({**_s1, "version": 3}).endswith('fixed.period: (empty)\nfigures:\n- [1] "Two paths on the curve" - a line in three dimensions; x: x; y: y; z: z; holds: start A, start B; '
                                                       'to make clear: They run together, then part.\n- [2] "Spread" - box plots; holds: a, b')
      and "figures" not in arch.block({"question": "q", "version": 1}), arch.block({**_s1, "version": 3}))
_gn = Notebook("g"); _gr = _gn.new_run("Plot it"); _gr.status = "framing"; _gr.framing = briefs.version({}, {"question": _gr.question})
_gllm, _gseen = _arch_llm([json.dumps({"say": "Sketched.", "figures": [_FIG, {"title": "Spread", "kind": "box", "series": ["a", "b"]}], "brief": {"decision": "to see it"}}),
                           json.dumps({"say": "As they are.", "figures": [1, 2]}), json.dumps({"say": "A word.", "brief": {"expects": "e"}}),
                           json.dumps({"say": "The second first.", "figures": [2, 1]}), json.dumps({"say": "From the first sketch.", "figures": [1, {"title": "New", "kind": "bar"}]}),
                           json.dumps({"say": "None.", "figures": []})])
_gr.framing = _g1 = arch.exchange(_gllm, _gn, _gr, "Show me what it will look like")
_gr.framing = _g2 = arch.exchange(_gllm, _gn, _gr, "Yes")
_gr.framing = _g3 = arch.exchange(_gllm, _gn, _gr, "I expect e")
_gr.framing = _g4 = arch.exchange(_gllm, _gn, _gr, "Swap them")
_gr.framing = _g5 = arch.exchange(_gllm, _gn, _gr, "From the first sketch, with another second", step=2)
_gr.framing = _g6 = arch.exchange(_gllm, _gn, _gr, "No figures after all")
check("architect.exchange, the figures (0309): a reply's `figures` are the brief's from that reply on - one more version of the Pathfinder's, with the reply's other parts, each figure's place named as "
      "changed. Naming the same figures by their numbers changes nothing and makes no version; a reply that says nothing of them leaves them; another order is a version; the numbers are those of the "
      "brief the reply read - that of the step on the person's screen; [] takes them out. The Pathfinder reads the figures under their numbers in BRIEF, from the reply after. Its message says "
      "nothing of them in a field of its own: what the page shows of the figures is the draft's turn (0310)",
      [f["title"] for f in briefs.latest(_g1)["figures"]] == ["Two paths on the curve", "Spread"] and briefs.latest(_g1)["decision"] == "to see it"
      and (_g1["versions"][-1]["by"], _g1["versions"][-1]["why"], _g1["versions"][-1]["changed"]) == ("architect", "answer", ["decision", "figures.0", "figures.1"])
      and len(_g2["versions"]) == 2 and len(_g3["versions"]) == 3 and briefs.latest(_g3)["figures"] == briefs.latest(_g1)["figures"] and _g3["versions"][-1]["changed"] == ["expects"]
      and [f["title"] for f in briefs.latest(_g4)["figures"]] == ["Spread", "Two paths on the curve"] and _g4["versions"][-1]["changed"] == ["figures.0", "figures.1"]
      and [f["title"] for f in briefs.latest(_g5)["figures"]] == ["Two paths on the curve", "New"] and "expects" not in briefs.latest(_g5) and _g5["versions"][-1]["changed"] == ["figures.1"] and len(_g5["versions"]) == 5
      and "figures" not in briefs.latest(_g6) and _g6["versions"][-1]["changed"] == ["figures"]
      and not any("sketched" in t for t in _g6["turns"])
      and "figures:" not in _gseen[0][1] and '\nfigures:\n- [1] "Two paths on the curve" - ' in _gseen[1][1] and '- [2] "Spread" - box plots; holds: a, b\n\nCONVERSATION:' in _gseen[1][1]
      and "BRIEF (version 2):" in _gseen[4][1] and '- [1] "Two paths on the curve" - ' in _gseen[4][1] and '- [2] "Spread" - box plots' in _gseen[4][1] and '- [2] "New" - bars' in _gseen[5][1],
      ([v["changed"] for v in _g6["versions"]], [f["title"] for f in briefs.latest(_g5).get("figures", [])]))
# ---- 0395: a brief holds three figures - a reply that gives more is told so at once, and asked again
_four = [{"title": f"T{k}"} for k in (1, 2, 3, 4)]
_hn = Notebook("h4"); _hr = _hn.new_run("Plot four"); _hr.status = "framing"; _hr.framing = briefs.version({}, {"question": _hr.question, "figures": [{"title": "Kept"}]})
_hllm, _hseen = _arch_llm([json.dumps({"say": "Four drafts are being drawn.", "figures": _four}), json.dumps({"say": "A brief holds three figures: these three are being drawn.", "figures": _four[:3]})])
_h1 = arch.exchange(_hllm, _hn, _hr, "Show me four")
_hllm2, _hseen2 = _arch_llm([json.dumps({"say": "Four drafts.", "figures": [1] + _four[:3]}), json.dumps({"say": "Four drafts all the same.", "figures": [1] + _four[:3]})])
_h2 = arch.exchange(_hllm2, _hn, _hr, "Show me four")
check("a reply that gives more figures than a brief holds (0395: a fourth went without a word, and the message said that four drafts were being drawn): brief.beyond names the ones past the third - of the "
      "figures as the reply gives them, one kept by its number counted, what is no figure and a title given twice not - and the reply is told at once and asked again, as for a part that cannot be "
      "opened; the reply it then gives is the one taken in, its message and its three figures. Where it gives four all the same, the first three stand and its message stands",
      briefs.beyond({}, _four) == ["T4"] and briefs.beyond({"figures": [{"title": "Kept"}]}, [1] + _four[:3]) == ["T3"] and briefs.beyond({}, _four[:3]) == []
      and briefs.beyond({}, _four[:3] + [7, "x", {"title": "t1"}]) == [] and briefs.beyond({}, None) == [] and briefs.beyond(None, []) == [] and briefs.beyond({}, _four + [{"title": "T5"}]) == ["T4", "T5"]
      and len(_hseen) == 2 and _hseen[1][1] == _hseen[0][1] + "\n\nYour last reply asked for what cannot be done now: more than 3 figures - a brief holds 3, and that is the most. Nothing was started. "
                                                             "Reply again without asking for it, and do not tell the person that it is under way."
      and arch.FIGURES_ALL == "more than 3 figures - a brief holds 3, and that is the most"
      and _h1["turns"][-1]["text"] == "A brief holds three figures: these three are being drawn." and _h1["turns"][-1]["call"] == _h1["calls"] == 2 and [f["title"] for f in briefs.latest(_h1)["figures"]] == ["T1", "T2", "T3"]
      and len(_hseen2) == 2 and _h2["turns"][-1]["text"] == "Four drafts all the same." and [f["title"] for f in briefs.latest(_h2)["figures"]] == ["Kept", "T1", "T2"],
      (briefs.beyond({}, _four), [u[-200:] for _, u, _ in _hseen], _h1["turns"][-1], briefs.latest(_h2).get("figures")))
# the step that draws is given the agreed figures; a reply that leaves one out is asked again once, before anything runs; the report says where one was not drawn
from analyst.session import FIGURES_SYSTEM as _FSYS, FIGURES_AGREED as _FAGREED
from analyst import draft as drafts, tools
_carries = briefs.carries
_under = lambda *pairs: ("```python\nimport plotly.graph_objects as go\n" + "\n".join(f"t{k} = {agreed!r}\nf{k} = go.Figure(go.Bar(x=[1], y=[float(pct)])); f{k}.update_layout(title={title!r}); f{k}.show()"      # noqa: E731
                                                                                    for k, (agreed, title) in enumerate(pairs)) + "\n```\n" + "\n".join(f"CAPTION: {title}" for _, title in pairs))
_fgb = {"decision": "d", "figures": [{"title": "After against before", "kind": "bar", "x": "part", "y": "y", "series": ["before", "after"], "note": "How far apart the two stand."},
                                     {"title": "The rise in percent", "kind": "line", "series": [{"name": "rise"}]}]}
def _draws(*titles):
    return ("```python\nimport plotly.graph_objects as go\n" + "\n".join(f"f{k} = go.Figure(go.Bar(x=[1], y=[float(pct)])); f{k}.update_layout(title={t!r}); f{k}.show()" for k, t in enumerate(titles))
            + "\n```\n" + "\n".join(f"CAPTION: {t}" for t in titles))
_DRAFT_CELL = "import plotly.graph_objects as go\nfig = go.Figure(go.Bar(x=['before', 'after'], y=[3, 4]))\nfig.update_layout(title='After against before')\nfig.show()"
def _plot(title, meta=None, traces=1, pad=0):
    """A plot as the executor gives one: a Plotly figure's JSON, under a title, computed where its cell said so."""
    return {"data": json.dumps({"data": [{"type": "bar", "y": [1, 2]}] * traces, "layout": {"title": {"text": title}, **({"meta": meta} if meta else {}), "pad": "x" * pad}}), "format": "json"}
def _drafted(brief, question, plots):
    """A framing run whose figures were drafted, as the host leaves it before the analysis starts: one round, its cell _DRAFT_CELL."""
    nb = Notebook("tfg"); r = nb.new_run(question); r.status = "framing"
    r.framing = drafts.keyed(briefs.version({}, {**brief, "question": question}))
    figs = drafts.due(r.framing)
    drafts.settle(r, figs, drafts.draw(lambda system, user, **kw: ("```python\n" + _DRAFT_CELL + "\n```", {"cost": 0.001}), lambda code: (plots, ""), r, figs), 1.5)
    return nb, r
def _fig_run(steps, brief, plots=None):
    seen = {"figures": [], "analyst": []}
    script = [_CELL, _bact(_BREPORT)]
    nb, framed = _drafted(brief, "Did it work?", plots) if plots is not None else (Notebook("tfg"), None)
    def llm(system, user, **h):
        if system.startswith("You are drawing the figures"):
            seen["figures"].append(user); return steps[min(len(seen["figures"]) - 1, len(steps) - 1)], {"cost": 0.002}
        seen["analyst"].append((system, user)); return script[min(len(seen["analyst"]) - 1, len(script) - 1)], {"cost": 0.001}
    k = PersistentKernel(df=_bdf)
    try:
        run = Session(k, nb, llm, data_description="60 rows: part, y", kernel_factory=lambda: PersistentKernel(df=_bdf)).run(
            "Did it work?", budget=Budget(turns=6, dollars=1.0), brief=briefs.latest(framed.framing) if framed else brief, run_id=framed.id if framed else None)
    finally:
        k.cleanup()
    return run, seen
_pp9 = os.environ.get("PYTHONPATH")
if "plotly" in _stubs.FAKE:                  # the kernel's worker imports plotly: the stack's stand-in where the real one is absent
    os.environ["PYTHONPATH"] = os.path.join(ROOT, "tools", "stack", "fakepkgs") + (os.pathsep + _pp9 if _pp9 else "")
try:
    _fa, _fa_seen = _fig_run([_draws("After against before"), _draws("After against before", "The rise in percent")], _fgb)
    _fb2, _fb_seen = _fig_run([_draws("After against before")], _fgb)
    _fc, _fc_seen = _fig_run(["NONE"], _fgb)
    _fd, _fd_seen = _fig_run([_draws("AFTER  against before, 60 rows", "the rise in percent (now)")], _fgb)
    _fe, _fe_seen = _fig_run([_draws("Any title")], {"decision": "d"})
    _plt = lambda *titles: ("```python\nimport matplotlib.pyplot as plt\n" + "\n".join(f"plt.figure(); plt.bar([1], [float(pct)]); plt.title({t!r}); plt.show()" for t in titles)      # noqa: E731
                            + "\n```\n" + "\n".join(f"CAPTION: {t}" for t in titles))
    _fm, _fm_seen = _fig_run([_plt("After against before", "The rise in percent")], _fgb)
    _fn, _fn_seen = _fig_run([_plt("After against before")], _fgb)
    _fq, _fq_seen = _fig_run([_under(("After against before", "After against before"), ("The rise in percent", "Another title"))], _fgb)
    _fp, _fp_seen = _fig_run([_draws("One of its own"), _draws("One of its own", "And another")], _fgb)
    _fr, _fr_seen = _fig_run([_draws("After against before", "The rise in percent")], _fgb, [_plot("After against before", "computed"), _plot("The rise in percent")])
finally:
    if _pp9 is None: os.environ.pop("PYTHONPATH", None)
    else: os.environ["PYTHONPATH"] = _pp9
_fsteps = lambda run: [(x.kind, x.cell_no, x.stdout.strip()[:90], [f.get("title") for f in x.figures]) for x in run.turns if x.step == "figures"]      # noqa: E731
_agreed_block = (_FAGREED + '\n1. "After against before" - bars; x: part; y: y; holds: before, after; to make clear: How far apart the two stand.\n2. "The rise in percent" - a line chart; holds: rise')
check("the figures agreed in the brief (0309), in a run: the analyst reads them in its BRIEF block and its contract says they are drawn after the report from what the kernel holds; the step that "
      "draws is given them under its question, numbered, in words, and its instructions put them first, take NONE for no reply and leave it two figures of its own (0310: there were three in all, "
      "so three agreed figures left the report none of its own). A run without agreed figures reads none of it",
      all("\nFigures agreed with the person:\n1. \"After against before\" - bars; x: part; " in u for _, u in _fa_seen["analyst"])
      and "- The figures agreed with the person are drawn after your report, by a step that sees only what the kernel holds:\n  compute what each one needs, and keep it in a variable.\n" in _fa_seen["analyst"][0][0]
      and _fa_seen["figures"][0].startswith("QUESTION:\nDid it work?\n\n" + _agreed_block + "\n\nTHE REPORT, AS WRITTEN:\n")
      and ("\n\nWhere the prompt lists THE FIGURES AGREED WITH THE PERSON, NONE is no reply: draw each of them first, in the order given, as it is described - its kind, what is on each axis, "
           "what it holds - and under its title, word for word; add a figure of your own only where the report needs one the list does not have, two at most.\n\nThe drawing's own arithmetic") in _FSYS
      and "three figures in all" not in _FSYS
      and _FAGREED == "THE FIGURES AGREED WITH THE PERSON (draw these first, in this order, each as described and under its title, word for word):"
      and _fe_seen["figures"][0].startswith("QUESTION:\nDid it work?\n\nTHE REPORT, AS WRITTEN:\n") and "Figures agreed" not in _fe_seen["analyst"][0][1] and len(_fe_seen["figures"]) == 1
      and "A figure agreed" not in _fe.report and _fsteps(_fe)[0][3] == ["Any title"], (_fa_seen["figures"][0][:500], _fsteps(_fe)))
check("the figures step, a reply that leaves an agreed figure out (0309): a cell whose code does not name the title is not run - an attempt on the record, said as such - and the step is asked again, "
      "once, with the titles left out; the cell that then names them all runs, and the report's Figures section holds both with no line about a missing one. Asked once only: a second cell that "
      "still leaves one out runs as it is, and the report says which agreed figure was not drawn",
      len(_fa_seen["figures"]) == 2 and _fa_seen["figures"][1] == _fa_seen["figures"][0] + '\n\nYOUR LAST REPLY LEFT OUT a figure agreed with the person (attempt 1 of 4): "The rise in percent". Nothing was run. '
                                                                                         'Write the cell again with every agreed figure in it, each under its title, word for word.'
      and _fsteps(_fa) == [("error", None, 'the reply left out a figure agreed with the person: "The rise in percent"', []), ("cell", 2, "", ["After against before", "The rise in percent"])]
      and "## Figures\n\n- [fig 2] After against before\n- [fig 2] The rise in percent" in _fa.report and "not drawn" not in _fa.report
      and len(_fb_seen["figures"]) == 2 and _fsteps(_fb2)[1][3] == ["After against before"] and '\n\n> A figure agreed in the brief was not drawn: "The rise in percent".' in _fb2.report
      and "## Figures\n\n- [fig 2] After against before" in _fb2.report, (_fsteps(_fa), _fsteps(_fb2), _fb2.report[-200:]))
check("the figures step, NONE where figures were agreed (0309): it is asked again, once, with every agreed title; a second NONE stands, and the report says the figures were not drawn and why. A "
      "title is carried whatever its case and spacing, and with words around it: such a cell is run at once and nothing is said to be missing. A plot the kernel saved itself has no title to "
      "read - the cell's code stands for it: one that names every agreed title draws them and nothing is missing; one that leaves a title out is asked again, and the report names it. A "
      "cell that names an agreed title and draws the figure under another runs at once - the code carries the title - and the report then says that figure was not drawn: what counts is "
      "the title a figure was drawn under. Where two were not drawn, the line names both",
      len(_fc_seen["figures"]) == 2 and '(attempt 1 of 4): "After against before"; "The rise in percent". Nothing was run.' in _fc_seen["figures"][1] and [s[:2] for s in _fsteps(_fc)] == [("error", None)]
      and "## Figures" not in _fc.report
      and '\n\n> The figures were not drawn: the reply left out a figure agreed with the person: "After against before"; "The rise in percent".' in _fc.report
      and len(_fd_seen["figures"]) == 1 and "not drawn" not in _fd.report and _fsteps(_fd) == [("cell", 2, "", ["AFTER  against before, 60 rows", "the rise in percent (now)"])]
      and len(_fm_seen["figures"]) == 1 and "not drawn" not in _fm.report and "- [fig 2] After against before\n- [fig 2] The rise in percent" in _fm.report and [len(x.figures) for x in _fm.turns if x.step == "figures"] == [2]
      and len(_fn_seen["figures"]) == 2 and '\n\n> A figure agreed in the brief was not drawn: "The rise in percent".' in _fn.report and "- [fig 2] After against before" in _fn.report
      and len(_fq_seen["figures"]) == 1 and _fsteps(_fq) == [("cell", 2, "", ["After against before", "Another title"])]
      and '\n\n> A figure agreed in the brief was not drawn: "The rise in percent".' in _fq.report and "- [fig 2] Another title" in _fq.report
      and len(_fp_seen["figures"]) == 2 and _fsteps(_fp)[1][3] == ["One of its own", "And another"]
      and '\n\n> Figures agreed in the brief were not drawn: "After against before"; "The rise in percent".' in _fp.report
      and _carries("fig.update_layout(title='After  AGAINST before')", "after against  before") and not _carries("title='After against'", "After against before") and not _carries("anything", " ")
      and not _carries(None, "t"), (_fsteps(_fc), _fc.report[-200:], _fsteps(_fd)))
check("the figures step and the draft (0379): the step is given nothing of a draft. Where the brief's figures were drafted before the run, its prompt is that of a run without drafts - the agreed "
      "figures in words, then the report; neither the cell that drew the drafts nor a word of them - and its instructions name no draft: given the cell, the figures of the analysis repeated their "
      "drafts, look and all. Nothing in the engine gathers a run's drafts for the step any more. The run still keeps the cells that drew - their code, and no list of the figures each drew (0384: nothing "
      "read it any more): the next draft starts from the last",
      _fr_seen["figures"][0].startswith("QUESTION:\nDid it work?\n\n" + _agreed_block + "\n\nTHE REPORT, AS WRITTEN:\n") and len(_fr_seen["figures"]) == 1
      and not any(x in _fr_seen["figures"][0] for x in ("DRAFT", "made-up", _DRAFT_CELL)) and "draft" not in _FSYS.lower()
      and not hasattr(sys.modules["analyst.session"], "FIGURES_DRAFT") and not hasattr(drafts, "agreed")
      and "- [fig 2] After against before\n- [fig 2] The rise in percent" in _fr.report
      and _fr.drafts == [{"code": _DRAFT_CELL}] and _fr.status == "answered" and _fr.framing["turns"][-1]["who"] == "draft"
      and len(_fa.drafts) == 0, (_fr_seen["figures"][0][:900], _fr.drafts))
