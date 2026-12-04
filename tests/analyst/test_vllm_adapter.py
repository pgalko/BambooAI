"""The vLLM adapter against a stand-in for the OpenAI client (the sandbox has no server and no
`openai` package). The stand-in yields the chunk shapes vLLM 0.30 streamed on 2026-10-02 -
delta.reasoning, delta.content, finish_reason, a final usage chunk with reasoning_tokens - and
records what it was asked.

    python3 tests/analyst/test_vllm_adapter.py
"""
import json
import os
import sys
import time
import types
from types import SimpleNamespace as NS

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path[:0] = [ROOT, HERE]
import _stubs  # noqa: E402,F401  (fakes only what is absent)

# tiktoken: two tokens per word
tk = types.ModuleType("tiktoken")


class _Enc:
    def encode(self, text):
        return [1] * (2 * len(str(text).split()))


tk.encoding_for_model = lambda name: _Enc()
sys.modules["tiktoken"] = tk

# httpx: a Timeout that remembers its fields
hx = types.ModuleType("httpx")


class _Timeout:
    def __init__(self, timeout=None, connect=None, read=None, write=None, pool=None):
        self.connect, self.read, self.write, self.pool = connect, read, write, pool


hx.Timeout = _Timeout
hx.TransportError = type("TransportError", (Exception,), {})
sys.modules["httpx"] = hx

# openai: the client surface the adapter uses, and the error classes it names
oa = types.ModuleType("openai")


class APIError(Exception):
    pass


class APIConnectionError(APIError):
    pass


class APITimeoutError(APIConnectionError):
    pass


class RateLimitError(APIError):
    pass


class InternalServerError(APIError):
    pass


class BadRequestError(APIError):
    pass


class NotFoundError(APIError):
    pass


class FakeClient:
    calls = []
    script = []
    last_init = None

    def __init__(self, **kw):
        FakeClient.last_init = kw
        self.chat = NS(completions=NS(create=self._create))

    def _create(self, **params):
        FakeClient.calls.append(params)
        if params.get("stream"):
            def gen():
                for c in FakeClient.script:
                    if isinstance(c, float):
                        time.sleep(c)
                    elif isinstance(c, Exception):
                        raise c
                    else:
                        yield c
            return gen()
        text = "".join(getattr(c.choices[0].delta, "content", "") or "" for c in FakeClient.script if hasattr(c, "choices") and c.choices)
        return NS(choices=[NS(message=NS(content=text))], usage=NS(prompt_tokens=10, completion_tokens=4, total_tokens=14))


oa.OpenAI = FakeClient
for cls in (APIError, APIConnectionError, APITimeoutError, RateLimitError, InternalServerError, BadRequestError, NotFoundError):
    setattr(oa, cls.__name__, cls)
sys.modules["openai"] = oa

from bambooai.models import vllm_models as vm  # noqa: E402
from bambooai.models import openrouter_models as om  # noqa: E402

results = []


def check(name, cond, detail=""):
    results.append((name, bool(cond)))
    print(("  ok   " if cond else "  FAIL ") + name + ("" if cond else f"  <- {str(detail)[:300]}"))


def chunk(content=None, reasoning=None, finish=None):
    delta = NS(content=content, reasoning=reasoning, tool_calls=None)
    return NS(choices=[NS(delta=delta, finish_reason=finish)], usage=None)


def usage_chunk(prompt, completion, reasoning):
    return NS(choices=[], usage=NS(prompt_tokens=prompt, completion_tokens=completion, total_tokens=prompt + completion,
                                   completion_tokens_details=NS(reasoning_tokens=reasoning)))


class Pane:
    def __init__(self):
        self.text, self.thought, self.system = [], [], []

    def print_wrapper(self, message, end="\n", flush=False, chain_id=None, thought=False):
        (self.thought if thought else self.text).append(message)

    def display_system_messages(self, m, chain_id=None):
        self.system.append(m)


class Prompts:
    pass


LAST = [None]


def stream(messages, effort="medium", props=None, script=None, reasoning_models=("qwen3.8-27b",), max_tokens=16000, model="qwen3.8-27b"):
    FakeClient.calls.clear(); FakeClient.script[:] = script or []
    vm.set_model_properties(props or {})
    pane = Pane(); LAST[0] = pane
    out = vm.llm_stream(Prompts(), None, pane, "c1", messages, model, 0, max_tokens, None, None, list(reasoning_models), effort, None, stop_event=None)
    return out, pane, FakeClient.calls[-1]


MSGS = [{"role": "system", "content": "contract " * 3000}, {"role": "user", "content": "question"}]   # ~6k tokens by the stand-in
SCRIPT = [chunk(content=""), chunk(reasoning="We need"), chunk(reasoning=" 391."), chunk(content="\n\n391", finish="stop"), usage_chunk(6100, 61, 55)]

# ---- the request
out, pane, req = stream(MSGS, "high", {"context_window": 65536, "reasoning_efforts": ["low", "medium", "high"]}, SCRIPT)
check("the stream asks for usage (stream_options.include_usage)", req.get("stream_options") == {"include_usage": True}, req.get("stream_options"))
check("reasoning_effort is sent by the model's own level name", req.get("reasoning_effort") == "high", req.get("reasoning_effort"))
check("the thinking goes to the pane's reasoning block, the answer to the content", "".join(pane.thought) == "We need 391." and out[0] == "\n\n391", (pane.thought, out[0]))
check("token counts come from the server's usage chunk (thinking included in completion)", out[2] == 6100 and out[3] == 61, out[2:4])
out, pane, req = stream(MSGS, "xhigh", {"reasoning_efforts": ["low", "medium", "high"]}, SCRIPT)
check("an alias the model lacks folds to its nearest level (xhigh -> high)", req.get("reasoning_effort") == "high", req.get("reasoning_effort"))
out, pane, req = stream(MSGS, "high", {"reasoning_efforts": ["low", "medium", "xhigh"]}, SCRIPT)
check("a seat at 'high' on Qwen3.8's levels (low/medium/xhigh) folds UP to xhigh, as Qwen documents", req.get("reasoning_effort") == "xhigh", req.get("reasoning_effort"))
out, pane, req = stream(MSGS, "none", {}, SCRIPT)
check("effort 'none' switches thinking off through chat_template_kwargs, and sends no reasoning_effort",
      req.get("extra_body") == {"chat_template_kwargs": {"enable_thinking": False}} and "reasoning_effort" not in req, req)
out, pane, req = stream(MSGS, "high", {}, SCRIPT, reasoning_models=())
check("a model the template does not mark as reasoning is sent no thinking control", "reasoning_effort" not in req and "extra_body" not in req, req.keys())
# the template's second model served by vLLM (2.9.0, the product owner's): what each seat's effort reaches the server as, from its own entry
TPL = json.load(open(os.path.join(ROOT, "web_app", "LLM_CONFIG_template.json"), encoding="utf-8"))["model_properties"]
INK, sent = TPL["inkling-2-mini"], {}
for e in ("none", "minimal", "low", "medium", "high", "xhigh", "max"):
    out, pane, req = stream(MSGS, e, INK, SCRIPT, reasoning_models=("inkling-2-mini",), model="inkling-2-mini")
    sent[e] = "off" if req.get("extra_body") == {"chat_template_kwargs": {"enable_thinking": False}} and "reasoning_effort" not in req else req.get("reasoning_effort")
check("inkling-2-mini, served by vLLM, as the template has it: a reasoning model of text with 65,536 tokens, free; each seat's effort reaches the server - none switches "
      "thinking off, high, which it does not list, goes as xhigh, the others by their own names. Every model's levels in the template are named once each",
      (INK["capability"], INK["multimodal"], INK["context_window"], INK["prompt_tokens"], INK["completion_tokens"]) == ("reasoning", "false", 65536, 0.0, 0.0) and req.get("model") == "inkling-2-mini"
      and sent == {"none": "off", "minimal": "minimal", "low": "low", "medium": "medium", "high": "xhigh", "xhigh": "xhigh", "max": "max"}
      and all(len(v.get("reasoning_efforts", [])) == len(set(v.get("reasoning_efforts", []))) for v in TPL.values()), (INK, sent))
# Qwen4-35B-A3B (0403, the product owner's): its levels are low, high - its default - and xhigh; it has no medium
Q4, sent4 = TPL["qwen4-35b-a3b"], {}
for e in ("none", "minimal", "low", "medium", "high", "xhigh", "max"):
    out, pane, req = stream(MSGS, e, Q4, SCRIPT, reasoning_models=("qwen4-35b-a3b",), model="qwen4-35b-a3b")
    sent4[e] = "off" if req.get("extra_body") == {"chat_template_kwargs": {"enable_thinking": False}} and "reasoning_effort" not in req else req.get("reasoning_effort")
check("qwen4-35b-a3b, served by vLLM, as the template has it (0403): a reasoning model of text with 65,536 tokens, free, its levels low, high and xhigh; each seat's effort reaches "
      "the server - none switches thinking off; medium, which it does not have, goes up to high, its default; minimal goes as low and max as xhigh. The same model from Ollama, "
      "qwen4, lists no level: there a seat's effort turns thinking on or off",
      (Q4["capability"], Q4["multimodal"], Q4["context_window"], Q4["prompt_tokens"], Q4["completion_tokens"], Q4["reasoning_efforts"]) == ("reasoning", "false", 65536, 0.0, 0.0, ["low", "high", "xhigh"])
      and req.get("model") == "qwen4-35b-a3b" and sent4 == {"none": "off", "minimal": "low", "low": "low", "medium": "high", "high": "high", "xhigh": "xhigh", "max": "xhigh"}
      and TPL["qwen4"] == {"capability": "reasoning", "multimodal": "false", "templ_formating": "text", "prompt_tokens": 0.0, "completion_tokens": 0.0, "context_window": 65536}, (Q4, sent4, TPL.get("qwen4")))

# ---- no usage chunk (an older server): the estimate stands
out, pane, req = stream(MSGS, "high", {}, [chunk(content="x y z", finish="stop")])
check("without a usage chunk the counts fall back to the estimate", out[2] > 5000 and out[3] == 6, out[2:4])

# ---- the pre-flight
out, pane, req = stream(MSGS, "high", {"context_window": 8000}, SCRIPT, max_tokens=4000)
check("a prompt plus answer that cannot fit the declared context is warned about before sending, with the remedies",
      any("--max-model-len" in m for m in pane.system), pane.system)
out, pane, req = stream(MSGS, "high", {"context_window": 65536}, SCRIPT, max_tokens=4000)
check("one that fits is not", not pane.system, pane.system)

# ---- errors explained
for exc, needle in ((BadRequestError("This model's maximum context length is 65536 tokens. However, you requested 70000 tokens"), "--max-model-len"),
                    (NotFoundError("The model `qwen` does not exist."), "served-model-name")):
    try:
        stream(MSGS, "high", {}, [exc])
        check(f"{type(exc).__name__}: raised", False)
    except Exception:  # noqa: BLE001
        check(f"{type(exc).__name__}: the pane gets the explanation ({needle})", any(needle in m for m in LAST[0].system), LAST[0].system)
check("connection trouble is in TRANSPORT_ERRORS for the dispatcher's retry; a bad request is not",
      APIConnectionError in vm.TRANSPORT_ERRORS and RateLimitError in vm.TRANSPORT_ERRORS and BadRequestError not in vm.TRANSPORT_ERRORS, vm.TRANSPORT_ERRORS)

# ---- the client
os.environ.pop("REMOTE_VLLM", None); os.environ.pop("VLLM_API_KEY", None)
vm.init(); li = FakeClient.last_init
check("the default server is localhost:8000/v1 and the read timeout is unbounded", li["base_url"] == "http://localhost:8000/v1" and li["timeout"].read is None and li["max_retries"] == 0, li)
os.environ["REMOTE_VLLM"] = "192.168.1.201:8000"; os.environ["VLLM_API_KEY"] = "k-1"
vm.init(); li = FakeClient.last_init
check("a bare host:port gets http:// and /v1; VLLM_API_KEY is the key when set", li["base_url"] == "http://192.168.1.201:8000/v1" and li["api_key"] == "k-1", li)
os.environ.pop("REMOTE_VLLM"); os.environ.pop("VLLM_API_KEY")

# ---- the slow first token and the idle deadline (the OpenRouter guard, reused)
om.STREAM_IDLE_TIMEOUT = 1.0
t0 = time.time()
out, pane, req = stream(MSGS, "high", {}, [2.2, chunk(content="slow", finish="stop"), usage_chunk(10, 1, 0)])
check("a slow FIRST chunk is waited for beyond the idle deadline", out[0] == "slow" and time.time() - t0 >= 2.0, (out[0], time.time() - t0))
t0 = time.time()
out, pane, req = stream(MSGS, "high", {}, [chunk(content="first"), 3.0, chunk(content=" late", finish="stop")])
check("silence after output began ends the stream at the idle deadline with what was received", out[0] == "first" and time.time() - t0 < 2.8, (out[0], time.time() - t0))
om.STREAM_IDLE_TIMEOUT = 120.0

# ---- llm_call: thinking off, exact usage, seven values
FakeClient.calls.clear(); FakeClient.script[:] = [chunk(content='{"a": 1}', finish="stop")]
r = vm.llm_call([{"role": "user", "content": "hi"}], "qwen3.8-27b", 0, 100, {"type": "json_object"}, None)
req = FakeClient.calls[-1]
check("llm_call: thinking off, response_format passed, the seven values the dispatcher unpacks",
      req.get("extra_body") == {"chat_template_kwargs": {"enable_thinking": False}} and req.get("response_format") == {"type": "json_object"} and len(r) == 7 and r[2] == 10 and r[3] == 4, (req, r[:4]))

# ---- OpenRouter llm_call: the seat's reasoning effort now rides on the non-streaming path too (2026-10-14: the coder on
# flash spent its whole 16k budget thinking and returned nothing; the Reader and the Promoter paid the same tax unseen)
om.init = lambda api_keys=None: FakeClient()
FLASH = {"capability": "reasoning", "reasoning_style": "effort", "reasoning_efforts": ["none", "low", "medium", "high", "xhigh"]}
om.set_model_properties(FLASH); om.set_reasoning_style("effort"); om.set_reasoning_efforts(FLASH["reasoning_efforts"]); om.set_model_routing(None)
om.set_call_reasoning("none", ["deepseek/deepseek-v4.1-flash"])
FakeClient.calls.clear(); FakeClient.script[:] = [chunk(content='{"id": "C.1"}', finish="stop")]
r = om.llm_call([{"role": "user", "content": "hi"}], "deepseek/deepseek-v4.1-flash", 0, 16000, None, None)
req = FakeClient.calls[-1]
check("OpenRouter llm_call: a declared 'none' on an effort-word model is sent as reasoning effort none, beside the usage flag; the seven values come back",
      req.get("extra_body", {}).get("reasoning") == {"effort": "none"} and req["extra_body"].get("usage") == {"include": True} and len(r) == 7, req.get("extra_body"))
om.set_call_reasoning("low", ["deepseek/deepseek-v4.1-flash"])
om.llm_call([{"role": "user", "content": "hi"}], "deepseek/deepseek-v4.1-flash", 0, 16000, None, None)
check("OpenRouter llm_call: the seat's low rides as effort low", FakeClient.calls[-1]["extra_body"].get("reasoning") == {"effort": "low"}, FakeClient.calls[-1].get("extra_body"))
om.set_call_reasoning("low", ["some/other-model"])
om.llm_call([{"role": "user", "content": "hi"}], "deepseek/deepseek-v4.1-flash", 0, 16000, None, None)
check("OpenRouter llm_call: a model not listed as reasoning gets no reasoning body", "reasoning" not in FakeClient.calls[-1]["extra_body"], FakeClient.calls[-1].get("extra_body"))
om.set_call_reasoning(None, None)
om.llm_call([{"role": "user", "content": "hi"}], "deepseek/deepseek-v4.1-flash", 0, 16000, None, None)
check("OpenRouter llm_call: with nothing handed over (a caller outside the dispatcher) the request is as before", "reasoning" not in FakeClient.calls[-1]["extra_body"], FakeClient.calls[-1].get("extra_body"))
om.set_model_properties(None); om.set_reasoning_style(None); om.set_reasoning_efforts(None)
# the dispatcher: the seat's configured effort resolved and handed over before the provider's llm_call (a caller may only lower it)
from bambooai.models import ModelManager as _MM
_mm = _MM.__new__(_MM)
_mm.config = {"agent_configs": [{"agent": "Coder", "details": {"model": "deepseek/deepseek-v4.1-flash", "provider": "openrouter", "reasoning_effort": "none", "max_tokens": 16000, "temperature": 0}},
                                {"agent": "Reader", "details": {"model": "deepseek/deepseek-v4.1-flash", "provider": "openrouter", "reasoning_effort": "high", "max_tokens": 16000, "temperature": 0}}],
              "model_properties": {"deepseek/deepseek-v4.1-flash": dict(FLASH, prompt_tokens=0.0003, completion_tokens=0.0012)}}
_mm.api_keys = {}                                           # nothing else: the list of reasoning models is read off model_properties (2026-10-14, the live failure)
class _LACM:
    def write_to_log(self, *a, **k): pass
FakeClient.calls.clear(); FakeClient.script[:] = [chunk(content="x", finish="stop")]
_mm.llm_call(_LACM(), [{"role": "system", "content": "s"}, {"role": "user", "content": "u"}], agent="Coder", chain_id="c")
_coder_req = FakeClient.calls[-1]
_mm.llm_call(_LACM(), [{"role": "system", "content": "s"}, {"role": "user", "content": "u"}], agent="Reader", chain_id="c")
_reader_req = FakeClient.calls[-1]
_mm.llm_call(_LACM(), [{"role": "system", "content": "s"}, {"role": "user", "content": "u"}], agent="Reader", chain_id="c", reasoning_effort="low")
_lowered = FakeClient.calls[-1]
check("ModelManager.llm_call: the Coder seat's 'none' and the Reader's 'high' reach the request as reasoning effort, the reasoning-model list read off model_properties by the dispatcher itself; a caller's lower word is honoured (the rescue rung)",
      _coder_req["extra_body"].get("reasoning") == {"effort": "none"} and _reader_req["extra_body"].get("reasoning") == {"effort": "high"} and _lowered["extra_body"].get("reasoning") == {"effort": "low"},
      (_coder_req.get("extra_body"), _reader_req.get("extra_body"), _lowered.get("extra_body")))

# words in order of preference (2026-10-18, the analyst's report turn and its second attempts): the first the model
# declares, never above the seat's own; the stream records the effort the call was asked at, for the caller
from bambooai.models import _effective_effort, _EFFORT_RANK, prompt_cache as _pc
from analyst.session import EFFORT_LEVELS
_ds, _glm, _cl = ["none", "low", "medium", "high", "xhigh"], ["low", "high", "max"], ["low", "medium", "high", "xhigh", "max"]
check("_effective_effort: of words in order of preference, the first the model declares - medium on a model with it, high on one without, the first when it declares none; never above the seat's own; one word as before",
      _effective_effort("xhigh", ("medium", "high"), "A", _ds) == "medium" and _effective_effort("max", ("medium", "high"), "A", _glm) == "high"
      and _effective_effort("xhigh", ("medium", "high"), "A", None) == "medium" and _effective_effort("low", ("medium", "high"), "A", _ds) == "low"
      and _effective_effort("xhigh", ("high", "medium", "low", "minimal", "none", "xhigh"), "A", _cl) == "high"
      and _effective_effort("medium", ("low", "minimal", "none", "medium"), "A", _cl) == "low" and _effective_effort("high", "low", "A", _glm) == "low")
check("the analyst's effort levels are the model layer's, in its order", EFFORT_LEVELS == tuple(sorted(_EFFORT_RANK, key=_EFFORT_RANK.get)), EFFORT_LEVELS)
_mm.config["agent_configs"].append({"agent": "Analyst", "details": {"model": "deepseek/deepseek-v4.1-flash", "provider": "openrouter", "reasoning_effort": "xhigh", "max_tokens": 16000, "temperature": 0}})
class _Pane(Pane):
    def display_tool_info(self, *a, **k): pass
FakeClient.calls.clear(); FakeClient.script[:] = [chunk(content="x", finish="stop")]
_mm.llm_stream(Prompts(), _LACM(), _Pane(), [{"role": "system", "content": "s"}, {"role": "user", "content": "u"}], agent="Analyst", chain_id="c",
               reasoning_models=["deepseek/deepseek-v4.1-flash"], reasoning_effort=("medium", "high"))
_streamed, _meta = FakeClient.calls[-1], _pc.last_meta()
_mm.llm_call(_LACM(), [{"role": "system", "content": "s"}, {"role": "user", "content": "u"}], agent="Analyst", chain_id="c", reasoning_effort=("medium", "high"))
check("ModelManager: words in order of preference reach the request as the first the model declares, on the stream and the plain call; the stream records the effort it was asked at",
      _streamed["extra_body"].get("reasoning") == {"effort": "medium"} and _meta.get("seat_effort") == "medium" and FakeClient.calls[-1]["extra_body"].get("reasoning") == {"effort": "medium"},
      (_streamed.get("extra_body"), _meta, FakeClient.calls[-1].get("extra_body")))

# a call logged under another name than its seat's (2026-11-15, the Pathfinder on the analyst's seat): the seat gives the
# model and the effort, the label is what the log - and so the usage record - says made the call
class _Log:
    def __init__(self): self.rows = []
    def write_to_log(self, agent, chain_id, timestamp, model, *a, **k): self.rows.append((agent, chain_id, model))
_log = _Log()
for _kw in ({"label": "Pathfinder"}, {}):
    FakeClient.calls.clear(); FakeClient.script[:] = [chunk(content="x", finish="stop")]
    _mm.llm_stream(Prompts(), _log, _Pane(), [{"role": "system", "content": "s"}, {"role": "user", "content": "u"}], agent="Analyst", chain_id="c7",
                   reasoning_models=["deepseek/deepseek-v4.1-flash"], **_kw)
check("ModelManager.llm_stream: a call given a label is logged under it, on its seat's model and chain; without one, under the seat's name",
      _log.rows == [("Pathfinder", "c7", "deepseek/deepseek-v4.1-flash"), ("Analyst", "c7", "deepseek/deepseek-v4.1-flash")] and FakeClient.calls[-1]["model"] == "deepseek/deepseek-v4.1-flash", _log.rows)

n_fail = sum(1 for _, ok in results if not ok)
print(f"\n{len(results) - n_fail} passed, {n_fail} failed")
sys.exit(1 if n_fail else 0)
