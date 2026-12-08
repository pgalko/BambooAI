"""Training mode (docs/TRAINING_DESIGN.md, section 7): the switch, and where what the mode writes is kept.

One line in the working folder's .env turns it on:

    BAMBOO_TRAINING=on

Absent, or anything else, is normal use. With the mode on, every analysis run from the page leaves a record
(bambooai/record.py) under training/sessions/. On the hosted service (AUTH_MODE=auth0) the mode is off whatever the
line says, and the log says so once: a record holds pieces of the data, and no setting alone may turn that on there.

Everything the mode writes stands under training/ in the working folder. Every part asks `on()`.

A dataset is a folder that never changes (section 8): its files and a description of them, dataset.json. `dataset` reads
the description, `verify` holds the files against it. `lock` writes one: `data_tab` takes what a host has on its Data
tab, `lock_data_tab` locks that under a name, `locked` lists what the page's dialog shows."""
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import time

from logger_config import get_logger
logger = get_logger(__name__)

SWITCH = "BAMBOO_TRAINING"
ROOT = "training"               # in the working folder: sessions/ for the runs made in the page, datasets/ for the datasets; runs/ later
DESCRIPTION = "dataset.json"
ROLES = ("primary", "auxiliary", "context", "codes", "codebook", "document")      # what a file of a dataset is (section 8)
BY_NAME = {"context": "notes", "codes": "codes"}          # the roles a host knows a file for by its name alone (analyst.routines.aux_kind), and what such a file is called
NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*$")         # a dataset's name: a folder's, with nothing to quote on a command line
PLACES = {"primary": "primary.parquet", "codebook": "codebook.json"}        # where a locked file of these roles stands in its folder; the others under files/ and documents/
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
    this machine ride as `source`, the folder's as `folder`. The notes and their codes are held to their names: a host
    knows the two by the name a file is placed under, whatever its role says, so a description where name and role
    disagree would run with other notes than it lists, or with none. ValueError says what is wrong with the
    description."""
    from analyst.routines import aux_kind, kind_prefix                 # here, not above: the host's own reading of a file's name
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
        named = item[key] if role == "primary" and isinstance(item.get(key), str) else item.get(key) or os.path.basename(path)     # a main table may be shown with no name
        source = os.path.normpath(os.path.join(place, path))
        if os.path.isabs(path) or not source.startswith(place + os.sep) or os.path.isabs(named) or ".." in named.replace("\\", "/").split("/"):
            raise ValueError(f"{said['name']}: {path} must be a file of the dataset's own folder, put at a place under the user's files")
        files.append({**item, key: named, "source": source})
    for role in ("primary", "context", "codes", "codebook"):
        if sum(1 for f in files if f["role"] == role) > 1:
            raise ValueError(f"{said['name']}: more than one {role} file")
    for item in (f for f in files if f["role"] in ("auxiliary", *BY_NAME)):
        role, placed, reads = item["role"], os.path.basename(item["placed_at"]), aux_kind(item["placed_at"])
        if role in BY_NAME and reads != role:
            raise ValueError(f"{said['name']}: {placed} has the role {role}, but BambooAI knows the {BY_NAME[role]} file by its name: the name must begin with {kind_prefix(role)}")
        if role == "auxiliary" and reads in BY_NAME:
            raise ValueError(f"{said['name']}: {placed} is named as the {BY_NAME[reads]} file: it needs the role {reads}, or another name")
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


def _free(name) -> str:
    """The folder a dataset named `name` would be locked into. ValueError, with the sentence to show, where no name is
    given, where the name cannot be a folder's, and where it is in use: a dataset is never changed."""
    if not name:
        raise ValueError("Give the dataset a name.")
    if not isinstance(name, str) or not NAME.match(name):
        raise ValueError("A dataset's name is made of letters, digits, dots, dashes and underscores, and begins with a letter or a digit.")
    final = os.path.join(folder("datasets"), name)
    if os.path.exists(final):
        raise ValueError(f"A dataset named {name} is locked already, and a dataset is never changed. Lock under another name.")
    return final


def lock(name, parts, source=None) -> dict:
    """A dataset locked under `name` (section 8): a folder of its own under training/datasets/, each part written into it
    and, beside them, the description with every file's fingerprint. `parts`, in the order they are listed: each a
    dict with its `role`, its `bytes` and its `name` - what the page shows the main table as, a file's place under the
    user's files, a document's file name - and, for the main table, its `rows` and `columns`. The folder appears under
    its name whole, or not at all. Returns the description. ValueError for a name that is not free (`_free`), and where
    there is nothing to lock."""
    from bambooai import record
    final = _free(name)
    if not parts:
        raise ValueError("There is nothing on the Data tab to lock.")
    made, files = final + ".part", []
    shutil.rmtree(made, ignore_errors=True)
    try:
        for part in parts:
            role, shown = part["role"], part["name"]
            if role != "primary" and (not shown or os.path.isabs(shown) or ".." in shown.replace("\\", "/").split("/")):
                raise ValueError(f"{shown!r} is no place under the user's files.")
            path = PLACES.get(role) or ("documents/" + os.path.basename(shown) if role == "document" else "files/" + shown.replace("\\", "/"))
            if any(path == item["path"] for item in files):                 # two documents of one name
                path = f"{os.path.dirname(path)}/{len(files) + 1}-{os.path.basename(path)}"
            os.makedirs(os.path.dirname(os.path.join(made, path)), exist_ok=True)
            with open(os.path.join(made, path), "wb") as fh:
                fh.write(part["bytes"])
            files.append({"role": role, "path": path, "shown_as" if role == "primary" else "placed_at": shown,
                          **{key: part[key] for key in ("rows", "columns") if part.get(key) is not None}, "sha256": hashlib.sha256(part["bytes"]).hexdigest()})
        described = {"schema_version": "1.0", "name": name, "locked_at_utc": record.utc(time.time()), "bambooai": build(), "source": source or {"kind": "upload"},
                     "files": files}
        with open(os.path.join(made, DESCRIPTION), "w", encoding="utf-8") as fh:
            json.dump(described, fh, ensure_ascii=False, indent=1)
        dataset(made)                                                   # read as a run will read it: what cannot be run is not locked
        os.rename(made, final)
    except BaseException:
        shutil.rmtree(made, ignore_errors=True)
        raise
    return described


def locked() -> list:
    """The datasets locked in the page, newest first, for its dialog: each with its name, when it was locked, its size in
    bytes, the main table's rows and columns, and how many files it holds of each role. A folder made by hand or by a
    generator has no time of locking and is not listed; one whose description cannot be read is passed over."""
    out, root = [], folder("datasets")
    for name in (name for name in os.listdir(root) if not name.endswith(".part")):
        try:
            described = dataset(os.path.join(root, name))
        except ValueError:
            continue
        if described.get("locked_at_utc"):
            main, holds = next((item for item in described["files"] if item["role"] == "primary"), {}), {}
            for item in described["files"]:
                holds[item["role"]] = holds.get(item["role"], 0) + 1
            out.append({"name": described["name"], "locked_at_utc": described["locked_at_utc"], "rows": main.get("rows"), "columns": main.get("columns"), "holds": holds,
                        "bytes": sum(os.path.getsize(item["source"]) for item in described["files"] if os.path.isfile(item["source"]))})
    return sorted(out, key=lambda one: (one["locked_at_utc"], one["name"]), reverse=True)


def data_tab(host) -> tuple:
    """What is on a host's Data tab, as `lock` takes it - (parts, source): the main table as it stands in memory, as
    parquet, so that its column types go with it; each file beside it as its bytes, at the place it has under the
    user's files; the person's list of codes, where the files hold notes; the documents of the host's thread, as they
    were uploaded. `source` says how the data came: an upload, or an integration and its window. An uploaded table goes
    under its file's name; a table an integration loaded goes under none, whatever name the host holds (0420).
    ValueError where the executor does not hand a part back."""
    from analyst import codebook
    from bambooai import documents
    parts, seen = [], host._data_record()
    client = host.api_client if host.execution_mode == "api" else None
    load = seen.get("load") or {}
    kind = load.get("source") or seen.get("source") or "file"
    uploaded = kind in ("file", "frame", "csv", "none")

    def fetched(what, **asked):
        got = client.export(**asked)
        if got is None:
            raise ValueError(f"{what} could not be fetched from the executor. An executor image from before this release has no route for it: "
                             "restart `bambooai serve`, which builds the new one.")
        return got

    if host.df_id and client is not None:
        table = fetched("The main table", df_id=host.df_id)
    elif host.df is not None:
        held = io.BytesIO()
        host.df.to_parquet(held)
        table = held.getvalue()
    else:
        table = None
    if table is not None:
        parts.append({"role": "primary", "name": (host.df_name or "") if uploaded else "", "bytes": table, "rows": seen.get("rows"), "columns": len(seen.get("columns") or []) or None})
    notes, codes = host._context_paths()
    under = "/".join(("datasets", host.user_id or "", ""))                # the user's files, as the kernel sees them
    for path in (path for path in host.auxiliary_datasets or [] if path):
        place = path.replace("\\", "/")
        place = place.split(under, 1)[1] if under in place else os.path.basename(place)
        if client is not None:
            held = fetched(os.path.basename(place), path=path)
        else:
            with open(path, "rb") as fh:
                held = fh.read()
        parts.append({"role": "context" if path == notes else "codes" if path == codes else "auxiliary", "name": place, "bytes": held})
    book = codebook.path_for(host._user_storage())
    if notes and os.path.isfile(book):                                  # the count of codes in the prompt reads as it did in the page
        with open(book, "rb") as fh:
            parts.append({"role": "codebook", "name": os.path.basename(book), "bytes": fh.read()})
    folder_of = host._documents_dir()
    for entry in documents.load_manifest(folder_of).get("documents", []):
        with open(os.path.join(folder_of, entry["id"], "original" + os.path.splitext(entry["file"])[1].lower()), "rb") as fh:
            parts.append({"role": "document", "name": entry["file"], "bytes": fh.read()})
    if uploaded:
        return parts, {"kind": "upload"}
    window = {"window": [load["start_date"], load["end_date"]]} if load.get("start_date") and load.get("end_date") else {}
    return parts, {"kind": "integration", "integration": kind, **window}


def _held(host) -> tuple:
    """What a host's Data tab holds, to tell whether it has changed: the main table, the files beside it, its thread's documents."""
    from bambooai import documents
    return (host.df_id, tuple(host.auxiliary_datasets or ()), tuple(entry.get("sha256") for entry in documents.load_manifest(host._documents_dir()).get("documents", [])))


def lock_data_tab(host, name) -> dict:
    """Lock what is on a host's Data tab under `name`. The name is looked at first, so that one that is refused costs no
    fetch of the table. The host remembers what was locked, so that a run made in the page while the Data tab holds the
    same things says in its record which dataset it was made on (section 11)."""
    _free(name)
    parts, source = data_tab(host)
    described = lock(name, parts, source)
    host.locked = (_held(host), described)
    return described


def locked_on(host):
    """For the record of a run made in the page: the locked dataset the run is made on, as an episode's facts name one -
    what was last locked from this Data tab, while the tab holds the same things. None otherwise."""
    remembered = getattr(host, "locked", None)
    return {"dataset": remembered[1]} if remembered and remembered[0] == _held(host) else None


def record_for(thread, chain, config, search=False, figures=True, episode=None, tokens=False):
    """The record of the run about to start, or None: training mode is off, or the record could not be opened, which the
    log says, and the run goes on without one. A run made in the page is kept under training/sessions/<thread>-<chain>/.
    `episode`: what a runner's episode is (bambooai/runner.py) - the folder of its record (`dir`), its `id`, its
    `task_id`, `attempt`, `metadata`, `dataset` and `prompt`. `config`: the model layer's configuration, for the seats;
    `search`, `figures`: whether the run can search the web, and whether the figures step follows its report; `tokens`:
    whether the Analyst's own calls ask the model's server for their tokens."""
    if not on():
        return None
    episode = episode or {}
    try:
        from bambooai import record
        name = episode.get("id") or f"{thread}-{chain}"
        seats = {seat.get("agent"): seat.get("details") or {} for seat in (config or {}).get("agent_configs", [])}
        return record.Record(episode.get("dir") or folder("sessions", name), name, seats, {"search": bool(search), "figures": bool(figures), "tokens": bool(tokens)},
                             task_id=episode.get("task_id"), attempt=episode.get("attempt"), metadata=episode.get("metadata"),
                             dataset=episode.get("dataset"), prompt=episode.get("prompt"))
    except Exception as exc:                                    # noqa: BLE001 - the record must not stop a run in the page
        logger.warning("training: the record of %s could not be opened (%s); the run is not recorded", episode.get("id") or f"chain {chain}", exc, exc_info=True)
        return None
