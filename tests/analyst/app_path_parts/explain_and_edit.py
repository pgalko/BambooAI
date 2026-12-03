# ---- a passage explained (0362): a question about a passage of a finished analysis is one call on the Pathfinder's seat, under a chain of its own, and is kept with the run
import explain_routes as ER
import time as _time30, inspect as _insp30
from analyst import explain as _ex
sys.modules["app"].user_path = lambda kind: os.path.join(work, kind, "u1")
_we = Flask("te"); _we.secret_key = "t"; _we.register_blueprint(ER.explain_bp); _wec = _we.test_client()
with _wec.session_transaction() as _sess: _sess["session_id"] = "s1"
def _explain(payload):
    r = _wec.post("/explain", json=payload)
    return r.status_code, [json.loads(ln) for ln in r.get_data(as_text=True).splitlines() if ln.strip()]
_ask30 = {"thread_id": "1077", "chain_id": _c2, "tab": "answer", "view": "technical", "passage": "B is above A", "at": 0, "quote": " above A ", "question": "Above by how much?", "more": 1}
_place30 = {"tab": "answer", "view": "technical", "passage": "B is above A", "at": 0}
state["explain"], state["explain_seen"] = ["  By the gap the report states.\n"], []
_p30, _log30 = _ex.prompt(BAMBOO.notebook, _ran2, _ex.taken(_ask30)), _logged(_c2)
BAMBOO.kill_signal = True; BAMBOO._stop_event.set()                       # a run stopped earlier left the signal set
_n30, _chain30, _charged30, _runs30, _auth["counted"] = len(state["calls"]), BAMBOO.chain_id, list(_charged), len(BAMBOO.notebook.runs), []
_st30, _ln30 = _explain(_ask30)
_seat30, _kw30, _on30, _sys30, _user30 = state["explain_seen"][-1]
_x30 = _ran2.explained[0] if _ran2.explained else {}
check("/explain: a stream that ends on everything asked about the analysis. One model call - the explanation's instructions and its prompt, on the analyst's seat at a lowered effort, logged as the "
      "Explainer's under a chain of its own, which is no run of the thread - and that chain is charged at once; the query is counted",
      _st30 == 200 and _ln30[-1] == {"explain": {"asked": [_x30]}} and len(state["calls"]) == _n30 + 1 and _seat30 == "Investigator" and _kw30.get("label") == "Explainer"
      and _kw30.get("reasoning_effort") == ("low", "medium") and _sys30 == _ex.SYSTEM and _user30 == _p30 and _user30.endswith("\n\nWHERE: in the Answer tab, the technical report\n\nPASSAGE:\nabove A\n\nASKED:\nAbove by how much?")
      and "CONVERSATION" not in _user30 and _on30 not in (int(_c2), _chain30) and str(_on30) not in BAMBOO.notebook.runs and len(BAMBOO.notebook.runs) == _runs30 and _logged(_on30) == ["Explainer"]
      and _logged(_c2) == _log30 and _charged == _charged30 + [_on30] and _auth["counted"] == [True], (_st30, _ln30[-1], _seat30, _kw30, _on30, _charged[len(_charged30):], _auth["counted"], _user30[-300:]))
_cost30 = float((BAMBOO.log_and_call_manager.token_summary.get(_on30) or {}).get("total_cost") or 0)
check("the exchange is kept with the analysis, on the record: where the passage stands, the words selected, the question and the answer - nothing else of the request -, what its call cost and the "
      "chain the call was logged under. The instance is where it was - its own chain, no stop signal left",
      {k: v for k, v in _x30.items() if k not in ("when", "cost")} == {**_place30, "quote": "above A", "question": "Above by how much?", "answer": "By the gap the report states.", "chain": _on30}
      and _cost30 > 0 and _x30["cost"] == round(_cost30, 4) and abs(_x30["when"] - _time30.time()) < 60 and _thread_file()[str(_c2)]["explained"] == [_x30]
      and BAMBOO.chain_id == _chain30 and BAMBOO.kill_signal is False and not BAMBOO._stop_event.is_set(), (_x30, BAMBOO.chain_id, _chain30))
state["explain"] = ["The one between the two means.", "The means by arm."]
_st31, _ln31 = _explain({**_ask30, "chain_id": str(_c2), "quote": "the gap", "question": "Which gap?"})
_on31, _user31 = state["explain_seen"][-1][2], state["explain_seen"][-1][4]
_st32, _ln32 = _explain({"thread_id": "1077", "chain_id": _c2, "tab": "code", "passage": "m['B']", "at": 1, "question": "What is m?"})
_on32, _user32 = state["explain_seen"][-1][2], state["explain_seen"][-1][4]
check("more questions about the same analysis are one conversation: each call is given everything asked before - a follow-up at a passage asked about before says so, by its number - and has a "
      "chain of its own, charged in its turn; a passage of the code has no version, and the words selected are the passage where none are given. The stream ends on all of it, in the order asked",
      _st31 == _st32 == 200 and _ln31[-1]["explain"]["asked"] == _ran2.explained[:2] and _ln32[-1]["explain"]["asked"] == _ran2.explained and len(_ran2.explained) == 3
      and _user31.endswith("CONVERSATION (what the person asked about this analysis before, oldest first):\n[1] Selected in the Answer tab, the technical report: above A\n    Asked: Above by how much?\n"
                           "    You answered: By the gap the report states.\n\nWHERE: at the passage of [1] again\n\nPASSAGE:\nthe gap\n\nASKED:\nWhich gap?")
      and _user32.endswith("\n[2] Selected at the passage of [1] again: the gap\n    Asked: Which gap?\n    You answered: The one between the two means.\n\nWHERE: in the Code tab\n\nPASSAGE:\nm['B']\n\nASKED:\nWhat is m?")
      and {k: v for k, v in _ran2.explained[2].items() if k not in ("when", "cost")} == {"tab": "code", "view": "", "passage": "m['B']", "at": 1, "quote": "m['B']", "question": "What is m?",
                                                                                           "answer": "The means by arm.", "chain": _on32}
      and len({_on30, _on31, _on32}) == 3 and _charged == _charged30 + [_on30, _on31, _on32] and _thread_file()[str(_c2)]["explained"] == _ran2.explained and _user31.startswith(_user30.split("\n\nWHERE: ")[0]),
      (_ln32[-1], _user31[-300:], _user32[-300:]))
_n33, _auth["counted"] = len(state["calls"]), []
_g33 = [_wec.get(u) for u in (f"/explain/1077/{_c2}", "/explain/1077/999999", f"/explain/1077/{_c6}", f"/explain/31337/{_c2}")]
check("GET /explain/<thread>/<chain>: what was asked about an analysis, as the thread's record has it - the page draws it when it shows the chain again. Nothing for a chain the thread's record "
      "does not hold, nor for the same chain asked of another thread. It is read from the record: no model is called, no query counted, and the instance is not moved",
      [g.status_code for g in _g33] == [200] * 4 and [g.get_json() for g in _g33] == [{"asked": _ran2.explained}, {"asked": []}, {"asked": []}, {"asked": []}] and len(_ran2.explained) == 3
      and len(state["calls"]) == _n33 and _auth["counted"] == [] and BAMBOO.notebook.thread_id == "1077" and not os.path.exists(os.path.join(work, "storage", "u1", "threads", "31337.json")),
      [g.get_json() for g in _g33][1:])
state["explain"] = ["", "  \n"]
_n34 = len(state["calls"])
_st34, _ln34 = _explain({**_ask30, "question": "And again?"})
_on34 = state["explain_seen"][-1][2]
_n35, _charged35 = len(state["calls"]), list(_charged)
_st35, _ln35 = _explain({**_ask30, "chain_id": "999999"})
_st36, _ln36 = _explain({**_ask30, "chain_id": _c6})
_r37 = [_wec.post("/explain", json=p) for p in ({k: v for k, v in _ask30.items() if k != "thread_id"}, {k: v for k, v in _ask30.items() if k != "chain_id"}, {**_ask30, "tab": "brief"},
                                                {**_ask30, "view": ""}, {**_ask30, "at": "0"}, {**_ask30, "passage": "x" * 8001}, {**_ask30, "question": "  "})]
_auth["counted"], _auth["refuse"] = [], ({"error": "authorization_failed", "message": "You need $0.010 per query but your balance is $0.00. Please add funds to continue."}, 403)
_r38 = _wec.post("/explain", json=_ask30)
_auth["refuse"] = None
state["explain"] = [RuntimeError("the provider is away")]
_st39, _ln39 = _explain({**_ask30, "question": "And now?"})
_kept39, _ran2.explained = list(_ran2.explained), [_ran2.explained[0]] * _ex.EXCHANGES
_n40, _charged40 = len(state["calls"]), list(_charged)
_st40, _ln40 = _explain({**_ask30, "question": "Once more?"})
_ran2.explained = _kept39
check("/explain, no answer made: a reply empty twice ends on the reason, its two calls logged under their chain and charged, and nothing is kept; a chain that is not on the record, or is a brief "
      "not yet run, ends on that in words, with no call and no charge; a request without its thread or chain, with a place that is none, a selection too long or no question is refused outright, "
      "the reason in words; a refusal of the account's is passed on, with no call; a failure of the call is said, and nothing was logged to charge; an analysis asked about as often as one may "
      "be is asked about no more - no call, no charge",
      _st34 == 200 and _ln34[-1] == {"explain": {"error": "No explanation was written: the model's reply could not be used (it is empty)."}} and _n35 == _n34 + 2 and _logged(_on34) == ["Explainer"] * 2
      and _charged35 == _charged30 + [_on30, _on31, _on32, _on34] and len(_kept39) == 3
      and _ln35[-1] == _ln36[-1] == {"explain": {"error": "This analysis is no longer on record: nothing can be asked about it."}}
      and [r.status_code for r in _r37] == [400] * 7 and [r.get_json()["error"] for r in _r37] == ["The thread and the chain are needed."] * 2 + [_ex.NO_PLACE] * 3 + [_ex.TOO_LONG, _ex.NO_QUESTION]
      and _r38.status_code == 403 and _r38.get_json()["message"].startswith("You need $0.010") and _auth["counted"] == [True, True, True]
      and _ln39[-1] == {"explain": {"error": "No explanation was written: the provider is away"}} and _ln40[-1] == {"explain": {"error": "This analysis was asked about 100 times, and that is the most."}}
      and len(state["calls"]) == _n40 and _charged40 == _charged35 == _charged and _thread_file()[str(_c2)]["explained"] == _kept39,
      (_ln34[-1], _ln35[-1], _ln36[-1], [r.get_json() for r in _r37], _r38.status_code, _auth["counted"], _ln39[-1], _ln40[-1], len(state["calls"]) - _n35, _charged[len(_charged30):]))
_routes_ex = open(os.path.join(ROOT, "web_app", "explain_routes.py"), encoding="utf-8").read()
_app_ex = open(os.path.join(ROOT, "web_app", "app.py"), encoding="utf-8").read()
check("the app serves the two routes, each behind the sign-in; the instance makes a call beside a finished analysis in one place, for a set of next questions and for an explanation alike",
      "from explain_routes import explain_bp" in _app_ex and "app.register_blueprint(explain_bp)" in _app_ex and _routes_ex.count("@requires_auth") == _routes_ex.count("@explain_bp.route(") == 2
      and _insp30.getsource(B.BambooAI.next_questions).count("self._beside(") == 1 == _insp30.getsource(B.BambooAI.explain).count("self._beside(")
      and "charge_for_completed_query" not in _insp30.getsource(B.BambooAI.next_questions) + _insp30.getsource(B.BambooAI.explain), None)
# ---- the report in plain language, written when it is asked for (0366; the Answer tab's Simplify): one call on the Rewriter's seat, under the contract the run worked
# ---- under and the analysis' own chain; kept with the run, and written once. No query of its own: not authorised again, not counted, and the chain is not settled again
import simplify_routes as SR
from analyst.session import REWRITE_TASK as _RW50, contract_of as _contract50
_ws = Flask("ts"); _ws.secret_key = "t"; _ws.register_blueprint(SR.simplify_bp); _wsc = _ws.test_client()
with _wsc.session_transaction() as _sess: _sess["session_id"] = "s1"
def _simplify(payload):
    r = _wsc.post("/simplify", json=payload)
    return r.status_code, [json.loads(ln) for ln in r.get_data(as_text=True).splitlines() if ln.strip()]
_c50 = int(_cand.id)
state["rewrite_seen"], state["rewrite"] = [], []
BAMBOO.kill_signal = True; BAMBOO._stop_event.set()                       # a run stopped earlier left the signal set
_n50, _chain50, _charged50, _runs50, _log50, _kinds50, _auth["counted"] = len(state["calls"]), BAMBOO.chain_id, list(_charged), len(BAMBOO.notebook.runs), _logged(_c50), [t.kind for t in _cand.turns], []
_led50 = BAMBOO.store.ledger()[str(_c50)]
_st50, _ln50 = _simplify({"thread_id": "1077", "chain_id": _c50})
_seat50, _kw50, _on50, _sys50, _user50 = state["rewrite_seen"][-1]
_made50 = _ln50[-1].get("simplify") or {}
check("/simplify: a stream that ends on the plain version and the card of its call. One model call - the rewrite's task and the report, under the contract the run worked under - on the "
      "analyst's seat here, logged under the analysis' own chain. No query of its own: the account is not asked, nothing is counted, and no chain is settled",
      _st50 == 200 and set(_ln50[-1]) == {"simplify"} and len(state["calls"]) == _n50 + 1 and _seat50 == "Investigator" and _on50 == _c50 and "label" not in _kw50
      and _sys50 == _contract50(_cand, False, False) and _user50 == _RW50 + _cand.report[:_cand.report_end] and _cand.report_end > 0
      and _logged(_c50) == _log50 + ["Investigator"] and _charged == _charged50 and _auth["counted"] == [] and len(BAMBOO.notebook.runs) == _runs50, (_st50, _ln50[-1], _seat50, _on50, _kw50, _auth["counted"]))
_turn50 = _cand.turns[-1]
check("... it is kept with the analysis, on the record: the plain version under the report's title, its turn with what the call cost and took and the seat and model it ran on. What the page is "
      "given is that: the text, and the card. The instance is where it was - its own chain, no stop signal left - and the run's line in the usage ledger is as it was",
      _cand.rewrite == "# " + _cand.title + "\n\nPlain: B is higher by DIFF." and [t.kind for t in _cand.turns] == _kinds50 + ["rewrite"] and _turn50.text == _cand.rewrite
      and _made50 == {"text": _cand.rewrite, "card": {"seat": "Investigator", "model": "fake/model", "elapsed": _turn50.usage["elapsed"], "cost": _turn50.usage["cost"], "chain_id": _c50}}
      and _turn50.usage["cost"] > 0 and 0 <= _turn50.usage["elapsed"] < 5 and _thread_file()[str(_c50)]["rewrite"] == _cand.rewrite and _thread_file()[str(_c50)]["turns"][-1]["usage"]["seat"] == "Investigator"
      and BAMBOO.chain_id == _chain50 and BAMBOO.kill_signal is False and not BAMBOO._stop_event.is_set() and BAMBOO.store.ledger()[str(_c50)] == _led50, (_made50, _turn50.usage, _cand.title))
_st51, _ln51 = _simplify({"thread_id": "1077", "chain_id": str(_c50)})
check("... asked for again, it comes back as kept - the same text, the same card - and no call is made", _st51 == 200 and _ln51[-1] == _ln50[-1] and len(state["calls"]) == _n50 + 1 and _logged(_c50) == _log50 + ["Investigator"]
      and [t.kind for t in _cand.turns] == _kinds50 + ["rewrite"], _ln51[-1])
# none written: nothing is kept, and it can be asked for again
_cand.rewrite, _cand.turns = "", _cand.turns[:-1]; BAMBOO.store.save(BAMBOO.notebook)
state["rewrite"] = ["", "  \n", RuntimeError("the provider is away")]
_st52, _ln52 = _simplify({"thread_id": "1077", "chain_id": _c50}); _st53, _ln53 = _simplify({"thread_id": "1077", "chain_id": _c50}); _st54, _ln54 = _simplify({"thread_id": "1077", "chain_id": _c50})
_n54, _kept54 = len(state["calls"]), (_cand.rewrite, [t.kind for t in _cand.turns], _thread_file()[str(_c50)]["rewrite"])
_st55, _ln55 = _simplify({"thread_id": "1077", "chain_id": 999999}); _st56, _ln56 = _simplify({"thread_id": "1077", "chain_id": _c6})
_r58 = [_wsc.post("/simplify", json=p) for p in ({"chain_id": _c50}, {"thread_id": "1077"}, {})]
_n58 = len(state["calls"])
_st59, _ln59 = _simplify({"thread_id": "1077", "chain_id": _c50})
check("/simplify, none written: a reply without a text, and a failure of the call, end on the reason in words, and nothing is kept; a chain that is not on the record, or is a brief not yet run, "
      "ends on that, with no call; a request without its thread or chain is refused outright. Asked for again after that, the plain version is written",
      _st52 == _st53 == _st54 == 200 and _ln52[-1] == _ln53[-1] == {"simplify": {"error": "No plain-language version was written: the model's reply was empty"}}
      and _ln54[-1] == {"simplify": {"error": "No plain-language version was written: the provider is away"}} and _n54 == _n50 + 3 and _kept54 == ("", _kinds50, "")
      and _ln55[-1] == _ln56[-1] == {"simplify": {"error": "This analysis is no longer on record: its report cannot be rewritten."}} and _n58 == _n54
      and [r.status_code for r in _r58] == [400] * 3 and [r.get_json()["error"] for r in _r58] == ["The thread and the chain are needed."] * 3
      and _st59 == 200 and _ln59[-1]["simplify"]["text"] == _cand.rewrite == "# " + _cand.title + "\n\nPlain: B is higher by DIFF." and len(state["calls"]) == _n58 + 1 and _charged == _charged50 and _auth["counted"] == [],
      (_ln52[-1], _ln54[-1], _ln55[-1], [r.get_json() for r in _r58], _ln59[-1], _n54 - _n50, _kept54))
_name50 = FakeModels.get_model_name
FakeModels.get_model_name = lambda self, agent: (_ for _ in ()).throw(KeyError(agent)) if agent == "Nobody" else ["fake/listed", "fake"] if agent == "Listed" else "fake/bare"
_models50 = [BAMBOO._model("Listed"), BAMBOO._model("Bare"), BAMBOO._model("Nobody"), BAMBOO._model("Nobody", "?"), BAMBOO._multimodal("Nobody")]
FakeModels.get_model_name = _name50
check("a seat's model, as the host says it wherever it does: the name the config gives - with its provider or bare - and, for a seat the config cannot place, what the caller asks for in its stead; "
      "such a seat reads no pictures", _models50 == ["fake/listed", "fake/bare", "", "?", False], _models50)
_routes_sp = open(os.path.join(ROOT, "web_app", "simplify_routes.py"), encoding="utf-8").read()
check("the app serves the route behind the sign-in; the instance settles no chain for the plain version, and looks a seat's model up in one place",
      "from simplify_routes import simplify_bp" in _app_ex and "app.register_blueprint(simplify_bp)" in _app_ex and _routes_sp.count("@requires_auth") == _routes_sp.count("@simplify_bp.route(") == 1
      and "query_refusal" not in _routes_sp and "charge_for_completed_query" not in _insp30.getsource(B.BambooAI.simplify) and "_beside" not in _insp30.getsource(B.BambooAI.simplify)
      and _insp30.getsource(B.BambooAI).count("get_model_name(") == 1, None)
# ---- the report changed by hand (0390; the Answer tab's Edit, analyst/edit.py): one of its versions as the person left it, kept with the run. No call and no query;
# ---- the instance stays where it is; the guards read the report again, with the passages of that thread's documents
import report_routes as RR
from analyst import edit as _ed
from analyst.notebook import Notebook as _NB95, Run as _Run95
_wr = Flask("tr"); _wr.secret_key = "t"; _wr.register_blueprint(RR.report_bp); _wrc = _wr.test_client()
with _wrc.session_transaction() as _sess: _sess["session_id"] = "s1"
_asked95 = []; _refresh95 = RR.memory.refresh_soon; RR.memory.refresh_soon = lambda storage: _asked95.append(storage)
_was95 = (_cand.report, _cand.report_end, _cand.title, _cand.rewrite, _cand.edited, dict(_cand.brief_outcome))
_own95, _plain95 = _cand.report[:_cand.report_end], _cand.rewrite
_g95 = [_wrc.get(u).get_json() for u in (f"/report/1077/{_c50}", "/report/1077/999999", f"/report/1077/{_c6}", f"/report/31337/{_c50}")]
check("GET /report/<thread>/<chain> (0390): the report of an analysis as the thread's record has it, for the page to change - each version's own text, and under it the lines that are "
      "not the person's to change; never edited; its title and the pages it cites. Nothing for a chain the record does not hold, for a brief not yet run, or in another thread",
      _g95[0] == {"report": {"technical": {"text": _own95, "under": _cand.report[_cand.report_end:]}, "plain": {"text": _plain95, "under": ""}, "edited": None, "title": _cand.title,
                             "sources": _g95[0]["report"]["sources"]}}
      and _cand.report_end > 0 and _own95.strip() and _g95[1:] == [{"report": None}] * 3, _g95)
_seen95 = []; _unit95 = BAMBOO._unit_text; BAMBOO._unit_text = lambda unit_id, thread_id=None: _seen95.append((unit_id, thread_id)) or None
_n95, _charged95, _auth["counted"], _at95, _led95 = len(state["calls"]), list(_charged), [], (BAMBOO.thread_id, BAMBOO.chain_id, BAMBOO.notebook), len(open(BAMBOO.store.ledger_path, encoding="utf-8").readlines())
_text95 = _own95.rstrip() + "\n\nBy hand: about 7.77 more, the notes say [D1.2]."
_r95 = _wrc.post("/report/edit", json={"thread_id": "1077", "chain_id": _c50, "version": "technical", "text": "\n" + _text95 + "\n", "as_of": None})
_kept95, _file95 = _r95.get_json().get("report") or {}, _thread_file()[str(_c50)]
check("/report/edit (0390): the technical report as the person left it is kept with the run at once, on the record, and what comes back is the report as the page draws it from then on. "
      "The guards read it again: the number typed by hand is named under it, and the passage cited is looked for among that thread's documents. The run says when it was changed",
      _r95.status_code == 200 and _kept95 == _ed.view(BAMBOO.notebook, _cand) and _kept95["technical"]["text"] == _text95 == _cand.report[:_cand.report_end]
      and "CHECK: 1 number(s) in this report were not printed by any cell (7.77)." in _kept95["technical"]["under"] and "[D1.2]" in _kept95["technical"]["under"]
      and _seen95 == [("D1.2", "1077")] and _kept95["edited"] == _cand.edited > 0 and _file95["report"] == _cand.report and _file95["edited"] == _cand.edited
      and _file95["report_end"] == len(_text95), (_r95.status_code, _kept95, _seen95))
check("... it is no query and no call: nothing is asked of the account, counted, charged or sent to a model; the instance is where it was - its thread, its chain, its record in hand -; "
      "the title stands, and the usage ledger has no new line; the saved analyses are asked to be read again",
      len(state["calls"]) == _n95 and _charged == _charged95 and _auth["counted"] == [] and (BAMBOO.thread_id, BAMBOO.chain_id, BAMBOO.notebook) == _at95
      and len(open(BAMBOO.store.ledger_path, encoding="utf-8").readlines()) == _led95 and _asked95 == [os.path.join(work, "storage", "u1")], (_auth["counted"], _asked95))
_edit95 = lambda **change: _wrc.post("/report/edit", json={**{"thread_id": "1077", "chain_id": _c50, "version": "technical", "text": _text95 + " More.", "as_of": _cand.edited}, **change})      # noqa: E731
_r96 = [_edit95(as_of=None), _edit95(as_of=_cand.edited - 1), _edit95(version="simplified"), _edit95(text="  "), _edit95(text=7), _edit95(chain_id=999999), _edit95(chain_id=_c6),
        _wrc.post("/report/edit", json={"chain_id": _c50, "text": "x"}), _wrc.post("/report/edit", json={"thread_id": "1077", "text": "x"})]
check("... nothing is kept, and the reason is said in words: of a report changed since the page read it; of a version that is none; of a report left empty, or no text; of a chain the "
      "record does not hold, and of a brief not yet run; of a request without its thread or its chain",
      [r.status_code for r in _r96] == [400] * 9 and [r.get_json()["error"] for r in _r96] == [_ed.CHANGED, _ed.CHANGED, _ed.NO_VERSION, _ed.LEFT_EMPTY, _ed.NO_VERSION, _ed.NOT_REPORTED,
                                                                                               _ed.NOT_REPORTED] + ["The thread and the chain are needed."] * 2
      and _thread_file()[str(_c50)]["report"] == _cand.report and _asked95 == [os.path.join(work, "storage", "u1")], [r.get_json() for r in _r96])
_stamp97 = _cand.edited
_r97 = _edit95(version="plain", text="# By hand, B is higher\n\nPlain, by hand: B is higher by 8.88 here.")
_kept97, _led97 = _r97.get_json().get("report") or {}, BAMBOO.store.ledger()[str(_c50)]
check("... the plain version is changed the same way: kept as the person left it, its guard's line under it written again. Its title, changed, is the report's and the run's too - and "
      "the usage ledger's, in a new line",
      _r97.status_code == 200 and _kept97["plain"]["text"] == "# By hand, B is higher\n\nPlain, by hand: B is higher by 8.88 here." and "(8.88)" in _kept97["plain"]["under"]
      and _kept97["title"] == _cand.title == "By hand, B is higher" == _led97["title"] and _kept97["technical"]["text"].startswith("# By hand, B is higher\n")
      and _cand.edited >= _stamp97 and _thread_file()[str(_c50)]["rewrite"] == _cand.rewrite and len(state["calls"]) == _n95, (_kept97, _led97))
# another thread than the instance's: its record is read from the store and written back; the instance's own stays in hand
_own98 = "# A report of another thread\n\nIts gap is 1.25 units."
_nb98 = _NB95("2099"); _nb98.runs["77"] = _Run95(id="77", parent=None, question="q", status="answered", title="A report of another thread", report=_own98, report_end=len(_own98)); BAMBOO.store.save(_nb98)
_r98 = _wrc.post("/report/edit", json={"thread_id": 2099, "chain_id": 77, "version": "technical", "text": _own98 + "\n\nBy hand.", "as_of": None})
_file98 = json.load(open(os.path.join(work, "storage", "u1", "threads", "2099.json"), encoding="utf-8"))["runs"]["77"]
check("... of an analysis of another thread than the instance is on: that thread's record is read, changed and written; the instance's own is in hand as it was",
      _r98.status_code == 200 and _file98["report"].startswith(_own98 + "\n\nBy hand.") and "(1.25)" in _file98["report"] and _file98["edited"] > 0
      and (BAMBOO.thread_id, BAMBOO.chain_id, BAMBOO.notebook) == _at95 and _wrc.get("/report/2099/77").get_json()["report"]["edited"] == _file98["edited"], (_r98.get_json(), _file98["report"]))
# the run as it was, for what follows
_cand.report, _cand.report_end, _cand.title, _cand.rewrite, _cand.edited, _cand.brief_outcome = _was95
BAMBOO.store.save(BAMBOO.notebook); BAMBOO.store.record(BAMBOO.notebook, _cand); BAMBOO._unit_text = _unit95; RR.memory.refresh_soon = _refresh95
_routes_rp, _step95 = open(os.path.join(ROOT, "web_app", "report_routes.py"), encoding="utf-8").read(), _insp30.getsource(B.BambooAI.edit_report)
_load95 = _app_ex[_app_ex.index("def load_thread("):_app_ex.index("@app.route('/get_chain_preview/")]
check("the app serves the two routes, each behind the sign-in, and asks nothing of the account for them; the instance's step calls no model, settles no chain and stays on its thread; a "
      "passage of another thread's documents is read from that thread's folder; a thread loaded from Saved workflows brings the report of a chain along where the chain's copy of the "
      "page is older than the record",
      "from report_routes import report_bp" in _app_ex and "app.register_blueprint(report_bp)" in _app_ex and _routes_rp.count("@requires_auth") == _routes_rp.count("@report_bp.route(") == 2
      and "query_refusal" not in _routes_rp and "_stream" not in _routes_rp and "self._llm" not in _step95 and "charge_for_completed_query" not in _step95 and "self._ready(" not in _step95
      and "self._on_thread(" not in _step95 and "nb = self._thread_notebook(thread_id)" in _step95
      and "u = self._document_unit(unit_id, thread_id)" in _insp30.getsource(B.BambooAI._unit_text) and "self._documents_dir(thread_id)" in _insp30.getsource(B.BambooAI._document_unit)
      and "if edit.reported(run) and run.edited and (chain_data.get('reportHead') or {}).get('edited') != run.edited:\n                    response['report'] = edit.view(nb, run)" in _load95, None)
