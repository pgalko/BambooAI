"""The runner (docs/TRAINING_DESIGN.md, sections 9 and 10): a task from a task list, and one episode.

An episode asks a task's question on its dataset through the entry the page uses (BambooAI.pd_agent_converse), with no
person to wait for, and leaves the record of the run (bambooai/record.py) in its own folder:

    <result folder>/episodes/<task>/<attempt>/turns.jsonl, episode.json

It is kept apart from the person's own work: a working folder of its own, removed when it ends; a fresh executor
container, removed when it ends; the dataset's folder only read. `bambooai episode` runs one (bambooai/cli.py).
Training mode only (bambooai/training.py)."""
import json
import os
import secrets
import shutil
import tempfile
import threading
import uuid

import requests

from analyst import codebook
from bambooai import training, utils
from bambooai.kernel_client import KernelUnavailable

MODES = {"quick": "turns_quick", "deep": "turns_deep", "adaptive": "turns_adaptive"}       # a mode, and the host's turn limit for it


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


def place(host, described):
    """Put a dataset's files before a run as the page's routes do: the main table loaded - on the executor, or here where
    the kernel runs on this machine - and named as it was shown; every other file under the user's datasets folder, at
    its place; the person's list of codes where the notes' codes are counted from. The listed files and no others."""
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


def episode(task, folder, config, data=None, attempt=0, meta=None, time_limit=3600, compute="docker", label="", user="local"):
    """One episode of `task` (as `task()` gives it), recorded in `folder`. `config`: the setup's config file; `data`: the
    dataset's folder, or None; `meta`: what the command adds to every record; `compute`: docker - a fresh executor
    container, removed at the end - or local, the kernel on this machine; `label`: the result folder, which the
    container is labelled with; `user`: the user's name as the page has it here, so that a file beside the main table
    stands at the path the page shows it at (datasets/<user>/...) - the episode's own working folder, not the person's.
    Returns the command's exit code for the episode: 0 where the run reached an ending of
    its own, good or bad; 2 where a fault outside BambooAI and the model ended it - the dataset not as described, no
    executor, the model's server - and the episode is to be run again. ValueError for what cannot be run at all."""
    from bambooai import bambooai as hosting, cli, record              # here, not above: the host is the whole app
    described = training.dataset(data) if data else None
    if described and any(item["role"] == "document" for item in described["files"]):
        raise ValueError(f"{described['name']}: a dataset with documents cannot be run yet")
    with open(config, encoding="utf-8") as fh:
        setup = json.load(fh)
    folder, before = os.path.abspath(folder), os.getcwd()
    os.makedirs(folder, exist_ok=True)
    for name in (record.TURNS, record.SUMMARY):                         # an episode run again: its earlier record goes first
        if os.path.exists(os.path.join(folder, name)):
            os.remove(os.path.join(folder, name))
    facts = {"dir": folder, "id": f"{task['task_id']}-{attempt}-{secrets.token_hex(2)}", "task_id": task["task_id"], "attempt": attempt,
             "metadata": {**task["metadata"], **(meta or {})}, "prompt": task["prompt"], "dataset": training.listing(described) if described else None}
    work, container, host, timer = tempfile.mkdtemp(prefix="bambooai_episode_"), "", None, None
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
                url = cli.start_episode_executor(container, label)
            host = hosting.BambooAI(user_id=user, search_tool=task["search"], executor_api_url=url, execution_mode="api" if url else "local")
            host.figures, host.plain_steps, host.episode = task["figures"], False, facts
            if task["max_turns"]:
                setattr(host, MODES[task["mode"]], task["max_turns"])
            if described:
                place(host, described)
        except (training.DatasetFault, KernelUnavailable) as exc:      # no run was made: a summary alone, which says why
            unrun = training.record_for(None, None, setup, figures=task["figures"], episode=facts)
            if unrun is not None:
                unrun.raised = exc
                unrun.end(None)
            return 2
        timer = threading.Timer(time_limit, host.stop, args=(f"the time limit of {time_limit} seconds was reached",))
        timer.daemon = True
        timer.start()
        host.pd_agent_converse(question=task["prompt"], thread_id=utils.next_thread_id(), mode=task["mode"])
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
