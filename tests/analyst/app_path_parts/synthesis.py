# ---- the synthesis of a thread (0373, docs/SYNTHESIS_DESIGN.md): its three steps through the routes and the instance. Every call is on the Synthesis seat - here the
# ---- analyst's -, logged as the Synthesis's under one chain of the synthesis's own; the marks and the outline are no query of their own, the writing is one, and the chain is charged then
import synthesis_routes as YR
from analyst import synthesis as _sy
_wy = Flask("ty"); _wy.secret_key = "t"; _wy.register_blueprint(YR.synthesis_bp); _wyc = _wy.test_client()
with _wyc.session_transaction() as _sess: _sess["session_id"] = "s1"
def _syn(route, payload):
    r = _wyc.post(route, json=payload)
    return r.status_code, [json.loads(ln) for ln in r.get_data(as_text=True).splitlines() if ln.strip()]
BAMBOO._on_thread("1077")
_list70 = [{"n": k + 1, "id": r.id, "plots": 1 - k} for k, r in enumerate([r for r in sorted(BAMBOO.notebook.runs.values(), key=lambda r: r.created) if r.status == "answered"][:2])]      # the first chain with a plot the page holds
_store70 = _sy.SynthesisStore(os.path.join(work, "storage", "u1"))
_get70 = _wyc.get("/synthesis/1077").get_json()
state["synthesis_seen"], state["synthesis"] = [], ['{"chains": {"1": {"mark": "key", "why": "The comparison asked for."}, "2": {"mark": "supporting", "why": "A check of it."}}, "numbers": []}']
BAMBOO.kill_signal = True; BAMBOO._stop_event.set()                       # a run stopped earlier left the signal set
_n70, _chain70, _charged70, _runs70, _auth["counted"] = len(state["calls"]), BAMBOO.chain_id, list(_charged), len(BAMBOO.notebook.runs), []
_st70, _ln70 = _syn("/synthesis/pick", {"thread_id": "1077", "chains": _list70})
_seat70, _kw70, _on70, _sys70, _user70 = state["synthesis_seen"][-1]
_picks70 = (_ln70[-1].get("synthesis") or {}).get("picks")
check("/synthesis/pick, the first time: the marks are suggested - one call, the suggestion's instructions at a lowered effort on the analyst's seat, logged as the Synthesis's under a chain of "
      "its own that is no run of the thread -, and the stream ends on the chains as the synthesis reads them, the marks and why - the key chain's plot marked as its chain, the reply "
      "marking none (0399). It is authorised as a query is, and not counted; nothing is charged yet: the synthesis's chain waits for the writing. The marks and the reasons are kept "
      "with the thread",
      _get70 == {"synthesis": {}} and _st70 == 200 and len(state["calls"]) == _n70 + 1 and _seat70 == "Investigator" and _kw70.get("label") == "Synthesis" and _kw70.get("reasoning_effort") == _sy.EFFORT
      and _sys70 == _sy.PROMPTS["suggest"] and [c["id"] for c in _ln70[-1]["synthesis"]["chains"]] == [c["id"] for c in _list70]
      and _picks70 == {"chains": {_list70[0]["id"]: "key", _list70[1]["id"]: "supporting"}, "numbers": [], "plots": {_list70[0]["id"] + ":1": "key"}, "off": []}
      and _ln70[-1]["synthesis"]["why"] == {_list70[0]["id"]: "The comparison asked for.", _list70[1]["id"]: "A check of it."}
      and str(_on70) not in BAMBOO.notebook.runs and _on70 != _chain70 and len(BAMBOO.notebook.runs) == _runs70 and _logged(_on70) == ["Synthesis"] and _charged == _charged70 and _auth["counted"] == [False]
      and _on70 in BAMBOO._unsettled and BAMBOO._synthesising == {"1077": _on70} and _store70.read("1077") == {"picks": _picks70, "why": _ln70[-1]["synthesis"]["why"]}
      and BAMBOO.chain_id == _chain70 and BAMBOO.kill_signal is False and not BAMBOO._stop_event.is_set(), (_st70, _ln70[-1:], _seat70, _kw70, _on70, _auth["counted"]))
_auth["counted"] = []
_st71, _ln71 = _syn("/synthesis/pick", {"thread_id": "1077", "chains": _list70})
state["synthesis"] = ['{"title": "B above A", "sections": [{"heading": "B is above A", "purpose": "The comparison.", "chains": [1, 2], "plots": ["1.1"]}]}']
_st72, _ln72 = _syn("/synthesis/outline", {"thread_id": "1077", "chains": _list70, "picks": _picks70})
_counted72, _calls72 = list(_auth["counted"]), len(state["calls"])
_st73, _ln73 = _syn("/synthesis/outline", {"thread_id": "1077", "chains": _list70, "picks": _picks70})
_outline70 = (_ln72[-1].get("synthesis") or {}).get("outline")
check("... asked again, the marks come back as kept, with no call and nothing asked of the account; /synthesis/outline makes the outline - one call under the same chain, authorised and not "
      "counted - and keeps it with the marks it was made for; asked again with the same marks, it comes back as kept",
      _st71 == 200 and _ln71[-1]["synthesis"]["picks"] == _picks70 and _ln71[-1]["synthesis"]["why"] == _ln70[-1]["synthesis"]["why"] and _calls72 == _n70 + 2 and _counted72 == [False]
      and _st72 == 200 and _outline70 == {"title": "B above A", "sections": [{"heading": "B is above A", "purpose": "The comparison.", "chains": [c["id"] for c in _list70], "plots": [_list70[0]["id"] + ":1"]}],
                                          "appendix": []}
      and state["synthesis_seen"][-1][2] == _on70 and state["synthesis_seen"][-1][3] == _sy.PROMPTS["outline"] and _logged(_on70) == ["Synthesis"] * 2
      and _store70.read("1077")["outline"] == _outline70 and _store70.read("1077")["made_for"] == _sy.fingerprint(_picks70)
      and _st73 == 200 and _ln73[-1]["synthesis"]["outline"] == _outline70 and len(state["calls"]) == _calls72 and _charged == _charged70, (_ln71[-1:], _ln72[-1:], _counted72, _ln73[-1:]))
_renamed = {"title": "B is above A, and the check agrees", "sections": [dict(_outline70["sections"][0], heading="B leads")]}
state["synthesis"] = ["B is above A [chain 1] (Figure 1), and the check agrees [chain 2].", "OPENING:\nB is above A [chain 1].\n\nLIMITATIONS:\nOne trial only\nstands behind this [chain 1].\n\nA second would tell more."]
_auth["counted"] = []
_fig70 = {"json": '{"data": [], "layout": {}}'}
_st74, _ln74 = _syn("/synthesis/write", {"thread_id": "1077", "chains": _list70, "picks": _picks70, "outline": _renamed, "figures": {_list70[0]["id"] + ":1": _fig70, "x:1": {"json": "{}"}}})
_doc74 = ((_ln74[-1].get("synthesis") or {}).get("document")) or {}
check("/synthesis/write: a section at a time and then the opening, each one call under the same chain; the stream tells the page how far it is, then ends on the record with the document "
      "written from the outline as the person left it, its plot after its section; the plots it shows are kept with it, and only those. The writing is the synthesis's query: counted, "
      "and its chain charged now - the calls of the marks and the outline with it -, once; the instance holds no chain for the thread any more. Nothing was asked of the document: no "
      "call of the synthesis so far reads instructions, and the record keeps none (0386). The section is written as the next part of one account (0400): its call reads what is "
      "written so far - nothing yet - and what is to come - nothing: it is the last -, and of its chains which chain each followed; the limitations come as a passage, a paragraph "
      "to an item",
      _st74 == 200 and [ln for ln in _ln74 if ln.get("type") == "synthesis_progress"] == [{"type": "synthesis_progress", "done": 1, "of": 2}, {"type": "synthesis_progress", "done": 2, "of": 2}]
      and _doc74.get("title") == "B is above A, and the check agrees" and [s["heading"] for s in _doc74.get("sections", [])] == ["B leads"] and _doc74.get("opening") == "B is above A [chain 1]."
      and _doc74.get("limitations") == ["One trial only stands behind this [chain 1].", "A second would tell more."] and _doc74.get("kept") == {"key": [_list70[0]["id"]], "supporting": [_list70[1]["id"]]}
      and "\n\nSO FAR:\n(nothing yet: this section begins the account)\n\nNEXT:\n(nothing: this section is the last)\n\nTHIS SECTION:\nB leads\n" in state["synthesis_seen"][-2][4]
      and "=== chain 2 (supporting) ===\nFOLLOWS: chain 1\n" in state["synthesis_seen"][-2][4] and _sy.PROMPTS["section"].count("one account of the exploration") == 1
      and [s["figures"] for s in _doc74.get("sections", [])] == [[_list70[0]["id"] + ":1"]]
      and [x[3] for x in state["synthesis_seen"][-2:]] == [_sy.PROMPTS["section"], _sy.PROMPTS["closing"]] and all(x[2] == _on70 for x in state["synthesis_seen"])
      and _logged(_on70) == ["Synthesis"] * 4 and _auth["counted"] == [True] and _charged == _charged70 + [_on70] and _on70 not in BAMBOO._unsettled and BAMBOO._synthesising == {}
      and _wyc.get("/synthesis/1077").get_json() == {"synthesis": _ln74[-1]["synthesis"]} and _wyc.get("/synthesis/1077/figures").get_json() == {"figures": {_list70[0]["id"] + ":1": _fig70}}
      and not any("INSTRUCTIONS" in x[4] for x in state["synthesis_seen"]) and _store70.read("1077")["instructions"] == "", (_ln74[-2:], _auth["counted"], _charged[len(_charged70):]))
# the person's instructions for the document (0386): with an outline asked for again, then - others - with the writing
_asked81 = "Lead with the comparison.\n\nKeep the check short."
state["synthesis"] = ['{"title": "B above A", "sections": [{"heading": "B is above A", "purpose": "The comparison.", "chains": [1, 2], "plots": ["1.1"]}]}']
_st81, _ln81 = _syn("/synthesis/outline", {"thread_id": "1077", "chains": _list70, "picks": _picks70, "again": True, "instructions": "  " + _asked81 + " \n"})
_plan81, _kept81, _n82 = state["synthesis_seen"][-1], _store70.read("1077").get("instructions"), len(state["calls"])
_st82, _ln82 = _syn("/synthesis/pick", {"thread_id": "1077", "chains": _list70})
_st83, _ln83 = _syn("/synthesis/outline", {"thread_id": "1077", "chains": _list70, "picks": _picks70, "instructions": 7})
_kept83, _calls83 = _store70.read("1077").get("instructions"), len(state["calls"])
state["synthesis"] = ["Again [chain 1].", "OPENING:\nAgain [chain 1].\n\nLIMITATIONS:\n- Still one trial [chain 1]."]
_st75, _ln75 = _syn("/synthesis/write", {"thread_id": "1077", "chains": _list70, "picks": _picks70, "outline": _renamed, "instructions": "Keep the check short."})
_on75 = state["synthesis_seen"][-1][2]
check("... written again, it replaces the one written: a query of its own, its calls - the outline made again before it with them - under a new chain, charged at its end",
      _st75 == 200 and _ln75[-1]["synthesis"]["document"]["opening"] == "Again [chain 1]." and _on75 != _on70 and _logged(_on75) == ["Synthesis"] * 3 and _charged == _charged70 + [_on70, _on75]
      and _store70.read("1077")["document"]["opening"] == "Again [chain 1].", (_on75, _charged[len(_charged70):]))
check("the person's instructions for the document (0386), sent with an outline asked for again: they are the last part of what its call reads, without the space around them, and the "
      "record keeps them so",
      _st81 == 200 and _plan81[3] == _sy.PROMPTS["outline"] and _plan81[4].endswith("\n\nINSTRUCTIONS:\n" + _asked81) and _plan81[4].count("INSTRUCTIONS:") == 1 and _kept81 == _asked81,
      (_plan81[4][-120:], _kept81))
check("... the marks asked for come back with them, with no call: the dialog opens with what it was left with",
      _st82 == 200 and _ln82[-1]["synthesis"].get("instructions") == _asked81 and _ln82[-1]["synthesis"]["picks"] == _picks70 and _calls83 == _n82, _ln82[-1]["synthesis"].get("instructions"))
check("... an outline that is not made again keeps what the page sends all the same - and what is no text, as none",
      _st83 == 200 and "outline" in _ln83[-1]["synthesis"] and _kept83 == "" and _calls83 == _n82, (_ln83[-1], _kept83))
check("... sent with the writing, each of its calls - the section, then the opening - reads them as its last part, and the record keeps them with the document",
      [x[3] for x in state["synthesis_seen"][-2:]] == [_sy.PROMPTS["section"], _sy.PROMPTS["closing"]]
      and all(x[4].endswith("\n\nINSTRUCTIONS:\nKeep the check short.") for x in state["synthesis_seen"][-2:])
      and _ln75[-1]["synthesis"].get("instructions") == "Keep the check short." == _store70.read("1077").get("instructions"),
      ([x[4][-60:] for x in state["synthesis_seen"][-2:]], _store70.read("1077").get("instructions")))
# ---- a question about the document (0387): one call beside the synthesis, kept with it; gone when the document is written again
state["synthesis"] = ["It rests on chain 1.", "On the trial."]
_n84, _charged84, _auth["counted"] = len(state["calls"]), list(_charged), []
BAMBOO._synthesising["1077"] = 77                                         # a synthesis being made, its chain waiting: a question leaves it as it is
_ask84 = {"thread_id": "1077", "chains": _list70, "passage": "Again", "at": 0, "quote": " Again ", "question": " What does this rest on? ", "tab": "code"}
_st84, _ln84 = _syn("/synthesis/ask", _ask84)
_seat84, _kw84, _on84, _sys84, _user84 = state["synthesis_seen"][-1]
_asked84, _making84 = list((_ln84[-1].get("synthesis") or {}).get("asked") or []), dict(BAMBOO._synthesising)
BAMBOO._synthesising.clear()
_st85, _ln85 = _syn("/synthesis/ask", {**_ask84, "quote": "it", "question": "On which trial?"})
_on85, _user85 = state["synthesis_seen"][-1][2], state["synthesis_seen"][-1][4]
_asked85 = (_ln85[-1].get("synthesis") or {}).get("asked") or []
check("/synthesis/ask (0387): a question about a passage of the document - one call on the Synthesis seat, here the analyst's, on the ask part of the instructions at a lowered effort. "
      "The stream ends on everything asked about the document; the exchange is kept with the synthesis, at its passage - which stands in the synthesis, whatever tab the request names",
      _st84 == 200 and len(state["calls"]) == _n84 + 2 and _sys84 == _sy.PROMPTS["ask"] and _seat84 == "Investigator" and _kw84.get("reasoning_effort") == _sy.EFFORT
      and len(_asked84) == 1 and {k: _asked84[0][k] for k in ("tab", "view", "passage", "at", "quote", "question", "answer")}
      == {"tab": "synthesis", "view": "", "passage": "Again", "at": 0, "quote": "Again", "question": "What does this rest on?", "answer": "It rests on chain 1."}
      and _user84.startswith("DOCUMENT:\n# B is above A, and the check agrees\n\nAgain [chain 1].\n\n## 1. B leads\nAgain [chain 1].\n\n## Limitations and open questions\nStill one trial [chain 1].")
      and _user84.endswith("\n\nWHERE: in the synthesis\n\nPASSAGE:\nAgain\n\nASKED:\nWhat does this rest on?") and "CONVERSATION" not in _user84,
      (_st84, _ln84[-1:], _user84[-200:]))
check("... the call is logged as the Explainer's, as a question about an analysis is", _kw84.get("label") == "Explainer" and _logged(_on84) == ["Explainer"] and _logged(_on85) == ["Explainer"],
      (_kw84.get("label"), _logged(_on84)))
check("... under a chain of its own - no run of the thread, and not the chain of a synthesis being made, which is left as it is and waits",
      _on84 not in (_on70, _on75, 77) and _on85 not in (_on84, _on70, _on75, 77) and str(_on84) not in BAMBOO.notebook.runs and _making84 == {"1077": 77} and BAMBOO._synthesising == {},
      (_on84, _on85, _making84, BAMBOO._synthesising))
check("... and charged when it ends, each question once", _charged == _charged84 + [_on84, _on85] and 77 not in _charged, _charged[len(_charged84):])
check("... a second question, at the same passage: it reads the first, and says where it stands by its number; the synthesis keeps both, in the order asked, and the page is given "
      "them with the record",
      _st85 == 200 and [x["answer"] for x in _asked85] == ["It rests on chain 1.", "On the trial."]
      and "[1] Selected in the synthesis: Again\n    Asked: What does this rest on?\n    You answered: It rests on chain 1.\n\nWHERE: at the passage of [1] again\n\nPASSAGE:\nit" in _user85
      and _store70.read("1077")["asked"] == _asked85 and _wyc.get("/synthesis/1077").get_json()["synthesis"]["asked"] == _asked85,
      (_user85[-300:], [x.get("answer") for x in _asked85]))
_counted85, _n86, _charged86, _auth["counted"] = list(_auth["counted"]), len(state["calls"]), list(_charged), []
_r86 = [_wyc.post("/synthesis/ask", json=dict(_ask84, **bad)) for bad in ({"passage": " "}, {"at": "0"}, {"question": ""}, {"passage": "x" * 8001}, {"chains": []})]
_auth["refuse"] = ({"error": "authorization_failed", "message": "You need $0.010 per query but your balance is $0.00. Please add funds to continue."}, 403)
_r87 = _wyc.post("/synthesis/ask", json=_ask84)
_auth["refuse"] = None
state["synthesis"] = [RuntimeError("the provider is away")]
_st88, _ln88 = _syn("/synthesis/ask", _ask84)
check("... a question that cannot be taken is refused outright, in words - no passage, no occurrence, no question, a passage too long, no chains -; a refusal of the account's is "
      "passed on, with no call; a provider that fails ends the stream on the reason. What was asked before stays",
      [r.status_code for r in _r86] == [400] * 5 and [r.get_json()["error"] for r in _r86] == ["The selection could not be placed: select it again."] * 2
      + ["A question is needed.", "The selection is too long to explain: select less.", "The thread and its chains are needed."]
      and _r87.status_code == 403 and _r87.get_json()["message"].startswith("You need $0.010")
      and _ln88[-1] == {"synthesis": {"error": "No answer was written: the provider is away"}} and _store70.read("1077")["asked"] == _asked85,
      ([r.get_json() for r in _r86], _r87.status_code, _ln88[-1]))
check("... a question is a query for the account, as a question about an analysis is: each is authorised and counted - the two answered, the one the account refused and the one "
      "the provider failed -, and one that cannot be taken is not asked of the account at all",
      _counted85 == [True, True] and _auth["counted"] == [True, True], (_counted85, _auth["counted"]))
# ---- a text of the document changed by hand (0389): no call, no query; kept with the synthesis; gone when the document is written again
_n90, _charged90, _auth["counted"] = len(state["calls"]), list(_charged), []
_doc90 = _store70.read("1077")["document"]
_r90 = _wyc.post("/synthesis/edit", json={"thread_id": "1077", "part": "section", "section": 0, "text": " Again [chain 1].\n\nBy hand: a lead of 7.77. ", "as_of": _doc90["when"]})
_got90 = (_r90.get_json() or {}).get("synthesis") or {}
_kept90 = _store70.read("1077")
_r91 = _wyc.post("/synthesis/edit", json={"thread_id": 1077, "part": "title", "text": "B leads,\n by hand", "as_of": (_got90.get("document") or {}).get("edited")})
_doc91 = ((_r91.get_json() or {}).get("synthesis") or {}).get("document") or {}
_same90 = lambda a, b, *but: {k: v for k, v in a.items() if k not in but} == {k: v for k, v in b.items() if k not in but}          # noqa: E731
check("/synthesis/edit (0389): a text of the document as the person changed it by hand - here a section's, then the title - is kept with the synthesis at once, and the record comes "
      "back: the text as changed, a number in it that is none of the numbers kept marked, the day it was edited; nothing else of the document, and nothing else of the record - what "
      "was asked, the instructions - changes. The next edit is of the document as the one before left it",
      _r90.status_code == 200 and _got90["document"]["sections"][0]["text"] == "Again [chain 1].\n\nBy hand: a lead of 7.77." and _got90["document"]["flags"] == {"0": ["7.77"]}
      and "edited" not in _doc90 and abs(_got90["document"]["edited"] - _time.time()) < 60 and _same90(_got90["document"], _doc90, "sections", "flags", "edited")
      and _kept90 == _got90 and _kept90["asked"] == _asked85 and _kept90["instructions"] == "Keep the check short."
      and _r91.status_code == 200 and _doc91["title"] == "B leads, by hand" and _same90(_doc91, _got90["document"], "title", "edited") and _doc91["edited"] >= _got90["document"]["edited"]
      and _wyc.get("/synthesis/1077").get_json()["synthesis"]["document"] == _doc91 == _store70.read("1077")["document"],
      (_r90.status_code, _got90.get("document"), _r91.get_json()))
check("... no call is made for it, the account is not asked, and nothing is charged: an edit is no query",
      len(state["calls"]) == _n90 and _charged == _charged90 and _auth["counted"] == [], (len(state["calls"]) - _n90, _auth["counted"]))
_edit = lambda **change: _wyc.post("/synthesis/edit", json={**{"thread_id": "1077", "part": "opening", "text": "By hand.", "as_of": _doc91.get("edited")}, **change})          # noqa: E731
_r92 = [_edit(as_of=_doc90["when"]), _edit(part="numbers"), _edit(part="section", section=5), _edit(text="  "), _edit(thread_id=None), _edit(thread_id="1999")]
check("... what cannot be kept is refused in words, and the document stays as it was: an edit of a document that has changed since the page read it - here by the edit before -, a "
      "text that is none of the document's, a text left empty, a request without its thread, a thread with no synthesis written",
      [r.status_code for r in _r92] == [400] * 6
      and [r.get_json()["error"] for r in _r92] == [_sy.CHANGED, _sy.NO_TEXT, _sy.NO_TEXT, _sy.LEFT_EMPTY, "The thread is needed.", "This thread has no synthesis written: there is nothing to edit."]
      and _store70.read("1077")["document"] == _doc91 and not os.path.exists(os.path.join(work, "storage", "u1", "syntheses", "1999.json")), [r.get_json() for r in _r92])
state["synthesis"] = ["From the text as edited."]
_st93, _ln93 = _syn("/synthesis/ask", {**_ask84, "question": "What does it say now?"})
_user93 = state["synthesis_seen"][-1][4]
check("... a question about the document asked after it reads the document as edited - the title, the section's text",
      _st93 == 200 and _user93.startswith("DOCUMENT:\n# B leads, by hand\n\nAgain [chain 1].\n\n## 1. B leads\nAgain [chain 1].\n\nBy hand: a lead of 7.77.\n\n## Limitations and open questions\n")
      and _store70.read("1077")["document"] == _doc91 and len(_store70.read("1077")["asked"]) == 3, _user93[:200])
state["synthesis"] = ["Again [chain 1].", "OPENING:\nAgain [chain 1].\n\nLIMITATIONS:\n- Still one trial [chain 1]."]
_st89, _ln89 = _syn("/synthesis/write", {"thread_id": "1077", "chains": _list70, "picks": _picks70, "outline": _renamed, "instructions": "Keep the check short."})
check("... written again, the document is another: what was asked about the one before goes with it - and so do the edits made to it by hand (0389): the title and the text are the "
      "writing's, and the document has no day of an edit",
      _st89 == 200 and "asked" not in _ln89[-1]["synthesis"] and "asked" not in _store70.read("1077") and _ln89[-1]["synthesis"]["document"]["opening"] == "Again [chain 1]."
      and _ln89[-1]["synthesis"]["document"]["title"] == _doc90["title"] and _ln89[-1]["synthesis"]["document"]["sections"][0]["text"] == "Again [chain 1]."
      and "edited" not in _ln89[-1]["synthesis"]["document"] and _ln89[-1]["synthesis"]["document"]["flags"] == {},
      (sorted(_ln89[-1]["synthesis"]), _ln89[-1]["synthesis"].get("document")))
_n76, _charged76, _auth["counted"] = len(state["calls"]), list(_charged), []
_r76 = [_wyc.post(u, json=p) for u, p in (("/synthesis/pick", {"chains": _list70}), ("/synthesis/outline", {"thread_id": "1077"}), ("/synthesis/write", {"thread_id": "1077", "chains": [{"n": "1", "id": "../x"}]}))]
_auth["refuse"] = ({"error": "authorization_failed", "message": "You need $0.010 per query but your balance is $0.00. Please add funds to continue."}, 403)
_r77 = [_wyc.post("/synthesis/write", json={"thread_id": "1077", "chains": _list70, "picks": _picks70, "outline": _renamed}),
        _wyc.post("/synthesis/pick", json={"thread_id": "1077", "chains": _list70, "again": True})]
_auth["refuse"] = None
check("a request without its thread, or without chains it can read, is refused outright; a refusal of the account's is passed on - for the writing, and for marks asked for again - with "
      "no call and no charge",
      [r.status_code for r in _r76] == [400] * 3 and {r.get_json()["error"] for r in _r76} == {"The thread and its chains are needed."}
      and [r.status_code for r in _r77] == [403, 403] and _r77[0].get_json()["message"].startswith("You need $0.010") and _auth["counted"] == [True, False]
      and len(state["calls"]) == _n76 and _charged == _charged76, ([r.get_json() for r in _r76], _auth["counted"]))
state["synthesis"] = ["Not JSON.", "Still not."]
_st78, _ln78 = _syn("/synthesis/pick", {"thread_id": "1077", "chains": _list70, "again": True})
_on78 = state["synthesis_seen"][-1][2]
state["synthesis"] = [RuntimeError("the provider is away")]
_st79, _ln79 = _syn("/synthesis/outline", {"thread_id": "1077", "chains": _list70, "picks": _picks70, "again": True, "instructions": "Never kept."})
state["synthesis"] = [RuntimeError("the provider is away")]
_st80, _ln80 = _syn("/synthesis/write", {"thread_id": "1077", "chains": _list70, "picks": _picks70, "outline": _renamed, "instructions": "Never kept."})
check("a step that brings nothing ends on the reason in words: marks asked for again whose replies cannot be read - the two calls logged under a new chain, which waits -; a "
      "provider that fails, for the outline and for the writing; the writing that failed settles its chain all the same - charged -, and the next synthesis starts a chain of its own. What was "
      "kept stays - the document, and the instructions it was written under: those a failed step was sent are not kept (0386)",
      _ln78[-1] == {"synthesis": {"error": "The suggestion could not be made: the model's reply could not be read (it holds no JSON object)."}} and _logged(_on78) == ["Synthesis"] * 2
      and _on78 not in (_on70, _on75) and _ln79[-1] == {"synthesis": {"error": "The outline could not be made: the provider is away"}}
      and _ln80[-1] == {"synthesis": {"error": "The synthesis was not written: the provider is away"}} and _charged[-1] == _on78 and BAMBOO._synthesising == {}
      and _store70.read("1077")["document"]["opening"] == "Again [chain 1]." and _store70.read("1077")["instructions"] == "Keep the check short.",
      (_ln78[-1], _ln79[-1], _ln80[-1], BAMBOO._synthesising, _store70.read("1077").get("instructions")))
state["synthesis"] = ['{"chains": {"1": {"mark": "key"}}, "numbers": []}']
_syn("/synthesis/pick", {"thread_id": "1077", "chains": _list70, "again": True})
_left70 = BAMBOO._synthesising.get("1077")
_routes_y = open(os.path.join(ROOT, "web_app", "synthesis_routes.py"), encoding="utf-8").read()
_clean_y = open(os.path.join(ROOT, "web_app", "cleanup.py"), encoding="utf-8").read()
check("the app serves the seven routes, each behind the sign-in; a saved thread's card is told of its synthesis, and a thread deleted - or its last chain - takes it along; the writing is a "
      "query, and so is a question about the document (0387) - the marks and the outline are authorised and not counted, and a text changed by hand asks the account nothing (0389); "
      "the seat is the Synthesis's where the configuration has it, else the plain version's",
      "from synthesis_routes import synthesis_bp" in _app_ex and "app.register_blueprint(synthesis_bp)" in _app_ex and _routes_y.count("@requires_auth") == _routes_y.count("@synthesis_bp.route(") == 7
      and "'synthesis': syntheses.written(thread_id)" in _app_ex and _app_ex.count("SynthesisStore(user_path('storage')).remove(thread_id)") == 2 and "_remove_syntheses(user_id, favorite_thread_ids)" in _clean_y
      and _routes_y.count("query_refusal(count=False)") == 2 and _routes_y.count("query_refusal()") == 2
      and "'Synthesis' if 'Synthesis' in self._seats() else self._rewrite_seat()" in _insp30.getsource(B.BambooAI._synthesis_seat), None)
_charged28 = list(_charged)
BAMBOO.cleanup()
check("a brief the Pathfinder talked in and no analysis followed, and a synthesis not written: their calls are charged when the instance is torn down, once",
      _charged28[0] == int(_c2) and sorted(_charged[len(_charged28):]) == sorted([int(_c6), int(_op3["chain_id"]), _left70]) and BAMBOO._unsettled == set(), (_charged, BAMBOO._unsettled))
