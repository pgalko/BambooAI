"""The token view (docs/TOKEN_VIEW_DESIGN.md): how sure the model was of each token of a reply, and the choices it had.

A server that runs the model itself (vLLM) says, for each token it writes, how likely the model rated it and which
tokens it rated highest at that place. With the switch on, the Analyst's own calls ask for that; the adapter gathers
it from the stream; the log manager hands it here, and it is kept in a file of its own beside the run log - one file
for a chain, one line for a call, and the run log's entry of the call keeps the line's mark. The dialog behind a
card's prompt button asks for a call's tokens through its route.

The switch is BAMBOO_TOKEN_VIEW=on, off by default. With it off no request is changed and nothing is written."""
import json
import logging
import math
import os
import re
import uuid

logger = logging.getLogger(__name__)
SWITCH = "BAMBOO_TOKEN_VIEW"
CHOICES = 3                      # how many of the model's highest-rated tokens are asked for at each place
FOLDER = "tokens"                # beside the run log, in the user's log folder


def on() -> bool:
    """Whether the token view is switched on."""
    return os.getenv(SWITCH, "").strip().lower() == "on"


def _file(log_dir, chain_id):
    return os.path.join(log_dir, FOLDER, re.sub(r"[^A-Za-z0-9_.-]", "_", str(chain_id)) + ".jsonl")


def keep(log_dir, chain_id, agent, view) -> str:
    """One call's tokens, as the adapter gathered them, as one line of its chain's file: a mark of its own, the seat,
    whether they came whole, and the tokens - each [part, number, text, logprob, choices]. Returns the mark, by which
    the run log's entry of the call names the line; '' where the line could not be written. Never raises: a run does
    not stop for its token view."""
    try:
        path, mark = _file(log_dir, chain_id), uuid.uuid4().hex[:12]
        os.makedirs(os.path.dirname(path), exist_ok=True)
        line = {"mark": mark, "agent": agent, "whole": bool(view.get("whole")), "tokens": list(view.get("tokens") or [])}
        with open(path, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(line, ensure_ascii=False, separators=(",", ":")) + "\n")
        return mark
    except (OSError, TypeError, ValueError, AttributeError) as exc:
        logger.warning("token view: the tokens of a call of chain %s were not kept (%s)", chain_id, exc)
        return ""


def _share(logprob):
    """A logprob as a share between 0 and 1; None where it is no number."""
    try:
        return round(math.exp(float(logprob)), 4)
    except (TypeError, ValueError, OverflowError):
        return None


def read(log_dir, chain_id, mark):
    """A call's tokens as the page shows them, or None where none were kept: {thinking, reply, whole} - the two parts
    as lists of [text, share, [[text, share], ...]], a token with its share and the choices the model had there, in
    the order written. The call's line is the one of that mark in the chain's file; a line that cannot be read is
    passed over. A token that is neither thinking nor answer - the one that ends the thinking, the one that ends the
    turn - is left out: the page shows what the model wrote for a reader."""
    if not mark:
        return None
    found = None
    try:
        with open(_file(log_dir, chain_id), encoding="utf-8") as fh:
            for raw in fh:
                try:
                    line = json.loads(raw)
                except ValueError:
                    continue
                if isinstance(line, dict) and line.get("mark") == mark:
                    found = line
    except OSError:
        return None
    if found is None:
        return None
    parts = {"t": [], "a": []}
    for row in found.get("tokens") or []:
        try:
            part, _, text, logprob, choices = row
        except (TypeError, ValueError):
            continue
        if part in parts:
            parts[part].append([str(text), _share(logprob),
                                [[str(c[0]), _share(c[1])] for c in choices or [] if isinstance(c, (list, tuple)) and len(c) == 2]])
    return {"thinking": parts["t"], "reply": parts["a"], "whole": bool(found.get("whole"))}
