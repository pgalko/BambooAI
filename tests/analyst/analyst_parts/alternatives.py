# ---- other explanations (0299, docs/ARCHITECT_DESIGN.md §2.14): what the Pathfinder proposes enters the brief as its own, not accepted, and only what
# the person accepts reaches the analyst
_its = {"text": "The two arms differ in size", "shows": "the gap narrows with size held fixed", "source": "architect", "accepted": False}
_pb = {"question": "Is B above A?", "thinks": "B is better.", "also_check": [{"text": "the season"}, _its]}
_pn = briefs.normalise({**_pb, "also_check": [{"text": "the season", "accepted": True, "source": "person"}, {**_its, "accepted": "yes"}, {"text": "taken", "source": "architect", "accepted": True, "junk": 1}]})
check("brief.normalise: an explanation the Pathfinder proposed says so and whether the person accepted it - accepted only where that is said outright; one of the person's own carries neither word",
      _pn["also_check"] == [{"text": "the season"}, {**_its, "accepted": False}, {"text": "taken", "source": "architect", "accepted": True}], _pn["also_check"])
_taken = {**_its, "accepted": True}
_ag = briefs.agreed({**_pb, "also_check": [_its, _taken | {"text": "Another one."}]})
check("brief.agreed: the brief as the analyst receives it - in its known shape, without what the Pathfinder proposed and the person did not accept; what was accepted stays, and reads in the BRIEF block as "
      "any line with what it would show; a brief that holds nothing else is no brief; the brief passed in is not altered",
      _ag["also_check"] == [{**_taken, "text": "Another one."}] and _ag["thinks"] == "B is better." and briefs.agreed(_pb)["also_check"] == [{"text": "the season"}]
      and "Also check:\n- Another one: it would show the gap narrows with size held fixed\n- chance [always]" in briefs.render(_ag) and "The two arms differ in size" not in briefs.render(_ag)
      and briefs.agreed({"question": "q", "also_check": [_its]}) == {} and briefs.agreed(None) == {} and briefs.agreed({"question": "q", "also_check": "x"}) == {}
      and _pb["also_check"] == [{"text": "the season"}, _its], (_ag, briefs.render(_ag)[-300:]))
_pw, _pc = briefs.write({"question": "q", "also_check": [{"text": "the season"}]},
                        {"propose": [{"text": " The two arms  differ in size ", "shows": " the gap narrows\nwith size held fixed ", "column": "size"}, {"text": "a third"}], "also_check": ["the season"]})
_pw2, _pc2 = briefs.write({"question": "q"}, {"propose": ["Only words", {"shows": "no text"}, {"text": "Only words"}, {"text": "A second", "shows": 7}, {"text": "A third"}], "also_check": ["theirs"]})
_pw3, _pc3 = briefs.write({"question": "q", "also_check": [_taken]}, {"drop": ["The two arms differ in size"], "propose": [{"text": "Something else"}]})
check("brief.write, what the Pathfinder proposes: a line under propose joins the other explanations as the Pathfinder's own, with what it would show, not accepted, and is named as changed by its place; the "
      "list holds two lines in all, the person's included, and a line already there is not added again. A proposal can be taken out by name like any line; a reply never accepts one",
      _pw["also_check"] == [{"text": "the season"}, _its] and _pc == ["also_check.1"]
      and _pw2["also_check"] == [{"text": "theirs"}, {"text": "Only words", "source": "architect", "accepted": False}] and _pc2 == ["also_check.0", "also_check.1"]
      and _pw3["also_check"] == [{"text": "Something else", "source": "architect", "accepted": False}] and _pc3 == ["also_check", "also_check.0"]
      and briefs.write({"question": "q", "also_check": [_its]}, {"propose": [{**_its, "accepted": True}]})[1] == [] and briefs.write({"question": "q"}, {"propose": {"text": "x"}})[1] == [], (_pw, _pc, _pw2, _pc2, _pw3, _pc3))
check("architect.parse and block: what a reply proposes comes through as given, and a reply without it has none; in the BRIEF block a line the Pathfinder proposed says so, and whether the person accepted it",
      arch.parse(json.dumps({"say": "Ready.", "propose": [{"text": "x", "column": "c"}, "y"]}))["propose"] == [{"text": "x", "column": "c"}, "y"] and arch.parse('{"say": "x", "propose": {"text": "x"}}')["propose"] == []
      and "also_check:\n- the season\n- The two arms differ in size [proposed by you, not accepted]\n- Another one. [proposed by you, accepted]\nfixed.comparison"
          in arch.block({"question": "q", "also_check": [{"text": "the season"}, _its, {**_taken, "text": "Another one."}]}), arch.block(_pb))
_qn = Notebook("q"); _qr = _qn.new_run("Is B above A?"); _qr.status = "framing"; _qr.framing = briefs.version({}, {"question": _qr.question})
_qdata = "`df`: 6 rows\nsize: numeric(n=6)\nsize_class: categorical\nseason: categorical(n=6)"
_qllm, _qseen = _arch_llm([json.dumps({"say": "The brief is ready.", "brief": {"propose": [{"text": "Slipped in with the brief", "column": "size"}]},
                                       "propose": [{"text": "No column named"}, {"text": "A column the data lacks", "column": "weather"}, {"text": "Part of a name", "column": "class"}, "only words",
                                                   {"text": "The two arms differ in size", "shows": "the gap narrows with size held fixed", "column": " size "}]}),
                           json.dumps({"say": "Ready.", "propose": [{"text": "The seasons differ", "column": "season"}, {"text": "A third", "column": "size"}]}),
                           json.dumps({"say": "Ready.", "propose": [{"text": "A fourth", "column": "size"}]})])
_q1 = arch.exchange(_qllm, _qn, _qr, None, data=_qdata)
_qr.framing = _q1
_q2 = arch.exchange(_qllm, _qn, _qr, "go on", data=_qdata)
_qr.framing = {**_q2, "versions": _q2["versions"] + [{"n": 4, "by": "person", "changed": ["also_check"], "brief": {"question": _qr.question}}]}      # the person left both out
_q3 = arch.exchange(_qllm, _qn, _qr, "and now?", data=_qdata)
_q4 = arch.exchange(_arch_llm([json.dumps({"say": "Ready.", "propose": [{"text": "The two arms differ in size", "column": "size"}]})])[0], _xn, _xr, "anything else?", data="")
_q5 = arch.exchange(_arch_llm([json.dumps({"say": "Ready.", "brief": {"also_check": ["what the person named"]}})])[0], _xn, _xr, "also check what I named", data=_qdata)
check("architect.exchange, what a reply proposes: it enters the brief only where it names a column the data's description has, whole - not a word of the reply's own, not a part of a column's name - and never "
      "from inside the reply's brief; the version names the line. A brief takes two proposals in all: what the person left out is not proposed again and again; without a description of the data nothing is "
      "proposed, and a line the person named is not counted as one",
      briefs.latest(_q1)["also_check"] == [_its] and _q1["versions"][-1]["changed"] == ["also_check.0"] and _q1["versions"][-1]["why"] == "question" and _q1["proposed"] == 1
      and briefs.latest(_q2)["also_check"] == [_its, {"text": "The seasons differ", "source": "architect", "accepted": False}] and _q2["proposed"] == 2 and _q2["versions"][-1]["changed"] == ["also_check.1"]
      and len(_q3["versions"]) == 4 and "also_check" not in briefs.latest(_q3) and _q3["proposed"] == 2
      and "also_check" not in briefs.latest(_q4) and "proposed" not in _q4
      and briefs.latest(_q5)["also_check"] == [{"text": "what the person named"}] and "proposed" not in _q5, (briefs.latest(_q1), _q2.get("proposed"), briefs.latest(_q3), _q4.get("proposed"), _q5.get("proposed")))
# the analyst receives what was agreed
_sdf = pd.DataFrame({"part": ["a", "a", "b", "b"], "y": [1.0, 2.0, 3.0, 4.0]})
_snote = "- Question as understood: q\n- Best estimate so far: none yet\n- Held fixed: nothing yet\n- Open doubts: none\n- Plan: one cell, then report\n- Names: df"
_sact = lambda a: "###STEP###\ns.\n###NOTE###\n" + _snote + "\n###ACTION###\n" + a
_sseen = []
def _sllm(system, user, **h):
    if system.startswith("You are drawing the figures"): return "NONE", {"cost": 0}
    _sseen.append(user)
    return (_sact("REPORT\n# T\n\n## Answer\nDone [cell 1].\n\n## Against the brief\n- The seasons differ: no [cell 1].\n\n## Did not fit\nNothing.") if len(_sseen) > 1
            else _sact("```python\nprint(df.groupby('part')['y'].mean().to_dict())\n```")), {"cost": 0.001}
_sk = PersistentKernel(df=_sdf); _sn = Notebook("s")
try:
    _srun = Session(_sk, _sn, _sllm, data_description="4 rows: part, y", kernel_factory=lambda: PersistentKernel(df=_sdf)).run(
        "Is b above a?", budget=Budget(turns=6, dollars=1.0), brief={"question": "Is b above a?", "thinks": "b is above a.", "also_check": [_its, {"text": "The seasons differ.", "shows": "the same gap in each", "source": "architect", "accepted": True}]})
finally:
    _sk.cleanup()
check("a run under a brief with proposals: the analyst is given only what the person accepted - in its prompt, with what it would show, and on the run's own brief; the proposal left unticked is nowhere",
      _srun.status == "answered" and _srun.brief["also_check"] == [{"text": "The seasons differ.", "shows": "the same gap in each", "source": "architect", "accepted": True}]
      and "Also check:\n- The seasons differ: it would show the same gap in each\n- chance [always]" in _sseen[0] and all("The two arms differ in size" not in u for u in _sseen), (_srun.status, _srun.brief, _sseen[0][:600] if _sseen else None))
# SHOW SAVED k: the analyst opens a saved analysis its brief names (0304)
_wseen, _wasked = [], []
_WACTS = ["SHOW SAVED 1 2 3", "SHOW saved 2", "SHOW SAVED 3", "SHOW SAVED 4", "SHOW SAVED 0", "SHOW KEPT 1", "```python\nprint(df.groupby('part')['y'].mean().to_dict())\n```"]
_WREPORT = "REPORT\n# T\n\n## Answer\nDone [cell 1].\n\n## Against the brief\n- chance: no [cell 1].\n\n## Did not fit\nNothing."
def _wllm(system, user, **h):
    if system.startswith("You are drawing the figures"): return "NONE", {"cost": 0}
    _wseen.append(user)
    return _sact(_WACTS[len(_wseen) - 1] if len(_wseen) <= len(_WACTS) else _WREPORT), {"cost": 0.001}
def _wsaved(thread, run):
    _wasked.append((thread, run))
    return {"8": "QUESTION: Was B above A in spring?\nREPORT:\n# B led\n\nB led A by 3 units [cell 1].\nCELL 1, code:\ngap = b - a", "9": "TITLE: Two arms\nREPORT:\n# Two arms\n\nThe gap is b - a."}.get(run)
def _wonce(saved, brief):                                # a run that opens saved analysis 1 and reports: its show turn as recorded, and the prompt after it
    seen = []
    def llm(system, user, **h):
        seen.append(user)
        return _sact("SHOW SAVED 1" if len(seen) == 1 else "REPORT\n# T\n\n## Answer\nNothing was computed.\n\n## Against the brief\n- chance: cannot tell.\n\n## Did not fit\nNothing."), {"cost": 0.001}
    run = Session(_wk, _wn, llm, data_description="4 rows: part, y", kernel_factory=lambda: PersistentKernel(df=_sdf), **({"saved": saved} if saved else {})).run(
        "Is b above a?", budget=Budget(turns=4, dollars=1.0), brief=brief)
    return [t.stdout for t in run.turns if t.kind == "show"][0], seen[1]
def _wreport(first, says):                           # the report of a run whose first action is `first` and whose report says `says`
    seen = []
    def llm(system, user, **h):
        seen.append(user)
        return _sact(first if len(seen) == 1 else f"REPORT\n# T\n\n## Answer\nNothing was computed. {says}\n\n## Against the brief\n- chance: cannot tell.\n\n## Did not fit\nNothing."), {"cost": 0.001}
    return Session(_wk, _wn, llm, data_description="4 rows: part, y", kernel_factory=lambda: PersistentKernel(df=_sdf), saved=lambda t, r: "REPORT:\n# B led\n\nThe gap was 41.7 units.").run(
        "Is b above a?", budget=Budget(turns=4, dollars=1.0), brief=_wbrief).report
_wbrief = {"question": "Is b above a?", "thinks": "b is above a.", "saved": _wpass}
_wlong = lambda n: "FIRST LINE\n" + "x = 1  # a line of a cell\n" * (n // 25) + "LAST LINE"
_wk = PersistentKernel(df=_sdf); _wn = Notebook("w")
try:
    _wrun = Session(_wk, _wn, _wllm, data_description="4 rows: part, y", kernel_factory=lambda: PersistentKernel(df=_sdf), saved=_wsaved).run("Is b above a?", budget=Budget(turns=10, dollars=1.0), brief=_wbrief)
    _wnone = _wonce(None, _wbrief)                                                       # a host that opens none
    _wplain = _wonce(_wsaved, {"question": "Is b above a?", "thinks": "b is above a."})    # a brief that names none
    _w50 = _wonce(lambda t, r: _wlong(50_000), _wbrief)
    _w70 = _wonce(lambda t, r: _wlong(70_000), _wbrief)
    _wreps = [_wreport("SHOW SAVED 1", "The earlier analysis found a gap of 41.7 units."), _wreport("NAMES", "The earlier analysis found a gap of 41.7 units."),
              _wreport("SHOW SAVED 57", "The earlier analysis found a gap of 57 units.")]
finally:
    _wk.cleanup()
_wshow = [t.stdout for t in _wrun.turns if t.kind == "show"]
_WHEAD = '--- saved analysis 1: 2026-03-02 "Was B above A in spring?" (another person\'s data) ---\n'
check("SHOW SAVED k: the analyst opens the k-th saved analysis its brief names, as the host gives it - under a line that says which it is, and that it ran on another person's data where it did - one "
      "at a time: of several numbers the first is opened and the next is named. One that is saved no more, and a number the brief does not have, say so; another word after SHOW is told, with SAVED k among the forms. "
      "The view lives one turn, as a SHOW of cells does; the host is asked once for each. Where the host opens none the action says the same as for one saved no more; where the brief names none, SAVED "
      "is no form of SHOW",
      _wshow == [_WHEAD + "QUESTION: Was B above A in spring?\nREPORT:\n# B led\n\nB led A by 3 units [cell 1].\nCELL 1, code:\ngap = b - a\n(one saved analysis at a time: SHOW SAVED 2 opens the next)",
                 '--- saved analysis 2: 2026-04-02 "Synthesis: Two arms" ---\nTITLE: Two arms\nREPORT:\n# Two arms\n\nThe gap is b - a.', "(saved analysis 3 is no longer among the saved analyses)",
                 "(no saved analysis 4; the brief names 3)", "(no saved analysis 0; the brief names 3)",
                 "(SHOW did not understand 'KEPT 1'. SHOW takes cell numbers, or RUN k, SEARCH k, READ k - several numbers allowed - or SAVED k.)"]
      and _wasked == [("7", "8"), ("7", "9"), ("7", "10")] and "SHOWN:\n" + _WHEAD in _wseen[1] and "--- saved analysis 1:" not in _wseen[2] and _wrun.status == "answered"
      and _wnone[0] == "(saved analysis 1 is no longer among the saved analyses)"
      and _wplain[0] == "(SHOW did not understand 'SAVED 1'. SHOW takes cell numbers, or RUN k, SEARCH k, READ k - several numbers allowed.)",
      (_wshow, _wasked, _wseen[1][-600:], _wnone[0], _wplain[0]))
check("SHOW SAVED k and the report: a number that stands in a saved analysis the run opened is history the report may state - it is not held against it as one no cell printed; the same number in a "
      "run that opened none is, and so is a number that stands only in what SHOW said of an analysis it could not open",
      "were not printed by any cell" not in _wreps[0] and "> CHECK: 1 number(s) in this report were not printed by any cell (41.7). Treat them as unverified." in _wreps[1]
      and "> CHECK: 1 number(s) in this report were not printed by any cell (57). Treat them as unverified." in _wreps[2], [r[-200:] for r in _wreps])
from analyst.render import notebook_html as _wnbh
check("SHOW SAVED k in the notebook view: the step says a saved analysis was opened, with the line that says which; a SHOW that opened none keeps the label of a cell re-opened",
      _wnbh(_wrun).count('<span class="nb-out-label">Opened a saved analysis</span><span class="nb-out-peek">--- saved analysis 1: 2026-03-02 "Was B above A in spring?" (another person\'s data) ---</span>') == 1
      and _wnbh(_wrun).count('<span class="nb-out-label">Opened a saved analysis</span>') == 2 and _wnbh(_wrun).count('<span class="nb-out-label">Re-opened a cell</span>') == 4, re.findall(r'<span class="nb-out-label">.*?</span><span class="nb-out-peek">.*?</span>', _wnbh(_wrun)))
from analyst.session import SAVED_VIEW_CHARS as _WCAP
check("SHOW SAVED k: a saved analysis rides whole into the next prompt up to 60,000 characters - its report and the code of some twenty cells, more than a view of cells takes; of a longer one the "
      "middle goes, and the prompt says that part is not in view. The record keeps what the host gave",
      _WCAP == 60_000 and _WHEAD + _wlong(50_000) in _w50[1] and "omitted" not in _w50[1].split("SHOWN:\n")[1].split("\n\nTASK:")[0]
      and _w70[0] == _WHEAD + _wlong(70_000) and _WHEAD + "FIRST LINE\n" in _w70[1] and "LAST LINE\n\nTASK:" in _w70[1] and _wlong(70_000) not in _w70[1]
      and re.search(r"\n\.\.\. \[\d+ characters omitted from the middle for length; that part is not in view\] \.\.\.\n", _w70[1]) is not None
      and len(_w70[1].split("SHOWN:\n")[1].split("\n\nTASK:")[0]) <= _WCAP,
      (len(_w50[1]), len(_w70[1]), _w70[1].split("SHOWN:\n")[1][:200]))
