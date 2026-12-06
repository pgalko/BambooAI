"""The report of a finished analysis changed by hand (analyst/edit.py; the Answer tab's Edit, 0390): what the guards
say of a report as it reads, as one function of the record (session.checks()) - of the report the analyst wrote and of
one a person changed -; the report as the page draws it and changes it, each version's own text apart from the lines
under it; a version as the person left it, kept: the guards' lines written again, the session's other lines as they
stood, the title one for both versions, the stamp. No model and no network. The instance's step and the routes are in
test_app_path.py, the page in test_edit.js and tests/e2e/test_stack.py. An invented field trial."""
import inspect
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [HERE, ROOT]

from analyst import edit, session, sources                       # noqa: E402
from analyst.notebook import Notebook, Run, Turn                 # noqa: E402

passed, failed = [], []


def check(name, cond, detail=""):
    (passed if cond else failed).append(name)
    print(("  ok   " if cond else "  FAIL ") + name + ("" if cond else f"  <- {detail}"))


def why_not(fn):
    """The reason a call gives for taking nothing; None where it takes."""
    try:
        fn()
    except ValueError as exc:
        return str(exc)
    return None


def cell(no, printed):
    return Turn(kind="cell", code=f"# cell {no}", cell_no=no, stdout=printed)


TITLE = "Regime B gives more grain than regime A"
OPENING = "On the same soil, regime B gives +0.57 t/ha more grain than regime A, with a range from +0.38 to +0.76 [cell 1]."
BY_SOIL = "## By soil type\n\nThe lead is widest on clay, +0.81 t/ha [cell 2]."
FIGURES = "## Figures\n\n- [fig 3] Yield by regime and soil type"
OWN = f"# {TITLE}\n\n{OPENING}\n\n{BY_SOIL}\n\n{FIGURES}\n"
NOT_DRAWN, REPLAY = "The figures were not drawn: the cell failed.", "Replay reproduced the cited results in a fresh run (2 cells, 4 numbers)."
CHECK = lambda *numbers: f"CHECK: {len(numbers)} number(s) in this report were not printed by any cell ({', '.join(numbers)}). Treat them as unverified."      # noqa: E731
PLAIN = f"# {TITLE}\n\nRegime B gives about half a tonne more grain per hectare: +0.57 t/ha."


def thread(report=OWN, under=(NOT_DRAWN, REPLAY), **more):
    """A thread of one finished analysis: two cells that printed the report's numbers, the report with the session's lines under it."""
    nb = Notebook("t1")
    run = Run(id="r1", parent=None, question="Does regime B raise yield over regime A?", title=TITLE, status="answered",
              report=report + session.under(under), report_end=len(report),
              turns=[cell(1, "B - A within soil: +0.57 (95% CI +0.38 to +0.76) t/ha"), cell(2, "B - A on clay: +0.81 t/ha"), Turn(kind="report", text=report)], **more)
    nb.runs[run.id] = run
    return nb, run


# ---------------------------------------------------------------------------------------------- the guards' lines
nb, run = thread()
check("under(): the lines that stand under a report, each a quoted paragraph of its own; a line that says nothing is none",
      session.under(["one", "", "two"]) == "\n\n> one\n\n> two" and session.under([]) == "" and session.under([""]) == "", session.under(["one", "", "two"]))
check("checks(): what the guards say of a report as it reads - nothing, four times over, of one whose numbers the cells of the path printed",
      session.checks(nb, run, OWN) == ["", "", "", ""], session.checks(nb, run, OWN))
typed = OWN + "\nAbout 12 % more, or 0.6 t/ha in round numbers; 7.25 on loam."
check("... a number no cell printed is named in the first line, as the analyst's would be: one that a printed number rounds to is none",
      session.checks(nb, run, typed) == [CHECK("12", "7.25"), "", "", ""], session.checks(nb, run, typed))
cited = OWN + "\nThe field notes say 14 plots were lost [D1.2], and [C.9] agrees."
read = {"D1.2": "Of the plots, 14 were lost to flooding."}
units = [session.checks(nb, run, cited)[:2], session.checks(nb, run, cited, read.get)[:2], session.checks(nb, run, cited, {**read, "C.9": "Agreed."}.get)[:2]]
check("... a passage the report cites is read with what the host gives for it: a number it carries is no number unprinted, and a passage that is not there to be read is named in the second "
      "line - without a host, every one",
      units[0][0] == CHECK("14") and units[0][1].startswith("CHECK: 2 cited passage(s) are not in ") and "[D1.2], [C.9]" in units[0][1]
      and units[1][0] == "" and units[1][1].startswith("CHECK: 1 cited passage(s) is not in the context loaded: [C.9].") and units[2] == ["", ""], units)
nb_d, run_d = thread()
run_d.turns.insert(2, Turn(kind="review", text="R1", checked=[{"cell": 2, "ok": False}]))
nb_b, run_b = thread(brief={"question": "Does B raise yield?", "expects": "B is higher"})
answered = OWN + "\n## Against the brief\n\n- Expected: met - B is higher.\n"
lines_b = [session.checks(nb_b, run_b, OWN)[3], dict(run_b.brief_outcome), session.checks(nb_b, run_b, answered)[3], run_b.brief_outcome["expected"]]
check("... a cited cell whose RESULT line a review disputed is named in the third; a brief the report does not answer in the fourth - and what the report says against its brief is kept on the "
      "run, each time it is read",
      session.checks(nb_d, run_d, OWN)[2] == "CHECK: this report cites cell 2, whose RESULT line the review R1 found does not describe its code. Treat what it quotes from there as unverified."
      and session.checks(nb_d, run_d, OWN.replace(" [cell 2]", ""))[2] == "" and lines_b[0] == session.BRIEF_UNANSWERED and lines_b[1]["stated"] is False
      and lines_b[2] == "" and lines_b[3] == "met", (session.checks(nb_d, run_d, OWN), lines_b))
src = inspect.getsource(session)
check("the session ends a report with these lines, and holds no guard of its own beside them: the numbers, the passages, the disputed cells and the brief are read in one place; the plain "
      "version's line stands under it the same way",
      src.count("rep.guard_technical(") == src.count("rep.guard_units(") == src.count("BRIEF_UNANSWERED if ") == 1
      and "said = checks(self.nb, run, report_text, self.unit_text)\n        run.report = report_text + under(said + [figures_note])" in inspect.getsource(session.Session._finish)
      and "run.report += under([line])" in inspect.getsource(session.Session._finish) and "run.rewrite = plain + under([rep.guard_rewrite(plain, report_text)])" in inspect.getsource(session.rewrite)
      and src.count('f"\\n\\n> ') == 1, None)

# ---------------------------------------------------------------------------------------------- the report, as the page draws it and changes it
nb, run = thread()
run.turns.insert(0, Turn(kind="search", stdout="no pages"))
seen = edit.view(nb, run)
check("view(): the report as the page draws it and changes it - the technical report's own text, which Edit opens, and the lines the session put under it, which it does not; no plain version "
      "where none was written; never changed by hand; the title and the pages cited, for the report's head",
      seen == {"technical": {"text": OWN, "under": "\n\n> " + NOT_DRAWN + "\n\n> " + REPLAY}, "plain": None, "edited": None, "title": TITLE, "sources": []}
      and seen["technical"]["text"] + seen["technical"]["under"] == run.report, seen)
run.rewrite = PLAIN + session.under(["CHECK: 1 number(s) in the plain-language version do not appear in the technical report (0.6)."])
old = Run(id="r0", parent=None, question="q", status="answered", report=OWN + session.under([CHECK("12"), REPLAY]), turns=[cell(1, "x")])      # made before the session kept where its report ends
nb.runs["r0"] = old
own_quote = Run(id="r9", parent=None, question="q", status="answered", report="A report.\n\n> A line of its own, quoted.", report_end=len("A report.\n\n> A line of its own, quoted."))
check("... a plain version with its own text and the guard's line under it; a run made before the session kept the place has its report end where its last quoted lines begin; a report that "
      "ends on a quoted line of its own keeps it as its own",
      edit.view(nb, run)["plain"] == {"text": PLAIN, "under": "\n\n> CHECK: 1 number(s) in the plain-language version do not appear in the technical report (0.6)."}
      and edit.view(nb, old)["technical"] == {"text": OWN, "under": "\n\n> " + CHECK("12") + "\n\n> " + REPLAY}
      and edit.view(Notebook("t9"), own_quote)["technical"] == {"text": "A report.\n\n> A line of its own, quoted.", "under": ""}, (edit.view(nb, run)["plain"], edit.view(nb, old)["technical"]))
DIGEST = sources.CLAIMS_HEAD + "\n- Plots on loam yield 3.2 t/ha elsewhere. [1]\n\n" + sources.SOURCES_HEAD + "\n[1] Designing plot trials - https://trials.example.org/design"
nb_w, run_w = thread()
run_w.turns.insert(0, Turn(kind="search", stdout=DIGEST))
web = OWN + "\nElsewhere, plots on loam yield 3.2 t/ha [1]; here they yield 4.4 t/ha."
edit.apply(nb_w, run_w, "technical", web, None)
check("a report that cites a page a search of its path found: the pages it cites are given for its head, as the page draws them - changed by hand, the report cites what it now cites; a "
      "number the search tied to that page is no number unprinted, and the guards' line says that it looked there too",
      edit.view(nb_w, run_w)["sources"] == [{"n": 1, "title": "Designing plot trials", "url": "https://trials.example.org/design", "host": "trials.example.org"}]
      and edit.view(*thread())["sources"] == []
      and run_w.report == web.strip() + session.under(["CHECK: 1 number(s) in this report were not printed by any cell or given with a source by a search (4.4). Treat them as unverified.", NOT_DRAWN, REPLAY]),
      (edit.view(nb_w, run_w)["sources"], run_w.report[-260:]))
states = [Run(id="a", parent=None, question="q", status=s, report=r) for s, r in (("answered", "A report."), ("asked", "A report."), ("answered", " \n"), ("stopped", "A report."), ("framing", ""))]
check("reported(): a finished analysis with a report - not one that asked, was stopped, has none, or is none", [edit.reported(r) for r in states] + [edit.reported(None)] == [True, False, False, False, False, False], None)

# ---------------------------------------------------------------------------------------------- a version as the person left it
nb, run = thread()
before = (run.report, run.report_end, run.title, run.edited)
BY_HAND = OPENING.replace("+0.57 t/ha more grain", "about 12 % more grain, +0.57 t/ha,")
mine = OWN.replace(OPENING, BY_HAND)
changed = edit.apply(nb, run, "technical", "\n" + mine + "\n\n", None)
after1 = (run.report, run.report_end, run.title, run.edited)
check("apply(): the technical report as the person left it - without the space around it - is the run's report from then on. The guards read it again: the number typed by hand that no cell "
      "printed is named under it; the session's other lines - the figures', the replay's - stand after that as they stood. The run says when it was changed",
      changed is True and run.report == mine.strip() + session.under([CHECK("12"), NOT_DRAWN, REPLAY]) and run.report_end == len(mine.strip()) and run.title == TITLE
      and before[3] == 0 and abs(run.edited - __import__("time").time()) < 5 and edit.view(nb, run)["edited"] == run.edited and edit.view(nb, run)["technical"]["text"] == mine.strip(), after1)
late = why_not(lambda: edit.apply(nb, run, "technical", mine + "\nMore.", None))
stale = why_not(lambda: edit.apply(nb, run, "technical", mine + "\nMore.", run.edited - 1))
check("... the page says which report it read: one changed since is not changed again from an older reading - the reason is said, and nothing is taken",
      late == stale == edit.CHANGED and (run.report, run.report_end, run.title, run.edited) == after1, (late, stale))
same = edit.apply(nb, run, "technical", "  " + mine + " \n", run.edited)
check("... a text sent as it stands changes nothing: the report is not marked as edited again", same is False and (run.report, run.report_end, run.title, run.edited) == after1, same)
stamp = run.edited
fixed = edit.apply(nb, run, "technical", OWN.replace(OPENING, OPENING + " That is a clear lead."), stamp)
check("... changed again - the number taken out - the guards' line is gone: the lines under the report are written for the report as it reads, never added to",
      fixed is True and run.report == OWN.strip().replace(OPENING, OPENING + " That is a clear lead.") + session.under([NOT_DRAWN, REPLAY]) and run.edited >= stamp and run.report.count("CHECK:") == 0, run.report[-260:])
nb, run = thread(report=OWN, under=(CHECK("99"), NOT_DRAWN))
run.report += session.under([REPLAY])
edit.apply(nb, run, "technical", OWN + "\nOn sand, 3.5 t/ha.", 0)
check("... the guards' lines of the report the analyst wrote go with the text they were written for - here one that named a number - whatever stood there; the stamp of a report never "
      "changed by hand is nothing, or zero",
      run.report == (OWN + "\nOn sand, 3.5 t/ha.").strip() + session.under([CHECK("3.5"), NOT_DRAWN, REPLAY]), run.report[-300:])
nb, run = thread()
retitled = edit.apply(nb, run, "technical", OWN.replace(TITLE, "Regime B is ahead on every soil but sand"), None)
untitled = thread()
edit.apply(untitled[0], untitled[1], "technical", OWN.replace(f"# {TITLE}\n\n", ""), None)
check("... the title is the report's first line: changed there, it is the run's; taken out, the run has none", retitled and run.title == "Regime B is ahead on every soil but sand" and untitled[1].title == "",
      (run.title, untitled[1].title))
nb, run = thread()
run.report_end = 0                                                # a run made before the session kept where its report ends
edit.apply(nb, run, "technical", OWN + "\nIn all, 96 plots.", None)
check("... a report of a run made before the session kept where it ends is changed the same way: its last quoted lines are the session's, and stay; where it ends is kept from then on",
      run.report == (OWN + "\nIn all, 96 plots.").strip() + session.under([CHECK("96"), NOT_DRAWN, REPLAY]) and run.report_end == len((OWN + "\nIn all, 96 plots.").strip()), run.report[-300:])
nb, run = thread()
doc = OWN + "\nThe field notes say 14 plots were lost [D1.2]."
edit.apply(nb, run, "technical", doc, None, unit_text=read.get)
check("... what the host can read of a cited passage is read: a number it carries is none unprinted", run.report == doc.strip() + session.under([NOT_DRAWN, REPLAY]), run.report[-300:])

# the plain version
nb, run = thread()
run.rewrite = PLAIN
no_plain = thread()
refused = [why_not(lambda: edit.apply(no_plain[0], no_plain[1], "plain", "Plain.", None)), why_not(lambda: edit.apply(nb, run, "simplified", "Plain.", None)),
           why_not(lambda: edit.apply(nb, run, "technical", ["a"], None)), why_not(lambda: edit.apply(nb, run, "technical", " \n ", None)),
           why_not(lambda: edit.apply(nb, run, "plain", "x" * (edit.CHARS + 1), None)), why_not(lambda: edit.apply(nb, states[1], "technical", "x", None)),
           why_not(lambda: edit.apply(nb, None, "technical", "x", None))]
check("... nothing is taken, and the reason is said: of a plain version where none was written, of a version that is none, of what is no text, of a report left empty, of one too long to "
      "keep, of an analysis that has no report - or is not on the record",
      refused == [edit.NO_VERSION, edit.NO_VERSION, edit.NO_VERSION, edit.LEFT_EMPTY, edit.TOO_LONG, edit.NOT_REPORTED, edit.NOT_REPORTED] and run.edited == 0 and run.rewrite == PLAIN, refused)
plain_by_hand = PLAIN.replace("+0.57 t/ha", "+0.57 t/ha, or 95 bags")
report_before = run.report
took = edit.apply(nb, run, "plain", plain_by_hand + "\n", None)
check("the plain version as the person left it is the run's from then on, and the technical report stands as it stood. Its guard reads it against the report again: a number the report does "
      "not have is named under it. The run says when it was changed - one stamp for both versions",
      took is True and run.rewrite == plain_by_hand + session.under(["CHECK: 1 number(s) in the plain-language version do not appear in the technical report (95)."]) and run.report == report_before
      and run.edited > 0 and edit.view(nb, run)["plain"]["text"] == plain_by_hand, run.rewrite[-200:])
stamp = run.edited
edit.apply(nb, run, "plain", plain_by_hand.replace(", or 95 bags", ""), stamp)
check("... changed again - the number taken out - its line is gone", run.rewrite == PLAIN and run.edited >= stamp, run.rewrite[-160:])
edit.apply(nb, run, "technical", OWN.replace("+0.57", "+0.58").replace(TITLE, "Regime B leads"), run.edited)
check("the title is one for both versions: changed in the technical report, the plain version opens with it too - and its guard reads the plain version against the report as it now reads: "
      "a number the report no longer has is named under it",
      run.title == "Regime B leads" and run.rewrite == PLAIN.replace(TITLE, "Regime B leads") + session.under(["CHECK: 1 number(s) in the plain-language version do not appear in the technical report (0.57)."])
      and run.report.startswith("# Regime B leads\n\n") and CHECK("0.58") in run.report, (run.title, run.rewrite[-200:]))
edit.apply(nb, run, "plain", "# B is ahead of A\n\nRegime B gives more grain: +0.58 t/ha.", run.edited)
check("... changed in the plain version, it is the technical report's first line and the run's title too; the report's own text is otherwise as it stood, its guards' lines written again",
      run.title == "B is ahead of A" and run.rewrite == "# B is ahead of A\n\nRegime B gives more grain: +0.58 t/ha." and run.report.startswith("# B is ahead of A\n\nOn the same soil")
      and run.report[:run.report_end] == OWN.strip().replace("+0.57", "+0.58").replace(TITLE, "B is ahead of A") and run.report.endswith(session.under([CHECK("0.58"), NOT_DRAWN, REPLAY])), (run.title, run.report[:80]))
edit.apply(nb, run, "plain", "Regime B gives more grain: +0.58 t/ha.", run.edited)
check("... a plain version left without a title opens with the report's again: the two read under one title", run.rewrite == "# B is ahead of A\n\nRegime B gives more grain: +0.58 t/ha." and run.title == "B is ahead of A", run.rewrite)
nb, run = thread(brief={"question": "Does B raise yield?", "expects": "B is higher"}, report=answered, under=(REPLAY,))
session.checks(nb, run, answered)
edit.apply(nb, run, "technical", answered.replace("- Expected: met - B is higher.", "- Expected: not met - B is level."), None)
check("a report under a brief: what it says against the brief is read again with the rest - the run keeps the verdict as it now reads", run.brief_outcome["expected"] == "not met" and "CHECK:" not in run.report,
      (run.brief_outcome, run.report[-200:]))
check("the module's words, as the page shows them: plain sentences that say what to do", edit.CHANGED == "The report has changed since this page read it. Cancel, then select the text and press Edit again."
      and edit.NOT_REPORTED == "This analysis has no report: there is nothing to edit." and edit.LEFT_EMPTY == "The report cannot be left empty." and edit.VERSIONS == ("technical", "plain"), None)

print(f"\n{len(passed)} passed, {len(failed)} failed")
sys.exit(1 if failed else 0)
