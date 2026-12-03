page.fill("#queryInput", q1)
page.evaluate("setMode('deep')")
page.click("#submitQuery")
t0 = time.time()
page.wait_for_selector(".sp-row.fail", timeout=120000)
# the row's colours as the browser has them (0401): the error's red and an output's colour are read off a row made for it, beside the failed one, and taken away again
failed_row = page.evaluate("""() => { const r = document.querySelector('#streamOutput .sp-row.fail'), c = e => getComputedStyle(e).color, probe = document.createElement('div');
    probe.className = 'sp-row'; probe.innerHTML = '<span class="out" style="color: var(--error-color)"></span><span class="out"></span>'; r.parentNode.appendChild(probe);
    const red = c(probe.children[0]), plain = c(probe.children[1]); probe.remove();
    return { mark: c(r.firstElementChild) === red, label: c(r.querySelector('.in')) === red, border: getComputedStyle(r).borderLeftColor === red, says: c(r.querySelector('.out')) === plain, apart: red !== plain }; }""")
check("a failed cell shows as a failed row, rolled back - red on its mark alone (0401): its border, its cross and its label in the error's colour, what the error says in the colour of "
      "any row's output", failed_row == {"mark": True, "label": True, "border": True, "says": True, "apart": True}, failed_row)
wait_run_end(page, 1)
elapsed = time.time() - t0
done = page.inner_text(".sp-done")
check("the closing card reports the replay reproduced the cited numbers", "Replay reproduced" in done, done)
check("the closing card counts 3 cells with 1 failed", "3 cells (1 failed)" in done.replace("\n", " "), done)
turns = page.evaluate("() => document.querySelectorAll('.sp-turn').length")
check("one card per model call (6 analyst turns, the figures step, the steps in plain words; no review outside Adaptive, and no rewrite: it is written when asked for)", turns == 8, turns)
# the figures step (2026-10-11): the figure cell of turn 5 was not run - a skipped row; after the report one quiet
# 'Figures' card, then its cell row as cell 3 with the two figures; the Answer tab's Figures section cites them
fig = page.evaluate("""() => { const rows = [...document.querySelectorAll('.sp-row')];
                const skipped = rows.filter(r => r.classList.contains('skipped')).map(r => r.textContent);
                const cards = [...document.querySelectorAll('.sp-turn')].map(t => [(t.querySelector('.n') || {}).textContent || '', (t.querySelector('summary .kind') || {}).textContent || '', (t.querySelector('summary .peek') || {}).textContent || '']);
                const figCard = cards.find(c => c[0] === 'Figures');
                const order = rows.map(r => r.classList.contains('skipped') ? 'skipped' : (r.classList.contains('fail') ? 'fail' : (r.classList.contains('tool') ? 'tool' : 'cell')));
                const last = rows.filter(r => !r.classList.contains('tool')).pop();
                return { skipped, figCard, order, last: last ? last.textContent : '', cellRows: rows.filter(r => /In.\\[\\d+\\]/.test(r.textContent)).map(r => r.textContent) }; }""")
check("the figure cell of turn 5 is a skipped row - In [–], 'not run', figures come after the report - and the analysis went on to its report",
      len(fig["skipped"]) == 1 and "not run" in fig["skipped"][0] and "figures are drawn after the report" in fig["skipped"][0], fig["skipped"])
check("the Figures card: quiet, kind 'figures', its line naming the two figures the cell draws; then the cell row In [3] with 2 fig",
      fig["figCard"] and fig["figCard"][1] == "figures" and fig["figCard"][2].startswith("figure cell: plot-level yield by regime")
      and "In\xa0[3]" in fig["last"].replace("In [", "In\xa0[") and "2 fig" in fig["last"], (fig["figCard"], fig["last"]))
check("the rows in order: cell 1, the failed cell, cell 2, the skipped figure cell, then the figures cell after the report - the search has no row: it stands on its card (0339)",
      fig["order"][:4] == ["cell", "fail", "cell", "skipped"] and fig["order"].count("cell") == 3 and len(fig["cellRows"]) == 3, fig["order"])
fig_seat = page.evaluate("() => { const c = [...document.querySelectorAll('.sp-turn')].find(t => ((t.querySelector('.n') || {}).textContent || '') === 'Figures'); const b = c && c.querySelector('.sp-prompt'); return b ? b.dataset.agent : null; }")
check("the Figures card ran on the Figures seat the template carries (2026-10-11)", fig_seat == "Figures", fig_seat)
# a dataset the analyst saved (DS.save in the estimate cell): one download pill under the REPLAY row, none in the closing card (2026-10-06)
ds_pills = page.evaluate("() => [...document.querySelectorAll('.sp-pill.ds')].map(e => e.textContent)")
check("the dataset the analyst saved shows as one download pill under the REPLAY row, and the closing card does not repeat it",
      len(ds_pills) == 1 and "plot_means.csv" in ds_pills[0] and page.evaluate("() => document.querySelectorAll('.sp-done .sp-pill.ds').length") == 0, ds_pills)
tabs = page.evaluate("() => [...document.querySelectorAll('#tabContainer .tab')].map(e => e.textContent)")
check("no Generated datasets tab in the right pane (2026-10-06): the files are the pane's pills", not any('enerated' in t for t in tabs), tabs)
if edition == "hosted":
    # the Dataset cache (through the executor): the file under Generated; its details with the buttons in view without scrolling
    page.click("#datasetManagerPill")
    page.wait_for_selector("#generatedDatasetList .dataset-item", timeout=15000)
    page.click("#generatedDatasetList .dataset-item")
    page.wait_for_selector("#datasetDetails .dataset-actions .dataset-download-btn", timeout=15000)
    geom = page.evaluate("""() => { const panel = document.querySelector('.dataset-details-panel'); const pr = panel.getBoundingClientRect();
                    const ar = document.querySelector('#datasetDetails .dataset-actions').getBoundingClientRect(); const cols = document.querySelector('#datasetDetails .dataset-columns');
                    return { name: document.querySelector('#generatedDatasetList .dataset-item').textContent, buttonsInView: ar.bottom <= pr.bottom + 1 && ar.top >= pr.top, panelScrolls: panel.scrollHeight > panel.clientHeight + 1,
                             columnsOwnScroll: cols ? getComputedStyle(cols).overflowY === 'auto' : null }; }""")
    check("Dataset cache: the saved file is listed under Generated, its Load/Download/Remove buttons are in view without scrolling, and the columns list is the part that scrolls",
          "plot_means.csv" in geom["name"] and geom["buttonsInView"] and not geom["panelScrolls"] and geom["columnsOwnScroll"] is True, geom)
    page.click("#datasetManagerModal .close")
# a search on its card (0339, the product owner's choice among mockups; a row with a pill for each page before): under the
# card's line, while it is shut, the query and the pages the answer cites by the numbers the report cites them by
search_card = """() => { const c = [...document.querySelectorAll('#streamOutput .sp-turn')].find(t => t.getAttribute('data-kind') === 'search');
                if (!c) return null; const f = c.querySelector(':scope > summary .sp-face'), d = c.querySelector(':scope > .sp-detail'), items = f ? [...f.querySelectorAll('.sp-src')] : [];
                const box = e => e.getBoundingClientRect();
                return { turn: c.getAttribute('data-turn'), open: c.open, query: f ? f.querySelector('.sq').textContent : null, face: f ? getComputedStyle(f).display : null,
                         pages: items.map(li => [li.querySelector('.cite.web').textContent, li.querySelector('.ttl').textContent, li.querySelector('.host').textContent,
                                                 li.querySelector('.ttl').getAttribute('href'), li.querySelector('.ttl').getAttribute('target'), li.querySelector('.cite.web').getAttribute('target')]),
                         width: f ? Math.round(box(f).width) : 0, sideBySide: items.length === 2 && box(items[1]).left > box(items[0]).right && Math.abs(box(items[1]).top - box(items[0]).top) < 2,
                         stacked: items.length === 2 && box(items[1]).top >= box(items[0]).bottom - 1 && Math.abs(box(items[1]).left - box(items[0]).left) < 2,
                         hostsWhole: items.every(li => li.querySelector('.host').getClientRects().length === 1),
                         detail: d ? [...d.children].map(e => e.className) : [], query2: d && d.querySelector('.sp-query') ? d.querySelector('.sp-query').textContent : null,
                         found: d ? [...d.querySelectorAll('.sp-found li')].map(li => [li.firstChild.textContent, [...li.querySelectorAll('.cite.web')].map(x => x.textContent).join()]) : [],
                         listed: d ? d.querySelectorAll('.sp-pages .sp-src').length : 0, detailShown: d ? getComputedStyle(d).display !== 'none' && d.getBoundingClientRect().height > 0 : false,
                         rows: [...document.querySelectorAll('#streamOutput .sp-row.tool')].filter(r => r.textContent.includes('SEARCH')).length,
                         pills: document.querySelectorAll('#streamOutput .sp-pill.src').length }; }"""
s_card = page.evaluate(search_card)
fao_page, journal_page = mod.SEARCH_PAGES[0], mod.SEARCH_PAGES[1]
page.set_viewport_size({"width": 2000, "height": 900})
page.wait_for_timeout(300)
s_wide = page.evaluate(search_card)
page.set_viewport_size({"width": 1440, "height": 900})
page.wait_for_timeout(300)
check("the search stands on its card, turn 2's (0339): under the card's line the query, and the two pages the answer cites - each its number, its title and its site on one "
      "line, the number and the title opening the page in another tab -, not the third page the search returned (0336); no search row, no pill. In this pane one under the "
      "other; in a wider one, side by side",
      s_card is not None and s_card["turn"] == "2" and not s_card["open"] and s_card["face"] == "flex" and s_card["query"] == mod.SEARCH_QUERY
      and s_card["pages"] == [["1", fao_page["title"], "fao.org", fao_page["url"], "_blank", "_blank"], ["2", journal_page["title"], "onlinelibrary.wiley.com", journal_page["url"], "_blank", "_blank"]]
      and s_card["hostsWhole"] and s_card["rows"] == 0 and s_card["pills"] == 0 and s_card["width"] < 600 and s_card["stacked"]
      and s_wide["width"] > 600 and s_wide["sideBySide"] and s_wide["hostsWhole"], (s_card, s_wide["width"], s_wide["sideBySide"]))
away = re.compile(r"^https?://(?!127\.0\.0\.1|localhost)")      # the page itself is not fetched: the walk reaches no other site
page.context.route(away, lambda route: route.abort())
with page.expect_popup() as went:
    page.click("#streamOutput .sp-turn[data-kind='search'] > summary .sp-face .sp-src .ttl >> nth=0")
went.value.close()
page.context.unroute(away)
s_after = page.evaluate(search_card)
page.click("#streamOutput .sp-turn[data-kind='search'] > summary .sp-face .sq")
s_open = page.evaluate(search_card)
check("a click on a page opens it in another tab and leaves the card shut; a click on the query opens the card: its face goes, and the card shows its note, then the "
      "query as a cell's card shows its code, the two claims each with its source's number, the two pages one under another",
      not s_after["open"] and s_open["open"] and s_open["face"] == "none" and s_open["detailShown"] and s_open["detail"] == ["sp-note", "sp-query", "sp-found", "sp-pages"]
      and s_open["query2"] == mod.SEARCH_QUERY and s_open["found"] == [[mod.SEARCH_CLAIMS[0] + ".", "1"], [mod.SEARCH_CLAIMS[1] + ".", "2"]] and s_open["listed"] == 2,
      (s_after["open"], s_open))
page.click("#streamOutput .sp-turn[data-kind='search'] > summary .n")
check("... and shut again, the face is back", page.evaluate(search_card)["face"] == "flex")
searched = [r for r in usage_rows(os.path.join(workdir, "webapp"), edition, USER) if r["agent"] == "Web Search"]
check("the search ran on the Web Search seat (0335): one call on the record - the template's model on OpenRouter, the tokens OpenRouter reported - with the fee of its two "
      "searches on Perplexity in its cost",
      len(searched) == 1 and searched[0]["model"] == "deepseek/deepseek-v4.1-flash-1017" and (searched[0]["prompt_tokens"], searched[0]["completion_tokens"]) == (5200, 140)
      and abs(float(searched[0]["search_fee"]) - 0.01) < 1e-9 and abs(float(searched[0]["cost"]) - round((5200 * 0.0003 + 140 * 0.0012) / 1000 + 0.01, 4)) < 1e-9, searched)
page.evaluate("activateTab('answer')")
page.wait_for_timeout(300)
answer = page.inner_text("#content-answer")
check("the Answer tab shows the report with the estimate the kernel printed",
      "t/ha" in answer and "cell 2" in answer.lower() or "cell 2" in answer, answer[:200])
fig_chips = page.evaluate("() => [...document.querySelectorAll('#content-answer .cite.fig')].map(e => e.textContent)")
check("the Answer tab ends with the Figures section - two captions, each citing the figures cell as a fig 3 chip",
      "Figures" in answer and "plot-level yield by regime within each soil type" in answer and "mean plot yield by regime" in answer and fig_chips == ["fig 3", "fig 3"]
      and answer.find("Figures") > answer.find("Next steps"), (fig_chips, answer[-300:]))
# the report's web sources (0337): cited by number turns after the search - its claims stayed in view -, each citation a
# chip that opens the page, and the pages listed under the report
web_of = """() => { const a = document.querySelector('#content-answer .content-body');
                return { chips: [...a.querySelectorAll('a.cite.web')].filter(c => !c.closest('.answer-sources')).map(c => [c.textContent, c.getAttribute('href'), c.getAttribute('target'), c.getAttribute('title')]),
                         heads: [...a.querySelectorAll('h2')].map(h => h.textContent),
                         listed: [...a.querySelectorAll('.answer-sources li')].map(li => [li.querySelector('.cite.web').textContent, li.querySelector('.src a').textContent, li.querySelector('.site').textContent,
                                                                                        li.querySelector('.src a').getAttribute('href'), li.querySelector('.src a').getAttribute('target')]),
                         quiet: [...a.querySelectorAll('.answer-sources .src a')].every(x => getComputedStyle(x).color === getComputedStyle(a).color && getComputedStyle(x).textDecorationLine === 'none'),
                         raw: a.textContent }; }"""
web = page.evaluate(web_of)
check("the report cites the search's two sources by their numbers, three turns after the search - its claims stayed in view (0337) -, and each citation is a chip that opens the page in "
      "another tab, its hover the page and its site; under the report, after the Figures, its Sources, drawn from the pages it cites as data (0340): each its number, its title as "
      "the page has it - brackets and a pair of $ as text -, a link to the page in the text's colour, and its site",
      [c[:3] for c in web["chips"]] == [["1", fao_page["url"], "_blank"], ["2", journal_page["url"], "_blank"]] and web["chips"][0][3] == fao_page["title"] + " \u2014 fao.org"
      and web["heads"][-2:] == ["Figures", "Sources"] and "[1]" not in web["raw"] and "[2]" not in web["raw"] and web["quiet"]
      and web["listed"] == [["1", fao_page["title"], "fao.org", fao_page["url"], "_blank"], ["2", journal_page["title"], "onlinelibrary.wiley.com", journal_page["url"], "_blank"]], web)
check("the analyst ended its report with a list of the sources of its own, as the first live report with web sources did: the Answer has one Sources list, the engine's - "
      "the analyst's lines, each a title and its address as text, are not in it (0338)",
      web["heads"].count("Sources") == 1 and web["raw"].count("Sources") == 1 and fao_page["url"] not in web["raw"] and journal_page["url"] not in web["raw"], web["raw"][-500:])
check("the report quotes a figure no cell printed, which the search tied to a source: the number check takes it as the source's - nothing in this report is called unverified",
      "41.7% too narrow" in web["raw"] and "CHECK:" not in web["raw"], web["raw"][-400:])
# the plain-language version keeps the figure citation, as a chip (2026-10-11)
page.wait_for_selector("#content-answer .simplified-summary-btn:not(.loading)", timeout=15000)
page.click("#content-answer .simplified-summary-btn")
page.wait_for_function("() => currentData.summaryViewMode === 'simplified'", timeout=60000)      # asked of the server, then shown (0366)
web_plain = page.evaluate(web_of)
check("Simplified: the plain-language version keeps the source it cites, as a chip that opens the page, and the report's Sources stand under it, once: the list the Rewriter "
      "ended its text with is not there (0338, 0340)",
      [c[:3] for c in web_plain["chips"]] == [["1", fao_page["url"], "_blank"]] and web_plain["heads"][-1] == "Sources" and web_plain["raw"].count("Sources") == 1
      and web_plain["listed"] == web["listed"], web_plain)
simp = page.evaluate("() => ({ text: document.querySelector('#content-answer .content-body').textContent, chips: [...document.querySelectorAll('#content-answer .content-body .cite.fig')].map(e => e.textContent) })")
check("Simplified: the plain-language version cites the figure at the end of the sentence that says what it shows, and the citation is a fig 3 chip",
      "What was found" in simp["text"] and simp["chips"] == ["fig 3"] and "[fig 3]" not in simp["text"], simp)
page.click("#content-answer .simplified-summary-btn")
page.wait_for_timeout(300)
check("Simplified toggled back: the technical report with its chips", page.evaluate("() => document.querySelectorAll('#content-answer .content-body .cite.fig').length") == 2)
page.evaluate("activateTab('plot')")
page.wait_for_timeout(300)
imgs = page.evaluate("() => document.querySelectorAll('#content-plot img').length")
check("the Plots tab holds the figure the replay captured", imgs >= 1, imgs)
nums = page.evaluate("() => (document.querySelector('.sp-done .head .nums') || {}).textContent || ''")
check("the replay captured both figures: the matplotlib PNG and the plotly JSON (the closing card counts 2 plots among the run's numbers)", " · 2 plots · " in nums, nums)
