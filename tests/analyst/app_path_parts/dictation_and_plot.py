# ---- dictation (0370): what is said into the query box's microphone, written down by the Dictation seat's speech model. A take is no query and no chain of its own: it is
# ---- logged with the next model call, under that call's chain, and its cost is in that call's. The provider's answer is scripted; the configuration here has no Dictation seat
import base64 as _b64
from bambooai import dictation as _D
_cfg60, _ur60 = {"agent_configs": []}, sys.modules.get("usage_routes")
sys.modules["usage_routes"] = _tps.SimpleNamespace(_config=lambda: _cfg60)        # the configuration as the app finds it for the signed-in user
import dictation_routes as DR
_wd = Flask("td"); _wd.secret_key = "t"; _wd.register_blueprint(DR.dictation_bp); _wdc = _wd.test_client()
with _wdc.session_transaction() as _sess: _sess["session_id"] = "s1"
_app60, _made60, _sent60 = sys.modules["app"], [], []
_get60 = _app60.get_bamboo_ai
_app60.get_bamboo_ai = lambda sid: (_made60.append(sid), BAMBOO)[1]
_speech60 = {"status": 200, "data": {"text": " Does B still lead? ", "usage": {"seconds": 12.4, "cost": 0.0000372}}}
def _send60(key, body):
    _sent60.append((key, body))
    if isinstance(_speech60["data"], Exception): raise _speech60["data"]
    return _speech60["status"], _speech60["data"]
_send_was60, _D.send, _key60 = _D.send, _send60, os.environ.pop("OPENROUTER_API_KEY", None)
_say60 = lambda body=b"a recording", kind="audio/webm;codecs=opus": _wdc.post("/dictate", data=body, content_type=kind)      # noqa: E731
_takes60 = lambda chain: [(e["model"], e["content"], e["messages"], e["cost"], e["audio_fee"], e["total_tokens"]) for e in json.load(open(BAMBOO.log_and_call_manager.run_log_file_path))      # noqa: E731
                          if str(e.get("chain_id")) == str(chain) and e.get("agent") == "Dictation"]
_off60 = _wdc.get("/dictate").get_json()
_r60 = _say60()
os.environ["OPENROUTER_API_KEY"] = "k60"
_on60 = _wdc.get("/dictate").get_json()
check("GET /dictate: whether the page shows its microphone, and the longest take - on where the Dictation seat's provider has its key, by the configuration alone: no instance is made "
      "for the answer. Without the key a recording sent all the same is refused with the reason, and nothing goes to the provider",
      _off60 == {"available": False, "seconds": 180} and _on60 == {"available": True, "seconds": 180} and _made60 == ["s1"]
      and _r60.status_code == 502 and _r60.get_json() == {"message": "Dictation is off: OPENROUTER_API_KEY is not set."} and _sent60 == [], (_off60, _on60, _made60, _r60.get_json()))
BAMBOO.kill_signal = False; BAMBOO._stop_event.clear()
_n60, _charged60, _auth["counted"], _auth["refuse"], _all60 = len(state["calls"]), list(_charged), [], None, len(json.load(open(BAMBOO.log_and_call_manager.run_log_file_path)))
_r61 = _say60()
check("POST /dictate: the recording is the request's body, its content type the format. One request goes to the speech model - a configuration without the seat uses OpenAI's GPT "
      "Transcribe on OpenRouter - and the words come back without the blanks around them. It is no query: the account is asked whether a query may run, and nothing is counted; no model "
      "is called, nothing is logged yet and no chain is settled - the take waits",
      _r61.status_code == 200 and _r61.get_json() == {"text": "Does B still lead?"}
      and _sent60 == [("k60", {"model": "openai/gpt-transcribe", "input_audio": {"data": _b64.b64encode(b"a recording").decode("ascii"), "format": "webm"}})]
      and _auth["counted"] == [False] and len(state["calls"]) == _n60 and _charged == _charged60 and len(json.load(open(BAMBOO.log_and_call_manager.run_log_file_path))) == _all60
      and [t["text"] for t in BAMBOO._takes] == ["Does B still lead?"], (_r61.status_code, _r61.get_json(), _sent60, _auth["counted"]))
_speech60["data"] = {"text": "", "usage": {"seconds": 3.0, "cost": 0.000009}}
_r62 = _say60(kind="audio/mp4")
_text60, _usage60 = BAMBOO._llm("s", "Rewrite the technical report: the first call after the takes", chain="c60")
_text61, _usage61 = BAMBOO._llm("s", "Rewrite the technical report: the call after that", chain="c60")
_log60 = _takes60("c60")
check("the takes are logged with the next model call, under that call's chain and before it: the Dictation seat's entries - the model, the words, a note of the recording's length in "
      "place of the recording, no tokens, the cost the provider reported - and their cost is in that call's. A take in which nothing was heard is logged too: it was paid for. The "
      "call after that carries none",
      _r62.status_code == 200 and _r62.get_json() == {"text": ""} and _sent60[-1][1]["input_audio"]["format"] == "m4a" and _logged("c60") == ["Dictation", "Dictation", "Investigator", "Investigator"]
      and _log60 == [("openai/gpt-transcribe", "Does B still lead?", [{"role": "user", "content": "<a recording of 12 seconds, not kept>"}], 0.0000372, 0.0000372, 0),
                     ("openai/gpt-transcribe", "", [{"role": "user", "content": "<a recording of 3 seconds, not kept>"}], 0.000009, 0.000009, 0)]
      and abs(_usage60["cost"] - (0.0002 + 0.0000372 + 0.000009)) < 1e-9 and abs(_usage61["cost"] - 0.0002) < 1e-9 and BAMBOO._takes == [] and _charged == _charged60, (_log60, _usage60, _usage61, _logged("c60")))
_n63 = len(_sent60)
BAMBOO._takes = [{"text": "t", "seconds": 1.0, "cost": 0.0, "model": "m", "elapsed": 0.1}] * _D.WAITING
_r63 = _say60()
BAMBOO._takes = BAMBOO._takes[:-1]
_speech60["data"] = {"text": "One more.", "usage": {}}
_r64 = _say60()
BAMBOO._takes = []
check("no more than ten takes wait at a time: the next is refused in plain words and not sent to the provider; with one fewer waiting it is written down",
      _r63.status_code == 502 and _r63.get_json() == {"message": "Send what you have dictated before you dictate more."} and len(_sent60) == _n63 + 1
      and _r64.status_code == 200 and _r64.get_json() == {"text": "One more."}, (_r63.get_json(), _r64.get_json(), len(_sent60) - _n63))
_n65, _auth["counted"] = len(_sent60), []
_auth["refuse"] = ({"error": "authorization_failed", "message": "You need $0.010 per query but your balance is $0.00. Please add funds to continue."}, 403)
_r65 = _say60()
_auth["refuse"] = None
_max60, _D.MAX_BYTES = _D.MAX_BYTES, 5
_r66 = [_say60(kind="application/json"), _say60(body=b""), _say60()]
_D.MAX_BYTES = _max60
check("where a query may not run - the balance - a take is refused with the same answer, which the page shows; a body that is no recording a browser makes, an empty one and one over "
      "the limit are refused outright. None of them reaches the provider or the account's count",
      _r65.status_code == 403 and _r65.get_json()["message"].startswith("You need $0.010") and _auth["counted"] == [False]
      and [(r.status_code, r.get_json()["message"]) for r in _r66] == [(400, "This is not a recording the browser made."), (400, "The recording is empty."), (413, "The recording is too large.")]
      and len(_sent60) == _n65 and BAMBOO._takes == [], (_r65.get_json(), [(r.status_code, r.get_json()) for r in _r66], _auth["counted"]))
_speech60["status"] = 402
_r67 = _say60()
_speech60["status"], _speech60["data"] = 200, RuntimeError("an error nobody foresaw")
_r68 = _say60()
_speech60["data"] = {"text": "Back again.", "usage": {"seconds": 2.0, "cost": 0.000006}}
_r69 = _say60()
check("a take the provider refuses ends on the reason in plain words; a failure of the server on words that say so, with nothing of the error in them. Neither is a take that waits; "
      "the next one is written down",
      (_r67.status_code, _r67.get_json()) == (502, {"message": "The OpenRouter account is out of credit."})
      and (_r68.status_code, _r68.get_json()) == (500, {"message": "What you said was not written down: the server failed."})
      and (_r69.status_code, _r69.get_json()) == (200, {"text": "Back again."}) and [t["text"] for t in BAMBOO._takes] == ["Back again."], (_r67.get_json(), _r68.get_json(), _r69.get_json(), BAMBOO._takes))
BAMBOO._takes = []
_D.send, _app60.get_bamboo_ai = _send_was60, _get60
if _key60 is None: os.environ.pop("OPENROUTER_API_KEY", None)
else: os.environ["OPENROUTER_API_KEY"] = _key60
if _ur60 is None: sys.modules.pop("usage_routes", None)
else: sys.modules["usage_routes"] = _ur60
_routes_d = open(os.path.join(ROOT, "web_app", "dictation_routes.py"), encoding="utf-8").read()
check("the app serves the two routes, each behind the sign-in; a take asks whether a query may run without counting one, and the instance gives it no chain of its own and settles none",
      "from dictation_routes import dictation_bp" in _app_ex and "app.register_blueprint(dictation_bp)" in _app_ex and _routes_d.count("@requires_auth") == _routes_d.count("@dictation_bp.route(") == 2
      and _routes_d.count("query_refusal(count=False)") == 1 and "next_chain_id" not in _insp30.getsource(B.BambooAI.dictate) + _insp30.getsource(B.BambooAI._log_takes)
      and "charge_for_completed_query" not in _insp30.getsource(B.BambooAI.dictate) + _insp30.getsource(B.BambooAI._log_takes), None)
# ---- a plot asked about (0363): the plot's picture comes with the request and goes with the call, on a seat whose model reads pictures - the Pathfinder's, else the
# ---- analyst's; where neither does, or no picture came, the call is the Pathfinder's without it and the exchange says so. Here the Pathfinder has a seat and a model of its own
_models40, _reads40 = {"Pathfinder": "fake/small"}, {"fake/model": "false", "fake/small": "false"}
_name40, _props40 = FakeModels.get_model_name, FakeModels.get_model_properties
FakeModels.get_model_name = lambda self, agent: (_models40.get(agent, "fake/model"), "fake")
FakeModels.get_model_properties = lambda self: {m: {"capability": "reasoning", "multimodal": flag, "prompt_tokens": 0.001, "completion_tokens": 0.002} for m, flag in _reads40.items()}
FakeModels.config["agent_configs"].append({"agent": "Pathfinder", "details": {"model": "fake/small", "provider": "fake", "reasoning_effort": "low"}})
_plot40 = {"thread_id": "1077", "chain_id": _c2, "tab": "plot", "passage": "Plot 1", "at": 0, "question": "What does it show?", "image": _png}
def _plot_asked(payload, small, big):
    """A question about a plot sent, where the Pathfinder's model (`small`) and the analyst's (`big`) read pictures or not: the status, whether the stream ended on everything
        asked with the new exchange last, the seat and the name of the call, which of the calls carried a picture, the prompt, the call's chain, the exchange as kept."""
    _reads40.update({"fake/small": small, "fake/model": big})
    state["explain"], state["images"] = ["It shows the gap."], []
    st, ln = _explain(payload)
    seat, kw, on, _, user = state["explain_seen"][-1]
    return st, ln[-1] == {"explain": {"asked": _ran2.explained}}, seat, kw.get("label"), list(state["images"]), user, on, dict(_ran2.explained[-1])
_n40 = len(_ran2.explained)
_b40 = _plot_asked(_plot40, "false", "false")
check("/explain, a plot, where no model reads pictures: the call is the Pathfinder's, without the picture - its prompt says that the plot is not attached - and the exchange is kept as answered "
      "blind, at the plot's place: the Plots tab and the plot's name, which is also the words quoted",
      _b40[:5] == (200, True, "Pathfinder", "Explainer", [False]) and "\n\nWHERE: in the Plots tab\n\nPASSAGE:\nPlot 1\n\nPICTURE: not attached: you do not see the plot." in _b40[5]
      and _b40[5].endswith("\n\nASKED:\nWhat does it show?") and len(_ran2.explained) == _n40 + 1
      and {k: v for k, v in _b40[7].items() if k not in ("when", "cost")} == {"tab": "plot", "view": "", "passage": "Plot 1", "at": 0, "quote": "Plot 1", "question": "What does it show?",
                                                                             "answer": "It shows the gap.", "chain": _b40[6], "blind": True}, (_b40[:5], _b40[5][-300:], _b40[7]))
_s41 = _plot_asked({**_plot40, "quote": "the gap", "question": "Which gap?"}, "true", "true")
_log41 = json.dumps(json.load(open(_runlog))[-1].get("messages"))
check("... where the Pathfinder's model reads pictures: the picture rides with its call as an image part, and the prompt says it is attached - here on a follow-up at the plot, said by its number. "
      "The exchange is not blind. The picture is kept nowhere: not with the run, and the run log holds a placeholder for it",
      _s41[:5] == (200, True, "Pathfinder", "Explainer", [True])
      and _s41[5].endswith(f"\n\nWHERE: at the passage of [{_n40 + 1}] again\n\nPASSAGE:\nthe gap\n\nPICTURE: attached: the plot as the person has it on screen.\n\nASKED:\nWhich gap?")
      and "blind" not in _s41[7] and _s41[7]["quote"] == "the gap" and _png not in json.dumps(_thread_file()) and _png not in _log41 and "<image, " in _log41, (_s41[:5], _s41[5][-300:], _log41[-200:]))
_a42 = _plot_asked(_plot40, "false", "true")
check("... where the Pathfinder's model does not and the analyst's does: the call is made on the analyst's seat, with the picture - logged as the Explainer's all the same, under a chain of its "
      "own, and charged; not blind",
      _a42[:5] == (200, True, "Investigator", "Explainer", [True]) and "PICTURE: attached" in _a42[5] and "blind" not in _a42[7] and _logged(_a42[6]) == ["Explainer"] and _charged[-1] == _a42[6]
      and _a42[6] not in (_b40[6], _s41[6]), _a42[:5])
_none43 = [_plot_asked({**_plot40, "image": bad}, "true", "true") for bad in (None, "", "/9j/4AAQSkZJRgABAQ", 7)] + [_plot_asked({k: v for k, v in _plot40.items() if k != "image"}, "true", "true")]
check("... no picture came with the request, or what came is none - nothing, another kind of image, no text: the call is the Pathfinder's without one, though both models read pictures, and the "
      "exchange is blind",
      all(r[:5] == (200, True, "Pathfinder", "Explainer", [False]) and "PICTURE: not attached" in r[5] and r[7].get("blind") is True for r in _none43) and len(_none43) == 5, [r[:5] for r in _none43])
_reads40.update({"fake/small": "false", "fake/model": "true"})
state["explain"], state["images"] = ["By the gap."], []
_st44, _ln44 = _explain({**_ask30, "question": "With a picture?", "image": _png})
check("a passage asked about with a picture in the request: the picture goes nowhere - no image part, no word of one in the prompt, and the call stays on the Pathfinder's seat though only the "
      "analyst's model reads pictures - and the exchange is not blind",
      _st44 == 200 and state["images"] == [False] and "PICTURE" not in state["explain_seen"][-1][4] and "blind" not in _ran2.explained[-1] and state["explain_seen"][-1][0] == "Pathfinder"
      and _ran2.explained[-1]["question"] == "With a picture?", (_st44, state["images"]))
_g45 = _wec.get(f"/explain/1077/{_c2}").get_json()["asked"]
_query45 = _app_ex[_app_ex.index("@app.route('/query', methods=['POST'])"):_app_ex.index("    def generate():", _app_ex.index("@app.route('/query', methods=['POST'])"))]
check("what the page is given to draw holds the plot's exchanges with the passages', the blind ones saying so. An analysis takes no picture from the page any more - a plot's question is an "
      "explanation: the query route reads none and passes none on; the instance still takes one from whoever calls it with one",
      _g45 == _ran2.explained and [x.get("blind") for x in _g45 if x["tab"] == "plot"] == [True, None, None] + [True] * 5 and len(_query45) > 2000 and "image" not in _query45
      and "image=None" in _insp30.getsource(B.BambooAI.pd_agent_converse).split('"""')[0] and "seat=seat" in _insp30.getsource(B.BambooAI.explain), [x.get("blind") for x in _g45 if x["tab"] == "plot"])
FakeModels.get_model_name, FakeModels.get_model_properties = _name40, _props40
FakeModels.config["agent_configs"] = [a_ for a_ in FakeModels.config["agent_configs"] if a_["agent"] != "Pathfinder"]
