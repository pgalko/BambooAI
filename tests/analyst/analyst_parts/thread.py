# ---- the thread: the ledger never collapses; the newest chains ride whole; corrections carry; SHOW RUN opens any chain ----
# five chains in the shape of the Mt Buller thread: an identity guess, a chart, two corrections, a re-draw
NOTE5 = ("- Question as understood: q\n- Best estimate so far: none yet\n- Held fixed: nothing yet\n- Open doubts: none\n"
         "- Plan: report\n- Names: df, yearly\n- Standing instructions from the person: no site name in answers; show the 1991-2001 gap years, do not drop them")
def thread_llm_factory(script):
    calls = {"i": 0}
    def llm(system, user, **hints):
        if system.startswith("You are drawing the figures"): return "NONE", {"cost": 0}
        i = calls["i"]; calls["i"] += 1
        return script[min(i, len(script) - 1)], {"cost": 0.001}
    return llm
k5 = PersistentKernel(df=df); nb5 = Notebook("t5")
qs = ["What is this dataset ?", "Plot annual precipitation and the snow share", "Why are 1991-2001 missing? They should be in the data",
      "Why Craigieburn? All we need is in the dataset", "Re-draw the stacked chart with snow in a different colour"]
reports = ["## What this dataset is\n\nA daily record for one ski field, 1988-2025, Craigieburn (NZ) by fingerprint search. Each row is one day.",
           "## Annual precipitation\n\nAcross 25 well-covered years precipitation averaged 1631 mm, of which 16% fell as snow. The gap years were dropped.",
           "## Why 1991-2001 look missing\n\nEvery day 1991-2001 is in the table; the station gauge is 62% complete. The earlier chart's 90% rule hid them.",
           "## Why Craigieburn\n\nThe name is not in the file. Location is unidentified in-file; earlier answers inferred it from a search.",
           "## The chart\n\nRedrawn with all years shown, no site name."]
parent = None; runs5 = []
try:
    for q, rep in zip(qs, reports):
        script = ["###NOTE###\n" + NOTE5 + "\n###ACTION###\nCELL\n```python\n# a marker cell for this chain\nprint('chain ok')\n```",
                  "###NOTE###\n" + NOTE5 + "\n###ACTION###\nREPORT\n" + rep]
        sess5 = Session(k5, nb5, thread_llm_factory(script), data_description="File: mtbuller_climate.csv\n`df`: 200 rows")
        r = sess5.run(q, parent=parent, budget=Budget(turns=4, dollars=1.0)); runs5.append(r); parent = r.id
    # what chain 5's prompt would contain (its ancestry + cells view), built exactly as _user_prompt does
    anc = nb5.render_ancestry(runs5[4].id)
    check("thread: the ledger lists every earlier chain's question whole, in order",
          all(f"[run {k}] Q: {qs[k-1]}" in anc for k in range(1, 5)) and anc.index("[run 1]") < anc.index("[run 4]"), anc[:400])
    check("thread: each ledger line carries the chain's conclusion (the report's opening) and the names it left",
          "The name is not in the file." in anc and "Every day 1991-2001 is in the table" in anc and "Names left in the kernel: df, yearly" in anc)
    check("thread: the two most recent chains ride whole (final note + answer opening); chain 4 - the correction - is among them",
          "--- run 4: Why Craigieburn?" in anc and "--- run 3: Why are 1991-2001" in anc and "--- run 2:" not in anc.split("THE MOST RECENT CHAINS")[1])
    check("thread: the standing instructions travel in the note verbatim",
          "Standing instructions from the person: no site name in answers; show the 1991-2001 gap years" in anc)
    check("thread: no character cut anywhere in the ancestry (no 'collapsed' marker, a 5-chain ledger is a few KB)",
          "collapsed" not in anc and 1500 < len(anc) < 8000, len(anc))
    check("SHOW RUN 1 opens the first chain whole: question, note, report", "Craigieburn (NZ) by fingerprint" in nb5.render_run(runs5[4].id, 1) and "QUESTION: What is this dataset ?" in nb5.render_run(runs5[4].id, 1))
    check("SHOW RUN 9 on a 4-chain history says so", "no run 9" in nb5.render_run(runs5[4].id, 9))
    # a 30-chain thread: every question is still in the ledger
    parent = runs5[4].id
    for i in range(30):
        sess = Session(k5, nb5, thread_llm_factory(["###NOTE###\n" + NOTE5 + "\n###ACTION###\nREPORT\n## r\n\nConclusion number %d." % i]), data_description="d")
        r = sess.run("question number %d" % i, parent=parent, budget=Budget(turns=2, dollars=1.0)); parent = r.id
    anc30 = nb5.render_ancestry(parent)
    check("thread: from the 35th chain, the ledger names all 34 earlier questions, the newest two whole (33 and 34), 32 only in the ledger",
          all(f"question number {i}" in anc30 for i in range(29)) and anc30.count("[run ") == 34 and "--- run 34:" in anc30 and "--- run 33:" in anc30 and "--- run 32:" not in anc30, (anc30.count("[run "), len(anc30)))
    # cell headlines carry the cell's purpose (its first comment)
    cells_view = nb5.render_cells(parent)
    check("headline: a collapsed cell shows its first comment and its first output line", "a marker cell for this chain  ->  chain ok" in cells_view)
finally:
    k5.cleanup()
# the record is not cut: a cell printing 50,000 characters is stored whole; the VIEW is capped with its handle
k6 = PersistentKernel(df=df); nb6 = Notebook("t6")
big = ["###NOTE###\n" + NOTE + "\n###ACTION###\nCELL\n```python\nprint('x' * 50000)\n```",
       "###NOTE###\n" + NOTE + "\n###ACTION###\nCELL\n```python\nprint('second')\n```",
       "###NOTE###\n" + NOTE + "\n###ACTION###\nREPORT\n## r\n\nDone."]
try:
    r6 = Session(k6, nb6, thread_llm_factory(big), data_description="d").run("q", budget=Budget(turns=4, dollars=1.0))
    c1 = r6.cells()[0]
    check("record: a 50,000-character output is stored whole (no 20K cut); the view shows a capped copy with SHOW n as the handle",
          len(c1.stdout) >= 50000 and "SHOW 1 for all" in nb6.render_cells(r6.id) and "more characters" in nb6.render_cells(r6.id), len(c1.stdout))
finally:
    k6.cleanup()

# ---- the synthesis of a thread (2026-10-03): shown runs stay in view, SHOW RUN takes several, the report comes in a handful of turns ----
# five reported chains like the log's (reports of about a thousand words), then the synthesis question
def act6(line): return "###NOTE###\n" + NOTE5 + "\n###ACTION###\n" + line
k6 = PersistentKernel(df=df); nb6 = Notebook("t6")
parent6 = None; runs6 = []
long_para = " ".join(f"Sentence {i} of the chain's report states a finding with the number {100 + i}." for i in range(1, 60))
for n in range(1, 6):
    rep_n = f"## Chain {n}\n\nThe best estimate of chain {n} is {n * 11} units (interval {n * 11 - 2} to {n * 11 + 2}).\n\n{long_para}\n\nLimitations of chain {n}: few sites."
    script6 = [act6("CELL\n```python\nprint('chain %d: %d')\n```" % (n, n * 11)), act6("REPORT\n" + rep_n)]
    r6 = Session(k6, nb6, thread_llm_factory(script6), data_description="d").run(f"Question {n}?", parent=parent6, budget=Budget(turns=4, dollars=1.0)); runs6.append(r6); parent6 = r6.id
syn_prompts = []
SYN = [act6("SHOW RUN 1 2 3"), act6("SHOW RUN 4"), act6("REPORT\n## The thread\n\nChain 1 found 11 units [run 1], chain 2 22 [run 2], chain 3 33 [run 3], chain 4 44 [run 4], chain 5 55 [run 5].")]
syn_i = {"n": 0}
def syn_llm(system, user, **h):
    syn_prompts.append(user)
    if system.startswith("You are drawing the figures"): return "NONE", {"cost": 0}
    i = syn_i["n"]; syn_i["n"] += 1
    return SYN[min(i, len(SYN) - 1)], {"cost": 0.001}
try:
    syn = Session(k6, nb6, syn_llm, data_description="d").run("Write the report for the analysis so far on this thread.", parent=parent6, budget=Budget(turns=15, dollars=1.5))
finally:
    k6.cleanup()
p2 = syn_prompts[1]; p3 = syn_prompts[2]
check("synthesis: SHOW RUN 1 2 3 opens three chains in one turn, and they stand in the next prompt under RUNS SHOWN THIS RUN, whole",
      "RUNS SHOWN THIS RUN" in p2 and all(f"--- run {k} ---" in p2.split("RUNS SHOWN THIS RUN")[1] for k in (1, 2, 3)) and "Sentence 59 of the chain's report" in p2.split("RUNS SHOWN THIS RUN")[1]
      and p2.count("SHOWN: run 1 2 3 - whole, under RUNS SHOWN THIS RUN above") == 1, [ln for ln in p2.splitlines() if ln.startswith("---") or ln.startswith("SHOWN") or ln.startswith("RUNS")])
check("synthesis: after SHOW RUN 4 all four shown runs stand whole - they fit the budget together (2026-10-03: a count of three had kept a five-chain synthesis cycling)",
      all(f"--- run {k} ---" in p3 for k in (1, 2, 3, 4)) and "was shown at turn" not in p3, [ln for ln in p3.splitlines() if ln.startswith("---") or ln.startswith("(run")])
from analyst import session as _sess
_saved_chars = _sess.SHOWN_RUNS_CHARS; _sess.SHOWN_RUNS_CHARS = 10500     # room for two of these reports, not three
try:
    small = Session(None, nb6, lambda s_, u, **h: ("", {}), data_description="d")
    block = small._shown_runs(syn)
finally:
    _sess.SHOWN_RUNS_CHARS = _saved_chars
check("synthesis: past the character budget the oldest shown runs collapse to a line each, the newest stay whole",
      "(run 1 was shown at turn 1; SHOW RUN 1 brings it back whole)" in block and "(run 2 was shown at turn 1; SHOW RUN 2 brings it back whole)" in block
      and "--- run 4 ---" in block and "--- run 3 ---" in block and block.count("--- run 1 ---") == 0, [ln for ln in block.splitlines() if ln.startswith("---") or ln.startswith("(run")])
pm = parse_turn("###NOTE###\nn\n###ACTION###\nCELL\n```python\na = 1\n```\nCELL\n```python\nprint(a + 1)\n```")[2]
check("parse_turn: two different cells in one reply - the first runs, the second is recorded as not run (2026-10-06)", pm.verb == "cell" and pm.arg == "a = 1" and pm.more == ("cell",), (pm.verb, pm.arg, pm.more))
pr = parse_turn("###THINKING###\nfirst idea\n###NOTE###\nn1\n###ACTION###\nCELL\n```python\nprint('draft')\n```\n\nWait - one action per turn. Let me redo it.\n\n###THINKING###\nsecond idea\n###NOTE###\nn2\n###ACTION###\nCELL\n```python\nprint('meant')\n```")
check("parse_turn: a reply that starts over with a different cell runs the first and keeps the note written before it; the restart is recorded",
      pr[2].verb == "cell" and pr[2].arg == "print('draft')" and pr[2].more == ("cell",) and pr[1] == "n1", (pr[2].verb, pr[2].arg, pr[2].more, pr[1]))
pr2 = parse_turn("###THINKING###\nidea\n###NOTE###\nn\n###ACTION###\nCELL\n```python\nprint('a')\n```\n###THINKING###\ntrailing thoughts with no action")
check("parse_turn: a trailing THINKING without an ACTION is not a restart - the turn stands", pr2[2].verb == "cell" and pr2[2].arg == "print('a')", (pr2[2].verb, pr2[2].arg))
pr3 = parse_turn("###THINKING###\nidea\n###NOTE###\nn1\n###ACTION###\nCELL\n```python\nprint('draft')\n```\n(That is the cell.)\n\nWait - one action per turn.\n###ACTION###\nSHOW 11")
check("parse_turn: a restart from ###ACTION### alone with another action - the first runs, the other recorded", pr3[2].verb == "cell" and pr3[2].more == ("show",), (pr3[2].verb, pr3[2].more))
pr4 = parse_turn("###THINKING###\nidea\n###NOTE###\nn\n###ACTION###\nCELL\n```python\nprint('a')\n```\n###ACTION###")
check("parse_turn: a bare ###ACTION### after a complete turn (seen in real logs) is not a turn - the one before it stands", pr4[2].verb == "cell" and pr4[2].arg == "print('a')" and pr4[1] == "n", (pr4[2].verb, pr4[2].arg, pr4[1]))
pr5 = parse_turn("###THINKING###\nidea\n###NOTE###\nn\n###ACTION###\nCELL\n```python\nprint('a')\n```\n###ACTION###\nCELL")
check("parse_turn: a restart given up after one word ('CELL' and nothing) is no action either - the complete one before it stands (seen in a real log)", pr5[2].verb == "cell" and pr5[2].arg == "print('a')", (pr5[2].verb, pr5[2].arg))
c_all = open(os.path.join(ROOT, "analyst", "contract.md")).read()
check("contract: the turn is one action and its result reaches the model next turn - said once, under How a turn works, and never an invitation to restart in the reply", "nothing in this reply can depend on it" in c_all and "write the turn once" not in c_all and "Begin again" not in c_all and "###END###" not in c_all)
from analyst.session import clean_note
pn = parse_turn("###NOTE###\n- **Question as understood:** q\n- **Best estimate so far:** 7.4% [D1.7]\n- *Plan*: next\n###ACTION###\nNAMES")
check("parse_turn: a model's bold or italic markers around the note's headings are removed at the source - every reader sees 'Heading: content' (2026-10-04: '**' reached the pane)",
      pn[1] == "- Question as understood: q\n- Best estimate so far: 7.4% [D1.7]\n- Plan: next", repr(pn[1]))
check("clean_note: a plain note is unchanged, and a line with no heading is left alone", clean_note("- Names: df\nfree text line") == "- Names: df\nfree text line")
# the note read as the outline it is (0432): one reader, tested on the notes the page's reader is tested on too
import types as _types
from html.parser import HTMLParser as _HTMLParser
from analyst.notebook import note_fields, note_content
from analyst.session import _estimate_line as _est
from analyst.render import _note_html
_cases = json.load(open(os.path.join(ROOT, "tests", "analyst", "note_cases.json"), encoding="utf-8"))["cases"]
_read = [(c["name"], [[a, b, list(i)] for a, b, i in note_fields(c["note"])], c["fields"]) for c in _cases]
check("note_fields: each of the %d notes of note_cases.json is read as the fields written beside it - a heading at the margin opens a field, a line with a list mark is an "
      "item of the field above, a line with no mark goes on with the text before it" % len(_cases),
      len(_cases) >= 16 and all(got == want for _, got, want in _read), [(n, got) for n, got, want in _read if got != want][:2])
class _Rows(_HTMLParser):
    """The note's table as the page gets it: [[the classes of a row's cells], ...] and [(label, text beside it, [items])]."""
    def __init__(self):
        super().__init__(); self.cells, self.fields, self.at = [], [], ""
    def handle_starttag(self, tag, attrs):
        cls = dict(attrs).get("class", "")
        if cls == "nb-note-row": self.cells.append([]); self.fields.append(["", "", []])
        elif cls.startswith(("nb-note-key", "nb-note-val")): self.cells[-1].append(cls); self.at = cls[:11]
        elif cls == "nb-note-item": self.fields[-1][2].append(""); self.at = cls
    def handle_data(self, data):
        if self.at == "nb-note-key": self.fields[-1][0] += data
        elif self.at == "nb-note-val": self.fields[-1][1] += data
        elif self.at == "nb-note-item": self.fields[-1][2][-1] += data
def _table(note):
    p = _Rows(); p.feed(_note_html(note)); return p
_tables = [(c["name"], _table(c["note"]), c["fields"], _note_html(c["note"])) for c in _cases]
check("the tab's table: a row to each field and no more, every row with both its cells - the label's and the text's - so no text can land in the label's column; the items inside "
      "the text's cell; what a note holds escaped; no blank line (the tab is one HTML block)",
      all(t.fields == want and all(cells == ["nb-note-key", "nb-note-val"] for cells in t.cells) and "\n\n" not in page for _, t, want, page in _tables if want)
      and _table(_cases[1]["note"]).fields[1][0] == "Best estimate so far" and len(_table(_cases[1]["note"]).fields) == 7
      and '<span class="nb-note-key">Open doubts</span><span class="nb-note-val"><span class="nb-note-item">• Soil type was not randomised</span>' in _tables[1][3]
      and "df, &lt;b&gt;gap&lt;/b&gt; &amp; &quot;fit&quot;" in _note_html(_cases[13]["note"]) and "<b>" not in _note_html(_cases[13]["note"])
      and _table("").cells == [["nb-note-key", "nb-note-val nb-muted"]] and _table("").fields == [["", "no note yet", []]],
      [(n, t.fields, t.cells) for n, t, want, _ in _tables if want and (t.fields != want or any(c != ["nb-note-key", "nb-note-val"] for c in t.cells))][:1])
_nested = _cases[1]["note"]
check("the note's lookups read the same fields: the strip's estimate is the text beside the heading or, of a list under it, the first item (it was 'none yet'); the reviewer's is "
      "all of it; the question and the names run on over the lines under their headings; a heading the note has not is ''",
      _est(_cases[0]["note"]) == "0.8 t/ha (95% CI 0.3 to 1.3), B over A, loam plots"
      and _est(_nested) == "Yield gap between regimes A and B, 40 plots on loam: 0.8 t/ha (95% CI 0.3 to 1.3)" and _est("- Best estimate so far: none yet") == "none yet"
      and note_content(_nested, "Best estimate so far") == ["Yield gap between regimes A and B, 40 plots on loam: 0.8 t/ha (95% CI 0.3 to 1.3)", "Check: the gap holds without the two wettest plots"]
      and note_content(_nested, "best ESTIMATE") == note_content(_nested, "Best estimate so far") and note_content(_nested, "Re-check") == [] and _est("- Plan: p") == "" and _est("") == ""
      and _sess.question_line("- Question as understood:\n  - is B higher than A\n  - on loam only\n- Plan: p") == "is B higher than A on loam only"
      and Notebook.names_line(_types.SimpleNamespace(note="- Names:\n  - df: the plots\n  - gap, fit\n- Plan: p")) == "df: the plots gap, fit"
      and Notebook.names_line(_types.SimpleNamespace(note="- Names: df, gap")) == "df, gap" and Notebook.names_line(_types.SimpleNamespace(note="- Plan: p")) == "",
      (_est(_nested), note_content(_nested, "Best estimate so far")))
_set_in = parse_turn("###STEP###\ns\n###NOTE###\n\n    - Question as understood: q\n    - Plan:\n      1. compare\n      2. report\n    - Names: df\n###ACTION###\nNAMES")[1]
check("parse_turn: a note the model set in as a whole is kept at the margin, its lists still under their headings - the readers tell a heading from an item by the margin",
      _set_in == "- Question as understood: q\n- Plan:\n  1. compare\n  2. report\n- Names: df"
      and [[a, b, list(i)] for a, b, i in note_fields(_set_in)] == [["Question as understood", "q", []], ["Plan", "", ["1. compare", "2. report"]], ["Names", "df", []]]
      and clean_note("\n\t- Plan: p\n\t\t- one\n") == "- Plan: p\n\t- one" and clean_note("- Plan:\n  - one") == "- Plan:\n  - one", repr(_set_in))
check("contract: the note's headings are shown plainly, not in bold", "- Question as understood: what you take" in c_all and "**Question" not in c_all)
pb = parse_turn("###NOTE###\nn\n###ACTION###\n```python\nprint(1)\n```")
check("parse_turn: a fenced block directly under ###ACTION### is a cell - no CELL word needed (2026-10-05: six turns of a run were refused for its absence)", pb[2].verb == "cell" and pb[2].arg == "print(1)", (pb[2].verb, pb[2].arg))
pb2 = parse_turn("###NOTE###\nn\n###ACTION###\n```\nCELL\n```\n```python\nprint(2)\n```")
check("parse_turn: a fenced CELL word followed by the block is the cell", pb2[2].verb == "cell" and pb2[2].arg == "print(2)", (pb2[2].verb, pb2[2].arg))
pm2 = parse_turn("###NOTE###\nn\n###ACTION###\nCELL\n```python\na = 1\n```\nSHOW 3")[2]
check("parse_turn: a CELL followed by another kind of action runs the cell and records the other", pm2.verb == "cell" and pm2.more == ("show",), (pm2.verb, pm2.more))
check("synthesis: the report comes at the third exchange and is answered; the numbers it cites are the chains' and pass the guard through the path's cells",
      syn.status == "answered" and len(syn.turns) == 3 and "CHECK:" not in syn.report, (syn.status, [x.kind for x in syn.turns], syn.report[-200:]))
check("synthesis: the prompt with three chains whole stays well inside a 64k context (chars/4)", len(p2) // 4 < 20000, len(p2) // 4)
check("the contract: SHOW RUN takes several and the chains stay in view; shown cells are for the next prompt", "`SHOW RUN <run numbers>`" in c_all and "stay in view for the rest of the run" in c_all and "Those cells, whole, in your next prompt" in c_all)
# a SHOW of several cells at once is capped from the middle, with the marker; the record keeps it whole
kc = PersistentKernel(df=df); nbc = Notebook("tc")
big_cells = [act6("CELL\n```python\nprint('x' * 30000)\n```"), act6("CELL\n```python\nprint('y' * 30000)\n```"), act6("SHOW 1 2"), act6("REPORT\n## r\n\nDone.")]
cap_prompts = []
cap_i = {"n": 0}
def cap_llm(system, user, **h):
    cap_prompts.append(user)
    if system.startswith("You are drawing the figures"): return "NONE", {"cost": 0}
    i = cap_i["n"]; cap_i["n"] += 1
    return big_cells[min(i, len(big_cells) - 1)], {"cost": 0.001}
try:
    rc = Session(kc, nbc, cap_llm, data_description="d").run("q", budget=Budget(turns=5, dollars=1.0))
finally:
    kc.cleanup()
shown_view = cap_prompts[3].split("SHOWN:")[1].split("\n\nTASK:")[0] if "SHOWN:" in cap_prompts[3] else ""
check("SHOW 1 2 of two 30,000-character outputs: the view is cut from the middle at 40,000 with the marker, the record keeps both whole",
      0 < len(shown_view) <= 40_200 and "characters omitted from the middle for length; the notebook keeps it whole" in shown_view and len(rc.turns[2].stdout) > 60_000, (len(shown_view), len(rc.turns[2].stdout)))
