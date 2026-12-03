"""The synthesis of a thread (analyst/synthesis.py; docs/SYNTHESIS_DESIGN.md): its chains put together into one
document. A chain as the synthesis reads it - its report's parts, its numbers, its plots -; the chains the page lists,
checked; the person's marks held to the chains; the three calls - the marks suggested, the outline, the writing a
section at a time, then the opening and the limitations - each with what its model reads and what comes of its reply,
a number that is none of those kept asked for again and then marked; the person's instructions for the document, as
the calls carry them; a question about a passage of the document, answered; the document as it is kept, with its
plots. No
network and no model: the replies are scripted. The routes and the instance are in test_app_path.py, the cleanup in
test_documents_app.py, the page in test_synthesis.js and tests/e2e/test_stack.py. An invented field trial."""
import json
import os
import re
import shutil
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [HERE, ROOT]

from analyst import architect                                    # noqa: E402
from analyst import explain                                      # noqa: E402
from analyst import synthesis as S                               # noqa: E402
from analyst.notebook import Notebook, Run, Turn                 # noqa: E402

passed, failed = [], []


def check(name, cond, detail=""):
    (passed if cond else failed).append(name)
    print(("  ok   " if cond else "  FAIL ") + name + ("" if cond else f"  <- {detail}"))


def why_not(fn):
    """The reason a call gives for failing, and the calls it counted; None where it does not fail."""
    try:
        fn()
    except architect.Failed as exc:
        return str(exc), exc.calls
    return None


def result(text, typed=False, corrects=None):
    return {"text": text, "typed": typed, "test": None, "corrects": corrects, "line": 1}


def cell(no, *results):
    return Turn(kind="cell", code=f"# cell {no}", cell_no=no, results=list(results))


REPORT1 = ("# Regime B gives more grain than A on the same soil\n\n"
           "On the same soil, regime B gives 0.55 t/ha more grain than regime A, with a range from 0.36 to 0.74.\n\n"
           "## How it was established\n\nThe plots were averaged first [cell 3], season by season (cells 1, 2).\n\n"
           "## Limitations\n\nSix seasons on one site.\n\n## Next steps\n\nRepeat on a second site.\n\n"
           "## Figures\n\n- [fig 1] Yield by regime and soil type\n- [fig 2] The gap resampled 2,000 times\n")
TAIL = "\n\n---\nWhat the session adds under a report."
RUN1 = Run(id="r1", parent=None, question="Does regime B raise yield over regime A\n once soil type is taken into account?", title="Regime B gives more grain than A on the same soil",
           report=REPORT1 + TAIL, report_end=len(REPORT1), replay_status="reproduced", status="answered",
           turns=[Turn(kind="search"),
                  cell(1, result("B - A within soil: +0.57 (95% CI +0.38 to +0.76) t/ha, B above A"), result("Plots compared: +120 plots")),
                  cell(2, result("Share of plots on loam: +0.4 - typed: from the field notes", typed=True)),
                  cell(3, result("(corrects cell 1) B - A within soil: +0.55 (95% CI +0.36 to +0.74) t/ha", corrects=1),
                       result("(test 2) B - A on clay: +0.81 (95% CI +0.49 to +1.13) t/ha")),
                  Turn(kind="cell", code="# failed", error="KeyError")])
RUN2 = Run(id="r2", parent="r1", question="And how does regime C compare with A on the same footing?", title="Regime C is level with regime A",
           report="# Regime C is level with regime A\n\nThe gap is 0.04 t/ha; its range takes in zero.\n", replay_status="differed", status="answered",
           turns=[cell(1, result("C - A within soil: +0.04 (95% CI -0.15 to +0.23) t/ha"))])
RUN3 = Run(id="r3", parent="r2", question="Walk through ten small checks, one per turn.", status="stopped", turns=[cell(1)])
RUN4 = Run(id="r4", parent="r1", question="A brief not yet run", status="framing")
RUN5 = Run(id="r5", parent="r1", question="What do the field notes say?", title="The notes say the wet season came early", status="asked",
           report="The analysis stopped to ask which season is meant.")
RUN6 = Run(id="r6", parent="r1", question="Is it still running?", status="running")
NB = Notebook("t1", runs={r.id: r for r in (RUN1, RUN2, RUN3, RUN4, RUN5, RUN6)})


# ------------------------------------------------------------------------------- the instructions
names = sorted(S.PROMPTS)
check("the instructions: one file, five parts - the marks suggested, the outline, a section, the opening with the limitations, a question about the document - each saying what the model "
      "receives and what it replies, and that it computes nothing",
      names == ["ask", "closing", "outline", "section", "suggest"] and S.PROMPTS["ask"].startswith("You answer a question about a synthesis") and all("## What you receive" in S.PROMPTS[n] and "## Your reply" in S.PROMPTS[n] for n in names)
      and all(re.search(r"You do not (?:analyse|compute)|Compute none", S.PROMPTS[n]) for n in names)
      and S.PROMPTS["suggest"].startswith("You mark the chains of a data exploration") and S.PROMPTS["outline"].startswith("You plan a synthesis")
      and S.PROMPTS["section"].startswith("You write one section of a synthesis") and S.PROMPTS["closing"].startswith("You write the opening and the limitations"),
      names)
check("... a section and the closing may write a number only as one of the numbers given, and cite the chain a statement comes from as [chain N]; the marks are key, supporting or out",
      all("Every number you write is one of NUMBERS, as written there." in S.PROMPTS[n] and "[chain 4]" in S.PROMPTS[n] for n in ("section", "closing"))
      and all("`" + m + "`" in S.PROMPTS["suggest"] for m in S.MARKS), None)
ACCOUNT = ("The document is one account of the exploration, from its first question to where it ended: what was asked, what that showed, and what it led to ask next. It is for a reader who "
           "knows the subject and was not there. It is factual and in plain words, and it gives the method and the numbers where the reader needs them to follow it.")
_said = {n: " ".join(S.PROMPTS[n].split()) for n in S.PROMPTS}
check("the account (0400): what the document is - one account of the exploration from its first question to where it ended, for a reader who knows the subject and was not there, "
      "factual, in plain words, with the method and the numbers where the reader needs them - is said once, in a part of the instructions that is no call's, and stands whole in the "
      "calls that plan and write the document: the outline's, the section's, the closing's - after what the call is, before its rules -, and in no other; it names no reader's trade",
      all(_said[n].count(ACCOUNT) == 1 and _said[n].index(ACCOUNT) < _said[n].index("## Rules") for n in ("outline", "section", "closing"))
      and all(ACCOUNT not in _said[n] for n in ("suggest", "ask")) and not any("{ACCOUNT}" in t for t in S.PROMPTS.values()) and "account" not in S.PROMPTS, None)
check("... the outline follows the course of the exploration (0400): its sections in the order it went, each taking up what the one before left open, a chain that followed another "
      "after it, a purpose saying how the section follows. A section is the next part of the account: it goes on from what is written so far and ends where what is to come can take "
      "over - what led to its question, how it was looked at, what it showed and how sure that is -, and does not say again what stands there; the shape every section had is gone. "
      "A citation stands once for a passage, after the last sentence that rests on the same chain, and a sentence that only leads on has none. The opening says what the "
      "exploration set out to find and what it found; the limitations are one or two paragraphs, and no list",
      "2. Two to six sections, in the order the exploration went: each takes up what the one before it left open, and a chain that followed another comes after it." in _said["outline"]
      and "a purpose says in one sentence what the section covers and how it follows from the one before." in _said["outline"]
      and "1. Write the section under THIS SECTION, as its purpose says, as the next part of that account. SO FAR is the document up to here; NEXT is what the sections after this one cover. "
          "Go on from where SO FAR stops: say what led to this section's question, how it was looked at, what it showed and how sure that is, and end where NEXT can take over. Do not say "
          "again what SO FAR has said, and leave to NEXT what is NEXT's. Two to four short paragraphs as a rule; a short list only where items are listed." in _said["section"]
      and "3. Cite once for a passage: sentences that rest on the same chain carry one citation, as [chain 4], after the last of them. Cite again where the source changes; a passage that "
          "rests on two chains ends [chain 4] [chain 6]. A sentence that only leads from one passage to the next, and states no finding, carries none." in _said["section"]
      and "what it means. Two or three short paragraphs" not in _said["section"] and "nothing of the other sections" not in _said["section"]
      and "1. OPENING: how the account begins - what the exploration set out to find and, at once, what it found: three to five sentences a reader could stop after, from the sections. "
          "Cite once for a passage, as [chain 4]: after the last of the sentences that rest on the same chain." in _said["closing"]
      and "2. LIMITATIONS: how the account ends - one or two short paragraphs, not a list:" in _said["closing"] and S.PROMPTS["closing"].endswith("LIMITATIONS:\nthe paragraphs")
      and "- SO FAR: the sections before this one, as they are written; none, where this is the first." in _said["section"]
      and "- NEXT: the sections after this one, each with its purpose; none, where this is the last." in _said["section"]
      and "under METHOD, how its result was established, where its report says." in _said["section"]
      and all("the chain it followed, where it followed one" in _said[n] for n in ("suggest", "outline", "section", "ask")), None)
_suggest = " ".join(S.PROMPTS["suggest"].split())
check("... the suggestion marks chains and numbers, and no plot (0399): it is told that a chain's plots go into the document with the chain, reads what they show without an id, and its "
      "reply has no place for one",
      "5. Plots are not marked: a chain's plots go into the document with the chain." in _suggest and "its numbers, each by its id, and what its plots show." in _suggest
      and '{"chains": {"4": {"mark": "key", "why": "..."}}, "numbers": ["4.2"]}' in S.PROMPTS["suggest"] and '"plots"' not in S.PROMPTS["suggest"] and "key plots" not in _suggest, None)
check("... the outline places every key plot in the section that shows it, and no supporting plot: the appendix holds those. It names no number (0394): a section is given the numbers of "
      "its chains, and the reply has no place for one",
      "4. Every key plot stands in a section: the one section that shows it. Supporting plots go to the appendix: name none of them in a section. A section is given the numbers of its chains: name no number."
      in " ".join(S.PROMPTS["outline"].split()) and '{"heading": "...", "purpose": "...", "chains": [4, 11], "plots": ["4.1"]}' in S.PROMPTS["outline"] and '"numbers"' not in S.PROMPTS["outline"]
      and "its numbers chosen, and its plots chosen, each plot by its id." in " ".join(S.PROMPTS["outline"].split())
      and "- NUMBERS: the numbers chosen for the document, those of this section's chains first." in S.PROMPTS["section"], None)
_ask = " ".join(S.PROMPTS["ask"].split())
check("the ask part (0387): a question about a passage of the document is answered and no more - a few plain sentences, in the question's language -; a number about the data is one the "
      "document or its chains hold, and none is computed; what takes a new result, the document written another way, or its words changed by hand (0389), is said in a sentence and not "
      "attempted; what was asked before is built on. It lists what it reads - the document, its numbers, its chains, the conversation, where the passage stands, the passage, the question "
      "- and replies with the answer alone",
      "1. Answer what is asked about the passage, and stop. A few plain sentences, about eighty words; more only where the question asks for more. In the language of ASKED." in _ask
      and "5. A number about the data is one the document or its chains hold: under NUMBERS, in the document, or in a chain's lines. Give no other, and compute none." in _ask
      and "6. Where the question asks for something to be computed, changed or tried, say in one sentence what it takes: a new question in the thread for a new result; Change, in the "
          "document's bar, to have the document written another way; Edit, beside Ask, to change its words by hand. Do not attempt it." in _ask
      and "7. CONVERSATION is what the person asked about this document before, about this passage and about others. Build on it" in _ask
      and all(f"- {part}:" in _ask for part in ("DOCUMENT", "NUMBERS", "CHAINS", "CONVERSATION", "WHERE", "PASSAGE", "ASKED")) and _ask.endswith("## Your reply The answer and nothing else."), None)
_DOMAIN = re.compile(r"\b(athletes?|altitude|sea.level|heart.rate|HR|HRmax|hr_max|pace|runners?|race|marathon|venues?|surfaces?|terrain|km|laps?|weekly load|gap years|site name|F1|Formula|drivers?)\b", re.I)
_said = {f"synthesis.md {n}": t for n, t in S.PROMPTS.items()}
_said.update({f"synthesis.py {k}": v for k, v in vars(S).items() if k.isupper() and isinstance(v, str)})
check("standing rule: nothing the model reads carries the tested tasks' vocabulary - the four parts, and the words the module adds to a prompt",
      not {n: sorted({m.group(0) for m in _DOMAIN.finditer(t)}) for n, t in _said.items() if _DOMAIN.search(t)}, None)
_asks = {n: " ".join(S.PROMPTS[n].split()) for n in names}
check("the person's instructions for the document (0386): the outline, a section and the closing are each told what they are to it - wishes for the whole document, of which it follows those "
      "that bear on its own part - and which of its rules they come before and which stand: they add no chain or plot to a plan and leave none out; in a text they change no number "
      "and add no fact, and the reply keeps its form. Each lists them among what it receives. The call that suggests the marks is told nothing of them: the box stands after it",
      "6. INSTRUCTIONS, where given, are the person's wishes for the document. Follow those that bear on its plan: what it leads with, what gets a section of its own, what is kept short, how its "
      "title and headings are put. There they come before rules 1 and 2. They add no chain or plot and leave none out: rules 3 to 5 stand." in _asks["outline"]
      and "6. INSTRUCTIONS, where given, are the person's wishes for the whole document. Follow those that bear on this section: what to stress, what to keep short, what to give in detail, how to "
          "put it. In length and style they come before rules 1 and 5. They change no number and add no fact: rules 2 to 4 stand." in _asks["section"]
      and "5. INSTRUCTIONS, where given, are the person's wishes for the document. Follow those that bear on the opening and the limitations: what the opening leads with, how both are put. In "
          "length and style they come before rules 1, 2 and 4. They change no number and add no fact: rule 3 stands, and your reply keeps its two parts." in _asks["closing"]
      and all("- INSTRUCTIONS: what the person asked of the document, where they asked anything." in _asks[n] for n in ("outline", "section", "closing"))
      and "INSTRUCTIONS" not in S.PROMPTS["suggest"], None)
check("... and the rules those texts name are the ones meant. The outline's that the instructions come before: its title, its sections and their order; that stand: where a chain stands, where a plot stands, the parts no outline plans. A section's that "
      "the instructions come before: its length, its plain words; that stand: its numbers, its citations, its figures. The closing's that they come before: the opening's and the "
      "limitations' length, the plain words; that stands: its numbers",
      all(r in _asks["outline"] for r in ("1. A title that states what was found", "2. Two to six sections, in the order the exploration went", "3. Every key chain stands in at least one section", "4. Every key plot stands in a section", "5. Plan no opening, no table of numbers"))
      and all(r in _asks["section"] for r in ("1. Write the section under THIS SECTION, as its purpose says, as the next part of that account.",
                                              "2. Every number you write is one of NUMBERS", "3. Cite once for a passage",
                                              "4. The figures under FIGURES stand after the section", "5. Plain words; a term a reader may not know"))
      and all(r in _asks["closing"] for r in ("1. OPENING: how the account begins", "2. LIMITATIONS: how the account ends - one or two short paragraphs",
                                              "3. Every number you write is one of NUMBERS", "4. Plain words. 5. INSTRUCTIONS")), None)
check("the instructions as the calls carry them and the record keeps them: the person's text as typed - its lines, and the space within them -, without the space around it, a thousand "
      "characters at most; what is no text, or holds none, says nothing",
      S.instructed("  \n Lead with regime B.\n\n  Keep the second regime short. \n ") == "Lead with regime B.\n\n  Keep the second regime short."
      and S.INSTRUCTIONS_CHARS == 1000 and S.instructed("x" * 1200) == "x" * 1000 and S.instructed("x" * 999 + " yz") == "x" * 999
      and [S.instructed(v) for v in (None, 5, ["Lead"], {"a": 1}, "", " \n\t ")] == [""] * 6, S.instructed("  \n Lead with regime B.\n\n  Keep the second regime short. \n "))

# ------------------------------------------------------------------------------- a chain, as the synthesis reads it
check("a report's first part: the paragraph under its title - not the lines the session adds under the report, nor its Figures part; a report with no title is its own first part",
      S.short(RUN1) == "On the same soil, regime B gives 0.55 t/ha more grain than regime A, with a range from 0.36 to 0.74." and S.short(RUN5) == RUN5.report
      and S.short(RUN3) == "" and S.short(Run(id="x", parent=None, question="q", report="## Figures\n\n- [fig 1] a")) == "", S.short(RUN1))
check("its limitations and next steps, as one text; its plots' captions, in the order its Figures part gives them",
      S.limits(RUN1) == "Six seasons on one site.\n\nRepeat on a second site." and S.limits(RUN2) == ""
      and S.captions(RUN1) == ["Yield by regime and soil type", "The gap resampled 2,000 times"] and S.captions(RUN2) == [], (S.limits(RUN1), S.captions(RUN1)))
check("how its result was established (0400): the report's parts of that name - its method, its approach, what was done -, as one text, without the report's citations of its own "
      "cells; a report with no such part gives none",
      S.method(RUN1) == "The plots were averaged first, season by season." and S.method(RUN2) == "" and S.METHOD_CHARS == 900
      and S.method(Run(id="x", parent=None, question="q", report="# T\n\nFirst.\n\n## Method\n\nBy plot.\n\n## What was done\n\nTwice [cells 2, 3].\n\n## Limits\n\nFew.")) == "By plot.\n\nTwice.", S.method(RUN1))
n1 = S.numbers(RUN1, 4)
check("its numbers: the RESULT records of its cells in order, each with its id - the run and its place among them - and its id for the model - the chain's number and that place -; "
      "a line typed into the call and a line a later cell corrected are left out; the tags the kernel puts before a line are not part of its text",
      [(x["id"], x["at"]) for x in n1] == [("r1:2", "4.2"), ("r1:4", "4.4"), ("r1:5", "4.5")]
      and [x["text"] for x in n1] == ["Plots compared: +120 plots", "B - A within soil: +0.55 (95% CI +0.36 to +0.74) t/ha", "B - A on clay: +0.81 (95% CI +0.49 to +1.13) t/ha"], n1)
check("... and its parts, as the page shows them and the document's table lists them: what it measures, the estimate, the range and what the range is, the unit; a line without a range has none",
      {k: n1[1][k] for k in ("what", "value", "low", "high", "interval", "unit")} == {"what": "B - A within soil", "value": "+0.55", "low": "+0.36", "high": "+0.74", "interval": "95% CI", "unit": "t/ha"}
      and (n1[0]["value"], n1[0]["low"], n1[0]["high"], n1[0]["unit"]) == ("+120", None, None, "plots"), n1)

LIST = [{"n": 1, "id": "r1", "plots": 2}, {"n": 2, "id": "r2", "plots": 1}, {"n": 3, "id": "r3", "plots": 0}, {"n": 4, "id": "r4", "plots": 0},
        {"n": 5, "id": "r5", "plots": 0}, {"n": 6, "id": "r6", "plots": 0}, {"n": 7, "id": "gone", "plots": 0}]
check("the chains as the page lists them, checked: each its number on the map, the run its box stands for and how many plots the page holds; an entry that is not one is left out - "
      "a number that is no count, an id that could reach a path, a count of plots out of bounds is none",
      S.listed(LIST + [{"n": True, "id": "r1"}, {"n": 0, "id": "r1"}, {"n": "2", "id": "r2"}, {"n": 8, "id": "../x"}, "r1", None]) == LIST
      and S.listed([{"n": 1, "id": 5, "plots": 51}, {"n": 2, "id": "r2", "plots": True}]) == [{"n": 1, "id": "5", "plots": 0}, {"n": 2, "id": "r2", "plots": 0}]
      and S.listed("r1") == S.listed(None) == [], S.listed(LIST))
MAT = S.material(NB, S.listed(LIST))
c1 = MAT[0]
check("the material: the chains that ended - answered, stopped, or ended on a question -, in the page's order; a brief not yet run, a chain still running and one not on record are none of it",
      [c["id"] for c in MAT] == ["r1", "r2", "r3", "r5"] and [c["status"] for c in MAT] == ["answered", "answered", "stopped", "asked"], [c["id"] for c in MAT])
check("... a chain as every call reads it: its number, its question on one line, what it found - its report's title -, how its replay went, its report's first part and its limits, "
      "its numbers, and its plots - as many as its report names or the page holds, the larger, one its report gives no caption for without one",
      (c1["n"], c1["question"], c1["found"], c1["replay"], c1["short"], c1["limits"]) == (1, "Does regime B raise yield over regime A once soil type is taken into account?",
                                                                                       RUN1.title, "reproduced", S.short(RUN1), "Six seasons on one site. Repeat on a second site.")
      and c1["numbers"] == S.numbers(RUN1, 1) and c1["plots"] == [{"id": "r1:1", "at": "1.1", "caption": "Yield by regime and soil type"}, {"id": "r1:2", "at": "1.2", "caption": "The gap resampled 2,000 times"}]
      and MAT[1]["plots"] == [{"id": "r2:1", "at": "2.1", "caption": ""}] and MAT[2]["plots"] == [], (c1, MAT[1]["plots"]))
check("... and what the writing reads of it beside (0400): the number of the chain it followed - none for the thread's first, and none where that chain is not among those listed -, "
      "and how its result was established",
      [c["after"] for c in MAT] == [None, 1, 2, 1] and [c["after"] for c in S.material(NB, S.listed(LIST[1:]))] == [None, 2, None]
      and c1["method"] == "The plots were averaged first, season by season." and MAT[1]["method"] == "", [(c["n"], c["after"], c["method"]) for c in MAT])

# ------------------------------------------------------------------------------- the person's marks
dirty = {"chains": {"r1": "key", "r2": "supporting", "r3": "maybe", "zz": "key", 5: "out"}, "numbers": ["r1:4", "r1:4", "r1:3", "r2:1", "zz:1", 7], "plots": {"r1:1": "key", "r1:9": "key", "r2:1": "bold"},
         "off": ["r2", "r2", "nope"]}
held = S.clean(dirty, MAT)
check("the marks as the page sends them, held to the chains: a mark that is none of the three and an id that is no chain's, number's or plot's are dropped; what is named twice is named once",
      held == {"chains": {"r1": "key", "r2": "supporting"}, "numbers": ["r1:4", "r2:1"], "plots": {"r1:1": "key"}, "off": ["r2"]}
      and S.clean(None, MAT) == S.clean("x", MAT) == {"chains": {}, "numbers": [], "plots": {}, "off": []}, held)
check("what goes in: the chains marked key or supporting that are not on a line taken out whole; the marks' print - of what an outline is made from: the chains, the lines taken out, the "
      "plots - changes with them and with nothing else: a number ticked or unticked leaves it as it is (0394), so the outline stands",
      S.kept(held, MAT) == {"r1": "key"} and S.kept(dict(held, off=[]), MAT) == {"r1": "key", "r2": "supporting"}
      and S.fingerprint(held) == S.fingerprint(json.loads(json.dumps(held))) != S.fingerprint(dict(held, off=[])) and re.fullmatch(r"[0-9a-f]{12}", S.fingerprint(held))
      and S.fingerprint(dict(held, numbers=[])) == S.fingerprint(dict(held, numbers=["r1:3"])) == S.fingerprint(held)
      and len({S.fingerprint(p) for p in (held, dict(held, plots={}), dict(held, plots={"r1:1": "supporting"}), dict(held, chains={"r1": "supporting", "r2": "supporting"}), dict(held, off=[]))}) == 5,
      S.kept(held, MAT))


# ------------------------------------------------------------------------------- the marks suggested
class Model:
    """A scripted model: replies in order, each with its usage; it keeps what it was asked."""
    def __init__(self, *replies):
        self.replies, self.seen = list(replies), []

    def __call__(self, system, user, **kw):
        self.seen.append((system, user, kw))
        r = self.replies.pop(0)
        return r if isinstance(r, tuple) else (r, {"cost": 0.002})


LONG_WHY = "It makes the comparison the thread asked for, and every later chain builds on it, " * 3      # longer than a reason is kept
SUGGESTED = json.dumps({"chains": {"1": {"mark": "key", "why": LONG_WHY},
                                   "2": {"mark": "supporting", "why": "It checks the second regime."}, "3": "out", "9": {"mark": "key"}},
                        "numbers": ["1.4", "2.1", "1.4", "7.7", "1.5"], "plots": {"1.1": "key", "1.2": "supporting", "2.1": "bold", "4.4": "key"}})
m = Model("Here they are:\n```json\n" + SUGGESTED + "\n```")
got = S.suggest(m, MAT, "Does regime B raise yield?")
system, user, kw = m.seen[0]
check("suggest: one call - the instructions' first part, at a lowered effort - that reads the first question and every chain by its number: what it found, its report's first part, how "
      "it ended, its numbers by their ids for the model, and what its plots show - with no id, as the call marks none (0399)",
      len(m.seen) == 1 and system == S.PROMPTS["suggest"] and kw.get("effort") == S.EFFORT and user.startswith("QUESTION:\nDoes regime B raise yield?\n\nCHAINS:\n\n=== chain 1 ===\nQUESTION: Does regime B")
      and "FOUND: Regime B gives more grain than A on the same soil\nIN SHORT: On the same soil" in user and "ENDED: answered; the replay reproduced its numbers\nNUMBERS:\n- 1.2: Plots compared: +120 plots\n- 1.4: B - A within soil" in user
      and "PLOTS:\n- Yield by regime and soil type\n- The gap resampled 2,000 times" in user and "=== chain 2 ===" in user and "ENDED: answered; the replay gave other numbers than its report" in user
      and "PLOTS:\n- (no caption)" in user and not re.search(r"(?m)^- \d+\.\d+: (?:Yield by regime|The gap resampled|\(no caption\))", user) and "=== chain 3 ===\nFOLLOWS: chain 2\nQUESTION: Walk through ten small checks, one per turn.\nFOUND: (no title)\nIN SHORT: (no report)\nENDED: stopped before its report\nNUMBERS:\n(none)\nPLOTS:\n(none)" in user
      and "=== chain 2 ===\nFOLLOWS: chain 1\nQUESTION: And how" in user and "FOLLOWS" not in user.split("=== chain 2 ===")[0]
      and "ENDED: ended on a question to the person" in user, user[:900])
check("... its reply read back to the ids: every chain marked - one the reply does not mark, or marks with no mark of the three, is left out; why, in a line at most; the numbers it "
      "names that are a chain's; nothing is on a line taken out. Every plot is marked as its chain (0399): a key chain's key, a supporting chain's supporting, and a chain left out "
      "has none - marks a reply still gives for plots are not read",
      got["picks"] == {"chains": {"r1": "key", "r2": "supporting", "r3": "out", "r5": "out"}, "numbers": ["r1:4", "r2:1", "r1:5"], "plots": {"r1:1": "key", "r1:2": "key", "r2:1": "supporting"}, "off": []}
      and S.follow({"r1": "supporting", "r2": "out", "r3": "key"}, MAT) == {"r1:1": "supporting", "r1:2": "supporting"} and S.follow({}, MAT) == {}
      and got["why"] == {"r1": S._cut(LONG_WHY, S.WHY_CHARS), "r2": "It checks the second regime."} and len(LONG_WHY) > S.WHY_CHARS >= len(got["why"]["r1"]) - 4
      and got["why"]["r1"].endswith(" ...")
      and got["cost"] == 0.002, got)
m2 = Model("Not now.", ('{"chains": {}}', {"cost": 0.001, "truncated": True}))
m3 = Model(("", {"cost": 0.003, "declined": "policy"}))
check("... a reply that marks no chain is asked for once more, told what was wrong, and a second such ends on the reason in words, the calls counted; a declined reply ends at once; no chain "
      "that ended is nothing to suggest, and no call is made",
      why_not(lambda: S.suggest(m2, MAT, "q")) == ("The suggestion could not be made: the model's reply could not be read (it was cut off at the token limit).", 2)
      and m2.seen[1][1].endswith("\n\n" + S.AGAIN.format(problem="it holds no JSON object"))
      and why_not(lambda: S.suggest(m3, MAT, "q")) == ("The model declined to reply (policy).", 1)
      and why_not(lambda: S.suggest(Model(), [], "q")) == (S.NO_CHAINS, 0), (m2.seen[-1][1][-200:],))

# ------------------------------------------------------------------------------- the outline
PICKS = {"chains": {"r1": "key", "r2": "supporting", "r3": "out", "r5": "out"}, "numbers": ["r1:4", "r1:5", "r2:1"], "plots": {"r1:1": "key", "r1:2": "supporting", "r2:1": "supporting"}, "off": []}
OUTLINED = {"title": "Regime B ahead of A; C level with A", "sections": [
    {"heading": "B is ahead of A on the same soil", "purpose": "The main comparison.", "chains": [1, 3, "x"], "numbers": ["1.4", "2.1", "9.9"], "plots": ["1.1", "1.4"]},
    {"heading": "Where it is widest", "purpose": "By soil.", "chains": ["1"], "numbers": ["1.4", "1.5"], "plots": ["1.1", "2.1"]},
    {"heading": "Only the stopped chain", "purpose": "Goes.", "chains": [3], "numbers": ["1.5"], "plots": []},
    {"heading": "", "purpose": 5, "chains": [2], "numbers": [], "plots": []}, "not a section"]}
m4 = Model("```json\n" + json.dumps(OUTLINED) + "\n```")
planned = S.plan(m4, MAT, PICKS, "Does regime B raise yield?")
system4, user4, kw4 = m4.seen[0]
check("plan: one call that reads the chains that go in, each with its mark, and of each only the numbers and plots chosen - a number as its line, with no id, as the call names none "
      "(0394); a plot by its id, with its mark -, how it ended left out",
      len(m4.seen) == 1 and system4 == S.PROMPTS["outline"] and kw4.get("effort") == S.EFFORT and "=== chain 1 (key) ===" in user4 and "=== chain 2 (supporting) ===" in user4
      and "chain 3" not in user4 and "chain 5" not in user4 and "ENDED:" not in user4 and "- 1.2: Plots compared" not in user4
      and "NUMBERS:\n- B - A within soil: +0.55 (95% CI +0.36 to +0.74) t/ha\n- B - A on clay" in user4 and "Plots compared" not in user4 and not re.search(r"(?m)^- \d+\.\d+: [BC] - A", user4)
      and "PLOTS:\n- 1.1: Yield by regime and soil type [key]\n- 1.2: The gap resampled 2,000 times [supporting]" in user4 and "- 2.1: (no caption) [supporting]" in user4, user4[-900:])
KEYED = dict(PICKS, plots=dict(PICKS["plots"], **{"r2:1": "key"}))
check("... the outline held to the marks: a chain or plot that does not go in is dropped, and so is a supporting plot - the appendix's (0374) -; a key plot stands in the first section "
      "that names it; a section without a chain that goes in is dropped; a heading that is empty is Untitled. It holds no numbers (0394): those a reply names are let go - a section's "
      "are its chains' -; and the appendix is none of a model's plan: one its reply gives is not taken",
      planned["outline"] == {"title": "Regime B ahead of A; C level with A", "sections": [
          {"heading": "B is ahead of A on the same soil", "purpose": "The main comparison.", "chains": ["r1"], "plots": ["r1:1"]},
          {"heading": "Where it is widest", "purpose": "By soil.", "chains": ["r1"], "plots": []},
          {"heading": "Untitled", "purpose": "", "chains": ["r2"], "plots": []}], "appendix": []}
      and S.plan(Model(json.dumps(OUTLINED)), MAT, KEYED, "q")["outline"]["sections"][1]["plots"] == ["r2:1"]
      and S.plan(Model(json.dumps(dict(OUTLINED, appendix=["1.2", "2.1"]))), MAT, PICKS, "q")["outline"] == planned["outline"], planned)
BOTH = dict(PICKS, plots={"r1:1": "key", "r1:2": "key", "r2:1": "supporting"})
_two = lambda *sections: json.dumps({"title": "T", "sections": [{"heading": h, "purpose": "", "chains": chains, "plots": plots} for h, chains, plots in sections]})      # noqa: E731
check("... a key plot the model's plan has in no section stands in the first section that holds its chain (0399) - after the plots the plan put there, and a chain's in its own order: "
      "the plots of a key chain are all in the text. One the plan put in a section stays where it was put; a supporting plot is placed in none; a key plot whose chain stands in no "
      "section is left for the page to show among the plots in no section. The person's own outline is not added to: a plot they took out of a section stays out of it",
      [s["plots"] for s in S.plan(Model(json.dumps(OUTLINED)), MAT, BOTH, "q")["outline"]["sections"]] == [["r1:1", "r1:2"], [], []]
      and [s["plots"] for s in S.plan(Model(_two(("a", [2], []), ("b", [1], ["1.2"]), ("c", [1, 2], []))), MAT, BOTH, "q")["outline"]["sections"]] == [[], ["r1:2", "r1:1"], []]
      and [s["plots"] for s in S.plan(Model(_two(("a", [2], []))), MAT, BOTH, "q")["outline"]["sections"]] == [[]]
      and S.held({"sections": [{"heading": "h", "chains": ["r1"], "plots": ["r1:2"]}]}, MAT, BOTH) == {"title": "", "sections": [{"heading": "h", "purpose": "", "chains": ["r1"], "plots": ["r1:2"]}], "appendix": []}, None)
check("... the page's outline, changed by the person, is held the same way, by ids - a supporting plot in no section -; a section of a chain taken out of the marks since goes, and "
      "the outline has eight sections at most. The numbers an outline made before 0394 names are let go. The appendix's plots keep the order the person gave them (0394): of the plots "
      "kept, those that stand in no section, each once - one that stands in a section, one left out and what is no plot are not among them",
      S.held({"title": "T", "sections": [{"heading": "h", "purpose": "p", "chains": ["r2", "r3"], "numbers": ["r2:1", "r1:2"], "plots": ["r2:1", "r1:1"]},
                                         {"heading": "g", "purpose": "", "chains": ["r5"], "numbers": [], "plots": []}], "appendix": ["r2:1", "r1:1", "zz:9", "r2:1", "r1:2", 7]}, MAT, PICKS)
      == {"title": "T", "sections": [{"heading": "h", "purpose": "p", "chains": ["r2"], "plots": ["r1:1"]}], "appendix": ["r2:1", "r1:2"]}
      and S.held({"sections": [{"heading": "h", "chains": ["r1"]}], "appendix": ["r1:2", "r2:1"]}, MAT, dict(PICKS, plots={"r1:1": "key", "r1:2": "out", "r2:1": "supporting"}))["appendix"] == ["r2:1"]
      and S.held({"sections": [{"heading": "h", "chains": ["r1"]}], "appendix": "r2:1"}, MAT, PICKS)["appendix"] == []
      and len(S.held({"sections": [{"heading": str(k), "chains": ["r1"]} for k in range(12)]}, MAT, PICKS)["sections"]) == S.SECTIONS
      and S.held("x", MAT, PICKS) == {"title": "", "sections": [], "appendix": []}, None)
m5 = Model('{"title": "T", "sections": [{"heading": "h", "chains": [3]}]}', '{"sections": []}')
check("... a reply with no section that names a chain chosen is asked for again, then ends on the reason; nothing marked key or supporting is nothing to plan, and no call is made",
      why_not(lambda: S.plan(m5, MAT, PICKS, "q")) == ("The outline could not be made: the model's reply could not be read (it has no section that names a chain chosen).", 2)
      and why_not(lambda: S.plan(Model(), MAT, dict(PICKS, chains={"r1": "out"}), "q")) == (S.NOTHING_KEPT, 0)
      and why_not(lambda: S.plan(Model(), MAT, dict(PICKS, off=["r1", "r2"]), "q")) == (S.NOTHING_KEPT, 0), None)
ASKED = "Lead with regime B.\nKeep the second regime short."
PART = "\n\nINSTRUCTIONS:\n" + ASKED
m9 = Model(json.dumps(OUTLINED))
planned9 = S.plan(m9, MAT, PICKS, "Does regime B raise yield?", ASKED)
check("plan, under the person's instructions (0386): they are the last part of what the call reads, under a heading of their own; what else it reads, and what is made of its reply, is as "
      "without them - and without any, the call reads no such part",
      m9.seen[0][1] == user4 + PART and "INSTRUCTIONS" not in user4 and planned9["outline"] == planned["outline"], m9.seen[0][1][-200:])

# ------------------------------------------------------------------------------- the writing
OUTLINE = {"title": "Regime B ahead of A; C level with A", "sections": [
    {"heading": "B is ahead of A", "purpose": "The main comparison.", "chains": ["r1"], "numbers": ["r2:1"], "plots": ["r1:1", "r1:2"]},      # the number is of an outline made before 0394: let go
    {"heading": "C is level with A", "purpose": "The second regime.", "chains": ["r2", "r1"], "plots": []}]}
SEC1 = "## B is ahead of A\n\nOn the same soil B gives more: B - A within soil: +0.55 (95% CI +0.36 to +0.74) t/ha [chain 1] (Figure 1). A gap of 0.61 would have been larger."
SEC1B = "On the same soil B gives more: +0.55 t/ha, from +0.36 to +0.74 [chain 1] (Figure 1)."
SEC2 = "C is level with A: +0.04 t/ha, with a range from -0.15 to +0.23 [chain 2]. The lead of 0.97 stands [chain 1]."
CLOSING = ("OPENING:\nB is ahead of A by +0.55 t/ha [chain 1]; C is level with A [chain 2].\n\nLIMITATIONS:\nSix seasons on one site\nare all there is [chain 1].\n\n"
           "What stays open is the second site.\n\n- The replay of chain 2 gave other numbers.\n* Not every soil was sampled alike.")
m6 = Model(SEC1, SEC1B, SEC2, SEC2, CLOSING)
steps = []
doc = S.write(m6, MAT, PICKS, OUTLINE, lambda done, of: steps.append((done, of)))
sec_users = [u for s, u, k in m6.seen if s == S.PROMPTS["section"]]
check("write: a section at a time - each its own call on the section's instructions at a lowered effort - and then one for the opening and the limitations; the page is told after each",
      [s for s, u, k in m6.seen] == [S.PROMPTS["section"]] * 4 + [S.PROMPTS["closing"]] and all(k.get("effort") == S.EFFORT for s, u, k in m6.seen) and steps == [(1, 3), (2, 3), (3, 3)], steps)
check("... a section reads the title and every heading, this one marked; what is written so far and what is to come (0400); its heading and purpose; its chains, each with its mark, "
      "the chain it followed, what it found, its report's first part and how its result was established; the numbers "
      "chosen, each with its chain - those kept of its own chains first, chain by chain (0394: until then the ones the outline had handed it), the others under a line of their own, "
      "which a section of every chain does not have -; and the figures that stand after it, numbered",
      sec_users[0].startswith("TITLE: Regime B ahead of A; C level with A\n\nSECTIONS:\n1. B is ahead of A   <- this one\n2. C is level with A\n\nSO FAR:\n(nothing yet: this section begins the account)\n\n"
                              "NEXT:\n- C is level with A: The second regime.\n\nTHIS SECTION:\nB is ahead of A\nThe main comparison.\n\nCHAINS:\n\n=== chain 1 (key) ===\nQUESTION: Does regime B")
      and "IN SHORT: On the same soil, regime B gives 0.55 t/ha more grain than regime A, with a range from 0.36 to 0.74.\nMETHOD: The plots were averaged first, season by season.\n\nNUMBERS:" in sec_users[0]
      and "\n\nSO FAR:\n## B is ahead of A\n" + SEC1B + "\n\nNEXT:\n(nothing: this section is the last)\n\nTHIS SECTION:\nC is level with A\nThe second regime.\n\nCHAINS:\n\n=== chain 2 (supporting) ===\nFOLLOWS: chain 1\nQUESTION: And how" in sec_users[2]
      and "METHOD" not in sec_users[2].split("=== chain 1 (key) ===")[0] and sec_users[2].count("METHOD: ") == 1
      and "\n\nNUMBERS:\n- B - A within soil: +0.55 (95% CI +0.36 to +0.74) t/ha (chain 1)\n- B - A on clay: +0.81 (95% CI +0.49 to +1.13) t/ha (chain 1)\nOther numbers chosen:\n- C - A within soil: +0.04 (95% CI -0.15 to +0.23) t/ha (chain 2)\n\nFIGURES:\n- Figure 1: Yield by regime and soil type (chain 1)" in sec_users[0]
      and "=== chain 2 (supporting) ===" in sec_users[2] and "=== chain 1 (key) ===" in sec_users[2] and sec_users[2].endswith("FIGURES:\n(none)")
      and "\n\nNUMBERS:\n- C - A within soil: +0.04 (95% CI -0.15 to +0.23) t/ha (chain 2)\n- B - A within soil: +0.55 (95% CI +0.36 to +0.74) t/ha (chain 1)\n- B - A on clay: +0.81 (95% CI +0.49 to +1.13) t/ha (chain 1)\n\nFIGURES:" in sec_users[2]
      and "Other numbers chosen" not in sec_users[2]
      and "1. B is ahead of A\n2. C is level with A   <- this one" in sec_users[2], sec_users[0][:1500])
check("... a number in a section's text that is none of those kept - a citation and a figure's number are no numbers - is sent back once, the numbers named; the second text is kept, and "
      "where it still has one, that number is marked for the page",
      sec_users[1].endswith("\n\n" + S.UNKEPT.format(numbers="0.61")) and doc["sections"][0]["text"] == SEC1B and doc["sections"][1]["text"] == SEC2
      and sec_users[3].endswith(S.UNKEPT.format(numbers="0.97")) and doc["flags"] == {"1": ["0.97"]}, (doc["flags"], sec_users[1][-200:]))
# an outline of one section, of the second chain alone, with the appendix in an order of the person's
doc2 = S.write(Model(SEC2, SEC2, CLOSING), MAT, PICKS, {"title": "T", "sections": [{"heading": "C is level with A", "purpose": "", "chains": ["r2"], "plots": []}], "appendix": ["r2:1", "r2:1", "r1:9"]})
check("... a key plot stands after the first section that names it, numbered in order; the other plots kept are the appendix, A1 on - in the order the person gave them in the outline "
      "(0394), then the rest by their chains: a key plot that stands in no section is among them -; the key numbers' table takes the numbers as the sections take their chains, then the "
      "rest kept",
      [s["figures"] for s in doc["sections"]] == [["r1:1"], []] and doc["appendix"] == ["r1:2", "r2:1"]
      and doc2["numbers"] == ["r2:1", "r1:4", "r1:5"] and doc2["appendix"] == ["r2:1", "r1:1", "r1:2"] and [doc2["plots"][p]["label"] for p in doc2["appendix"]] == ["A1", "A2", "A3"]
      and S.write(Model(SEC2, SEC2, CLOSING), MAT, PICKS, {"title": "T", "sections": [{"heading": "h", "purpose": "", "chains": ["r2"], "plots": []}]})["appendix"] == ["r1:1", "r1:2", "r2:1"]
      and doc["plots"] == {"r1:1": {"n": 1, "caption": "Yield by regime and soil type", "label": "1"}, "r1:2": {"n": 1, "caption": "The gap resampled 2,000 times", "label": "A1"},
                           "r2:1": {"n": 2, "caption": "", "label": "A2"}}
      and doc["numbers"] == ["r1:4", "r1:5", "r2:1"] and doc["facts"]["r2:1"] == {"n": 2, "text": "C - A within soil: +0.04 (95% CI -0.15 to +0.23) t/ha", "what": "C - A within soil", "value": "+0.04",
                                                                                   "low": "-0.15", "high": "+0.23", "interval": "95% CI", "unit": "t/ha"}, doc)
closing_user = m6.seen[4][1]
check("... the closing reads the title, every section's heading and text, the limits the chains' reports give, and the numbers kept; its reply is the opening and the limitations - a "
      "passage (0400), kept a paragraph to an item, each on one line; where a reply lists points all the same, a point to an item",
      closing_user.startswith("TITLE: Regime B ahead of A; C level with A\n\nSECTIONS:\n\n## B is ahead of A\n" + SEC1B + "\n\n## C is level with A\n" + SEC2)
      and "\n\nLIMITS:\n\n=== chain 1 ===\nSix seasons on one site. Repeat on a second site.\n\nNUMBERS:\n- B - A within soil" in closing_user
      and doc["opening"] == "B is ahead of A by +0.55 t/ha [chain 1]; C is level with A [chain 2]."
      and doc["limitations"] == ["Six seasons on one site are all there is [chain 1].", "What stays open is the second site.", "The replay of chain 2 gave other numbers.", "Not every soil was sampled alike."]
      and S.POINT_CHARS == 1500, closing_user[-600:])
check("... the document holds what the page draws it from: the title, the chains by their numbers for its citations, the chains it is written from by their marks, how many chains the "
      "thread had, when, and what its calls cost",
      doc["title"] == OUTLINE["title"] and doc["cites"] == {"1": "r1", "2": "r2", "3": "r3", "5": "r5"} and doc["kept"] == {"key": ["r1"], "supporting": ["r2"]} and doc["chains"] == 4
      and abs(doc["when"] - __import__("time").time()) < 60 and doc["cost"] == 0.01, {k: doc[k] for k in ("cites", "kept", "chains", "cost")})
m7 = Model("# Only a heading", "", "Fine [chain 1].", "OPENING:\nNothing.", "OPENING:\n\nLIMITATIONS:\n")
check("... a section with no text, and an opening without its limitations, is asked for again and then ends on the reason in words; an outline with no section, or nothing kept, is "
      "nothing to write",
      why_not(lambda: S.write(m7, MAT, PICKS, dict(OUTLINE, sections=OUTLINE["sections"][:1]))) == ("The section could not be made: the model's reply could not be read (it is empty).", 2)
      and why_not(lambda: S.write(m7, MAT, PICKS, dict(OUTLINE, sections=OUTLINE["sections"][:1]))) == ("The opening could not be made: the model's reply could not be read (its opening or its limitations are empty).", 2)
      and m7.seen[4][1].endswith(S.AGAIN_TEXT.format(problem="it has no OPENING: and LIMITATIONS: parts"))
      and why_not(lambda: S.write(Model(), MAT, PICKS, {"title": "T", "sections": []})) == (S.NO_SECTION, 0)
      and why_not(lambda: S.write(Model(), MAT, dict(PICKS, chains={}), OUTLINE)) == (S.NOTHING_KEPT, 0), [u[-120:] for s, u, k in m7.seen])
m8 = Model(SEC1B, SEC2, SEC2, CLOSING)
doc8 = S.write(m8, MAT, PICKS, OUTLINE, None, ASKED)
users8 = [u for s, u, k in m8.seen]
_made = lambda d: {k: v for k, v in d.items() if k not in ("when", "cost")}          # noqa: E731
check("write, under the person's instructions (0386): every call - each section, then the opening with the limitations - reads them as its last part; what else it reads is as without "
      "them, and a writing without any reads no such part. They shape the text and add nothing to it: a number that is none of those kept is still sent back - told which, after the "
      "instructions - and marked where it stays; the document is made of the replies as before",
      [s for s, u, k in m8.seen] == [S.PROMPTS["section"]] * 3 + [S.PROMPTS["closing"]] and [u.count(PART) for u in users8] == [1, 1, 1, 1]
      and users8[0].endswith(PART) and users8[1].endswith(PART) and users8[2].endswith(PART + "\n\n" + S.UNKEPT.format(numbers="0.97")) and users8[3].endswith(PART)
      and [u.replace(PART, "") for u in users8] == [sec_users[0], sec_users[2], sec_users[3], closing_user] and not any("INSTRUCTIONS" in u for s, u, k in m6.seen)
      and doc8["flags"] == {"1": ["0.97"]} and _made(doc8) == _made(doc), [u[-170:] for u in users8])
check("the numbers of a text that are none of those kept: a citation of chains and a figure's number aside; a number written as a kept line writes it is kept",
      S.unkept("B leads by +0.55 [chain 12] [chains 3, 14] (Figure 2) (Figures A1 and A2), not 0.61.", ["B - A: +0.55 (95% CI +0.36 to +0.74) t/ha"]) == ["0.61"]
      and S.unkept("From +0.36 to +0.74.", ["B - A: +0.55 (95% CI +0.36 to +0.74) t/ha"]) == [], S.unkept("B leads by +0.55 [chain 12] (Figure 2), not 0.61.", ["+0.55"]))

# ------------------------------------------------------------------------------- a question about the document
def why_value(fn, *args):
    """What a request is refused with, in words; None where it is taken."""
    try:
        fn(*args)
    except ValueError as exc:
        return str(exc)
    return None


RAW = {"passage": "  C is level with A ", "at": 1, "quote": " level\nwith A ", "question": " Level in what sense? ", "tab": "answer", "view": "technical", "more": 1}
asked1 = S.questioned(RAW)
_no = lambda **change: why_value(S.questioned, {**RAW, **change})          # noqa: E731
check("questioned (0387): what the page asks about a passage of the document, as it is kept - the passage as the page finds it again and which of its occurrences, the words selected and "
      "the question, each without the blanks at its ends, and nothing else of the request; it stands in the synthesis, whatever tab the request names. Words selected that are not given "
      "are the passage. What cannot be taken is said in an explanation's words: no passage, no occurrence, a passage too long, no question, a request that is no object",
      asked1 == {"tab": "synthesis", "view": "", "passage": "C is level with A", "at": 1, "quote": "level\nwith A", "question": "Level in what sense?"}
      and S.questioned({**RAW, "quote": None})["quote"] == "C is level with A"
      and [_no(passage=" "), _no(at="1"), _no(at=-1), _no(at=True)] == [explain.NO_PLACE] * 4 and _no(passage="x" * 8001) == explain.TOO_LONG and _no(question=" ") == explain.NO_QUESTION
      and why_value(S.questioned, None) == explain.NO_PLACE, asked1)
RECORD = {"picks": PICKS, "document": doc}
DOC_READ = ("# Regime B ahead of A; C level with A\n\nB is ahead of A by +0.55 t/ha [chain 1]; C is level with A [chain 2].\n\n## 1. B is ahead of A\n" + SEC1B + "\n\n## 2. C is level with A\n" + SEC2
            + "\n\n## Limitations and open questions\nSix seasons on one site are all there is [chain 1].\n\nWhat stays open is the second site.\n\nThe replay of chain 2 gave other numbers.\n\nNot every soil was sampled alike.")
NUMS_READ = ("- B - A within soil: +0.55 (95% CI +0.36 to +0.74) t/ha (chain 1)\n- B - A on clay: +0.81 (95% CI +0.49 to +1.13) t/ha (chain 1)\n"
             "- C - A within soil: +0.04 (95% CI -0.15 to +0.23) t/ha (chain 2)")
CHAINS_READ = ("=== chain 1 (key) ===\nQUESTION: Does regime B raise yield over regime A once soil type is taken into account?\nFOUND: Regime B gives more grain than A on the same soil\n"
               "IN SHORT: On the same soil, regime B gives 0.55 t/ha more grain than regime A, with a range from 0.36 to 0.74.\nLIMITS: Six seasons on one site. Repeat on a second site.\n\n"
               "=== chain 2 (supporting) ===\nFOLLOWS: chain 1\nQUESTION: And how does regime C compare with A on the same footing?\nFOUND: Regime C is level with regime A\n"
               "IN SHORT: The gap is 0.04 t/ha; its range takes in zero.")
m10 = Model(("It means the gap takes in zero [chain 2].", {"cost": 0.0031}))
said1 = S.answer(m10, MAT, RECORD, asked1)
sys10, user10, kw10 = m10.seen[0]
check("answer: one call - the ask part of the instructions, at a lowered effort - that reads the document as its reader has it - the title, the opening, the sections under their numbers, "
      "the limitations under the page's own heading, a paragraph each -, the numbers it keeps each with its chain, the chains it is written from - key, then supporting: each the chain it followed, its question, what it found, "
      "its report's first part and, where it gave any, its limits -, where the passage stands, the words selected and the question. The exchange as it is kept: what was asked, the "
      "answer, what the call cost, when",
      len(m10.seen) == 1 and sys10 == S.PROMPTS["ask"] and kw10.get("effort") == S.EFFORT and S.LIMITS_HEAD == "Limitations and open questions"
      and user10 == "DOCUMENT:\n" + DOC_READ + "\n\nNUMBERS:\n" + NUMS_READ + "\n\nCHAINS:\n\n" + CHAINS_READ + "\n\nWHERE: in the synthesis\n\nPASSAGE:\nlevel\nwith A\n\nASKED:\nLevel in what sense?"
      and {k: v for k, v in said1.items() if k != "when"} == {**asked1, "answer": "It means the gap takes in zero [chain 2].", "cost": 0.0031} and abs(said1["when"] - time.time()) < 60, user10)
asked2 = S.questioned({"passage": "C is level with A", "at": 1, "quote": "zero", "question": "Why zero?"})
m11 = Model("Because the range runs from below zero to above it.")
said2 = S.answer(m11, [c for c in MAT if c["id"] != "r2"], dict(RECORD, asked=[said1]), asked2)
user11 = m11.seen[0][1]
check("... a question asked later reads what was asked about the document before - the conversation, named this document's - and, at a passage asked about before, says so by that "
      "question's number; a chain that is no longer on record is left out of what it reads",
      ("\n\nCONVERSATION (what the person asked about this document before, oldest first):\n[1] Selected in the synthesis: level with A\n    Asked: Level in what sense?\n"
       "    You answered: It means the gap takes in zero [chain 2].\n\nWHERE: at the passage of [1] again\n\nPASSAGE:\nzero\n\nASKED:\nWhy zero?") in user11
      and user11.endswith("ASKED:\nWhy zero?") and "=== chain 2" not in user11 and "=== chain 1 (key) ===" in user11 and said2["answer"].startswith("Because the range"), user11[-700:])
m12 = Model("", "  ")
check("... no answer to keep: a thread with no document written, and a document asked about as often as one may be, are said so and no call is made; an empty reply is asked for once "
      "more - in an explanation's words, which ask for the answer -, and empty twice it ends on the reason, the calls counted",
      why_not(lambda: S.answer(Model(), MAT, {"picks": PICKS}, asked1)) == ("This thread has no synthesis written: there is nothing to ask about.", 0)
      and why_not(lambda: S.answer(Model(), MAT, dict(RECORD, asked=[said1] * explain.EXCHANGES), asked1)) == (S.ASKED_OUT, 0)
      and S.ASKED_OUT == "This synthesis was asked about 100 times, and that is the most."
      and why_not(lambda: S.answer(m12, MAT, RECORD, asked1)) == ("No explanation was written: the model's reply could not be used (it is empty).", 2)
      and m12.seen[1][1] == m12.seen[0][1] + "\n\nYour last reply could not be read: it is empty. Reply with the answer and nothing else.", [u[-90:] for s, u, k in m12.seen])

# ------------------------------------------------------------------------------- a text changed by hand
WAS = json.dumps(doc, sort_keys=True)
_ed = lambda part, section, text, of=doc, as_of=None: S.edited(of, part, section, text, of.get("edited") or of["when"] if as_of is None else as_of)          # noqa: E731
_but = lambda d, *keys: {k: v for k, v in d.items() if k not in keys + ("edited", "flags")}          # noqa: E731
_DRAWS = [dict(doc["sections"][0], text="By 4,250 draws, 0.9 [chain 1] (Figure 1)."), dict(doc["sections"][1], text="Level.")]
check("the numbers of the document's texts that are none of those kept (0389: one function of the document, the writing's and an edit's): by text - a section's under its place, the "
      "opening's and the limitations' together under closing -, a text with none not named; a number the caption of one of its plots holds is none to mark. What the writing marked is "
      "what the document says of itself",
      S.flagged(doc) == doc["flags"] == {"1": ["0.97"]} and S.flagged(doc8) == doc8["flags"]
      and S.flagged(dict(doc, opening=doc["opening"] + " A lead of 0.61.", limitations=doc["limitations"] + ["A gap of 7.77 was not seen."])) == {"1": ["0.97"], "closing": ["0.61", "7.77"]}
      and S.flagged(dict(doc, sections=_DRAWS)) == {"0": ["0.9", "4250"]}
      and S.flagged(dict(doc, sections=_DRAWS, plots={**doc["plots"], "r1:2": dict(doc["plots"]["r1:2"], caption="The gap resampled 4,250 times")})) == {"0": ["0.9"]}, S.flagged(dict(doc, sections=_DRAWS)))
e_title, e_head, e_open = _ed("title", None, "  B leads;\n C does not "), _ed("heading", 1, " C matches\tA "), _ed("opening", None, "\n By hand [chain 1]. \n")
e_text, e_points = _ed("section", 0, " One.\n\nTwo. "), _ed("limitations", None, "- One site.\n\n* Six   seasons.\n-0.15 is the lower end.\n• ")
check("edited (0389): the document with one of its texts as the person changed it by hand - the title and a section's heading on one line; the opening and a section's text without the "
      "blanks at their ends, a blank line in one as typed; the limitations a point a line, the mark of a list before one dropped - not the minus of a number -, a line of blanks no "
      "point. Nothing else of the document changes, and the document it was made from is left as it was. A text is cut where a written one is",
      e_title["title"] == "B leads; C does not" and _but(e_title, "title") == _but(doc, "title")
      and e_head["sections"] == [doc["sections"][0], dict(doc["sections"][1], heading="C matches A")] and _but(e_head, "sections") == _but(doc, "sections")
      and e_open["opening"] == "By hand [chain 1]." and _but(e_open, "opening") == _but(doc, "opening")
      and e_text["sections"] == [dict(doc["sections"][0], text="One.\n\nTwo."), doc["sections"][1]] and _but(e_text, "sections") == _but(doc, "sections")
      and e_points["limitations"] == ["One site.", "Six seasons.", "-0.15 is the lower end."] and _but(e_points, "limitations") == _but(doc, "limitations")
      and json.dumps(doc, sort_keys=True) == WAS and "edited" not in doc and S.EDITED == ("title", "opening", "heading", "section", "limitations")
      and [len(_ed("title", None, "x" * 300)["title"]), len(_ed("heading", 0, "y" * 300)["sections"][0]["heading"]), len(_ed("opening", None, "z" * 13000)["opening"]),
           len(_ed("section", 1, "z" * 13000)["sections"][1]["text"]), sum(map(len, _ed("limitations", None, "\n".join(["p" * 999] * 13))["limitations"]))]
      == [S.TITLE_CHARS, S.HEADING_CHARS, S.TEXT_CHARS, S.TEXT_CHARS, 11988], (e_title["title"], e_head["sections"][1], e_points["limitations"]))
e_none, e_one = _ed("section", 1, "C is level with A [chain 2]."), _ed("opening", None, doc["opening"] + " A lead of 0.61.")
e_two = _ed("title", None, "By hand", of=e_one)
check("... the numbers are marked afresh: one typed that is none of the numbers kept is marked under its text - the opening's and the limitations' under closing -, and one taken out is "
      "marked no more. The document says when it was edited, and the next edit is of the document as that one left it. A text sent as it stands - its blanks, its list marks aside - "
      "changes nothing: the document as it was, no day of an edit",
      e_none["flags"] == {} and e_one["flags"] == {"1": ["0.97"], "closing": ["0.61"]} and _ed("limitations", None, "\n".join(doc["limitations"]) + "\nA lead of 0.61.")["flags"] == {"1": ["0.97"], "closing": ["0.61"]}
      and abs(e_one["edited"] - time.time()) < 60 and e_two["title"] == "By hand" and e_two["opening"] == e_one["opening"] and e_two["edited"] >= e_one["edited"] and e_two["flags"] == e_one["flags"]
      and _ed("title", None, " " + doc["title"] + "\n") is doc and _ed("limitations", None, "\n".join("- " + p for p in doc["limitations"]) + "\n\n") is doc
      and _ed("section", 0, doc["sections"][0]["text"] + " ") is doc and _ed("heading", 1, doc["sections"][1]["heading"]) is doc, (e_none["flags"], e_one["flags"]))
_why = lambda *args: why_value(S.edited, *args)          # noqa: E731
check("... what cannot be kept is said, in words for the person: a thread with no document written; a document that has changed since the page read it - written again, or edited "
      "elsewhere: the text is not laid over it -; a text that is none of the document's - no such text, a section that is not there or is not named by its place, a text that is no "
      "text -; a text left empty, the limitations left without a point",
      _why(None, "title", None, "T", 1) == _why({"picks": 1}.get("document"), "title", None, "T", None) == "This thread has no synthesis written: there is nothing to edit."
      and [_why(doc, "title", None, "T", doc["when"] + 1), _why(doc, "title", None, "T", None), _why(e_one, "title", None, "T", doc["when"])] == [S.CHANGED] * 3
      and S.CHANGED == "The synthesis has changed since this page read it. Close it and open it again."
      and [_why(doc, *bad, doc["when"]) for bad in (("numbers", None, "T"), ("section", 2, "T"), ("section", -1, "T"), ("section", "0", "T"), ("heading", True, "T"), ("heading", None, "T"),
                                                    ("title", None, 7), ("opening", None, None), ("limitations", None, ["a point"]))] == [S.NO_TEXT] * 9
      and S.NO_TEXT == "The synthesis has no such text to edit."
      and [_why(doc, *bad, doc["when"]) for bad in (("title", None, " \n "), ("heading", 0, ""), ("opening", None, "  "), ("section", 0, "\n"), ("limitations", None, "- \n\n• "))] == [S.LEFT_EMPTY] * 5
      and S.LEFT_EMPTY == "A text of the synthesis cannot be left empty.", [_why(doc, "section", 2, "T", doc["when"]), _why(doc, "title", None, " ", doc["when"])])

# ------------------------------------------------------------------------------- as it is kept
work = tempfile.mkdtemp(prefix="synthesis_")
store = S.SynthesisStore(os.path.join(work, "user"))           # a user's storage inside the folder of the test: an id that climbs out lands in it
store.write("17", {"picks": PICKS, "document": doc})
store.keep_figures("17", {"r1:1": {"json": "{}"}})
store.write("18", {"picks": PICKS})
check("the store: a thread's record and its plots, each a file of its own under syntheses/; a thread with none reads as empty; the library is told when a synthesis was written and its "
      "title, and of a thread with marks only, nothing",
      store.read("17") == json.loads(json.dumps({"picks": PICKS, "document": doc})) and store.figures("17") == {"r1:1": {"json": "{}"}} and store.read("99") == store.figures("99") == {}
      and store.written("17") == {"when": doc["when"], "title": doc["title"]} and store.written("18") is None and store.written("99") is None
      and sorted(os.listdir(os.path.join(work, "user", "syntheses"))) == ["17.figures.json", "17.json", "18.json"] and store.threads() == ["17", "18"], sorted(os.listdir(os.path.join(work, "user", "syntheses"))))
store.write("../../x", {"a": 1})
check("... a thread's id is kept to its letters, digits and dashes - nothing outside the folder is written -; a record that is not one reads as empty; removing takes the plots too and "
      "says whether there was a synthesis",
      os.path.exists(os.path.join(work, "user", "syntheses", "x.json")) and not os.path.exists(os.path.join(work, "x.json"))
      and (open(os.path.join(work, "user", "syntheses", "18.json"), "w").write("[1, 2]") and store.read("18") == {})
      and store.remove("17") is True and store.remove("17") is False and store.read("17") == store.figures("17") == {} and store.threads() == ["18", "x"], store.threads())
FIG = {"json": '{"data": []}'}
PNG = {"png": "data:image/png;base64,iVBORw0KGgo="}
sent = {"r1:1": FIG, "r1:2": PNG, "r2:1": {"png": "http://elsewhere/x.png"}, "r9:9": FIG, "r1:3": "x"}
check("the plots kept with the document: those the page sent that the document shows - a figure as the page holds it, or a picture of its own -; another kind is not kept, nor more than "
      "the limit in all",
      S.figures_of(sent, doc) == {"r1:1": FIG, "r1:2": PNG} and S.figures_of(None, doc) == {}
      and len(S.figures_of({"r1:1": {"json": "x" * (S.FIGURES_CHARS - 5)}, "r1:2": {"json": "y" * 10}}, doc)) == 1, S.figures_of(sent, doc))

# ------------------------------------------------------------------------------- the seat and the usage
template = json.load(open(os.path.join(ROOT, "web_app", "LLM_CONFIG_template.json"), encoding="utf-8"))
sample = json.load(open(os.path.join(ROOT, "LLM_CONFIG_sample.json"), encoding="utf-8"))
groups = {g: [s["agent"] for s in seats] for g, seats in template.items() if g.endswith("_agent_configs")}
details = lambda seats, name: next(s["details"] for s in seats if s["agent"] == name)          # noqa: E731
check("the seat: in each of the template's four levels and in the sample, once, after the Rewriter's and with its model; usage names its calls' chain a thread's synthesis",
      len(groups) == 4 and all(names.count("Synthesis") == 1 and names[names.index("Rewriter") + 1] == "Synthesis" for names in groups.values())
      and all(details(template[g], "Synthesis") == details(template[g], "Rewriter") for g in groups)
      and details(sample["agent_configs"], "Synthesis") == details(sample["agent_configs"], "Rewriter")
      and '"Synthesis": ("synthesis", "A thread\'s synthesis")' in open(os.path.join(ROOT, "web_app", "usage_routes.py"), encoding="utf-8").read(), groups)

shutil.rmtree(work, ignore_errors=True)
print(f"\n{len(passed)} passed, {len(failed)} failed")
sys.exit(1 if failed else 0)
