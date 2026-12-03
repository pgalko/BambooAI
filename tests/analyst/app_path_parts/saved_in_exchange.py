# ---- the saved analyses in an exchange (0303, docs/ARCHITECT_DESIGN.md §3.7; 0308, §2.18): read where the Pathfinder's reply asks, the pane told as it goes; what was found
# is kept beside the brief, and the brief builds on an analysis when the person chooses it - the reply after names it by number
from analyst.notebook import Notebook as _NB3, NotebookStore as _NBS3
from _saved import add as _add3, favourite as _fav3
_su3 = os.path.join(work, "storage", "u1")
_nbm = _NB3("7301")
_add3(_nbm, "7302", "Was B above A in spring?", report="# B led in spring\n\nB led A by 3 units [cell 1].", cells=[("gap = b - a", "3\n", ["gap: 3 units"])],
      brief={"decision": "keep the taller arm", "fixed": {"measure": "height"}, "version": 1},
      framing={"versions": [{"n": 1, "by": "person", "changed": [], "brief": {"question": "Which arm led in spring?"}}],
               "turns": [{"who": "architect", "text": "What is the answer for?"}, {"who": "person", "text": "To keep the taller arm."}]},
      data={"df_id": "d", "name": "spring.csv", "rows": 9, "date_range": "2026-03-01 to 2026-05-31", "columns": [{"name": "x"}], "load": {"source": "s", "subject": {"id": "p-9", "name": "First Person"}}})
_NBS3(_su3).save(_nbm)
_favm = _fav3(_su3, 7301, 7302)
from analyst import memory as _mem3
_mem3.refresh(_su3)                                          # as the app does behind a save
sys.modules["app"].user_path = lambda root, *p: os.path.join(os.getcwd(), root, "u1", *p)
_opm = _wac.post("/architect/open", json={"question": "Is B above A this autumn?"}).get_json()
_cm = _opm["chain_id"]
_reads = lambda: ['JUDGE\n{"runs": "all", "parts": ["report"], "question": "Which arm led?"}', json.dumps({"answers": [{"run": "7301/7302", "answer": "B led", "quote": "B led A by 3 units"}]}),      # noqa: E731
                  'ANSWER\n' + json.dumps({"found": [{"run": "7301/7302", "quote": "B led A by 3 units", "note": "The same comparison, in spring."}]})]
state["architect"] = [json.dumps({"say": "I am looking in your saved analyses.", "recall": True, "brief": {"decision": "keep one arm"}}), json.dumps({"say": "You asked this in spring. Build on it, or go another way?", "choices": ["Build on it", "Go another way"]}),
                      json.dumps({"say": "Done: the Analyst gets it.", "build": [1]})]
state["memory"], state["memory_seen"], state["architect_seen"] = _reads(), [], []
_lp3, BAMBOO.load_params = getattr(BAMBOO, "load_params", None), {"source": "s", "subject": {"id": "p-1", "name": "Second Person"}}      # the data loaded now is another person's
_stm, _lnm = _say({"thread_id": _opm["thread_id"], "chain_id": _cm, "text": "Go on."})
_fm = (_lnm[-1].get("architect") or {}).get("framing") or {}
_mt = _fm["turns"][-1]
_kept_m = {"thread": "7301", "run": "7302", "when": _mt["found"][0]["when"], "question": "Was B above A in spring?", "passage": "B led A by 3 units", "where": "report", "note": "The same comparison, in spring.",
           "marks": "picked", "data": "spring.csv", "period": "2026-03-01 to 2026-05-31", "person": "First Person", "other": True}
_mcost = [e["cost"] for e in json.load(open(BAMBOO.log_and_call_manager.run_log_file_path)) if str(e.get("chain_id")) == str(_cm) and str(e.get("agent")).startswith("Memory")]
check("/architect/say, a reply that asks for the saved analyses: the Pathfinder is told how many the person has, and the framing keeps the number; they are read under the brief's own chain, with the question and the brief as it then stands; the stream says how many are saved and, as the "
      "second model goes, how many are read; what was found is the conversation's last turn, and the passage is kept beside the brief (0308) - the brief has only what the reply wrote, a reading makes no version, and the analyst would not receive the passage",
      _stm == 200 and [(e["read"], e["of"], e["chain_id"]) for e in _lnm if e.get("type") == "architect_saved"] == [(0, 1, _cm), (1, 1, _cm)]
      and [t["who"] for t in _fm["turns"]] == ["person", "architect", "memory"] and _mt["found"] == [{"id": "7301/7302", "when": _mt["found"][0]["when"], "question": "Was B above A in spring?", "where": "report",
                                                                                                       "quote": "B led A by 3 units", "note": "The same comparison, in spring."}]
      and (_mt["of"], _mt["read"], _mt["failed"], _mt["across"]) == (1, 1, "", None) and round(_mt["cost"], 4) == round(sum(_mcost), 4) and len(_mcost) == 3
      and _fm["found"] == [_kept_m] and "saved" not in _fm["versions"][-1]["brief"] and len(_fm["versions"]) == 2
      and (_fm["versions"][-1]["by"], _fm["versions"][-1]["why"], _fm["versions"][-1]["changed"]) == ("architect", "answer", ["decision"])
      and state["memory_seen"][0][4].startswith("QUESTION:\nIs B above A this autumn?\n\nBRIEF (version 1):\ndecision: keep one arm\n") and _logged(_cm) == ["Pathfinder", "Memory Reader", "Memory Pieces", "Memory Reader"]
      and "\n\nSAVED: 1\n\nQUESTION:\nIs B above A this autumn?\n" in state["architect_seen"][0][3] and _fm["saved"] == 1
      and "saved" not in _bf.agreed(_fm["versions"][-1]["brief"]), (_stm, [e for e in _lnm if e.get("type") == "architect_saved"], _fm.get("turns"), _logged(_cm)))
_same3 = [{"thread": "7301", "run": "7302", "data": {"name": "spring.csv"}}, {"thread": "7301", "run": "9999", "data": {}}]
BAMBOO.load_params = {"source": "s", "subject": {"id": "p-9", "name": "First Person"}}
BAMBOO._from_record(_same3)
_none3 = [{"thread": "7301", "run": "7302", "data": {}}]
BAMBOO.load_params = None
BAMBOO._from_record(_none3)
BAMBOO.load_params = {"source": "s", "subject": {"id": "p-1", "name": "Second Person"}}
check("whose data a passage's run ran on: the framing keeps the person's name from the thread's record, for the person to read, and that it is another person than the one whose data is loaded now - "
      "not said for the same person, nor where the data loaded names nobody, nor for a run that is not on record; no model reads the name - not the reader, not the second model, not the Pathfinder",
      (_kept_m["person"], _kept_m["other"]) == ("First Person", True) and _same3[0]["data"] == {"name": "spring.csv", "person": "First Person", "other": False}
      and _same3[1]["data"] == {"person": "", "other": False} and _none3[0]["data"] == {"person": "First Person", "other": False}
      and all("First Person" not in str(seen) and "Second Person" not in str(seen) for seen in state["memory_seen"] + state["architect_seen"])
      and "First Person" not in json.dumps(_mem3.view(_su3)), (_kept_m, _same3, _none3))
_stm2, _lnm2 = _say({"thread_id": _opm["thread_id"], "chain_id": _cm})
_seen_found = state["architect_seen"][-1][3]
_stmb, _lnmb = _say({"thread_id": _opm["thread_id"], "chain_id": _cm, "text": "Build on it"})
_sm = {"framing": _lnmb[-1]["architect"]["framing"]}
_kept_b = {**_kept_m, "accepted": True}
_undone = _wac.post("/architect/brief", json={"thread_id": _opm["thread_id"], "chain_id": _cm, "changed": ["saved"],
                                              "brief": {k: v for k, v in _sm["framing"]["versions"][-1]["brief"].items() if k != "saved"}}).get_json()["framing"]      # the cross on the page: built on no longer
_sm = {"framing": _wac.post("/architect/brief", json={"thread_id": _opm["thread_id"], "chain_id": _cm, "changed": ["saved.0"], "brief": _sm["framing"]["versions"][-1]["brief"]}).get_json()["framing"]}
check("the exchange after a reading, and 'build on it' (0308): the Pathfinder reads what the saved analyses hold, the analysis under its number, and that the brief builds on none yet; the person's word "
      "is theirs to give in the conversation, and the reply that names the analysis by its number brings its passage into the brief, accepted - a version of the Pathfinder's - so the analyst receives it "
      "as an analysis to build on (0380: its method and settings to reuse, its numbers history). The cross on the page takes it out again, a version of the person's; a brief sent with the passage has it back",
      f'\nSaved analyses (1 saved, 1 read through):\n[1] {_kept_m["when"]} "Was B above A in spring?": in its report "B led A by 3 units" - The same comparison, in spring.\n' in _seen_found
      and "\nbuilds_on: (empty)\n\nCONVERSATION:" in _seen_found and "First Person" not in _seen_found
      and f'\nbuilds_on:\n- [1] {_kept_m["when"]} "Was B above A in spring?"\n\nCONVERSATION:' not in state["architect_seen"][-1][3]      # the prompt of the reply that built on it: not yet
      and (_lnmb[-1]["architect"]["framing"]["versions"][-1]["by"], _lnmb[-1]["architect"]["framing"]["versions"][-1]["why"], _lnmb[-1]["architect"]["framing"]["versions"][-1]["changed"]) == ("architect", "answer", ["saved.0"])
      and _lnmb[-1]["architect"]["framing"]["versions"][-1]["brief"]["saved"] == [_kept_b]
      and (_undone["versions"][-1]["by"], _undone["versions"][-1]["changed"]) == ("person", ["saved"]) and "saved" not in _undone["versions"][-1]["brief"] and _undone["found"] == [_kept_m]
      and _sm["framing"]["versions"][-1]["brief"]["saved"] == [_kept_b]
      and _bf.render(_bf.agreed(_sm["framing"]["versions"][-1]["brief"])).splitlines()[-2:] == ["Saved analyses the person chose to build on (reuse their method and settings; their numbers are history, not results of this run):",
          f'1. {_kept_m["when"]} "Was B above A in spring?" (spring.csv, 2026-03-01 to 2026-05-31, another person\'s data): in its report "B led A by 3 units"'], (_seen_found[-500:], _sm))
_one = _wac.get("/architect/saved/7301/7302")
_nbp = _NB3("7401")                                          # a saved analysis built on a step that is not saved: for the moment of one request
_add3(_nbp, "7402", "How is the gap taken?", report="# A helper\n\nDefined [cell 1].", cells=[("def gap(a, b):\n    return b - a", "", [])])
_add3(_nbp, "7403", "And in autumn?", parent="7402", report="# Level in autumn\n\nThe arms are level [cell 2].", cells=[("g = gap(a, b)", "0\n", ["gap: 0 units"])])
_NBS3(_su3).save(_nbp)
_favp = _fav3(_su3, 7401, 7403)
_mem3.refresh(_su3)
_built = _wac.get("/architect/saved/7401/7403").get_json()
os.remove(_favp)
_mem3.refresh(_su3)
check("/architect/saved: a saved analysis as memory holds it, to read beside the brief that names it - the question, the brief it ran under and the conversation that brief came from, the report, the code of its cells, how it was saved, the data it ran on and whose it is; the cells are those along its thread up to its own, an earlier step's with them, as a passage's place counts them; one that is not saved is not found, nor is a saved one asked for under another thread",
      _one.status_code == 200 and {k: _one.get_json()[k] for k in ("id", "question", "title", "report", "marks", "data")} == {"id": "7301/7302", "question": "Was B above A in spring?", "title": "B led in spring",
          "report": "# B led in spring\n\nB led A by 3 units [cell 1].", "marks": ["picked"], "data": {"name": "spring.csv", "period": "2026-03-01 to 2026-05-31", "person": "First Person"}}
      and _one.get_json()["cells"] == [{"n": 1, "code": "gap = b - a"}] and _one.get_json()["brief"] == "What the answer is for: keep the taller arm\nFixed before the run:\n- measure: height"
      and _one.get_json()["conversation"] == "Person: Which arm led in spring?\nPathfinder: What is the answer for?\nPerson: To keep the taller arm."
      and (_built["cells"], _built["brief"], _built["conversation"]) == ([{"n": 1, "code": "def gap(a, b):\n    return b - a"}, {"n": 2, "code": "g = gap(a, b)"}], "", "")
      and _wac.get("/architect/saved/7401/7403").status_code == 404 and len(_mem3.view(_su3)["runs"]) == 1
      and _wac.get("/architect/saved/7301/9999").status_code == 404 and _wac.get("/architect/saved/1077/" + str(_c2)).status_code == 404
      and _wac.get("/architect/saved/1077/7302").status_code == 404, _one.get_json())
# a branch among the saved analyses (0321, docs/BRANCH_DESIGN.md §2, decision 13): the way saved from is memory, with its hint; the way left is not
_nbh = _NB3("7501")
_add3(_nbh, "7502", "Is B above A?", report="# B is above\n\nB is above A [cell 1].", cells=[("gap = b - a", "", [])])
_add3(_nbh, "7503", "Is B above A?", report="# B is above on loam\n\nOn loam B is above A [cell 1].", cells=[("gap = b - a", "", [])], at=5,
      branch={"of": "7502", "turn": 1}, hints=[{"turn": 1, "text": "Keep the soil types apart."}])
_NBS3(_su3).save(_nbh)
_favh = [_fav3(_su3, 7501, 7502, "trajectory"), _fav3(_su3, 7501, 7503)]
_mem3.refresh(_su3)
_hinted, _way_left = _wac.get("/architect/saved/7501/7503"), _wac.get("/architect/saved/7501/7502")
for _f in _favh:
    os.remove(_f)
_mem3.refresh(_su3)
check("/architect/saved of a branch (0321): the saved analysis says the hints it was made under, each with its turn - a run that is no branch says none; the way the person left for it "
      "is no saved analysis to open",
      _hinted.status_code == 200 and _hinted.get_json()["hints"] == [{"turn": 1, "text": "Keep the soil types apart."}] and _hinted.get_json()["question"] == "Is B above A?"
      and _one.get_json()["hints"] == [] and _way_left.status_code == 404 and len(_mem3.view(_su3)["runs"]) == 1, (_hinted.get_json(), _way_left.status_code))
_pane_was = BAMBOO._pane
BAMBOO._pane = lambda kind, **kw: (_pane_was(kind, **kw), _wac.post("/architect/skip") if kind == "architect_saved" else None)[0]      # the person clicks Skip as the row opens
state["architect"], state["memory"], state["memory_seen"] = [json.dumps({"say": "I am looking once more.", "recall": True})], _reads(), []
_asked3 = len(state["architect_seen"])
_stm3, _lnm3 = _say({"thread_id": _opm["thread_id"], "chain_id": _cm, "text": "Look further back."})
BAMBOO._pane = _pane_was
_t3 = _lnm3[-1]["architect"]["framing"]["turns"]
check("/architect/skip: skipped as the reading opens, no model is called for the reading, the turn says that the person skipped it, and the brief and what was found before stand as they did; the "
      "next exchange starts with the skip forgotten",
      [t["who"] for t in _t3][-3:] == ["person", "architect", "memory"] and _t3[-3]["text"] == "Look further back." and _t3[-1]["failed"] == "The person skipped it." and _t3[-1]["found"] == []
      and state["memory_seen"] == [] and len(state["architect_seen"]) == _asked3 + 1 and state["architect"] == []
      and len(_lnm3[-1]["architect"]["framing"]["versions"]) == len(_sm["framing"]["versions"]) and _lnm3[-1]["architect"]["framing"]["found"] == [_kept_m] and BAMBOO._skip_saved.is_set(),
      (_t3[-1], state["memory_seen"]))
# the analysis the brief starts: the analyst opens the saved analysis its ticked passage comes from (SHOW SAVED 1)
_keep_s3 = (state["script"], state["i"])
state.update(i=0, script=["###NOTE###\n" + NOTE + "\n###ACTION###\nSHOW SAVED 1",
                          "###NOTE###\n" + NOTE + "\n###ACTION###\nREPORT\n# Autumn\n\n## Answer\nNothing was computed.\n\n## Against the brief\n- chance: cannot tell.\n\n## Did not fit\nNothing."])
BAMBOO.output_manager.add_user_input("Is B above A this autumn?")
while not q.empty(): q.get()
BAMBOO.pd_agent_converse(thread_id=_opm["thread_id"], chain_id=None, mode="deep", run_id=_cm)
_rows3 = [e for e in (json.loads(q.get()) for _ in range(q.qsize())) if e.get("type") == "pane_lookup" and e.get("kind") == "show"]
state["script"], state["i"] = _keep_s3
_shown3 = next((t.stdout for t in BAMBOO.notebook.runs[str(_cm)].turns if t.kind == "show"), "")
check("SHOW SAVED k through the host: the analyst of a run under the brief opens the saved analysis its ticked passage comes from - what was asked, the brief it ran under, the report, the code and the result lines of its cells, "
      "as memory holds it, under a line that says it is another person's data; no name, and no id of the person, is in it. The pane's row for the step says which analysis was opened, in the "
      "words of that line without its rule marks. A run that is not saved gives none",
      _shown3 == (f'--- saved analysis 1: {_kept_m["when"]} "Was B above A in spring?" (another person\'s data) ---\nQUESTION: Was B above A in spring?\nTITLE: B led in spring\n'
                  "BRIEF:\nWhat the answer is for: keep the taller arm\nFixed before the run:\n- measure: height\n"
                  "REPORT:\n# B led in spring\n\nB led A by 3 units [cell 1].\nCELL 1, code:\ngap = b - a\nCELL 1, results:\ngap: 3 units")
      and [r["peek"] for r in _rows3] == [f'saved analysis 1: {_kept_m["when"]} "Was B above A in spring?" (another person\'s data)']
      and "First Person" not in _shown3 and "p-9" not in _shown3 and BAMBOO._saved_analysis("7301", "9999") is None and BAMBOO._saved_analysis("1077", "7302") is None, _shown3)
from analyst import draft as _draft, memory as _mem0
_view_was, _code_was, _rooms = _mem0.view, _draft.code_of, []
try:
    _mem0.view = lambda storage: {"runs": []}             # the analysis is on its thread's record still, and saved no more
    _unsaved = BAMBOO._saved_code({"saved": [_kept_b]})
    _mem0.view = lambda storage: {"runs": [{"thread": "7301", "run": "7302"}, {"thread": "7301", "run": "7303"}]}
    _draft.code_of = lambda nb, run, chars: (_rooms.append((run, chars)), f"code of {run}")[1]
    _two = BAMBOO._saved_code({"saved": [_kept_b, {"thread": "7301", "run": "7303", "when": "2026-04-02", "question": "And in April?", "accepted": True}]})
finally:
    _mem0.view, _draft.code_of = _view_was, _code_was
check("the host's code of the saved analyses a brief builds on (0310): of each one still saved, the cells along its path from the thread's record, under its day and what was asked then - for "
      "the model that drafts the figures; a passage not built on, an analysis saved no more - on its thread's record or not - and a brief that builds on none give nothing. Two analyses "
      "share the room the code may take",
      BAMBOO._saved_code({"saved": [_kept_b, {"thread": "7301", "run": "9999", "question": "gone", "accepted": True}]}) == f'{_kept_m["when"]} "Was B above A in spring?"\n--- cell 1 ---\n```python\ngap = b - a\n```'
      and BAMBOO._saved_code({"saved": [_kept_m]}) == "" and BAMBOO._saved_code({}) == "" and BAMBOO._saved_code(None) == ""
      and BAMBOO._saved_code({"saved": [{"thread": "7301", "run": "9999", "accepted": True}]}) == "" and _unsaved == ""
      and _rooms == [("7302", _draft.CODE_CHARS // 2), ("7303", _draft.CODE_CHARS // 2)] and _draft.CODE_CHARS == 16000
      and _two == f'{_kept_m["when"]} "Was B above A in spring?"\ncode of 7302\n\n2026-04-02 "And in April?"\ncode of 7303', (BAMBOO._saved_code({"saved": [_kept_b]}), _unsaved, _rooms, _two))
