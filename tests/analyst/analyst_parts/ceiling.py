# ---- a marker line written loosely is the marker it is (0434) ----
from analyst.session import _exact_markers, strip_scaffold as _strip
_cellb = "CELL\n```python\nm = df['x'].mean()\nprint('mean', round(m, 3))\n```"
_exact = "###STEP###\nI take the mean.\n###NOTE###\n" + NOTE + "\n###ACTION###\n" + _cellb
_read = lambda t: (lambda th, nt, ac: (th, nt, ac.verb, ac.arg, ac.more, ac.tool_call))(*parse_turn(t))
_loose = lambda w: [f"###{w}", f"### {w} ###", f"###{w}##", f"####{w}####", f"  ###{w}  ", f"### {w}", f"###{w} #\r"]
_each = [(w, f, _read(_exact.replace(f"###{w}###", f))) for w in ("STEP", "NOTE", "ACTION") for f in _loose(w)]
_all3 = _read("### STEP\nI take the mean.\n###NOTE\n" + NOTE + "\n###ACTION\n" + _cellb)
check("markers: each marker line written loosely - the closing hashes left off, spaces put in, a hash too few or too many - is read as the exact one, the step, the note and the "
      "action the same; so are all three at once, and a report, a SHOW and a reply that opens with ###THINKING",
      _read(_exact)[2:4] == ("cell", "m = df['x'].mean()\nprint('mean', round(m, 3))") and _read(_exact)[0] == "I take the mean." and _read(_exact)[1] == NOTE
      and len(_each) == 21 and all(got == _read(_exact) for _, _, got in _each) and _all3 == _read(_exact)
      and _read("###NOTE###\nn\n###ACTION\nREPORT\n## r\n\nThe mean [cell 1].")[2:4] == ("report", "## r\n\nThe mean [cell 1].")
      and _read("###NOTE###\nn\n### ACTION ###\nSHOW 2")[2:4] == ("show", "2") and _read("###THINKING\nold\n###NOTE###\nn\n###ACTION###\nNAMES")[0] == "old",
      [(w, f) for w, f, got in _each if got != _read(_exact)][:3])
_inside = _read("###STEP###\ns\n###NOTE###\nn\n###ACTION\nCELL\n```python\n### NOTE\n###ACTION\nx = 1\n```")
_rep = _read("###STEP###\ns\n###NOTE###\nn\n###ACTION###\nREPORT\n## r\n\n### NOTE\n\nA line.\n\n###ACTION\n\nAnother.")
_fenced = _read("###STEP###\nThe form is:\n```\n### NOTE\n###ACTION\n```\n###NOTE###\nthe real note\n###ACTION###\nNAMES")
_asis = [_exact, _exact.replace("###ACTION###", "###ACTION### "), "###STEP###\ns ###NOTE### n\n###ACTION###\nNAMES", "", "no markers at all\n### Action\n", _inside and "###ACTION###\nCELL\n```python\n###NOTE\n```",
         "###NOTE###\nn\n###ACTION###\nNAMES\n###ACTION\n### STEP", '<invoke name="SHOW">\n2\n</invoke>']
check("markers: what is not a marker line stays what it was - the word in small letters, in a sentence, with a colon or two hashes, or longer; a line inside a code block; and "
      "anything after the action marker, a comment in the cell or a heading in the report, written as it was; a reply written exactly comes back the same, character for character",
      all(_read("###STEP###\ns\n###NOTE###\nn\n" + f + "\n" + _cellb)[2:4] == ("invalid", "no ###ACTION### block")
          for f in ("### Action", "###action###", "The ###ACTION marker is next", "###ACTION:", "##ACTION", "###ACTIONS", "###ACTION now"))
      and _inside[2:4] == ("cell", "### NOTE\n###ACTION\nx = 1") and _inside[1] == "n"
      and _rep[2:4] == ("report", "## r\n\n### NOTE\n\nA line.\n\n###ACTION\n\nAnother.") and _rep[1] == "n"
      and _fenced[1] == "the real note" and _fenced[2] == "names" and "### NOTE\n###ACTION" in _fenced[0]
      and all(_exact_markers(t) == t for t in _asis), ([t for t in _asis if _exact_markers(t) != t][:1], _inside, _fenced))
check("markers: the Rewriter's reply wrapped in the three sections with a loose marker is unwrapped as with an exact one",
      _strip("###STEP###\nI will rewrite.\n###NOTE###\nx\n###ACTION\nREPORT\n\n# T\nBody") == "# T\nBody"
      and _strip("###STEP\nI will rewrite.\n### NOTE ###\nx\n###ACTION##\nREPORT\n\n# T\nBody") == "# T\nBody" and _strip("# T\nBody\n\n### NOTE\n") == "# T\nBody\n\n### NOTE")
_lm = {"prompts": []}
def _loose_llm(system, user, **hints):
    if system.startswith("You are drawing the figures"): return "NONE", {"cost": 0}
    _lm["prompts"].append(user)
    if len(_lm["prompts"]) == 1:
        return "###STEP###\nI take the mean.\n###NOTE###\n" + NOTE + "\n###ACTION\n" + _cellb, {"cost": 0.01}
    return "###STEP\nIt is done.\n###NOTE\n" + NOTE.replace("none yet", "the mean") + "\n### ACTION ###\nREPORT\n## r\n\nThe mean [cell 1].", {"cost": 0.01}
_klm = PersistentKernel(df=df)
try:
    _rlm = Session(_klm, Notebook("tloose"), _loose_llm, data_description="d").run("q", budget=Budget(turns=6, dollars=1.0, review_every=0))
finally:
    _klm.cleanup()
check("markers: a run whose model leaves the closing hashes off loses no turn - the cell runs at turn 1 and is cell 1, the report is taken at turn 2 with its own note, "
      "and no prompt says a reply had no valid action",
      [(t.kind, t.cell_no) for t in _rlm.turns] == [("cell", 1), ("report", None)] and _rlm.status == "answered" and len(_lm["prompts"]) == 2
      and _rlm.turns[0].thinking == "I take the mean." and _rlm.turns[0].note == NOTE and "the mean" in _rlm.turns[1].note and _rlm.turns[1].thinking == "It is done."
      and not any("no valid action" in u or "no ###ACTION### block" in u for u in _lm["prompts"]) and "--- cell 1 ---" in _lm["prompts"][1],
      ([(t.kind, t.cell_no) for t in _rlm.turns], len(_lm["prompts"])))
# ---- a reply that is one python block and nothing else is the cell (0434) ----
from analyst.session import BARE_CELL_TAKEN
_bcode = "m = df['x'].mean()\nprint('mean', round(m, 3))"
_bare = lambda t: (lambda th, nt, ac: (th, nt, ac.verb, ac.arg, ac.bare))(*parse_turn(t))
check("bare cell: a reply that is one closed python block and nothing else is read as the cell, with no step and no note - tagged python, py or python3 in any case, blank lines around it, "
      "either kind of line ending; a reply with its marker lines is not called bare",
      all(_bare(t) == ("", "", "cell", _bcode, True) for t in ("```python\n" + _bcode + "\n```", "\n\n```py\n" + _bcode + "\n```\n\n", "```Python3  \n" + _bcode + "\n```  ",
                                                             "```python\r\n" + _bcode.replace("\n", "\r\n") + "\r\n```\r\n"))
      and parse_turn(_exact)[2].bare is False and parse_turn("###ACTION\n```python\n" + _bcode + "\n```")[2].bare is False, _bare("```python\n" + _bcode + "\n```"))
_not_bare = ["Here is the code:\n```python\n" + _bcode + "\n```", "```python\n" + _bcode + "\n```\nThat is the mean.", "```python\nx = 1\n```\n\n```python\ny = 2\n```",
             "```python\n" + _bcode, "```\n" + _bcode + "\n```", "```markdown\n## r\n\nThe mean.\n```", "```python\nREPORT\n## r\n\nThe mean [cell 1].\n```", "```python\n\n```",
             "```python\nNAMES\n```", _bcode]
check("bare cell: anything less than the whole reply being that one block stays a reply without an action - text before the block or after it, two blocks, a block left open, one not "
      "said to be python, one that holds an action's word, an empty one, code in no block",
      all(_read(t)[2:4] == ("invalid", "no ###ACTION### block") for t in _not_bare), [t[:40] for t in _not_bare if _read(t)[2:4] != ("invalid", "no ###ACTION### block")])
_bm = {"prompts": []}
_bare_replies = ["```python\n" + _bcode + "\n```",
                 "###STEP###\nI count the rows.\n###NOTE###\n" + NOTE + "\n###ACTION###\nCELL\n```python\nn = len(df)\nprint('rows', n)\n```",
                 "```python\nprint(undefined_name)\n```",
                 "###STEP###\ndone\n###NOTE###\n" + NOTE + "\n###ACTION###\nREPORT\n## r\n\nThe mean [cell 1]."]
def _bare_llm(system, user, **hints):
    if system.startswith("You are drawing the figures"): return "NONE", {"cost": 0}
    _bm["prompts"].append(user)
    return _bare_replies[len(_bm["prompts"]) - 1], {"cost": 0.01}
_kbm = PersistentKernel(df=df)
try:
    _rbm = Session(_kbm, Notebook("tbare"), _bare_llm, data_description="d").run("q", budget=Budget(turns=6, dollars=1.0, review_every=0))
finally:
    _kbm.cleanup()
_bp = _bm["prompts"]
_failed_block = "YOUR LAST CELL FAILED - it was rolled back, nothing it defined persists:\n```python\nprint(undefined_name)\n```\nERROR:\n"
check("bare cell: the cell runs and the turn is not lost; the next prompt shows the cell, says in one sentence that the block was taken and what a reply holds, and asks for the note, "
      "none being written yet - where it said the reply had no valid action; a reply in the format has no such sentence after it",
      [(t.kind, t.cell_no, bool(t.error)) for t in _rbm.turns] == [("cell", 1, False), ("cell", 2, False), ("cell", None, True), ("report", None, False)] and _rbm.status == "answered"
      and len(_bp) == 4 and "--- cell 1 ---\n```python\n" + _bcode in _bp[1] and "\n\n" + BARE_CELL_TAKEN + "\n\nTASK: turn 2;" in _bp[1]
      and "YOUR NOTE (as you last wrote it):\n(none yet - write it this turn)" in _bp[1] and (_rbm.turns[0].thinking, _rbm.turns[0].note) == ("", "")
      and not any("no valid action" in u for u in _bp) and BARE_CELL_TAKEN not in _bp[0] + _bp[2], ([(t.kind, t.cell_no, bool(t.error)) for t in _rbm.turns], _bp[1][-420:]))
check("bare cell: later in a run the note before it is carried on and shown; a bare cell that fails is shown as any failed cell is, the block as it always reads, the sentence after it",
      _rbm.turns[2].note == NOTE and _rbm.turns[2].thinking == "" and "YOUR NOTE (as you last wrote it):\n" + NOTE in _bp[3]
      and _failed_block in _bp[3] and _bp[3].index(_failed_block) < _bp[3].index(BARE_CELL_TAKEN) and _bp[3].split(BARE_CELL_TAKEN, 1)[1].startswith("\n\nTASK: turn 4;")
      and "- turn 3, after cell 2: print(undefined_name)  ->  NameError" in _bp[3], _bp[3][-700:])
# ---- what a failed cell printed before it raised is shown under its error (0435) ----
from analyst.session import PRINTED_BEFORE, FAILED_OUTPUT_CHARS
from analyst.render import _cell_html as _cell_view
from analyst.session import evidence_text as _evidence
from unittest import mock as _mock
_fo_cells = ["t = df.groupby('arm')['x'].mean()\nprint('the table')\nprint(t.round(2).to_string())\nRESULT('groups', len(t))\nprint(t['no such arm'])\nprint('never')",
             "for i in range(400):\n    print('row', i, 'of the long table')\nundefined_name",
             "undefined_name\nprint('never')"]
def _fo_run(name):
    seen = []
    def llm(system, user, **hints):
        if system.startswith("You are drawing the figures"): return "NONE", {"cost": 0}
        seen.append(user)
        k = len(seen) - 1
        if k < len(_fo_cells):
            return "###STEP###\ns\n###NOTE###\n" + NOTE + "\n###ACTION###\nCELL\n```python\n" + _fo_cells[k] + "\n```", {"cost": 0.01}
        return "###STEP###\ndone\n###NOTE###\n" + NOTE + "\n###ACTION###\nREPORT\n## r\n\nNothing was established.", {"cost": 0.01}
    kk = PersistentKernel(df=df)
    try:
        nb = Notebook(name)
        return Session(kk, nb, llm, data_description="d").run("q", budget=Budget(turns=8, dollars=1.0, review_every=0)), seen, nb
    finally:
        kk.cleanup()
_fo, _fp, _fo_nb = _fo_run("tprinted")
_fo_block = "YOUR LAST CELL FAILED - it was rolled back, nothing it defined persists:\n```python\n" + _fo_cells[0] + "\n```\nERROR:\n"
_fo_tail = _fp[1].split(PRINTED_BEFORE + "\n", 1)[1].split("\n\nTASK:", 1)[0] if PRINTED_BEFORE in _fp[1] else ""
check("failed output: the prompt after a cell that printed and then raised shows, under the failed cell's block as it always reads, one labelled line and what the cell had printed up "
      "to the line that raised - not what came after it; the turn keeps the output whole",
      _fo.turns[0].error and _fo.turns[0].cell_no is None and _fo.turns[0].stdout.startswith("the table\n") and "RESULT: groups: " in _fo.turns[0].stdout
      and "never" not in _fo.turns[0].stdout and _fp[1].count(_fo_block) == 1 and 0 <= _fp[1].find(_fo_block) < _fp[1].find("\n\n" + PRINTED_BEFORE + "\n") and "\n\n\n" + PRINTED_BEFORE not in _fp[1]
      and _fo_tail == _fo.turns[0].stdout.rstrip() and "rolled back" in PRINTED_BEFORE and "result" in PRINTED_BEFORE, (_fo.turns[0].stdout[:80], _fp[1][-500:]))
check("failed output: what a rolled-back cell printed is no result - its RESULT line is not among the results so far, the turn holds no record of it, and it is no evidence for a report",
      _fo.turns[0].results == [] and "RESULTS SO FAR" not in _fp[1] and _fp[1].count("RESULT: groups: ") == 1 and _fp[1].find("RESULT: groups: ") > _fp[1].find(PRINTED_BEFORE) >= 0
      and _fo.cells() == [] and "groups" not in "".join(_evidence(c) for c in Notebook.path_cells(_fo_nb, _fo.id)), _fp[1][-300:])
_fo_long = (_fp[2].split(PRINTED_BEFORE + "\n", 1) + [""])[1].split("\n\n", 1)[0]
_left = re.match(r"\.\.\. \[the first ([\d,]+) characters are left out\]\n", _fo_long)
check("failed output: a long output is shown by its end - at most %d characters, from the start of a line, the count of what is left out above it; the turn keeps it whole; "
      "the count of attempts in a row follows as before" % FAILED_OUTPUT_CHARS,
      _left is not None and _fo_long.endswith("row 399 of the long table") and len(_fo_long) - _left.end() <= FAILED_OUTPUT_CHARS
      and _fo_long[_left.end():].startswith("row ") and int(_left.group(1).replace(",", "")) + len(_fo_long) - _left.end() == len(_fo.turns[1].stdout.rstrip())
      and _fo.turns[1].stdout.count("\n") == 400 and _fp[2].split(_fo_long, 1)[1].startswith("\n\n2 attempts in a row have failed."), (_fo_long[:90], len(_fo_long)))
check("failed output: a cell that raised before it printed anything is shown exactly as before - no label, nothing after the error",
      PRINTED_BEFORE not in _fp[3] and _fo.turns[2].stdout == "" and "YOUR LAST CELL FAILED" in _fp[3] and "3 attempts in a row have failed." in _fp[3], _fp[3][-300:])
with _mock.patch.dict(os.environ, {"BAMBOO_FAILED_OUTPUT": "off"}):
    _fo_off, _fp_off, _ = _fo_run("tprintedoff")
check("failed output: with BAMBOO_FAILED_OUTPUT=off the prompts are as they were before - not a word of the output - while the turn still keeps it, for the record",
      not any(PRINTED_BEFORE in u or "RESULT: groups: " in u for u in _fp_off) and _fp_off[1].split(_fo_block, 1)[1].split("\n\nTASK:", 1)[0].rstrip("\n") == _fp[1].split(_fo_block, 1)[1].split("\n\n" + PRINTED_BEFORE, 1)[0]
      and _fo_off.turns[0].stdout == _fo.turns[0].stdout, _fp_off[1][-300:])
_fo_html, _fo_plain = _cell_view(_fo.turns[0], 0), _cell_view(_fo.turns[2], 2)
check("failed output: the Investigation tab shows it under the failed cell's error, whole, as its own fold; a failed cell that printed nothing has the error alone",
      _fo_html.count('<span class="nb-out-label">Error</span>') == 1 and _fo_html.count('<span class="nb-out-label">Printed before the error</span>') == 1
      and _fo_html.find("Printed before the error") > _fo_html.find(">Error<") >= 0 and "RESULT: groups: " in _fo_html and "the table" in _fo_html
      and _fo_html.count('<details class="nb-out nb-out--before">') == 1 and ".nb-out--before .nb-out-label" in open(os.path.join(ROOT, "web_app", "static", "css", "tabs.css")).read()
      and "Printed before the error" not in _fo_plain and ">Error<" in _fo_plain, _fo_html[-400:])
# ---- the failure ceiling: five failed cells in a row force the report ----
LOOP = ["###NOTE###\n" + NOTE + "\n###ACTION###\nCELL\n```python\nundefined_thing + %d\n```" % i for i in range(9)]
seen_loop = {"n": 0, "halt_seen": False, "prompts": []}
def loop_llm(system, user, **hints):
    seen_loop["prompts"].append(user)
    if system.startswith("You are drawing the figures"): return "NONE", {"cost": 0}
    if "STOP:" in user and "have failed or were not run, and the analysis could not get past this." in user:
        seen_loop["halt_seen"] = True
        return "###NOTE###\n" + NOTE + "\n###ACTION###\nREPORT\n## Answer\nCould not get past the error; nothing established.\n", {"cost": 0.01}
    i = seen_loop["n"]; seen_loop["n"] += 1
    return LOOP[min(i, len(LOOP) - 1)], {"cost": 0.01}
k4 = PersistentKernel(df=df); nb4 = Notebook("t4"); ev4 = []
try:
    r4 = Session(k4, nb4, loop_llm, data_description="d", emit=ev4.append).run("q", budget=Budget(turns=15, dollars=1.0))
finally:
    k4.cleanup()
fails_in_row = sum(1 for t in r4.turns if t.kind == "cell" and t.error)
check("ceiling: after five consecutive failed cells the session stops trying and forces the report (not fifteen attempts)",
      fails_in_row == 5 and seen_loop["halt_seen"] and r4.status == "answered" and "Could not get past" in r4.report, (fails_in_row, seen_loop["halt_seen"], r4.status))
_t4 = [(e["type"], e.get("turn")) for e in ev4 if e["type"] in ("turn_start", "turn_end")]
check("ceiling: the forced report is a turn with a card - turn_start then turn_end, both numbered after the last attempt (2026-10-08)",
      ("turn_start", 6) in _t4 and ("turn_end", 6) in _t4 and _t4.index(("turn_start", 6)) < _t4.index(("turn_end", 6)), _t4)

# the budget exhausted without a report (2026-10-08): the forced call has a card too - a turn_start before the stream,
# numbered as its turn_end is - and a reply shaped like the report but without the marker lines, before the report turn,
# is told what was missing
ex_prompts, ex_events = [], []
def exhausted_llm(system, user, **h):
    if system.startswith("You are drawing the figures"): return "NONE", {"cost": 0}
    ex_prompts.append(user)
    if len(ex_prompts) in (1, 3):
        return "###NOTE###\n" + NOTE + "\n###ACTION###\nCELL\n```python\nprint('RESULT: x, 5 units: +1 (95% CI 0 to 2), up')\n```", {"cost": 0.001}
    if len(ex_prompts) == 2:   # the report written without the scaffold: a lead paragraph, a bare REPORT line, headings
        return "The data do not identify a stable correction.\n\nREPORT\n\n# Title\n\n## Summary\nNothing [cell 1].", {"cost": 0.001}
    return "## Summary\n\nTaken whole at the forced call [cell 1].", {"cost": 0.001}
kex = PersistentKernel(df=df); nbex = Notebook("tex")
try:
    rex = Session(kex, nbex, exhausted_llm, data_description="d", emit=ex_events.append).run("q", budget=Budget(turns=3, dollars=1.0, review_every=0))
finally:
    kex.cleanup()
_tex = [(e["type"], e.get("turn"), e.get("kind")) for e in ex_events if e["type"] in ("turn_start", "turn_end")]
check("a report-shaped reply with no ###ACTION### block loses the turn and is told so precisely - not 'no valid action'",
      "Your last reply read like the report but had no ###ACTION### block, so it was not taken as one; nothing ran. A report is: ###ACTION### on its own line, REPORT on the next, then the report." in ex_prompts[2]
      and "no valid action" not in ex_prompts[2] and rex.turns[1].kind == "error", (ex_prompts[2][-400:], [t.kind for t in rex.turns]))
check("the budget exhausted: the forced report call is turn 4 of 3 with a turn_start before its turn_end, and its text is the report",
      ("turn_start", 4, None) in _tex and ("turn_end", 4, "report") in _tex and _tex.index(("turn_start", 4, None)) < _tex.index(("turn_end", 4, "report"))
      and len(ex_prompts) == 4 and "Write REPORT now." in ex_prompts[3] and rex.report.startswith("## Summary") and rex.status == "answered", (_tex, rex.report[:80]))
# on the report turn itself (2026-10-18, a Sonnet 5.5 run wrote the report there without its marker lines and the forced
# call had it written again): a reply shaped like the report is the report, from its first heading; a reply cut at the
# length limit is not, and the forced call asks for it
def _report_turn_run(cut, name):
    prompts = []
    def llm(system, user, **h):
        if system.startswith("You are drawing the figures"): return "NONE", {"cost": 0}
        prompts.append(user)
        if len(prompts) == 1:
            return "###NOTE###\n" + NOTE + "\n###ACTION###\nCELL\n```python\nprint('RESULT: x, 5 units: +1 (95% CI 0 to 2), up')\n```", {"cost": 0.001}
        if len(prompts) == 2:
            return ("###STEP###\nThe budget is spent; this turn writes the report.\n###NOTE###\n" + NOTE + "\n\n# Title\n\n## Summary\nUp by 1 [cell 1].",
                    {"cost": 0.001, "truncated": cut})
        return "###NOTE###\n" + NOTE + "\n###ACTION###\nREPORT\n## Summary\n\nFrom the forced call [cell 1].", {"cost": 0.001}
    kk = PersistentKernel(df=df)
    try:
        rr = Session(kk, Notebook(name), llm, data_description="d").run("q", budget=Budget(turns=2, dollars=1.0, review_every=0))
    finally:
        kk.cleanup()
    return rr, prompts
_rt, _rt_p = _report_turn_run(False, "trt")
_rc, _rc_p = _report_turn_run(True, "trc")
check("the report turn: a reply shaped like the report without its marker lines is the report, from its first heading - no second call; cut at the length limit it is not, and the forced call writes it",
      len(_rt_p) == 2 and _rt.status == "answered" and _rt.report.startswith("# Title\n\n## Summary\nUp by 1 [cell 1].") and "###" not in _rt.report.split("> ")[0]
      and [t.kind for t in _rt.turns][:2] == ["cell", "report"]
      and len(_rc_p) == 3 and _rc.report.startswith("## Summary\n\nFrom the forced call"), (len(_rt_p), _rt.report[:120], len(_rc_p), _rc.report[:80]))
_chat = parse_turn("I think the next step should be a within-athlete fit, let me set that up.")
check("a chatty reply with no headings, citations or fence is not report-shaped: it still reads 'no valid action'",
      _chat[2].verb == "invalid" and not __import__("analyst.session", fromlist=["_reads_like_report"])._reads_like_report("I think the next step should be a within-athlete fit."))

# an action written as a tool call, in the model's own markup, with no marker lines (2026-10-18: Sonnet 5.5 began three
# turns of a Deep run so and stopped; there are no tools): read from the call on as the action block
from analyst.session import TOOL_CALL_TAKEN
_tc1 = parse_turn('\n<invoke name="SHOW">\n2\n</invoke>\n</invoke>')
_tc2 = parse_turn('\n<invoke name="x">\n</invoke>\n```python\nprint(1)\n```')
_tc3 = parse_turn('<invoke name="cell_placeholder">\n</invoke>\n```python\na = 1\n```\n\nWait - that was a tool call. Let me redo it.\n\n###STEP###\n...')
_tc4 = parse_turn('<function_calls>\n<invoke name="search">\n<parameter name="query">median split</parameter>\n</invoke>\n</function_calls>')
_tc5 = parse_turn('<invoke name="x">\n</invoke>\n```python\nprint(1)\n')
_tc6 = parse_turn('<invoke name="x">\n</invoke>\nI will look at the table next.')
_tc7 = parse_turn('\n<invoke name="cell">\n</invoke>\n```\n\nThe turn itself.\n\n###STEP###\ns\n###NOTE###\nn\n###ACTION###\n```python\nprint(2)\n```')
check("parse_turn: an action written as a tool call with no marker lines is read from the call on - a call named for an action is that action (SHOW 2), any other gives way to the block after it, parameters and wrappers go; an unclosed block or no action is lost as before; with the marker lines present they rule",
      (_tc1[2].verb, _tc1[2].arg, _tc1[2].tool_call, _tc1[0], _tc1[1]) == ("show", "2", True, "", "")
      and (_tc2[2].verb, _tc2[2].arg, _tc2[2].tool_call) == ("cell", "print(1)", True)
      and (_tc3[2].verb, _tc3[2].arg, _tc3[2].more) == ("cell", "a = 1", ())
      and (_tc4[2].verb, _tc4[2].arg) == ("search", "median split")
      and (_tc5[2].verb, _tc5[2].arg) == (_tc6[2].verb, _tc6[2].arg) == ("invalid", "no ###ACTION### block")
      and (_tc7[2].verb, _tc7[2].arg, _tc7[2].tool_call, _tc7[1]) == ("cell", "print(2)", False, "n"),
      [_tc1, _tc2[2], _tc3[2], _tc4[2], _tc5[2], _tc6[2], _tc7])
def _tool_call_run():
    prompts = []
    def llm(system, user, **h):
        if system.startswith("You are drawing the figures"): return "NONE", {"cost": 0}
        prompts.append((system, user))
        if len(prompts) == 1:
            return "\n<invoke name=\"x\">\n</invoke>\n```python\nprint('RESULT: x, 5 units: +1 (95% CI 0 to 2), up')\n```", {"cost": 0.001}
        return "###NOTE###\n" + NOTE + "\n###ACTION###\nREPORT\n## Summary\n\nUp by 1 [cell 1].", {"cost": 0.001}
    kk = PersistentKernel(df=df)
    try:
        rr = Session(kk, Notebook("ttc"), llm, data_description="d").run("q", budget=Budget(turns=3, dollars=1.0, review_every=0))
    finally:
        kk.cleanup()
    return rr, prompts
_trc, _trc_p = _tool_call_run()
check("a run: the cell written as a tool call runs as cell 1, and the next prompt says so without naming any markup; the contract says there are no tools where it sets the reply's form, and carries no markup either",
      [t.kind for t in _trc.turns][:2] == ["cell", "report"] and _trc.turns[0].cell_no == 1 and _trc.status == "answered"
      and TOOL_CALL_TAKEN in _trc_p[1][1] and not re.search(r"</?(invoke|parameter|function_calls)\b", _trc_p[1][1] + TOOL_CALL_TAKEN + contract(False, 8))
      and "## Format\n\nThere are no tools: every reply is plain text with these three sections" in _trc_p[0][0],
      ([t.kind for t in _trc.turns], _trc_p[1][1][-300:]))
# the fallback completed (2026-10-18, the next Sonnet 5.5 run): code passed as the call's argument, a call before marker lines
# filled with filler, and a stray tag line inside a cell followed by a corrected copy
_tc8 = parse_turn('\n<invoke name="python">\n<parameter name="code">\nx = 1\n# the total\nprint(x)\n</parameter>\n</invoke>\n')
_tc9 = parse_turn('\n<invoke name="python">\n```python\nprint(3)\n```\n###STEP###\nplaceholder\n###NOTE###\nplaceholder\n###ACTION###\nplaceholder')
_tc10 = parse_turn("###STEP###\ns\n###NOTE###\nn\n###ACTION###\n```python\na = 1\nprint(a)\n</code>\n```\n\nThe block above has a stray tag; the corrected one:\n\n```python\na = 1\nprint(a)\n```")
_tc11 = parse_turn("###NOTE###\nn\n###ACTION###\n```python\ns = '''\n</code>\n'''\nprint(s)\n```")
_tc12 = parse_turn("###NOTE###\nn\n###ACTION###\n```python\nprint(1\n</code>\n```")
_tc13 = parse_turn('<invoke name="x">\n<parameter name="text">I will look at the table next.</parameter>\n</invoke>')
check("parse_turn: code passed as a call's argument is the cell; a call before marker lines filled with filler gives its cell, the filler no note; a cell broken only by a stray tag line runs without it (its corrected copy the same action); a tag line in code that compiles stays, and one in code broken anyway is left; prose in a call is no action",
      (_tc8[2].verb, _tc8[2].arg, _tc8[2].tool_call) == ("cell", "x = 1\n# the total\nprint(x)", True)
      and (_tc9[2].verb, _tc9[2].arg, _tc9[2].tool_call, _tc9[1]) == ("cell", "print(3)", True, "")
      and (_tc10[2].verb, _tc10[2].arg, _tc10[2].more, _tc10[2].tool_call) == ("cell", "a = 1\nprint(a)", (), False)
      and _tc11[2].arg == "s = '''\n</code>\n'''\nprint(s)" and _tc12[2].arg == "print(1\n</code>" and _tc13[2].verb == "invalid",
      [_tc8[2], _tc9, _tc10[2], _tc11[2], _tc12[2], _tc13[2]])

# REPORT with nothing under it (2026-10-11, from a deepseek-v4.1-flash run log: "this turn = REPORT", the word written and the
# reply ended; the empty text went through as the answer and the reader saw the figures section alone): not a report - the
# turn is told what a report is, and the next reply's report is taken whole
from analyst.session import REPORT_EMPTY
_er = parse_turn("###STEP###\nThe analysis is complete; I will now write the report.\n###NOTE###\n- Plan: this turn = REPORT\n###ACTION###\nREPORT")
check("parse_turn: REPORT with nothing under it is not a report - an invalid action naming the reason; the text on the REPORT line counts as the report's first line",
      _er[2].verb == "invalid" and _er[2].arg == REPORT_EMPTY and parse_turn("###NOTE###\nn\n###ACTION###\nREPORT The answer [cell 1].\n\nMore.")[2].arg == "The answer [cell 1].\n\nMore."
      and parse_turn("###NOTE###\nn\n###ACTION###\nREPORT\n\n## Answer\n\nx")[2].arg == "## Answer\n\nx", (_er[2], _er[1]))
em_prompts = []
def empty_report_llm(system, user, **h):
    if system.startswith("You are drawing the figures"): return "NONE", {"cost": 0}
    em_prompts.append(user)
    if len(em_prompts) == 1:
        return "###NOTE###\n" + NOTE + "\n###ACTION###\nCELL\n```python\nprint('RESULT: x, 5 units: +1 (95% CI 0 to 2), up')\n```", {"cost": 0.001}
    if len(em_prompts) == 2:
        return "###STEP###\nThe analysis is complete; I will now write the report.\n###NOTE###\n" + NOTE + "\n###ACTION###\nREPORT", {"cost": 0.001}
    return "###NOTE###\n" + NOTE + "\n###ACTION###\nREPORT\n## Answer\n\nThe answer is +1 [cell 1].", {"cost": 0.001}
kem = PersistentKernel(df=df); nbem = Notebook("tem")
try:
    rem = Session(kem, nbem, empty_report_llm, data_description="d").run("q", budget=Budget(turns=6, dollars=1.0))
finally:
    kem.cleanup()
check("the loop: an empty REPORT loses its turn and is told the report is the text under REPORT, in the same reply; the next reply's report is the answer, whole",
      rem.turns[1].kind == "error" and "Your last reply ended at REPORT with no report under it" in em_prompts[2] and "no valid action" not in em_prompts[2]
      and rem.report.startswith("## Answer\n\nThe answer is +1 [cell 1].") and rem.status == "answered" and len(em_prompts) == 3, (em_prompts[2][-300:], rem.report[:100]))

# ---- the Data tab's page function ----
import _stubs  # noqa: F401  (the package import pulls the provider SDKs and plotly, which a sandbox may lack)
from bambooai.utils import page_frame
import pandas as pd, numpy as np
pf = pd.DataFrame({"id": [f"s{i:03d}" for i in range(120)], "v": np.arange(120, dtype=float), "cat": pd.Categorical(["a", "b"] * 60),
                   "when": pd.date_range("2025-01-01", periods=120, freq="h"), "flag": [True, False] * 60})
pf.loc[5, "v"] = np.nan
pg = page_frame(pf, 50, 50)
check("page_frame: a page of 50 at offset 50, the total, columns and dtypes, JSON-safe values (NaN -> None, Timestamp -> text)",
      pg["total"] == 120 and len(pg["rows"]) == 50 and pg["rows"][0][0] == "s050" and pg["columns"] == ["id", "v", "cat", "when", "flag"]
      and pg["dtypes"][3].startswith("datetime") and isinstance(pg["rows"][0][3], str) and page_frame(pf, 5, 1)["rows"][0][1] is None)
last = page_frame(pf, 119, 50); srt = page_frame(pf, 0, 3, order_by="v", ascending=False)
check("page_frame: the last row is reachable; sorting is server-side on the whole frame; a bad column is ignored",
      len(last["rows"]) == 1 and last["rows"][0][0] == "s119" and srt["rows"][0][1] == 119.0 and page_frame(pf, 0, 2, order_by="nope")["order_by"] is None)
check("page_frame: the executor's copy is byte-identical to the app's",
      (lambda a, b: a[a.index('def page_frame('):a.index("# ---- the Data tab's grid for auxiliary files")].strip() == b[b.index('def page_frame('):b.index("_AUX_FRAMES = {}")].strip())(
          open(os.path.join(ROOT, 'bambooai', 'utils.py'), 'rb').read().decode('utf-8').replace('\r\n', '\n'),
          open(os.path.join(ROOT, 'containers', 'executor', 'code_executor_api.py'), 'rb').read().decode('utf-8').replace('\r\n', '\n')))
