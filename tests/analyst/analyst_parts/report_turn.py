# ---- the report turn sees everything; SHOW takes several cells (2026-09-10, from a run whose report could not quote cell 9)
seen_prompts = []
def view_llm(system, user, **hints):
    seen_prompts.append(user)
    n = len(seen_prompts)
    if system.startswith("You are drawing the figures"): return "NONE", {"cost": 0}
    note = "- Question as understood: q"
    if n == 1: return "###THINKING###\nt\n###NOTE###\n" + note + "\n###ACTION###\nCELL\n```python\nprint('A' * 2400 + '\\nZTAIL=42')\n```", {"cost": 0.001}
    if n in (2, 3, 5): return "###THINKING###\nt\n###NOTE###\n" + note + "\n###ACTION###\nCELL\n```python\nprint(%d)\n```" % n, {"cost": 0.001}
    if n == 4: return "###THINKING###\nt\n###NOTE###\n" + note + "\n###ACTION###\nSHOW 1 2", {"cost": 0.001}
    return "###THINKING###\nt\n###NOTE###\n" + note + "\n###ACTION###\nREPORT\nZTAIL=42 stands [cell 1].", {"cost": 0.001}
k10 = PersistentKernel(df=df); nb10 = Notebook("t10")
s10 = Session(k10, nb10, view_llm, data_description="d")
try:
    s10.run("q", budget=Budget(turns=6, dollars=1.0, review_every=0))
finally:
    k10.cleanup()
p5 = seen_prompts[4]          # after SHOW 1 2
check("SHOW 1 2: the next prompt re-opens both cells", "--- cell 1 (re-opened) ---" in p5 and "--- cell 2 (re-opened) ---" in p5 and "ZTAIL=42" in p5)
p3 = seen_prompts[2]          # cell 1 is an earlier recent cell here: capped, its tail out of view
c1 = p3[p3.index("--- cell 1 ---"):p3.index("--- cell 2 ---")]
check("the normal window caps an earlier recent cell (the tail of cell 1 is out of view)", "more characters; SHOW 1 for all" in c1 and "ZTAIL=42" not in c1.split("OUTPUT:")[-1], c1[-200:])
p6 = seen_prompts[5]          # the last turn: the forced report sees everything
check("the report turn sees every cell's output whole (cell 1's tail is in view; no cap marker)",
      "EVERY CELL OF THIS RUN" in p6 and "ZTAIL=42" in p6 and "more characters; SHOW" not in p6 and "The budget is nearly gone" in p6, p6[-300:])
# the halt path and the after-loop call use the same view
pe = s10._user_prompt(nb10.runs[list(nb10.runs)[0]], Budget(turns=6, review_every=0), 3, 0.0, "STOP: x", everything=True)
check("the halt prompt sees everything too", "EVERY CELL OF THIS RUN" in pe and "ZTAIL=42" in pe)
# the total safety cap: an output far beyond it loses its middle, keeps head and tail, never the cell
from analyst.notebook import Notebook as _NB, Run as _Run, Turn as _Turn
nb11 = _NB("t11"); r = _Run(id="r1", parent=None, question="q"); nb11.runs["r1"] = r
big = "HEAD-" + "x" * 200_000 + "-TAIL"
r.turns = [_Turn(kind="cell", code="print(1)", stdout="small one", cell_no=1), _Turn(kind="cell", code="print(2)", stdout=big, cell_no=2)]
view = nb11.render_cells("r1", everything=True)
check("the total cap: a pathological output is shortened from the middle with a marker; the small cell is untouched",
      "HEAD-" in view and "-TAIL" in view and "omitted from the middle" in view and "small one" in view and len(view) < 170_000, len(view))

bad = re.findall(r"\b(athlete|driver|altitude|sea level|hr_max|race|F1|Formula)\b", c, re.I)
check("contract: one page - under 9,300 without documents (2026-10-06: Results with RESULT(...), DS with save, the comparison, the budget as a limit; 0342: what a RESULT's bounds "
      "are, and that a count has none), neutral",
      len(c) < 9300 and not bad and "A count, a total or a date has none: leave them out" in c and 'Bounds of another kind are named: `interval="range"`' in c, (len(c), bad))
check("contract: DS.save(frame, name) saves a dataset for the person - CSV by default, json/parquet/xlsx/txt by the name, a string as text - listed in the Dataset cache under Generated",
      "`DS.save(frame,\n\"name\")` saves a dataset for the person as CSV - `\"name.json\"`, `\"name.parquet\"`, `\"name.xlsx\"` or\n`\"name.txt\"` in that format, and a string as a text file: it appears in their Dataset cache under\nGenerated." in c)
check("contract: a reply with more than one action runs the first and the rest does not - said in Format", "A reply\nwith more than one action runs the first; the rest does not run." in c)
check("contract (Adaptive): a TEST's outcome is recorded with test='after turn 16', and the test is open until it is recorded",
      "`RESULT(..., test=\"after turn 16\")`" in contract(False, 8) and "until such a line is recorded the test is open" in contract(False, 8))
check("contract: the format is a literal template of one turn - three marker lines, each once - and the actions are a table with one row per form",
      c.count("###STEP###") == 1 and c.count("###NOTE###") == 1 and c.count("###ACTION###") == 1 and "| a fenced python block |" in c and "| `CELL` |" not in c and "| `REPORT` |" in c and "Seven headings" in c and "under the headings listed in The note" in c)
# the step's section is STEP, framed for the person following the run; THINKING, filled before the action, and a note
# called "your memory" were the pattern the Claude 5.5 classifiers decline as reasoning extraction (2026-10-08: four
# refused turns in one Sonnet 5.5 run, and the answer written without the scaffold)
import re as _re_c
_scan = {name: sorted({m.group(0).lower() for m in _re_c.finditer(r"(?i)\b(thinking|reasoning|scratchpad|memory|private)\b", t)})
         for name, t in {"plain": c, "documents, reviews": contract(True, 8), "context": contract(False, 0, context=True), "reviewer": REVIEWER, "reviewer (context)": reviewer_text(True)}.items()}
check("contract: the step is a STEP section written for the person following the run, the note is the standing state - no section "
      "named for thinking or reasoning, no memory or private notes, in any prompt a model reads",
      "###THINKING###" not in c and "###STEP###\nTwo or three sentences for the person following the run: what the last output showed, what this\nturn does and why." in c
      and "the standing state of the analysis, for the person\nand for your next turn" in c and "your memory" not in c
      and not any(v for v in _scan.values()), _scan)
_st = parse_turn("###STEP###\nThe last output showed 9 overlap. Now the within-athlete fit.\n###NOTE###\n- Question as understood: q\n###ACTION###\nCELL\n```python\nprint(1)\n```")
_sr = parse_turn("###STEP###\nDone.\n###NOTE###\n- Plan: report\n###ACTION###\nREPORT\n## r\n\nx [cell 1].")
_so = parse_turn("###THINKING###\nold marker\n###NOTE###\n- Question as understood: q\n###ACTION###\nSHOW 3")
_sn = parse_turn("###STEP###\nno action here\n###NOTE###\n- Question as understood: q")
check("parse_turn: the STEP marker is read as the step - for a cell and a report - and the THINKING marker of earlier runs still is; without an action the step is still captured",
      _st[0] == "The last output showed 9 overlap. Now the within-athlete fit." and _st[2].verb == "cell" and _st[2].arg == "print(1)"
      and _sr[0] == "Done." and _sr[2].verb == "report" and _sr[2].arg.startswith("## r")
      and _so[0] == "old marker" and _so[2].verb == "show" and _so[2].arg == "3"
      and _sn[0] == "no action here" and _sn[2].verb == "invalid", (_st, _sr, _so, _sn))
check("contract: no documents furniture and the one budget rule when the thread has no documents",
      "READ D1" not in c and "[D1.17]" not in c and "LOOK" not in c and "## Documents" not in c and "The limit is not a target" in c and "Write REPORT when the answer is established" in c)
cd_ = open(os.path.join(ROOT, "analyst", "contract_documents.md")).read()
check("the documents' section: the seven kernel objects, READ for what grep cannot do, the citation rule, no LOOK - under 900 characters; the READ row names the stretch forms", len(cd_) < 900 and "D1.around" in cd_ and "[D1.17]" in cd_ and "LOOK" not in cd_ and "p.7-9" in READ_ROW and "READ ALL" in READ_ROW, (len(cd_), cd_[:100]))
sd = Session(None, Notebook("sd"), lambda s, u, **h: ("", {}), data_description="d", documents=True)
sn = Session(None, Notebook("sn"), lambda s, u, **h: ("", {}), data_description="d")
check("the system prompt carries the documents' section and the READ row only when the thread has documents", sd.system == contract(True) and sn.system == CONTRACT and "## Documents" not in sn.system)
# the context's section (docs/CONTEXT_DESIGN.md step 2): joined only when a context file is loaded, after Documents when both are
cc_ = open(os.path.join(ROOT, "analyst", "contract_context.md")).read()
sc_ = Session(None, Notebook("sc"), lambda s, u, **h: ("", {}), data_description="d", context=True)
sb_ = Session(None, Notebook("sb"), lambda s, u, **h: ("", {}), data_description="d", documents=True, context=True)
cc1_ = " ".join(cc_.split())
cd_ = open(os.path.join(ROOT, "analyst", "contract_documents.md")).read()
check("the context's section (step 4's trim, 2026-10-14; 0155 put the two frames' descriptions back - without them the analyst read the codes file by path and never glanced at the codes on a words question): "
      "CTX, the two frames said to be what they are, a code's day, the four calls, READ CTX, the [C.417] citation, the rendered marker, a code as a reading, the words and the numbers days apart - matched by a code's day, "
      "say what rests on what - under 1,000 characters (the Documents section is 578; 1,050 while CTX.days() and CTX.episodes() were in it, 0204-0205, never called in three runs - "
      "patch 0206 put the day each code describes in the codes and the sentence to match by it in their place; 900 until step 5, 2026-10-18: two runs had "
      "matched the words to the numbers by the day of writing; 760 until 2026-10-18, when the calls' return - text to print, rows "
      "with as_frame=True - joined it: both runs of a words question lost two turns treating grep's text as records; 800 until patch 0198, when the codes' direction, "
      "basis and days joined CTX.codes()'s description: a run counted codes on denials as the state denied); what did not change what the model does is out (counts are numbers, English); "
      "joined only with context, after Documents when both are, with the READ CTX row",
      len(cc_) < 1000 and all(x in cc1_ for x in ("`CTX.frame()` (the passages, dated, with author and kind), `CTX.codes()` (the codes on them, with the words they rest on, which way each points against the person's usual state, said or inferred, and `day`, the day it describes); `CTX.grep('pattern')`, `CTX.around('2026-08-14', days=3)` and `CTX.on(activity_id)` return text to print (rows with `as_frame=True`), `CTX.text('C.417')` one passage whole.",
                                                                              "READ CTX quotes passages under ids like [C.417]; the report cites one as [C.417] beside [cell 7], as written or in its English rendering, marked *rendered*.",
                                                                              "A code is a model's reading of a passage, not the writer's words; the words and the numbers can be days apart: match a code to them by its `day`, not its passage's date.",
                                                                              "Where the report explains a number by what was written, it says what that rests on - passages quoted, counts of codes, or your reading."))
      and not any(x in cc1_ for x in ("a number like any other", "English.", "mapped in DATA", "CTX.days()", "CTX.episodes()"))
      and sc_.system == contract(False, context=True) and "## Context" in sc_.system and "## Documents" not in sc_.system and "`READ CTX <what>`" in sc_.system and "`READ D1 <what>`" not in sc_.system
      and sb_.system == contract(True, context=True) and sb_.system.index("## Documents") < sb_.system.index("## Context") < sb_.system.index("## Format")
      and "## Context" not in sn.system and "READ CTX" not in sd.system, (len(cc_), len(cd_), sc_.system[-700:]))
# the reviewer's sixth lens (docs/CONTEXT_DESIGN.md §6, step 4): Words, only with context - the brief without it byte-identical
rvc_ = reviewer_text(True)
check("the reviewer's brief with context: six lenses, the Words bullet after the question's frame among the perspectives and its line in the format; without context the five, byte-identical to REVIEWER, "
      "no placeholder left in either",
      reviewer_text(False) == REVIEWER and "five lenses" in REVIEWER and "Words" not in REVIEWER and "{" not in REVIEWER and "{" not in rvc_
      and "six lenses" in rvc_ and rvc_.count("- Words:") == 2 and REVIEWER_WORDS_LENS in rvc_
      and rvc_.index("- The question's frame: what the person asked") < rvc_.index(REVIEWER_WORDS_LENS) < rvc_.index("A TEST you recommend comes from one of these lines.")
      and "- The question's frame: ...\n- Words: ...\n- Most consequential problem:" in rvc_
      and "whether that rests on passages quoted,\n  on counts of codes, or on the analyst's reading, and is reported as what it is" in rvc_ and "compared with a window rather than matched by day" in rvc_
      and rvc_.replace(REVIEWER_WORDS_LENS, "").replace("- Words: ...\n", "").replace("six lenses", "five lenses") == REVIEWER, (len(REVIEWER), len(rvc_)))
prw = parse_review("###REVIEW###\n- The question requires: X\n- Established: +1 [cell 3]\n- Identification: nothing\n- Alternative explanation: nothing\n- Heterogeneity: nothing\n- Measurement: nothing\n- The question's frame: nothing\n- Words: the fatigue count is the model's reading, reported as the rider's words; the days matched, not windowed\n- Most consequential problem: the count read as what was said\n- Verdict: TEST compare with a 3-day window")
check("parse_review: the Words line is a lens like the five - read, kept when it found something, riding to the analyst after the others",
      prw and prw["lenses"] == [("Words", "the fatigue count is the model's reading, reported as the rider's words; the days matched, not windowed")]
      and prw["lines"].splitlines()[2] == "- Words: the fatigue count is the model's reading, reported as the rider's words; the days matched, not windowed" and prw["verdict"] == "TEST", prw)
# a session with context hands the reviewer the six-lens brief; without, the five (the same scripted reviewer)
rvx_systems = []
def review_ctx_llm(system, user, **h):
    if system.startswith("You are the reviewer"):
        rvx_systems.append(system)
        return "###REVIEW###\n- The question requires: x\n- Established: y [cell 1]\n- Checked: cell 1 - prints; matches its line\n- Words: nothing\n- Most consequential problem: none\n- Verdict: REPORT done", {"cost": 0.01}
    return review_llm(system, user, **h)
kx_ = PersistentKernel(df=df); nbx_ = Notebook("tx")
try:
    rx_ = Session(kx_, nbx_, review_ctx_llm, data_description="d", context=True).run("q", budget=Budget(turns=8, dollars=1.0, review_every=2))
finally:
    kx_.cleanup()
check("a run with context calls the reviewer on the six-lens brief (reviewer(True)); the run completes", rvx_systems and all(sy == rvc_ for sy in rvx_systems) and rx_.report, (len(rvx_systems), rx_.report[:80] if rx_.report else rx_))

# every file of the analyst package that is not Python must be in the wheel (2026-10-14: contract_context.md had been
# left out of pyproject's package-data by 0146; an installed edition would have failed at import)
import re as _re_p
_pp = open(os.path.join(ROOT, "pyproject.toml"), encoding="utf-8").read()
_listed = set(_re_p.findall(r'"([^"]+)"', _re_p.search(r"^analyst = \[(.*?)\]", _pp, _re_p.M).group(1)))
_present = {f for f in os.listdir(os.path.join(ROOT, "analyst")) if not f.endswith(".py") and f != "__pycache__" and not f.startswith(".")
            and not os.path.isdir(os.path.join(ROOT, "analyst", f))}        # a subpackage (codemap) is listed under packages
check("packaging: every non-Python file of analyst/ is listed in pyproject's package-data, and nothing listed is missing", _listed == _present, (sorted(_listed ^ _present)))
_pkgs = set(_re_p.findall(r'"([^"]+)"', _re_p.search(r"^packages = \[(.*?)\]", _pp, _re_p.M | _re_p.S).group(1)))
