
# ---- what a seat wrote back (0422, docs/TOKEN_VIEW_DESIGN.md): the prompt dialog's route gives the reply of the call, and
# - where the token view kept them (0423) - the call's tokens
import agent_instructions_routes as _PR
from bambooai import token_view as _TV
_cwd2 = os.getcwd(); os.chdir(tempfile.mkdtemp())
os.makedirs(os.path.join("logs", "u1"))
_wrote = "###STEP###\nA step\n###ACTION###\n```python\nfor a in b:\n    x = d[1:2, 3:4]\n```"
_rows = [["t", 1, "A", -0.1, [["A", -0.1], ["B", -2.5]]], ["", 2, "</think>", -0.01, []], ["a", 3, "###", -0.05, [["###", -0.05]]],
         ["a", 4, "STEP", -1.2, [["STEP", -1.2], ["NOTE", -0.9]]]]
_mark = _TV.keep(os.path.join("logs", "u1"), 7002, "Analyst", {"tokens": _rows, "whole": True})
_made = lambda said, **more: {"chain_id": 7002, "agent": "Analyst", "messages": [{"role": "system", "content": "the contract"}, {"role": "user", "content": said}], **more}
json.dump([_made("turn 1", content=_wrote, token_view=_mark), _made("turn 2", content=None), _made("turn 3", content={"cells": [3], "note": "é"}), _made("turn 4"),
           {"chain_id": 7002, "agent": "Reviewer", "messages": [{"role": "user", "content": "review"}], "content": "CONTINUE", "token_view": "0123456789ab"}],
          open(os.path.join("logs", "u1", "bambooai_run_log.json"), "w"))
_pr = Flask("prompt_reply"); _pr.register_blueprint(_PR.agent_instructions_bp); _prc = _pr.test_client()
_got = lambda agent, call: _prc.get(f"/api/agent-instructions/7002/{agent}?call={call}").get_json()
_calls = [_got("Analyst", n) for n in (1, 2, 3, 4)] + [_got("Reviewer", 1)]
_switch_was = os.environ.pop(_TV.SWITCH, None)
_offers = [(_got("Analyst", 1).get("mark"), _got("Analyst", 1).get("branch"), _got("Analyst", 2).get("mark"), _got("Analyst", 2).get("branch"))]
os.environ[_TV.SWITCH] = "on"
_offers.append((_got("Analyst", 1).get("mark"), _got("Analyst", 1).get("branch"), _got("Analyst", 2).get("mark"), _got("Analyst", 2).get("branch")))
os.environ.pop(_TV.SWITCH, None)
if _switch_was is not None:
    os.environ[_TV.SWITCH] = _switch_was
os.chdir(_cwd2)
check("the prompt dialog's route gives what the seat wrote back beside what it received (0422): the reply of that very call as the run log holds it, word for word - "
      "marker lines, line ends and a cell's indentation; an empty text where the call has none, or the log has no such field; a reply that is not text as JSON; "
      "the prompt, the call's number and the count stand as they did, and another seat's call has its own reply",
      [c.get("reply") for c in _calls] == [_wrote, "", '{"cells": [3], "note": "é"}', "", "CONTINUE"]
      and [(c.get("user"), c.get("call"), c.get("calls")) for c in _calls] == [("turn 1", 1, 4), ("turn 2", 2, 4), ("turn 3", 3, 4), ("turn 4", 4, 4), ("review", 1, 1)]
      and all(c.get("system") == "the contract" for c in _calls[:4]), _calls)
check("... and what the page needs to go on from one of those tokens (0425): the mark of their line, and whether it may offer that - with the token view switched on, "
      "for a call whose tokens were kept, and for no other",
      _offers == [(_mark, False, None, False), (_mark, True, None, False)], _offers)
check("... and the call's tokens where the token view kept them (0423), found by the mark the run log's entry keeps: the thinking and the reply token by token, each with its "
      "share and the choices the model had; null for a call without a mark, and for a mark with no line",
      _calls[0].get("tokens") == {"thinking": [["A", 0.9048, [["A", 0.9048], ["B", 0.0821]]]],
                                  "reply": [["###", 0.9512, [["###", 0.9512]]], ["STEP", 0.3012, [["STEP", 0.3012], ["NOTE", 0.4066]]]], "whole": True}
      and [c.get("tokens", 0) for c in _calls[1:]] == [None] * 4, [c.get("tokens") for c in _calls])
