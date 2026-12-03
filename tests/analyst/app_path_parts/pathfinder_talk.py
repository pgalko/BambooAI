# ---- the Pathfinder talks (0297, §2.12): one exchange is one model call - the run's own, logged as the Pathfinder's
from analyst import architect as _arch
def _say(payload):
    r = _wac.post("/architect/say", json=payload)
    return r.status_code, [json.loads(ln) for ln in r.get_data(as_text=True).splitlines() if ln.strip()]
def _logged(chain):
    return [e.get("agent") for e in json.load(open(BAMBOO.log_and_call_manager.run_log_file_path)) if str(e.get("chain_id")) == str(chain)]
_charged = []
_keep_charge = BAMBOO.log_and_call_manager.charge_for_completed_query
BAMBOO.log_and_call_manager.charge_for_completed_query = lambda chain: (_charged.append(chain), True)[1]
while not q.empty(): q.get()
_c2 = _op2["chain_id"]
state["architect"] = ['{"brief": {"fixed": {"comparison": "B against A"}}, "say": "What will you do differently depending on the answer?", "choices": ["Keep B", "Keep A"]}']
state["architect_seen"] = []
BAMBOO.kill_signal = True; BAMBOO._stop_event.set()                       # a run stopped earlier left the signal set
_n5, _chain_was, _auth["counted"] = len(state["calls"]), BAMBOO.chain_id, []
_st5, _ln5 = _say({"thread_id": "1077", "chain_id": _c2})
_seat5, _kw5, _sys5, _user5 = state["architect_seen"][-1]
check("/architect/say, the Pathfinder's first turn: a stream that ends on the framing; one model call - its instructions, on the analyst's seat at a lowered effort, logged as the Pathfinder's under the brief's own "
      "chain - whose prompt has the data's description, the analyses the question follows with how the last stood against its brief, the question, the brief as it stands and no conversation yet",
      _st5 == 200 and _ln5[-1] == {"architect": {"framing": _frun2.framing}} and len(state["calls"]) == _n5 + 1 and _seat5 == "Investigator" and _kw5.get("label") == "Pathfinder"
      and _kw5.get("reasoning_effort") == ("medium", "low") and _sys5 == _arch.SYSTEM and _user5.startswith("DATA:\n") and "EARLIER (the analyses this question follows, oldest first):\n[1] Q: " in _user5
      and "] Q: Is B above A, on x?\n    Found: " in _user5 and "    Against its brief - what they expected: met" in _user5
      and "\n\nQUESTION:\nAnd on the other half?\n\nBRIEF (version 1):\ndecision: which arm to keep\n" in _user5 and _user5.endswith("CONVERSATION:\n(nothing yet)\n\nReply with the JSON object.")
      and _logged(_c2) == ["Pathfinder"], (_st5, _ln5[-1], _seat5, _kw5, _user5[-600:], _logged(_c2)))
_file5 = json.load(open(os.path.join(work, "storage", "u1", "threads", "1077.json"), encoding="utf-8"))["runs"][str(_c2)]
check("the reply is taken into the run's framing, on the record: the part the Pathfinder wrote as one more version, its own, made from the question, the first still saying it came from the last brief; its "
      "message with its choices in the conversation. The instance is where it was - its chain, no stop signal left - the brief is noted as one whose calls are still to be charged, the query was authorised "
      "without being counted, and the usage ledger has the brief's line",
      [(v["n"], v["by"], v.get("why"), v["changed"]) for v in _frun2.framing["versions"]] == [(1, "person", None, ["from the last brief"]), (2, "architect", "question", ["fixed.comparison"])]
      and _frun2.framing["versions"][1]["brief"] == {"decision": "which arm to keep", "fixed": {"comparison": "B against A"}, "question": "And on the other half?"} and _frun2.framing["data"] is True
      and [(t["who"], t["text"], t.get("choices"), t.get("v"), t.get("call")) for t in _frun2.framing["turns"]] == [("architect", "What will you do differently depending on the answer?", ["Keep B", "Keep A"], 2, 1)]
      and _frun2.framing["calls"] == 1 and _frun2.status == "framing" and _file5["framing"] == _frun2.framing
      and BAMBOO.chain_id == _chain_was and BAMBOO.kill_signal is False and not BAMBOO._stop_event.is_set() and BAMBOO._unsettled == {int(_c2)} and _auth["counted"] == [False]
      and BAMBOO.store.ledger()[str(_c2)]["status"] == "framing", (_frun2.framing, BAMBOO._unsettled, _auth["counted"]))
state["architect"] = ["I would ask about the decision.", '{"brief": {"decision": "Keep B"}, "say": "What do you expect to see?"}']
_st6, _ln6 = _say({"thread_id": "1077", "chain_id": _c2, "text": "  Keep B  "})
check("/architect/say, an answer: the coach's words join the conversation the Pathfinder reads; a reply that cannot be read is asked for once more; the reply kept is a version made from the answer, and its "
      "message carries the number of the call that brought it - the log holds three calls of the Pathfinder's in this chain",
      _st6 == 200 and _ln6[-1] == {"architect": {"framing": _frun2.framing}} and "Person: Keep B\n" in state["architect_seen"][-1][3] and "Your last reply could not be read: it holds no JSON object." in state["architect_seen"][-1][3]
      and [(t["who"], t["text"]) for t in _frun2.framing["turns"][1:]] == [("person", "Keep B"), ("architect", "What do you expect to see?")] and _frun2.framing["turns"][2]["call"] == 3 and _frun2.framing["calls"] == 3
      and (_frun2.framing["versions"][2]["by"], _frun2.framing["versions"][2]["why"], _frun2.framing["versions"][2]["brief"]["decision"]) == ("architect", "answer", "Keep B")
      and _logged(_c2) == ["Pathfinder"] * 3, (_ln6[-1], _frun2.framing["turns"], _logged(_c2)))
_stood6 = json.dumps({k: v for k, v in _frun2.framing.items() if k != "calls"}, sort_keys=True)
state["architect"] = ["no", "still no"]
_st7, _ln7 = _say({"thread_id": "1077", "chain_id": _c2, "text": "B above A by 2"})
_n7 = len(state["calls"])
_st8, _ln8 = _say({"thread_id": "1077", "chain_id": _opj["chain_id"], "text": "too late"})
_st9 = _wac.post("/architect/say", json={"thread_id": "1077"}).status_code
check("/architect/say, no reply to keep: the stream ends on the reason, in words; the brief and the conversation stand as they did, and only the calls are counted, so the next reply's number is right. A brief "
      "whose analysis has started is refused without a call; a request without its chain is refused",
      _st7 == 200 and _ln7[-1] == {"architect": {"error": "The Pathfinder's reply could not be read (it holds no JSON object)."}}
      and json.dumps({k: v for k, v in _frun2.framing.items() if k != "calls"}, sort_keys=True) == _stood6 and _frun2.framing["calls"] == 5 and _logged(_c2) == ["Pathfinder"] * 5
      and _ln8[-1] == {"architect": {"error": "This brief can no longer be changed: its analysis has started."}} and len(state["calls"]) == _n7 and _st9 == 400, (_ln7[-1], _frun2.framing["calls"], _ln8[-1], _st9))
_auth["counted"], _auth["refuse"] = [], ({"error": "authorization_failed", "message": "You need $0.010 per query but your balance is $0.00. Please add funds to continue."}, 403)
_runs9 = len(BAMBOO.notebook.runs)
_r_open = _wac.post("/architect/open", json={"question": "One more?", "thread_id": "1077", "chain_id": _prun.id})
_r_say = _wac.post("/architect/say", json={"thread_id": "1077", "chain_id": _c2, "text": "again"})
_auth["refuse"] = None
_op6 = _wac.post("/architect/open", json={"question": "One more?", "thread_id": "1077", "chain_id": _prun.id}).get_json()
check("a framed question is a query for the account: authorised when its brief opens and at each exchange - a refusal is the app's own answer, with no run made and no call - and counted once, when the brief opens",
      _r_open.status_code == 403 and _r_open.get_json()["message"].startswith("You need $0.010 per query") and _r_say.status_code == 403 and _r_say.get_json()["error"] == "authorization_failed"
      and len(state["calls"]) == _n7 and _auth["counted"] == [True, False, True] and len(BAMBOO.notebook.runs) == _runs9 + 1 and str(_op6["chain_id"]) in BAMBOO.notebook.runs,
      (_r_open.status_code, _r_say.status_code, _auth["counted"]))
# ---- lookups (0298, §2.13): a reply asks, the host answers through the executor, and the next reply marks the lines by what was found
from analyst import lookup as _lk
_c6 = _op6["chain_id"]
_size, _hours = "The two arms are the same size.", "B has the more hours."
_aux6 = os.path.join(work, "more.csv")
pd.DataFrame({"arm": ["B", "B", "A"], "h": [1.5, 2, 4]}).to_csv(_aux6, index=False)
_aux_was, BAMBOO.auxiliary_datasets = BAMBOO.auxiliary_datasets, [_aux6]
_sizes = " · ".join(f"{k} {v}" for k, v in sorted(BAMBOO.df["arm"].value_counts().items()))
_frame_was, _kernel_was = BAMBOO.df.copy(), BAMBOO._kernel
state["architect"] = [json.dumps({"brief": {"rests_on": [_size, _hours]}, "say": "Checking this against the data.",
                                  "lookups": [{"about": _size, "op": "count", "by": "arm"}, {"about": _hours, "op": "total", "column": "h", "by": "arm", "data": "datasets/u1/more.csv"},
                                              {"about": _size, "op": "total", "column": "nothing"}, {"about": _size, "op": "median", "column": "x"}]})]
_n12 = len(state["calls"])
while not q.empty(): q.get()
_st12, _ln12 = _say({"thread_id": "1077", "chain_id": _c6})
_run6 = BAMBOO.notebook.runs[str(_c6)]
_check12 = _run6.framing["turns"][-1]
check("/architect/say, a reply that asks for lookups: the host answers them in one script through the executor, over the frame loaded now and a file beside it named by its name alone, and the round is the "
      "conversation's last turn - what each lookup found on one line, a lookup the data refuses and a request that is no lookup in words. One model call; the frame and the analysis' kernel are as they were",
      _st12 == 200 and _ln12[-1] == {"architect": {"framing": _run6.framing}} and [t["who"] for t in _run6.framing["turns"]] == ["architect", "check"] and len(state["calls"]) == _n12 + 1
      and _check12["found"] == [{"k": 1, "about": _size, "fact": f"rows by arm: {_sizes}", "ran": True}, {"k": 2, "about": _hours, "fact": "total of h by arm, in more.csv: A 4 · B 3.5", "ran": True},
                                {"k": 3, "about": _size, "fact": "total of nothing: not looked up - there is no column nothing: the columns are " + ", ".join(BAMBOO.df.columns), "ran": False},
                                {"k": 4, "about": _size, "fact": "not looked up - a lookup is a count, a list or a total", "ran": False}]
      and _sizes.startswith("A ") and " · B " in _sizes and BAMBOO.df.equals(_frame_was) and BAMBOO._kernel is _kernel_was and _run6.status == "framing", (_ln12[-1], _sizes))
state["architect"] = [json.dumps({"say": "One line does not hold: A has the more hours, 4 against 3.5. Do you keep what you think, or change it?", "choices": ["Keep it", "Change it"],
                                  "marks": [{"line": _size, "mark": "holds", "lookup": 1}, {"line": _hours, "mark": "does not hold", "lookup": 2}]})]
_st13, _ln13 = _say({"thread_id": "1077", "chain_id": _c6})
_user13 = state["architect_seen"][-1][3]
_file13 = json.load(open(os.path.join(work, "storage", "u1", "threads", "1077.json"), encoding="utf-8"))["runs"][str(_c6)]
check("/architect/say, with nothing said after a round: the Pathfinder reads what the lookups found, and the marks it gives are a version made from a check against the data - each line with the host's own "
      "fact beside it - kept on the record; the brief is still one being framed",
      _st13 == 200 and _user13.endswith(f"Pathfinder: Checking this against the data.\nLookups:\n1. about \"{_size}\" - rows by arm: {_sizes}\n2. about \"{_hours}\" - total of h by arm, in more.csv: A 4 · B 3.5\n"
                                        f"3. about \"{_size}\" - total of nothing: not looked up - there is no column nothing: the columns are " + ", ".join(BAMBOO.df.columns) + "\n"
                                        f"4. about \"{_size}\" - not looked up - a lookup is a count, a list or a total\n\nReply with the JSON object.")
      and (_run6.framing["versions"][-1]["by"], _run6.framing["versions"][-1]["why"], _run6.framing["versions"][-1]["changed"]) == ("architect", "check", ["rests_on.0", "rests_on.1"])
      and _run6.framing["versions"][-1]["brief"]["rests_on"] == [{"text": _size, "source": "person", "mark": "holds", "note": f"rows by arm: {_sizes}"},
                                                                {"text": _hours, "source": "person", "mark": "does not hold", "note": "total of h by arm, in more.csv: A 4 · B 3.5"}]
      and [t["who"] for t in _run6.framing["turns"]] == ["architect", "check", "architect"] and _run6.framing["turns"][-1]["choices"] == ["Keep it", "Change it"]
      and _file13["framing"] == _run6.framing and _file13["status"] == "framing", (_user13[-500:], _run6.framing["versions"][-1]))
_exec_was = BAMBOO.executor.execute
_one = [{"op": "count"}, {"op": "list", "column": "arm"}]
try:
    BAMBOO.executor.execute = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("the executor is away"))
    _down = BAMBOO._architect_look(_one)
    BAMBOO.executor.execute = lambda *a, **k: (None, "a line of noise", "Traceback: it failed", [], [])
    _failed13 = BAMBOO._architect_look(_one)
finally:
    BAMBOO.executor.execute = _exec_was
check("the host's lookups never fail the exchange: an executor that cannot be reached, or a script that did not run, refuses each lookup in words",
      _down == _failed13 == [{"refused": "the data could not be reached"}] * 2 and BAMBOO._architect_look(_one)[0] == {"value": len(BAMBOO.df)}, (_down, _failed13))
BAMBOO.auxiliary_datasets = _aux_was
# ---- another explanation (0299, §2.14): what the Pathfinder proposes enters the brief as its own; the coach's tick accepts it
from analyst import brief as _bf
_timing = {"text": "The arms were filled at different times", "shows": "the gap follows the time", "source": "architect", "accepted": False}
state["architect"] = [json.dumps({"say": "The brief is ready.", "propose": [{"text": _timing["text"], "shows": _timing["shows"], "column": "arm"}, {"text": "The weather turned", "column": "weather"}]})]
_st14, _ln14 = _say({"thread_id": "1077", "chain_id": _c6, "text": "Keep it"})
_v14 = _run6.framing["versions"][-1]
_before14 = _bf.agreed(_bf.latest(_run6.framing))
_b14 = copy.deepcopy(_v14["brief"]); _b14["also_check"][0]["accepted"] = True
_s14 = _wac.post("/architect/brief", json={"thread_id": "1077", "chain_id": _c6, "brief": _b14, "changed": ["also_check.0"]})
_after14 = _bf.agreed(_bf.latest(_run6.framing))
check("/architect/say, a reply that proposes: the explanation that names a column of the loaded data enters the brief as the Pathfinder's own, not accepted - the one that names none of its columns does not - "
      "and the analyst would not receive it; the coach's tick, sent as the page sends it, is one more version of theirs, and then the analyst would",
      _st14 == 200 and _v14["brief"]["also_check"] == [_timing] and _v14["changed"] == ["also_check.0"] and _run6.framing.get("proposed") == 1 and "also_check" not in _before14
      and _s14.status_code == 200 and (_run6.framing["versions"][-1]["by"], _run6.framing["versions"][-1]["changed"]) == ("person", ["also_check.0"])
      and _after14["also_check"] == [{**_timing, "accepted": True}] and "- The arms were filled at different times: it would show the gap follows the time\n" in _bf.render(_after14)
      and _run6.status == "framing", (_v14, _before14.get("also_check"), _after14.get("also_check")))
# another thread: the instance follows the conversation there
state["architect"] = ['{"say": "What will you do differently depending on the answer?"}']
_st10, _ln10 = _say({"thread_id": _op3["thread_id"], "chain_id": _op3["chain_id"]})
_user10 = state["architect_seen"][-1][3]
check("the Pathfinder in a brief on another thread: the instance goes there, as it does for a run - that thread's record in hand, the usage filed under it, the other thread's kernel dropped; a question that follows "
      "no analysis has no EARLIER part; a reply that writes nothing makes no version",
      _st10 == 200 and BAMBOO.notebook.thread_id == str(_op3["thread_id"]) and str(BAMBOO.log_and_call_manager.thread_id) == str(_op3["thread_id"]) and BAMBOO._kernel is None
      and "EARLIER" not in _user10 and "QUESTION:\nSomething else, elsewhere\n\nBRIEF (version 1):" in _user10 and len(_ln10[-1]["architect"]["framing"]["versions"]) == 1
      and [t["who"] for t in _ln10[-1]["architect"]["framing"]["turns"]] == ["architect"] and BAMBOO._unsettled == {int(_c2), int(_c6), int(_op3["chain_id"])}, (_st10, BAMBOO.notebook.thread_id, _user10[:200], BAMBOO._unsettled))
# the analysis of a brief the Pathfinder talked in: one chain on the log, charged once; a brief never run is charged when the instance goes
import time as _time
_opened, _before = _frun2.created, _time.time()
_n11 = len(state["calls"])
state.update(i=0, script=_BRIEFED); BAMBOO.output_manager.add_user_input(_frun2.question)
BAMBOO.pd_agent_converse(thread_id="1077", chain_id=_prun.id, mode="deep", run_id=_c2)
while not q.empty(): q.get()
_ran2 = BAMBOO.notebook.runs[str(_c2)]                   # the thread's record was read again when the instance came back to it
_log11 = _logged(_c2)
check("the analysis of a brief the Pathfinder talked in: the same chain - on the log the Pathfinder's five calls, then the analyst's own under its seat, so its first turn is its seat's first call; the chain is "
      "charged once, when the analysis ends, and is no longer waiting to be; the run's clock starts with the analysis, not with the brief",
      _ran2.status == "answered" and _ran2.brief["decision"] == "Keep B" and _ran2.brief["version"] == 3 and _log11[:5] == ["Pathfinder"] * 5 and "Pathfinder" not in _log11[5:] and _log11[5] == "Investigator"
      and _charged == [int(_c2)] and BAMBOO._unsettled == {int(_c6), int(_op3["chain_id"])} and _ran2.created >= _before > _opened and len(_ran2.framing["turns"]) == 3, (_ran2.status, _log11, _charged, BAMBOO._unsettled))
# ---- next questions (0300, §2.7, §2.15): a set for a finished analysis is one call of the Pathfinder's, under a chain of its own
from analyst import next_questions as _nq
def _next(payload):
    r = _wac.post("/architect/next", json=payload)
    return r.status_code, [json.loads(ln) for ln in r.get_data(as_text=True).splitlines() if ln.strip()]
_thread_file = lambda: json.load(open(os.path.join(work, "storage", "u1", "threads", "1077.json"), encoding="utf-8"))["runs"]
state["next"] = [json.dumps({"questions": [{"title": "Chance", "question": "Does the gap hold on a second draw?", "from": [1]}, {"title": "Each half", "question": "Is B above A in each half?", "from": [2, 1]}]})]
state["next_seen"] = []
_lines20, _own20 = _nq.sources(BAMBOO.notebook, _ran2, "shift")
_p20 = _nq.prompt(BAMBOO.notebook, _ran2, "shift", _lines20, _own20, BAMBOO._data_description())
BAMBOO.kill_signal = True; BAMBOO._stop_event.set()                       # a run stopped earlier left the signal set
_n20, _chain20, _charged20, _runs20, _auth["counted"] = len(state["calls"]), BAMBOO.chain_id, list(_charged), len(BAMBOO.notebook.runs), []
_st20, _ln20 = _next({"thread_id": "1077", "chain_id": _c2, "level": "shift"})
_seat20, _kw20, _on20, _sys20, _user20 = state["next_seen"][-1]
_set20 = _ran2.next_questions[0] if _ran2.next_questions else {}
check("/architect/next: a stream that ends on the set and its place. One model call - the instructions for next questions and the prompt for the level, on the analyst's seat at a lowered effort, logged as "
      "the Pathfinder's under a chain of its own, which is no run of the thread - and that chain is charged at once; the query is counted. The level's own line comes first among the lines",
      _st20 == 200 and _ln20[-1] == {"next": {"set": _set20, "at": 0}} and len(state["calls"]) == _n20 + 1 and _seat20 == "Investigator" and _kw20.get("label") == "Pathfinder"
      and _kw20.get("reasoning_effort") == ("low", "medium") and _sys20 == _nq.SYSTEM and _user20 == _p20 and _own20 == 1 and _lines20[0] == {"kind": "check", "text": "Chance: not examined."}
      and "\n\nLEVEL: shift - a question at this level puts another explanation of the same result to the test\n\nSOURCES:\n1. Also checked: Chance: not examined.\nOther lines:\n2. " in _user20
      and _on20 not in (int(_c2), _chain20) and str(_on20) not in BAMBOO.notebook.runs and len(BAMBOO.notebook.runs) == _runs20 and _logged(_on20) == ["Pathfinder"] and _logged(_c2) == _log11
      and _charged == _charged20 + [_on20] and _auth["counted"] == [True], (_st20, _ln20[-1], _seat20, _kw20, _on20, _charged[len(_charged20):], _auth["counted"], _user20[-500:]))
_cost20 = float((BAMBOO.log_and_call_manager.token_summary.get(_on20) or {}).get("total_cost") or 0)
check("the set is kept with the analysis it follows, on the record: its level, each question with its title and the lines it comes from as the record has them, what its one call cost - the cost "
      "logged under its own chain, not the instance's - and the chain the call was logged under. The instance is where it was - its own chain, no stop signal left",
      {k: v for k, v in _set20.items() if k not in ("at", "cost")} == {"level": "shift", "chain": _on20, "questions": [
          {"title": "Chance", "text": "Does the gap hold on a second draw?", "from": [_lines20[0]]}, {"title": "Each half", "text": "Is B above A in each half?", "from": [_lines20[1], _lines20[0]]}]}
      and _cost20 > 0 and _set20["cost"] == round(_cost20, 4) != round(BAMBOO._chain_cost(), 4) and _thread_file()[str(_c2)]["next_questions"] == [_set20] and BAMBOO.chain_id == _chain20 and BAMBOO.kill_signal is False and not BAMBOO._stop_event.is_set(),
      (_set20, BAMBOO.chain_id, _chain20))
state["next"] = [json.dumps({"questions": [{"question": "Does the answer hold with the first rows left out?", "from": [1, 2]}]})]
_st21, _ln21 = _next({"thread_id": "1077", "chain_id": str(_c2), "level": "blend"})
_on21, _user21 = state["next_seen"][-1][2], state["next_seen"][-1][4]
check("a second set for the same analysis: its place is the next, its call has a chain of its own, charged in its turn, and its prompt names the questions proposed before",
      _st21 == 200 and _ln21[-1]["next"]["at"] == 1 and _ln21[-1]["next"]["set"] == _ran2.next_questions[1] and _ran2.next_questions[1]["level"] == "blend" and _ran2.next_questions[1]["chain"] == _on21
      and _on21 != _on20 and _charged == _charged20 + [_on20, _on21] and "\n\nPROPOSED BEFORE:\n- Does the gap hold on a second draw?\n- Is B above A in each half?\n\nLEVEL: blend - " in _user21
      and len(_thread_file()[str(_c2)]["next_questions"]) == 2, (_ln21[-1], _on21, _user21[-400:]))
state["next"] = ["no", "still no"]
_n22 = len(state["calls"])
_st22, _ln22 = _next({"thread_id": "1077", "chain_id": _c2, "level": "emergence"})
_on22 = state["next_seen"][-1][2]
_n23 = len(state["calls"])
_st23, _ln23 = _next({"thread_id": "1077", "chain_id": "999999", "level": "refine"})
_st24, _ln24 = _next({"thread_id": "1077", "chain_id": _c6, "level": "refine"})
_r25 = [_wac.post("/architect/next", json=p).status_code for p in ({"thread_id": "1077", "chain_id": _c2, "level": "deeper"}, {"thread_id": "1077", "chain_id": _c2}, {"thread_id": "1077", "level": "refine"},
                                                                     {"chain_id": _c2, "level": "refine"}, {"thread_id": "1077", "chain_id": _c2, "level": 3})]
_auth["counted"], _auth["refuse"] = [], ({"error": "authorization_failed", "message": "You need $0.010 per query but your balance is $0.00. Please add funds to continue."}, 403)
_r26 = _wac.post("/architect/next", json={"thread_id": "1077", "chain_id": _c2, "level": "refine"})
_auth["refuse"] = None
check("/architect/next, no set made: a reply unreadable twice ends on the reason, its two calls logged under their chain and charged, and nothing is kept; a chain that is not on the record, or is a brief "
      "not yet run, ends on that in words, with no call and no charge; a level that is not one of the five, and a request without its thread, chain or level, are refused outright; a refusal of the "
      "account's is passed on, with no call",
      _st22 == 200 and _ln22[-1] == {"next": {"error": "The Pathfinder's reply could not be read (it holds no JSON object)."}} and _n23 == _n22 + 2 and _logged(_on22) == ["Pathfinder"] * 2
      and _charged == _charged20 + [_on20, _on21, _on22] and len(_ran2.next_questions) == 2
      and _ln23[-1] == _ln24[-1] == {"next": {"error": "This analysis is no longer on record: nothing can follow from it."}} and _r25 == [400] * 5
      and _r26.status_code == 403 and _r26.get_json()["message"].startswith("You need $0.010") and _auth["counted"] == [True] and len(state["calls"]) == _n23 and len(_charged) == len(_charged20) + 3,
      (_ln22[-1], _ln23[-1], _ln24[-1], _r25, _r26.status_code, len(state["calls"]) - _n23))
# a candidate that is run: an analysis under the one it follows, with no brief; the candidate is marked on the record
state.update(i=0, script=["###NOTE###\n" + NOTE + "\n###ACTION###\nREPORT\n# In each half\n\n## Answer\nB is above A in both halves.\n"])
BAMBOO.pd_agent_converse(question="Is B above A in each half?", thread_id="1077", chain_id=_c2, mode="deep", candidate=(0, 1))
while not q.empty(): q.get()
_cand = BAMBOO.notebook.runs[str(BAMBOO.chain_id)]
_marks27 = [[qn.get("ran") for qn in s["questions"]] for s in _ran2.next_questions]
state.update(i=0)
BAMBOO.pd_agent_converse(question="Again?", thread_id="1077", chain_id=_c2, mode="deep", candidate=(7, 0))
state.update(i=0)
BAMBOO.pd_agent_converse(question="On its own?", thread_id="1077", chain_id=None, mode="deep", candidate=(0, 0))
while not q.empty(): q.get()
check("a next question that is run: an analysis of its own under the one it follows, with no brief and no framing; on the record the question is marked with the chain it started, and the other is not. A "
      "place that names no question marks nothing, nor does a run that follows no chain - each still runs",
      _cand.parent == str(_c2) and _cand.status == "answered" and _cand.question == "Is B above A in each half?" and _cand.brief == {} and _cand.framing == {}
      and _marks27 == [[None, _cand.id], [None]] and _thread_file()[str(_c2)]["next_questions"][0]["questions"][1]["ran"] == _cand.id
      and [[qn.get("ran") for qn in s["questions"]] for s in _ran2.next_questions] == _marks27 and BAMBOO.notebook.runs[str(BAMBOO.chain_id)].status == "answered", (_cand.parent, _marks27, _cand.brief))
