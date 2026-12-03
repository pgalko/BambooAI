
# ---- the figures step through the app (2026-10-11): a figure cell during the analysis is not run; after the report the step
# draws once from the kernel's variables (a first cell failing, corrected), the pane shows each attempt and its cell row, the
# report carries the Figures section, the replay through the executor yields the figure to the Plots tab
_cell = lambda code: "###NOTE###\n" + NOTE + "\n###ACTION###\nCELL\n```python\n" + code + "\n```"
state.update(i=0, calls=[], script=[_cell("m = df.groupby('arm')['x'].mean().round(3)\nprint('means', m.to_dict())"),
                                    _cell("import matplotlib.pyplot as plt\nplt.plot([1, 2]); plt.show()"),          # not run
                                    _cell("spread = df['x'].std()\nprint('spread', round(spread, 3))"),
                                    "###NOTE###\n" + NOTE + "\n###ACTION###\nREPORT\n## Answer\nB is higher [cell 1]; the spread [cell 2].\n"],
             figures=["```python\nimport matplotlib.pyplot as plt\nplt.bar(['A', 'B'], [m['A'], m['B']])\nplt.title(f'means, spread {spread:.2f}')\nplt.show()\nraise RuntimeError('no good')\n```\nCAPTION: the two means",
                      "```python\nimport matplotlib.pyplot as plt\nplt.bar(['A', 'B'], [m['A'], m['B']])\nplt.title(f'means, spread {spread:.2f}')\nplt.show()\n```\nCAPTION: the two means, the spread in the title"])
BAMBOO.output_manager.add_user_input("draw it"); BAMBOO.pd_agent_converse(thread_id="1001", chain_id=None, mode="deep")
q = BAMBOO.output_manager.output_queue; ev = []
while not q.empty(): ev.append(json.loads(q.get()))
_run = BAMBOO.notebook.runs[str(BAMBOO.chain_id)]
_cells = [e for e in ev if e.get("type") == "pane_cell"]
check("figures (app): the figure cell during the analysis is a skipped row - no number, 'not run', figures come after the report - and the record keeps it without a number",
      [(c.get("ok"), c.get("skipped"), c.get("cell_no")) for c in _cells[:3]] == [(True, False, 1), (True, True, None), (True, False, 2)]
      and _cells[1]["peek"].startswith("not run: figures are drawn after the report") and _run.turns[1].cell_no is None and not _run.turns[1].error, [(c.get("ok"), c.get("skipped"), c.get("cell_no"), c.get("peek")) for c in _cells])
_fcards = [(e.get("attempt"), e.get("quiet"), e.get("seat")) for e in ev if e.get("type") == "pane_turn_start" and e.get("turn") == "figures"]
_fends = [(e.get("kind"), e.get("peek"), bool(e.get("code"))) for e in ev if e.get("type") == "pane_turn_end" and e.get("turn") == "figures"]
check("figures (app): two quiet Figures cards on the analyst seat - the attempt and its correction - each ending with what the cell draws and its code for the fold",
      _fcards == [(1, True, "Investigator"), (2, True, "Investigator")] and _fends == [("figures", "figure cell: the two means", True), ("figures", "figure cell: the two means, the spread in the title", True)], (_fcards, _fends))
check("figures (app): the failed attempt is a rolled-back row with its error line, the corrected cell is cell 3 with one figure; the step's cells carry their step mark",
      [(c.get("ok"), c.get("cell_no"), c.get("figs"), (c.get("error_line") or "")[:20]) for c in _cells[3:]] == [(False, None, 0, "RuntimeError: no goo"), (True, 3, 1, "")]
      and [t.step for t in _run.turns if t.kind == "cell" and t.step] == ["figures", "figures"], [(c.get("ok"), c.get("cell_no"), c.get("figs"), c.get("error_line")) for c in _cells[3:]])
_ans = next((e.get("data") or e.get("text") or "" for e in ev if e.get("type") == "answer"), "")
_rend = [e for e in ev if e.get("type") == "pane_run_end"][-1]
check("figures (app): the report carries the Figures section citing cell 3; the replay through the executor yields the one figure to the Plots tab; the strip's turn count leaves the step out",
      "## Figures" in _run.report and "- [fig 3] the two means, the spread in the title" in _run.report and _rend["plots"] == 1 and _rend["turns"] == 4 and _rend["cells"] == 3
      and _rend["replay_status"] == "reproduced" and "[fig 3]" in str(_ans), (_run.report[-400:], {k: _rend.get(k) for k in ("plots", "turns", "cells", "replay_status")}))
_plan = [e for e in ev if e.get("type") == "plan"][-1]["data"]
check("figures (app): the Investigation tab's notebook shows the skipped cell as In [–] · not run and the figures cell marked as the figures step",
      "nb-cell--skipped" in _plan and "In&nbsp;[&ndash;]" in _plan and "· not run" in _plan and "· figures step" in _plan and "· 1 fig" in _plan, _plan[:300])
state["figures"] = None
