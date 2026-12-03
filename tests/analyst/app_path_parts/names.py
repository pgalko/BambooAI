
# ---- the names of 2.9 (0328): the Pathfinder was the Architect, and what was written under that name is still read
import agent_instructions_routes as _AIR
_seats0, _named = list(FakeModels.config["agent_configs"]), []
for _names in (("Pathfinder",), ("Architect",), ("Architect", "Pathfinder"), ()):
    FakeModels.config["agent_configs"] = _seats0 + [{"agent": a_, "details": {"model": "fake/model", "provider": "fake", "reasoning_effort": "medium"}} for a_ in _names]
    _named.append(BAMBOO._architect_seat())
FakeModels.config["agent_configs"] = _seats0
_cwd0 = os.getcwd(); os.chdir(tempfile.mkdtemp())
os.makedirs(os.path.join("logs", "u1"))
_logged = lambda agent, said: {"chain_id": 7001, "agent": agent, "messages": [{"role": "system", "content": "frame the question"}, {"role": "user", "content": said}]}
json.dump([_logged("Architect", "its first reply, before 2.9"), _logged("Analyst", "a turn"), _logged("Pathfinder", "its second reply")], open(os.path.join("logs", "u1", "bambooai_run_log.json"), "w"))
_ai = Flask("ai"); _ai.register_blueprint(_AIR.agent_instructions_bp); _aic = _ai.test_client()
_asked = lambda agent, call: (lambda j: (j.get("user"), j.get("call"), j.get("calls")))(_aic.get(f"/api/agent-instructions/7001/{agent}?call={call}").get_json())
_prompts = [_asked("Pathfinder", 1), _asked("Pathfinder", 2), _asked("Architect", 2), _asked("Analyst", 1)]
os.chdir(_cwd0)
check("the Pathfinder's name (0328; the Architect until 2.9). Its seat: 'Pathfinder' where the configuration has one; 'Architect' where a configuration written before has that - "
      "the newer name first where it has both -; else the analyst's. Its prompts in the run log: the calls it made before stand there under the old name, and a card asks for the "
      "nth of the two names taken together, whichever name the card carries - a card kept from before asks under the old one; another seat's calls are counted by its own name",
      _named == ["Pathfinder", "Architect", "Pathfinder", BAMBOO._seat()]
      and _prompts == [("its first reply, before 2.9", 1, 2), ("its second reply", 2, 2), ("its second reply", 2, 2), ("a turn", 1, 1)], (_named, _prompts))
