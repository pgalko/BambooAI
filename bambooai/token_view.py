"""The token view (docs/TOKEN_VIEW_DESIGN.md): how sure the model was of each token of a reply, and the choices it had.

A server that runs the model itself (vLLM) says, for each token it writes, how likely the model rated it and which
tokens it rated highest at that place. With the switch on, the Analyst's own calls ask for that; the adapter gathers
it from the stream; the log manager hands it here, and it is kept in a file of its own beside the run log - one file
for a chain, one line for a call, and the run log's entry of the call keeps the line's mark. The dialog behind a
card's prompt button asks for a call's tokens through its route.

A kept reply can be gone on from at one of its tokens (section 6): `start` makes what the new reply begins with - the
reply's tokens before that place, and there one of the model's choices in place of the token it wrote.

The switch is BAMBOO_TOKEN_VIEW=on, off by default. With it off no request is changed and nothing is written."""
import json
import logging
import math
import os
import re
import shutil
import uuid

logger = logging.getLogger(__name__)
SWITCH = "BAMBOO_TOKEN_VIEW"
CHOICES = 3                      # how many of the model's highest-rated tokens are asked for at each place
FOLDER = "tokens"                # beside the run log, in the user's log folder
PARTS = {"thinking": "t", "reply": "a"}     # a part of a reply as the page names it, and as a token's row marks it


def on() -> bool:
    """Whether the token view is switched on."""
    return os.getenv(SWITCH, "").strip().lower() == "on"


def _file(log_dir, chain_id):
    return os.path.join(log_dir, FOLDER, re.sub(r"[^A-Za-z0-9_.-]", "_", str(chain_id)) + ".jsonl")


def keep(log_dir, chain_id, agent, view) -> str:
    """One call's tokens, as the adapter gathered them, as one line of its chain's file: a mark of its own, the seat,
    whether they came whole, and the tokens - each [part, number, text, logprob, choices] -, and for a reply with a
    start what a run keeps of that start. Returns the mark, by which the run log's entry of the call names the line;
    '' where the line could not be written. Never raises: a run does not stop for its token view."""
    try:
        path, mark = _file(log_dir, chain_id), uuid.uuid4().hex[:12]
        os.makedirs(os.path.dirname(path), exist_ok=True)
        line = {"mark": mark, "agent": agent, "whole": bool(view.get("whole")), "tokens": list(view.get("tokens") or []),
                **({"start": view["start"]} if view.get("start") else {})}      # a reply with a start: what was kept, the choices that stand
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


def line(log_dir, chain_id, mark):
    """The line a call's tokens were kept as - {mark, agent, whole, tokens, and start for a reply that has one} - or
    None: the one of that mark in the chain's file. A line that cannot be read is passed over."""
    if not mark:
        return None
    found = None
    try:
        with open(_file(log_dir, chain_id), encoding="utf-8") as fh:
            for raw in fh:
                try:
                    kept = json.loads(raw)
                except ValueError:
                    continue
                if isinstance(kept, dict) and kept.get("mark") == mark:
                    found = kept
    except OSError:
        return None
    return found


def _rows(found):
    """A kept line's tokens that have a row's form: [part, number, text, logprob, choices], the choices [text, logprob]."""
    return [[row[0], row[1], row[2], row[3], [c for c in row[4] or [] if isinstance(c, (list, tuple)) and len(c) == 2]]
            for row in (found or {}).get("tokens") or [] if isinstance(row, (list, tuple)) and len(row) == 5]


def read(log_dir, chain_id, mark):
    """A call's tokens as the page shows them, or None where none were kept: {thinking, reply, whole} - the two parts
    as lists of [text, share, [[text, share], ...]], a token with its share and the choices the model had there, in
    the order written. A token that is neither thinking nor answer - the one that ends the thinking, the one that
    ends the turn - is left out: the page shows what the model wrote for a reader. In a reply that had a start each
    token says, as a fourth thing, what it is of it: 'kept' from the reply gone on from, 'chosen' in place of the
    token written there, '' written after."""
    found = line(log_dir, chain_id, mark)
    if found is None:
        return None
    begun = found.get("start") if isinstance(found.get("start"), dict) else None
    taken = {made.get("at") for made in (begun or {}).get("choices") or [] if isinstance(made, dict)}
    parts = {code: [[str(text), _share(logprob), [[str(c[0]), _share(c[1])] for c in choices]]
                    + ([] if begun is None else ["chosen" if at in taken else "kept" if at < int(begun.get("kept") or 0) else ""])
                    for at, (part, _, text, logprob, choices) in enumerate(_rows(found)) if part == code] for code in PARTS.values()}
    return {"thinking": parts["t"], "reply": parts["a"], "whole": bool(found.get("whole"))}


def clear(log_dir):
    """Every chain's kept tokens, removed: the run log beside them was cleared, and with its entries went the marks that
    named their lines."""
    shutil.rmtree(os.path.join(log_dir, FOLDER), ignore_errors=True)


def start(log_dir, chain_id, mark, part, i, choice):
    """The start of a reply that goes on from a token of another (section 6): the reply kept under `mark` in the file
    of chain `chain_id`, up to token `i` of its `part` - 'thinking' or 'reply', counted as the page shows them - and
    there, in place of the token the model wrote, its choice number `choice`. Returns (start, ''), or (None, why not).

    A start is {kept: the reply's tokens before that place, as they were kept; chosen: [text, logprob], the choice
    taken; choices: what the model had there; part: 't' or 'a', where the place is; ends: [number, text] of the token
    that ended the thinking in that reply, None where none did; stops: the number of the token that ended the reply,
    None where none did; record: what a run keeps of the start - {kept: how many tokens, choices: the choices that
    stand, in order, each {at: its place among the reply's tokens, part and place: the same as the page says it,
    chosen, instead_of}}}. Where the reply had a start itself, a choice made before the new place still stands, and
    one made at it or after it does not."""
    found = line(log_dir, chain_id, mark)
    rows = _rows(found)
    if not rows:
        return None, "The tokens of this turn were not kept."
    places = [k for k, row in enumerate(rows) if row[0] == PARTS.get(part)]
    if not isinstance(i, int) or isinstance(i, bool) or not 0 <= i < len(places):
        return None, "The reply has no such token."
    at = places[i]
    written, options = rows[at], rows[at][4]
    if not isinstance(choice, int) or isinstance(choice, bool) or not 0 <= choice < len(options):
        return None, "The token has no such choice."
    text, logprob = options[choice]
    if not text:
        return None, "This choice has no text to go on from."
    if text == written[2]:
        return None, "This is the token the model wrote: there is no other way to go on from it."
    if not found.get("whole") or any(not isinstance(row[1], int) or isinstance(row[1], bool) for row in rows[:at]):
        return None, "The tokens of this turn came without their numbers: a reply cannot be started from them."
    thought, said = ([k for k, row in enumerate(rows) if row[0] == code] for code in ("t", "a"))
    ender = next((row for row in rows[thought[-1] + 1:] if row[0] == ""), None) if thought else None
    last = next((row for row in rows[said[-1] + 1:] if row[0] == ""), None) if said else None
    stand = [dict(made) for made in (found.get("start") or {}).get("choices") or [] if isinstance(made, dict) and made.get("at", at) < at]
    return {"kept": rows[:at], "chosen": [text, logprob], "choices": options, "part": PARTS[part],
            "ends": [ender[1], str(ender[2])] if ender is not None and isinstance(ender[1], int) else None,
            "stops": last[1] if last is not None and isinstance(last[1], int) else None,
            "record": {"kept": at, "choices": stand + [{"at": at, "part": part, "place": i + 1, "chosen": text, "instead_of": written[2]}]}}, ""
