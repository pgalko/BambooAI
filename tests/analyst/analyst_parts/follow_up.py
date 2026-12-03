# ---- 0307: a part of an analysis the question follows is opened on request - its report, a cell, the conversation it was framed in - and read whole by the replies that follow, until the person speaks
_on = Notebook("o")
_o1 = _on.new_run("Does B beat A?"); _o1.status = "answered"; _o1.report = "# B beats A\n\nB beats A by 3 units.\n\n## How\nSee [cell 2]."
_o1.turns = [Turn(kind="cell", code="import numpy as np\ngap = b - a\n", stdout="RESULT: gap = 3\nthe rest\n", cell_no=1, results=[{"text": "gap = 3"}], thinking="It loaded. Take the gap."),
             Turn(kind="cell", code="1/0", error="Traceback\nZeroDivisionError: division by zero"),                      # an attempt that failed: no number, no line
             Turn(kind="cell", code="fig = draw(gap)", stdout="", cell_no=2, step="figures", figures=[{"plotly": True, "title": "The gap  by month"}, {"plotly": True, "title": "Both arms"}]),
             Turn(kind="cell", code="broken()", error="Traceback (most recent call last):\nNameError: name 'broken' is not defined\n", cell_no=3)]
_o1.framing = _sf
_o2 = _on.new_run("And by month?", _o1.id); _o2.status = "answered"; _o2.report = "By month it holds."
_o2.turns = [Turn(kind="cell", code="m = by_month(gap)", stdout="twelve rows", cell_no=4), Turn(kind="cell", code="plot(m)", stdout="", cell_no=5, figures=[{"path": "a.png"}])]
_o3 = _on.new_run("Make the figure cleaner", _o2.id); _o3.status = "framing"; _o3.framing = briefs.version({}, {"question": _o3.question})
_o1.brief = {"decision": "d", "figures": [{"title": "The gap by month", "kind": "line", "x": "month", "series": [{"name": "the gap"}], "note": "Whether it holds."}, {"title": "Both arms", "kind": "box"}], "version": 1}
_oe = arch.earlier(_on, _o3.id, full=True)
_ofig = '    Figures agreed with the person:\n    1. "The gap by month" - a line chart; x: month; holds: the gap; to make clear: Whether it holds.\n    2. "Both arms" - box plots\n'
check("architect.earlier, for the Pathfinder: under each analysis the figures agreed for it, in words, as its analyst was given them (0395), and what it has to open - its report, the conversation it was "
      "framed in; of the last one a line to each cell: its number, what it was for, what came out, and what it drew - the figures by their titles where they have one, else how many - and its "
      "report as it was written up, whole, in a block of its own after the list: there is none to open. For another reader of the block none of it is there",
      _oe == ("EARLIER (the analyses this question follows, oldest first):\n[1] Q: Does B beat A?\n    Found: B beats A by 3 units.\n" + _ofig + "    To open: its report, its conversation\n"
              "[2] Q: And by month?\n    Found: By month it holds.\n    To open: its cells:\n    [cell 4] m = by_month(gap)  ->  twelve rows\n    [cell 5] plot(m)  ->   (drew 1 figure)"
              "\n\nLAST REPORT (of [2] under EARLIER, as written up):\nBy month it holds.")
      and arch.earlier(_on, _o3.id) == "EARLIER (the analyses this question follows, oldest first):\n[1] Q: Does B beat A?\n    Found: B beats A by 3 units.\n[2] Q: And by month?\n    Found: By month it holds."
      and arch.earlier(_on, _o2.id, full=True).endswith(_ofig + "    To open: its conversation, its cells:\n    [cell 1] Take the gap.  ->  RESULT: gap = 3\n"
                                                        "    [cell 2] fig = draw(gap)  ->   (drew: The gap by month; Both arms)\n    [cell 3] broken()  ->  ERROR: NameError: name 'broken' is not defined"
                                                        "\n\nLAST REPORT (of [1] under EARLIER, as written up):\n" + _o1.report)
      and arch._agreed([]) == [] and arch._agreed(["a", "b"]) == ["    Figures agreed with the person:", "    1. a", "    2. b"] and arch.LAST_REPORT.format(k=3) == "LAST REPORT (of [3] under EARLIER, as written up):"
      and arch._drew(Turn(kind="cell")) == "" and arch._drew(Turn(kind="cell", figures=[{"path": "a"}, {"path": "b"}])) == " (drew 2 figures)", _oe)
_long = "".join(f"line {k}\n" for k in range(4000))
check("architect._part: what a reply may open, by what the person reads it as - the report of the last analysis, or of another by its number; the conversation one was framed in; a cell by its number "
      "along them, with its code, what it printed or the error it ended on, and what it drew. What is not there is said in words: a cell no analysis has, an analysis the block does not list, a part "
      "of no such kind, a report or a conversation an analysis does not have, a question that follows nothing. A part longer than sixteen thousand characters loses its middle, and says how much",
      arch._part(_on, _o3.id, "report", None, None) == ("the report", "By month it holds.") and arch._part(_on, _o3.id, "report", 1, None) == ("the report of analysis 1", _o1.report)
      and arch._part(_on, _o3.id, "report", 2, None)[0] == "the report" and arch._part(_on, _o3.id, "conversation", 1, None) == ("the conversation of analysis 1", briefs.said(_sf, "Does B beat A?"))
      and arch._part(_on, _o3.id, "cell", None, 1) == ("cell 1", "```python\nimport numpy as np\ngap = b - a\n```\nOUTPUT:\nRESULT: gap = 3\nthe rest")
      and arch._part(_on, _o3.id, "cell", 2, 2) == ("cell 2", "```python\nfig = draw(gap)\n```\nOUTPUT:\n(no output)\n(drew: The gap by month; Both arms)")
      and arch._part(_on, _o3.id, "cell", None, 3) == ("cell 3", "```python\nbroken()\n```\nERROR:\nTraceback (most recent call last):\nNameError: name 'broken' is not defined")
      and [arch._part(_on, _o3.id, w, k, n) for w, k, n in (("cell", None, 9), ("cell", None, None), ("report", 5, None), ("report", 0, None), ("plot", None, None), (None, None, None), ("conversation", None, None))]
      == [("", "there is no cell 9: the cells are 1 to 5"), ("", "a cell is opened by its number: the cells are 1 to 5"), ("", "there is no analysis 5: EARLIER lists 2"), ("", "there is no analysis 0: EARLIER lists 2"),
          ("", "what can be opened is a report, a conversation or a cell"), ("", "what can be opened is a report, a conversation or a cell"), ("", "analysis 2 has no conversation")]
      and arch._part(_on, _o1.id, "report", None, None) == ("", "the question follows no analysis") and arch._part(_tn, _tr.id, "cell", None, 1) == ("", "the question follows no analysis")
      and arch.fit("short") == "short" and arch.fit("x" * arch.OPEN_CHARS) == "x" * arch.OPEN_CHARS == "x" * 16000
      and len(arch.fit(_long)) < 16100 and arch.fit(_long).startswith("line 0\nline 1\n") and arch.fit(_long).endswith("line 3999\n") and re.search(r"\n\.\.\. \(([\d,]+) characters left out here\) \.\.\.\n", arch.fit(_long)) is not None
      and int(re.search(r"\(([\d,]+) characters left out", arch.fit(_long)).group(1).replace(",", "")) == len(_long) - len(arch.fit(_long).split("\n... (")[0]) - len(arch.fit(_long).split(") ...\n")[1]),
      [arch._part(_on, _o3.id, w, k, n) for w, k, n in (("cell", None, 9), ("report", 5, None), ("plot", None, None), ("conversation", None, None))])
# ---- 0395: a follow-up starts from the analysis before - each earlier question whole, a cut said; the last report whole, however long, and no block where the last analysis wrote none
_yq = "w" + " word" * 1100
_en5 = Notebook("e5"); _e5a = _en5.new_run(_yq); _e5a.status = "answered"; _e5a.report = _long
_e5b = _en5.new_run("So?", _e5a.id); _e5b.status = "answered"
_e5c = _en5.new_run("next", _e5b.id)
_ye, _ye2 = arch.earlier(_en5, _e5c.id, full=True), arch.earlier(_en5, _e5b.id, full=True)
check("architect.earlier, the bounds (0395: an earlier question was cut at 600 characters without a word, and the figures it ended on were lost): the Pathfinder reads each earlier question whole, up to the "
      "bound a question has; one longer says that it goes on, and so does the shorter line another reader is given. The last analysis' report stands whole in its block - one longer than a part "
      "opened may be loses its middle, and says how much - and where the last analysis wrote none there is no block. The figures of a brief are written in words whatever shape its record "
      "holds them in: these lines are read of earlier runs now",
      _ye == "\n".join(["EARLIER (the analyses this question follows, oldest first):", "[1] Q: " + _yq[:4000].rstrip() + "...", "    Found: " + _en5.conclusion(_e5a), "    To open: its report", "[2] Q: So?", "    Found: (no report)"])
      and len(_yq) > briefs.QUESTION_CHARS == 4000 and "LAST REPORT" not in _ye
      and _ye2.startswith("EARLIER (the analyses this question follows, oldest first):\n[1] Q: w word word") and "    To open: " not in _ye2
      and _ye2.endswith("\n\nLAST REPORT (of [1] under EARLIER, as written up):\n" + arch.fit(_long.strip())) and "characters left out here" in _ye2 and len(_ye2) < 22000
      and arch.earlier(_en5, _e5c.id).splitlines()[1] == "[1] Q: " + _yq[:600].rstrip() + "..." and "LAST REPORT" not in arch.earlier(_en5, _e5b.id)
      and [arch._cut(*a) for a in (("a  b\nc", 10), ("abcdef", 3), ("abc", 3), ("ab cd", 3), (None, 3), ("  ab  ", 2))] == ["a b c", "abc...", "abc", "ab...", "", "ab"]
      and arch._report(_e5a) == _long.strip() and arch._report(_e5b) == ""
      and briefs.figure_lines({"figures": [{"title": "T", "series": ["a", {"name": "b"}]}, 7, {"title": " "}, {"title": "t"}]}) == ['"T" - holds: a, b'] and briefs.figure_lines("none") == [], (_ye[-300:], _ye2[:200]))
_llm9, _seen9 = _arch_llm([json.dumps({"say": "I am opening the cell that drew it.", "open": {"what": "cell", "n": "5"}, "brief": {"decision": "a cleaner figure"}}),
                           json.dumps({"say": "And the report.", "open": {"what": "report"}}), json.dumps({"say": "And what we said then.", "open": {"what": "conversation", "run": 1}}),
                           json.dumps({"say": "One more.", "open": {"what": "cell", "n": 4}}), json.dumps({"say": "It draws one line a month. Thinner lines, or fewer months?", "choices": ["Thinner lines", "Fewer months"]}),
                           json.dumps({"say": "Opening it.", "open": {"what": "cell", "n": 99}}), json.dumps({"say": "There is no such cell."})])
_oq = []
for _text in ("How was the figure drawn?", None, None, None, "Thinner lines", None):
    _o3.framing = arch.exchange(_llm9, _on, _o3, _text)
    _oq.append(_o3.framing)
_view5 = "--- cell 5 ---\n```python\nplot(m)\n```\nOUTPUT:\n(no output)\n(drew 1 figure)"
check("architect.exchange, opening (0307): a reply that asks to open a part gets a turn that names it - what it is, what the person reads it as, how long it is - and never its text; the next exchange, "
      "with nothing said, reads the part itself in a block of its own, after the conversation, as the record holds it. Three parts after one message of the person's: all three stay in view for the "
      "replies that follow; a fourth request is told at once and asked again. When the person has spoken the parts are gone from view - the conversation still says what was opened - and the count "
      "starts again. A part that is not there is a turn that says so. The Pathfinder's prompt names what there is to open",
      [t["who"] for t in _oq[0]["turns"]] == ["person", "architect", "opened"] and _oq[0]["turns"][-1] == {"who": "opened", "what": "cell", "n": 5, "label": "cell 5", "chars": len(_view5) - len("--- cell 5 ---\n")}
      and _oq[0]["versions"][1]["changed"] == ["decision"] and "\n\n" + _oe + "\n\nQUESTION:\nMake the figure cleaner" in "\n\n" + _seen9[0][1] and "OPENED" not in _seen9[0][1]
      and _seen9[1][1].endswith("CONVERSATION:\nPerson: How was the figure drawn?\nPathfinder: I am opening the cell that drew it.\nOpened: cell 5\n\nOPENED (in view until the person next speaks):\n" + _view5 + "\n\nReply with the JSON object.")
      and _oq[1]["turns"][-1] == {"who": "opened", "what": "report", "label": "the report", "chars": 18} and _oq[2]["turns"][-1] == {"who": "opened", "what": "conversation", "run": 1, "label": "the conversation of analysis 1", "chars": len(briefs.said(_sf, "x"))}
      and _seen9[3][1].endswith("Opened: cell 5\nPathfinder: And the report.\nOpened: the report\nPathfinder: And what we said then.\nOpened: the conversation of analysis 1\n\nOPENED (in view until the person next speaks):\n" + _view5
                                + "\n\n--- the report ---\nBy month it holds.\n\n--- the conversation of analysis 1 ---\n" + briefs.said(_sf, "x") + "\n\nReply with the JSON object.")
      and _seen9[4][1] == _seen9[3][1] + "\n\nYour last reply asked for what cannot be done now: opening - 3 parts were opened since the person last spoke, and that is the most. Nothing was started. "
                                         "Reply again without asking for it, and do not tell the person that it is under way."
      and [t["who"] for t in _oq[3]["turns"]][-2:] == ["opened", "architect"] and _oq[3]["turns"][-1]["text"].startswith("It draws one line a month.") and _oq[3]["turns"][-1]["call"] == _oq[3]["calls"] == 5 and arch.OPENS == 3
      and "OPENED" not in _seen9[5][1] and "Opened: cell 5\n" in _seen9[5][1] and _seen9[5][1].endswith("(choices offered: Thinner lines | Fewer months)\nPerson: Thinner lines\n\nReply with the JSON object.")
      and _oq[4]["turns"][-1] == {"who": "opened", "missing": "there is no cell 99: the cells are 1 to 5"} and "OPENED" not in _seen9[6][1]
      and _seen9[6][1].endswith("Pathfinder: Opening it.\nNot opened: there is no cell 99: the cells are 1 to 5\n\nReply with the JSON object.") and [t["who"] for t in _oq[5]["turns"]][-2:] == ["opened", "architect"]
      and arch.opened(_on, _o3.id, [{"who": "opened", "what": "cell", "n": 5, "label": "cell 5"}, {"who": "person", "text": "x"}]) == "" and arch.opened(_on, _o3.id, []) == ""
      and arch.opened(_on, _o3.id, [{"who": "opened", "what": "cell", "n": 77, "label": "cell 77"}]) == "OPENED (in view until the person next speaks):\n--- cell 77 ---\n(no longer on record)",
      ([t["who"] for t in _oq[-1]["turns"]], _oq[0]["turns"][-1], _seen9[1][1][-300:]))
def _twice(replies, **kw):
    n = Notebook("w"); r = n.new_run("q"); r.status = "framing"; r.framing = {**briefs.version({}, {"question": "q"}), "turns": [{"who": "memory", "found": []}]}
    llm, seen = _arch_llm(list(replies), kw.pop("usage", None))
    try:
        return arch.exchange(llm, n, r, None, recall=_recall_of(_RESULT), saved=3, **kw), len(seen)
    except arch.Failed as exc:
        return str(exc), exc.calls, round(exc.cost, 4), len(seen)
_tw = _twice([json.dumps({"say": "Looking.", "recall": True, "brief": {"decision": "from the first reply"}}), json.dumps({"say": "Here is what I found.", "brief": {"thinks": "from the second"}})])
check("architect.exchange, a request that cannot be met: the reply asked for again is the one taken in - its message, its parts of the brief - and nothing of the first; where it still asks, the request is "
      "not carried out and its message stands; where it cannot be read either, the exchange fails with every call counted, and nothing is kept",
      _tw[1] == 2 and _tw[0]["turns"][-1]["text"] == "Here is what I found." and briefs.latest(_tw[0]) == {"thinks": "from the second", "question": "q", "version": 2} and _tw[0]["calls"] == 2 and _tw[0]["turns"][-1]["cost"] == 0.008
      and [t["who"] for t in _twice([json.dumps({"say": "Looking.", "recall": True})] * 2)[0]["turns"]] == ["memory", "architect"]
      and _twice([json.dumps({"say": "Looking.", "recall": True}), "no", "still no"]) == ("The Pathfinder's reply could not be read (it holds no JSON object).", 3, 0.012, 3)
      and _twice([json.dumps({"say": "Looking.", "recall": True}), ""], usage={"cost": 0.01, "declined": "policy"}) == ("The model declined to reply (policy).", 1, 0.01, 1), _tw)
_o4 = _on.new_run("q4", _o2.id); _o4.status = "framing"; _o4.framing = {**briefs.version({}, {"question": "q4", "rests_on": ["a line"]}), "turns": [{"who": "opened", "what": "report", "label": "the report", "chars": 18}] * 3}
_ins = arch.exchange(_arch_llm([json.dumps({"say": "One more.", "open": {"what": "cell", "n": 4}})] * 2)[0], _on, _o4, None)
_o4.framing = {**briefs.version({}, {"question": "q4", "rests_on": ["a line"]}), "turns": [{"who": "check", "found": []}] * 2}
_looked4 = []
_ins2 = arch.exchange(_arch_llm([json.dumps({"say": "Once more.", "lookups": [{"about": "a line", "op": "count"}]})] * 2)[0], _on, _o4, None, look=lambda specs: _looked4.append(specs) or [])
_pn = Notebook("p2"); _p1 = _pn.new_run("Only a plain version"); _p1.status = "answered"; _p1.rewrite = _long; _p1.framing = {"turns": [{"who": "person", "text": "yes"}]}
_p2 = _pn.new_run("next", _p1.id)
_pt = arch._opened(_pn, _p2.id, {"what": "report", "run": "1"})
check("architect, opening, the edges: a reply that asks all the same after it was told is not served - no fourth part, no third round of lookups - and its message stands; a report kept only in plain "
      "words is the report; the conversation of a framing that kept no first version opens on the run's question; a long part is cut for the Pathfinder, and the turn says how much it reads, not how "
      "long the part is",
      [t["who"] for t in _ins["turns"]] == ["opened"] * 3 + ["architect"] and _ins["calls"] == 2 and [t["who"] for t in _ins2["turns"]] == ["check"] * 2 + ["architect"] and _ins2["calls"] == 2 and _looked4 == []
      and arch._part(_pn, _p2.id, "report", None, None) == ("the report", _long.strip()) and arch._part(_pn, _p2.id, "conversation", None, None) == ("the conversation", "Person: Only a plain version\nPerson: yes")
      and _pt == {"who": "opened", "what": "report", "run": 1, "label": "the report", "chars": len(arch.fit(_long.strip()))} and _pt["chars"] < len(_long) - 20000
      and arch.opened(_pn, _p2.id, [_pt]) == "OPENED (in view until the person next speaks):\n--- the report ---\n" + arch.fit(_long.strip()) and "characters left out here" in arch.opened(_pn, _p2.id, [_pt]),
      ([t["who"] for t in _ins["turns"]], [t["who"] for t in _ins2["turns"]], _pt))
del _asked_of[:]
_atexts = {"the Pathfinder's instructions": arch.SYSTEM}
for _path in ("analyst/architect.py", "analyst/lookup.py"):
    for _k, _t in enumerate(_authored_strings(_path)):
        _atexts[f"{_path} string {_k}"] = _t
check("the Pathfinder's instructions: who it is - with the person a patient tutor, who gives before it asks, keeps no order, never asks again what the person could not answer and never hurries them - every part of the "
      "brief under the name its reply uses, the question it words and does not write, the reply's form, the three things a lookup does, the three marks and what a proposal holds; and the standing rules hold for its texts - "
      "none of the tested tasks' vocabulary, no section named for thinking or reasoning - in the instructions and in every string of analyst/architect.py and analyst/lookup.py, whose words reach it",
      arch.SYSTEM.startswith("You are the Pathfinder.") and "`question`" not in arch.SYSTEM and all(f"`{k}`" in arch.SYSTEM for k in ("wording", "build", "open", "decision", "thinks", "rests_on", "expects", "would_change", "also_check", "fixed", "comparison", "measure", "period", "brief", "drop", "say", "choices",
                                                                                                  "lookups", "marks", "count", "list", "total", "where", "by", "data", "holds", "does not hold", "cannot be checked", "propose"))
      and '{"text": "<the explanation, one line>", "shows": "<what the analysis would find if it were so>", "column": "<the column of DATA that tells>"}' in arch.SYSTEM and "two lines at most" in arch.SYSTEM
      and all(f'"{op}"' in arch.SYSTEM for op in lookup.OPS + lookup.EVERY + briefs.MARKS) and "six at most" in arch.SYSTEM and lookup.MAX_LOOKUPS == 6 and "forty groups at most" in arch.SYSTEM and lookup.MAX_GROUPS == 40
      and "One JSON object and nothing else" in arch.SYSTEM and len(arch.SYSTEM) < 18500 and all(f"`{k}`" in arch.SYSTEM for k in ("builds_on", '"recall": true', '"build": [2]', '"build": []'))
      and not any(f"`{k}`" in arch.SYSTEM for k in ("accept", "tick", "saved"))
      and "When EARLIER is given, do not" not in _asys and "an earlier result is history, not a check of this data." in _asys and "a claim for the analysis to test" not in _asys
      and all(x in _asys for x in ("With the person, you talk as a patient tutor would", "Give before you ask.", '"I do not know" and "I am not sure" are answers: never ask that again', "Keep no order.",
                                   "Never hurry the person.", "you do not say what the person's data will show",
                                   "as your message say only that you are having a look", "build on it, or go another way", "Where nothing was found, say so in a few words and go on.",
                                   "A new line is written as \\n."))
      and not {n: sorted({m.group(0) for m in _DOMAIN.finditer(t)}) for n, t in _atexts.items() if _DOMAIN.search(t)}
      and not _re_c.search(r"(?i)\b(thinking|reasoning|scratchpad|memory|private)\b", arch.SYSTEM),
      ({n: sorted({m.group(0) for m in _DOMAIN.finditer(t)}) for n, t in _atexts.items() if _DOMAIN.search(t)}, len(arch.SYSTEM)))
_said08 = {"a short message": "One step a message, and a short one: a few plain sentences, about a hundred words, and at most one question",
           "starting is not a choice": "Starting the analysis is the person's own button: never offer it as a choice.",
           "the question is its to word": "QUESTION is what the analyst will be asked. It starts as the person's own words, and you word it for them: what you give under `wording` is the question from that reply on.",
           "the person sees it change": "The person sees it change, and can change it by hand.",
           "the message says what the question now holds": "In your message say in a sentence what the question now holds, and ask whether it is what they mean.",
           "what a reading found, as it reads it": "the analyses found, each under a number, with its day, what was asked then and its passages",
           "what it receives of the conversation": "what you opened, what came of each draft of the figures, and what a reader could not place.",
           "the whole question, not in the message": "give the whole question under `wording`", "not said twice": "Do not repeat the wording in the message: the person reads it beside the conversation.",
           "kept current": "Whenever what is to be done changes after that, word the whole question afresh from what now stands.",
           "worded again where it is not what they mean": "When the person says the question is not what they mean, word it again from what they say.",
           "an earlier point of the conversation": "The person can go back to an earlier point of this conversation and go on from there. QUESTION, BRIEF and CONVERSATION then show that point, and nothing after it.",
           "what they left behind": "Where they speak of something from this conversation that you cannot see - \"instead\", \"not that one\" - it is what they left behind: do not ask what it was, and go on from what they say now.",
           "the reply's form shows no key that belongs to one reply only": '{"say": "...", "choices": ["...", "..."], "brief": {"decision": "...", "rests_on": ["..."], "fixed": {"measure": "..."}, "drop": ["..."]}} - `say`: your message.',
           "the other keys, each in its reply": "`wording`, `lookups`, `marks`, `propose`, `recall`, `build`, `figures`, `open`: each only in the reply it belongs to, as set out above. Leave them out of every other reply.",
           "no claim the question does not bear out": "Say that the question holds something only where QUESTION shows it.",
           "lines as sentences": "Each line is a full sentence in the first person that reads on its own", "the task is not a part": "What is to be done is no part of the brief: it belongs in the wording.",
           "fixed, for data": "| `fixed` | only where the analysis compares data - ",
           "a reading on a follow-up, where it goes somewhere new": "Where the question only changes the analysis before it - EARLIER is given, and the subject is the same - ask for none.",
           "no reading claimed": "Say that you are having a look only in the reply that gives `recall`: at any other time no reading is under way, and you do not say that one is.",
           "told when none can be made": "Where SAVED says that no reading can be made now, ask for none.",
           "a choice to each analysis": "Where more than one analysis was found, name each in a choice of its own.",
           "build on it names the analyses": 'When they choose, give `build`: the numbers of all the analyses the brief builds on from then - `"build": [2]` - or `"build": []` where it is to build on none.',
           "builds only on what was chosen": "Build only on what the person chose.",
           "the person sees what was found": "The person sees what was found beside the conversation, and can look at each analysis there.",
           "what there is to open": '{"what": "report"} | {"what": "cell", "n": <the cell\'s number>} | {"what": "conversation"}', "one part a reply": "One part a reply, under `open`, and as your message say only what you are opening.",
           "in view until the person speaks": "It stays in view until the person next speaks: open it again when you need it again.",
           "no picture": "You are not shown the picture: where it matters, ask the person what they see in it.",
           "a follow-up starts from little": "The brief then starts with what the last answer was for and what the person thinks: keep what still holds for the new question, and change what does not."}
check("the Pathfinder's instructions, 0308: a short message; starting is the person's button and no choice; the question is the Pathfinder's to word - whole, under its own key, again whenever the task "
      "changes or the person says it is not what they mean - and is the question from that reply on, which the person sees and changes; where they went back to an earlier point of the "
      "conversation (0316) it is shown nothing that came after, and does not ask what was left behind - no word of versions is left; a line of the brief is a sentence of the person's, and the task is no part of it; a reading on a follow-up too, where it goes somewhere new, and never one claimed that is not "
      "made; the person chooses what to build on by answering, and the reply names every analysis built on by its number; a part of an earlier analysis is opened one at a time and stays in view "
      "until the person speaks; no picture is shown. Nothing of the wording that waited (0307) is left: no agreement to report, nothing to take, nothing to tick",
      not [k for k, s in _said08.items() if s not in _asys]
      and not any(x in _asys for x in ("`accept`", '"accept"', "the wording that waits", "not taken yet", "for the person to tick", "under `saved`", "another version", "earlier version")),
      [k for k, s in _said08.items() if s not in _asys])
_said10 = {"when it describes": "When the person asks for a figure, or asks to see what the result will look like, describe it: give `figures`, three at most.",
           "not otherwise": "Describe none where no figure is asked for.",
           "the title": "| `title` | the title the figure will carry, in a few words |",
           "the kinds": "| `kind` | `line`, `scatter`, `bar`, `histogram`, `box`, `heatmap` or `line3d` |",
           "the axes": "| `x`, `y` | what is on each axis; `z` too for `line3d`, and for `heatmap` what the colour shows |",
           "what it holds": '| `series` | the lines, the groups of points, the bars or the boxes it holds, eight at most: `[{"name": "..."}]` |',
           "the note: what it is to make clear, and no result": "| `note` | in a sentence: what it is to make clear - never what will be found |",
           "a draft follows": "Right after your reply a draft of each new or changed figure is drawn from QUESTION and your description, and the person sees it in the brief.",
           "a figure that stays": "A figure that stays as it is keeps its draft; a computed one is drawn again when the wording changes.",
           "what a draft's numbers are": "A shape that follows from a rule alone is computed. One that only the data can give is drawn on made-up numbers, and marked so.",
           "it does not see the draft": "You do not see the draft: CONVERSATION says what came of it.",
           "every figure, one that stays by its number": '`figures` is every figure as it is to stand, in order. One that stays as it is: its number in BRIEF alone - `"figures": [1, {"title": "...", "kind": "line"}]`.',
           "all out": '`"figures": []` takes every figure out.',
           "the message": "Where a draft is being drawn, say so in your message, and ask whether it is what they want to see. Say nothing of how the draft looks.",
           "another way": "When they want it another way, change the description, or the wording where the change is to what is computed.",
           "the analysis draws it, and chooses its look": "The analysis draws each figure after its report, under its title, and chooses how it looks.",
           "no look in the description": "Say nothing of colours, lines, markers or layout, in the `note` or in the wording - only a look the person asked for, in their words, in the `note`.",
           "what is computed, in the wording": "What is to be computed for a figure belongs in the wording.",
           "what it receives": "`figures` lists the figures described, each under its number."}
check("the Pathfinder's instructions, 0310: it describes a figure when the person asks for one or asks to see the result, and not otherwise; a figure's keys - the kinds the engine knows, the bounds the "
      "engine keeps (eight names since 0380), the note for what the figure is to make clear; a draft is drawn after its reply - of a new or changed figure: one that stays keeps its draft, and a "
      "computed one follows the wording (0396) -, computed where a rule gives the shape and on made-up numbers where only the data "
      "can, and the Pathfinder says so without describing a draft it has not seen; `figures` is every figure as it is to stand, one that stays by its number; a change is made to the description "
      "or the wording; the analysis draws each figure and chooses how it looks - the description says nothing of colours, lines, markers or layout, only a look the person asked for, in their words "
      "(0380: the figures took over a look nobody had asked for); nothing is left of the points a model wrote (0309), nor of the word for them",
      not [k for k, s in _said10.items() if s not in _asys] and all(f"`{k}`" in _said10["the kinds"] for k in briefs.KINDS) and briefs.MAX["figures"] == 3 and briefs.SERIES == 8
      and "`points`" not in arch.SYSTEM and "sketch" not in arch.SYSTEM.lower() and not any(x in _asys for x in ("as its draft drew it", "How a figure is to look", "how it is laid out")),
      [k for k, s in _said10.items() if s not in _asys])

_said95 = {"what EARLIER gives": "EARLIER gives each of them in a few lines - its question, the figures agreed for it, what it found - and of the last one a line to each cell; LAST REPORT is the last one's report, whole.",
           "the rest is there to open": "The rest of the work is there to open.",
           "the last report, as it receives it": "- LAST REPORT: the report of the last analysis under EARLIER, as it was written up.",
           "a draft follows what was drawn": "A figure that an analysis under EARLIER drew, or a saved one the brief builds on, is drafted the way it was drawn there.",
           "what a reading brings": "- each with where it stands: the report, the brief, the conversation of that day or a cell -, the figures agreed for it, and sometimes what was done across the analyses, a count to each way."}
check("the Pathfinder's instructions, 0395 (the product owner's run log: three sessions in one thread, each to do the same on another measure - the kind of the second figure lost, then the figure "
      "itself, each draft with another look): they say what the Pathfinder is given of the analyses a question follows - each one's question, the figures agreed for it, what it found, and the "
      "last one's report whole - and of a saved analysis a reading found, the figures agreed for it; and that a figure drawn before is drafted the way it was drawn. They gained no rule on what "
      "to make of it - one of four parts was proposed, and dropped on his word: 'too complicated and error prone' - and stay under their bound",
      not [k for k, s in _said95.items() if s not in _asys] and "That is the gist, not the work." not in _asys and len(arch.SYSTEM) < 18500
      and not any(x in _asys.lower() for x in ("the same as before", "stays as it was", "carried over")),
      ([k for k, s in _said95.items() if s not in _asys], len(arch.SYSTEM)))

_said81 = {"two parts": "Your work has two parts.",
           "with the person": "With the person, you talk as a patient tutor would: you find out what they are after - also what they cannot yet put into words -, explain what they need in order to say "
                              "it, and bring up what their saved analyses hold.",
           "for the analyst": "For the analyst, you hand over what they mean: the question it is asked and the brief it works under, short, and with nothing of what the person meant lost.",
           "what the analyst can do with it": "It works from them alone: it cannot ask the person anything without ending its run, it cannot see a figure, and whatever the question states it sets "
                                              "out to establish, with numbers.",
           "the person's meaning": 'Keep the person\'s meaning. A loose wish - "clearer", "more recent", "not too many" - you settle with them and state as settled, or pass on in their words.',
           "no condition of its own": 'Never as a condition of your own ("long enough that...", "few enough that..."): the analyst would have to prove it.',
           "settled is settled": "What the person settled - a value, a method, a choice - is stated as settled.",
           "open is the analyst's": "What is open is the analyst's to choose, and said so. A point you asked about and they did not answer is open.",
           "the purpose once": "What the answer is for, what they think and what they expect stand in the brief, and are not said again in the question.",
           "fit to start after any reply": "The person may start the analysis after any reply: QUESTION and BRIEF stand as they are, every time."}
_heads = re.findall(r"^## (.+)$", arch.SYSTEM, re.M)
check("the Pathfinder's instructions, 0381 (the product owner: it works first for the person - to capture what they cannot put into words on their own - and then packs that for the analyst, short and "
      "with every nuance): its opening says the two parts. A section of its own, before the question's, says what the analyst is given and what it can do with it - it cannot ask without ending its "
      "run, sees no figure, and sets out to establish whatever the question states - and what follows for the hand-over: point to nothing it is not given; keep the person's meaning - a loose "
      "wish settled with them or passed on in their words, never as a condition of the Pathfinder's own, which the analyst would have to prove; state what is settled as settled; leave what is "
      "open to the analyst, and say so; say what the answer is for once, in the brief; and leave question and brief fit to start after any reply. What the analyst is given is said once",
      not [k for k, s in _said81.items() if s not in _asys]
      and _heads[:5] == ["Who you are talking to", "How you talk", "What you may bring", "What you hand over", "The question"] and _asys.count("The analyst is given QUESTION, BRIEF") == 1,
      ([k for k, s in _said81.items() if s not in _asys], _heads))
