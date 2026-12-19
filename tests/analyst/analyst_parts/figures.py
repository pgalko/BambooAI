# ---- figures (2026-10-11): a figure cell during the analysis is not run; after the report the figures step draws once from the
# kernel's variables - a failed cell corrected with its error, the section in the report, each attempt a card, the record ----
from analyst.session import parse_figures_reply, FIGURES_SYSTEM, FIGURES_ATTEMPTS, unwrap_error
from analyst.session import report_title, with_title, strip_scaffold, strip_cell_tokens, question_line, REWRITE_TASK as _RW
check("question_line: the note's 'Question as understood' content in any dressing - bulleted, bold around the heading or the line, numbered, a dash for the colon - running on to the next heading; '' without the line",
      question_line("- **Question as understood:** extend the earlier plot\n  to 45 terms\n- Best estimate so far: none yet\n- Plan: p") == "extend the earlier plot to 45 terms"
      and question_line("**Question as understood**: q2\n**Best estimate so far:** x") == "q2" and question_line("1. Question as understood: q3\n2. Best estimate so far: x") == "q3"
      and question_line("Question as understood \u2014 q5\nBest estimate so far: x") == "q5"
      and question_line(NOTE) == "is B higher than A" and question_line("- Best estimate so far: 3\n- Plan: p") == "" and question_line("") == "")
check("report_title: the report's first non-blank line when it is a level-one heading, without marks, quotes or a full stop; '' when the report opens with a lower heading or prose",
      report_title("# Two hard weeks then a taper went to plan.\n\n## What this answers") == "Two hard weeks then a taper went to plan" and report_title("\n#   **Quoted title**  ##\nbody") == "Quoted title"
      and report_title("## What this answers\n# later") == "" and report_title("Prose first\n# then") == "" and report_title("") == "")
check("with_title: the title replaces the text's own first heading or is prepended; a text without a title stays; strip_scaffold: the text after the last ###ACTION###, a leading REPORT and a stray marker dropped; strip_cell_tokens: cell citations out in any dress, the punctuation tidied",
      with_title("# Old\n\nBody", "New") == "# New\n\nBody" and with_title("Body", "New") == "# New\n\nBody" and with_title("Body", "") == "Body"
      and strip_scaffold("###STEP###\nI will rewrite.\n###NOTE###\nx\n###ACTION###\nREPORT\n\n# T\nBody") == "# T\nBody" and strip_scaffold("# T\nBody") == "# T\nBody" and strip_scaffold("###STEP###\nText only") == "Text only"
      and strip_cell_tokens("one athlete cell 14; the window is set cell 5. Shape [cells 9, 10] moved (cell 3). Fine [cell 7], ok.") == "one athlete; the window is set. Shape moved. Fine, ok."
      and strip_cell_tokens("a cell phone and cellar 7") == "a cell phone and cellar 7")
check("the contract makes the report's first line its title - a statement of what was found, twelve words at most, for a reader outside the thread - and the rewrite task keeps it as its own first line, nothing of its own before the text",
      "Its first line is its title: `# ` and what was found, twelve words at most, clear\noutside this thread; then markdown headings for its parts:" in contract(False, 0) and "The report's first line is its title (`# ...`): keep it, unchanged, as your own first line. Then the text, and nothing else." in _RW
      and "TITLE:" not in _RW and "LEAD:" not in _RW)
check("parse_figures_reply: NONE or prose is no cell; python blocks are joined in order; CAPTION lines - plain, bold, numbered, bulleted - in order",
      parse_figures_reply("NONE") == (None, []) and parse_figures_reply("no block here\nCAPTION: x") == (None, [])
      and parse_figures_reply("```python\na = 1\n```\ntext\n```py\nb = 2\n```\n**CAPTION 1:** first\n- Caption 2: second\nCAPTION: third") == ("a = 1\n\nb = 2", ["first", "second", "third"]),
      parse_figures_reply("```python\na = 1\n```\ntext\n```py\nb = 2\n```\n**CAPTION 1:** first\n- Caption 2: second\nCAPTION: third"))
check("unwrap_error: a figures cell's traceback line numbers are counted from the analyst's code, not the wrap's head",
      unwrap_error('  File "<string>", line 12, in <module>\nValueError: x') == '  File "<string>", line 5, in <module>\nValueError: x' and unwrap_error("") == "")
FIG_CELL = "import plotly.graph_objects as go\nfig = go.Figure(go.Bar(x=[1], y=[m]))\nfig.update_layout(title=f'the mean, {m:.2f}')\nfig.show()"
FIGS = [act6("CELL\n```python\nm = df['x'].mean()\nprint('mean', round(m, 3))\n```"),
        act6("CELL\n```python\nimport matplotlib.pyplot as plt\nplt.plot([1, 2]); plt.show()\n```"),          # a figure cell: not run
        act6("CELL\n```python\nprint('no figure here')\n```"),
        act6("REPORT\n## r\n\nThe mean [cell 1].")]
FIG_STEP = ["```python\n" + FIG_CELL + "\nraise ValueError('bad trace')\n```\nCAPTION: the mean",                      # fails: comes back with its error
            "Here it is.\n```python\n" + FIG_CELL + "\nfig2 = go.Figure(go.Bar(x=[2], y=[m])); fig2.update_layout(title='again'); fig2.show()\nRESULT('drawn mean', float(m), None, None)\nprint('drawn')\n```\n**CAPTION 1:** the mean with its interval"]
fig_i = {"n": 0, "f": 0}; fig_prompts = []; fig_events = []
def fig_llm(system, user, **h):
    fig_prompts.append((system, user))
    if system.startswith("You are drawing the figures"):
        k = fig_i["f"]; fig_i["f"] += 1
        return FIG_STEP[min(k, len(FIG_STEP) - 1)], {"cost": 0.002}
    i = fig_i["n"]; fig_i["n"] += 1
    return FIGS[min(i, len(FIGS) - 1)], {"cost": 0.001}
_pp = os.environ.get("PYTHONPATH")
if "plotly" in _stubs.FAKE:                  # the kernel's worker imports plotly: the stack's stand-in where the real one is absent
    os.environ["PYTHONPATH"] = os.path.join(ROOT, "tools", "stack", "fakepkgs") + (os.pathsep + _pp if _pp else "")
kf = PersistentKernel(df=df); nbf = Notebook("tf")
try:
    rf = Session(kf, nbf, fig_llm, data_description="d", emit=fig_events.append, kernel_factory=lambda: PersistentKernel(df=df)).run("q", budget=Budget(turns=8, dollars=1.0), mode="Deep")
finally:
    kf.cleanup()
    if _pp is None: os.environ.pop("PYTHONPATH", None)
    else: os.environ["PYTHONPATH"] = _pp
analysis_prompts = [u for s_, u in fig_prompts if not s_.startswith("You are drawing")]
step_prompts = [u for s_, u in fig_prompts if s_.startswith("You are drawing")]
_drawn = "import matplotlib.pyplot as plt\nplt.plot([1, 2]); plt.show()"
check("figures: a cell that draws during the analysis is not run - no cell number, its output says figures come after the report, the refusal reaches the next prompt - and the run goes on",
      rf.turns[1].kind == "cell" and rf.turns[1].cell_no is None and not rf.turns[1].error and "Figures come after the report" in rf.turns[1].stdout
      and rf.turns[1].code == _drawn and "Figures come after the report" in analysis_prompts[2] and [x.cell_no for x in rf.cells() if not x.step] == [1, 2] and rf.status == "answered",
      [(x.kind, x.cell_no, x.step) for x in rf.turns])
# what the analyst is told of a cell that was not run (0431): the cell itself and the line that draws, in the next prompt
# alone; a line among the failed attempts from then on; a count toward the cells in a row that end a run
_listed = "\nFAILED ATTEMPTS THIS RUN (rolled back, nothing persisted):\n- turn 2, after cell 1: plt.plot([1, 2]); plt.show()  ->  not run: it draws a figure"
check("not run: the next prompt shows the cell that was not run - its code, the line that draws, that nothing of it exists and what to write instead - as a failed cell is shown; "
      "the prompts after it do not",
      ("YOUR LAST CELL WAS NOT RUN - it draws a figure (line 2: plt.plot([1, 2]); plt.show()), and a cell of the analysis draws none. It is not among the cells above, and "
       "nothing it defined exists:\n```python\n" + _drawn + "\n```\nFigures come after the report, from a request of their own. Write this cell again without the figure: "
       "the computation and what it prints.\n\nTASK: turn 3;") in analysis_prompts[2]
      and [("YOUR LAST CELL WAS NOT RUN" in u, "YOUR LAST CELL FAILED" in u, "attempts in a row" in u) for u in analysis_prompts] == [(False, False, False), (False, False, False),
                                                                                                                                (True, False, False), (False, False, False)],
      analysis_prompts[2][-700:])
check("not run: the cell stays listed among the run's failed attempts, with its turn, the cell before it and what stopped it; the reviewer's log of turns says the same, not that it failed",
      [_listed in u for u in analysis_prompts] == [False, False, True, True] and Session._turn_log(rf)[1] == "- turn 2: (no step written) | cell not run: it draws a figure"
      and Session._turn_log(rf)[0].startswith("- turn 1: (no step written) | cell 1 -> mean"), (analysis_prompts[3][-600:], Session._turn_log(rf)[:2]))
_DRAW = ["CELL\n```python\nv%d = df['x'].mean()\nfig = px.bar(y=[v%d])\nfig.show()\n```" % (i, i) for i in range(9)]
def _draws_run(replies, name, turns=12):
    """A run on scripted replies; the report when the session asks for it. -> (the run, the analysis prompts, the events)."""
    seen_, events_ = [], []
    def llm(system, user, **h):
        if system.startswith("You are drawing the figures"):
            return "NONE", {"cost": 0}
        seen_.append(user)
        if "STOP:" in user:
            return act6("REPORT\n## r\n\nNothing was established."), {"cost": 0.001}
        return act6(replies[min(len(seen_) - 1, len(replies) - 1)]), {"cost": 0.001}
    k_ = PersistentKernel(df=df)
    try:
        return Session(k_, Notebook(name), llm, data_description="d", emit=events_.append).run("q", budget=Budget(turns=turns, dollars=1.0, review_every=0)), seen_, events_
    finally:
        k_.cleanup()
_rd, _pd, _ed = _draws_run(_DRAW, "tdraws")
check("not run: five cells in a row that draw end the run as five that fail do - the report asked for at the sixth call, not the turns used up; from the second on the "
      "prompt says how many in a row",
      [(x.kind, x.cell_no, bool(x.error)) for x in _rd.turns] == [("cell", None, False)] * 5 + [("report", None, False)] and _rd.status == "answered" and len(_pd) == 6
      and _pd[5].count("STOP: 5 cells in a row have failed or were not run, and the analysis could not get past this.") == 1 and "(line 3: fig.show())" in _pd[5] and "v4 = df['x'].mean()" in _pd[5]
      and ["attempts in a row have failed." in u for u in _pd] == [False, False, True, True, True, True] and "2 attempts in a row have failed." in _pd[2]
      and [x.carry.get("failures") for x in _rd.turns[:5]] == [1, 2, 3, 4, 5] and [e["why"] for e in _ed if e["type"] == "ending"] == ["failures"],
      ([(x.kind, x.cell_no, bool(x.error)) for x in _rd.turns], len(_pd), [x.carry.get("failures") for x in _rd.turns]))
_rm, _pm, _ = _draws_run(["CELL\n```python\nundefined_thing + 1\n```", _DRAW[0], "CELL\n```python\nprint('fine')\n```", _DRAW[1], "REPORT\n## r\n\nFine [cell 1]."], "tmixed")
check("not run: a cell that failed and one that was not run count as one row - two in a row said after the second - and a cell that runs ends the row",
      [x.carry.get("failures") for x in _rm.turns[:4]] == [1, 2, 0, 1] and "YOUR LAST CELL WAS NOT RUN" in _pm[2] and "2 attempts in a row have failed." in _pm[2]
      and "YOUR LAST CELL WAS NOT RUN" in _pm[4] and "attempts in a row" not in _pm[4] and "STOP:" not in "".join(_pm)
      and "- turn 1, before any cell: undefined_thing + 1  ->  NameError" in _pm[4] and "- turn 2, before any cell: v0 = df['x'].mean()  ->  not run: it draws a figure" in _pm[4]
      and "- turn 4, after cell 1: v1 = df['x'].mean()  ->  not run: it draws a figure" in _pm[4], ([x.carry.get("failures") for x in _rm.turns], _pm[4][-900:]))
step_turns = [x for x in rf.turns if x.step == "figures"]
# a cell of the figures step is marked as one wherever a prompt shows it (0431)
_mark = "--- cell 3 (a figures cell: run after a report, by the request for its figures) ---\n```python\n"
check("the figures cell is marked: among the cells so far and in the report turn's view its head says the request after a report ran it, and a cell of the analysis has the plain head; "
      "collapsed to a line among the older cells it is marked too - the line alone, as the Pathfinder is given it, is not",
      all(_mark in v and "--- cell 1 ---\n```python\n" in v and "--- cell 2 ---\n```python\n" in v and v.count("a figures cell") == 1
          for v in (nbf.render_cells(rf.id), nbf.render_cells(rf.id, everything=True)))
      and [ln.endswith("  (a figures cell: run after a report, by the request for its figures)") for ln in nbf.render_cells(rf.id, recent=0).splitlines()[1:4]] == [False, False, True]
      and nbf.render_cells(rf.id, recent=0).splitlines()[3].startswith("[cell 3] ") and "figures cell" not in Notebook.headline(step_turns[1]), nbf.render_cells(rf.id, recent=0))
check("figures: the step after the report - its first cell failed and is on the record with its error and no number; the corrected cell committed as cell 3 with the two Plotly figures it showed",
      len(step_turns) == 2 and step_turns[0].error and step_turns[0].cell_no is None and step_turns[1].cell_no == 3 and not step_turns[1].error
      and step_turns[1].figures == [{"plotly": True, "title": f"the mean, {df['x'].mean():.2f}"}, {"plotly": True, "title": "again"}] and step_turns[1].stdout.strip().endswith("drawn")
      and "FIGURES:" not in step_turns[1].stdout, [(x.cell_no, x.error[-80:], x.figures, x.stdout) for x in step_turns])
check("figures: the failed cell came back with its error, the attempt counted, the traceback's line in the analyst's own code (line 5, not the wrap's)",
      len(step_prompts) == 2 and "YOUR LAST CELL FAILED" in step_prompts[1] and f"attempt 1 of {FIGURES_ATTEMPTS}" in step_prompts[1] and "ValueError: bad trace" in step_prompts[1]
      and "in your cell, line 5:  raise ValueError" in step_prompts[1] and "YOUR LAST CELL FAILED" not in step_prompts[0], step_prompts[1][-500:])
check("figures: the step's prompt carries the question, the report as written, every cell's code, the RESULT lines and the note",
      "QUESTION:\nq" in step_prompts[0] and "THE REPORT, AS WRITTEN:\n## r" in step_prompts[0] and "--- cell 1 ---" in step_prompts[0] and "--- cell 2 ---" in step_prompts[0]
      and "YOUR NOTE" in step_prompts[0] and "THE CELLS (their code" in step_prompts[0], step_prompts[0][:600])
_rw_f = []
_rewrite(lambda system, user, **kw: (_rw_f.append(user), ("plain", {"cost": 0}))[1], rf, "the contract")
check("figures: the report gains a Figures section citing the figures cell - a caption written for the first, the second named by its title - and the plain version, when asked for, is made from the "
      "report with that section",
      rf.report.split("\n\n> ")[0].endswith("## Figures\n\n- [fig 3] the mean with its interval\n- [fig 3] again") and rf.report[:rf.report_end] == rf.report.split("\n\n> ")[0]
      and _rw_f == [_TASK + rf.report[:rf.report_end]], rf.report)
fig_cards = [(e["type"], e.get("attempt"), e.get("peek"), e.get("quiet")) for e in fig_events if e.get("turn") == "figures" and e["type"] in ("turn_start", "turn_end")]
check("figures: each attempt is a quiet card - 'figures' with its attempt number - whose end line says what the cell draws; then its cell row",
      fig_cards == [("turn_start", 1, None, True), ("turn_end", None, "figure cell: the mean", None), ("turn_start", 2, None, True), ("turn_end", None, "figure cell: the mean with its interval", None)]
      and [e["type"] for e in fig_events if e.get("turn") == "figures"] == ["turn_start", "turn_end", "cell_start", "turn_start", "turn_end", "cell_start"], fig_cards)
check("figures: the replay ran the figures cell and reproduced the report; the step's turns round-trip through JSON with their step",
      rf.replay_status == "reproduced" and "# --- cell 3 ---" in rf.replay_script and "fig.show()" in rf.replay_script
      and Notebook.from_dict(json.loads(json.dumps(nbf.to_dict()))).runs[rf.id].turns[-2].step == "figures", (rf.replay_status, rf.replay_script[-300:]))
# the record for the code trace (2026-10-20): each committed cell keeps the registry entries it made or changed, a RESULT record
# its cell line (the figures cell's counted from the analyst's own code, not the wrap's), the run its mode; an older record
# without these loads with their defaults
_c1, _c2, _c3 = rf.cells()[0], rf.cells()[1], step_turns[1]
check("record: a committed cell keeps the kernel's registry entries for the names it made - type and description (a numpy number shows its type: the registry's text is what the analyst reads through NAMES and is not changed) - "
      "and nothing for a cell that bound no name; the figures cell keeps its figures' names; a name unchanged by a later cell is not kept again",
      set(_c1.registry) == {"m"} and _c1.registry["m"]["type"] == "float64" and _c2.registry == {} and set(_c3.registry) == {"fig", "fig2"} and "m" not in _c3.registry
      and _c3.registry["fig"]["type"] == "Figure", (_c1.registry, _c2.registry, sorted(_c3.registry)))
check("record: the figures cell's RESULT record carries its line in the analyst's own code - line 6 of the cell, not line 13 of the wrapped one; a failed cell keeps no registry; the run keeps the mode it was asked in; the map was built at the end (M3)",
      [r.get("line") for r in _c3.results] == [6] and step_turns[0].registry == {} and rf.mode == "Deep" and rf.code_map.get("view", {}).get("chain_id") == rf.id and "error" not in rf.code_map,
      (_c3.results, rf.mode, {k_: v for k_, v in rf.code_map.items() if k_ != "view"}))
_old = json.loads(json.dumps(nbf.to_dict()))
for _r in _old["runs"].values():
    _r.pop("mode", None); _r.pop("code_map", None)
    for _t in _r["turns"]:
        _t.pop("registry", None)
        for _k in _t.get("results") or []: _k.pop("line", None)
_nb_old = Notebook.from_dict(_old)
check("record: a thread file from before the code trace loads - no registry on its turns, no line on its records, no mode and no map on its runs - with the defaults",
      _nb_old.runs[rf.id].turns[0].registry == {} and _nb_old.runs[rf.id].mode == "" and _nb_old.runs[rf.id].code_map == {} and "line" not in (_nb_old.runs[rf.id].cells()[0].results or [{}])[0] if _nb_old.runs[rf.id].cells()[0].results else True)
check("figures: a run whose step answers NONE has no Figures section and no figures turn; a cell count excludes the step's cells only by their step mark",
      "## Figures" not in rr.report and not [x for x in rr.turns if x.step] and len([x for x in rf.turns if x.kind == "cell" and not x.step]) == 3, rr.report[-200:])
# every other outcome of the figures request (2026-10-11, from a run whose request spent 16,000 reasoning tokens and sent nothing,
# taken for NONE): a cut reply, an empty one, prose without a block, a cell that fails every time - each an attempt that is
# asked again, on the record, and the report says the figures were not drawn and why; NONE in markdown still declines
from analyst.session import FIGURES_CUT, FIGURES_NO_BLOCK, answers_none, figures_outcome
def _fig_run(replies, name):
    """A two-cell analysis whose figures request answers from `replies` in order (text, usage)."""
    seqs = {"n": 0, "f": 0}; prompts = []
    def llm(system, user, **h):
        if system.startswith("You are drawing the figures"):
            prompts.append(user); k = seqs["f"]; seqs["f"] += 1
            return replies[min(k, len(replies) - 1)]
        k = seqs["n"]; seqs["n"] += 1
        return [act6("CELL\n```python\nm = df['x'].mean()\nprint('mean', round(m, 3))\n```"), act6("REPORT\n## r\n\nThe mean [cell 1].")][min(k, 1)], {"cost": 0.001}
    kk = PersistentKernel(df=df); nn = Notebook(name); evs = []
    try:
        rr_ = Session(kk, nn, llm, data_description="d", emit=evs.append).run("q", budget=Budget(turns=6, dollars=1.0))
    finally:
        kk.cleanup()
    return rr_, prompts, evs
_r_cut, _p_cut, _e_cut = _fig_run([("", {"cost": 0.02, "truncated": True})], "tfc")
check("figures: a reply cut at the length limit with no cell is an attempt - asked again for a shorter cell, four times in all, each on the record as a lost turn of the step; the report says the figures were not drawn and why; the pane never says a number answered",
      len(_p_cut) == 4 and all("YOUR LAST REPLY WAS CUT OFF" in p_ for p_ in _p_cut[1:]) and "attempt 1 of 4" in _p_cut[1] and "attempt 3 of 4" in _p_cut[3]
      and [t.kind for t in _r_cut.turns if t.step == "figures"] == ["error"] * 4 and "cut off at the length limit" in [t.stdout for t in _r_cut.turns if t.step == "figures"][0]
      and "> The figures were not drawn: the reply was cut off at the length limit before a cell arrived 4 times." in _r_cut.report and "## Figures" not in _r_cut.report
      and [e.get("peek") for e in _e_cut if e.get("turn") == "figures" and e["type"] == "turn_end"] == ["the reply was cut off at the length limit before a cell arrived"] * 4
      and _r_cut.status == "answered", (_r_cut.report[-300:], [e.get("peek") for e in _e_cut if e.get("turn") == "figures" and e["type"] == "turn_end"]))
_r_prose, _p_prose, _e_prose = _fig_run([("Here is a figure: fig = go.Figure(); fig.show()", {"cost": 0.01}),
                                         ("```python\nimport matplotlib.pyplot as plt\nplt.bar(['a'], [m]); plt.title(f'the mean, {m:.2f}'); plt.show()\n```\nCAPTION: the mean", {"cost": 0.01})], "tfp")
check("figures: prose without a block is an attempt - told to reply with a block or NONE - and the next reply's cell is drawn",
      len(_p_prose) == 2 and "carried no python block and was not NONE" in _p_prose[1] and FIGURES_NO_BLOCK.split(" (")[0] in _p_prose[1]
      and [t.kind for t in _r_prose.turns if t.step == "figures"] == ["error", "cell"] and "## Figures\n\n- [fig 2] the mean" in _r_prose.report and "not drawn" not in _r_prose.report, (_r_prose.report[-200:], [(t.kind, t.cell_no) for t in _r_prose.turns if t.step == "figures"]))
# the data changed between a chain and its follow-up (2026-10-12): the follow-up's figures request sees its own cells only (the
# earlier chain's variables are not in its kernel), its replay re-runs its own cells only, and the ledger says the earlier chain is on other data
_bp = []
def _bllm(system, user, **h):
    if system.startswith("You are drawing the figures"):
        _bp.append(user); return "NONE", {"cost": 0}
    _bp.append(user)
    return [act6("CELL\n```python\nw = len(df)\nprint('rows', w)\n```"), act6("REPORT\n## r\n\nThe rows [cell 2].")][min(sum(1 for x in _bp if "TASK: turn" in x) - 1, 1)], {"cost": 0.001}
_nbb = Notebook("tb"); _kb1 = PersistentKernel(df=df)
try:
    _rb1 = Session(_kb1, _nbb, thread_llm_factory(["###NOTE###\n" + NOTE5 + "\n###ACTION###\nCELL\n```python\nm = df['x'].mean()\nprint('mean', round(m, 3))\n```", "###NOTE###\n" + NOTE5 + "\n###ACTION###\nREPORT\n## r\n\nThe mean [cell 1]."]),
                   data_description="d", kernel_factory=lambda: PersistentKernel(df=df)).run("first", budget=Budget(turns=4, dollars=1.0), data={"df_id": "A", "name": "a.csv", "rows": 200})
finally:
    _kb1.cleanup()
_df_b = df.head(50).copy(); _kb2 = PersistentKernel(df=_df_b)        # the data replaced: a fresh kernel, as the app gives a follow-up after a change
try:
    _rb2 = Session(_kb2, _nbb, _bllm, data_description="d2", kernel_factory=lambda: PersistentKernel(df=_df_b)).run("second, on other data", parent=_rb1.id, budget=Budget(turns=4, dollars=1.0), data={"df_id": "B", "name": "b.csv", "rows": 50})
finally:
    _kb2.cleanup()
_fig_prompt = next(x for x in _bp if x.startswith("QUESTION:") and "THE CELLS" in x)
check("a follow-up on other data: its cell is numbered along the path (2), the ledger marks the first chain as on other data, the figures request lists its own cell only, the replay re-runs its own cell only and reproduces",
      _rb2.cells()[0].cell_no == 2 and "rows 50" in _rb2.cells()[0].stdout and "On other data (a.csv, 200 rows)" in _bp[0] and "its cell 1 is not in the kernel" in _bp[0]
      and "--- cell 2 ---" in _fig_prompt and "--- cell 1 ---" not in _fig_prompt and "df['x'].mean()" not in _rb2.replay_script and "w = len(df)" in _rb2.replay_script
      and _rb2.replay_status == "reproduced" and "(1 cells, " in _rb2.report, (_rb2.replay_status, _rb2.report[-200:], _fig_prompt[:300]))
_r_none, _p_none, _e_none = _fig_run([("**NONE.**\n\nA single number answers.", {"cost": 0.01})], "tfn")
check("figures: NONE in markdown declines - one call, no turn of the step, no Figures section and no 'not drawn' line",
      len(_p_none) == 1 and not [t for t in _r_none.turns if t.step == "figures"] and "## Figures" not in _r_none.report and "not drawn" not in _r_none.report
      and [e.get("peek") for e in _e_none if e.get("turn") == "figures" and e["type"] == "turn_end"] == ["no figure: a number or a table answers"], _r_none.report[-200:])
_r_bad, _p_bad, _e_bad = _fig_run([("```python\nraise KeyError('col')\n```\nCAPTION: x", {"cost": 0.01})], "tfb")
check("figures: a cell that fails every time - four attempts, each with the error, the report says the figures were not drawn and names the last error",
      len(_p_bad) == 4 and "attempt 3 of 4" in _p_bad[3] and "KeyError" in _p_bad[1] and [t.kind for t in _r_bad.turns if t.step == "figures"] == ["cell"] * 4
      and all(t.error and t.cell_no is None for t in _r_bad.turns if t.step == "figures")
      and "> The figures were not drawn: the figure cell failed 4 times (last: KeyError: 'col')." in _r_bad.report, _r_bad.report[-300:])
check("figures_outcome / answers_none: one reason as it is; the same reason counted with the last detail; mixed reasons by their count; NONE bare or dressed, not a sentence starting with none",
      figures_outcome(["a"]) == "a" and figures_outcome(["the figure cell failed (E1)", "the figure cell failed (E2)"]) == "the figure cell failed 2 times (last: E2)"
      and figures_outcome(["x", "y (z)"]) == "after 2 attempts (last: y (z))" and answers_none("none") and answers_none("- NONE -") and not answers_none("None of these") and not answers_none(""))
check("figures: the system prompt names the two replies, the f-string rule and the three corrections; nothing task-specific",
      "the single word NONE" in FIGURES_SYSTEM and "one Python cell" in FIGURES_SYSTEM and "CAPTION:" in FIGURES_SYSTEM and "f-string" in FIGURES_SYSTEM
      and "three times at most" in FIGURES_SYSTEM and not re.findall(r"\b(athlete|driver|altitude|sea level|hr_max|race|F1|Formula)\b", FIGURES_SYSTEM, re.I))

# ---- the kernel's DS: the dataset recoverable, the df check in a step's output ----
kd = PersistentKernel(df=df)
try:
    o1 = kd.execute("print(DS)\nprint(DS.load().shape)")[0]
    o2 = kd.execute("df = df.head(5)\nprint(df.shape)")[0]
    o3 = kd.execute("for nm, df, t in [('x', df[[df.columns[0]]], 1)]:\n    pass\nprint('done')")[0]
    o4 = kd.execute("df = DS.load()\nprint(df.shape)")[0]
finally:
    kd.cleanup()
check("DS: the kernel holds the dataset as attached - DS.load() returns a fresh frame of the original shape", "DS: the dataset as attached" in o1 and f"({len(df)}, {df.shape[1]})" in o1, o1[:120])
kk = PersistentKernel(df=df)
try:
    o_star = kk.execute("def est(): return (0.5, 0.1, 0.9)\nRESULT('starred', *est()[:3], 'units', 'up')\nRESULT('kw', estimate=1, low=0, high=2)")[0]
finally:
    kk.cleanup()
check("RESULT: a starred argument of computed values is not marked typed - the unit and direction strings in the numeric slots do not count (2026-10-06: thirteen lines wrongly marked); a literal keyword estimate is",
      "RESULT: starred: +0.50 (95% CI +0.10 to +0.90) units, up" in o_star and "typed" not in o_star.splitlines()[0] and "RESULT: kw: +1 (95% CI +0 to +2) - typed" in o_star, o_star)
check("DS: a row filter of df raises no warning; columns lost raise the one-line warning naming DS.load(); the restore is clean",
      "DS.load()" not in o2 and "of the dataset's" in o3 and "DS.load() restores" in o3 and "DS.load()" not in o4 and f"({len(df)}, {df.shape[1]})" in o4, (o2, o3, o4))
