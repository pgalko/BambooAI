# ---- the reviewer (2026-10-05): its own prompt and input, no actions; its review rides in the analyst's next prompts; a REPORT
# ---- verdict binds. No review follows the report (2026-11-28): the script's third review is there to be left unasked for
from analyst.session import REVIEWER, parse_review
REVIEWS_SCRIPT = ["###REVIEW###\n- The question requires: B against A with an interval.\n- Established: the means [cell 1].\n- Checked: cell 2 - computes the mean difference B vs A for 20 subjects; matches its line\n- Checked: cell 1 - the same, step 1; matches its line\n- Most consequential problem: no interval yet.\n- Verdict: TEST bootstrap the difference by subject\n- Re-check: cell 1",
                  "###REVIEW###\n- **The question requires:** B against A with an interval.\n- **Established:** the difference and its interval [cell 3].\n- **Checked:** cell 4 - computes the step-4 difference; matches its line\n- **Checked:** cell 3 - computes the difference with its interval; matches its line\n- **Most consequential problem:** none\n- **Verdict:** **REPORT** the comparison is made and its uncertainty stated",
                  "###REVIEW###\n- The question requires: B against A with an interval.\n- Established: +1.5 (CI 0.2 to 2.8) [cell 3].\n- Most consequential problem: the difference by sex was not examined.\n- Verdict: TEST the difference by sex"]
rv_calls, an_prompts, rv_starts, rv_ends, hints_seen = [], [], [], [], []
rv_i = {"n": 0}
def review_llm(system, user, **hints):
    hints_seen.append(dict(hints))
    if system.startswith("You are drawing the figures"): return "NONE", {"cost": 0}
    if system.startswith("You are the reviewer"):
        rv_calls.append((system, user, dict(hints))); i_ = rv_i["n"]; rv_i["n"] += 1
        return REVIEWS_SCRIPT[min(i_, len(REVIEWS_SCRIPT) - 1)], {"cost": 0.002}
    an_prompts.append((user, dict(hints)))
    if "this turn is the report" in user:
        return act6("REPORT\n## r\n\nB is higher [cell 3]."), {"cost": 0.001}
    return act6(f"CELL\n```python\ne = 1.5\nRESULT('B vs A step {len(an_prompts)}, 20 subjects', e, e - 1.3, e + 1.3, 'units', 'B higher')\n```"), {"cost": 0.001}
k9 = PersistentKernel(df=df); nb9 = Notebook("t9")
s9 = Session(k9, nb9, review_llm, emit=lambda ev: rv_starts.append(ev) if ev.get("type") == "turn_start" else (rv_ends.append(ev) if ev.get("type") == "turn_end" else None), data_description="d")
try:
    r9 = s9.run("is B higher than A", budget=Budget(turns=12, dollars=1.0, review_every=2))
finally:
    k9.cleanup()
an_tasks = [ln for u, _ in an_prompts for ln in u.splitlines() if ln.startswith("TASK:")]
check("review: one call per review (2026-10-06: no SHOW rounds), on the reviewer's own prompt as review=True; no analyst turn is review=True",
      len(rv_calls) == 2 and all(sy == REVIEWER and h.get("review") is True for sy, _, h in rv_calls) and not any(h.get("review") for _, h in an_prompts),
      ([h for _, _, h in rv_calls], [h for _, h in an_prompts]))
check("review: reviews come after every 2nd turn and are not turns - the analyst's task lines run 1 to 5 without a gap",
      [t.split(";")[0] for t in an_tasks] == [f"TASK: turn {k}" for k in (1, 2, 3, 4, 5)], an_tasks)
u1 = rv_calls[0][1]
check("review: the first review's input - the question, the ledger, no earlier checks, all turns so far, and the cells to check: the results recorded so far, newest first, code and complete output",
      "QUESTION:\nis B higher than A" in u1 and "RESULTS SO FAR:\n- [cell 1] B vs A step 1" in u1 and "CHECKED BY EARLIER REVIEWS:\n(none yet)" in u1
      and "TURNS (the analyst's own account of each turn, its action, and the outcome):\n- turn 1: (no step written) | cell 1 -> RESULT: B vs A step 1" in u1
      and "TO CHECK NOW (code and complete output; no review has checked these):\n--- cell 2 (a result recorded since the last review) ---\n```python\ne = 1.5\nRESULT('B vs A step 2" in u1
      and "\nOUTPUT:\nRESULT: B vs A step 2" in u1 and "--- cell 1 (a result recorded since the last review) ---" in u1 and u1.rstrip().endswith("TURN: after turn 2; up to 12."), u1[-1500:])
u2 = rv_calls[1][1]
check("review: the second review's input - what the first review checked (its Checked lines), the earlier review with the analyst's answer and the test's status, only the turns since, the new cells and the one asked for again, not the one already checked",
      "CHECKED BY EARLIER REVIEWS:\n- cell 1: the same, step 1; matches its line (review after turn 2)\n- cell 2: computes the mean difference B vs A for 20 subjects; matches its line (review after turn 2)" in u2
      and "EARLIER REVIEWS:\n- after turn 2: Verdict: TEST bootstrap the difference by subject\n  the analyst then:" in u2
      and "  since then: cells 3, 4 committed; 0 failed attempts; cells that printed nothing: none" in u2 and '  status: open - no RESULT recorded with test="after turn 2"' in u2
      and "TURNS SINCE YOUR LAST REVIEW (the analyst's own account of each turn, its action, and the outcome):\n- turn 3:" in u2 and "- turn 1:" not in u2
      and "--- cell 4 (a result recorded since the last review) ---" in u2 and "--- cell 3 (a result recorded since the last review) ---" in u2
      and "--- cell 1 (you asked to see it again) ---" in u2 and "--- cell 2 (" not in u2 and u2.rstrip().endswith("TURN: after turn 4; up to 12.")
      and u2.index("--- cell 1 (you asked to see it again) ---") < u2.index("--- cell 4 (a result recorded since the last review) ---"), u2[-2500:])
rv_turns = [t for t in r9.turns if t.kind == "review"]
check("review: the review turn records the cells it was handed, its Checked lines and its Re-check; the card's lines carry them",
      rv_turns[0].shown == [2, 1] and rv_turns[0].checked == [{"cell": 2, "text": "computes the mean difference B vs A for 20 subjects; matches its line", "ok": True, "partly": False}, {"cell": 1, "text": "the same, step 1; matches its line", "ok": True, "partly": False}]
      and rv_turns[0].recheck == [1] and rv_turns[1].shown == [1, 4, 3] and "- Checked: cell 2 - computes the mean difference" in rv_turns[0].note
      and "- Re-check: cell 1" in rv_turns[0].note and "- Shown: cell 2, cell 1" in rv_turns[0].note, (rv_turns[0].shown, rv_turns[0].checked, rv_turns[0].recheck, rv_turns[1].shown, rv_turns[0].note))
check("review: the analyst's REVIEW block carries the TEST's status - open until a RESULT recorded with it",
      "- Status: open - no RESULT line tagged (test after turn 2) yet" in an_prompts[2][0], an_prompts[2][0][-400:])
# 2026-10-19: on the turn after a review the analyst had been handed the review's lines as YOUR NOTE (the review turn's note is
# the review, and Run.note took the newest note of any turn), beside the REVIEW block - its own note lost, the review read twice
check("after a review, YOUR NOTE is the analyst's note as it last wrote it, not the review's lines; the review is in the prompt once, under REVIEW; the run's note never is a review",
      all(f"YOUR NOTE (as you last wrote it):\n{NOTE5}" in u and u.count("- The question requires: B against A with an interval.") == 1 for u, _ in an_prompts[2:])
      and all("The question requires" not in (r9.note or "") for _ in [0]) and r9.note == NOTE5, [u[u.find("YOUR NOTE"):u.find("YOUR NOTE") + 160] for u, _ in an_prompts[2:4]])
# a tagged RESULT answers the test: the status says so, in the analyst's block and in the reviewer's input
tg_prompts, tg_rv = [], []
def tagged_llm(system, user, **h):
    if system.startswith("You are drawing the figures"): return "NONE", {"cost": 0}
    if system.startswith("You are the reviewer"):
        tg_rv.append(user)
        return ("###REVIEW###\n- The question requires: B against A.\n- Established: the difference [cell 1] +1.5.\n- Most consequential problem: no interval.\n- Verdict: TEST bootstrap the difference" if len(tg_rv) == 1
                else "###REVIEW###\n- The question requires: B against A.\n- Established: +1.5 (0.2 to 2.8) [cell 2].\n- Most consequential problem: none\n- Verdict: REPORT the test is answered [cell 2]"), {"cost": 0.001}
    tg_prompts.append(user)
    if "this turn is the report" in user: return act6("REPORT\n## r\n\nDone [cell 2]."), {"cost": 0.001}
    if len(tg_prompts) == 3:
        return act6("CELL\n```python\ne = 1.5\nRESULT('bootstrap of B vs A, 20 subjects', e, e - 1.3, e + 1.3, 'units', 'B higher', test='after turn 2')\n```"), {"cost": 0.001}
    return act6("CELL\n```python\ne = 1.5\nRESULT('B vs A, 20 subjects', e, None, None, 'units', 'B higher')\n```"), {"cost": 0.001}
kt = PersistentKernel(df=df); nbt = Notebook("tt")
try:
    rt = Session(kt, nbt, tagged_llm, data_description="d").run("q", budget=Budget(turns=8, dollars=1.0, review_every=2))
finally:
    kt.cleanup()
check("review: a RESULT recorded with test='after turn 2' answers the test - the analyst's next block and the reviewer's next input say 'answered by [cell 3]', the tagged cell is handed over, and the REPORT verdict ends the run",
      "- Status: answered by [cell 3]" in tg_prompts[3] and "  status: answered by [cell 3]" in tg_rv[1] and "--- cell 3 (tagged as answering the TEST after turn 2) ---" in tg_rv[1] and rt.status == "answered",
      (tg_prompts[3][-300:], tg_rv[1][-900:] if len(tg_rv) > 1 else ""))
p3 = an_prompts[2][0]
check("review: the review rides in the analyst's next prompts under REVIEW, above the task line, until the next one - without the Re-check and Shown lines, which are the session's",
      "REVIEW (after turn 2 - answer it in your STEP):\n- The question requires: B against A with an interval." in p3 and p3.index("REVIEW (after turn 2") < p3.index("TASK: turn 3")
      and "REVIEW (after turn 2" in an_prompts[3][0] and "- Re-check:" not in p3[p3.index("REVIEW (after turn 2"):] and "- Shown:" not in p3[p3.index("REVIEW (after turn 2"):]
      and "- Checked: cell 2" in p3[p3.index("REVIEW (after turn 2"):], p3[-700:])
p5 = an_prompts[4][0]
check("review: a REPORT verdict citing a cell handed to it binds - the next turn is the report: every cell in view, the review above, the report-now line - and the run is answered",
      "REVIEW (after turn 4 - answer it in your STEP):" in p5 and "- Verdict: REPORT the comparison is made" in p5 and "this turn is the report. Write REPORT now." in p5
      and "TASK: turn 5;" in p5 and r9.status == "answered" and len(an_prompts) == 5, (r9.status, len(an_prompts), p5[-400:]))
# 2026-11-28 (Palo): a review had followed every report of a run with reviews - one more call on the Reviewer when the analysis
# was over and nothing it found could change it, its verdict a note under the report
check("no review follows the report: the reviewer is asked after turns 2 and 4 and not again once the report is written - each time it reads the analyst's note, never the report - and nothing "
      "of a review stands under the report: the run's record ends with its report",
      [u.rstrip().rsplit("\n", 1)[-1] for _, u, _ in rv_calls] == ["TURN: after turn 2; up to 12.", "TURN: after turn 4; up to 12."] and all("THE ANALYST'S NOTE:\n" in u and "THE REPORT" not in u for _, u, _ in rv_calls)
      and [t.kind for t in r9.turns][-1:] == ["report"] and r9.report.startswith("## r\n\nB is higher [cell 3].") and "The question requires" not in r9.report and "difference by sex" not in r9.report,
      ([u.rstrip().rsplit("\n", 1)[-1] for _, u, _ in rv_calls], [t.kind for t in r9.turns], r9.report))
check("review: recorded as turns of kind review with their verdict and lines; the pane gets a Review card for each",
      [t.text for t in rv_turns] == ["after turn 2", "after turn 4"] and rv_turns[1].thinking.startswith("Verdict: REPORT")
      and sum(1 for e in rv_starts if e.get("turn") == "review" and e.get("review")) == 2 and sum(1 for e in rv_ends if e.get("kind") == "review") == 2
      and "- Established: the means [cell 1]." in rv_turns[0].note, [(t.text, t.thinking[:30]) for t in rv_turns])
check("review: the analyst's contract for the run carries the Reviews section, naming the cadence - and it is the contract told from the run's record",
      "## Reviews" in s9.system and "After every 2nd turn a reviewer" in s9.system and _contract_of(r9, False, False) == s9.system)
check("contract: the Reviews section only when a reviewer runs - none, and no reviewer at all, in Quick and Deep",
      "After every 8th turn a reviewer" in contract(False, 8) and "## Reviews" not in contract(False, 0) and "reviewer" not in contract(False, 0).lower()
      and "## Reviews" not in CONTRACT and contract(True, 8).index("## Reviews") < contract(True, 8).index("## The note"))
check("rewrite: no call of a run carries rewrite=True - a run asks for no plain version; the call that writes one, when asked for, does, and nothing else",
      not any(h.get("rewrite") for h in hints_seen) and _rewrite(review_llm, r9, s9.system) is r9.turns[-1] and hints_seen[-1] == {"rewrite": True}, hints_seen)
# the evidence of one review has a size: each cell's output up to REVIEW_OPEN_CHARS, the cells together up to REVIEW_EVIDENCE_CHARS,
# newest first; what does not fit is named, to be asked for
from analyst.session import REVIEW_EVIDENCE_CHARS, REVIEW_OPEN_CHARS
big_rv, big_prompts = [], []
def big_llm(system, user, **h):
    if system.startswith("You are drawing the figures"): return "NONE", {"cost": 0}
    if system.startswith("You are the reviewer"):
        big_rv.append(user)
        return "###REVIEW###\n- The question requires: X.\n- Established: X is +1.5 [cell 4].\n- Checked: cell 4 - computes X; matches its line\n- Most consequential problem: none\n- Verdict: REPORT X is established [cell 4]", {"cost": 0.001}
    big_prompts.append(user)
    if "this turn is the report" in user: return act6("REPORT\n## r\n\nX is +1.5 [cell 4]."), {"cost": 0.001}
    return act6("CELL\n```python\ne = 1.5\nRESULT('X step %d, 20 subjects', e, e - 1.3, e + 1.3, 'units', 'up')\nprint('y' * 7000)\n```" % len(big_prompts)), {"cost": 0.001}
kg = PersistentKernel(df=df); nbg = Notebook("tg")
try:
    rg = Session(kg, nbg, big_llm, data_description="d").run("q", budget=Budget(turns=8, dollars=1.0, review_every=4))
finally:
    kg.cleanup()
ug = big_rv[0] if big_rv else ""
_sent = [int(n) for n in re.findall(r"^--- cell (\d+) \(", ug, re.M)]
_blocks = sum(len(b) for b in re.findall(r"^--- cell \d+ \(.*?(?=^--- cell |\Z)", ug[ug.find("TO CHECK NOW"):ug.find("Not sent this review")], re.M | re.S))
check("review: more to check than fits - each cell's output is cut at its limit and says so, the newest cells are handed over up to the review's limit, and the one left out is named for a Re-check; "
      "the review's turn records the cells it was handed",
      REVIEW_EVIDENCE_CHARS == 20_000 and REVIEW_OPEN_CHARS == 6_000 and _sent == [4, 3, 2] and ug.count("yyy\n... [output cut for length]") == 3 and "y" * 5900 in ug and "y" * 6000 not in ug
      and "\n\nNot sent this review, for length (name one under Re-check to see it next time): cell 1\n\nTURN: after turn 4; up to 8." in ug and 3 * 6000 < _blocks <= REVIEW_EVIDENCE_CHARS
      and [t.shown for t in rg.turns if t.kind == "review"] == [[4, 3, 2]] and rg.status == "answered" and len(big_rv) == 1, (_sent, _blocks, ug[-200:], len(big_rv)))
# a REPORT citing a cell no review has checked is advice: the run goes on, and the analyst's block says why
ad_prompts, ad_rv = [], []
def advice_llm(system, user, **h):
    if system.startswith("You are drawing the figures"): return "NONE", {"cost": 0}
    if system.startswith("You are the reviewer"):
        ad_rv.append(user)
        return "###REVIEW###\n- The question requires: X.\n- Established: X is +1 [cell 1].\n- Most consequential problem: none\n- Verdict: REPORT X is established [cell 1]", {"cost": 0.001}
    ad_prompts.append(user)
    return (act6("REPORT\n## r\n\nX is +1 [cell 1].") if len(ad_prompts) >= 4 else act6("CELL\n```python\nprint('RESULT: X, 10 units: +1 (95% CI 0 to 2), up')\n```")), {"cost": 0.001}
ka = PersistentKernel(df=df); nba = Notebook("ta")
try:
    ra = Session(ka, nba, advice_llm, data_description="d").run("q", budget=Budget(turns=8, dollars=1.0, review_every=2))
finally:
    ka.cleanup()
check("review: a REPORT citing a cell no review has checked (its cells recorded nothing, so nothing was handed over) does not bind - the run goes on, and the analyst's block says it is advice and why",
      len(ad_prompts) == 4 and "- Status: advice, not binding - no review has checked cell 1, which it cites." in ad_prompts[2] and ra.status == "answered"
      and "TO CHECK NOW (code and complete output; no review has checked these):\n(nothing new to check" in ad_rv[0],
      (len(ad_prompts), ad_prompts[2][-400:] if len(ad_prompts) > 2 else "", ad_rv[0][-400:]))
# a Checked line that says "does not" (2026-10-06): the cell's ledger lines are marked for the analyst and the reviewer, a
# report citing the cell is flagged, and a later review's "matches" clears the mark
dp_prompts, dp_rv = [], []
def disputed_llm(system, user, **h):
    if system.startswith("You are drawing the figures"): return "NONE", {"cost": 0}
    if system.startswith("You are the reviewer"):
        dp_rv.append(user)
        return ("###REVIEW###\n- The question requires: X.\n- Established: +1.5 [cell 1].\n- Checked: cell 1 - labelled within-subject; no subject term in the fit: pooled. Does not match.\n"
                "- Most consequential problem: cell 1's label\n- Verdict: TEST refit with the subject term" if len(dp_rv) == 1 else
                "###REVIEW###\n- The question requires: X.\n- Established: +1.5 [cell 1].\n- Most consequential problem: none\n- Verdict: NARROW pooled only"), {"cost": 0.001}
    dp_prompts.append(user)
    if "this turn is the report" in user or len(dp_prompts) >= 6:
        return act6("REPORT\n## r\n\nWithin subjects, +1.50 [cell 1]."), {"cost": 0.001}
    return act6("CELL\n```python\ne = 1.5\nRESULT('X within subjects, 20 subjects', e, e - 1.3, e + 1.3, 'units', 'up')\n```"), {"cost": 0.001}
kd = PersistentKernel(df=df); nbd = Notebook("td")
try:
    rd = Session(kd, nbd, disputed_llm, data_description="d").run("q", budget=Budget(turns=8, dollars=1.0, review_every=2))
finally:
    kd.cleanup()
check("disputed: a Checked line saying the cell's line does not describe its code marks that cell's ledger lines, in the analyst's prompt and the reviewer's input",
      "- [cell 1] (the review after turn 2 found this line does not describe its code) X within subjects" in dp_prompts[3] and "found this line does not describe its code) X within subjects" in dp_rv[1],
      (dp_prompts[3][-600:], dp_rv[1][-900:] if len(dp_rv) > 1 else ""))
check("disputed: a report citing the disputed cell is flagged for the reader",
      "> CHECK: this report cites cell 1, whose RESULT line the review after turn 2 found does not describe its code. Treat what it quotes from there as unverified." in rd.report, rd.report[-400:])
prs = parse_review("###REVIEW###\n- The question requires: X\n- Established: +1 [cell 3]\n- Most consequential problem: none\n- Verdict: REPORT done [cell 3]\n- Re-check: cell 21\n###REVIEW###")
check("parse_review: a stray marker after a complete review does not lose it (2026-10-06: the review after a report ended with ###REVIEW### and was dropped)",
      prs and prs["verdict"] == "REPORT" and prs["arg"] == "done [cell 3]" and prs["recheck"] == [21], prs)
prs2 = parse_review("###REVIEW###\n- Verdict: pending\n###REVIEW###\n- The question requires: X\n- Established: y\n- Most consequential problem: none\n- Verdict: NARROW only y")
check("parse_review: with several markers, the review is the text after the last one that carries a verdict", prs2 and prs2["verdict"] == "NARROW" and prs2["requires"] == "X", prs2)
check("reviewer prompt: checking is the reviewer's own work - it does not ask the analyst to verify or re-open cells", "do not ask the analyst to\nverify or re-open cells - ask it for analysis" in REVIEWER)
check("reviewer prompt: its sections are those of a review during the run - none for a report already written, which it is not shown",
      re.findall(r"^## (.+)$", REVIEWER, re.M) == ["What you receive", "Checking cells", "Perspectives", "What you do", "Format"] and "THE REPORT" not in REVIEWER and "note for the reader" not in REVIEWER,
      re.findall(r"^## (.+)$", REVIEWER, re.M))
from analyst.session import checked_ok, checked_verdict, disputed_cells, disputed_mark, Run as _Run, Turn as _Turn
check("checked_ok: 'matches its line' is fine, 'does not match' is not, a line with both ('matches ..., but does not cover ...') stays fine",
      checked_ok("computes the difference; matches its line") and not checked_ok("labelled within-athlete; no athlete term: pooled. Does not match.")
      and checked_ok("matches its line, but does not cover the surface difference"))
# 2026-10-19: a review wrote "those two lines match. The disagreement line does not: ..." and every line of the cell was marked,
# the two it accepted included - the test had looked for the word "matches" alone. The word is read by its stem, and a line
# that says both is a finding on one of the cell's lines, not all
_cv = {"those two lines match, including the unplanned numerator. The third line does not fully: it is set seconds over set seconds": "partly",
       "Spearman +0.49, n=65; those two lines match. The disagreement line does not: the bootstrap resamples only the flagged days": "partly",
       "sums time and the flag, means the rating; matches those printed figures; does not: the flag sum is not distinct days": "partly",
       "weekly minutes and share; matches the printed shares; does not report coverage against ride time": "ok",
       "the counts and the tone table match the print. It does not support the claim that 13 passages touch the theme": "ok",
       "the line says pooled; the code does not pool": "no", "matched its line": "ok", "the lines are matching": "ok",
       "not matching its line": "no", "doesn't match": "no", "do not match the code": "no", "": "ok"}
check("checked_verdict: match/matched/matching read alike; 'does not' with a match elsewhere is partly (elliptical 'does not:' and 'does not fully:' included); "
      "'does not <something else>' beside a match is fine; 'does not' with no match anywhere is no",
      all(checked_verdict(t) == v for t, v in _cv.items()) and not checked_ok(next(iter(_cv))), {t[:40]: checked_verdict(t) for t, v in _cv.items() if checked_verdict(t) != v})
_rd = _Run(id="rd2", question="q", parent=None)
_rd.turns = [_Turn(kind="review", text="after turn 2", checked=[{"cell": 4, "text": "does not match", "ok": False}]),
             _Turn(kind="review", text="after turn 4", checked=[{"cell": 4, "text": "refit; matches its line", "ok": True}])]
check("disputed_cells: the latest review's word on a cell stands - a later 'matches' clears an earlier 'does not'", disputed_cells(_rd) == {}, disputed_cells(_rd))
_rd.turns.append(_Turn(kind="review", text="after turn 6", checked=[{"cell": 4, "text": "two lines match; the third does not:", "ok": False, "partly": True}, {"cell": 5, "text": "does not match", "ok": False}]))
check("disputed_cells carries whether the finding was on one line of the cell; the ledger's mark says so (a line of this cell), and the whole-cell mark reads as before; a record without the field (an older run) is whole",
      disputed_cells(_rd) == {4: {"review": "after turn 6", "partly": True}, 5: {"review": "after turn 6", "partly": False}}
      and disputed_mark(disputed_cells(_rd)[4]) == "(the review after turn 6 found a line of this cell does not describe its code) "
      and disputed_mark(disputed_cells(_rd)[5]) == "(the review after turn 6 found this line does not describe its code) ", disputed_cells(_rd))

from analyst.session import result_lines, Run as _Run, Turn as _Turn
_rc = _Run(id="rc", question="q", parent=None)
_rc.turns = [_Turn(kind="cell", cell_no=1, code="x", results=[{"text": "slope within athletes, 54 sessions: -2.1 (95% CI -17.9 to +13.7)", "typed": False, "test": None, "corrects": None}]),
             _Turn(kind="cell", cell_no=2, code="y", results=[{"text": "(corrects cell 1) slope pooled, not within athletes - with athlete fixed effects: +4.0 (95% CI -9 to +17)", "typed": False, "test": None, "corrects": 1}])]
check("ledger: a RESULT recorded with corrects=1 marks cell 1's line as corrected, in every prompt's RESULTS SO FAR",
      result_lines(_rc) == ["- [cell 1] (corrected by cell 2) slope within athletes, 54 sessions: -2.1 (95% CI -17.9 to +13.7)",
                            "- [cell 2] (corrects cell 1) slope pooled, not within athletes - with athlete fixed effects: +4.0 (95% CI -9 to +17)"], result_lines(_rc))
# 0326: a correction marks the line it replaced, not every line of its cell (routines.corrected_by; its rule in test_routines.py, the code trace in test_code_map.py)
_B = "yield, regime B minus A, plots pooled: +0.62 (95% CI +0.37 to +0.84) t/ha, B higher"
_C = "yield, regime C minus A, plots pooled: +0.30 (95% CI +0.05 to +0.55) t/ha, C higher"
_N = "plots compared: +36"
_by_words = "(corrects cell 2) yield, regime B minus A, plots pooled: +0.41 (95% CI +0.20 to +0.63) t/ha, B higher"
_by_number = "(corrects cell 2) yield, regime C minus A, plot means: +0.30 (95% CI +0.05 to +0.55) t/ha, C higher"
_kept = lambda text, corrects=None: {"text": text, "typed": False, "test": None, "corrects": corrects}
_rl = _Run(id="rl", question="q", parent=None)
_rl.turns = [_Turn(kind="cell", cell_no=2, code="a", results=[_kept(_B), _kept(_C), _kept(_N)]), _Turn(kind="cell", cell_no=5, code="b", results=[_kept(_by_words, 2)]),
             _Turn(kind="cell", cell_no=6, code="c", results=[_kept(_by_number, 2)])]
_marked = ["- [cell 2] (corrected by cell 5) " + _B, "- [cell 2] (corrected by cell 6) " + _C, "- [cell 2] " + _N]
check("ledger: a correction marks the line it replaced - one by its words, one by its number - and the line recorded beside them stands",
      result_lines(_rl) == _marked + ["- [cell 5] " + _by_words, "- [cell 6] " + _by_number], result_lines(_rl))
_rl.turns.append(_Turn(kind="cell", cell_no=7, code="d", results=[_kept("(corrects cell two) soil types compared: +3", "two")]))
check("ledger: a correction that names no cell by its number marks nothing and the ledger is still made (reading it as a number had raised)",
      result_lines(_rl) == _marked + ["- [cell 5] " + _by_words, "- [cell 6] " + _by_number, "- [cell 7] (corrects cell two) soil types compared: +3"], result_lines(_rl))
_log = Session._turn_log(r3) + Session._turn_log(r2)
check("the reviewer's turn log: a failed attempt with its error, and a committed cell with its first line",
      any("cell failed, rolled back -> " in x for x in _log) and any(re.search(r"\| cell \d+ -> ", x) for x in _log), _log[:6])
from analyst.session import cited_cells
prc = parse_review("###REVIEW###\n- The question requires: X\n- Established: +1 [cell 3]\n- Checked: cell 3 - computes X for 20 subjects; matches its line\n- Checked: cell 7 - labelled within-athlete; no athlete term: pooled.\n  Does not match.\n- Most consequential problem: cell 7's label\n- Verdict: TEST refit with the athlete term\n- Re-check: cells 7, 9")
check("parse_review: several Checked lines are kept, one per cell, a run-on line joined; Re-check names cells; the lines carry them in order",
      prc and prc["checked"] == [(3, "computes X for 20 subjects; matches its line"), (7, "labelled within-athlete; no athlete term: pooled. Does not match.")] and prc["recheck"] == [7, 9]
      and prc["lines"].splitlines()[2:4] == ["- Checked: cell 3 - computes X for 20 subjects; matches its line", "- Checked: cell 7 - labelled within-athlete; no athlete term: pooled. Does not match."]
      and prc["lines"].splitlines()[-1] == "- Re-check: cell 7, cell 9", prc)
check("cited_cells: [cell 11], [cells 11, 13], [cell 11, cell 13] all read", cited_cells("x [cell 11] y [cells 12, 13] z [cell 14, cell 15]") == [11, 12, 13, 14, 15], cited_cells("x [cell 11] y [cells 12, 13] z [cell 14, cell 15]"))
check("contract: a correction is recorded with corrects=14, and the earlier line with its words or its number is marked - every line of the cell when none has either",
      "record the corrected estimate with `corrects=14`: cell 14's line with the same words or number is marked as corrected, else all its lines." in " ".join(c_all.split()))
check("contract (Adaptive): a REPORT citing a cell not checked is advice; the reviewer reads the cells the estimate rests on",
      "unless its status says a cell it cites has not been checked: then it is advice" in contract(False, 8) and "the code and output of the cells your estimate rests on" in contract(False, 8))
check("reviewer prompt: the cells to check are handed to it, one Checked line per cell, Re-check for a second look, REPORT binds only on checked cells; no SHOW",
      "TO CHECK NOW" in REVIEWER and "Write one Checked line per cell" in REVIEWER and "name that\ncell under Re-check" in REVIEWER
      and "It binds only when every cell you cite has been checked" in REVIEWER and "SHOW" not in REVIEWER and "not proof that its label describes what the code computed" in REVIEWER)
check("reviewer prompt: five perspectives before the verdict - identification, alternative explanation, heterogeneity (each thing held fixed a candidate), measurement, the question's frame - and a TEST comes from one (2026-10-06)",
      "## Perspectives" in REVIEWER and all(h in REVIEWER for h in ("- Identification:", "- Alternative explanation:", "- Heterogeneity:", "- Measurement:", "- The question's frame:"))
      and "Each thing the\n  analyst holds fixed is also a candidate" in REVIEWER and "A TEST you recommend comes from one of these lines." in REVIEWER and REVIEWER.index("## Perspectives") < REVIEWER.index("## What you do"))
prl = parse_review("###REVIEW###\n- The question requires: X\n- Established: +1 [cell 3]\n- Identification: between-group variation only\n- Alternative explanation: nothing\n- Heterogeneity: may differ by the condition held fixed; unchecked\n- Measurement: none\n- The question's frame: the effect within each condition\n- Most consequential problem: the effect within conditions never estimated\n- Verdict: TEST estimate it within each level")
check("parse_review: the five lens lines are read; those answered 'nothing' or 'none' are dropped; the rest ride in the lines between Checked and the problem, so the analyst sees the perspectives that found something",
      prl and prl["lenses"] == [("Identification", "between-group variation only"), ("Heterogeneity", "may differ by the condition held fixed; unchecked"), ("The question's frame", "the effect within each condition")]
      and prl["lines"].splitlines()[2:5] == ["- Identification: between-group variation only", "- Heterogeneity: may differ by the condition held fixed; unchecked", "- The question's frame: the effect within each condition"]
      and prl["requires"] == "X", prl)
