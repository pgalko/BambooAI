# ---- 0395: a reading brings the figures agreed for the analysis it found, off the thread's record, and the Pathfinder reads them under that analysis
_brief5 = dict(_nbm.runs["7302"].brief)
_nbm.runs["7302"].brief = {**_brief5, "figures": [{"title": "Height of each arm", "kind": "bar", "x": "arm", "y": "height"}]}
_NBS3(_su3).save(_nbm)
_opf5 = _wac.post("/architect/open", json={"question": "And the heights this autumn?"}).get_json()
state["architect"], state["memory"] = [json.dumps({"say": "I am looking in your saved analyses.", "recall": True}), json.dumps({"say": "You drew the heights as bars then."})], _reads()
_lnf5 = _say({"thread_id": _opf5["thread_id"], "chain_id": _opf5["chain_id"], "text": "Go on."})[1]
_mt5 = _lnf5[-1]["architect"]["framing"]["turns"][-1]
_say({"thread_id": _opf5["thread_id"], "chain_id": _opf5["chain_id"]})
_seen5f = state["architect_seen"][-1][3]
_edge5 = [{"thread": "7301", "run": "9999", "data": {}}]
BAMBOO._from_record(_edge5)
_nbm.runs["7302"].brief = _brief5
_NBS3(_su3).save(_nbm)
_mem3.refresh(_su3)
check("a reading brings the figures agreed for the analysis it found (0395): the host reads them off the thread's record - the memory view holds a brief as text - in words, as that run's analyst "
      "was given them; the turn keeps them by the analysis' id, and the Pathfinder's next prompt has them under the analysis: a brief that builds on it can take them over as they were. An "
      "analysis that had none brings none, nor does one that is not on record",
      _mt5["who"] == "memory" and _mt5.get("figures") == {"7301/7302": ['"Height of each arm" - bars; x: arm; y: height']}
      and f'\n[1] {_mt5["found"][0]["when"]} "Was B above A in spring?": in its report "B led A by 3 units" - The same comparison, in spring.\n    Figures agreed with the person:\n'
          '    1. "Height of each arm" - bars; x: arm; y: height\n' in _seen5f
      and "figures" not in _mt and _edge5[0]["figures"] == [] and _same3[0]["figures"] == [] and state["architect"] == [], (_mt5, _seen5f[-700:], _edge5))
_read_was = BAMBOO.memory_read
def _boom(*a, **kw):
    raise RuntimeError("the executor is away")
BAMBOO.memory_read = _boom
_opm2 = _wac.post("/architect/open", json={"question": "And the hours?"}).get_json()
state["architect"] = [json.dumps({"say": "Looking.", "recall": True})]
_stm4, _lnm4 = _say({"thread_id": _opm2["thread_id"], "chain_id": _opm2["chain_id"], "text": "Go on."})
BAMBOO.memory_read = _read_was
_t4 = _lnm4[-1]["architect"]["framing"]["turns"]
os.remove(_favm)
check("a reading that cannot be made does not lose the Pathfinder's reply: the turn says why, in words, and the skip of the exchange before does not reach this one",
      [t["who"] for t in _t4] == ["person", "architect", "memory"] and _t4[-1]["failed"] == "The saved analyses could not be read: the executor is away" and _t4[1]["text"] == "Looking."
      and not BAMBOO._skip_saved.is_set(), _t4[-1])
state["architect"] = [json.dumps({"say": "Say what to look for."})]
_stm9, _lnm9 = _say({"thread_id": _opm2["thread_id"], "chain_id": _opm2["chain_id"], "text": "Look.", "look": True})
_t9 = _lnm9[-1]["architect"]["framing"]["turns"]
check("/architect/say: the person has no request of their own for the saved analyses (0308) - a message that carries the `look` of the page before is one the Pathfinder replies to, and nothing is read",
      [t["who"] for t in _t9][-2:] == ["person", "architect"] and _t9[-1]["text"] == "Say what to look for." and sum(1 for t in _t9 if t["who"] == "memory") == 1, _t9[-2:])
# the question worded (0308, §2.18): the Pathfinder's wording is the question from its reply on - a version like any other. The person changes it by hand or goes back to an earlier version:
# the version on their screen rides with what they do next, and the analysis runs under it
_wording = "Total the hours of each arm, and compare them."
_cw = _opm2["chain_id"]
state["architect"] = [json.dumps({"say": "I have put that into the question.\n\nIs that what you mean?", "wording": _wording, "brief": {"question": "Sneaked in"}})]
_stw1, _lnw1 = _say({"thread_id": _opm2["thread_id"], "chain_id": _cw, "text": "The hours of each arm."})
_fw = _lnw1[-1]["architect"]["framing"]
_then = BAMBOO.notebook.runs[str(_cw)].question
state["architect"] = [json.dumps({"say": "Ready when you are."})]
_stw3, _lnw3 = _say({"thread_id": _opm2["thread_id"], "chain_id": _cw, "text": "Good."})
_filew = json.load(open(os.path.join(work, "storage", "u1", "threads", f'{_opm2["thread_id"]}.json'), encoding="utf-8"))["runs"][str(_cw)]
check("/architect/say, the question worded (0308): the Pathfinder's message keeps its lines, and the wording it gives is the question from that reply on, whatever the reply wrote under the brief's "
      "question - a version of the Pathfinder's, kept with its message, the run's question on the record at once, and the question the Pathfinder reads from then on, with how it was first asked. "
      "Nothing waits to be taken",
      (_fw["turns"][-1]["text"], _fw["turns"][-1].get("wording"), _then) == ("I have put that into the question.\n\nIs that what you mean?", _wording, _wording)
      and (_fw["versions"][-1]["by"], _fw["versions"][-1]["changed"], _fw["versions"][-1]["brief"]["question"]) == ("architect", ["question"], _wording) and not hasattr(_arch, "pending")
      and _fw["versions"][0]["brief"]["question"] == "And the hours?" and _filew["question"] == _wording and len(_fw["versions"]) == 2
      and f"\n\nQUESTION:\n{_wording}\n(first asked as: And the hours?)\n\nBRIEF (version 2):" in state["architect_seen"][-1][3], (_fw["versions"][-1], _filew["question"]))
_second = "Total the hours of each arm, month by month."
state["architect"] = [json.dumps({"say": "Then like this.", "wording": _second})]
_stw4, _lnw4 = _say({"thread_id": _opm2["thread_id"], "chain_id": _cw, "text": "By month, rather."})
_fw4 = _lnw4[-1]["architect"]["framing"]
state["architect"] = [json.dumps({"say": "Noted.", "brief": {"decision": "to see which arm works more"}})]
_stw5, _lnw5 = _say({"thread_id": _opm2["thread_id"], "chain_id": _cw, "text": "It is to see which arm works more.", "step": 5})      # the person stepped back to step 5 - before "By month, rather." - and answers from it
_fw5, _seen5 = _lnw5[-1]["architect"]["framing"], state["architect_seen"][-1][3]
_q5 = BAMBOO.notebook.runs[str(_cw)].question
state["architect"] = [json.dumps({"say": "Still here."}), json.dumps({"say": "And here."})]
_fw6 = _say({"thread_id": _opm2["thread_id"], "chain_id": _cw, "text": "And the one before?", "step": 6})[1][-1]["architect"]["framing"]       # to step 6, on the way left, and a reply that changes nothing
_q6 = BAMBOO.notebook.runs[str(_cw)].question
_fw7 = _say({"thread_id": _opm2["thread_id"], "chain_id": _cw, "text": "A word for a number.", "step": "2"})[1][-1]["architect"]["framing"]
_took = _wac.post("/architect/brief", json={"thread_id": _opm2["thread_id"], "chain_id": _cw, "changed": ["thinks"], "step": 6,
                                            "brief": {**_fw7["versions"][2]["brief"], "thinks": "one arm works more"}}).get_json()["framing"]      # a change by hand, made at step 6: the page sends the brief that stands there with it
_shape = lambda f: [(x["k"], x["from"], x["v"], x["made"], x["turns"]) for x in f["steps"]]      # noqa: E731
_texts = lambda turns: [t.get("text") for t in turns if t["who"] == "person"]                    # noqa: E731
check("the step on the person's screen (0316): an answer sent from an earlier step goes on from it. The Pathfinder reads the question and the brief as they stood there and the conversation up to "
      "there - not what was said after, and no word that the person went back - and its change is one more version made on that brief, the run's question the one that stood there; message and "
      "reply are a step that follows the one gone to, and what the steps left hold is set aside. A reply that changes nothing leaves that step's version in use, the framing names it, and the "
      "run's question is its. `step` is a whole number: a number in words names none, and the conversation goes on from the step in use. A change by hand made at a step is the brief that "
      "stood there with the change - the page sends it - a version of the person's, the last and the one in use, a step of its own that follows the one it was made at; the run's question follows",
      len(_fw4["versions"]) == 3 and _shape(_fw4)[-1] == (6, 5, 3, [3], 2) and [t["who"] for t in _fw5["turns"]][-3:] == ["architect", "person", "architect"]
      and _texts(_fw5["turns"])[-2:] == ["Good.", "It is to see which arm works more."] and _shape(_fw5)[-1] == (7, 5, 4, [4], 2) and (_fw5["step"], _fw5["tip"]) == (7, 7)
      and [t.get("text") for t in _fw5["aside"]["6"]["turns"]] == ["By month, rather.", "Then like this."]
      and _fw5["versions"][-1]["brief"] == {"question": _wording, "decision": "to see which arm works more"} and len(_fw5["versions"]) == 4 and "at" not in _fw5 and _q5 == _wording
      and f"QUESTION:\n{_wording}\n(first asked as: And the hours?)\n\nBRIEF (version 2):" in _seen5
      and "\nPathfinder: Ready when you are.\nPerson: It is to see which arm works more.\n\nReply with the JSON object." in _seen5 and "By month" not in _seen5 and "went to version" not in _seen5
      and _fw6["at"] == 3 and len(_fw6["versions"]) == 4 and _shape(_fw6)[-1] == (8, 6, 3, [], 2) and _fw6["turns"][-1]["v"] == 3 and _q6 == _second
      and _texts(_fw6["turns"])[-2:] == ["By month, rather.", "And the one before?"] and sorted(_fw6["aside"]) == ["7"]
      and _fw7["at"] == 3 and [t["who"] for t in _fw7["turns"]][-2:] == ["person", "architect"] and _shape(_fw7)[-1] == (9, 8, 3, [], 2)
      and (_took["versions"][-1]["by"], _took["versions"][-1]["changed"], _took["versions"][-1]["n"]) == ("person", ["thinks"], 5) and "at" not in _took
      and _took["versions"][-1]["brief"] == {"question": _second, "thinks": "one arm works more"} and BAMBOO.notebook.runs[str(_cw)].question == _second
      and _shape(_took)[-1] == (10, 6, 5, [5], 0) and (_took["step"], _took["tip"]) == (10, 10) and _took["turns"] == _fw4["turns"] and sorted(_took["aside"]) == ["7", "8", "9"]
      and _took["calls"] == _fw7["calls"], (_shape(_fw5)[-1], _fw6.get("at"), _shape(_took)[-1], _took["versions"][-1]))
from analyst.brief import said as _said_of
_keep_s4, _n30 = (state["script"], state["i"]), len(state["calls"])
state.update(i=0, script=["###NOTE###\n" + NOTE + "\n###ACTION###\nREPORT\n# Hours\n\n## Answer\nNothing was computed.\n\n## Against the brief\n- chance: cannot tell.\n\n## Did not fit\nNothing."])
BAMBOO.output_manager.add_user_input("And the hours?")                 # a page that still holds the question as it was first asked
while not q.empty(): q.get()
BAMBOO.pd_agent_converse(thread_id=_opm2["thread_id"], chain_id=None, mode="deep", run_id=_cw, step=7)      # Start analysis with step 7 on screen, whose brief is version 4: the last is version 5
state["script"], state["i"] = _keep_s4
_wprompt = next((u for a, u in state["calls"][_n30:] if "TASK: turn 1" in u), "")
_wrun = BAMBOO.notebook.runs[str(_cw)]
check("Start analysis with another step on screen (0316): the Analyst is asked the question that stood there and reads the brief that stood there - not the last one's, and not what the page sends "
      "as the question; the run keeps every version, and its framing says which step it started from, for the page to show. The conversation the run keeps - what a later question may open, and "
      "what is remembered of a saved analysis - is the way to that step: nothing of the ways left",
      ("\n\nQUESTION:\n" + _wording + "\n\nBRIEF (agreed with the person before this run):\nWhat the answer is for: to see which arm works more\n") in _wprompt
      and "And the hours?" not in _wprompt and "month by month" not in _wprompt and "What the person thinks" not in _wprompt
      and _wrun.question == _wording and _wrun.status == "answered" and _wrun.framing["at"] == 4 and len(_wrun.framing["versions"]) == 5 and (_wrun.framing["step"], _wrun.framing["tip"]) == (7, 7)
      and "Person: It is to see which arm works more." in _said_of(_wrun.framing) and "By month" not in _said_of(_wrun.framing) and "And the one before?" not in _said_of(_wrun.framing)
      and sorted(_wrun.framing["aside"]) == ["6", "8", "9"] and len(_wrun.framing["steps"]) == 10
      and (_wrun.brief.get("decision"), _wrun.brief.get("thinks"), _wrun.brief.get("version")) == ("to see which arm works more", None, 4), (_wprompt[:500], _wrun.question, _wrun.framing.get("at")))
# the figures and their draft (0309, 0310; §2.19, §2.20): the figures a reply gives are a part of the brief - a version; after the reply a draft of them is drawn, by a cell that
# runs with no data, and kept beside the record; the person takes one out by hand; the Analyst and the step that draws read the ones that stand, in words - the step nothing of their draft (0379)
from analyst import draft as _draft, tools as _tools
from bambooai.bambooai import DRAFT_GUARD
import subprocess as _sub
_pp_was = os.environ.get("PYTHONPATH")
if _sub.run([sys.executable, "-c", "import plotly.graph_objects"], capture_output=True).returncode:      # the cell's kernel has no Plotly here: the stack's stand-in, by its whole path
    os.environ["PYTHONPATH"] = os.path.join(ROOT, "tools", "stack", "fakepkgs") + (os.pathsep + _pp_was if _pp_was else "")
_opf = _wac.post("/architect/open", json={"question": "Chart the hours of each arm."}).get_json()
_cf, _tf = _opf["chain_id"], _opf["thread_id"]
_figs = [{"title": "Hours of each arm", "kind": "bar", "x": "arm", "y": "hours", "series": ["A", "B"], "note": "Which arm works more."},
         {"title": "The rule given", "kind": "line", "x": "x", "y": "y", "series": [{"name": "the rule", "points": [[0, 0], [1, 1], [2, 4]]}]},
         {"title": "Hours by month", "kind": "line", "series": ["A", "B"]}]
_cell_f = ("import plotly.graph_objects as go\ntry:\n    rows = len(df)\nexcept Exception:\n    rows = -1\n"
           "f1 = go.Figure(go.Bar(x=['A', 'B'], y=[rows, rows])); f1.update_layout(title='Hours of each arm'); f1.show()\n"
           "f2 = go.Figure(go.Scatter(x=[0, 1, 2], y=[0, 1, 4])); f2.update_layout(title='The rule given', meta='computed'); f2.show()\n"
           "f3 = go.Figure(go.Scatter(x=[1, 2], y=[3, 4])); f3.update_layout(title='Hours by month'); f3.show()")
state["architect"] = [json.dumps({"say": "A draft is being drawn. Is that what you want to see?", "figures": _figs})]
state["draft"], state["draft_seen"] = ["```python\n" + _cell_f + "\n```"], []
_nlog = len(_logged(_cf))
_stf, _lnf = _say({"thread_id": _tf, "chain_id": _cf, "text": "Show me what it will look like."})
_ff = _lnf[-1]["architect"]["framing"]
_bf, _kf = _ff["versions"][-1]["brief"], _ff["versions"][-1].get("keys") or [None] * 3
_midf = [e for e in _lnf if e.get("type") == "architect_draft"]
_thread_text = open(os.path.join(work, "storage", "u1", "threads", f"{_tf}.json"), encoding="utf-8").read()
_filef = json.loads(_thread_text)["runs"][str(_cf)]
_plotf = lambda k: os.path.join(work, "storage", "u1", "drafts", str(_tf), str(_cf), f"{k}.json")      # noqa: E731
_got2 = _wac.get(f"/architect/draft/{_tf}/{_cf}/{_kf[1]}")
check("/architect/say, the figures and their draft (0310): the figures a reply gives are the brief's from that reply on - a version of the Pathfinder's, each figure a description and no more: "
      "points a reply gives are not kept. The framing names each figure's key beside its version - once drawn, the key its draft is kept under: the figure's alone where its numbers are made up, "
      "its own under the question where it was computed, each with the cell that drew it (0396). A draft follows the reply in the same exchange: the stream first carries the framing with the "
      "reply - the page shows it while the draft is drawn - and ends on the framing with the draft's turn: each figure drawn, with what its numbers are, the seconds, the cost, its call",
      _stf == 200 and (_ff["versions"][-1]["by"], _ff["versions"][-1]["changed"]) == ("architect", ["figures.0", "figures.1", "figures.2"])
      and [f["title"] for f in _bf["figures"]] == ["Hours of each arm", "The rule given", "Hours by month"] and _bf["figures"][1]["series"] == [{"name": "the rule"}]
      and _kf == [_draft.key("Chart the hours of each arm." if n == 1 else "", f) for n, f in enumerate(_bf["figures"])] and len(set(_kf)) == 3
      and len(_midf) == 1 and _lnf.index(_midf[0]) < len(_lnf) - 1 and str(_midf[0]["chain_id"]) == str(_cf) and _midf[0]["framing"]["turns"][-1]["who"] == "architect"
      and "drafts" not in _midf[0]["framing"] and _midf[0]["framing"]["versions"][-1]["keys"] == [_draft.key("Chart the hours of each arm.", f) for f in _bf["figures"]]
      and [{k: x for k, x in v.items() if k != "keys"} for v in _midf[0]["framing"]["versions"]] == [{k: x for k, x in v.items() if k != "keys"} for v in _ff["versions"]]
      and [t["who"] for t in _ff["turns"]] == ["person", "architect", "draft"]
      and {k: v for k, v in _ff["turns"][-1].items() if k not in ("secs", "cost")} == {"who": "draft", "drawn": [{"title": "Hours of each arm", "basis": "made up"}, {"title": "The rule given", "basis": "computed"},
                                                                                                       {"title": "Hours by month", "basis": "made up"}], "v": 2, "call": 1}
      and _ff["turns"][-1]["secs"] > 0 and _ff["turns"][-1]["cost"] > 0
      and _ff["drafts"] == {_kf[0]: {"basis": "made up", "cell": 1}, _kf[1]: {"basis": "computed", "cell": 1}, _kf[2]: {"basis": "made up", "cell": 1}} and _ff["draft_calls"] == 1, (_ff["turns"][-1], _ff.get("drafts"), _kf))
import re as _re_r
_routes_src = open(os.path.join(ROOT, "web_app", "architect_routes.py"), encoding="utf-8").read()
_routes = _re_r.findall(r"@architect_bp\.route\('([^']+)'[^\n]*\)\n(@requires_auth\n)?", _routes_src)      # this suite's sign-in is a stand-in: that each route asks for one is read off the source
check("the draft's cell through the host (0310): one model call on the figures' seat, at a low effort, logged as the draft's under the brief's chain; its prompt is the question as it stands and "
      "the figures in words. The cell ran where no data is - the frame of the analysis was not there for it - and each plot is a file of its own beside the thread's record, which holds the "
      "cell's code, and no plot. /architect/draft gives a figure's plot by its key, as Plotly takes it; a key that has none is not found. Every route of the "
      "Pathfinder's asks for the sign-in, the draft's among them",
      [(a, k.get("label"), k.get("reasoning_effort"), str(c)) for a, k, c, _ in state["draft_seen"]] == [(BAMBOO._figures_seat(), "Draft", ("low",), str(_cf))]
      and len(_routes) == 8 and all(asks for _, asks in _routes) and {"/architect/draft/<thread_id>/<run_id>/<key>", "/architect/ready"} <= {r for r, _ in _routes}
      and state["draft_seen"][0][3] == _draft.prompt("Chart the hours of each arm.", _bf["figures"]) and _logged(_cf)[_nlog:] == ["Pathfinder", "Draft"]
      and all(os.path.isfile(_plotf(k)) for k in _kf) and json.load(open(_plotf(_kf[0])))["data"][0]["y"] == [-1, -1] and len(BAMBOO.df) == 200
      and sorted(os.listdir(os.path.dirname(_plotf(_kf[0])))) == sorted(f"{k}.json" for k in _kf)
      and _filef["drafts"] == [{"code": _cell_f}] and '"y": [-1, -1]' not in _thread_text and _filef["framing"]["drafts"] == _ff["drafts"]
      and _got2.status_code == 200 and (_got2.get_json()["plot"]["layout"]["title"]["text"], _got2.get_json()["plot"]["layout"]["meta"]) == ("The rule given", "computed")
      and _got2.get_json()["plot"]["data"][0]["y"] == [0, 1, 4] and _got2.mimetype == "application/json"
      and _wac.get(f"/architect/draft/{_tf}/{_cf}/000000000000").status_code == 404 and "error" in _wac.get(f"/architect/draft/{_tf}/9999/{_kf[1]}").get_json()
      and _wac.get(f"/architect/draft/..%2F..%2Fthreads/{_cf}/{_kf[1]}").status_code == 404, (state["draft_seen"][0][:3], _logged(_cf)[_nlog:], _filef.get("drafts")))
_ff2 = _wac.post("/architect/brief", json={"thread_id": _tf, "chain_id": _cf, "changed": ["figures"],
                                           "brief": {**_bf, "figures": _bf["figures"][:2]}}).get_json()["framing"]      # the cross on the third figure: the page sends the brief without it
state["architect"] = [json.dumps({"say": "Two figures, as they stand."})]
_ff3 = _say({"thread_id": _tf, "chain_id": _cf, "text": "Good."})[1][-1]["architect"]["framing"]
_seenf = state["architect_seen"][-1][3]
check("/architect/brief and the draft (0309, 0310): a figure the person takes out is a version of theirs - the page sends the brief without it. The figures that stay keep their keys, so their "
      "drafts stand: nothing is drawn again, by that change or by the reply after it. The Pathfinder then reads the figures that stand, each under its number, in words, and what the draft "
      "came to as a line of the conversation",
      (_ff2["versions"][-1]["by"], _ff2["versions"][-1]["changed"], len(_ff2["versions"][-1]["brief"]["figures"])) == ("person", ["figures"], 2) and _ff2["versions"][-1]["keys"] == _kf[:2]
      and _ff2["drafts"] == _ff["drafts"] and [t["who"] for t in _ff2["turns"]] == ["person", "architect", "draft"]
      and len(_ff3["versions"]) == 3 and [t["who"] for t in _ff3["turns"]] == ["person", "architect", "draft", "person", "architect"] and len(state["draft_seen"]) == 1
      and '\nfigures:\n- [1] "Hours of each arm" - bars; x: arm; y: hours; holds: A, B; to make clear: Which arm works more.\n- [2] "The rule given" - a line chart; x: x; y: y; holds: the rule'
          '\n\nCONVERSATION:' in _seenf and "Hours by month" not in _seenf.split("BRIEF (version 3):")[1].split("CONVERSATION:")[0]
      and '\nDraft of the figures: drawn - "Hours of each arm" (on made-up numbers), "The rule given" (computed), "Hours by month" (on made-up numbers)\nPerson: Good.' in _seenf,
      (_ff2["versions"][-1], _seenf[-900:]))
# a draft that cannot be drawn never fails the exchange; its figures are tried once more, after the person next speaks, and then left
_new_fig = {"title": "The rule given", "kind": "scatter", "x": "x", "y": "y"}
state["architect"] = [json.dumps({"say": "As points, then. A draft is being drawn.", "figures": [1, _new_fig]}), json.dumps({"say": "It could not be drawn. I will have it tried again."}),
                      json.dumps({"say": "It still cannot be drawn."}), json.dumps({"say": "Start when you are ready."})]
state["draft"] = ["No cell this time.", "```python\nimport os\n```", "```python\n1/0\n```", "```python\nraise ValueError('still wrong')\n```"]
_fx1 = _say({"thread_id": _tf, "chain_id": _cf, "text": "Make the second one points."})[1][-1]["architect"]["framing"]
_kx = _fx1["versions"][-1]["keys"][1]
_fx2 = _say({"thread_id": _tf, "chain_id": _cf, "text": "Try again."})[1][-1]["architect"]["framing"]
_fx3 = _say({"thread_id": _tf, "chain_id": _cf, "text": "And again."})[1][-1]["architect"]["framing"]
_run_was = BAMBOO._run_draft
check("a draft that cannot be drawn (0310): the exchange is kept all the same - the reply, the version, and a turn that says which figure has no draft and why; a figure that stayed as it was is "
      "not drawn again. The figure without a draft is tried once more after the person next speaks, with the reason of that round, and after that it is left: no call is made for it. Every "
      "call the draft made is counted, round after round",
      _fx1["versions"][-1]["keys"][0] == _kf[0] and _kx not in _kf and [t["who"] for t in _fx1["turns"]][-3:] == ["person", "architect", "draft"]
      and {k: v for k, v in _fx1["turns"][-1].items() if k not in ("secs", "cost")} == {"who": "draft", "drawn": [], "missing": ["The rule given"], "v": 4, "call": 3,
          "failed": "the cell was not run: it imports os: a draft imports numpy, scipy, pandas, plotly and the standard maths modules, and nothing else"}
      and _fx1["drafts"][_kx] == {"failed": _fx1["turns"][-1]["failed"], "tries": 1} and _fx1["drafts"][_kf[0]] == {"basis": "made up", "cell": 1} and "1. \"The rule given\" - a scatter of points; x: x; y: y\n" in state["draft_seen"][1][3]
      and "Hours of each arm" not in state["draft_seen"][1][3].split("THE DRAFT BEFORE")[0] and "\n\nTHE DRAFT BEFORE:\n```python\n" + _cell_f + "\n```\n\n" in state["draft_seen"][1][3]
      and _fx2["drafts"][_kx] == {"failed": "the cell failed: ValueError: still wrong", "tries": 2} and _fx2["turns"][-1]["call"] == 5 and _fx2["draft_calls"] == 5 and len(state["draft_seen"]) == 5
      and [t["who"] for t in _fx3["turns"]][-2:] == ["person", "architect"] and _fx3["drafts"] == _fx2["drafts"] and len(state["draft_seen"]) == 5 and not os.path.exists(_plotf(_kx)),
      (_fx1["turns"][-1], _fx2["drafts"].get(_kx), len(state["draft_seen"])))
# the question changed by hand (0396): a figure on made-up numbers keeps its draft under the new wording; the one without a draft is due when the Pathfinder next replies - and a
# round that breaks off is a round that drew nothing
_bx = _fx3["versions"][-1]["brief"]
_fh = _wac.post("/architect/brief", json={"thread_id": _tf, "chain_id": _cf, "changed": ["question"],
                                          "brief": {**_bx, "question": "Chart the hours of each arm, in all."}}).get_json()["framing"]
_kh = _fh["versions"][-1]["keys"]
state["architect"], state["draft"] = [json.dumps({"say": "A draft is being drawn."}), json.dumps({"say": "Drawn."})], ["```python\nx = 1\n```", "```python\n" + _cell_f + "\n```"]
BAMBOO._run_draft = lambda code: (_ for _ in ()).throw(RuntimeError("the sandbox is away\nit did not answer"))
try:
    _fh1 = _say({"thread_id": _tf, "chain_id": _cf, "text": "Is that right?"})[1][-1]["architect"]["framing"]
finally:
    BAMBOO._run_draft = _run_was
# the round after, on a configuration with a seat for the figures and one for the Pathfinder, under a brief that builds on a saved analysis (its code as the host would give it)
_seats_was, _saved_was, _on_disk = list(FakeModels.config["agent_configs"]), BAMBOO._saved_code, []
FakeModels.config["agent_configs"] = _seats_was + [{"agent": a_, "details": {"model": "fake/model", "provider": "fake", "reasoning_effort": "medium"}} for a_ in ("Figures", "Pathfinder")]
BAMBOO._saved_code = lambda brief: "--- cell 9 ---"
BAMBOO._run_draft = lambda code: (_on_disk.append(len(json.load(open(os.path.join(work, "storage", "u1", "threads", f"{_tf}.json"), encoding="utf-8"))["runs"][str(_cf)]["framing"]["turns"])), _run_was(code))[1]
try:
    _fh2 = _say({"thread_id": _tf, "chain_id": _cf, "text": "Once more."})[1][-1]["architect"]["framing"]
finally:
    FakeModels.config["agent_configs"], BAMBOO._saved_code, BAMBOO._run_draft = _seats_was, _saved_was, _run_was
_fh3 = _wac.post("/architect/brief", json={"thread_id": _tf, "chain_id": _cf, "changed": ["figures"],
                                           "brief": {**_fh2["versions"][-1]["brief"], "figures": _bx["figures"][:1]}}).get_json()["framing"]      # the cross on the second figure
check("the question changed by hand, and a round that breaks off (0310; 0396): under another wording a figure on made-up numbers keeps its key and its draft, and the one that had no draft has "
      "another key - none is drawn for a change made by hand. The Pathfinder's next reply has that one drawn, and it alone; where the round breaks off - the sandbox away - the exchange "
      "stands, the turn says so in its last line, and the call it made is counted; the round after draws the figure, from the cell of the draft that stands - on the figures' seat where the "
      "configuration has one, not the Pathfinder's, with the code of the saved analysis the brief builds on, and with the reply already on the thread's record when the cell runs. Its draft "
      "is computed: it is kept under its question, with the number of its cell. The cross on it then leaves the first figure with its key and its draft",
      _kh == [_kf[0], _draft.key("Chart the hours of each arm, in all.", _bx["figures"][1])] and _kh[1] not in _fx3["drafts"] and _fh["drafts"] == _fx3["drafts"]
      and {k: v for k, v in _fh1["turns"][-1].items() if k not in ("secs", "cost")} == {"who": "draft", "drawn": [], "missing": ["The rule given"], "failed": "it could not be drawn: it did not answer", "v": 5, "call": 6}
      and _fh1["drafts"][_kh[1]] == {"failed": "it could not be drawn: it did not answer", "tries": 1}
      and _fh2["drafts"][_kh[1]] == {"basis": "computed", "cell": 2} and _fh2["drafts"][_kh[0]] == {"basis": "made up", "cell": 1} and _fh2["turns"][-1]["call"] == 7
      and _fh2["turns"][-1]["drawn"] == [{"title": "The rule given", "basis": "computed"}] and _fh2["versions"][-1]["keys"] == _kh and os.path.isfile(_plotf(_kh[1]))
      and state["draft_seen"][-1][3].startswith("QUESTION:\nChart the hours of each arm, in all.\n\nFIGURES TO DRAW:\n1. \"The rule given\" - a scatter of points; x: x; y: y\n\nTHE DRAFT BEFORE:\n```python\n" + _cell_f + "\n```\n\n")
      and (state["draft_seen"][-1][0], state["architect_seen"][-1][0]) == ("Figures", "Pathfinder") and "\n\nA SAVED ANALYSIS THE QUESTION BUILDS ON:\n--- cell 9 ---\n\n" in state["draft_seen"][-1][3]
      and _on_disk == [len(_fh2["turns"]) - 1] and _fh2["turns"][-2]["who"] == "architect"
      and _fh3["versions"][-1]["keys"] == _kh[:1] and _fh3["drafts"] == _fh2["drafts"] and [f["title"] for f in _fh3["versions"][-1]["brief"]["figures"]] == ["Hours of each arm"],
      (_fh1["turns"][-1], _fh2["turns"][-1], _kh, state["draft_seen"][-1][0], _on_disk))
# ---- 0396: a figure that stays keeps its draft, and a change starts from the draft in view - through the host. The person goes back to the first draft and asks for a second figure
_op96 = _wac.post("/architect/open", json={"question": "Chart the hours of each arm."}).get_json()
_c96, _t96, _nd96 = _op96["chain_id"], _op96["thread_id"], len(state["draft_seen"])
_cell96 = lambda tag, *titles: "import plotly.graph_objects as go\ntag = " + repr(tag) + "\n" + "\n".join(      # noqa: E731
    f"f{k} = go.Figure(go.Bar(x=['A', 'B'], y=[1, 2])); f{k}.update_layout(title={t!r}); f{k}.show()" for k, t in enumerate(titles))
_plot96 = lambda k: os.path.join(work, "storage", "u1", "drafts", str(_t96), str(_c96), f"{k}.json")      # noqa: E731
def _say96(text, reply, cell, **more):
    """One message on this brief, the Pathfinder's reply and the draft's cell scripted: the framing after the exchange."""
    state["architect"], state["draft"] = [json.dumps(reply)], ["```python\n" + cell + "\n```"]
    return _say({"thread_id": _t96, "chain_id": _c96, "text": text, **more})[1][-1]["architect"]["framing"]
_g96a = _say96("Show me what it will look like.", {"say": "A draft is being drawn.", "figures": [_figs[0]]}, _cell96("one", "Hours of each arm"))
_k96, _s96 = _g96a["versions"][-1]["keys"][0], _g96a["step"]
_p96 = open(_plot96(_k96), encoding="utf-8").read()
_g96b = _say96("Another way.", {"say": "Changed. A draft is being drawn.", "figures": [{**_figs[0], "note": "Which arm works less."}]}, _cell96("two", "Hours of each arm"))
_g96c = _say96("And a second one.", {"say": "Added. A draft is being drawn.", "wording": "Chart the hours of each arm, two ways.", "figures": [1, _figs[2]]},
               _cell96("three", "Hours by month"), step=_s96)      # from the step of the first draft: the way with the change is left
_run96 = json.load(open(os.path.join(work, "storage", "u1", "threads", f"{_t96}.json"), encoding="utf-8"))["runs"][str(_c96)]
check("a figure that stays keeps its draft, and a change starts from the draft in view - through the host (0396): the person goes back to the step of the first draft and asks for a second "
      "figure, and the Pathfinder words the question anew for it. One round is made, for the new figure alone: its prompt lists that figure under the new question and holds the cell that "
      "drew the draft in view - not the one written last, for the change on the way left. The first figure keeps its key - the figure's alone - its draft and its plot, to the byte; the "
      "new figure's plot is a file under its own; each draft names the cell that drew it, and the run keeps the three cells in the order written",
      [t["who"] for t in _g96c["turns"]][-3:] == ["person", "architect", "draft"] and _g96c["turns"][-1]["drawn"] == [{"title": "Hours by month", "basis": "made up"}]
      and len(state["draft_seen"]) == _nd96 + 3
      and state["draft_seen"][-1][3].startswith("QUESTION:\nChart the hours of each arm, two ways.\n\nFIGURES TO DRAW:\n1. \"Hours by month\" - a line chart; holds: A, B\n\nTHE DRAFT BEFORE:\n```python\n"
                                                + _cell96("one", "Hours of each arm") + "\n```\n\n")
      and "tag = 'two'" not in state["draft_seen"][-1][3] and state["draft_seen"][-1][3].rstrip().endswith("Reply with the cell.")
      and "\n\nTHE DRAFT BEFORE:\n```python\n" + _cell96("one", "Hours of each arm") + "\n```\n\n" in state["draft_seen"][-2][3]
      and _g96c["versions"][-1]["keys"] == [_k96, _draft.key("", _g96c["versions"][-1]["brief"]["figures"][1])] and _k96 == _draft.key("", _g96a["versions"][-1]["brief"]["figures"][0])
      and _g96c["versions"][-1]["brief"]["figures"][0] == _g96a["versions"][-1]["brief"]["figures"][0] and _g96c["versions"][-1]["brief"]["question"] == "Chart the hours of each arm, two ways."
      and open(_plot96(_k96), encoding="utf-8").read() == _p96 and os.path.isfile(_plot96(_g96c["versions"][-1]["keys"][1]))
      and _g96c["drafts"][_k96] == {"basis": "made up", "cell": 1} and _g96c["drafts"][_g96c["versions"][-1]["keys"][1]] == {"basis": "made up", "cell": 3}
      and _g96b["versions"][-1]["keys"] != [_k96] and _g96b["drafts"][_g96b["versions"][-1]["keys"][0]] == {"basis": "made up", "cell": 2}
      and [d["code"] for d in _run96["drafts"]] == [_cell96("one", "Hours of each arm"), _cell96("two", "Hours of each arm"), _cell96("three", "Hours by month")],
      (_g96c["turns"][-1], _g96c["versions"][-1].get("keys"), _g96c.get("drafts"), state["draft_seen"][-1][3][:700]))
# ---- 0395: a question that follows an analysis starts from it - the Pathfinder reads the figures agreed for that analysis and its report, whole; the draft's model reads its code
from analyst.notebook import Turn as _Turn5
_nb5 = _NB3("7601")
_r5 = _add3(_nb5, "7602", "How do the arms compare?", report="# The arms differ\n\nB works more hours than A [cell 1].\n\n## Figures\n\n- [fig 2] hours of each arm",
            cells=[("hours = df.groupby('arm').hours.sum()", "A 3\nB 5\n", [])], brief={"decision": "which arm to keep", "figures": [dict(_figs[0])], "version": 1})
_r5.turns.append(_Turn5(kind="cell", code="fig = go.Figure(go.Bar(x=hours.index, y=hours.values)); fig.show()", cell_no=2, step="figures", figures=[{"plotly": True, "title": "Hours of each arm"}]))
_NBS3(_su3).save(_nb5)
_op5 = _wac.post("/architect/open", json={"question": "The same for the second half, with the same figure.", "thread_id": "7601", "chain_id": "7602"}).get_json()
state["architect"], state["draft"] = [json.dumps({"say": "The same figure, for the second half. A draft is being drawn.", "figures": [dict(_figs[0])]})], ["```python\n" + _cell_f + "\n```"]
_nd5 = len(state["draft_seen"])
_f5x = _say({"thread_id": "7601", "chain_id": _op5["chain_id"], "text": "Go on."})[1][-1]["architect"]["framing"]
_user5x, _draft5x = state["architect_seen"][-1][3], state["draft_seen"][-1][3]
_code5x = ("--- cell 1 ---\n```python\nhours = df.groupby('arm').hours.sum()\n```\n\n--- cell 2 (drew its figures) ---\n```python\nfig = go.Figure(go.Bar(x=hours.index, y=hours.values)); fig.show()\n```")
check("a question that follows an analysis starts from it (0395), through the host: the Pathfinder's prompt holds that analysis' question, the figures agreed for it - in words, as its analyst "
      "was given them - and, in a block of its own before the question, its report as it was written up, which is not among what there is to open; the draft's model is given the code of "
      "that analysis from the thread's record, the cell that drew its figures said so, after the figures to draw - and the model that drafts for a question that follows none was given no such part",
      '\n[1] Q: How do the arms compare?\n    Found: B works more hours than A [cell 1].\n    Figures agreed with the person:\n    1. "Hours of each arm" - bars; x: arm; y: hours; holds: A, B; '
      'to make clear: Which arm works more.\n    To open: its cells:\n    [cell 1] ' in _user5x
      and "\n\nLAST REPORT (of [1] under EARLIER, as written up):\n# The arms differ\n\nB works more hours than A [cell 1].\n\n## Figures\n\n- [fig 2] hours of each arm\n\n" in _user5x
      and _user5x.index("LAST REPORT (of [1]") < _user5x.index("\n\nQUESTION:\nThe same for the second half, with the same figure.\n")
      and len(state["draft_seen"]) == _nd5 + 1 and _draft.code_of(BAMBOO.notebook, str(_op5["chain_id"])) == _code5x
      and _draft5x == _draft.prompt("The same for the second half, with the same figure.", _f5x["versions"][-1]["brief"]["figures"], followed=_code5x)
      and "\n\nTHE ANALYSES THE QUESTION FOLLOWS:\n--- cell 1 ---\n" in _draft5x and _draft5x.endswith("\n--- cell 2 (drew its figures) ---\n```python\nfig = go.Figure(go.Bar(x=hours.index, y=hours.values)); fig.show()\n```\n\nReply with the cell.")
      and "THE ANALYSES THE QUESTION FOLLOWS" not in state["draft_seen"][0][3] and [t["who"] for t in _f5x["turns"]] == ["person", "architect", "draft"],
      (_user5x[:1500], _draft5x, [t["who"] for t in _f5x["turns"]]))
