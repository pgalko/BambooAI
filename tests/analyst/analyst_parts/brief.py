# ---- the brief (2.8, docs/ARCHITECT_DESIGN.md §2.2, §2.5): what the person agreed before a run is handed to the analyst, kept
# ---- with the run, shown under the question every turn, and read back from the report; without one nothing changes
from analyst import brief as briefs
from analyst.session import REWRITE_BRIEF, BRIEF_UNANSWERED, BRIEF_AGAINST, BRIEF_MISFIT, CONTRACT_BRIEF
from analyst.notebook import has_data
_cb = contract(False, 0, brief=True)
check("brief: without one the contract and the reviewer's prompt are what they were; with one the contract gains The brief between How you work and Results and the two report parts between the answer and its conditions, and the reviewer the brief among what it receives; no placeholder is left in any variant",
      contract(False, 0) == CONTRACT and "brief" not in CONTRACT.lower() and reviewer_text(False) == REVIEWER and "BRIEF" not in REVIEWER
      and _cb.replace("\n" + CONTRACT_BRIEF, "", 1).replace(BRIEF_AGAINST + BRIEF_MISFIT, "", 1) == CONTRACT
      and _cb.index("## How you work") < _cb.index("## The brief") < _cb.index("## Results")
      and _cb.index("- the answer: the estimate") < _cb.index("- against the brief, under the heading `## Against the brief`") < _cb.index("- what did not fit, under the heading `## Did not fit`") < _cb.index("- the conditions it depends on")
      and "- the person's question, verbatim\n- BRIEF: what the person fixed" in reviewer_text(False, brief=True)
      and not any("{" + p in t for p in ("BRIEF", "REVIEWS", "DOCUMENTS", "READ_ROW", "WORDS", "LENSES") for t in (_cb, contract(True, 8, context=True, brief=True), reviewer_text(True, brief=True))))
check("brief, 0307: a brief that gives nothing to hold the result against asks for no part Against the brief - the contract then has what did not fit and not that part; held() says which: what the person expects, what would change their mind, "
      "a check of theirs - or data, whose three standing checks are lines of the part; no brief is never held",
      contract(False, 0, brief=True, held=False) == _cb.replace(BRIEF_AGAINST, "", 1) != _cb and BRIEF_MISFIT in contract(False, 0, brief=True, held=False) and contract(False, 0, held=False) == CONTRACT
      and [briefs.held(b, d) for b, d in (({"decision": "d"}, False), ({"decision": "d"}, True), ({"expects": "e"}, False), ({"would_change": "w"}, False), ({"also_check": [{"text": "c"}]}, False),
                                           ({"thinks": "t", "fixed": {"measure": "m"}, "rests_on": [{"text": "r"}]}, False), ({}, True), (None, True))]
      == [False, True, True, True, True, False, False, False] and briefs.held({"decision": "d"}) is True)
check("has_data: a run has data unless its record says nothing is loaded - no frame and no file beside one; a record that does not say, or none, is taken to have",
      [has_data(d) for d in ({"source": "none", "aux": []}, {"source": "none"}, {"source": "none", "aux": ["notes.csv"]}, {"source": "file"}, {"source": ""}, {}, None)] == [False, False, True, True, True, True, True])
check("brief: the report's part names its verdict words - met, not met, cannot tell; seen, not seen, cannot tell - and a check that could not be made is written with the same words (the page marks the line)",
      all(w in " ".join(BRIEF_AGAINST.split()) for w in ("a line `Expected:` with `met`, `not met` or `cannot tell` and the number that says so", "a line `Would change their mind:` with `seen`, `not seen` or `cannot tell`",
                                                       "then one line for each Also check line, with what it showed - or `cannot tell` and why.")))
check("brief: the contract's section says the six things the analyst does with it - the decision is what the answer is for, what is fixed is what is computed, what it rests on is a frame and not evidence, every Also check line is tested, a line under Saved analyses is an earlier analysis the person chose to build on (0380) - its method and settings are reused where the question does not say otherwise, SHOW SAVED opens it in the next prompt, and its numbers are history, not checked again unless the question asks - and where the data cannot give what is fixed it asks",
      all(s in CONTRACT_BRIEF for s in ("What the answer is for: the report's opening paragraph says what the result means for it", "What is fixed before the run - the comparison, the measure, the period - is what you compute", "A part the brief\n  does not fix is yours to choose",
                                        "is the person's frame, not evidence", "Every line under Also check is tested", "put nothing else in its place: ASK, saying what is missing and what the data would\n  allow",
                                        "A line under Saved analyses is an earlier analysis the person chose to build on, with passages from it. Reuse\n  its method and settings where the question does not say otherwise. `SHOW SAVED <k>` opens it in your next\n"
                                        "  prompt: its report and the code of its cells - write the code anew, its names are not in your kernel. Its\n  numbers are history about the data it ran on - another person's where the line says so - and no result of this\n"
                                        "  run: do not re-check them unless the question asks.")))
_b_in = {"version": 3, "question": " Did  it work? ", "decision": "repeat it or not", "thinks": "it worked",
         "rests_on": ["the two were measured the same way", {"text": "the first was larger", "source": "data", "mark": "does not hold", "note": "41 against 44"},
                      {"text": "nothing else changed", "source": "nobody", "mark": "maybe"}, {"text": "  "}, {"text": "an earlier finding", "source": "result"}, {"text": "the logs are whole", "mark": "cannot be checked"}],
         "expects": "up by about 6.5 percent", "would_change": "no change in the second half",
         "also_check": [{"text": "the season", "shows": "the same change in both"}, "a new device", {"shows": "no text"}],
         "fixed": {"comparison": "after against before", "measure": "", "junk": "x"},
         "saved": [{"when": "March", "question": "an earlier question", "passage": "it was 3.1", "data": "the spring file", "odd": 1, "accepted": True}, {"data": "only data"}],
         "set_aside": ["a change of place", "", None], "unknown": {"a": 1}}
_b = briefs.normalise(_b_in)
check("brief.normalise: the parts with content in a known shape - text on one line, a bare string a line of the person's, an unknown source the person's and an unknown mark none, empty lines and unknown keys dropped, the version and the question kept",
      _b == {"decision": "repeat it or not", "thinks": "it worked", "expects": "up by about 6.5 percent", "would_change": "no change in the second half",
             "rests_on": [{"text": "the two were measured the same way", "source": "person", "mark": ""}, {"text": "the first was larger", "source": "data", "mark": "does not hold", "note": "41 against 44"},
                          {"text": "nothing else changed", "source": "person", "mark": ""}, {"text": "an earlier finding", "source": "result", "mark": ""}, {"text": "the logs are whole", "source": "person", "mark": "cannot be checked"}],
             "also_check": [{"text": "the season", "shows": "the same change in both"}, {"text": "a new device"}], "fixed": {"comparison": "after against before"},
             "saved": [{"when": "March", "question": "an earlier question", "passage": "it was 3.1", "data": "the spring file", "accepted": True}], "set_aside": ["a change of place"], "version": 3,
             "question": "Did it work?"}, _b)
_big = briefs.normalise({"rests_on": [f"line {i}" for i in range(20)], "also_check": [f"other {i}" for i in range(20)], "decision": "x" * 2000, "version": True})
check("brief.normalise: bounded - a line at most 600 characters, six lines to rest on and four to check also; a version that is no count is 1; nothing that frames the question is no brief (a bare question, an empty dict, a string)",
      len(_big["decision"]) == 600 and len(_big["rests_on"]) == 6 and len(_big["also_check"]) == 4 and _big["version"] == 1
      and briefs.normalise({"question": "only a question"}) == {} and briefs.normalise({}) == {} and briefs.normalise("a string") == {} and briefs.normalise({"fixed": {"junk": 1}, "rests_on": [" "]}) == {}, _big)
_long_q = "Did  it work?\n   What I saw:\t3 of 4.\n" + "x" * 700
check("brief: the question is the person's words, not a line of the brief - its lines kept, runs of spaces folded, bounded at 4,000 characters; so a brief's versions hold it whole (0296: cut at 600, a change to any part cut the run's question)",
      briefs.normalise({"decision": "d", "question": _long_q})["question"] == "Did it work?\nWhat I saw: 3 of 4.\n" + "x" * 700
      and briefs.working({"question": _long_q}) == {"question": "Did it work?\nWhat I saw: 3 of 4.\n" + "x" * 700}
      and len(briefs.normalise({"decision": "d", "question": "y" * 5000})["question"]) == briefs.QUESTION_CHARS == 4000
      and briefs.version({}, {"question": _long_q})["versions"][0]["brief"]["question"].count("\n") == 2 and "question" not in briefs.normalise({"decision": "d", "question": 7}))
# the thread record has one writer at a time (0296): a brief is changed by a request while a chain of its thread runs
import threading as _thr
_cs = NotebookStore(tempfile.mkdtemp()); _cn = Notebook("tc"); _cr = _cn.new_run("q"); _cr.report = "x" * 400000
_cerr = []
def _csave():
    try:
        for _ in range(25): _cs.save(_cn)
    except Exception as exc:                                  # noqa: BLE001
        _cerr.append(repr(exc))
_cts = [_thr.Thread(target=_csave) for _ in range(8)]
for _t in _cts: _t.start()
for _t in _cts: _t.join()
check("the thread record has one writer at a time: saves from several threads at once leave the file whole, and none fails",
      not _cerr and _cs.load("tc").runs[_cr.id].report == _cr.report, _cerr[:2])
_SAVED_HEAD = "Saved analyses the person chose to build on (reuse their method and settings; their numbers are history, not results of this run):"      # as the analyst reads it (0380)
_block = briefs.render(_b)
check("brief.render: the BRIEF block as the analyst reads it - every part that holds something on its line, each line it rests on with what it is worth (checked and what the check found, cannot be checked, an earlier result as a claim to test, the person's word), "
      "the three standing checks after the person's, of what is fixed the parts the person fixed and no other, the saved analyses under what they are there for - to build on: their method and settings reused, their numbers history (0380: under 'claims to test' the analyst spent its turns checking them again) -, what was set aside",
      _block == ("BRIEF (agreed with the person before this run):\n"
                 "What the answer is for: repeat it or not\n"
                 "What the person thinks: it worked\n"
                 "What it rests on:\n"
                 "- the two were measured the same way [the person's word, not checked]\n"
                 "- the first was larger [checked against the data: does not hold - 41 against 44]\n"
                 "- nothing else changed [the person's word, not checked]\n"
                 "- an earlier finding [from an earlier result: a claim to test]\n"
                 "- the logs are whole [cannot be checked]\n"
                 "What they expect to see: up by about 6.5 percent\n"
                 "What would change their mind: no change in the second half\n"
                 "Also check:\n"
                 "- the season: it would show the same change in both\n"
                 "- a new device\n"
                 "- chance [always]\n"
                 "- measurement error [always]\n"
                 "- how the cases compared came to be chosen [always]\n"
                 "Fixed before the run:\n"
                 "- comparison: after against before\n"
                 + _SAVED_HEAD + "\n"
                 "1. March \"an earlier question\" (the spring file): \"it was 3.1\"\n"
                 "Set aside (considered and dropped): a change of place"), _block)
_thin = briefs.render(briefs.normalise({"fixed": {"period": "the last year"}}))
check("brief.render, 0307: a part the person did not state is not there - no line says 'not said' or 'left to you' (a live run's analyst read five such lines under a brief of two); the three standing checks are listed "
      "for a run on data and for no other; no brief renders nothing",
      _thin == ("BRIEF (agreed with the person before this run):\nAlso check:\n- chance [always]\n- measurement error [always]\n- how the cases compared came to be chosen [always]\n"
                "Fixed before the run:\n- period: the last year") and briefs.render({}) == "" and briefs.render({}, data=False) == ""
      and briefs.render(briefs.normalise({"fixed": {"period": "the last year"}}), data=False) == "BRIEF (agreed with the person before this run):\nFixed before the run:\n- period: the last year"
      and briefs.render(briefs.normalise({"decision": "to see it", "thinks": "it holds", "also_check": ["the season"]}), data=False)
      == "BRIEF (agreed with the person before this run):\nWhat the answer is for: to see it\nWhat the person thinks: it holds\nAlso check:\n- the season"
      and briefs.render(_b, data=False) == _block.replace("- chance [always]\n- measurement error [always]\n- how the cases compared came to be chosen [always]\n", "")
      and not any(w in briefs.render(b, data=d) for w in ("not said", "left to you") for b in (_b, briefs.normalise({"decision": "d"})) for d in (True, False)), _thin)
check("brief.render, as a record keeps it: the parts that hold something, a line each - no heading, none of the checks every run on data makes, with data or without",
      briefs.render(_b, record=True) == _block.split("\n", 1)[1].replace("- chance [always]\n- measurement error [always]\n- how the cases compared came to be chosen [always]\n", "") == briefs.render(_b, record=True, data=False)
      and briefs.render(briefs.normalise({"fixed": {"period": "the last year"}}), record=True) == "Fixed before the run:\n- period: the last year"
      and briefs.render(briefs.normalise({"expects": "a rise", "also_check": ["the season"]}), record=True) == "What they expect to see: a rise\nAlso check:\n- the season"
      and briefs.render(briefs.normalise({"thinks": "it worked"}), record=True) == "What the person thinks: it worked" and briefs.render({}, record=True) == "",
      briefs.render(_b, record=True))
_rep = ("# Title\n\n## Answer\nx\n\n## Against the brief\n- **Expected:** not met - the rise was 1.2 percent [cell 3].\n- Would change their mind: seen - no rise in the second half.\n"
        "- The season: the same change in both [cell 4].\n* Chance: the interval includes zero.\n\n## Did not fit\n- The smaller one came first [cell 4].\n1. A second thing.\n\n## Limitations\ny\n\n> CHECK: something")
_o = briefs.outcome(_rep)
check("brief.outcome: what the report says against the brief - the verdict on what was expected ('not met' is not read as 'met'), on what would change the person's mind, the other lines as the checks, what did not fit; each part ends at the next heading",
      _o == {"stated": True, "expected": "not met", "would_change": "seen", "checks": ["The season: the same change in both [cell 4].", "Chance: the interval includes zero."],
             "did_not_fit": ["The smaller one came first [cell 4].", "A second thing."]}, _o)
check("brief.outcome: the verdict words each read - met, cannot tell; not seen; a part that says Nothing holds nothing; a report without the part has not stated it, one whose part gives no verdict has - with the verdict empty; a CHECK line under the part is not one of its lines",
      briefs.outcome("## Against the brief\nExpected: met, as said\nWould change their mind: not seen\n## Did not fit\nNothing.\n") == {"stated": True, "expected": "met", "would_change": "not seen", "checks": [], "did_not_fit": []}
      and briefs.outcome("### against the brief:\n- Expectation - cannot tell: no data for it\n")["expected"] == "cannot tell"
      and briefs.outcome("# t\n\n## Answer\nmet\n")["stated"] is False
      and briefs.outcome("## Against the brief\n- The season: nothing.\n") == {"stated": True, "expected": "", "would_change": "", "checks": ["The season: nothing."], "did_not_fit": []}
      and briefs.outcome("## Did not fit\n- One thing.\n\n> CHECK: 1 number(s) in this report were not printed by any cell (7.7).")["did_not_fit"] == ["One thing."])
# a scripted run under the brief, over a real kernel
_bdf = pd.DataFrame({"part": np.repeat(["before", "after"], 30), "y": np.r_[np.full(30, 100.0), np.full(30, 101.2)]})
_bseen = {"system": [], "user": [], "rewrite": []}
def _bact(a): return "###STEP###\ns.\n###NOTE###\n" + NOTE5 + "\n###ACTION###\n" + a
_BREPORT = ("REPORT\n# After was 1.2 percent higher than before\n\nA small rise.\n\n## Answer\nAfter was 1.2 percent higher [cell 1].\n\n## Against the brief\n- Expected: not met - 1.2 percent, not about 6.5 percent [cell 1].\n"
            "- Would change their mind: cannot tell.\n- The season: not separable here, and 77.7 is invented.\n- Chance: none, the values are constant [cell 1].\n\n## Did not fit\n- The first was larger and the rise still came [cell 1].\n\n## Limitations\nSixty rows.")
def _brief_llm(script):
    state = {"i": 0}
    def llm(system, user, **h):
        if user.startswith("Rewrite the technical report"):
            _bseen["rewrite"].append(user); return "# After was 1.2 percent higher than before\n\nplain", {"cost": 0}
        if system.startswith("You are drawing the figures"): return "NONE", {"cost": 0}
        _bseen["system"].append(system); _bseen["user"].append(user)
        t = script[min(state["i"], len(script) - 1)]; state["i"] += 1
        return t, {"cost": 0.001}
    return llm
_CELL = _bact("```python\nm = df.groupby('part')['y'].mean()\npct = round(100 * (m['after'] / m['before'] - 1), 1)\nRESULT('y, after vs before, 30 rows each', pct, pct, pct, 'percent', 'after higher')\n```")
kb = PersistentKernel(df=_bdf); store_b = NotebookStore(tempfile.mkdtemp()); nb_b = Notebook("tb")
try:
    sb = Session(kb, nb_b, _brief_llm([_CELL, _bact(_BREPORT)]), store=store_b, data_description="60 rows: part, y", kernel_factory=lambda: PersistentKernel(df=_bdf))
    rb = sb.run("Did it work?", budget=Budget(turns=6, dollars=1.0), brief=_b_in)
finally:
    kb.cleanup()
check("brief in a run: every turn's prompt carries the BRIEF block under the question, and the contract of the run has The brief and the two report parts",
      rb.status == "answered" and len(_bseen["user"]) == 2 and all(("QUESTION:\nDid it work?\n\n" + _block + "\n\nYOUR NOTE") in u for u in _bseen["user"]) and all(sy == _cb for sy in _bseen["system"]),
      (rb.status, _bseen["user"][0][:600]))
check("brief in a run: the run keeps the brief as it was handed over and what the report says against it; a number the brief states is the person's own, so the report may repeat it, and an invented one is still said",
      rb.brief == _b and rb.brief_outcome == {"stated": True, "expected": "not met", "would_change": "cannot tell",
                                               "checks": ["The season: not separable here, and 77.7 is invented.", "Chance: none, the values are constant [cell 1]."],
                                               "did_not_fit": ["The first was larger and the rise still came [cell 1]."]}
      and "> CHECK: 1 number(s) in this report were not printed by any cell (77.7). Treat them as unverified." in rb.report and BRIEF_UNANSWERED not in rb.report, (rb.brief_outcome, rb.report[-300:]))
_rewrite(sb.llm, rb, _contract_of(rb, False, False))
check("brief in a run: the plain-language version, when asked for, is asked to keep the two parts under their headings; the record on disk holds the brief and its outcome",
      _contract_of(rb, False, False) == sb.system == _cb and len(_bseen["rewrite"]) == 1 and _bseen["rewrite"][0].startswith(REWRITE_TASK + REWRITE_BRIEF + "# After was 1.2 percent higher than before")
      and store_b.load("tb").runs[rb.id].brief == _b and store_b.load("tb").runs[rb.id].brief_outcome == rb.brief_outcome, _bseen["rewrite"][0][-400:])
# without a brief: nothing of it anywhere
_bseen = {"system": [], "user": [], "rewrite": []}
kb = PersistentKernel(df=_bdf); nb_p = Notebook("tp")
try:
    rp = Session(kb, nb_p, _brief_llm([_bact("REPORT\n# A title\n\n## Answer\nNothing was computed.")]), data_description="60 rows: part, y", kernel_factory=lambda: PersistentKernel(df=_bdf)).run("Did it work?", budget=Budget(turns=4, dollars=1.0))
finally:
    kb.cleanup()
_rewrite(_brief_llm([]), rp, CONTRACT)
check("no brief: the run has none, its prompts carry no BRIEF block, its contract is the plain one, its rewrite task the plain one, and its report is asked nothing about a brief",
      rp.brief == {} and rp.brief_outcome == {} and not any("BRIEF" in u for u in _bseen["user"]) and _bseen["system"] == [CONTRACT]
      and _bseen["rewrite"][0].startswith(REWRITE_TASK + "# A title") and BRIEF_UNANSWERED not in rp.report, (rp.brief, _bseen["system"][0][:80]))
# the analyst stops and asks; the person's answer runs under the same brief
_bseen = {"system": [], "user": [], "rewrite": []}
kb = PersistentKernel(df=_bdf); nb_a = Notebook("ta")
try:
    sa = Session(kb, nb_a, _brief_llm([_bact("ASK The brief fixes a measure the data does not record. The data would allow y instead: use it?"),
                                       _bact("REPORT\n# With y, after was higher\n\n## Answer\nUsing y.\n\n## Against the brief\n- Expected: cannot tell - the measure was changed.\n\n## Did not fit\nNothing."),
                                       _bact("REPORT\n# A follow-up\n\n## Answer\nOn its own.")]),
                 data_description="60 rows: part, y", kernel_factory=lambda: PersistentKernel(df=_bdf))
    ra = sa.run("Did it work?", budget=Budget(turns=4, dollars=1.0), brief=_b_in)
    ra2 = sa.run("Yes, use y.", parent=ra.id, budget=Budget(turns=4, dollars=1.0))
    ra3 = sa.run("And the first half alone?", parent=ra2.id, budget=Budget(turns=4, dollars=1.0))
finally:
    kb.cleanup()
check("brief, stop and ask: a run that ends on the analyst's question keeps its brief and has no outcome; the person's answer runs under the same brief without it being sent again - the block says it was agreed before the question and that the answer stands where "
      "the two differ - and its report is read against it; a follow-up to an answered run has no brief of its own unless one is given",
      ra.status == "asked" and ra.brief == _b and ra.brief_outcome == {} and ra2.brief == {**_b, "carried_from": ra.id}
      and "QUESTION:\nYes, use y.\n\nBRIEF (agreed before your question; the QUESTION above is the person's answer, and it stands where the two differ):\nWhat the answer is for: repeat it or not\n" in _bseen["user"][1]
      and _bseen["system"][1] == _cb and ra2.brief_outcome["expected"] == "cannot tell" and ra2.brief_outcome["did_not_fit"] == []
      and ra3.brief == {} and "BRIEF" not in _bseen["user"][2] and _bseen["system"][2] == CONTRACT, (ra.status, ra2.brief.get("carried_from"), _bseen["user"][1][:300]))
# a briefed report that does not say how the result stands against the brief
kb = PersistentKernel(df=_bdf); nb_u = Notebook("tu")
try:
    ru = Session(kb, nb_u, _brief_llm([_bact("REPORT\n# A title\n\n## Answer\nNo part for the brief here.")]), data_description="60 rows: part, y", kernel_factory=lambda: PersistentKernel(df=_bdf)).run("Did it work?", budget=Budget(turns=4, dollars=1.0), brief={"expects": "a rise"})
finally:
    kb.cleanup()
check("brief: a report that does not say how the result stands against the brief carries a line saying so, and the outcome is not stated",
      ru.report.rstrip().endswith("> " + BRIEF_UNANSWERED) and ru.brief_outcome["stated"] is False and ru.brief_outcome["expected"] == "", ru.report[-200:])
# a brief written by hand has parts left empty (0296): a part not said asks for no line, and its absence is no fault
_PART = "REPORT\n# A title\n\n## Answer\nDone.\n\n## Against the brief\n- chance: fine.\n\n## Did not fit\nNothing."
def _part_run(brief, report=_PART, data=None):
    k = PersistentKernel(df=_bdf)
    try:
        return Session(k, Notebook("tp"), _brief_llm([_bact(report)]), data_description="60 rows: part, y", kernel_factory=lambda: PersistentKernel(df=_bdf)).run("Did it work?", budget=Budget(turns=4, dollars=1.0), brief=brief, data=data)
    finally:
        k.cleanup()
_rn, _re = _part_run({"decision": "keep it or not"}), _part_run({"decision": "keep it or not", "expects": "a rise"})
_rm = _part_run({"decision": "keep it or not"}, "REPORT\n# A title\n\n## Answer\nNo part for the brief here.")
check("brief: a part the person left unsaid asks for no verdict line - the contract says so in the block's own word - and a report without that line is answered; where they said what they expect, a part with no verdict on it is not; "
      "a report with no part at all is not, whatever the brief left unsaid",
      "A part the brief does not give has no line" in BRIEF_AGAINST and "What they expect to see" not in briefs.render(briefs.normalise({"decision": "d"}))
      and BRIEF_UNANSWERED not in _rn.report and _rn.brief_outcome == {"stated": True, "expected": "", "would_change": "", "checks": ["chance: fine."], "did_not_fit": []}
      and _re.report.rstrip().endswith("> " + BRIEF_UNANSWERED) and _re.brief_outcome["stated"] is True and _re.brief_outcome["expected"] == ""
      and _rm.report.rstrip().endswith("> " + BRIEF_UNANSWERED) and _rm.brief_outcome["stated"] is False, (_rn.report[-160:], _re.report[-160:], _rm.report[-160:]))
# a run without data (0307): the three standing checks have nothing to run on, so a brief that states no expectation and no check of the
# person's own gives nothing to hold the result against
_NONE, _BARE = {"source": "none", "aux": []}, "REPORT\n# A title\n\n## Answer\nDrawn.\n\n## Did not fit\nNothing."
_bseen = {"system": [], "user": [], "rewrite": []}
_nd1, _nd2, _nd3 = _part_run({"decision": "to see it", "thinks": "it holds"}, _BARE, _NONE), _part_run({"decision": "to see it", "expects": "a rise"}, _BARE, _NONE), _part_run({"decision": "to see it"}, _BARE, {"source": "none", "aux": ["notes.csv"]})
_rewrite(_brief_llm([]), _nd1, CONTRACT)
check("brief, a run without data: its BRIEF block lists no standing check, its contract asks for what did not fit and for no part Against the brief, and a report without that part is not said to leave the brief unanswered - the rewrite is asked "
      "to keep the parts the report has; where the person said what they expect the part is asked for and its absence said, without data too; a run on files beside no frame is a run on data",
      _bseen["system"][0] == contract(False, 0, brief=True, held=False) and "QUESTION:\nDid it work?\n\nBRIEF (agreed with the person before this run):\nWhat the answer is for: to see it\nWhat the person thinks: it holds\n\nYOUR NOTE" in _bseen["user"][0]
      and BRIEF_UNANSWERED not in _nd1.report and _nd1.brief_outcome["stated"] is False and _nd1.brief_outcome["did_not_fit"] == []
      and _bseen["rewrite"][0].startswith(REWRITE_TASK + REWRITE_BRIEF) and REWRITE_BRIEF.startswith("Where the report has a part `## Against the brief` or `## Did not fit`, keep it under that heading")
      and _bseen["system"][1] == _cb and "[always]" not in _bseen["user"][1] and _nd2.report.rstrip().endswith("> " + BRIEF_UNANSWERED)
      and _bseen["system"][2] == _cb and "- chance [always]" in _bseen["user"][2] and _nd3.report.rstrip().endswith("> " + BRIEF_UNANSWERED), (_bseen["user"][0][:400], _nd1.report[-200:]))
# the reviewer reads the brief (Adaptive)
_rvb = {"system": [], "user": []}
def _rvb_llm(system, user, **h):
    if system.startswith("You are drawing the figures"): return "NONE", {"cost": 0}
    if system.startswith("You are the reviewer"):
        _rvb["system"].append(system); _rvb["user"].append(user)
        return "###REVIEW###\n- The question requires: x\n- Established: y [cell 1]\n- Checked: cell 1 - computes it; matches its line\n- Most consequential problem: none\n- Verdict: REPORT done [cell 1]", {"cost": 0.001}
    return (_bact("REPORT\n# T\n\n## Answer\nDone [cell 1].\n\n## Against the brief\n- Expected: met [cell 1].\n\n## Did not fit\nNothing.") if "this turn is the report" in user else _CELL), {"cost": 0.001}
kb = PersistentKernel(df=_bdf); nb_r = Notebook("tr")
try:
    rr = Session(kb, nb_r, _rvb_llm, data_description="60 rows: part, y", kernel_factory=lambda: PersistentKernel(df=_bdf)).run("Did it work?", budget=Budget(turns=8, dollars=1.0, review_every=2), brief=_b_in)
finally:
    kb.cleanup()
check("brief, the reviewer: with a brief its prompt names the brief among what it receives and its input carries the BRIEF block under the question, before the data",
      len(_rvb["user"]) == 1 and all(sy == reviewer_text(False, brief=True) for sy in _rvb["system"]) and all(u.startswith("QUESTION:\nDid it work?\n\n" + _block + "\n\nDATA:\n") for u in _rvb["user"])
      and rr.brief_outcome["expected"] == "met", (len(_rvb["user"]), _rvb["user"][0][:200] if _rvb["user"] else None))
_btexts = {"contract (brief)": _cb, "reviewer (brief)": reviewer_text(True, brief=True), "the block": _thin, "rewrite, brief": REWRITE_BRIEF, "unanswered": BRIEF_UNANSWERED}
for _k, _t in enumerate(_authored_strings("analyst/brief.py")):
    _btexts[f"analyst/brief.py string {_k}"] = _t
check("brief: the standing rules hold for its texts too - none of the tested tasks' vocabulary, and no section named for thinking or reasoning, in the contract with a brief, the reviewer's prompt with one, the block's own words, the rewrite's sentence and every string of analyst/brief.py",
      not {n: sorted({m.group(0) for m in _DOMAIN.finditer(t)}) for n, t in _btexts.items() if _DOMAIN.search(t)}
      and not any(_re_c.search(r"(?i)\b(thinking|reasoning|scratchpad|memory|private)\b", t) for t in (_cb, reviewer_text(True, brief=True), _thin)),
      {n: sorted({m.group(0) for m in _DOMAIN.finditer(t)}) for n, t in _btexts.items() if _DOMAIN.search(t)})
