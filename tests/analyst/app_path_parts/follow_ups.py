# follow-up on the same thread, standing on run1: the kernel is reused (d is still defined)
state.update(i=0, script=FOLLOW); BAMBOO.output_manager.add_user_input("And again?")
BAMBOO.pd_agent_converse(thread_id="1001", chain_id=run1.id, mode="deep")
while not q.empty(): q.get()
run2 = BAMBOO.notebook.runs[str(BAMBOO.chain_id)]
check("follow-up: parent is run1, the warm kernel was reused, cells number along the path (3)",
      run2.parent == run1.id and run2.cells()[0].cell_no == 3 and "reusing d from before: " in run2.cells()[0].stdout, [c.cell_no for c in run2.cells()])

# a branch from run1 (not the tip): a fresh kernel rehydrated from run1's cells
state.update(i=0, script=FOLLOW); BAMBOO.output_manager.add_user_input("Branch question")
BAMBOO.pd_agent_converse(thread_id="1001", chain_id=run1.id, mode="deep")
while not q.empty(): q.get()
run3 = BAMBOO.notebook.runs[str(BAMBOO.chain_id)]
check("branch: parent is run1, rehydrated from its path (d exists), numbered 3 again on its own branch, sibling unseen",
      run3.parent == run1.id and run3.cells() and run3.cells()[0].cell_no == 3 and "reusing d from before: " in run3.cells()[0].stdout
      and run2.id not in [r.id for r in BAMBOO.notebook.path(run3.id)], (run3.status, [c.cell_no for c in run3.cells()]))
check("the workflow map has three nodes with the right parents",
      sorted((n["id"], n["parent"]) for n in BAMBOO.notebook.tree()) == sorted([(run1.id, None), (run2.id, run1.id), (run3.id, run1.id)]))

# a prose follow-up (no cells): no replay, no Code/Plots/Results tabs re-shown from the parent
PROSE = ["###NOTE###\n" + NOTE + "\n###ACTION###\nREPORT\nFibonacci was a medieval Italian mathematician. No numbers here.\n"]
state.update(i=0, script=PROSE); BAMBOO.output_manager.add_user_input("Who was Fibonacci?")
BAMBOO.pd_agent_converse(thread_id="1001", chain_id=int(run3.id), mode="deep")
events3 = []
while not q.empty(): events3.append(json.loads(q.get()))
run4 = BAMBOO.notebook.runs[str(BAMBOO.chain_id)]
t3 = [e.get("type") for e in events3 if e.get("type")]
check("a prose follow-up replays nothing and re-shows none of the parent's Code/Plots/Results",
      run4.cells() == [] and run4.replay_status == "" and "code" not in t3 and "code_exec_results" not in t3 and "answer" in t3, t3)
idev = next(e for e in events3 if e.get("type") == "id")
check("the id event's parent carries the browser's own value and type (the map draws edges by strict equality)",
      idev.get("parent_chain_id") == int(run3.id) and isinstance(idev.get("parent_chain_id"), int), idev)
_h3 = next((e["report_head"] for e in events3 if "report_head" in e), {})
check("a follow-up's head carries the question as the analyst understood it, not the typed fragment and not the thread's earlier questions (2026-10-17, Palo: the report is the chain's result, not the trajectory)",
      _h3.get("question") == "q" and "lineage" not in _h3 and _h3.get("replay") == "" and _h3.get("cells") == 0, _h3)
check("modes: a run asked for as deep runs under the deep budget",
      BAMBOO._last_budget.turns == BAMBOO.turns_deep)
# a run asked for without a mode, or with a word that is none of the three, is a quick one (0347: until then two older
# switches chose - the instance's planning, the call's auto_explore - which the page had stopped setting)
_no_mode = []
for _m in (None, "thorough"):
    state.update(i=0, script=PROSE); BAMBOO.output_manager.add_user_input("q"); BAMBOO.pd_agent_converse(thread_id="1001", chain_id=None, mode=_m, max_investigations=5)
    while not q.empty(): q.get()
    _no_mode.append((BAMBOO._last_budget.turns, BAMBOO._last_budget.searches, BAMBOO.notebook.runs[str(BAMBOO.chain_id)].mode))
check("...a run without a mode, or with a word that is no mode, is a quick one: the tier's quick turns and its two web searches, the depth dial unread, and the "
      "run's record says Quick", _no_mode == [(BAMBOO.turns_quick, 2, "Quick")] * 2 and BAMBOO.turns_quick != BAMBOO.turns_deep, _no_mode)
# the brain's menu: each mode sets its budget
for m_, want, searches_ in (("quick", BAMBOO.turns_quick, 2), ("deep", BAMBOO.turns_deep, 4), ("adaptive", 40, 6)):
    state.update(i=0, script=PROSE); BAMBOO.output_manager.add_user_input("q")
    BAMBOO.pd_agent_converse(thread_id="1001", chain_id=None, mode=m_, max_investigations=5)
    while not q.empty(): q.get()
    check(f"mode={m_} sent by the brain's menu sets the budget - its turns, and its web searches (0341: Quick 2, Deep 4, Adaptive 6); adaptive with a depth of 5 = "
          f"40 turns with self-review", BAMBOO._last_budget.turns == want and BAMBOO._last_budget.searches == searches_
          and (m_ != "adaptive" or BAMBOO._last_budget.review_every == 8), BAMBOO._last_budget)
check("the cards carry the seat name the log entries use",
      all(e["seat"] == "Investigator" for e in events if e.get("type") == "pane_turn_start"))

# the data changed between a chain and its follow-up (2026-10-12): the warm kernel is not continued - the earlier chain's
# cells ran on data that is no longer loaded - and the follow-up starts in a fresh kernel on the data loaded now; the ledger
# keeps the earlier chain as context, marked as on other data; the replay and a routine are made from the follow-up's own cells
state.update(i=0, script=SCRIPT); BAMBOO.output_manager.add_user_input("Is B higher than A?")
BAMBOO.pd_agent_converse(thread_id="1001", chain_id=None)
while not q.empty(): q.get()
run_a = BAMBOO.notebook.runs[str(BAMBOO.chain_id)]
df2 = pd.DataFrame({"arm": np.tile(["A", "B"], 60), "x": np.random.default_rng(3).normal(size=120), "site": np.repeat(["n", "s"], 60)})
BAMBOO.df, BAMBOO.df_id = df2, "d2"                      # as a loader route does: the frame replaced, the kernel left as it was
OTHER = ["###NOTE###\n" + NOTE + "\n###ACTION###\nCELL\n```python\nz = 1\nprint('d defined:', 'd' in globals(), '| columns:', list(df.columns), '| rows:', len(df))\n```",
         "###NOTE###\n" + NOTE + "\n###ACTION###\nREPORT\n## Answer\nThe frame has 120 rows [cell 3].\n"]
ncalls = len(state["calls"])
state.update(i=0, script=OTHER); BAMBOO.output_manager.add_user_input("And on this data?")
BAMBOO.pd_agent_converse(thread_id="1001", chain_id=run_a.id)
while not q.empty(): q.get()
run_b = BAMBOO.notebook.runs[str(BAMBOO.chain_id)]
_prompt_b = state["calls"][ncalls][1]
check("a follow-up after the data changed: parent kept, a fresh kernel (the earlier chain's names are not there, df is the frame loaded now), the run's data is the new frame, the cell numbered along the path",
      run_b.parent == run_a.id and "d defined: False" in run_b.cells()[0].stdout and "'site'" in run_b.cells()[0].stdout and "rows: 120" in run_b.cells()[0].stdout
      and run_b.data.get("df_id") == "d2" and run_b.cells()[0].cell_no == 3, (run_b.cells()[0].stdout[:120], run_b.data.get("df_id"), [c.cell_no for c in run_b.cells()]))
check("...its first prompt: the ledger keeps the earlier chain, marked as on other data with its cells named as not in the kernel, no names line; CELLS SO FAR starts empty",
      "[run 1] Q: Is B higher than A?" in _prompt_b and "On other data (" in _prompt_b and "its cells 1-2 are not in the kernel (SHOW n re-opens one from the record)" in _prompt_b
      and "Names left in the kernel" not in _prompt_b and "CELLS SO FAR:\n(no cells yet)" in _prompt_b, _prompt_b[:600])
check("...its replay re-runs its own cell only, and reproduces", run_b.replay_status == "reproduced" and "groupby('arm')" not in run_b.replay_script and "z = 1" in run_b.replay_script, (run_b.replay_status, run_b.report[-200:]))
# a routine from the follow-up: the method is its own cell; the proposal says what it continues
FakeModels.config["agent_configs"].append({"agent": "Promoter", "details": {"model": "fake/model", "provider": "fake", "reasoning_effort": "medium", "max_tokens": 32000}})
while not q.empty(): q.get()
prop_b = BAMBOO.propose_routine("1001", run_b.id, billing_chain_id="9008")
check("Save as routine on the follow-up: the script is its own cell (the earlier chain's cells, on other data, are not in it); a note says what the chain continues",
      prop_b["cells"] == 1 and "groupby('arm')" not in prop_b["cells_chain"] and "z = 1" in prop_b["cells_chain"] and prop_b["data_state"] == "same"
      and any("continues 1 earlier chain of the thread that ran on other data (cells 1-2): the method is this chain's own cell 3" in n for n in prop_b["notes"]), (prop_b["cells"], prop_b["notes"]))
made_b = BAMBOO.create_routine(prop_b["proposal_id"], {"name": "On the new frame", "purpose": ""}, routine_id=None)
made_b["run_zero"] = dict(made_b["run_zero"], **_settled(made_b["routine"]["id"]))
check("...created: run zero on the data loaded now runs the one cell and the routine's data is the new frame",
      made_b["run_zero"]["verified"] and made_b["routine"]["current_version"] == 1 and made_b["run_zero"]["data"]["df_id"] == "d2", made_b["run_zero"])
st.delete(made_b["routine"]["id"])
FakeModels.config["agent_configs"] = [a_ for a_ in FakeModels.config["agent_configs"] if a_["agent"] != "Promoter"]
# a second follow-up on the same (new) data continues the warm kernel as always: the follow-up's own names are there
SAME = ["###NOTE###\n" + NOTE + "\n###ACTION###\nCELL\n```python\nprint('z from before:', z)\n```",
        "###NOTE###\n" + NOTE + "\n###ACTION###\nREPORT\n## Answer\nStill here [cell 4].\n"]
ncalls = len(state["calls"])
state.update(i=0, script=SAME); BAMBOO.output_manager.add_user_input("And again?")
BAMBOO.pd_agent_converse(thread_id="1001", chain_id=run_b.id)
while not q.empty(): q.get()
run_c = BAMBOO.notebook.runs[str(BAMBOO.chain_id)]
_prompt_c = state["calls"][ncalls][1]
check("a follow-up on the same data: the warm kernel continues (z is there); the ledger marks the chain before the change as on other data and gives the one after it its names line",
      "z from before: 1" in run_c.cells()[0].stdout and run_c.cells()[0].cell_no == 4 and "On other data (" in _prompt_c.split("[run 2]")[0]
      and "Names left in the kernel" in _prompt_c.split("[run 2]")[1] and "[cell 3]" in _prompt_c, (run_c.cells()[0].stdout, _prompt_c[:500]))
# the same data under a new frame id (2026-10-12): a favourite continued in a new session, the file uploaded again - the same name,
# rows and columns - is the same data: the earlier chain's cells are rehydrated in a fresh kernel (the warm one holds another
# frame), the ledger is as for any follow-up, the replay and a routine take the whole path, and run zero is verified
BAMBOO.df, BAMBOO.df_id = df, "d1-again"
ncalls = len(state["calls"])
state.update(i=0, script=FOLLOW); BAMBOO.output_manager.add_user_input("And again, in a new session?")
BAMBOO.pd_agent_converse(thread_id="1001", chain_id=run_a.id)
while not q.empty(): q.get()
run_d = BAMBOO.notebook.runs[str(BAMBOO.chain_id)]
_prompt_d = state["calls"][ncalls][1]
check("a follow-up on the same file uploaded again (a new frame id): rehydrated from the earlier chain's cells (d is there), its record the new id, numbered 3; the ledger plain, with the names line; the replay re-runs the whole path",
      run_d.parent == run_a.id and "reusing d from before: " in run_d.cells()[0].stdout and run_d.data.get("df_id") == "d1-again" and run_d.cells()[0].cell_no == 3
      and "On other data" not in _prompt_d and "Names left in the kernel" in _prompt_d and run_d.replay_status == "reproduced" and "groupby('arm')" in run_d.replay_script and "(3 cells," in run_d.report,
      (run_d.cells()[0].stdout[:80], run_d.data.get("df_id"), _prompt_d[:300], run_d.report[-160:]))
FakeModels.config["agent_configs"].append({"agent": "Promoter", "details": {"model": "fake/model", "provider": "fake", "reasoning_effort": "medium", "max_tokens": 32000}})
while not q.empty(): q.get()
prop_d = BAMBOO.propose_routine("1001", run_d.id, billing_chain_id="9009")
made_d = BAMBOO.create_routine(prop_d["proposal_id"], {"name": "On the same frame again", "purpose": ""}, routine_id=None)
made_d["run_zero"] = dict(made_d["run_zero"], **_settled(made_d["routine"]["id"]))
check("Save as routine on it: the chain's data counts as loaded (the same data under a new id) - the script is the whole path, run zero verified",
      prop_d["data_state"] == "same" and prop_d["cells"] == 3 and made_d["run_zero"]["verified"] and made_d["run_zero"]["status"] == "reproduced", (prop_d["data_state"], prop_d["cells"], made_d["run_zero"]))
st.delete(made_d["routine"]["id"])
FakeModels.config["agent_configs"] = [a_ for a_ in FakeModels.config["agent_configs"] if a_["agent"] != "Promoter"]
BAMBOO.df, BAMBOO.df_id = df, "d1"
