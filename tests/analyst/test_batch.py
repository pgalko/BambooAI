"""The batch (docs/TRAINING_DESIGN.md, section 10): `bambooai run` over a task list. Every episode is a process of its
own, started here through tools/stack/episode_launcher.py, which gives it the walk's scripted provider in the vLLM
adapter's place; the kernels run on this machine.

    python3 tests/analyst/test_batch.py
"""
import contextlib
import io
import json
import os
import shutil
import signal
import stat
import subprocess
import sys
import tempfile
import threading
import time
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path[:0] = [HERE, ROOT, os.path.join(ROOT, "delve"), os.path.join(ROOT, "tools", "stack")]
import _stubs  # noqa: E402,F401  (fakes only what is absent)

BASE = tempfile.mkdtemp(prefix="batch_")
HOME = os.path.join(BASE, "home")
os.environ.update(OPENAI_API_KEY="x", STACK_STREAM_DELAY="0", BAMBOO_TRAINING="on", BAMBOO_HOME=HOME)
os.environ.pop("AUTH_MODE", None)
# an episode's process starts where the batch stands and its kernel elsewhere: the paths they are given are made whole here
if os.environ.get("PYTHONPATH"):
    os.environ["PYTHONPATH"] = os.pathsep.join(os.path.abspath(p) for p in os.environ["PYTHONPATH"].split(os.pathsep) if p)
os.chdir(BASE)                                          # the product's modules make their log folder where they are loaded
from scenarios import field_trial as FT  # noqa: E402
from bambooai import cli, record, runner, training  # noqa: E402

runner.EPISODE = [os.path.join(ROOT, "tools", "stack", "episode_launcher.py")]      # each episode: the command, with the scripted provider
results = []


def check(name, cond, detail=""):
    results.append((name, bool(cond)))
    print(("  ok   " if cond else "  FAIL ") + name + ("" if cond else f"  <- {str(detail)[:700]}"))


def refused(tasks, out, config, data_root, **more):
    """What a batch says when it refuses to start, '' when it does not refuse."""
    try:
        runner.batch(tasks, out, config, data_root, compute="local", say=said.append, **more)
    except ValueError as exc:
        return str(exc) or "ValueError"
    return ""


def written(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text if isinstance(text, str) else json.dumps(text))
    return path


def read(path):
    with open(path, encoding="utf-8") as fh:
        return [json.loads(line) for line in fh] if path.endswith(".jsonl") else json.load(fh)


SEAT = {"model": "scripted", "provider": "vllm", "reasoning_effort": "high", "max_tokens": 16000, "temperature": 0}
SETUP = {"agent_configs": [{"agent": name, "details": dict(SEAT)} for name in ("Analyst", "Reader")],
         "model_properties": {"scripted": {"capability": "reasoning", "prompt_tokens": 0.001, "completion_tokens": 0.002, "reasoning_efforts": ["low", "medium", "high"]}}}
CONFIG = written(os.path.join(BASE, "setup.json"), SETUP)
DATA_ROOT = os.path.join(BASE, "datasets")
SURVEY = "soil,ph\nclay,6.1\nloam,6.6\nsand,5.8\n"
for name in ("field-trial-gen-0001", "field-trial-gen-0002"):
    os.makedirs(os.path.join(DATA_ROOT, name))
    FT.make_dataset(os.path.join(DATA_ROOT, name, FT.DATASET_NAME))
    written(os.path.join(DATA_ROOT, name, "soil_survey.csv"), SURVEY)
    written(os.path.join(DATA_ROOT, name, training.DESCRIPTION), {"name": name, "files": [{"role": "primary", "path": FT.DATASET_NAME}, {"role": "auxiliary", "path": "soil_survey.csv"}]})
# the second dataset was locked with its fingerprints, and one of its files has changed since
locked = training.listing(training.verify(training.dataset(os.path.join(DATA_ROOT, "field-trial-gen-0002"))))
written(os.path.join(DATA_ROOT, "field-trial-gen-0002", training.DESCRIPTION), locked)
written(os.path.join(DATA_ROOT, "field-trial-gen-0002", "soil_survey.csv"), SURVEY + "peat,4.9\n")
TASKS = [{"task_id": "ft-001", "prompt": FT.QUESTIONS[0], "data": "field-trial-gen-0001", "metadata": {"family": "adjusted-comparison"}},
         {"task_id": "ft-002", "prompt": FT.ALONE_QUESTION, "data": None, "mode": "quick"},
         {"task_id": "ft-003", "prompt": FT.QUESTIONS[0], "data": "field-trial-gen-0002"}]
LIST = written(os.path.join(BASE, "lists", "dev_tasks.jsonl"), "".join(json.dumps(t) + "\n" for t in TASKS))
said, started, beside = [], [], []


class Counted(subprocess.Popen):
    """An episode's process, which notes as it starts how many of the batch's others are still under way."""

    def __init__(self, args, **more):
        if runner.EPISODE[0] in args:
            beside.append(sum(1 for process in started if process.poll() is None))
        super().__init__(args, **more)
        if runner.EPISODE[0] in args:
            started.append(self)


def batch(out, **more):
    """One batch into a result folder: (its exit code, what it said). `beside` holds, for each episode it started, how
    many others were under way at that moment."""
    del said[:], started[:], beside[:]
    more.setdefault("compute", "local")
    with mock.patch.object(subprocess, "Popen", Counted):
        return runner.batch(LIST, out, CONFIG, DATA_ROOT, home=HOME, say=said.append, **more), list(said)


def episode(out, task, attempt=0):
    """An episode's folder in a result folder: (its summary, its lines, its files)."""
    folder = os.path.join(out, "episodes", task, str(attempt))
    return read(os.path.join(folder, record.SUMMARY)), read(os.path.join(folder, record.TURNS)), sorted(os.listdir(folder))


# ---------------------------------------------------------------------------------------------------- a batch
NEW = os.path.join(BASE, "runs", "new")
code, lines = batch(NEW, workers=2, meta={"policy_version": "17", "split": "dev"})
index = read(os.path.join(NEW, runner.INDEX))
check("one failing task among three: the other two finish, the index has three lines, and the command ends with the code for run it again",
      code == 2 and sorted((ln["task_id"], ln["attempt_index"], ln["termination_status"], (ln["infra_error"] or {}).get("category")) for ln in index)
      == [("ft-001", 0, "completed", None), ("ft-002", 0, "completed", None), ("ft-003", 0, "infra_error", "dataset_changed")], (code, index))
check("an index line says which episode it is, how it ended, where its record is and how long it took",
      all(list(ln) == ["task_id", "attempt_index", "episode_id", "termination_status", "infra_error", "episode_dir", "duration_seconds"] for ln in index)
      and all(ln["episode_dir"] == os.path.join("episodes", ln["task_id"], "0") and ln["episode_id"].startswith(ln["task_id"] + "-0-") and ln["duration_seconds"] >= 0 for ln in index)
      and [ln["episode_id"] for ln in index] == [episode(NEW, ln["task_id"])[0]["episode_id"] for ln in index], index)
first = {name: episode(NEW, name) for name in ("ft-001", "ft-002", "ft-003")}
check("two at once, and never three: the second episode starts while the first is under way, the third when one of them has ended",
      beside[:2] == [0, 1] and beside[2:] in ([0], [1]), beside)
told = next(process.args for process in started if "ft-001" in process.args)
check("each episode is started as the command `bambooai episode`, told its task and attempt, the result folder and the folder's copy of the config, the data root, the time "
      "limit, where the kernels run, the working folder and what --meta adds",
      told[1:] == [*runner.EPISODE, LIST, "--task", "ft-001", "--attempt", "0", "--out", NEW, "--config", os.path.join(NEW, runner.CONFIG), "--data-root", DATA_ROOT,
                   "--time-limit", "3600", "--compute", "local", "--home", HOME, "--meta", "policy_version=17", "--meta", "split=dev"] and told[0] == sys.executable, told)
check("no file of one in the other: each episode's folder holds its own record and what its process printed; each line of a record names its own task; no working folder "
      "is left",
      all(files == [record.SUMMARY, runner.LOG, record.TURNS] for _, _, files in first.values())
      and all({ln["task_id"] for ln in turns} <= {name} and summary["task_id"] == name for name, (summary, turns, _) in first.items())
      and len(first["ft-001"][1]) >= 5 and len(first["ft-002"][1]) >= 1 and first["ft-003"][1] == []
      and FT.QUESTIONS[0] in first["ft-001"][1][0]["request_messages"][1]["content"] and FT.ALONE_QUESTION in first["ft-002"][1][0]["request_messages"][1]["content"]
      and os.path.getsize(os.path.join(NEW, "episodes", "ft-001", "0", runner.LOG)) > 0, {name: files for name, (_, _, files) in first.items()})
check("every record carries what the command adds beside the task's own metadata, and the task's mode",
      first["ft-001"][0]["external_metadata"] == {"family": "adjusted-comparison", "policy_version": "17", "split": "dev"}
      and first["ft-002"][0]["external_metadata"] == {"policy_version": "17", "split": "dev"} and first["ft-002"][0]["config_snapshot"]["budget"]["mode"] == "quick"
      and first["ft-001"][0]["input_spec"]["dataset"]["name"] == "field-trial-gen-0001", first["ft-002"][0]["external_metadata"])
setup = read(os.path.join(NEW, runner.SETUP))
check("the result folder says how it was made: BambooAI's version and commit, the task file and the config by their fingerprints, the options, what --meta added - and it holds "
      "the config every episode ran with",
      sorted(os.listdir(NEW)) == [runner.INDEX, runner.CONFIG, "episodes", runner.SETUP] and read(os.path.join(NEW, runner.CONFIG)) == SETUP
      and setup["bambooai"] == training.build() and setup["tasks"] == {"file": LIST, "sha256": training.fingerprint(LIST), "count": 3}
      and setup["config"] == {"file": runner.CONFIG, "sha256": training.fingerprint(CONFIG)} and setup["meta"] == {"policy_version": "17", "split": "dev"}
      and setup["options"] == {"repeats": 1, "workers": 2, "only": [], "limit": None, "time_limit": 3600, "compute": "local", "tokens": False} and "resumed_at_utc" not in setup, setup)
check("the batch says a line for each episode as it ends, and one for the whole: how many ended by themselves, how many are to be run again, where the results are",
      len(lines) == 4 and sorted(ln.split("] ", 1)[1] for ln in lines[:3]) == ["ft-001, attempt 0: completed", "ft-002, attempt 0: completed",
                                                                              "ft-003, attempt 0: infra_error - dataset_changed, to be run again"]
      and lines[3] == f"bambooai: 3 episode(s) ended, 2 by themselves; 1 on a fault of the machines: --resume runs those again. The results: {NEW}", lines)
check("no usage row, thread or log of the person's own is written by a batch", not os.path.exists(os.path.join(HOME, "bambooai.sqlite")) and not os.listdir(os.path.join(HOME, "storage"))
      and not os.listdir(os.path.join(HOME, "logs")), os.listdir(HOME))

# ---------------------------------------------------------------------------------------------------- resume
check("a folder that holds a run is not run into again without --resume; and it is gone on in with the task list and the config it began with, and no other",
      "holds a run already" in refused(LIST, NEW, CONFIG, DATA_ROOT)
      and "another config" in refused(LIST, NEW, written(os.path.join(BASE, "other.json"), {**SETUP, "analyst_turns_deep": 9}), DATA_ROOT, resume=True)
      and "another task list" in refused(written(os.path.join(BASE, "lists", "other.jsonl"), json.dumps(TASKS[1]) + "\n"), NEW, CONFIG, DATA_ROOT, resume=True))
written(os.path.join(DATA_ROOT, "field-trial-gen-0002", "soil_survey.csv"), SURVEY)        # the file is put back as it was locked
code, lines = batch(NEW, resume=True, meta={"policy_version": "17", "split": "dev"})
index, again = read(os.path.join(NEW, runner.INDEX)), read(os.path.join(NEW, runner.SETUP))
check("resume passes over what ended by itself and runs again what ended on a fault of the machines: one episode, whose earlier record is replaced; the index gains its line, "
      "and the last line of an episode is the one that stands",
      code == 0 and beside == [0] and len(lines) == 2 and "[1/1] ft-003, attempt 0: completed" in lines[0] and [ln["task_id"] for ln in index] == [ln["task_id"] for ln in index[:3]] + ["ft-003"]
      and (index[3]["termination_status"], index[3]["infra_error"]) == ("completed", None) and episode(NEW, "ft-003")[0]["termination"]["status"] == "completed"
      and episode(NEW, "ft-001")[0]["episode_id"] == first["ft-001"][0]["episode_id"], (code, lines, index[3:]))
check("the setup of a folder that was gone on in says when, and holds the options and --meta values of that last start; what it began with stands",
      len(again["resumed_at_utc"]) == 1 and again["options"]["workers"] == 1 != setup["options"]["workers"] and again["meta"] == setup["meta"]
      and {key: again[key] for key in ("bambooai", "started_at_utc", "tasks", "config")} == {key: setup[key] for key in ("bambooai", "started_at_utc", "tasks", "config")}, again)
code, lines = batch(NEW, resume=True)
check("a folder whose every episode ended by itself has nothing left to resume", code == 0 and lines == [f"bambooai: 0 episode(s) ended, 0 by themselves. The results: {NEW}"]
      and len(read(os.path.join(NEW, runner.INDEX))) == 4, lines)

# ---------------------------------------------------------------------------------------------------- repeats, part of the list
SOME = os.path.join(BASE, "runs", "some")
code, lines = batch(SOME, repeats=2, only=["ft-002"])
check("repeats: each attempt of a task is an episode of its own, in a folder of its own, one after the other where the command asks for no more at once; --only names "
      "the tasks to run",
      code == 0 and beside == [0, 0] and sorted(os.listdir(os.path.join(SOME, "episodes"))) == ["ft-002"] and sorted(os.listdir(os.path.join(SOME, "episodes", "ft-002"))) == ["0", "1"]
      and [episode(SOME, "ft-002", n)[0]["attempt_index"] for n in (0, 1)] == [0, 1] and episode(SOME, "ft-002", 0)[0]["episode_id"] != episode(SOME, "ft-002", 1)[0]["episode_id"]
      and read(os.path.join(SOME, runner.SETUP))["options"]["only"] == ["ft-002"], (code, lines))
FEW = os.path.join(BASE, "runs", "few")
code, lines = batch(FEW, limit=1)
NO = os.path.join(BASE, "runs", "none")
check("--limit runs the first tasks of the list alone", code == 0 and sorted(os.listdir(os.path.join(FEW, "episodes"))) == ["ft-001"], (code, lines))
check("before anything runs, a batch is refused for a task that --only names and the list does not hold, for a dataset that is not there, and for a count that cannot be",
      "no task ft-404" in refused(LIST, NO, CONFIG, DATA_ROOT, only=["ft-404"]) and "no dataset" in refused(LIST, NO, CONFIG, os.path.join(BASE, "nowhere"))
      and all("1 or more" in refused(LIST, NO, CONFIG, DATA_ROOT, **bad) for bad in ({"repeats": 0}, {"workers": 0}, {"limit": -1})) and not os.path.exists(NO),
      refused(LIST, NO, CONFIG, os.path.join(BASE, "nowhere")))

# ---------------------------------------------------------------------------------------------------- an episode that does not end
def under_way(folder, then):
    """Watch an episode's folder from a thread of its own: once its run is under way - its lines' file is there -, call `then`."""
    def watch():
        while not os.path.exists(os.path.join(folder, record.TURNS)):
            time.sleep(0.1)
        then()
    threading.Thread(target=watch, daemon=True).start()


SLOW, seen = os.path.join(BASE, "runs", "slow"), []
at = os.path.join(SLOW, "episodes", "ft-002", "0")
under_way(at, lambda: seen.append(sorted(os.listdir(at))))
# deaf to its own limit (STACK_DEAF, tools/stack/episode_launcher.py): otherwise a limit of 1 second that comes before the first call ends the run by itself, on a slow machine
with mock.patch.dict(os.environ, {"STACK_TURN_PAUSE": "90", "STACK_DEAF": "1"}), mock.patch.object(runner, "GRACE", 19):
    code, lines = batch(SLOW, only=["ft-002"], time_limit=1)
index = read(os.path.join(SLOW, runner.INDEX))
check("an episode that has not ended some time after its limit is ended by the batch: its line says so, it is to be run again, and neither its working folder - which stood "
      "there while it ran - nor a summary is left of it",
      code == 2 and [(ln["task_id"], ln["episode_id"], ln["termination_status"], ln["infra_error"]["category"]) for ln in index] == [("ft-002", None, "aborted", "time_limit")]
      and "19 seconds after its time limit of 1" in index[0]["infra_error"]["message"] and seen == [[runner.LOG, record.TURNS, runner.WORK]]
      and sorted(os.listdir(at)) == [runner.LOG, record.TURNS] and "ft-002, attempt 0: aborted - time_limit, to be run again" in lines[0], (code, index, seen, sorted(os.listdir(at))))

# ---------------------------------------------------------------------------------------------------- the containers
BIN, ASKED = os.path.join(BASE, "bin"), os.path.join(BASE, "docker.log")
written(os.path.join(BIN, "docker"), f"""#!/bin/sh
# a stand-in for the docker command: it writes down what it was asked; it names two containers where it is asked for those with a label; and a container it is to start
# never comes up
echo "$@" >> "{ASKED}"
case "$1" in
  ps) echo 4f1c9a7e5b2d; echo 9d2e1f0a7c3b ;;
  run) sleep 60 ;;
esac
""")
os.chmod(os.path.join(BIN, "docker"), os.stat(os.path.join(BIN, "docker")).st_mode | stat.S_IXUSR)
HUNG = os.path.join(BASE, "runs", "hung")
at = os.path.join(HUNG, "episodes", "ft-002", "0")
with mock.patch.dict(os.environ, {"PATH": BIN + os.pathsep + os.environ.get("PATH", "")}), mock.patch.object(runner, "GRACE", 7):
    code, lines = batch(HUNG, only=["ft-002"], time_limit=1, compute="docker")
with open(ASKED, encoding="utf-8") as fh:
    asked = fh.read().splitlines()
of_run, removed = f"ps -aq --filter label=bambooai.run={HUNG}", "rm -f 4f1c9a7e5b2d 9d2e1f0a7c3b"
check("with containers, a batch looks for the image once before its episodes, and removes the containers left in its result folder's name - by a command that was killed "
      "outright - before it starts and when it ends",
      asked[0].startswith("image inspect bambooai-executor:") and asked[1:3] == [of_run, removed] == asked[-2:], asked)
check("an episode's container carries the result folder and the episode's task and attempt; an episode that hangs while its container starts is ended with what it started, "
      "and its container is found by the two and removed",
      code == 2 and read(os.path.join(HUNG, runner.INDEX))[0]["infra_error"]["category"] == "time_limit" and os.listdir(at) == [runner.LOG]
      and [a for a in asked if a.startswith("run ")] and all(f"--name bambooai-episode-ft-002-0-" in a and f"--label bambooai.run={HUNG} --label bambooai.episode=ft-002/0 " in a
                                                             for a in asked if a.startswith("run "))
      and [a for a in asked if a.split()[0] in ("ps", "rm")] == [of_run, removed, of_run + " --filter label=bambooai.episode=ft-002/0", removed, of_run, removed], (code, asked))


# ---------------------------------------------------------------------------------------------------- the command
def command(*args, switch="on"):
    """`bambooai run ...`: (how it ended, what it printed). `started` holds the episodes' processes."""
    out = io.StringIO()
    del started[:], beside[:]
    with mock.patch.dict(os.environ), contextlib.redirect_stdout(out), contextlib.redirect_stderr(out), mock.patch.object(subprocess, "Popen", Counted):
        os.environ.pop("BAMBOO_TRAINING", None)
        if switch:
            os.environ["BAMBOO_TRAINING"] = switch
        try:
            cli.main(["run", *args, "--home", HOME])
            ended = None
        except SystemExit as exc:
            ended = exc.code
        except KeyboardInterrupt:
            ended = "an interruption that the command did not take"
    return ended, out.getvalue()


BY = os.path.join(BASE, "runs", "by-command")
ended, printed = command(LIST, "--out", BY, "--config", CONFIG, "--data-root", DATA_ROOT, "--compute", "local", switch="")
check("with training mode off `bambooai run` stops with one line that says how to turn it on, and runs nothing",
      isinstance(ended, str) and "training mode is off" in ended and "BAMBOO_TRAINING=on" in ended and not os.path.exists(BY), ended)
ended, printed = command(LIST, "--out", BY, "--config", CONFIG, "--data-root", DATA_ROOT, "--compute", "local", "--only", "ft-002,ft-003", "--repeats", "2", "--workers", "2",
                         "--meta", "policy_version=18", "--time-limit", "900", "--tokens")
by = read(os.path.join(BY, runner.SETUP)) if ended == 0 else {}
check("`bambooai run` runs the tasks it is given, each as often as asked, several at once, and ends with 0 where every episode reached an ending of its own",
      ended == 0 and len(read(os.path.join(BY, runner.INDEX))) == 4 and by["options"] == {"repeats": 2, "workers": 2, "only": ["ft-002", "ft-003"], "limit": None, "time_limit": 900,
                                                                                      "compute": "local", "tokens": True}
      and by["meta"] == {"policy_version": "18"} and episode(BY, "ft-003", 1)[0]["external_metadata"] == {"policy_version": "18"}
      and [process.args[process.args.index("--time-limit") + 1] for process in started] == ["900"] * 4 and max(beside) == 1
      and f"4 episode(s) ended, 4 by themselves. The results: {BY}" in printed, (ended, printed[-300:]))
check("--tokens is handed to every episode the command starts (docs/TRAINING_DESIGN.md, section 14): each line of the Analyst's replies then carries its tokens, and each "
      "summary says they were asked for",
      ended == 0 and len(started) == 4 and all("--tokens" in process.args for process in started)
      and all(len(episode(BY, name, 1)[1]) >= 1 and all((ln["token_capture"] or {}).get("capture_complete") is True for ln in episode(BY, name, 1)[1]) for name in ("ft-002", "ft-003"))
      and episode(BY, "ft-002", 0)[0]["config_snapshot"]["switches"]["tokens"] is True, [process.args[-5:] for process in started])
cannot = [command(LIST, "--out", BY, "--config", CONFIG, "--data-root", DATA_ROOT, "--compute", "local")[0],
          command(LIST, "--out", os.path.join(BASE, "runs", "x"), "--compute", "local")[0],
          command(LIST, "--out", os.path.join(BASE, "runs", "x"), "--config", CONFIG, "--data-root", DATA_ROOT, "--compute", "local", "--only", "ft-404")[0]]
check("where it cannot start the command ends with a line that says why: a folder that holds a run, no config file, a task the list does not hold",
      all(isinstance(c, str) and c.startswith("bambooai: ") for c in cannot) and "--resume" in cannot[0] and "--config FILE" in cannot[1] and "no task ft-404" in cannot[2], cannot)

STOPPED = os.path.join(BASE, "runs", "stopped")
at = os.path.join(STOPPED, "episodes", "ft-001", "0")
under_way(at, lambda: os.kill(os.getpid(), signal.SIGTERM))                # a plain kill, which ends the command as Ctrl-C does - once the first episode is in its first call
with mock.patch.dict(os.environ, {"STACK_TURN_PAUSE": "90"}):
    ended, printed = command(LIST, "--out", STOPPED, "--config", CONFIG, "--data-root", DATA_ROOT, "--compute", "local", "--only", "ft-001,ft-002")
with open(os.path.join(at, runner.LOG), encoding="utf-8") as fh:
    log = fh.read()
check("interrupted, the batch tells the episode under way to end and starts no other: that episode leaves its lines, no summary and no working folder, and has no line in the "
      "index; the command says how to go on",
      ended == f"bambooai: interrupted. Go on in {STOPPED} with --resume." and sorted(os.listdir(at)) == [runner.LOG, record.TURNS]
      and "bambooai: interrupted. The episode did not end: it has no summary." in log and os.listdir(os.path.join(STOPPED, "episodes")) == ["ft-001"]
      and not os.path.exists(os.path.join(STOPPED, runner.INDEX)) and runner.index_line(STOPPED, "ft-001", 0)["infra_error"]["category"] == "internal",
      (ended, sorted(os.listdir(at)), log[-300:]))

n_fail = sum(1 for _, ok in results if not ok)
print(f"\n{len(results) - n_fail} passed, {n_fail} failed")
if not n_fail:                                          # what a failing run made stays, to be looked at
    os.chdir(HERE)
    shutil.rmtree(BASE, ignore_errors=True)
sys.exit(1 if n_fail else 0)
