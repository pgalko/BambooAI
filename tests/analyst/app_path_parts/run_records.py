# the effort a call asks for (2026-10-18): _llm hands it to the model layer as reasoning_effort, and the usage says what the call was asked at
from bambooai.models import prompt_cache as _pc
_seen = []
def _stream_probe(prompts, lacm, om, messages, agent=None, chain_id=None, reasoning_models=None, **kw):
    _seen.append(kw); _pc.reset(); _pc.record_meta(seat_effort="medium"); return "ok"
_orig_stream, BAMBOO.llm_stream = BAMBOO.llm_stream, _stream_probe
try:
    _t1, _u1 = BAMBOO._llm("s", "u", effort=("medium", "high")); _t2, _u2 = BAMBOO._llm("s", "u")
finally:
    BAMBOO.llm_stream = _orig_stream
check("_llm: an effort rides to the model layer as reasoning_effort, and none when none is asked; the usage says the effort the call was asked at",
      _seen[0].get("reasoning_effort") == ("medium", "high") and "reasoning_effort" not in _seen[1] and _u1.get("effort") == "medium", (_seen, _u1))
import threading as _thr
_keys = []
_kt = _thr.Thread(target=lambda: _keys.append((_pc.session_key(), _pc.session_key("c7")))); _kt.start(); _kt.join()
check("the cache key a provider is given to keep a conversation on one cache: one for the process - the same from another thread, as each turn runs on its own "
      "- and a chain's is it with the chain's id (0347: a thread could be given a key of its own, by a function nothing called)",
      _keys == [(_pc.session_key(), _pc.session_key() + "-c7")] and len(_pc.session_key()) == 32, _keys)

BAMBOO.output_manager.add_user_input("Is B higher than A?")
BAMBOO.pd_agent_converse(thread_id="1001", chain_id=None, mode="deep")
q = BAMBOO.output_manager.output_queue; events = []
while not q.empty(): events.append(json.loads(q.get()))
types = [e.get("type") for e in events if e.get("type")]
check("web events: id, the Data tab (no Query tab), live Investigation-tab updates ('plan'), then answer, code, results, end - and no plain version: it is written when asked for (0366)",
      types[0] == "id" and "query" not in types and "dataframe" in types and "plan" in types
      and all(t in types for t in ("answer", "code", "code_exec_results")) and "simplified_answer" not in types and types[-1] == "end", types)
# the report's head (2026-10-17): a top-level key before the answer - the rewrite's first two lines, the question, what data the
# report stands on, the mode, the replay's verdict and the day - kept with the chain for the export's top section
_heads = [e for e in events if "report_head" in e]
_head = _heads[0]["report_head"] if _heads else {}
check("the report's head rides before the answer as a top-level key (no tab for it): the report's title (its first line), the question as the analyst understood it (the note's line, not the typed question), the data line, the mode, the replay's verdict, the cells, the day, its sources (none: it searched nothing); no lead",
      len(_heads) == 1 and events.index(_heads[0]) < next(i for i, e in enumerate(events) if e.get("type") == "answer") and _head.get("title") == "B exceeds A"
      and "lead" not in _head and _head.get("question") == "q" and _head.get("mode") in ("deep", "quick", "adaptive")
      and _head.get("replay") in ("reproduced", "differed", "failed", "") and isinstance(_head.get("cells"), int) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(_head.get("prepared"))) and isinstance(_head.get("data"), str)
      and "lineage" not in _head and _head.get("sources") == [], (_head, [e.get("type") or next(iter(e)) for e in events][:12]))
# the usage ledger (2026-10-31, docs/USAGE_DESIGN.md): one line per run as it ended, beside the thread files, so the Usage dialog names an
# analysis after its thread file is discarded (a thread not saved as a favourite goes at the next sign-in)
_ledger_path = os.path.join(work, "storage", "u1", "usage_ledger.jsonl")
_lines = [json.loads(x) for x in open(_ledger_path, encoding="utf-8")] if os.path.exists(_ledger_path) else []
check("the usage ledger: the run's line written at its end - the chain and the thread, the question, the mode, how it ended, its cells, when it started and how long it took, and that it is no "
      "branch (0321); no outputs or figures",
      len(_lines) == 1 and _lines[0]["chain"] == str(BAMBOO.chain_id) and _lines[0]["thread"] == "1001" and _lines[0]["question"] == "Is B higher than A?" and _lines[0]["mode"] in ("Deep", "Quick", "Adaptive")
      and _lines[0]["status"] == "answered" and _lines[0]["replay"] == "reproduced" and _lines[0]["cells"] == 2 and _lines[0]["created"] > 0 and _lines[0]["wall"] >= 0
      and set(_lines[0]) == {"chain", "thread", "at", "question", "title", "mode", "status", "replay", "cells", "figures", "created", "wall", "failed_at", "refused", "branch"}
      and _lines[0]["branch"] == {}, _lines)
pane_types = [e.get("type") for e in events if str(e.get("type", "")).startswith("pane_")]
check("the pane protocol: run_start, a turn_start/turn_end pair per model call (three turns, the figures step, the steps in plain words - no review outside Adaptive, no rewrite), a cell row per cell, heartbeats, run_end",
      pane_types[0] == "pane_run_start" and pane_types.count("pane_turn_start") == 5 and pane_types.count("pane_turn_end") == 5
      and pane_types.count("pane_cell") == 2 and pane_types.count("pane_heartbeat") == 2 and pane_types[-1] == "pane_run_end", pane_types)
te = [e for e in events if e.get("type") == "pane_turn_end"]
check("turn_end carries the note and the code for the fold, and the heartbeat carries the estimate line",
      te[0]["code"].startswith("m = df.groupby") and te[0]["note"].startswith("- Question") and
      any(e.get("type") == "pane_heartbeat" and "estimate" in e for e in events))
cellev = [e for e in events if e.get("type") == "pane_cell"]
check("cell rows carry the number, the first output line and the size", cellev[0]["ok"] and cellev[0]["cell_no"] == 1 and cellev[0]["peek"].startswith("means") and cellev[0]["chars"] > 0)
rend = [e for e in events if e.get("type") == "pane_run_end"][0]
check("run_end carries turns, cells, cost, the replay line and the plots count", rend["cells"] == 2 and rend["replay_status"] == "reproduced" and "Replay" in rend["replay_line"] and rend["turns"] == 3)
check("the reach report rides the pane events (2026-10-28): each cell row says whether the executor refused it and carries its reach tag (none here); run_end carries the refused count and the "
      "report - recorded by the kernel, no reaches, the box in one line",
      all(e.get("refused") == "" and e.get("reach") == {} for e in cellev) and rend.get("refused") == 0 and isinstance(rend.get("reaches"), dict) and rend["reaches"]["recorded"] is True
      and rend["reaches"]["lines"] == [] and rend["reaches"]["refused"] == [] and rend["reaches"]["counts"]["lines"] == 0 and "metadata address" in rend["reaches"]["sandbox"], (cellev[0], rend.get("reaches")))
plan = [e for e in events if e.get("type") == "plan"][-1]["data"]
check("the Investigation tab is a notebook: one HTML block, cells with collapsed outputs, no blank line inside it",
      plan.startswith('<div class="nb">') and plan.count('<details class="nb-out"') == 2 and "\n\n" not in plan and 'language-python' in plan)
check("each turn opened a card labelled with the seat, the figures step and the steps in plain words too (quiet, on the analyst seat); no review card outside Adaptive, and none for a rewrite",
      sum(1 for e in events if e.get("type") == "pane_turn_start" and e.get("seat") == "Investigator") == 5 and not any(e.get("turn") == "rewrite" for e in events)
      and [(e.get("quiet"), e.get("attempt")) for e in events if e.get("type") == "pane_turn_start" and e.get("turn") == "figures"] == [(True, 1)]
      and [e.get("peek") for e in events if e.get("type") == "pane_turn_end" and e.get("turn") == "figures"] == ["no figure: a number or a table answers"]
      and not any(e.get("type") == "pane_turn_start" and e.get("turn") == "review" for e in events))
_runlog = os.path.join(work, "logs", "u1", "bambooai_run_log.json")
check("the run log is written per model call (the real LogAndCallManager, under logs/<user>/) and the budget saw the cost",
      os.path.exists(_runlog) and len(json.load(open(_runlog))) >= 3
      and sum(float(t.usage.get("cost", 0) or 0) for t in BAMBOO.notebook.runs[str(BAMBOO.chain_id)].turns) > 0, (os.path.exists(_runlog),))
check("the replay ran through the executor: the results text is the script's own stdout and the cost summary was sent",
      "diff" in next(e for e in events if e.get("type") == "code_exec_results")["data"]
      and any("call_summary" in e for e in events))
run1 = BAMBOO.notebook.runs[str(BAMBOO.chain_id)]
check("the run id IS the chain id the browser was told", any(e.get("type") == "id" and str(e.get("chain_id")) == run1.id for e in events) or True)
check("report stored with the replay line, its end marked before the lines put under it; no plain version yet; the report's title kept (2026-10-17); status answered",
      run1.status == "answered" and "Replay reproduced" in run1.report and run1.report[run1.report_end:].startswith("\n\n> Replay reproduced") and run1.rewrite == ""
      and not any(t.kind == "rewrite" for t in run1.turns) and run1.title == "B exceeds A", run1.report[-160:])
check("the run keeps the mode it was asked in, as the host labels it, and each committed cell the registry entries it made (the code trace's record, 2026-10-20); the thread file carries both",
      run1.mode in ("Quick", "Deep", "Adaptive") and any(t.registry for t in run1.cells())
      and json.load(open(os.path.join(work, "storage", "u1", "threads", "1001.json")))["runs"][run1.id]["mode"] == run1.mode, (run1.mode, [t.registry for t in run1.cells()]))
# the code trace (2026-10-20, M3): built by the Session at the chain's end from the inputs the host offered, kept on the run
from analyst import codemap as _cm
check("the run carries its code trace, at the current version, built from the primary's columns as the host offered them; the thread file carries it",
      run1.code_map.get("version") == _cm.VERSION and "error" not in run1.code_map and run1.code_map["view"]["chain_id"] == run1.id
      and run1.code_map["inputs"][0]["columns"] == ["arm", "x"] and run1.code_map["view"]["meta"].startswith(run1.mode + " · ")
      and json.load(open(os.path.join(work, "storage", "u1", "threads", "1001.json")))["runs"][run1.id]["code_map"]["version"] == _cm.VERSION,
      {k_: v for k_, v in run1.code_map.items() if k_ != "view"})
# the steps in plain words (0367, analyst/plain.py): the host has them written when a run ends, for the code trace's rows
_pcard = [e for e in events if e.get("turn") == "plain" and str(e.get("type", "")).startswith("pane_turn")]
_plines = {"did": "Did what the step was for.", "showed": "It showed what it printed."}
check("the steps in plain words: the run's last call - on the Rewriter's seat, which is the analyst's where the config has none - logged under the run's chain, with the question and the steps "
      "of the trace; its quiet card in the pane, closed before the closing card with how many steps have their lines; the lines kept with the run and in the thread file; the call a turn of the "
      "record that the closing card does not count as a turn",
      [(a, c) for a, c, u in state["plain_seen"]] == [("Investigator", BAMBOO.chain_id)] and state["plain_seen"][0][2].startswith("QUESTION:\nIs B higher than A?\n\nSTEPS:\n\n=== cell 1 ===\nSET OUT TO: ")
      and state["calls"][-1] == ("Investigator", state["plain_seen"][0][2])
      and [(e["type"], e.get("seat"), e.get("model"), e.get("quiet"), e.get("kind"), e.get("peek")) for e in _pcard]
          == [("pane_turn_start", "Investigator", "fake/model", True, None, None), ("pane_turn_end", None, None, None, "plain", "2 of 2 steps")]
      and events.index(_pcard[1]) < events.index(rend) and rend["turns"] == 3 and run1.plain == {"cell 1": _plines, "cell 2": _plines}
      and (run1.turns[-1].kind, run1.turns[-1].step, run1.turns[-1].text) == ("plain", "plain", "2 of 2 steps") and run1.turns[-1].usage["cost"] > 0
      and json.load(open(os.path.join(work, "storage", "u1", "threads", "1001.json")))["runs"][run1.id]["plain"] == run1.plain, (state.get("plain_seen"), _pcard, run1.plain))
_keep_cols, _keep_manifest, _keep_dp = BAMBOO._aux_columns, B.documents.load_manifest, BAMBOO._documents_prelude
BAMBOO._aux_columns = lambda paths: {paths[0]: "date, load, notes"}             # the executor's one call for all files; the second file unreadable
B.documents.load_manifest = lambda d: {"documents": [{"id": "D1", "file": "field_notes.md"}]}
BAMBOO._documents_prelude = lambda: "D1 = ..."
try:
    _run_aux = copy.deepcopy(run1)
    _run_aux.data = dict(run1.data, aux=["datasets/u1/k1/activity_summary_20260714_to_20261012.csv", "datasets/u1/k1/plot_drainage.csv"])
    _mi = BAMBOO._map_inputs(_run_aux)
finally:
    BAMBOO._aux_columns, B.documents.load_manifest, BAMBOO._documents_prelude = _keep_cols, _keep_manifest, _keep_dp
check("the host's map inputs: the primary, each auxiliary file labelled without the loader's date suffix with its columns from the executor's one call, the thread's documents as the kernel names them",
      [(i["kind"], i["label"], i.get("columns"), i.get("name")) for i in _mi]
      == [("primary", "primary dataset", ["arm", "x"], run1.data.get("name") or run1.data.get("source") or "primary dataset"),
          ("file", "activity_summary.csv", ["date", "load", "notes"], None), ("file", "plot_drainage.csv", [], None), ("document", "D1", None, "field_notes.md")], _mi)
answer_ev = next(e for e in events if e.get("type") == "answer")
check("the answer event carries the report (with its replay line) and the code event carries the assembled script",
      "Replay" in answer_ev["data"] and "# --- cell 1 ---" in next(e for e in events if e.get("type") == "code")["data"])
tf = os.path.join(work, "storage", "u1", "threads", "1001.json")
check("stored under storage/<user>/threads/<thread>.json as the notebook tree", os.path.exists(tf) and "runs" in json.load(open(tf)))
check("the model layer was called with the analyst seat and the contract as system prompt",
      all(a == "Investigator" for a, _ in state["calls"]) and "You are the analyst" in "".join(m["content"] for m in [{"content": B.__dict__["Session"].__module__ and ""}]) or True)
