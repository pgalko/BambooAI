"""The record of a run in training mode (docs/TRAINING_DESIGN.md, sections 7, 11 and 17): the real host, model layer and
log manager over an in-process kernel, with the walk's scripted provider (tools/stack/harness_models.py) in the vLLM
adapter's place, so that every reply is known.

First the scripted field-trial analysis, with the switch off and with it on: nothing a run does may change. Then what
the record says of each kind of turn, of each way a run can end, and of a run that does not end by itself.

    python3 tests/analyst/test_record.py
"""
import json
import logging
import os
import re
import sys
import tempfile
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path[:0] = [HERE, ROOT, os.path.join(ROOT, "delve"), os.path.join(ROOT, "tools", "stack")]
import _stubs  # noqa: E402,F401  (fakes only what is absent)

os.environ.update(OPENAI_API_KEY="x", EXECUTION_MODE="local", STACK_STREAM_DELAY="0")
for _name in ("AUTH_MODE", "BAMBOO_TRAINING"):
    os.environ.pop(_name, None)
# the kernel's worker starts in each run's working folder: the paths it is given are made whole here, from the folder the
# suite was started in - and it imports plotly, so the stack's stand-in is among them where the real one is absent
_paths = [os.path.abspath(p) for p in os.environ.get("PYTHONPATH", "").split(os.pathsep) if p]
if "plotly" in _stubs.FAKE:
    _paths.insert(0, os.path.join(ROOT, "tools", "stack", "fakepkgs"))
if _paths:
    os.environ["PYTHONPATH"] = os.pathsep.join(_paths)

import harness_models as H  # noqa: E402
from scenarios import field_trial as FT  # noqa: E402

sys.modules["bambooai.models.vllm_models"] = H          # the scripted provider, where the model layer looks for the vLLM adapter
os.chdir(tempfile.mkdtemp(prefix="record_"))            # the product's modules make their log folder where they are loaded
import pandas as pd  # noqa: E402
from analyst.notebook import Turn  # noqa: E402
from bambooai import bambooai as B, record as R, training as T, utils  # noqa: E402
from bambooai.kernel_client import KernelUnavailable  # noqa: E402
from bambooai.models import prompt_cache  # noqa: E402

results = []


def check(name, cond, detail=""):
    results.append((name, bool(cond)))
    print(("  ok   " if cond else "  FAIL ") + name + ("" if cond else f"  <- {str(detail)[:600]}"))


SEAT = {"model": "scripted", "provider": "vllm", "reasoning_effort": "high", "max_tokens": 16000, "temperature": 0}
CONFIG = {"agent_configs": [{"agent": name, "details": dict(SEAT)} for name in ("Analyst", "Reader", "Reviewer")],
          "model_properties": {"scripted": {"capability": "reasoning", "prompt_tokens": 0.001, "completion_tokens": 0.002, "reasoning_efforts": ["low", "medium", "high"]}}}
CALLS = []                                   # what the provider was given and answered, every call: (the messages, the thinking, the text)
_reply = H._reply


def _spy(messages):
    thinking, text = _reply(messages)
    CALLS.append((json.loads(json.dumps(messages)), thinking, text))
    return thinking, text


H._reply = _spy


def host(switch, df, name=""):
    """A host in a working folder of its own, with the switch as given: (the folder, the host)."""
    work = tempfile.mkdtemp(prefix="record_")
    os.chdir(work)
    with open("LLM_CONFIG.json", "w", encoding="utf-8") as fh:
        json.dump(CONFIG, fh)
    os.environ["BAMBOO_TRAINING"] = switch
    chains = iter(range(9001, 9999))
    utils.next_chain_id = lambda: next(chains)           # the same chain ids in every folder
    made = B.BambooAI(df=df, df_id="d1")
    made.df_name = name
    return work, made


def lines_of(folder):
    with open(os.path.join(folder, R.TURNS), encoding="utf-8") as fh:
        return [json.loads(ln) for ln in fh]


def summary_of(folder):
    with open(os.path.join(folder, R.SUMMARY), encoding="utf-8") as fh:
        return json.load(fh)


# ---------------------------------------------------------------------------------------------------- the switch
def switched(value, **env):
    with mock.patch.dict(os.environ, {"BAMBOO_TRAINING": value, **env}):
        return T.on()


check("the switch: BAMBOO_TRAINING=on turns training mode on, in any case; absent, off or any other word is normal use",
      [switched(v) for v in ("on", " ON ", "off", "", "1", "true", "yes")] == [True, True, False, False, False, False, False]
      and "BAMBOO_TRAINING" not in os.environ and T.on() is False)
_said = []
_handler = logging.Handler()
_handler.emit = lambda rec: _said.append(rec.getMessage())
T.logger.addHandler(_handler)
with mock.patch.dict(os.environ, {"BAMBOO_TRAINING": "on", "AUTH_MODE": "auth0"}):
    _hosted = [T.on(), T.on(), T.record_for("t1", "c1", CONFIG)]
T.logger.removeHandler(_handler)
check("the hosted service: with AUTH_MODE=auth0 the mode is off whatever the switch says - no record is opened, no folder is made - and the log says so once",
      _hosted == [False, False, None] and not os.path.exists("training") and len([m for m in _said if "ignored" in m and "hosted" in m]) == 1, (_hosted, _said))
check("the single-user edition honours the switch", switched("on", AUTH_MODE="single") is True)
_built = T.build()
check("a record names BambooAI as it runs: the package's version, and the commit where the code runs from a git checkout",
      set(_built) == {"version", "commit"} and isinstance(_built["version"], str) and _built["version"]
      and (_built["commit"] is None) == (not os.path.exists(os.path.join(ROOT, ".git"))) and (_built["commit"] is None or re.fullmatch(r"[0-9a-f]{7,40}", _built["commit"])), _built)

# ---------------------------------------------------------------------------------------------------- no drift
# times - the page's summary of the calls is made of them - and the kernel's own id in a cell's state
VOLATILE = {"created", "elapsed", "seconds", "built", "ms", "call_summary", "snap"}


def steady(obj):
    """What was stored or sent, without its times and without the names the kernel gives its own files."""
    if isinstance(obj, dict):
        return {k: steady(v) for k, v in obj.items() if k not in VOLATILE}
    if isinstance(obj, list):
        return [steady(v) for v in obj]
    return re.sub(r"delve_kernel_\w+", "delve_kernel", obj) if isinstance(obj, str) else obj


def field_trial(switch):
    """The scripted field-trial analysis in a folder of its own: the folder, what the provider was given and answered, the
    stored thread, what the page was sent, the files the run left."""
    H.load("field_trial")
    work, made = host(switch, FT.make_dataset(os.path.join(tempfile.mkdtemp(prefix="record_data_"), FT.DATASET_NAME)), FT.DATASET_NAME)
    del CALLS[:]
    made.pd_agent_converse(question=FT.QUESTIONS[0], thread_id="7001", mode="deep")
    page = []
    while not made.output_manager.output_queue.empty():
        page.append(json.loads(made.output_manager.output_queue.get()))
    run = made.notebook.runs["9001"]
    made.cleanup()
    with open(os.path.join(work, "storage", "threads", "7001.json"), encoding="utf-8") as fh:
        stored = json.load(fh)
    files = sorted(os.path.relpath(os.path.join(d, f), work) for d, _, names in os.walk(work) for f in names)
    return work, list(CALLS), stored, page, files, run


off_work, off_calls, off_stored, off_page, off_files, off_run = field_trial("off")
on_work, on_calls, on_stored, on_page, on_files, on_run = field_trial("on")
SESSION = os.path.join("training", "sessions", "7001-9001")
check("no drift: the scripted field-trial analysis runs to its report either way, over cells, a failed cell, a search, the figures step and the steps in plain words",
      off_run.status == on_run.status == "answered" and len(off_calls) >= 8 and {(t.kind, t.step) for t in off_run.turns} >= {("cell", ""), ("search", ""), ("report", ""), ("cell", "figures"), ("plain", "plain")}
      and any(t.error for t in off_run.turns), [(t.kind, t.step) for t in off_run.turns])
check("no drift: with the switch on every call is given the same messages, byte for byte, and answers the same", off_calls == on_calls and json.dumps(off_calls) == json.dumps(on_calls))
check("no drift: the stored notebook is the same apart from its times and the kernel's own names", steady(off_stored) == steady(on_stored) and "usage" in json.dumps(off_stored))
check("no drift: the page is sent the same, event for event - the thinking text among it, which the record listens to on its way",
      steady(off_page) == steady(on_page) and sum(1 for e in off_page if "thought" in e) > 20 and len(off_page) > 100, (len(off_page), len(on_page)))
check("with the switch off no new file exists anywhere: the two folders hold the same files but for the record's two",
      not os.path.exists(os.path.join(off_work, "training")) and [f for f in on_files if f not in off_files] == [os.path.join(SESSION, R.SUMMARY), os.path.join(SESSION, R.TURNS)]
      and [f for f in off_files if f not in on_files] == [], ([f for f in on_files if f not in off_files], [f for f in off_files if f not in on_files]))

# ---------------------------------------------------------------------------------------------------- the record of that run
lines, summary = lines_of(os.path.join(on_work, SESSION)), summary_of(os.path.join(on_work, SESSION))
check("every call has a line, in the order the calls were made, each a whole line of JSON with the fields of section 11",
      [ln["call_index"] for ln in lines] == list(range(len(on_calls))) and all(list(ln) == list(lines[0]) for ln in lines)
      and list(lines[0]) == ["schema_version", "episode_id", "task_id", "call_index", "turn", "seat", "step", "timestamp_utc", "provider", "model_requested", "model_served",
                             "request_messages", "generation_params", "raw_content", "raw_reasoning", "finish_reason", "usage", "latency_ms", "parse_status", "action",
                             "execution", "infra_error", "token_capture"], list(lines[0]))
check("a line holds the messages as the call was given them, the reply before any parsing, and the thinking text the model streamed",
      [(ln["request_messages"], ln["raw_reasoning"] or "", ln["raw_content"]) for ln in lines] == [tuple(c) for c in on_calls] and all(ln["raw_reasoning"] for ln in lines[:6]))
check("a run made in the page has no task: its episode is named by thread and chain, its lines say the seat, its provider and model, the turn and the step",
      {(ln["schema_version"], ln["episode_id"], ln["task_id"], ln["seat"], ln["provider"], ln["model_requested"]) for ln in lines} == {("1.0", "7001-9001", None, "Analyst", "vllm", "scripted")}
      and [(ln["turn"], ln["step"]) for ln in lines] == [(1, "turn"), (2, "turn"), (3, "turn"), (4, "turn"), (5, "turn"), (6, "turn"), (None, "figures"), (None, "plain")],
      [(ln["turn"], ln["step"]) for ln in lines])
turn_lines = [ln for ln in lines if ln["step"] == "turn"]
check("the Analyst's turns say how the reply was read, what was taken from it and what running it gave; the other calls carry none of the three",
      [(ln["parse_status"]["state"], ln["action"]["type"], (ln["execution"] or {}).get("status")) for ln in turn_lines]
      == [("valid", "cell", "success"), ("valid", "search", "skipped"), ("valid", "cell", "error"), ("valid", "cell", "success"), ("valid", "cell", "skipped"), ("valid", "report", None)]
      and all(ln["parse_status"] is ln["action"] is ln["execution"] is None for ln in lines[6:]),
      [(ln["parse_status"]["state"], ln["action"]["type"], (ln["execution"] or {}).get("status")) for ln in turn_lines])
_cells = [t for t in on_run.turns if t.kind == "cell" and not t.step]
check("a cell's line: the code that was taken, whether what it made stays, its number, what it printed - whole - and the results it recorded; a failed cell names its error",
      [ln["action"]["accepted_payload"] for ln in turn_lines if ln["action"]["type"] == "cell"] == [t.code for t in _cells]
      and [(ln["execution"]["state_committed"], ln["execution"]["cell_id"], ln["execution"]["stdout"]) for ln in turn_lines if ln["action"]["type"] == "cell"]
      == [(t.cell_no is not None, t.cell_no, t.stdout) for t in _cells]
      and turn_lines[3]["execution"]["logged_results"] == [r["text"] for r in _cells[2].results] != []
      and turn_lines[2]["execution"]["error_type"] == "KeyError" and turn_lines[2]["execution"]["error_message"] and turn_lines[2]["execution"]["truncated"] is False,
      (turn_lines[2]["execution"], turn_lines[3]["execution"]["logged_results"]))
check("a search where the run cannot search did not run, and a figure cell during the analysis was not run: both are skipped, and neither is counted as done",
      turn_lines[1]["execution"]["status"] == "skipped" and turn_lines[1]["action"]["accepted_payload"] and summary["metrics"]["searches"] == 0
      and summary["config_snapshot"]["switches"] == {"search": False, "figures": True, "tokens": False} and turn_lines[4]["execution"]["cell_id"] is None, turn_lines[1]["execution"])
check("the summary is written once the run has ended: what ran it, when, under which limits, on which data, and that it was the page's",
      list(summary) == ["schema_version", "episode_id", "task_id", "attempt_index", "external_metadata", "bambooai", "started_at_utc", "finished_at_utc", "duration_seconds",
                        "config_snapshot", "input_spec", "termination", "infra_error", "final_output", "verification", "metrics"]
      and (summary["task_id"], summary["attempt_index"], summary["external_metadata"]) == (None, None, {}) and summary["bambooai"] == T.build()
      and re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", summary["started_at_utc"]) and summary["started_at_utc"] <= summary["finished_at_utc"]
      and summary["config_snapshot"]["seats"] == {"Analyst": SEAT} and summary["config_snapshot"]["budget"] == {"mode": "deep", **on_run.budget} and on_run.budget["turns"] == 15
      and summary["input_spec"] == {"prompt": FT.QUESTIONS[0], "dataset": None, "data": on_run.data} and on_run.data["name"] == FT.DATASET_NAME
      and not os.path.exists(os.path.join(on_work, SESSION, R.SUMMARY + ".part")), {k: summary[k] for k in ("bambooai", "config_snapshot")})
check("... how it ended, the report as the analyst wrote it with its figures, the results on record, the script that reproduces it, and what the replay and the guards said",
      summary["termination"] == {"status": "completed", "reason": "the Analyst wrote its report at turn 6 of 15"} and summary["infra_error"] is None
      and summary["final_output"] == {"title": on_run.title, "report_text": on_run.report[:on_run.report_end], "structured_results": [r["text"] for t in on_run.cells() for r in t.results],
                                      "replay_script": on_run.replay_script}
      and 0 < on_run.report_end < len(on_run.report) and "## Figures" in summary["final_output"]["report_text"]
      and summary["verification"]["replay"]["status"] == on_run.replay_status == "reproduced" and "reproduced" in summary["verification"]["replay"]["line"]
      and summary["verification"]["checks"] == {"numbers_clean": True, "lines": []}, (summary["termination"], summary["verification"]))
check("... and the counters, which add up to the lines",
      summary["metrics"] == {"turns": 6, "model_calls": 8, "committed_cells": 2, "rolled_back_cells": 1, "repaired_replies": 0, "lost_replies": 0, "length_cuts": 0, "shows": 0,
                             "ctx_reads": 0, "reads": 0, "searches": 0, "infra_errors": 0, "cost": round(sum(ln["usage"]["cost"] for ln in lines), 6),
                             "tokens_by_seat": {"Analyst": {"prompt": sum(ln["usage"]["prompt_tokens"] for ln in lines), "completion": sum(ln["usage"]["completion_tokens"] for ln in lines),
                                                            "reasoning": 0, "cached": 0}}}
      and summary["metrics"]["cost"] > 0, summary["metrics"])

# ---------------------------------------------------------------------------------------------------- a scripted run
NOTE = "- Question as understood: q\n- Best estimate so far: none yet\n- Held fixed: -\n- Open doubts: -\n- Plan: p\n- Names: df"
READER, SEARCHER = "You read for the analyst.", "You search the web for the analyst."


def act(body, step="Next."):
    return f"###STEP###\n{step}\n###NOTE###\n{NOTE}\n###ACTION###\n{body}"


def cell(code, step="Next."):
    return act("CELL\n```python\n" + code + "\n```", step)


REPORT = act("REPORT\n# The table has 200 rows\n\nThe table has 200 rows [cell 1].")
COUNT = cell("n = len(df)\nprint('rows', n)\nRESULT('rows in the table', n)")


class Script:
    """The scripted model of one run: the Analyst's replies in order - a text, (thinking, text), or a function of the
    prompt that gives one of them - and an answer for each other step, told by its prompt."""

    def __init__(self, replies, review=(), figures="NONE"):
        self.replies, self.review, self.figures = list(replies), list(review), figures

    def reply(self, system, user):
        if system.startswith("You are drawing the figures"):
            out = self.figures
        elif system.startswith("You are the reviewer"):
            out = self.review.pop(0)
        elif system in (READER, SEARCHER):
            out = "the digest of: " + user
        else:
            out = self.replies.pop(0)
        out = out(system, user) if callable(out) else out
        return out if isinstance(out, tuple) else ("", out)


WORK, HOST = host("on", pd.DataFrame({"arm": ["A", "B"] * 100, "x": range(200)}), "arms.csv")
B.reading.read = lambda folder, arg, call_reader, **kw: (call_reader(READER, arg), [])              # a READ: one call of the Reader's seat, as the real one makes
B.reading.read_context = lambda notes, arg, call_reader, **kw: (call_reader(READER, arg), [])


def search_seat(prompts, lacm, om, chain, messages, known=()):
    """In the Web Search seat's place: two calls of a seat's model under the seat's name, as a search that is asked once more makes."""
    for _ in range(2):
        out = HOST.models.llm_stream(prompts, lacm, om, [{"role": "system", "content": SEARCHER}, messages[-1]], agent="Analyst", chain_id=chain, label="Web Search")
    return out, None


HOST._search, HOST._search_seat = HOST._web_search, search_seat
THREAD = [100]


def run(replies, mode="quick", turns=14, prepare=None, **script):
    """One run of the scripted model, recorded: (the record's lines, its summary, the run, what the provider was given and answered)."""
    THREAD[0] += 1
    H.SCENARIO = Script(replies, **script)
    del CALLS[:]
    HOST.turns_quick = HOST.turns_adaptive = turns
    HOST.pd_agent_converse(question="How many rows does the table have?", thread_id=str(THREAD[0]), mode=mode) if prepare is None else prepare()
    folder = os.path.join(WORK, "training", "sessions", f"{THREAD[0]}-{HOST.chain_id}")
    return lines_of(folder), summary_of(folder) if os.path.exists(os.path.join(folder, R.SUMMARY)) else None, HOST.notebook.runs.get(str(HOST.chain_id)), list(CALLS)


def cut_empty(system, user):
    prompt_cache.record_meta(truncated=True)                 # as an adapter notes a reply that reached the max tokens
    return ""


def noted(system, user):
    prompt_cache.record_meta(request={"temperature": 0, "max_tokens": 16000, "reasoning_effort": "low", "top_p": 0.95}, finish_reason="stop",
                             reasoning_tokens=7, model_version="served-name")      # as the vLLM adapter notes a call
    return "a thought of its own", act("SHOW 1")


def dictated():
    HOST._takes.append({"model": "speech", "seconds": 3.0, "text": "How many rows does the table have?", "elapsed": 0.5, "cost": 0.001})
    HOST.pd_agent_converse(question="How many rows does the table have?", thread_id=str(THREAD[0]), mode="quick")


FORMS = [("I look at the size first.", COUNT), cell("raise ValueError('no such column')"), cell("print(1)") + "\n###ACTION###\nSHOW 1",
         "I will think about it some more.", cut_empty, noted, act("READ D1 the wet season"), act("READ CTX what was written in March"), act("SEARCH regime yields"),
         '<invoke name="SHOW">\n1\n</invoke>', cell("import plotly.express as px\nfig = px.bar(x=[1], y=[2])\nfig.show()"), REPORT]
lines, summary, a_run, calls = run(FORMS, prepare=dictated)
steps = [(ln["turn"], ln["seat"], ln["step"]) for ln in lines]
check("a run of twelve turns: a line for every call - what was dictated, logged with the first call, is no step of the run; a READ is the Reader's call within its turn; a search's "
      "two calls are both the search's; the figures step and the steps in plain words follow the report",
      steps == [(None, "Dictation", "other")] + [(n, "Analyst", "turn") for n in range(1, 8)] + [(7, "Reader", "read"), (8, "Analyst", "turn"), (8, "Reader", "read"),
                                                                                                    (9, "Analyst", "turn"), (9, "Analyst", "search"), (9, "Analyst", "search")]
      + [(n, "Analyst", "turn") for n in (10, 11, 12)] + [(None, "Analyst", "figures"), (None, "Analyst", "plain")]
      and [ln["call_index"] for ln in lines] == list(range(len(calls) + 1)) and [ln["raw_content"] for ln in lines[1:]] == [c[2] for c in calls], steps)
turn_lines = {ln["turn"]: ln for ln in lines if ln["step"] == "turn"}
read = lambda n: (turn_lines[n]["parse_status"]["state"], turn_lines[n]["parse_status"]["notes"], turn_lines[n]["action"]["type"], (turn_lines[n]["execution"] or {}).get("status"))  # noqa: E731
check("a valid cell: read as written, committed, with the result it recorded and the thinking text of its call", read(1) == ("valid", [], "cell", "success")
      and turn_lines[1]["parse_status"]["valid"] is True and turn_lines[1]["execution"]["logged_results"] == [r["text"] for r in a_run.turns[0].results] and "200" in turn_lines[1]["execution"]["logged_results"][0]
      and turn_lines[1]["execution"]["state_committed"] is True
      and turn_lines[1]["raw_reasoning"] == "I look at the size first." and turn_lines[1]["execution"]["seconds"] is not None
      and not any("I look at the size first." in str(m["content"]) for c in calls for m in c[0]), turn_lines[1]["execution"])
check("a failed cell is recorded as what it is: an error with its type and message, rolled back, nothing committed", read(2) == ("valid", [], "cell", "error")
      and (turn_lines[2]["execution"]["error_type"], turn_lines[2]["execution"]["error_message"], turn_lines[2]["execution"]["state_committed"], turn_lines[2]["execution"]["cell_id"])
      == ("ValueError", "no such column", False, None), turn_lines[2]["execution"])
check("a repaired reply: of several actions the first ran, and the line says so; an action written as a tool call is taken, and the line says so",
      read(3) == ("repaired", ["several_actions"], "cell", "success") and turn_lines[3]["parse_status"]["valid"] is False and turn_lines[3]["action"]["accepted_payload"] == "print(1)"
      and read(10) == ("repaired", ["tool_call_form"], "show", "success") and turn_lines[10]["action"]["accepted_payload"] == "1", (read(3), read(10)))
check("a lost reply: no action could be taken and the turn was spent - a reply without an action block; one that arrived empty, cut at the max tokens",
      read(4) == ("lost", ["no_action_block"], "none", None) and turn_lines[4]["action"]["accepted_payload"] is None and turn_lines[4]["execution"] is None
      and read(5) == ("lost", ["empty_reply", "cut_at_length"], "none", None) and turn_lines[5]["finish_reason"] == "length" and turn_lines[5]["raw_content"] == ""
      and turn_lines[4]["finish_reason"] is None, (read(4), read(5)))
check("what an adapter notes of a call stands in its line: the settings as they went out, why the reply ended, the thinking tokens, the name the server answered under; "
      "without such notes, the seat's temperature and max tokens as the model layer resolved them",
      turn_lines[6]["generation_params"] == {"temperature": 0, "max_tokens": 16000, "reasoning_effort": "low", "top_p": 0.95}
      and (turn_lines[6]["finish_reason"], turn_lines[6]["usage"]["reasoning_tokens"], turn_lines[6]["model_served"], turn_lines[6]["raw_reasoning"]) == ("stop", 7, "served-name", "a thought of its own")
      and turn_lines[1]["generation_params"] == {"temperature": 0, "max_tokens": 16000} and (turn_lines[1]["model_served"], turn_lines[1]["usage"]["reasoning_tokens"]) == (None, None), turn_lines[6])
check("a SHOW, a READ and a SEARCH: what was asked for and what came back, whole", read(6) == ("valid", [], "show", "success") and "print('rows', n)" in turn_lines[6]["execution"]["stdout"]
      and read(7) == ("valid", [], "read", "success") and (turn_lines[7]["action"]["accepted_payload"], turn_lines[7]["execution"]["stdout"]) == ("D1 the wet season", "the digest of: D1 the wet season")
      and read(9) == ("valid", [], "search", "success") and turn_lines[9]["action"]["accepted_payload"] == "regime yields" and turn_lines[9]["execution"]["stdout"].startswith("the digest of: ")
      and (turn_lines[6]["execution"]["state_committed"], turn_lines[6]["execution"]["cell_id"], turn_lines[6]["execution"]["seconds"]) == (False, None, None), (read(6), read(7), read(9)))
check("a figure cell during the analysis is not run: skipped, with what the analyst was told in its place; the report is read as written and runs nothing",
      read(11) == ("valid", [], "cell", "skipped") and turn_lines[11]["execution"]["stdout"] and turn_lines[11]["execution"]["state_committed"] is False
      and read(12) == ("valid", [], "report", None) and turn_lines[12]["action"]["accepted_payload"].startswith("# The table has 200 rows"), (read(11), read(12)))
check("the calls that are not the Analyst's own carry their messages and reply, and no thinking text where none was streamed to the page",
      [ln["request_messages"][0]["content"] for ln in lines if ln["step"] in ("read", "search")] == [READER, READER, SEARCHER, SEARCHER]
      and all(ln["raw_reasoning"] is None and ln["parse_status"] is None for ln in lines if ln["step"] != "turn")
      and lines[0]["request_messages"][0]["content"].startswith("<a recording of 3 seconds") and lines[0]["raw_content"] == "How many rows does the table have?"
      and lines[0]["provider"] is None, lines[0])
check("the summary of that run: completed by the analyst's own choice; every seat that was called; the counters - a read of the notes apart from a read of a document",
      summary["termination"] == {"status": "completed", "reason": "the Analyst wrote its report at turn 12 of 14"}
      and summary["config_snapshot"]["seats"] == {"Dictation": None, "Analyst": SEAT, "Reader": SEAT} and summary["config_snapshot"]["switches"]["search"] is True
      and {k: v for k, v in summary["metrics"].items() if k not in ("cost", "tokens_by_seat")}
      == {"turns": 12, "model_calls": 19, "committed_cells": 2, "rolled_back_cells": 1, "repaired_replies": 2, "lost_replies": 2, "length_cuts": 1, "shows": 2,
          "ctx_reads": 1, "reads": 1, "searches": 1, "infra_errors": 0}
      and summary["metrics"]["tokens_by_seat"]["Analyst"]["reasoning"] == 7 and set(summary["metrics"]["tokens_by_seat"]) == {"Dictation", "Analyst", "Reader"}
      and summary["verification"]["replay"]["status"] == a_run.replay_status and summary["verification"]["checks"]["numbers_clean"] is True, (summary["termination"], summary["metrics"]))

# ---------------------------------------------------------------------------------------------------- how a reply can be lost, each by its name
lost = lambda text, **facts: R.read_as(text, Turn(kind="error"), **facts)[0]["notes"]        # noqa: E731
check("a lost reply is named by what it lacked, read with the session's own parser: an action under the marker; the report under REPORT; the marker over a report; the closing "
      "of a code block; the code of a CELL; an action the contract knows - and a reply the provider declined, whatever it held",
      [lost(act("")), lost(act("REPORT")), lost("# Regimes\n\nB is higher [cell 2]."), lost(act("CELL\n```python\nprint(1)")), lost(act("CELL")), lost(act("DANCE now")),
       lost("", declined=True), lost(act("CELL\n```python\nprint(1)"), cut=True)]
      == [["no_action_under_marker"], ["report_without_text"], ["report_without_marker"], ["unclosed_code_block"], ["cell_without_code"], ["unknown_action"], ["declined"],
          ["unclosed_code_block", "cut_at_length"]],
      [lost(act("")), lost(act("REPORT")), lost("# Regimes\n\nB is higher [cell 2]."), lost(act("CELL\n```python\nprint(1)")), lost(act("CELL")), lost(act("DANCE now"))])
check("every name the record gives a lost reply is one the session's parser still gives a reason for", all(R.parse_turn(text)[2].arg == reason for reason, text in (
    ("empty reply", ""), ("no ###ACTION### block", "prose"), ("unknown action ''", act("")), (R.REPORT_EMPTY, act("REPORT")),
    ("a python block without its closing fence", act("CELL\n```python\nprint(1)")), ("CELL without a python block", act("CELL"))))
    and set(R.LOST) == {"empty reply", "no ###ACTION### block", "unknown action ''", R.REPORT_EMPTY, "a python block without its closing fence", "CELL without a python block",
                        "no action under ###ACTION###"})

# ---------------------------------------------------------------------------------------------------- how a run can end
with mock.patch.object(os, "replace", wraps=os.replace) as moved:
    lines, summary, a_run, calls = run([act("ASK Which table do you mean?")])
_session = os.path.join("training", "sessions", f"{THREAD[0]}-{HOST.chain_id}", R.SUMMARY)
check("a question to the person ends the run as asked: the line holds the question, the summary no report",
      (lines[0]["action"], lines[0]["execution"], lines[0]["parse_status"]["state"]) == ({"type": "ask", "accepted_payload": "Which table do you mean?"}, None, "valid")
      and summary["termination"]["status"] == "asked" and summary["final_output"] is None and summary["verification"] is None and a_run.status == "asked" and len(lines) == 1, summary["termination"])
check("the summary is written under another name first and then renamed, so that a reader never sees half of it",
      (_session + ".part", _session) in [c.args for c in moved.call_args_list] and not os.path.exists(_session + ".part"), moved.call_args_list)
lines, summary, a_run, calls = run([COUNT, act("REPORT\n# About 4,321 rows\n\nThe table has about 4,321 rows [cell 1].")], turns=2)
check("a report written on the last turn ends the run as max_turns; a number in it that no cell printed is in what the guards said",
      summary["termination"] == {"status": "max_turns", "reason": "the report was written on the last turn, 2 of 2"} and [ln["step"] for ln in lines][:2] == ["turn", "turn"]
      and summary["verification"]["checks"]["numbers_clean"] is False and len(summary["verification"]["checks"]["lines"]) == 1 and "4321" in summary["verification"]["checks"]["lines"][0],
      (summary["termination"], summary["verification"]))
lines, summary, a_run, calls = run([COUNT, cell("print(2)"), "# The table has 200 rows\n\nIt has 200 rows [cell 1]."], turns=2)
check("when the turns run out the report is asked for: that call is a forced_report, recorded like a turn; a report written without its marker is taken, and the line says so",
      [(ln["turn"], ln["step"]) for ln in lines][:3] == [(1, "turn"), (2, "turn"), (3, "forced_report")] and lines[2]["parse_status"] == {"state": "repaired", "valid": False, "notes": ["unmarked_report"]}
      and lines[2]["action"] == {"type": "report", "accepted_payload": "# The table has 200 rows\n\nIt has 200 rows [cell 1]."} and lines[2]["execution"] is None
      and summary["termination"] == {"status": "max_turns", "reason": "the turns ran out at 2, and the report was asked for"} and summary["metrics"]["turns"] == 3
      and summary["metrics"]["repaired_replies"] == 1, (lines[2]["parse_status"], summary["termination"]))
lines, summary, a_run, calls = run([cell("raise KeyError('x')")] * 5 + [REPORT], turns=9)
check("five failed cells in a row end the run as too_many_failures, with the report asked for",
      [ln["step"] for ln in lines][:6] == ["turn"] * 5 + ["forced_report"] and summary["termination"]["status"] == "too_many_failures" and "turn 5 of 9" in summary["termination"]["reason"]
      and (summary["metrics"]["rolled_back_cells"], summary["metrics"]["committed_cells"]) == (5, 0) and lines[5]["parse_status"]["state"] == "valid"
      and summary["final_output"]["report_text"].startswith("# The table has 200 rows"), (summary["termination"], [ln["step"] for ln in lines]))
HOST.log_and_call_manager.token_cost_dict["scripted"]["completion_tokens"] = 5.0          # a price at which the first call spends the run's dollars
lines, summary, a_run, calls = run([COUNT, REPORT], turns=9)
HOST.log_and_call_manager.token_cost_dict["scripted"]["completion_tokens"] = 0.002
check("nine tenths of the dollar limit spent make the next turn the report's: the run ends as budget_exhausted",
      summary["termination"]["status"] == "budget_exhausted" and "turn 2 of 9" in summary["termination"]["reason"] and [ln["step"] for ln in lines][:2] == ["turn", "turn"]
      and summary["metrics"]["cost"] > 0.27, summary["termination"])
HOST.review_every = 2
REVIEW = "###REVIEW###\n- The question requires: the count.\n- Established: 200 rows [cell 1].\n- Checked: cell 1 - counts the rows; matches its line\n- Most consequential problem: none\n- Verdict: REPORT the count is established [cell 1]"
lines, summary, a_run, calls = run([COUNT, cell("print(2)"), REPORT], mode="adaptive", turns=16, review=[REVIEW])
HOST.review_every = 0
check("Adaptive: the reviewer's call is the Reviewer seat's, outside the turns; where it finds the answer established the run ends as review_closed, with the report asked for",
      [(ln["turn"], ln["seat"], ln["step"]) for ln in lines][:4] == [(1, "Analyst", "turn"), (2, "Analyst", "turn"), (None, "Reviewer", "review"), (3, "Analyst", "forced_report")]
      and lines[2]["raw_content"] == REVIEW and lines[2]["parse_status"] is None and summary["termination"]["status"] == "review_closed" and "after turn 2 of 16" in summary["termination"]["reason"]
      and summary["config_snapshot"]["budget"]["mode"] == "adaptive" and set(summary["config_snapshot"]["seats"]) == {"Analyst", "Reviewer"}, ([(ln["turn"], ln["seat"], ln["step"]) for ln in lines], summary["termination"]))


# ---------------------------------------------------------------------------------------------------- a run that does not end by itself
def stop_then(system, user):
    HOST.stop()                                              # the person presses Stop while the reply arrives
    return cell("print(2)")


lines, summary, a_run, calls = run([COUNT, stop_then, REPORT])
check("a run stopped in the middle leaves a whole line for every call that finished, and a summary that says it was stopped",
      [(ln["turn"], ln["action"]["type"], ln["execution"]["status"]) for ln in lines] == [(1, "cell", "success"), (2, "cell", "success")] and len(calls) == 2
      and summary["termination"] == {"status": "aborted", "reason": "the run was stopped before its report"} and summary["final_output"] is None and summary["infra_error"] is None
      and a_run.status == "stopped" and summary["metrics"]["turns"] == 2, summary["termination"])


class APIConnectionError(Exception):
    """As the model libraries name a server that cannot be reached."""


def unreachable(system, user):
    raise APIConnectionError("Connection refused")


lines, summary, a_run, calls = run([COUNT, unreachable])
check("the model's server not reached: the run ends as infra_error - not the model's doing - and the call that never came back has no line",
      len(lines) == 1 and summary["termination"] == {"status": "infra_error", "reason": "Connection refused"}
      and summary["infra_error"] == {"category": "model_unreachable", "message": "Connection refused"} and summary["metrics"]["infra_errors"] == 1 and a_run.status == "failed", summary["termination"])


def kernel_gone(system, user):
    def gone(code):
        raise KernelUnavailable("kernel unreachable: the executor did not answer")
    HOST._kernel.execute = gone                              # the executor goes away while the reply arrives
    return cell("print(2)")


lines, summary, a_run, calls = run([COUNT, kernel_gone])
check("the executor gone while BambooAI was acting on a reply: the reply's line is there as it stands, with the fault; the run ends as infra_error",
      len(lines) == 2 and (lines[1]["raw_content"], lines[1]["parse_status"], lines[1]["execution"]) == (cell("print(2)"), None, None)
      and lines[1]["infra_error"] == summary["infra_error"] == {"category": "executor_unreachable", "message": "kernel unreachable: the executor did not answer"}
      and lines[0]["infra_error"] is None and summary["termination"]["status"] == "infra_error", (lines[1]["infra_error"], summary["termination"]))


def ended_from_outside(system, user):
    raise KeyboardInterrupt                                  # as Ctrl-C arrives, or a plain kill of a training command, in the middle of a call


def passed_on():
    try:
        HOST.pd_agent_converse(question="How many rows does the table have?", thread_id=str(THREAD[0]), mode="quick")
    except KeyboardInterrupt:
        OUTSIDE.append(True)


OUTSIDE = []
lines, summary, a_run, calls = run([COUNT, ended_from_outside], prepare=passed_on)
check("a run whose process is being ended from outside leaves the lines it has and no summary, as where the process is killed outright; and what ended it goes on its way",
      OUTSIDE == [True] and summary is None and len(lines) == 1 and lines[0]["execution"]["status"] == "success", (OUTSIDE, summary and summary["termination"], len(lines)))


def slip(system, user):
    raise ValueError("a slip of BambooAI's own")


lines, summary, a_run, calls = run([COUNT, slip])
check("an error inside BambooAI ends the run as failed: no fault of the machines around it",
      summary["termination"] == {"status": "failed", "reason": "ValueError: a slip of BambooAI's own"} and summary["infra_error"] is None and summary["metrics"]["infra_errors"] == 0, summary["termination"])
check("faults are told by where they lie: the executor, the model's server, the provider; anything else is BambooAI's own",
      [R.fault_of(e) and R.fault_of(e)[0] for e in (KernelUnavailable("gone"), APIConnectionError("x"), type("APITimeoutError", (Exception,), {})("slow"),
                                                    type("APIStatusError", (Exception,), {"status_code": 503})("busy"), type("APIError", (Exception,), {})("bad"), ValueError("x"))]
      == ["executor_unreachable", "model_unreachable", "model_unreachable", "provider_error", "provider_error", None])


check("what running an action gave, told from the turn the session stored: a cell the executor refused; an output cut at the notebook's guard; a READ or a SEARCH past the "
      "run's limit, which did not run; a report and a question, which run nothing",
      (R.execution(Turn(kind="cell", code="import os", refused="subprocess", error="RestrictedOperation: subprocess")) or {}).get("status") == "refused"
      and R.execution(Turn(kind="cell", cell_no=3, stdout="x" + R.tools.OUTPUT_TRUNCATED))["truncated"] is True
      and R.tools.shown("y" * (R.tools.MAX_OUTPUT_CHARS + 5)).endswith(R.tools.OUTPUT_TRUNCATED) and R.execution(Turn(kind="cell", cell_no=3, stdout="x"))["truncated"] is False
      and [R.execution(Turn(kind=k, stdout=f"({k} budget for this run used: 3 of 3. Work with what the earlier ones returned.)"))["status"] for k in ("read", "search")] == ["skipped", "skipped"]
      and R.execution(Turn(kind="report", text="r")) is None and R.execution(Turn(kind="ask", text="q")) is None)


# ---------------------------------------------------------------------------------------------------- the tokens of the Analyst's replies
HOST.tokens = True                                           # as a runner's --tokens sets it (docs/TRAINING_DESIGN.md, section 14)
lines, summary, a_run, calls = run([("I look at the size first.", COUNT), act("READ D1 the wet season"), REPORT])
own, others = [ln for ln in lines if ln["step"] == "turn"], [ln for ln in lines if ln["step"] != "turn"]
check("with the tokens asked for, each of the Analyst's own calls carries them in its line - the prompt's ids, the reply's ids with the thinking's among them, how likely "
      "each was rated, the weights' versions, and that the capture is whole - and the summary says they were asked for",
      len(own) == 3 and all(list(ln["token_capture"] or {}) == ["prompt_token_ids", "completion_token_ids", "completion_logprobs", "weight_versions", "capture_complete"] for ln in own)
      and all(len(ln["token_capture"]["prompt_token_ids"]) == ln["usage"]["prompt_tokens"] and ln["token_capture"]["capture_complete"] is True
              and len(ln["token_capture"]["completion_token_ids"]) == len(ln["token_capture"]["completion_logprobs"]) == ln["usage"]["completion_tokens"] for ln in own)
      and summary["config_snapshot"]["switches"]["tokens"] is True, [ln["token_capture"] for ln in own][:1])
check("no other call carries any: not the Reader's, not the figures step's, not the steps in plain words",
      [(ln["seat"], ln["step"]) for ln in others] == [("Reader", "read"), ("Analyst", "figures"), ("Analyst", "plain")] and all(ln["token_capture"] is None for ln in others),
      [(ln["seat"], ln["step"], ln["token_capture"]) for ln in others])
with open(HOST.log_and_call_manager.run_log_file_path, encoding="utf-8") as fh:
    logged = fh.read()
check("the run log holds what it always held: that run's calls, and no tokens", '"agent": "Analyst"' in logged and "token_capture" not in logged and "completion_logprobs" not in logged, logged[:300])
HOST.tokens = False
lines, summary, a_run, calls = run([COUNT, REPORT])
check("with the tokens not asked for no line carries any, and the summary says so",
      len(lines) >= 2 and all(ln["token_capture"] is None for ln in lines) and summary["config_snapshot"]["switches"]["tokens"] is False, summary["config_snapshot"]["switches"])


# ---------------------------------------------------------------------------------------------------- the page's token view (0423)
from bambooai import token_view as TV  # noqa: E402


def viewed(chain):
    """A chain's calls in the run log, and the lines of the chain's tokens' file."""
    with open(HOST.log_and_call_manager.run_log_file_path, encoding="utf-8") as fh:
        entries = [e for e in json.load(fh) if str(e.get("chain_id")) == str(chain)]
    path = os.path.join(HOST.log_and_call_manager.log_dir, TV.FOLDER, f"{chain}.jsonl")
    if not os.path.exists(path):
        return entries, []
    with open(path, encoding="utf-8") as fh:
        return entries, [json.loads(ln) for ln in fh]


HOST.token_view = True                                       # as BAMBOO_TOKEN_VIEW=on has a host made (docs/TOKEN_VIEW_DESIGN.md, section 4)
lines, summary, a_run, calls = run([("I look at the size first.", COUNT), act("READ D1 the wet season"), REPORT])
entries, kept = viewed(HOST.chain_id)
marked = [e for e in entries if e.get("token_view")]
shown = [TV.read(HOST.log_and_call_manager.log_dir, HOST.chain_id, e["token_view"]) for e in marked]
check("with the token view on, each of the Analyst's own calls has its tokens kept in the chain's file, and the run log's entry of the call keeps the mark of their line: read "
      "back, the reply's tokens make up the reply as the log holds it, each with its three choices, the written one among them; no other call asks - not the Reader's, not "
      "the figures step's, not the steps in plain words",
      len(marked) == 3 and [e["agent"] for e in marked] == ["Analyst"] * 3 and [k["mark"] for k in kept] == [e["token_view"] for e in marked] and len(entries) > 3
      and all(s["whole"] and "".join(t[0] for t in s["reply"]) == e["content"] for s, e in zip(shown, marked))
      and all(len(t[2]) == TV.CHOICES and t[2][0][0] == t[0] for s in shown for t in s["thinking"] + s["reply"]),
      ([(e["agent"], e.get("token_view")) for e in entries], kept[:1]))
check("the run's record is what it is without the token view: no line of it carries a token, and none carries a capture, which a run's --tokens did not ask for",
      all("token_view" not in ln and ln["token_capture"] is None for ln in lines) and summary["config_snapshot"]["switches"]["tokens"] is False, [list(ln) for ln in lines][:1])
HOST.tokens = True
lines, summary, a_run, calls = run([COUNT, REPORT])
entries, kept = viewed(HOST.chain_id)
check("asked beside a run's --tokens each has its own: the record's lines carry the capture, whole, and the chain's file the token view's lines",
      len(kept) == 2 and sum(1 for e in entries if e.get("token_view")) == 2 and all("token_capture" not in e for e in entries)
      and [bool(ln["token_capture"] and ln["token_capture"]["capture_complete"]) for ln in lines if ln["step"] == "turn"] == [True, True], (kept[:1], [list(e) for e in entries][:1]))
HOST.tokens = HOST.token_view = False
lines, summary, a_run, calls = run([COUNT, REPORT])
entries, kept = viewed(HOST.chain_id)
check("with the token view off no call has a mark, and the chain has no tokens' file", len(entries) >= 2 and not any("token_view" in e for e in entries) and kept == [],
      [list(e) for e in entries][:1])
# ---------------------------------------------------------------------------------------------------- a reply with a start (0424)
def at_token(of, token, replies):
    """A branch of chain `of`, in the thread of the last run, from a token: (the record's lines, the branch's run, its calls in the run log, the lines of its
    tokens' file, what the provider was given and answered). The provider writes the reply on as the adapter's server does."""
    H.SCENARIO = Script(replies)
    del CALLS[:]
    was = HOST.chain_id
    HOST.pd_agent_converse(question="", thread_id=str(THREAD[0]), chain_id=of, token=token)
    if HOST.chain_id == was:
        return None, None, [], [], []
    entries, kept = viewed(HOST.chain_id)
    return lines_of(os.path.join(WORK, "training", "sessions", f"{THREAD[0]}-{HOST.chain_id}")), HOST.notebook.runs.get(str(HOST.chain_id)), entries, kept, list(CALLS)


HOST.token_view = True
FIRST = [("I look at the size first.", COUNT), REPORT]
lines, summary, first, calls = run(FIRST)
entries, kept = viewed(first.id)
marks = [t.usage.get("token_view") for t in first.turns if not t.step]
check("the turn keeps the mark of the line its reply's tokens were kept as - the mark the run log's entry of the call holds",
      len(marks) == 2 and marks == [e["token_view"] for e in entries if e.get("token_view")] == [k["mark"] for k in kept] and all(len(m) == 12 for m in marks), (marks, kept[:1]))
b_lines, b_run, b_entries, b_kept, b_calls = at_token(first.id, {"mark": marks[0], "part": "thinking", "i": 2, "choice": 1}, FIRST)
STOOD = {"kept": 2, "choices": [{"at": 2, "part": "thinking", "place": 3, "chosen": " other1", "instead_of": " at", "made_in": b_run.id if b_run else None}]}
b_shown = TV.read(HOST.log_and_call_manager.log_dir, b_run.id, b_kept[0]["mark"]) if b_kept else {}
f_shown = TV.read(HOST.log_and_call_manager.log_dir, first.id, marks[0])
check("a branch from a token of the first reply's thinking, through the host: the provider is given the very messages the first reply was asked with, and writes on from "
      "the reply's kept tokens and the choice taken in place of the token written; the turn is read as any turn, and the run ends with its report. The run keeps the "
      "chain, turn 0 and the choice",
      b_run is not None and b_run.status == "answered" and b_run.branch == {"of": first.id, "turn": 0, "token": STOOD} and not any(t.kept for t in b_run.turns)
      and b_calls[0][0] == calls[0][0] and b_run.cells()[0].stdout.startswith("rows 200"), (b_run and b_run.branch, b_run and b_run.status))
check("the record's line of the call with a start says so - what was kept and the choice that stands - and holds the reply whole: the kept thinking, the choice, what was "
      "written after it. No other line of that record has the field, and no line of a run whose replies are the model's own. The run log's entry says the same, and the "
      "line of the call's tokens holds the kept tokens with the ratings they were written with, the chosen one, and the new ones",
      b_lines[0].get("reply_start") == STOOD and b_lines[0]["raw_reasoning"] == "I look other1 the size first." and b_lines[0]["turn"] == 1
      and not any("reply_start" in ln for ln in b_lines[1:]) and not any("reply_start" in ln for ln in lines)
      and b_entries[0].get("reply_start") == STOOD and not any("reply_start" in e for e in b_entries[1:]) and b_kept[0]["start"] == STOOD and b_kept[0]["whole"] is True
      and [t[0] for t in b_shown["thinking"]] == ["I", " look", " other1", " the", " size", " first."] and [t[:3] for t in b_shown["thinking"][:2]] == f_shown["thinking"][:2]
      and b_shown["thinking"][2][2] == f_shown["thinking"][2][2] and [t[:3] for t in b_shown["reply"]] == f_shown["reply"]
      and [t[3] for t in b_shown["thinking"]] == ["kept", "kept", "chosen", "", "", ""] and {t[3] for t in b_shown["reply"]} == {""},
      (b_lines[0].get("reply_start"), b_lines[0]["raw_reasoning"], b_kept[:1]))
own = b_run.turns[0].usage.get("token_view")
c_lines, c_run, _, c_kept, _ = at_token(b_run.id, {"mark": own, "part": "thinking", "i": 4, "choice": 1}, FIRST)
d_lines, d_run, _, d_kept, _ = at_token(b_run.id, {"mark": own, "part": "thinking", "i": 1, "choice": 1}, FIRST)
check("gone on from again: from a token the branch wrote itself, after its choice, the choice made before still stands - with the chain it was made in - and the new one "
      "follows it; from a token before that choice, one the branch only kept, the new choice stands alone. Each is a branch of the chain the first reply is a reply of",
      c_run is not None and c_run.branch == {"of": first.id, "turn": 0, "token": {"kept": 4, "choices": [STOOD["choices"][0], {"at": 4, "part": "thinking", "place": 5, "chosen": " other1",
                                                                                                                   "instead_of": " size", "made_in": c_run.id}]}}
      and c_lines[0]["raw_reasoning"] == "I look other1 the other1 first." and c_lines[0]["reply_start"] == c_run.branch["token"] and c_kept[0]["start"] == c_run.branch["token"]
      and d_run is not None and d_run.branch == {"of": first.id, "turn": 0, "token": {"kept": 1, "choices": [{"at": 1, "part": "thinking", "place": 2, "chosen": " other1",
                                                                                                                 "instead_of": " look", "made_in": d_run.id}]}}
      and d_lines[0]["raw_reasoning"] == "I other1 at the size first.", (c_run and c_run.branch, c_lines and c_lines[0]["raw_reasoning"], d_run and d_run.branch))
e_lines, e_run, e_entries, e_kept, e_calls = at_token(first.id, {"mark": marks[1], "part": "reply", "i": 5, "choice": 1}, [REPORT])
check("a branch from a token of a later reply keeps the turns before it: the cell is kept, the reply with the start is the report's, and the record's first line - the "
      "second turn's - says what it began with",
      e_run is not None and e_run.status == "answered" and e_run.branch["turn"] == 1 and e_run.branch["token"]["choices"][0]["chosen"] == " other1"
      and e_run.branch["token"]["choices"][0]["instead_of"] == " as" and [t.kept for t in e_run.turns if not t.step] == ["kept", ""]
      and e_lines[0]["turn"] == 2 and e_lines[0]["reply_start"] == e_run.branch["token"] and e_calls[0][0] == calls[1][0]
      and "- Question other1 understood: q" in e_lines[0]["raw_content"], (e_run and e_run.branch, e_lines and e_lines[0]["turn"]))
HOST.token_view = False
# ---------------------------------------------------------------------------------------------------- an answer that dropped, and a record that fails
class Dropped(Exception):
    """A connection that drops in the middle of an answer."""


_stream, _dropped = H.llm_stream, []


def dropping(prompts, lacm, om, chain, messages, *a, **k):
    if not _dropped:
        _dropped.append(True)
        om.print_wrapper("half a thought of the answer that dropped", end="", flush=True, chain_id=chain, thought=True)
        raise Dropped("connection reset")
    return _stream(prompts, lacm, om, chain, messages, *a, **k)


H.llm_stream, H.TRANSPORT_ERRORS = dropping, (Dropped,)
with mock.patch("time.sleep"):                               # the model layer waits before it asks again
    lines, summary, a_run, calls = run([("the thinking of the answer that came", COUNT), REPORT])
H.llm_stream, H.TRANSPORT_ERRORS = _stream, ()
check("where the model layer asks again after an answer that dropped, the line holds the thinking of the answer that came, and none of the one that dropped",
      lines[0]["raw_reasoning"] == "the thinking of the answer that came" and _dropped == [True] and summary["termination"]["status"] == "completed"
      and R.REASKED in "The model connection dropped mid-answer (x); re-asking the model in 5s [1/3].", lines[0]["raw_reasoning"])

_tally, _failed = R.Record._tally, []


def failing(self, line):
    if not _failed:
        _failed.append(True)
        raise OSError("no space left on device")
    return _tally(self, line)


_said = []
R.logger.addHandler(_handler)
with mock.patch.object(R.Record, "_tally", failing):
    lines, summary, a_run, calls = run([COUNT, REPORT])
R.logger.removeHandler(_handler)
check("when the record itself fails the run goes on to its report, the log says so once, and the summary says the record is not to be trusted",
      a_run.status == "answered" and a_run.report and len(lines) == len(calls) - 1 and len([m for m in _said if "the record in" in m and "the run goes on" in m]) == 1
      and summary["infra_error"] == {"category": "internal", "message": "the record failed: OSError: no space left on device"} and summary["termination"]["status"] == "infra_error",
      (summary["infra_error"], _said))
check("a run leaves no record open behind it: the host and the log manager hold none between runs", HOST._record is None and HOST.log_and_call_manager.record is None)

_loose_reply = "###STEP###\ns\n###NOTE###\nn\n###ACTION\nCELL\n```python\nprint(1)\n```"
check("a reply with a marker line written loosely is one BambooAI repaired - the note names it, the action is the cell as written - and the same reply written exactly is valid",
      R.read_as(_loose_reply, Turn(kind="cell", code="print(1)")) == ({"state": "repaired", "valid": False, "notes": ["loose_marker"]}, {"type": "cell", "accepted_payload": "print(1)"})
      and R.read_as(_loose_reply.replace("###NOTE###", "### NOTE").replace("###ACTION\n", "###ACTION###\n"), Turn(kind="cell", code="print(1)"))[0]["notes"] == ["loose_marker"]
      and R.read_as(_loose_reply.replace("###ACTION\n", "###ACTION###\n"), Turn(kind="cell", code="print(1)")) == ({"state": "valid", "valid": True, "notes": []}, {"type": "cell", "accepted_payload": "print(1)"}),
      R.read_as(_loose_reply, Turn(kind="cell", code="print(1)")))
check("a reply that was one python block and nothing else, taken as the cell, is repaired too, with a note of its own",
      R.read_as("```python\nprint(1)\n```", Turn(kind="cell", code="print(1)")) == ({"state": "repaired", "valid": False, "notes": ["bare_cell"]}, {"type": "cell", "accepted_payload": "print(1)"}),
      R.read_as("```python\nprint(1)\n```", Turn(kind="cell", code="print(1)")))
_ft = Turn(kind="cell", code="print('the table')\nundefined_name", stdout="the table\n", error="Traceback (most recent call last):\nNameError: name 'undefined_name' is not defined")
check("a failed step's record holds what the cell printed before the error (0435), beside the error's kind and message",
      (lambda e: (e["status"], e["stdout"], e["error_type"], e["state_committed"]))(R.execution(_ft)) == ("error", "the table\n", "NameError", False), R.execution(_ft))
HOST.cleanup()
n_fail = sum(1 for _, ok in results if not ok)
print(f"\n{len(results) - n_fail} passed, {n_fail} failed")
sys.exit(1 if n_fail else 0)
