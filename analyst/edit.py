"""The report of a finished analysis changed by hand (0390; web_app/report_routes.py, the Answer tab's Edit).

The person selects text in the Answer tab, presses Edit, and changes the text where it stands. What they save is the
report from then on: the page, its export, a follow-up question, the saved analyses and a synthesis written later all
read the run's `report` - and its `rewrite`, the plain version, which is changed the same way. No copy of the text
before is made: the analyst's own wording stays where it always stood, in the turn that wrote it. No model is called.

The page sends a version whole - the report itself, or its plain version, without the lines that stand under it -
and the stamp of the report it read (`as_of`). The lines under the report are the session's. Those of the guards -
each opens with CHECK: - are written again for the report as it now reads (session.checks()): a number typed by hand
that nothing on the record carries is named there, as one the analyst wrote is. The others - the figures', the
replay's - say what happened in the run, and stay. The title is one for both versions: changed in one, it is changed
in the other, as the plain version was given the report's when it was written.
"""
from __future__ import annotations

import re
import time
from typing import Callable, Optional

from . import report as rep, session, sources
from .notebook import Notebook, Run

VERSIONS = ("technical", "plain")
CHARS = 200_000                  # of a version: a longer one is not taken
QUOTED = "\n\n> "                # how a line under a report begins (session.under())
NOT_REPORTED = "This analysis has no report: there is nothing to edit."
CHANGED = "The report has changed since this page read it. Cancel, then select the text and press Edit again."
NO_VERSION = "The report has no such version to edit."
LEFT_EMPTY = "The report cannot be left empty."
TOO_LONG = "The report is too long to keep."


def _end(run: Run) -> int:
    """Where the report itself ends in the run's `report`: the lines the session put under it follow. A run made
    before the session kept the place (2026-11-28) has it where its last lines begin that stand as those do."""
    if run.report_end:
        return run.report_end
    m = re.search(r"(?:\n\n> [^\n]*)+\Z", run.report)
    return m.start() if m else len(run.report)


def _plain(run: Run) -> str:
    """The plain version itself: without the guard's line under it (session.rewrite())."""
    return re.sub(r"\n\n> CHECK: [^\n]*\Z", "", run.rewrite)


def reported(run: Optional[Run]) -> bool:
    """Whether a run is a finished analysis with a report."""
    return run is not None and run.status == "answered" and bool(run.report.strip())


def view(nb: Notebook, run: Run) -> dict:
    """The report as the page draws it and changes it: each version's own text, which Edit opens, and the lines under
    it, which it does not - the plain version only where one was written; when it was last changed by hand, or
    nothing; and what the report's head takes from the text - its title, the pages it cites."""
    end, plain = _end(run), _plain(run)
    return {"technical": {"text": run.report[:end], "under": run.report[end:]},
            "plain": {"text": plain, "under": run.rewrite[len(plain):]} if run.rewrite else None,
            "edited": run.edited or None, "title": run.title,
            "sources": sources.of_report(run.report, [t.stdout for t in nb.searches(run.id)])}


def _set(nb: Notebook, run: Run, own: str, unit_text) -> None:
    """The report as it now reads, on the run: its title, and under it what the guards say of it now and what the
    session said of the run."""
    kept = [line for line in run.report[_end(run):].split(QUOTED)[1:] if not line.startswith("CHECK:")]
    run.report_end, run.title = len(own), session.report_title(own)
    run.report = own + session.under(session.checks(nb, run, own, unit_text) + kept)


def apply(nb: Notebook, run: Optional[Run], version: str, text: str, as_of, unit_text: Optional[Callable[[str], Optional[str]]] = None) -> bool:
    """A version of the run's report as the person left it. `as_of`: the stamp of the report the page read - nothing
    for one never changed by hand; where the report has been changed since, nothing is taken. Says whether anything
    was changed: a text sent as it stands changes nothing, and the report is not marked as edited. Raises ValueError
    with the reason to show."""
    if not reported(run):
        raise ValueError(NOT_REPORTED)
    if (as_of or 0) != (run.edited or 0):
        raise ValueError(CHANGED)
    if version not in VERSIONS or not isinstance(text, str) or (version == "plain" and not run.rewrite):
        raise ValueError(NO_VERSION)
    said = text.strip()
    if not said:
        raise ValueError(LEFT_EMPTY)
    if len(said) > CHARS:
        raise ValueError(TOO_LONG)
    own, plain = run.report[:_end(run)], _plain(run)
    if said == (own if version == "technical" else plain).strip():
        return False
    if version == "technical":
        own = said
    else:
        plain, title = said, session.report_title(said)
        own = session.with_title(own, title) if title and title != run.title else own
    if own != run.report[:_end(run)]:
        _set(nb, run, own, unit_text)
    if run.rewrite:
        plain = session.with_title(plain, run.title)
        run.rewrite = plain + session.under([rep.guard_rewrite(plain, own)])
    run.edited = time.time()
    return True
