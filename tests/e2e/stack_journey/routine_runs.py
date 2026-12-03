# run 2 with the other regime, compared with run 1 (the run before, the dialog's default now)
page.click("#routinesPill")
page.wait_for_selector("#routinesModal", state="visible", timeout=10000)
page.wait_for_function("() => (document.querySelector('#routinesModal .rt-right .title') || {}).textContent", timeout=15000)
page.click("#routinesModal [data-act='run']")
page.wait_for_selector("#routineRunModal .rt-row[data-row='compare']", timeout=30000)
cmp_choices = page.evaluate("() => ({ choices: [...document.querySelectorAll('#routineRunModal input[name=\"rt-compare\"]')].map(i => [i.value, i.checked]), note: document.querySelector('#routineRunModal .ui-dlg-f .note').textContent })")
check("the run dialog after run 1 has the Compare row - the run before (on) and run 0 - and the footer the last run's time (nothing where it took under a second)", cmp_choices["choices"] == [["previous", True], ["zero", False]] and footer_time(rdirs[0], cmp_choices["note"], "the last run took "), cmp_choices)
page.fill("#routineRunModal [data-key='regime']", "C")
page.click("#routineRunModal [data-act='run']")
wait_position(page, "3 of 3", 180000)
page.wait_for_timeout(600)
r2 = page.evaluate("""() => ({ done: (document.querySelector('.sp-done') || {}).textContent || '', warn: !!document.querySelector('.sp-done.warn'), cmp: (document.getElementById('content-comparison') || {}).textContent || '',
                marks: [...document.querySelectorAll('#content-comparison .rt-mark')].map(e => e.textContent.trim()), strip: (document.querySelector('.sp-strip') || {}).textContent || '', arrows: [document.getElementById('prevResponse').disabled, document.getElementById('nextResponse').disabled],
                results: (document.getElementById('content-code_exec_results') || {}).textContent || '' })""")
check("run 2 (regime C): ran with its one result line, compared with run 1 - the closing card and the comparison tab say which run it is against and how many lines moved or stayed within their intervals",
      "Run 2 complete" in r2["done"] and "ran: 1 result line" in r2["done"] and "against run 1" in r2["done"] and "of 1" in r2["done"] and not r2["warn"]
      and "against run 1" in r2["cmp"] and "run 1" in r2["strip"] and r2["arrows"] == [False, True] and len(r2["marks"]) == 1 and r2["marks"][0] in ("↑", "↓", "="), (r2["done"][:200], r2["cmp"][:200], r2["marks"], r2["strip"]))
check("run 2's Results tab holds the printed output of the run with regime C", "regime C vs A" in r2["results"] or "C vs A" in r2["results"], r2["results"][:200])
page.click("#routinesPill")
page.wait_for_selector("#routinesModal", state="visible", timeout=10000)
page.wait_for_function("() => document.querySelectorAll('#routinesModal .rt-runs thead th[data-run]').length >= 3", timeout=15000)
mg2 = page.evaluate("""() => ({ heads: [...document.querySelectorAll('#routinesModal .rt-runs thead th[data-run]')].map(e => [e.dataset.run, e.textContent.trim(), e.getAttribute('title')]), acts: [...document.querySelectorAll('#routinesModal .rt-runs thead th[data-run]')].map(e => [...e.querySelectorAll('.acts a')].map(a => a.textContent)),
                cols: [...document.querySelectorAll('#routinesModal .rt-runs thead th')].map(e => e.textContent.trim()), rows: document.querySelectorAll('#routinesModal .rt-runs tbody tr:not(.in)').length, values: [...document.querySelectorAll('#routinesModal .rt-runs tbody tr:not(.in) td.num')].map(e => e.textContent), sub: document.querySelector('#routinesModal .rt-right .sub').textContent,
                ins: [...document.querySelectorAll('#routinesModal .rt-runs tbody tr.in')].map(tr => [...tr.querySelectorAll('td.label, td.num')].map(td => td.textContent.trim())),
                filter: [...document.querySelectorAll('#routinesModal .rt-filter [data-filter]')].map(e => e.dataset.filter + ':' + e.className + ':' + ((e.querySelector('.k') || {}).textContent || '')), list: !!document.querySelector('#routinesModal .rt-run, #routinesModal .rt-runbox, #routinesModal .rt-legend') })""")
check("the manager after two runs: the filter bar on Custom with its 3 runs, the set intervals greyed (none run); the runs table has a column per run (0, 1, 2), each head with Open and Delete on hover (run 0 without Delete), a row for the routine's line with the values without a plus sign and, above it, a row for the input the runs differ in (2026-11-14: the regime - B, B, C), no trend across custom runs; no runs list and no legend (2026-11-08)",
      [h[0] for h in mg2["heads"]] == ["0", "1", "2"] and mg2["acts"] == [["Open"], ["Open", "Delete"], ["Open", "Delete"]] and mg2["rows"] == 1 and all(not v.startswith("+") for v in mg2["values"]) and len(mg2["values"]) == 3
      and mg2["ins"] == [["The regime compared with A input", "B", "B", "C"]]
      and sum(1 for c in mg2["cols"] if re.match(r"Run [012]", c)) == 3 and "Trend" not in mg2["cols"] and mg2["filter"] == ["day:off:", "week:off:", "month:off:", "year:off:", "custom:on:3"] and not mg2["list"], mg2)
page.click("#routinesModal .rt-runs thead th[data-run='1']")
wait_position(page, "2 of 3", 30000)
page.wait_for_timeout(400)
opened = page.evaluate("() => ({ cmp: (document.getElementById('content-comparison') || {}).textContent || '', pos: document.getElementById('chainPosition').textContent, arrows: [document.getElementById('prevResponse').disabled, document.getElementById('nextResponse').disabled], locked: document.getElementById('queryInput').disabled })")
check("a run's head in the manager's table opens run 1 in the main panes: its comparison against run 0, both arrows on, the composer locked again",
      "against run 0" in opened["cmp"] and opened["arrows"] == [False, False] and opened["locked"], opened)
page.click("#nextResponse")
wait_position(page, "3 of 3", 30000)
# the dialog loads the data itself (2026-10-10): a file routine offers an upload beside the data loaded now; the same file
# again, compared with run 0, reproduces, and the pane opens with a LOAD row
page.click("#routinesPill")
page.wait_for_selector("#routinesModal", state="visible", timeout=10000)
page.wait_for_function("() => (document.querySelector('#routinesModal .rt-right .title') || {}).textContent", timeout=15000)
page.click("#routinesModal [data-act='run']")
page.wait_for_selector("#routineRunModal .rt-row[data-row='data']", timeout=30000)
choices = page.evaluate("() => [...document.querySelectorAll('#routineRunModal input[name=\"rt-data\"]')].map(i => [i.value, i.checked])")
check("the run dialog of a file routine offers an upload and a file from the Dataset cache beside the data loaded now (on)", choices == [["upload", False], ["cache", False], ["now", True]], choices)
page.set_input_files("#routineRunModal input[data-load='file']", st.dataset)
page.wait_for_timeout(200)
up_state = page.evaluate("() => ({ upload: document.querySelector('#routineRunModal input[name=\"rt-data\"][value=\"upload\"]').checked, runOn: !document.querySelector('#routineRunModal [data-act=\"run\"]').disabled })")
check("choosing a file switches the choice to the upload and keeps Run on", up_state["upload"] and up_state["runOn"], up_state)
page.click("#routineRunModal input[name='rt-compare'][value='zero']")
page.click("#routineRunModal [data-act='run']")
wait_position(page, "4 of 4", 240000)
page.wait_for_timeout(600)
r3 = page.evaluate("""() => ({ rows: [...document.querySelectorAll('.sp-row.tool')].map(e => e.textContent), done: (document.querySelector('.sp-done') || {}).textContent || '',
                pills: [...document.querySelectorAll('.primary-dataset-pill')].map(p => p.textContent), data: (document.getElementById('content-dataframe') || {}).textContent || '' })""")
check("run 3 through the dialog's upload: a LOAD row names the file, the CHECK and RUN rows follow, and the same file with the default input reproduces run 0",
      any("LOAD" in r and "field_trial.csv" in r for r in r3["rows"]) and "Run 3 complete" in r3["done"] and "reproduced" in r3["done"] and "against run 0" in r3["done"] and any("field_trial.csv) loaded" in p_ for p_ in r3["pills"]) and len(r3["pills"]) == 1, (r3["rows"], r3["done"][:160], r3["pills"]))
# a file without the soil column: the dialog says the column will be empty (the coach decides), the run goes ahead, and the
# method fails where it divides by a count that is zero without soil - kept as a run, named at its cell (2026-10-10: the first
# live run on a new window stopped exactly so, and the terminal was the only place it showed)
import csv
no_soil = os.path.join(workdir, "data", "no_soil.csv")
with open(st.dataset, newline="", encoding="utf-8") as src, open(no_soil, "w", newline="", encoding="utf-8") as dst:
    rd_ = csv.DictReader(src)
    cols = [c for c in rd_.fieldnames if c != "soil"]
    w = csv.DictWriter(dst, fieldnames=cols, extrasaction="ignore")
    w.writeheader()
    for row_ in rd_:
        w.writerow(row_)
page.set_input_files("#primaryFile", no_soil)
page.wait_for_function("() => [...document.querySelectorAll('.primary-dataset-pill')].some(p => /no_soil\\.csv\\) loaded/.test(p.textContent))", timeout=60000)
page.click("#routinesPill")
page.wait_for_selector("#routinesModal", state="visible", timeout=10000)
page.wait_for_function("() => (document.querySelector('#routinesModal .rt-right .title') || {}).textContent", timeout=15000)
page.click("#routinesModal [data-act='run']")
page.wait_for_selector("#routineRunModal .rt-fit", timeout=30000)
nofit = page.evaluate("() => ({ fit: document.querySelector('#routineRunModal .rt-fit').textContent, bad: document.querySelector('#routineRunModal .rt-fit').classList.contains('bad'), shown: document.querySelector('#routineRunModal .rt-fit').style.display !== 'none', data: document.querySelector('#routineRunModal .rt-row[data-row=\"data\"]').textContent, runOn: !document.querySelector('#routineRunModal [data-act=\"run\"]').disabled })")
check("with no_soil.csv loaded the run dialog says under Data that soil will be empty in this data (the frame being the choice, the line shows) - not a refusal: the run adds the column empty and the coach decides; Run stays on",
      not nofit["bad"] and nofit["shown"] and "1 of 6 columns empty in this data: soil" in nofit["fit"] and "no_soil.csv" in nofit["data"] and nofit["runOn"], nofit)
page.click("#routineRunModal [data-act='run']")
wait_position(page, "5 of 5", 240000)
page.wait_for_timeout(600)
r4 = page.evaluate("""() => ({ rows: [...document.querySelectorAll('.sp-row.tool')].map(e => e.textContent), done: (document.querySelector('.sp-done') || {}).textContent || '', warn: !!document.querySelector('.sp-done.warn'),
                cmp: (document.getElementById('content-comparison') || {}).textContent || '', pos: document.getElementById('chainPosition').textContent })""")
check("run 4 on the file without soil: the CHECK row says the column is empty; the statement of cell 2 that divides by a count of zero stops and costs its own line - the run is kept as one that ran, 0 of 1 result line "
      "with the reason beside it; no warning tone",
      any("CHECK" in r and "empty in this data: soil" in r for r in r4["rows"]) and "Run 4 complete" in r4["done"] and "ran: 0 of 1 result line; 1 not computed (cell 2 stopped: ZeroDivisionError" in r4["done"] and not r4["warn"]
      and r4["pos"] == "5 of 5", (r4["rows"][-3:], r4["done"][:300], r4["pos"]))
# the statement that stopped (docs/ROUTINES_DESIGN.md §22): one line on the Trend tab - its cell, the error - opening on its code; the line it cost is not computed
r4s = page.evaluate("""() => ({ stopped: [...document.querySelectorAll('#content-comparison details.rt-stopped summary')].map(e => e.textContent), code: [...document.querySelectorAll('#content-comparison details.rt-stopped code')].map(e => e.textContent),
                words: [...document.querySelectorAll('#content-comparison .rt-cmp-table tbody tr')].map(tr => tr.querySelectorAll('td')[4].textContent.trim()), why: [...document.querySelectorAll('#content-comparison .rt-cmp-table tbody tr')].map(tr => tr.querySelectorAll('td')[4].getAttribute('title') || ''),
                error: !!document.querySelector('#content-comparison .rt-error') })""")
check("the Trend tab of run 4 names the statement that stopped - cell 2, the error - with its code under it (the call of the adjusted difference); its result line is not computed, the reason on hover; no error block; the COMPARE row says nothing was compared",
      len(r4s["stopped"]) >= 1 and r4s["stopped"][0].startswith("cell 2 stopped: ZeroDivisionError") and "adj_diff" in r4s["code"][0] and "def adj_diff" not in r4s["code"][0] and r4s["words"] == ["· not computed"]
      and r4s["why"][0].startswith("cell 2 stopped: ZeroDivisionError") and not r4s["error"] and any("COMPARE" in r and "no result line to compare" in r for r in r4["rows"]), (r4s, r4["rows"][-2:]))
# what differs, said in sentences (step 4, 2026-10-11): the CHECK row says the rows against the original's; the Data tab lists it
check("the CHECK rows say the rows against the original's: run 3's file the same rows as the original, run 4's too, the column empty said beside it",
      any("CHECK" in r and "rows as the original" in r for r in r3["rows"]) and any("CHECK" in r and "rows as the original" in r and "empty in this data: soil" in r for r in r4["rows"]), (r3["rows"], r4["rows"]))
# the stored run, opened with the arrow: its CHECK row says what the live one said, and its Data tab lists what differed
page.click("#prevResponse")
wait_position(page, "4 of 5", 30000)
page.wait_for_timeout(400)
r3s = page.evaluate("() => { activateTab('dataframe'); return { rows: [...document.querySelectorAll('.sp-row.tool')].map(e => e.textContent), data: (document.getElementById('content-dataframe') || {}).textContent || '' }; }")
check("run 3 opened from its record: the CHECK row carries the recorded line (the rows as the original), and the Data tab lists it under Differs",
      "rows as the original" in [r for r in r3s["rows"] if "CHECK" in r][-1] and "Differs" in r3s["data"] and "rows as the original" in r3s["data"], (r3s["rows"][-4:], r3s["data"][:200]))
page.click("#nextResponse")
wait_position(page, "5 of 5", 30000)
page.wait_for_timeout(300)
# the Dataset cache's pick (step 4, 2026-10-11): a file routine's dialog offers the files the executor's cache holds - the
# uploads of this walk - and a run on one of them; the local edition has no executor cache, so the choice stays hidden
page.click("#routinesPill")
page.wait_for_selector("#routinesModal", state="visible", timeout=10000)
page.wait_for_function("() => (document.querySelector('#routinesModal .rt-right .title') || {}).textContent", timeout=15000)
page.click("#routinesModal [data-act='run']")
page.wait_for_selector("#routineRunModal .rt-row[data-row='data']", timeout=30000)
page.wait_for_timeout(1200)
pick = page.evaluate("""() => { const picks = [...document.querySelectorAll('#routineRunModal .rt-cachepick')]; const sel = document.querySelector('#routineRunModal select[data-load="cached"]');
                return { shown: picks.length === 2 && picks.every(e => e.style.display !== 'none'), options: sel ? [...sel.options].map(o => o.textContent) : [] }; }""")
if edition == "hosted":
    check("the file routine's dialog offers a file from the Dataset cache: the walk's uploads, newest first, with their rows and the day",
          pick["shown"] and len(pick["options"]) >= 3 and any("no_soil.csv" in o for o in pick["options"]) and any("field_trial.csv" in o and "720 rows" in o for o in pick["options"]), pick)
    # run 5 on field_trial.csv taken from the cache: no upload, the LOAD row says so, and it reproduces run 3's line
    page.evaluate("""() => { const sel = document.querySelector('#routineRunModal select[data-load="cached"]'); const opt = [...sel.options].find(o => o.textContent.includes('field_trial.csv'));
                    sel.value = opt.value; sel.dispatchEvent(new Event('change', { bubbles: true })); }""")
    page.wait_for_timeout(200)
    check("choosing a cached file checks its choice and turns Run on", page.evaluate("() => document.querySelector('#routineRunModal input[name=\"rt-data\"][value=\"cache\"]').checked && !document.querySelector('#routineRunModal [data-act=\"run\"]').disabled"))
    page.click("#routineRunModal input[name='rt-compare'][value='zero']")
    page.click("#routineRunModal [data-act='run']")
    wait_position(page, "6 of 6", 240000)
    page.wait_for_timeout(600)
    r5 = page.evaluate("""() => ({ rows: [...document.querySelectorAll('.sp-row.tool')].map(e => e.textContent), done: (document.querySelector('.sp-done') || {}).textContent || '',
                    pills: [...document.querySelectorAll('.primary-dataset-pill')].map(p => p.textContent) })""")
    check("run 5 from the Dataset cache: the LOAD row names the file and the cache, the CHECK row the rows as the original, one primary pill, and the run reproduces run 0",
          any("LOAD" in r and "field_trial.csv" in r and "from the Dataset cache" in r for r in r5["rows"]) and any("CHECK" in r and "rows as the original" in r for r in r5["rows"])
          and "Run 5 complete" in r5["done"] and "reproduced" in r5["done"] and "against run 0" in r5["done"] and len(r5["pills"]) == 1 and "field_trial.csv" in r5["pills"][0], (r5["rows"][-4:], r5["done"][:200], r5["pills"]))
else:
    check("the local edition has no executor cache: the file routine's dialog keeps the Dataset cache's choice hidden", not pick["shown"], pick)
    page.click("#routineRunModal [data-act='cancel']")
    page.wait_for_timeout(200)
page.evaluate("RoutinesUI.closeManager()")
run_files = sorted(os.path.basename(p) for p in glob.glob(os.path.join(os.path.dirname(rdirs[0]), "runs", "*"))) if rdirs else []
rj2 = json.load(open(rdirs[0])) if rdirs else {}
run4_folder = os.path.join(os.path.dirname(rdirs[0]), "runs", "v1_4")
run4 = json.load(open(os.path.join(run4_folder, "run.json"))) if "v1_4" in run_files else {}
run1 = json.load(open(os.path.join(os.path.dirname(rdirs[0]), "runs", "v1_1", "run.json"))) if "v1_1" in run_files else {}
_n_runs = 5 if edition == "hosted" else 4
run5 = json.load(open(os.path.join(os.path.dirname(rdirs[0]), "runs", "v1_5", "run.json"))) if "v1_5" in run_files else {}
check("on disk: runs/v1_0 (run zero) to the last run with run.json and stdout.txt; routine.json lists the runs with their status, data and comparison; the run that lost a statement keeps it - the cell, the code, the error - with the line it cost blank for that reason, the fit it ran under and its own folder on the executor's side; the cache-picked run's load says the file and the cache",
      run_files == ["v1_%d" % i for i in range(_n_runs + 1)] and os.path.exists(os.path.join(os.path.dirname(rdirs[0]), "runs", "v1_1", "stdout.txt"))
      and [x["number"] for x in rj2.get("runs", [])] == list(range(1, _n_runs + 1)) and [x["status"] for x in rj2["runs"]][:4] == ["reproduced", "ran", "reproduced", "ran"] and rj2["runs"][1]["inputs"] == {"regime": "C"}
      and (edition != "hosted" or (rj2["runs"][4]["status"] == "reproduced" and run5.get("data", {}).get("load") == {"source": "file", "name": "field_trial.csv", "cached": True} and run5.get("data", {}).get("name") == "field_trial.csv"))
      and run1.get("against") == 0 and run1.get("comparison", {}).get("compared") == 1 and run1.get("data", {}).get("name") == "field_trial.csv" and len(run1.get("results", [])) == 1
      and run1.get("stopped") == [] and run1.get("gaps") == [] and run4.get("error") == "" and [(s["cell"], s["error"].split(":")[0]) for s in run4.get("stopped", [])][:1] == [(2, "ZeroDivisionError")]
      and "adj_diff" in run4["stopped"][0]["code"] and run4["results"][0]["estimate"] is None and run4["results"][0]["why"].startswith("cell 2 stopped: ZeroDivisionError")
      and rj2["runs"][3]["results"][0]["why"].startswith("cell 2 stopped: ZeroDivisionError") and run4.get("fit", {}).get("missing") == ["soil"] and run4.get("run_dir", "").endswith("/v1_4") and run4.get("data", {}).get("load", {}).get("source") == "file",
      (run_files, [(x.get("number"), x.get("status"), x.get("inputs")) for x in rj2.get("runs", [])], run4.get("fit"), run4.get("run_dir")))
# a run deleted from the history (2026-11-08, docs/ROUTINES_DESIGN.md §21): run 4 - the one that lost its line - is a column of the Custom
# table like the others, its cell a dot that says why; Delete in its head asks, the line and the folder go, the Summary is read again
page.click("#routinesPill")
page.wait_for_selector("#routinesModal", state="visible", timeout=10000)
all_heads = [str(n) for n in range(0, _n_runs + 1)]                                             # run 0, then every run: each ran
page.wait_for_function("(want) => [...document.querySelectorAll('#routinesModal .rt-runs thead th[data-run]')].map(e => e.dataset.run).join(',') === want", arg=",".join(all_heads), timeout=15000)
before_del = page.evaluate("""() => ({ heads: [...document.querySelectorAll('#routinesModal .rt-runs thead th[data-run]')].map(e => e.dataset.run), failed: document.querySelectorAll('#routinesModal .rt-foot .rt-failed').length,
                acts: [...document.querySelectorAll('#routinesModal .rt-runs thead th[data-run="4"] .acts a')].map(a => a.textContent), cells: [...document.querySelectorAll('#routinesModal .rt-runs tbody tr:not(.in) td.num')].map(td => td.textContent),
                why: ([...document.querySelectorAll('#routinesModal .rt-runs tbody td.num')].filter(td => td.querySelector('.rt-mark.missing')).map(td => td.getAttribute('title'))[0] || '') })""")
page.once("dialog", lambda d: d.accept())
page.click("#routinesModal .rt-runs thead th[data-run='4'] [data-act='delete-run']")
page.wait_for_function("() => !document.querySelector('#routinesModal .rt-runs thead th[data-run=\"4\"]') && document.querySelectorAll('#routinesModal .rt-runs thead th[data-run]').length > 0", timeout=15000)
after_del = page.evaluate("() => ({ heads: [...document.querySelectorAll('#routinesModal .rt-runs thead th[data-run]')].map(e => e.dataset.run), side: (document.querySelector('#routinesModal .rt-side .it span') || {}).textContent || '' })")
rj3 = json.load(open(rdirs[0]))
check("the run that lost its line is a column of the Custom table - a dot where its number would be, the reason on hover - and nothing is named under the table as failed; Delete in its head: the run asked about and gone - off the "
      "table, off routine.json, its folder off the disk - the other runs standing with their numbers, the rail's count down by one",
      before_del["heads"] == all_heads and before_del["failed"] == 0 and before_del["acts"] == ["Open", "Delete"] and before_del["cells"][4] == "·" and before_del["why"].startswith("cell 2 stopped: ZeroDivisionError")
      and after_del["heads"] == [h for h in all_heads if h != "4"] and [x["number"] for x in rj3.get("runs", [])] == [n for n in range(1, _n_runs + 1) if n != 4]
      and not os.path.isdir(run4_folder) and f"{_n_runs - 1} runs" in after_del["side"], (before_del, after_del, [x["number"] for x in rj3.get("runs", [])]))
page.evaluate("RoutinesUI.closeManager()")
# back to the thread for the rest of the walk
page.click("#workflowManagerPill")
page.wait_for_selector("#workflowManagerModal .workflow-card", timeout=15000)
page.click("#workflowManagerModal .workflow-card")
page.wait_for_function("() => /chain \\d of 4/.test(document.getElementById('chainPosition').textContent) && !document.getElementById('queryInput').disabled", timeout=15000)
page.wait_for_timeout(300)
