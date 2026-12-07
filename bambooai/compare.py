"""The comparison (docs/TRAINING_DESIGN.md, section 13): two result folders of the runner, one table.

    bambooai compare runs/old runs/new [--where KEY=VALUE] [--json FILE]

Episodes are paired by task. A task's value is the mean of its attempts, so the two folders may hold different numbers
of attempts; a row's number is the mean over the tasks both folders hold; better / same / worse counts tasks. An
episode that ended on a fault of the machines, or did not end, is left out and counted. A mark is a file the pipeline
writes beside an episode's record (section 12): each number or true-or-false value at its top is a row, and more of
it counts as better. `--where` keeps the episodes that carry a label: a value of their metadata, which is the task's
own and what the run's --meta added. Nothing is written but the file --json names. Training mode only
(bambooai/training.py)."""
import glob
import json
import os
import statistics

from bambooai import record, runner

MARK = "grade.json"                 # the pipeline's file beside an episode's record; BambooAI only reads it
MARKED = "mark: "                   # a row made of one of its values starts so
SPREAD = "  spread between attempts"
SCHEMA = "1.0"
FORMS = {"%": (100, 0, "%"), ".1": (1, 1, ""), ".2": (1, 2, ""), ",": (1, 0, "")}      # how a row's numbers are written: times what, with how many decimals, followed by what
# a row: its key in the --json file, its line in the table, its form, and which way is better (1 more, -1 less, 0 neither:
# the row then counts no tasks)
ROWS = (("own_report", "ended with its own report", "%", 1), ("valid_replies", "replies valid as written", "%", 1),
        ("lost_replies", "replies lost per run", ".1", -1), ("length_cuts", "  of which cut at the max tokens", ".1", -1),
        ("failed_cells", "failed cells per run", ".1", -1), ("shows", "SHOW per run", ".1", 0), ("ctx_reads", "READ of the notes per run", ".1", 0),
        ("replay_reproduced", "replay reproduced", "%", 1), ("numbers_clean", "number check clean", "%", 1), ("turns", "turns per run", ".1", 0),
        ("completion_tokens", "completion tokens per run", ",", 0), ("thinking_tokens", "  of which thinking", ",", 0), ("seconds", "seconds per run", ",", 0))


def measures(summary) -> dict:
    """An episode's numbers for the table, from its summary: {a row's key: its value}; None where the row does not apply."""
    m, verified = summary["metrics"], summary.get("verification") or {}
    tokens = m["tokens_by_seat"].get("Analyst") or {}
    return {"own_report": summary["termination"]["status"] == "completed",
            "valid_replies": 1 - (m["repaired_replies"] + m["lost_replies"]) / m["turns"] if m["turns"] else None,
            "lost_replies": m["lost_replies"], "length_cuts": m["length_cuts"], "failed_cells": m["rolled_back_cells"], "shows": m["shows"],
            "ctx_reads": m["ctx_reads"], "replay_reproduced": (verified.get("replay") or {}).get("status") == "reproduced",
            "numbers_clean": bool((verified.get("checks") or {}).get("numbers_clean")), "turns": m["turns"],
            "completion_tokens": tokens.get("completion", 0), "thinking_tokens": tokens.get("reasoning", 0), "seconds": summary["duration_seconds"]}


def _read(path):
    """A JSON file's object; None where the file is not there or does not hold one."""
    try:
        with open(path, encoding="utf-8") as fh:
            said = json.load(fh)
        return said if isinstance(said, dict) else None
    except (OSError, ValueError):
        return None


def _labelled(summary, where) -> bool:
    """Whether an episode carries every label asked for: a value of its metadata, held as text against the one given -
    a value that is no text as JSON writes it (true, 3)."""
    carried = summary.get("external_metadata") or {}
    return all(key in carried and (carried[key] if isinstance(carried[key], str) else json.dumps(carried[key])) == value for key, value in where.items())


def _of_an_earlier_run(graded, summary, mark, summed) -> bool:
    """Whether a mark is of an earlier run of its episode than the summary beside it. A mark that names the episode it
    marked (`episode_id`) is held to the name: a copy of the folder, or another machine's clock, changes the two files'
    times and not what they say. A mark that names none is held to the times."""
    named = graded.get("episode_id")
    if named:
        return named != summary.get("episode_id")
    return os.path.exists(mark) and os.path.getmtime(mark) < os.path.getmtime(summed)


def folder(path, where=None) -> dict:
    """A result folder, read: `tasks`, each task's attempts that ended by themselves, as their numbers; `left_out`, how
    many episodes ended on a fault of the machines or did not end; `stale_marks`, how many marks are of an earlier run
    of their episode - it was run again after it was marked - and so are not read; `bambooai`, the build
    that made the folder, where it says. `where`: labels, {key: value} - only the episodes that carry them all are
    read; one that left no summary carries none to ask, and is counted as left out whatever is asked. ValueError for
    a folder that holds no episodes."""
    root = os.path.join(path, "episodes")
    if not os.path.isdir(root):
        raise ValueError(f"{path} holds no episodes: name a result folder of `bambooai run`")
    tasks, left_out, stale = {}, 0, 0
    for at in sorted(glob.glob(os.path.join(glob.escape(root), "*", "*") + os.sep)):        # every folder episodes/<task>/<attempt>/
        summed = os.path.join(at, record.SUMMARY)
        summary = _read(summed)
        if summary is not None and where and not _labelled(summary, where):
            continue
        if summary is None or summary.get("infra_error"):
            left_out += 1
            continue
        numbers, mark = measures(summary), os.path.join(at, MARK)
        graded = _read(mark) or {}
        if _of_an_earlier_run(graded, summary, mark, summed):
            stale += 1
        else:
            numbers.update({MARKED + key: value for key, value in graded.items() if isinstance(value, (int, float))})
        tasks.setdefault(os.path.basename(os.path.dirname(os.path.dirname(at))), []).append(numbers)
    return {"folder": os.path.abspath(path), "tasks": tasks, "episodes": sum(len(attempts) for attempts in tasks.values()), "left_out": left_out,
            "stale_marks": stale, "bambooai": (_read(os.path.join(path, runner.SETUP)) or {}).get("bambooai")}


def _by_task(read, key, tasks, of=statistics.fmean, at_least=1) -> dict:
    """A row's value for each task of a folder that has one: `of` its attempts' values - their mean, unless another is asked."""
    found = {task: [float(numbers[key]) for numbers in read["tasks"][task] if numbers.get(key) is not None] for task in tasks}
    return {task: of(values) for task, values in found.items() if len(values) >= at_least}


def table(old, new, where=None) -> dict:
    """Two folders, as `folder` reads them, side by side: the rows - each with the two means over the tasks that have a
    value in both folders, the change, and how many of those tasks are better, the same and worse -, the tasks only
    one folder holds, what each folder left out, and the labels the two were read by (`where`). This is what --json
    writes."""
    both, marks = sorted(set(old["tasks"]) & set(new["tasks"])), {}
    for read in (old, new):                                             # each mark the two hold, in the order met: is it a true-or-false one?
        for numbers in (numbers for task in both for numbers in read["tasks"][task]):
            marks.update({key: marks.get(key, False) or isinstance(value, bool) for key, value in numbers.items() if key.startswith(MARKED)})
    rows = []
    for key, label, form, better in ROWS + tuple((key, key, "%" if yes_or_no else ".2", 1) for key, yes_or_no in marks.items()):
        was, now = _by_task(old, key, both), _by_task(new, key, both)
        paired = [task for task in both if task in was and task in now]
        row = {"key": key, "label": label, "form": form, "tasks": len(paired), "old": None, "new": None, "change": None}
        if paired:
            row["old"], row["new"] = (statistics.fmean(side[task] for task in paired) for side in (was, now))
            row["change"] = row["new"] - row["old"]
            if better:
                gained = [round((now[task] - was[task]) * better, 9) for task in paired]
                row.update(better=sum(g > 0 for g in gained), same=sum(g == 0 for g in gained), worse=sum(g < 0 for g in gained))
        rows.append(row)
        if key in marks and not marks[key]:                             # a mark that is a number: how far the attempts of one task lie apart
            apart = [_by_task(read, key, both, statistics.stdev, 2) for read in (old, new)]
            rows.append({"key": key + " spread", "label": SPREAD, "form": form, "tasks": None, "change": None,
                         **{name: statistics.fmean(found.values()) if found else None for name, found in zip(("old", "new"), apart)}})
    sides = {name: {key: read[key] for key in ("folder", "episodes", "left_out", "stale_marks", "bambooai")} for name, read in (("old", old), ("new", new))}
    return {"schema_version": SCHEMA, "where": dict(where or {}), **sides, "rows": rows,
            "tasks": {"both": both, "only_old": sorted(set(old["tasks"]) - set(new["tasks"])), "only_new": sorted(set(new["tasks"]) - set(old["tasks"]))}}


def _written(value, form, change=False) -> str:
    """A number as the table writes it, by its row's form; a change with its sign, a share's change in points."""
    if value is None:
        return ""
    times, digits, unit = FORMS[form]
    number = round(value * times, digits) + 0.0                         # + 0.0: no minus before a nothing
    return f"{number:{'+' if change and number else ''},.{digits}f}" + ("" if change else unit)


def _asked(where) -> str:
    """The labels the folders were read by, as the table and a refusal say them: ', where source=real and family=x'."""
    return ", where " + " and ".join(f"{key}={value}" for key, value in where.items()) if where else ""


def lines(said) -> list:
    """A table, as `table` gives it, in the lines the command prints."""
    out = []
    for name in ("old", "new"):
        side, build = said[name], said[name]["bambooai"] or {}
        made = f", BambooAI {build['version']}" + (f" ({build['commit']})" if build.get("commit") else "") if build.get("version") else ""
        out.append(f"{name}: {side['folder']} - {side['episodes']} episode(s){made}")
    out += [f"tasks in both: {len(said['tasks']['both'])}" + _asked(said["where"]), "", f"{'':34}{'old':>10}{'new':>10}{'change':>11}    tasks better / same / worse"]
    for row in (row for row in said["rows"] if row["old"] is not None or row["new"] is not None):       # a mark that only one folder holds has no line
        counted = f"{row['better']:>13} / {row['same']} / {row['worse']}" if "better" in row else ""
        numbers = "".join(f"{_written(row[name], row['form'], name == 'change'):>{width}}" for name, width in (("old", 10), ("new", 10), ("change", 11)))
        out.append(f"{row['label']:34}{numbers}{counted}".rstrip())
    out.append(f"{'left out: on a fault, or not ended':34}{said['old']['left_out']:>10}{said['new']['left_out']:>10}")
    if said["old"]["stale_marks"] or said["new"]["stale_marks"]:
        out.append(f"{'left out: marks older than the run':34}{said['old']['stale_marks']:>10}{said['new']['stale_marks']:>10}")
    return out + [f"only in {name}: {', '.join(said['tasks']['only_' + name])}" for name in ("old", "new") if said["tasks"]["only_" + name]]


def compare(old, new, json_file=None, say=print, where=None) -> dict:
    """`bambooai compare`: read two result folders - whole, or the episodes that carry the labels of `where` -, say the
    table, and write its numbers to `json_file` where one is named. ValueError where a folder holds no episodes, or
    the two have no task in common."""
    said = table(folder(old, where), folder(new, where), where)
    if not said["tasks"]["both"]:
        raise ValueError("the two folders have no task in common that ended by itself in both" + _asked(said["where"]))
    for line in lines(said):
        say(line)
    if json_file:
        with open(json_file, "w", encoding="utf-8") as fh:
            json.dump(said, fh, ensure_ascii=False, indent=1)
    return said
