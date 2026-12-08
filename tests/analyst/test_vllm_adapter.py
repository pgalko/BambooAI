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

# openai: the client surface the adapter uses, the error classes it names, and a Timeout that remembers its fields
oa = types.ModuleType("openai")


class _Timeout:
    def __init__(self, timeout=None, connect=None, read=None, write=None, pool=None):
        self.connect, self.read, self.write, self.pool = connect, read, write, pool


oa.Timeout = _Timeout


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
    fail_once = None            # the next plain call fails with this, once (a rate limit)

    def __init__(self, **kw):
        FakeClient.last_init = kw
        self.chat = NS(completions=NS(create=self._create))
        self.completions = NS(create=self._create)             # the completions route (0424): the same script, in that route's pieces
        self.base_url, self.api_key = kw.get("base_url"), kw.get("api_key")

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
        if FakeClient.fail_once is not None:
            exc, FakeClient.fail_once = FakeClient.fail_once, None
            raise exc
        text = "".join(getattr(c.choices[0].delta, "content", "") or "" for c in FakeClient.script if hasattr(c, "choices") and c.choices)
        finish = next((c.choices[0].finish_reason for c in reversed(FakeClient.script) if getattr(c, "choices", None) and c.choices[0].finish_reason), None)
        return NS(choices=[NS(message=NS(content=text or None), finish_reason=finish)], usage=NS(prompt_tokens=10, completion_tokens=4, total_tokens=14))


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
check("the default server is localhost:8000/v1; the timeout is made with the client's own class, the read unbounded",
      li.get("base_url") == "http://localhost:8000/v1" and isinstance(li.get("timeout"), oa.Timeout) and li["timeout"].read is None and li.get("max_retries") == 0, li)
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

# ---- a reply cut at the max tokens (2.10.0, docs/TRAINING_DESIGN.md decision 11): the session is told, as the adapters
# for hosted providers tell it, and what the request went out with stands in the call's facts, which the run log keeps
from bambooai.models import prompt_cache as pc  # noqa: E402
CUT = [chunk(reasoning="on and on"), chunk(content="###STEP###\nhalf an ans", finish="length"), usage_chunk(6100, 16000, 15900)]
Q4_AS = dict(props=Q4, reasoning_models=("qwen4-35b-a3b",), model="qwen4-35b-a3b")
pc.reset()
out, pane, req = stream(MSGS, "medium", script=CUT, **Q4_AS)
meta = pc.last_meta()
check("a streamed reply that ended on the length limit is told as cut: truncated in the call's facts, where the session reads it, and a line for the page that names the limit; "
      "the text that arrived is returned as it is",
      meta.get("truncated") is True and any("16000-token limit" in m for m in pane.system) and out[0] == "###STEP###\nhalf an ans", (meta, pane.system, out[0]))
check("what the request went out with stands in the call's facts: the level as the server got it, the word asked for where the two differ, the max tokens",
      (meta.get("reasoning_effort"), meta.get("reasoning_effort_requested"), meta.get("max_tokens")) == ("high", "medium", 16000), meta)
pc.reset()
out, pane, req = stream(MSGS, "high", script=SCRIPT, **Q4_AS)
meta = pc.last_meta()
check("a reply that ended by itself is not told as cut, and a level sent as it was asked names no second word",
      "truncated" not in meta and not pane.system and meta.get("reasoning_effort") == "high" and "reasoning_effort_requested" not in meta, (meta, pane.system))
pc.reset()
stream(MSGS, "none", script=SCRIPT, **Q4_AS)
check("thinking switched off stands in the call's facts as none", pc.last_meta().get("reasoning_effort") == "none" and "reasoning_effort_requested" not in pc.last_meta(), pc.last_meta())
pc.reset()
stream(MSGS, "high", {}, SCRIPT, reasoning_models=())
check("a model that is sent no thinking control has none in the call's facts; its max tokens stand there",
      "reasoning_effort" not in pc.last_meta() and "reasoning_effort_requested" not in pc.last_meta() and pc.last_meta().get("max_tokens") == 16000, pc.last_meta())
FakeClient.calls.clear(); FakeClient.script[:] = [chunk(content='{"a":', finish="length")]
pc.reset()
r = vm.llm_call([{"role": "user", "content": "hi"}], "qwen4-35b-a3b", 0, 100, None, None)
check("llm_call: a reply cut at the length limit is told as cut, with the limit and thinking off in the call's facts - and, as every call notes them, the settings as they "
      "went out and why the reply ended",
      r[0] == '{"a":' and pc.last_meta() == {"reasoning_effort": "none", "max_tokens": 100, "truncated": True, "finish_reason": "length",
                                              "request": {"temperature": 0, "max_tokens": 100, "chat_template_kwargs": {"enable_thinking": False}}}, (r[0], pc.last_meta()))
FakeClient.calls.clear(); FakeClient.script[:] = [chunk(content=None, finish="length")]
pc.reset()
try:
    r = vm.llm_call([{"role": "user", "content": "hi"}], "qwen4-35b-a3b", 0, 100, None, None)
    check("llm_call: a reply cut before any text is an empty text told as cut, not an error", r[0] == "" and pc.last_meta().get("truncated") is True, (r[0], pc.last_meta()))
except Exception as exc:  # noqa: BLE001
    check("llm_call: a reply cut before any text is an empty text told as cut, not an error", False, repr(exc))
FakeClient.calls.clear(); FakeClient.script[:] = [chunk(content='{"a": 1}', finish="stop")]
FakeClient.fail_once = RateLimitError("busy")
_sleep, time.sleep = time.sleep, lambda seconds: None          # the adapter waits ten seconds before its second try
try:
    pc.reset()
    r = vm.llm_call([{"role": "user", "content": "hi"}], "qwen4-35b-a3b", 0, 100, {"type": "json_object"}, None)
finally:
    time.sleep = _sleep
check("llm_call: after a rate limit the second try sends the same request - thinking off and the response format with it - and its reply is the one returned",
      len(FakeClient.calls) == 2 and FakeClient.calls[0] == FakeClient.calls[1] and FakeClient.calls[1].get("extra_body") == {"chat_template_kwargs": {"enable_thinking": False}}
      and FakeClient.calls[1].get("response_format") == {"type": "json_object"} and r[0] == '{"a": 1}' and "truncated" not in pc.last_meta(), (FakeClient.calls, r[0], pc.last_meta()))

# ---- a seat's sampling, and what a call notes (2.10.0, docs/TRAINING_DESIGN.md sections 4 and 11): the sampling goes to
# the server as it stands, in the extra body; the notes are for the run log and for the record of a run in training mode
SAMPLING = {"top_p": 0.95, "top_k": 20}
vm.set_seat_sampling(SAMPLING)
pc.reset()
out, pane, req = stream(MSGS, "high", script=SCRIPT, **Q4_AS)
meta = pc.last_meta()
check("a seat's sampling goes to the server as it stands, in the request's extra body, beside the level and the seat's own temperature and max tokens",
      req.get("extra_body") == SAMPLING and req.get("reasoning_effort") == "high" and (req["temperature"], req["max_tokens"]) == (0, 16000), req)
check("a call notes the request's settings as they went out, why the reply ended and how many of its tokens were thinking; the level it was sent stands as before, "
      "sampling or none",
      meta.get("request") == {"temperature": 0, "max_tokens": 16000, "reasoning_effort": "high", "top_p": 0.95, "top_k": 20}
      and meta.get("finish_reason") == "stop" and meta.get("reasoning_tokens") == 55 and "model_version" not in meta
      and (meta.get("reasoning_effort"), meta.get("max_tokens")) == ("high", 16000), meta)
pc.reset()
out, pane, req = stream(MSGS, "none", script=SCRIPT, **Q4_AS)
check("with thinking off the sampling stands beside the switch in the extra body, and the note says both as the server read them",
      req.get("extra_body") == {**SAMPLING, "chat_template_kwargs": {"enable_thinking": False}} and "reasoning_effort" not in req
      and pc.last_meta().get("request") == {"temperature": 0, "max_tokens": 16000, "top_p": 0.95, "top_k": 20, "chat_template_kwargs": {"enable_thinking": False}}, (req, pc.last_meta()))
vm.set_seat_sampling({"temperature": 0.9, "max_tokens": 5, "reasoning_effort": "low", "chat_template_kwargs": {"enable_thinking": True}, "stream": False, "top_p": 0.8})
out, pane, req = stream(MSGS, "none", script=SCRIPT, **Q4_AS)
check("the temperature, the max tokens and the thinking control are the seat's own keys and are not read from its sampling, nor is anything else the request sets itself",
      req.get("extra_body") == {"top_p": 0.8, "chat_template_kwargs": {"enable_thinking": False}} and (req["temperature"], req["max_tokens"], req["stream"]) == (0, 16000, True), req)
vm.set_seat_sampling(SAMPLING)
FakeClient.calls.clear(); FakeClient.script[:] = [chunk(content='{"a": 1}', finish="stop")]
pc.reset()
vm.llm_call([{"role": "user", "content": "hi"}], "qwen4-35b-a3b", 0.7, 100, None, None)
check("llm_call: the seat's sampling rides in the extra body beside the switch that turns thinking off, and the call notes what went out",
      FakeClient.calls[-1].get("extra_body") == {**SAMPLING, "chat_template_kwargs": {"enable_thinking": False}}
      and pc.last_meta().get("request") == {"temperature": 0.7, "max_tokens": 100, **SAMPLING, "chat_template_kwargs": {"enable_thinking": False}}
      and pc.last_meta().get("finish_reason") == "stop", (FakeClient.calls[-1], pc.last_meta()))
vm.set_seat_sampling(None)
_named = chunk(content="x", finish="stop")
_named.model = "served-name"
pc.reset()
out, pane, req = stream(MSGS, "high", script=[_named], **Q4_AS)
check("a seat without sampling sends what it sent before - no extra body beside a level - and the name the server answered under is noted where it gives one; "
      "a reply whose usage does not count the thinking notes no count",
      "extra_body" not in req and pc.last_meta().get("model_version") == "served-name" and "reasoning_tokens" not in pc.last_meta()
      and pc.last_meta().get("request") == {"temperature": 0, "max_tokens": 16000, "reasoning_effort": "high"}, (req, pc.last_meta()))

# ---- a reply's tokens (2.10.0, docs/TRAINING_DESIGN.md section 14): asked for where the dispatcher hands the wish over,
# gathered from the stream's pieces, and noted with whether they came whole
def piece(ids=(), content=None, reasoning=None, finish=None, prompt=None, versions=None, rated=True, tops=0):
    """A piece of a stream as a server sends it when the tokens are asked for: on its choice the ids of the piece's tokens
    and how likely each was rated; with the first piece the prompt's ids. `tops`: how many choices the server names at
    each token, as it does where they are asked for - the written token the first of them."""
    choice = NS(delta=NS(content=content, reasoning=reasoning, tool_calls=None), finish_reason=finish, token_ids=list(ids),
                logprobs=NS(content=[NS(token=str(i), logprob=-i / 100, top_logprobs=[NS(token=str(i) + ("", "b", "c")[k], logprob=-(i + k) / 100) for k in range(tops)])
                                     for i in ids]) if rated else None)
    made = NS(choices=[choice], usage=None)
    if prompt is not None:
        made.prompt_token_ids = list(prompt)
    if versions is not None:
        choice.weight_versions = versions
    return made


def captured(script):
    """What the adapter notes of the tokens of one streamed reply."""
    pc.reset()
    stream(MSGS, "high", script=script, **Q4_AS)
    return pc.last_meta().get("token_capture") or {}


IDS = [21, 22, 23, 24, 25, 26]
# the thinking in two pieces, the mark that closes it - a token, and no text -, the answer, then the server's count
TOKENS = [piece(content="", prompt=[11, 12, 13]), piece([21, 22], reasoning="We need"), piece([23], reasoning=" 391."), piece([24]),
          piece([25, 26], content="\n\n391", finish="stop", versions={"base": "v3"}), usage_chunk(3, 6, 4)]
WHOLE = {"prompt_token_ids": [11, 12, 13], "completion_token_ids": IDS, "completion_logprobs": [-i / 100 for i in IDS], "weight_versions": {"base": "v3"},
         "capture_complete": True}
vm.set_token_capture(True)
pc.reset()
out, pane, req = stream(MSGS, "high", script=TOKENS, **Q4_AS)
meta = pc.last_meta()
check("with the tokens asked for the request also carries logprobs, and vLLM's own return_token_ids in its extra body; the note of what went out says both",
      req.get("logprobs") is True and req.get("extra_body") == {"return_token_ids": True} and req.get("reasoning_effort") == "high"
      and meta.get("request") == {"temperature": 0, "max_tokens": 16000, "reasoning_effort": "high", "logprobs": True, "return_token_ids": True}, (req, meta.get("request")))
check("the capture: the prompt's ids, from the first piece; the reply's ids as one run in the order written - the thinking, the mark that closes it, the answer; how likely "
      "each was rated; the weights' versions; and that it is whole, three counts being equal - the ids, the ratings, the server's own. The reply reads as it always did",
      meta.get("token_capture") == WHOLE and out[0] == "\n\n391" and "".join(pane.thought) == "We need 391." and out[3] == 6, (meta.get("token_capture"), out[0], out[3]))
unrated = piece([24])
unrated.choices[0].logprobs.content[0].logprob = None
short = [captured(TOKENS[:-1] + [usage_chunk(3, 7, 5)]), captured([piece(content="")] + TOKENS[1:]), captured(TOKENS[:3] + [piece([24], rated=False)] + TOKENS[4:]),
         captured(TOKENS[:3] + [unrated] + TOKENS[4:]), captured(TOKENS[:-1])]
check("a capture that is not whole says so, and holds what did come: where the server counted another number of tokens, where the prompt's ids did not come, where a token "
      "came without its rating - none at all, or an empty one -, where the server gave no count",
      [c.get("capture_complete") for c in short] == [False] * 5 and all(c.get("completion_token_ids") == IDS for c in short) and short[1].get("prompt_token_ids", 0) is None
      and [c.get("completion_logprobs") for c in short] == [WHOLE["completion_logprobs"]] * 2 + [[-i / 100 for i in IDS if i != 24]] * 2 + [WHOLE["completion_logprobs"]]
      and short[0].get("prompt_token_ids") == [11, 12, 13], short)
elsewhere = [piece(content=""), *TOKENS[1:4], piece([25, 26], content="\n\n391", finish="stop"), usage_chunk(3, 6, 4)]
elsewhere[0].choices[0].prompt_token_ids, elsewhere[4].weight_versions = [11, 12, 13], {"base": "v3"}
_read = captured(elsewhere)
check("servers differ in where they put a field: the prompt's ids on the first piece's choice, and the weights' versions on a piece, are read as well", _read == WHOLE, _read)
vm.set_seat_sampling(SAMPLING)
out, pane, req = stream(MSGS, "none", script=TOKENS, **Q4_AS)
check("beside a seat's sampling and the switch that turns thinking off, the wish is one more field of the extra body",
      req.get("extra_body") == {**SAMPLING, "chat_template_kwargs": {"enable_thinking": False}, "return_token_ids": True} and req.get("logprobs") is True, req)
vm.set_seat_sampling(None)
FakeClient.calls.clear(); FakeClient.script[:] = [chunk(content='{"a": 1}', finish="stop")]
pc.reset()
vm.llm_call([{"role": "user", "content": "hi"}], "qwen4-35b-a3b", 0.7, 100, None, None)
check("a call that is not streamed asks for no tokens, whatever was wished for the call before it",
      "logprobs" not in FakeClient.calls[-1] and "return_token_ids" not in FakeClient.calls[-1].get("extra_body", {}) and "token_capture" not in pc.last_meta(), FakeClient.calls[-1])
vm.set_token_capture(False)
pc.reset()
out, pane, req = stream(MSGS, "high", script=TOKENS, **Q4_AS)
check("with the tokens not asked for the request is what it always was, and nothing of tokens is noted - even where a server sends them",
      "logprobs" not in req and "extra_body" not in req and "token_capture" not in pc.last_meta()
      and pc.last_meta().get("request") == {"temperature": 0, "max_tokens": 16000, "reasoning_effort": "high"} and out[0] == "\n\n391", (req, pc.last_meta()))

# ---- the choices at each token, for the page's token view (0423, docs/TOKEN_VIEW_DESIGN.md section 4): asked for where the
# dispatcher hands that wish over, and gathered from the stream's pieces with the part of the reply each token is of
def viewed(script):
    """What the adapter notes for the token view of one streamed reply."""
    pc.reset()
    stream(MSGS, "high", script=script, **Q4_AS)
    return pc.last_meta().get("token_view")


def row(part, i, tops=3):
    return [part, i, str(i), -i / 100, [[str(i) + ("", "b", "c")[k], -(i + k) / 100] for k in range(tops)]]


# the stream of TOKENS, with three choices at every token
CHOSEN = [piece(content="", prompt=[11, 12, 13]), piece([21, 22], reasoning="We need", tops=3), piece([23], reasoning=" 391.", tops=3), piece([24], tops=3),
          piece([25, 26], content="\n\n391", finish="stop", versions={"base": "v3"}, tops=3), usage_chunk(3, 6, 4)]
ROWS = [row("t", 21), row("t", 22), row("t", 23), row("", 24), row("a", 25), row("a", 26)]
vm.set_token_choices(3)
pc.reset()
out, pane, req = stream(MSGS, "high", script=CHOSEN, **Q4_AS)
meta = pc.last_meta()
check("with the choices asked for the request carries logprobs, top_logprobs with their number, and return_token_ids in its extra body; the note of what went out says all "
      "three; the reply reads as it always did, and nothing is noted for a run's record, which did not ask",
      req.get("logprobs") is True and req.get("top_logprobs") == 3 and req.get("extra_body") == {"return_token_ids": True}
      and meta.get("request") == {"temperature": 0, "max_tokens": 16000, "reasoning_effort": "high", "logprobs": True, "top_logprobs": 3, "return_token_ids": True}
      and out[0] == "\n\n391" and "".join(pane.thought) == "We need 391." and "token_capture" not in meta, (req, meta.get("request")))
check("the token view's rows: every token in the order written, with the part its piece carried - the thinking, neither for the token that ends it, the answer -, its number, "
      "its text, how likely it was rated, and the choices the model had there; whole, as many rows as the server counted tokens",
      meta.get("token_view") == {"tokens": ROWS, "whole": True}, meta.get("token_view"))
vm.set_token_capture(True)
pc.reset()
out, pane, req = stream(MSGS, "high", script=CHOSEN, **Q4_AS)
both = pc.last_meta()
vm.set_token_capture(False)
check("asked beside a run's --tokens the request is one, and each has what it has alone: the record's capture is what it is without the choices, the token view's rows "
      "what they are without the capture",
      req.get("logprobs") is True and req.get("top_logprobs") == 3 and req.get("extra_body") == {"return_token_ids": True}
      and both.get("token_capture") == WHOLE and both.get("token_view") == {"tokens": ROWS, "whole": True}, both)
unpaired = piece([21, 22], reasoning="We need", tops=3)
unpaired.choices[0].token_ids = [21]                                   # two rated tokens and one number
part = [viewed(CHOSEN[:-1] + [usage_chunk(3, 7, 5)]), viewed(CHOSEN[:3] + [piece([24], rated=False)] + CHOSEN[4:]), viewed([CHOSEN[0], unpaired] + CHOSEN[2:]), viewed(TOKENS)]
check("rows that are not whole say so and hold what came: where the server counted another number of tokens; where a token came without a rating, which leaves no row. A "
      "piece whose numbers and ratings do not pair up has its tokens kept without a number; a server that names no choices leaves each row's choices empty",
      [v["whole"] for v in part] == [False, False, True, True] and part[0]["tokens"] == ROWS and part[1]["tokens"] == [r for r in ROWS if r[1] != 24]
      and part[2]["tokens"] == [["t", None] + r[2:] for r in ROWS[:2]] + ROWS[2:] and part[3]["tokens"] == [r[:4] + [[]] for r in ROWS], part)
FakeClient.calls.clear(); FakeClient.script[:] = [chunk(content='{"a": 1}', finish="stop")]
pc.reset()
vm.llm_call([{"role": "user", "content": "hi"}], "qwen4-35b-a3b", 0.7, 100, None, None)
check("a call that is not streamed asks for no choices, whatever was wished for the call before it",
      "logprobs" not in FakeClient.calls[-1] and "top_logprobs" not in FakeClient.calls[-1] and "token_view" not in pc.last_meta(), FakeClient.calls[-1])
vm.set_token_choices(0)
pc.reset()
out, pane, req = stream(MSGS, "high", script=CHOSEN, **Q4_AS)
check("with the choices not asked for the request is what it always was and nothing is noted for the token view - even where a server sends them",
      "logprobs" not in req and "top_logprobs" not in req and "extra_body" not in req and "token_view" not in pc.last_meta() and out[0] == "\n\n391", (req, pc.last_meta()))
# ---- a reply with a start (0424, docs/TOKEN_VIEW_DESIGN.md section 6): written on from tokens given, by the completions route
def wrote(ids=(), text="", finish=None, tops=4):
    """A piece of the completions route's stream: its text, and for each of its tokens the number, the token's own text,
    its rating and the choices by their texts - one more than asked for, as that route may give them."""
    rated = NS(tokens=[str(i) for i in ids], token_logprobs=[-i / 100 for i in ids],
               top_logprobs=[{str(i) + ("", "b", "c", "d")[k]: -(i + k) / 100 for k in range(tops)} for i in ids]) if tops else None
    return NS(choices=[NS(text=text, finish_reason=finish, token_ids=list(ids), logprobs=rated)], usage=None, model="served-name")


def counted(prompt, completion):
    return NS(choices=[], usage=NS(prompt_tokens=prompt, completion_tokens=completion, total_tokens=prompt + completion), model="served-name")


NUMBERS = {" mean": [77], "392": [88], "</think>": [24], " two tokens": [5, 6], "<|end|>": [34]}
_numbered = []


def numbers(client, body):
    """In /tokenize's place: the prompt's numbers for a chat's messages, a text's by NUMBERS."""
    _numbered.append(body)
    if body.get("prompt") == "refused":
        raise vm.NoStart("The model's server gave no numbers to start a reply from (HTTP 404: no such route).")
    return [11, 12, 13] if "messages" in body else list(NUMBERS.get(body.get("prompt"), []))


def started(start, script, choices=3, effort="high"):
    """One reply written on from `start`: (what the adapter returned, the pane, the request, what it noted)."""
    del _numbered[:]
    vm.set_token_choices(choices); vm.set_reply_start(start); pc.reset()
    try:
        out, pane, req = stream(MSGS, effort, script=script, **Q4_AS)
    finally:
        vm.set_reply_start(None); vm.set_token_choices(0)
    return out, pane, req, pc.last_meta()


def refused(start, script):
    """A start that cannot be gone on from: (what was raised, what the person was told, what the completions route was asked)."""
    try:
        started(start, script)
        return None, LAST[0].system, list(FakeClient.calls)
    except vm.NoStart as exc:
        return str(exc), LAST[0].system, list(FakeClient.calls)


_numbers_was, vm._numbers = vm._numbers, numbers
RECORD = {"kept": 2, "choices": [{"at": 2, "part": "thinking", "place": 3, "chosen": " mean", "instead_of": " median", "made_in": "9"}]}
IN_THINKING = {"kept": [row("t", 21), row("t", 22)], "chosen": [" mean", -0.99], "choices": [[" median", -0.9], [" mean", -0.99]], "part": "t", "ends": [24, "</think>"], "stops": 34, "record": RECORD}
ON = [wrote([31], " more"), wrote([24], "</think>"), wrote([32], "\n\n"), wrote([33], "391"), wrote([34], "", finish="stop"), counted(6, 5)]
BEGAN = [row("t", 21), row("t", 22), ["t", 77, " mean", -0.99, [[" median", -0.9], [" mean", -0.99]]]]
out, pane, req, meta = started(IN_THINKING, ON)
check("a reply with a start: the server is asked for the prompt as numbers - the messages through the model's template, with the seat's thinking control as the chat route "
      "takes it - and for the number of the choice; then the completions route is asked to write on from the prompt's numbers, the kept tokens' and the choice's, with the "
      "seat's temperature, the reply's limit less what the start holds, the choices and vLLM's return_token_ids - and no messages, no thinking control",
      _numbered == [{"model": "qwen4-35b-a3b", "messages": MSGS, "add_generation_prompt": True, "reasoning_effort": "high"}, {"model": "qwen4-35b-a3b", "prompt": " mean", "add_special_tokens": False}]
      and req == {"model": "qwen4-35b-a3b", "prompt": [11, 12, 13, 21, 22, 77], "temperature": 0, "max_tokens": 15997, "stream": True, "stream_options": {"include_usage": True},
                  "logprobs": 3, "extra_body": {"return_token_ids": True}}, (_numbered[1:], req))
check("... and the reply is whole: the pane is given the kept thinking and the choice, then what the server writes as thinking until the token that ended the thinking in "
      "the first reply - whose own text is neither thinking nor answer - and as answer after it; what comes back is the answer, with the server's counts",
      "".join(pane.thought) == "2122 mean more" and out[0] == "\n\n391" and "".join(pane.text) == "\n\n391" and out[2:4] == (6, 5), (pane.thought, pane.text, out[:4]))
check("... and its tokens are one run: the kept ones as they were kept, the chosen one with the part it stands in, then the server's - each with its number, its own text, "
      "its rating and the three highest-rated choices of the four the route names, the part told by what its piece carried. They are whole when the server counted as many "
      "as it sent; the note says what a run keeps of the start, for the tokens' line and for the log's entry, and the request's settings without the prompt",
      meta.get("token_view") == {"tokens": BEGAN + [row("t", 31), row("", 24), row("a", 32), row("a", 33), row("", 34)], "whole": True, "start": RECORD}
      and meta.get("reply_start") == RECORD and meta.get("request") == {"temperature": 0, "max_tokens": 15997, "logprobs": 3, "return_token_ids": True}
      and meta.get("finish_reason") == "stop" and meta.get("model_version") == "served-name" and meta.get("reasoning_effort") == "high", meta)
out, pane, req, meta = started({**IN_THINKING, "kept": [row("t", 21), row("", 24), row("a", 25)], "chosen": ["392", -0.5], "choices": [["391", -0.2], ["392", -0.5]], "part": "a"},
                               [wrote([24], " and"), wrote([35], " t/ha"), wrote([36], "", finish="stop"), counted(8, 3)])
check("a start in the answer: the thinking is closed, and all the server writes is answer - a token with the number of the one that ended the thinking too; the pane has the "
      "kept thinking and, as answer, the kept tokens, the choice and what follows",
      "".join(pane.thought) == "21" and out[0] == "25392 and t/ha" and req["prompt"] == [11, 12, 13, 21, 24, 25, 88] and req["max_tokens"] == 15996
      and [r[0] for r in meta["token_view"]["tokens"]] == ["t", "", "a", "a", "a", "a", ""] and meta["token_view"]["tokens"][3] == ["a", 88, "392", -0.5, [["391", -0.2], ["392", -0.5]]]
      and meta["token_view"]["whole"] is True, (pane.thought, out[0], req, meta.get("token_view")))
out, pane, req, meta = started({**IN_THINKING, "chosen": ["</think>", -2.0]}, [wrote([32], "\n\nOK"), wrote([34], "", finish="stop"), counted(6, 2)])
check("a choice that is the token which ended the thinking closes it: it is text of neither part, and what the server writes is answer",
      "".join(pane.thought) == "2122" and out[0] == "\n\nOK" and req["prompt"] == [11, 12, 13, 21, 22, 24]
      and [r[0] for r in meta["token_view"]["tokens"]] == ["t", "t", "", "a", ""], (pane.thought, out[0], req["prompt"], meta.get("token_view")))
out, pane, req, meta = started(IN_THINKING, [wrote([31, 24, 32], " more</think>\n\nOK"), wrote([24], ""), wrote([34], "", finish="stop"), counted(6, 5)])
out2, pane2, req2, meta2 = started(IN_THINKING, [wrote([31], " more"), wrote([24], ""), wrote([33], "391"), wrote([34], "", finish="stop"), counted(6, 4)])
check("servers differ in what a piece brings: where one piece brings the token that ends the thinking among others, the text before it is thinking and the text after it "
      "answer; where the server leaves that token's text out, its piece carries none, and the answer begins with the next",
      "".join(pane.thought) == "2122 mean more" and out[0] == "\n\nOK" and "".join(pane2.thought) == "2122 mean more" and out2[0] == "391"
      and [r[0] for r in meta2["token_view"]["tokens"]][3:] == ["t", "", "a", ""], (pane.thought, out[0], pane2.thought, out2[0], meta2.get("token_view")))
out, pane, req, meta = started(IN_THINKING, ON, choices=0)
check("where the token view asks for no choices a reply is written on all the same: the route is asked for no ratings, the numbers still come - by them the end of the "
      "thinking is told -, and nothing is noted for the token view; the log's entry still says the reply had a start",
      "logprobs" not in req and req["extra_body"] == {"return_token_ids": True} and "token_view" not in meta and meta.get("reply_start") == RECORD
      and "".join(pane.thought) == "2122 mean more" and out[0] == "\n\n391", (req, meta))
vm.set_token_capture(True)
out, pane, req, meta = started(IN_THINKING, ON)
vm.set_token_capture(False)
check("a run's capture is of a reply the model wrote from its first token: none is made of a reply with a start, whatever was wished for the call",
      "token_capture" not in meta and meta.get("token_view", {}).get("whole") is True, meta)
vm.set_seat_sampling({"top_p": 0.95, "top_k": 20, "max_tokens": 5})
out, pane, req, meta = started(IN_THINKING, ON, effort="none")
vm.set_seat_sampling(None)
check("the seat's sampling rides in the extra body beside return_token_ids; with thinking switched off the switch goes with the messages, where the template reads it, "
      "and not to the completions route; the note says the level as the server got it",
      req["extra_body"] == {"top_p": 0.95, "top_k": 20, "return_token_ids": True} and req["max_tokens"] == 15997 and "chat_template_kwargs" not in req
      and _numbered[0] == {"model": "qwen4-35b-a3b", "messages": MSGS, "add_generation_prompt": True, "chat_template_kwargs": {"enable_thinking": False}}
      and meta.get("request") == {"temperature": 0, "max_tokens": 15997, "logprobs": 3, "top_p": 0.95, "top_k": 20, "return_token_ids": True}
      and meta.get("reasoning_effort") == "none", (req, _numbered[0], meta))
two, none, lost, ended = (refused({**IN_THINKING, "chosen": [text, -1.0]}, ON) for text in (" two tokens", " unknown", "refused", "<|end|>"))
check("a choice the server does not read as one token cannot be gone on from, nor the token the first reply ended with, and where the server gives no numbers no reply "
      "is started: the person is told which, nothing is asked of the completions route, and the call ends there",
      ended[0] == "This choice is the token that ends the reply: there is nothing to write on from it." and ended[1] == [ended[0]] and ended[2] == [] and
      two[0] == "The model's server reads the choice ' two tokens' as 2 tokens, not one: it cannot be gone on from." and two[1] == [two[0]] and two[2] == []
      and none[0] == "The model's server reads the choice ' unknown' as 0 tokens, not one: it cannot be gone on from." and none[2] == []
      and lost[0] == "The model's server gave no numbers to start a reply from (HTTP 404: no such route)." and lost[1] == [lost[0]] and lost[2] == [], (two, none, lost, ended))
try:
    started(IN_THINKING, [BadRequestError("maximum context length is 65536 tokens")])
    _raised = None
except APIError as exc:
    _raised = exc
check("what the start holds is shown once the server has begun to write: a request the server refuses leaves the pane without the kept thinking, and is explained as "
      "any refused request is",
      isinstance(_raised, BadRequestError) and LAST[0].thought == [] and any("does not fit the server's context" in m for m in LAST[0].system), (_raised, LAST[0].thought, LAST[0].system))
del _numbered[:]
out, pane, req = stream(MSGS, "high", script=SCRIPT, **Q4_AS)
check("the next call, which has no start, goes to the chat route as it always did, and asks for no numbers",
      "messages" in req and "prompt" not in req and out[0] == "\n\n391" and _numbered == [], (list(req), _numbered))
# ... the numbers themselves: the server's own /tokenize
import io  # noqa: E402
import urllib.error  # noqa: E402
vm._numbers = _numbers_was


class _Answer:
    def __init__(self, body): self.body = body
    def __enter__(self): return self
    def __exit__(self, *a): return False
    def read(self): return self.body


def _numbers_with(opener, base="http://server:8000/v1/", key="k-1"):
    """What _numbers gives, or says, where the server is reached through `opener`."""
    was, vm.urllib.request.urlopen = vm.urllib.request.urlopen, opener
    try:
        return vm._numbers(NS(base_url=base, api_key=key), {"model": "m", "prompt": "x", "add_special_tokens": False})
    except vm.NoStart as said:
        return str(said)
    finally:
        vm.urllib.request.urlopen = was


def _raises(exc):
    def opener(request, timeout=None):
        raise exc
    return opener


_opened = []
got = _numbers_with(lambda request, timeout=None: _opened.append((request.full_url, dict(request.header_items()), json.loads(request.data.decode("utf-8")), timeout))
                    or _Answer(b'{"count": 2, "tokens": [5, 6]}'))
bare = _numbers_with(lambda request, timeout=None: _opened.append((request.full_url,)) or _Answer(b'{"tokens": [7]}'), base="http://server:8000")
no_route = _numbers_with(_raises(urllib.error.HTTPError("http://server:8000/tokenize", 404, "Not Found", {}, io.BytesIO(b'{"detail": "Not Found"}'))))
unreached = _numbers_with(_raises(urllib.error.URLError("connection refused")))
garbled = _numbers_with(lambda request, timeout=None: _Answer(b"not json"))
check("the numbers are asked of the server's own /tokenize, which stands beside /v1: with the client's address and key, as JSON. A refusal, a server not reached and an "
      "answer that cannot be read are each told as no numbers to start from, with what was said",
      got == [5, 6] and _opened[0][0] == "http://server:8000/tokenize" and _opened[0][1].get("Authorization") == "Bearer k-1" and _opened[0][1].get("Content-type") == "application/json"
      and _opened[0][2] == {"model": "m", "prompt": "x", "add_special_tokens": False} and _opened[0][3] == 120 and bare == [7] and _opened[1][0] == "http://server:8000/tokenize"
      and no_route == 'The model\'s server gave no numbers to start a reply from (HTTP 404: {"detail": "Not Found"}).'
      and unreached.startswith("The model's server gave no numbers to start a reply from (") and "connection refused" in unreached
      and garbled.startswith("The model's server gave no numbers to start a reply from ("), (got, _opened, no_route, unreached, garbled))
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

# a vLLM seat through the dispatcher (2.10.0): a cut reply reaches the log's entry and the facts the caller reads, as a
# hosted adapter's does
_mm.config["agent_configs"].append({"agent": "Local", "details": {"model": "qwen4-35b-a3b", "provider": "vllm", "reasoning_effort": "high", "max_tokens": 16000, "temperature": 0}})
_mm.config["model_properties"]["qwen4-35b-a3b"] = dict(Q4)
class _Keeps:
    def __init__(self): self.meta = None
    def write_to_log(self, *a, **k): self.meta = k.get("call_meta")
_kept = _Keeps()
FakeClient.calls.clear(); FakeClient.script[:] = CUT
_mm.llm_stream(Prompts(), _kept, _Pane(), [{"role": "system", "content": "s"}, {"role": "user", "content": "u"}], agent="Local", chain_id="c", reasoning_models=["qwen4-35b-a3b"])
check("ModelManager.llm_stream on a vLLM seat: a cut reply is truncated in the log's entry, with the max tokens and the level that was sent, and in the facts the caller reads, "
      "with the effort the call was asked at",
      (_kept.meta or {}).get("truncated") is True and _kept.meta.get("max_tokens") == 16000 and _kept.meta.get("reasoning_effort") == "high"
      and _pc.last_meta().get("truncated") is True and _pc.last_meta().get("seat_effort") == "high", (_kept.meta, _pc.last_meta()))

# ... and the seat's sampling with it (2.10.0): handed to the adapter before the call, and none of it left for the next
# seat's; the log is given the seat as the dispatcher resolved it, which the record of a run in training mode reads
_mm.config["agent_configs"].append({"agent": "Sampled", "details": {"model": "qwen4-35b-a3b", "provider": "vllm", "reasoning_effort": "high", "max_tokens": 8000,
                                                                    "temperature": 0.7, "sampling": {"top_p": 0.95, "top_k": 20}}})
class _Seats:
    def __init__(self): self.rows = []
    def write_to_log(self, *a, **k): self.rows.append((k.get("seat"), (k.get("call_meta") or {}).get("request")))
_seats = _Seats()
for _agent in ("Sampled", "Local"):
    FakeClient.calls.clear(); FakeClient.script[:] = SCRIPT
    _mm.llm_stream(Prompts(), _seats, _Pane(), [{"role": "system", "content": "s"}, {"role": "user", "content": "u"}], agent=_agent, chain_id="c", reasoning_models=["qwen4-35b-a3b"])
    _seats.rows[-1] += (FakeClient.calls[-1].get("extra_body"),)
FakeClient.calls.clear(); FakeClient.script[:] = [chunk(content="x", finish="stop")]
_mm.llm_call(_seats, [{"role": "system", "content": "s"}, {"role": "user", "content": "u"}], agent="Sampled", chain_id="c")
check("ModelManager on a vLLM seat: the seat's sampling reaches the request, on the stream and on the plain call, and the next seat's call carries none of it; "
      "the log is handed the seat as the dispatcher resolved it - name, provider, temperature, max tokens - beside the settings as they went out",
      _seats.rows[0] == ({"name": "Sampled", "provider": "vllm", "temperature": 0.7, "max_tokens": 8000},
                         {"temperature": 0.7, "max_tokens": 8000, "reasoning_effort": "high", "top_p": 0.95, "top_k": 20}, {"top_p": 0.95, "top_k": 20})
      and _seats.rows[1] == ({"name": "Local", "provider": "vllm", "temperature": 0, "max_tokens": 16000}, {"temperature": 0, "max_tokens": 16000, "reasoning_effort": "high"}, None)
      and _seats.rows[2][0] == {"name": "Sampled", "provider": "vllm", "temperature": 0.7, "max_tokens": 8000}
      and FakeClient.calls[-1].get("extra_body") == {"top_p": 0.95, "top_k": 20, "chat_template_kwargs": {"enable_thinking": False}}, (_seats.rows, FakeClient.calls[-1]))

# ... and the wish for a reply's tokens (2.10.0, section 14): handed to a vLLM seat's adapter for the call that asks, and taken
# back for the next; the log's entry is given the capture; a seat on another provider is asked for nothing
class _Captures:
    def __init__(self): self.rows = []
    def write_to_log(self, *a, **k): self.rows.append((k.get("call_meta") or {}).get("token_capture"))
_captures, _asked = _Captures(), []
for _agent, _kw, _script in (("Local", {"tokens": True}, TOKENS), ("Local", {}, TOKENS), ("Analyst", {"tokens": True}, [chunk(content="x", finish="stop")])):
    FakeClient.calls.clear(); FakeClient.script[:] = _script
    _mm.llm_stream(Prompts(), _captures, _Pane(), [{"role": "system", "content": "s"}, {"role": "user", "content": "u"}], agent=_agent, chain_id="c",
                   reasoning_models=["qwen4-35b-a3b"], **_kw)
    _asked.append(FakeClient.calls[-1])
check("ModelManager.llm_stream: a call that asks for its tokens has the wish handed to a vLLM seat's adapter, and the log's entry is given the capture; the seat's next "
      "call, which does not ask, carries none of it; a seat on another provider is asked for nothing",
      _asked[0].get("logprobs") is True and _asked[0].get("extra_body") == {"return_token_ids": True} and _captures.rows[0] == WHOLE
      and "logprobs" not in _asked[1] and "extra_body" not in _asked[1] and _captures.rows[1] is None
      and "logprobs" not in _asked[2] and "return_token_ids" not in _asked[2].get("extra_body", {}) and _captures.rows[2] is None, (_asked, _captures.rows))

# ... and the wish for each token's choices (0423, docs/TOKEN_VIEW_DESIGN.md): handed to a vLLM seat's adapter for the call that
# asks, and taken back for the next; the log's entry is given the rows; a seat on another provider is asked for nothing
class _Views:
    def __init__(self): self.rows = []
    def write_to_log(self, *a, **k): self.rows.append((k.get("call_meta") or {}).get("token_view"))
_views, _asked = _Views(), []
for _agent, _kw, _script in (("Local", {"choices": 3}, CHOSEN), ("Local", {}, CHOSEN), ("Analyst", {"choices": 3}, [chunk(content="x", finish="stop")])):
    FakeClient.calls.clear(); FakeClient.script[:] = _script
    _mm.llm_stream(Prompts(), _views, _Pane(), [{"role": "system", "content": "s"}, {"role": "user", "content": "u"}], agent=_agent, chain_id="c",
                   reasoning_models=["qwen4-35b-a3b"], **_kw)
    _asked.append(FakeClient.calls[-1])
check("ModelManager.llm_stream: a call that asks for its tokens' choices has the wish handed to a vLLM seat's adapter, and the log's entry is given the rows; the seat's "
      "next call, which does not ask, carries none of it; a seat on another provider is asked for nothing",
      _asked[0].get("top_logprobs") == 3 and _asked[0].get("logprobs") is True and _views.rows[0] == {"tokens": ROWS, "whole": True}
      and "top_logprobs" not in _asked[1] and "logprobs" not in _asked[1] and _views.rows[1] is None
      and "top_logprobs" not in _asked[2] and "logprobs" not in _asked[2] and _views.rows[2] is None, (_asked, _views.rows))
# ... and what a reply begins with (0424, section 6): handed to a vLLM seat's adapter for the call that has a start, and taken back
# for the next; a seat on another provider is refused it. Once the log has kept a call's tokens, the mark of their line is what
# the caller finds of them
class _Marks:
    def __init__(self, mark): self.mark, self.rows = mark, []
    def write_to_log(self, *a, **k):
        self.rows.append(k.get("call_meta") or {})
        return self.mark
vm._numbers = numbers
_marks, _asked, _found, _TWO = _Marks("abc123abc123"), [], [], [{"role": "system", "content": "s"}, {"role": "user", "content": "u"}]
for _log_, _kw, _script in ((_marks, {"choices": 3, "start": IN_THINKING}, ON), (_marks, {"choices": 3}, CHOSEN), (_marks, {}, CHOSEN), (_Marks(None), {"choices": 3}, CHOSEN)):
    FakeClient.calls.clear(); FakeClient.script[:] = _script
    _mm.llm_stream(Prompts(), _log_, _Pane(), _TWO, agent="Local", chain_id="c", reasoning_models=["qwen4-35b-a3b"], **_kw)
    _asked.append(FakeClient.calls[-1]); _found.append(pc.last_meta().get("token_view"))
try:
    _mm.llm_stream(Prompts(), _marks, _Pane(), _TWO, agent="Analyst", chain_id="c", start=IN_THINKING)
    _other = None
except ValueError as exc:
    _other = str(exc)
vm._numbers = _numbers_was
check("ModelManager.llm_stream: a call with a start has it handed to a vLLM seat's adapter, which writes the reply on, and the log's entry is given what a run keeps of the "
      "start; the seat's next call has none and goes to the chat route. Once the log has kept a call's tokens, what the caller finds of them is the mark of their line - "
      "nothing for a call that did not ask, an empty mark where they could not be kept. A seat on another provider cannot start a reply, and says so; the model layer "
      "tells which seats can",
      _asked[0].get("prompt") == [11, 12, 13, 21, 22, 77] and _marks.rows[0].get("reply_start") == RECORD and _marks.rows[0]["token_view"]["start"] == RECORD
      and "messages" in _asked[1] and "prompt" not in _asked[1] and "reply_start" not in _marks.rows[1] and "start" not in _marks.rows[1]["token_view"]
      and _found == ["abc123abc123", "abc123abc123", None, ""]
      and _other == "A reply can be written on from a token only on a server that runs the model itself: this seat's provider is openrouter."
      and _mm.starts_replies("Local") is True and _mm.starts_replies("Analyst") is False, (_asked[:2], _found, _other))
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
