"""The scripted analyst: a provider module for the local stack.

The web app's model layer (bambooai/models/__init__.py) dispatches to a provider module by
name from a fixed table, so this module is registered under an existing but unused name
(`bambooai.models.vllm_models`; the local config's seats say `"provider": "vllm"`) before the
app is imported - see webapp_launcher.py. No production file changes.

It implements the provider contract the ModelManager calls:
  llm_stream(prompt_manager, log_and_call_manager, output_manager, chain_id, messages, model,
             temperature, max_tokens, tools, response_format, reasoning_models,
             reasoning_effort, api_keys, stop_event=None)
      -> (content, messages, prompt_tokens, completion_tokens, total_tokens, elapsed, tps)
  llm_call(messages, model, temperature, max_tokens, response_format=None, api_keys=None)
      -> the same tuple
and streams the reply through output_manager.print_wrapper exactly as the real adapters do:
reasoning first as `thought` tokens, then the visible text in small chunks, so the pane shows a
turn arriving instead of appearing whole.

What it says comes from a scenario (tools/stack/scenarios/<name>.py): `load(name)` here, then
`SCENARIO.reply(system, user) -> (thinking, text)`. The scenario reads the real prompt (the
question, the turn number, the cell outputs) and answers from it, so the numbers in its report
are the numbers the kernel printed.
"""
import importlib.util
import math
import os
import re
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
SCENARIO = None
CHUNK = 48
DELAY = float(os.environ.get("STACK_STREAM_DELAY", "0.012"))    # seconds per chunk while streaming (~4,000 chars/s)
PAUSE = float(os.environ.get("STACK_TURN_PAUSE", "0"))          # seconds of "thinking" before each reply, to watch a run
TRANSPORT_ERRORS = ()               # nothing here is a transport
# a run's steps in plain words (analyst/plain.py): the call is answered here, the same for every scenario - see plain_steps()
PLAIN_SYSTEM = "You put the steps of a finished data analysis into plain words"
PLAIN_DID, PLAIN_SHOWED = "In plain words, the step set out as follows: ", "It printed: "
PLAIN_FAILED = "The code stopped. Nothing of it was kept."
PLAIN_DREW, PLAIN_DRAWN = "Drew the figures.", "They show: "
PLAIN_INVENTED = " That makes 4,321 in all."      # a number no step's record holds


def load(name):
    """Import tools/stack/scenarios/<name>.py and make it the active scenario."""
    global SCENARIO
    path = os.path.join(HERE, "scenarios", f"{name}.py")
    spec = importlib.util.spec_from_file_location(f"stack_scenario_{name}", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    SCENARIO = mod.Scenario()
    return mod


def init(api_keys=None):
    return None


def _text(content):
    """A message's text: a string, or the text parts of a list of parts; an image part (the plot the person asks about)
    becomes a marker line the scenario can see."""
    if isinstance(content, list):
        out = []
        for p in content:
            if isinstance(p, dict) and p.get("type") == "text":
                out.append(str(p.get("text") or ""))
            elif isinstance(p, dict) and p.get("type") in ("image_url", "image"):
                out.append("[IMAGE ATTACHED]")
        return "\n".join(out)
    return content or ""


def _split(messages):
    system = "\n".join(_text(m.get("content", "")) for m in messages if m.get("role") == "system")
    user = next((_text(m.get("content", "")) for m in reversed(messages) if m.get("role") == "user"), "")
    return system, user


def _tokens(s):
    return max(1, len(_text(s) if not isinstance(s, str) else s) // 4)


def plain_steps(user):
    """A run's steps in plain words, read off the call's prompt: two lines for every step it names - what the step set
    out to do, said back in its first words, and the first line it printed; for an attempt that did not run through,
    that nothing of it was kept; for the figures cell, its first caption. The first step's lines carry a number its
    record lacks (PLAIN_INVENTED): its line of what it did is that sentence alone, and its line of what it showed ends
    with it. The sentence is left out of both, so a walk sees a step that says the analyst's own words under Did, and
    the rest of what it showed."""
    out = []
    for k, (name, given) in enumerate(re.findall(r"^=== ((?:cell|turn) \d+) ===\n(.*?)(?=\n\n=== |\Z)", user, re.S | re.M)):
        part = lambda head: (re.search(r"^" + head + r"(.*)$", given, re.M) or [None, ""])[1].strip()     # noqa: E731
        did = PLAIN_DID + " ".join(part("SET OUT TO: ").split()[:8]).rstrip(".,;:") + "."
        if part("DREW:\n- "):
            did, showed = PLAIN_DREW, PLAIN_DRAWN + part("DREW:\n- ").rstrip(".") + "."
        elif part("FAILED WITH: ") or part("NOT RUN: "):
            showed = PLAIN_FAILED
        else:
            showed = PLAIN_SHOWED + (part("PRINTED:\n")[:120].rstrip(".") or "nothing") + "."
        out.append(f"=== {name} ===\nDID: {PLAIN_INVENTED.strip() if k == 0 else did}\nSHOWED: {showed}{PLAIN_INVENTED if k == 0 else ''}")
    return "\n".join(out)


def _reply(messages):
    if SCENARIO is None:
        raise RuntimeError("harness_models: no scenario loaded (call harness_models.load(name))")
    system, user = _split(messages)
    if system.startswith(PLAIN_SYSTEM):
        return "", plain_steps(user)
    thinking, text = SCENARIO.reply(system, user)
    return thinking or "", text or ""


CALL_REASONING = []            # what the dispatcher handed over for the last non-streaming call: [effort, reasoning models]
_wish = threading.local()      # whether the call about to be made is asked for its tokens (docs/TRAINING_DESIGN.md, section 14)


def set_token_capture(wanted):
    """The dispatcher's hand-off, as the vLLM adapter takes it: the next streamed call is asked for its tokens, or not."""
    _wish.tokens = bool(wanted)


def token_capture(messages, thinking, text):
    """What a server gives of a reply whose tokens were asked for, made up: an id for each token of the prompt and of the
    reply - the thinking, then the answer, as one run -, a probability for each of the reply's, the weights' version."""
    pt, ct = sum(_tokens(m.get("content", "")) for m in messages), _tokens(thinking) + _tokens(text)
    return {"prompt_token_ids": list(range(1000, 1000 + pt)), "completion_token_ids": list(range(5000, 5000 + ct)), "completion_logprobs": [-0.25] * ct,
            "weight_versions": {"scripted": "1"}, "capture_complete": pt > 0 and ct > 0}


def set_token_choices(wanted):
    """The dispatcher's hand-off for the page's token view (docs/TOKEN_VIEW_DESIGN.md), as the vLLM adapter takes it: the
    next streamed call is asked for so many of the model's choices at each token, or for none."""
    _wish.choices = int(wanted or 0)


def token_view(thinking, text, choices):
    """What the adapter notes of a reply whose choices were asked for, made up: the reply's words as its tokens - the
    thinking's, the one that ends the thinking, the answer's -, each with a share that goes by its length and that many
    choices, the written one first."""
    def rows(part, body, first):
        made = []
        for k, word in enumerate(re.findall(r"\s*\S+|\s+", body)):
            share = (0.97, 0.88, 0.62, 0.41)[len(word.strip()) % 4]
            others = [[word, math.log(share)]] + [[f" other{j}", math.log((1 - share) / 2 ** j)] for j in range(1, choices)]
            made.append([part, first + k, word, math.log(share), others])
        return made
    thought = rows("t", thinking, 5000)
    mark = [["", 5000 + len(thought), "", math.log(0.99), []]] if thought else []
    return {"tokens": thought + mark + rows("a", text, 5000 + len(thought) + len(mark)), "whole": bool(text)}


def set_reply_start(start):
    """The dispatcher's hand-off for a reply with a start (docs/TOKEN_VIEW_DESIGN.md, section 6), as the vLLM adapter takes
    it: what the next streamed reply begins with, or None."""
    _wish.start = start if isinstance(start, dict) else None


def written_on(start, thinking, text, choices):
    """What a server gives that writes a reply on from a start, made up: the start's tokens - those kept, then the one
    chosen in place of the one written - and after them the rest of the scripted reply, token for token as
    token_view() cuts it. Returns (the thinking, the text, the rows)."""
    at = len(start["kept"])
    rows = (list(start["kept"]) + [[start["part"], 9000 + at, start["chosen"][0], start["chosen"][1], start["choices"]]]
            + token_view(thinking, text, choices)["tokens"][at + 1:])
    return "".join(r[2] for r in rows if r[0] == "t"), "".join(r[2] for r in rows if r[0] == "a"), rows


def set_call_reasoning(effort, reasoning_models):
    """The dispatcher's hand-off for llm_call (2026-10-14): recorded, so the stack walks the real branch - the first
    live pass on 0149 failed in it on an attribute the units had planted by hand."""
    CALL_REASONING[:] = [effort, list(reasoning_models or [])]


def llm_call(messages, model, temperature, max_tokens, response_format=None, api_keys=None):
    t0 = time.time()
    thinking, text = _reply(messages)
    elapsed = max(0.01, time.time() - t0)
    pt = sum(_tokens(m.get("content", "")) for m in messages)
    ct = _tokens(thinking) + _tokens(text)
    return text, list(messages), pt, ct, pt + ct, round(elapsed, 3), round(ct / elapsed, 1)


def llm_stream(prompt_manager, log_and_call_manager, output_manager, chain_id, messages, model,
               temperature, max_tokens, tools=None, response_format=None, reasoning_models=None,
               reasoning_effort=None, api_keys=None, stop_event=None):
    t0 = time.time()
    thinking, text = _reply(messages)
    start, begun = getattr(_wish, "start", None), None
    if start:                                               # the reply goes on from a start: what is kept, the choice, then the scripted rest
        thinking, text, begun = written_on(start, thinking, text, getattr(_wish, "choices", 0))
    if PAUSE:
        waited = 0.0
        while waited < PAUSE and not (stop_event is not None and stop_event.is_set()):
            time.sleep(0.1); waited += 0.1
    stopped = False
    for body, thought in ((thinking, True), (text, False)):
        for i in range(0, len(body), CHUNK):
            if stop_event is not None and stop_event.is_set():
                stopped = True
                break
            output_manager.print_wrapper(body[i:i + CHUNK], end="", flush=True, chain_id=chain_id, thought=thought)
            time.sleep(DELAY)
        if stopped:
            break
    elapsed = max(0.01, time.time() - t0)
    pt = sum(_tokens(m.get("content", "")) for m in messages)
    ct = _tokens(thinking) + _tokens(text)
    if getattr(_wish, "tokens", False):
        from bambooai.models import prompt_cache            # here: the app is loaded after this module
        prompt_cache.record_meta(token_capture=token_capture(messages, thinking, text))
    if getattr(_wish, "choices", 0):
        from bambooai.models import prompt_cache
        prompt_cache.record_meta(token_view={"tokens": begun, "whole": bool(text), "start": start["record"]} if start else token_view(thinking, text, _wish.choices))
    if start:
        from bambooai.models import prompt_cache
        prompt_cache.record_meta(reply_start=start["record"])
    return text, list(messages), pt, ct, pt + ct, round(elapsed, 3), round(ct / elapsed, 1)
