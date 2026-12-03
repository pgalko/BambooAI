# ---- the Reviewer seat (2026-09-10): a self-review turn runs on it when the config has one, else on the analyst seat
for d in (("storage", "u1", "threads"), ("logs", "u1")):                          # an earlier check removed the working folder
    os.makedirs(os.path.join(work, *d), exist_ok=True)
os.chdir(work)                                                                     # the cwd still pointed at the removed one
check("review seat: without a Reviewer in the config a review turn runs on the analyst seat", BAMBOO._review_seat() == BAMBOO._seat(), BAMBOO._review_seat())
FakeModels.config["agent_configs"].append({"agent": "Reviewer", "details": {"model": "fake/strong", "provider": "fake", "reasoning_effort": "high"}})
_get_model_name = FakeModels.get_model_name
FakeModels.get_model_name = lambda self, agent: ("fake/strong", "fake") if agent == "Reviewer" else ("fake/model", "fake")
BAMBOO.review_every = 2
cell = lambda n: "###NOTE###\n" + NOTE + "\n###ACTION###\nCELL\n```python\nprint(%d)\n```" % n
state.update(i=0, calls=[], script=[cell(1), cell(2), cell(3), cell(4), "###NOTE###\n" + NOTE + "\n###ACTION###\nREPORT\n## Answer\nDone [cell 1].\n"])
BAMBOO.output_manager.add_user_input("review me")
BAMBOO.pd_agent_converse(thread_id="1001", chain_id=None, mode="adaptive")
agents = [a for a, u in state["calls"]]
check("review seat: in Adaptive with analyst_review_every=2 a review runs on the Reviewer after turns 2 and 4, and none after the report (2026-11-28); the turns, the figures step's call and "
      "the steps in plain words on the analyst seat",
      agents == ["Investigator", "Investigator", "Reviewer", "Investigator", "Investigator", "Reviewer", "Investigator", "Investigator", "Investigator"], agents)
check("review seat: the reviewer is sent its own prompt, never the analyst's contract",
      all(u.startswith("QUESTION:") for a, u in state["calls"] if a == "Reviewer"), [u[:40] for a, u in state["calls"] if a == "Reviewer"])
q = BAMBOO.output_manager.output_queue; ev = []
while not q.empty(): ev.append(json.loads(q.get()))
starts = [(e.get("turn"), e.get("seat"), e.get("model"), e.get("review")) for e in ev if e.get("type") == "pane_turn_start"]
check("review seat: the pane's Review cards carry 'Reviewer' and its model; the turns carry the analyst seat",
      [x[1:] for x in starts if x[0] == "review"] == [("Reviewer", "fake/strong", True)] * 2
      and all(x[1:3] == ("Investigator", "fake/model") and not x[3] for x in starts if isinstance(x[0], int)), starts)
BAMBOO.review_every = 0
state.update(i=0, calls=[], script=[cell(1), cell(2), "###NOTE###\n" + NOTE + "\n###ACTION###\nREPORT\n## Answer\nDone [cell 1].\n"])
BAMBOO.output_manager.add_user_input("no review"); BAMBOO.pd_agent_converse(thread_id="1001", chain_id=None, mode="adaptive")
_ag = [a for a, u in state["calls"]]
check("review seat: analyst_review_every=0 - no reviewer call at all (2026-10-05); the figures step's call after the report, then the steps in plain words, and no rewrite's",
      _ag == ["Investigator", "Investigator", "Investigator", "Investigator", "Investigator"] and not any(u.startswith("Rewrite") for a, u in state["calls"]), _ag)
_plain0 = BAMBOO.simplify("1001", BAMBOO.chain_id)
check("rewrite seat: without a Rewriter in the config the plain version, when asked for, is written on the analyst seat - and its card says so",
      [a for a, u in state["calls"] if u.startswith("Rewrite")] == ["Investigator"] and (_plain0["card"]["seat"], _plain0["card"]["model"]) == ("Investigator", "fake/model"), [(a, u[:20]) for a, u in state["calls"]])
# with a Rewriter seat (2026-09-11): the rewrite runs on it - and the call that puts a run's steps into plain words (0367) - and nothing else
FakeModels.config["agent_configs"].append({"agent": "Rewriter", "details": {"model": "fake/flash", "provider": "fake", "reasoning_effort": "low"}})
FakeModels.get_model_name = lambda self, agent: ("fake/strong", "fake") if agent == "Reviewer" else (("fake/flash", "fake") if agent == "Rewriter" else ("fake/model", "fake"))
state.update(i=0, calls=[], script=[cell(1), "###NOTE###\n" + NOTE + "\n###ACTION###\nREPORT\n## Answer\nDone [cell 1].\n"])
BAMBOO.output_manager.add_user_input("rewrite me"); BAMBOO.pd_agent_converse(thread_id="1001", chain_id=None, mode="deep")
_ran_rw = [(a, u.startswith("Rewrite")) for a, u in state["calls"]]
q = BAMBOO.output_manager.output_queue
while not q.empty(): q.get()
_plain1 = BAMBOO.simplify("1001", BAMBOO.chain_id)
agents = [(a, u.startswith("Rewrite")) for a, u in state["calls"]]
check("rewrite seat: the analysis turns and the figures step run on the analyst seat and no call of the run is a rewrite's - its last, the steps in plain words, is on the Rewriter; "
      "the plain version, when asked for, is one more call there",
      _ran_rw == [("Investigator", False)] * 3 + [("Rewriter", False)] and agents == _ran_rw + [("Rewriter", True)]
      and state["calls"][3][1].startswith("QUESTION:\nrewrite me\n\nSTEPS:\n\n=== cell 1 ==="), agents)
check("rewrite seat: the card of that call, as the page is given it, carries 'Rewriter' and its model, what the call took and cost, and the analysis' chain; the pane is sent no event for it",
      (_plain1["card"]["seat"], _plain1["card"]["model"], _plain1["card"]["chain_id"]) == ("Rewriter", "fake/flash", BAMBOO.chain_id) and _plain1["card"]["cost"] > 0
      and 0 <= _plain1["card"]["elapsed"] < 5 and set(_plain1["card"]) == {"seat", "model", "elapsed", "cost", "chain_id"} and q.empty(), _plain1["card"])
# the Figures seat (2026-10-11): the figures request runs on it when the config carries one, on the analyst seat otherwise (above)
FakeModels.config["agent_configs"].append({"agent": "Figures", "details": {"model": "fake/quick", "provider": "fake", "reasoning_effort": "low"}})
FakeModels.get_model_name = lambda self, agent: ("fake/strong", "fake") if agent == "Reviewer" else (("fake/flash", "fake") if agent == "Rewriter" else (("fake/quick", "fake") if agent == "Figures" else ("fake/model", "fake")))
state.update(i=0, calls=[], script=[cell(1), "###NOTE###\n" + NOTE + "\n###ACTION###\nREPORT\n## Answer\nDone [cell 1].\n"])
BAMBOO.output_manager.add_user_input("figures seat"); BAMBOO.pd_agent_converse(thread_id="1001", chain_id=None, mode="deep")
agents = [a for a, u in state["calls"]]
q = BAMBOO.output_manager.output_queue; ev = []
while not q.empty(): ev.append(json.loads(q.get()))
fg = [(e.get("seat"), e.get("model")) for e in ev if e.get("type") == "pane_turn_start" and e.get("turn") == "figures"]
check("figures seat: with a Figures seat in the config the figures request runs on it - the call and the pane's Figures card carry 'Figures' and its model; the turns stay on the analyst seat",
      agents == ["Investigator", "Investigator", "Figures", "Rewriter"] and fg == [("Figures", "fake/quick")], (agents, fg))
check("the steps in plain words, with a Rewriter in the config: the pane's card carries 'Rewriter' and its model",
      [(e.get("seat"), e.get("model"), e.get("quiet")) for e in ev if e.get("type") == "pane_turn_start" and e.get("turn") == "plain"] == [("Rewriter", "fake/flash", True)],
      [e for e in ev if e.get("turn") == "plain"])
# the person stops while that last call is under way: the report is written and replayed, and the run ends as answered - without the lines
state.update(i=0, calls=[], plain=B.ExecutionInterrupted("stopped by the user"), script=[cell(1), "###NOTE###\n" + NOTE + "\n###ACTION###\nREPORT\n## Answer\nDone [cell 1].\n"])
BAMBOO.output_manager.add_user_input("stopped at the last call"); BAMBOO.pd_agent_converse(thread_id="1001", chain_id=None, mode="deep")
state.pop("plain")
q = BAMBOO.output_manager.output_queue; ev = []
while not q.empty(): ev.append(json.loads(q.get()))
_stopped = BAMBOO.notebook.runs[str(BAMBOO.chain_id)]
check("the steps in plain words, stopped: a stop during that call is no stop of the run - it is answered, with its report on the page and its replay; it has no lines and no turn for "
      "the call, the card is closed saying they were not written, and the page is not told the run was stopped",
      _stopped.status == "answered" and _stopped.replay_status == "reproduced" and _stopped.plain == {} and not any(t.kind == "plain" for t in _stopped.turns)
      and any(e.get("type") == "answer" for e in ev) and [e.get("peek") for e in ev if e.get("type") == "pane_turn_end" and e.get("turn") == "plain"] == ["not written"]
      and [e.get("status") for e in ev if e.get("type") == "pane_run_end"] == ["answered"] and "Stopped." not in json.dumps(ev)
      and [a for a, u in state["calls"]] == ["Investigator", "Investigator", "Figures"], (_stopped.status, _stopped.plain, [e for e in ev if e.get("turn") == "plain"]))
FakeModels.config["agent_configs"].pop(); FakeModels.config["agent_configs"].pop(); FakeModels.config["agent_configs"].pop(); FakeModels.get_model_name = _get_model_name; BAMBOO.review_every = 8
