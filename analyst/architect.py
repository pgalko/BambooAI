"""The Pathfinder: the model that frames a question with the person before it is analysed (docs/ARCHITECT_DESIGN.md
§2.3, §2.12-§2.14, §2.16-§2.18). It was the Architect until 2.9: the names in the code keep that word.

One exchange is one model call. The Pathfinder reads the data's description, the analyses the question follows, the
question, the brief as it stands and the conversation so far (prompt()), and replies with one JSON object: the parts
of the brief it writes, one message for the person, and choices to click where it offers them (parse()). exchange()
makes the call and returns the run's framing with the reply taken in: the brief as a new version when a part changed,
the conversation with the person's message and the Pathfinder's.

The question is the Pathfinder's to word. A wording it gives is written at once, as a version of the brief like any
other change: the person sees the question change, can change it by hand, and can go back to an earlier version - the
one in use is the one the next exchange goes on from, and the one the analysis runs under (analyst/brief.py use()).

A reply may also ask for lookups, to check what the brief rests on (analyst/lookup.py). The host answers them, and
what they found joins the conversation as a turn of its own; the reply to the next exchange marks the lines by it.
And it may propose another explanation, which enters the brief as the Pathfinder's own, for the person to accept.
A reply may ask to have the person's saved analyses read as well (analyst/reader.py; §3): the host reads them, and
what was found is a turn of the conversation, the analyses numbered; the brief builds on those the person chooses,
which the reply after names by number (`build`). Where the person asks to see what a figure will look like, a reply
describes it (`figures`; analyst/brief.py sketch(), figure_lines()): a draft of it is then drawn (analyst/draft.py,
the host's work after the exchange) - what came of it is a turn of the conversation - and the analysis draws it
under its title. And it may open a part of an analysis the question follows - its
report, a cell, the conversation it was framed in: the record gives it, for the reply after (opened()). What a
reply asks for and cannot be done is said to it at once, and the reply is asked for again. Nothing here computes:
a lookup and a reading are the host's, and the analysis is the analyst's.

A question that follows an analysis starts from it (0395; docs/ARCHITECT_DESIGN.md §2.27). The Pathfinder is given
the last analysis' report as it was written up, each earlier question whole and the figures agreed for it
(earlier()); of a saved analysis a reading found, the figures agreed for it too (recalled()). It is given what was
agreed, and no rule on what to make of it.
"""
from __future__ import annotations

import json
import os
import re
import time
from typing import Callable, Optional

from analyst import brief as briefs
from analyst import draft
from analyst import lookup
from analyst import steps
from analyst.notebook import Notebook, Run, Turn, hint_lines

with open(os.path.join(os.path.dirname(__file__), "architect.md"), encoding="utf-8") as _fh:
    SYSTEM = _fh.read().strip()

EFFORT = ("medium", "low")       # what to say next takes judgement, not long thought: the seat's effort is lowered to this; a seat set lower stays lower
TURNS_MAX = 200                  # replies in one brief: a person finding their way talks for as long as they like; the bound is for a page that will not stop
ROUNDS = 2                       # rounds of lookups after one message of the person's: the second is for what the first refused
NOT_ABOUT = "a lookup names the line under rests_on it checks, copied exactly"
PROPOSALS = 2                    # explanations the Pathfinder proposes in one brief, in all: one left out is not proposed again and again
READINGS = 4                     # readings of the saved analyses in one brief: one serves one direction of the conversation, and each takes the person's time and money
OPENS = 3                        # parts of earlier analyses opened after one message of the person's: each is read whole by the replies that follow
OPEN_CHARS = 16_000              # of one part opened, as the Pathfinder reads it: a longer one loses its middle
SAY_CHARS = 6000                 # the Pathfinder's message, at most: the instructions ask for a short one, and this bounds a reply that does not end
CHOICES, CHOICE_CHARS = 4, 120
EMPTY = "(empty)"
AGAIN = "Your last reply could not be read: {problem}. Reply with the JSON object and nothing else."
NOT_DONE = ("Your last reply asked for what cannot be done now: {what}. Nothing was started. Reply again without asking for it, "
            "and do not tell the person that it is under way.")
READ_ALL = f"they were read {READINGS} times for this brief, and that is the most"
READ_SINCE = "they were read since the person last spoke"
NO_READER = "nothing here reads them"
OPENED_ALL = f"opening - {OPENS} parts were opened since the person last spoke, and that is the most"
LOOKED_ALL = f"lookups - {ROUNDS} rounds were made since the person last spoke, and that is the most"
FIGURES_ALL = f"more than {briefs.MAX['figures']} figures - a brief holds {briefs.MAX['figures']}, and that is the most"
LAST_REPORT = "LAST REPORT (of [{k}] under EARLIER, as written up):"      # the block that holds the report of the last analysis a question follows (0395)
CUT = "it was cut off at the token limit"
SPENT = f"The Pathfinder has replied {TURNS_MAX} times in this brief. Change the brief yourself, or start the analysis."
UNREAD = "The Pathfinder's reply could not be read ({problem})."
DECLINED = "The model declined to reply ({category})."


class Unreadable(ValueError):
    """A reply that is not the JSON object asked for; its text says what is wrong with it."""


class Failed(RuntimeError):
    """An exchange that brought no reply to keep: the reason, in words for the person, and the model calls it made."""

    def __init__(self, reason: str, calls: int = 0, cost: float = 0.0):
        super().__init__(reason)
        self.calls, self.cost = calls, cost


def _line(value, chars: int) -> str:
    return re.sub(r"\s+", " ", value).strip()[:chars] if isinstance(value, str) else ""


def _cut(value, chars: int) -> str:
    """A text on one line, as _line() gives it, with ... where it was longer than `chars`: its reader is told that it
    goes on (0395: an earlier question cut without a word lost the figures it ended on)."""
    line = _line(value, chars + 1)
    return line if len(line) <= chars else line[:chars].rstrip() + "..."


def _say(value) -> str:
    """The Pathfinder's message as it is kept: its lines, each on one line of text, at most one empty line between two
    paragraphs, bounded."""
    if not isinstance(value, str):
        return ""
    lines = [re.sub(r"[ \t]+", " ", line).strip() for line in value.strip().splitlines()]
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines))[:SAY_CHARS].rstrip()


def _whole(value) -> Optional[int]:
    """A whole number as a reply gives it - a number, or its digits in a string - or None."""
    if isinstance(value, str) and value.strip().isdigit():
        return int(value)
    return value if isinstance(value, int) and not isinstance(value, bool) else None


def reply_object(text: str) -> dict:
    """The JSON object a reply holds, fenced or bare. Raises Unreadable."""
    t = (text or "").strip()
    fenced = re.search(r"```(?:json)?\s*(\{.*\})\s*```", t, re.S)
    if fenced:
        t = fenced.group(1)
    else:
        a, b = t.find("{"), t.rfind("}")
        if a < 0 or b < a:
            raise Unreadable("it holds no JSON object")
        t = t[a:b + 1]
    try:
        obj = json.loads(t, strict=False)          # a new line inside a string is taken as it is: a message has lines
    except ValueError as exc:
        raise Unreadable(f"its JSON does not parse: {exc}") from exc
    if not isinstance(obj, dict):
        raise Unreadable("it is not a JSON object")
    return obj


def parse(text: str) -> dict:
    """What a reply of the Pathfinder's says: {"brief": the parts it writes, "say": its message, "choices": [...],
    "wording": the question as it puts it to the analyst, "lookups": what it asks of the data, "marks": the marks it
    gives, "propose": the explanations it proposes, "recall": whether it asks for the saved analyses to be read,
    "build": the saved analyses the brief is to build on, by number - None where the reply does not say -, "figures":
    the figures as they are to stand - None where the reply does not say; taken from under `brief` where the reply
    gives them there (0396: one did, and they were passed over while its message said a draft was being drawn) -,
    "open": the part of an earlier analysis it asks to read}. Raises Unreadable."""
    obj = reply_object(text)
    say = _say(obj.get("say"))
    if not say:
        raise Unreadable('it has no "say"')
    choices = []
    for c in obj.get("choices") if isinstance(obj.get("choices"), list) else []:
        c = _line(c, CHOICE_CHARS)
        if c and c not in choices:
            choices.append(c)
    asked, marks, proposed = (obj.get(key) if isinstance(obj.get(key), list) else [] for key in ("lookups", "marks", "propose"))
    build, brief = obj.get("build"), obj.get("brief") if isinstance(obj.get("brief"), dict) else {}
    return {"brief": brief, "say": say, "choices": choices[:CHOICES],
            "wording": briefs.wording(obj.get("wording")), "lookups": asked[:lookup.MAX_LOOKUPS], "marks": marks, "propose": proposed,
            "recall": obj.get("recall") is True,
            "build": [n for n in build if isinstance(n, int) and not isinstance(n, bool)] if isinstance(build, list) else None,
            "figures": next((given for given in (obj.get("figures"), brief.get("figures")) if isinstance(given, list)), None),
            "open": obj.get("open") if isinstance(obj.get("open"), dict) else None}


def _numbers(found) -> dict:
    """The number of each saved analysis the readings found, by its id: as analyses() orders them, from 1."""
    return {f"{g[0].get('thread')}/{g[0].get('run')}": k for k, g in enumerate(briefs.analyses(found or []), 1)}


def block(brief: dict, found=None) -> str:
    """The BRIEF block of the Pathfinder's prompt: every part under the name the reply uses for it. A line the brief
    rests on shows its mark, with what was found, once it was checked; an explanation the Pathfinder proposed says so,
    and whether the person accepted it. A figure stands under the number a reply keeps it by. `found`: the passages
    the readings found - the saved analyses the brief builds on stand under the numbers they have there."""
    lines = [f"BRIEF (version {brief.get('version', 1)}):"]
    for key in ("decision", "thinks"):
        lines.append(f"{key}: {brief.get(key) or EMPTY}")
    lines.append("rests_on:" + ("" if brief.get("rests_on") else f" {EMPTY}"))
    lines += [f"- {a['text']}" + (f" [{a['mark']}" + (f" - {a['note']}" if a.get("note") else "") + "]" if a.get("mark") else "")
              for a in brief.get("rests_on", [])]
    for key in ("expects", "would_change"):
        lines.append(f"{key}: {brief.get(key) or EMPTY}")
    lines.append("also_check:" + ("" if brief.get("also_check") else f" {EMPTY}"))
    lines += [f"- {r['text']}" + (f" [proposed by you, {'accepted' if r.get('accepted') else 'not accepted'}]" if r.get("source") == "architect" else "")
              for r in brief.get("also_check", [])]
    lines += [f"fixed.{key}: {brief.get('fixed', {}).get(key) or EMPTY}" for key in briefs.FIXED]
    if brief.get("figures"):
        lines += ["figures:"] + [f"- [{k}] {line}" for k, line in enumerate(briefs.figure_lines(brief), 1)]
    built = briefs.analyses([s for s in brief.get("saved", []) if s.get("accepted")])
    if built or found:
        numbers = _numbers(found)
        lines.append("builds_on:" + ("" if built else f" {EMPTY}"))
        lines += [f"- [{numbers.get(str(g[0].get('thread')) + '/' + str(g[0].get('run')), '-')}] "
                  + " ".join(x for x in (g[0].get("when"), f"\"{g[0].get('question', '')}\"") if x) for g in built]
    return "\n".join(lines)


def _drew(turn: Turn) -> str:
    """What a cell drew, for its line: the figures by their titles where they have one, else how many."""
    titles = [str(f["title"]) for f in turn.figures if isinstance(f, dict) and f.get("title")]
    if titles:
        return " (drew: " + "; ".join(_line(t, 120) for t in titles) + ")"
    return f" (drew {len(turn.figures)} figure{'s' if len(turn.figures) != 1 else ''})" if turn.figures else ""


def _report(run: Run) -> str:
    """An analysis as it was written up: its report, or - where only that is kept - its plain version."""
    return (run.report or run.rewrite or "").strip()


def _agreed(lines: list) -> list:
    """The figures agreed for an analysis, as lines under it: each as the analyst was given it (analyst/brief.py
    figure_lines()), numbered. None where none was agreed."""
    return ["    Figures agreed with the person:"] + [f"    {k}. {line}" for k, line in enumerate(lines, 1)] if lines else []


def earlier(nb: Notebook, run_id: str, full: bool = False) -> str:
    """The analyses the run's question follows, oldest first: each one's question - with the hints a branch was made
    under - and what it found - or what the analyst stopped and asked - and, where it ran under a brief, how the
    result stood against it. A question longer than its bound says that it goes on.

    `full`: for the Pathfinder, who starts a follow-up from them (0395) and may open a part of one (opened()). Each
    question whole; the figures agreed for each; what each has to open; of the last a line to each cell, with what
    it drew, and - in a block of its own, LAST_REPORT - its report as it was written up (fit()): what the person
    has just read. '' when the question follows none."""
    path = nb.path(str(run_id))[:-1]
    if not path:
        return ""
    out = ["EARLIER (the analyses this question follows, oldest first):"]
    for k, run in enumerate(path, 1):
        out += [f"[{k}] Q: {_cut(run.question, briefs.QUESTION_CHARS if full else 600)}", *("    " + line for line in hint_lines(run.hints))]
        asked = next((t.text for t in reversed(run.turns) if t.kind == "ask"), "") if run.status == "asked" else ""
        out.append(f"    The analyst stopped and asked: {_line(asked, 900)}" if asked else f"    Found: {nb.conclusion(run)}")
        seen = run.brief_outcome                       # empty unless the run was under a brief
        verdicts = [f"{name}: {seen[key]}" for key, name in (("expected", "what they expected"), ("would_change", "what would change their mind")) if seen.get(key)]
        if verdicts:
            out.append("    Against its brief - " + "; ".join(verdicts))
        if seen.get("did_not_fit"):
            out.append("    Did not fit: " + "; ".join(_line(x, 300) for x in seen["did_not_fit"][:4]))
        if full:
            last = k == len(path)                          # its report stands whole under LAST_REPORT: there is none to open
            out += _agreed(briefs.figure_lines(run.brief))
            has = [name for name, there in (("its report", _report(run) and not last), ("its conversation", briefs.said(run.framing)), ("its cells:", last and run.cells())) if there]
            out += ["    To open: " + ", ".join(has)] if has else []
            out += [f"    {nb.headline(t)}{_drew(t)}" for t in run.cells()] if last else []
    report = _report(path[-1]) if full else ""
    return "\n".join(out) + (f"\n\n{LAST_REPORT.format(k=len(path))}\n{fit(report)}" if report else "")


def recalled(turn: dict, numbers: dict) -> list:
    """What a reading of the saved analyses found, as lines of the CONVERSATION block: how many runs there are and
    how many the second model read, each analysis under the number a reply builds on it by (`numbers`, by its id) -
    its day, what was asked, its passages and the reader's notes, and under them the figures agreed for it, where
    the reading brought them (0395) - and what was found across them, a count to each way - or why nothing was
    read."""
    if turn.get("failed"):
        return [f"Saved analyses: not read - {turn['failed']}"]
    found, across = turn.get("found", []), turn.get("across")
    lines = [f"Saved analyses ({turn.get('of', 0)} saved, {turn.get('read', 0)} read through):" + ("" if found or across else " nothing in them bears on it.")]
    groups: dict = {}
    for f in found:
        groups.setdefault(f["id"], []).append(f)
    for ident, passages in groups.items():
        quotes = "; ".join((f"in its {q['where']} " if q.get("where") else "") + f"\"{q['quote']}\"" + (f" - {q['note']}" if q.get("note") else "") for q in passages)
        lines.append(f"[{numbers.get(ident, '-')}] {passages[0]['when']} \"{passages[0]['question']}\": {quotes}")
        lines += _agreed((turn.get("figures") or {}).get(ident) or [])
    if across:
        lines.append(f"Across them - {across['topic']}: " + "; ".join(f"{len(g['runs'])} x {g['label']}" for g in across["groups"]))
    return lines


def conversation(turns: list, numbers: Optional[dict] = None) -> str:
    """The CONVERSATION block: who said what - under a message of the Pathfinder's the question as it was written
    then, where the reply worded it, and the choices it offered, which the person may answer by - what each round of
    lookups found, a numbered line to a lookup, what a reading of the saved analyses found, what was opened, what a
    draft of the figures came to, what a reader given what the analyst will be given could not place
    (analyst/cold.py), and - in a conversation kept before its steps were (analyst/steps.py) - where the person went
    to another version of the brief."""
    said = []
    for t in turns:
        if t.get("who") == "check":
            said += ["Lookups:"] + [f"{f['k']}. about \"{f['about']}\" - {f['fact']}" for f in t.get("found", [])]
        elif t.get("who") == "memory":
            said += recalled(t, numbers or {})
        elif t.get("who") == "opened":
            said.append(f"Not opened: {t['missing']}" if t.get("missing") else f"Opened: {t.get('label', '')}")
        elif t.get("who") == "draft":
            said.append(draft.line(t))
        elif t.get("who") == "reader":                         # a read that named nothing says nothing here
            said += ["A reader given what the analyst will be given could not place: " + "; ".join(f'"{m}"' for m in t["missing"])] if t.get("missing") else []
        elif t.get("who") == "version":
            said.append(f"(the person went to version {t.get('v')} of the brief: QUESTION and BRIEF show it)")
        else:
            said.append(f"{'Pathfinder' if t.get('who') == 'architect' else 'Person'}: {t.get('text', '')}")
            if t.get("wording"):
                said.append(f"(the question was written as: {t['wording']})")
            if t.get("choices"):
                said.append("(choices offered: " + " | ".join(t["choices"]) + ")")
    return "CONVERSATION:\n" + ("\n".join(said) if said else "(nothing yet)")


def prompt(question: str, brief: dict, turns: list, data: str = "", before: str = "", saved: int = 0, first: str = "",
           unread: str = "", opened: str = "", found=None) -> str:
    """What the Pathfinder reads for one reply. What does not change from one reply to the next comes first. `saved`:
    how many saved analyses the person has, said where there are any, with why they cannot be read now (`unread`)
    where they cannot. `first`: the question as the person first asked it, said where the wording has changed since.
    `opened`: the parts of earlier analyses in view. `found`: the passages the readings found so far."""
    parts = [f"DATA:\n{data}"] if data else []
    parts += [before] if before else []
    parts += [f"SAVED: {saved}" + (f" (no reading can be made now: {unread})" if unread else "")] if saved else []
    asked = f"\n(first asked as: {first.strip()})" if first.strip() and first.strip() != question.strip() else ""
    parts += [f"QUESTION:\n{question.strip()}{asked}", block(brief, found), conversation(turns, _numbers(found))]
    parts += [opened] if opened else []
    return "\n\n".join(parts + ["Reply with the JSON object."])


def _since(turns: list, who: str) -> int:
    """The turns of one kind since the person last spoke."""
    n = 0
    for t in reversed(turns):
        if t.get("who") == "person":
            break
        n += t.get("who") == who
    return n


def _check(requests: list, brief: dict, made: int, look: Callable) -> dict:
    """A round of lookups, as a turn of the conversation. Each request is made a lookup about a line the brief rests
    on, or refused in words; `look` answers the ones that stand, in one go; what each found is one line, numbered on
    from the `made` lookups before it."""
    lines = [a["text"] for a in brief.get("rests_on", [])]
    asked = []
    for request in requests:
        spec, why = lookup.clean(request)
        about = spec.get("about", "") if spec else _line(request.get("about"), lookup.ABOUT_CHARS) if isinstance(request, dict) else ""
        asked.append((spec, why or ("" if about in lines else NOT_ABOUT), about))
    began = time.time()
    stand = [spec for spec, why, _ in asked if not why]
    answers = iter(look(stand) if stand else ())
    found = []
    for k, (spec, why, about) in enumerate(asked, made + 1):
        fact, result = (f"not looked up - {why}", False) if spec is None else lookup.found(spec, {"refused": why} if why else next(answers, None))
        found.append({"k": k, "about": about, "fact": fact, "ran": result})
    return {"who": "check", "found": found, "secs": round(time.time() - began, 1)}


def _recall(result: dict) -> dict:
    """A reading of the saved analyses, as a turn of the conversation: the passages found - each with its run, its
    day, what was asked, where it stands, the passage and the reader's note - the figures agreed for an analysis
    found, in words, where the host gave them (`figures`, by the analysis' id; 0395), what was found across the
    analyses, how many there are and how many the second model read, what was dropped, why nothing was read where
    it was not, the seconds and the cost."""
    found = [{"id": f["id"], "when": f["when"][:10], "question": f["question"] or f"Synthesis: {f['title']}", "where": f["where"], "quote": f["quote"], "note": f["note"]}
             for f in result.get("found") or []]
    figures = {f["id"]: [str(line) for line in f["figures"]][:briefs.MAX["figures"]] for f in result.get("found") or [] if isinstance(f.get("figures"), list) and f["figures"]}
    cover = result.get("coverage") or {}
    return {"who": "memory", "found": found, **({"figures": figures} if figures else {}), "across": result.get("across"), "of": int(cover.get("runs") or 0), "read": int(cover.get("judged") or 0),
            "dropped": int(result.get("dropped") or 0), "failed": str(result.get("failed") or ""), "secs": round(float(result.get("seconds") or 0.0), 1),
            "cost": round(float(result.get("cost") or 0.0), 4)}


def _read(framing: dict, turns: list, brief: dict, recall: Callable, question: str) -> dict:
    """The framing after a reading of the saved analyses: the passages found are kept beside the brief (`found`) -
    the brief itself does not change: it builds on an analysis when the person chooses it - and the reading is the
    conversation's last turn, read by the next exchange as a round of lookups is."""
    result = recall(question, block(brief, framing.get("found")))
    return {**framing, "found": briefs.gather(framing.get("found"), result.get("found")),
            "turns": turns + [{**_recall(result), "v": briefs.latest(framing).get("version") or len(framing.get("versions") or [])}]}


def _unread(recall: Optional[Callable], turns: list) -> str:
    """Why the saved analyses cannot be read now, in words - '' when they can: once after a message of the person's,
    READINGS times in a brief, and only where the host reads them."""
    if recall is None:
        return NO_READER
    if sum(1 for t in turns if t.get("who") == "memory") >= READINGS:
        return READ_ALL
    return READ_SINCE if _since(turns, "memory") else ""


def fit(text: str, chars: int = OPEN_CHARS) -> str:
    """A text as a prompt carries it: whole, or without its middle where it is longer than `chars`, the cut said. A
    part the Pathfinder opened is read whole up to OPEN_CHARS."""
    if len(text) <= chars:
        return text
    head, tail = text[:chars * 2 // 3].rstrip(), text[-(chars // 3):].lstrip()
    return f"{head}\n... ({len(text) - len(head) - len(tail):,} characters left out here) ...\n{tail}"


def _part(nb: Notebook, run_id: str, what, k, n) -> tuple:
    """(what the person reads it as, its text) of a part of the analyses the run's question follows - the report of
    the k-th, the conversation that one was framed in, or the cell numbered n along them; without k, of the last -
    or ('', why there is no such part)."""
    path = nb.path(str(run_id))[:-1]
    if not path:
        return "", "the question follows no analysis"
    if what == "cell":
        cell = nb.cell(str(run_id), n) if n is not None else None
        if cell is None:
            numbers = [t.cell_no for t in nb.path_cells(str(run_id))]
            return "", ("a cell is opened by its number" if n is None else f"there is no cell {n}") + (f": the cells are {numbers[0]} to {numbers[-1]}" if numbers else "")
        out = f"ERROR:\n{cell.error.strip()}" if cell.error else f"OUTPUT:\n{cell.stdout.strip() or '(no output)'}"
        return f"cell {n}", f"```python\n{cell.code.rstrip()}\n```\n{out}" + (f"\n{_drew(cell).strip()}" if cell.figures else "")
    if what not in ("report", "conversation"):
        return "", "what can be opened is a report, a conversation or a cell"
    k = len(path) if k is None else k
    if not 1 <= k <= len(path):
        return "", f"there is no analysis {k}: EARLIER lists {len(path)}"
    run, of = path[k - 1], "" if k == len(path) else f" of analysis {k}"
    text = _report(run) if what == "report" else briefs.said(run.framing, run.question)
    return (f"the {what}{of}", text) if text else ("", f"analysis {k} has no {what}")


def _opened(nb: Notebook, run_id: str, request: dict) -> dict:
    """What a reply asked to open, as a turn of the conversation: the part it names, what the person reads it as and
    how long it is - or why there is no such part. Its text is not kept: opened() writes it again from the record."""
    what, k, n = request.get("what"), _whole(request.get("run")), _whole(request.get("n"))
    label, text = _part(nb, run_id, what, k, n)
    if not label:
        return {"who": "opened", "missing": text}
    return {"who": "opened", "what": what, **({"n": n} if what == "cell" else {} if k is None else {"run": k}), "label": label, "chars": len(fit(text))}


def opened(nb: Notebook, run_id: str, turns: list) -> str:
    """The OPENED block: the parts of earlier analyses opened since the person last spoke, each whole, as the record
    holds it. '' when none was: a part is in view until the person speaks again, and no longer."""
    views = []
    for t in reversed(turns):
        if t.get("who") == "person":
            break
        if t.get("who") == "opened" and not t.get("missing"):
            label, text = _part(nb, run_id, t.get("what"), t.get("run"), t.get("n"))
            views.insert(0, f"--- {label} ---\n{fit(text)}" if label else f"--- {t.get('label', '')} ---\n(no longer on record)")
    return "OPENED (in view until the person next speaks):\n" + "\n\n".join(views) if views else ""


def _grounded(proposal, data: str) -> bool:
    """Whether an explanation the Pathfinder proposes names a column the data's description has: one the data cannot
    tell apart from the person's view is not proposed."""
    column = _line(proposal.get("column"), lookup.NAME_CHARS) if isinstance(proposal, dict) else ""
    return bool(column) and bool(re.search(r"(?<!\w)" + re.escape(column) + r"(?!\w)", data or ""))


def ask(llm: Callable, system: str, user: str, read: Callable, effort: tuple = EFFORT, again: str = AGAIN, unread: str = UNREAD) -> tuple:
    """One reply of the model's, as `read` takes it in, asked at `effort`. A reply that cannot be read is asked for
    once more, with `again`. Returns what was read, the calls made and what they cost; raises Failed - with `unread`
    where the second reply cannot be read either. The two texts are the Pathfinder's, for a reply that is a JSON
    object, unless the caller gives its own."""
    problem, calls, cost = "", 0, 0.0
    for attempt in range(2):
        reply, usage = llm(system, user if not attempt else user + "\n\n" + again.format(problem=problem), effort=effort)
        usage = usage or {}
        calls, cost = calls + 1, cost + float(usage.get("cost") or 0.0)
        if usage.get("declined"):
            raise Failed(DECLINED.format(category=usage["declined"]), calls, cost)
        try:
            return read(reply), calls, cost
        except Unreadable as exc:
            problem = CUT if usage.get("truncated") else str(exc)
    raise Failed(unread.format(problem=problem), calls, cost)


def exchange(llm: Callable, nb: Notebook, run: Run, text: Optional[str] = None, data: str = "", look: Optional[Callable] = None,
             recall: Optional[Callable] = None, saved: int = 0, step: Optional[int] = None) -> dict:
    """One exchange in a framing run: the person's message - none on the Pathfinder's first turn, nor when it goes on
    after a round of lookups, a reading or a part opened - and its reply. A reply that cannot be read is asked for
    once more. Returns the framing as it then stands: the brief as one more version when the reply changed a part,
    marked a line, built on a saved analysis or described a figure (the Pathfinder's, made from the question, from an
    answer, or from a check against the data), the conversation with both messages, the calls counted. Where the
    reply asks for lookups, `look` answers them - clean lookups in, an answer to each out - and the round is the
    conversation's last turn: the next exchange, with no message, reads it. What the reply proposes enters the
    brief only where it names a column of the data, and a brief takes two proposals in all.

    `step`: the step of the conversation on the person's screen (analyst/steps.py). Where it is not the one in
    use, it is from now: the exchange goes on from it - the Pathfinder reads the way to it, and nothing that was
    said on another - and what the exchange adds is a step that follows it. The steps after it stay, set aside,
    and the next version is counted on from the last.

    The question is never written from the reply's brief. A wording the reply gives is the question from this
    reply on - one more change of the version - and the host makes it the run's; the message that worded it keeps
    the wording.

    The saved analyses are read by `recall(question, the brief as the Pathfinder reads it)`, which gives the reader's
    result, where the reply asks for it: once after a message of the person's, READINGS times in a brief. `saved` is
    how many there are: the Pathfinder is told, so that it asks only where there are some. What the readings found
    stays with the framing (`found`), the analyses numbered in the order they were found; `build` in a reply - the
    person chose - names by number every analysis the brief builds on from then.

    `figures` in a reply is every figure of the brief as it is to stand - one that stays by its number in the
    brief the reply read, another in full: one more change of the version. The draft of them is the host's to have
    drawn, after the exchange (analyst/draft.py). A brief holds MAX["figures"] (analyst/brief.py beyond()).

    A part of an analysis the question follows that the reply asks to open is a turn too, OPENS after one message
    of the person's; the next exchange reads the part itself. Where a reply asks for a reading, a part or lookups
    that cannot be had now - or gives more figures than a brief holds (0395) -, it is told so and asked once more,
    in this exchange: what it then says is kept, and what it still asks for is not done.
    Raises Failed; nothing is kept of an exchange that fails."""
    framing = {**(run.framing or {}), "saved": int(saved or 0)}
    framing = steps.go(framing, step) if step is not None else framing
    turns = list(framing.get("turns") or [])
    if sum(1 for t in turns if t.get("who") == "architect") >= TURNS_MAX:
        raise Failed(SPENT)
    first = not turns and not text
    brief = briefs.latest(framing) or {"question": run.question}
    said = text.strip()[:briefs.QUESTION_CHARS] if isinstance(text, str) else ""
    if said:
        turns.append({"who": "person", "text": said})
    question = brief.get("question") or run.question          # as it stands: the person's own, or the Pathfinder's wording of it
    unread = _unread(recall, turns)
    spent = {"open": _since(turns, "opened") >= OPENS, "lookups": _since(turns, "check") >= ROUNDS}
    found = framing.get("found") or []
    as_asked = ((framing.get("versions") or [{}])[0].get("brief") or {}).get("question") or ""
    user = prompt(question, brief, turns, data, earlier(nb, run.id, full=True), saved, as_asked, unread, opened(nb, run.id, turns), found)
    got, calls, cost = ask(llm, SYSTEM, user, parse)
    cannot = ([f"a reading of the saved analyses - {unread}"] if got["recall"] and unread else []) \
        + ([OPENED_ALL] if got["open"] and spent["open"] else []) + ([LOOKED_ALL] if got["lookups"] and spent["lookups"] else []) \
        + ([FIGURES_ALL] if briefs.beyond(brief, got["figures"]) else [])
    if cannot:                                                 # told at once, so that no message says a thing is under way that is not
        try:
            got, more, paid = ask(llm, SYSTEM, user + "\n\n" + NOT_DONE.format(what="; ".join(cannot)), parse)
        except Failed as exc:
            raise Failed(str(exc), calls + exc.calls, cost + exc.cost) from exc
        calls, cost = calls + more, cost + paid
    facts = {f["k"]: (f["about"], f["fact"], f["ran"]) for t in turns if t.get("who") == "check" for f in t.get("found", [])}
    made_before = int(framing.get("proposed") or 0)
    proposals = [p for p in got["propose"] if _grounded(p, data)][:max(0, PROPOSALS - made_before)]
    parts = {**{k: v for k, v in got["brief"].items() if k != "question"}, "propose": proposals}
    if got["wording"]:
        parts["question"] = got["wording"]                     # written at once: the person sees the question change, and can change it or go back
    written, changed = briefs.write(brief, parts)
    proposed = sum(1 for c in changed if c.startswith("also_check.") and written["also_check"][int(c.split(".")[1])].get("source") == "architect")
    if proposed:
        framing["proposed"] = made_before + proposed
    written, marked = briefs.mark(written, got["marks"], facts)
    written, built = briefs.build_on(written, found, got["build"]) if got["build"] is not None else (written, [])
    written, drawn = briefs.sketch(written, got["figures"]) if got["figures"] is not None else (written, [])
    if changed or marked or built or drawn:
        framing = briefs.version(framing, written, by="architect", changed=changed + [c for c in marked + built + drawn if c not in changed],
                                 why="check" if marked else "question" if first else "answer")
    made = int(framing.get("calls") or 0) + calls
    turns.append({"who": "architect", "text": got["say"], **({"choices": got["choices"]} if got["choices"] else {}),
                  **({"wording": written["question"]} if "question" in changed else {}),
                  "v": briefs.latest(framing).get("version") or len(framing.get("versions") or []), "cost": round(cost, 4), "call": made})
    if look and got["lookups"] and not spent["lookups"]:
        turns.append(_check(got["lookups"], written, len(facts), look))
    if got["open"] and not spent["open"]:
        turns.append(_opened(nb, run.id, got["open"]))
    framing = {**framing, "turns": turns, "calls": made}
    if got["recall"] and not unread:
        framing = _read(framing, turns, written, recall, written.get("question") or question)
    return steps.take(framing)
