# ---- the replay (2026-10-05): DS exists in the replayed script; combined citations and [fig n] are read
from analyst.replay import assemble as _assemble
from analyst.report import cited_cells as _rep_cited, referenced_figures as _rep_figs
_cells = [Turn(kind="cell", cell_no=1, code="a = 1\nprint('one', a)", stdout="one 1"), Turn(kind="cell", cell_no=2, code="b = 2\nprint('two', b)", stdout="two 2"),
          Turn(kind="cell", cell_no=3, code="df = DS.load()\nprint('rows', len(df))", stdout="rows 5"), Turn(kind="cell", cell_no=4, code="print('four')", stdout="four")]
_script, _order = _assemble(_cells, "Found it [cell 1, cell 2] and drew it [fig 3].")
check("replay: a figure cited as [fig 3] and cells cited together as [cell 1, cell 2] decide how far the replay runs - cells 1 to 3, not 4",
      "print('rows', len(df))" in _script and "print('four')" not in _script and _rep_cited("[cell 1, cell 2] [cells 6-8] [cells 9, 11]") == [1, 2, 6, 7, 8, 9, 11]
      and _rep_figs("[fig 3] [figs 4, 5]") == [3, 4, 5], (_order, _rep_cited("[cell 1, cell 2] [cells 6-8] [cells 9, 11]")))
_g = {"df": pd.DataFrame({"x": range(5)})}
try:
    import contextlib as _cl, io as _io
    with _cl.redirect_stdout(_io.StringIO()) as _out:
        exec(_script, _g)
    _ran = _out.getvalue()
except Exception as _exc:                                                   # noqa: BLE001
    _ran = f"FAILED: {_exc!r}"
check("replay: the assembled script defines DS, so a cell that calls DS.load() runs in a plain script as in the kernel (2026-10-05: it had stopped the replay before the figures)",
      "rows 5" in _ran, _ran[-300:])

# the replayed script defines RESULT when the runtime has none, printing the kernel's line exactly (2026-10-06: a replay
# had stopped with NameError: name 'RESULT' is not defined)
_rcode = ("e = float(len(df)) / 10\nRESULT('a, rows', e, e - 1.3, e + 1.3, 'units', 'up')\nRESULT('slope', -0.051, -0.143, 0.040, 'min/km', test='after turn 8')\n"
          "x = 0.0023\nRESULT('tiny', x, x / 2, x * 2, corrects=[1, 2])\nRESULT('big', 15156.7, 14000.2, 16300.9, 's')\nRESULT('text', '+6.1')")
_krn = PersistentKernel(df=df)
try:
    _kout = _krn.execute(_rcode)[0]
finally:
    _krn.cleanup()
_rscript, _ = _assemble([Turn(kind="cell", cell_no=1, code=_rcode, stdout=_kout)], "see [cell 1]")
_rg = {"df": df.copy()}
with _cl.redirect_stdout(_io.StringIO()) as _rout:
    exec(_rscript, _rg)
_lines = lambda t: [ln.split(" - typed:")[0] for ln in t.splitlines() if ln.startswith("RESULT:")]
check("replay: a replayed cell's RESULT(...) runs where the runtime has no kernel, and prints the kernel's line to the character (the typed mark aside, which the ledger does not take from the replay)",
      _lines(_kout) == _lines(_rout.getvalue()) and len(_lines(_kout)) == 5, (_lines(_kout), _lines(_rout.getvalue())))

# the replay prints what the kernel printed (2026-10-08): the assembled script sets the kernel's display options, so a
# wide frame is not elided and floats keep the kernel's four significant digits; the numbers check reads e-notation at
# its own precision. The Sonnet 5.5 run's "4 of 235 cited numbers did not reappear" was exactly this: 2532 lost to an
# elided crosstab, 1.49e+04 printed as 14901.6 by the plain executor
from analyst.replay import compare as _compare
from analyst.report import _present as _rp
_wcode = ("ct = pd.DataFrame([[4096, 1873, 2655, 2468, 2532, 2145, 1450], [64, 813, 0, 0, 0, 0, 0]], index=pd.Index([0, 1], name='abroad'),"
          " columns=['NA', 'asphalt', 'dirt_trail', 'grass_xc', 'mixed_asphalt_gravel', 'mixed_track_gravel', 'synthetic_track'])\n"
          "med = pd.DataFrame({'spd': [3.63, 4.165], 'session_distance_m': [14901.6, 14011.2]})\nprint(ct); print(med)")
_wk = PersistentKernel(df=df)
try:
    _wout = _wk.execute(_wcode)[0]
finally:
    _wk.cleanup()
_wcell = [Turn(kind="cell", cell_no=1, code=_wcode, stdout=_wout)]
_wscript, _ = _assemble(_wcell, "see [cell 1]")
_defaults = {"display.max_columns": 0, "display.width": 80, "display.max_colwidth": 50, "display.max_rows": 60, "display.float_format": None}
_after = {}
def _run_plain(script):
    # as the executor route runs it: pandas at its defaults (max_columns 0 - fit the console width by eliding columns, as the
    # executor's print of the crosstab did), the script free to set options (undone after, for the next test)
    with pd.option_context(*[x for kv in _defaults.items() for x in kv]):
        with _cl.redirect_stdout(_io.StringIO()) as _b:
            exec(script, {"df": df.copy()})
        _after.clear(); _after.update({k: pd.get_option(k) for k in _defaults})
        return _b.getvalue()
_bare = _run_plain("\n".join(ln for ln in _wscript.splitlines() if not ln.startswith("pd.set_option(")))
_same = _run_plain(_wscript)
from analyst.replay import RESET_OPTIONS as _reset
check("replay: the script's last lines reset the five options, so the executor's process keeps its own formatting for the data views; the app sends the same reset when a replay stopped early",
      _wscript.rstrip().endswith(_reset) and _after["display.float_format"] is None and _after["display.max_rows"] == 60 and _after["display.max_columns"] is not None
      and _reset.count("pd.reset_option(") == 5 and "display.float_format" in _reset, (_after, _wscript[-300:]))
check("replay: without the kernel's display options the plain executor elides the crosstab and prints 14901.6 for 1.49e+04 - the check would say numbers did not reappear",
      "1.49e+04" in _wout and "2532" in _wout and "..." in _bare and "14901.6" in _bare and _compare(_wcell, "see [cell 1]", _bare)[0] == "differed", (_wout, _bare))
check("replay: the assembled script sets the kernel's display options, so the replay's output is the kernel's and the check says reproduced",
      _same == _wout and _compare(_wcell, "see [cell 1]", _same)[0] == "reproduced", (_wout, _same))
import ast as _ast_k
_kopts = sorted(ln.strip() for ln in open(os.path.join(ROOT, "delve", "kernel.py")).read().splitlines() if ln.strip().startswith('pd.set_option("display.'))   # the ones the worker starts with, by name
_ropts = sorted(ln.strip() for ln in _wscript.splitlines() if ln.strip().startswith("pd.set_option("))
check("replay: the script's display options are the kernel's, option for option (delve/kernel.py is the one source)",
      len(_kopts) == 5 and [x.replace("'", '"') for x in _ropts] == [x.replace("'", '"') for x in _kopts], (_kopts, _ropts))
check("numbers: a value printed in e-notation matches its full value at the mantissa's precision (1.49e+04 ~ 14901.6, 1.401e+04 ~ 14011.2), and not a different one",
      _rp("1.49e+04", "x 14901.6 y") and _rp("1.401e+04", "14011.2") and _rp("2.5e-3", "0.0025") and not _rp("1.49e+04", "15001.0") and not _rp("2.5e-3", "0.0031") and _rp("1018", "1017.71"))

# the one-liners (2026-10-06): what a cell was for comes from the analyst's account of the step, what came out from a
# printed fact; a failed attempt the same way; code is read only when there is no account
from analyst.notebook import step_sentence, purpose_of, Notebook as _NB
_t_ok = Turn(kind="cell", cell_no=7, thinking="Cell 6 printed the venue table. Now I fit the within-athlete regression of pace on altitude, clustered by session.",
             code="import pandas as pd\nm = fit(u)", stdout="laps for model: 14946\nRESULT: slope, pooled: +0.59 (95% CI +0.49 to +0.69) min/km",
             results=[{"text": "slope, pooled: +0.59 (95% CI +0.49 to +0.69) min/km", "typed": False, "test": None, "corrects": None}])
_t_fail = Turn(kind="cell", thinking="The last cell gave the table. Now I refit with surface held fixed.", code="import numpy as np\nx = 1/0", error="Traceback...\nZeroDivisionError: division by zero")
_t_bare = Turn(kind="cell", cell_no=2, thinking="", code="import pandas as pd\npd.set_option('display.width', 200)\nprint(df.groupby('arm').size())", stdout="arm\nA 100\nB 100")
check("one-liner: a collapsed cell is described by the step the analyst wrote (second sentence on) and by its first RESULT line",
      _NB.headline(_t_ok) == "[cell 7] Now I fit the within-athlete regression of pace on altitude, clustered by session.  ->  RESULT: slope, pooled: +0.59 (95% CI +0.49 to +0.69) min/km", _NB.headline(_t_ok))
check("one-liner: a failed attempt - the step it tried, then the error", purpose_of(_t_fail) == "Now I refit with surface held fixed." and _NB.headline(_t_fail).endswith("->  ERROR: ZeroDivisionError: division by zero"), _NB.headline(_t_fail))
check("one-liner: without an account the code's first working statement stands, never an import or an option line",
      purpose_of(_t_bare) == "print(df.groupby('arm').size())" and _NB.headline(_t_bare).endswith("->  arm"), (purpose_of(_t_bare), _NB.headline(_t_bare)))
check("step_sentence: an abbreviation is not a sentence end - (e.g. X), i.e., vs. - and the step stays whole",
      step_sentence("The ladder (e.g. Jan Meda at 4.5 vs. Kality at 3.8) says it is venue, i.e. not altitude. This turn I test the Ethiopia slope.") == "This turn I test the Ethiopia slope.",
      step_sentence("The ladder (e.g. Jan Meda at 4.5 vs. Kality at 3.8) says it is venue, i.e. not altitude. This turn I test the Ethiopia slope."))
check("step_sentence: a one-sentence account is the step itself; a long one is cut at a word", step_sentence("Just this one sentence.") == "Just this one sentence." and step_sentence("First. " + "word " * 60).endswith("...") and len(step_sentence("First. " + "word " * 60)) <= 114)

# the replay runs to the run's last figure cell too (2026-10-06): a figure drawn after the last cell the report cites
_fig_turns = [Turn(kind="cell", cell_no=1, code="x = 1\nprint('RESULT: x')", stdout="RESULT: x"),
              Turn(kind="cell", cell_no=2, code="print('estimate', x)", stdout="estimate 1"),
              Turn(kind="cell", cell_no=3, code="import matplotlib.pyplot as plt\nplt.plot([1, 2])\nplt.show()", stdout="", figures=[{"name": "f"}])]
_scr_a, _ = _assemble(_fig_turns, "The estimate is 1 [cell 2].")
_scr_b, _ = _assemble(_fig_turns[:2], "The estimate is 1 [cell 2].")
check("replay: the assembled script runs to the run's last figure cell when the report cites only earlier cells; without a later figure it stops at the last cited cell",
      "plt.plot([1, 2])" in _scr_a and "# --- cell 3" in _scr_a and "# --- cell 3" not in _scr_b and "or this run's last figure cell" in _scr_a, (_scr_a[-300:], _scr_b[-200:]))

# a reply cut at the length limit (2026-10-06): the usage says truncated, and the next prompt says cut off, not "no valid action"
tr_prompts = []
def truncated_llm(system, user, **h):
    if system.startswith("You are drawing the figures"): return "NONE", {"cost": 0}
    tr_prompts.append(user)
    if len(tr_prompts) == 1:
        return "###THINKING###\nA long think.\n###NOTE###\n- Question as understood: q\n- Best estimate so far: none", {"cost": 0.01, "truncated": True}
    return act6("REPORT\n## r\n\nDone."), {"cost": 0.001}
ktr = PersistentKernel(df=df); nbtr = Notebook("ttr")
try:
    rtr = Session(ktr, nbtr, truncated_llm, data_description="d").run("q", budget=Budget(turns=4, dollars=1.0, review_every=0))
finally:
    ktr.cleanup()
check("a reply cut at the length limit: the next prompt says so, and nothing ran",
      "Your last reply was cut off at the length limit before it reached an action; nothing ran." in tr_prompts[1] and "no valid action" not in tr_prompts[1] and rtr.status == "answered", tr_prompts[1][-300:])

# a request the provider's classifier declined before any text (2026-10-08, Claude Sonnet 5.5): the usage names the
# category, the next prompt says what happened - not "no valid action", which had the analyst re-send the same SHOW three
# times - the turn is a lost one in the record, and the run goes on
dc_prompts = []
def declined_llm(system, user, **h):
    if system.startswith("You are drawing the figures"): return "NONE", {"cost": 0}
    dc_prompts.append(user)
    if len(dc_prompts) == 1:
        return "[claude-x declined this request: stop_reason refusal, reasoning_extraction]", {"cost": 0.01, "declined": "reasoning_extraction"}
    return act6("REPORT\n## r\n\nDone."), {"cost": 0.001}
kdc = PersistentKernel(df=df); nbdc = Notebook("tdc")
try:
    rdc = Session(kdc, nbdc, declined_llm, data_description="d").run("q", budget=Budget(turns=4, dollars=1.0, review_every=0))
finally:
    kdc.cleanup()
check("a request the provider declined: the next prompt names it and its category, nothing ran, the turn is recorded as lost, and the run goes on",
      "Your last reply did not arrive: the provider declined the request before any text (reasoning_extraction). Nothing ran; reply again." in dc_prompts[1]
      and "no valid action" not in dc_prompts[1] and rdc.turns[0].kind == "error" and rdc.status == "answered", (dc_prompts[1][-300:], [t.kind for t in rdc.turns]))

# the effort of the report turn and of a second attempt (2026-10-18: at the seat's xhigh a Claude 5.5 analyst thought through
# its whole allowance on the report turn and sent nothing, and the re-ask, the same call again, did the same)
from analyst.session import attempt_effort, REPORT_EFFORT
check("attempt_effort: the report turn asks for medium, else high; the call after a lost reply asks for the levels under the one it was asked at, nearest first, that one last; both - the lower; neither - the seat's own",
      attempt_effort(True) == ("medium", "high") == REPORT_EFFORT and attempt_effort(False, "xhigh") == ("high", "medium", "low", "minimal", "none", "xhigh")
      and attempt_effort(True, "medium") == ("low", "minimal", "none", "medium") and attempt_effort(True, "xhigh") == REPORT_EFFORT
      and attempt_effort(False) is None and attempt_effort(False, "none") is None and attempt_effort(False, "?") is None)
ef_asks = []
def effort_llm(system, user, **h):
    if system.startswith("You are drawing the figures"): return "NONE", {"cost": 0}
    ef_asks.append(h.get("effort"))
    return [("", {"cost": 0.01, "truncated": True, "effort": "xhigh"}),                     # turn 1: thought away its allowance
            (act6("CELL\n```python\nprint('n', len(df))\n```"), {"cost": 0.01, "effort": "high"}),
            ("", {"cost": 0.01, "truncated": True, "effort": "medium"}),                    # turn 3, the report turn: lost too
            (act6("REPORT\n## r\n\nThe rows [cell 1]."), {"cost": 0.01, "effort": "low"})][min(len(ef_asks) - 1, 3)]
hf_asks = []
def halt_llm(system, user, **h):
    if system.startswith("You are drawing the figures"): return "NONE", {"cost": 0}
    hf_asks.append(h.get("effort"))
    return (act6("CELL\n```python\nraise ValueError('no')\n```") if len(hf_asks) <= 2 else act6("REPORT\n## r\n\nNothing stood.")), {"cost": 0.01}
kef = PersistentKernel(df=df); nbef = Notebook("tef")
try:
    ref = Session(kef, nbef, effort_llm, data_description="d").run("q", budget=Budget(turns=3, dollars=1.0, review_every=0))
    rhf = Session(kef, Notebook("thf"), halt_llm, data_description="d").run("q", budget=Budget(turns=6, dollars=1.0, review_every=0, max_failures=2))
finally:
    kef.cleanup()
check("the effort asked turn by turn: the seat's own; after the lost reply, the levels under xhigh; the report turn medium; the forced report after its lost reply, the levels under medium - and the report stands; the report forced by failed cells asks for medium",
      ef_asks == [None, attempt_effort(False, "xhigh"), REPORT_EFFORT, attempt_effort(True, "medium")] and ref.status == "answered" and "The rows" in ref.report
      and hf_asks == [None, None, REPORT_EFFORT] and "Nothing stood" in rhf.report, (ef_asks, ref.status, hf_asks))

# DS.save (2026-10-06): a dataset for the person lands in the generated-datasets folder the kernel was given, with one
# printed line; the replayed script's stub does the same into the folder the route passes
_gtmp = tempfile.mkdtemp(); _gdir = os.path.join(_gtmp, "datasets", "u1", "generated")
_gk = PersistentKernel(df=df, generated_dir=_gdir)
try:
    _gout, _gerr, _ = _gk.execute("m = df.head(7)\np = DS.save(m, 'Merged laps.csv')\nprint(p)")
finally:
    _gk.cleanup()
check("DS.save: the file is written under the kernel's generated folder with a safe name, the line says rows, columns and where it is, the path is returned",
      not _gerr and os.path.isfile(os.path.join(_gdir, "Merged_laps.csv")) and "DATASET: Merged_laps.csv - 7 rows x " in _gout and "in the Dataset cache under Generated" in _gout
      and _gout.strip().endswith(os.path.join(_gdir, "Merged_laps.csv")), (_gerr, _gout))
_gscript, _ = _assemble([Turn(kind="cell", cell_no=1, code="m = df.head(7)\nDS.save(m, 'Merged laps.csv')", stdout="x")], "see [cell 1]")
_gg = {"df": df.copy(), "_generated_dir": os.path.join(_gtmp, "replay")}
with _cl.redirect_stdout(_io.StringIO()) as _gbuf:
    exec(_gscript, _gg)
_fk = PersistentKernel(df=df, generated_dir=os.path.join(_gtmp, "fmt"))
try:
    _fout, _ferr, _ = _fk.execute("DS.save(df.head(4), 'm.json')\nDS.save(df.head(4), 'm.txt')\nDS.save(df.head(4), 'tab', fmt='tsv')\nDS.save('a note', 'notes.txt')\nDS.save(df.head(4), 'Up Case.CSV')")
finally:
    _fk.cleanup()
check("DS.save: the format follows the name's extension (json as records, txt/tsv tab-separated, csv by default), a string is a text file, and the extension's case is kept lower",
      not _ferr and sorted(os.listdir(os.path.join(_gtmp, "fmt"))) == ["Up_Case.csv", "m.json", "m.txt", "notes.txt", "tab.tsv"]
      and open(os.path.join(_gtmp, "fmt", "m.json")).read().lstrip().startswith("[") and "\t" in open(os.path.join(_gtmp, "fmt", "m.txt")).readline()
      and open(os.path.join(_gtmp, "fmt", "notes.txt")).read() == "a note" and "DATASET: notes.txt - 6 characters" in _fout, (_ferr, _fout, os.listdir(os.path.join(_gtmp, "fmt"))))
_nk = PersistentKernel(df=None, generated_dir=os.path.join(_gtmp, "nodf"))
try:
    _nout, _nerr, _ = _nk.execute("print(DS)\nx = DS.load()\nprint('load ->', x)\nimport pandas as pd\nDS.save(pd.DataFrame({'n': range(3)}), 'seq.json')\nDS.save('0 1 1', 'seq.txt')")
finally:
    _nk.cleanup()
check("DS exists in a run with no dataset attached (2026-10-06: a dataset-less run spent twelve turns hunting for DS.save): load says there is nothing to load, save still saves",
      not _nerr and "DS: no dataset attached to this run" in _nout and "nothing to load" in _nout and "load -> None" in _nout
      and sorted(os.listdir(os.path.join(_gtmp, "nodf"))) == ["seq.json", "seq.txt"], (_nerr, _nout))
check("DS.save in the replayed script: the stub writes into the folder the route passes and prints the kernel's line",
      os.path.isfile(os.path.join(_gtmp, "replay", "Merged_laps.csv")) and "DATASET: Merged_laps.csv - 7 rows x " in _gbuf.getvalue(), (_gbuf.getvalue()[-200:], os.listdir(_gtmp)))
_nscript, _ = _assemble([Turn(kind="cell", cell_no=1, code="x = DS.load()\nprint('load ->', x)\nDS.save('0 1 1', 'seq.txt')", stdout="x")], "see [cell 1]")
_ng = {"df": None, "_generated_dir": os.path.join(_gtmp, "replay_nodf")}
with _cl.redirect_stdout(_io.StringIO()) as _nbuf:
    exec(_nscript, _ng)
check("the replayed script's DS without a dataset: load says there is nothing to load, save works", "nothing to load" in _nbuf.getvalue() and "load -> None" in _nbuf.getvalue()
      and os.path.isfile(os.path.join(_gtmp, "replay_nodf", "seq.txt")), _nbuf.getvalue()[-300:])
