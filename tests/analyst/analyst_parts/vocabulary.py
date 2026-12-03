# ---- the standing rule (2026-10-05): no task-specific or model-specific content in any prompt. Every authored text a model
# ---- reads is scanned for the vocabulary of the tasks this agent was tested on; docstrings and comments are not prompts.
import ast as _ast
from analyst.session import REWRITE_TASK, LAST_TURNS_LINE, REPORT_NOW, reviewer as reviewer_text, REVIEWER_WORDS_LENS
from bambooai.reading import READER_SYSTEM
from analyst import plain as plain_steps
_DOMAIN = re.compile(r"\b(athletes?|altitude|sea.level|heart.rate|HR|HRmax|hr_max|pace|runners?|race|marathon|venues?|surfaces?|terrain|km|laps?|weekly load|gap years|site name|F1|Formula|drivers?)\b", re.I)
def _authored_strings(path):
    tree = _ast.parse(open(os.path.join(ROOT, path), encoding="utf-8").read())
    docs = set()
    for node in _ast.walk(tree):
        body = getattr(node, "body", None)
        if isinstance(node, (_ast.Module, _ast.FunctionDef, _ast.AsyncFunctionDef, _ast.ClassDef)) and body and isinstance(body[0], _ast.Expr) and isinstance(getattr(body[0], "value", None), _ast.Constant):
            docs.add(id(body[0].value))
    return [n.value for n in _ast.walk(tree) if isinstance(n, _ast.Constant) and isinstance(n.value, str) and id(n) not in docs]
_texts = {"contract (plain)": contract(False, 0), "contract (documents, reviews)": contract(True, 8), "contract (context)": contract(False, 0, context=True),
          "reviewer": REVIEWER, "reviewer (context)": reviewer_text(True), "rewrite task": REWRITE_TASK, "reader": READER_SYSTEM, "last turns": LAST_TURNS_LINE, "report now": REPORT_NOW,
          "the steps in plain words": plain_steps.SYSTEM}
for _path in ("analyst/session.py", "analyst/plain.py", "analyst/tools.py", "bambooai/reading.py", "analyst/routines.py", "bambooai/routines_host.py", "analyst/context.py", "analyst/coder.py", "analyst/codebook.py", "analyst/coded.py", "analyst/profile.py"):
    for _k, _t in enumerate(_authored_strings(_path)):
        _texts[f"{_path} string {_k}"] = _t
_hits = {name: sorted({m.group(0) for m in _DOMAIN.finditer(t)}) for name, t in _texts.items() if _DOMAIN.search(t)}
check("standing rule: no prompt text a model reads carries the tested tasks' vocabulary - contract (plain, documents, context), reviewer (five lenses and six), rewrite, reader, the routines' promoter, the context map, the coder, and every string the session, tools, reader, routines, context, coder and codebook send (the seed codebook is data, not scanned)",
      not _hits, _hits)
# Quick and Deep make no reviewer call at all (2026-10-05)
nr_systems = []
def noreview_llm(system, user, **h):
    nr_systems.append(system[:40])
    if system.startswith("You are drawing the figures"): return "NONE", {"cost": 0}
    if system.startswith("You are the reviewer"): return "###REVIEW###\n- The question requires: x\n- Established: y\n- Most consequential problem: none\n- Verdict: REPORT done", {"cost": 0.01}
    return (act6("REPORT\n## r\n\nDone [cell 1].") if sum(1 for x in nr_systems if x.startswith("You are the analyst")) >= 2 else act6("CELL\n```python\nprint('RESULT: x, 5 units: +1 (95% CI 0 to 2), up')\n```")), {"cost": 0.001}
kn = PersistentKernel(df=df); nbn = Notebook("tn")
try:
    rn = Session(kn, nbn, noreview_llm, data_description="d").run("q", budget=Budget(turns=6, dollars=1.0, review_every=0))
finally:
    kn.cleanup()
check("no reviews outside Adaptive: a run without reviews makes no reviewer call, and no review is on its record",
      rn.status == "answered" and not any(x.startswith("You are the reviewer") for x in nr_systems) and not any(t.kind == "review" for t in rn.turns), (rn.status, nr_systems))

# a review with no verdict is not used: no REVIEW block, no review turn; the run goes on
nv_prompts = []
def noverdict_llm(system, user, **hints):
    if system.startswith("You are drawing the figures"): return "NONE", {"cost": 0}
    if system.startswith("You are the reviewer"): return "It looks fine to me.", {"cost": 0.001}
    nv_prompts.append(user)
    return (act6("REPORT\n## r\n\nDone [cell 1].") if len(nv_prompts) >= 3 else act6("CELL\n```python\nprint(1)\n```")), {"cost": 0.001}
kv = PersistentKernel(df=df); nbv = Notebook("tv")
try:
    rvv = Session(kv, nbv, noverdict_llm, data_description="d").run("q", budget=Budget(turns=6, dollars=1.0, review_every=1))
finally:
    kv.cleanup()
check("review: a reply that names no verdict is not used - no REVIEW block, no review turn - and the run goes on to its report",
      rvv.status == "answered" and not any("REVIEW (" in u for u in nv_prompts) and not any(t.kind == "review" for t in rvv.turns),
      (rvv.status, [t.kind for t in rvv.turns]))
pr_ = parse_review("Some preamble\n###REVIEW###\n- The question requires: X by group\n  and its interval.\n- Established: nothing yet\n- Most consequential problem: none\n- Verdict: NARROW only the pooled X is supported")
check("parse_review: a field running on to the next line is joined; NARROW parsed with its conclusion", pr_ and pr_["requires"] == "X by group and its interval." and pr_["verdict"] == "NARROW" and pr_["arg"] == "only the pooled X is supported", pr_)
check("review timing: before turns 9, 17... for 8; never before the first; none without reviews",
      Session.is_review(Budget(turns=50, review_every=8), 9) and not Session.is_review(Budget(turns=50, review_every=8), 8)
      and not Session.is_review(Budget(turns=50, review_every=0), 9) and not Session.is_review(Budget(turns=50, review_every=8), 1))
