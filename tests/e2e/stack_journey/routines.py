# Save as routine on chain 1 (docs/ROUTINES_DESIGN.md F1): the promoter (scripted) names the regime as the one
# input, run zero runs through the real executor and reproduces the chain's RESULT line, the routine is stored
# with the favourite as its origin, and the manager and the favourites' card show it
for _ in range(3):
    page.click("#prevResponse")
    page.wait_for_timeout(400)
wait_text(page, "#chainPosition", "chain 1 of 4", 10000)
page.hover("#saveButton")
page.wait_for_selector("#saveMenu", state="visible", timeout=10000)
page.click("#saveMenu .it[data-act='routine']")
page.wait_for_selector("#routineMakeModal", state="visible", timeout=10000)
page.wait_for_selector("#routineMakeModal .rt-inputs", timeout=120000)
dlg = page.evaluate("""() => ({ sub: document.querySelector('#routineMakeModal .ui-dlg-h .sub').textContent, name: document.querySelector('#routineMakeModal [data-field="name"]').value,
                inputs: [...document.querySelectorAll('#routineMakeModal .rt-inputs tbody tr')].map(r => [r.dataset.key, r.querySelector('.val').textContent]),
                results: [...document.querySelectorAll('#routineMakeModal .rt-results .r .l')].map(e => e.textContent), data: document.querySelector('#routineMakeModal .rt-data').textContent,
                state: [...document.querySelectorAll('#routineMakeModal .rt-line')].map(e => e.textContent).join(' | '), card: !![...document.querySelectorAll('.sp-turn .n')].find(e => e.textContent === 'Routine'),
                seat: (() => { const c = [...document.querySelectorAll('.sp-turn')].find(t => (t.querySelector('.n') || {}).textContent === 'Routine'); return c ? ((c.querySelector('.sp-prompt') || {}).dataset || {}).agent || '' : ''; })() })""")
check("Save as routine: the dialog shows the promoter's proposal - the name, the regime as the one input (B), the chain's RESULT line, the data, and that the check runs on this chain's own data; the header counts the chain's 3 cells; the pane shows the promoter's card on the Promoter seat",
      dlg["name"] == "Regime contrast within soil, plot means" and dlg["inputs"] == [["regime", "B"]] and len(dlg["results"]) == 1 and "regime B vs A" in dlg["results"][0] and "· 3 cells ·" in dlg["sub"]
      and "field_trial.csv" in dlg["data"] and "Checked once" in dlg["state"] and dlg["card"] and "Promoter" in dlg["seat"], dlg)
page.fill("#routineMakeModal [data-field='purpose']", "the within-soil regime contrast, for the next season")
# the custom instructions (§15.6): the coach's line goes to the promoter again with Update the list; the scripted promoter
# answers the yield line for the contrast (named) and nothing for the plot count; the fields typed before stay
instr = page.evaluate("""() => ({ head: document.querySelector('#routineMakeModal .rt-sec[data-sec="results"] .h').textContent, sec: document.querySelector('#routineMakeModal .rt-instr .h').textContent,
                text: document.querySelector('#routineMakeModal .rt-instr .rt-line').textContent, box: document.querySelector('#routineMakeModal [data-field="instruction"]').value,
                btn: document.querySelector('#routineMakeModal [data-act="instruct"]').textContent, named: [...document.querySelectorAll('#routineMakeModal .rt-results .r .l')].map(e => [e.textContent, e.getAttribute('title')]) })""")
check("the dialog in the coach's words (2026-11-08): the Tracked metrics head, the Custom instructions section (optional) with its explanation, an empty box and Update the list; the chain's one line tracked under its recorded wording (the promoter named nothing)",
      instr["head"].startswith("Tracked metrics — recomputed each run and compared with the run before, 1 of 1") and instr["sec"] == "Custom instructions — optional"
      and instr["text"].startswith("If you want this routine to track particular metrics, say so here") and instr["box"] == "" and instr["btn"] == "Update the list"
      and len(instr["named"]) == 1 and instr["named"][0][0].startswith("yield, regime B vs A"), instr)
page.fill("#routineMakeModal [data-field='instruction']", "track the yield contrast and the plot count")
page.click("#routineMakeModal [data-act='instruct']")
page.wait_for_function("() => { const l = document.querySelector('#routineMakeModal .rt-results .r .l'); return !!l && l.textContent === 'Yield, B vs A'; }", timeout=120000)
instr2 = page.evaluate("""() => ({ named: [...document.querySelectorAll('#routineMakeModal .rt-results .r .l')].map(e => [e.textContent, e.getAttribute('title')]), head: document.querySelector('#routineMakeModal .rt-sec[data-sec="results"] .h').textContent,
                box: document.querySelector('#routineMakeModal [data-field="instruction"]').value, purpose: document.querySelector('#routineMakeModal [data-field="purpose"]').value,
                notes: [...document.querySelectorAll('#routineMakeModal .rt-sec')].filter(s => s.querySelector('.h').textContent === 'Notes').map(s => s.querySelector('.rt-line').textContent),
                after: [...document.querySelectorAll('#routineMakeModal .rt-sec')].map(s => s.querySelector('.h').textContent.split(' ')[0]), create: document.querySelector('#routineMakeModal [data-act="create"] span').textContent })""")
check("Update the list: the promoter asked again with the line - the yield line now named as it answered (its recorded wording the title), the head still 1 of 1; the plot count it found no line for is a note under the box; the purpose typed before and the box stand; Create routine offered again",
      instr2["named"] == [["Yield, B vs A", "yield, regime B vs A within soil type, plot means"]] and ", 1 of 1" in instr2["head"] and instr2["box"] == "track the yield contrast and the plot count"
      and instr2["purpose"] == "the within-soil regime contrast, for the next season" and instr2["notes"] == ["Not computed in this analysis, so it can’t be tracked: the plot count"]
      and instr2["after"][-3:] == ["Tracked", "Custom", "Notes"] and instr2["create"] == "Create routine", instr2)
page.click("#routineMakeModal [data-act='create']")
page.wait_for_function("() => document.querySelector('#routineMakeModal').style.display === 'none' || !!document.querySelector('#routineMakeModal .rt-error')", timeout=180000)
err_box = page.evaluate("() => { const e = document.querySelector('#routineMakeModal .rt-error'); return e ? e.textContent : null; }")
check("Create routine: the dialog closed at once with no refusal (run zero runs behind it, 2026-10-15)", err_box is None, err_box)
rdirs = glob.glob(os.path.join(workdir, "webapp", "storage", USER, "routines", "*", "routine.json"))
# run zero behind the dialog: the verdict lands on the stored version; the pane carries no row for it (the toast and
# the manager's chip say it); wait for the verdict on disk before reading the record
t_v = time.time()
rj = json.load(open(rdirs[0])) if rdirs else {}
while rdirs and (rj.get("versions") or [{}])[0].get("run_zero", {}).get("status") in ("verifying", None) and time.time() - t_v < 240:
    time.sleep(1.0)
    rj = json.load(open(rdirs[0]))
pane_rows = page.evaluate("() => [...document.querySelectorAll('.sp-row.tool')].map(e => e.textContent)")
check("the pane carries no ROUTINE row for run zero any more - it ran behind the dialog; the REPLAY row stays the chain's own", not any("ROUTINE" in r for r in pane_rows) and any("REPLAY" in r for r in pane_rows), pane_rows[-2:])
check("the routine is stored under storage/<user>/routines with v1 verified by run zero, the regime input, and the chain as its origin",
      len(rdirs) == 1 and rj.get("current_version") == 1 and rj["versions"][0]["run_zero"]["verified"] and rj["versions"][0]["run_zero"]["status"] == "reproduced"
      and [p["key"] for p in rj["versions"][0]["manifest"]["parameters"]] == ["regime"] and "INPUTS['regime']" in rj["versions"][0]["script"]
      and rj["origin"]["thread_id"] == str(page.evaluate("() => currentData.thread_id")) and rj.get("purpose", "").startswith("the within-soil"), (len(rdirs), rj.get("versions", [{}])[0].get("run_zero")))
made_from = str((rj.get("origin") or {}).get("chain_id"))
mem = kept_memory(store_dir, lambda v: any(r["run"] == made_from and "routine" in r["marks"] and "picked" in r["marks"] for r in v["runs"]))
check("in memory the chain the routine was made from carries that mark, and is picked: Save as routine saved it",
      [r["marks"] for r in mem["runs"] if r["run"] == made_from] == [["picked", "routine"]], {r["run"]: r["marks"] for r in mem["runs"]})
# one stored text (docs/ROUTINES_DESIGN.md §19, §22): the chain as written with the promoter's edit - the inspection cell, the prints and
# the two tables only printed (tab, raw) included; the proof behind the verdict ran every statement (run zero), then only what the
# tracked line and the two figures rest on, held to run zero's line and pictures (the matplotlib PNG, the Plotly figure by its data)
v1 = (rj.get("versions") or [{}])[0]
lean = v1.get("lean") or {}
runs_of = re.match(r"^runs (\d+) of (\d+) statements$", lean.get("line") or "")
check("the version keeps one script, the chain's three cells as written with the input in place; the proof left the statements nothing tracked or drawn rests on out of a run and says how many run, each line knows its "
      "place among the statements and the version their mark; run zero drew two figures; a file has no smaller pieces to try; nothing of an earlier pass",
      [ln for ln in v1["script"].splitlines() if ln.startswith("# --- cell")] == ["# --- cell 1 ---", "# --- cell 2 ---", "# --- cell 3 ---"] and "print(df.shape)" in v1["script"]
      and re.search(r"^raw = plot_means\[plot_means.regime == 'B'\]", v1["script"], re.M) and "b=INPUTS['regime']" in v1["script"] and "RESULT(" in v1["script"] and "pfig.show()" in v1["script"]
      and runs_of and int(runs_of.group(1)) < int(runs_of.group(2)) and len(lean.get("steps") or []) == int(runs_of.group(1)) and re.fullmatch(r"[0-9a-f]{12}", v1.get("steps") or "")
      and all(isinstance(e.get("at"), list) for e in v1["manifest"]["results"] if e.get("estimate") is not None) and v1["run_zero"]["figures"] == 2 and v1.get("tried") == []
      and not {"script_written", "script_fallback", "condensed", "consolidated", "pruned"} & set(v1), (lean, v1.get("steps"), v1.get("tried"), sorted(v1)))
fav1 = os.path.join(workdir, "webapp", "storage", USER, "favourites", rj["origin"]["thread_id"], rj["origin"]["chain_id"] + ".json") if rdirs else ""
def _fav_type():
    try:
        return json.load(open(fav1)).get("bookmark_type") if fav1 and os.path.exists(fav1) else None
    except (OSError, ValueError):
        return None
t_f = time.time()                                 # the favourite is saved by the page after the dialog closes; a quick run zero lands first (the local edition, 2026-10-15),
while _fav_type() != "individual" and time.time() - t_f < 20:   # and the earlier Save left the chain's file marked 'trajectory' until that save rewrites it (hosted)
    time.sleep(0.5)
check("Save as routine saved the chain as a favourite too (individually)", _fav_type() == "individual", (fav1, _fav_type()))
page.hover("#saveButton")
page.wait_for_selector("#saveMenu", state="visible", timeout=10000)
page.wait_for_function("() => (document.querySelector('#saveMenu .it[data-act=\"routine\"] span') || {}).textContent.includes('made from this chain')", timeout=10000)
menu2 = page.evaluate("() => [...document.querySelectorAll('#saveMenu .it')].map(e => [e.className, e.querySelector('span').textContent])")
check("the menu now says the chain is a favourite and names the routine made from it", "done" in menu2[0][0] and "Regime contrast" in menu2[1][1], menu2)
page.mouse.move(10, 400)
page.click("#routinesPill")
page.wait_for_selector("#routinesModal", state="visible", timeout=10000)
page.wait_for_selector("#routinesModal .rt-side .it", timeout=15000)
page.wait_for_function("() => (document.querySelector('#routinesModal .rt-right .title') || {}).textContent", timeout=15000)
mgr = page.evaluate("""() => ({ items: [...document.querySelectorAll('#routinesModal .rt-side .it b')].map(e => e.textContent), title: document.querySelector('#routinesModal .rt-right .title').textContent,
                sub: document.querySelector('#routinesModal .rt-right .sub').textContent, origin: !!document.querySelector('#routinesModal .rt-origin'), checked: (document.querySelector('#routinesModal .rt-status') || {}).textContent,
                facts: [...document.querySelectorAll('#routinesModal .rt-facts > b')].map(e => e.textContent), version: (document.querySelector('#routinesModal .rt-vers .v') || {}).textContent, results: [...document.querySelectorAll('#routinesModal .rt-facts > span')].map(e => e.textContent).find(t => /per run/.test(t)) || '',
                links: document.querySelectorAll('#routinesModal .rt-vers a').length, inputs: [...document.querySelectorAll('#routinesModal .rt-facts .rt-input')].map(e => e.textContent),
                instruction: (() => { const bs = [...document.querySelectorAll('#routinesModal .rt-facts > b')]; const i = bs.findIndex(e => e.textContent === 'Custom instructions'); return i < 0 ? null : [...document.querySelectorAll('#routinesModal .rt-facts > span')][i].textContent; })(),
                badge: !!document.getElementById('routinesBadge') || !!document.querySelector('#routinesPill .rb-badge'), scrolls: [...document.querySelectorAll('#routinesModal .rt-right *')].filter(e => { const o = getComputedStyle(e).overflowY; return (o === 'auto' || o === 'scroll') && e.scrollHeight > e.clientHeight; }).map(e => e.className) })""")
check("the Routines manager (S2, 2026-11-08) lists the routine; the header's sub-line carries the source, the version and the link to the analysis it was made from, nothing of the columns or the favourite; the facts - Purpose, Inputs (the one input with its default and origin), Tracked (what a run records), Custom instructions (the line typed in the dialog, §15.6), Version (verified with the lines reproduced, nothing of how the code is run) - and no scroll inside the body's; the rail entry carries no count badge",
      mgr["items"] == ["Regime contrast within soil, plot means"] and mgr["origin"] and mgr["checked"] == "verified" and mgr["sub"].startswith("File · v1 · from the analysis of ") and "columns" not in mgr["sub"] and "a favourite" not in mgr["sub"] and mgr["badge"] is False
      and mgr["facts"] == ["Purpose", "Inputs", "Tracked", "Custom instructions", "Version"] and mgr["inputs"] == ["The regime compared with A B the analysis compared B against A"]
      and mgr["results"] == "1 metric and 2 charts per run" and mgr["instruction"] == "track the yield contrast and the plot count" and re.search(r"^v1(?:[A-Z][a-z]{2} \d+|\d+ [A-Z][a-z]{2}) · verified, 1 line reproduced$", mgr["version"])
      and mgr["links"] == 0 and set(mgr["scrolls"]) <= {"rt-body"}, mgr)
script_status = page.evaluate("(id) => window.authService.fetch('/routines/' + id + '/script').then(r => r.text()).then(t => t.includes('INPUTS = {') && t.includes(\"'regime': 'B'\") && t.includes('print(df.shape)'))", rj["id"])
check("the .py download carries the INPUTS block with the default and the chain's code as written", script_status is True, script_status)
page.click("#routinesModal .rt-origin")
page.wait_for_function("() => document.getElementById('routinesModal').style.display === 'none' && /chain 1 of 4/.test(document.getElementById('chainPosition').textContent)", timeout=15000)
check("open the analysis: the routine's origin loads from favourites into the main panes", True)
page.click("#workflowManagerPill")
# the gallery re-renders its cards once the chains arrive: wait for the lit button, not for a card (2026-10-20: a flake)
try:
    page.wait_for_function("() => [...document.querySelectorAll('#workflowManagerModal .workflow-card-routine')].some(b => b.className.split(' ').includes('has') && (b.querySelector('.n') || {}).textContent === '1')", timeout=15000)
except Exception:                                  # noqa: BLE001 - the check below says what was there
    pass
card_btn = page.evaluate("() => [...document.querySelectorAll('#workflowManagerModal .workflow-card-routine')].map(b => [b.className, (b.querySelector('.n') || {}).textContent || ''])")
check("the favourites' card carries the Routine button, lit with 1", any("has" in c.split() and n == "1" for c, n in card_btn), card_btn)
page.evaluate("WorkflowModal.close()")
page.wait_for_timeout(300)

# Run on current data (docs/ROUTINES_DESIGN.md F2, step 2): the run dialog checks the data loaded now against
# the routine; run 1 on the same data with the same input reproduces run 0; the run view locks the composer
# and opens on the comparison; run 2 with another input is compared with run 1; the arrows step through the
# runs (run 0 included); a file missing a column is refused in the dialog before anything runs
page.click("#routinesPill")
page.wait_for_selector("#routinesModal", state="visible", timeout=10000)
page.wait_for_function("() => (document.querySelector('#routinesModal .rt-right .title') || {}).textContent", timeout=15000)
runs_before = page.evaluate("() => [...document.querySelectorAll('#routinesModal .rt-runs thead th[data-run]')].map(e => e.dataset.run)")
check("the manager before any run: the custom table's one column is run 0", runs_before == ["0"], runs_before)
page.click("#routinesModal [data-act='run']")
page.wait_for_selector("#routineRunModal", state="visible", timeout=10000)
page.wait_for_selector("#routineRunModal .rt-row[data-row='data']", timeout=30000)
rd = page.evaluate("""() => ({ title: document.querySelector('#routineRunModal .ui-dlg-h .title').textContent, fit: (document.querySelector('#routineRunModal .rt-fit') || {}).textContent || null,
                data: document.querySelector('#routineRunModal .rt-row[data-row="data"]').textContent, rows: [...document.querySelectorAll('#routineRunModal .rt-row')].map(r => r.dataset.row), regime: (document.querySelector('#routineRunModal [data-key="regime"]') || {}).value,
                compare: [...document.querySelectorAll('#routineRunModal input[name="rt-compare"]')].map(i => [i.value, i.checked]), runOn: !document.querySelector('#routineRunModal [data-act="run"]').disabled, note: document.querySelector('#routineRunModal .ui-dlg-f .note').textContent })""")
check("the run dialog (§16.1): the rows Data, File, Inputs - the data loaded now (field_trial.csv) the choice, nothing said about its fit since it fits, the regime input with its default B; no Compare row with run 0 the only run (one choice is no choice); the footer the time of the check (nothing where it took under a second); Run enabled",
      "Regime contrast" in rd["title"] and rd["fit"] is None and "The data loaded now · field_trial.csv" in rd["data"] and rd["rows"] == ["data", "file", "inputs"] and rd["regime"] == "B" and rd["compare"] == [] and rd["runOn"] and footer_time(rdirs[0], rd["note"], "the check on the original data took "), rd)
page.click("#routineRunModal [data-act='run']")
page.wait_for_function("() => document.getElementById('routineRunModal').style.display === 'none' && /run 1/.test(document.getElementById('chainPosition').textContent)", timeout=30000)
live = page.evaluate("() => ({ pos: document.getElementById('chainPosition').textContent, locked: document.getElementById('queryInput').disabled, pill: getComputedStyle(document.getElementById('saveButton')).display, arrows: [document.getElementById('prevResponse').disabled, document.getElementById('nextResponse').disabled] })")
check("while run 1 runs: the position says so, both arrows are off, the composer is locked and the Save pill is hidden",
      "running" in live["pos"] and live["locked"] and live["pill"] == "none" and live["arrows"] == [True, True], live)
wait_position(page, "2 of 2", 180000)
page.wait_for_timeout(600)
rv = page.evaluate("""() => ({ rows: [...document.querySelectorAll('.sp-row.tool')].map(e => e.textContent), done: (document.querySelector('.sp-done') || {}).textContent || '', warn: !!document.querySelector('.sp-done.warn'),
                tabs: [...document.querySelectorAll('#tabContainer .tab')].map(e => e.id), active: (document.querySelector('#contentOutput .tab-content.active') || {}).id, strip: (document.querySelector('.sp-strip') || {}).textContent || '',
                ids: (document.querySelector('.sp-ids') || {}).textContent || '', locked: document.getElementById('queryInput').disabled && document.getElementById('submitQuery').disabled && document.body.classList.contains('composer-locked'),
                placeholder: document.getElementById('queryInput').placeholder, pill: getComputedStyle(document.getElementById('saveButton')).display, arrows: [document.getElementById('prevResponse').disabled, document.getElementById('nextResponse').disabled],
                cmp: (document.getElementById('content-comparison') || {}).textContent || '', turns: document.querySelectorAll('.sp-turn').length, chip: document.querySelector('#containerStatusText').textContent })""")
check("after run 1 the executor chip is back to " + {"orchestrator": "Ready", "local": "Local", "direct": "Docker"}[compute] + " (2026-10-10: it stayed on Executing)",
      rv["chip"] == {"orchestrator": "Ready", "local": "Local", "direct": "Docker"}[compute], rv["chip"])
check("run 1 in the pane: the CHECK, RUN and COMPARE rows, no model card, and the closing card says run 1 reproduced run 0's line",
      any("CHECK" in r and "field_trial.csv" in r for r in rv["rows"]) and any("RUN" in r and "run 1" in r for r in rv["rows"]) and any("COMPARE" in r and "run 0" in r for r in rv["rows"])
      and rv["turns"] == 0 and "Run 1 complete" in rv["done"] and "reproduced: every result line as the run before (1 line)" in rv["done"] and "against run 0" in rv["done"] and not rv["warn"], (rv["rows"], rv["done"][:200]))
check("run 1 in the panes: the strip reads run 1 · v1 against run 0, the id line names the routine and the run, the Comparison tab is first and open with the line (under the name the instruction gave it) within its interval",
      "run 1" in rv["strip"] and "v1" in rv["strip"] and "run 0" in rv["strip"] and "Routine:" in rv["ids"] and "Run:1·v1" in rv["ids"].replace(" ", "")
      and rv["tabs"] and rv["tabs"][0] == "tab-comparison" and rv["active"] == "content-comparison" and "against run 0" in rv["cmp"] and "within" in rv["cmp"] and "Yield, B vs A" in rv["cmp"], (rv["strip"], rv["ids"], rv["tabs"], rv["active"], rv["cmp"][:200]))
check("run 1 in the panes: the Plots and Results tabs came through the stream as an analysis's do", "tab-plot" in rv["tabs"] and "tab-code_exec_results" in rv["tabs"], rv["tabs"])
check("after run 1: the composer stays locked with the reason as its placeholder, the Save pill stays hidden, the position reads 2 of 2 - run 0 and run 1 - with the next arrow off and the previous one on (run 0)",
      rv["locked"] and "open the analysis" in rv["placeholder"] and rv["pill"] == "none" and rv["arrows"] == [False, True], (rv["locked"], rv["placeholder"], rv["pill"], rv["arrows"]))
# the run before (run 0) through the arrow, then forward again
page.click("#prevResponse")
wait_position(page, "1 of 2", 30000)
page.wait_for_timeout(400)
r0 = page.evaluate("() => ({ cmp: (document.getElementById('content-comparison') || {}).textContent || '', done: (document.querySelector('.sp-done') || {}).textContent || '', arrows: [document.getElementById('prevResponse').disabled, document.getElementById('nextResponse').disabled], tabs: [...document.querySelectorAll('#tabContainer .tab')].map(e => e.id) })")
check("the previous arrow opens run 0 (the version's own check): its own line with the estimate and the interval, nothing it is against, the Results and Data tabs of the stored run, the previous arrow off",
      r0["cmp"].startswith("Run 0 — the original data") and "against" not in r0["cmp"] and "Yield, B vs A" in r0["cmp"] and re.search(r"\[[+-]?\d", r0["cmp"]) is not None
      and "Run 0 complete" in r0["done"] and r0["arrows"] == [True, False] and "tab-code_exec_results" in r0["tabs"] and "tab-dataframe" in r0["tabs"], r0)
page.click("#nextResponse")
wait_position(page, "2 of 2", 30000)
# the favourite unlocks the composer (Saved workflows -> the card)
page.click("#workflowManagerPill")
page.wait_for_selector("#workflowManagerModal .workflow-card", timeout=15000)
page.click("#workflowManagerModal .workflow-card")
page.wait_for_function("() => /chain \\d of 4/.test(document.getElementById('chainPosition').textContent) && !document.getElementById('queryInput').disabled", timeout=15000)
page.wait_for_timeout(300)
unlocked = page.evaluate("() => ({ locked: document.body.classList.contains('composer-locked'), placeholder: document.getElementById('queryInput').placeholder, pos: document.getElementById('chainPosition').textContent, pill: getComputedStyle(document.getElementById('saveButton')).display })")
check("loading a favourite leaves the run view: the composer is back with its own placeholder, the chains' navigation and the Save pill return",
      not unlocked["locked"] and "open the analysis" not in unlocked["placeholder"] and "chain" in unlocked["pos"] and unlocked["pill"] != "none", unlocked)
# the code trace from a restored chain (2026-10-20, M5): the card saved as HTML carries the chain id, so its button still opens the map
restored_btn = page.evaluate("() => { const b = document.querySelector('#streamOutput .sp-done .sp-codemap'); return b ? b.dataset.chain : null; }")
check("a restored favourite's closing card keeps its Code trace button with the chain's id", restored_btn and restored_btn == str(page.evaluate("() => responses[currentResponseIndex].chain_id")), restored_btn)
page.click("#streamOutput .sp-done .sp-codemap")
page.wait_for_selector("#codeMapModal .cm-row.step", timeout=15000)
check("... and it opens that chain's map, built when the chain ended", page.evaluate("() => document.querySelector('#codeMapModal .cm-facts').getAttribute('data-built')") == "end")
page.keyboard.press("Escape")
page.wait_for_function("() => document.getElementById('codeMapModal').style.display === 'none'", timeout=5000)
check("Escape closes the map", True)
