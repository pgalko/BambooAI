"""The synthesis of a thread: what an exploration of many chains found, as one document the person keeps
(docs/SYNTHESIS_DESIGN.md).

A thread grows as the person asks: chains that establish something, chains that check or explain it, first tries.
The synthesis is made in three steps, and nothing in it is computed or drawn again:

  Pick     every chain of the thread is Key, Supporting or Left out, and of a chain each of its numbers - the
           RESULT records its cells kept - is in or out. One model call suggests these marks and says why
           (suggest()); the person changes any. A chain's plots go where the chain goes (0399, follow()): a key
           chain's into its sections, a supporting chain's into the appendix, and a chain left out has none.
  Outline  one call proposes the document's title and sections, and the chains and plots each section uses
           (plan()); a key plot it has in no section stands in the first that holds its chain. The person
           renames, reorders, moves and removes before anything is written - a single plot is placed otherwise
           here, or left out. An outline holds no numbers (0394): a section's are those kept of its chains.
  Write    the document is one account of the exploration, from its first question to where it ended (0400). Each
           section is written as its next part - from its own material, the sections written so far and what the
           later ones will cover -, then the opening and the limitations, a closing passage, from the sections
           (write()). Every number in the text is one of the numbers kept: a text with another is written once more,
           told which; a number that stays is marked on the page (the document's `flags`).

A passage of the document can be asked about (answer(), 0387): one call answers in a few plain sentences, from the
document, the numbers it keeps and the chains it is written from. The exchange is kept with the synthesis, at its
passage, and goes with the document when another is written in its place. It is an explanation's engine that takes
the page's request, keeps the conversation and reads the answer (analyst/explain.py).

The document's texts can be changed by hand (edited(), 0389): its title, a section's heading, the opening, a
section's text, the limitations. No call is made. A text changed is kept as a written one is, and its numbers are held
to the numbers kept all the same: one that is none of them is marked on the page (flagged()). The document says when
it was edited; written again, it is another, and the edits go with the one before.

The person can say what the document is to make of all this - what to lead with, what to stress or play down, what
to give in detail (instructed(), 0386). Their instructions are the last part of the prompt of every call of the
writing, and of the outline's when it is made under them. They shape the text and add nothing to it: a number
written is held to the numbers kept all the same.

A chain is read from its record (material()): the chain it followed, its question, what it found - the report's
title -, the report's first part, how its result was established, its limitations and next steps, how it ended, its
numbers and the captions of its plots. The plots themselves
are the page's - a chain's figures are what its replay drew - and the page sends those the document shows when it is
written; they are kept with it (SynthesisStore). A thread has one synthesis, kept until another is written in its
place.

Ids: a chain is its run's id; a number or a plot is that id and its place, '<run>:<k>' - the run's k-th RESULT
record, its k-th plot: a number and a plot can have the same id, and are never kept together. The model reads them by
the chain's number on the page, '4.2', and its reply is read back to the ids.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import threading
import time
from typing import Callable, Dict, List, Optional

from analyst import architect, explain
from analyst.notebook import Notebook, Run
from analyst.report import numbers_missing
from analyst.routines import corrected_by, parse_result_line


def _prompts() -> Dict[str, str]:
    """The instructions of the calls, by name. The part `account` is no call's: it says what the document is, once,
    and stands in every call that names it - {ACCOUNT} -: the outline's, the section's, the closing's (0400)."""
    with open(os.path.join(os.path.dirname(__file__), "synthesis.md"), encoding="utf-8") as fh:
        parts = re.split(r"^=== (\w+) ===\n", fh.read(), flags=re.M)
    texts = {parts[i]: parts[i + 1].strip() for i in range(1, len(parts), 2)}
    account = texts.pop("account")
    return {name: text.replace("{ACCOUNT}", account) for name, text in texts.items()}


PROMPTS = _prompts()             # the instructions of the five calls: suggest, outline, section, closing, ask
MARKS = ("key", "supporting", "out")
ENDED = ("answered", "stopped", "failed", "asked")      # a chain that ended; a brief not yet run, or a chain running, is none of the synthesis
EFFORT = ("low", "medium")       # judgement and prose over a given record, not long thought: the seat's effort is lowered to this
SHORT_CHARS = 900                # of a report's first part, as the prompts carry it
LIMITS_CHARS = 1500              # of a report's limitations and next steps
METHOD_CHARS = 900               # of a report's part on how its result was established
WHY_CHARS = 160                  # a reason a suggestion gives, at most
SECTIONS = 8                     # sections of an outline, at most
TITLE_CHARS, HEADING_CHARS, PURPOSE_CHARS = 200, 140, 400
TEXT_CHARS = 12_000              # a section's text, or the opening, as it is kept
INSTRUCTIONS_CHARS = 1_000       # the person's instructions for the document, at most (0386)
POINTS, POINT_CHARS = 8, 1_500   # the limitations, at most: their paragraphs - points, in a document written before 0400
FIGURES_CHARS = 40_000_000       # the plots the page sends with the writing, all of them, at most
AGAIN = "Your last reply could not be read: {problem}. Reply with the JSON object and nothing else."
AGAIN_TEXT = "Your last reply could not be read: {problem}. Reply as asked, and with nothing else."
UNREAD = "The {what} could not be made: the model's reply could not be read ({problem})."
UNKEPT = ("Your text has numbers that are not among NUMBERS: {numbers}. Write it again: a number you write is one of "
          "NUMBERS, as written there; where a point needs another, make it in words.")
NO_CHAINS = "No chain of this thread has ended: there is nothing to put together yet."
NOTHING_KEPT = "No chain is marked Key or Supporting: mark one, then go on."
NO_SECTION = "The outline has no section: add one, or make the outline again."
NOT_WRITTEN = "This thread has no synthesis written: there is nothing to {do}."
ASKED_OUT = f"This synthesis was asked about {explain.EXCHANGES} times, and that is the most."
LIMITS_HEAD = "Limitations and open questions"      # the document's last part, as the page heads it (synthesis.js)
EDITED = ("title", "opening", "heading", "section", "limitations")      # the texts of the document a person can change by hand (0389)
CHANGED = "The synthesis has changed since this page read it. Close it and open it again."
NO_TEXT = "The synthesis has no such text to edit."
LEFT_EMPTY = "A text of the synthesis cannot be left empty."
_BULLET_RE = re.compile(r"^\s*[-*•]\s+")           # the mark before a point, as a list writes one
_TAGS_RE = re.compile(r"^(?:\((?:test|corrects)[^)]*\)\s*)+")      # a RESULT line's own tags: whose test it is, what it corrects
_CITE_RE = re.compile(r"\[chains?\s+[^\]]*\]|\(?\b(?:Figures?|Fig\.)\s+A?\d+(?:\s*(?:,|and|&)\s*A?\d+)*\)?", re.I)
_ID_RE = re.compile(r"[A-Za-z0-9_-]{1,40}")
_CELLS_RE = re.compile(r"\s*[\[(]cells?\s+[^\])]*[\])]", re.I)      # a report's citation of its own cells: none of a synthesis' matter


# ------------------------------------------------------------------ a chain, as the synthesis reads it
def _cut(text: str, chars: int) -> str:
    t = " ".join((text or "").split())
    return t if len(t) <= chars else t[:chars].rsplit(" ", 1)[0] + " ..."


def _said(value, chars: int) -> str:
    """What a reply says in a field, on one line and cut; a field that holds no text says nothing."""
    return _cut(value, chars) if isinstance(value, str) else ""


def instructed(value) -> str:
    """The person's instructions for the document (0386), as the calls carry them and the record keeps them: their
    text as typed, without the space around it, INSTRUCTIONS_CHARS at most. What holds no text says nothing."""
    return value.strip()[:INSTRUCTIONS_CHARS].rstrip() if isinstance(value, str) else ""


def _instructions(said: str) -> str:
    """The part of a prompt that carries them, its last: none where the person gave none."""
    return f"\n\nINSTRUCTIONS:\n{said}" if said else ""


def _body(run: Run) -> str:
    """The report itself: without the lines the session adds under it (Run.report_end)."""
    return (run.report[:run.report_end] if run.report_end else run.report) or ""


def _parts(text: str) -> list:
    """A report's parts: (heading, body) for each heading of level one to three; what stands before the first heading
    is a part without one."""
    out, head, lines = [], "", []
    for line in text.splitlines():
        m = re.match(r"^#{1,3}\s+(.*)$", line)
        if m:
            out.append((head, "\n".join(lines).strip()))
            head, lines = m.group(1).strip(), []
        else:
            lines.append(line)
    out.append((head, "\n".join(lines).strip()))
    return [(h, b) for h, b in out if h or b]


def _figures_part(heading: str) -> bool:
    return bool(re.fullmatch(r"figures?", heading.strip(), re.I))


def short(run: Run) -> str:
    """A report's first part: the paragraph under its title - what was found and what it means, in plain words."""
    return next((b for h, b in _parts(_body(run)) if b and not _figures_part(h)), "")


def limits(run: Run) -> str:
    """A report's limitations and next steps, its parts of those names, as one text."""
    return "\n\n".join(b for h, b in _parts(_body(run)) if b and re.search(r"limit|next step|open question|caveat|uncertain", h, re.I))


def method(run: Run) -> str:
    """How a report says its result was established: its parts of that name, as one text, without the report's
    citations of its own cells - [cell 3], (cells 1, 2)."""
    return _CELLS_RE.sub("", "\n\n".join(b for h, b in _parts(_body(run)) if b and re.search(r"establish|method|approach|procedure|what was done|how (?:it|this|that) was", h, re.I)))


def captions(run: Run) -> List[str]:
    """The captions of a chain's plots, in the order its figures step drew them: its report's Figures part."""
    for h, b in _parts(_body(run)):
        if _figures_part(h):
            return [m.group(1).strip() for m in re.finditer(r"^\s*-\s*\[fig\s*\d+\]\s*(.+)$", b, re.M)]
    return []


def numbers(run: Run, n: int) -> List[dict]:
    """The numbers of a chain the synthesis offers: the RESULT records of its cells, less those a later cell corrected
    and those whose numbers were typed into the call - each with its id, its id for the model, its line without the
    tags the kernel put before it, and its parts."""
    rows = [(t.cell_no, r) for t in run.cells() for r in (t.results or [])]
    corrected = corrected_by((c, r["text"], r.get("corrects")) for c, r in rows)
    out = []
    for i, (_, r) in enumerate(rows):
        if r.get("typed") or i in corrected:
            continue
        p = parse_result_line(r["text"]) or {}
        text = _TAGS_RE.sub("", r["text"])
        out.append({"id": f"{run.id}:{i + 1}", "at": f"{n}.{i + 1}", "text": text, "what": p.get("what") or text,
                    "value": p.get("estimate") or "", "low": p.get("low"), "high": p.get("high"), "interval": p.get("interval") or "",
                    "unit": p.get("unit") or ""})
    return out


def listed(value) -> List[dict]:
    """The chains as the page lists them, checked: [{n: the chain's number on the map, id: the run its box stands for,
    plots: how many plots the page holds of it}]; what is not such an entry is left out."""
    out = []
    for x in value if isinstance(value, list) else []:
        if not isinstance(x, dict):
            continue
        n, rid, plots = x.get("n"), str(x.get("id") or ""), x.get("plots", 0)
        if isinstance(n, bool) or not isinstance(n, int) or n < 1 or not _ID_RE.fullmatch(rid):
            continue
        out.append({"n": n, "id": rid, "plots": plots if isinstance(plots, int) and not isinstance(plots, bool) and 0 <= plots <= 50 else 0})
    return out


def material(nb: Notebook, chains: List[dict]) -> List[dict]:
    """The thread's chains as the synthesis reads them, in the page's order (`chains`: listed()). A run not on record,
    or one that has not ended, is left out. A chain's plots are as many as its report names or the page holds, the
    larger; one its report names none for has no caption. `after`: the number of the chain it followed, where that is
    one of the chains listed (0400)."""
    out, n_of = [], {item["id"]: item["n"] for item in chains}
    for item in chains:
        run = nb.runs.get(item["id"])
        if run is None or run.status not in ENDED:
            continue
        n, caps = item["n"], captions(run)
        out.append({"n": n, "id": run.id, "after": n_of.get(run.parent), "question": " ".join(run.question.split()), "found": run.title or "", "status": run.status,
                    "replay": run.replay_status, "short": _cut(short(run), SHORT_CHARS), "method": _cut(method(run), METHOD_CHARS), "limits": _cut(limits(run), LIMITS_CHARS),
                    "numbers": numbers(run, n),
                    "plots": [{"id": f"{run.id}:{k}", "at": f"{n}.{k}", "caption": caps[k - 1] if k <= len(caps) else ""}
                              for k in range(1, max(len(caps), item["plots"]) + 1)]})
    return out


# ------------------------------------------------------------------ the person's marks
def clean(picks, chains: List[dict]) -> dict:
    """The marks as the page sends them, held to the chains: {chains: {run: mark}, numbers: [ids], plots: {id: mark},
    off: [runs]} - `off`, the chains on the lines of the thread the person took out whole. A mark that is none of
    MARKS, or an id that is no chain's, is dropped."""
    p = picks if isinstance(picks, dict) else {}
    runs = {c["id"] for c in chains}
    nums = {x["id"] for c in chains for x in c["numbers"]}
    plots = {x["id"] for c in chains for x in c["plots"]}
    dict_of = lambda v: v if isinstance(v, dict) else {}                                     # noqa: E731
    list_of = lambda v: [str(x) for x in v] if isinstance(v, list) else []                   # noqa: E731
    return {"chains": {str(k): v for k, v in dict_of(p.get("chains")).items() if str(k) in runs and v in MARKS},
            "numbers": [x for x in dict.fromkeys(list_of(p.get("numbers"))) if x in nums],
            "plots": {str(k): v for k, v in dict_of(p.get("plots")).items() if str(k) in plots and v in MARKS},
            "off": [x for x in dict.fromkeys(list_of(p.get("off"))) if x in runs]}


def kept(picks: dict, chains: List[dict]) -> Dict[str, str]:
    """run -> its mark, for the chains that go in: Key or Supporting, and not on a line taken out."""
    off = set(picks["off"])
    return {c["id"]: picks["chains"][c["id"]] for c in chains if picks["chains"].get(c["id"]) in ("key", "supporting") and c["id"] not in off}


def follow(marks: Dict[str, str], chains: List[dict]) -> Dict[str, str]:
    """plot -> its mark, as its chain's (0399): the plots of a key chain are key - they stand in its sections -, those
    of a supporting chain supporting - the appendix's -, and a chain left out has none. `marks`: run -> its mark.
    The person places a single plot otherwise in the outline alone; the page marks a chain's plots the same way
    when its mark is changed (synthesis.js, setMark)."""
    return {x["id"]: marks[c["id"]] for c in chains for x in c["plots"] if marks.get(c["id"]) in ("key", "supporting")}


def fingerprint(picks: dict) -> str:
    """The marks an outline is made from, in a few characters: the chains and the plots. An outline is made again
    only where they changed since it was made. The numbers are none of its matter (0394): one ticked or unticked
    leaves it as it stands."""
    return hashlib.sha1(json.dumps({k: picks[k] for k in ("chains", "plots", "off")}, sort_keys=True).encode("utf-8")).hexdigest()[:12]


# ------------------------------------------------------------------ what the model reads
def _ended(c: dict) -> str:
    if c["status"] == "answered":
        return {"reproduced": "answered; the replay reproduced its numbers", "differed": "answered; the replay gave other numbers than its report",
                "failed": "answered; the replay could not be run"}.get(c["replay"], "answered")
    return {"stopped": "stopped before its report", "failed": "failed", "asked": "ended on a question to the person"}[c["status"]]


def _head(c: dict, role: str = "") -> List[str]:
    """A chain as every call reads it: its number, the chain it followed - where it followed one (0400) -, its
    question, what it found and its report's first part."""
    return [f"=== chain {c['n']}{f' ({role})' if role else ''} ===", *([f"FOLLOWS: chain {c['after']}"] if c["after"] else []), f"QUESTION: {c['question']}",
            f"FOUND: {c['found'] or '(no title)'}", f"IN SHORT: {c['short'] or '(no report)'}"]


def _block(c: dict, ids: str, role: str = "", nums: Optional[list] = None, plots: Optional[list] = None, ended: bool = True) -> str:
    """A chain as the marks and the outline are made from: _head, how it ended, and its numbers and plots. `ids`:
    which of the two the call names in its reply, and so reads by id - the suggestion the numbers (a chain's plots
    go with the chain, 0399), the outline the plots (it names no number, 0394)."""
    nums = c["numbers"] if nums is None else nums
    plots = c["plots"] if plots is None else plots
    line = lambda kind, x, text: f"- {x['at']}: {text}" if kind == ids else f"- {text}"          # noqa: E731
    lines = _head(c, role) + ([f"ENDED: {_ended(c)}"] if ended else [])
    lines += ["NUMBERS:"] + ([line("numbers", x, x["text"]) for x in nums] or ["(none)"])
    lines += ["PLOTS:"] + ([line("plots", x, x["caption"] or "(no caption)") for x in plots] or ["(none)"])
    return "\n".join(lines)


def _int(value) -> Optional[int]:
    try:
        return int(str(value).strip())
    except ValueError:
        return None


def _ask(llm: Callable, name: str, user: str, read: Callable, what: str) -> tuple:
    """architect.ask for one of the synthesis's calls: its instructions, its reader, its own words when it fails."""
    return architect.ask(llm, PROMPTS[name], user, read, EFFORT, AGAIN, UNREAD.replace("{what}", what))


def suggest(llm: Callable, chains: List[dict], question: str) -> dict:
    """Every chain marked and why, and of each its numbers in or out - one call (suggest in synthesis.md). A chain
    the reply does not mark is left out; a number it does not name is out. The call marks no plot: each is marked
    as its chain (follow()). Returns {"picks", "why", "cost"}; raises architect.Failed with the reason."""
    if not chains:
        raise architect.Failed(NO_CHAINS)
    user = f"QUESTION:\n{question}\n\nCHAINS:\n\n" + "\n\n".join(_block(c, "numbers") for c in chains)

    def read(reply):
        obj = architect.reply_object(reply)
        if not isinstance(obj.get("chains"), dict) or not obj["chains"]:
            raise architect.Unreadable("it marks no chain")
        return obj
    obj, _, cost = _ask(llm, "suggest", user, read, "suggestion")
    by_n = {c["n"]: c for c in chains}
    marks, why = {}, {}
    for k, v in obj["chains"].items():
        c = by_n.get(_int(k))
        if c is None:
            continue
        mark = v.get("mark") if isinstance(v, dict) else v
        if mark in MARKS:
            marks[c["id"]] = mark
        if isinstance(v, dict) and _said(v.get("why"), WHY_CHARS):
            why[c["id"]] = _said(v["why"], WHY_CHARS)
    at_num = {x["at"]: x["id"] for c in chains for x in c["numbers"]}
    nums = obj.get("numbers") if isinstance(obj.get("numbers"), list) else []
    marked = {c["id"]: marks.get(c["id"], "out") for c in chains}
    picks = {"chains": marked, "numbers": list(dict.fromkeys(at_num[str(a)] for a in nums if str(a) in at_num)), "plots": follow(marked, chains), "off": []}
    return {"picks": picks, "why": why, "cost": round(cost, 4)}


def _outline(obj: dict, chains: List[dict], picks: dict, by_model: bool) -> dict:
    """An outline held to the marks: its title and sections, each with a heading, a purpose, and the chains and key
    plots it uses - only what goes in; a plot in one section at most, and a supporting plot in none: it is the
    appendix's -, a section without a chain dropped, SECTIONS at most; and `appendix`, the plots kept that stand in
    no section in the order the person gave them - a model plans no appendix. It holds no numbers (0394): a
    section's are those kept of its chains (write()), so one that an outline made before names is let go. `by_model`:
    the items are named as the model reads them (4, '4.2'), else by their ids; and a key plot the model's plan has
    in no section stands in the first that holds its chain (0399) - the plots of a key chain are all in the text,
    until the person places one otherwise."""
    use = kept(picks, chains)
    if by_model:
        chain_of = {c["n"]: c["id"] for c in chains}
        plot_of = {x["at"]: x["id"] for c in chains for x in c["plots"]}
        chain_ref, plot_ref = (lambda v: chain_of.get(_int(v))), (lambda v: plot_of.get(str(v)))
    else:
        chain_ref = plot_ref = (lambda v: str(v))
    owner = {x["id"]: c["id"] for c in chains for x in c["plots"]}
    marks = {i: m for i, m in picks["plots"].items() if m in ("key", "supporting") and owner.get(i) in use}
    items = lambda src, key: src.get(key) if isinstance(src.get(key), list) else []          # noqa: E731
    seen, sections = set(), []
    for s in items(obj, "sections"):
        if not isinstance(s, dict):
            continue
        runs = list(dict.fromkeys(r for r in map(chain_ref, items(s, "chains")) if r in use))
        plots = [i for i in dict.fromkeys(map(plot_ref, items(s, "plots"))) if marks.get(i) == "key" and i not in seen]
        if not runs:
            continue
        seen |= set(plots)
        sections.append({"heading": _said(s.get("heading"), HEADING_CHARS) or "Untitled", "purpose": _said(s.get("purpose"), PURPOSE_CHARS),
                         "chains": runs, "plots": plots})
    sections = sections[:SECTIONS]
    if by_model:
        placed = {i for s in sections for i in s["plots"]}
        for i in (x["id"] for c in chains for x in c["plots"] if marks.get(x["id"]) == "key" and x["id"] not in placed):
            home = next((s for s in sections if owner[i] in s["chains"]), None)
            if home is not None:
                home["plots"].append(i)
    appendix = [] if by_model else [i for i in dict.fromkeys(map(plot_ref, items(obj, "appendix"))) if i in marks and i not in seen]
    return {"title": _said(obj.get("title"), TITLE_CHARS), "sections": sections, "appendix": appendix}


def held(outline, chains: List[dict], picks: dict) -> dict:
    """An outline the person changed, as the page sends it, held to the marks (_outline)."""
    return _outline(outline if isinstance(outline, dict) else {}, chains, picks, False)


def plan(llm: Callable, chains: List[dict], picks: dict, question: str, instructions: str = "") -> dict:
    """The document's title and sections, and the chains and plots each uses - one call (outline in synthesis.md),
    told the person's instructions for the document where they gave any. It reads a chain's numbers and names none
    (0394). Returns {"outline", "cost"}; raises architect.Failed with the reason."""
    use = kept(picks, chains)
    if not use:
        raise architect.Failed(NOTHING_KEPT)
    plots_in = {i for i, m in picks["plots"].items() if m in ("key", "supporting")}
    blocks = [_block(c, "plots", role=use[c["id"]], nums=[x for x in c["numbers"] if x["id"] in picks["numbers"]],
                     plots=[dict(x, caption=f"{x['caption'] or '(no caption)'} [{picks['plots'][x['id']]}]") for x in c["plots"] if x["id"] in plots_in], ended=False)
              for c in chains if c["id"] in use]
    user = f"QUESTION:\n{question}\n\nCHAINS:\n\n" + "\n\n".join(blocks) + _instructions(instructions)

    def read(reply):
        obj = architect.reply_object(reply)
        out = _outline(obj, chains, picks, True)
        if not out["sections"]:
            raise architect.Unreadable("it has no section that names a chain chosen")
        return out
    outline, _, cost = _ask(llm, "outline", user, read, "outline")
    return {"outline": outline, "cost": round(cost, 4)}


# ------------------------------------------------------------------ the writing
def unkept(text: str, allowed: List[str]) -> List[str]:
    """The numbers of a text that are none of the numbers kept (report.numbers_missing), its chain and figure
    references aside."""
    return numbers_missing(_CITE_RE.sub(" ", text or ""), allowed)


def _section_text(reply: str) -> str:
    """A section as the model wrote it: without a heading it put over it, cut at TEXT_CHARS. Raises Unreadable when
    nothing is left."""
    lines = (reply or "").strip().splitlines()
    while lines and (not lines[0].strip() or re.match(r"^#{1,6}\s", lines[0])):
        lines.pop(0)
    text = "\n".join(lines).strip()
    if not text:
        raise architect.Unreadable("it is empty")
    return text[:TEXT_CHARS]


def _closing(reply: str) -> dict:
    """The opening and the limitations as the model wrote them - the limitations a passage (0400), kept a paragraph
    to an item, each on one line; where a reply lists points all the same, a point to an item. Raises Unreadable
    where either part is missing."""
    m = re.search(r"OPENING:\s*(.*?)\s*LIMITATIONS:\s*(.*)$", (reply or "").strip(), re.S | re.I)
    if not m:
        raise architect.Unreadable("it has no OPENING: and LIMITATIONS: parts")
    opening, items = m.group(1).strip(), []
    for block in re.split(r"\n\s*\n", m.group(2)):
        lines = [ln for ln in block.splitlines() if ln.strip()]
        items += [_BULLET_RE.sub("", ln) for ln in lines] if all(_BULLET_RE.match(ln) for ln in lines) else [" ".join(lines)]
    items = [p for p in (" ".join(x.split()) for x in items) if p]
    if not opening or not items:
        raise architect.Unreadable("its opening or its limitations are empty")
    return {"opening": opening[:TEXT_CHARS], "limitations": [p[:POINT_CHARS] for p in items[:POINTS]]}


def _written(llm: Callable, name: str, user: str, read: Callable, said: Callable, allowed: List[str], what: str) -> tuple:
    """A text of the document: written, and its numbers held to the numbers kept - a reply with another is asked for
    once more, told which; so is one that cannot be read. Returns (what `read` made of the reply, the cost) - a number
    still not kept stays in the text, and is marked (flagged()); raises architect.Failed with the reason."""
    note, cost, out = "", 0.0, None
    for attempt in range(2):
        reply, usage = llm(PROMPTS[name], user + ("\n\n" + note if note else ""), effort=EFFORT)
        usage = usage or {}
        cost += float(usage.get("cost") or 0.0)
        if usage.get("declined"):
            raise architect.Failed(architect.DECLINED.format(category=usage["declined"]), attempt + 1, cost)
        try:
            out = read(reply)
        except architect.Unreadable as exc:
            if out is None and attempt:
                raise architect.Failed(UNREAD.format(what=what, problem=architect.CUT if usage.get("truncated") else exc), attempt + 1, cost)
            note = AGAIN_TEXT.format(problem=exc)
            continue
        missing = unkept(said(out), allowed)
        if not missing:
            break
        note = UNKEPT.format(numbers=", ".join(missing[:12]))
    return out, cost


def _allowed(doc: dict) -> List[str]:
    """What a number of the document's texts may be one of: the numbers kept, as written, and what the captions of its
    plots say."""
    return [doc["facts"][i]["text"] for i in doc["numbers"]] + [p["caption"] for p in doc["plots"].values()]


def flagged(doc: dict) -> dict:
    """The numbers of the document's texts that are none of the numbers kept (unkept()), by text: a section's under its
    place, the opening's and the limitations' under "closing". The page marks them - in a text as it was written, and
    in one changed by hand."""
    allowed = _allowed(doc)
    texts = {str(k): s["text"] for k, s in enumerate(doc["sections"])}
    texts["closing"] = doc["opening"] + "\n" + "\n".join(doc["limitations"])
    return {k: missing for k, missing in ((k, unkept(t, allowed)) for k, t in texts.items()) if missing}


def write(llm: Callable, chains: List[dict], picks: dict, outline: dict, progress: Optional[Callable] = None, instructions: str = "") -> dict:
    """The document, written from the marks and the outline as the person left them: a section at a time, then the
    opening and the limitations (section and closing in synthesis.md). A section is written as the next part of one
    account (0400): its call reads the sections written so far, whole, and the headings and purposes of those to
    come, and of each of its chains the chain it followed and how its result was established. A key plot stands after the section that names
    it, numbered in order; the other plots kept are the appendix - in the order the person gave them in the outline,
    then the rest by their chains. A section's numbers are those kept of its chains (0394: until then the outline
    handed each number to a section); the numbers kept make the document's table, in the order the sections take
    their chains. Every call is told the person's instructions for the document, where they gave any:
    they shape the text, and the numbers written are held to the numbers kept all the same. `progress(done, of)` is
    told after each call. Returns the document - everything the page draws it from, without the plots themselves;
    raises architect.Failed with the reason."""
    use = kept(picks, chains)
    if not use:
        raise architect.Failed(NOTHING_KEPT)
    if not outline["sections"]:
        raise architect.Failed(NO_SECTION)
    by_id = {c["id"]: c for c in chains}
    nums = {x["id"]: (c, x) for c in chains for x in c["numbers"] if c["id"] in use and x["id"] in picks["numbers"]}
    plots = {x["id"]: (c, x) for c in chains for x in c["plots"] if c["id"] in use and picks["plots"].get(x["id"]) in ("key", "supporting")}
    placed, figures = set(), []
    for s in outline["sections"]:
        here = [p for p in s["plots"] if p in plots and picks["plots"][p] == "key" and p not in placed]
        placed |= set(here)
        figures.append(here)
    appendix = [p for p in dict.fromkeys(outline.get("appendix") or []) if p in plots and p not in placed]
    appendix += [p for p in plots if p not in placed and p not in appendix]
    label = {p: str(k) for k, p in enumerate((p for here in figures for p in here), 1)}
    label.update({p: f"A{k}" for k, p in enumerate(appendix, 1)})
    its = lambda s: [i for r in s["chains"] for i, (c, _) in nums.items() if c["id"] == r]          # noqa: E731  (a section's numbers: those kept of its chains, chain by chain)
    order = list(dict.fromkeys([i for s in outline["sections"] for i in its(s)] + list(nums)))
    number_line = lambda i: f"- {nums[i][1]['text']} (chain {nums[i][0]['n']})"            # noqa: E731
    keeps = {"numbers": order,
             "facts": {i: {"n": c["n"], **{k: x[k] for k in ("text", "what", "value", "low", "high", "interval", "unit")}} for i, (c, x) in nums.items()},
             "plots": {p: {"n": c["n"], "caption": x["caption"], "label": label[p]} for p, (c, x) in plots.items()}}
    allowed = _allowed(keeps)
    steps, cost, sections = len(outline["sections"]) + 1, 0.0, []
    for k, s in enumerate(outline["sections"]):
        mine = its(s)
        heads = "\n".join(f"{j}. {x['heading']}" + ("   <- this one" if j == k + 1 else "") for j, x in enumerate(outline["sections"], 1))
        so_far = "\n\n".join(f"## {x['heading']}\n{x['text']}" for x in sections) or "(nothing yet: this section begins the account)"
        to_come = "\n".join(f"- {x['heading']}" + (f": {x['purpose']}" if x["purpose"] else "") for x in outline["sections"][k + 1:]) or "(nothing: this section is the last)"
        user = (f"TITLE: {outline['title']}\n\nSECTIONS:\n{heads}\n\nSO FAR:\n{so_far}\n\nNEXT:\n{to_come}\n\nTHIS SECTION:\n{s['heading']}\n{s['purpose']}\n\nCHAINS:\n\n"
                + "\n\n".join("\n".join(_head(by_id[r], use[r]) + ([f"METHOD: {by_id[r]['method']}"] if by_id[r]["method"] else [])) for r in s["chains"])
                + "\n\nNUMBERS:\n" + ("\n".join(number_line(i) for i in mine) or "(none for this section)")
                + ("\nOther numbers chosen:\n" + "\n".join(number_line(i) for i in order if i not in mine) if len(mine) < len(order) else "")
                + "\n\nFIGURES:\n" + ("\n".join(f"- Figure {label[p]}: {plots[p][1]['caption'] or '(no caption)'} (chain {plots[p][0]['n']})" for p in figures[k]) or "(none)")
                + _instructions(instructions))
        text, spent = _written(llm, "section", user, _section_text, lambda t: t, allowed, "section")
        cost += spent
        sections.append({"heading": s["heading"], "text": text, "figures": figures[k]})
        if progress:
            progress(k + 1, steps)
    user = (f"TITLE: {outline['title']}\n\nSECTIONS:\n\n" + "\n\n".join(f"## {s['heading']}\n{s['text']}" for s in sections)
            + "\n\nLIMITS:\n\n" + ("\n\n".join(f"=== chain {by_id[r]['n']} ===\n{by_id[r]['limits']}" for r in use if by_id[r]["limits"]) or "(none given)")
            + "\n\nNUMBERS:\n" + ("\n".join(number_line(i) for i in order) or "(none)") + _instructions(instructions))
    closing, spent = _written(llm, "closing", user, _closing, lambda c: c["opening"] + "\n" + "\n".join(c["limitations"]), allowed, "opening")
    cost += spent
    if progress:
        progress(steps, steps)
    doc = {"title": outline["title"], "opening": closing["opening"], "limitations": closing["limitations"], "sections": sections, **keeps, "appendix": appendix,
           "cites": {str(c["n"]): c["id"] for c in chains},
           "kept": {m: [r for r, v in use.items() if v == m] for m in ("key", "supporting")},
           "chains": len(chains), "when": time.time(), "cost": round(cost, 4)}
    return dict(doc, flags=flagged(doc))


# ------------------------------------------------------------------ a text changed by hand
def edited(doc, part, section, text, as_of) -> dict:
    """The document with one of its texts as the person changed it by hand (0389). `part`, one of EDITED: the title;
    the opening; a section's heading or its text - `section` says which -; the limitations, a paragraph a line. `text`: the
    text whole, as the page sends it. `as_of`: when the document the page shows was written, or last edited: a text
    is not laid over a document that has changed since. A text is kept as a written one is - a title and a heading on
    one line, each cut at its bound - and none is left empty. The numbers that are none of the numbers kept are marked
    afresh (flagged()), and the document says when it was edited. A text sent as it stands changes nothing. No call is
    made. Raises ValueError with the reason, in words for the person."""
    if not isinstance(doc, dict):
        raise ValueError(NOT_WRITTEN.format(do="edit"))
    if as_of != (doc.get("edited") or doc.get("when")):
        raise ValueError(CHANGED)
    one = part in ("heading", "section")           # a section's
    if part not in EDITED or not isinstance(text, str) or (one and not (type(section) is int and 0 <= section < len(doc["sections"]))):
        raise ValueError(NO_TEXT)
    if part in ("title", "heading"):
        said = " ".join(text.split())[:TITLE_CHARS if part == "title" else HEADING_CHARS].rstrip()
    elif part == "limitations":
        said = [p for p in (" ".join(_BULLET_RE.sub("", ln).split()) for ln in text[:TEXT_CHARS].splitlines()) if p]
    else:
        said = text.strip()[:TEXT_CHARS].rstrip()
    if not said:
        raise ValueError(LEFT_EMPTY)
    key = "heading" if part == "heading" else "text"
    if (doc["sections"][section][key] if one else doc[part]) == said:
        return doc
    out = dict(doc, **({"sections": [dict(s, **{key: said}) if k == section else s for k, s in enumerate(doc["sections"])]} if one else {part: said}))
    return dict(out, flags=flagged(out), edited=time.time())


# ------------------------------------------------------------------ a question about the document
def questioned(data) -> dict:
    """What the page asks about a passage of the document (0387), as it is kept: explain.taken() of a passage that
    stands in the synthesis - `passage`, the text as the page finds it again in the document, and `at`, which of its
    occurrences there; `quote`, the words selected; `question`. Raises ValueError with the reason, in words for the
    person."""
    return explain.taken({**(data if isinstance(data, dict) else {}), "tab": explain.SYNTHESIS, "view": ""}, tabs=(explain.SYNTHESIS,))


def _read(doc: dict) -> str:
    """The document as its reader has it: its title, its opening, its sections under their numbers, its limitations."""
    sections = "\n\n".join(f"## {k + 1}. {s['heading']}\n{s['text']}" for k, s in enumerate(doc["sections"]))
    return f"# {doc['title']}\n\n{doc['opening']}\n\n{sections}\n\n## {LIMITS_HEAD}\n" + "\n\n".join(doc["limitations"])


def answer(llm: Callable, chains: List[dict], record: dict, asked: dict) -> dict:
    """One question about a passage of the document (ask in synthesis.md), answered by one call - asked once more
    where the reply is empty. `asked`: the request as questioned() returns it. The call reads the document, the
    numbers it keeps, the chains it is written from - those still on record -, what was asked about the document
    before, and where the passage stands: in the synthesis, or at the passage of an earlier question. Returns the
    exchange as it is kept with the synthesis - `asked` with "answer", "cost" and "when"; raises architect.Failed with
    the reason, in words for the person."""
    doc, before = record.get("document"), record.get("asked") or []
    if not isinstance(doc, dict):
        raise architect.Failed(NOT_WRITTEN.format(do="ask about"))
    if len(before) >= explain.EXCHANGES:
        raise architect.Failed(ASKED_OUT)
    by_id = {c["id"]: c for c in chains}
    heads = ["\n".join(_head(by_id[r], role) + ([f"LIMITS: {by_id[r]['limits']}"] if by_id[r]["limits"] else []))
             for role in ("key", "supporting") for r in doc["kept"][role] if r in by_id]
    talk, now = explain.conversation(before, "this document"), before + [asked]
    parts = ["DOCUMENT:\n" + _read(doc),
             "NUMBERS:\n" + ("\n".join(f"- {doc['facts'][i]['text']} (chain {doc['facts'][i]['n']})" for i in doc["numbers"]) or "(none)"),
             "CHAINS:\n\n" + ("\n\n".join(heads) or "(none on record)")]
    parts += ([talk] if talk else []) + [f"WHERE: {explain.where(now, len(now) - 1)}", f"PASSAGE:\n{asked['quote']}", f"ASKED:\n{asked['question']}"]
    text, _, cost = architect.ask(llm, PROMPTS["ask"], "\n\n".join(parts), explain.read, EFFORT, explain.AGAIN, explain.UNREAD)
    return {**asked, "answer": text, "cost": round(cost, 4), "when": time.time()}


# ------------------------------------------------------------------ as it is kept
class SynthesisStore:
    """A thread's synthesis as it is kept: <storage>/syntheses/<thread>.json - the marks, the reasons, the outline and
    the document - and beside it <thread>.figures.json, the plots the document shows as the page sent them: the record
    is read whenever the map is drawn, the plots only with the document. A thread that is not saved is discarded at
    the next sign-in, and its synthesis with it (web_app/cleanup.py); a saved thread deleted takes its synthesis along
    (web_app/app.py)."""

    def __init__(self, storage_dir: str):
        self.dir = os.path.join(storage_dir, "syntheses")
        self._writing = threading.Lock()

    def _file(self, thread_id: str, figures: bool = False) -> str:
        safe = re.sub(r"[^A-Za-z0-9_-]", "", str(thread_id))
        return os.path.join(self.dir, f"{safe}.figures.json" if figures else f"{safe}.json")

    def _load(self, path: str) -> dict:
        try:
            with open(path, encoding="utf-8") as fh:
                d = json.load(fh)
            return d if isinstance(d, dict) else {}
        except (OSError, ValueError):
            return {}

    def _save(self, path: str, d: dict) -> None:
        os.makedirs(self.dir, exist_ok=True)
        tmp = f"{path}.{os.getpid()}.{threading.get_ident()}.tmp"
        with self._writing:
            with open(tmp, "w", encoding="utf-8") as fh:
                json.dump(d, fh, ensure_ascii=False)
            os.replace(tmp, path)

    def read(self, thread_id: str) -> dict:
        """The thread's record; {} where it has none."""
        return self._load(self._file(thread_id))

    def write(self, thread_id: str, record: dict) -> None:
        self._save(self._file(thread_id), record)

    def figures(self, thread_id: str) -> dict:
        """The plots the document shows, by id; {} where none were kept."""
        return self._load(self._file(thread_id, True))

    def keep_figures(self, thread_id: str, figures: dict) -> None:
        self._save(self._file(thread_id, True), figures)

    def written(self, thread_id: str) -> Optional[dict]:
        """What the library says of the thread's synthesis - when it was written and its title -, None where none is."""
        doc = self.read(thread_id).get("document")
        return {"when": doc.get("when"), "title": doc.get("title", "")} if isinstance(doc, dict) else None

    def threads(self) -> List[str]:
        """The threads that have a record."""
        return sorted(f[:-5] for f in os.listdir(self.dir) if f.endswith(".json") and not f.endswith(".figures.json")) if os.path.isdir(self.dir) else []

    def remove(self, thread_id: str) -> bool:
        """The thread's synthesis gone, its plots with it. Whether there was one."""
        gone = False
        for path in (self._file(thread_id), self._file(thread_id, True)):
            if os.path.exists(path):
                os.remove(path)
                gone = True
        return gone


def figures_of(sent, document: dict) -> dict:
    """The plots the page sent with the writing, held to those the document shows - each a Plotly figure as JSON text,
    {"json"}, or a picture, {"png": a data address}; another kind, or more than FIGURES_CHARS in all, is not kept."""
    want = set(document["plots"])
    out, size = {}, 0
    for k, v in (sent if isinstance(sent, dict) else {}).items():
        if k not in want or not isinstance(v, dict):
            continue
        if isinstance(v.get("json"), str):
            fig = {"json": v["json"]}
        elif isinstance(v.get("png"), str) and v["png"].startswith("data:image/png;base64,"):
            fig = {"png": v["png"]}
        else:
            continue
        size += len(next(iter(fig.values())))
        if size > FIGURES_CHARS:
            break
        out[k] = fig
    return out
