"""The comparison (docs/TRAINING_DESIGN.md, section 13): two result folders, one table. First two folders written here,
with numbers chosen so that every row can be worked out by hand; then two made by the runner with the walk's scripted
provider (tools/stack/harness_models.py) in the vLLM adapter's place, so that the comparison is seen to read what an
episode writes.

    python3 tests/analyst/test_compare.py
"""
import contextlib
import io
import json
import os
import shutil
import sys
import tempfile
import time
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path[:0] = [HERE, ROOT, os.path.join(ROOT, "delve"), os.path.join(ROOT, "tools", "stack")]
import _stubs  # noqa: E402,F401  (fakes only what is absent)

BASE = tempfile.mkdtemp(prefix="compare_")
HOME = os.path.join(BASE, "home")
os.environ.update(OPENAI_API_KEY="x", STACK_STREAM_DELAY="0", BAMBOO_TRAINING="on", BAMBOO_HOME=HOME)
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
os.chdir(BASE)                                          # the product's modules make their log folder where they are loaded
from bambooai import cli, compare, record, runner, training  # noqa: E402

results = []


def check(name, cond, detail=""):
    results.append((name, bool(cond)))
    print(("  ok   " if cond else "  FAIL ") + name + ("" if cond else f"  <- {str(detail)[:900]}"))


def written(path, said):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(said if isinstance(said, str) else json.dumps(said))
    return path


def summary(status="completed", turns=5, repaired=0, lost=0, cuts=0, failed=0, shows=0, notes=0, replay="reproduced", clean=True, completion=500, thinking=100, seconds=50.0,
            fault=None):
    """An episode's summary with the parts the comparison reads, as the record writes them. A READ was answered by the
    Reader seat in each: its tokens are not the Analyst's."""
    return {"schema_version": "1.0", "termination": {"status": status, "reason": "..."}, "infra_error": fault, "duration_seconds": seconds,
            "verification": {"replay": {"status": replay, "line": "..."}, "checks": {"numbers_clean": clean, "lines": []}},
            "metrics": {"turns": turns, "model_calls": turns, "committed_cells": 1, "rolled_back_cells": failed, "repaired_replies": repaired, "lost_replies": lost,
                        "length_cuts": cuts, "shows": shows, "ctx_reads": notes, "reads": 0, "searches": 0, "infra_errors": int(bool(fault)), "cost": 0.0,
                        "tokens_by_seat": {"Reader": {"prompt": 700, "completion": 70, "reasoning": 7, "cached": 0},
                                           "Analyst": {"prompt": 9000, "completion": completion, "reasoning": thinking, "cached": 0}}}}


def put(folder, task, attempt, said, mark=None, marked_before=False):
    """One episode in a result folder: its summary and, where one is given, the mark beside it - written after the run,
    as the pipeline's marker does, or (`marked_before`) before the summary there is now, as where the episode was
    run again after it was marked."""
    at = os.path.join(folder, "episodes", task, str(attempt))
    written(os.path.join(at, record.SUMMARY), said)
    if mark is not None:
        written(os.path.join(at, compare.MARK), {"schema_version": "1.0", **mark, "details": {"rubric_checks": {"scope_qualified": True}, "weight": 3}})
        then = time.time() + (-100 if marked_before else 100)
        os.utime(os.path.join(at, compare.MARK), (then, then))
    return at


def everything(folder):
    """Every file under a folder, with its size and the time it was last written."""
    return sorted((os.path.join(where, name), os.path.getsize(os.path.join(where, name)), os.path.getmtime(os.path.join(where, name)))
                  for where, _, names in os.walk(folder) for name in names)


# ---------------------------------------------------------------------------------------------------- two folders with known numbers
# Tasks a, b and c are in both; d is in the old folder alone, e in the new one alone. By hand, old then new:
#   a  old: two attempts - one ended with its own report, one at the turn limit;      new: three attempts, each with its own report
#      (a reply lost in the first, one repaired in the second, each cut at the max tokens)
#   b  old and new alike: one attempt each, the same numbers
#   c  old: its own report in 4 turns;                                                new: the turn limit in 6 turns, with 3 failed cells
OLD, NEW = os.path.join(BASE, "runs", "old"), os.path.join(BASE, "runs", "new")
put(OLD, "a", 0, summary(turns=10, lost=1, cuts=1, failed=2, completion=1000, thinking=400, seconds=100.0), {"passed": True, "score": 0.5, "gate": True})
put(OLD, "a", 1, summary("max_turns", turns=10, repaired=1, cuts=1, replay="differed", clean=False, completion=2000, thinking=800, seconds=200.0), {"passed": False, "score": 0.3})
put(OLD, "b", 0, summary(), {"passed": True, "score": 0.8})
put(OLD, "b", 1, summary("infra_error", turns=0, fault={"category": "model_unreachable", "message": "Connection refused"}), {"passed": False, "score": 0.0})
put(OLD, "c", 0, summary(turns=4, completion=400, thinking=0, seconds=40.0))                       # never marked
written(os.path.join(OLD, "episodes", "c", "1", record.TURNS), "")                                 # an episode that did not end: lines, no summary
put(OLD, "d", 0, summary(), {"passed": True, "score": 1.0})
written(os.path.join(OLD, "episodes", ".DS_Store"), "x")                                           # what a file manager leaves is no task
written(os.path.join(OLD, runner.SETUP), {"schema_version": "1.0", "bambooai": {"version": "2.9.7", "commit": "0a1b2c3"}})
for n, score in enumerate((0.6, 0.7, 0.8)):
    put(NEW, "a", n, summary(turns=8, failed=1 if n == 0 else 0, shows=1, notes=1, completion=900, thinking=300, seconds=90.0), {"passed": True, "score": score})
put(NEW, "b", 0, summary(), {"passed": True, "score": 0.8})
put(NEW, "c", 0, summary("max_turns", turns=6, failed=3, shows=2, replay="differed", completion=2200, thinking=1000, seconds=99.1), {"passed": False, "score": 0.2}, marked_before=True)
put(NEW, "e", 0, summary(), {"passed": True, "score": 1.0})
before = everything(os.path.join(BASE, "runs"))

old, new = compare.folder(OLD), compare.folder(NEW)
check("a result folder is read by task and attempt: the episodes that ended by themselves; one that ended on a fault of the machines and one that did not end are left "
      "out and counted; a file that is no episode's folder is passed over; the build that made the folder is read from its setup",
      {task: len(attempts) for task, attempts in old["tasks"].items()} == {"a": 2, "b": 1, "c": 1, "d": 1} and (old["episodes"], old["left_out"], old["stale_marks"]) == (5, 2, 0)
      and {task: len(attempts) for task, attempts in new["tasks"].items()} == {"a": 3, "b": 1, "c": 1, "e": 1} and (new["episodes"], new["left_out"]) == (6, 0)
      and old["bambooai"] == {"version": "2.9.7", "commit": "0a1b2c3"} and new["bambooai"] is None and old["folder"] == OLD, (old["left_out"], new["left_out"], old["bambooai"]))
check("a mark's numbers and true-or-false values at its top are an episode's; what lies under them is the marker's own, and its version is no number",
      {key: value for key, value in old["tasks"]["a"][0].items() if key.startswith("mark")} == {"mark: passed": True, "mark: score": 0.5, "mark: gate": True}
      and not [key for key in old["tasks"]["c"][0] if key.startswith("mark")], old["tasks"]["a"][0])
check("a mark that is older than its episode's summary - the episode was run again after it was marked - is not read, and is counted",
      new["stale_marks"] == 1 and not [key for key in new["tasks"]["c"][0] if key.startswith("mark")] and "mark: score" in new["tasks"]["b"][0], new["stale_marks"])
# Three episodes whose marks say, or do not say, which run they marked - apart from the two folders, whose files a later check counts
NAMED = os.path.join(BASE, "named")
put(NAMED, "a", 0, dict(summary(), episode_id="a-0-1f2e"), {"passed": True, "episode_id": "a-0-1f2e"}, marked_before=True)      # the older file of the two: a copy that kept no times
put(NAMED, "b", 0, dict(summary(), episode_id="b-0-77aa"), {"passed": True, "episode_id": "b-0-0000"})                          # the newer file, and of an earlier run
put(NAMED, "c", 0, dict(summary(), episode_id="c-0-3c3c"), {"passed": True}, marked_before=True)                                # names no run: the files' times say
named = compare.folder(NAMED)
check("a mark that names the episode it marked is held to the name, not to the two files' times: it is read where it names the run beside it, though its file is the older "
      "one, and left out where it names another run, though its file is the newer one; a mark that names none goes by the times; the name is text, and makes no row",
      {task: sorted(key for key in named["tasks"][task][0] if key.startswith("mark")) for task in "abc"} == {"a": ["mark: passed"], "b": [], "c": []} and named["stale_marks"] == 2,
      ({task: sorted(key for key in named["tasks"][task][0] if key.startswith("mark")) for task in "abc"}, named["stale_marks"]))

said = compare.table(old, new)
rows = {row["key"]: row for row in said["rows"]}
near = lambda found, wanted: found is not None and abs(found - wanted) < 1e-9          # noqa: E731
row_is = lambda key, was, now, counted=None, tasks=3: (near(rows[key]["old"], was) and near(rows[key]["new"], now) and near(rows[key]["change"], now - was)       # noqa: E731
                                                       and rows[key]["tasks"] == tasks and (rows[key].get("better"), rows[key].get("same"), rows[key].get("worse")) == (counted or (None, None, None)))
check("the tasks both folders hold are paired; a task that one folder alone holds is named and left out",
      said["tasks"] == {"both": ["a", "b", "c"], "only_old": ["d"], "only_new": ["e"]}, said["tasks"])
check("a task's value is the mean of its attempts, however many each folder has, and a row is the mean over the tasks: ended with its own report - old a 1/2, b 1, c 1; "
      "new a 1, b 1, c 0 - and better / same / worse counts tasks",
      row_is("own_report", (0.5 + 1 + 1) / 3, (1 + 1 + 0) / 3, (1, 1, 1)), rows["own_report"])
check("replies valid as written are those neither repaired nor lost, of an episode's turns; a reply cut at the max tokens is counted lost or not; for replies lost, "
      "replies cut and failed cells less is better",
      row_is("valid_replies", (0.9 + 1 + 1) / 3, 1.0, (1, 2, 0)) and row_is("lost_replies", 0.5 / 3, 0.0, (1, 2, 0)) and row_is("length_cuts", 1.0 / 3, 0.0, (1, 2, 0))
      and row_is("failed_cells", (1.0 + 0 + 0) / 3, (1 / 3 + 0 + 3) / 3, (1, 1, 1)), [rows[key] for key in ("valid_replies", "lost_replies", "length_cuts", "failed_cells")])
check("the replay and the number check are shares of the episodes; a run without a clean check counts against its task",
      row_is("replay_reproduced", (0.5 + 1 + 1) / 3, (1 + 1 + 0) / 3, (1, 1, 1)) and row_is("numbers_clean", (0.5 + 1 + 1) / 3, 1.0, (1, 2, 0)), [rows["replay_reproduced"], rows["numbers_clean"]])
check("what is neither better nor worse by itself is given without a count of tasks: SHOW, READ of the notes, turns, the Analyst's completion tokens and its thinking, "
      "seconds",
      row_is("shows", 0.0, (1 + 0 + 2) / 3) and row_is("ctx_reads", 0.0, (1 + 0 + 0) / 3) and row_is("turns", (10 + 5 + 4) / 3, (8 + 5 + 6) / 3)
      and row_is("completion_tokens", (1500 + 500 + 400) / 3, (900 + 500 + 2200) / 3) and row_is("thinking_tokens", (600 + 100 + 0) / 3, (300 + 100 + 1000) / 3)
      and row_is("seconds", (150 + 50 + 40) / 3, (90 + 50 + 99.1) / 3), [rows[key] for key in ("shows", "ctx_reads", "turns", "completion_tokens", "thinking_tokens", "seconds")])
check("each value of the marks is a row, after the others, in the marker's order; it is paired over the tasks that are marked in both folders, and more of it is better: "
      "passed - old a 1/2, b 1; new a 1, b 1 -, score - old a 0.4, b 0.8; new a 0.7, b 0.8",
      [row["key"] for row in said["rows"]][len(compare.ROWS):] == ["mark: passed", "mark: score", "mark: score spread", "mark: gate"]
      and row_is("mark: passed", 0.75, 1.0, (1, 1, 0), tasks=2) and row_is("mark: score", 0.6, 0.75, (1, 1, 0), tasks=2)
      and (rows["mark: passed"]["form"], rows["mark: score"]["form"]) == ("%", ".2"), [rows.get("mark: passed"), rows.get("mark: score")])
check("under a mark that is a number stands how far the attempts of one task lie apart, over the tasks with two or more: old a's 0.5 and 0.3, new a's 0.6, 0.7 and 0.8",
      near(rows["mark: score spread"]["old"], 0.02 ** 0.5) and near(rows["mark: score spread"]["new"], 0.1) and rows["mark: score spread"]["change"] is None
      and "better" not in rows["mark: score spread"] and "mark: passed spread" not in rows, rows["mark: score spread"])

table = compare.lines(said)
check("the table names the two folders, their episodes and the build that made each, where it says; then how many tasks are paired",
      table[:4] == [f"old: {OLD} - 5 episode(s), BambooAI 2.9.7 (0a1b2c3)", f"new: {NEW} - 6 episode(s)", "tasks in both: 3", ""], table[:4])
check("a value of the marks that one folder alone holds is paired over no task: it is in the numbers, with none, and has no line in the table",
      (rows["mark: gate"]["tasks"], rows["mark: gate"]["old"], rows["mark: gate"]["new"]) == (0, None, None) and not [line for line in table if "gate" in line], rows["mark: gate"])
check("a share is written as a percentage and its change in points; a count with one decimal; tokens and seconds whole, with their thousands apart; a mark that is a number "
      "with two decimals; a change with its sign, and no sign before a nothing",
      table[4:] == [
          "                                         old       new     change    tasks better / same / worse",
          "ended with its own report                83%       67%        -17            1 / 1 / 1",
          "replies valid as written                 97%      100%         +3            1 / 2 / 0",
          "replies lost per run                     0.2       0.0       -0.2            1 / 2 / 0",
          "  of which cut at the max tokens         0.3       0.0       -0.3            1 / 2 / 0",
          "failed cells per run                     0.3       1.1       +0.8            1 / 1 / 1",
          "SHOW per run                             0.0       1.0       +1.0",
          "READ of the notes per run                0.0       0.3       +0.3",
          "replay reproduced                        83%       67%        -17            1 / 1 / 1",
          "number check clean                       83%      100%        +17            1 / 2 / 0",
          "turns per run                            6.3       6.3        0.0",
          "completion tokens per run                800     1,200       +400",
          "  of which thinking                      233       467       +233",
          "seconds per run                           80        80          0",
          "mark: passed                             75%      100%        +25            1 / 1 / 0",
          "mark: score                             0.60      0.75      +0.15            1 / 1 / 0",
          "  spread between attempts               0.14      0.10",
          "left out: on a fault, or not ended         2         0",
          "left out: marks older than the run         0         1",
          "only in old: d",
          "only in new: e"], "\n" + "\n".join(table[4:]))

# ---------------------------------------------------------------------------------------------------- the command
def command(*args, switch="on"):
    """`bambooai compare ...`: (how it ended, what it printed)."""
    out = io.StringIO()
    with mock.patch.dict(os.environ), contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        os.environ.pop("BAMBOO_TRAINING", None)
        if switch:
            os.environ["BAMBOO_TRAINING"] = switch
        try:
            cli.main(["compare", *args, "--home", HOME])
            ended = None
        except SystemExit as exc:
            ended = exc.code
    return ended, out.getvalue()


FILE = os.path.join(BASE, "table.json")
ended, printed = command(OLD, NEW, switch="")
check("with training mode off `bambooai compare` stops with one line that says how to turn it on", isinstance(ended, str) and "training mode is off" in ended
      and "BAMBOO_TRAINING=on" in ended and not printed.strip(), (ended, printed))
ended, printed = command(OLD, NEW, "--json", FILE)
filed = {}
if os.path.exists(FILE):
    with open(FILE, encoding="utf-8") as fh:
        filed = json.load(fh)
check("`bambooai compare OLD NEW` prints the table; --json writes the same numbers to a file for a program, a share as it is, between 0 and 1",
      ended is None and printed.splitlines() == table and filed == json.loads(json.dumps(said)) and filed["schema_version"] == "1.0"
      and near(next(row for row in filed["rows"] if row["key"] == "own_report")["old"], 2.5 / 3) and filed["old"]["left_out"] == 2 and filed["new"]["stale_marks"] == 1, (ended, printed[:300]))
check("nothing in a result folder is written or changed by the comparison: BambooAI reads a mark, and never writes one", everything(os.path.join(BASE, "runs")) == before)
APART = os.path.join(BASE, "runs", "apart")
put(APART, "z", 0, summary())
cannot = [command(os.path.join(BASE, "nowhere"), NEW)[0], command(OLD, os.path.join(BASE, "runs"))[0], command(OLD, APART)[0]]
check("where there is nothing to compare the command ends with a line that says why: a folder that is not there, one that holds no episodes, two with no task in common",
      all(isinstance(c, str) and c.startswith("bambooai: ") for c in cannot) and "holds no episodes" in cannot[0] and "holds no episodes" in cannot[1]
      and "no task in common" in cannot[2], cannot)

# ---------------------------------------------------------------------------------------------------- only the episodes with a label
# Four tasks in both folders: s1 and s2 carry the source synthetic, r1 and r2 the source real; r2 also carries two values
# that are no text, and one with a = of its own. By hand, ended with its own report - was: s1 yes, s2 no, r1 yes, r2 no; now: s1 yes, s2 yes, r1 no, r2 yes.
WAS, NOW = os.path.join(BASE, "runs", "was"), os.path.join(BASE, "runs", "now")
for where_, ended_ in ((WAS, ("completed", "max_turns", "completed", "max_turns")), (NOW, ("completed", "completed", "max_turns", "completed"))):
    for task_, status_ in zip(("s1", "s2", "r1", "r2"), ended_):
        put(where_, task_, 0, dict(summary(status_), external_metadata={"source": "synthetic" if task_.startswith("s") else "real", **({"hard": True, "seed": 3, "rule": "x=1"} if task_ == "r2" else {})}))
put(WAS, "r1", 1, dict(summary("infra_error", turns=0, fault={"category": "model_unreachable", "message": "Connection refused"}), external_metadata={"source": "real"}))
written(os.path.join(WAS, "episodes", "s2", "1", record.TURNS), "")                                # an episode that did not end: no summary, so no label to ask
read = {name: compare.folder(WAS, where) for name, where in (("all", None), ("real", {"source": "real"}), ("synthetic", {"source": "synthetic"}))}
check("a folder read by a label holds the episodes that carry it, and counts as left out those of them that ended on a fault - and an episode that left no summary, "
      "which carries no label to ask, whatever is asked",
      {name: (sorted(found["tasks"]), found["episodes"], found["left_out"]) for name, found in read.items()}
      == {"all": (["r1", "r2", "s1", "s2"], 4, 2), "real": (["r1", "r2"], 2, 2), "synthetic": (["s1", "s2"], 2, 1)}, {name: (sorted(found["tasks"]), found["left_out"]) for name, found in read.items()})
by = {}
for name, where in (("real", {"source": "real"}), ("synthetic", {"source": "synthetic"}), ("all", None)):
    by[name] = next(row for row in compare.table(compare.folder(WAS, where), compare.folder(NOW, where), where)["rows"] if row["key"] == "own_report")
check("the table of a label is the table of its tasks: the real ones went from 1 of 2 to 1 of 2, one better and one worse; the synthetic ones from 1 of 2 to 2 of 2; "
      "all four from 2 to 3",
      [(by[n]["tasks"], by[n]["old"], by[n]["new"], by[n]["better"], by[n]["same"], by[n]["worse"]) for n in ("real", "synthetic", "all")]
      == [(2, 0.5, 0.5, 1, 0, 1), (2, 0.5, 1.0, 1, 1, 0), (4, 0.5, 0.75, 2, 1, 1)], by)
kept = lambda **where: sorted(compare.folder(NOW, where)["tasks"])                                 # noqa: E731
check("every label asked for must be carried; a value that is no text is asked for as JSON writes it; a label no episode carries keeps none, whatever value is asked",
      (kept(source="real", hard="true"), kept(seed="3"), kept(hard="True"), kept(source="real", seed="4"), kept(family="x"), kept(family="null")) == (["r2"], ["r2"], [], [], [], []),
      (kept(source="real", hard="true"), kept(seed="3"), kept(hard="True"), kept(family="null")))
LABELS = os.path.join(BASE, "labels.json")
ended, printed = command(WAS, NOW, "--where", "source=real", "--json", LABELS)
labels = {}
if os.path.exists(LABELS):
    with open(LABELS, encoding="utf-8") as fh:
        labels = json.load(fh)
check("`bambooai compare OLD NEW --where KEY=VALUE` says the labels beside the count of tasks, and --json keeps them; without the option the file says none were asked",
      ended is None and printed.splitlines()[2:3] == ["tasks in both: 2, where source=real"] and labels.get("where") == {"source": "real"}
      and labels.get("tasks") == {"both": ["r1", "r2"], "only_old": [], "only_new": []} and [(labels[side]["episodes"], labels[side]["left_out"]) for side in ("old", "new")] == [(2, 2), (2, 0)]
      and filed["where"] == {} and table[2] == "tasks in both: 3", (ended, printed.splitlines()[:3], labels.get("where"), labels.get("tasks")))
several = command(WAS, NOW, "--where", "source=real", "--where", "rule=x=1")[1].splitlines()
cannot = [command(WAS, NOW, "--where", "source")[0], command(WAS, NOW, "--where", "source=nowhere")[0]]
check("several --where are all asked for, and a value may hold a = of its own; one that is no KEY=VALUE, and labels that leave no task in both folders, end the command "
      "with a line that says so",
      several[2:3] == ["tasks in both: 1, where source=real and rule=x=1"] and cannot[0] == "bambooai: --where takes KEY=VALUE"
      and cannot[1] == "bambooai: the two folders have no task in common that ended by itself in both, where source=nowhere", (several[:3], cannot))

# ---------------------------------------------------------------------------------------------------- two folders the runner made
SEAT = {"model": "scripted", "provider": "vllm", "reasoning_effort": "high", "max_tokens": 16000, "temperature": 0}
CONFIG = written(os.path.join(BASE, "setup.json"), {
    "agent_configs": [{"agent": name, "details": dict(SEAT)} for name in ("Analyst", "Reader")],
    "model_properties": {"scripted": {"capability": "reasoning", "prompt_tokens": 0.001, "completion_tokens": 0.002, "reasoning_efforts": ["low", "medium", "high"]}}})
DATA = os.path.join(BASE, "datasets", "field-trial-gen-0001")
os.makedirs(DATA)
FT.make_dataset(os.path.join(DATA, FT.DATASET_NAME))
written(os.path.join(DATA, training.DESCRIPTION), {"name": "field-trial-gen-0001", "files": [{"role": "primary", "path": FT.DATASET_NAME}]})
H.load("field_trial")
SHORT, LONG = os.path.join(BASE, "runs", "short"), os.path.join(BASE, "runs", "long")
made = {}
for where, limit in ((SHORT, 3), (LONG, None)):                         # the same two tasks; in the first folder the first has three turns to end in
    for task in ({"task_id": "ft-001", "prompt": FT.QUESTIONS[0], "data": "field-trial-gen-0001", "max_turns": limit}, {"task_id": "ft-002", "prompt": FT.ALONE_QUESTION, "data": None, "mode": "quick"}):
        at = os.path.join(where, "episodes", task["task_id"], "0")
        runner.episode(runner.task(task), at, CONFIG, data=DATA if task["data"] else None, compute="local")
        with open(os.path.join(at, record.SUMMARY), encoding="utf-8") as fh:
            made[where, task["task_id"]] = json.load(fh)
said = compare.table(compare.folder(SHORT), compare.folder(LONG))
rows = {row["key"]: row for row in said["rows"]}
mean = lambda where, read: sum(read(made[where, task]) for task in ("ft-001", "ft-002")) / 2          # noqa: E731
check("two folders the runner made are read as they were written: a run that had three turns to end in ended at its turn limit, the other with its own report - one task "
      "better, one the same",
      [made[where, "ft-001"]["termination"]["status"] for where in (SHORT, LONG)] == ["max_turns", "completed"] and row_is("own_report", 0.5, 1.0, (1, 1, 0), tasks=2)
      and said["old"]["episodes"] == said["new"]["episodes"] == 2 and said["old"]["left_out"] == 0, (rows["own_report"], said["old"]))
check("... and each row is what the episodes' own summaries say: the turns, the Analyst's tokens, the seconds, the replay, the number check",
      all(row_is(key, mean(SHORT, read), mean(LONG, read), tasks=2) for key, read in (
          ("turns", lambda s: s["metrics"]["turns"]), ("completion_tokens", lambda s: s["metrics"]["tokens_by_seat"]["Analyst"]["completion"]),
          ("thinking_tokens", lambda s: s["metrics"]["tokens_by_seat"]["Analyst"]["reasoning"]), ("seconds", lambda s: s["duration_seconds"]), ("shows", lambda s: s["metrics"]["shows"])))
      and near(rows["replay_reproduced"]["new"], mean(LONG, lambda s: s["verification"]["replay"]["status"] == "reproduced"))
      and near(rows["numbers_clean"]["new"], mean(LONG, lambda s: s["verification"]["checks"]["numbers_clean"]))
      and rows["turns"]["old"] < rows["turns"]["new"] and rows["completion_tokens"]["new"] > 0 and rows["valid_replies"]["new"] == 1.0, [rows[key] for key in ("turns", "completion_tokens", "seconds")])

n_fail = sum(1 for _, ok in results if not ok)
print(f"\n{len(results) - n_fail} passed, {n_fail} failed")
if not n_fail:                                          # what a failing run made stays, to be looked at
    os.chdir(HERE)
    shutil.rmtree(BASE, ignore_errors=True)
sys.exit(1 if n_fail else 0)
