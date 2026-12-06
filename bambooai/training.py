"""Training mode (docs/TRAINING_DESIGN.md, section 7): the switch, and where what the mode writes is kept.

One line in the working folder's .env turns it on:

    BAMBOO_TRAINING=on

Absent, or anything else, is normal use. With the mode on, every analysis run from the page leaves a record
(bambooai/record.py) under training/sessions/. On the hosted service (AUTH_MODE=auth0) the mode is off whatever the
line says, and the log says so once: a record holds pieces of the data, and no setting alone may turn that on there.

Everything the mode writes stands under training/ in the working folder. Every part asks `on()`."""
import os
import subprocess

from logger_config import get_logger
logger = get_logger(__name__)

SWITCH = "BAMBOO_TRAINING"
ROOT = "training"               # in the working folder: sessions/ for the runs made in the page; datasets/ and runs/ later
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


def record_for(thread, chain, config, search=False):
    """The record of the run about to start on `chain` of `thread`, kept under training/sessions/<thread>-<chain>/ - or
    None: training mode is off, or the record could not be opened, which the log says, and the run goes on without one.
    `config`: the model layer's configuration, for the seats; `search`: whether the run can search the web."""
    if not on():
        return None
    try:
        from bambooai import record
        name = f"{thread}-{chain}"
        seats = {seat.get("agent"): seat.get("details") or {} for seat in (config or {}).get("agent_configs", [])}
        return record.Record(folder("sessions", name), name, seats, {"search": bool(search), "figures": True, "tokens": False})
    except Exception as exc:                                    # noqa: BLE001 - the record must not stop a run in the page
        logger.warning("training: the record of chain %s could not be opened (%s); the run is not recorded", chain, exc, exc_info=True)
        return None
