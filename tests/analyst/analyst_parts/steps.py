# ---- the steps of a brief's conversation (0316, docs/ARCHITECT_DESIGN.md §2.25): what was said or changed, with the reply, is a step; steps branch; a framing holds one way
from analyst import steps
_person = lambda text: {"who": "person", "text": text}                 # noqa: E731
_reply = lambda text, v: {"who": "architect", "text": text, "v": v}    # noqa: E731


def _more(framing, turns=(), brief=None, **also):
    """A framing as the engine leaves it before its steps are counted: turns added, and one more version where a brief is given."""
    out = {**framing, "turns": list(framing.get("turns") or []) + list(turns), **also}
    return briefs.version(out, brief, by="architect", changed=["decision"]) if brief else out


_shape = lambda f: [(x["k"], x["from"], x["v"], x["made"], x["turns"]) for x in f["steps"]]      # noqa: E731
_said = lambda f: [t.get("text") or t["who"] for t in f.get("turns") or []]                    # noqa: E731
_aside = lambda f: {k: [t.get("text") or t["who"] for t in v.get("turns", [])] for k, v in (f.get("aside") or {}).items()}      # noqa: E731
_s1 = steps.take(briefs.version({}, {"question": "q"}))                                                        # a brief just opened
_s2 = steps.take(_more(_s1, [_reply("a1", 2)], {"question": "q", "decision": "d"}))                            # the Pathfinder's first reply, which wrote a part
_s3 = steps.take(_more(_s2, [_person("p2"), _reply("a2", 2), {"who": "check", "found": []}]))                  # the person spoke; a reply that changed nothing and had the data looked up
_s4 = steps.take(_more(_s3, [_reply("a2b", 3)], {"question": "q", "decision": "d", "expects": "e"}))           # the Pathfinder goes on by itself, and writes a part
_s5 = steps.take(briefs.version(_s4, {"question": "q", "decision": "by hand", "expects": "e"}, changed=["decision"]))      # the person changed a line by hand
_s6 = steps.take(_more(_s5, [{"who": "reader", "missing": ["x"], "v": 4}]))                                    # the question read before its analysis
_s7 = steps.take(_more(_s6, [_reply("a4", 5)], {"question": "q2", "decision": "by hand", "expects": "e"}))    # and the Pathfinder's reply to what the reader could not place
check("steps.take (0316): what is added to a framing is counted into a step. A brief just opened is one step, in use, the end of its way; the Pathfinder's first reply is that step's, with the "
      "version it made. Where the person speaks a step follows - their message, the reply, the lookups the reply asked for - and the reply the Pathfinder gives by itself after them is the same "
      "step's: its turns counted on, the version it made listed, the version in use at its end the step's. A line changed by hand - a version, and nothing said - is a step of its own; so is the "
      "question's read, and the Pathfinder's reply to it joins it. A framing with nothing added is left as it is, and the one passed in is never altered",
      (_shape(_s1), _s1["step"], _s1["tip"]) == ([(1, 0, 1, [1], 0)], 1, 1) and _shape(_s2) == [(1, 0, 2, [1, 2], 1)] and (_s2["step"], _s2["tip"]) == (1, 1)
      and _shape(_s3) == [(1, 0, 2, [1, 2], 1), (2, 1, 2, [], 3)] and (_s3["step"], _s3["tip"]) == (2, 2) and _shape(_s4)[-1] == (2, 1, 3, [3], 4) and len(_s4["steps"]) == 2
      and _shape(_s5)[-1] == (3, 2, 4, [4], 0) and _shape(_s6)[-1] == (4, 3, 4, [], 1) and _shape(_s7)[-1] == (4, 3, 5, [5], 2) and (_s7["step"], _s7["tip"], len(_s7["steps"])) == (4, 4, 4)
      and steps.take(_s7) == _s7 and _shape(_s1) == [(1, 0, 1, [1], 0)] and _shape(_s3)[-1] == (2, 1, 2, [], 3) and "aside" not in _s7 and "at" not in _s7,
      (_shape(_s7), _s7["step"], _s7["tip"]))
_b2 = steps.go(_s7, 2)                                                                                         # back to step 2
_b3 = steps.take(_more(_b2, [_person("p5"), _reply("a5", 6)], {"question": "q", "decision": "another way"}))  # the person speaks from there: another way
_b4 = steps.go(_b3, 4)                                                                                         # to the end of the way left
_b5 = steps.go(_b4, 1)                                                                                         # to the first step
_b6 = steps.take(_more(steps.go(_b3, 1), [_person("p6"), _reply("a6", 2)]))                                    # and the person speaks from the first step: a third way, which leaves the step where the other two part
check("steps.go (0316): the framing with another step in use. It holds that step's way and nothing of the others: the turns up to the step's end, and the version of the brief that stood there "
      "as the one in use; what the steps off the way hold is set aside, by step. What is said from there is a step that follows the one gone to - the steps that followed it before stay, set "
      "aside - and the next version is counted on from the last. Going to a step on the other way brings its turns back and sets the new ones aside. The way being walked ends where it did "
      "while the step gone to is on it, so the page's arrow forward finds the steps left; a step off that way has its own end, where the newest steps after it lead - from the step where "
      "two ways part, the one made last. Going there and back "
      "leaves the framing as it was; a step the framing does not have - nought, one too many, a yes, a number in words - changes nothing, nor does the one in use",
      (_b2["step"], _b2["tip"], _b2["at"], _said(_b2), _aside(_b2)) == (2, 4, 3, ["a1", "p2", "a2", "check", "a2b"], {"4": ["reader", "a4"]}) and briefs.latest(_b2)["version"] == 3
      and _shape(_b3)[-1] == (5, 2, 6, [6], 2) and (_b3["step"], _b3["tip"]) == (5, 5) and "at" not in _b3 and _said(_b3) == ["a1", "p2", "a2", "check", "a2b", "p5", "a5"]
      and _aside(_b3) == {"4": ["reader", "a4"]} and [x["n"] for x in _b3["versions"]] == [1, 2, 3, 4, 5, 6]
      and (_b4["step"], _b4["tip"], _b4["at"], _said(_b4), _aside(_b4)) == (4, 4, 5, ["a1", "p2", "a2", "check", "a2b", "reader", "a4"], {"5": ["p5", "a5"]})
      and (_b5["step"], _b5["tip"], _b5["at"], _said(_b5)) == (1, 4, 2, ["a1"]) and sorted(_b5["aside"]) == ["2", "4", "5"]
      and [steps.go(_b5, n)["tip"] for n in (2, 3, 4)] == [4, 4, 4] and steps.go(_b5, 5)["tip"] == 5 and steps.go(steps.go(_b5, 5), 2)["tip"] == 5
      and _shape(_b6)[-1] == (6, 1, 2, [], 2) and (_b6["step"], _b6["tip"]) == (6, 6) and [steps.go(_b6, n)["tip"] for n in (1, 2, 3, 4, 5)] == [6, 5, 4, 4, 5]
      and steps.go(steps.go(_b3, 1), 5) == _b3 and steps.go(steps.go(steps.go(_b3, 4), 3), 5) == _b3
      and all(steps.go(_b3, n) == _b3 for n in (0, 6, -1, True, "2", None, 2.0, 5)) and _shape(steps.go(_b3, 1)) == _shape(_b3),
      (_said(_b2), _aside(_b2), _b3.get("tip"), _b4.get("at"), _said(_b5)))
_m1 = steps.take({**_more(_s3, [{"who": "memory", "found": []}]), "found": [{"passage": "p1"}, {"passage": "p2"}], "proposed": 1})      # a reading in step 2: two passages; and a proposal made by then
_m2 = steps.take({**_more(_m1, [_person("p3"), {"who": "memory", "found": []}]), "found": _m1["found"] + [{"passage": "p3"}], "proposed": 2})
_m3 = steps.go(_m2, 2)
_d1 = steps.take(_more(steps.go(_s7, 2), [{"who": "draft", "drawn": []}]))      # at a step that has steps after it, something is added and nobody spoke: a draft drawn again
check("steps (0316), what else belongs to a way: the passages its readings found and the count of what the Pathfinder had proposed. A step holds the passages found in it; going back before a "
      "reading sets its passages aside with its turns, and the count is the one that stood then - going forward again brings them back. And what was is not changed: where the step in use has "
      "a step after it, what is added - a draft drawn again, nobody having spoken - is a step of its own, which follows it",
      [(x["found"], x["proposed"]) for x in _m2["steps"]] == [(0, 0), (2, 1), (1, 2)] and (_m3["found"], _m3["proposed"]) == ([{"passage": "p1"}, {"passage": "p2"}], 1)
      and _m3["aside"]["3"]["found"] == [{"passage": "p3"}] and (steps.go(_m3, 1)["found"], steps.go(_m3, 1)["proposed"]) == ([], 0)
      and steps.go(_m3, 1)["aside"]["2"]["found"] == _m3["found"] and steps.go(steps.go(_m3, 1), 3) == _m2
      and _shape(_d1)[-1] == (5, 2, 3, [], 1) and (_d1["step"], _d1["tip"]) == (5, 5) and _said(_d1)[-2:] == ["a2b", "draft"] and _aside(_d1) == {"4": ["reader", "a4"]},
      ([(x["found"], x["proposed"]) for x in _m2["steps"]], _m3.get("aside"), _shape(_d1)[-1]))
_legacy = {"versions": [{"n": n, "brief": {"question": "q"}} for n in (1, 2, 3)], "at": 2, "found": [{"passage": "p"}], "proposed": 1,
        "turns": [_reply("a", 2), _person("p"), _reply("b", 2), {"who": "version", "v": 1}, _person("p2"), {"who": "memory", "found": [], "v": 1}, _reply("c", 3),
                   _person("p3"), {"who": "check", "found": []}]}
check("steps, a framing kept before them (0316): one way, a step to a version. An exchange - the person's message with what followed it, the word that they went to another version before "
      "it - stands whole in one step: that of the last version made by then - an exchange that names no version too - so the conversation keeps its order; the passages found stand with "
      "the first reading. The step in use is the version the framing names - the last, where it names one it does not have - the way ends on the last, and going back sets the later "
      "steps aside as in any other framing. A framing that holds nothing is one step. way() is the steps "
      "from the first to one, in order - none for a step that is not there; said() is every turn, those set aside after those of the way",
      [(x["k"], x["from"], x["v"], x["made"], x["turns"], x["found"], x["proposed"]) for x in steps.take(_legacy)["steps"]] == [(1, 0, 1, [1], 0, 0, 1), (2, 1, 2, [2], 3, 0, 1), (3, 2, 3, [3], 6, 1, 1)]
      and (steps.take(_legacy)["step"], steps.take(_legacy)["tip"]) == (2, 3) and "steps" not in _legacy
      and (_said(steps.go(_legacy, 1)), steps.go(_legacy, 1)["at"], _aside(steps.go(_legacy, 1))) == ([], 1, {"2": ["a", "p", "b"], "3": ["version", "p2", "memory", "c", "p3", "check"]})
      and steps.go(_legacy, 1)["aside"]["3"]["found"] == [{"passage": "p"}] and "found" not in steps.go(_legacy, 1)["aside"]["2"] and steps.go(_legacy, 1)["found"] == []
      and steps.take({})["steps"] == steps.take(None)["steps"] == [{"k": 1, "from": 0, "v": 1, "made": [1], "turns": 0, "found": 0, "proposed": 0}]
      and [(steps.take({**_legacy, "at": at})["step"], "at" in steps.take({**_legacy, "at": at})) for at in (9, 0, True, "2", 3)] == [(3, False)] * 5
      and [x["k"] for x in steps.way(_b3["steps"], 5)] == [1, 2, 5] and steps.way(_b3["steps"], 9) == [] and steps.way(_b3["steps"], 0) == []
      and [t.get("text") or t["who"] for t in steps.said(_b3)] == ["a1", "p2", "a2", "check", "a2b", "p5", "a5", "reader", "a4"] and steps.said({}) == [] and steps.said(None) == [],
      ([(x["k"], x["turns"], x["found"]) for x in steps.take(_legacy)["steps"]], _aside(steps.go(_legacy, 1))))
import random as _rnd
_rnd.seed(316)
_walk, _mine, _n, _held_true = steps.take(briefs.version({}, {"question": "q"})), {}, 0, True
for _ in range(400):                                   # a long walk: steps taken and gone to at random
    if _rnd.random() < 0.4:
        _walk = steps.go(_walk, _rnd.randint(1, len(_walk["steps"])))
    else:
        _n, _before, _kind = _n + 1, len(_walk["steps"]), _rnd.choice(["say", "say", "hand", "goes on"])
        _new = [_person(f"p{_n}"), _reply(f"a{_n}", 0)] if _kind == "say" else [_reply(f"g{_n}", 0)] if _kind == "goes on" else []
        _walk = steps.take(briefs.version(_walk, {"question": f"q{_n}"}, changed=["question"]) if _kind == "hand" else _more(_walk, _new))
        _mine.setdefault(len(_walk["steps"]) if len(_walk["steps"]) > _before else _walk["step"], []).extend(t["text"] for t in _new)
    _way = steps.way(_walk["steps"], _walk["step"])
    _held_true = (_held_true and sum(x["turns"] for x in _way) == len(_walk.get("turns") or []) and _said(_walk) == [t for x in _way for t in _mine.get(x["k"], [])]
                  and briefs.latest(_walk)["version"] == _way[-1]["v"] and _walk["step"] in [x["k"] for x in steps.way(_walk["steps"], _walk["tip"])]
                  and sorted(t["text"] for t in steps.said(_walk)) == sorted(t for texts in _mine.values() for t in texts))
check("steps, a long walk (0316): four hundred moves at random - the person speaks, changes a line by hand, the Pathfinder goes on by itself, the person goes to any step. After every one the "
      "framing holds the turns of the way to the step in use, each step's own in order, and the version that stood at its end; every turn ever said is held once, on the way or set aside; and "
      "the step in use is on the way being walked. At the end every step's way is as it was said",
      _held_true and len(_walk["steps"]) > 100 and len({x["from"] for x in _walk["steps"]}) < len(_walk["steps"]) - 20
      and all(_said(steps.go(_walk, x["k"])) == [t for y in steps.way(_walk["steps"], x["k"]) for t in _mine.get(y["k"], [])] for x in _walk["steps"]),
      (len(_walk["steps"]), _walk["step"], _walk["tip"]))
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures", "steps.json"), encoding="utf-8") as _fh:
    _fx = json.load(_fh)
_MOVED = ("step", "tip", "at", "turns", "aside")      # what differs in a framing with another step in use
_rest = lambda f: {key: value for key, value in f.items() if key not in _MOVED}      # noqa: E731
_th = _fx["then"]
_from = steps.go(_fx["framing"], _th["from"])
_after = steps.take(briefs.version({**_from, "turns": _from["turns"] + _th["turns"], "calls": _from["calls"] + 1}, _th["brief"], by="architect", changed=_th["changed"], why="answer"))
check("steps, the fixture the page's suite shares (0316; tests/analyst/fixtures/steps.json): a conversation that went one way, came back and went another. The framing is one the engine leaves "
      "as it is, and with each of its steps in use it is what the file says - the step, the end of its way, the version in use, the turns of its way and what is set aside - with nothing else "
      "changed. The person speaking once more from the step they had gone back to is one more step that follows it: the framing after is the file's too. The page is held to the same file "
      "(test_architect.js): the two say the same of a step gone to",
      steps.take(_fx["framing"]) == _fx["framing"] and sorted(_fx["go"]) == [str(x["k"]) for x in _fx["framing"]["steps"]] and len({x["from"] for x in _fx["framing"]["steps"]}) < len(_fx["framing"]["steps"])
      and all({key: got[key] for key in _MOVED if key in got} == _fx["go"][k] and _rest(got) == _rest(_fx["framing"]) for k, got in ((k, steps.go(_fx["framing"], int(k))) for k in _fx["go"]))
      and _after == _th["framing"] and _shape(_after)[-1] == (7, 2, 6, [6], 2) and (_after["step"], _after["tip"], sorted(_after["aside"])) == (7, 7, ["3", "4", "6"]),
      ([k for k in _fx["go"] if {key: value for key, value in steps.go(_fx["framing"], int(k)).items() if key in _MOVED} != _fx["go"][k]], _after == _th["framing"]))
_rb = {"question": "q", "decision": "d", "saved": [dict(x, accepted=False) for x in _KEPT]}
_ticked = {**_rb, "saved": [dict(_KEPT[0], accepted=True), dict(_KEPT[1], accepted=False)]}
_wpass = [dict(_KEPT[0], accepted=True), dict(_KEPT[1], accepted=True), dict(_KEPT[0], passage="gap = b - a", where="cell 1", accepted=True),
          {"thread": "7", "run": "10", "when": "2026-05-02", "question": "And the third arm?", "accepted": True}]      # three analyses: the first with two passages, the last with none
check("brief.agreed: the analyst receives the passages the person accepted and no other - accepted only where that is said outright; its BRIEF block gives a numbered line for each analysis they come from, "
      "with its day, what was asked and the data - and that it is another person's data, never whose - then each passage with where it stands there. Two passages of one analysis are one line, wherever "
      "they stand in the brief; an analysis named without a passage is a line too; a passage that names no run stands alone",
      briefs.agreed(_ticked)["saved"] == [dict(_KEPT[0], accepted=True)] and "saved" not in briefs.agreed(_rb) and "saved" not in briefs.agreed({**_rb, "saved": [dict(_KEPT[0], accepted="yes"), dict(_KEPT[1], accepted=1)]})
      and [x["accepted"] for x in briefs.normalise({"question": "q", "saved": [dict(_KEPT[0], accepted="yes"), {"passage": "p"}]})["saved"]] == [False, False]
      and briefs.render(briefs.agreed(_ticked)).splitlines()[-2:] == [_SAVED_HEAD,
                                                                       '1. 2026-03-02 "Was B above A in spring?" (spring.csv, 2026-03-01 to 2026-05-31, another person\'s data): in its report "B led A by 3 units"']
      and briefs.render(briefs.agreed({**_rb, "saved": _wpass})).splitlines()[-3:] == [
          '1. 2026-03-02 "Was B above A in spring?" (spring.csv, 2026-03-01 to 2026-05-31, another person\'s data): in its report "B led A by 3 units"; in its cell 1 "gap = b - a"', '2. 2026-04-02 "Synthesis: Two arms": in its cell 2 "gap = b - a"',
          '3. 2026-05-02 "And the third arm?"']
      and [[x["passage"] for x in a] for a in briefs.analyses([{"passage": "p1"}, {"passage": "p2", "thread": "7"}, {"thread": "7", "run": "8", "passage": "p3"}, {"thread": "7", "run": "9", "passage": "p4"},
                                                               {"thread": "7", "run": "8", "passage": "p5"}, {"thread": "6", "run": "8", "passage": "p6"}])] == [["p1"], ["p2"], ["p3", "p5"], ["p4"], ["p6"]]
      and "First Person" not in briefs.render(briefs.agreed(_ticked)) and "another person" not in briefs.render(briefs.agreed({**_rb, "saved": [dict(_KEPT[1], accepted=True)]}))
      and "other" not in briefs.normalise({"question": "q", "saved": [dict(_KEPT[0], other="yes")]})["saved"][0]
      and briefs.agreed(briefs.build_on(_bb, _gf, [1])[0])["saved"] == [dict(_KEPT[0], accepted=True)],      # what a reply builds on is what the analyst receives
      briefs.render(briefs.agreed(_ticked)).splitlines()[-2:])
_RESULT = {"found": _FOUND, "across": {"topic": "How the gap was taken", "groups": [{"label": "B minus A", "runs": [{"run": "7/8"}, {"run": "7/9"}]}, {"label": "the ratio", "runs": [{"run": "5/6"}]}]},
           "dropped": 1, "coverage": {"runs": 12, "judged": 9, "not_read": {"older": 3}}, "steps": [], "calls": {"reader": 3, "pieces": 2}, "cost": 0.07123, "seconds": 41.26, "failed": ""}
_asked_of = []


def _recall_of(result):
    def recall(question, brief_text):
        _asked_of.append((question, brief_text))
        return result
    return recall


_mn = Notebook("m"); _mr = _mn.new_run("Is B above A?"); _mr.status = "framing"; _mr.framing = briefs.version({}, {"question": _mr.question, "decision": "keep one arm"})
_llm5, _seen5 = _arch_llm([json.dumps({"say": "I am looking in your saved analyses.", "recall": True, "brief": {"thinks": "B is better"}}), json.dumps({"say": "I am looking once more.", "recall": True}),
                           json.dumps({"say": "You looked at this twice."})])
_mr.framing = arch.exchange(_llm5, _mn, _mr, "Go on.", data="d", recall=_recall_of(_RESULT), saved=12)
_t5, _n5 = _mr.framing["turns"], _mr.framing["saved"]
check("architect.exchange, the saved analyses: the Pathfinder is told how many there are, where there are any, and the framing keeps the number; where the reply asks, they are read with the question and "
      "the brief as the Pathfinder reads it; what was found is the conversation's last turn - the passages, what was found across, how many runs there are and how many were read, what was dropped, "
      "the seconds and the cost - and is kept beside the brief (0308): the brief itself does not change, and a reading makes no version",
      [t["who"] for t in _t5] == ["person", "architect", "memory"] and _n5 == 12 and _asked_of == [("Is B above A?", "BRIEF (version 1):\ndecision: keep one arm\nthinks: B is better\nrests_on: (empty)\nexpects: (empty)\n"
                                                                                                      "would_change: (empty)\nalso_check: (empty)\nfixed.comparison: (empty)\nfixed.measure: (empty)\nfixed.period: (empty)")]
      and _t5[2] == {"who": "memory", "found": [{"id": "7/8", "when": "2026-03-02", "question": "Was B above A in spring?", "where": "report", "quote": "B led A by 3 units", "note": "The same comparison, a season earlier."},
                                                 {"id": "7/9", "when": "2026-04-02", "question": "Synthesis: Two arms", "where": "cell 2", "quote": "gap = b - a", "note": ""}],
                     "across": _RESULT["across"], "of": 12, "read": 9, "dropped": 1, "failed": "", "secs": 41.3, "cost": 0.0712, "v": 2}
      and [(v["n"], v["by"], v.get("why"), v["changed"]) for v in _mr.framing["versions"][1:]] == [(2, "architect", "answer", ["thinks"])]
      and _mr.framing["found"] == _KEPT and "saved" not in briefs.latest(_mr.framing) and _t5[1]["v"] == 2 and _seen5[0][1].startswith("DATA:\nd\n\nSAVED: 12\n\nQUESTION:\nIs B above A?\n\nBRIEF (version 1):"), (_t5, _asked_of))
_mr.framing = arch.exchange(_llm5, _mn, _mr, None, data="d", recall=_recall_of(_RESULT))
check("architect.exchange: the next exchange reads what was found - an analysis to a line under its number, with its day, what was asked and its passages, each with where it stands; then the count to "
      "each way across them - and under the brief that it builds on none of them yet; whose data an analysis ran on is not said, which the framing keeps for the person. A reply that asks again before "
      "the person has spoken gets no second reading: it is told so at once and asked again, and what it then says is the message kept, with both calls counted; with nothing saved the Pathfinder is "
      "told nothing of it, and the framing says none",
      "\n\nCONVERSATION:\nPerson: Go on.\nPathfinder: I am looking in your saved analyses.\nSaved analyses (12 saved, 9 read through):\n"
      '[1] 2026-03-02 "Was B above A in spring?": in its report "B led A by 3 units" - The same comparison, a season earlier.\n[2] 2026-04-02 "Synthesis: Two arms": in its cell 2 "gap = b - a"\n'
      "Across them - How the gap was taken: 2 x B minus A; 1 x the ratio\n\nReply with the JSON object." in _seen5[1][1]
      and "\nfixed.period: (empty)\nbuilds_on: (empty)\n\nCONVERSATION:" in _seen5[1][1]
      and len(_asked_of) == 1 and [t["who"] for t in _mr.framing["turns"]] == ["person", "architect", "memory", "architect"] and "SAVED" not in _seen5[1][1] and _mr.framing["saved"] == 0
      and len(_seen5) == 3 and _seen5[2][1] == _seen5[1][1] + "\n\nYour last reply asked for what cannot be done now: a reading of the saved analyses - they were read since the person last spoke. Nothing was started. "
                                                                 "Reply again without asking for it, and do not tell the person that it is under way."
      and _mr.framing["turns"][-1] == {"who": "architect", "text": "You looked at this twice.", "v": 2, "cost": 0.008, "call": 3} and _mr.framing["calls"] == 3
      and "First Person" not in _seen5[1][1] and _mr.framing["found"][0]["person"] == "First Person"
      and "SAVED: 3" in arch.prompt("q", {}, [], data="d", before="EARLIER (x)", saved=3).split("\n\n")[2], _seen5[1][1][-900:])
_llm6, _seen6r = _arch_llm([json.dumps({"say": "Looking again.", "recall": True})] * 5)
_mr.framing = arch.exchange(_llm6, _mn, _mr, "Look again.", data="d", recall=_recall_of({**_RESULT, "found": _FOUND[:1] + [dict(_FOUND[0], quote="one more passage")], "across": None}))
_again = ([t["who"] for t in _mr.framing["turns"]][-3:], len(_asked_of), len(_mr.framing["versions"]), [x["passage"] for x in _mr.framing["found"]])
for _said in ("And once more.", "And again."):
    _mr.framing = arch.exchange(_llm6, _mn, _mr, _said, data="d", recall=_recall_of(_RESULT))
_fourth = ([t["who"] for t in _mr.framing["turns"]][-3:], len(_asked_of))
_mr.framing = arch.exchange(_llm6, _mn, _mr, "A fifth time.", data="d", recall=_recall_of(_RESULT))
check("architect.exchange, the bounds of reading: after the person's next message the saved analyses are read once more - what a reading finds again is kept once, what it finds new joins what was "
      "found, and still no version is made - and a brief gets four readings in all: a fifth is not made. From then on the Pathfinder is told with every prompt that no reading can be made, and why; a "
      "reply that asks all the same is told again and asked once more, and what it still asks for is not done. Nothing but a reply asks for a reading: the person's own button is gone (0308). "
      "From the second reading on the reader's brief says what the brief builds on - nothing yet",
      _again == (["person", "architect", "memory"], 2, 2, ["B led A by 3 units", "gap = b - a", "one more passage"]) and _fourth == (["person", "architect", "memory"], 4)
      and "builds_on" not in _asked_of[0][1] and all(b.endswith("\nfixed.period: (empty)\nbuilds_on: (empty)") for _, b in _asked_of[1:])
      and [t["who"] for t in _mr.framing["turns"]][-2:] == ["person", "architect"] and len(_asked_of) == 4 and arch.READINGS == 4 and len(_seen6r) == 5
      and all("SAVED" not in u for _, u, _ in _seen6r)                       # these exchanges name no saved analyses: the line is the next check's
      and _seen6r[4][1] == _seen6r[3][1] + "\n\n" + arch.NOT_DONE.format(what="a reading of the saved analyses - they were read 4 times for this brief, and that is the most")
      and arch._unread(None, []) == "nothing here reads them" and arch._unread(len, [{"who": "memory"}] * 4 + [{"who": "person"}]) == arch.READ_ALL
      and arch._unread(len, [{"who": "memory"}, {"who": "architect"}]) == arch.READ_SINCE and arch._unread(len, [{"who": "memory"}, {"who": "person"}, {"who": "architect"}]) == ""
      and arch.prompt("q", {}, [], saved=3, unread=arch.READ_ALL).startswith("SAVED: 3 (no reading can be made now: they were read 4 times for this brief, and that is the most)\n\nQUESTION:")
      and arch.prompt("q", {}, [], saved=0, unread=arch.READ_ALL).startswith("QUESTION:") and "asked" not in arch.exchange.__code__.co_varnames[:arch.exchange.__code__.co_argcount],
      (_again, _fourth, len(_asked_of), len(_seen6r)))
del _asked_of[:]
_fn = Notebook("f"); _f0 = _fn.new_run("Is B above A?"); _f0.status = "answered"; _f0.report = "# B is above A\n\nBy 3."
_f1 = _fn.new_run("And C?", _f0.id); _f1.status = "framing"; _f1.framing = briefs.version({}, {"question": _f1.question})
_llm7, _seen7 = _arch_llm([json.dumps({"say": "Ready.", "recall": True}), json.dumps({"say": "You asked this in spring."}), json.dumps({"say": "Ready."})])
_f1.framing = _g1 = arch.exchange(_llm7, _fn, _f1, "Go on.", data="d", recall=_recall_of(_RESULT))
_f1.framing = _g2 = arch.exchange(_llm7, _fn, _f1, None, data="d", recall=_recall_of(_RESULT))
_g5 = arch.exchange(_llm7, _mn, _mn.new_run("q"), "Go on.", data="d")
check("architect.exchange, a question that follows an analysis (0307): the Pathfinder's own request for a reading is carried out as on any other question - in a live run it had been passed over without a word, "
      "and the Pathfinder went on saying it was looking; the next exchange, with nothing said, reads what was found and replies. With nothing to read them, a reply is a reply like any other",
      [t["who"] for t in _g1["turns"]] == ["person", "architect", "memory"] and _asked_of[0][0] == "And C?" and _g1["found"] == _KEPT and len(_g1["versions"]) == 1 and _g1["turns"][-1]["v"] == 1
      and "\n    Found: By 3.\n\nLAST REPORT (of [1] under EARLIER, as written up):\n# B is above A\n\nBy 3.\n\nQUESTION:\nAnd C?" in _seen7[0][1]
      and [t["who"] for t in _g2["turns"]][-2:] == ["memory", "architect"] and _g2["calls"] == 2 and "Pathfinder: Ready.\nSaved analyses (12 saved, 9 read through):\n[1] 2026-03-02" in _seen7[1][1]
      and len(_asked_of) == 1 and [t["who"] for t in _g5["turns"]] == ["person", "architect"],
      ([t["who"] for t in _g1["turns"]], [t["who"] for t in _g2["turns"]], len(_asked_of)))
_none_found = arch.recalled({"who": "memory", "found": [], "across": None, "of": 12, "read": 0, "failed": ""}, {})
check("architect.recalled: nothing found is said in a line, and a reading that was not made says why; a reply asks for the saved analyses only by saying so outright. Two passages of one analysis are "
      "one line under its number (0308); an analysis the numbers do not name stands under a dash",
      _none_found == ["Saved analyses (12 saved, 0 read through): nothing in them bears on it."]
      and [arch.parse(json.dumps({"say": "x", "recall": r}))["recall"] for r in (True, "true", 1, "yes", None, False)] == [True, False, False, False, False, False]
      and arch.recalled({"who": "memory", "found": [], "failed": "The person skipped it."}, {}) == ["Saved analyses: not read - The person skipped it."]
      and arch._recall({"failed": "The person skipped it."}) == {"who": "memory", "found": [], "across": None, "of": 0, "read": 0, "dropped": 0, "failed": "The person skipped it.", "secs": 0.0, "cost": 0.0}
      and arch.recalled(arch._recall(_RESULT), {})[1] == '[-] 2026-03-02 "Was B above A in spring?": in its report "B led A by 3 units" - The same comparison, a season earlier.'
      and arch.recalled(arch._recall({**_RESULT, "found": [_FOUND[0], _FOUND[1], dict(_FOUND[0], quote="and more", where="cell 3", note="")]}), {"7/8": 4, "7/9": 5})[1:3] == [
          '[4] 2026-03-02 "Was B above A in spring?": in its report "B led A by 3 units" - The same comparison, a season earlier.; in its cell 3 "and more"', '[5] 2026-04-02 "Synthesis: Two arms": in its cell 2 "gap = b - a"']
      and "left" not in arch._recall(_RESULT) and len(arch._recall(_RESULT)["found"]) == 2, _none_found)
# ---- 0395: a reading brings the figures agreed for an analysis it found - the Pathfinder reads them under the analysis
_mfig = ['"The gap by month" - a line chart; x: month', '"Both arms" - box plots']
_mres = arch._recall({**_RESULT, "found": [dict(_FOUND[0], figures=_mfig), dict(_FOUND[0], quote="and more", figures=_mfig), dict(_FOUND[1], figures=[]), dict(_FOUND[1], quote="x = 1", figures="none")]})
_mlines = arch.recalled(_mres, {"7/8": 1, "7/9": 2})
check("a reading brings the figures agreed for an analysis it found (0395): the turn keeps them by the analysis' id, in words, three at most - nothing for an analysis that had none, or where the host gave "
      "no list - and the Pathfinder reads them under the analysis, numbered, as it reads those of an analysis the question follows; a turn kept before has none, and reads as it did",
      _mres["figures"] == {"7/8": _mfig} and "figures" not in arch._recall(_RESULT) and arch._recall({**_RESULT, "found": [dict(_FOUND[0], figures=["a", "b", "c", "d"])]})["figures"] == {"7/8": ["a", "b", "c"]}
      and _mlines[1:5] == ['[1] 2026-03-02 "Was B above A in spring?": in its report "B led A by 3 units" - The same comparison, a season earlier.; in its report "and more" - The same comparison, a season earlier.',
                           "    Figures agreed with the person:", '    1. "The gap by month" - a line chart; x: month', '    2. "Both arms" - box plots']
      and _mlines[5].startswith('[2] 2026-04-02 "Synthesis: Two arms": in its cell 2 "gap = b - a"') and not any("Figures agreed" in line for line in _mlines[5:])
      and arch.recalled({**arch._recall(_RESULT), "figures": {"9/9": ["x"]}}, {}) == arch.recalled(arch._recall(_RESULT), {})
      and "\n    Figures agreed with the person:\n    1. " in arch.conversation([_mres], {"7/8": 1, "7/9": 2}), (_mres.get("figures"), _mlines))
del _asked_of[:]
