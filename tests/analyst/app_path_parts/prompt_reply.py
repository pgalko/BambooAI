
# ---- what a seat wrote back (0422, docs/TOKEN_VIEW_DESIGN.md): the prompt dialog's route gives the reply of the call
import agent_instructions_routes as _PR
_cwd2 = os.getcwd(); os.chdir(tempfile.mkdtemp())
os.makedirs(os.path.join("logs", "u1"))
_wrote = "###STEP###\nA step\n###ACTION###\n```python\nfor a in b:\n    x = d[1:2, 3:4]\n```"
_made = lambda said, **more: {"chain_id": 7002, "agent": "Analyst", "messages": [{"role": "system", "content": "the contract"}, {"role": "user", "content": said}], **more}
json.dump([_made("turn 1", content=_wrote), _made("turn 2", content=None), _made("turn 3", content={"cells": [3], "note": "é"}), _made("turn 4"),
           {"chain_id": 7002, "agent": "Reviewer", "messages": [{"role": "user", "content": "review"}], "content": "CONTINUE"}],
          open(os.path.join("logs", "u1", "bambooai_run_log.json"), "w"))
_pr = Flask("prompt_reply"); _pr.register_blueprint(_PR.agent_instructions_bp); _prc = _pr.test_client()
_got = lambda agent, call: _prc.get(f"/api/agent-instructions/7002/{agent}?call={call}").get_json()
_calls = [_got("Analyst", n) for n in (1, 2, 3, 4)] + [_got("Reviewer", 1)]
os.chdir(_cwd2)
check("the prompt dialog's route gives what the seat wrote back beside what it received (0422): the reply of that very call as the run log holds it, word for word - "
      "marker lines, line ends and a cell's indentation; an empty text where the call has none, or the log has no such field; a reply that is not text as JSON; "
      "the prompt, the call's number and the count stand as they did, and another seat's call has its own reply",
      [c.get("reply") for c in _calls] == [_wrote, "", '{"cells": [3], "note": "é"}', "", "CONTINUE"]
      and [(c.get("user"), c.get("call"), c.get("calls")) for c in _calls] == [("turn 1", 1, 4), ("turn 2", 2, 4), ("turn 3", 3, 4), ("turn 4", 4, 4), ("review", 1, 1)]
      and all(c.get("system") == "the contract" for c in _calls[:4]), _calls)
