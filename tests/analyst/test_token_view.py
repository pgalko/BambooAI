"""The token view's keeping (docs/TOKEN_VIEW_DESIGN.md, section 4): its switch, a call's tokens kept in their chain's
file and read back as the page shows them, the log manager's hand-over, and who asks. And the start of a reply that
goes on from a token of a kept one (section 6).

    python3 tests/analyst/test_token_view.py
"""
import json
import math
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path[:0] = [ROOT, HERE]
import _stubs  # noqa: E402,F401  (fakes only what is absent)

os.chdir(tempfile.mkdtemp(prefix="token_view_"))        # the log manager makes its folder where it is used
from bambooai import token_view as TV  # noqa: E402
from bambooai.log_manager import LogAndCallManager  # noqa: E402

results = []


def check(name, cond, detail=""):
    results.append((name, bool(cond)))
    print(("  ok   " if cond else "  FAIL ") + name + ("" if cond else f"  <- {detail}"))


# ---- the switch
os.environ.pop(TV.SWITCH, None)
said = [TV.on()]
for value in ("on", " ON ", "off", "1", "true", ""):
    os.environ[TV.SWITCH] = value
    said.append(TV.on())
os.environ.pop(TV.SWITCH, None)
check("the switch is BAMBOO_TOKEN_VIEW=on, in any case and with blanks around it; unset, or set to anything else, the token view is off; three choices are asked for",
      TV.SWITCH == "BAMBOO_TOKEN_VIEW" and said == [False, True, True, False, False, False, False] and TV.CHOICES == 3, said)

# ---- a call's tokens kept, and read back as the page shows them
LOGS = os.path.join("logs", "u9")
lp = math.log
ROWS = [["t", 21, "We", lp(0.9), [["We", lp(0.9)], ["I", lp(0.06)], ["The", lp(0.02)]]],
        ["t", 22, " need", lp(0.4), [[" need", lp(0.4)], [" want", lp(0.37)], [" have", lp(0.09)]]],
        ["", 23, "</think>", lp(0.99), [["</think>", lp(0.99)]]],
        ["a", 24, "\n\n", lp(0.97), []],
        ["a", None, "391", lp(0.2), [["390", lp(0.5)], ["392", lp(0.25)], ["39", lp(0.03)]]],
        ["a", 26, " t/ha", None, [["x", None]]],
        ["", 27, "", lp(0.99), []]]
AS_KEPT = json.loads(json.dumps(ROWS))
mark = TV.keep(LOGS, 7003, "Analyst", {"tokens": ROWS, "whole": True})
other = TV.keep(LOGS, 7003, "Analyst", {"tokens": ROWS[:2], "whole": False})
path = os.path.join(LOGS, "tokens", "7003.jsonl")
with open(path, encoding="utf-8") as fh:
    kept = [json.loads(ln) for ln in fh]
check("a call's tokens are kept as one line of its chain's file, beside the run log: a mark of its own, the seat, whether they came whole, and the tokens as the adapter "
      "gathered them; a second call of the chain is a second line, with another mark",
      len(mark) == 12 and len(other) == 12 and mark != other and [k["mark"] for k in kept] == [mark, other] and kept[0]["agent"] == "Analyst" and kept[0]["whole"] is True
      and kept[1]["whole"] is False and kept[0]["tokens"] == AS_KEPT and kept[1]["tokens"] == AS_KEPT[:2], (mark, other, kept))
shown = TV.read(LOGS, 7003, mark)
check("read back by its mark, a call is what the page shows: the thinking and the reply as two runs in the order written, each token with its share - its logprob as a share "
      "between 0 and 1 - and the choices the model had there, each with its share; a token that is neither - the one that ends the thinking, the one that ends the turn - is "
      "left out; a token or a choice without a number has no share",
      shown == {"thinking": [["We", 0.9, [["We", 0.9], ["I", 0.06], ["The", 0.02]]], [" need", 0.4, [[" need", 0.4], [" want", 0.37], [" have", 0.09]]]],
                "reply": [["\n\n", 0.97, []], ["391", 0.2, [["390", 0.5], ["392", 0.25], ["39", 0.03]]], [" t/ha", None, [["x", None]]]], "whole": True}, shown)
with open(path, "a", encoding="utf-8") as fh:
    fh.write("not a line\n" + json.dumps(["a", "list"]) + "\n")
late = TV.keep(LOGS, 7003, "Analyst", {"tokens": ROWS[3:5], "whole": True})
check("a line that cannot be read is passed over, and the calls around it are still found; another call's mark, no mark, another chain, or a folder without the file give "
      "nothing",
      TV.read(LOGS, 7003, late) == {"thinking": [], "reply": shown["reply"][:2], "whole": True} and TV.read(LOGS, 7003, mark) == shown
      and TV.read(LOGS, 7003, other) == {"thinking": shown["thinking"], "reply": [], "whole": False} and TV.read(LOGS, 7003, "0123456789ab") is None
      and TV.read(LOGS, 7003, "") is None and TV.read(LOGS, 7003, None) is None and TV.read(LOGS, 7004, mark) is None
      and TV.read(os.path.join("logs", "nobody"), 7003, mark) is None)
odd = TV.keep(LOGS, "../a b/7", "Analyst", {"tokens": ROWS[:1], "whole": True})
check("a chain's file is named by the chain, with nothing in the name that could lead out of the folder",
      sorted(os.listdir(os.path.join(LOGS, "tokens"))) == [".._a_b_7.jsonl", "7003.jsonl"] and TV.read(LOGS, "../a b/7", odd)["thinking"][0][0] == "We",
      os.listdir(os.path.join(LOGS, "tokens")))
with open(os.path.join("logs", "blocked"), "w", encoding="utf-8") as fh:        # a file where a user's log folder would be
    fh.write("x")
check("a line that cannot be written is told by an empty mark, and nothing is raised: a run does not stop for its token view",
      TV.keep(os.path.join("logs", "blocked"), 7003, "Analyst", {"tokens": ROWS, "whole": True}) == "" and TV.keep(LOGS, 7003, "Analyst", None) == "")


# ---- the log manager's hand-over
class Record:
    """A run's record, as training mode gives the log manager one: it is handed every call."""
    def __init__(self):
        self.calls = []

    def call(self, entry, seat):
        self.calls.append(dict(entry))


lm = LogAndCallManager({}, user_id="u9")
lm.record = Record()
MSGS = [{"role": "system", "content": "the contract"}, {"role": "user", "content": "turn 1"}]
lm.write_to_log("Analyst", 7005, "2026-12-09 01:00:00", "fake/model", MSGS, "\n\n391 t/ha", 10, 5, 15, 1.0, 5.0,
                call_meta={"request": {"logprobs": True}, "token_view": {"tokens": ROWS, "whole": True}, "token_capture": {"capture_complete": True}})
lm.write_to_log("Analyst", 7005, "2026-12-09 01:00:00", "fake/model", MSGS, "plain", 10, 5, 15, 1.0, 5.0, call_meta={"request": {}})
lm.write_to_log("Analyst", 7005, "2026-12-09 01:00:00", "fake/model", MSGS, "again", 10, 5, 15, 1.0, 5.0, call_meta={"token_view": {"tokens": ROWS[:2], "whole": False}})
with open(lm.run_log_file_path, encoding="utf-8") as fh:
    first, second, third = [e for e in json.load(fh) if e["chain_id"] == 7005]
with open(os.path.join(LOGS, "tokens", "7005.jsonl"), encoding="utf-8") as fh:
    lines = [json.loads(ln) for ln in fh]
rest = json.dumps({k: v for k, v in first.items() if k not in ("content", "messages")})
check("the log manager hands a call's tokens to their own file and keeps, in the run log's entry of the call, the mark of their line: no token stands in the run log. "
      "Calls of one seat at one moment are told apart by their marks; a call without tokens has no mark and no line",
      [ln["mark"] for ln in lines] == [first["token_view"], third["token_view"]] and lines[0]["tokens"] == AS_KEPT and "token_view" not in second
      and len(first["token_view"]) == 12 and first["token_view"] != third["token_view"] and "391" not in rest and "</think>" not in rest
      and first["request"] == {"logprobs": True} and TV.read(LOGS, 7005, first["token_view"])["reply"][1][0] == "391"
      and TV.read(LOGS, 7005, third["token_view"])["whole"] is False, (first, second, lines))
check("a run's record is handed the call as the run log has it - the mark, and no token of the token view -, and its own capture as before",
      [c.get("token_view") for c in lm.record.calls] == [first["token_view"], None, third["token_view"]]
      and lm.record.calls[0].get("token_capture") == {"capture_complete": True} and "token_capture" not in first, lm.record.calls[0])

# ---- who asks: a host of the page, where the switch is on; a runner's episode never
host = open(os.path.join(ROOT, "bambooai", "bambooai.py"), encoding="utf-8").read()
runner = open(os.path.join(ROOT, "bambooai", "runner.py"), encoding="utf-8").read()
check("a host takes the switch when it is made, and its Analyst's own calls alone - a turn, the report at a run's close - ask for the choices; a runner's episode turns "
      "the token view off for its host, whatever the environment says",
      "self.token_view = token_view.on()" in host and '**({"choices": token_view.CHOICES} if self.token_view and step == "turn" else {})' in host
      and "host.token_view = False" in runner)

# ---- a start (0424, section 6): a kept reply gone on from at one of its tokens, a choice taken in place of the token written
THINK = [["t", 31, "Mean", lp(0.58), [["Mean", lp(0.58)], ["Should", lp(0.17)], ["Use", lp(0.09)]]],
         ["t", 32, " or", lp(0.95), [[" or", lp(0.95)], [",", lp(0.03)]]],
         ["t", 33, " median", lp(0.4), [[" median", lp(0.4)], [" mean", lp(0.37)], [" trimmed", lp(0.09)]]],
         ["t", 34, "?", lp(0.9), [["?", lp(0.9)], [".", lp(0.05)]]],
         ["", 35, "</think>", lp(0.99), [["</think>", lp(0.99)]]],
         ["a", 36, "\n\n", lp(0.97), [["\n\n", lp(0.97)]]],
         ["a", 37, "I", lp(0.9), [["I", lp(0.9)], ["We", lp(0.08)]]],
         ["a", 38, " use", lp(0.7), [[" use", lp(0.7)], [" take", lp(0.2)], ["", lp(0.01)]]],
         ["", 39, "", lp(0.99), []]]
KEPT = json.loads(json.dumps(THINK))
whole = TV.keep(LOGS, 7010, "Analyst", {"tokens": THINK, "whole": True})
in_thinking, why_t = TV.start(LOGS, 7010, whole, "thinking", 2, 1)
in_reply, why_r = TV.start(LOGS, 7010, whole, "reply", 2, 1)
check("a start is made from a kept reply, a place in it and a choice: the reply's tokens before that place as they were kept, the choice taken, what the model had there, the "
      "part the place is in, the token that ended the thinking - its number and its text -, the number of the one that ended the reply, and what a run keeps of it: how "
      "many tokens, and the choice with its place among "
      "the tokens and as the page says it, the token taken and the one it stands for",
      why_t == "" and in_thinking == {"kept": KEPT[:2], "chosen": [" mean", lp(0.37)], "choices": KEPT[2][4], "part": "t", "ends": [35, "</think>"], "stops": 39,
                                      "record": {"kept": 2, "choices": [{"at": 2, "part": "thinking", "place": 3, "chosen": " mean", "instead_of": " median"}]}},
      (why_t, in_thinking))
check("a place is counted as the page shows the part: the third token of the reply stands after the thinking, the token that ended it and two of its own - all are kept, with "
      "the one that is no text of either part",
      why_r == "" and in_reply["kept"] == KEPT[:7] and in_reply["chosen"] == [" take", lp(0.2)] and in_reply["part"] == "a" and in_reply["ends"] == [35, "</think>"]
      and in_reply["record"] == {"kept": 7, "choices": [{"at": 7, "part": "reply", "place": 3, "chosen": " take", "instead_of": " use"}]}, (why_r, in_reply))
plain = TV.keep(LOGS, 7010, "Analyst", {"tokens": THINK[5:8], "whole": True})
check("a reply without thinking has no token that ended it, and one that did not end has none that ended the reply",
      TV.start(LOGS, 7010, plain, "reply", 1, 1)[0]["ends"] is None and TV.start(LOGS, 7010, plain, "reply", 1, 1)[0]["stops"] is None
      and TV.start(LOGS, 7010, plain, "thinking", 0, 0)[0] is None)
inner = TV.keep(LOGS, 7010, "Analyst", {"tokens": [THINK[0], ["", 90, "", lp(0.5), []], THINK[1], THINK[4], THINK[5], THINK[6]], "whole": True})
within = TV.start(LOGS, 7010, inner, "thinking", 1, 1)[0]
check("a token without text inside the thinking is not taken for the one that ended it - that one stands after the thinking's last token -, and it is kept with the "
      "tokens before the place", within["ends"] == [35, "</think>"] and within["record"]["kept"] == 2 and [r[1] for r in within["kept"]] == [31, 90], within)
refused = {"another chain": TV.start(LOGS, 7011, whole, "thinking", 2, 1), "another mark": TV.start(LOGS, 7010, "0" * 12, "thinking", 2, 1), "no mark": TV.start(LOGS, 7010, "", "thinking", 2, 1),
           "past the part": TV.start(LOGS, 7010, whole, "thinking", 4, 1), "before it": TV.start(LOGS, 7010, whole, "reply", -1, 1), "no part": TV.start(LOGS, 7010, whole, "answer", 0, 1),
           "no place": TV.start(LOGS, 7010, whole, "reply", "2", 1), "true": TV.start(LOGS, 7010, whole, "reply", True, 1),
           "past the choices": TV.start(LOGS, 7010, whole, "thinking", 2, 3), "no choice": TV.start(LOGS, 7010, whole, "thinking", 2, None),
           "the written": TV.start(LOGS, 7010, whole, "thinking", 2, 0), "no text": TV.start(LOGS, 7010, whole, "reply", 2, 2),
           "not whole": TV.start(LOGS, 7003, other, "thinking", 1, 1), "no number": TV.start(LOGS, 7003, mark, "reply", 2, 0)}
check("no start where there is nothing to go on from, and each time it says why: no tokens kept under that mark or in that chain; no such token in the part - past it, before "
      "it, a part the page does not name, a place that is no number; no such choice; the choice that is the token the model wrote; a choice without text; tokens that "
      "did not come whole, or a kept token without its number",
      all(made is None for made, _ in refused.values())
      and [refused[k][1] for k in ("another chain", "another mark", "no mark")] == ["The tokens of this turn were not kept."] * 3
      and [refused[k][1] for k in ("past the part", "before it", "no part", "no place", "true")] == ["The reply has no such token."] * 5
      and [refused[k][1] for k in ("past the choices", "no choice")] == ["The token has no such choice."] * 2
      and refused["the written"][1] == "This is the token the model wrote: there is no other way to go on from it." and refused["no text"][1] == "This choice has no text to go on from."
      and refused["not whole"][1] == refused["no number"][1] == "The tokens of this turn came without their numbers: a reply cannot be started from them.", {k: v[1] for k, v in refused.items()})
STOOD = {"kept": 2, "choices": [{"at": 2, "part": "thinking", "place": 3, "chosen": " mean", "instead_of": " median", "made_in": "8001"}]}
begun = TV.keep(LOGS, 7010, "Analyst", {"tokens": THINK, "whole": True, "start": STOOD})
after, at_it, before = (TV.start(LOGS, 7010, begun, "thinking", i, 1)[0]["record"] for i in (3, 2, 1))
_begun, _whole = TV.read(LOGS, 7010, begun), TV.read(LOGS, 7010, whole)
check("a reply that had a start is read for the page with what each token is of it (0425): kept from the reply gone on from, chosen in place of the token written there, "
      "or written after - the rest as for any reply, whose tokens say no such thing",
      [t[3] for t in _begun["thinking"]] == ["kept", "kept", "chosen", ""] and [t[3] for t in _begun["reply"]] == ["", "", ""]
      and [t[:3] for t in _begun["thinking"]] == _whole["thinking"] and [t[:3] for t in _begun["reply"]] == _whole["reply"] and all(len(t) == 3 for t in _whole["thinking"] + _whole["reply"]),
      (_begun, _whole))
check("a reply that had a start itself keeps what a run keeps of it in its line. Gone on from at a later token, the choice made "
      "before still stands, with the chain it was made in, and the new one after it; gone on from at that choice's own place, or before it, the new choice stands alone",
      TV.line(LOGS, 7010, begun)["start"] == STOOD and "start" not in TV.line(LOGS, 7010, whole)
      and TV.line(LOGS, 7010, "0" * 12) is None
      and after == {"kept": 3, "choices": [STOOD["choices"][0], {"at": 3, "part": "thinking", "place": 4, "chosen": ".", "instead_of": "?"}]}
      and at_it == {"kept": 2, "choices": [{"at": 2, "part": "thinking", "place": 3, "chosen": " mean", "instead_of": " median"}]}
      and before == {"kept": 1, "choices": [{"at": 1, "part": "thinking", "place": 2, "chosen": ",", "instead_of": " or"}]}, (after, at_it, before))
# ---- cleared with the run log (0425): a chain's tokens are named by the marks in the log's entries, and go with them
_held = sorted(os.listdir(os.path.join(LOGS, "tokens")))
lm.clear_run_logs()
with open(lm.run_log_file_path, encoding="utf-8") as fh:
    _left = json.load(fh)
check("when the run log is cleared the tokens kept of its calls are removed with it - every chain's file - and a call made after is kept as before; clearing where "
      "nothing was kept does nothing",
      len(_held) >= 3 and _left == [] and not os.path.exists(os.path.join(LOGS, "tokens")) and TV.read(LOGS, 7010, whole) is None
      and len(TV.keep(LOGS, 7010, "Analyst", {"tokens": THINK, "whole": True})) == 12 and os.listdir(os.path.join(LOGS, "tokens")) == ["7010.jsonl"]
      and TV.clear(os.path.join(LOGS, "nowhere")) is None, (_held, _left))
n_fail = sum(1 for _, ok in results if not ok)
print(f"\n{len(results) - n_fail} passed, {n_fail} failed")
sys.exit(1 if n_fail else 0)
