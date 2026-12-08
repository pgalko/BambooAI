"""The runner (docs/TRAINING_DESIGN.md, sections 9 and 10): a task from a task list, one episode, and the batch.

An episode asks a task's question on its dataset through the entry the page uses (BambooAI.pd_agent_converse), with no
person to wait for, and leaves the record of the run (bambooai/record.py) in its own folder:

    <result folder>/episodes/<task>/<attempt>/turns.jsonl, episode.json

It is kept apart from the person's own work: a working folder of its own - work/ in the episode's folder -, removed when
it ends; a fresh executor container, removed when it ends; the dataset's folder only read. `bambooai episode` runs one
(bambooai/cli.py).

The batch runs every task of a list, each as often as asked, each episode in a process of its own, started with that
command - so that one failing episode never stops the others, and two at once share nothing. `bambooai run` is the
batch. Its result folder holds, beside the episodes: run.json, the setup; config.json, the config every episode ran
with; batch_index.jsonl, a line for each episode that ended. Training mode only (bambooai/training.py)."""
import concurrent.futures
import json
import os
import secrets
import shutil
import signal
import subprocess
import sys
import threading
import time
import uuid

import requests

from analyst import codebook
from bambooai import documents, record, training, utils
from bambooai.kernel_client import KernelUnavailable

MODES = {"quick": "turns_quick", "deep": "turns_deep", "adaptive": "turns_adaptive"}       # a mode, and the host's turn limit for it
EPISODE = ["-m", "bambooai.cli", "episode"]     # how the batch starts an episode: this command, in a process of its own
GRACE = 300                                     # the seconds past its time limit an episode's process has before the batch ends it
SETUP, CONFIG, INDEX, LOG, WORK = "run.json", "config.json", "batch_index.jsonl", "episode.log", "work"


def task(said) -> dict:
    """One task of a task list (section 9), checked, with its defaults. ValueError says what is wrong with it."""
    if not isinstance(said, dict):
        raise ValueError("a task is one JSON object on a line")
    unknown = sorted(set(said) - {"task_id", "prompt", "data", "mode", "max_turns", "search", "figures", "metadata"})
    if unknown:
        raise ValueError(f"unknown field(s): {', '.join(unknown)}")
    name, prompt = said.get("task_id"), said.get("prompt")
    if not isinstance(name, str) or not name or name != os.path.basename(name) or name in (".", ".."):
        raise ValueError("task_id must be a name that can be a folder's")
    if not isinstance(prompt, str) or not prompt.strip():
        raise ValueError(f"{name}: prompt must be the question, as a person would type it")
    if "data" not in said or not (said["data"] is None or isinstance(said["data"], str) and said["data"]):
        raise ValueError(f"{name}: data must be a dataset's name, a path to its folder, or null for a question without data")
    mode, turns = said.get("mode", "deep"), said.get("max_turns")
    if mode not in MODES:
        raise ValueError(f"{name}: mode must be one of {', '.join(MODES)}")
    if turns is not None and (isinstance(turns, bool) or not isinstance(turns, int) or turns < 1):
        raise ValueError(f"{name}: max_turns must be a whole number above 0")
    if not isinstance(said.get("metadata", {}), dict):
        raise ValueError(f"{name}: metadata must be an object")
    return {"task_id": name, "prompt": prompt, "data": said["data"], "mode": mode, "max_turns": turns,
            "search": said.get("search") is True, "figures": said.get("figures") is True, "metadata": dict(said.get("metadata", {}))}


def tasks(path) -> list:
    """The tasks of a task file, one JSON object a line, each checked and each id used once. ValueError names the line."""
    out = []
    with open(path, encoding="utf-8") as fh:
        for number, line in enumerate(fh, 1):
            if not line.strip():
                continue
            try:
                out.append(task(json.loads(line)))
            except ValueError as exc:
                raise ValueError(f"{path}, line {number}: {exc}") from None
            if out[-1]["task_id"] in {t["task_id"] for t in out[:-1]}:
                raise ValueError(f"{path}, line {number}: task_id {out[-1]['task_id']!r} is used twice")
    return out


def dataset_folder(data, data_root, beside):
    """Where a task's dataset is: its name under the data root, or a path to its folder - absolute, or from the folder
    the task file is in (`beside`). None for a task without data. ValueError where neither holds a description."""
    if data is None:
        return None
    for folder in (os.path.join(data_root, data), os.path.join(beside, data)):       # an absolute path is itself, either way
        if os.path.isfile(os.path.join(folder, training.DESCRIPTION)):
            return os.path.abspath(folder)
    raise ValueError(f"no dataset {data!r}: neither {os.path.join(data_root, data)} nor {os.path.join(beside, data)} holds a {training.DESCRIPTION}")


def runnable(folder):
    """A dataset folder's description, where an episode can be run on it; None for no folder. ValueError for a description
    that cannot be read as one, and for a document that a thread would refuse: its kind, its size, one too many."""
    described = training.dataset(folder) if folder else None
    for n, item in enumerate(item for item in (described or {}).get("files", []) if item["role"] == "document"):
        try:
            documents.check_upload(os.path.basename(item["placed_at"]), os.path.getsize(item["source"]) if os.path.isfile(item["source"]) else 0, n)
        except documents.Refused as exc:
            raise ValueError(f"{described['name']}: {item['path']}: {exc}") from None
    return described


def place(host, described, thread):
    """Put a dataset's files before a run as the page's routes do: the main table loaded - on the executor, or here where
    the kernel runs on this machine - and named as it was shown; every other file under the user's datasets folder, at
    its place; the person's list of codes where the notes' codes are counted from; each document attached to the
    run's thread, in the order listed. The listed files and no others."""
    for item in described["files"]:
        if item["role"] == "primary":
            host.df_id = str(uuid.uuid4())
            if host.api_client is None:
                host.df = utils.load_table(item["source"])
            else:
                try:
                    with open(item["source"], "rb") as fh:
                        host.api_client.upload_dataset(os.path.basename(item["source"]), fh, host.df_id)
                except requests.RequestException as exc:
                    raise KernelUnavailable(f"{item['path']} could not be put on the executor: {exc}") from None
            host.df_name = item["shown_as"]
            host.load_params = {"source": "file", "name": item["shown_as"], "df_id": host.df_id}      # as an upload in the page
        elif item["role"] == "codebook":
            target = codebook.path_for(host._user_storage())
            os.makedirs(os.path.dirname(target), exist_ok=True)
            shutil.copyfile(item["source"], target)
        elif item["role"] == "document":
            try:
                documents.attach(host._documents_dir(thread), item["source"], os.path.basename(item["placed_at"]))
            except documents.Refused as exc:
                raise ValueError(f"{described['name']}: {item['path']}: {exc}") from None
        else:
            path = "/".join(("datasets", host.user_id, item["placed_at"]))
            with open(item["source"], "rb") as fh:
                if not host._put_aux_file(path, fh.read()):
                    raise KernelUnavailable(f"{item['path']} could not be put where the kernel reads it")
            host.auxiliary_datasets = host.auxiliary_datasets + [path]


def ending(folder) -> str:
    """How the episode recorded in `folder` ended, in a line for the one who ran it."""
    from bambooai import record
    try:
        with open(os.path.join(folder, record.SUMMARY), encoding="utf-8") as fh:
            how = json.load(fh)["termination"]
        return f"{how['status']} - {how['reason']}"
    except (OSError, ValueError, KeyError):
        return "no summary was written"


def episode(task, folder, config, data=None, attempt=0, meta=None, time_limit=3600, compute="docker", label="", user="local", tokens=False):
    """One episode of `task` (as `task()` gives it), recorded in `folder`. `config`: the setup's config file; `data`: the
    dataset's folder, or None; `meta`: what the command adds to every record; `tokens`: whether the Analyst's own calls
    ask the model's server for their tokens; `compute`: docker - a fresh executor container, removed at the end - or
    local, the kernel on this machine; `label`: the result folder, which the container is labelled with, beside the
    episode's task and attempt; `user`: the user's name as the page has it here, so that a file beside the main table
    stands at the path the page shows it at (datasets/<user>/...) - the episode's own working folder, not the person's.
    Returns the command's exit code for the episode: 0 where the run reached an ending of its own, good or bad; 2 where
    a fault outside BambooAI and the model ended it - the dataset not as described, no executor, the model's server -
    and the episode is to be run again. ValueError for what cannot be run at all."""
    from bambooai import bambooai as hosting, cli                      # here, not above: the host is the whole app
    described = runnable(data)
    with open(config, encoding="utf-8") as fh:
        setup = json.load(fh)
    folder, before = os.path.abspath(folder), os.getcwd()
    os.makedirs(folder, exist_ok=True)
    for name in (record.TURNS, record.SUMMARY):                         # an episode run again: its earlier record goes first
        if os.path.exists(os.path.join(folder, name)):
            os.remove(os.path.join(folder, name))
    facts = {"dir": folder, "id": f"{task['task_id']}-{attempt}-{secrets.token_hex(2)}", "task_id": task["task_id"], "attempt": attempt,
             "metadata": {**task["metadata"], **(meta or {})}, "prompt": task["prompt"], "dataset": training.listing(described) if described else None}
    work, container, host, timer, thread = os.path.join(folder, WORK), "", None, None, utils.next_thread_id()
    shutil.rmtree(work, ignore_errors=True)                             # what an episode that was ended in the middle left there
    os.makedirs(work)
    try:
        with open(os.path.join(work, "LLM_CONFIG.json"), "w", encoding="utf-8") as fh:
            json.dump(setup, fh)
        os.chdir(work)                                                  # the host keeps its logs, its storage and the files it is given where it runs
        try:
            if described:
                described = training.verify(described)
                facts["dataset"] = training.listing(described)          # with every file's fingerprint
            url = None
            if compute == "docker":
                container = "bambooai-episode-" + facts["id"]
                url = cli.start_episode_executor(container, label, f"{task['task_id']}/{attempt}")
            host = hosting.BambooAI(user_id=user, search_tool=task["search"], executor_api_url=url, execution_mode="api" if url else "local")
            host.figures, host.plain_steps, host.episode, host.tokens = task["figures"], False, facts, tokens
            host.token_view = False         # the token view is the page's (docs/TOKEN_VIEW_DESIGN.md): an episode asks for no choices and keeps no tokens' file
            if task["max_turns"]:
                setattr(host, MODES[task["mode"]], task["max_turns"])
            if described:
                place(host, described, thread)
        except (training.DatasetFault, KernelUnavailable) as exc:      # no run was made: a summary alone, which says why
            unrun = training.record_for(None, None, setup, figures=task["figures"], episode=facts, tokens=tokens)
            if unrun is not None:
                unrun.raised = exc
                unrun.end(None)
            return 2
        timer = threading.Timer(time_limit, host.stop, args=(f"the time limit of {time_limit} seconds was reached",))
        timer.daemon = True
        timer.start()
        host.pd_agent_converse(question=task["prompt"], thread_id=thread, mode=task["mode"])
    finally:
        if timer is not None:
            timer.cancel()
        if host is not None:
            host.cleanup()
        os.chdir(before)
        shutil.rmtree(work, ignore_errors=True)
        if container:
            cli.remove_executor(container)
    try:
        with open(os.path.join(folder, record.SUMMARY), encoding="utf-8") as fh:
            return 2 if json.load(fh).get("infra_error") else 0
    except (OSError, ValueError):
        return 2                                                        # no summary: the record failed, and the episode with it


def index_line(out, task_id, attempt, seconds=None, ended=None) -> dict:
    """An episode's line of the batch index (section 11), from its summary. Where it left none, the line says what the
    batch knows: `ended` - (status, category, message) - where the batch ended its process, else that it broke."""
    folder = os.path.join("episodes", task_id, str(attempt))
    status, category, message = ended or ("failed", "internal", f"the episode's process ended without a summary: see {LOG}")
    line = {"task_id": task_id, "attempt_index": attempt, "episode_id": None, "termination_status": status,
            "infra_error": {"category": category, "message": message}, "episode_dir": folder, "duration_seconds": seconds}
    try:
        with open(os.path.join(out, folder, record.SUMMARY), encoding="utf-8") as fh:
            summary = json.load(fh)
        line.update(episode_id=summary["episode_id"], termination_status=summary["termination"]["status"], infra_error=summary["infra_error"],
                    duration_seconds=summary["duration_seconds"])
    except (OSError, ValueError, KeyError):
        pass
    return line


def _ended_now(process):
    """An episode's process, ended at once with what it started: it leads a process group of its own."""
    try:
        os.killpg(process.pid, signal.SIGKILL)
    except (AttributeError, OSError):                                   # a system without process groups; or the process has gone
        process.kill()
    process.wait()


def batch(tasks_file, out, config, data_root, repeats=1, workers=1, resume=False, only=(), limit=None, meta=None, time_limit=3600,
          compute="docker", home=None, say=None, tokens=False):
    """Every task of a task file, each `repeats` times, `workers` at a time, into the result folder `out` (section 10).
    Each episode is a process of its own, started with the command `bambooai episode`; what it prints goes to
    episode.log in its folder. `only`, `limit`: some of the tasks by their ids, or the first so many. `resume`: go on in
    a folder that holds a run - what ended by itself is passed over, what did not is run again; the task list and the
    config must be the ones it began with. An episode that has not ended `GRACE` seconds after its time limit is ended,
    and its working folder and its container removed. Interrupted, the batch tells the episodes under way to end, and
    they leave no summary. `say` takes the lines the batch says as it goes; it prints them where none is given. Returns
    the command's exit code: 0 where every episode reached an ending of its own, 2 where one or more did not and are
    to be run again. ValueError where the batch cannot start."""
    from bambooai import cli
    say = say or (lambda line: print(line, flush=True))                # at once, also where the output goes to a file
    if repeats < 1 or workers < 1 or (limit is not None and limit < 0):
        raise ValueError("--repeats and --workers take 1 or more, --limit 0 or more")
    listed, beside = tasks(tasks_file), os.path.dirname(os.path.abspath(tasks_file))
    missing = [name for name in only if name not in {t["task_id"] for t in listed}]
    if missing:
        raise ValueError(f"{tasks_file}: no task {', '.join(missing)}")
    chosen = [t for t in listed if not only or t["task_id"] in only][:limit]
    for t in chosen:
        runnable(dataset_folder(t["data"], data_root, beside))          # every dataset's description, before anything runs
    out, now = os.path.abspath(out), record.utc(time.time())
    marks = {"tasks": training.fingerprint(tasks_file), "config": training.fingerprint(config)}
    if os.path.exists(os.path.join(out, SETUP)):
        if not resume:
            raise ValueError(f"{out} holds a run already: go on in it with --resume, or name another folder")
        with open(os.path.join(out, SETUP), encoding="utf-8") as fh:
            setup = json.load(fh)
        for what, words in (("tasks", "task list"), ("config", f"config (the one it began with is {CONFIG} in it)")):
            if setup[what]["sha256"] != marks[what]:
                raise ValueError(f"{out} was begun with another {words}: go on with the same one, or name another folder")
        setup.setdefault("resumed_at_utc", []).append(now)
    else:
        os.makedirs(out, exist_ok=True)
        shutil.copyfile(config, os.path.join(out, CONFIG))
        setup = {"schema_version": record.SCHEMA, "bambooai": training.build(), "started_at_utc": now,
                 "tasks": {"file": os.path.abspath(tasks_file), "sha256": marks["tasks"], "count": len(listed)},
                 "config": {"file": CONFIG, "sha256": marks["config"]}}
    setup.update(options={"repeats": repeats, "workers": workers, "only": list(only), "limit": limit, "time_limit": time_limit, "compute": compute, "tokens": bool(tokens)},
                 meta=dict(meta or {}))                                 # those of the last start
    with open(os.path.join(out, SETUP), "w", encoding="utf-8") as fh:
        json.dump(setup, fh, ensure_ascii=False, indent=1)
    jobs = [(t["task_id"], n) for t in chosen for n in range(repeats)]
    if resume:                                                          # what ended by itself is passed over
        jobs = [(name, n) for name, n in jobs if index_line(out, name, n)["infra_error"] is not None]
    done, running, lock, stopping = [], set(), threading.Lock(), threading.Event()

    def one(job):
        name, n = job
        folder, began, ended = os.path.join(out, "episodes", name, str(n)), time.time(), None
        command = [sys.executable, *EPISODE, os.path.abspath(tasks_file), "--task", name, "--attempt", str(n), "--out", out, "--config", os.path.join(out, CONFIG),
                   "--data-root", os.path.abspath(data_root), "--time-limit", str(time_limit), "--compute", compute, *(("--home", home) if home else ()), *(("--tokens",) if tokens else ())]
        command += [part for key, value in (meta or {}).items() for part in ("--meta", f"{key}={value}")]
        with lock:
            if stopping.is_set():
                return
            os.makedirs(folder, exist_ok=True)
            with open(os.path.join(folder, LOG), "wb") as log:           # what the episode's process prints
                process = subprocess.Popen(command, stdout=log, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, start_new_session=True)
            running.add(process)
        try:
            process.wait(timeout=time_limit + GRACE)
        except subprocess.TimeoutExpired:
            _ended_now(process)
            ended = ("aborted", "time_limit", f"the episode had not ended {GRACE} seconds after its time limit of {time_limit}: its process was ended")
            shutil.rmtree(os.path.join(folder, WORK), ignore_errors=True)
            if compute == "docker":
                cli.remove_executors(out, f"{name}/{n}")
        line = index_line(out, name, n, round(time.time() - began, 1), ended)
        with lock:
            running.discard(process)
            if stopping.is_set() and line["episode_id"] is None:
                shutil.rmtree(os.path.join(folder, WORK), ignore_errors=True)       # still there where the process had to be ended at once
                return                                                  # told to end: it left no summary, and has no line
            done.append(line)
            with open(os.path.join(out, INDEX), "a", encoding="utf-8") as fh:
                fh.write(json.dumps(line, ensure_ascii=False) + "\n")
            say(f"bambooai: [{len(done)}/{len(jobs)}] {name}, attempt {n}: {line['termination_status']}"
                + (f" - {line['infra_error']['category']}, to be run again" if line["infra_error"] else ""))

    if compute == "docker":
        cli.executor_image_ready()                                      # built once, here, where it is absent - not by each episode
        cli.remove_executors(out)                                       # what a command that was killed outright left behind
    pool = concurrent.futures.ThreadPoolExecutor(max_workers=workers)
    try:
        for _ in pool.map(one, jobs):
            pass
    except BaseException:                                               # interrupted: no further episode starts, those under way are told to end
        with lock:
            stopping.set()
            told = list(running)
        for process in told:
            process.terminate()                                         # each removes its own container on its way out
        for process in told:
            try:
                process.wait(timeout=30)
            except subprocess.TimeoutExpired:
                _ended_now(process)
        raise
    finally:
        pool.shutdown(wait=True)
        if compute == "docker":
            cli.remove_executors(out)
    again = sum(1 for line in done if line["infra_error"])
    say(f"bambooai: {len(done)} episode(s) ended, {len(done) - again} by themselves" + (f"; {again} on a fault of the machines: --resume runs those again" if again else "")
        + f". The results: {out}")
    return 2 if again else 0
