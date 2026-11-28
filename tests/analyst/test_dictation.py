"""Dictation (0370): what the person says into the query box's microphone, written down by the Dictation seat's speech
model (bambooai/dictation.py). The seat and when dictation can run; the format a browser's recording is named by; the
one request and what is read back from its reply; the refusals in plain words; a take's cost on the records; the seat
in the template and the sample, and the pricing check that leaves it alone. No network: the provider's answer is
scripted. The host and the routes are in test_app_path.py, the page in test_dictation.js and tests/e2e/test_stack.py."""
import base64
import json
import os
import sys
import tempfile
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [HERE, ROOT, os.path.join(ROOT, "web_app")]
import _stubs  # noqa: F401,E402

WORK = tempfile.mkdtemp(prefix="dictation_")
os.chdir(WORK)
for _k in ("AUTH_MODE", "OPENROUTER_API_KEY"):
    os.environ.pop(_k, None)

import requests                                                  # noqa: E402
from bambooai import dictation as D, log_manager, web_search     # noqa: E402
from bambooai.models import ModelManager                         # noqa: E402

passed, failed = [], []


def check(name, cond, detail=""):
    (passed if cond else failed).append(name)
    print(("  ok   " if cond else "  FAIL ") + name + ("" if cond else f"  <- {detail}"))


def why_not(fn):
    """The reason a call gives for failing, or None when it does not fail."""
    try:
        fn()
    except D.Failed as exc:
        return str(exc)
    return None


WHISPER = "openai/whisper-large-v3-turbo"
OWN = {"agent_configs": [{"agent": "Analyst", "details": {"model": "vendor/analyst", "provider": "openrouter"}},
                         {"agent": "Dictation", "details": {"model": "vendor/speech", "provider": "openrouter"}}]}
NONE = {"agent_configs": [{"agent": "Analyst", "details": {"model": "vendor/analyst", "provider": "openrouter"}}]}
ELSEWHERE = {"agent_configs": [{"agent": "Dictation", "details": {"model": "vendor/speech", "provider": "anthropic"}}]}
NAMELESS = {"agent_configs": [{"agent": "Dictation", "details": {"provider": "openrouter"}}]}
KEY = {"openrouter": "key-1"}

# ---------------------------------------------------------------------------------- the seat, and when dictation can run
check("the seat: a configuration's own, and for one without the seat - every one written before it - Whisper large v3 turbo on OpenRouter",
      D.seat_of(OWN) == {"model": "vendor/speech", "provider": "openrouter"} and D.seat_of(NONE) == D.seat_of({}) == D.seat_of(None) == {"provider": "openrouter", "model": WHISPER},
      (D.seat_of(OWN), D.seat_of(NONE)))
with mock.patch.dict(os.environ, {"OPENROUTER_API_KEY": "from-the-environment"}):
    by_env = [D.unavailable(NONE), D.unavailable(OWN)]
check("dictation can run where the seat's provider has its key - given, or in the environment; without the key it says which is missing",
      D.unavailable(NONE, KEY) == "" and D.unavailable(OWN, KEY) == "" and by_env == ["", ""] and D.unavailable(NONE) == D.unavailable(NONE, {"openrouter": ""}) == "OPENROUTER_API_KEY is not set",
      (D.unavailable(NONE, KEY), by_env, D.unavailable(NONE)))
check("... and not on a provider that writes no speech down, nor with a seat that names no model: each said in a sentence",
      D.unavailable(ELSEWHERE, KEY) == "the Dictation seat's provider is 'anthropic'; dictation runs on openrouter" and D.unavailable(NAMELESS, KEY) == "the Dictation seat names no model",
      (D.unavailable(ELSEWHERE, KEY), D.unavailable(NAMELESS, KEY)))
check("a recording's format, as the provider names it, from the content type the browser gives: webm from Chrome and Firefox, m4a for Safari's mp4, ogg; the codec and the case aside; "
      "nothing for what is no recording",
      [D.format_of(t) for t in ("audio/webm;codecs=opus", "audio/webm", "Audio/MP4; codecs=mp4a.40.2", "audio/ogg; codecs=opus", "audio/wav", "audio/mpeg")] == ["webm", "webm", "m4a", "ogg", "wav", "mp3"]
      and [D.format_of(t) for t in ("application/json", "text/plain", "video/webm", "", None)] == [""] * 5, [D.format_of(t) for t in ("audio/webm;codecs=opus", "Audio/MP4; codecs=mp4a.40.2", "video/webm")])
check("the limits: a take of three minutes at most, ten megabytes, and thirty takes waiting to be logged", (D.SECONDS, D.MAX_BYTES, D.WAITING) == (180, 10 * 1024 * 1024, 30), (D.SECONDS, D.MAX_BYTES, D.WAITING))

# ---------------------------------------------------------------------------------- the request, and what is read back
AUDIO = b"\x1aE\xdf\xa3 a recording of the field trial's question"
sent = []


def answering(status, data):
    def send(key, body):
        sent.append((key, body))
        return status, data
    return send


REPLY = {"text": "  Does the watering regime still matter once the soil is allowed for?\n", "usage": {"seconds": 14.2, "cost": 0.0000426, "total_tokens": 0}}
with mock.patch.object(D, "send", answering(200, REPLY)):
    take, take_default = D.transcribe(AUDIO, "webm", OWN, KEY), D.transcribe(AUDIO, "m4a", NONE, KEY)
check("one request: the seat's model, the recording in base64 with its format, sent with the provider's key - and nothing else",
      sent[0] == ("key-1", {"model": "vendor/speech", "input_audio": {"data": base64.b64encode(AUDIO).decode("ascii"), "format": "webm"}})
      and sent[1][1]["model"] == WHISPER and sent[1][1]["input_audio"]["format"] == "m4a" and len(sent) == 2, sent[0])
check("what is read back: the words without the blanks around them, the recording's length and the cost as the provider says them, the model, and how long the request took",
      take["text"] == "Does the watering regime still matter once the soil is allowed for?" and take["seconds"] == 14.2 and take["cost"] == 0.0000426 and take["model"] == "vendor/speech"
      and 0 <= take["elapsed"] < 5 and set(take) == {"text", "seconds", "cost", "model", "elapsed"} and take_default["model"] == WHISPER, take)
with mock.patch.object(D, "send", answering(200, {"text": "  "})):
    silent = D.transcribe(AUDIO, "webm", NONE, KEY)
with mock.patch.object(D, "send", answering(200, {"usage": "none"})):
    bare = D.transcribe(AUDIO, "webm", NONE, KEY)
check("nothing heard is a take with no words, not a failure; a reply without the usage is read as no length and no cost",
      (silent["text"], silent["seconds"], silent["cost"]) == ("", 0.0, 0.0) and (bare["text"], bare["seconds"], bare["cost"]) == ("", 0.0, 0.0), (silent, bare))

# ---------------------------------------------------------------------------------- the refusals, in plain words
def refused(status, data):
    with mock.patch.object(D, "send", answering(status, data)):
        return why_not(lambda: D.transcribe(AUDIO, "webm", NONE, KEY))


told = [refused(401, {"error": {"message": "No auth credentials found"}}), refused(402, {}), refused(413, {}), refused(429, {"error": {"message": "rate limited"}})]
check("the provider's refusals a person can act on are said in plain words: the key, the credit, the size, a busy service",
      told == ["The speech service refused the OpenRouter key.", "The OpenRouter account is out of credit.", "The recording is too large for the speech service.",
               "The speech service is busy. Try again in a moment."], told)
other = [refused(500, {"error": {"message": "upstream timed out " + "x" * 400}}), refused(503, {"error": "overloaded"}), refused(400, {})]
check("any other is said with its status and the provider's own words, cut short; with no words, that none were given",
      other[0].startswith("The speech service answered with an error (HTTP 500): upstream timed out xxx") and len(other[0]) == len("The speech service answered with an error (HTTP 500): ") + 200
      and other[1] == "The speech service answered with an error (HTTP 503): overloaded" and other[2] == "The speech service answered with an error (HTTP 400): no reason given", other)
n_sent = len(sent)
with mock.patch.object(D, "send", side_effect=requests.ConnectionError("no route")):
    away = why_not(lambda: D.transcribe(AUDIO, "webm", NONE, KEY))
off = [why_not(lambda: D.transcribe(AUDIO, "webm", NONE)), why_not(lambda: D.transcribe(AUDIO, "webm", ELSEWHERE, KEY))]
check("a service that cannot be reached is said so; where dictation cannot run the reason is given and nothing is sent",
      away == "The speech service could not be reached. Try again." and off == ["Dictation is off: OPENROUTER_API_KEY is not set.",
                                                                                 "Dictation is off: the Dictation seat's provider is 'anthropic'; dictation runs on openrouter."]
      and len(sent) == n_sent, (away, off))


# ---------------------------------------------------------------------------------- the one place that reaches the network
class Reply:
    def __init__(self, status, data):
        self.status_code, self.data = status, data

    def json(self):
        if isinstance(self.data, Exception):
            raise self.data
        return self.data


posted = []


def post(url, **kw):
    posted.append((url, kw))
    return replies.pop(0)


replies = [Reply(200, {"text": "ok"}), Reply(502, ValueError("not JSON")), Reply(200, ["a", "list"])]
with mock.patch.object(requests, "post", post):
    got = [D.send("key-1", {"model": "m"}), D.send("key-1", {}), D.send("key-1", {})]
check("send(): one POST to OpenRouter's transcription address, the key as a bearer token, the body as JSON, ninety seconds to answer; it returns the status and the reply - "
      "nothing where the reply is no JSON object",
      posted[0] == ("https://openrouter.ai/api/v1/audio/transcriptions", {"headers": {"Authorization": "Bearer key-1"}, "json": {"model": "m"}, "timeout": 90})
      and got == [(200, {"text": "ok"}), (502, {}), (200, {})], (posted[0], got))

# ---------------------------------------------------------------------------------- a take's cost on the records
class Store:
    def __init__(self):
        self.rows = []

    def is_available(self):
        return True

    def insert_usage_with_chain(self, row, thread_id):
        self.rows.append(dict(row, thread=thread_id))
        return True


store = Store()
log = log_manager.LogAndCallManager({"vendor/analyst": {"prompt_tokens": 0.001, "completion_tokens": 0.004}}, user_id="u_takes", thread_id="t1")
log.supabase_client = store
MESSAGE = [{"role": "user", "content": "<a recording of 133 seconds, not kept>"}]
with mock.patch.dict(os.environ, {"AUTH_MODE": "single"}):
    log.write_to_log("Dictation", "c1", "2026-11-28 10:00:00", WHISPER, MESSAGE, "Does regime B still lead on clay?", 0, 0, 0, 1.3, 0, audio_fee=0.000399)
    log.write_to_log("Analyst", "c1", "2026-11-28 10:00:05", "vendor/analyst", [{"role": "user", "content": "q"}], "reply", 1000, 500, 1500, 2.0, 250.0)
    log.write_to_log("Dictation", "c2", "2026-11-28 10:01:00", WHISPER, MESSAGE, "", 0, 0, 0, 0.4, 0, audio_fee=-1)
entries = json.load(open(log.run_log_file_path, encoding="utf-8"))
check("a take in the run log: the Dictation seat's entry under its chain, the words that came back, the note that stands for the recording, no tokens, and the provider's fee as its whole "
      "cost; a call of another seat carries no such fee",
      [(e["agent"], e["chain_id"]) for e in entries] == [("Dictation", "c1"), ("Analyst", "c1"), ("Dictation", "c2")] and entries[0]["model"] == WHISPER
      and entries[0]["content"] == "Does regime B still lead on clay?" and entries[0]["messages"] == MESSAGE and entries[0]["total_tokens"] == 0
      and entries[0]["audio_fee"] == entries[0]["cost"] == 0.000399 and entries[1]["audio_fee"] == 0.0 and abs(entries[1]["cost"] - 0.003) < 1e-12, entries[0])
check("... in the chain's running cost with the calls beside it, and in the usage table as the row's cost - to the four places a row keeps; a fee below zero is none",
      abs(log.token_summary["c1"]["total_cost"] - 0.003399) < 1e-12 and [(r["agent"], r["cost"], r["search_fee"], r["image_fee"]) for r in store.rows[:2]] == [("Dictation", 0.0004, 0.0, 0.0), ("Analyst", 0.003, 0.0, 0.0)]
      and "audio_fee" not in store.rows[0] and entries[2]["cost"] == entries[2]["audio_fee"] == 0.0 and store.rows[2]["cost"] == 0.0, (log.token_summary.get("c1"), store.rows))

# ---------------------------------------------------------------------------------- the shipped configurations
TPL = json.load(open(os.path.join(ROOT, "web_app", "LLM_CONFIG_template.json"), encoding="utf-8"))
SAMPLE = json.load(open(os.path.join(ROOT, "LLM_CONFIG_sample.json"), encoding="utf-8"))
SEAT = {"model": WHISPER, "provider": "openrouter"}
levels = {lv: {a["agent"]: a["details"] for a in TPL[f"{lv}_agent_configs"]} for lv in ("free", "cost", "performance", "max")}
check("the template seats Dictation on each of its four levels, and the sample seats it too: Whisper large v3 turbo on OpenRouter, the model and the provider and nothing else - what a "
      "configuration without the seat is read as",
      all(s.get("Dictation") == SEAT for s in levels.values()) and {a["agent"]: a["details"] for a in SAMPLE["agent_configs"]}.get("Dictation") == SEAT == D.DEFAULT,
      {lv: s.get("Dictation") for lv, s in levels.items()})
unpriced = {lv: ModelManager(config=web_search.flat(TPL, lv)).unpriced_seats() for lv in levels}
manager = ModelManager(config={"agent_configs": OWN["agent_configs"] + [{"agent": "Reviewer", "details": {"model": "vendor/unpriced", "provider": "openrouter"}}],
                               "model_properties": {"vendor/analyst": {"prompt_tokens": 0.001, "completion_tokens": 0.004}}})
check("the pricing check leaves the seat alone - a take costs what its provider reports, and the configuration holds no price for a speech model: no level of the template has an unpriced "
      "seat, and beside a seat that is unpriced only that one is named",
      WHISPER not in TPL["model_properties"] and WHISPER not in SAMPLE["model_properties"] and unpriced == {lv: [] for lv in levels}
      and manager.unpriced_seats() == [("Reviewer", "vendor/unpriced")], (unpriced, manager.unpriced_seats()))
with mock.patch.dict(os.environ, {"OPENROUTER_API_KEY": "k"}):
    runs = [D.unavailable(web_search.flat(TPL, lv)) for lv in levels] + [D.unavailable(SAMPLE)]
check("with OpenRouter's key, dictation can run on every level of the template and on the sample", runs == [""] * 5, runs)

print(f"\n{len(passed)} passed, {len(failed)} failed")
sys.exit(1 if failed else 0)
