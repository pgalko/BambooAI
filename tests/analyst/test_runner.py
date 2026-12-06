"""One episode (docs/TRAINING_DESIGN.md, sections 8 to 10): a dataset's description, a task, and the run of one task on
its dataset, recorded - with the walk's scripted provider (tools/stack/harness_models.py) in the vLLM adapter's place.
The kernel runs on this machine; one episode at the end runs in an executor of its own, as a container would give it:
the walk's executor process stands for the container, and a stand-in for the `docker` command says where it is.

    python3 tests/analyst/test_runner.py
"""
import contextlib
import io
import json
import os
import signal
import socket
import stat
import subprocess
import sys
import tempfile
import time
import urllib.request
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path[:0] = [HERE, ROOT, os.path.join(ROOT, "delve"), os.path.join(ROOT, "tools", "stack")]
import _stubs  # noqa: E402,F401  (fakes only what is absent)

os.environ.update(OPENAI_API_KEY="x", STACK_STREAM_DELAY="0", BAMBOO_TRAINING="on")
os.environ.pop("AUTH_MODE", None)
# the kernel's worker starts in each episode's working folder: the paths it is given are made whole here - and it imports
# plotly, so the stack's stand-in is among them where the real one is absent
_paths = [os.path.abspath(p) for p in os.environ.get("PYTHONPATH", "").split(os.pathsep) if p]
if "plotly" in _stubs.FAKE:
    _paths.insert(0, os.path.join(ROOT, "tools", "stack", "fakepkgs"))
if _paths:
    os.environ["PYTHONPATH"] = os.pathsep.join(_paths)

import harness_models as H  # noqa: E402
from scenarios import field_trial as FT  # noqa: E402

sys.modules["bambooai.models.vllm_models"] = H          # the scripted provider, where the model layer looks for the vLLM adapter
BASE = tempfile.mkdtemp(prefix="runner_")
os.chdir(BASE)                                          # the product's modules make their log folder where they are loaded
from bambooai import cli, record, runner, training  # noqa: E402

results = []


def check(name, cond, detail=""):
    results.append((name, bool(cond)))
    print(("  ok   " if cond else "  FAIL ") + name + ("" if cond else f"  <- {str(detail)[:700]}"))


def refused(call, *args, kind=ValueError):
    """What a call says when it refuses, '' when it does not."""
    try:
        call(*args)
    except kind as exc:
        return str(exc) or type(exc).__name__
    return ""


def written(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text if isinstance(text, str) else json.dumps(text))
    return path


# the executor that stands for an episode's container in the last part: started now, used when it has come up
def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


PORT = free_port()
EXECUTOR = subprocess.Popen([sys.executable, "-u", os.path.join(ROOT, "tools", "stack", "executor_launcher.py"), "--port", str(PORT),
                             "--workdir", tempfile.mkdtemp(prefix="runner_executor_")], cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL,
                            start_new_session=True)

# ---------------------------------------------------------------------------------------------------- a dataset's description
SEAT = {"model": "scripted", "provider": "vllm", "reasoning_effort": "high", "max_tokens": 16000, "temperature": 0}
CONFIG = written(os.path.join(BASE, "setup.json"), {
    "agent_configs": [{"agent": name, "details": dict(SEAT)} for name in ("Analyst", "Reader")],
    "model_properties": {"scripted": {"capability": "reasoning", "prompt_tokens": 0.001, "completion_tokens": 0.002, "reasoning_efforts": ["low", "medium", "high"]}}})
DATA_ROOT = os.path.join(BASE, "datasets")
SURVEY = "soil,ph\nclay,6.1\nloam,6.6\nsand,5.8\n"


def made(name, files, **more):
    """A dataset folder as a generator makes one: the field trial's table, a survey beside it, files the description
    does not list, and the description."""
    folder = os.path.join(DATA_ROOT, name)
    os.makedirs(folder, exist_ok=True)
    FT.make_dataset(os.path.join(folder, FT.DATASET_NAME))
    for extra in ("soil_survey.csv", "not_listed.csv", "notes_of_mine.txt", "older_table.csv"):
        written(os.path.join(folder, extra), SURVEY)
    written(os.path.join(folder, training.DESCRIPTION), {"name": name, "files": files, **more})
    return folder


TWO = [{"role": "primary", "path": FT.DATASET_NAME}, {"role": "auxiliary", "path": "soil_survey.csv"}]
gen = made("field-trial-gen-0001", TWO)
said = training.dataset(gen)
check("a generator's description needs a name and, for each file, its role and path: what it leaves out is filled in - a file is shown, or placed, under its own name",
      (said["name"], said["folder"]) == ("field-trial-gen-0001", gen)
      and [(f["role"], f["path"], f.get("shown_as"), f.get("placed_at"), f["source"]) for f in said["files"]]
      == [("primary", FT.DATASET_NAME, FT.DATASET_NAME, None, os.path.join(gen, FT.DATASET_NAME)), ("auxiliary", "soil_survey.csv", None, "soil_survey.csv", os.path.join(gen, "soil_survey.csv"))], said)
held = training.verify(said)
check("held against its folder, a description gets each file's fingerprint; a record keeps it without this machine's own paths",
      [f["sha256"] for f in held["files"]] == [training.fingerprint(f["source"]) for f in said["files"]] and len(held["files"][0]["sha256"]) == 64
      and training.listing(held) == {"name": "field-trial-gen-0001", "files": [{"role": "primary", "path": FT.DATASET_NAME, "shown_as": FT.DATASET_NAME, "sha256": held["files"][0]["sha256"]},
                                                                             {"role": "auxiliary", "path": "soil_survey.csv", "placed_at": "soil_survey.csv", "sha256": held["files"][1]["sha256"]}]},
      training.listing(held))
locked = made("field-trial-6-seasons", [{"role": "primary", "path": FT.DATASET_NAME, "shown_as": "trial.csv", "rows": 720, "columns": 6, "sha256": held["files"][0]["sha256"]},
                                         {"role": "auxiliary", "path": "soil_survey.csv", "placed_at": "surveys/soil_survey.csv", "sha256": held["files"][1]["sha256"]}],
              schema_version="1.0", locked_at_utc="2026-12-06T02:10:00Z", source={"kind": "upload"})
kept = training.verify(training.dataset(locked))
check("a locked description is kept as it stands: the name a file was shown under, the place it was put at, its rows and columns, where the data came from",
      (kept["files"][0]["shown_as"], kept["files"][0]["rows"], kept["files"][1]["placed_at"], kept["source"], kept["locked_at_utc"])
      == ("trial.csv", 720, "surveys/soil_survey.csv", {"kind": "upload"}, "2026-12-06T02:10:00Z"), kept)
changed = made("field-trial-changed", [dict(f) for f in training.listing(kept)["files"]])
written(os.path.join(changed, "soil_survey.csv"), SURVEY + "peat,4.9\n")
gone = made("field-trial-gone", TWO)
os.remove(os.path.join(gone, "soil_survey.csv"))
check("a file that differs from its fingerprint, or is listed and not there, is a fault of the dataset - never a run",
      "soil_survey.csv has changed" in refused(training.verify, training.dataset(changed), kind=training.DatasetFault)
      and "soil_survey.csv is listed and is not there" in refused(training.verify, training.dataset(gone), kind=training.DatasetFault))
bad = {"no description": None, "no name": {"files": TWO}, "no files": {"name": "x"}, "an unknown role": {"name": "x", "files": [{"role": "table", "path": FT.DATASET_NAME}]},
       "no path": {"name": "x", "files": [{"role": "primary"}]}, "two main tables": {"name": "x", "files": [TWO[0], {"role": "primary", "path": "older_table.csv"}]},
       "a file of another folder": {"name": "x", "files": [{"role": "auxiliary", "path": "../field-trial-gen-0001/soil_survey.csv"}]},
       "a place outside the user's files": {"name": "x", "files": [{"role": "auxiliary", "path": "soil_survey.csv", "placed_at": "../../etc/soil.csv"}]}}
why = {}
for label, description in bad.items():
    folder = made("bad-" + label.replace(" ", "-").replace("'", ""), TWO)
    if description is None:
        os.remove(os.path.join(folder, training.DESCRIPTION))
    else:
        written(os.path.join(folder, training.DESCRIPTION), description)
    why[label] = refused(training.dataset, folder)
check("a description that cannot be read as one is refused with what is wrong: none there, no name, no files, an unknown role, no path, two main tables, a file of another "
      "folder, a place outside the user's files", all(why.values()) and "more than one primary" in why["two main tables"] and "dataset.json" in why["no description"], why)
named = {"notes under another name": ([{"role": "context", "path": "notes_of_mine.txt"}], "notes_of_mine.txt has the role context, but BambooAI knows the notes file by its name: the name must begin with context_notes_"),
         "codes under another name": ([{"role": "codes", "path": "older_table.csv"}], "older_table.csv has the role codes, but BambooAI knows the codes file by its name: the name must begin with context_codes_"),
         "notes under the codes' name": ([{"role": "context", "path": "soil_survey.csv", "placed_at": "context_codes_2026.csv"}],
                                         "context_codes_2026.csv has the role context, but BambooAI knows the notes file by its name: the name must begin with context_notes_"),
         "a file under the notes' name": ([{"role": "auxiliary", "path": "soil_survey.csv", "placed_at": "context_notes_2026.csv"}], "context_notes_2026.csv is named as the notes file: it needs the role context, or another name"),
         "a file under the codes' name, in a folder": ([{"role": "auxiliary", "path": "soil_survey.csv", "placed_at": "surveys/context_codes_2026.csv"}],
                                                       "context_codes_2026.csv is named as the codes file: it needs the role codes, or another name")}
told = {label: refused(training.dataset, made(f"named-{n}", TWO[:1] + files)) for n, (label, (files, _)) in enumerate(named.items())}
check("the notes and their codes are known to a host by the name a file is placed under, so a description where a file's name and its role disagree is refused, with the name it "
      "takes: notes, or codes, under another name; notes under the codes' name; a file beside the table under either name",
      told == {label: f"named-{n}: {said_}" for n, (label, (_, said_)) in enumerate(named.items())}, told)
well = made("named-well", TWO + [{"role": "context", "path": "notes_of_mine.txt", "placed_at": "notes/context_notes_2026.csv"}, {"role": "codes", "path": "older_table.csv", "placed_at": "context_codes_2026.csv"},
                                 {"role": "document", "path": "not_listed.csv", "placed_at": "context_notes_guide.txt"}])
check("the name that counts is the one a file is placed under, whatever it is called in the dataset's folder; a document is no file beside the table, and its name is its own",
      refused(training.dataset, well) == "" and [(f["role"], f["path"], f["placed_at"]) for f in training.dataset(well)["files"][2:]]
      == [("context", "notes_of_mine.txt", "notes/context_notes_2026.csv"), ("codes", "older_table.csv", "context_codes_2026.csv"), ("document", "not_listed.csv", "context_notes_guide.txt")],
      refused(training.dataset, well))

# ---------------------------------------------------------------------------------------------------- a task
TASK = {"task_id": "ft-001", "prompt": FT.QUESTIONS[0], "data": "field-trial-gen-0001", "metadata": {"split": "dev", "family": "adjusted-comparison"}}
check("a task needs its id, its question and its data; the rest has defaults - Deep, the mode's own turn limit, no web search, no figures step",
      runner.task(TASK) == {**TASK, "mode": "deep", "max_turns": None, "search": False, "figures": False}
      and runner.task({"task_id": "t", "prompt": "q", "data": None, "mode": "quick", "max_turns": 4, "search": True, "figures": True})
      == {"task_id": "t", "prompt": "q", "data": None, "mode": "quick", "max_turns": 4, "search": True, "figures": True, "metadata": {}}, runner.task(TASK))
wrong = [{"prompt": "q", "data": None}, {"task_id": "a/b", "prompt": "q", "data": None}, {"task_id": "t", "prompt": " ", "data": None}, {"task_id": "t", "prompt": "q"},
         {"task_id": "t", "prompt": "q", "data": None, "mode": "slow"}, {"task_id": "t", "prompt": "q", "data": None, "max_turns": 0},
         {"task_id": "t", "prompt": "q", "data": None, "metadata": "dev"}, {"task_id": "t", "prompt": "q", "data": None, "brief": {}}, "t"]
check("a task that cannot be run is refused with what is wrong: no id, an id that cannot name a folder, no question, no data field, an unknown mode, no turns, metadata that "
      "is no object, a field the list does not know, a line that is no object", all(refused(runner.task, t) for t in wrong), [refused(runner.task, t) for t in wrong])
LIST = written(os.path.join(BASE, "lists", "dev_tasks.jsonl"), json.dumps(TASK) + "\n\n" + json.dumps({"task_id": "ft-002", "prompt": "And regime C?", "data": None}) + "\n")
twice = written(os.path.join(BASE, "lists", "twice.jsonl"), json.dumps(TASK) + "\n" + json.dumps(TASK) + "\n")
broken = written(os.path.join(BASE, "lists", "broken.jsonl"), json.dumps(TASK) + "\n{not json\n")
check("a task file holds one task a line; an empty line is passed over; an id used twice and a line that cannot be read are refused, each with its line's number",
      [t["task_id"] for t in runner.tasks(LIST)] == ["ft-001", "ft-002"] and "line 2" in refused(runner.tasks, twice) and "used twice" in refused(runner.tasks, twice)
      and "line 2" in refused(runner.tasks, broken), (refused(runner.tasks, twice), refused(runner.tasks, broken)))
beside = made("beside", TWO)
os.rename(beside, os.path.join(BASE, "lists", "beside"))
check("a task's data is a dataset's name under the data root, or a path to its folder - absolute, or from the folder of the task file; null is a question without data",
      runner.dataset_folder("field-trial-gen-0001", DATA_ROOT, os.path.join(BASE, "lists")) == gen
      and runner.dataset_folder("beside", DATA_ROOT, os.path.join(BASE, "lists")) == os.path.join(BASE, "lists", "beside")
      and runner.dataset_folder(gen, "/nowhere", "/nowhere") == gen and runner.dataset_folder(None, DATA_ROOT, BASE) is None
      and "no dataset 'missing'" in refused(runner.dataset_folder, "missing", DATA_ROOT, BASE))

# ---------------------------------------------------------------------------------------------------- an episode
CALLS = []                                   # the messages of every call the provider answered
_reply = H._reply


def _spy(messages):
    out = _reply(messages)
    CALLS.append(json.loads(json.dumps(messages)))
    return out


H._reply = _spy
RESULT = os.path.join(BASE, "runs", "new")


def run(task, attempt=0, **more):
    """One episode of a task: (its exit code, its record's lines, its summary, the messages the provider answered)."""
    del CALLS[:]
    folder = os.path.join(RESULT, "episodes", task["task_id"], str(attempt))
    more.setdefault("data", runner.dataset_folder(task["data"], DATA_ROOT, BASE))
    more.setdefault("compute", "local")
    code = runner.episode(runner.task(task), folder, CONFIG, attempt=attempt, **more)
    with open(os.path.join(folder, record.TURNS), encoding="utf-8") as fh:
        lines = [json.loads(ln) for ln in fh]
    with open(os.path.join(folder, record.SUMMARY), encoding="utf-8") as fh:
        return code, lines, json.load(fh), list(CALLS), folder


H.load("field_trial")
before = sorted(os.listdir(BASE))
code, lines, summary, calls, folder = run(TASK, meta={"policy_version": "17"})
check("an episode asks the task's question on its dataset and leaves the run's record in the result folder, by task and attempt: two files, and nothing else anywhere - "
      "its working folder, which stood beside them while it ran, is gone",
      code == 0 and sorted(os.listdir(folder)) == [record.SUMMARY, record.TURNS] and folder == os.path.join(RESULT, "episodes", "ft-001", "0")
      and sorted(os.listdir(BASE)) == sorted(before + ["runs"]) and os.getcwd() == BASE and summary["termination"]["status"] == "completed",
      (code, sorted(os.listdir(folder)), sorted(os.listdir(BASE))))
check("the record says which episode it is: the task, the attempt, an id of its own, the task's metadata with what the command adds, and the question",
      (summary["task_id"], summary["attempt_index"], summary["external_metadata"]) == ("ft-001", 0, {"split": "dev", "family": "adjusted-comparison", "policy_version": "17"})
      and summary["episode_id"].startswith("ft-001-0-") and len(summary["episode_id"]) == len("ft-001-0-") + 4 and summary["input_spec"]["prompt"] == FT.QUESTIONS[0]
      and {(ln["episode_id"], ln["task_id"]) for ln in lines} == {(summary["episode_id"], "ft-001")}, {k: summary[k] for k in ("episode_id", "task_id", "attempt_index", "external_metadata")})
check("... and on which dataset: its name and each file with its fingerprint",
      summary["input_spec"]["dataset"] == training.listing(held) and summary["input_spec"]["data"]["name"] == FT.DATASET_NAME, summary["input_spec"]["dataset"])
check("in an episode the only model calls are the Analyst's turns: no figures step, no steps in plain words, no web search - and the replay still runs",
      [(ln["seat"], ln["step"]) for ln in lines] == [("Analyst", "turn")] * len(lines) and len(lines) == len(calls) >= 5
      and summary["config_snapshot"]["switches"] == {"search": False, "figures": False, "tokens": False} and "## Figures" not in summary["final_output"]["report_text"]
      and summary["verification"]["replay"]["status"] == "reproduced" and summary["config_snapshot"]["budget"]["mode"] == "deep", [(ln["seat"], ln["step"]) for ln in lines])
_data = calls[0][1]["content"]
check("the model is shown the dataset as the page shows one: the main table under its name, the file beside it at its place, and no file the description does not list",
      f"File: {FT.DATASET_NAME}\n`df`: 720 rows" in _data and "datasets/local/soil_survey.csv" in _data and not any(n in _data for n in ("not_listed", "notes_of_mine", "older_table")))

NOTE = "- Question as understood: q\n- Best estimate so far: none yet\n- Held fixed: -\n- Open doubts: -\n- Plan: p\n- Names: df"


def act(body):
    return f"###STEP###\nNext.\n###NOTE###\n{NOTE}\n###ACTION###\n{body}"


def cell(code):
    return act("CELL\n```python\n" + code + "\n```")


class Script:
    """The scripted model of one episode: the Analyst's replies in order - a text, or a function of the prompt that gives
    one - and NONE for the figures step."""

    def __init__(self, *replies):
        self.replies = list(replies)

    def reply(self, system, user):
        out = "NONE" if system.startswith("You are drawing the figures") else self.replies.pop(0)
        return "", out(system, user) if callable(out) else out


LOOK = cell("import os\nprint(sorted(os.listdir('datasets/local')), sorted(os.listdir('datasets/local/surveys')) if os.path.isdir('datasets/local/surveys') else '-')\n"
            "print(len(df), list(df.columns)[:2])")
REPORT = act("REPORT\n# The table has 720 rows\n\nThe table has 720 rows [cell 1].")
H.SCENARIO = Script(LOOK, REPORT)
code, lines, summary, calls, folder = run({"task_id": "ft-003", "prompt": "How many rows?", "data": "field-trial-6-seasons"})
check("a run is given the listed files and no others - a folder with five files of which two are listed: the kernel sees the table and one file, at the place the description gives it",
      lines[0]["execution"]["stdout"].splitlines()[:2] == ["['surveys'] ['soil_survey.csv']", "720 ['plot_id', 'regime']"] and code == 0
      and "File: trial.csv\n" in calls[0][1]["content"] and "datasets/local/surveys/soil_survey.csv" in calls[0][1]["content"], lines[0]["execution"])
H.SCENARIO = Script(cell("print(1)"), cell("print(2)"), cell("print(3)"), REPORT)
code, lines, summary, calls, folder = run({"task_id": "ft-004", "prompt": "Count.", "data": None, "mode": "quick", "max_turns": 2, "figures": True}, attempt=1)
check("a task's own turn limit, its mode and its figures step are the episode's; a question without data runs with none; a second attempt has a folder of its own",
      [(ln["turn"], ln["step"]) for ln in lines] == [(1, "turn"), (2, "turn"), (3, "forced_report"), (None, "figures")] and summary["termination"]["status"] == "max_turns"
      and (summary["config_snapshot"]["budget"]["mode"], summary["config_snapshot"]["budget"]["turns"], summary["config_snapshot"]["switches"]["figures"]) == ("quick", 2, True)
      and summary["input_spec"]["dataset"] is None and folder.endswith(os.path.join("ft-004", "1")) and summary["attempt_index"] == 1 and code == 0,
      ([(ln["turn"], ln["step"]) for ln in lines], summary["termination"]))


def slow(system, user):
    time.sleep(1.6)                                          # the reply is still on its way when the time limit is reached
    return cell("print(1)")


H.SCENARIO = Script(slow, cell("print(2)"), REPORT)
code, lines, summary, calls, folder = run({"task_id": "ft-005", "prompt": "Count.", "data": None}, time_limit=1)
check("at the time limit the episode is stopped before its next call: it ends as aborted, the summary says why, and that is an ending of its own",
      code == 0 and len(lines) == 1 and summary["termination"] == {"status": "aborted", "reason": "the time limit of 1 seconds was reached"} and summary["infra_error"] is None,
      (code, len(lines), summary["termination"]))
H.SCENARIO = Script(act("ASK Which season do you mean?"))
code, lines, summary, calls, folder = run({"task_id": "ft-006", "prompt": "Compare the seasons.", "data": None})
check("an episode never waits for a person: a question to the person ends it there, as asked", code == 0 and summary["termination"]["status"] == "asked" and len(lines) == 1, summary["termination"])
H.SCENARIO = Script(cell("print(1)"), REPORT)
code, lines, summary, calls, folder = run({"task_id": "ft-012", "prompt": "Count.", "data": None, "mode": "quick", "max_turns": 1, "figures": True}, tokens=True)
check("an episode asked for its tokens (docs/TRAINING_DESIGN.md, section 14): every call of the Analyst's own carries them in its line - a turn, and the report asked for at "
      "the turn limit -, the figures step none, and the summary says the tokens were asked for",
      code == 0 and [(ln["step"], (ln["token_capture"] or {}).get("capture_complete")) for ln in lines] == [("turn", True), ("forced_report", True), ("figures", None)]
      and summary["config_snapshot"]["switches"]["tokens"] is True, ([(ln["step"], ln["token_capture"] and ln["token_capture"]["capture_complete"]) for ln in lines], summary["config_snapshot"]["switches"]))

# ---------------------------------------------------------------------------------------------------- an episode that is no run
H.SCENARIO = Script(REPORT)
code, lines, summary, calls, folder = run({"task_id": "ft-007", "prompt": "Count.", "data": "field-trial-changed"}, tokens=True)
check("a dataset whose file has changed ends the episode as a fault of the machines around it, before any call: no line, a summary that says which file, and the code for "
      "run it again",
      code == 2 and lines == [] and calls == [] and summary["termination"]["status"] == "infra_error" and summary["infra_error"]["category"] == "dataset_changed"
      and "soil_survey.csv has changed" in summary["infra_error"]["message"] and summary["input_spec"]["prompt"] == "Count."
      and summary["input_spec"]["dataset"]["name"] == "field-trial-changed" and summary["task_id"] == "ft-007", (code, summary["infra_error"]))
check("... and the summary of an episode that never ran says how it was asked: with its tokens", summary["config_snapshot"]["switches"]["tokens"] is True, summary["config_snapshot"]["switches"])


class APIConnectionError(Exception):
    """As the model libraries name a server that cannot be reached."""


def unreachable(system, user):
    raise APIConnectionError("Connection refused")


H.SCENARIO = Script(unreachable)
code, lines, summary, calls, folder = run({"task_id": "ft-008", "prompt": "Count.", "data": None})
check("the model's server not reached ends the episode the same way: to be run again", code == 2 and summary["infra_error"]["category"] == "model_unreachable", (code, summary["infra_error"]))
H.SCENARIO = Script(cell("print(1)"), REPORT)
code, lines, summary, calls, folder = run({"task_id": "ft-008", "prompt": "Count.", "data": None})
check("an episode run again replaces its earlier record", code == 0 and summary["termination"]["status"] == "completed" and summary["infra_error"] is None and len(lines) == 2, (code, summary["termination"]))
made("with-a-document", TWO + [{"role": "document", "path": "notes_of_mine.txt"}])
H.SCENARIO = Script(cell("print(open('datasets/local/documents/D1/text.md').read().splitlines()[0])"), REPORT)
code, lines, summary, calls, folder = run({"task_id": "ft-009", "prompt": "What do the notes hold?", "data": "with-a-document"})
check("a dataset's document is attached to the episode's thread as an upload in the page is: the prompt carries its map, and a cell opens its text in the kernel",
      code == 0 and summary["termination"]["status"] == "completed" and "Documents attached to this thread (1)." in calls[0][-1]["content"]
      and "D1 - notes_of_mine.txt" in calls[0][-1]["content"] and lines[0]["execution"]["stdout"].startswith("# D1 - notes_of_mine.txt"), (code, lines[0]["execution"]))
sheet = made("with-a-sheet", TWO + [{"role": "document", "path": "older_table.csv"}])
check("a document of a kind a thread would refuse stops the episode before it starts, with a line that says so - and no record is made of what was never an episode",
      "older_table.csv" in refused(lambda: runner.episode(runner.task(TASK), os.path.join(RESULT, "episodes", "ft-010b", "0"), CONFIG, sheet, compute="local"))
      and not os.path.exists(os.path.join(RESULT, "episodes", "ft-010b")))

# ---------------------------------------------------------------------------------------------------- the person's list of codes
class Host:
    """What `place` asks of a host."""
    api_client, auxiliary_datasets, df, user_id = None, [], None, "local"

    def __init__(self, folder):
        self.folder, self.put = folder, []

    def _user_storage(self):
        return os.path.join(self.folder, "storage", "local")

    def _put_aux_file(self, path, data):
        self.put.append((path, data))
        return True


notes = made("with-notes", TWO + [{"role": "context", "path": "context_notes_2026-01-01_to_2026-06-30.csv"}, {"role": "codebook", "path": "codebook.json"}])
written(os.path.join(notes, "context_notes_2026-01-01_to_2026-06-30.csv"), "id,kind,date,text\nC.1,note,2026-01-03,wet week\n")
written(os.path.join(notes, "codebook.json"), {"codes": []})
_host = Host(os.path.join(BASE, "placed"))
runner.place(_host, training.verify(training.dataset(notes)), "1")
check("a dataset's files are put where the page puts them: the table loaded and named, each file beside it as its bytes at its place under the user's files, the notes "
      "under the name BambooAI knows them by, and the person's list of codes where the notes' codes are counted from",
      len(_host.df) == 720 and _host.df_name == FT.DATASET_NAME and _host.load_params == {"source": "file", "name": FT.DATASET_NAME, "df_id": _host.df_id}
      and _host.put == [("datasets/local/soil_survey.csv", SURVEY.encode()), ("datasets/local/context_notes_2026-01-01_to_2026-06-30.csv", b"id,kind,date,text\nC.1,note,2026-01-03,wet week\n")]
      and _host.auxiliary_datasets == [p for p, _ in _host.put]
      and json.load(open(os.path.join(BASE, "placed", "storage", "local", "context", "codebook.json"))) == {"codes": []}, (_host.put, _host.auxiliary_datasets))

# ---------------------------------------------------------------------------------------------------- the command
HOME = os.path.join(BASE, "home")


def command(*args, switch="on"):
    """`bambooai episode ...` in a working folder of its own: (how it ended, what it printed)."""
    said_out = io.StringIO()
    with mock.patch.dict(os.environ, {"BAMBOO_HOME": HOME}), contextlib.redirect_stdout(said_out), contextlib.redirect_stderr(said_out):
        os.environ.pop("BAMBOO_TRAINING", None)
        if switch:
            os.environ["BAMBOO_TRAINING"] = switch
        try:
            cli.main(["episode", *args, "--home", HOME])
            ended = None
        except SystemExit as exc:
            ended = exc.code
    return ended, said_out.getvalue()


OUT = os.path.join(BASE, "runs", "by-command")
ended, _ = command(LIST, "--out", OUT, "--task", "ft-001", "--config", CONFIG, "--data-root", DATA_ROOT, "--compute", "local", switch="")
check("with training mode off the command stops with one line that says how to turn it on, and runs nothing",
      isinstance(ended, str) and "training mode is off" in ended and "BAMBOO_TRAINING=on" in ended and os.path.join(HOME, ".env") in ended and not os.path.exists(OUT), ended)
H.load("field_trial")
ended, printed = command(LIST, "--out", OUT, "--task", "ft-001", "--config", CONFIG, "--data-root", DATA_ROOT, "--compute", "local", "--meta", "policy_version=17", "--meta", "split=test",
                         "--attempt", "2")
with open(os.path.join(OUT, "episodes", "ft-001", "2", record.SUMMARY), encoding="utf-8") as fh:
    summary = json.load(fh)
check("`bambooai episode` runs one task of a list once: the record goes to <out>/episodes/<task>/<attempt>/, with what --meta adds; the command says in a line how the "
      "episode ended and where its record is, and ends with 0",
      ended == 0 and summary["termination"]["status"] == "completed" and summary["attempt_index"] == 2
      and f"bambooai: ft-001, attempt 2: completed - {summary['termination']['reason']}. The record: {os.path.join(OUT, 'episodes', 'ft-001', '2')}" in printed
      and summary["external_metadata"] == {"split": "test", "family": "adjusted-comparison", "policy_version": "17"}, (ended, summary["external_metadata"]))
check("... and writes nothing of the person's own: the working folder has no usage database, no thread, no log of the episode",
      not os.path.exists(os.path.join(HOME, "bambooai.sqlite")) and not os.listdir(os.path.join(HOME, "storage")) and not os.listdir(os.path.join(HOME, "logs")),
      [n for n in os.listdir(HOME)])
cannot = [command(LIST, "--out", OUT, "--config", CONFIG, "--compute", "local")[0], command(LIST, "--out", OUT, "--task", "ft-404", "--config", CONFIG, "--compute", "local")[0],
          command(LIST, "--out", OUT, "--task", "ft-001", "--config", CONFIG, "--compute", "local")[0], command(LIST, "--out", OUT, "--task", "ft-002", "--compute", "local")[0],
          command(LIST, "--out", OUT, "--task", "ft-002", "--config", CONFIG, "--compute", "local", "--meta", "dev")[0], command(broken, "--out", OUT, "--config", CONFIG)[0]]
check("where it cannot start the command ends with a line that says why: more than one task and none named, no such task, no such dataset, no config file, a --meta that is "
      "no KEY=VALUE, a task file that cannot be read",
      all(isinstance(c, str) and c.startswith("bambooai: ") for c in cannot) and "--task ID" in cannot[0] and "no task 'ft-404'" in cannot[1] and "no dataset" in cannot[2]
      and "--config FILE" in cannot[3] and "KEY=VALUE" in cannot[4] and "line 2" in cannot[5], cannot)
NOTED = written(os.path.join(BASE, "noted.jsonl"), json.dumps({"task_id": "ft-n", "prompt": FT.QUESTIONS[0], "data": "named-0"}) + "\n")
ended, _ = command(NOTED, "--out", os.path.join(BASE, "runs", "noted"), "--config", CONFIG, "--data-root", DATA_ROOT, "--compute", "local")
check("a dataset whose notes are not under the name BambooAI knows them by stops the command before anything runs, with the line that says what the name must begin with - "
      "where it ran before, with no notes",
      ended == "bambooai: named-0: notes_of_mine.txt has the role context, but BambooAI knows the notes file by its name: the name must begin with context_notes_"
      and not os.path.exists(os.path.join(BASE, "runs", "noted")), ended)
template = written(os.path.join(BASE, "LLM_CONFIG_template.json"), {"performance_agent_configs": [{"agent": "Analyst"}], "model_properties": {}})
check("a file that holds no seats - the template of seats by tier, say - is refused as a config before anything runs, with where the page's own config is",
      "holds no seats" in str(command(LIST, "--out", OUT, "--task", "ft-002", "--config", template, "--compute", "local")[0])
      and "holds no seats" in str(command(LIST, "--out", OUT, "--task", "ft-002", "--config", written(os.path.join(BASE, "not_json.json"), "{"), "--compute", "local")[0]))
elsewhere = written(os.path.join(BASE, "elsewhere.json"), {"agent_configs": [{"agent": "Analyst", "details": {**SEAT, "provider": "anthropic"}}, {"agent": "Reader", "details": dict(SEAT)}],
                                                          "model_properties": {}})
ended, _ = command(LIST, "--out", OUT, "--task", "ft-001", "--attempt", "3", "--config", elsewhere, "--data-root", DATA_ROOT, "--compute", "local", "--tokens")
check("--tokens with the Analyst's seat on another provider than vLLM is refused before anything runs, with a line that names the provider - a Reader on vLLM does not "
      "make it so",
      isinstance(ended, str) and ended.startswith("bambooai: ") and "--tokens asks a vLLM server" in ended and "anthropic" in ended
      and not os.path.exists(os.path.join(OUT, "episodes", "ft-001", "3")), ended)
ended, _ = command(LIST, "--out", OUT, "--task", "ft-001", "--attempt", "3", "--config", CONFIG, "--data-root", DATA_ROOT, "--compute", "local", "--tokens")
told = []
if ended == 0:
    with open(os.path.join(OUT, "episodes", "ft-001", "3", record.TURNS), encoding="utf-8") as fh:
        told = [json.loads(ln) for ln in fh]
check("`bambooai episode --tokens` with the Analyst's seat on vLLM: the lines of its replies carry their tokens",
      ended == 0 and len(told) >= 5 and all((ln["token_capture"] or {}).get("capture_complete") is True for ln in told), (ended, len(told)))
helps = []
for name in ("run", "episode", "compare"):
    said_out = io.StringIO()
    with contextlib.redirect_stdout(said_out), contextlib.suppress(SystemExit):
        cli.main([name, "--help"])
    helps.append(said_out.getvalue().rstrip())
check("the help of each command of training mode ends with where its design is: in a checkout, the tree's own docs/TRAINING_DESIGN.md",
      cli.design_document() == os.path.join(ROOT, "docs", "TRAINING_DESIGN.md") and os.path.isfile(cli.design_document())
      and [h.endswith(cli.design_document()) for h in helps] == [True] * 3, [h[-120:] for h in helps])

# ---------------------------------------------------------------------------------------------------- an executor of its own
BIN, LOG = os.path.join(BASE, "bin"), os.path.join(BASE, "docker.log")
written(os.path.join(BIN, "docker"), f"""#!/bin/sh
# a stand-in for the docker command: it writes down what it was asked, and answers as Docker does for a container that runs
echo "$@" >> "{LOG}"
case "$1" in
  run) echo 4f1c9a7e5b2d ;;
  port) echo 127.0.0.1:{PORT} ;;
  ps) echo 4f1c9a7e5b2d ;;
esac
""")
os.chmod(os.path.join(BIN, "docker"), os.stat(os.path.join(BIN, "docker")).st_mode | stat.S_IXUSR)
deadline, up = time.time() + 120, False
while time.time() < deadline and not up and EXECUTOR.poll() is None:
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{PORT}/health", timeout=2) as resp:
            up = resp.status == 200
    except OSError:
        time.sleep(0.5)
H.SCENARIO = Script(LOOK, REPORT)
try:
    with mock.patch.dict(os.environ, {"PATH": BIN + os.pathsep + os.environ.get("PATH", "")}):
        code, lines, summary, calls, folder = run({"task_id": "ft-010", "prompt": "How many rows?", "data": "field-trial-6-seasons"}, compute="docker", label=RESULT)
    with open(LOG, encoding="utf-8") as fh:
        asked = fh.read().splitlines()
    name = "bambooai-episode-" + summary["episode_id"]
    check("with a container the episode has an executor of its own: started without the person's datasets, on a port Docker picks and the command reads back, labelled with "
          "the result folder and with its task and attempt - and removed when the episode ends",
          up and [a.split()[0] for a in asked] == ["image", "run", "port", "rm"] and asked[1].split()[1:] == ["-d", "--name", name, "--label", f"bambooai.run={RESULT}", "--label", "bambooai.episode=ft-010/0", "-p", "127.0.0.1::5000",
                                                                                                          "-e", "KERNEL_MAX_SESSIONS=4", cli.executor_image()]
          and asked[2] == f"port {name} 5000/tcp" and asked[3] == f"rm -f {name}" and " -v " not in asked[1], asked)
    check("... and the run goes through the executor as the page's does: the table put on it and read there, the file beside it at its place, the cells run in its kernel",
          code == 0 and summary["termination"]["status"] == "completed" and lines[0]["execution"]["stdout"].splitlines()[:2] == ["['surveys'] ['soil_survey.csv']", "720 ['plot_id', 'regime']"]
          and "File: trial.csv\n" in calls[0][1]["content"] and "datasets/local/surveys/soil_survey.csv" in calls[0][1]["content"]
          and summary["input_spec"]["data"]["source"] and summary["verification"]["replay"]["status"] == "reproduced", (code, summary["termination"], lines[0]["execution"]))
    written(os.path.join(BIN, "docker"), f"#!/bin/sh\necho \"$@\" >> \"{LOG}\"\ncase \"$1\" in run) echo 'no such image' >&2; exit 125 ;; esac\n")
    H.SCENARIO = Script(REPORT)
    with mock.patch.dict(os.environ, {"PATH": BIN + os.pathsep + os.environ.get("PATH", "")}):
        code, lines, summary, calls, folder = run({"task_id": "ft-011", "prompt": "Count.", "data": None}, compute="docker", label=RESULT)
    check("where the container cannot be started the episode is no run: a summary that says the executor could not be reached, and the code for run it again",
          code == 2 and lines == [] and summary["infra_error"]["category"] == "executor_unreachable" and "could not start the executor container" in summary["infra_error"]["message"],
          (code, summary["infra_error"]))
finally:
    os.killpg(EXECUTOR.pid, signal.SIGTERM)                 # the executor and the kernels it started

n_fail = sum(1 for _, ok in results if not ok)
print(f"\n{len(results) - n_fail} passed, {n_fail} failed")
sys.exit(1 if n_fail else 0)
