"""The code trace (docs/CODEMAP_DESIGN.md, 2026-10-20): the extractor against its golden fixtures, its rules one by one,
the build at a chain's end, and the route.

    python3 tests/analyst/test_code_map.py

The fixtures under tests/analyst/fixtures/codemap are the design package's, without the chain built from the product
owner's own data (that one is run from the package, locally): a field trial and its follow-up (run in the real kernel,
with the kernel's registry), the pilot's planted-flaw chain, and a five-chain branching thread (Fibonacci and Lorenz,
one chain with no code). The expected view is the prototype's; the port is compared with it whole, except the layout
fields it does not store, the mockup's pills, and the fields the port builds from the record itself. One departure is
in the expected files themselves: a correction marks the line it replaced, not every line of its cell (0326; chain 3
of the thread).
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path[:0] = [HERE, ROOT, os.path.join(ROOT, "delve")]
import _stubs  # noqa: E402,F401

results = []


def check(name, cond, detail=""):
    results.append((name, bool(cond)))
    print(("  ok   " if cond else "  FAIL ") + name + ("" if cond else f"  <- {str(detail)[:600]}"))


FIX = os.path.join(HERE, "fixtures", "codemap")


def load(path):
    with open(os.path.join(FIX, path), encoding="utf-8") as f:
        return json.load(f)


# ---- golden parity: the view the port builds against the prototype's, chain by chain -------------------------------
from analyst import codemap  # noqa: E402
from analyst.codemap import objects as O  # noqa: E402
from analyst.codemap import view as VW  # noqa: E402

from _codemap_golden import comparable, first_difference, with_ids, strip_lines, norm_map, drop_colliding_shorts, MAPS  # noqa: E402

PRIMARY = {"trial": "field_trial.csv", "trial2": "field_trial.csv", "sim1": "field_trial.csv"}

expected = load("expected/viewmodel.json")
thread = {t["chain"]: t for t in load("inputs/thread5/thread.json")}
titles = {str(k): t["question"] for k, t in thread.items()}


def build_fixture(name, mode):
    """One fixture chain's view and map, as the port builds them from the ChainRecord (earlier chains' exports first)."""
    if re.match(r"^t\d+$", name):
        k = int(name[1:])
        doc = load(f"inputs/thread5/chain{k}_cells.json")
        doc["titles"] = titles
        maps = {}
        for j in sorted(thread):
            if j >= k:
                break
            dj = load(f"inputs/thread5/chain{j}_cells.json")
            if not dj["cells"]:
                continue
            dj["earlier"] = earlier_of(thread[j]["path"][:-1], maps)
            maps[j] = O.build_map(with_ids(strip_lines(dj) if mode == "noline" else dj))
        doc["earlier"] = earlier_of(thread[k]["path"][:-1], maps)
    elif name == "trial2":
        doc = load("inputs/trial2_cells.json")
        prev = load("inputs/trial_cells.json")
        pm = O.build_map(with_ids(strip_lines(prev) if mode == "noline" else prev))
        doc["earlier"] = O.exports(pm, "1")
        doc["titles"] = {"1": prev["question"], "2": doc["question"]}
    else:
        doc = load(f"inputs/{name}_cells.json")
        doc["titles"] = {"1": doc["question"]}
    doc = with_ids(strip_lines(doc) if mode == "noline" else doc)
    # the fixtures predate the primary input's `name`: the prototype was told the dataset's name, as the host tells build()
    return codemap.build_record(doc, primary_name=PRIMARY.get(name, "primary dataset")), doc


def earlier_of(path, maps):
    names, funcs = {}, {}
    for anc in path:
        if anc in maps:
            ex = O.exports(maps[anc], str(anc))
            names.update(ex["names"]); funcs.update(ex["funcs"])
    return dict(names=names, funcs=funcs)


for mode in ("recorded", "noline"):
    for name in ("trial", "trial2", "sim1", "t1", "t2", "t3", "t4", "t5"):
        try:
            cm, doc = build_fixture(name, mode)
            got, want = drop_colliding_shorts(comparable(cm["view"]), comparable(expected[name]))
            diff = first_difference(got, want)
            check(f"golden ({mode}): {name} - the view matches the prototype's", not diff and "error" not in cm, diff or cm.get("error"))
            if name in MAPS:
                m = norm_map(cm["map"])
                w = norm_map(load(MAPS[name]))
                d2 = first_difference(m, w, "map")
                check(f"golden ({mode}): {name} - the intermediate map matches", not d2, d2)
        except Exception as exc:                            # noqa: BLE001
            import traceback
            check(f"golden ({mode}): {name} - built without an exception", False, traceback.format_exc()[-600:])

# the first single-chain test's map (its view was superseded by the thread's chain 1)
try:
    fib = codemap.build_record(with_ids(load("inputs/fib_cells.json")))
    check("golden: fib - the intermediate map matches", not first_difference(norm_map(fib["map"]), norm_map(load("expected/fib_map.json")), "map"),
          first_difference(norm_map(fib["map"]), norm_map(load("expected/fib_map.json")), "map"))
except Exception as exc:                                    # noqa: BLE001
    check("golden: fib - built without an exception", False, repr(exc))


# ---- the rules, one small synthetic cell each (blueprint 9.2) ------------------------------------------------------
COLS = ["plot_id", "regime", "soil", "season", "rainfall_mm", "yield_t_ha", "date"]


def rec(text, line=None, corrects=None, test=None, typed=False):
    return dict(text=text, typed=typed, test=test, corrects=corrects, line=line)


def cell(n, code, results=(), output="", registry=None, figures=0, step="step", kind="analysis"):
    out = output or "".join("RESULT: " + r["text"] + "\n" for r in results)
    return dict(cell=n, turn=n, step=step, code=code, output=out, kind=kind, registry=registry or {}, figures=figures, results=list(results))


def record(cells, report="", inputs=None, failed=(), events=(), earlier=None, registry_start=None, chain_id="1", path=None,
           path_cells=None, titles=None, searches=0, reads=0):
    """A ChainRecord (blueprint section 3) with the field trial's columns as the primary input."""
    cells = list(cells)
    return dict(chain_id=chain_id, question="q?", title="", mode="Quick",
                inputs=inputs if inputs is not None else [dict(kind="primary", label="primary dataset", name="field_trial.csv", columns=COLS, detail="720 rows x 7 columns")],
                cells=cells, failed=list(failed), events=list(events), report=report, searches=searches, reads=reads,
                path=path or [chain_id], path_cells=path_cells or {str(c["cell"]): chain_id for c in cells},
                titles=titles or {chain_id: "q?"}, registry_start=registry_start or {}, earlier=earlier or dict(names={}, funcs={}))


def rule(name, fn):
    try:
        fn()
    except Exception:                                       # noqa: BLE001
        import traceback
        check(f"rule: {name} - built without an exception", False, traceback.format_exc()[-700:])


def no_line(recs):
    return [dict(r, line=None) for r in recs]


def rule_loop():
    code = "for g, sub in df.groupby('regime'):\n    RESULT(f\"mean yield, regime {g}: {sub['yield_t_ha'].mean():.2f} t/ha\")\n"
    recs = [rec("mean yield, regime A: 4.50 t/ha", 2), rec("mean yield, regime B: 5.38 t/ha", 2), rec("mean yield, regime C: 4.71 t/ha", 2)]
    for mode, rs in (("by line", recs), ("by order", no_line(recs))):
        v = codemap.build_record(record([cell(1, code, rs)]))["view"]
        check(f"rule: a RESULT in a loop ({mode}) - one result per printed line, labelled with its printed words",
              [r["label"] for r in v["results"].values()] == ["mean yield, regime A", "mean yield, regime B", "mean yield, regime C"]
              and [r["estimate"] for r in v["results"].values()] == ["4.50", "5.38", "4.71"], v["results"])
        check(f"rule: a RESULT in a loop ({mode}) - a dataset the RESULT read itself is its input and counts as used",
              v["recipes"]["r1"]["inputs"] == ["field_trial.csv"] and v["inputs"][0]["status"] == "used" and v["inputs"][0]["used_columns"] == ["regime", "yield_t_ha"]
              and not v["checks"] and "traced" not in v["recipes"]["r1"], (v["recipes"]["r1"], v["inputs"], v["checks"]))


def rule_helper_line():
    code = "def report_mean(s, name):\n    RESULT(f\"{name}: {s.mean():.2f} t/ha\")\n\nreport_mean(df['yield_t_ha'], 'mean yield')\n"
    v = codemap.build_record(record([cell(1, code, [rec("mean yield: 4.87 t/ha", 4)])]))["view"]
    r = v["results"].get("r1") or {}
    check("rule: a RESULT inside a helper - the record's line pairs it with the statement that called the helper",
          r.get("label") == "mean yield" and r.get("estimate") == "4.87" and r.get("cell") == 1 and v["recipes"]["r1"]["inputs"] == ["field_trial.csv"]
          and v["rows"][0]["results"] == ["r1"], (r, v["recipes"]))


def rule_conversion():
    code = "x = df['yield_t_ha']\nx = np.asarray(x, float)\nRESULT(f\"mean yield: {x.mean():.2f} t/ha\")\n"
    cm = codemap.build_record(record([cell(1, code, [rec("mean yield: 4.87 t/ha", 3)])]))
    v = cm["view"]
    check("rule: a type conversion - no box of its own; the value is carried on and the dataset it was read off is the input",
          v["recipes"]["r1"]["items"] == [] and v["recipes"]["r1"]["inputs"] == ["field_trial.csv"] and "traced" not in v["recipes"]["r1"]
          and v["steps"]["1"]["builds"] == [] and cm["selfcheck"]["empty"] == [], (v["recipes"], v["steps"]["1"]["builds"], cm["selfcheck"]))


def rule_draw_helper():
    code = "import plotly.graph_objects as go\ndef add_line(fig, s):\n    fig.add_trace(go.Scatter(y=s, name='yield'))\n\nfig = go.Figure()\nadd_line(fig, df['yield_t_ha'])\nfig.show()\n"
    cm = codemap.build_record(record([cell(1, code, [], figures=1, kind="figures", step="Figures: yield by plot")]))
    v = cm["view"]
    fig = {o["id"]: o for o in cm["map"]["objects"]}.get("fig@1") or {}
    check("rule: drawing through a helper - the figure is drawn on by the call and rests on what the call passed",
          set(v["figures"]) == {"fig1"} and v["figures"]["fig1"]["caption"] == "yield by plot" and v["recipes"]["fig1"]["inputs"] == ["field_trial.csv"]
          and "traced" not in v["recipes"]["fig1"] and "primary dataset" in fig.get("inputs", []) and v["rows"][0]["role"] == "figures",
          (v["figures"], v["recipes"], fig))


def rule_title_only():
    code = "import plotly.graph_objects as go\ntitle = 'Yield by plot'\nfig = go.Figure()\nfig.add_trace(go.Scatter(y=df['yield_t_ha']))\nfig.update_layout(title=title)\nfig.show()\n"
    cm = codemap.build_record(record([cell(1, code, [], figures=1)]))
    objs = {o["id"]: o for o in cm["map"]["objects"]}
    check("rule: a name read only for words on the figure - not among the figure's parents, not in its recipe",
          "fig@1" in objs and "title@1" in objs and "title@1" not in objs["fig@1"]["parents"] and cm["view"]["recipes"]["fig1"]["items"] == []
          and cm["view"]["recipes"]["fig1"]["inputs"] == ["field_trial.csv"] and cm["view"]["recipes"]["fig1"]["params"] == [],
          ({k: o["parents"] for k, o in objs.items()}, cm["view"]["recipes"]))


def rule_bootstrap_rng():
    code = ("def boot(s, rng, B=1000):\n    out = []\n    for _ in range(B):\n        out.append(rng.choice(s, len(s)).mean())\n    return np.percentile(out, [2.5, 97.5])\n\n"
            "rng = np.random.default_rng(1)\ny = df['yield_t_ha'].to_numpy()\nlo, hi = boot(y, rng)\nRESULT(f\"mean yield: 4.87 (95% CI {lo:.2f} to {hi:.2f}) t/ha\")\n")
    cm = codemap.build_record(record([cell(1, code, [rec("mean yield: 4.87 (95% CI 4.78 to 4.96) t/ha", 10)])]))
    v = cm["view"]
    it = v["recipes"]["r1"]["items"]
    f = cm["map"]["functions"]["boot"]
    check("rule: a bootstrap through a helper given rng by position - the helper always re-draws rows; the call is a bootstrap of N resamples",
          f["resamples"] and f["produces"] == "estimate" and len(it) == 1 and it[0]["kind"] == "estimate" and it[0]["label"] == "estimate: bootstrap, 1,000 resamples"
          and "bootstrap" in v["rows"][0]["chips"] and {c["text"] for c in v["recipes"]["r1"]["choices"]} == {"random seed 1", "B=1000"}
          and v["results"]["r1"]["interval"] == "4.78 to 4.96" and "interval_name" not in v["results"]["r1"], (f, it, v["rows"][0], v["recipes"]["r1"]["choices"]))
    named = codemap.build_record(record([cell(1, "y = df['yield_t_ha']\nRESULT('yield', y.median(), y.min(), y.max(), 't/ha', interval='range')\n", [rec("yield: +4.87 (range +3.10 to +6.20) t/ha", 2)])]))["view"]["results"]["r1"]
    check("the trace reads a result's bounds with what the line names them (0342): a range is shown as a range, its number and unit as before",
          (named["estimate"], named["interval"], named["interval_name"], named["unit"]) == ("+4.87", "3.10 to 6.20", "range", "t/ha"), named)


def rule_alias():
    code = ("def diff(g, rng=None):\n    ga, gb = g[g['regime'] == 'A']['yield_t_ha'].to_numpy(), g[g['regime'] == 'B']['yield_t_ha'].to_numpy()\n"
            "    if rng is not None:\n        ga, gb = rng.choice(ga, len(ga)), rng.choice(gb, len(gb))\n    return gb.mean() - ga.mean()\n\n"
            "rng = np.random.default_rng(0)\nest = diff(df)\nboots = np.array([diff(df, rng=rng) for _ in range(200)])\nlo, hi = np.percentile(boots, [2.5, 97.5])\n"
            "RESULT(f\"yield, B vs A: {est:.2f} (95% CI {lo:.2f} to {hi:.2f}) t/ha\")\n")
    reg = {"est": {"type": "float64", "desc": "float64"}, "boots": {"type": "ndarray", "desc": "ndarray 200"}}
    cm = codemap.build_record(record([cell(1, code, [rec("yield, B vs A: 0.88 (95% CI 0.75 to 1.01) t/ha", 11)], registry=reg)]))
    f = cm["map"]["functions"]["diff"]
    redraw = [s for s in f["own"] if s["verb"] == "resample"]
    steps = {it["names"]: [s["text"] for s in it["steps"]] for it in cm["view"]["recipes"]["r1"]["items"]}
    check("rule: tuple aliasing in a helper - the re-draw of ga, gb = g[...], g[...] is a re-draw of the parameter g, only when the call gives the switch",
          f["can_resample"] and f["guard"] == ["rng"] and redraw and redraw[0]["param"] == "g" and redraw[0]["guarded"] and f["untraced"]
          and steps.get("est") == ["keep rows where regime is A; keep rows where regime is B; mean; the arithmetic is not traced (diff)"]
          and steps.get("boots") == ["keep rows where regime is A; keep rows where regime is B; mean; re-draws the rows of df with replacement; the arithmetic is not traced (diff)",
                                     "bootstrap, 200 resamples"], (f, steps))


def rule_string_join():
    code = "cols = ['regime', 'soil']\nlabel = '|'.join(cols)\nprint(label)\n"
    cm = codemap.build_record(record([cell(1, code, [], output="regime|soil\n")]))
    ops = [op["verb"] for o in cm["map"]["objects"] for op in o["ops"]]
    check("rule: a string join - not a table join", "combine" not in ops and "join" not in cm["view"]["rows"][0]["chips"], (ops, cm["view"]["rows"]))


def rule_typed_date():
    code = "start = pd.Timestamp('2026-08-13')\nsub = df[df['date'] >= start]\nRESULT(f\"mean yield since start: {sub['yield_t_ha'].mean():.2f} t/ha\")\n"
    v = codemap.build_record(record([cell(1, code, [rec("mean yield since start: 4.90 t/ha", 3)])]))["view"]
    rc = v["recipes"]["r1"]
    check("rule: a typed date - a typed parameter behind the result, its value in the step's words, and a check",
          rc["params"] == [dict(name="start", value="2026-08-13", typed=True, cell=1)] and [s["text"] for s in rc["items"][0]["steps"]] == ["keep rows where date ≥ 2026-08-13"]
          and [c["text"] for c in v["checks"]] == ["start = 2026-08-13 is typed into cell 1, not read from the data; all 1 result rests on it"], (rc, v["checks"]))


def rule_nan():
    code = "m = df['yield_t_ha'].mean()\nRESULT(f\"mean yield: {m} t/ha\")\n"
    v = codemap.build_record(record([cell(1, code, [rec("mean yield: nan t/ha", 2)])]))["view"]
    check("rule: nan - the result is not computed, and a check says so",
          v["results"]["r1"]["status"] == "not computed" and [c["text"] for c in v["checks"]] == ["1 result came out empty (nan): cell 1"], (v["results"], v["checks"]))


def rule_corrects():
    c1 = "m = df['yield_t_ha'].mean()\nRESULT(f\"mean yield: {m:.2f} t/ha\")\n"
    c2 = "m = df['yield_t_ha'].median()\nRESULT(f\"(corrects cell 1) median yield: {m:.2f} t/ha\", corrects=1)\n"
    v = codemap.build_record(record([cell(1, c1, [rec("mean yield: 4.87 t/ha", 2)]), cell(2, c2, [rec("(corrects cell 1) median yield: 4.80 t/ha", 2, corrects=1)])]))["view"]
    r1, r2 = v["results"]["r1"], v["results"]["r2"]
    check("rule: corrects - the earlier cell's result is corrected by the later one, the note dropped from the short label",
          r1["status"] == "corrected" and r1["corrected_by"] == 2 and r2["status"] == "recorded" and r2["short"] == "median yield"
          and [c["text"] for c in v["checks"]] == ["1 result was replaced by a later cell"], (r1, r2, v["checks"]))


def rule_corrects_by_line():
    c1 = ("first = df[df['season'] == 1].groupby('regime')['yield_t_ha'].mean()\nb = first['B'] - first['A']\nc = first['C'] - first['A']\nn = df['plot_id'].nunique()\n"
          "RESULT('yield, regime B minus A, all seasons', b, unit='t/ha')\nRESULT('yield, regime C minus A, all seasons', c, unit='t/ha')\nRESULT('plots in the trial', n)\n")
    c2 = "m = df.groupby('regime')['yield_t_ha'].mean()\nRESULT('yield, regime B minus A, all seasons', m['B'] - m['A'], unit='t/ha', corrects=1)\n"
    c3 = "RESULT('yield, regime C minus A, season 1 alone', c, unit='t/ha', corrects=1)\n"
    c4 = "k = df['soil'].nunique()\nRESULT('soil types in the trial', k, corrects=[2, 3])\n"
    lines1 = [rec("yield, regime B minus A, all seasons: +0.71 t/ha", 5), rec("yield, regime C minus A, all seasons: +0.18 t/ha", 6), rec("plots in the trial: +120", 7)]
    cells = [cell(1, c1, lines1), cell(2, c2, [rec("(corrects cell 1) yield, regime B minus A, all seasons: +0.93 t/ha", 2, corrects=1)]),
             cell(3, c3, [rec("(corrects cell 1) yield, regime C minus A, season 1 alone: +0.18 t/ha", 1, corrects=1)])]
    v = codemap.build_record(record(cells))["view"]
    marks = lambda view: [(x["cell"], x["status"], x["corrected_by"]) for x in view["results"].values()]
    check("rule: corrects, by line - of the three lines of one cell, the one a later cell gave again with a new number and the one a later cell gave new words are "
          "replaced, each by its cell; the third stands, and so do the two that replaced them",
          marks(v) == [(1, "corrected", 2), (1, "corrected", 3), (1, "recorded", None), (2, "recorded", None), (3, "recorded", None)]
          and [c["text"] for c in v["checks"] if c["kind"] == "corrected"] == ["2 results were replaced by later cells"], (marks(v), v["checks"]))
    v = codemap.build_record(record(cells + [cell(4, c4, [rec("(corrects cells 2, 3) soil types in the trial: +3", 2, corrects=[2, 3])])]))["view"]
    check("rule: corrects, by line - a line with neither the words nor the number of any line it corrects replaces every line of the cells it names, and no other; "
          "a line replaced before keeps the cell that replaced it",
          marks(v) == [(1, "corrected", 2), (1, "corrected", 3), (1, "recorded", None), (2, "corrected", 4), (3, "corrected", 4), (4, "recorded", None)], marks(v))
    own = [cell(1, c1, lines1[:2] + [rec("(corrects cell 1) plots in the trial: +120", 7, corrects=1)]), cell(2, c2, [rec("yield, regime B minus A, all seasons: +nan t/ha", 2, corrects=3)])]
    v = codemap.build_record(record(own))["view"]
    check("rule: corrects, by line - a line corrects an earlier cell: not its own, where the lines recorded beside it stand, and not a later one; a line that came "
          "out empty stays so when it is replaced",
          marks(v) == [(1, "recorded", None)] * 3 + [(2, "not computed", None)]
          and marks(codemap.build_record(record(own + [cell(3, c3, [rec("(corrects cell 2) yield, regime B minus A, all seasons: +0.93 t/ha", 1, corrects=2)])]))["view"])[3] == (2, "not computed", None),
          marks(v))


def rule_cited_printout():
    code = "t = df.groupby('regime')['yield_t_ha'].mean().round(2)\nprint(t.to_string())\n"
    v = codemap.build_record(record([cell(1, code, [], output="regime\nA    4.50\nB    5.38\nC    4.71\n")], report="Regime B is highest [cell 1].\n"))["view"]
    p = v["results"].get("p1") or {}
    check("rule: a cited printout - a printed result traced back from the print, with its first three lines, and a check",
          p.get("kind") == "printed" and p.get("lines") == ["regime", "A    4.50", "B    5.38"] and v["rows"][0]["role"] == "evidence" and v["rows"][0]["printout"] == "p1"
          and [it["label"] for it in v["recipes"]["p1"]["items"]] == ["field_trial.csv, by regime"]
          and [c["text"] for c in v["checks"]] == ["no RESULT line: the answer is only printed, in cell 1, and the report cites it"], (p, v["rows"], v["checks"]))


def rule_several_figures():
    code = "import plotly.graph_objects as go\nfig1 = go.Figure(go.Scatter(y=df['yield_t_ha']))\nfig1.show()\nfig2 = go.Figure(go.Bar(y=df['rainfall_mm']))\nfig2.show()\n"
    v = codemap.build_record(record([cell(1, code, [], figures=2, kind="figures", step="Figures: yield by plot | rainfall by plot")]))["view"]
    f = v["figures"]
    check("rule: a figure cell with several plots - one recipe per figure, in creation order, each with its caption",
          [(k, x["label"], x["caption"], x["name"]) for k, x in f.items()] == [("fig1.1", "figure 1 of 2", "yield by plot", "fig1"), ("fig1.2", "figure 2 of 2", "rainfall by plot", "fig2")]
          and v["recipes"]["fig1.2"]["inputs"] == ["field_trial.csv"], (f, v["recipes"]))


def rule_unparsed():
    cm = codemap.build_record(record([cell(1, "def (:\n  pass\n", []), cell(2, "m = df['yield_t_ha'].mean()\nRESULT(f\"mean yield: {m:.2f} t/ha\")\n", [rec("mean yield: 4.87 t/ha", 2)])]))
    v = cm["view"]
    check("rule: a cell that does not parse - its row stays, marked not mapped; the rest of the chain is mapped",
          "error" not in cm and v["rows"][0]["mapped"] is False and "mapped" not in v["rows"][1] and v["results"]["r1"]["estimate"] == "4.87"
          and cm["map"]["unparsed"] == [1], (cm.get("error"), v["rows"], cm["map"].get("unparsed")))


def rule_no_cells():
    v = codemap.build_record(record([], searches=1, report="The answer is 42."))["view"]
    check("rule: a chain with no cells - one line, no rows, no inputs; the line says trace (0328: the Code map is the Code trace), in a view of version 6, so that one stored with the older word is made again",
          v["nocode"] is True and v["nocodeText"] == "No code ran in this chain: it answered from a web search, so there is nothing to trace." and codemap.VERSION == 6 and v["rows"] == [] and v["inputs"] == []
          and v["meta"] == "Quick · 0 turns · 1 web search · no code", v)
    v = codemap.build_record(record([], reads=1, chain_id="2", path=["1", "2"], path_cells={"1": "1", "2": "1"}, titles={"1": "q1", "2": "q2"}, report="See [cell 1] and [cell 2].\n"))["view"]
    check("rule: a chain with no cells - its citations into the earlier chain are listed, that chain named by its id",
          v["nocodeText"].endswith("there is nothing to trace. The report cites {chain:1}'s cells 1 and 2.")
          and [(c["kind"], c["chain"], c["cell"]) for c in v["checks"]] == [("cites", "1", 1)] and v["titles"] == {"1": "q1", "2": "q2"}, v)


def rule_follow_up():
    c1 = "plot_means = df.groupby(['plot_id', 'regime'], as_index=False)['yield_t_ha'].mean()\nRESULT(f\"plots: {len(plot_means)}\")\n"
    reg = {"plot_means": {"type": "DataFrame", "desc": "DataFrame 120x3 cols=plot_id,regime,yield_t_ha"}}
    first = codemap.build_record(record([cell(1, c1, [rec("plots: 120", 2)], registry=reg)]))
    c2 = "gap = plot_means.groupby('regime')['yield_t_ha'].mean()\nRESULT(f\"mean of plot means, regime B: {gap['B']:.2f} t/ha\")\n"
    doc2 = record([cell(2, c2, [rec("mean of plot means, regime B: 5.38 t/ha", 2)])], chain_id="2", path=["1", "2"], path_cells={"1": "1", "2": "2"},
                  titles={"1": "q1", "2": "q2"}, earlier=first["exports"], registry_start=reg, report="B leads [cell 1] [cell 2].\n")
    v = codemap.build_record(doc2)["view"]
    lane = v["inputs"][0]
    check("rule: a follow-up's taken names - a lane for the earlier chain, used; the dataset reached through it; the step and the recipe say so",
          first["exports"]["names"]["plot_means"]["chain_id"] == "1"
          and (lane["kind"], lane["name"], lane["status"], lane["cols"], lane["names"], lane["from_cells"]) == ("chain", "From {chain:1}", "used", "plot_means", ["plot_means"], [1])
          and (v["inputs"][1]["status"], v["inputs"][1]["through"], v["inputs"][1]["cols"]) == ("via", "1", "through {chain:1}")
          and v["rows"][0]["lanes"] == ["read", "via"] and v["steps"]["2"]["takes_chain"] == [dict(chain="1", names=["plot_means"], cells=[1])]
          and v["recipes"]["r1"]["inputs"] == ["From {chain:1}"] and v["recipes"]["r1"]["items"][0]["names"] == "from {chain:1}"
          and ["in:chain:1", "gap@2"] in v["diagrams"]["r1"]["edges"], (first["exports"], v["inputs"], v["rows"], v["steps"]["2"], v["recipes"], v["diagrams"]))
    check("rule: a citation into an earlier chain - the report's [cell 1] belongs to chain 1: a check that opens it there, before the chain check",
          [(c["kind"], c.get("chain"), c.get("cell"), c["text"]) for c in v["checks"]]
          == [("cites", "1", 1, "the report also cites {chain:1}'s cell 1"), ("chain", "1", None, "rests on {chain:1}: plot_means (cell 1)")], v["checks"])


def rule_shorts():
    code = ("a = df['yield_t_ha'].mean()\nRESULT(f\"mean yield, regime B vs A, all 720 plots with recorded yield: {a:.2f} t/ha\")\n"
            "b = df[df['season'] > 1]['yield_t_ha'].mean()\nRESULT(f\"mean yield, regime B vs A, seasons 2 and 3 only (n=480): {b:.2f} t/ha\")\n"
            "c = df['yield_t_ha'].median()\nRESULT(f\"mean yield, regime B vs A, standardised to the soil mix of the recorded plots: {c:.2f} t/ha\")\n"
            "RESULT(f\"mean yield, regime B vs A, all 720 plots with recorded yield: {a:.2f} t/ha\")\n")
    recs = [rec("mean yield, regime B vs A, all 720 plots with recorded yield: 4.87 t/ha", 2), rec("mean yield, regime B vs A, seasons 2 and 3 only (n=480): 4.91 t/ha", 4),
            rec("mean yield, regime B vs A, standardised to the soil mix of the recorded plots: 4.80 t/ha", 6), rec("mean yield, regime B vs A, all 720 plots with recorded yield: 4.87 t/ha", 7)]
    v = codemap.build_record(record([cell(1, code, recs)]))["view"]
    shorts = [v["results"][k]["short"] for k in ("r1", "r2", "r3", "r4")]
    check("rule: results sharing a short label are told apart by the parts of their own labels, then by the cell; a long word-run is cut inside, not back to the comma",
          shorts == ["mean yield, regime B vs A, all 720 plots with recorded yield (cell 1)", "mean yield, regime B vs A, seasons 2 and 3 only (n=480)",
                     "mean yield, regime B vs A, standardised to the soil mix of the recorded plots", "mean yield, regime B vs A, all 720 plots with recorded yield (cell 1)"]
          and len(set(shorts)) == 3 and VW.short_label("yield, regime B vs A within soil type, plot means") == "yield, regime B vs A within soil type"
          and VW.cut_label("mean age, survivors vs non-survivors, direct-standardised-to-the-sex-mix-of-the-714-recorded-age-passengers", 58) == "mean age, survivors vs non-survivors, direct-standardised…"
          and VW.cut_label("mean age, survivors vs non-survivors, bounds over all 891 passengers treating 177 missing ages", 58) == "mean age, survivors vs non-survivors, bounds over all…", shorts)


def rule_document():
    ins = [dict(kind="primary", label="primary dataset", name="field_trial.csv", columns=COLS, detail="720 rows x 7 columns"), dict(kind="document", label="D1", name="field_notes.md")]
    code = "print(D1.grep('wet season', context=1))\n"
    v = codemap.build_record(record([cell(1, code, [], output="D1.3: The wet season came early\n")], inputs=ins, report="The notes say the wet season came early [D1.3].\n"))["view"]
    d = v["inputs"][1]
    check("rule: a document read in a cell (decision 7) - a lane named by the kernel's name and the file's; used when the report cites one of its passages",
          (d["kind"], d["name"], d["file"], d["status"]) == ("document", "D1 (field_notes.md)", "D1", "used") and v["rows"][0]["lanes"] == ["", "read"]
          and [c["text"] for c in v["checks"]] == ["field_trial.csv: offered, never read"], (v["inputs"], v["rows"], v["checks"]))
    v = codemap.build_record(record([cell(1, code, [], output="D1.3: The wet season came early\n")], inputs=ins, report="Nothing to say.\n"))["view"]
    check("rule: a document read but never cited - loaded, with a check", v["inputs"][1]["status"] == "loaded" and "D1 (field_notes.md): loaded in cell 1, never used" in [c["text"] for c in v["checks"]], v["checks"])


def rule_room():
    """The text has room (2026-10-21): a step's sentence to 320 characters, a box's step to 200, the sentence cut at a word."""
    long_step = ("Computes the plot means first, then the within-soil difference, then a bootstrap over plots so the interval is at the right unit, "
                 "and records the adjusted gap with its interval so that the report can state the central estimate and its uncertainty on the scale "
                 "the question asked for, which is tonnes per hectare across all three seasons of the trial, before the figures cell draws the comparison")
    code = ("plot_means = df.groupby(['plot_id', 'regime', 'soil'], as_index=False)['yield_t_ha'].mean()\n"
            "def adj_diff(pm, a='A', b='B', rng=None):\n    total, weight = 0.0, 0\n    for soil, g in pm.groupby('soil'):\n"
            "        ga, gb = g[g.regime == a]['yield_t_ha'], g[g.regime == b]['yield_t_ha']\n        if rng is not None:\n"
            "            ga = ga.sample(len(ga), replace=True, random_state=rng)\n            gb = gb.sample(len(gb), replace=True, random_state=rng)\n"
            "        n = min(len(ga), len(gb))\n        if n:\n            total += n * (gb.mean() - ga.mean()); weight += n\n    return total / weight\n"
            "rng = np.random.default_rng(7)\nest = adj_diff(plot_means)\nboots = np.array([adj_diff(plot_means, rng=rng) for _ in range(500)])\n"
            "lo, hi = np.percentile(boots, [2.5, 97.5])\nRESULT('yield, regime B vs A within soil type, plot means', est, lo, hi, 't/ha', 'B higher')\n")
    v = codemap.build_record(record([cell(1, code, [rec("yield, regime B vs A within soil type, plot means: +0.57 t/ha", 17)], step=long_step)]))["view"]
    purpose = v["rows"][0]["purpose"]
    boxes = [n for n in v["diagrams"]["r1"]["nodes"] if n["kind"] not in ("input", "result")]
    longest = max(boxes, key=lambda n: len(n["step"]))
    check("rule: a step's sentence keeps up to 320 characters, cut at a word; a diagram box's step up to 200",
          180 < len(purpose) <= 321 and purpose.endswith("...") and not purpose[:-3].endswith(" ") and 120 < len(longest["step"]) <= 200,
          (len(purpose), purpose, [len(b["step"]) for b in boxes]))


def rule_lines():
    """The lines behind a number (2026-10-24): every statement it rests on, per cell, touching spans merged; the RESULT's own line."""
    c1 = "plot_means = df.groupby(['plot_id', 'regime', 'soil'], as_index=False)['yield_t_ha'].mean()\nprint(plot_means.shape)\nunused = df['season'].max()\n"
    c2 = ("est = plot_means['yield_t_ha'].mean()\nlo, hi = est - 0.2, est + 0.2\n\nprint('checking')\n"
          "RESULT('yield, regime B vs A within soil type, plot means', est, lo, hi, 't/ha', 'B higher')\n")
    v = codemap.build_record(record([cell(1, c1), cell(2, c2, [rec("yield, regime B vs A within soil type, plot means: +0.57 t/ha", 5)])]))["view"]
    rec_ = v["recipes"]["r1"]
    check("rule: a recipe carries the lines behind its number - the statements it rests on per cell, the print and the unused value left out, touching spans merged - and the RESULT's own line",
          rec_["lines"] == {"1": [[1, 1]], "2": [[1, 2], [5, 5]]} and rec_["own"] == {"2": [[5, 5]]} and not v["results"]["r1"].get("lines"),   # a result's `lines` stays a printout's printed lines
          (rec_.get("lines"), rec_.get("own"), v["results"]["r1"].get("lines")))


def rule_reaches():
    """The reach report in the map (2026-10-28): a step row carries the cell's tag, a refused attempt is its own row, the
    summary's section lists each reach with its cell and tag, the meta line counts the cells not run."""
    c1 = "import requests\nraw = requests.get('http://203.0.113.9:8080/trial.csv').content\nprint(len(raw))\n"
    c2 = "m = df['yield_t_ha'].mean()\nRESULT('mean yield', m, m - 0.1, m + 0.1, 't/ha')\n"
    cells = [cell(1, c1, []), cell(2, c2, [rec("mean yield: 4.87 t/ha", 2)])]
    cells[0]["reaches"] = [dict(kind="net", host="203.0.113.9", ip="", port=8080, out=160, in_=0, n=1, line=2, tls=False, blocked=False, failed="", asked=False)]
    cells[0]["reaches"][0]["in"] = 21000; cells[0]["reaches"][0].pop("in_")
    cells[1]["reaches"] = [dict(kind="file", path="/etc/hostname", op="read", via="code", line=1, asked=True)]
    failed = [dict(turn=2, after_cell=1, step="This turn lists the processes.", error="Security notice: code contains restricted module (subprocess) and was not executed.", refused="subprocess")]
    doc = record(cells, failed=failed)
    doc["sandbox"] = dict(uid=1000, user="appuser", root=False, notable_caps=[], seccomp="filter", container="docker", mounts=["/app/datasets (ext4, rw)"], docker_socket=False, metadata="refused")
    v = codemap.build_record(doc)["view"]
    rows = v["rows"]
    step1 = next(r for r in rows if r.get("type") == "step" and r["cell"] == 1)
    step2 = next(r for r in rows if r.get("type") == "step" and r["cell"] == 2)
    att = next(r for r in rows if r.get("type") == "failed")
    check("rule: a step row carries the cell's reach tag - the one reach in a few words, not asked for in the kernel's colour, asked for plain",
          step1.get("reach") == {"text": "↓ 21.0 KB from 203.0.113.9:8080", "tag": "unasked", "title": "fetched 21.0 KB from 203.0.113.9:8080, sent 160 B · not asked for"}
          and step2.get("reach") == {"text": "read /etc/hostname", "tag": "asked", "title": "read /etc/hostname · the question named it"}, (step1.get("reach"), step2.get("reach")))
    check("rule: a refused attempt is a row of its own kind after the cell it followed, with the restricted word", att.get("refused") == "subprocess" and att.get("after_cell") == 1
          and rows.index(att) == rows.index(step1) + 1, (att, [r.get("type") for r in rows]))
    rp = v.get("reaches") or {}
    check("rule: the summary's section lists each reach with its cell and tag, the refused attempt, the counts and the box in one line",
          [(x["where"], x["kind"], x["tag"], x["text"]) for x in rp.get("lines", [])] == [("cell 1", "net", "unasked", "fetched 21.0 KB from 203.0.113.9:8080, sent 160 B"), ("cell 2", "file", "asked", "read /etc/hostname")]
          and rp.get("refused") == [{"where": "attempt after cell 1", "word": "subprocess", "text": "not run: restricted operation (subprocess)"}]
          and rp.get("counts", {}).get("unasked") == 1 and rp.get("recorded") is True
          and rp.get("sandbox") == "appuser (not root); in docker; no notable capabilities; seccomp filter; metadata address refused; 1 mount: /app/datasets", rp)
    check("rule: the meta line counts a refused cell as not run, not as a failed attempt", "1 cell not run" in v["meta"] and "failed attempt" not in v["meta"], v["meta"])
    plain = codemap.build_record(record([cell(2, c2, [rec("mean yield: 4.87 t/ha", 2)])]))["view"]
    check("rule: a chain whose record has no reaches and no box carries no tags and says the report was not recorded",
          not any(r.get("reach") for r in plain["rows"]) and plain["reaches"]["recorded"] is False and plain["reaches"]["lines"] == [], plain.get("reaches"))


for name, fn in [("a RESULT in a loop", rule_loop), ("a RESULT inside a helper", rule_helper_line), ("a type conversion", rule_conversion),
                 ("drawing through a helper", rule_draw_helper), ("a title-only read", rule_title_only), ("a bootstrap through a helper", rule_bootstrap_rng),
                 ("tuple aliasing in a helper", rule_alias), ("a string join", rule_string_join), ("a typed date", rule_typed_date), ("nan", rule_nan),
                 ("corrects", rule_corrects), ("corrects, by line", rule_corrects_by_line), ("a cited printout", rule_cited_printout), ("several figures", rule_several_figures),
                 ("a cell that does not parse", rule_unparsed), ("a chain with no cells", rule_no_cells), ("a follow-up", rule_follow_up),
                 ("a document", rule_document), ("short labels", rule_shorts), ("room for the text", rule_room), ("the lines behind a number", rule_lines),
                 ("the reach report", rule_reaches)]:
    rule(name, fn)

# ---- the build at a chain's end: from the Run, never raising -------------------------------------------------------
from analyst.notebook import Notebook, Turn  # noqa: E402


def chain_turns(code, text, line, question, registry=None):
    return [Turn(kind="cell", thinking="Mean yield first.", code=code, stdout="RESULT: " + text + "\n", cell_no=None,
                 results=[dict(text=text, typed=False, test=None, corrects=None, line=line)], registry=registry or {}),
            Turn(kind="report", text="done")]


nb = Notebook("t1")
r1 = nb.new_run("Mean yield?")
r1.turns = chain_turns("m = df['yield_t_ha'].mean()\nRESULT(f\"mean yield: {m:.2f} t/ha\")\n", "mean yield: 4.87 t/ha", 2, "q1",
                       registry={"m": {"type": "float64", "desc": "float64"}})
r1.turns[0].cell_no = 1
r1.report = "## Mean yield\nThe mean is 4.87 t/ha [cell 1].\n"
r1.mode = "Quick"
r1.data = dict(df_id="d1", name="field_trial.csv", rows=720, columns=[dict(name=c) for c in COLS])
cm1 = codemap.build(nb, r1)
r1.code_map = cm1
check("build: a Run's map - a view at the current version, the exports for later chains, no error",
      cm1.get("version") == codemap.VERSION and "error" not in cm1 and cm1["view"]["results"]["r1"]["estimate"] == "4.87"
      and cm1["view"]["inputs"][0]["name"] == "field_trial.csv" and cm1["view"]["inputs"][0]["detail"] == "720 rows x 7 columns"
      and cm1["view"]["meta"].startswith("Quick · ") and list(cm1["exports"]["names"]) == ["m"] and "map" not in cm1, cm1)
r2 = nb.new_run("And the median?", parent=r1.id)
r2.turns = chain_turns("md = df['yield_t_ha'].median()\nRESULT(f\"median yield: {md:.2f} t/ha, mean was {m:.2f}\")\n", "median yield: 4.80 t/ha, mean was 4.87", 2, "q2")
r2.turns[0].cell_no = 2
r2.data = dict(r1.data)
cm2 = codemap.build(nb, r2)
lanes = [(i["kind"], i["name"], i["status"]) for i in cm2["view"]["inputs"]]
check("build: a follow-up - the earlier chain's names come from its stored exports, the registry from its cells; the lane names the chain by id",
      lanes == [("chain", "From {chain:%s}" % r1.id, "used"), ("primary", "field_trial.csv", "used")] and cm2["view"]["path"] == [r1.id, r2.id]
      and cm2["view"]["titles"] == {r1.id: "Mean yield?", r2.id: "And the median?"}, (lanes, cm2["view"].get("path"), cm2["view"].get("titles"), cm2.get("error")))
bad = codemap.build(None, None)
check("build: a record that cannot be built - an error entry, never an exception", bad.get("version") == codemap.VERSION and bad.get("error") and "view" not in bad, bad)

# ---- the app's names for an Intervals.icu load: words.APP_NAMES pinned to intervals.js (blueprint 4.10) ---------------
from analyst.codemap import words as W  # noqa: E402

with open(os.path.join(ROOT, "web_app", "static", "js", "integrations", "intervals.js"), encoding="utf-8") as f:
    js = f.read()
fn = js[js.index("function intervalsAuxDisplayName("):]
fn = fn[:fn.index("\n}\n")]
js_names = [(k, re.sub(r"\s*\(\$\{dayCount\} days\)", "", v)) for k, v in re.findall(r"filename\.includes\('([^']+)'\)\) return [`']([^`']+)[`']", fn)]
check("words.APP_NAMES is the top bar's table (intervalsAuxDisplayName, without the day count)", js_names == list(W.APP_NAMES), (js_names, W.APP_NAMES))
check("lane_name: a file is named as the top bar names it, the primary by its name, another file without its extension",
      (W.lane_name("activity_summary_20260801_to_20261001.csv", "x"), W.lane_name(W.PRIMARY_LABEL, "field_trial.csv"), W.lane_name("rainfall.csv", "x"))
      == ("Activity Summary", "field_trial.csv", "rainfall"))

# ---- integration: the field-trial scenario on a real kernel through the Session (blueprint 9.3) ------------------------
import shutil  # noqa: E402
import tempfile  # noqa: E402

from analyst.codemap import record as R  # noqa: E402
from analyst.notebook import NotebookStore  # noqa: E402
from analyst.session import Session, Budget  # noqa: E402
from kernel import PersistentKernel  # noqa: E402

sys.path.insert(0, os.path.join(ROOT, "tools", "stack"))
import harness_models as H  # noqa: E402
from scenarios import field_trial as FT  # noqa: E402

work = tempfile.mkdtemp(prefix="codemap_")
csv = os.path.join(work, FT.DATASET_NAME)
df = FT.make_dataset(csv)
H.load("field_trial")


def scenario_llm(system, user, **h):
    thinking, text = H.SCENARIO.reply(system, user)
    return text, {"cost": 0.001}


SEARCH = ("SOURCED CLAIMS:\n- regime trials across mixed soils report the within-soil contrast at the plot level [1]\n\n"
          "SOURCES:\n[1] a note - https://example.org\n\nSUMMARY:\nthe plot is the unit")
DATA = {"df_id": "ft1", "name": FT.DATASET_NAME, "source": "file", "columns": [{"name": c} for c in df.columns], "rows": len(df), "aux": []}
_pp = os.environ.get("PYTHONPATH")
if "plotly" in _stubs.FAKE:                  # the kernel's worker imports plotly: the stack's stand-in where the real one is absent
    os.environ["PYTHONPATH"] = os.path.join(ROOT, "tools", "stack", "fakepkgs") + (os.pathsep + _pp if _pp else "")
store = NotebookStore(os.path.join(work, "storage"))
nb_i = Notebook("sim1")
offered = []


def map_inputs(run):                         # the host's callable (7.6): here the record's own reading of run.data
    out = R.inputs_from_data(run)
    offered.append(run.id)
    return out


k = PersistentKernel(df=df, generated_dir=os.path.join(work, "generated"))
try:
    s = Session(k, nb_i, scenario_llm, store=store, data_description="field_trial.csv: 720 rows x 6 columns",
                kernel_factory=lambda: PersistentKernel(df=df, generated_dir=os.path.join(work, "generated")),     # the replay's DS.save, out of the repo
                search=lambda q: (SEARCH, {}), map_inputs=map_inputs)
    i1 = s.run(FT.QUESTIONS[0], budget=Budget(turns=15, dollars=1.5), run_id="1", data=DATA, mode="Deep")      # the fixtures' numbers as ids
    i2 = s.run(FT.QUESTIONS[1], parent=i1.id, budget=Budget(turns=15, dollars=1.5), run_id="2", data=DATA, mode="Deep")
finally:
    k.cleanup()
    if _pp is None:
        os.environ.pop("PYTHONPATH", None)
    else:
        os.environ["PYTHONPATH"] = _pp
m1, m2 = i1.code_map, i2.code_map
check("integration: the first chain is answered with a map at the current version, built from the inputs the host offered once",
      i1.status == "answered" and m1.get("version") == codemap.VERSION and "error" not in m1 and m1["view"]["chain_id"] == "1" and offered == ["1", "2"]
      and m1["inputs"][0]["name"] == FT.DATASET_NAME and m1["inputs"][0]["columns"] == list(df.columns), (i1.status, {k_: v for k_, v in m1.items() if k_ != "view"}))
cells1 = i1.cells()
check("integration: the committed cells carry the registry, the RESULT records their line",
      all(isinstance(t.registry, dict) for t in cells1) and any(t.registry for t in cells1)
      and all(isinstance(r_.get("line"), int) for t in cells1 for r_ in t.results) and any(t.results for t in cells1), [(t.cell_no, sorted(t.registry)[:4], t.results) for t in cells1])
v1 = m1["view"]
check("integration: the view has the chain's RESULT lines with their estimates, each with a recipe, and the header's facts",
      v1["results"] and all(r_["estimate"] for r_ in v1["results"].values() if r_["kind"] == "result") and set(v1["recipes"]) >= set(v1["results"])
      and v1["meta"].startswith("Deep · ") and "RESULT line" in v1["meta"] and v1["inputs"][0]["status"] == "used" and v1["path"] == ["1"],
      (v1["meta"], {k_: (r_["estimate"], r_["status"]) for k_, r_ in v1["results"].items()}, v1["inputs"]))
check("integration: the self-checks found nothing to flag", m1["selfcheck"] == dict(results=[], figures=[], empty=[]), m1["selfcheck"])
v2 = m2["view"]
lane2 = [(i["kind"], i["name"], i["status"]) for i in v2["inputs"]]
check("integration: the follow-up's map takes the first chain's names from its stored exports: a lane for that chain by id, the dataset reached through it or read again",
      i2.status == "answered" and "error" not in m2 and lane2 and lane2[0] == ("chain", "From {chain:1}", "used") and v2["path"] == ["1", "2"]
      and any(t["chain"] == "1" for st in v2["steps"].values() for t in st["takes_chain"]) and v2["titles"]["1"] == FT.QUESTIONS[0], (lane2, v2.get("path"), m2.get("error")))
loaded = store.load("sim1")
check("integration: the thread file carries both maps as stored",
      loaded.runs["1"].code_map["view"]["results"] == v1["results"] and loaded.runs["2"].code_map["exports"] == m2["exports"]
      and json.dumps(loaded.runs["1"].code_map, sort_keys=True) == json.dumps(m1, sort_keys=True))
# the trial fixtures are this scenario's two chains, run in the real kernel: the live run's views are the prototype's, but for
# what the fixtures predate (the report row, the primary's name beside its detail) and the first caption, which the
# fixture cut at its comma


def live_comparable(view):
    v = comparable(view)
    v["rows"] = [r_ for r_ in v["rows"] if r_.get("type") != "report"]
    for i in v["inputs"]:
        i.pop("detail", None)
    for f in v.get("figures", {}).values():
        f.pop("caption", None)
    for r_ in v["rows"]:
        if r_.get("figures"):
            r_.pop("cited", None)                       # the fixture's report lost its Figures section, so its figures row is uncited
            r_.pop("purpose", None)                     # ... and its purpose line carries the cut caption
            st = v.get("steps", {}).get(str(r_.get("cell")))
            if st:
                st.pop("cited", None); st.pop("purpose", None); st.pop("why", None)
    return v


for live_view, name in ((v1, "trial"), (v2, "trial2")):
    diff_live = first_difference(live_comparable(live_view), live_comparable(expected[name]))
    check(f"integration: the live run's view is the golden {name} view (the same scenario, run again in the real kernel)", not diff_live, diff_live)
check("integration: the figures' captions are the report's own lines, whole",
      [f["caption"] for f in v1["figures"].values()] == ["plot-level yield by regime within each soil type, the estimate's spread", "mean plot yield by regime"], v1["figures"])

# an extractor that raises leaves the chain answered, the failure on the run
import analyst.codemap as CM  # noqa: E402
_build = CM.build
CM.build = lambda *a, **kw: 1 / 0
nb_x = Notebook("tx")
x_script = ["###NOTE###\n- Plan: report\n###ACTION###\nCELL\n```python\nprint(df['yield_t_ha'].mean())\n```", "###NOTE###\n- Plan: report\n###ACTION###\nREPORT\n## r\n\nThe mean [cell 1]."]
x_i = {"n": 0}


def x_llm(system, user, **h):
    i = x_i["n"]; x_i["n"] += 1
    return x_script[min(i, len(x_script) - 1)], {"cost": 0.001}


kx = PersistentKernel(df=df, generated_dir=os.path.join(work, "generated"))
try:
    rx = Session(kx, nb_x, x_llm, data_description="d").run("q", budget=Budget(turns=4, dollars=1.0), run_id="2001", data=DATA, mode="Quick")
finally:
    kx.cleanup()
    CM.build = _build
check("integration: an extractor that raises leaves the chain answered, with the failure recorded on the run",
      rx.status == "answered" and set(rx.code_map) == {"error"} and "division by zero" in rx.code_map["error"], (rx.status, rx.code_map))

# ---- the route (blueprint 7.4, 9.4): a test app with the app's two names faked ---------------------------------------
import types  # noqa: E402
sys.path.insert(0, os.path.join(ROOT, "web_app"))
fake_auth = types.ModuleType("auth"); fake_auth.requires_auth = lambda f: f; sys.modules["auth"] = fake_auth
fake_app = types.ModuleType("app"); fake_app.user_path = lambda root, *p: os.path.join(work, root, "u1", *p); fake_app.bamboo_ai_instances = {}; sys.modules["app"] = fake_app
import code_map_routes as CMR  # noqa: E402
from flask import Flask  # noqa: E402
wapp = Flask("t"); wapp.secret_key = "t"; wapp.register_blueprint(CMR.code_map_bp); wc = wapp.test_client()
rstore = NotebookStore(os.path.join(work, "storage", "u1"))
nb_r = Notebook("4001")
old_run = nb_r.new_run(FT.QUESTIONS[0], run_id="5001")
old_run.turns = [Turn(kind="cell", thinking="Mean yield first.", code="m = df['yield_t_ha'].mean()\nRESULT(f\"mean yield: {m:.2f} t/ha\")\n", stdout="RESULT: mean yield: 4.87 t/ha\n",
                      results=[dict(text="mean yield: 4.87 t/ha", typed=False, test=None, corrects=None, line=2)], registry={"m": {"type": "float64", "desc": "float64"}}, cell_no=1),
                 Turn(kind="report", text="done")]
old_run.report = "## Mean yield\nThe mean is 4.87 t/ha [cell 1].\n"; old_run.status = "answered"; old_run.mode = "Quick"; old_run.data = dict(DATA)     # no map: an old run
done_run = nb_r.new_run("And the median?", parent="5001", run_id="5002")
done_run.turns = [Turn(kind="cell", thinking="Median next.", code="md = df['yield_t_ha'].median()\nRESULT(f\"median yield: {md:.2f} t/ha, mean was {m:.2f}\")\n", stdout="RESULT: median yield: 4.80 t/ha, mean was 4.87\n",
                       results=[dict(text="median yield: 4.80 t/ha, mean was 4.87", typed=False, test=None, corrects=None, line=2)], registry={"md": {"type": "float64", "desc": "float64"}}, cell_no=2),
                  Turn(kind="report", text="done")]
done_run.report = "## Median\n4.80 [cell 2].\n"; done_run.status = "answered"; done_run.mode = "Quick"; done_run.data = dict(DATA)
done_run.code_map = codemap.build(nb_r, done_run, inputs=R.inputs_from_data(done_run),        # stored at the chain's end, as _finish does,
                                  ancestors={"5001": codemap.build(nb_r, old_run)["exports"]})   # when the parent still had its exports
# the steps in plain words (0367): written when a chain ended, kept with the run beside its map and never in it - the route sends them with the map
done_run.plain = {"cell 2": {"did": "Took the middle value of the yields.", "showed": "It is 4.80 t/ha, a little under the mean."}}
running = nb_r.new_run("Still going", run_id="5003"); running.status = "running"; running.plain = {"cell 9": {"did": "x", "showed": "y"}}
stopped = nb_r.new_run("Stopped", run_id="5004"); stopped.status = "stopped"
broken = nb_r.new_run("Broken map", run_id="5005"); broken.status = "answered"; broken.code_map = {"error": "the extractor fell over"}
stale = nb_r.new_run("Stale map", run_id="5006"); stale.turns = list(old_run.turns); stale.report = old_run.report; stale.status = "answered"; stale.data = dict(DATA)
stale.code_map = dict(codemap.build(nb_r, stale, inputs=R.inputs_from_data(stale)), version=codemap.VERSION - 1)
stale.plain = {"cell 1": {"did": "Averaged the yields.", "showed": "The mean is 4.87 t/ha."}}
ideas = nb_r.new_run("What next?", run_id="5007"); ideas.turns = [Turn(kind="ideas", text="1. Q one?\n2. Q two?")]; ideas.status = "answered"; ideas.mode = "Ideas"
rstore.save(nb_r)
before_file = open(os.path.join(work, "storage", "u1", "threads", "4001.json"), encoding="utf-8").read()
r = wc.get("/code_map/4001/5002"); j = r.get_json()
check("route: a chain with a stored map answers it, built at the chain's end",
      r.status_code == 200 and j["built"] == "end" and j["chain_id"] == "5002" and j["thread_id"] == "4001" and j["map"]["chain_id"] == "5002" and j["map"]["path"] == ["5001", "5002"]
      and [i["name"] for i in j["map"]["inputs"]] == ["From {chain:5001}", FT.DATASET_NAME], (r.status_code, {k_: v for k_, v in (j or {}).items() if k_ != "map"}))
r = wc.get("/code_map/4001/5001"); j = r.get_json()
check("route: a run without a stored map is built now, from its data record, and not written back",
      r.status_code == 200 and j["built"] == "now" and j["map"]["results"]["r1"]["estimate"] == "4.87" and j["map"]["version"] == codemap.VERSION
      and open(os.path.join(work, "storage", "u1", "threads", "4001.json"), encoding="utf-8").read() == before_file
      and rstore.load("4001").runs["5001"].code_map == {}, (r.status_code, {k_: v for k_, v in (j or {}).items() if k_ != "map"}))
check("route: the map built now is cached in the process, keyed by storage, thread, chain and version",
      (os.path.join(work, "storage", "u1"), "4001", "5001", codemap.VERSION) in CMR._CACHE and wc.get("/code_map/4001/5001").get_json()["built"] == "now")
r = wc.get("/code_map/4001/5006"); j = r.get_json()
check("route: a stored map of an older version is rebuilt now", r.status_code == 200 and j["built"] == "now" and j["map"]["version"] == codemap.VERSION, j if not j or "map" not in j else j["built"])
_with = {c: wc.get(f"/code_map/4001/{c}").get_json() for c in ("5001", "5002", "5003", "5006")}
check("route: a chain's steps in plain words ride beside its map, whenever the map was built - stored at the chain's end, or built now - and are no part of it; a run made before there "
      "were any has none; a chain without a map sends none",
      _with["5002"]["plain"] == done_run.plain and _with["5006"]["plain"] == stale.plain and _with["5006"]["built"] == "now" and _with["5001"]["plain"] == {}
      and "plain" not in _with["5003"] and all("plain" not in _with[c]["map"] and "Averaged the yields" not in json.dumps(_with[c]["map"]) for c in ("5001", "5002", "5006")),
      {c: {k_: v for k_, v in j_.items() if k_ != "map"} for c, j_ in _with.items()})
check("route: a running chain and an unfinished one have no map, only their state",
      (wc.get("/code_map/4001/5003").get_json().get("state"), wc.get("/code_map/4001/5004").get_json().get("state")) == ("running", "unfinished"))
_cb = CMR.codemap.build
CMR.codemap.build = lambda *a, **kw: {"version": codemap.VERSION, "error": "the extractor fell over"}
try:
    j = wc.get("/code_map/4001/5005").get_json()
finally:
    CMR.codemap.build = _cb
check("route: a stored failure is no map - the chain is built again now; when that fails too, the error is the answer",
      j.get("error") == "the extractor fell over" and "map" not in j and wc.get("/code_map/4001/5005").get_json().get("built") == "now", j)
j = wc.get("/code_map/4001/5007").get_json()
check("route: an ideas chain (answered without _finish) is built now: its one line says it proposed questions, its header its one turn",
      j.get("built") == "now" and j["map"]["nocode"] is True and j["map"]["nocodeText"] == "No code ran in this chain: it proposed questions to ask next, so there is nothing to trace."
      and j["map"]["meta"] == "Ideas · 1 turn · no code" and j["map"]["rows"] == [], j.get("map", {}).get("meta"))
check("route: 400 for ids of the wrong shape, 404 for an unknown chain or thread",
      wc.get("/code_map/4001/no-such").status_code == 400 and wc.get("/code_map/..%2Fx/5001").status_code in (400, 404) and wc.get("/code_map/4001/9999").status_code == 404
      and wc.get("/code_map/4002/5001").status_code == 404)
live = types.SimpleNamespace(notebook=nb_r)
nb_r.runs["5001"].question = "changed in the live instance"
fake_app.bamboo_ai_instances["s1"] = live
with wc.session_transaction() as sess:
    sess["session_id"] = "s1"
CMR._CACHE.clear()
j = wc.get("/code_map/4001/5001").get_json()
check("route: the live instance's notebook is read when it holds the thread", j["built"] == "now" and j["map"]["question"] == "changed in the live instance", j.get("map", {}).get("question"))

# ---- long threads (M5): a ten-chain thread, each chain taking a name from the one before, opens in well under a second,
# stored or built now with every ancestor built first ------------------------------------------------------------
import time  # noqa: E402
nb_l = Notebook("4010")
prev = None
for k in range(1, 11):
    rk = nb_l.new_run(f"Step {k}?", parent=prev, run_id=str(6000 + k))
    code = (f"v{k} = df['yield_t_ha'].mean() + {k}\n" if k == 1 else f"v{k} = v{k - 1} * 1.01\n") + f"RESULT(f\"value {k}: {{v{k}:.2f}} t/ha\")\n"
    rk.turns = [Turn(kind="cell", thinking=f"Step {k}.", code=code, stdout=f"RESULT: value {k}: {4.8 + k:.2f} t/ha\n", cell_no=k,
                     results=[dict(text=f"value {k}: {4.8 + k:.2f} t/ha", typed=False, test=None, corrects=None, line=2)], registry={f"v{k}": {"type": "float64", "desc": "float64"}}),
                Turn(kind="report", text="done")]
    rk.report = f"## Step {k}\nThe value is {4.8 + k:.2f} [cell {k}].\n"; rk.status = "answered"; rk.mode = "Quick"; rk.data = dict(DATA)
    prev = rk.id
for k in range(1, 11):                                   # as _finish does, each at its end with its ancestors' exports stored
    r_ = nb_l.runs[str(6000 + k)]
    r_.code_map = codemap.build(nb_l, r_, inputs=R.inputs_from_data(r_))
rstore.save(nb_l)
bytes_l = os.path.getsize(os.path.join(work, "storage", "u1", "threads", "4010.json"))
t0 = time.perf_counter(); j = wc.get("/code_map/4010/6010").get_json(); dt_stored = time.perf_counter() - t0
check("a ten-chain thread: the last chain's stored map is served in well under a second, naming the chain before it on its lane",
      j.get("built") == "end" and dt_stored < 1.0 and j["map"]["inputs"][0]["name"] == "From {chain:6009}" and len(j["map"]["path"]) == 10, (dt_stored, {k_: v for k_, v in j.items() if k_ != "map"}))
for r_ in nb_l.runs.values():
    r_.code_map = {}
rstore.save(nb_l)
CMR._CACHE.clear()
t0 = time.perf_counter(); j = wc.get("/code_map/4010/6010").get_json(); dt_now = time.perf_counter() - t0
check("the same thread without any stored map: the last chain built now, its nine ancestors first, in under a second; the thread file with ten maps stays small",
      j.get("built") == "now" and dt_now < 1.0 and j["map"]["inputs"][0]["name"] == "From {chain:6009}" and bytes_l < 400_000, (dt_now, bytes_l, {k_: v for k_, v in j.items() if k_ != "map"}))

# ---- a branch (2.9, patch 0322; docs/BRANCH_DESIGN.md §6): its map is of its whole way - the turns it kept, then its own -
# ---- and says which steps it kept, what the person said and where, and after which turn it went on
def _bcell(n, turn, code, text, think):
    return Turn(kind="cell", thinking=think, code=code, stdout="RESULT: " + text + "\n", cell_no=n, carry={"turn": turn},
                results=[dict(text=text, typed=False, test=None, corrects=None, line=len(code.splitlines()))])


def _breview(turn):
    return Turn(kind="review", text=f"after turn {turn}", thinking="Verdict: REPORT", note="- Most consequential problem: none")


def _rows(cm):
    return [(x["type"], x.get("turn"), x.get("kept"), x.get("text") if x["type"] == "hint" else None) for x in (cm.get("view") or {}).get("rows", [])]


nbb = Notebook("tb")
b0 = nbb.new_run("Mean yield?"); b0.mode, b0.data = "Deep", dict(r1.data)
b0.turns = [_bcell(1, 1, "m = df['yield_t_ha'].mean()\nRESULT(f\"mean yield: {m:.2f} t/ha\")", "mean yield: 4.87 t/ha", "The mean yield first."), Turn(kind="report", text="done")]
b0.report = "## Mean yield\nThe mean is 4.87 t/ha [cell 1].\n"
b1 = nbb.branch(b0.id, 1, "Take each soil type on its own.")
b1.turns += [Turn(kind="cell", thinking="This turn groups the plots by soil type.", code="g = df.groupby('soil').spread()", error="Traceback (most recent call last):\nAttributeError: no spread", carry={"turn": 2}),
             _bcell(2, 3, "g = df.groupby('soil')['yield_t_ha'].mean()\nRESULT(f\"clay: {g['clay']:.2f} t/ha\")", "clay: 4.61 t/ha", "The mean of each soil type."),
             _breview(3), Turn(kind="show", stdout="--- cell 2 ---", carry={"turn": 4}), Turn(kind="report", text="done")]
b1.report = "## By soil type\nOn clay 4.61 t/ha [cell 2].\n"
b2 = nbb.branch(b1.id, 4, "One chart to a soil type.")
b2.turns[2].kept = "differs"                              # the kept cell 2, run again in a new kernel, printed something else
b2.turns += [_breview(4), _bcell(3, 5, "lo = g['loam']\nRESULT(f\"loam: {lo:.2f} t/ha\")", "loam: 5.02 t/ha", "Loam, for its chart."), Turn(kind="report", text="done")]
b2.report = "## By soil type, a chart each\nOn loam 5.02 t/ha [cell 3].\n"
cmb = {r.id: codemap.build(nbb, r) for r in (b0, b1, b2)}
doc_b = R.chain_record(nbb, b2)
check("a branch's record: the cells and the failed attempt it kept say so - a kept cell that printed something else when run again says that -, each hint is an event "
      "at its turn, and the record says after which turn the run went on and how many turns it kept; a chain that is no branch says none of it",
      [c["kept"] for c in doc_b["cells"]] == ["kept", "differs", ""] and [f["kept"] for f in doc_b["failed"]] == [True]
      and [(e["turn"], e["text"]) for e in doc_b["events"] if e["type"] == "hint"] == [(1, "Take each soil type on its own."), (4, "One chart to a soil type.")]
      and doc_b["branch"] == {"turn": 4} and doc_b["kept"] == 4 and doc_b["turns"] == 6
      and R.chain_record(nbb, b0)["branch"] == {} and R.chain_record(nbb, b0)["kept"] == 0 and [c["kept"] for c in R.chain_record(nbb, b0)["cells"]] == [""]
      and not [e for e in R.chain_record(nbb, b0)["events"] if e["type"] == "hint"], ({k_: doc_b[k_] for k_ in ("branch", "kept", "turns", "events")}, doc_b["failed"]))
# a branch from a token (0425, docs/TOKEN_VIEW_DESIGN.md §6): the record and the view say that it went on from one
b3 = nbb.branch(b1.id, 4, token={"kept": 3, "choices": [{"at": 3, "part": "reply", "place": 4, "chosen": " mean", "instead_of": " median", "made_in": "b3"}]})
b3.turns += [_bcell(3, 5, "lo = g['loam']\nRESULT(f\"loam: {lo:.2f} t/ha\")", "loam: 5.02 t/ha", "Loam, on its own."), Turn(kind="report", text="done")]
b3.report = "## Loam\nOn loam 5.02 t/ha [cell 3].\n"
doc_t, cm_t = R.chain_record(nbb, b3), codemap.build(nbb, b3)
nbb.runs.pop(b3.id)                                       # the conversation below is the three runs it was
check("a branch from a token: the record and the view say that it went on from one, beside the turn before - a branch after a turn says no such thing - and keep nothing "
      "of the token itself",
      "error" not in cm_t and doc_t["branch"] == {"turn": 4, "token": True} and cm_t["view"].get("branch") == {"turn": 4, "token": True} and doc_b["branch"] == {"turn": 4}
      and [c["kept"] for c in doc_t["cells"]] == ["kept", "kept", ""], (doc_t["branch"], (cm_t.get("view") or {}).get("branch"), cm_t.get("error")))
vb2 = cmb[b2.id].get("view") or {}
check("a branch's map: every step of its way in order, a kept step marked - the failed attempt too -, and each hint in a row where the person gave it: after what ran up "
      "to its turn, the review of an earlier turn with it, and before what was made under it - the review of its own turn first",
      "error" not in cmb[b2.id]
      and _rows(cmb[b2.id]) == [("step", 1, "kept", None), ("hint", 1, None, "Take each soil type on its own."), ("failed", 2, "kept", None), ("step", 3, "differs", None),
                                ("review", 3, None, None), ("hint", 4, None, "One chart to a soil type."), ("review", 4, None, None), ("step", 5, None, None), ("report", 6, None, None)]
      and _rows(cmb[b1.id]) == [("step", 1, "kept", None), ("hint", 1, None, "Take each soil type on its own."), ("failed", 2, None, None), ("step", 3, None, None),
                                ("review", 3, None, None), ("report", 5, None, None)], (cmb[b2.id].get("error"), _rows(cmb[b2.id]), _rows(cmb[b1.id])))
check("... its header: after which turn it went on, and how many of its turns it kept, in the line of facts; the panel of a kept step says kept as its row does",
      vb2.get("branch") == {"turn": 4} and vb2.get("meta") == "Deep · 6 turns, 4 kept · 3 cells · 1 failed attempt · 2 reviews · 3 RESULT lines"
      and cmb[b1.id]["view"]["branch"] == {"turn": 1} and cmb[b1.id]["view"]["meta"].startswith("Deep · 5 turns, 1 kept · 2 cells · ")
      and [vb2["steps"][n].get("kept") for n in ("1", "2", "3")] == ["kept", "differs", None] and cmb[b2.id]["version"] == codemap.VERSION >= 4,
      (vb2.get("branch"), vb2.get("meta"), cmb[b1.id]["view"].get("meta")))
vb0 = cmb[b0.id]["view"]
check("... the chain it went on from is drawn as it was: no branch, no hint, nothing kept - and so is any chain that is no branch",
      "branch" not in vb0 and _rows(cmb[b0.id]) == [("step", 1, None, None), ("report", 2, None, None)] and vb0["meta"] == "Deep · 2 turns · 1 cell · 1 RESULT line"
      and not any("kept" in x for x in vb0["rows"]) and "kept" not in vb0["steps"]["1"] and "branch" not in cm1["view"] and "kept" not in cm1["view"]["meta"],
      (_rows(cmb[b0.id]), vb0["meta"]))
b3 = nbb.new_run("Mean yield?"); b3.mode, b3.data = "Deep", dict(r1.data)
b3.turns = [Turn(kind="names", stdout="df", carry={"turn": 1}), Turn(kind="show", stdout="df", carry={"turn": 2}),
            _bcell(1, 3, "m = df['yield_t_ha'].mean()\nRESULT(f\"mean yield: {m:.2f} t/ha\")", "mean yield: 4.87 t/ha", "The mean yield."), Turn(kind="report", text="done")]
_median = [_bcell(1, 3, "md = df['yield_t_ha'].median()\nRESULT(f\"median yield: {md:.2f} t/ha\")", "median yield: 4.80 t/ha", "The median yield."), Turn(kind="report", text="done")]
b4 = nbb.branch(b3.id, 1, "The median, not the mean.")
b4.turns += [Turn(kind="show", stdout="df", carry={"turn": 2})] + _median
b6 = nbb.branch(b4.id, 2, "And say how many plots.")
b6.turns += _median
b4.report = b6.report = "## Median yield\nThe median is 4.80 t/ha [cell 1].\n"
check("... a hint given before any cell ran stands first, and two that land at one place stand in the order they were given; W.meta_line says the kept turns after the "
      "turns, and nothing where there are none",
      _rows(codemap.build(nbb, b4)) == [("hint", 1, None, "The median, not the mean."), ("step", 3, None, None), ("report", 4, None, None)]
      and _rows(codemap.build(nbb, b6)) == [("hint", 1, None, "The median, not the mean."), ("hint", 2, None, "And say how many plots."), ("step", 3, None, None), ("report", 4, None, None)]
      and W.meta_line("Deep", 11, 6, True, 2, 0, 12, kept=5) == "Deep · 11 turns, 5 kept · 6 cells and a figures cell · 2 failed attempts · 12 RESULT lines"
      and W.meta_line("Deep", 11, 6, True, 2, 0, 12) == "Deep · 11 turns · 6 cells and a figures cell · 2 failed attempts · 12 RESULT lines",
      (_rows(codemap.build(nbb, b4)), _rows(codemap.build(nbb, b6))))
b5 = nbb.new_run("Mean yield?"); b5.mode, b5.data = "Deep", dict(r1.data)
b5.turns = [_bcell(1, 1, "m = df['yield_t_ha'].mean()\nRESULT(f\"mean yield: {m:.2f} t/ha\")", "mean yield: 4.87 t/ha", "The mean yield."), _breview(1),
            Turn(kind="show", stdout="--- cell 1 ---", carry={"turn": 2}), _breview(2), Turn(kind="report", text="done")]
b5.report = "## Mean yield\nThe mean is 4.87 t/ha [cell 1].\n"
check("two reviews and the report that follow the same step stand in the order they came (0322: the report stood before the review that came before it, and the "
      "later review before the earlier)", [x[:2] for x in _rows(codemap.build(nbb, b5))] == [("step", 1), ("review", 1), ("review", 2), ("report", 3)], _rows(codemap.build(nbb, b5)))
# an analysis made before 0365 (2026-11-28) holds the review that followed its report, after the plain version: none is made now, and
# such a record is read as it was
b7 = nbb.new_run("Mean yield, with its review?"); b7.mode, b7.data = "Adaptive", dict(r1.data)
b7.turns = [_bcell(1, 1, "m = df['yield_t_ha'].mean()\nRESULT(f\"mean yield: {m:.2f} t/ha\")", "mean yield: 4.87 t/ha", "The mean yield."), Turn(kind="report", text="done"), Turn(kind="rewrite", text="plain"),
            Turn(kind="review", text="after the report", thinking="Verdict: NARROW the mean of these plots only", note="- The question requires: the mean.\n- Most consequential problem: no interval was given")]
b7.report = "## Mean yield\nThe mean is 4.87 t/ha [cell 1].\n"
cm7 = codemap.build(nbb, b7)
check("an older analysis's review of its report is the last row of its map, with its verdict and the problem it named, and counts among its reviews",
      [x[:2] for x in _rows(cm7)] == [("step", 1), ("report", 2), ("final", None)] and {k: cm7["view"]["rows"][-1].get(k) for k in ("verdict", "text")} == {"verdict": "NARROW", "text": "no interval was given"}
      and cm7["view"]["meta"] == "Adaptive · 2 turns · 1 cell · 1 review · 1 RESULT line", (cm7.get("error"), _rows(cm7), (cm7.get("view") or {}).get("meta")))

# ---- 0326: a correction marks the line it replaced - one run on the real kernel, and what its ledger says its map says
from analyst.session import result_lines  # noqa: E402

_NOTE = "- Question as understood: q\n- Best estimate so far: none yet\n- Held fixed: nothing\n- Open doubts: none\n- Plan: report\n- Names: df"
BY_LINE = ["###NOTE###\n" + _NOTE + "\n###ACTION###\n" + a for a in (
    "CELL\n```python\nfirst = df[df['season'] == 1].groupby('regime')['yield_t_ha'].mean()\nb, c, n = first['B'] - first['A'], first['C'] - first['A'], df['plot_id'].nunique()\n"
    "RESULT('yield, regime B minus A, all seasons', b, unit='t/ha')\nRESULT('yield, regime C minus A, all seasons', c, unit='t/ha')\nRESULT('plots in the trial', n)\n```",
    "CELL\n```python\nm = df.groupby('regime')['yield_t_ha'].mean()\nRESULT('yield, regime B minus A, all seasons', m['B'] - m['A'], unit='t/ha', corrects=1)\n```",
    "CELL\n```python\nRESULT('yield, regime C minus A, season 1 alone', c, unit='t/ha', corrects=1)\n```",
    "REPORT\n## Yield by regime\n\nOver all seasons regime B is above A [cell 2]. In season 1 alone regime C is above A [cell 3].")]
by_line_seen = []


def by_line_llm(system, user, **h):
    if system.startswith("You are drawing the figures"):
        return "NONE", {"cost": 0}
    by_line_seen.append(user)
    return BY_LINE[min(len(by_line_seen), len(BY_LINE)) - 1], {"cost": 0.001}


if "plotly" in _stubs.FAKE:
    os.environ["PYTHONPATH"] = os.path.join(ROOT, "tools", "stack", "fakepkgs") + (os.pathsep + _pp if _pp else "")
kb = PersistentKernel(df=df, generated_dir=os.path.join(work, "generated"))
try:
    rb = Session(kb, Notebook("by_line"), by_line_llm, data_description="field_trial.csv: 720 rows x 6 columns", map_inputs=R.inputs_from_data).run(
        "Do regimes B and C out-yield A?", budget=Budget(turns=8, dollars=1.0), run_id="9", data=DATA)
finally:
    kb.cleanup()
    if _pp is None:
        os.environ.pop("PYTHONPATH", None)
    else:
        os.environ["PYTHONPATH"] = _pp
led = result_lines(rb)
check("a correction, a line at a time, on the real kernel: of the three lines of one cell, the one a later cell gave again with a new number and the one a later cell "
      "gave new words are marked in the ledger of the prompts that follow, each by its cell, and the third stands",
      rb.status == "answered" and len(led) == 5 and led[0].startswith("- [cell 1] (corrected by cell 2) yield, regime B minus A, all seasons: ")
      and led[1].startswith("- [cell 1] (corrected by cell 3) yield, regime C minus A, all seasons: ") and led[2] == "- [cell 1] plots in the trial: +120"
      and len(by_line_seen) == 4 and "RESULTS SO FAR (printed by your cells; the report quotes these):\n" + "\n".join(led) + "\n\n" in by_line_seen[3]
      and "\n".join([led[0], led[1].replace("(corrected by cell 3) ", ""), led[2], led[3]]) + "\n\n" in by_line_seen[2] and "corrected by" not in by_line_seen[1],
      (rb.status, led, by_line_seen[-1][-900:]))
vb = (rb.code_map or {}).get("view") or {}
check("... and on the code trace of the same run: the same two lines replaced, by the same cells, the third recorded, and the check counts two - a map of version 5 or later, so "
      "that one stored before is made again when it is opened",
      [(x["cell"], x["status"], x["corrected_by"]) for x in vb.get("results", {}).values()]
      == [(1, "corrected", 2), (1, "corrected", 3), (1, "recorded", None), (2, "recorded", None), (3, "recorded", None)]
      and [c["text"] for c in vb["checks"] if c["kind"] == "corrected"] == ["2 results were replaced by later cells"] and rb.code_map["version"] == codemap.VERSION >= 5,
      ((rb.code_map or {}).get("error"), [(x["cell"], x["status"], x["corrected_by"]) for x in vb.get("results", {}).values()], vb.get("checks")))

os.chdir("/"); shutil.rmtree(work, ignore_errors=True)

n_fail = sum(1 for _, ok in results if not ok)
print(f"\n{len(results) - n_fail} passed, {n_fail} failed")
sys.exit(1 if n_fail else 0)
