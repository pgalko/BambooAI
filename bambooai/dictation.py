"""Dictation (2026-11-28, the product owner: a question is often easier said than typed, and with the Pathfinder
most of all, where the idea is not formed yet). What the person says into the query box's
microphone is written down by a speech model and put into the box as spoken.

The Dictation seat names the speech model and its provider; a configuration without the seat - every one written
before it existed - is read as DEFAULT: OpenAI's GPT Transcribe (2026-11-29; Whisper large v3 turbo until then, which
the first live takes showed writing down words nobody said - a "Thank you" before the question - and missing others). Speech is written down by OpenRouter's transcription endpoint: one request
with the recording, one reply with the words, the recording's length and what the request cost. A take costs what the
provider says it charged: the configuration holds no price for a speech model.

The recording is not kept: it goes to the provider with the request and is dropped. What the usage log keeps of a
take is its length, the words that came back and the cost (bambooai.py, dictate).
"""
import base64
import os
import time

import requests

SEAT = "Dictation"
DEFAULT = {"provider": "openrouter", "model": "openai/gpt-transcribe"}
KEYS = {"openrouter": "OPENROUTER_API_KEY"}      # the providers that write speech down, and the key of each
URL = "https://openrouter.ai/api/v1/audio/transcriptions"
SECONDS = 180                 # the longest take: the page stops a recording there and has what it holds written down
MAX_BYTES = 10 * 1024 * 1024  # a take of that length is under a megabyte at the bit rate the page asks for; a browser that records richer stays well under this
WAITING = 10                  # the takes that may wait for the model call they are logged with (bambooai.py): at most half a
                              # minute of the default model's price, were each of them three minutes long
TIMEOUT = 90                  # seconds the provider is given to answer
# what the provider calls the container a browser records in (MediaRecorder: webm in Chrome and Firefox, mp4 in Safari)
FORMATS = {"audio/webm": "webm", "audio/ogg": "ogg", "audio/mp4": "m4a", "audio/wav": "wav", "audio/mpeg": "mp3"}
# the provider's refusals a person can act on, in plain words; any other is said with its status and the provider's own words
REFUSED = {401: "The speech service refused the OpenRouter key.", 402: "The OpenRouter account is out of credit.",
           413: "The recording is too large for the speech service.", 429: "The speech service is busy. Try again in a moment."}


class Failed(Exception):
    """A take that was not written down. Its text is the reason, in words the page shows as they are."""


def seat_of(config):
    """The seat's details in this configuration: its own, or DEFAULT where the configuration has no such seat."""
    for item in (config or {}).get("agent_configs", []) or []:
        if item.get("agent") == SEAT:
            return item.get("details") or {}
    return DEFAULT


def _key(provider, api_keys):
    return (api_keys or {}).get(provider) or os.environ.get(KEYS[provider]) or ""


def unavailable(config, api_keys=None):
    """Why this configuration cannot write speech down, in a sentence; '' when it can: the seat's provider is one
    that does, the seat names a model, and the provider's key is set."""
    details = seat_of(config)
    provider = details.get("provider")
    if provider not in KEYS:
        return f"the {SEAT} seat's provider is {provider!r}; dictation runs on {' or '.join(KEYS)}"
    if not details.get("model"):
        return f"the {SEAT} seat names no model"
    if not _key(provider, api_keys):
        return f"{KEYS[provider]} is not set"
    return ""


def format_of(content_type):
    """The provider's name for a recording's format, from the content type the browser gave it ('audio/webm;codecs=opus');
    '' for one that is no recording a browser makes."""
    return FORMATS.get(str(content_type or "").split(";")[0].strip().lower(), "")


def send(key, body):
    """The provider's answer to one request: (the HTTP status, the reply read as JSON - {} where it is none). The one
    place that reaches the network: the tests and the local stack stand in for it."""
    reply = requests.post(URL, headers={"Authorization": f"Bearer {key}"}, json=body, timeout=TIMEOUT)
    try:
        data = reply.json()
    except ValueError:
        data = {}
    return reply.status_code, data if isinstance(data, dict) else {}


def transcribe(audio, fmt, config, api_keys=None):
    """A recording written down: {"text": the words - '' where nothing was heard, "seconds": the recording's length
    and "cost": what the request cost in dollars, both as the provider says them, "model", "elapsed"}. Raises Failed
    with the reason to show."""
    why = unavailable(config, api_keys)
    if why:
        raise Failed(f"Dictation is off: {why}.")
    details = seat_of(config)
    t0 = time.time()
    try:
        status, data = send(_key(details["provider"], api_keys),
                            {"model": details["model"], "input_audio": {"data": base64.b64encode(audio).decode("ascii"), "format": fmt}})
    except requests.RequestException as exc:
        raise Failed("The speech service could not be reached. Try again.") from exc
    if status != 200:
        error = data.get("error")
        said = str((error.get("message") if isinstance(error, dict) else error) or "no reason given")[:200]
        raise Failed(REFUSED.get(status) or f"The speech service answered with an error (HTTP {status}): {said}")
    usage = data.get("usage") if isinstance(data.get("usage"), dict) else {}
    return {"text": str(data.get("text") or "").strip(), "seconds": float(usage.get("seconds") or 0.0), "cost": float(usage.get("cost") or 0.0),
            "model": details["model"], "elapsed": round(time.time() - t0, 2)}
