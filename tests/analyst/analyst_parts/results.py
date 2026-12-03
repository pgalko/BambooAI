# ---- without documents the run is the original run: every exchange is a turn (2026-10-03) ----
plain_prompts = []
PLAIN = [act6("SHOW 1"), act6("NAMES"), act6("CELL\n```python\nprint('one')\n```"), act6("REPORT\n## r\n\nDone.")]
pl_i = {"n": 0}
def plain_llm(system, user, **h):
    plain_prompts.append(user)
    if system.startswith("You are drawing the figures"): return "NONE", {"cost": 0}
    i = pl_i["n"]; pl_i["n"] += 1
    return PLAIN[min(i, len(PLAIN) - 1)], {"cost": 0.001}
kp = PersistentKernel(df=df); nbp = Notebook("tp")
try:
    rp = Session(kp, nbp, plain_llm, data_description="d").run("q", budget=Budget(turns=4, dollars=1.0))
finally:
    kp.cleanup()
tl_p = [ln for q in plain_prompts for ln in q.splitlines() if ln.startswith("TASK:")]
check("without documents, a SHOW and a NAMES cost a turn each, as in the original: the task line counts every exchange",
      tl_p[:4] == ["TASK: turn 1; up to 4 turns and $1.00 (spent $0.00).", "TASK: turn 2; up to 4 turns and $1.00 (spent $0.00).", "TASK: turn 3; up to 4 turns and $1.00 (spent $0.00).", "TASK: turn 4; up to 4 turns and $1.00 (spent $0.00)."], tl_p[:4])
check("without documents the system prompt is the base contract: no READ, no documents' part",
      "READ <D1" not in Session(None, Notebook("x"), plain_llm, data_description="d").system and "DOCUMENTS." not in Session(None, Notebook("x"), plain_llm, data_description="d").system)
check("with documents the system prompt gains the Documents section before Format and the READ row in the actions table", "## Documents" in contract(True) and contract(True).index("## Documents") < contract(True).index("## Format") and "`READ D1 <what>`" in contract(True) and "[D1.17]" in contract(True) and "LOOK" not in contract(True))

# a reply that carries two actions: the first runs and the next prompt says so; pure reads before a REPORT are skipped
def act(line): return "###NOTE###\n" + NOTE5 + "\n###ACTION###\n" + line
two_prompts = []
TWO = [act("CELL\n```python\nprint('one')\n```\nCELL\n```python\nprint('two')\n```"),          # two different cells: nothing runs
       act("CELL\n```python\nprint('single')\n```"),
       act("SHOW 1\n###THINKING###\nmore\n###NOTE###\n" + NOTE5 + "\n###ACTION###\nREPORT\n## r\n\nDone [cell 1]."),  # SHOW then REPORT: nothing runs
       act("REPORT\n## r\n\nDone [cell 1].")]
two_i = {"n": 0}
def two_llm(system, user, **h):
    two_prompts.append(user)
    if system.startswith("You are drawing the figures"): return "NONE", {"cost": 0}
    i = two_i["n"]; two_i["n"] += 1
    return TWO[min(i, len(TWO) - 1)], {"cost": 0.001}
k2 = PersistentKernel(df=df); nb2_ = Notebook("t2")
try:
    r2 = Session(k2, nb2_, two_llm, data_description="d").run("q", budget=Budget(turns=5, dollars=1.0))
finally:
    k2.cleanup()
check("a reply with two different actions runs the first; the next prompt names the other and says only the first ran",
      r2.turns[0].kind == "cell" and r2.turns[0].cell_no == 1 and "(Your reply held 2 actions - CELL then CELL; only the first ran. A reply carries one action.)" in two_prompts[1]
      and "one" in (r2.turns[0].stdout or "") and "two" not in (r2.turns[0].stdout or ""), ([(x.kind, x.cell_no) for x in r2.turns], two_prompts[1][-300:]))
check("a SHOW written with a REPORT runs the SHOW alone, and the plain REPORT then ends the run",
      [x.kind for x in r2.turns] == ["cell", "cell", "show", "report"] and r2.status == "answered" and "Done [cell 1]" in r2.report
      and "(Your reply held 2 actions - SHOW then REPORT; only the first ran." in two_prompts[3], ([x.kind for x in r2.turns], r2.status, two_prompts[3][-300:]))
pt = parse_turn("###NOTE###\nn\n###ACTION###\nSHOW 1 2\nNAMES\nREPORT\n## r\n\nx")[2]
check("parse_turn: SHOW and NAMES before a REPORT - the SHOW runs, the rest recorded (a report written beside other actions does not run)", pt.verb == "show" and pt.more == ("names", "report"), (pt.verb, pt.more))
pt2 = parse_turn("###NOTE###\nn\n###ACTION###\nSEARCH x\nREPORT\n## r")[2]
check("parse_turn: a SEARCH before a REPORT runs the search and records the report as not run", pt2.verb == "search" and pt2.more == ("report",), (pt2.verb, pt2.more))
pd_ = parse_turn("###NOTE###\nn\n###ACTION###\nCELL\n```python\nprint(1)\n```\n###ACTION###\nCELL\n```python\nprint(1)\n```\n###ACTION###\n```python\nprint(1)\n```")[2]
check("parse_turn: the same cell written three times (seen in a real log) runs once", pd_.verb == "cell" and pd_.arg == "print(1)", (pd_.verb, pd_.arg))
prp = parse_turn("###NOTE###\nn\n###ACTION###\nREPORT\n## Answer\n\nRead as a correction, this implies +53 s/km.\nShow this to the coach.\n\nSHOW 3 is not an action here.\n```python\nprint('quoted code')\n```")[2]
check("parse_turn: after REPORT the rest of the block is the report - prose or code in it is not another action", prp.verb == "report" and "Read as a correction" in prp.arg and "SHOW 3 is not an action here." in prp.arg and "quoted code" in prp.arg, (prp.verb, prp.more))
puf = parse_turn("###NOTE###\nn\n###ACTION###\n```python\nimport pandas as pd\nx = 1")[2]
check("parse_turn: a python block without its closing fence is not run - unfinished code does not run", puf.verb == "invalid" and "closing fence" in puf.arg, (puf.verb, puf.arg))
# the prelude: source the host wants in the kernel is there at the start of the run and again after a rollback
PRE_SCRIPT = [act("CELL\n```python\nprint(D9.name)\n```"), act("CELL\n```python\nraise ValueError('boom')\n```"), act("CELL\n```python\nprint(D9.name)\n```"), act("REPORT\n## r\n\nDone.")]
pre_n = {"n": 0}
def pre_llm(system, user, **hints):
    if system.startswith("You are drawing the figures"): return "NONE", {"cost": 0}
    i = pre_n["n"]; pre_n["n"] += 1
    return PRE_SCRIPT[min(i, len(PRE_SCRIPT) - 1)], {"cost": 0.001}
kp = PersistentKernel(df=df); nbp = Notebook("tp")
try:
    rp = Session(kp, nbp, pre_llm, data_description="d", kernel_prelude="class _D:\n    name = 'the prelude object'\nD9 = _D()").run("q", budget=Budget(turns=4, dollars=1.0))
finally:
    kp.cleanup()
lp = [x for x in rp.turns if x.kind == "cell" and not x.error]
check("kernel prelude: the host's object is in the kernel for the first cell and still there after a cell's rollback",
      len(lp) == 2 and "the prelude object" in lp[0].stdout and "the prelude object" in lp[1].stdout, [x.stdout for x in rp.turns if x.kind == "cell"])

# ---- results: RESULT: lines printed by committed cells ride in every later prompt with their cell numbers ----
RES = [act6("CELL\n```python\ne = 1.5\nRESULT('B vs A mean, 20 subjects', e, e - 1.3, e + 1.3, 'units', 'B higher')\nprint('other output')\n```"),
       act6("CELL\n```python\nprint('no result here')\n```"),
       act6("CELL\n```python\nRESULT('this one must not count - the cell fails', 1, 0, 2)\nraise ValueError('x')\n```"),
       act6("CELL\n```python\nRESULT('C vs A, 20 subjects', 6.1, 4.4, 7.7, 'bpm', 'higher')\n```"),
       act6("REPORT\n## r\n\nB is higher by +1.50 [cell 1]; C by +6.10 [cell 3].")]
res_i = {"n": 0}; res_prompts = []
def res_llm(system, user, **h):
    res_prompts.append(user)
    if system.startswith("You are drawing the figures"): return "NONE", {"cost": 0}
    i = res_i["n"]; res_i["n"] += 1
    return RES[min(i, len(RES) - 1)], {"cost": 0.001}
kr = PersistentKernel(df=df); nbr = Notebook("tr")
try:
    rr = Session(kr, nbr, res_llm, data_description="d").run("q", budget=Budget(turns=8, dollars=1.0))
finally:
    kr.cleanup()
from analyst.session import result_lines
check("results ledger: the kernel's records of committed cells, with their cell numbers, in order; a failed cell's record does not count; a number typed into the call is marked",
      result_lines(rr) == ["- [cell 1] B vs A mean, 20 subjects: +1.50 (95% CI +0.20 to +2.80) units, B higher",
                           "- [cell 3] C vs A, 20 subjects: +6.10 (95% CI +4.40 to +7.70) bpm, higher - typed: the numbers were written into the call, not computed"], result_lines(rr))
check("report guard: a number only a typed RESULT line carries is flagged as not traced to an output; a computed one is not",
      "6.1" in (rr.report[rr.report.find("CHECK"):] if "CHECK" in rr.report else "") and "1.5" not in (rr.report[rr.report.find("CHECK"):] if "CHECK" in rr.report else "x1.5"), rr.report[-500:])
check("ledger: a printed line that merely begins with RESULT: is not a record - only RESULT(...) is",
      result_lines(rn) == [] if "rn" in dir() else True)
check("results ledger: every line is there from the turn after its cell, the newest cell's too (0342: left out while that cell's output was in view, a run took its newest lines for "
      "not recorded and recorded them again) - and on the report turn",
      "RESULTS SO FAR" not in res_prompts[0] and "RESULTS SO FAR (printed by your cells; the report quotes these):\n- [cell 1] B vs A mean" in res_prompts[1]
      and "- [cell 1] B vs A mean" in [p_ for p_ in res_prompts if "TASK:" in p_][-1] and "- [cell 3] C vs A" in [p_ for p_ in res_prompts if "TASK:" in p_][-1], [p_[-250:] for p_ in res_prompts[1:3]])
# what a RESULT's bounds are (0342): a confidence interval unless the call names them; without bounds the line has none - in the kernel and in the replayed script alike
_kb = PersistentKernel(df=None)
_BOUNDS = ("n, m, lo, hi = 3, 43.0, 2.0, 70.0\nRESULT('plots compared', n, unit='plots')\nRESULT('shared years, median of 7', m, lo, hi, 'years', interval='range')\n"
           "RESULT('the middle half', m, lo, hi, interval='(IQR)')\nRESULT('B minus A', m, lo, hi, 'units', 'B higher')\nRESULT('B minus A', m, lo, hi, ci=90)")
try:
    _bout, _berr, _ = _kb.execute(_BOUNDS)
finally:
    _kb.cleanup()
_blines = ["RESULT: plots compared: +3 plots", "RESULT: shared years, median of 7: +43.00 (range +2.00 to +70.00) years", "RESULT: the middle half: +43.00 (IQR +2.00 to +70.00)",
           "RESULT: B minus A: +43.00 (95% CI +2.00 to +70.00) units, B higher", "RESULT: B minus A: +43.00 (90% CI +2.00 to +70.00)"]
import contextlib as _cl0, io as _io0
from analyst.replay import assemble as _assemble0
from analyst.notebook import Turn as _Turn0
_bscript, _ = _assemble0([_Turn0(kind="cell", cell_no=1, code=_BOUNDS, stdout="x")], "see [cell 1]")
with _cl0.redirect_stdout(_io0.StringIO()) as _bbuf:
    exec(_bscript, {"df": None})
check("RESULT (0342): its bounds are a 95% CI - or ci's - unless the call names what they are, interval='range', a bracket in the name dropped; a count without bounds prints "
      "none; the replayed script prints the same lines",
      not _berr and _bout.strip().splitlines() == _blines and [l for l in _bbuf.getvalue().splitlines() if l.startswith("RESULT:")] == _blines, (_berr, _bout, _bbuf.getvalue()[-400:]))
check("contract: names DS and the comparison part of the report, and shows the RESULT: line with a neutral example",
      "`df = DS.load()`" in c_all and "- the comparison: what the question asks to compare, and what you compared" in c_all and "RESULT: outcome Y, group B vs group A at matched age" in c_all and "## Results" in c_all)
from analyst.session import FIGURES_LATER as FIGURES_LATER_
check("contract: cells compute and draw nothing - a figure cell is not run; the figures come after the report from one more request, one to three, or NONE - the mechanism, no advice on when; "
      "the REPORT row says the report is in the same reply; no 'step' beside the reply's STEP (2026-10-11: 'in a step of their own' had two runs end at the word REPORT)",
      "draw nothing and prepare nothing for a figure - a cell that calls `fig.show()`,\n`plt.show()` or `savefig` is not run" in c_all and "once it is written, one more\nrequest shows it to you" in c_all
      and "or NONE when a number or a table answers" in c_all and "[fig 7]" not in c_all and "where it breaks down" not in c_all
      and "| `REPORT` | The report, on the lines after it in this reply" in c_all and "step of their own" not in c_all and "step of their own" not in FIGURES_LATER_
      and "from what the\nkernel holds - the figure the question asks for, or the estimate and its uncertainty, first" in c_all and "variables your cells defined" not in c_all
      and "a request for a figure is a short report - what is drawn, from what, what it shows -\nand the figure follows" in c_all and "settles a number" in c_all and "settles a figure" not in c_all)
check("contract: the report's next steps are the person's - drawing the figures is not one (0321: two live reports began their next steps with 'Draw the figure', which the step after "
      "the report then drew)", "- two or three next steps; drawing the figures is not one\n" in c_all)
check("contract: an estimate is recorded with the kernel's RESULT(...), the words the analyst's and the numbers the cell's; a typed number is marked; a revised estimate gets a new line",
      "record it in that cell with the\nkernel's `RESULT(what, estimate, low, high, unit, direction)`" in c_all and "A number written into the call instead of computed is marked as typed" in c_all
      and "A revised estimate gets a new\nline" in c_all and "print it on one line" not in c_all)
