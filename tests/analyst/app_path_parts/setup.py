
work = tempfile.mkdtemp(); os.chdir(work)          # storage/ lands here
from bambooai import bambooai as B

# a scripted model layer standing in for ModelManager.llm_stream / llm_call
NOTE = "- Question as understood: q\n- Best estimate so far: none yet\n- Held fixed: -\n- Open doubts: -\n- Plan: p\n- Names: df"
SCRIPT = ["###NOTE###\n" + NOTE + "\n###ACTION###\nCELL\n```python\nm = df.groupby('arm')['x'].mean().round(3)\nprint('means', m.to_dict())\n```",
          "###NOTE###\n" + NOTE + "\n###ACTION###\nCELL\n```python\nd = round(m['B'] - m['A'], 3)\nprint('diff', d)\n```",
          "###NOTE###\n" + NOTE + "\n###ACTION###\nREPORT\n# B exceeds A\n\n## Answer\nB exceeds A by DIFF units [cell 2]; means in [cell 1].\n"]
FOLLOW = ["###NOTE###\n" + NOTE + "\n###ACTION###\nCELL\n```python\nprint('reusing d from before:', d)\n```",
          "###NOTE###\n" + NOTE + "\n###ACTION###\nREPORT\n## Answer\nStill DIFF [cell 3].\n"]
state = {"i": 0, "script": SCRIPT, "calls": []}
class FakeModels:
    config = {"agent_configs": [{"agent": "Investigator", "details": {"model": "fake/model", "provider": "fake", "reasoning_effort": "low"}}], "model_properties": {}}
    def __init__(self, *a, **k): pass
    multimodal = "false"
    def get_model_properties(self): return {"fake/model": {"capability": "reasoning", "multimodal": FakeModels.multimodal, "prompt_tokens": 0.001, "completion_tokens": 0.002}}
    def get_model_name(self, agent): return ("fake/model", "fake")
    def llm_stream(self, prompts, lacm, om, messages, agent=None, chain_id=None, reasoning_models=None, **kw):
        raw = messages[-1]["content"]
        user = raw if isinstance(raw, str) else "\n".join(str(p.get("text") or "") for p in raw if isinstance(p, dict) and p.get("type") == "text")
        if messages[0]["content"].startswith("You are given a task as an analyst will be given it") and state.get("cold") and isinstance(state["cold"][0], Exception):
            raise state["cold"].pop(0)                  # the provider fails: the model layer logs a call that came back, so nothing is logged or counted
        if messages[0]["content"].startswith("You explain") and state.get("explain") and isinstance(state["explain"][0], Exception):
            raise state["explain"].pop(0)               # ... and so for an explanation
        if messages[0]["content"].startswith(("You mark the chains", "You plan a synthesis", "You write one section", "You write the opening", "You answer a question about a synthesis")) and state.get("synthesis") and isinstance(state["synthesis"][0], Exception):
            raise state["synthesis"].pop(0)             # ... and for a step of a synthesis
        if user.startswith("Rewrite the technical report") and state.get("rewrite") and isinstance(state["rewrite"][0], Exception):
            raise state["rewrite"].pop(0)               # ... and for a report's plain version
        if messages[0]["content"].startswith("You put the steps of a finished data analysis into plain words") and isinstance(state.get("plain"), Exception):
            raise state["plain"]                        # ... and for a run's steps in plain words: the person stopped the call
        state["calls"].append((agent, user))
        state.setdefault("images", []).append(bool(isinstance(raw, list) and any(isinstance(p, dict) and p.get("type") == "image_url" and str(p["image_url"].get("url", "")).startswith("data:image/png;base64,") for p in raw)))
        lacm.write_to_log(kw.get("label") or agent, chain_id, "2026-09-05 12:00:00", "fake/model", messages, "reply", 100, 50, 150, 1.0, 50.0)
        if messages[0]["content"].startswith("You are the Pathfinder"):
            state.setdefault("architect_seen", []).append((agent, kw, messages[0]["content"], user))
            from bambooai.models import prompt_cache
            prompt_cache.reset()
            return state["architect"].pop(0) if state.get("architect") else '{"say": "The brief is ready: start the analysis, or change a line."}'
        if messages[0]["content"].startswith("You propose the questions to analyse next"):
            state.setdefault("next_seen", []).append((agent, kw, chain_id, messages[0]["content"], user))
            from bambooai.models import prompt_cache
            prompt_cache.reset()
            return state["next"].pop(0)
        if messages[0]["content"].startswith("You explain"):
            state.setdefault("explain_seen", []).append((agent, kw, chain_id, messages[0]["content"], user))
            from bambooai.models import prompt_cache
            prompt_cache.reset()
            return state["explain"].pop(0)
        if messages[0]["content"].startswith(("You mark the chains", "You plan a synthesis", "You write one section", "You write the opening", "You answer a question about a synthesis")):
            state.setdefault("synthesis_seen", []).append((agent, kw, chain_id, messages[0]["content"], user))
            from bambooai.models import prompt_cache
            prompt_cache.reset()
            return state["synthesis"].pop(0)
        if messages[0]["content"].startswith(("You look things up in a person's saved analyses", "You read saved analyses for another model")):
            state.setdefault("memory_seen", []).append((agent, kw.get("label"), chain_id, messages[0]["content"], user))
            state.setdefault("memory_effort", []).append(kw.get("reasoning_effort"))
            from bambooai.models import prompt_cache
            prompt_cache.reset()
            return state["memory"].pop(0)
        if messages[0]["content"].startswith("You are given a task as an analyst will be given it"):
            state.setdefault("cold_seen", []).append((agent, kw, chain_id, user))
            from bambooai.models import prompt_cache
            prompt_cache.reset()
            return state["cold"].pop(0) if state.get("cold") else '{"cannot_place": []}'
        if messages[0]["content"].startswith("You draw a draft of the figures"):
            state.setdefault("draft_seen", []).append((agent, kw, chain_id, user))
            from bambooai.models import prompt_cache
            prompt_cache.reset()
            return state["draft"].pop(0) if state.get("draft") else ""
        if user.startswith("Rewrite the technical report"):
            state.setdefault("rewrite_seen", []).append((agent, kw, chain_id, messages[0]["content"], user))
            return state["rewrite"].pop(0) if state.get("rewrite") else "Plain: B is higher by DIFF."
        if messages[0]["content"].startswith("You are drawing the figures"):
            fs = state.get("figures")
            return fs.pop(0) if isinstance(fs, list) and fs else (fs if isinstance(fs, str) and fs else "NONE")
        if messages[0]["content"].startswith("You put the steps of a finished data analysis into plain words"):
            # a run's steps in plain words (0367): two lines for every step the prompt names
            state.setdefault("plain_seen", []).append((agent, chain_id, user))
            return "".join(f"=== {name} ===\nDID: Did what the step was for.\nSHOWED: It showed what it printed.\n" for name in re.findall(r"^=== ((?:cell|turn) \d+) ===$", user, re.M))
        if messages[0]["content"].startswith("You are preparing an analysis so that it can be run again"):
            state["brief"] = messages[0]["content"]             # which of the promoter's briefs the call carried
            from bambooai.models import prompt_cache
            prompt_cache.reset()
            cut = (state.get("cut") or [])
            if cut:                                     # the reply cut at the seat's token limit (the adapters record it per request)
                prompt_cache.record_meta(truncated=True); return cut.pop(0)
            return state.get("promoter") or '{"name": "B against A", "inputs": [{"key": "arm_b", "label": "The arm compared", "type": "choice", "default": "B", "origin": "the analysis compared B", "column": "arm"}], "edits": [{"cell": 2, "find": "m[\'B\']", "replace": "m[INPUTS[\'arm_b\']]"}], "kept": ["A stays the baseline"]}'
        if messages[0]["content"].startswith("You are the reviewer"):
            return ("###REVIEW###\n- The question requires: B against A.\n- Established: the difference [cell 1].\n"
                    "- Most consequential problem: no interval.\n- Verdict: TEST bootstrap the difference")
        i = min(state["i"], len(state["script"]) - 1); state["i"] += 1
        text = state["script"][i]
        if "DIFF" in text:
            nb = BAMBOO.notebook; run = nb.runs[str(BAMBOO.chain_id)]
            cells = nb.path_cells(run.id); out = next((c.stdout for c in cells if "diff" in (c.stdout or "")), "diff 0")
            text = text.replace("DIFF", out.split("diff")[1].split()[0])
        return text
    def llm_call(self, *a, **k): return "NO_CARD"
B.ModelManager = FakeModels

df = pd.DataFrame({"arm": np.tile(["A", "B"], 100), "x": np.random.default_rng(1).normal(size=200)}); df.loc[df.arm == "B", "x"] += 0.5
BAMBOO = B.BambooAI(df=df, df_id="d1", user_id="u1")
check("the instance builds with no seats", BAMBOO._seat() == "Investigator" and BAMBOO.store is not None)
