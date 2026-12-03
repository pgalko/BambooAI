# a follow-up after the data changed (2026-10-12): another file loaded through the Data tab, then a question on chain 1 -
# the earlier chains' cells ran on data that is no longer loaded, so the follow-up starts in a fresh kernel, its ledger
# marks them as on other data, and its replay re-runs its own cell only
page.set_input_files("#primaryFile", no_soil)
page.wait_for_function("() => [...document.querySelectorAll('.primary-dataset-pill')].some(p => /no_soil\\.csv\\) loaded/.test(p.textContent))", timeout=60000)
for _ in range(4):
    if page.evaluate("() => document.getElementById('prevResponse').disabled"):
        break
    page.click("#prevResponse")
    page.wait_for_timeout(400)
check("chain navigation: on chain 1 of 4 with the other file loaded", "chain 1 of 4" in page.inner_text("#chainPosition"), page.inner_text("#chainPosition"))
page.fill("#queryInput", "How many rows does this file have?")
page.click("#submitQuery")
wait_text(page, "#chainPosition", "chain 5 of 5", 60000)
wait_run_end(page, 5)
p5 = prompt_of(1)
done5 = page.evaluate("() => { const d = document.querySelectorAll('.sp-done'); return d.length ? d[d.length - 1].textContent : ''; }")
check("a follow-up on chain 1 after no_soil.csv was loaded: its first prompt's ledger keeps chain 1 marked as on other data (field_trial.csv, its cells not in the kernel), lists no names, and CELLS SO FAR starts empty",
      "[run 1] Q: " + q1 in p5["user"] and "On other data (field_trial.csv" in p5["user"] and "not in the kernel (SHOW n re-opens one from the record)" in p5["user"]
      and "Names left in the kernel" not in p5["user"] and "CELLS SO FAR:\n(no cells yet)" in p5["user"], p5["user"][:700])
cell5 = page.evaluate("() => [...document.querySelectorAll('#streamOutput .sp-row[data-cell]')].map(e => Number(e.getAttribute('data-cell')))")
check("...the chain's one cell is numbered along the path (after chain 1's cells) and its replay re-runs that cell only, reproduced",
      "Replay reproduced" in done5 and "(1 cells," in done5 and len(cell5) == 1 and cell5[0] > 3, (done5[:160], cell5))
# the same file uploaded again (a new frame id, the same name, rows and columns): the same data - a follow-up on chain 1 is
# rehydrated from its cells as any follow-up, its ledger plain, its replay the whole path (2026-10-12: a favourite continued
# in a new session, the file uploaded again)
page.set_input_files("#primaryFile", st.dataset)
page.wait_for_function("() => [...document.querySelectorAll('.primary-dataset-pill')].some(p => /field_trial\\.csv\\) loaded/.test(p.textContent))", timeout=60000)
for _ in range(6):
    if page.evaluate("() => document.getElementById('prevResponse').disabled"):
        break
    page.click("#prevResponse")
    page.wait_for_timeout(400)
check("chain navigation: on chain 1 of 5 with the same file uploaded again", "chain 1 of 5" in page.inner_text("#chainPosition"), page.inner_text("#chainPosition"))
page.fill("#queryInput", "How many rows does this file have?")
page.click("#submitQuery")
wait_text(page, "#chainPosition", "chain 6 of 6", 60000)
wait_run_end(page, 6)
p6 = prompt_of(1)
done6 = page.evaluate("() => { const d = document.querySelectorAll('.sp-done'); return d.length ? d[d.length - 1].textContent : ''; }")
check("a follow-up on chain 1 with the same file uploaded again: its prompt's ledger is plain (no 'other data' mark, the names line present) and CELLS SO FAR lists chain 1's cells; the replay re-runs the whole path",
      "On other data" not in p6["user"] and "Names left in the kernel" in p6["user"] and "--- cell 1 ---" in p6["user"] and "CELLS SO FAR:\n(no cells yet)" not in p6["user"]
      and "Replay reproduced" in done6 and "(1 cells," not in done6, (p6["user"][:500], done6[:160]))
# a plot asked about (0363, walk_plots): chain 1's Plots tab holds a picture and a figure the library draws; the stack's
# harness model is flagged as reading pictures. Until 0363 a plot's chat button started an analysis with the picture
for _ in range(6):
    if page.evaluate("() => document.getElementById('prevResponse').disabled"):
        break
    page.click("#prevResponse")
    page.wait_for_timeout(400)
page.evaluate("activateTab('plot')")
page.wait_for_timeout(300)
plots_now = page.evaluate("() => [...document.querySelectorAll('#content-plot .plot-container[data-plot-id]')].map(c => ({ id: c.getAttribute('data-plot-id'), png: !!c.querySelector('.plot-image'), plotly: !!c.querySelector('.plotly-plot'), inner: c.querySelectorAll('.plot-container.plotly').length }))")
check("chain 1's Plots tab: plot 1 is the matplotlib PNG, plot 2 the Plotly figure (the executor returns the figures in order; the Plotly files numbered as shown) - in the library's "
      "own box, which carries the class of the page's plot cards",
      [p_["id"] for p_ in plots_now] == ["plot_1", "plot_2"] and plots_now[0]["png"] and plots_now[1]["plotly"] and [p_["inner"] for p_ in plots_now] == [0, 1], plots_now)
walk_plots(page, mod, os.path.join(workdir, "webapp"), edition, USER)
# with no plot on the box a question typed is an analysis of its own, as a change to a plot is asked for: no picture goes with it
page.fill("#queryInput", "What does the taller bar mean?")
page.click("#submitQuery")
wait_text(page, "#chainPosition", "chain 7 of 7", 60000)
wait_run_end(page, 7)
p7 = prompt_of(1)
ans7 = page.evaluate("() => { activateTab('answer'); return (document.getElementById('content-answer') || {}).textContent || ''; }")
check("a question typed after the plots were asked about - none of them on the box any more - is an analysis: a new chain with the question, and no picture with it",
      "QUESTION:\nWhat does the taller bar mean?" in p7["user"] and "THE FIGURE THE PERSON ASKS ABOUT" not in p7["user"] and "[a picture was attached" not in p7["user"]
      and "outside the scripted story" in ans7 and "figure attached" not in ans7, (p7["user"][:300], ans7[:300]))
# the reach report (2026-10-28): a chain whose first cell the executor refuses (the blacklist) and whose second
# fetches from the fake integrations service, which the question does not name - the pane's rows, the closing
# card, the Investigation tab, the code trace and the record
page.fill("#queryInput", mod.REACH_QUESTION)
page.click("#submitQuery")
wait_text(page, "#chainPosition", "chain 8 of 8", 60000)
wait_run_end(page, 8)
page.wait_for_timeout(500)
rows8 = page.evaluate("""() => { const rows = [...document.querySelectorAll('#streamOutput .sp-row')]; return {
                restricted: rows.filter(r => r.classList.contains('restricted')).map(r => ({ out: r.querySelector('.out').textContent, t: r.querySelector('.t').textContent, fail: r.classList.contains('fail'), glyph: r.firstElementChild.textContent })),
                reach: rows.filter(r => r.querySelector('.reach')).map(r => ({ cell: r.dataset.cell, text: r.querySelector('.reach').textContent, unasked: r.querySelector('.reach').classList.contains('unasked'), title: r.querySelector('.reach').getAttribute('title') })),
                failed: rows.filter(r => r.classList.contains('fail')).length }; }""")
check("the pane: the refused cell is its own row - ⊘, 'not run: restricted operation (subprocess)', 'not run' - not a failed row; the fetch cell carries its tag in the kernel's colour, the service's address and the bytes, 'not asked for' in the hover",
      len(rows8["restricted"]) == 1 and rows8["restricted"][0]["out"] == "not run: restricted operation (subprocess)" and rows8["restricted"][0]["t"] == "not run" and not rows8["restricted"][0]["fail"] and rows8["restricted"][0]["glyph"] == "⊘"
      and len(rows8["reach"]) == 1 and rows8["reach"][0]["unasked"] and rows8["reach"][0]["text"].startswith("↓") and "127.0.0.1:" in rows8["reach"][0]["text"] and rows8["reach"][0]["title"].endswith("not asked for")
      and rows8["failed"] == 0, rows8)
card8 = page.evaluate("""() => { const d = [...document.querySelectorAll('#streamOutput .sp-done')].pop(); const r = d.querySelector('.reaches'); return r ? { h: r.querySelector('.h').textContent, nums: d.querySelector('.head .nums').textContent,
                lines: [...r.querySelectorAll('.r')].map(x => ({ c: x.querySelector('.c').textContent, what: x.querySelector('.what').textContent, tag: x.querySelector('.tag').textContent, unasked: x.classList.contains('unasked') })),
                sandbox: (r.querySelector('.sandbox') || {}).textContent || '' } : null; }""")
check("the closing card: '1 reach outside the data (1 not asked for) · 1 cell not run', the fetch line with its cell and 'not asked for', the refused attempt, the count of cells saying 1 not run, and the sandbox line naming the box (no container: the stack's executor is a local process)",
      card8 and card8["h"] == "1 reach outside the data (1 not asked for) · 1 cell not run" and "(1 not run)" in card8["nums"] and len(card8["lines"]) == 2
      and card8["lines"][0]["c"].startswith("cell ") and card8["lines"][0]["what"].startswith("fetched ") and "127.0.0.1:" in card8["lines"][0]["what"] and card8["lines"][0]["tag"] == "not asked for" and card8["lines"][0]["unasked"]
      and card8["lines"][1]["c"].startswith("attempt after cell ") and card8["lines"][1]["what"] == "not run: restricted operation (subprocess)" and card8["lines"][1]["tag"] == "refused"
      and card8["sandbox"].startswith("Sandbox: ") and "no container seen" in card8["sandbox"] and "metadata address" in card8["sandbox"], card8)
nb8 = page.evaluate("() => { activateTab('plan'); const c = document.getElementById('content-plan'); return { restricted: c.querySelectorAll('.nb-cell--restricted').length, failed: c.querySelectorAll('.nb-cell--failed').length, notrun: (c.querySelector('.nb-out--restricted') || {}).textContent || '', reach: [...c.querySelectorAll('.nb-reach')].map(x => [x.className, x.textContent]) }; }")
check("the Investigation tab: the refused cell marked restricted with its 'Not run' line, no failed cell, the fetch cell's tag in its header",
      nb8["restricted"] == 1 and nb8["failed"] == 0 and nb8["notrun"].startswith("Not run") and "subprocess" in nb8["notrun"] and len(nb8["reach"]) == 1 and nb8["reach"][0][0] == "nb-reach unasked" and "127.0.0.1" in nb8["reach"][0][1], nb8)
page.click("#streamOutput .sp-done:last-of-type .sp-codemap")
page.wait_for_function("() => { const m = document.getElementById('codeMapModal'); return !!m && getComputedStyle(m).display !== 'none' && m.querySelectorAll('.cm-row').length > 0; }", timeout=20000)
map8 = page.evaluate("""() => { const m = document.getElementById('codeMapModal'); return {
                meta: (m.querySelector('.cm-facts') || m).textContent.includes('1 cell not run'),
                restricted: [...m.querySelectorAll('.cm-row.restricted')].map(r => r.querySelector('.cm-restricted-text').textContent),
                failedRows: m.querySelectorAll('.cm-row.failed').length,
                chip: [...m.querySelectorAll('.cm-reach-chip')].map(c => [c.className, c.textContent]),
                section: [...m.querySelectorAll('.cm-check.reach')].map(c => [c.className, c.textContent, c.getAttribute('data-act'), c.getAttribute('data-cell')]),
                heads: [...m.querySelectorAll('.cm-panel .cm-h')].map(h => h.textContent) }; }""")
check("the code trace: the meta line says 1 cell not run; the refused attempt is its own row (not a failed row); the fetch step carries the reach chip; the summary's section lists the reach (a button to its step) and the refused attempt before 'Worth checking'",
      map8["meta"] and len(map8["restricted"]) == 1 and map8["restricted"][0].startswith("Not run · restricted operation (subprocess)") and map8["failedRows"] == 0
      and len(map8["chip"]) == 1 and map8["chip"][0][0] == "cm-chip cm-reach-chip" and "127.0.0.1" in map8["chip"][0][1]
      and len(map8["section"]) == 2 and map8["section"][0][0] == "cm-check reach unasked" and "not asked for" in map8["section"][0][1] and map8["section"][0][2] == "pick-s" and map8["section"][0][3]
      and "refused" in map8["section"][1][1] and map8["heads"].index("Reaches outside the data") < map8["heads"].index("Worth checking"), map8)
page.evaluate("CodeMapUI.close()")
page.wait_for_timeout(300)
errs.extend(page.evaluate("window.__stackErrors || []"))
# what landed on disk, in the app's own layout under the stack's web app working directory
threads = glob.glob(os.path.join(wa, "storage", USER, "threads", "*.json"))
check("one notebook thread file stored under storage/<user>/threads", len(threads) == 1, threads)
nb = json.load(open(threads[0])) if threads else {"runs": {}}
runs = list(nb["runs"].values())
# the document chain's one cell (the grep) replays like any other
check("the thread holds eight runs, all answered; every chain with cells reproduced",
      len(runs) == 8 and all(r["status"] == "answered" for r in runs)
      and all((r["replay_status"] == "reproduced") == any(t_["kind"] == "cell" for t_ in r["turns"]) for r in runs),
      [(r["status"], r["replay_status"], sum(1 for t_ in r["turns"] if t_["kind"] == "cell")) for r in runs])
check("the second run's parent is the first", len(runs) >= 2 and runs[1]["parent"] == runs[0]["id"])
