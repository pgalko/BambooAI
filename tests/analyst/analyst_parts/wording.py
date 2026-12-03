# ---- 0308 (docs/ARCHITECT_DESIGN.md §2.18): the question evolves. A wording the Pathfinder gives is written at once, as one more version: the person sees the question change, changes it by hand or
# ---- goes back to an earlier version. Nothing the reply writes under the brief's own question is kept, and nothing waits to be taken
_WORDING = "Plot x against z for two starts, a small step apart.\nShow where they part."
_sbn = Notebook("q"); _sbr = _sbn.new_run("Plot the thing"); _sbr.status = "framing"; _sbr.framing = briefs.version({}, {"question": _sbr.question})
_llm8, _seen8 = _arch_llm([json.dumps({"say": "I have put that into the question. Is that what you mean?", "wording": "  Plot x   against z for two starts, a small step apart.\n Show where they part.  ",
                                       "choices": ["Yes, that is it", "Change something"], "brief": {"question": "Sneaked in", "thinks": "it parts"}}),
                           json.dumps({"say": "Good.", "brief": {"question": "Sneaked in again", "expects": "they part"}}), json.dumps({"say": "The same again.", "wording": _WORDING}),
                           json.dumps({"say": "Then like this.", "wording": "Plot x against y.", "recall": True}), json.dumps({"say": "Noted."})])
_sbr.framing = _sb1 = arch.exchange(_llm8, _sbn, _sbr, "The one with two starts")
_sbr.framing = _sb2 = arch.exchange(_llm8, _sbn, _sbr, "Yes, that is it")
_sbr.framing = _sb3 = arch.exchange(_llm8, _sbn, _sbr, "Say it again")
_sbr.framing = _sb4 = arch.exchange(_llm8, _sbn, _sbr, "Rather against y", recall=_recall_of(_RESULT))
check("architect.exchange, the wording (0308): a wording the reply gives is the question from that reply on - one more version of the Pathfinder's, with the reply's other parts - its lines kept as a "
      "question's are, and the message that worded it keeps the wording. What the reply writes under the brief's own question is never kept. A reply without a wording leaves the question; a wording "
      "that says what the question says changes nothing, and its message keeps none. The saved analyses are read with the question as it then stands. Nothing waits for the person: a reply's "
      "`accept` is read no longer, and the engine has no pending()",
      briefs.latest(_sb1)["question"] == _WORDING and briefs.latest(_sb1)["thinks"] == "it parts" and sorted(_sb1["versions"][-1]["changed"]) == ["question", "thinks"]
      and (_sb1["versions"][-1]["by"], _sb1["versions"][-1]["n"]) == ("architect", 2) and _sb1["turns"][-1]["wording"] == _WORDING and _sb1["turns"][-1]["v"] == 2
      and briefs.latest(_sb2)["question"] == _WORDING and briefs.latest(_sb2)["expects"] == "they part" and _sb2["versions"][-1]["changed"] == ["expects"] and "wording" not in _sb2["turns"][-1]
      and len(_sb3["versions"]) == 3 and "wording" not in _sb3["turns"][-1] and briefs.latest(_sb3)["question"] == _WORDING
      and briefs.latest(_sb4)["question"] == "Plot x against y." and _sb4["turns"][-2]["wording"] == "Plot x against y." and _asked_of[0][0] == "Plot x against y."
      and [t["who"] for t in _sb4["turns"]][-2:] == ["architect", "memory"] and _sb4["versions"][-1]["changed"] == ["question"]
      and not hasattr(arch, "pending") and "accept" not in arch.parse('{"say": "x", "accept": true}'),
      ([v["changed"] for v in _sb4["versions"]], [t.get("wording") for t in _sb4["turns"]]))
_sbr.framing = _sb5 = arch.exchange(_llm8, _sbn, _sbr, None)
check("architect.prompt, the wording: the Pathfinder reads the question as it stands, with how it was first asked where the wording has changed since; under a message of its own that worded the "
      "question, the question as it was written then, above the choices it offered - and under no other message",
      _seen8[4][1].startswith("QUESTION:\nPlot x against y.\n(first asked as: Plot the thing)\n\nBRIEF (version 4):")
      and ("CONVERSATION:\nPerson: The one with two starts\nPathfinder: I have put that into the question. Is that what you mean?\n(the question was written as: " + _WORDING + ")\n(choices offered: Yes, that is it | Change something)\nPerson: Yes, that is it\n"
           "Pathfinder: Good.\nPerson: Say it again\nPathfinder: The same again.\nPerson: Rather against y\nPathfinder: Then like this.\n(the question was written as: Plot x against y.)\nSaved analyses (") in _seen8[4][1]
      and "(first asked as" not in _seen8[0][1] and arch.prompt("q", {}, [], first="q") == arch.prompt("q", {}, []) and "(first asked as: an older one)" in arch.prompt("q", {}, [], first="an older one"),
      _seen8[4][1][-1300:])
_vn = Notebook("v"); _vr = _vn.new_run("q0"); _vr.status = "framing"; _vr.framing = {k: v for k, v in _f3.items() if k != "calls"}
_llm9, _seen9 = _arch_llm([json.dumps({"say": "Noted.", "brief": {"expects": "e"}}), json.dumps({"say": "Yes."}), json.dumps({"say": "Still."}), json.dumps({"say": "On."}), json.dumps({"say": "Up."}),
                           json.dumps({"say": "x"}), json.dumps({"say": "Looking.", "recall": True})])
_vr.framing = _v1 = arch.exchange(_llm9, _vn, _vr, "From the second one", step=2)          # the person went back to step 2 and answers: the reply's change is made to its brief
_vr.framing = _v2 = arch.exchange(_llm9, _vn, _vr, "And the first", step=1)                # back to step 1, a reply that changes nothing
_vr.framing = _v3 = arch.exchange(_llm9, _vn, _vr, "Again", step=5)                        # the step in use, named
_vr.framing = _v4 = arch.exchange(_llm9, _vn, _vr, "No step said")                         # the page says none: the conversation goes on from the one in use
_v5 = arch.exchange(_llm9, _vn, _vr, "The last", step=4)                                   # to the step left, and on from it
_v6 = arch.exchange(_llm9, _vn, _vr, "x", step=99)                                         # a step the framing does not have
_v7 = arch.exchange(_llm9, _vn, _vr, "Look in what I saved", recall=_recall_of(_RESULT), saved=3)      # a reading on this way
check("architect.exchange, the step on screen (0316): where the person's message comes from another step than the one in use, the exchange goes on from that step. The Pathfinder reads the question "
      "and the brief as they stood there and the conversation up to there - nothing of what was said on another way, and no word that the person went back: for the Pathfinder it did not "
      "happen. The reply's changes are made to that brief, as one more version counted on from the last, and message and reply are a step that follows the one gone to; the steps after it "
      "stay, set aside with what they hold. A reply that changes nothing leaves the version of that step in use, and the reply's turn names it. The step in use named again, or none, or one "
      "the framing does not have: the conversation goes on from the one in use. Going to the step left brings its conversation back. A reading is counted into its step, with what it found",
      [t["who"] for t in _v1["turns"]] == ["person", "architect"] and "at" not in _v1 and _v1["turns"][-1]["v"] == 4 and (_v1["step"], _v1["tip"]) == (4, 4)
      and _shape(_v1) == [(1, 0, 1, [1], 0), (2, 1, 2, [2], 0), (3, 2, 3, [3], 0), (4, 2, 4, [4], 2)]
      and briefs.latest(_v1) == {"question": "q1", "decision": "d1", "expects": "e", "version": 4} and [v["n"] for v in _v1["versions"]] == [1, 2, 3, 4] and _v1["versions"][2]["brief"]["question"] == "q2"
      and "QUESTION:\nq1\n(first asked as: q0)\n\nBRIEF (version 2):\ndecision: d1\nthinks: (empty)" in _seen9[0][1]
      and _seen9[0][1].endswith("CONVERSATION:\nPerson: From the second one\n\nReply with the JSON object.") and "went to version" not in _seen9[0][1]
      and _v2["at"] == 1 and briefs.latest(_v2) == {"question": "q0", "version": 1} and [t["who"] for t in _v2["turns"]] == ["person", "architect"] and _v2["turns"][-1]["v"] == 1
      and len(_v2["versions"]) == 4 and _shape(_v2)[-1] == (5, 1, 1, [], 2) and _v2["aside"] == {"4": {"turns": _v1["turns"]}}
      and _seen9[1][1].endswith("CONVERSATION:\nPerson: And the first\n\nReply with the JSON object.") and "From the second one" not in _seen9[1][1] and "BRIEF (version 1):" in _seen9[1][1]
      and _shape(_v3)[-1] == (6, 5, 1, [], 2) and [t["who"] for t in _v3["turns"]] == ["person", "architect"] * 2 and _v3["at"] == 1
      and _shape(_v4)[-1] == (7, 6, 1, [], 2) and len(_v4["turns"]) == 6 and _v4["at"] == 1 and "BRIEF (version 1):" in _seen9[3][1]
      and "at" not in _v5 and _shape(_v5)[-1] == (8, 4, 4, [], 2) and "BRIEF (version 4):" in _seen9[4][1] and sorted(_v5["aside"]) == ["5", "6", "7"]
      and _seen9[4][1].endswith("CONVERSATION:\nPerson: From the second one\nPathfinder: Noted.\nPerson: The last\n\nReply with the JSON object.")
      and _v6["at"] == 1 and _shape(_v6)[-1] == (8, 7, 1, [], 2) and [t["who"] for t in _v6["turns"]][-2:] == ["person", "architect"] and "BRIEF (version 1):" in _seen9[5][1]
      and _v7["turns"][-1]["who"] == "memory" and (_v7["turns"][-1]["v"], _v7["turns"][-2]["v"], _v7["at"], len(_v7["versions"])) == (1, 1, 1, 4)
      and _shape(_v7)[-1] == (8, 7, 1, [], 3) and _v7["steps"][-1]["found"] == len(_v7["found"]) > 0 and not any(t["who"] == "version" for f in (_v1, _v2, _v5, _v7) for t in steps.said(f)),
      ([t["who"] for t in _v1["turns"]], _shape(_v2), _v2.get("at"), _v5.get("at"), _v6.get("at")))
_tn = Notebook("t"); _tr = _tn.new_run("q"); _tr.status = "framing"; _tr.framing = briefs.version({}, {"question": "q"})
_tllm, _tseen = _arch_llm([json.dumps({"say": "Looking.", "recall": True}), json.dumps({"say": "Built.", "build": [2], "brief": {"decision": "to build on it"}}), json.dumps({"say": "Both.", "build": [1, 2]}),
                           json.dumps({"say": "As it was.", "build": [2, 1]}), json.dumps({"say": "A word on something else."}), json.dumps({"say": "None.", "build": []}),
                           json.dumps({"say": "Nothing to build on.", "build": [1]})])
_tr.framing = arch.exchange(_tllm, _tn, _tr, "Go on.", recall=_recall_of(_RESULT), saved=3)
_tr.framing = _tx = arch.exchange(_tllm, _tn, _tr, "Build on the second one")
_tr.framing = _ty = arch.exchange(_tllm, _tn, _tr, "On both")
_tr.framing = _tz = arch.exchange(_tllm, _tn, _tr, "Say it again")
_tr.framing = _tu = arch.exchange(_tllm, _tn, _tr, "Something else")
_tr.framing = _tw = arch.exchange(_tllm, _tn, _tr, "Go another way after all")
_t0 = arch.exchange(_tllm, _mn, _mn.new_run("q"), "Build on the first")
check("architect.exchange, build on it (0308): 'build on it' is the person's word, and the Pathfinder's reply names the analyses the brief builds on by the numbers the readings gave them - their passages "
      "come into the brief, accepted, as one more version of the Pathfinder's, with the reply's other parts. Naming another set makes it that set; naming the same set changes nothing and makes no "
      "version, and neither does a reply that says nothing of it; naming none takes them out. The Pathfinder reads which the brief builds on under builds_on, from the reading on. Where nothing was read there is nothing to build on",
      [(s["run"], s["accepted"]) for s in briefs.latest(_tx)["saved"]] == [("9", True)] and briefs.latest(_tx)["decision"] == "to build on it" and _tx["versions"][-1]["changed"] == ["decision", "saved.0"]
      and (_tx["versions"][-1]["by"], _tx["versions"][-1]["why"]) == ("architect", "answer") and [s["run"] for s in briefs.latest(_ty)["saved"]] == ["8", "9"] and _ty["versions"][-1]["changed"] == ["saved.0"]
      and len(_tu["versions"]) == len(_tz["versions"]) == len(_ty["versions"]) == 3 and [s["run"] for s in briefs.latest(_tu)["saved"]] == ["8", "9"] and "saved" not in briefs.latest(_tw) and _tw["versions"][-1]["changed"] == ["saved"] and len(_tw["found"]) == 2
      and "\nfixed.period: (empty)\nbuilds_on: (empty)\n\nCONVERSATION:" in _tseen[1][1] and '\nbuilds_on:\n- [2] 2026-04-02 "Synthesis: Two arms"\n\nCONVERSATION:' in _tseen[2][1]
      and '\nbuilds_on:\n- [1] 2026-03-02 "Was B above A in spring?"\n- [2] 2026-04-02 "Synthesis: Two arms"\n\nCONVERSATION:' in _tseen[3][1] and "builds_on" not in _tseen[0][1]
      and not _t0.get("versions") and "builds_on" not in _tseen[6][1] and not hasattr(briefs, "tick") and not hasattr(briefs, "remember"),
      ([v["changed"] for v in _tw["versions"]], [s["run"] for s in briefs.latest(_ty).get("saved", [])]))
_sf = {"versions": [{"n": 1, "brief": {"question": "B or A?"}}], "turns": [{"who": "architect", "text": " What is it for? ", "wording": "Does B beat A?\nBy how much?", "choices": ["To pick one"]}, {"who": "check", "found": []},
                                                                           {"who": "person", "text": "To pick one."}, {"who": "memory", "found": []}, {"who": "opened", "label": "cell 1"}, {"who": "architect", "text": "  "}]}
check("brief.said: the conversation a brief came from, as text - the question as it was first asked, then each message under who said it, a wording the Pathfinder gave on a line of its own; the choices, "
      "what was looked up, read or opened and a message without words are no part of it; nothing said gives nothing, and a framing that kept no first version opens on the question handed in",
      briefs.said(_sf, "Does B beat A?") == "Person: B or A?\nPathfinder: What is it for?\nPathfinder's wording of the question: Does B beat A?\nBy how much?\nPerson: To pick one."
      and briefs.said({"turns": [{"who": "person", "text": "yes"}]}, " the question ") == "Person: the question\nPerson: yes" and briefs.said({"turns": [{"who": "person", "text": "yes"}]}) == "Person: yes"
      and briefs.said({"versions": [{"n": 1, "brief": {"question": "q"}}], "turns": [{"who": "check", "found": []}]}, "q") == "" and briefs.said({}, "q") == "" and briefs.said(None) == "", briefs.said(_sf, "x"))
del _asked_of[:]
