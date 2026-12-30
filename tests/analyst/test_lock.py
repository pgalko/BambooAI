"""The lock (docs/TRAINING_DESIGN.md, section 8): what is on the Data tab, locked under a name as a dataset that never
changes. The library that writes a dataset; the executor's read-only route and its client method, against the executor
app; a host with data on its Data tab, locked and then run as an episode - the prompt reads the same; the web app's two
routes on a test app. The walk's scripted provider (tools/stack/harness_models.py) stands in the vLLM adapter's place.

    python3 tests/analyst/test_lock.py
"""
import io
import json
import os
import shutil
import socket
import sys
import tempfile
import threading
import time
import types

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path[:0] = [HERE, ROOT, os.path.join(ROOT, "delve"), os.path.join(ROOT, "tools", "stack"), os.path.join(ROOT, "containers", "executor"), os.path.join(ROOT, "web_app")]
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
import logging  # noqa: E402
logging.getLogger("werkzeug").setLevel(logging.ERROR)

import pandas as pd  # noqa: E402
import requests  # noqa: E402
import harness_models as H  # noqa: E402
import sandbox  # noqa: E402

sandbox.parquet()                                       # where the parquet engine is absent: a stand-in that keeps a frame whole
from scenarios import field_trial as FT  # noqa: E402

sys.modules["bambooai.models.vllm_models"] = H          # the scripted provider, where the model layer looks for the vLLM adapter
BASE = tempfile.mkdtemp(prefix="lock_")
os.chdir(BASE)                                          # the web app's working folder: storage/, datasets/ and training/ land here
from analyst import codebook  # noqa: E402
from bambooai import bambooai as hosting, documents, record, runner, training, utils  # noqa: E402
from bambooai.executor_client import ExecutorAPIClient  # noqa: E402

results = []


def check(name, cond, detail=""):
    results.append((name, bool(cond)))
    print(("  ok   " if cond else "  FAIL ") + name + ("" if cond else f"  <- {str(detail)[:900]}"))


def refused(call, *args, **more):
    """What a call says when it refuses, '' when it does not; where it breaks in another way, how."""
    try:
        call(*args, **more)
    except ValueError as exc:
        return str(exc) or "ValueError"
    except Exception as exc:                                # noqa: BLE001
        return f"broke with {type(exc).__name__}: {exc}"
    return ""


def written(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb" if isinstance(text, bytes) else "w", **({} if isinstance(text, bytes) else {"encoding": "utf-8"})) as fh:
        fh.write(text if isinstance(text, (str, bytes)) else json.dumps(text))
    return path


def read(path, how="rb"):
    with open(path, how) as fh:
        return fh.read()


def under(folder):
    """Every file under a folder, by its path in it."""
    return sorted(os.path.relpath(os.path.join(where, name), folder).replace(os.sep, "/") for where, _, names in os.walk(folder) for name in names)


SEAT = {"model": "scripted", "provider": "vllm", "reasoning_effort": "high", "max_tokens": 16000, "temperature": 0}
SETUP = {"agent_configs": [{"agent": name, "details": dict(SEAT)} for name in ("Analyst", "Reader")],
         "model_properties": {"scripted": {"capability": "reasoning", "prompt_tokens": 0.001, "completion_tokens": 0.002, "reasoning_efforts": ["low", "medium", "high"]}}}
CONFIG = written(os.path.join(BASE, "LLM_CONFIG.json"), SETUP)          # the host reads it where it runs
SURVEY = b"soil,ph\nclay,6.1\nloam,6.6\nsand,5.8\n"
NOTES = b"id,kind,date,text\nC.1,note,2026-01-03,wet week\nC.2,note,2026-02-11,late sowing\n"
CODES = b"id,code,tone,quote,status,direction,basis,about,day\nC.1,weather,neutral,wet week,confirmed,,,field,2026-01-03\n"
PROTOCOL = b"# Trial protocol\n\n## Sowing\nEach plot is sown in the first week of the season.\n\n## Yield\nYield is weighed per plot at harvest.\n"
DATASETS = os.path.join(BASE, training.ROOT, "datasets")

# ---------------------------------------------------------------------------------------------------- a dataset written
TABLE = b"PAR1 the main table as parquet"
PARTS = [{"role": "primary", "name": "trial.csv", "bytes": TABLE, "rows": 720, "columns": 6}, {"role": "auxiliary", "name": "surveys/soil_survey.csv", "bytes": SURVEY},
         {"role": "context", "name": "context_notes_2026-01-01_to_2026-06-30.csv", "bytes": NOTES}, {"role": "codes", "name": "context_codes_2026-01-01_to_2026-06-30.csv", "bytes": CODES},
         {"role": "codebook", "name": "codebook.json", "bytes": b'{"codes": []}'}, {"role": "document", "name": "trial_protocol.md", "bytes": PROTOCOL},
         {"role": "document", "name": "trial_protocol.md", "bytes": PROTOCOL + b"\nSecond edition.\n"}]
said = training.lock("field-trial-6-seasons", PARTS, {"kind": "integration", "integration": "fieldbook", "window": ["2026-01-01", "2026-06-30"]})
at = os.path.join(DATASETS, "field-trial-6-seasons")
check("a locked dataset is a folder of its own under training/datasets/: the main table, the files beside it at their places, the person's list of codes, the documents - "
      "two of one name both kept - and the description",
      under(at) == ["codebook.json", "dataset.json", "documents/7-trial_protocol.md", "documents/trial_protocol.md", "files/context_codes_2026-01-01_to_2026-06-30.csv",
                    "files/context_notes_2026-01-01_to_2026-06-30.csv", "files/surveys/soil_survey.csv", "primary.parquet"]
      and read(os.path.join(at, "primary.parquet")) == TABLE and read(os.path.join(at, "files", "surveys", "soil_survey.csv")) == SURVEY, under(at))
check("the description says what each file is, where it stands, what it was shown as or where it was put, its fingerprint - and when the dataset was locked, by which "
      "build, and how the data came",
      list(said) == ["schema_version", "name", "locked_at_utc", "bambooai", "source", "files"] and json.loads(read(os.path.join(at, training.DESCRIPTION), "r")) == said
      and said["files"][0] == {"role": "primary", "path": "primary.parquet", "shown_as": "trial.csv", "rows": 720, "columns": 6, "sha256": training.fingerprint(os.path.join(at, "primary.parquet"))}
      and said["files"][1] == {"role": "auxiliary", "path": "files/surveys/soil_survey.csv", "placed_at": "surveys/soil_survey.csv", "sha256": training.fingerprint(os.path.join(at, "files", "surveys", "soil_survey.csv"))}
      and [(f["role"], f["path"]) for f in said["files"][2:]] == [("context", "files/context_notes_2026-01-01_to_2026-06-30.csv"), ("codes", "files/context_codes_2026-01-01_to_2026-06-30.csv"),
                                                                  ("codebook", "codebook.json"), ("document", "documents/trial_protocol.md"), ("document", "documents/7-trial_protocol.md")]
      and said["bambooai"] == training.build() and said["source"] == {"kind": "integration", "integration": "fieldbook", "window": ["2026-01-01", "2026-06-30"]}
      and said["locked_at_utc"].endswith("Z") and (said["schema_version"], said["name"]) == ("1.0", "field-trial-6-seasons"), said)
kept = training.verify(training.dataset(at))
check("a locked dataset reads as a run reads one, and holds against its fingerprints", training.listing(kept) == said and all(os.path.isfile(f["source"]) for f in kept["files"]))
again = refused(training.lock, "field-trial-6-seasons", [dict(PARTS[0], bytes=b"another table")])
check("a dataset is never changed: locking refuses a name in use, and what stands under it stays as it was",
      "locked already" in again and "never changed" in again and read(os.path.join(at, "primary.parquet")) == TABLE, again)
names = {bad: refused(training.lock, bad, PARTS[:1]) for bad in ("two words", "../outside", ".hidden", "a/b", 7)}
check("a name that cannot be a folder's is refused, no name is asked for in a plain sentence, and a lock of nothing is refused; a place outside the user's files is refused "
      "before anything is written, and no half-made folder is left",
      all("letters, digits" in why for why in names.values()) and [refused(training.lock, none, PARTS[:1]) for none in ("", None)] == ["Give the dataset a name."] * 2
      and "nothing on the Data tab" in refused(training.lock, "empty", [])
      and "no place under" in refused(training.lock, "outside", PARTS[:1] + [{"role": "auxiliary", "name": "../../etc/soil.csv", "bytes": SURVEY}])
      and sorted(os.listdir(DATASETS)) == ["field-trial-6-seasons"] and not os.path.exists(os.path.join(BASE, "etc")), (names, sorted(os.listdir(DATASETS))))
second = refused(training.lock, "two-notes", PARTS[:3] + [{"role": "auxiliary", "name": "older/context_notes_2025-07-01_to_2025-12-31.csv", "bytes": NOTES}])
check("what a run would refuse is not locked: a second file under the notes' name, which a host could take for the notes - the lock says so, and no folder is left",
      second == "two-notes: context_notes_2025-07-01_to_2025-12-31.csv is named as the notes file: it needs the role context, or another name"
      and sorted(os.listdir(DATASETS)) == ["field-trial-6-seasons"], (second, sorted(os.listdir(DATASETS))))
nameless = training.lock("no-name", [dict(PARTS[0], name="")])
check("a main table that the page shows with no name is locked with none, and a run shows it with none", nameless["files"][0]["shown_as"] == ""
      and training.dataset(os.path.join(DATASETS, "no-name"))["files"][0]["shown_as"] == "", nameless["files"][0])
written(os.path.join(DATASETS, "by-hand", training.DESCRIPTION), {"name": "by-hand", "files": [{"role": "primary", "path": "table.csv"}]})
written(os.path.join(DATASETS, "by-hand", "table.csv"), "a\n1\n")
written(os.path.join(DATASETS, "broken", training.DESCRIPTION), "{")
os.makedirs(os.path.join(DATASETS, "half-made.part"))
written(os.path.join(DATASETS, "earlier", training.DESCRIPTION), {"name": "earlier", "locked_at_utc": "2026-12-01T09:00:00Z", "files": [{"role": "primary", "path": "table.csv", "rows": 1, "columns": 1}]})
written(os.path.join(DATASETS, "earlier", "table.csv"), "a\n1\n")
listed = training.locked()
check("the dialog's list holds the datasets locked in the page, newest first: each with its name, when it was locked, its size, the main table's rows and columns, and how "
      "many files of each role - not a folder made by hand, not one that cannot be read",
      sorted(d["name"] for d in listed[:2]) == ["field-trial-6-seasons", "no-name"] and [d["name"] for d in listed[2:]] == ["earlier"]
      and (whole := next(d for d in listed if d["name"] == "field-trial-6-seasons"))["locked_at_utc"] == said["locked_at_utc"] and (whole["rows"], whole["columns"]) == (720, 6)
      and whole["holds"] == {"primary": 1, "auxiliary": 1, "context": 1, "codes": 1, "codebook": 1, "document": 2}
      and whole["bytes"] == sum(len(p["bytes"]) for p in PARTS) and list(whole) == ["name", "locked_at_utc", "rows", "columns", "holds", "bytes"], listed)

# ---------------------------------------------------------------------------------------------------- the executor's route
import code_executor_api as E  # noqa: E402

frame = pd.DataFrame({"plot_id": pd.array([1, 2, 3], dtype="int32"), "regime": pd.Categorical(["A", "B", "A"]), "yield_t": [4.25, None, 3.5],
                      "sown": pd.to_datetime(["2026-01-03", "2026-01-04", "2026-01-09"]), "note": ["wet", None, "dry"]}).set_index("plot_id")
E.df_cache.put("frame-1", frame, {"source": "csv", "original_filename": "trial.csv"})
written(os.path.join(BASE, "datasets", "local", "raw.bin"), bytes(range(256)) * 40)
written(os.path.join(BASE, "outside.txt"), "not under datasets")
c = E.app.test_client()
held_before = sorted(m["df_id"] for m in E.df_cache.get_all_metadata())
back, stands = pd.read_parquet(io.BytesIO(c.get("/cache/export", query_string={"df_id": "frame-1"}).data)), E.df_cache.get("frame-1")
check("the executor hands the main table back as a file: read again it is the table as it stands in memory - its values, its column types, its index, its empty cells",
      back.equals(stands) and list(back.dtypes.astype(str)) == list(stands.dtypes.astype(str)) and str(back["regime"].dtype) == "category"
      and str(back["sown"].dtype).startswith("datetime64") and (back.index.name, str(back.index.dtype)) == ("plot_id", str(stands.index.dtype))
      and back["yield_t"].isna().tolist() == [False, True, False],
      (list(back.dtypes.astype(str)), list(stands.dtypes.astype(str)), str(back.index.dtype)))
check("... and a file beside it as its bytes, whatever they are", c.get("/cache/export", query_string={"path": "datasets/local/raw.bin"}).data == bytes(range(256)) * 40)
check("what is not there, and what is not under datasets/, is not handed out; the route reads, and changes nothing",
      [c.get("/cache/export", query_string=q).status_code for q in ({"df_id": "no-such"}, {"path": "datasets/local/none.csv"}, {"path": "outside.txt"},
                                                                    {"path": "../" + os.path.basename(BASE) + "/outside.txt"}, {"path": os.path.join(BASE, "outside.txt")}, {})] == [404] * 6
      and c.post("/cache/export", query_string={"df_id": "frame-1"}).status_code == 405 and sorted(m["df_id"] for m in E.df_cache.get_all_metadata()) == held_before
      and E.df_cache.get("frame-1").equals(stands))
check("the executor's build says what v80 brought, the route, and stands at v81", " v81 (" in E.EXECUTOR_BUILD and "/cache/export" in E.EXECUTOR_BUILD and " v81 (" in c.get("/health").get_json().get("build", ""))


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


PORT = free_port()
URL = f"http://127.0.0.1:{PORT}"
threading.Thread(target=lambda: E.app.run(host="127.0.0.1", port=PORT, threaded=True, use_reloader=False), daemon=True).start()
for _ in range(100):
    try:
        if requests.get(URL + "/health", timeout=1).status_code == 200:
            break
    except Exception:                                       # noqa: BLE001
        time.sleep(0.1)
client = ExecutorAPIClient(base_url=URL)
check("the executor's client fetches both; from an image that has no such route it gets nothing, and says so with None",
      pd.read_parquet(io.BytesIO(client.export(df_id="frame-1"))).equals(stands) and client.export(path="datasets/local/raw.bin") == bytes(range(256)) * 40
      and client.export(df_id="no-such") is None and ExecutorAPIClient(base_url=URL + "/nowhere").export(df_id="frame-1") is None)

# ---------------------------------------------------------------------------------------------------- a Data tab, locked
NOTE = "- Question as understood: q\n- Best estimate so far: none yet\n- Held fixed: -\n- Open doubts: -\n- Plan: p\n- Names: df"
CALLS = []                                   # the messages of every call the provider answered
_reply = H._reply


def _spy(messages):
    out = _reply(messages)
    CALLS.append(json.loads(json.dumps(messages)))
    return out


H._reply = _spy


def act(body):
    return f"###STEP###\nNext.\n###NOTE###\n{NOTE}\n###ACTION###\n{body}"


class Script:
    """The scripted model of one run: the Analyst's replies in order, and NONE for the figures step."""

    def __init__(self, *replies):
        self.replies = list(replies)

    def reply(self, system, user):
        return "", "NONE" if system.startswith("You are drawing the figures") else self.replies.pop(0)


LOOK = act("CELL\n```python\nimport os\nprint(sorted(n for n in os.listdir('datasets/local') if n != 'generated'), sorted(os.listdir('datasets/local/documents')))\n"
           "print(len(df), str(df['sown'].dtype) if 'sown' in df else '-')\n```")
REPORT = act("REPORT\n# The table has 720 rows\n\nThe table has 720 rows [cell 1].")


def asked(host, question, thread, *script):
    """One run in the page: (its record's first prompt, its summary, what its first cell printed)."""
    del CALLS[:]
    H.SCENARIO = Script(*script)
    host.output_manager.add_user_input(question)
    host.pd_agent_converse(thread_id=thread, chain_id=None, mode="deep")
    folder = os.path.join(BASE, training.ROOT, "sessions", f"{thread}-{host.chain_id}")
    lines = [json.loads(ln) for ln in read(os.path.join(folder, record.TURNS), "r").splitlines()]
    return lines[0]["request_messages"], json.loads(read(os.path.join(folder, record.SUMMARY), "r")), (lines[0]["execution"] or {}).get("stdout", "")


# a person's Data tab, the kernel on this machine: a table uploaded, a file beside it, notes with their codes, the person's
# own list of codes, a document on the thread
source = os.path.join(BASE, "uploads", FT.DATASET_NAME)
os.makedirs(os.path.dirname(source))
FT.make_dataset(source)
host = hosting.BambooAI(df=utils.load_table(source), df_id="page-frame-1", user_id="local")
host.df_name = FT.DATASET_NAME
host.load_params = {"source": "file", "name": FT.DATASET_NAME, "df_id": host.df_id}
for name, text in (("soil_survey.csv", SURVEY), ("context_notes_2026-01-01_to_2026-06-30.csv", NOTES), ("context_codes_2026-01-01_to_2026-06-30.csv", CODES)):
    written(os.path.join("datasets", "local", name), text)
    host.auxiliary_datasets.append("/".join(("datasets", "local", name)))
codebook.load(host._user_storage())                     # the person's list of codes, written on its first use
THREAD = str(utils.next_thread_id())
host.thread_id = THREAD
documents.attach(host._documents_dir(THREAD), written(os.path.join(BASE, "uploads", "trial_protocol.md"), PROTOCOL), "trial_protocol.md")
QUESTION = "How many rows does the table have?"
before_prompt, before, _ = asked(host, QUESTION, THREAD, LOOK, REPORT)
check("before anything is locked a run in the page is on no locked dataset", before["input_spec"]["dataset"] is None and before["termination"]["status"] == "completed", before["input_spec"])
parts, came = training.data_tab(host)
check("what is on the Data tab is taken as it stands: the main table as parquet under the name the page shows, each file beside it as its bytes at its place - the notes "
      "and their codes known for what they are -, the person's list of codes, the thread's document as it was uploaded",
      [(p["role"], p["name"]) for p in parts] == [("primary", FT.DATASET_NAME), ("auxiliary", "soil_survey.csv"), ("context", "context_notes_2026-01-01_to_2026-06-30.csv"),
                                                  ("codes", "context_codes_2026-01-01_to_2026-06-30.csv"), ("codebook", "codebook.json"), ("document", "trial_protocol.md")]
      and pd.read_parquet(io.BytesIO(parts[0]["bytes"])).equals(host.df) and (parts[0]["rows"], parts[0]["columns"]) == (len(host.df), host.df.shape[1])
      and [p["bytes"] for p in parts[1:4]] == [SURVEY, NOTES, CODES] and parts[5]["bytes"] == PROTOCOL and came == {"kind": "upload"}, [(p["role"], p["name"]) for p in parts])
locked = training.lock_data_tab(host, "field-trial-page")
at = os.path.join(DATASETS, "field-trial-page")
check("locked under a name, it is a dataset as any other: six files with their fingerprints, read as a run reads one",
      [f["role"] for f in locked["files"]] == ["primary", "auxiliary", "context", "codes", "codebook", "document"] and training.listing(training.verify(training.dataset(at))) == locked
      and training.locked()[0]["name"] == "field-trial-page", locked["files"])
after_prompt, after, _ = asked(host, QUESTION, THREAD, REPORT)
check("a run made in the page while the Data tab holds what was locked says in its record which dataset it was made on", after["input_spec"]["dataset"] == locked, after["input_spec"]["dataset"])

# the locked dataset, run as an episode: the kernel on this machine, as the page's was
TASK = runner.task({"task_id": "ft-020", "prompt": QUESTION, "data": "field-trial-page"})
out = os.path.join(BASE, "runs", "locked", "episodes", "ft-020", "0")
del CALLS[:]
H.SCENARIO = Script(LOOK, REPORT)
code = runner.episode(TASK, out, CONFIG, data=at, compute="local")
lines = [json.loads(ln) for ln in read(os.path.join(out, record.TURNS), "r").splitlines()]
summary = json.loads(read(os.path.join(out, record.SUMMARY), "r"))
check("an episode on the locked dataset ends by itself, and its record names the dataset with every file's fingerprint",
      code == 0 and summary["termination"]["status"] == "completed" and summary["input_spec"]["dataset"] == locked, (code, summary["termination"], summary["input_spec"]["dataset"]))
there = lambda text: [m["content"] for m in text]          # noqa: E731
check("each file is put before the model where the page had it, so the prompt of the episode's first turn reads as the page's did: the table and its name, the files and "
      "their paths, the notes and the count of their codes, the document and its map - the same text, to the letter",
      there(lines[0]["request_messages"]) == there(before_prompt) and "trial_protocol.md" in "".join(there(before_prompt)) and "soil_survey.csv" in "".join(there(before_prompt))
      and FT.DATASET_NAME in "".join(there(before_prompt)) and len(lines[0]["request_messages"]) >= 2,
      [(len(a), len(b)) for a, b in zip(there(lines[0]["request_messages"]), there(before_prompt))])
check("... and the kernel has the listed files and no others, the table with its column types, the document where a cell can open it",
      lines[0]["execution"]["stdout"].splitlines()[:2] == ["['context_codes_2026-01-01_to_2026-06-30.csv', 'context_notes_2026-01-01_to_2026-06-30.csv', 'documents', 'soil_survey.csv'] ['D1']",
                                                           f"{len(host.df)} -"], lines[0]["execution"]["stdout"])
written(os.path.join("datasets", "local", "another.csv"), SURVEY)
host.auxiliary_datasets.append("datasets/local/another.csv")
_, changed, _ = asked(host, QUESTION, THREAD, REPORT)
check("once the Data tab holds something else, a run in the page is no longer on that dataset", changed["input_spec"]["dataset"] is None, changed["input_spec"]["dataset"])

# the same Data tab on an executor: the parts come back through its route
remote = hosting.BambooAI(user_id="local", executor_api_url=URL, execution_mode="api")
remote.df_id, remote.df_name, remote.thread_id = "page-frame-2", "trial.csv", THREAD
E.df_cache.put(remote.df_id, utils.load_table(source), {"source": "csv", "original_filename": FT.DATASET_NAME})      # as an upload leaves it there
for name, text in (("soil_survey.csv", SURVEY), ("context_notes_2026-01-01_to_2026-06-30.csv", NOTES)):
    remote._put_aux_file("/".join(("datasets", "local", "remote", name)), text)
    remote.auxiliary_datasets.append("/".join(("datasets", "local", "remote", name)))
parts, came = training.data_tab(remote)
check("with the kernel on an executor the main table and the files beside it are fetched from it, each at its place under the user's files",
      [(p["role"], p["name"]) for p in parts] == [("primary", "trial.csv"), ("auxiliary", "remote/soil_survey.csv"), ("context", "remote/context_notes_2026-01-01_to_2026-06-30.csv"),
                                                  ("codebook", "codebook.json"), ("document", "trial_protocol.md")]
      and pd.read_parquet(io.BytesIO(parts[0]["bytes"])).equals(E.df_cache.get("page-frame-2")) and parts[0]["rows"] == 720 and [p["bytes"] for p in parts[1:3]] == [SURVEY, NOTES],
      [(p["role"], p["name"], p.get("rows")) for p in parts])
old = hosting.BambooAI(user_id="local", executor_api_url=URL + "/nowhere", execution_mode="api")
old.df_id = "page-frame-2"
check("an executor image from before this release cannot hand the table back: the lock says so, and what to do", "restart `bambooai serve`" in refused(training.lock_data_tab, old, "from-an-old-image")
      and not os.path.exists(os.path.join(DATASETS, "from-an-old-image")))
taken, _data_tab = [], training.data_tab
training.data_tab = lambda of: taken.append(of) or _data_tab(of)
early = [refused(training.lock_data_tab, host, name) for name in ("", "two words", "field-trial-page")]
training.data_tab = _data_tab
check("a name is looked at before the Data tab is taken, so that one that is refused fetches nothing: no name, a name that is no folder's, a name in use",
      taken == [] and early[0] == "Give the dataset a name." and "letters, digits" in early[1] and "locked already" in early[2], (len(taken), early))

# ---------------------------------------------------------------------------------------------------- the dialog's two routes
fake_auth = types.ModuleType("auth")
fake_auth.requires_auth = lambda f: f
fake_app = types.ModuleType("app")
fake_app.bamboo_ai_instances = {"s1": host}
sys.modules.update(auth=fake_auth, app=fake_app)
import training_routes  # noqa: E402
from flask import Flask  # noqa: E402

web = Flask("t")
web.secret_key = "t"
web.register_blueprint(training_routes.training_bp)
wc = web.test_client()
with wc.session_transaction() as s:
    s["session_id"] = "s1"
r = wc.get("/training/datasets")
check("the page asks what is locked", r.status_code == 200 and [d["name"] for d in r.get_json()["datasets"]] == [d["name"] for d in training.locked()] and r.get_json()["datasets"][0]["name"] == "field-trial-page")
r = wc.post("/training/lock", json={"name": " field-trial-page-2 "})
check("... and locks what is on the Data tab under a name: the answer says so and carries the list anew", r.status_code == 200 and r.get_json()["message"] == "Locked as field-trial-page-2."
      and r.get_json()["datasets"][0]["name"] == "field-trial-page-2" and os.path.isfile(os.path.join(DATASETS, "field-trial-page-2", "primary.parquet")), r.get_json())
answers = [wc.post("/training/lock", json=body) for body in ({"name": "field-trial-page-2"}, {"name": "two words"}, {})]
with wc.session_transaction() as s:
    s["session_id"] = "nobody"
answers.append(wc.post("/training/lock", json={"name": "nothing-here"}))
check("a refusal comes back as the sentence to show: a name in use, a name that is no folder's, no name, nothing on the Data tab",
      [a.status_code for a in answers] == [400] * 4 and "locked already" in answers[0].get_json()["message"] and "letters, digits" in answers[1].get_json()["message"]
      and answers[2].get_json()["message"] == "Give the dataset a name." and "nothing on the Data tab" in answers[3].get_json()["message"], [a.get_json() for a in answers])
app_source = read(os.path.join(ROOT, "web_app", "app.py"), "r")
check("the web app has the two routes in training mode alone, and tells the page whether the mode is on",
      "if training.on():" in app_source and app_source.index("if training.on():") < app_source.index("app.register_blueprint(training_bp)") < app_source.index("if training.on():") + 400
      and "common_context['training_mode'] = training.on()" in app_source)

# ---------------------------------------------------------------------------------------------------- a file, and then another load
# an upload, and then an integration's load in the same session, as the page's routes hand each to the session's host: the new
# frame's id, then how it was loaded
E.df_cache.put("page-frame-3", utils.load_table(source), {"source": "fieldbook", "date_range": "2026-01-01 to 2026-06-30"})       # as an integration's loader leaves it there
WINDOW = {"source": "fieldbook", "start_date": "2026-01-01", "end_date": "2026-06-30", "df_id": "page-frame-3"}
uploaded = remote.df_name, remote._dataset_description().splitlines()[0]
remote.df_id, remote.load_params = "page-frame-3", dict(WINDOW)
loaded = remote.df_name, remote._dataset_description().splitlines()[0], remote._data_record()["name"]
parts, came = training.data_tab(remote)
remote.df_id = None                                       # the dataset taken off
off = remote.df_name
remote.df_id = "page-frame-2"                             # the uploaded table back on the Data tab, as a load from the cache puts it there
back = remote.df_name
check("the name of an uploaded file is that table's alone (0420: it stayed with the session, and headed whatever data came after it): an integration's load in the same "
      "session leaves no name on the host - not at the head of the data block the Analyst reads, not in the record of the data - nor does taking the dataset "
      "off; and the uploaded table, back on the Data tab, has its name again",
      uploaded == ("trial.csv", "File: trial.csv") and loaded[0] == "" and loaded[1].startswith("`df`") and loaded[2] == "" and off == "" and back == "trial.csv",
      (uploaded, loaded, off, back))
check("... so the lock takes the table the integration loaded under no name, and says which integration it came by and for which window",
      (parts[0]["role"], parts[0]["name"], parts[0]["rows"]) == ("primary", "", 720) and came == {"kind": "integration", "integration": "fieldbook", "window": ["2026-01-01", "2026-06-30"]},
      (parts[0]["name"], came))
remote.df_id, remote.load_params = "page-frame-3", dict(WINDOW)
remote.df_name = "trial.csv"                              # a host that holds a file's name for such data all the same, as every host did before 0420
held_name = remote.df_name
windowed = training.lock_data_tab(remote, "field-trial-window")
said = read(os.path.join(DATASETS, "field-trial-window", training.DESCRIPTION), "r")
check("... and where a host holds a file's name for such data all the same, the lock does not take it: the dataset is shown as \"\", and the file is named nowhere in "
      "its description",
      held_name == "trial.csv" and windowed["files"][0]["shown_as"] == "" and json.loads(said)["files"][0]["shown_as"] == "" and "trial.csv" not in said
      and windowed["source"] == {"kind": "integration", "integration": "fieldbook", "window": ["2026-01-01", "2026-06-30"]}, (held_name, windowed["files"][0], windowed["source"]))

host.cleanup()
n_fail = sum(1 for _, ok in results if not ok)
print(f"\n{len(results) - n_fail} passed, {n_fail} failed")
if not n_fail:                                          # what a failing run made stays, to be looked at
    os.chdir(HERE)
    shutil.rmtree(BASE, ignore_errors=True)
sys.exit(1 if n_fail else 0)
