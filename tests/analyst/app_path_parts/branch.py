
# a branch (2.9, patch 0319, docs/BRANCH_DESIGN.md): go on from a turn of a chain, another way, under a hint from the person -
# through the instance: the kernel at the state the kept turns left, the branch a chain of its own, the page told
from analyst.notebook import AGAIN_LINE
def _cell(code):
    return "###NOTE###\n" + NOTE + "\n###ACTION###\nCELL\n```python\n" + code + "\n```"
_REPORT = "###NOTE###\n" + NOTE + "\n###ACTION###\nREPORT\n## Answer\nDone.\n"
_WHICH = _cell("print('here:', sorted(n for n in ('one', 'two', 'three') if n in globals()), round(drew, 6) if 'drew' in globals() else None)")
_HINT = "HINT FROM THE PERSON (given after turn %d; it holds from there to the report):\n%s"

def _go_on(script, of, turn, hint="keep the two apart", **more):
    """A branch of chain `of` after its turn `turn`, the person typing `hint`: (its run or None, what the page was sent, the analyst's prompts)."""
    state.update(i=0, script=script); n0, was = len(state["calls"]), BAMBOO.chain_id
    while not BAMBOO.output_manager.input_queue.empty(): BAMBOO.output_manager.input_queue.get()     # what earlier checks typed and nothing read
    BAMBOO.output_manager.add_user_input(hint)
    BAMBOO.pd_agent_converse(thread_id="2909", chain_id=of, after=turn, **more)
    sent = []
    while not q.empty(): sent.append(json.loads(q.get()))
    made = BAMBOO.notebook.runs.get(str(BAMBOO.chain_id)) if BAMBOO.chain_id != was else None           # a refusal takes no chain id
    return made, sent, [u for a, u in state["calls"][n0:] if "TASK: turn" in u]

def _drew(cell):
    return cell.stdout.split("drew")[1].split()[0]

BAMBOO.df, BAMBOO.df_id = df, "d1"
_first = _chain([_cell("one = 1\nprint('one')"), _cell("import random\ndrew = random.random()\ntwo = one + 1\nprint('two', two, 'drew', round(drew, 6))"),
                 _cell("print(no_such_name)"), _cell("three = two + 1\nprint('three', three)"), _REPORT], _talk.id)
_first.turns[0].usage["elapsed"] = 7.0                   # the time its first turn took: a branch's closing card counts its own turns' time
_k = BAMBOO._kernel
# the drafts of a brief its analysis ran under (0331): plots kept under the first run - a branch's Brief tab asks for them under the branch's chain
from analyst import draft as _dr
_plots_b, _keys_b = _dr.Plots(BAMBOO._user_storage()), ("a1a1a1a1a1a1", "b2b2b2b2b2b2")
for _n, _kb in enumerate(_keys_b):
    _plots_b.put("2909", _first.id, _kb, '{"data": [{"type": "bar", "y": [%d]}], "layout": {}}' % (_n + 1))
_send_was, _at_id = BAMBOO.output_manager.send_chain_id, []
def _send_seen(thread_id, chain_id, *a, **kw):                    # what is kept under the new chain when it is announced
    _at_id.append([_kb for _kb in _keys_b if _plots_b.get("2909", chain_id, _kb) is not None])
    return _send_was(thread_id, chain_id, *a, **kw)
BAMBOO.output_manager.send_chain_id = _send_seen
try:
    _b, _sent, _prompts = _go_on([_WHICH, _REPORT], _first.id, 2, mode="quick")      # whatever mode the page sends, it runs in the first run's
finally:
    BAMBOO.output_manager.send_chain_id = _send_was
check("0319: a branch goes on from a turn in the kernel the thread has, at the state the kept turns left: nothing is run again - the number a kept cell drew "
      "without a seed is the one it drew - and what the chain made after that turn is not there",
      _b is not None and BAMBOO._kernel is _k and _k.last_goto["replayed"] == [] and f"{_k.uid}:{_k.last_goto['step']}" == _first.cells()[1].snap
      and _b.cells()[-1].stdout.strip() == f"here: ['one', 'two'] {_drew(_first.cells()[1])}" and BAMBOO._kernel_tip == _b.id, (_b and _b.cells()[-1].stdout, _k.last_goto))
check("0319: the branch is a chain of its own beside the one it goes on from - the same parent, question, mode and limits - with the chain, the turn and the hint "
      "on its record, the kept turns marked, its own cell numbered on; the chain it left is as it was",
      _b.parent == _talk.id and _b.question == _first.question and _b.mode == "Deep" and _b.budget == _first.budget and _b.branch == {"of": _first.id, "turn": 2}
      and _b.hints == [{"turn": 2, "text": "keep the two apart"}] and [t.kept for t in _b.turns[:2]] == ["kept", "kept"] and [c.cell_no for c in _b.cells()] == [1, 2, 3]
      and _b.status == "answered" and [c.cell_no for c in _first.cells()] == [1, 2, 3] and _first.cells()[2].code.startswith("three") and not any(t.kept for t in _first.turns),
      (_b.branch, _b.hints, _b.budget, [c.cell_no for c in _b.cells()]))
if os.path.exists(_plots_b._path("2909", _b.id, _keys_b[0])):
    os.remove(_plots_b._path("2909", _b.id, _keys_b[0]))           # as a branch made before 0331 has it: nothing kept under its own chain
_appm = sys.modules["app"]; _up_was = getattr(_appm, "user_path", None)
_appm.user_path = lambda root, *p: os.path.join(BAMBOO._user_storage(), *p)      # the route's storage, the instance's
try:
    _via, _none = _wac.get(f"/architect/draft/2909/{_b.id}/{_keys_b[0]}"), _wac.get(f"/architect/draft/2909/{_b.id}/c3c3c3c3c3c3")
finally:
    if _up_was is None: del _appm.user_path
    else: _appm.user_path = _up_was
check("0331: a branch's Brief tab shows the drafts of the brief it runs under: their plots are kept under its own chain too, there when the chain is announced - the page asks "
      "for them under it at once; for a branch made before, which has none kept under it, the route finds them under the chains it went on from. A figure none of them has is not found",
      _at_id == [list(_keys_b)] and _plots_b.get("2909", _b.id, _keys_b[1]) == _plots_b.get("2909", _first.id, _keys_b[1]) == '{"data": [{"type": "bar", "y": [2]}], "layout": {}}'
      and _via.status_code == 200 and _via.get_json() == {"plot": {"data": [{"type": "bar", "y": [1]}], "layout": {}}} and _none.status_code == 404,
      (_at_id, _via.status_code, _none.status_code))
_line_b = BAMBOO.store.ledger().get(str(_b.id)) or {}
check("0321: the usage ledger's line of a branch counts its own cell - not the two it kept - and says the turn it went on from and the hint given there",
      _line_b.get("cells") == 1 and _line_b.get("branch") == {"turn": 2, "hint": "keep the two apart"} and _line_b.get("question") == _first.question
      and (BAMBOO.store.ledger().get(str(_first.id)) or {}).get("branch") == {} and (BAMBOO.store.ledger().get(str(_first.id)) or {}).get("cells") == 3, _line_b)
check("0319: the analyst is given the hint in every prompt of the branch, the first at the turn after the one kept, and nothing of the turns that were left",
      len(_prompts) == 2 and all(_HINT % (2, "keep the two apart") in u for u in _prompts) and "TASK: turn 3;" in _prompts[0] and "TASK: turn 4;" in _prompts[1]
      and not any("three = two + 1" in u or "no_such_name" in u for u in _prompts), [u[-300:] for u in _prompts])
_id = next((m for m in _sent if m.get("type") == "id"), {})
_start = next((m for m in _sent if m.get("type") == "pane_run_start"), {})
_end = next((m for m in _sent if m.get("type") == "pane_run_end"), {})
_cards = [(m.get("turn"), bool(m.get("kept"))) for m in _sent if m.get("type") == "pane_turn_start" and isinstance(m.get("turn"), int)]
_rows = [(m.get("cell_no"), m.get("kept")) for m in _sent if m.get("type") == "pane_cell"]
_ends = [bool(m.get("kept")) for m in _sent if m.get("type") == "pane_turn_end" and isinstance(m.get("turn"), int)]
check("0319: the page is told - the new chain with the chain and the turn it goes on from, and where it attaches; the run's card with the branch and its hint, in "
      "the first run's mode and limits; the kept turns' cards and cells first, each marked, each cell with the time it took; the closing card counting the "
      "chain's turns and the time of its own",
      (_id.get("chain_id"), _id.get("branch_of"), _id.get("branch_turn"), _id.get("parent_chain_id")) == (BAMBOO.chain_id, int(_first.id), 2, int(_talk.id))
      and _start.get("branch") == {"of": int(_first.id), "turn": 2, "hint": "keep the two apart"} and (_start.get("mode"), _start.get("of")) == ("Deep", _first.budget["turns"])
      and _cards == [(1, True), (2, True), (3, False), (4, False)] and _ends == [True, True, False, False] and _rows == [(1, "kept"), (2, "kept"), (3, None)]
      and [m.get("elapsed") for m in _sent if m.get("type") == "pane_cell"] == [c.elapsed for c in _b.cells()]
      and (_end.get("turns"), _end.get("cells")) == (4, 3) and _end.get("seconds") < 7 and _end.get("turn_map") is True,
      (_id, _start, _cards, _ends, _rows, _end.get("turns"), _end.get("seconds"), _end.get("turn_map")))
_bb, _sent_bb, _ = _go_on([_REPORT], _b.id, 1, "from a turn the branch kept")
_id_bb = next((m for m in _sent_bb if m.get("type") == "id"), {})
check("0319: a branch that goes on from a turn its chain kept from another is a branch of that other chain: its record says so, and the page is told so",
      _bb is not None and _bb.branch == {"of": _first.id, "turn": 1} and (_id_bb.get("branch_of"), _id_bb.get("branch_turn")) == (int(_first.id), 1)
      and next((m for m in _sent_bb if m.get("type") == "pane_run_start"), {}).get("branch", {}).get("of") == int(_first.id) and _bb.hints == [{"turn": 1, "text": "from a turn the branch kept"}],
      (_bb and _bb.branch, _id_bb))
# the kernel is gone: the cells the branch keeps are run again, and the one that drew a number prints another
BAMBOO._drop_kernel()
_c, _sent_c, _prompts_c = _go_on([_WHICH, _REPORT], _first.id, 4, "say which is larger")
_kc = BAMBOO._kernel
check("0319: with the kernel gone the cells the branch keeps are run again in a new one: the cell that drew a number printed another, so the branch marks it, holds "
      "the new output - the one its kernel has - and tells the analyst under the cell's header; the others only name their new states; the first chain's record is untouched",
      _c is not None and _kc is not _k and [c.kept for c in _c.cells()[:3]] == ["kept", "differs", "kept"] and _drew(_c.cells()[1]) != _drew(_first.cells()[1])
      and _c.cells()[-1].stdout.strip() == f"here: ['one', 'three', 'two'] {_drew(_c.cells()[1])}" and [c.snap.split(":")[0] for c in _c.cells()] == [_kc.uid] * 4
      and all(c.snap.startswith(_k.uid + ":") for c in _first.cells()) and ("--- cell 2 ---\n" + AGAIN_LINE) in _prompts_c[0] and _prompts_c[0].count(AGAIN_LINE) == 1
      and [m.get("kept") for m in _sent_c if m.get("type") == "pane_cell"][:4] == ["kept", "differs", "kept", "kept"],
      ([c.kept for c in _c.cells()], _c.cells()[-1].stdout, [c.snap for c in _c.cells()]))
# a state the kernel did not save (a generator in it): going back runs the cells since the last saved state again
_gen = _chain([_cell("gen = (n for n in range(3))\nseen = 'first'\nprint('seen', seen)"), _cell("later = 1\nprint('later')"), _REPORT], _talk.id)
_kg, _steps = BAMBOO._kernel, None
_g, _, _ = _go_on([_cell("print('next of gen:', next(gen), 'later' in globals())"), _REPORT], _gen.id, 1)
check("0319: a state the kernel could not save is reached by running its cell again; it printed what the record has, so the branch goes on in that kernel, unmarked",
      _g is not None and BAMBOO._kernel is _kg and len(_kg.last_goto["replayed"]) >= 1 and _g.cells()[0].kept == "kept" and _g.cells()[-1].stdout.strip() == "next of gen: 0 False",
      (_g and [c.kept for c in _g.cells()], _kg.last_goto))
_rnd = _chain([_cell("import random\ngen = (n for n in range(3))\nluck = random.random()\nprint('luck', round(luck, 6))"), _cell("later = 1\nprint('later')"), _REPORT], _talk.id)
_kr = BAMBOO._kernel
_r, _, _ = _go_on([_cell("print('luck now', round(luck, 6), 'later' in globals())"), _REPORT], _rnd.id, 1)
check("0319: ... and where the cell run again printed something else, the kernel does not hold what the record shows: a new kernel, the cell run once more, "
      "the branch marked and holding the output its kernel has",
      _r is not None and BAMBOO._kernel is not _kr and _r.cells()[0].kept == "differs" and _r.cells()[0].stdout != _rnd.cells()[0].stdout
      and _r.cells()[-1].stdout.strip() == "luck now " + _r.cells()[0].stdout.split()[1] + " False", (_r and [c.kept for c in _r.cells()], _r and _r.cells()[-1].stdout))
_pr = _chain([_cell("import random\ngen = (n for n in range(3))\nluck = random.random()\nprint('luck', round(luck, 6))"), _REPORT], _talk.id)
_ch = _chain([_cell("mine = 1\nprint('mine')"), _cell("more = 2\nprint('more')"), _REPORT], _pr.id)
_kp = BAMBOO._kernel
_on_ch, _, _ = _go_on([_cell("print('more there:', 'more' in globals())"), _REPORT], _ch.id, 1)
check("0319: ... but a cell of an earlier chain that printed something else when the kernel ran it again does not: the earlier chains' cells are run again as "
      "they are for any follow-up, and the branch goes on in the same kernel",
      _on_ch is not None and BAMBOO._kernel is _kp and len(_kp.last_goto["replayed"]) >= 2 and _on_ch.cells()[0].kept == "kept"
      and _on_ch.cells()[-1].stdout.strip() == "more there: False", (_on_ch and [c.kept for c in _on_ch.cells()], _kp.last_goto))
_slip = _chain([_cell("print(no_such_name)"), _cell("made = 1\nprint('made')"), _REPORT], _talk.id)
_ks = BAMBOO._kernel
_s, _, _ps = _go_on([_cell("print('made there:', 'made' in globals())"), _REPORT], _slip.id, 1)
check("0319: a branch after a turn that kept no cell - the chain's first cell failed - goes back to the state before that cell, in the same kernel, and the "
      "analyst is shown the failure it goes on from",
      _s is not None and BAMBOO._kernel is _ks and _ks.last_goto["step"] == 0 and _s.cells()[-1].stdout.strip() == "made there: False"
      and "YOUR LAST CELL FAILED" in _ps[0] and _s.turns[0].kept == "kept", (_s and _s.cells()[-1].stdout, _ks.last_goto))
_halt = _chain([_cell("half = 1\nprint('half')"), _cell("rest = 1\nprint('rest')"), _REPORT], _talk.id, stop_after_first=True)
_map_halt = next((m for m in _chain.sent if m.get("type") == "pane_run_end"), {}).get("turn_map")
_h, _, _ = _go_on([_cell("print('goes on:', 'half' in globals(), 'rest' in globals())"), _REPORT], _halt.id, 1)
check("0319: an analysis the person stopped can be gone on from a turn it kept", _halt.status == "stopped" and _h is not None and _h.status == "answered"
      and _h.cells()[-1].stdout.strip() == "goes on: True False", (_halt.status, _h and _h.cells()[-1].stdout))
_chain([_REPORT], _talk.id)
_map_none = next((m for m in _chain.sent if m.get("type") == "pane_run_end"), {}).get("turn_map")
check("0320: the closing card of a stopped analysis that kept a turn offers the Analysis map; one whose first reply was its report has no turn to go on from, and offers none",
      _map_halt is True and _map_none is False, (_map_halt, _map_none))
_two = _chain([_cell("aa = 1\nprint('aa')"), _cell("bb = 2\nprint('bb')"), _REPORT], _talk.id)
_send = BAMBOO.output_manager.send_chain_id
def _no_page(*a, **kw):
    raise RuntimeError("no page")
BAMBOO.output_manager.send_chain_id = _no_page
try:
    _go_on([_REPORT], _two.id, 1)
    _fell = False
except RuntimeError:
    _fell = True
finally:
    BAMBOO.output_manager.send_chain_id = _send
_after = _chain([_cell("print('bb there:', 'bb' in globals())"), _REPORT], _two.id)
check("0319: a branch takes the kernel off the chain's end it stood at; where the request then fails before its run starts, the kernel is not taken for warm: "
      "the next chain asked from that end finds what the chain made", _fell and _after.cells()[-1].stdout.strip() == "bb there: True", (_fell, _after.cells()[-1].stdout))
# what cannot be gone on from: said to the person, and nothing is started
def _refused(of, turn, hint="x"):
    n = len(BAMBOO.notebook.runs); made, sent, prompts = _go_on([_REPORT], of, turn, hint)
    return next((m["error"] for m in sent if "error" in m), "") if (made is None and len(BAMBOO.notebook.runs) == n and not prompts and not any(m.get("type") == "id" for m in sent)) else "STARTED"
# a chain that follows another: the cells before it are part of the state the branch goes on from
_SEES = _cell("print('sees:', sorted(n for n in ('par', 'kid', 'after_kid') if n in globals()))")
_par = _chain([_cell("par = 1\nprint('par')"), _REPORT], _talk.id)
_kid = _chain([_cell("kid = par + 1\nprint('kid', kid)"), _cell("after_kid = 1\nprint('after')"), _REPORT], _par.id)
_kk = BAMBOO._kernel
_held, _, _ = _go_on([_SEES, _REPORT], _kid.id, 1)
_was_held = BAMBOO._kernel is _kk and _kk.last_goto["replayed"] == [] and _held is not None and _held.cells()[-1].stdout.strip() == "sees: ['kid', 'par']" and [c.cell_no for c in _held.cells()] == [2, 3]
BAMBOO._drop_kernel()
_anew, _, _ = _go_on([_SEES, _REPORT], _kid.id, 1)
check("0319: a branch of a chain that follows another goes on from the state the whole path left - the earlier chain's cell and its own kept one, nothing after the "
      "turn: in the kernel that holds it, with nothing run again; with the kernel gone, the earlier chain's cells are run again as for any follow-up, then the kept ones",
      _was_held and _anew is not None and BAMBOO._kernel is not _kk and _anew.cells()[-1].stdout.strip() == "sees: ['kid', 'par']" and _anew.parent == _par.id
      and _anew.cells()[0].snap.startswith(BAMBOO._kernel.uid + ":") and _par.cells()[0].snap.startswith(BAMBOO._kernel.uid + ":"), (_was_held, _anew and _anew.cells()[-1].stdout))
_kid2 = _chain([_cell("print(no_such_name)"), _cell("kid2 = par + 1\nprint('kid2')"), _REPORT], _par.id)
_kk2 = BAMBOO._kernel
_under, _, _ = _go_on([_cell("print('sees:', sorted(n for n in ('par', 'kid2') if n in globals()))"), _REPORT], _kid2.id, 1)
check("0319: ... and where the turn kept no cell of the chain's own, the state is the one the earlier chain ended in: what that chain made is there",
      _under is not None and BAMBOO._kernel is _kk2 and _kk2.last_goto["replayed"] == [] and _under.cells()[-1].stdout.strip() == "sees: ['par']",
      (_under and _under.cells()[-1].stdout, _kk2.last_goto))
BAMBOO._drop_kernel(); _code, _par.cells()[0].code = _par.cells()[0].code, "raise ValueError('lost')"
_no_path = _refused(_kid.id, 1); _par.cells()[0].code = _code
BAMBOO._drop_kernel(); _code, _kid.cells()[0].code = _kid.cells()[0].code, "raise ValueError('gone')"
_no_cell = _refused(_kid.id, 1); _kid.cells()[0].code = _code
check("0319: where the state cannot be rebuilt - a cell of the earlier chain, or a kept cell, fails when run again - the person is told which, and nothing starts: "
      "no chain is announced, no run is made",
      _no_path == "The analysis cannot go on from turn 1: restoring the earlier analysis stopped after 0 of 1 cells: cell 1 failed on replay: ValueError: lost."
      and _no_cell == "The analysis cannot go on from turn 1: cell 2 failed when run again: ValueError: gone.", (_no_path, _no_cell))
said = {"turn": _refused(_first.id, 5), "hint": _refused(_first.id, 2, "  "), "thread": _refused("999999", 1)}
_first.status = "running"; said["running"] = _refused(_first.id, 2); _first.status = "answered"
_first.figure_asked = True; said["figure"] = _refused(_first.id, 2); _first.figure_asked = False
_car = [t.carry for t in _first.turns]
for t in _first.turns: t.carry = {}
said["before"] = _refused(_first.id, 2)
for t, c in zip(_first.turns, _car): t.carry = c
_rec = _first.data
_first.data = {**_rec, "name": "trial.csv"}; BAMBOO.df, BAMBOO.df_id = df.head(50), "d2"; said["data"] = _refused(_first.id, 2)
_first.data = {**_rec, "name": ""}; said["unnamed"] = _refused(_first.id, 2); BAMBOO.df, BAMBOO.df_id = df, "d1"; _first.data = _rec
_dat, _first.data = _first.data, {"source": "none", "df_id": None, "aux": []}; said["no data"] = _refused(_first.id, 2); _first.data = _dat
check("0319: what cannot be gone on from is said, and nothing starts: the report's turn, no hint, a chain that is not in the thread, an analysis that has not ended, "
      "one asked about a plot, one from before 2.9, other data loaded - the data it ran on named where it has a name -, data loaded where it ran on none",
      said == {"turn": "Turn 5 cannot be gone on from: this analysis can go on from turns 1 to 4.",
               "hint": "Say how the analysis should go on from turn 2: a branch needs a hint.",
               "thread": "The analysis to go on from is not in this thread.",
               "running": "This analysis has not ended: stop it, or wait for its report, then go on from one of its turns.",
               "figure": "An analysis that was asked about a plot cannot be gone on from yet.",
               "before": "This analysis cannot be gone on from: it was made before version 2.9, or it is a routine's run.",
               "data": "Load the data this analysis ran on first: trial.csv.", "unnamed": "Load the data this analysis ran on first.",
               "no data": "This analysis ran with no data loaded: remove the dataset, then go on from its turn."}, said)
BAMBOO.output_manager.add_user_input("a brief that was started before"); _was = BAMBOO.chain_id
BAMBOO.pd_agent_converse(thread_id="2909", chain_id=_b.id, run_id=_b.id)        # a brief that can no longer be started: refused too
_no_brief = BAMBOO.chain_id == _was and any("can no longer be started" in json.loads(m).get("error", "") for m in list(q.queue))
state.update(i=0, script=FOLLOW[1:]); BAMBOO.output_manager.add_user_input("and after the refusals?"); _nf = len(state["calls"])
BAMBOO.pd_agent_converse(thread_id="2909", chain_id=_b.id, mode="quick")
while not q.empty(): q.get()
_next = BAMBOO.notebook.runs[str(BAMBOO.chain_id)]
_told = next(u for a, u in state["calls"][_nf:] if "TASK: turn" in u)       # what the analyst of the chain asked from the branch was sent first
check("0319: a refusal leaves nothing behind for the next question - what was typed for a branch, or for a brief that can no longer be started, is not asked in "
      "its place - and a chain asked from a branch follows it as any chain; its analyst is told what the person said on the branch's way, under the branch's "
      "question in the thread's ledger (0321), and is under no hint itself",
      _no_brief and _next.question == "and after the refusals?" and _next.parent == _b.id and _next.branch == {} and _next.hints == []
      and f"Q: {_b.question}\n        HINT FROM THE PERSON after turn 2: keep the two apart\n        Conclusion: " in _told and _told.count("HINT FROM THE PERSON") == 1
      and "HINT FROM THE PERSON (given" not in _told, (_no_brief, _next.question, _next.parent, _told[:900]))
_luck = _chain([_cell("import random\nluck = random.random()\nprint('luck', round(luck, 6))"), _REPORT], _talk.id)
_k9 = BAMBOO._kernel
BAMBOO.df_id = "d9"                                      # the same file loaded again under another id: the same data, another frame
_again, _, _ = _go_on([_cell("print('luck now', round(luck, 6))"), _REPORT], _luck.id, 1)
BAMBOO.df_id = "d1"
check("0319: the same data loaded again under another id is the data the analysis ran on: the branch starts - in a new kernel, which holds that frame, its kept "
      "cell run again there - and its record names the data loaded now",
      _again is not None and _again.status == "answered" and BAMBOO._kernel is not _k9 and _again.cells()[0].kept == "differs"
      and _again.cells()[-1].stdout.strip() == "luck now " + _again.cells()[0].stdout.split()[1] and _again.data.get("df_id") == "d9" and _luck.data.get("df_id") == "d1",
      (_again and _again.status, _again and [c.kept for c in _again.cells()], _again and _again.data.get("df_id")))
_talk.next_questions = [{"level": 1, "questions": [{"title": "t", "text": "x"}]}]
_fr = str(BAMBOO.open_framing("a brief still to be started", thread_id="2909", chain_id=_b.id)["chain_id"])
_only, _, _ = _go_on([_REPORT], _first.id, 2, run_id=_fr, candidate=(0, 0))
check("0319: a branch takes the chain, the turn and the hint, and nothing else a request may carry: a brief still to be started stays to be started, and no "
      "proposed question is marked as run",
      _only is not None and _only.id != _fr and _only.branch == {"of": _first.id, "turn": 2} and BAMBOO.notebook.runs[_fr].status == "framing"
      and "ran" not in _talk.next_questions[0]["questions"][0], (_only and _only.id, _fr, _talk.next_questions))
_talk.next_questions = []

# ---- a branch from a token (0424, docs/TOKEN_VIEW_DESIGN.md section 6), through the instance: the turn before the token's reply, the kernel
# ---- at the state that turn left, the start of the first reply made from the reply's kept tokens and handed to the model layer
import math as _math
from bambooai import token_view as _tv
from bambooai.models import prompt_cache as _pcache
_TOK_ROWS = [["a", 500 + _n, _w, _math.log(0.6), [[_w, _math.log(0.6)], [_w.upper() + "!", _math.log(0.3)]]] for _n, _w in enumerate(["###", "NOTE", "###", " more"])]
_handed_tk, _stream_tk = [], BAMBOO.llm_stream
def _keeping(*a, **kw):
    """The model layer, keeping the tokens of each of the Analyst's own replies as the real one does - the caller finds the mark of their line -
    and what such a call was handed."""
    reply = _stream_tk(*a, **kw)
    own = bool(state["calls"]) and "TASK: turn" in state["calls"][-1][1]
    _pcache.record_meta(token_view=_tv.keep(BAMBOO.log_and_call_manager.log_dir, kw.get("chain_id"), "Analyst", {"tokens": _TOK_ROWS, "whole": True}) if own else "")
    if own:
        _handed_tk.append(kw.get("start"))
    return reply

_left_tk = []
def _at_token(script, of, token):
    """A branch of chain `of` from a token, asked for as the route asks: the request's text waiting to be read, no question handed in. (its run or None, what the
    page was sent, what the model layer was handed as the start of each of the Analyst's replies); `_left_tk` says, call by call, whether the text was read."""
    state.update(i=0, script=script); n0, was = len(_handed_tk), BAMBOO.chain_id
    while not BAMBOO.output_manager.input_queue.empty(): BAMBOO.output_manager.input_queue.get()     # what earlier checks typed and nothing read
    BAMBOO.output_manager.add_user_input("typed beside the choice")
    BAMBOO.pd_agent_converse(thread_id="2909", chain_id=of, token=token)
    _left_tk.append(BAMBOO.output_manager.input_queue.empty())
    sent = []
    while not q.empty(): sent.append(json.loads(q.get()))
    return (BAMBOO.notebook.runs.get(str(BAMBOO.chain_id)) if BAMBOO.chain_id != was else None), sent, _handed_tk[n0:]

def _said(sent):
    return next((m["error"] for m in sent if "error" in m), "")

_which_tk = _cell("print('here:', sorted(n for n in ('uno', 'due', 'tre') if n in globals()))")
BAMBOO.llm_stream, _view_was, BAMBOO.token_view = _keeping, BAMBOO.token_view, True
BAMBOO.models.starts_replies = lambda agent: True
try:
    _tk = _chain([_cell("uno = 1\nprint('uno')"), _cell("due = uno + 1\nprint('due', due)"), _cell("tre = due + 1\nprint('tre', tre)"), _REPORT], _talk.id)
    _marks_tk = [t.usage.get("token_view") for t in _tk.turns if not t.step and t.kind != "review"]
    _b_tk, _sent_tk, _starts_tk = _at_token([_which_tk, _REPORT], _tk.id, {"mark": _marks_tk[2], "part": "reply", "i": 3, "choice": 1})
    _rec_tk = {"kept": 3, "choices": [{"at": 3, "part": "reply", "place": 4, "chosen": " MORE!", "instead_of": " more", "made_in": _b_tk.id if _b_tk else None}]}
    _id_tk = next((m for m in _sent_tk if m.get("type") == "id"), {})
    check("token branch (0424), through the instance: each of the Analyst's turns keeps the mark of the line its reply's tokens were kept as. A branch from a token of a "
          "turn's reply goes on after the turn before - the kernel at the state that turn left, the turns up to it kept -, it needs no hint, and its first reply is asked for "
          "with the start made from that reply's kept tokens: those before the place, and the choice taken; no later reply has one. The run and the page are told the chain, "
          "the turn and the choice, which names the new chain as the one it was made in",
          len(_marks_tk) == 4 and all(isinstance(m, str) and len(m) == 12 for m in _marks_tk) and len(set(_marks_tk)) == 4
          and _b_tk is not None and _b_tk.status == "answered" and _b_tk.branch == {"of": _tk.id, "turn": 2, "token": _rec_tk} and _b_tk.hints == []
          and [t.kept for t in _b_tk.turns if not t.step] == ["kept", "kept", "", ""] and _b_tk.cells()[-1].stdout.strip() == "here: ['due', 'uno']"
          and len(_starts_tk) == 2 and _starts_tk[1] is None and _starts_tk[0]["record"] == _rec_tk and _starts_tk[0]["kept"] == json.loads(json.dumps(_TOK_ROWS[:3]))
          and _starts_tk[0]["chosen"] == [" MORE!", _math.log(0.3)] and _starts_tk[0]["part"] == "a" and _starts_tk[0]["ends"] is None and _starts_tk[0]["stops"] is None
          and (_id_tk.get("branch_of"), _id_tk.get("branch_turn")) == (int(_tk.id), 2)
          and next((m for m in _sent_tk if m.get("type") == "pane_run_start"), {}).get("branch") == {"of": int(_tk.id), "turn": 2, "hint": "", "token": _rec_tk},
          (_marks_tk, _b_tk and _b_tk.branch, _starts_tk, _id_tk))
    _f_tk, _sent_f, _starts_f = _at_token([_which_tk, _REPORT], _tk.id, {"mark": _marks_tk[0], "part": "reply", "i": 1, "choice": 1})
    check("token branch: from a token of the run's first reply nothing is kept - the branch goes on from turn 0, in the kernel as the chain before left it - and that reply "
          "is the one with the start",
          _f_tk is not None and _f_tk.status == "answered" and _f_tk.branch["of"] == _tk.id and _f_tk.branch["turn"] == 0 and _f_tk.branch["token"]["kept"] == 1
          and _f_tk.branch["token"]["choices"][0]["made_in"] == _f_tk.id and not any(t.kept for t in _f_tk.turns) and _f_tk.cells()[0].stdout.strip() == "here: []"
          and len(_starts_f) == 2 and _starts_f[0]["record"] == _f_tk.branch["token"] and _starts_f[1] is None
          and next((m for m in _sent_f if m.get("type") == "id"), {}).get("branch_turn") == 0, (_f_tk and _f_tk.branch, _f_tk and [c.stdout for c in _f_tk.cells()], _starts_f))
    _own_tk = _b_tk.turns[2].usage.get("token_view")
    _again_tk, _, _starts_a = _at_token([_which_tk, _REPORT], _b_tk.id, {"mark": _own_tk, "part": "reply", "i": 2, "choice": 1})
    _kept_tk, _, _starts_k = _at_token([_which_tk, _REPORT], _b_tk.id, {"mark": _marks_tk[1], "part": "reply", "i": 1, "choice": 1})
    check("token branch: a branch is gone on from as any chain - from a token of a reply it wrote itself, whose tokens are in its own file, and from a token of a turn it "
          "kept, whose tokens are in the file of the chain that wrote the turn; each is a branch of the chain the turn before is a turn of",
          _again_tk is not None and _again_tk.branch["of"] == _tk.id and _again_tk.branch["turn"] == 2 and _again_tk.branch["token"]["kept"] == 2
          and _again_tk.branch["token"]["choices"] == [{"at": 2, "part": "reply", "place": 3, "chosen": "###!", "instead_of": "###", "made_in": _again_tk.id}]
          and _kept_tk is not None and _kept_tk.branch["of"] == _tk.id and _kept_tk.branch["turn"] == 1 and _kept_tk.branch["token"]["choices"][0]["chosen"] == "NOTE!"
          and [t.kept for t in _kept_tk.turns if not t.step][:2] == ["kept", ""], (_again_tk and _again_tk.branch, _kept_tk and _kept_tk.branch))
    _n_tk = len(BAMBOO.notebook.runs)
    _no = {"no such line": _said(_at_token([], _tk.id, {"mark": "0" * 12, "part": "reply", "i": 3, "choice": 1})[1]),
           "no mark": _said(_at_token([], _tk.id, {"part": "reply", "i": 3, "choice": 1})[1]),
           "past the reply": _said(_at_token([], _tk.id, {"mark": _marks_tk[2], "part": "reply", "i": 9, "choice": 1})[1]),
           "the written": _said(_at_token([], _tk.id, {"mark": _marks_tk[2], "part": "reply", "i": 3, "choice": 0})[1]),
           "another thread's": _said(_at_token([], "999999", {"mark": _marks_tk[2], "part": "reply", "i": 3, "choice": 1})[1])}
    BAMBOO.token_view = False
    _no["switched off"] = _said(_at_token([], _tk.id, {"mark": _marks_tk[2], "part": "reply", "i": 3, "choice": 1})[1])
    BAMBOO.token_view, BAMBOO.models.starts_replies = True, lambda agent: False
    _no["another server"] = _said(_at_token([], _tk.id, {"mark": _marks_tk[2], "part": "reply", "i": 3, "choice": 1})[1])
    BAMBOO.models.starts_replies = lambda agent: True
    BAMBOO.df, BAMBOO.df_id = df.head(50), "d7"
    _no["other data"] = _said(_at_token([], _tk.id, {"mark": _marks_tk[2], "part": "reply", "i": 3, "choice": 1})[1])
    BAMBOO.df, BAMBOO.df_id = df, "d1"
    check("token branch: where there is nothing to go on from the person is told why, and nothing starts - no chain, no call: a turn whose tokens were not kept, a place the "
          "reply does not have, the token the model wrote, an analysis that is not in the thread; the token view switched off; a seat whose server cannot write a reply "
          "on; other data loaded than the analysis ran on",
          _no == {"no such line": "The tokens of this turn were not kept: it cannot be gone on from at a token.", "no mark": "The tokens of this turn were not kept: it cannot be gone on from at a token.",
                  "past the reply": "The reply has no such token.", "the written": "This is the token the model wrote: there is no other way to go on from it.",
                  "another thread's": "The analysis to go on from is not in this thread.",
                  "switched off": "The token view is switched off: set BAMBOO_TOKEN_VIEW=on to go on from a token.",
                  "another server": "The Analyst's seat is not on a server that can write a reply on from a token.", "other data": _no["other data"]}
          and _no["other data"].startswith("Load the data this analysis ran on first") and len(BAMBOO.notebook.runs) == _n_tk, _no)
    _line_tk = BAMBOO.store.ledger().get(str(_b_tk.id)) or {}
    check("token branch (0425), asked for as the page asks - the request's text waiting, no question handed in: the text is read every time, started or refused, so it is "
          "never the next question's; it is no hint, the branch has none; and the usage ledger's line says the turn before and that the branch went on from a token",
          len(_left_tk) > 8 and all(_left_tk) and _b_tk.hints == [] and not any("typed beside the choice" in str(m) for m in _sent_tk)
          and _line_tk.get("branch") == {"turn": 2, "hint": "", "token": True}, (_left_tk, _line_tk.get("branch")))
finally:
    BAMBOO.llm_stream, BAMBOO.token_view = _stream_tk, _view_was
    del BAMBOO.models.starts_replies
    _pcache.reset()
