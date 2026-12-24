"""vLLM: an OpenAI-compatible server the person runs (REMOTE_VLLM), typically on their own GPU.

Facts established against vLLM 0.30 serving Qwen3.8-27B (2026-10-02):
  * With --reasoning-parser the model's thinking streams as `delta.reasoning` (older servers and some
    models: `reasoning_content`), apart from `delta.content`; the final usage chunk counts it under
    completion_tokens_details.reasoning_tokens.
  * `reasoning_effort` is accepted in the request for models whose chat template takes it (Qwen3.8);
    thinking is switched off with chat_template_kwargs {"enable_thinking": false}.
  * A prompt longer than the server's --max-model-len is REJECTED (HTTP 400, "maximum context
    length"), not truncated - better than a daemon that drops the prompt's start, and worth a plain
    message instead of a traceback.
  * The server never bills: prices are the template's (zero for a local model).
  * A reply that reaches the seat's max_tokens ends on finish_reason "length" - the thinking counts against the same
    limit. The session is told, as the adapters for hosted providers tell it (2.10.0, docs/TRAINING_DESIGN.md
    decision 11): until then a reply cut in the middle of its answer was told only that it had no valid action.
  * A seat's `sampling` (2.10.0, docs/TRAINING_DESIGN.md section 4) goes to the server as it stands, in the request's
    extra body: the names in it are the server's (top_p, top_k, ...), and this file keeps no list of them.
  * What a call notes for the run log, and for the record of a run in training mode (bambooai/record.py): the
    request's settings as they went out, why the reply ended, how many of its tokens were thinking, and the name the
    server answered under.
  * A reply can be written on from tokens given (probed 2026-12-09, docs/TOKEN_VIEW_DESIGN.md sections 3 and 6):
    /tokenize, which stands beside /v1, gives a chat's prompt as the model's numbers, with the thinking control as
    the chat route reads it; /v1/completions takes numbers as its prompt and streams what the model writes after
    them, each token with its number, its rating and the highest-rated choices. That route has no reasoning parser:
    what it writes is thinking until the token that ends the thinking comes.
"""
import json
import os
import threading
import time
import urllib.error
import urllib.request
from types import SimpleNamespace
import openai
import tiktoken

from bambooai.models import prompt_cache, resilience
from bambooai.utils import StoppableStreamWrapper

from logger_config import get_logger
logger = get_logger(__name__)

# ── Per-model facts, handed over by the dispatcher (the routing precedent) ─────
_props_local = threading.local()


def set_model_properties(props):
    """The dispatcher's hand-off: this model's model_properties entry (or {}), per thread."""
    _props_local.props = dict(props) if props else {}


def _props():
    return getattr(_props_local, 'props', None) or {}


def set_seat_sampling(sampling):
    """The dispatcher's hand-off: the seat's `sampling` object (or None), per thread."""
    _props_local.sampling = dict(sampling) if isinstance(sampling, dict) else {}


def set_token_capture(wanted):
    """The dispatcher's hand-off: whether the call about to be made is asked for its tokens - the ids the model chose and how
    likely it rated each (docs/TRAINING_DESIGN.md, section 14). Per thread; off unless a runner's `--tokens` asks."""
    _props_local.capture = bool(wanted)


def set_token_choices(wanted):
    """The dispatcher's hand-off for the page's token view (docs/TOKEN_VIEW_DESIGN.md, section 4): how many of the model's
    highest-rated tokens the call about to be made is asked for at each place of its reply; 0, none. Per thread."""
    _props_local.choices = max(0, int(wanted or 0))


def set_reply_start(start):
    """The dispatcher's hand-off for a reply with a start (docs/TOKEN_VIEW_DESIGN.md, section 6): what the reply about to
    be asked for begins with (bambooai/token_view.py, start) - or None, which every other call says. Per thread."""
    _props_local.start = start if isinstance(start, dict) else None


def _with_tokens(params):
    """The request as it is, or - where the call's tokens are asked for - with `logprobs`, and vLLM's own
    `return_token_ids` in its extra body; where the token view asks for each token's choices, with `top_logprobs` too."""
    choices = getattr(_props_local, 'choices', 0)
    if not getattr(_props_local, 'capture', False) and not choices:
        return params
    return {**params, 'logprobs': True, **({'top_logprobs': choices} if choices else {}),
            'extra_body': {**params.get('extra_body', {}), 'return_token_ids': True}}


def _take_tokens(capture, chunk):
    """One piece of a stream, for the token capture: the prompt's ids come with the first piece; the completion's ids and
    the probability of each with every piece, the thinking and the answer as one run; the weights' versions where the
    server names them. A field is looked for on the piece and on its choice: servers differ in where they put it."""
    choice = chunk.choices[0] if getattr(chunk, 'choices', None) else None
    for holder in (h for h in (chunk, choice) if h is not None):
        if capture['prompt_token_ids'] is None and getattr(holder, 'prompt_token_ids', None):
            capture['prompt_token_ids'] = list(holder.prompt_token_ids)
        if getattr(holder, 'weight_versions', None) is not None:
            capture['weight_versions'] = holder.weight_versions
    if choice is not None:
        rated = getattr(getattr(choice, 'logprobs', None), 'content', None) or []
        capture['completion_token_ids'].extend(getattr(choice, 'token_ids', None) or [])
        capture['completion_logprobs'].extend(item.logprob for item in rated if getattr(item, 'logprob', None) is not None)    # a token without one leaves the counts apart


def _take_choices(view, choice, part):
    """One piece of a stream, for the page's token view: each token the piece brings as [part, number, text, logprob,
    choices]. `part` is what the piece carried: 't' the model's thinking, 'a' its answer, '' neither - the token that
    ends the thinking, the one that ends the turn. The choices are the server's highest-rated tokens at that place, each
    [text, logprob]. A token's number is kept where the piece gives as many numbers as rated tokens; else None."""
    ids = list(getattr(choice, 'token_ids', None) or [])
    rated = getattr(getattr(choice, 'logprobs', None), 'content', None) or []
    for i, item in enumerate(rated):
        tops = [[getattr(top, 'token', ''), getattr(top, 'logprob', None)] for top in (getattr(item, 'top_logprobs', None) or [])]
        view.append([part, ids[i] if len(ids) == len(rated) else None, getattr(item, 'token', ''), getattr(item, 'logprob', None), tops])


class NoStart(RuntimeError):
    """A reply could not be started from the tokens given. Its text is what the person is told."""


def _numbers(client, body):
    """What the server's own /tokenize gives for `body` - a text, or a chat's messages as the model's template writes
    them out - as the model's numbers. The route stands beside /v1 and the client has no call for it: it is asked as
    the probe of 2026-12-09 asked it, with the client's address and key."""
    root = str(client.base_url).rstrip('/')
    request = urllib.request.Request((root[:-3] if root.endswith('/v1') else root) + '/tokenize', data=json.dumps(body).encode('utf-8'),
                                     headers={'Content-Type': 'application/json', 'Authorization': f'Bearer {client.api_key}'})
    try:
        with urllib.request.urlopen(request, timeout=120) as answer:
            return list(json.loads(answer.read().decode('utf-8')).get('tokens') or [])
    except urllib.error.HTTPError as exc:                       # the server's refusal, with what it said
        raise NoStart(f"The model's server gave no numbers to start a reply from (HTTP {exc.code}: {exc.read().decode('utf-8', 'replace')[:200]}).") from exc
    except (OSError, ValueError, AttributeError) as exc:        # not reached, or an answer that is no JSON object
        raise NoStart(f"The model's server gave no numbers to start a reply from ({str(exc)[:200]}).") from exc


def _begun(start, number):
    """What a reply with a start begins with, the chosen token's number known: (its rows - the kept tokens, then the
    chosen one with the part it stands in -, the thinking's text, the answer's text, whether the thinking is still
    open). A choice that is the token which ended the thinking closes it, and is text of neither part."""
    part = '' if start.get('ends') and number == start['ends'][0] else start['part']
    rows = list(start['kept']) + [[part, number, start['chosen'][0], start['chosen'][1], start['choices']]]
    return rows, ''.join(row[2] for row in rows if row[0] == 't'), ''.join(row[2] for row in rows if row[0] == 'a'), part == 't'


def _piece(reasoning=None, content=None, finish=None, rated=(), ids=(), usage=None, model=None):
    """A piece as a chat's stream brings it, made here: its text as thinking or as answer, and its tokens."""
    choice = SimpleNamespace(delta=SimpleNamespace(content=content, reasoning=reasoning, tool_calls=None), finish_reason=finish,
                             logprobs=SimpleNamespace(content=list(rated)), token_ids=list(ids))
    return SimpleNamespace(choices=[choice], usage=usage, model=model)


def _written_on(stream, thought, said, thinking, ends, wanted):
    """A reply that goes on from a start, as the pieces a chat's stream brings. First what the start holds - `thought`,
    the thinking's text, and `said`, the answer's -, once the server has begun to write: the wait for its first piece
    stays the stream guard's unbounded one. Then what the completions route writes, piece by piece. That route knows
    no thinking: where `thinking` is still open, what comes is thinking until the token that ended the thinking in
    the reply the start is from (`ends`: its number and its text), and answer after it; that token's own text is
    neither. Each token keeps its rating and its `wanted` highest-rated choices, in the chat route's form."""
    def best(tops, at):
        rated = sorted((tops[at] or {}).items(), key=lambda c: -c[1] if isinstance(c[1], (int, float)) else float('inf')) if at < len(tops) else []
        return [SimpleNamespace(token=text, logprob=logprob) for text, logprob in rated[:wanted]]

    ends, first = ends or [None, ''], True
    for piece in stream:
        if first:
            first = False
            if thought:
                yield _piece(reasoning=thought)
            if said:
                yield _piece(content=said)
        choice = piece.choices[0] if getattr(piece, 'choices', None) else None
        if choice is None:                                      # the last piece: the server's counts
            yield piece
            continue
        text, ids, rated = getattr(choice, 'text', None) or '', list(getattr(choice, 'token_ids', None) or []), getattr(choice, 'logprobs', None)
        tokens, ratings, tops = (list(getattr(rated, name, None) or []) for name in ('tokens', 'token_logprobs', 'top_logprobs'))
        content = [SimpleNamespace(token=token, logprob=ratings[at] if at < len(ratings) else None, top_logprobs=best(tops, at)) for at, token in enumerate(tokens)]
        if not thinking:
            reasoning, answer = '', text
        elif ends[0] is not None and ends[0] in ids:            # the token that ends the thinking: its own text is neither
            thinking = False
            reasoning, _, answer = text.partition(ends[1]) if ends[1] and ends[1] in text else (text, '', '')
        else:
            reasoning, answer = text, ''
        yield _piece(reasoning or None, answer or None, getattr(choice, 'finish_reason', None), content, ids,
                     getattr(piece, 'usage', None), getattr(piece, 'model', None))


def _with_sampling(params):
    """The request with the seat's `sampling` in its extra body, as it stands - but for the fields the request sets
    itself and the thinking control, which have keys of their own on the seat's line and are not read from it."""
    own = set(params) | {'reasoning_effort', 'chat_template_kwargs'}
    body = {**{k: v for k, v in (getattr(_props_local, 'sampling', None) or {}).items() if k not in own}, **params.get('extra_body', {})}
    return {**params, 'extra_body': body} if body else params


def _as_sent(params):
    """The request's settings as they went out: what stands beside the model and the messages - or the prompt, where a
    reply is written on from numbers -, the extra body's fields among it, as the server reads them."""
    return {**{k: v for k, v in params.items() if k not in ('model', 'messages', 'prompt', 'stream', 'stream_options', 'extra_body')}, **params.get('extra_body', {})}


# Transport trouble the dispatcher re-asks the turn for (5 / 10 / 20 s): the server unreachable,
# a stalled connection, a 5xx while it reloads, or a 429 while it is saturated.
TRANSPORT_ERRORS = tuple(t for t in (getattr(openai, 'APIConnectionError', None), getattr(openai, 'APITimeoutError', None),
                                     getattr(openai, 'InternalServerError', None), getattr(openai, 'RateLimitError', None)) if t)


def _effort_for(model, reasoning_effort):
    """What to send for the seat's effort: ('off', None) to switch thinking off, ('effort', name) to
    pass reasoning_effort (the model's own level name when it lists them, the nearest otherwise),
    or (None, None) to send nothing."""
    effort = (reasoning_effort or '').strip().lower()
    if not effort:
        return None, None
    if effort in ('none', 'off', 'false', '0'):
        return 'off', None
    levels = [str(x).lower() for x in (_props().get('reasoning_efforts') or []) if str(x).lower() != 'none']
    if not levels or effort in levels:
        return 'effort', effort
    order = ['minimal', 'low', 'medium', 'high', 'xhigh', 'max']
    if effort in order:                                    # fold an alias the model lacks to its nearest level
        rank = order.index(effort)
        # the nearest level by rank; on a tie the higher one (Qwen3.8 documents high as xhigh)
        return 'effort', sorted((abs(order.index(l) - rank) if l in order else 99, -(order.index(l) if l in order else -1), l) for l in levels)[0][2]
    return 'effort', effort


def _reasoning_kwargs(model, reasoning_models, reasoning_effort):
    """The request fields that control thinking, for a model the template marks as reasoning."""
    if not reasoning_models or model not in reasoning_models:
        return {}
    kind, value = _effort_for(model, reasoning_effort)
    if kind == 'off':
        return {'extra_body': {'chat_template_kwargs': {'enable_thinking': False}}}
    if kind == 'effort':
        return {'reasoning_effort': value}
    return {}


def _explain(exc):
    """An API error from the server, read for the person."""
    text = str(exc)
    if 'maximum context length' in text or 'max_model_len' in text or 'context length' in text:
        return (f"The prompt does not fit the server's context: {text[:300]}. Raise --max-model-len on the vLLM "
                f"server, or lower this seat's max_tokens; the analyst needs the contract and the cells so far.")
    if isinstance(exc, getattr(openai, 'NotFoundError', ())):
        return f"The server has no such model: {text[:200]}. The seat's model must match --served-model-name (GET /v1/models lists it)."
    return f"vLLM API error: {text[:300]}"


def _preflight(output_manager, chain_id, model, prompt_tokens, max_tokens):
    """The server rejects a prompt longer than its context; say so before sending, when the template
    declares the context (model_properties.context_window) and the sum cannot fit."""
    ctx = _props().get('context_window')
    try:
        ctx = int(ctx) if ctx else None
    except (TypeError, ValueError):
        ctx = None
    if ctx and prompt_tokens and prompt_tokens + int(max_tokens or 0) > ctx:
        msg = (f"About {prompt_tokens:,} prompt tokens plus {int(max_tokens or 0):,} for the answer exceed the "
               f"{ctx:,}-token context declared for {model}: the server will refuse. Raise --max-model-len "
               f"(and context_window in the template), or lower this seat's max_tokens.")
        logger.warning(msg)
        try:
            output_manager.display_system_messages(f"WARNING: {msg}")
        except Exception:                                   # noqa: BLE001
            pass


def init(api_keys=None):
    """
    Initialize VLLM client with configuration precedence:
    1. Use api_keys['vllm_host'] if available for remote VLLM
    2. Fall back to REMOTE_VLLM environment variable
    3. Default to localhost:8000 if neither is set
    """
    
    openai_api_key = os.environ.get('VLLM_API_KEY') or "EMPTY"  # a server started with --api-key wants it; others ignore it
    
    # Determine VLLM host
    vllm_host = os.environ.get('REMOTE_VLLM')
    
    if vllm_host:
        # Use remote VLLM host
        base_url = vllm_host if vllm_host.startswith('http') else f"http://{vllm_host}"
        base_url = base_url.rstrip('/')  # "http://host:8000/v1/" would otherwise become ".../v1//v1" (404)
        if not base_url.endswith('/v1'):
            base_url = f"{base_url}/v1"
    else:
        # Default to localhost
        base_url = "http://localhost:8000/v1"
    
    # The read timeout is unbounded: a local model may evaluate a 30k-token prompt for minutes before its
    # first token; the stream is guarded instead (three phases - unbounded first chunk, an idle deadline
    # once output began, a tail deadline after finish - the same guard the OpenRouter adapter uses).
    # The timeout is made with the client's own class. Until 2.10.1 it was made with httpx's: the client has been
    # built on httpx2 since its 3.0, httpx2 refuses another library's timeout since its 2.17, and on a fresh
    # install the client could not be built (tests/analyst/test_adapter_clients.py builds it).
    return openai.OpenAI(api_key=openai_api_key, base_url=base_url, max_retries=0,
                         timeout=openai.Timeout(connect=30.0, read=None, write=120.0, pool=None))

def llm_call(messages: str, model: str, temperature: str, max_tokens: str, response_format: str = None, api_keys=None):  
    """
    Make a call to VLLM's API with api_keys dictionary support
    """
    openai_client = init(api_keys)
    params = {'model': model, 'messages': messages, 'temperature': temperature, 'max_tokens': max_tokens,
              'extra_body': {'chat_template_kwargs': {'enable_thinking': False}}}   # a utility call: no thinking
    if response_format:
        params['response_format'] = response_format
    params = _with_sampling(params)

    try:
        start_time = time.time()
        response = openai_client.chat.completions.create(**params)
    except openai.RateLimitError:
        time.sleep(10)
        start_time = time.time()
        # the same request: until 2.10.0 the second try went out without the thinking control, and so would have thought
        response = openai_client.chat.completions.create(**params)
    elapsed_time = time.time() - start_time

    choice = response.choices[0]
    content = (choice.message.content or "").strip()           # a reply cut before any answer has no text
    finish = getattr(choice, 'finish_reason', None)
    resilience.record_request(reasoning_effort="none", max_tokens=max_tokens)
    prompt_cache.record_meta(request=_as_sent(params), finish_reason=finish, model_version=getattr(response, 'model', None))
    if finish == 'length':
        resilience.report_truncation(model, max_tokens)
    prompt_tokens = response.usage.prompt_tokens
    completion_tokens = response.usage.completion_tokens
    total_tokens = response.usage.total_tokens

    prompt_tokens_used = prompt_tokens
    completion_tokens_used = completion_tokens
    total_tokens_used = total_tokens
    if elapsed_time > 0:
        tokens_per_second = completion_tokens_used / elapsed_time
    else:
        tokens_per_second = 0

    return content, messages, prompt_tokens_used, completion_tokens_used, total_tokens_used, elapsed_time, tokens_per_second

def llm_stream(prompt_manager, log_and_call_manager, output_manager, chain_id: str, messages: str, model: str,
               temperature: str, max_tokens: str, tools: str = None, response_format: str = None,
               reasoning_models: list = None, reasoning_effort: str = "medium", api_keys=None,
               stop_event: threading.Event = None):  
    """
    Stream responses from VLLM's API, stoppable. `tools` is the Web Search seat's: this adapter runs no search, and
    takes none.
    """
    collected_chunks = []
    collected_messages = []
    usage_prompt = usage_completion = 0                          # the server's counts, from the final chunk
    usage_reasoning = None                                       # ... how many of the completion tokens were thinking, where it says
    finish = served = None                                       # why the reply ended ("length": cut at the max tokens); the name the server answered under
    sent = {}                                                    # the thinking control, and the settings, as the request carried them
    start = getattr(_props_local, 'start', None)                 # a reply with a start (set_reply_start): None for every other call
    begun = []                                                   # ... the rows of what it begins with: the kept tokens, then the chosen one
    wanted = getattr(_props_local, 'choices', 0)                 # how many choices the token view asks for at each token; 0: none
    # the reply's tokens, where they are asked for: None otherwise, and the request is then exactly what it always was.
    # A run's capture is of a reply the model wrote from its first token: none is made of a reply with a start
    capture = {'prompt_token_ids': None, 'completion_token_ids': [], 'completion_logprobs': [], 'weight_versions': None} if getattr(_props_local, 'capture', False) and not start else None
    view = [] if wanted else None                                # the token view's rows, where it asks: each token with its choices

    openai_client = init(api_keys)
    

    from bambooai.models.openrouter_models import _tail_guarded, _reasoning_delta_text   # the same wire protocol, the same guard

    def get_response(model, messages, temperature, max_tokens, response_format):
        """One streaming request to the server, with exact usage at the end, the seat's thinking control,
        and the three-phase guard around the stream."""
        params = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": True,
            "stream_options": {"include_usage": True},
        }
        control = _reasoning_kwargs(model, reasoning_models, reasoning_effort)
        params.update(control)
        if response_format:
            params["response_format"] = response_format
        params = _with_tokens(_with_sampling(params))
        sent.update(effort=control.get('reasoning_effort'), off='extra_body' in control, request=_as_sent(params))
        logger.info(f"vllm: {model} effort={sent['effort']} thinking_off={sent['off']} max_tokens={max_tokens}")
        return _tail_guarded(openai_client.chat.completions.create(**params), output_manager, chain_id)

    def get_started(model, messages, temperature, max_tokens):
        """One streaming request that writes a reply on from its start (docs/TOKEN_VIEW_DESIGN.md, section 6): the prompt
        as the server's numbers - the messages through the model's template, with the seat's thinking control -, the
        start's numbers after it, to the completions route, under the seat's sampling. The reply's limit is the seat's,
        less what the start holds. A choice the server does not read as one token cannot be gone on from, nor one that
        is the token the first reply ended with: after it the model has nothing of the turn to write."""
        control = _reasoning_kwargs(model, reasoning_models, reasoning_effort)
        prompt = _numbers(openai_client, {'model': model, 'messages': messages, 'add_generation_prompt': True,
                                          **{k: v for k, v in control.items() if k != 'extra_body'}, **control.get('extra_body', {})})
        chosen = _numbers(openai_client, {'model': model, 'prompt': start['chosen'][0], 'add_special_tokens': False})
        if not prompt or len(chosen) != 1:
            raise NoStart("The model's server gave no numbers for the prompt: the reply cannot be started." if not prompt
                          else f"The model's server reads the choice {start['chosen'][0]!r} as {len(chosen)} tokens, not one: it cannot be gone on from.")
        if start.get('stops') is not None and chosen[0] == start['stops']:
            raise NoStart("This choice is the token that ends the reply: there is nothing to write on from it.")
        rows, thought, said, still = _begun(start, chosen[0])
        params = _with_sampling({'model': model, 'prompt': prompt + [row[1] for row in rows], 'temperature': temperature,
                                 'max_tokens': max(1, int(max_tokens) - len(rows)), 'stream': True, 'stream_options': {'include_usage': True},
                                 **({'logprobs': wanted} if wanted else {})})
        params = {**params, 'extra_body': {**params.get('extra_body', {}), 'return_token_ids': True}}
        sent.update(effort=control.get('reasoning_effort'), off='extra_body' in control, request=_as_sent(params))
        begun.extend(rows)
        logger.info(f"vllm: {model} a reply written on from {len(rows)} tokens after a prompt of {len(prompt)}; effort={sent['effort']} thinking_off={sent['off']}")
        return _tail_guarded(_written_on(openai_client.completions.create(**params), thought, said, still, start.get('ends'), wanted), output_manager, chain_id)
    
    try:
        start_time = time.time()
        
        # Tiktoken encoding for token counting
        encoding = tiktoken.encoding_for_model("gpt-4")
        tokens_per_message = 3
        tokens_per_name = 1
        
        # Count initial prompt tokens
        prompt_tokens_used = 0
        for message in messages:
            prompt_tokens_used += tokens_per_message
            for key, value in message.items():
                if isinstance(value, str):
                    prompt_tokens_used += len(encoding.encode(value))
                if key == "name":
                    prompt_tokens_used += tokens_per_name
        prompt_tokens_used += 3  # reply primer
        _preflight(output_manager, chain_id, model, prompt_tokens_used, max_tokens)
        
        raw_stream = get_started(model, messages, temperature, max_tokens) if start else get_response(model, messages, temperature, max_tokens, response_format)
        if view is not None:
            view.extend(begun)                                  # a start's tokens stand first, as they were kept
        stoppable_stream = StoppableStreamWrapper(raw_stream, stop_event)

        for chunk in stoppable_stream:
            collected_chunks.append(chunk)
            if capture is not None:
                _take_tokens(capture, chunk)
            served = getattr(chunk, 'model', None) or served
            chunk_usage = getattr(chunk, 'usage', None)
            if chunk_usage:                                     # the final chunk: the server's own counts
                usage_prompt = getattr(chunk_usage, 'prompt_tokens', 0) or 0
                usage_completion = getattr(chunk_usage, 'completion_tokens', 0) or 0
                details = getattr(chunk_usage, 'completion_tokens_details', None)
                usage_reasoning = (getattr(details, 'reasoning_tokens', 0) or 0) if details else None
                
            if chunk.choices and len(chunk.choices) > 0:
                finish = getattr(chunk.choices[0], 'finish_reason', None) or finish     # "length": the reply hit max_tokens; the thinking counts against it too
                delta = chunk.choices[0].delta
                reasoning_text = _reasoning_delta_text(delta) if delta else None
                if reasoning_text:                              # the model's thinking: the pane's reasoning block, never the answer
                    output_manager.print_wrapper(reasoning_text, end='', flush=True, chain_id=chain_id, thought=True)
                if view is not None:                            # the piece's tokens, marked by what the piece carried
                    _take_choices(view, chunk.choices[0], 't' if reasoning_text else 'a' if delta and delta.content else '')
                    
                # Handle content
                if delta and delta.content:
                    collected_messages.append(delta.content)
                    output_manager.print_wrapper(delta.content, end='', flush=True, chain_id=chain_id)

        end_time = time.time()
        elapsed_time = end_time - start_time
        
        output_manager.print_wrapper("", chain_id=chain_id)
        
        # Get the complete text received
        full_reply_content = ''.join([m for m in collected_messages])
        
        # Count completion tokens - the server's own counts when the usage chunk came (thinking included)
        if usage_prompt or usage_completion:
            prompt_tokens_used = usage_prompt or prompt_tokens_used
            completion_tokens_used = usage_completion
            if usage_reasoning:
                logger.info(f"vllm: {model} reasoning tokens {usage_reasoning} of {usage_completion} completion tokens")
        else:
            completion_tokens_used = len(encoding.encode(full_reply_content))
        
        # Calculate total tokens
        total_tokens_used = prompt_tokens_used + completion_tokens_used
        
        if elapsed_time > 0:
            tokens_per_second = completion_tokens_used / elapsed_time
        else:
            tokens_per_second = 0
        
    except openai.APIError as e:
        explanation = _explain(e)
        output_manager.display_system_messages(explanation)
        logger.warning(explanation)
        raise
    except NoStart as e:                                        # a reply that could not be started: said as it is
        output_manager.display_system_messages(str(e))
        logger.warning(str(e))
        raise
    except Exception as e:
        if isinstance(e, StopIteration) and "cleanup request" in str(e):
            output_manager.display_system_messages("INFO: The process was stopped by the server.")
            # Return partial results
            full_reply_content = ''.join([m for m in collected_messages])
            elapsed_time = time.time() - start_time if 'start_time' in locals() else 0
            completion_tokens_used = len(encoding.encode(full_reply_content))
            total_tokens_used = prompt_tokens_used + completion_tokens_used
            tokens_per_second = completion_tokens_used / elapsed_time if elapsed_time > 0 else 0
        else:
            output_manager.display_system_messages(f"Unexpected error: {str(e)}")
            raise

    # what the request went out with, for the log: the level as the server got it (none: thinking off), the word asked
    # for where the two differ; nothing of the kind for a model that is sent no thinking control
    went = "none" if sent.get('off') else sent.get('effort')
    resilience.record_request(reasoning_effort=went, max_tokens=max_tokens, requested=reasoning_effort if went else None)
    prompt_cache.record_meta(request=sent.get('request'), finish_reason=finish, reasoning_tokens=usage_reasoning, model_version=served)
    if capture is not None:                                     # whole when the prompt's ids are there and the three counts agree: ids, probabilities, the server's own
        capture['capture_complete'] = bool(capture['prompt_token_ids']) and len(capture['completion_token_ids']) == len(capture['completion_logprobs']) == usage_completion > 0
        prompt_cache.record_meta(token_capture=capture)
    if view is not None:                                        # whole when every token the server counted came with its rating; a start's are not the server's
        prompt_cache.record_meta(token_view={'tokens': view, 'whole': len(view) - len(begun) == usage_completion > 0, **({'start': start['record']} if start else {})})
    if start:                                                   # for the run log and a run's record: the reply is not the model's own from its first token
        prompt_cache.record_meta(reply_start=start['record'])
    if finish == 'length':                                      # the page's line, the log, and `truncated` for the session
        resilience.report_truncation(model, max_tokens, output_manager, chain_id)
    return full_reply_content, messages, prompt_tokens_used, completion_tokens_used, total_tokens_used, elapsed_time, tokens_per_second