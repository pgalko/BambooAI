# ---- the Pathfinder (0297, docs/ARCHITECT_DESIGN.md §2.12): one exchange is one model call, and its reply is written into the brief
from analyst import architect as arch
from analyst import lookup
_wb = {"question": "Is B above A?", "decision": "keep one arm", "rests_on": [{"text": "B looked better", "source": "person", "mark": "holds", "note": "seen in 9 of 12"}, {"text": "a count from the data", "source": "data", "mark": "holds"}],
       "also_check": [{"text": "the two halves differ", "shows": "a gap in one half only"}], "fixed": {"measure": "x"}, "saved": [{"question": "Was B above A before?", "passage": "B led by 3.", "accepted": False}], "set_aside": ["the weather"], "version": 4}
_wb_before = json.dumps(_wb, sort_keys=True)
_w1, _c1 = briefs.write(_wb, {"decision": "  keep   both arms ", "thinks": "B is better", "expects": "", "fixed": {"period": "the first half", "measure": "x"}})
_w2, _c2 = briefs.write(_wb, {"decision": "", "fixed": {"measure": ""}})
_wq, _cq = briefs.write(_wb, {"question": "  Is B above A,\n on   x? ", "decision": "keep one arm"})
check("brief.write: the parts a reply names are written in - a text part on one line, an empty string emptying it, what is fixed part by part - and each part that changed is named as the page names it; a part given as it "
      "stands changes nothing; the rest of the brief - its lists, the saved analyses, what was set aside, the question - is untouched, the version number left to the caller, the brief passed in not altered. "
      "The question is written as a wording, its lines kept - named first among what changed - and is never emptied",
      _w1["decision"] == "keep both arms" and _w1["thinks"] == "B is better" and "expects" not in _w1 and _w1["fixed"] == {"measure": "x", "period": "the first half"} and _c1 == ["decision", "thinks", "fixed.period"]
      and all(_w1[k] == _wb[k] for k in ("rests_on", "also_check", "saved", "set_aside", "question")) and "version" not in _w1
      and "decision" not in _w2 and "fixed" not in _w2 and _c2 == ["decision", "fixed.measure"] and briefs.write(_wb, {"decision": "keep one arm", "fixed": {"measure": " x "}})[1] == []
      and briefs.write(_wb, {})[1] == [] and briefs.write(_wb, None)[0] == briefs.working(_wb)
      and (_wq["question"], _cq) == ("Is B above A,\non x?", ["question"]) and briefs.write(_wb, {"question": "", "decision": ""}) == (briefs.working({**_wb, "decision": ""}), ["decision"])
      and briefs.write(_wb, {"question": " Is B above A? "})[1] == [] and briefs.write(_wb, {"question": ["no"]})[1] == []
      and json.dumps(_wb, sort_keys=True) == _wb_before, (_w1, _c1, _w2, _c2, _wq, _cq))
_w3, _c3 = briefs.write(_wb, {"rests_on": [" B looked   better ", "a third thing", {"text": "a fourth"}, "a fifth", "a third thing"], "also_check": ["luck", "the two halves differ", "a third rival"]})
_w4, _c4 = briefs.write(_wb, {"drop": [" B looked   better ", "the two halves differ", "not there"], "rests_on": ["B looked best"]})
check("brief.write, the lists: a line given under a list's name is added when it is not there yet - a line of the person's with no mark, named by its place - and the lines the reply does not name stay as they "
      "are, with their source, their mark and what the check found; a line given twice is one; the lists stop at the design's counts, four and two. A line given under drop is taken out of either list when it is "
      "there word for word, and the list is named as changed; a list emptied goes",
      _w3["rests_on"] == _wb["rests_on"] + [{"text": "a third thing", "source": "person", "mark": ""}, {"text": "a fourth", "source": "person", "mark": ""}]
      and _w3["also_check"] == [_wb["also_check"][0], {"text": "luck"}] and _c3 == ["rests_on.2", "rests_on.3", "also_check.1"]
      and _w4["rests_on"] == [_wb["rests_on"][1], {"text": "B looked best", "source": "person", "mark": ""}] and "also_check" not in _w4 and _c4 == ["rests_on", "rests_on.1", "also_check"]
      and briefs.write(_wb, {"rests_on": ["B looked better", "a count from the data"]})[1] == [] and briefs.write(_wb, {"drop": ["nothing like it"], "rests_on": "a string", "also_check": {"text": "x"}})[1] == []
      and briefs.write(_wb, {"drop": ["a count from the data"]})[0]["rests_on"] == [_wb["rests_on"][0]] and briefs.write(_wb, {"drop": "B looked better"})[1] == []
      and briefs.COUNTS == {"rests_on": 4, "also_check": 2}, (_w3, _c3, _w4, _c4))
_fv = briefs.version(briefs.version({}, {"question": "q"}), {"question": "q", "decision": "d"}, by="architect", changed=["decision"], why="question")
check("brief.version: a version of the Pathfinder's says what it was made from; a version without a reason carries none",
      _fv["versions"][1] == {"n": 2, "by": "architect", "changed": ["decision"], "brief": {"decision": "d", "question": "q"}, "why": "question"} and "why" not in _fv["versions"][0], _fv)

_reply = {"brief": {"decision": "keep one arm"}, "say": "  Two things could be   looked at. \n\n\n\n- the gap \n-\tthe trend\n\nWhich one?  \n", "choices": ["  Keep one arm ", "Keep both", "Keep one arm", "", 7, "c", "d", "e"]}
_parsed = arch.parse("Here it is:\n```json\n" + json.dumps(_reply) + "\n```\nAnything else?")
def _unreadable(text):
    try:
        arch.parse(text)
    except arch.Unreadable as exc:
        return str(exc)
    return None
_none = {"wording": "", "lookups": [], "marks": [], "propose": [], "recall": False, "build": None, "figures": None, "open": None}
_asks = arch.parse(json.dumps({"say": "Checking.", "lookups": [{"op": "count"}, "count", 3, {"op": "x"}, {}, {}, {}, {}], "marks": [{"line": "l", "mark": "holds"}, "no"]}))
check("architect.parse: the reply's JSON object, bare or fenced, with words around it: the parts it writes, its message with its lines - each on one line of text, one empty line at most between two "
      "paragraphs, bounded - its choices cleaned - none twice, none empty, four at most; a reply without a brief writes nothing. The lookups it asks for and the marks it gives come through as given - the "
      "lookups six at most - and a reply without them has none. A new line that stands inside a string as it is does not make the reply unreadable",
      _parsed == {"brief": {"decision": "keep one arm"}, "say": "Two things could be looked at.\n\n- the gap\n- the trend\n\nWhich one?", "choices": ["Keep one arm", "Keep both", "c", "d"], **_none}
      and arch.parse('{"say": "Ready."}') == {"brief": {}, "say": "Ready.", "choices": [], **_none}
      and arch.parse('note {"say": "x", "brief": ["no"], "choices": "no", "lookups": {"op": "count"}, "marks": "holds"} end') == {"brief": {}, "say": "x", "choices": [], **_none}
      and _asks["lookups"] == [{"op": "count"}, "count", 3, {"op": "x"}, {}, {}] and len(_asks["lookups"]) == lookup.MAX_LOOKUPS and _asks["marks"] == [{"line": "l", "mark": "holds"}, "no"]
      and arch.parse('I could write {this}:\n```json\n{"say": "x"}\n```')["say"] == "x"
      and len(arch.parse(json.dumps({"say": "y" * 7000}))["say"]) == arch.SAY_CHARS == 6000 and arch.parse(json.dumps({"say": "y" * 5999 + " \n z"}))["say"] == "y" * 5999
      and arch.parse(json.dumps({"say": "word " * 320}))["say"] == ("word " * 320).strip()               # 0307: a message of 1,600 characters is kept whole (a live one of 1,559 lost its last sentence at 1,500)
      and arch.parse('{"say": "One line.\nAnother."}')["say"] == "One line.\nAnother." and arch._say(7) == "", _parsed)
_p7 = arch.parse(json.dumps({"say": "x", "wording": "  Plot   x against z.\n  Two starts. ", "build": [2, "3", True, 1.0, 4], "open": {"what": "cell", "n": 3}}))
check("architect.parse, 0308: a wording of the question comes through with its lines, as a question is kept; the saved analyses to build on as whole numbers and nothing else - an empty list is a "
      "list, to build on none, and a reply that does not say gives None, which changes nothing; what to open as the object given - and none of the three where the reply gives something else in "
      "their place. A reply's `accept` and `tick` (0307) are read no longer",
      (_p7["wording"], _p7["build"], _p7["open"]) == ("Plot x against z.\nTwo starts.", [2, 4], {"what": "cell", "n": 3})
      and [arch.parse(json.dumps({"say": "x", "build": b}))["build"] for b in ([], [1], 1, "1", None, {"1": 1})] == [[], [1], None, None, None, None]
      and arch.parse(json.dumps({"say": "x", "wording": ["no"], "build": 2, "open": "report", "accept": True, "tick": [1]})) == {"brief": {}, "say": "x", "choices": [], **_none}
      and len(arch.parse(json.dumps({"say": "x", "wording": "w" * 5000}))["wording"]) == briefs.QUESTION_CHARS, _p7)
check("architect.parse: a reply that is not the object asked for says what is wrong with it - no object, JSON that does not parse, not an object, no message",
      _unreadable("I would ask about the decision.") == "it holds no JSON object" and _unreadable("") == "it holds no JSON object" and _unreadable('{"say": "x",}').startswith("its JSON does not parse: ")
      and _unreadable('{"brief": {}}') == 'it has no "say"' and _unreadable('{"say": "  "}') == 'it has no "say"' and _unreadable("[1, 2]") == "it holds no JSON object",
      [_unreadable(t) for t in ("x", '{"say": "x",}', '{"brief": {}}', "[1, 2]")])
_ab = arch.block({**_wb, "thinks": "B is better"})
_bf = [{"thread": "7", "run": "8", "when": "2026-03-02", "question": "q1", "passage": "p1"}, {"thread": "7", "run": "9", "when": "2026-03-03", "question": "q2", "passage": "p2"},
       {"thread": "7", "run": "9", "when": "2026-03-03", "question": "q2", "passage": "p3"}]
check("architect.block: the brief as the Pathfinder reads it - every part under the name its reply uses, the lists a line each, an empty part said to be empty, with the version that stands; a line the brief "
      "rests on shows its mark in brackets, with what was found when there is any, and a line not checked shows none. The saved analyses the brief builds on (0308) stand under builds_on, an analysis "
      "to a line under the number the readings gave it - the one a reply builds on it by: said to be empty where readings found some and none is built on, absent where nothing was read; a passage "
      "the person did not accept (a brief of 0307) is not one built on",
      _ab == ("BRIEF (version 4):\ndecision: keep one arm\nthinks: B is better\nrests_on:\n- B looked better [holds - seen in 9 of 12]\n- a count from the data [holds]\nexpects: (empty)\nwould_change: (empty)\n"
              "also_check:\n- the two halves differ\nfixed.comparison: (empty)\nfixed.measure: x\nfixed.period: (empty)")
      and arch.block({"question": "q", "rests_on": [{"text": "said, not checked", "source": "person", "mark": ""}]}).splitlines()[3:5] == ["rests_on:", "- said, not checked"]
      and arch.block({"question": "q"}).splitlines()[:4] == ["BRIEF (version 1):", "decision: (empty)", "thinks: (empty)", "rests_on: (empty)"] and "builds_on" not in arch.block({"question": "q"})
      and arch.block({"question": "q"}, _bf).splitlines()[-1] == "builds_on: (empty)"
      and arch.block({"saved": [{**_bf[1], "accepted": True}, {**_bf[2], "accepted": True}]}, _bf).splitlines()[-2:] == ["builds_on:", '- [2] 2026-03-03 "q2"']
      and arch.block({"saved": [{**_bf[0], "accepted": True}, {**_bf[1], "accepted": True}]}, _bf).splitlines()[-3:] == ["builds_on:", '- [1] 2026-03-02 "q1"', '- [2] 2026-03-03 "q2"']
      and arch.block({"saved": [{**_bf[0], "accepted": True}]}).splitlines()[-2:] == ["builds_on:", '- [-] 2026-03-02 "q1"']
      and arch.block({"saved": [{**_bf[0], "accepted": False}]}, _bf).splitlines()[-1] == "builds_on: (empty)" and arch._numbers(_bf) == {"7/8": 1, "7/9": 2} and arch._numbers(None) == {}, _ab)
_anb = Notebook("arch")
_a0 = _anb.new_run("Does B beat A?"); _a0.status = "answered"; _a0.brief = {"decision": "d", "version": 2}
_a0.report = "B beats A by 3 units. It holds in both halves.\n\n## Against the brief\n- Expected: not met - the gap is 3\n- Would change their mind: seen\n\n## Did not fit\n- The late rows lag.\n- One site reverses."
_a0.brief_outcome = briefs.outcome(_a0.report)
_a1 = _anb.new_run("And on x?", _a0.id); _a1.status = "asked"; _a1.turns.append(Turn(kind="cell", code="1")); _a1.turns.append(Turn(kind="ask", text="The data has no x.\nShall I use y?"))
_a2 = _anb.new_run("Use y.", _a1.id); _a2.status = "framing"; _a2.framing = briefs.version({}, {"question": "Use y.", "decision": "d"}, changed=["from the last brief"])
_ae = arch.earlier(_anb, _a2.id)
check("architect.earlier: the analyses the question follows, oldest first - each one's question and what it found, how the result stood against its brief and what did not fit; where the analyst stopped and "
      "asked, what it asked, on one line; nothing for a question that follows none",
      _ae == ("EARLIER (the analyses this question follows, oldest first):\n[1] Q: Does B beat A?\n    Found: B beats A by 3 units. It holds in both halves.\n"
              "    Against its brief - what they expected: not met; what would change their mind: seen\n    Did not fit: The late rows lag.; One site reverses.\n"
              "[2] Q: And on x?\n    The analyst stopped and asked: The data has no x. Shall I use y?")
      and arch.earlier(_anb, _a0.id) == "" and arch.earlier(_anb, "nowhere") == "", _ae)
_ap = arch.prompt("Use y.", briefs.latest(_a2.framing), [{"who": "architect", "text": "Ready?"}, {"who": "person", "text": "yes"}], data="`df`: 3 rows", before=_ae)
check("architect.prompt: what does not change from one reply to the next comes first - the data's description, the analyses the question follows - then the question, the brief, the conversation under who "
      "said what, and one line asking for the object; without data or earlier analyses those parts are not there, and a conversation not yet begun says so",
      _ap == "DATA:\n`df`: 3 rows\n\n" + _ae + "\n\nQUESTION:\nUse y.\n\n" + arch.block(briefs.latest(_a2.framing)) + "\n\nCONVERSATION:\nPathfinder: Ready?\nPerson: yes\n\nReply with the JSON object."
      and arch.prompt("q", {"question": "q"}, []) == "QUESTION:\nq\n\n" + arch.block({"question": "q"}) + "\n\nCONVERSATION:\n(nothing yet)\n\nReply with the JSON object.", _ap)

def _arch_llm(replies, usage=None):
    seen = []
    def llm(system, user, **kw):
        seen.append((system, user, kw))
        return replies.pop(0), dict(usage or {"cost": 0.004})
    return llm, seen
_xn = Notebook("x"); _xr = _xn.new_run("Is B above A?"); _xr.status = "framing"; _xr.framing = briefs.version({}, {"question": _xr.question})
_llm1, _seen1 = _arch_llm([json.dumps({"brief": {"fixed": {"comparison": "B against A"}}, "say": "What will you do differently depending on the answer?", "choices": ["Keep B", "Keep A"]})])
_f1 = arch.exchange(_llm1, _xn, _xr, None, data="`df`: 3 rows")
check("architect.exchange, its first turn: one call - its instructions, the prompt with the brief as it stands and no conversation, the lowered effort - and the reply taken in: the part it wrote as one more "
      "version, the Pathfinder's, made from the question; its message with its choices in the conversation, with the version that then stands, what the call cost and the call's number; the run's own framing not touched",
      len(_seen1) == 1 and _seen1[0][0] == arch.SYSTEM and _seen1[0][1] == arch.prompt(_xr.question, briefs.latest(_xr.framing), [], "`df`: 3 rows") and _seen1[0][2] == {"effort": ("medium", "low")} == {"effort": arch.EFFORT}
      and [(v["n"], v["by"], v.get("why"), v["changed"]) for v in _f1["versions"]] == [(1, "person", None, []), (2, "architect", "question", ["fixed.comparison"])]
      and _f1["versions"][1]["brief"] == {"fixed": {"comparison": "B against A"}, "question": "Is B above A?"}
      and _f1["turns"] == [{"who": "architect", "text": "What will you do differently depending on the answer?", "choices": ["Keep B", "Keep A"], "v": 2, "cost": 0.004, "call": 1}] and _f1["calls"] == 1
      and len(_xr.framing["versions"]) == 1 and "turns" not in _xr.framing, _f1)
_xr.framing = _f1
_llm2, _seen2 = _arch_llm(["I think the decision is clear.", json.dumps({"brief": {"decision": "Keep B"}, "say": "What do you expect to see?"})])
_f2 = arch.exchange(_llm2, _xn, _xr, "  Keep B  ", data="`df`: 3 rows")
check("architect.exchange, an answer: the person's message joins the conversation the Pathfinder reads, under its own message and the choices it offered; a reply that cannot be read is asked for once "
      "more, with what was wrong with it; the reply kept is written in as a version made from the answer, and its message carries the cost of both calls and the number of the second",
      len(_seen2) == 2 and "CONVERSATION:\nPathfinder: What will you do differently depending on the answer?\n(choices offered: Keep B | Keep A)\nPerson: Keep B\n\nReply with the JSON object." in _seen2[0][1]
      and arch.conversation([{"who": "architect", "text": "One?\n\nOr two?", "choices": []}, {"who": "person", "text": "Two"}]) == "CONVERSATION:\nPathfinder: One?\n\nOr two?\nPerson: Two"
      and _seen2[1][1] == _seen2[0][1] + "\n\nYour last reply could not be read: it holds no JSON object. Reply with the JSON object and nothing else."
      and (_f2["versions"][2]["by"], _f2["versions"][2]["why"], _f2["versions"][2]["changed"], _f2["versions"][2]["brief"]["decision"]) == ("architect", "answer", ["decision"], "Keep B")
      and _f2["turns"][1:] == [{"who": "person", "text": "Keep B"}, {"who": "architect", "text": "What do you expect to see?", "v": 3, "cost": 0.008, "call": 3}] and _f2["calls"] == 3, (_f2["turns"], [u[-120:] for _, u, _ in _seen2]))
_xr.framing = _f2
_llm3, _seen3 = _arch_llm([json.dumps({"say": "The brief is ready: start the analysis, or change a line."})])
_f3 = arch.exchange(_llm3, _xn, _xr, "skip", data="")
check("architect.exchange: a reply that writes nothing makes no version - the message alone joins the conversation, with the version that stands; without a data description the prompt has no DATA part",
      len(_f3["versions"]) == 3 and _f3["turns"][-2:] == [{"who": "person", "text": "skip"}, {"who": "architect", "text": "The brief is ready: start the analysis, or change a line.", "v": 3, "cost": 0.004, "call": 4}]
      and _seen3[0][1].startswith("QUESTION:\nIs B above A?\n\nBRIEF (version 3):\ndecision: Keep B\n"), (_f3["turns"][-2:], _seen3[0][1][:80]))
def _failed(replies, usage=None, run=_xr, text="B above A by 2"):
    llm, seen = _arch_llm(list(replies), usage)
    try:
        arch.exchange(llm, _xn, run, text)
    except arch.Failed as exc:
        return str(exc), exc.calls, round(exc.cost, 4), len(seen)
    return None
_stood = json.dumps(_xr.framing, sort_keys=True)
_xfull = _xn.new_run("q"); _xfull.status = "framing"
_xfull.framing = {"versions": briefs.version({}, {"question": "q"})["versions"], "turns": [{"who": "architect", "text": "?"}] * arch.TURNS_MAX}
_xnear = _xn.new_run("q"); _xnear.status = "framing"
_xnear.framing = {"versions": briefs.version({}, {"question": "q"})["versions"], "turns": [{"who": "architect", "text": "?"}] * (arch.TURNS_MAX - 1) + [{"who": "check", "found": [], "secs": 0.1}] * 3}
check("architect.exchange, no reply to keep: unreadable twice, the reason in words with the two calls and their cost; a reply cut at the token limit says so; a request the model declined is not asked again; a brief "
      "the Pathfinder has replied to two hundred times gets no further call - a round of lookups is not a reply. Nothing of a failed exchange is kept",
      _failed(["no", "still no"]) == ("The Pathfinder's reply could not be read (it holds no JSON object).", 2, 0.008, 2)
      and _failed(['{"say": "x', '{"say": "x'], {"cost": 0.01, "truncated": True}) == ("The Pathfinder's reply could not be read (it was cut off at the token limit).", 2, 0.02, 2)
      and _failed([""], {"cost": 0.0, "declined": "policy"}) == ("The model declined to reply (policy).", 1, 0.0, 1)
      and _failed(["x"], run=_xfull) == ("The Pathfinder has replied 200 times in this brief. Change the brief yourself, or start the analysis.", 0, 0.0, 0) and arch.TURNS_MAX == 200
      and _failed(['{"say": "one more"}'], run=_xnear) is None
      and json.dumps(_xr.framing, sort_keys=True) == _stood, (_failed(["no", "still no"]), _failed([""], {"cost": 0.0, "declined": "policy"}), _failed(["x"], run=_xfull)))
_llm4, _seen4 = _arch_llm([json.dumps({"say": "ok"})])
_f4 = arch.exchange(_llm4, _anb, _a2, "y" * 5000, data="d")
check("architect.exchange: a follow-up's prompt carries the analyses it follows; the person's message is bounded as a question is; a brief that starts from the last one reads it as it stands",
      "\n\n" + arch.earlier(_anb, _a2.id, full=True) + "\n\nQUESTION:\nUse y.\n\nBRIEF (version 1):\ndecision: d\n" in _seen4[0][1] and arch.earlier(_anb, _a2.id, full=True) == _ae.replace("One site reverses.\n", "One site reverses.\n    To open: its report\n")
      and len(_f4["turns"][0]["text"]) == briefs.QUESTION_CHARS and _f4["versions"] == _a2.framing["versions"], _seen4[0][1][:300])
# ---- the saved analyses in the brief and in an exchange (0303, docs/ARCHITECT_DESIGN.md §3.3, §3.7) ----
_FOUND = [{"id": "7/8", "thread": "7", "run": "8", "when": "2026-03-02T10:00:00Z", "kind": "analysis", "question": "Was B above A in spring?", "title": "B led", "marks": ["picked", "routine"],
           "data": {"name": "spring.csv", "period": "2026-03-01 to 2026-05-31", "subject": "subject 1", "person": "First Person", "other": True}, "where": "report", "quote": "B led A by 3 units",
           "note": "The same comparison, a season earlier."},
          {"id": "7/9", "thread": "7", "run": "9", "when": "2026-04-02T10:00:00Z", "kind": "synthesis", "question": "", "title": "Two arms", "marks": [], "data": {"name": "", "period": "", "subject": ""},
           "where": "cell 2", "quote": "gap = b - a", "note": ""}]
_KEPT = [{"thread": "7", "run": "8", "when": "2026-03-02", "question": "Was B above A in spring?", "passage": "B led A by 3 units", "where": "report", "note": "The same comparison, a season earlier.",
          "marks": "picked, routine", "data": "spring.csv", "period": "2026-03-01 to 2026-05-31", "person": "First Person", "other": True},
         {"thread": "7", "run": "9", "when": "2026-04-02", "question": "Synthesis: Two arms", "passage": "gap = b - a", "where": "cell 2"}]
_gf = briefs.gather(None, _FOUND)
_gf2 = briefs.gather(_gf, _FOUND + [dict(_FOUND[0], quote="another passage"), dict(_FOUND[0], thread="9", run="1", id="9/1")])
check("brief.gather (0308): the passages the readings found are kept beside the brief, as the reader found them - each with its run, the day, what was asked - a synthesis by its title - the passage and "
      "where it stands, the reader's note, the run's marks and the data it ran on, with whose it is, and that it is another person's where the host said so. None says it is accepted: the brief builds "
      "on an analysis when the person chooses it. A passage that is there is not added again - the same words from another run are another passage - and the order they were found in stays: the "
      "analyses are numbered by it. What was kept before is not altered",
      _gf == _KEPT and _gf2[:2] == _KEPT and [(x["thread"], x["run"], x["passage"]) for x in _gf2[2:]] == [("7", "8", "another passage"), ("9", "1", "B led A by 3 units")]
      and [[x["passage"] for x in g] for g in briefs.analyses(_gf2)] == [["B led A by 3 units", "another passage"], ["gap = b - a"], ["B led A by 3 units"]]
      and briefs.gather(_gf, [dict(_FOUND[0], note="Said another way.")]) == _gf and briefs.gather(_gf, None) == _gf and briefs.gather("x", []) == [] and briefs.gather(_gf, [])[0] is not _gf[0]
      and "other" not in briefs.gather([], [dict(_FOUND[0], data={**_FOUND[0]["data"], "other": False})])[0] and "other" not in briefs.gather([], [dict(_FOUND[0], data={**_FOUND[0]["data"], "other": "yes"})])[0]
      and "person" not in _gf[1] and all("accepted" not in x for x in _gf2) and len(_gf) == 2, (_gf, _gf2))
_bb = {"question": "q", "decision": "d"}
_b1, _c1 = briefs.build_on(_bb, _gf2, [2])
_b2, _c2 = briefs.build_on(_b1, _gf2, [1, 2, 9, 0, -1, True, "1", 2])
_b3, _c3 = briefs.build_on(_b2, _gf2, [3])
_b4, _c4 = briefs.build_on(_b3, _gf2, [])
check("brief.build_on (0308): the brief builds on the saved analyses a reply names by number - the numbers the readings gave them, from 1 - and on no other: their passages stand under saved, accepted, in "
      "the readings' order, and an analysis named before and not now is built on no longer. Each passage that came is named as the page names it, and `saved` where one went. A number the readings do "
      "not have, a number given twice, a yes given for a number and a number in words are passed over; naming none builds on none; naming what stands changes nothing; the brief passed in is not "
      "altered; what a brief has no room for is left out; a passage a brief of 0307 held unticked is not one built on, and comes as new",
      [(x["run"], x["passage"], x["accepted"]) for x in _b1["saved"]] == [("9", "gap = b - a", True)] and _c1 == ["saved.0"] and _b1["decision"] == "d" and "saved" not in _bb
      and [(x["run"], x["passage"]) for x in _b2["saved"]] == [("8", "B led A by 3 units"), ("8", "another passage"), ("9", "gap = b - a")] and _c2 == ["saved.0", "saved.1"]
      and [(x["thread"], x["run"]) for x in _b3["saved"]] == [("9", "1")] and _c3 == ["saved.0", "saved"]
      and "saved" not in _b4 and _c4 == ["saved"] and briefs.build_on(_bb, _gf2, []) == (_bb, []) and briefs.build_on(_b1, _gf2, [2]) == (_b1, [])
      and briefs.build_on(_bb, None, [1]) == (_bb, []) and briefs.build_on(_bb, _gf2, None) == (_bb, []) and briefs.build_on(_bb, _gf2, [4]) == (_bb, [])
      and briefs.build_on(_bb, _gf2, [True]) == (_bb, []) and briefs.build_on(_bb, _gf2, [0]) == (_bb, []) and briefs.build_on(_bb, _gf2, ["1"]) == (_bb, [])
      and len(briefs.build_on(_bb, [dict(_KEPT[0], passage=f"p{k}") for k in range(14)], [1])[0]["saved"]) == briefs.MAX["saved"] == 10
      and briefs.build_on(_bb, [dict(_KEPT[0], passage=f"p{k}") for k in range(14)], [1])[1] == [f"saved.{k}" for k in range(10)]
      and briefs.build_on({"question": "q", "saved": [dict(_KEPT[0], accepted=False)]}, _gf2, [1])[1] == ["saved.0", "saved.1"], (_b1.get("saved"), _c1, _c2, _c3, _c4))
_f3 = briefs.version(briefs.version(briefs.version({"calls": 2}, {"question": "q0"}), {"question": "q1", "decision": "d1"}, by="architect", changed=["question", "decision"], why="answer"),
                     {"question": "q2", "decision": "d1", "thinks": "t2"}, by="architect", changed=["question", "thinks"], why="answer")
check("brief.latest (0308): the version in use is the last one, or the one the framing names (`at`: the step in use ends on it, analyst/steps.py) - latest() gives its brief under its own number; a "
      "version added is the one in use from then, numbered on from the last; a framing that names a version it does not have - nought, one too many, a yes, a number in words - is read as naming "
      "none. Nothing else puts a version in use: brief.use() is gone",
      briefs.latest({**_f3, "at": 2}) == {"question": "q1", "decision": "d1", "version": 2} and briefs.latest({**_f3, "at": 1}) == {"question": "q0", "version": 1} and briefs.latest(_f3)["version"] == 3
      and "at" not in briefs.version({**_f3, "at": 1}, {"question": "q9"}) and briefs.latest(briefs.version({**_f3, "at": 1}, {"question": "q9"})) == {"question": "q9", "version": 4}
      and all(briefs.latest({**_f3, "at": n}) == briefs.latest(_f3) for n in (7, 0, "2", True, None)) and briefs.latest({}) == {} and briefs.latest(None) == {} and not hasattr(briefs, "use"),
      briefs.latest({**_f3, "at": 2}))
