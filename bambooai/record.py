"""The record of a run, for training and benchmarking a model on BambooAI (docs/TRAINING_DESIGN.md, section 11).

Two files in one folder:
  turns.jsonl    one line per call to a model, written when BambooAI has finished acting on the reply;
  episode.json   the run's summary, written once when the run ends: under another name first, then renamed.

The record adds nothing to a run and changes nothing in it. It is handed what the app produces anyway:
  * every model call, where the run log takes it (LogAndCallManager.write_to_log -> `call`);
  * every event of the session, where the page takes it (BambooAI._emit -> `event`), and with it the turns the session
    has stored: the Analyst's turn completes the line of the call it came from;
  * the thinking text, on its way to the page (`listen`).
A record exists only in training mode (bambooai/training.py). A fault inside it never fails the run: it is logged, kept
as `fault`, and the run goes on."""
import functools
import json
import os
import re
import time

from analyst import tools
from analyst.context import parse_context_scope
from analyst.session import REPORT_EMPTY, _exact_markers, _reads_like_report, answered_by_budget, parse_turn, result_records
from bambooai import training
from logger_config import get_logger

logger = get_logger(__name__)

SCHEMA = "1.0"
TURNS, SUMMARY = "turns.jsonl", "episode.json"
ANALYST = ("turn", "forced_report")         # the Analyst's own calls: the session stores a turn for each, and the line waits for it
IN_A_TURN = ANALYST + ("read", "search")    # the calls that belong to a turn of the analysis
REASKED = "re-asking the model"             # in the model layer's notice when it asks again after an answer that dropped (bambooai/models/__init__.py)
# the parser's reasons for a reply that carries no action (analyst/session.py), by the names section 11 gives them; any other is
# unknown_action. A marker with nothing under it is, to the parser, an unknown action that is empty
LOST = {"empty reply": "empty_reply", "no ###ACTION### block": "no_action_block", "no action under ###ACTION###": "no_action_under_marker",
        "unknown action ''": "no_action_under_marker", REPORT_EMPTY: "report_without_text",
        "a python block without its closing fence": "unclosed_code_block", "CELL without a python block": "cell_without_code"}


def read_as(text, turn, cut=False, declined=False):
    """How BambooAI read the Analyst's reply and what it took from it: (parse_status, action) of section 11. Read again
    from the raw text with the session's own parser, and from the turn the session stored of it. `cut`: the reply ended
    at the max tokens; `declined`: the provider's own filter refused the request."""
    _, _, parsed = parse_turn(text)
    if turn.kind == "error" or (turn.kind == "report" and not (turn.text or "").strip()):      # no action, or a report with nothing in it
        why = "report_without_marker" if parsed.arg == "no ###ACTION### block" and _reads_like_report(text) else LOST.get(parsed.arg, "unknown_action")
        return ({"state": "lost", "valid": False, "notes": ["declined"] if declined else [why] + (["cut_at_length"] if cut else [])},
                {"type": "none", "accepted_payload": None})
    # an action was taken: as written, or from a reply that broke the format - the report where the reply marked none among them
    notes = [name for name, held in (("tool_call_form", parsed.tool_call), ("several_actions", parsed.more), ("unmarked_report", parsed.verb != turn.kind),
                                     ("loose_marker", _exact_markers(text or "") != (text or "")), ("bare_cell", parsed.bare)) if held]
    payload = turn.text if turn.kind == "report" else parsed.arg if parsed.verb == turn.kind else None
    return {"state": "repaired" if notes else "valid", "valid": not notes, "notes": notes}, {"type": turn.kind, "accepted_payload": payload or None}


def execution(turn, search=True):
    """What running the action gave (section 11): for a cell, whether it ran and what it left; for a SHOW, NAMES, SEARCH
    or READ, what came back. None where the action runs nothing: a report, a question, a reply with no action. `search`:
    whether the run can search the web - where it cannot, a SEARCH did not run."""
    cell = turn.kind == "cell"
    if cell:
        status = "refused" if turn.refused else "error" if turn.error else "success" if turn.cell_no is not None else "skipped"
    elif turn.kind in ("show", "names", "search", "read"):
        status = "skipped" if answered_by_budget(turn) or (turn.kind == "search" and not search) else "success"
    else:
        return None
    line = (tools.exception_line(turn.error) or turn.refused or "") if status in ("error", "refused") else ""
    kind, colon, message = line.partition(": ")
    named = bool(colon) and bool(re.fullmatch(r"[A-Za-z_][\w.]*", kind))          # "ValueError: the message"
    stdout = turn.stdout or ""
    return {"status": status, "state_committed": status == "success" and cell, "cell_id": turn.cell_no,
            "error_type": kind if named else None, "error_message": (message if named else line) or None,
            "stdout": stdout, "truncated": stdout.endswith(tools.OUTPUT_TRUNCATED),
            "logged_results": [r.get("text") for r in turn.results or []], "seconds": turn.elapsed if cell else None}


def fault_of(exc):
    """A fault that ended a run, as its record names it - (category, message) - where it lay outside BambooAI and outside
    the model: a dataset not as described, the executor gone, the model's server not reached, an error the provider
    returned. None for anything else:
    an error of BambooAI's own. The model layers' errors are told by what their libraries call them, so none is imported."""
    from bambooai.kernel_client import KernelUnavailable
    name, message = type(exc).__name__, " ".join(str(exc).split())[:500] or type(exc).__name__
    if isinstance(exc, training.DatasetFault):
        return "dataset_changed", message
    if isinstance(exc, KernelUnavailable):
        return "executor_unreachable", message
    if any(word in name for word in ("Connect", "Timeout", "Transport")):
        return "model_unreachable", message
    if isinstance(getattr(exc, "status_code", None), int) or name.endswith("APIError"):
        return "provider_error", message
    return None


def utc(when) -> str:
    """A time as the record writes it, 2026-12-06T02:14:09Z: of the run log's stamp (the same in UTC, with a space), or of seconds."""
    return when.strip().replace(" ", "T") + "Z" if isinstance(when, str) else time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(when))


def _ended(why, forced, at, of):
    """How a run that came to its report ended (section 11) - (status, the reason in a sentence) - from what the session said."""
    if why == "turns":
        return "max_turns", f"the turns ran out at {of}, and the report was asked for" if forced else f"the report was written on the last turn, {at} of {of}"
    return {"dollars": ("budget_exhausted", f"nine tenths of the dollar limit were spent by turn {at} of {of}, where the report was asked for"),
            "failures": ("too_many_failures", f"cells in a row failed or were not run, up to turn {at} of {of}, and the report was asked for"),
            "review": ("review_closed", f"the reviewer found the answer established after turn {at} of {of} and closed the run"),
            }.get(why, ("completed", f"the Analyst wrote its report at turn {at} of {of}"))


def _guarded(method):
    """A fault inside the record must not fail the run it records: it is logged once, kept as `fault`, and the run goes on."""
    @functools.wraps(method)
    def guarded(self, *args, **kwargs):
        try:
            return method(self, *args, **kwargs)
        except Exception as exc:                                # noqa: BLE001
            if not self.fault:
                logger.warning("training: the record in %s failed (%s: %s); the run goes on", self.dir, type(exc).__name__, exc, exc_info=True)
            self.fault = self.fault or f"{type(exc).__name__}: {exc}"
    return guarded


class _Listening:
    """The output manager of a call the record listens to. Everything passes through to the page as before; the thinking
    text is kept as well. Where the model layer asks again after an answer that dropped, what was kept so far belonged to
    that answer, and is let go."""

    def __init__(self, output_manager, thought):
        self._om, self._thought = output_manager, thought

    def print_wrapper(self, message, end="\n", flush=False, chain_id=None, thought=False):
        if thought:
            self._thought.append(str(message))
        return self._om.print_wrapper(message, end=end, flush=flush, chain_id=chain_id, thought=thought)

    def display_system_messages(self, message, chain_id=None):
        if REASKED in str(message):
            del self._thought[:]
        return self._om.display_system_messages(message, chain_id=chain_id)

    def __getattr__(self, name):
        return getattr(self._om, name)


class Record:
    """The record of one run, in one folder. `seats`: the seats of the configuration, by name; `switches`: what the run
    may use (search, figures, tokens). The rest names an episode a runner started; a run made in the page has none of it."""

    def __init__(self, folder, episode_id, seats, switches, task_id=None, attempt=None, metadata=None, dataset=None, prompt=None):
        self.dir, self.fault = folder, ""
        self.raised = None                          # the exception that ended the run, where one did: the host sets it
        self.stopped = ""                           # why the run was stopped, where the one who stopped it said: a runner's time limit
        self.prompt = prompt                        # an episode's question, for a summary written before any run was made
        self.head = {"schema_version": SCHEMA, "episode_id": episode_id, "task_id": task_id}
        self.attempt, self.metadata, self.dataset = attempt, dict(metadata or {}), dataset
        self.seats, self.switches, self.started = dict(seats or {}), dict(switches or {}), time.time()
        self._lines, self._open = [], None          # the lines not yet written, in call order; the Analyst's line that waits for its turn
        self._calls = self._seen = 0                # the calls so far; the turns of the run already looked at
        self._step, self._thought = "other", []     # what the host said the next call is; the thinking text streamed since the last call
        self._turn = self._of = None                # the Analyst's turn under way, and the turn limit
        self._forced, self._ending = False, None    # the next call of the Analyst is a report the session asks for; how the session said the run ends
        self._replay, self._checks = "", None       # the replay's line; what the guards said of the report
        self.metrics = {"turns": 0, "model_calls": 0, "committed_cells": 0, "rolled_back_cells": 0, "repaired_replies": 0, "lost_replies": 0,
                        "length_cuts": 0, "shows": 0, "ctx_reads": 0, "reads": 0, "searches": 0, "infra_errors": 0, "cost": 0.0, "tokens_by_seat": {}}
        os.makedirs(folder, exist_ok=True)
        open(os.path.join(folder, TURNS), "w", encoding="utf-8").close()      # there from the start: a run that ends before any call has an empty one

    # ----- what the host hands over ---------------------------------------------------------------------------------
    def expect(self, step):
        """The host says what the next model call is: turn (the Analyst's own - forced_report once the session has asked
        for the report), review, figures, plain, rewrite, read, search or other. It holds until the host says again: a
        search may make two calls."""
        if step == "turn" and self._forced:
            step, self._forced = "forced_report", False
        self._step = step

    def listen(self, output_manager):
        """The output manager to give a call whose thinking text the record keeps."""
        return _Listening(output_manager, self._thought)

    @_guarded
    def call(self, entry, seat=None):
        """One model call, as the run log takes it: `entry` is the run log's own, `seat` the seat as the model layer
        resolved it. A call a seat made is the step the host said it would be; any other entry - what was dictated, logged
        with the next call - is `other`. The Analyst's own call waits for the turn the session stores of it; every other
        call is complete as it stands."""
        seat = seat or {}
        step, thought = (self._step if seat else "other"), "".join(self._thought)
        del self._thought[:]
        cut, declined = bool(entry.get("truncated")), bool(entry.get("declined"))
        line = {
            **self.head, "call_index": self._calls, "turn": self._turn if step in IN_A_TURN else None,
            "seat": seat.get("name") or entry.get("agent"), "step": step, "timestamp_utc": utc(entry.get("timestamp") or time.time()),
            "provider": seat.get("provider"), "model_requested": entry.get("model"), "model_served": entry.get("model_version"),
            "request_messages": entry.get("messages"),
            # what the request was sent with: the vLLM adapter notes its settings as they went out; for any other provider,
            # the seat's temperature and max tokens as the model layer resolved them and what the adapter noted of the thinking control
            "generation_params": entry.get("request") or {"temperature": seat.get("temperature"), "max_tokens": entry.get("max_tokens", seat.get("max_tokens")),
                                                          **{k: entry[k] for k in ("reasoning_effort", "effort", "thinking") if k in entry}},
            "raw_content": entry.get("content"), "raw_reasoning": thought or None,
            "finish_reason": entry.get("finish_reason") or ("length" if cut else "declined" if declined else None),
            "usage": {"prompt_tokens": entry.get("prompt_tokens"), "completion_tokens": entry.get("completion_tokens"),
                      "reasoning_tokens": entry.get("reasoning_tokens"), "cached_prompt_tokens": entry.get("cached_tokens"), "cost": entry.get("cost")},
            "latency_ms": int(round(float(entry.get("elapsed_time") or 0.0) * 1000)),
            "parse_status": None, "action": None, "execution": None, "infra_error": None, "token_capture": entry.get("token_capture"),
            # a reply with a start (docs/TOKEN_VIEW_DESIGN.md, section 7) is not the model's own from its first token: the line
            # says what was kept of another reply and the choices that stand. No other line has the field
            **({"reply_start": entry["reply_start"]} if entry.get("reply_start") else {})}
        self._calls += 1
        self._lines.append(line)
        if step in ANALYST:
            self._open = line
        self._flush()

    @_guarded
    def event(self, ev, run):
        """An event of the session, as the page takes it - and with it the turns the session has stored since the last one."""
        kind = ev.get("type")
        if kind == "turn_start" and isinstance(ev.get("turn"), int):
            self._turn, self._of = ev["turn"], ev.get("of") or self._of
        elif kind == "ending":
            self._forced, self._ending = bool(ev.get("forced")), (ev.get("why") or "", bool(ev.get("forced")), self._turn)
        elif kind == "replay_end":
            self._replay = ev.get("line") or ""
        elif kind == "report":
            self._checks = ev.get("checks")
        self._sync(run)

    @_guarded
    def end(self, run):
        """The run has ended (`run` is None where it ended before it was made): the lines still held are written as they
        stand, then the summary - once, under another name first, so that a reader never sees half of it. A run whose
        process is being ended from outside has its lines and no summary, as where the process is killed outright."""
        if run is not None:
            self._sync(run)
        fault = fault_of(self.raised) if self.raised is not None else ("internal", "the record failed: " + self.fault) if self.fault else None
        infra = {"category": fault[0], "message": fault[1]} if fault else None
        if self._open is not None:
            self._open["infra_error"], self._open = infra, None        # the run ended while BambooAI was acting on this reply
        self._flush()
        if self.raised is not None and not isinstance(self.raised, Exception):
            return                                                     # ended from outside (Ctrl-C, a kill): no ending of the run's own, so no summary
        status = getattr(run, "status", "")
        if fault:
            ended = "infra_error", fault[1]
        elif self.raised is not None:
            ended = "failed", f"{type(self.raised).__name__}: {' '.join(str(self.raised).split())[:500]}"
        elif status == "asked":
            ended = "asked", "the Analyst ended on a question to the person"
        elif status != "answered":
            ended = "aborted", self.stopped or "the run was stopped before its report"
        else:
            ended = _ended(*(self._ending or ("", False, self._turn)), self._of)
        answered, now = status == "answered", time.time()
        summary = {
            **self.head, "attempt_index": self.attempt, "external_metadata": self.metadata, "bambooai": training.build(),
            "started_at_utc": utc(self.started), "finished_at_utc": utc(now), "duration_seconds": round(now - self.started, 1),
            "config_snapshot": {"seats": {name: self.seats.get(name) for name in self.metrics["tokens_by_seat"]},      # the seats that were called
                                "budget": {"mode": (run.mode or "").lower(), **(run.budget or {})} if run is not None else None,
                                "switches": self.switches},
            "input_spec": {"prompt": run.question if run is not None else self.prompt, "dataset": self.dataset, "data": run.data if run is not None else None},
            "termination": {"status": ended[0], "reason": ended[1]}, "infra_error": infra,
            "final_output": {"title": run.title, "report_text": run.report[:run.report_end] if run.report_end else run.report,
                             "structured_results": [r.get("text") for _, r in result_records(run)], "replay_script": run.replay_script} if answered else None,
            "verification": {"replay": {"status": run.replay_status or "not_run", "line": self._replay},
                             "checks": {"numbers_clean": not self._checks[0], "lines": [c for c in self._checks if c]} if self._checks else None} if answered else None,
            "metrics": {**self.metrics, "infra_errors": int(bool(infra)), "cost": round(self.metrics["cost"], 6)}}
        part = os.path.join(self.dir, SUMMARY + ".part")
        with open(part, "w", encoding="utf-8") as fh:
            json.dump(summary, fh, ensure_ascii=False, indent=1, default=str)
        os.replace(part, os.path.join(self.dir, SUMMARY))

    # ----- the lines ------------------------------------------------------------------------------------------------
    def _sync(self, run):
        """The turns the session has stored since the last look: a turn of the analysis completes the line of the Analyst's
        call it came from. A review, the figures step's cells, the steps in plain words and the turns a branch keeps are
        turns of the notebook and none of the Analyst's calls here."""
        new, self._seen = run.turns[self._seen:], len(run.turns)
        for turn in new:
            if self._open is not None and not turn.step and not turn.kept and turn.kind not in ("review", "plain", "rewrite"):
                line, self._open = self._open, None
                line["parse_status"], line["action"] = read_as(line["raw_content"], turn, cut=line["finish_reason"] == "length",
                                                               declined=line["finish_reason"] == "declined")
                line["execution"] = execution(turn, self.switches.get("search", True))
        self._flush()

    def _flush(self):
        """Write the lines that are complete, in call order: one that waits for its turn holds back those after it."""
        while self._lines and self._lines[0] is not self._open:
            line = self._lines.pop(0)
            self._tally(line)
            with open(os.path.join(self.dir, TURNS), "a", encoding="utf-8") as fh:
                fh.write(json.dumps(line, ensure_ascii=False, default=str) + "\n")

    def _tally(self, line):
        """The summary's counters, kept as the lines are written."""
        m, usage = self.metrics, line["usage"]
        m["model_calls"] += 1
        m["cost"] += float(usage["cost"] or 0.0)
        seat = m["tokens_by_seat"].setdefault(line["seat"], {"prompt": 0, "completion": 0, "reasoning": 0, "cached": 0})
        for short in seat:
            seat[short] += int(usage["cached_prompt_tokens" if short == "cached" else short + "_tokens"] or 0)
        if line["step"] not in ANALYST:
            return
        state = (line["parse_status"] or {}).get("state")
        kind, ran = (line["action"] or {}).get("type"), (line["execution"] or {}).get("status")
        read = "ctx_reads" if kind == "read" and parse_context_scope(line["action"]["accepted_payload"] or "") is not None else "reads"
        for counter, counts in (("turns", True), ("length_cuts", line["finish_reason"] == "length"), ("repaired_replies", state == "repaired"),
                                ("lost_replies", state == "lost"), ("committed_cells", kind == "cell" and ran == "success"),
                                ("rolled_back_cells", kind == "cell" and ran == "error"), ("shows", kind == "show"),
                                ("searches", kind == "search" and ran == "success"), (read, kind == "read" and ran == "success")):
            m[counter] += bool(counts)
