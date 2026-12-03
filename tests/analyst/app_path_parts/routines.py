# the run keeps what it ran on (2026-10-10, routines): the frame's identity, columns and size
check("the run records its data: df_id, the columns with dtypes, the row count, the source",
      run1.data.get("df_id") == "d1" and [c["name"] for c in run1.data.get("columns", [])] == ["arm", "x"] and run1.data.get("rows") == 200 and run1.data.get("source") == "frame"
      and json.load(open(tf))["runs"][run1.id]["data"]["rows"] == 200, run1.data)
# Save as routine through the instance: the promoter on the fake model layer, run zero through the executor, the store
from bambooai.routines_host import RoutineRefused
while not q.empty(): q.get()
prop = BAMBOO.propose_routine("1001", run1.id, billing_chain_id="9001")
pev_all = [json.loads(q.get()) for _ in range(q.qsize())]
pev = [e for e in pev_all if e.get("type") != "routine_step"]           # the pane's rows; the dialog's step lines ride the same queue (§17)
check("propose_routine: the promoter's call is a quiet card on the pane, accounted to the billing chain; the dialog's steps on the queue too (routine_step, the billing chain on them); the proposal names the input the fake promoter made and the data the run recorded",
      [e.get("type") for e in pev] == ["pane_turn_start", "pane_turn_end"] and pev[0].get("quiet") and pev[0].get("chain_id") == "9001" and pev[0].get("turn") == "routine"
      and [(e["step"], e["state"]) for e in pev_all if e.get("type") == "routine_step"] == [("chain", "done"), ("data", "running"), ("data", "done"), ("model", "running"), ("model", "done"), ("proposal", "running")] and all(e.get("chain_id") == "9001" for e in pev_all)
      and prop["inputs"][0]["key"] == "arm_b" and prop["data"]["rows"] == 200 and prop["data_state"] == "same" and prop["results"] == [] and "INPUTS['arm_b']" in prop["cells_text"], (pev, prop.get("inputs")))
_pu = next((u for _, u in state["calls"] if u.startswith("QUESTION:") and "ANSWER SUMMARY:" in u), "")     # the promoter's, not the figures step's
check("the promoter's prompt carried the question, the two cells and the data's columns", _pu.startswith("QUESTION:\nIs B higher") and "# --- cell 2 ---" in _pu and "arm: " in _pu and "ANSWER SUMMARY:\nB exceeds A by" in _pu, _pu[:300])
check("the billing chain was charged as a query would be (the fake log manager wrote under it)", any(str(e.get("chain_id")) == "9001" for e in json.load(open(_runlog))), [e.get("chain_id") for e in json.load(open(_runlog))][-3:])
_calls_before = len(state["calls"])
made = BAMBOO.create_routine(prop["proposal_id"], {"name": "B against A", "purpose": "the difference, again", "drop_inputs": [], "drop_results": []})
cev = [json.loads(q.get()) for _ in range(q.qsize())]
def _settled(rid, timeout=60, app=None):
    """Run zero runs behind the dialog (2026-10-15): the stored verdict, waited for."""
    import time as _t
    t0 = _t.time()
    while _t.time() - t0 < timeout:
        rz = ((app or BAMBOO).routine_store().load(rid) or {}).get("versions", [{}])[-1].get("run_zero") or {}
        if rz.get("status") not in ("verifying", None, ""):
            return rz
        _t.sleep(0.2)
    return rz
_rz = _settled(made["routine"]["id"])
check("create_routine returns at once with the routine stored as verifying and no pane rows (run zero runs in a thread, 2026-10-15); the verdict lands on the record: reproduced, verified",
      made["run_zero"]["status"] == "verifying" and not made["run_zero"]["verified"] and "verify" not in made and cev == [] and made["routine"]["origin"] == {"thread_id": "1001", "chain_id": run1.id}
      and os.path.exists(os.path.join(work, "storage", "u1", "routines", made["routine"]["id"], "routine.json")) and _rz.get("status") == "reproduced" and _rz.get("verified") is True
      and q.qsize() == 0, (cev, made.get("run_zero"), _rz))
# the proof behind the verdict (docs/ROUTINES_DESIGN.md §19, §22): no model call and no pane rows; the version keeps one text - the chain as
# written with the promoter's edit - and what the proof found: here a chain with no RESULT line and no figure, so every statement runs, and a
# frame from no loader, so nothing to try it on
_v1 = BAMBOO.routine_store().load(made["routine"]["id"])["versions"][0]
check("the proof ran once the routine was stored, without a model call: the version holds one script, the chain's two cells with the input in place and their prints; the mark of its statements; every statement runs - there is nothing to "
      "leave out; no trials; nothing on the pane",
      [ln for ln in _v1["script"].splitlines() if ln.startswith("# --- cell")] == ["# --- cell 1 ---", "# --- cell 2 ---"] and "print('means'" in _v1["script"] and "INPUTS['arm_b']" in _v1["script"]
      and not {"script_written", "script_fallback", "condensed", "consolidated"} & set(_v1) and len(_v1["steps"]) == 12 and _v1["lean"]["steps"] is None and _v1["lean"]["line"] == "every statement runs: nothing to leave out"
      and _v1["tried"] == [] and _v1["run_zero"]["status"] == "reproduced" and _v1["run_zero"]["verified"] and len(state["calls"]) == _calls_before and q.qsize() == 0, (_v1.get("lean"), _v1.get("tried"), sorted(_v1)))
st = BAMBOO.routine_store()
check("the store lists it with the favourite's card index pointing at run1", [r["id"] for r in st.all()] == [made["routine"]["id"]] and st.by_origin() == {("1001", run1.id): [{"id": made["routine"]["id"], "name": "B against A", "version": 1, "instruction": ""}]})
try:
    BAMBOO.create_routine(prop["proposal_id"], {}); twice = ""
except RoutineRefused as exc:
    twice = str(exc)
check("a spent proposal is refused with a readable reason", "expired" in twice, twice)
state["promoter"] = '{"name": "Broken", "inputs": [{"key": "arm_b", "label": "x", "type": "choice", "default": "A", "origin": "x", "column": "arm"}], "edits": [{"cell": 2, "find": "m[\'B\']", "replace": "m[INPUTS[\'arm_b\']]"}]}'
# a rewrite that changes the method: the chain printed no RESULT lines, so run zero can only check that it runs
prop2 = BAMBOO.propose_routine("1001", run1.id, billing_chain_id="9002")
while not q.empty(): q.get()
made2 = BAMBOO.create_routine(prop2["proposal_id"], {"name": "", "purpose": "", "drop_inputs": ["arm_b"], "drop_results": []})
made2["run_zero"] = _settled(made2["routine"]["id"])          # the verdict, waited for (run zero runs behind the dialog)
while not q.empty(): q.get()
check("dropping the proposed input makes a routine without inputs; run zero on a chain without RESULT lines checks that the script runs",
      st.load(made2["routine"]["id"])["versions"][0]["manifest"]["parameters"] == [] and "INPUTS[" not in st.load(made2["routine"]["id"])["versions"][0]["script"] and "ran without error" in made2["run_zero"]["line"], made2.get("run_zero"))
state["promoter"] = None
# the Promoter seat (2026-10-10): its own entry when the config carries one, the analyst's seat otherwise
check("without a Promoter entry the promoter's call ran on the analyst's seat", BAMBOO._promoter_seat() == "Investigator" and all(a_ == "Investigator" for a_, u_ in state["calls"] if u_.startswith("QUESTION:") and "ANSWER SUMMARY:" in u_),
      [a_ for a_, u_ in state["calls"] if u_.startswith("QUESTION:")])
FakeModels.config["agent_configs"].append({"agent": "Promoter", "details": {"model": "fake/model", "provider": "fake", "reasoning_effort": "medium", "max_tokens": 32000}})
while not q.empty(): q.get()
prop3 = BAMBOO.propose_routine("1001", run1.id, billing_chain_id="9003")
pev3 = [e for e in (json.loads(q.get()) for _ in range(q.qsize())) if e.get("type") != "routine_step"]
check("with a Promoter entry the call runs on it: the pane's card names the seat, the log's call is on it",
      BAMBOO._promoter_seat() == "Promoter" and pev3[0].get("seat") == "Promoter" and state["calls"][-1][0] == "Promoter" and prop3["inputs"][0]["key"] == "arm_b", (pev3[0].get("seat"), state["calls"][-1][0]))
# a reply cut at the token limit: a cut with nothing but reasoning is asked once more, with the note that reasoning took it all
# (2026-10-12: the same prompt sent again by the person came back whole - the reasoning's length varies); cut that way twice, refused;
# a cut mid-object is asked for once more, shorter; cut twice, the refusal names the cause and the seat
ncalls = len(state["calls"])
state["cut"] = [""]
while not q.empty(): q.get()
prop4 = BAMBOO.propose_routine("1001", run1.id, billing_chain_id="9004")
pev4 = [json.loads(q.get()) for _ in range(q.qsize())]
check("a reply with nothing but reasoning inside the token limit: asked once more (the note says reasoning took the allowance, asks for it brief), the second reply taken; the first card says it was cut off",
      len(state["calls"]) == ncalls + 2 and "before anything but reasoning arrived" in state["calls"][-1][1] and prop4["inputs"][0]["key"] == "arm_b"
      and any("cut off" in (e.get("peek") or "") for e in pev4 if e.get("type") == "pane_turn_end"), (state["calls"][-1][1][-200:], [e.get("peek") for e in pev4 if e.get("type") == "pane_turn_end"]))
ncalls = len(state["calls"])
state["cut"] = ["", ""]
while not q.empty(): q.get()
try:
    BAMBOO.propose_routine("1001", run1.id, billing_chain_id="9007"); cut_msg = ""
except RoutineRefused as exc:
    cut_msg = str(exc)
check("nothing but reasoning twice: two calls, refused, the reason names the limit and the Promoter seat",
      len(state["calls"]) == ncalls + 2 and "cut off at its token limit" in cut_msg and "nothing arrived but reasoning" in cut_msg and "Promoter" in cut_msg and "max_tokens" in cut_msg, cut_msg)
ncalls = len(state["calls"])
state["cut"] = ['{"name": "B against A", "inputs": [{"key": "arm_b", "label": "The arm", "type": "choice", "default": "B", "origin": "x", "column": "arm"}], "edits": [{"cell": 2, "fi']
while not q.empty(): q.get()
prop5 = BAMBOO.propose_routine("1001", run1.id, billing_chain_id="9005")
check("a reply cut mid-object: asked for once more, shorter (the note says it was cut and how much arrived), and the second reply is taken",
      len(state["calls"]) == ncalls + 2 and "cut off at the token limit" in state["calls"][-1][1] and "characters arrived" in state["calls"][-1][1] and prop5["inputs"][0]["key"] == "arm_b", state["calls"][-1][1][-240:])
state["cut"] = ['{"name": "B against', '{"name": "B aga']
try:
    BAMBOO.propose_routine("1001", run1.id, billing_chain_id="9006"); cut2 = ""
except RoutineRefused as exc:
    cut2 = str(exc)
check("cut twice: refused, the reason says twice and names the seat to adjust", "cut off at its token limit twice" in cut2 and "Promoter" in cut2, cut2)
state["cut"] = []
FakeModels.config["agent_configs"] = [a_ for a_ in FakeModels.config["agent_configs"] if a_["agent"] != "Promoter"]
while not q.empty(): q.get()
for rid_ in [made["routine"]["id"], made2["routine"]["id"]]:
    st.delete(rid_)
# the routes (web_app/routines_routes.py) on a test app, the app's names faked: the two streams end with their one message
import types as _types, importlib as _il
sys.path.insert(0, os.path.join(ROOT, "web_app"))
_fa = _types.ModuleType("auth"); _fa.requires_auth = lambda f: f; _fa.get_current_user_id = lambda: "auth0|u1"; sys.modules["auth"] = _fa
_fs = _types.ModuleType("auth.supabase_client"); _fs.can_execute_chain = lambda a: {"ok": True, "data": {"allowed": True}}; _fs.increment_queries_counter = lambda a: {"ok": True}; _fs.get_intervals_api_key = lambda u, a, athlete_id=None: "key-one"; _fs.list_intervals_athletes = lambda u, a: []; _fs.name_pending_intervals_key = lambda u, a, i, n: False; sys.modules["auth.supabase_client"] = _fs
_fapp = _types.ModuleType("app"); _fapp.user_path = lambda root, *p: os.path.join(os.getcwd(), root, "u1", *p); _fapp.get_bamboo_ai = lambda sid: BAMBOO; _fapp.get_user_id = lambda: "u1"; _fapp.update_user_activity = lambda u: None
sys.modules["app"] = _fapp
import routines_routes as RR
import codebook_routes as CR
from flask import Flask
_w = Flask("t"); _w.secret_key = "t"; _w.register_blueprint(RR.routines_bp); _w.register_blueprint(CR.codebook_bp); _wc = _w.test_client()
with _wc.session_transaction() as _sess: _sess["session_id"] = "s1"
def _lines(resp): return [json.loads(x) for x in resp.get_data(as_text=True).splitlines() if x.strip()]
_r = _wc.post("/routines/propose", json={"thread_id": "1001", "chain_id": run1.id})
_msgs = _lines(_r)
check("route /routines/propose: streams the dialog's step lines and the pane's rows in order - the chain read, the data checked, the model's turn around its quiet card, the proposal under way - and ends with routine_proposal (no scripts in it)",
      _r.status_code == 200 and [m.get("type") for m in _msgs[:-1]] == ["routine_step", "routine_step", "routine_step", "pane_turn_start", "routine_step", "pane_turn_end", "routine_step", "routine_step"]
      and [(m["step"], m["state"]) for m in _msgs[:-1] if m.get("type") == "routine_step"] == [("chain", "done"), ("data", "running"), ("data", "done"), ("model", "running"), ("model", "done"), ("proposal", "running")]
      and _msgs[0]["detail"].endswith("figures") and "rows" in _msgs[2]["detail"] and _msgs[3 + 1]["again"] is False and "routine_proposal" in _msgs[-1]
      and _msgs[-1]["routine_proposal"]["inputs"][0]["key"] == "arm_b" and "script" not in _msgs[-1]["routine_proposal"], _msgs[-1])
_pid = _msgs[-1]["routine_proposal"]["proposal_id"]
_r = _wc.post("/routines/create", json={"proposal_id": _pid, "name": "Route made", "purpose": "p", "drop_inputs": [], "drop_results": []})
_msgs = _lines(_r)
_rz_r = _settled(_msgs[-1]["routine_made"]["routine"]["id"]) if "routine_made" in _msgs[-1] else {}
check("route /routines/create: ends with routine_made at once, the routine verifying; the verdict lands behind it (no pane rows for it)", "routine_made" in _msgs[-1] and _msgs[-1]["routine_made"]["run_zero"]["status"] == "verifying" and _rz_r.get("status") == "reproduced" and not any(m.get("type") == "pane_lookup_start" for m in _msgs), _msgs[-1])
_rid = _msgs[-1]["routine_made"]["routine"]["id"]
check("route /routines: the list; /routines/<id>: the versions without scripts; by_origin: the card's index",
      [x["id"] for x in _wc.get("/routines").get_json()["routines"]] == [_rid] and set(_wc.get(f"/routines/{_rid}").get_json()["routine"]["versions"][0]) == {"number", "created", "promoted_from", "change_note", "manifest", "run_zero", "tried"}
      and "summary_card" not in _wc.get(f"/routines/{_rid}").get_json()["routine"]
      and _wc.get(f"/routines/by_origin/1001/{run1.id}").get_json()["routines"] == [{"id": _rid, "name": "Route made", "version": 1, "chain_id": run1.id, "instruction": ""}]
      and _wc.get("/routines/by_origin/1001").get_json()["routines"][0]["id"] == _rid and _wc.get("/routines/by_origin/1001/nope").get_json()["routines"] == [])
# the person's instruction through the routes (§15.6): the prompt carries it; the fake promoter answers no "tracked", so it is asked once
# more and the proposal says the instructions were not applied; create keeps the box's line on the routine, and the views carry it
from analyst import routines as _rt
_r = _wc.post("/routines/propose", json={"thread_id": "1001", "chain_id": run1.id, "instruction": " track  the difference "})
_msgs_i = _lines(_r)
_pu_i = [u for _, u in state["calls"] if "THE PERSON'S INSTRUCTION" in u]
check("route /routines/propose with an instruction: the promoter's prompt carries it, whitespace folded; asked again once with the reason (the model step again, saying why); the proposal view carries the instruction and the note",
      len(_pu_i) == 2 and "answer it under \"tracked\", from the ledger alone):\ntrack the difference" in _pu_i[0] and _pu_i[1].endswith(_rt.PROMOTER_TRACKED)
      and [(m.get("again"), m.get("detail")) for m in _msgs_i if m.get("type") == "routine_step" and m.get("step") == "model" and m.get("state") == "running"] == [(False, ""), (True, "the instruction was not answered")]
      and _msgs_i[-1]["routine_proposal"]["instruction"] == "track the difference" and "The custom instructions were not applied this time; try Update the list again." in _msgs_i[-1]["routine_proposal"]["notes"], _msgs_i[-1])
_r = _wc.post("/routines/create", json={"proposal_id": _msgs_i[-1]["routine_proposal"]["proposal_id"], "name": "With a line", "purpose": "", "drop_inputs": [], "drop_results": [], "instruction": "track the difference"})
_rid_i = _lines(_r)[-1]["routine_made"]["routine"]["id"]
_settled(_rid_i)
check("route /routines/create keeps the instruction on the routine; /routines/<id> and by_origin carry it",
      _wc.get(f"/routines/{_rid_i}").get_json()["routine"]["instruction"] == "track the difference"
      and [x["instruction"] for x in _wc.get(f"/routines/by_origin/1001/{run1.id}").get_json()["routines"] if x["id"] == _rid_i] == ["track the difference"])
check("the store lists both routines after the instruction one", {x["id"] for x in _wc.get("/routines").get_json()["routines"]} == {_rid, _rid_i})
_wc.delete(f"/routines/{_rid_i}")                                    # the later checks count the routines of the store
_s = _wc.get(f"/routines/{_rid}/script")
check("route /routines/<id>/script: a .py download with the INPUTS block and the defaults", _s.status_code == 200 and "attachment; filename=\"Route_made_v1.py\"" in _s.headers.get("Content-Disposition", "") and "INPUTS = {" in _s.get_data(as_text=True) and "'arm_b': 'B'" in _s.get_data(as_text=True))
# step 2: a run on the data loaded now, through the instance and the routes
_pc = _wc.post(f"/routines/{_rid}/precheck", json={"values": {}}).get_json()
check("route precheck: the loaded frame fits the routine (its two columns), nothing missing; the plan says how the original load asked for its data (a frame: no loader)", _pc["loaded"] and _pc["ok"] and _pc["fit"]["expected"] == 2 and _pc["line"].startswith("fits the routine (2 of 2 columns)")
      and _pc["plan"]["source"] == "file" and _pc["aux"] == {"absent": [], "bound": {}, "line": ""}, _pc)
# the cache asked before a load (2026-10-11): no executor in this edition - no hit, no error; with an executor, the routine's
# plan against what the executor's cache lists - the frame of the same source and window and every file the routine wants
_cc = _wc.post(f"/routines/{_rid}/cached", json={"start": "2026-08-12", "end": "2026-10-10"})
check("route cached without an executor (the local edition): no hit and nothing to say", _cc.status_code == 200 and _cc.get_json() == {"hit": False, "line": ""}, _cc.get_json())
_cf0 = _wc.get("/routines/cache_files")
check("route cache_files without an executor (the local edition): an empty list, never an error (step 4, 2026-10-11)", _cf0.status_code == 200 and _cf0.get_json() == {"files": []}, _cf0.get_json())
import requests as _rq
_fapp.get_dynamic_executor_urls = lambda uid: {"EXECUTOR_API_BASE_URL": "http://executor"}
from analyst.routines import key_fingerprint as _kf
_inspect = {"cached_dataframes": [{"df_id": "dfc", "shape": [1200, 17], "source": "intervals", "date_range": "2026-08-12 to 2026-10-10", "metrics": [], "key_mark": _kf("key-one")}],
            "auxiliary_datasets": [{"filename": "activity_summary_20260812_to_20261010.csv", "path": f"datasets/u1/{_kf('key-one')}/activity_summary_20260812_to_20261010.csv", "key_mark": _kf("key-one")}]}
class _Resp:
    def raise_for_status(self): pass
    def json(self): return _inspect
_seen = []
_real_get = _rq.get
_rq.get = lambda url, **kw: (_seen.append((url, kw.get("params"))), _Resp())[1]
_st = RR._store(); _rt_ = _st.load(_rid); _rt_["versions"][0]["manifest"]["data"]["load"] = {"source": "intervals", "start_date": "2026-06-01", "end_date": "2026-07-30", "metrics": [], "aux_kinds": ["summary"]}; _st.save(_rt_)
try:
    _inspect["cached_dataframes"].append({"df_id": "dfu", "shape": [720, 6], "source": "csv", "original_filename": "field_trial.csv", "cached_at": "2026-10-11T08:00:00"})
    _cf1 = _wc.get("/routines/cache_files").get_json()
    _inspect["cached_dataframes"].pop()
    _cc2 = _wc.post(f"/routines/{_rid}/cached", json={"start": "2026-08-12", "end": "2026-10-10"}).get_json()
    _cc3 = _wc.post(f"/routines/{_rid}/cached", json={"start": "2026-08-01", "end": "2026-10-10"}).get_json()
    _cc4 = _wc.post(f"/routines/{_rid}/cached", json={"start": "2026-08-13", "end": "2026-10-10"}).get_json()
    _fs.get_intervals_api_key = lambda u, a, athlete_id=None: "key-two"                                               # the coach changed the key: another subject
    _cc5 = _wc.post(f"/routines/{_rid}/cached", json={"start": "2026-08-12", "end": "2026-10-10"}).get_json()
    # the athlete named (2026-10-30): the key asked for is theirs, the match is their frames whatever key loaded them
    _keys_asked = []
    _fs.get_intervals_api_key = lambda u, a, athlete_id=None: (_keys_asked.append(athlete_id), "key-two")[1]
    _inspect["cached_dataframes"][0]["subject"] = {"source": "intervals", "id": "i0", "name": "The subject"}
    _cc6 = _wc.post(f"/routines/{_rid}/cached", json={"start": "2026-08-12", "end": "2026-10-10", "athlete": "i0"}).get_json()
    _cc7 = _wc.post(f"/routines/{_rid}/cached", json={"start": "2026-08-12", "end": "2026-10-10", "athlete": "i1"}).get_json()
    _inspect["cached_dataframes"][0].pop("subject")
finally:
    _fs.get_intervals_api_key = lambda u, a, athlete_id=None: "key-one"
    _rq.get = _real_get
    del _fapp.get_dynamic_executor_urls
    _rt_["versions"][0]["manifest"]["data"].pop("load", None); _st.save(_rt_)
check("route cached with the athlete named: their key is the one asked for; the frame the loader recorded as theirs is a hit under it whatever key loaded it (the mark on the record is theirs); for another athlete the same window is theirs, not used - said",
      _keys_asked == ["i0", "i1"] and _cc6["hit"] and _cc6["df_id"] == "dfc" and _cc6.get("key") == _kf("key-two") and not _cc7["hit"] and "loaded for another subject" in _cc7["line"], (_keys_asked, _cc6, _cc7))
check("route cached with an executor: the executor's cache inspected for the user; under the key the loader marked the frame with, the window with its summary (in that key's folder) is a hit - the frame's id, the file, the line, the key's mark for the record; a wider window is not; a window inside it is a hit to be cut; under another key the same window is not used - said",
      _seen and _seen[0][0] == "http://executor/cache/inspect" and _seen[0][1] == {"user_id": "u1"} and _cc2["hit"] and _cc2["df_id"] == "dfc" and _cc2["files"] == [f"datasets/u1/{_kf('key-one')}/activity_summary_20260812_to_20261010.csv"] and "no download" in _cc2["line"] and _cc2.get("key") == _kf("key-one")
      and not _cc3["hit"] and "not in the cache" in _cc3["line"] and _cc4["hit"] and _cc4.get("cut") == ["2026-08-12", "2026-10-10"] and "cut to the window" in _cc4["line"]
      and not _cc5["hit"] and "loaded under another key" in _cc5["line"], (_seen, _cc2, _cc3, _cc4, _cc5))
check("route cache_files with an executor: the frames that came from a file, by name with their rows; the Intervals frame left out",
      _cf1 == {"files": [{"df_id": "dfu", "name": "field_trial.csv", "rows": 720, "cached_at": "2026-10-11T08:00:00"}]}, _cf1)
# how the data was loaded rides on the instance (the loader routes set it) and into the run's record, so a routine's run can load the same way
BAMBOO.load_params = {"source": "intervals", "start_date": "2026-08-12", "end_date": "2026-10-10", "metrics": [], "aux_kinds": ["summary"], "df_id": "d1"}
_rec = BAMBOO._data_record()
check("the data record carries how the data was loaded (without the frame's id), when the loaded frame is the one it describes", _rec.get("load") == {"source": "intervals", "start_date": "2026-08-12", "end_date": "2026-10-10", "metrics": [], "aux_kinds": ["summary"]}, _rec.get("load"))
BAMBOO.load_params = {"source": "intervals", "df_id": "someone-else"}
check("a load record for another frame is not carried", "load" not in BAMBOO._data_record())
# a frame taken from the Dataset cache (2026-10-12): the load on record is the cached frame's own, from the executor's metadata,
# marked cached - not "cache" (a chain on such a frame had made a routine whose run dialog offered an upload in place of the window)
class _CacheApi:
    def cache_preview(self, df_id):
        return {"metadata": {"source": "intervals", "date_range": "2026-07-14 to 2026-10-12", "metrics": ["power"], "activities_count": 94, "key_mark": "k1"},
                "columns": ["activity_id", "datetime", "power"], "dtypes": {"activity_id": "object", "datetime": "datetime64[ns]", "power": "float64"}, "shape": [766655, 3]}
_keep_api, _keep_aux = BAMBOO.api_client, BAMBOO.auxiliary_datasets
BAMBOO.api_client, BAMBOO.auxiliary_datasets = _CacheApi(), ["datasets/u1/k1/wellness_data_20260714_to_20261012.csv", "datasets/u1/k1/activity_summary_20260714_to_20261012.csv"]
BAMBOO.load_params = {"source": "cache", "df_id": "d1"}
_recc = BAMBOO._data_record()
check("a frame loaded from the Dataset cache: the record's source is the cached frame's (intervals), and its load is that load - the window, the metrics, the auxiliary kinds, the key's mark - marked cached",
      _recc["source"] == "intervals" and _recc["rows"] == 766655 and _recc["load"] == {"source": "intervals", "cached": True, "metrics": ["power"], "aux_kinds": ["wellness", "summary"], "start_date": "2026-07-14", "end_date": "2026-10-12", "key": "k1"}, _recc.get("load"))
check("...the same for a race and a file: endura's race and its kinds; a file's name",
      B.BambooAI._load_of_cached({"source": "endura", "race_id": "r9", "race_title": "The race"}, {"aux": ["datasets/u1/athlete_profiles_race_r9.csv", "datasets/u1/race_climbs_race_r9.csv"], "name": ""}) == {"source": "endura", "cached": True, "race_id": "r9", "race_title": "The race", "aux_kinds": ["profile", "climbs"]}
      and B.BambooAI._load_of_cached({"source": "csv", "original_filename": "field_trial.csv"}, {"aux": [], "name": "field_trial.csv"}) == {"source": "file", "cached": True, "name": "field_trial.csv"})
BAMBOO.api_client, BAMBOO.auxiliary_datasets = _keep_api, _keep_aux
BAMBOO.load_params = None
while not q.empty(): q.get()
_r = _wc.post(f"/routines/{_rid}/run", json={"values": {}, "compare_with": "previous"})
_msgs = _lines(_r)
_types = [m.get("type") or next(iter(m)) for m in _msgs]
check("route run: the pane's rows (check, run, compare), the Data tab, the Results tab with what the chain's cells print (free of the run's own marks), the closing card, then routine_run",
      _types[:2] == ["pane_lookup_start", "pane_lookup"] and "pane_routine_end" in _types and "dataframe" in _types and "routine_run" in _msgs[-1]
      and [m["data"].startswith("means {") and "diff " in m["data"] and "ROUTINE_" not in m["data"] for m in _msgs if m.get("type") == "code_exec_results"] == [True]
      and _msgs[-1]["routine_run"]["run"]["number"] == 1 and _msgs[-1]["routine_run"]["run"]["status"] == "ran" and _msgs[-1]["routine_run"]["run"]["line"] == "ran without error" and _msgs[-1]["routine_run"]["numbers"] == [0, 1]
      and _msgs[-1]["routine_run"]["run"]["stopped"] == [] and _msgs[-1]["routine_run"]["run"]["gaps"] == []
      and _msgs[-1]["routine_run"]["subject"] == {} and "against_data" in _msgs[-1]["routine_run"], (_types, _msgs[-1].get("routine_error")))      # whose, and the reference's data, ride with the answer (2026-10-30)
check("the run's record names its own folder on the executor's side (datasets/<user>/routines/<id>/<tag>), where its files and datasets go, and the fit it ran under",
      _msgs[-1]["routine_run"]["run"]["run_dir"] == f"datasets/u1/routines/{_rid}/v1_1" and _msgs[-1]["routine_run"]["run"]["fit"]["missing"] == [] and _msgs[-1]["routine_run"]["run"]["bindings"] == [], _msgs[-1]["routine_run"]["run"].get("run_dir"))
# a routine row's text reaches the page whole up to LOOKUP_PEEK_CHARS (2026-10-16: at 600 a run with seven files lost its closing
# sentence - the cut to the window - before the page saw it; the page shows what fits and keeps the whole line on hover)
_pk = []
_keep_pane = BAMBOO._pane
BAMBOO._pane = lambda _k, **kw: _pk.append((_k, kw))
BAMBOO._emit_routine({"type": "lookup", "kind": "check", "query": "r", "peek": "x" * 1200})
BAMBOO._emit_routine({"type": "lookup", "kind": "check", "query": "r", "peek": "y" * 5000})
BAMBOO._pane = _keep_pane
check("a CHECK row of 1,200 characters reaches the page whole; a runaway line is cut at 3,000 (LOOKUP_PEEK_CHARS, not 600)",
      B.BambooAI.LOOKUP_PEEK_CHARS == 3000 and len(_pk) == 2 and len(_pk[0][1]["peek"]) == 1200 and len(_pk[1][1]["peek"]) == 3000, [len(p[1].get("peek", "")) for p in _pk])
_end = next(m for m in _msgs if m.get("type") == "pane_routine_end")
check("the closing card's fields: number, name, version, status, results, compared, figures, elapsed, against", _end["number"] == 1 and _end["name"] == "Route made" and _end["version"] == 1 and _end["status"] == "ran" and _end["against"] == 0 and "elapsed" in _end, _end)
_r2 = _wc.post(f"/routines/{_rid}/run", json={"values": {"arm_b": "A"}, "load": {"source": "intervals", "start_date": "2026-08-12", "end_date": "2026-10-10", "metrics": [], "aux_kinds": ["summary"], "cached": True, "df_id": "never-recorded", "junk": {"a": 1}, "store": {"window": 60, "held": 19, "fetched": 41, "refresh": False}}})
_run2 = _lines(_r2)[-1]["routine_run"]["run"]
check("route run with the arm set to A: ran (the difference is now A against A), compared with run 1", _run2["status"] in ("ran", "reproduced") and _run2["against"] == 1 and _run2["inputs"] == {"arm_b": "A"}, _run2.get("line"))
check("the load as the page did it rides into the run's data record (a cached load says so; plain values only, no frame id; the store's counts as the one dict, 2026-10-15)",
      _run2["data"].get("load") == {"source": "intervals", "start_date": "2026-08-12", "end_date": "2026-10-10", "metrics": [], "aux_kinds": ["summary"], "cached": True, "store": {"window": 60, "held": 19, "fetched": 41, "refresh": False}}, _run2["data"].get("load"))
_v = _wc.get(f"/routines/{_rid}/runs/2").get_json()
check("route runs/<n>: the stored run with its output, the numbers to step through and the manifest's lines", _v["run"]["number"] == 2 and "reusing" not in _v["stdout"] and _v["numbers"] == [0, 1, 2] and isinstance(_v["figures"], list) and _v["name"] == "Route made", list(_v.keys()))
_v0 = _wc.get(f"/routines/{_rid}/runs/0").get_json()
check("route runs/0: run zero as a run", _v0["run"]["number"] == 0 and _v0["run"]["zero"] is True and _v0["run"]["status"] == "reproduced")
check("route runs/<n> of a run that is not there: 404", _wc.get(f"/routines/{_rid}/runs/9").status_code == 404)
_rj = _wc.get(f"/routines/{_rid}").get_json()["routine"]
check("the routine's record lists both runs with their status and data", [x["number"] for x in _rj["runs"]] == [1, 2] and _rj["runs"][0]["status"] == "ran" and _rj["runs"][0]["data"]["rows"] == 200, _rj["runs"])
BAMBOO.load_params = {"source": "intervals", "start_date": "2026-08-12", "end_date": "2026-10-10", "metrics": [], "aux_kinds": ["summary"], "key": "abc123abc123", "df_id": BAMBOO.df_id}
_r2b = _wc.post(f"/routines/{_rid}/run", json={"values": {"arm_b": "A"}, "load": {"source": "intervals", "start_date": "2026-08-12", "end_date": "2026-10-10", "metrics": [], "aux_kinds": ["summary"]}})
_run2b = _lines(_r2b)[-1]["routine_run"]["run"]
BAMBOO.load_params = None
check("what the loader route noted on the instance (the key's mark) stays under what the page says about the load", _run2b["data"].get("load", {}).get("key") == "abc123abc123" and _run2b["data"]["load"]["start_date"] == "2026-08-12", _run2b["data"].get("load"))
_r3 = _wc.post(f"/routines/{_rid}/run", json={"values": {"arm_b": "Z"}})
check("route run with a value the data lacks: refused by the value check, routine_error names it", "routine_error" in _lines(_r3)[-1] and "'Z' is not in column arm" in _lines(_r3)[-1]["routine_error"], _lines(_r3)[-1])
while not q.empty(): q.get()
