# ---- search: a per-run budget, the view capped with a handle, the record whole ----
SEARCHES = ["###NOTE###\n" + NOTE + "\n###ACTION###\nSEARCH query %d" % i for i in range(6)] + ["###NOTE###\n" + NOTE + "\n###ACTION###\nREPORT\n## r\n\nDone."]
seen_s = {"prompts": []}
def search_llm(system, user, **hints):
    seen_s["prompts"].append(user)
    if system.startswith("You are drawing the figures"): return "NONE", {"cost": 0}
    i = len(seen_s["prompts"]) - 1
    return SEARCHES[min(i, len(SEARCHES) - 1)], {"cost": 0.001}
calls = {"n": 0}
def fake_search(q):
    calls["n"] += 1
    return "SOURCED CLAIMS:\n- a figure [1]\n\nSOURCES:\n[1] x - https://x\n\nSUMMARY:\n" + ("long digest\n" * 1100) + "the last line survives", {"cost": 0.052}
k7 = PersistentKernel(df=df); nb7 = Notebook("t7")
try:
    r7 = Session(k7, nb7, search_llm, data_description="d", search=fake_search).run("q", budget=Budget(turns=10, dollars=1.0, searches=4))
finally:
    k7.cleanup()
srch = [t for t in r7.turns if t.kind == "search"]
check("search budget: the seam is called four times, the fifth and sixth SEARCH answer from budget without a call",
      calls["n"] == 4 and len(srch) == 6 and srch[4].stdout.startswith("(search budget") and srch[5].stdout.startswith("(search budget"), (calls["n"], len(srch)))
p2 = seen_s["prompts"][1]
check("search view: a digest past the 12,000-character safety cap is cut from the middle - its head and its last line both in the prompt, the marker naming SHOW SEARCH 1 - the record keeps it whole",
      "SOURCED CLAIMS:" in p2 and "the last line survives" in p2 and "omitted from the middle for length; SHOW SEARCH 1 for all" in p2 and len(srch[0].stdout) > 13000, p2[-400:])
_ps = seen_s["prompts"]
check("what a search cost counts in what the run has spent, as a model call does (0341: a run's four searches cost more than its thirteen turns, and its task line counted none of "
      "them); once the run has searched, every turn's task line says how many searches are left - the first turn's says nothing of them - and a search the budget answered costs nothing",
      "searches left" not in _ps[0].lower()
      and "TASK: turn 2; up to 10 turns and $1.00 (spent $0.05). Web searches left in this run: 3." in _ps[1]
      and "TASK: turn 3; up to 10 turns and $1.00 (spent $0.11). Web searches left in this run: 2." in _ps[2]
      and "TASK: turn 5; up to 10 turns and $1.00 (spent $0.21). Web searches left in this run: 0." in _ps[4]
      and "TASK: turn 6; up to 10 turns and $1.00 (spent $0.21). Web searches left in this run: 0." in _ps[5]
      and "(searches left in this run" not in "".join(_ps), [p[-150:] for p in _ps[:6]])
check("SHOW SEARCH 1 re-opens the whole digest", len(nb7.render_search(r7.id, 1)) > 13000 and "--- search 1: query 0 ---" in nb7.render_search(r7.id, 1))
# ---- a cell_start event precedes every cell run (the executor chip shows Executing) ----
events10 = []
k10 = PersistentKernel(df=df); nb10 = Notebook("t10")
try:
    Session(k10, nb10, thread_llm_factory(["###NOTE###\n" + NOTE + "\n###ACTION###\nCELL\n```python\nprint(1)\n```", "###NOTE###\n" + NOTE + "\n###ACTION###\nREPORT\n## r\n\nOne."]), data_description="d", emit=events10.append).run("q", budget=Budget(turns=3, dollars=1.0))
finally:
    k10.cleanup()
kinds10 = [e.get("type") for e in events10]
check("events: cell_start is emitted right before the cell's result", "cell_start" in kinds10 and kinds10.index("cell_start") < kinds10.index("cell"), kinds10)

# ---- Quick is five turns; the last-turns line never lands on the first turn (2026-09-09) ----
_seen = []
def _spy_llm(system, user, **hints): _seen.append(user); return "###NOTE###\n" + NOTE + "\n###ACTION###\nREPORT\n## r\n\nOne.", {"cost": 0.001}
k11 = PersistentKernel(df=df); nb11 = Notebook("t11")
try:
    Session(k11, nb11, _spy_llm, data_description="d").run("q", budget=Budget(turns=2, dollars=1.0))
finally:
    k11.cleanup()
check("quick: a two-turn budget's first turn is not told the budget is nearly gone (it fires on the last turn itself)", _seen and "nearly gone" not in _seen[0], _seen[0][-160:] if _seen else "")

# ---- plain statement over metaphor: in the report's contract and in the rewrite task (2026-09-08) ----
from analyst.session import REWRITE_TASK as _RW
check("prose: the contract and the rewrite both ask for direct statements, never metaphor", "never metaphor" in open(os.path.join(ROOT, "analyst", "contract.md")).read() and "never let a metaphor" in _RW)
check("rewrite task: the figure citations stay, at the end of the sentence that says what the figure shows (2026-10-11); a [fig n] in the rewrite is no unverified number for the guard",
      "keep that citation at the end of the sentence that says what the figure shows" in _RW and report.guard_rewrite("The spread is in the figure [fig 12].", "x [fig 12]") == "")
# a passage's quote and citation survive the rewrite (2026-10-16: a live rewrite paraphrased every quote and dropped every [C.n] -
# the Simplified view had no chips); the guard says so when one is dropped, as it says of a number the report never had
_rep_q = 'He wrote *"Benene var tunge"* - "the legs were heavy" (*rendered*) [C.807]; the day before [C.806]; the plan [D1.2]; count 3 [cell 4].'
check("rewrite task: a passage cited as [C.n] or [Dn.m] keeps its citation and its quoted words verbatim, with the rendered mark; [cell n] is dropped",
      "keep the citation and the quoted words exactly as the report has them, with the *rendered* mark" in _RW and "a [cell n] citation is dropped" in _RW)
check("rewrite guard: the cited passages kept (bracketed or named bare) pass; a dropped one is disclosed by id; a dropped number and a dropped passage both, in one line",
      report.guard_rewrite('He wrote "Benene var tunge" [C.807], the day before C.806, the plan [D1.2]; count 3.', _rep_q) == ""
      and report.guard_rewrite('He wrote that the legs were heavy; the plan [D1.2]; count 3.', _rep_q) == "CHECK: the plain-language version dropped 2 cited passage(s) the report quotes (C.807, C.806); the quotes and their citations are in the technical report."
      and report.guard_rewrite('He wrote that the legs were heavy, 7.777 on average; the plan [D1.2].', _rep_q).startswith("CHECK: 1 number(s) in the plain-language version do not appear in the technical report (7.777). CHECK: the plain-language version dropped 2 cited passage(s)"),
      report.guard_rewrite('He wrote that the legs were heavy, 7.777 on average; the plan [D1.2].', _rep_q))

# ---- the prompt window: newest cell whole, earlier recent cells collapsed ----
nbw = Notebook("tw"); rw = nbw.new_run("q")
for i in range(5):
    nbw.runs[rw.id].turns.append(Turn(kind="cell", code="\n".join(f"line{j} = {j}" for j in range(30)), stdout=("out%d " % i) * 900, cell_no=i + 1))
view = nbw.render_cells(rw.id)
check("window: the newest cell's code and output ride whole; the two before it show 14 code lines and 1500 chars of output; older cells one line",
      view.count("--- cell") == 4 and "SHOW 5 for all" not in view and view.count("more lines (SHOW") == 3
      and "[cell 1]" in view and view.count("more characters; SHOW") == 3, (view.count("--- cell"), view.count("more lines (SHOW")))
# the cap's slack (2026-10-16): an output a line or two over 1500 rides whole - a live prompt read "[2 more characters; SHOW 1 for all]"
nbs = Notebook("ts"); rs = nbs.new_run("q")
for i, n in enumerate((1502, 1650, 1700, 40)):
    nbs.runs[rs.id].turns.append(Turn(kind="cell", code="x = 1", stdout="o" * n, cell_no=i + 1))
views = nbs.render_cells(rs.id)
check("window: an earlier cell's output within the slack of the cap (1502, 1650 chars) rides whole; one beyond it (1700) is cut at the cap with the count of what follows",
      "SHOW 1 for all" not in views and "SHOW 2 for all" not in views and "... [200 more characters; SHOW 3 for all]" in views
      and re.search(r"^o{1502}$", views, re.M) and re.search(r"^o{1650}$", views, re.M) and re.search(r"^o{1500}$", views, re.M) and not re.search(r"^o{1700}$", views, re.M),
      [l for l in views.splitlines() if "SHOW" in l])
check("guard: a constant that appears in a cell's code (a filter bound) is not flagged as unverified",
      report.numbers_missing("laps with pace 2.8-8 min/km gave 1.069 [cell 1]", ["ratio 1.069"] + ["q = df[(df.pace >= 2.8) & (df.pace <= 8)]"]) == [])

# ---- guards edge cases ----
check("guard: years and small integers are not policed; rounding is tolerated",
      report.numbers_missing("In 2024 we saw 3 groups and a mean of 1.70", ["mean 1.699"]) == [])
check("guard: a real missing number is reported", report.numbers_missing("the estimate is 42.5", ["nothing"]) == ["42.5"])
check("guard: the last number of a sentence is read like any other (0392) - the full stop that ends the sentence is no part of it, nor is one before a bracket or a quotation mark that "
      "closes there, or the first of three dots. Until then a number right before a full stop was read as none, and never checked",
      report.numbers_missing("The gap is 0.57.", ["x"]) == ["0.57"] and report.numbers_missing("It grew to 1,234.", ["x"]) == ["1234"] and report.numbers_missing("There are 12. And more.", ["x"]) == ["12"]
      and report.numbers_missing('He said "it is 0.57." (It was 12.5.)', ["x"]) == ["0.57", "12.5"] and report.numbers_missing("It ends on 0.57...", ["x"]) == ["0.57"]
      and report.numbers_missing("The gap is 0.57.", ["gap 0.5712"]) == [] and report.numbers_missing("It was 1.5e3.", ["x"]) == ["1.5e3"]
      and report.guard_technical("The gap is 0.57.", ["x"]) == "CHECK: 1 number(s) in this report were not printed by any cell (0.57). Treat them as unverified.",
      (report.numbers_missing("The gap is 0.57.", ["x"]), report.numbers_missing('He said "it is 0.57." (It was 12.5.)', ["x"])))
check("... and so in what a text is checked against: a number that ends a sentence there is one to round to",
      report.numbers_missing("About 612 units", ["the top was 611.8."]) == [] and report.numbers_missing("About 614 units", ["the top was 611.8."]) == ["614"])
check("... a dot inside a longer token is still no end of a number: a version, a date, a file's name, an address stay unread, with or without a full stop after them",
      report.numbers_missing("pandas 2.2.3. Python 3.12.x, on 28.11.2026. See plot12.png, 12.png and 10.0.0.12.", ["x"]) == []
      and report.numbers_missing("The next sentence follows at once: 0.57.The", ["x"]) == [],
      report.numbers_missing("pandas 2.2.3. Python 3.12.x, on 28.11.2026. See plot12.png, 12.png and 10.0.0.12.", ["x"]))
check("... the number that opens a line as the mark of a list's item, or of a numbered heading, is no number of the text - the old rule left it unread by the way, for its full stop; "
      "a number of the item itself is read, and so is a number that opens a line and is no mark",
      report.numbers_missing("10. Loam leads\n11) Clay leads\n  12. Sand\n## 13. Limitations\n> 14. quoted", ["x"]) == [] and report.numbers_missing("10. Loam leads by 77.7.", ["x"]) == ["77.7"]
      and report.numbers_missing("It was\n42.5 in all, of\n4250. That is all, or\n425.", ["x"]) == ["42.5", "425", "4250"],
      report.numbers_missing("10. Loam leads\n11) Clay leads\n  12. Sand\n## 13. Limitations\n> 14. quoted", ["x"]))

# ---- the contract has no benchmark vocabulary ----
import re
c = open(os.path.join(ROOT, "analyst", "contract.md")).read()
