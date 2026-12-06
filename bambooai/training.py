"""Training mode (docs/TRAINING_DESIGN.md, section 7): the switch, and where what the mode writes is kept.

One line in the working folder's .env turns it on:

    BAMBOO_TRAINING=on

Absent, or anything else, is normal use. With the mode on, every analysis run from the page leaves a record
(bambooai/record.py) under training/sessions/. On the hosted service (AUTH_MODE=auth0) the mode is off whatever the
line says, and the log says so once: a record holds pieces of the data, and no setting alone may turn that on there.

Everything the mode writes stands under training/ in the working folder. Every part asks `on()`.

A dataset is a folder that never changes (section 8): its files and a description of them, dataset.json. `dataset` reads
the description, `verify` holds the files against it."""
import hashlib
import json
import os
import subprocess

from logger_config import get_logger
logger = get_logger(__name__)

SWITCH = "BAMBOO_TRAINING"
ROOT = "training"               # in the working folder: sessions/ for the runs made in the page, datasets/ for the datasets; runs/ later
DESCRIPTION = "dataset.json"
ROLES = ("primary", "auxiliary", "context", "codes", "codebook", "document")      # what a file of a dataset is (section 8)
_told = []                      # the hosted service has been told that the switch is ignored: once


def on() -> bool:
    """Whether training mode is on: the switch says `on`, and this is not the hosted service."""
    if os.getenv(SWITCH, "").strip().lower() != "on":
        return False
    if os.getenv("AUTH_MODE") == "auth0":
        if not _told:
            _told.append(True)
            logger.warning("%s=on is ignored: training mode does not exist on the hosted service", SWITCH)
        return False
    return True


def folder(*parts) -> str:
    """A folder under training/, made when it is first asked for."""
    path = os.path.join(ROOT, *parts)
    os.makedirs(path, exist_ok=True)
    return path


def build() -> dict:
    """BambooAI as it runs here, for a record: the package's version and, where the code runs from a git checkout, the
    commit it stands at - None for an installed package, which has none to name."""
    from bambooai import cli
    root, commit = os.path.dirname(os.path.dirname(os.path.abspath(__file__))), None
    if os.path.exists(os.path.join(root, ".git")):
        try:
            out = subprocess.run(["git", "-C", root, "rev-parse", "--short", "HEAD"], capture_output=True, text=True, timeout=10)
            commit = (out.stdout.strip() or None) if out.returncode == 0 else None
        except Exception:                                       # noqa: BLE001 - no git on the machine: the version alone
            commit = None
    return {"version": cli._version(), "commit": commit}


class DatasetFault(Exception):
    """A dataset's folder is not as its description says: a file it lists is not there, or differs from its fingerprint.
    An episode on it ends as an infrastructure fault, never as a run (section 8, rule 4)."""


def fingerprint(path) -> str:
    """A file's SHA-256."""
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def dataset(place) -> dict:
    """A dataset folder's description as dataset.json gives it, checked for its form, with what it may leave out filled
    in: a file is shown, or placed, under its own name unless the description says otherwise. Each file's whereabouts on
    this machine ride as `source`, the folder's as `folder`. ValueError says what is wrong with the description."""
    place = os.path.abspath(place)
    try:
        with open(os.path.join(place, DESCRIPTION), encoding="utf-8") as fh:
            said = json.load(fh)
    except (OSError, ValueError) as exc:
        raise ValueError(f"{place}: no readable {DESCRIPTION} ({exc})") from None
    if not isinstance(said, dict) or not isinstance(said.get("name"), str) or not said["name"].strip() or not isinstance(said.get("files"), list):
        raise ValueError(f"{place}: a dataset's description needs a name and a list of files")
    files = []
    for item in said["files"]:
        role, path = (item.get("role"), item.get("path")) if isinstance(item, dict) else (None, None)
        if role not in ROLES or not isinstance(path, str) or not path:
            raise ValueError(f"{said['name']}: each file needs a path and a role, one of {', '.join(ROLES)}")
        key = "shown_as" if role == "primary" else "placed_at"
        named = item.get(key) or os.path.basename(path)
        source = os.path.normpath(os.path.join(place, path))
        if os.path.isabs(path) or not source.startswith(place + os.sep) or os.path.isabs(named) or ".." in named.replace("\\", "/").split("/"):
            raise ValueError(f"{said['name']}: {path} must be a file of the dataset's own folder, put at a place under the user's files")
        files.append({**item, key: named, "source": source})
    for role in ("primary", "context", "codes", "codebook"):
        if sum(1 for f in files if f["role"] == role) > 1:
            raise ValueError(f"{said['name']}: more than one {role} file")
    return {**said, "folder": place, "files": files}


def verify(described) -> dict:
    """The description with every file held against it: there, and with the fingerprint the description gives - or, where
    it gives none, with the one the file has now. DatasetFault names the file that is missing or has changed."""
    files = []
    for item in described["files"]:
        if not os.path.isfile(item["source"]):
            raise DatasetFault(f"{described['name']}: {item['path']} is listed and is not there")
        found = fingerprint(item["source"])
        if item.get("sha256") not in (None, "", found):
            raise DatasetFault(f"{described['name']}: {item['path']} has changed since its fingerprint was taken")
        files.append({**item, "sha256": found})
    return {**described, "files": files}


def listing(described) -> dict:
    """A description as a record keeps it: without this machine's own paths."""
    return {**{k: v for k, v in described.items() if k != "folder"}, "files": [{k: v for k, v in f.items() if k != "source"} for f in described["files"]]}


def record_for(thread, chain, config, search=False, figures=True, episode=None):
    """The record of the run about to start, or None: training mode is off, or the record could not be opened, which the
    log says, and the run goes on without one. A run made in the page is kept under training/sessions/<thread>-<chain>/.
    `episode`: what a runner's episode is (bambooai/runner.py) - the folder of its record (`dir`), its `id`, its
    `task_id`, `attempt`, `metadata`, `dataset` and `prompt`. `config`: the model layer's configuration, for the seats;
    `search`, `figures`: whether the run can search the web, and whether the figures step follows its report."""
    if not on():
        return None
    episode = episode or {}
    try:
        from bambooai import record
        name = episode.get("id") or f"{thread}-{chain}"
        seats = {seat.get("agent"): seat.get("details") or {} for seat in (config or {}).get("agent_configs", [])}
        return record.Record(episode.get("dir") or folder("sessions", name), name, seats, {"search": bool(search), "figures": bool(figures), "tokens": False},
                             task_id=episode.get("task_id"), attempt=episode.get("attempt"), metadata=episode.get("metadata"),
                             dataset=episode.get("dataset"), prompt=episode.get("prompt"))
    except Exception as exc:                                    # noqa: BLE001 - the record must not stop a run in the page
        logger.warning("training: the record of %s could not be opened (%s); the run is not recorded", episode.get("id") or f"chain {chain}", exc, exc_info=True)
        return None
