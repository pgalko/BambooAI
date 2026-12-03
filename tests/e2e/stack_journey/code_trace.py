# the third way in (2026-10-24): a [cell n] chip in the report opens the code trace on that cell's number - the diagram
# with its recipe in the panel - and Escape closes it; the zoom controls sit at the diagram head's end
page.evaluate("activateTab('answer')")
page.wait_for_selector("#content-answer .cite.cell", timeout=5000)
cite_cell = page.evaluate("() => { const c = document.querySelector('#content-answer .cite.cell'); return c ? c.textContent : ''; }")
page.click("#content-answer .cite.cell")
page.wait_for_selector("#codeMapModal .cm-diag .cm-node.result, #codeMapModal .cm-pane.step", timeout=15000)
cm_cite = page.evaluate("() => ({ open: document.getElementById('codeMapModal').style.display === 'flex', diagram: !!document.querySelector('#codeMapModal .cm-diag'), kicker: (document.querySelector('#codeMapModal .cm-panel .cm-kicker span') || {}).textContent || '', zoom: (document.querySelector('#codeMapModal .cm-zoom-level') || {}).textContent || '' })")
check("a [cell n] chip in the report opens the map on that cell's number: the diagram, the recipe in the panel, the zoom at its fit",
      cm_cite["open"] and cm_cite["diagram"] and cm_cite["kicker"].startswith("How this number was made · " + cite_cell) and cm_cite["zoom"].endswith("%"), (cite_cell, cm_cite))
page.click("#codeMapModal .cm-zoom-btn[data-dir='out']")
page.wait_for_timeout(150)
cm_zoom = page.evaluate("() => { const d = document.querySelector('#codeMapModal .cm-diag'), f = document.querySelector('#codeMapModal .cm-diag-frame'); const z = parseFloat((d.style.transform.match(/scale\\(([\\d.]+)\\)/) || [])[1]); return { level: document.querySelector('#codeMapModal .cm-zoom-level').textContent, z, frameOk: Math.abs(parseFloat(f.style.width) - Math.round(parseFloat(d.style.width) * z)) <= 1 }; }")
check("zoom out: the drawing scaled a step down, the level saying so, the frame sized to the drawing", cm_zoom["z"] < 1 and cm_zoom["level"] == str(round(cm_zoom["z"] * 100)) + "%" and cm_zoom["frameOk"], cm_zoom)
page.click("#codeMapModal .cm-zoom-btn[data-dir='fit']")
page.keyboard.press("Escape")
page.wait_for_function("() => document.getElementById('codeMapModal').style.display === 'none'", timeout=5000)
# the fourth way in (2026-10-24): the trace's name on a cell in the Investigation tab (0329; an eye before) opens the map on the Steps view at that cell
page.evaluate("paneOpenTab('Investigation')")
page.wait_for_selector(".briefing-content .nb-cell-map", timeout=5000)
eye_cell = page.evaluate("() => document.querySelector('.briefing-content .nb-cell-map').dataset.cell")
ways_look = page.evaluate("""() => { const look = e => { const c = getComputedStyle(e); return [c.color, c.borderTopColor, c.borderTopStyle, c.backgroundColor]; };
                const cell = document.querySelector('.briefing-content .nb-cell-map'), card = document.querySelector('#streamOutput .sp-done .sp-codemap');
                return { says: cell.textContent, icons: cell.querySelectorAll('svg').length, cell: look(cell), card: look(card) }; }""")
page.click(".briefing-content .nb-cell-map")
page.wait_for_selector("#codeMapModal .cm-pane.step", timeout=15000)
cm_eye = page.evaluate("() => ({ open: document.getElementById('codeMapModal').style.display === 'flex', steps: !!document.querySelector('#codeMapModal .cm-steps'), cell: (document.querySelector('#codeMapModal .cm-pane.step .cm-big.cell') || {}).textContent || '' })")
check("a notebook cell's way into the code trace says its name, with no icon, in the green and the border of the closing card's button (0329; an eye before), and opens the map on "
      "the Steps view with that cell's row selected", cm_eye["open"] and cm_eye["steps"] and cm_eye["cell"].startswith("Cell " + eye_cell)
      and (ways_look["says"], ways_look["icons"]) == ("Code trace", 0) and ways_look["cell"] == ways_look["card"], (eye_cell, cm_eye, ways_look))
page.keyboard.press("Escape")
page.wait_for_function("() => document.getElementById('codeMapModal').style.display === 'none'", timeout=5000)

# the code trace (2026-10-20, M4): the closing card's button opens the modal on this chain, built at its end; a result's
# recipe; the diagram; the Workflow map's eye opens it too
check("the closing card carries the Code trace button with this chain's id", page.evaluate("() => { const b = document.querySelector('.sp-done .sp-codemap'); return b && b.dataset.chain === String(responses[currentResponseIndex].chain_id); }"))
page.click(".sp-done .sp-codemap")
page.wait_for_selector("#codeMapModal .cm-row.step", timeout=15000)
cm_head = page.evaluate("() => ({ chain: document.querySelector('#codeMapModal .cm-chain-no').textContent, built: document.querySelector('#codeMapModal .cm-facts').getAttribute('data-built'), facts: document.querySelector('#codeMapModal .cm-facts').textContent, line: document.querySelector('#codeMapModal .cm-head-line').textContent, rows: document.querySelectorAll('#codeMapModal .cm-row.step').length, failed: document.querySelectorAll('#codeMapModal .cm-row.failed').length, lanes: [...document.querySelectorAll('#codeMapModal .cm-lane .name')].map(e => e.textContent), results: document.querySelectorAll('#codeMapModal .cm-res.recorded').length, lanesHeight: document.querySelector('#codeMapModal .cm-lanes').getBoundingClientRect().height })")
check("the code trace opens on chain 1, built when the chain ended (said in its data, not in words): the facts, its cells and the rolled-back attempt as rows, the dataset's lane as tall as its name, a recorded result",
      cm_head["chain"] == "chain 1" and cm_head["built"] == "end" and "cells" in cm_head["facts"] and "built" not in cm_head["line"] and cm_head["rows"] >= 3 and cm_head["failed"] == 1 and cm_head["lanes"] == ["field_trial.csv"]
      and 70 < cm_head["lanesHeight"] < 160 and cm_head["results"] >= 1, cm_head)
# the steps in plain words (0367, analyst/plain.py): written by the run's last call - the scripted model says each step back from the prompt it was given, and
# puts a number no record holds into the first step's lines: the sentence that carries it is left out (0371)
cm_plain = page.evaluate("""() => { const m = document.getElementById('codeMapModal'), card = document.querySelector('#streamOutput .sp-turn[data-turn="plain"]'), text = e => (e ? e.textContent : null);
                return { heads: [...m.querySelectorAll('.cm-col-h')].map(text),
                         rows: [...m.querySelectorAll('.cm-row.step, .cm-row.failed')].map(r => ({ failed: r.classList.contains('failed'), figures: text(r.querySelector('.cm-cell-no')).startsWith('Fig'),
                             did: text(r.querySelector('.cm-did') || r.querySelector('.cm-purpose span')), own: !!r.querySelector('.cm-did.own'), showed: text(r.querySelector('.cm-showed')), chips: r.querySelectorAll('.cm-out .cm-res').length,
                             labels: [...r.querySelectorAll('.cm-lines .l')].map(text), recorded: !!r.querySelector('.cm-out .cm-showed, .cm-out .cm-did'),
                             wide: r.querySelector('.cm-what') ? Math.round(r.querySelector('.cm-what').getBoundingClientRect().width) : 0,
                             out: r.querySelector('.cm-out') ? Math.round(r.querySelector('.cm-out').getBoundingClientRect().width) : 0,
                             gutter: r.querySelector('.cm-lines') ? Math.round(r.querySelector('.cm-showed').getBoundingClientRect().left - r.querySelector('.cm-lines').getBoundingClientRect().left) : 0,
                             look: r.querySelector('.cm-did') ? [getComputedStyle(r.querySelector('.cm-did')).fontWeight, getComputedStyle(r.querySelector('.cm-did')).fontSize, getComputedStyle(r.querySelector('.cm-did')).color,
                                                               getComputedStyle(r.querySelector('.cm-showed')).fontSize, getComputedStyle(r.querySelector('.cm-showed')).color] : null })),
                         said: [...m.querySelectorAll('.cm-pane.summary .cm-p')].filter(p => p.textContent.startsWith('The lines under Did and Showed were written by a model')).length,
                         card: card ? { n: text(card.querySelector('.n')), kind: text(card.querySelector('.kind')), peek: text(card.querySelector('.peek')), meta: text(card.querySelector('.meta')), seat: card.querySelector('.sp-prompt').dataset.agent,
                                        open: card.hasAttribute('open'), before: ((card.previousElementSibling.querySelector('.in') || {}).textContent || '').slice(0, 6), then: card.nextElementSibling.getAttribute('data-turn') } : null }; }""")
hm, cm_rows = harness_models, cm_plain["rows"]
cm_cells, cm_failed, cm_figs = [r for r in cm_rows if not r["failed"] and not r["figures"]], [r for r in cm_rows if r["failed"]], [r for r in cm_rows if r["figures"]]
check("the code trace's steps in plain words: the two columns are headed for what they hold, and the summary says a model wrote the lines. A cell says what it did and what it showed "
      "in the wide column, each under its label, and the right column holds what it recorded; the rolled-back attempt, under its error, what it tried and that nothing of it was "
      "kept; the figures cell, what the figures show. The first cell's lines carried a number its record lacks: that sentence is left out of both, so the row says the analyst's own "
      "sentence under Did, and the rest of what it showed (0371)",
      cm_plain["heads"] == ["Step", "What the step did, and what it showed", "What it recorded"] and cm_plain["said"] == 1
      and not cm_cells[0]["did"].startswith(hm.PLAIN_DID) and cm_cells[0]["own"] and cm_cells[0]["labels"] == ["Did", "Showed"]
      and cm_cells[0]["showed"].startswith(hm.PLAIN_SHOWED) and "4,321" not in cm_cells[0]["showed"] and not any(r["own"] for r in cm_rows[1:])
      and len(cm_cells) >= 2 and all(r["did"].startswith(hm.PLAIN_DID) and r["showed"].startswith(hm.PLAIN_SHOWED) and r["labels"] == ["Did", "Showed"] for r in cm_cells[1:])
      and any(r["chips"] for r in cm_cells[1:]) and not any(r["recorded"] for r in cm_rows)
      and [(r["did"].startswith(hm.PLAIN_DID), r["showed"], r["labels"]) for r in cm_failed] == [(True, hm.PLAIN_FAILED, ["Did", "Showed"])]
      and [(r["did"], r["showed"].startswith(hm.PLAIN_DRAWN), r["chips"] >= 1) for r in cm_figs] == [(hm.PLAIN_DREW, True, True)], cm_plain)
check("... as the page lays them out (0368): the words have the width - their column is wider than the one of what was recorded, which keeps between 300 and 460 px - and the two "
      "labels stand in a gutter of their own, the lines beside it",
      all(r["wide"] > r["out"] and 300 <= r["out"] <= 460 and r["gutter"] == 78 for r in cm_cells[1:] + cm_figs), [(r["wide"], r["out"], r["gutter"]) for r in cm_rows])
check("... and what a step did reads first (0371): in bold and larger than what it showed, which is a shade softer - in every row of the kind, the rolled-back attempt's too",
      all(r["look"][0] == "600" and r["look"][1] == "14px" and r["look"][3] == "12.5px" and r["look"][2] != r["look"][4] for r in cm_rows)
      and len({tuple(r["look"]) for r in cm_rows}) == 1, [r["look"] for r in cm_rows])
check("... the call that wrote them has a card in the left pane - Steps, in plain words, how many steps have their lines, shut, on the Rewriter's seat - after the replay's row, "
      "the last of the run's own: the card of the plain version, asked for since, follows it",
      cm_plain["card"] and (cm_plain["card"]["n"], cm_plain["card"]["kind"], cm_plain["card"]["seat"], cm_plain["card"]["open"]) == ("Steps", "in plain words", "Rewriter", False)
      and cm_plain["card"]["peek"] == "%d of %d steps" % (len(cm_rows), len(cm_rows)) and "$" in cm_plain["card"]["meta"] and cm_plain["card"]["before"] == "REPLAY"
      and cm_plain["card"]["then"] == "rewrite", cm_plain["card"])
panel = lambda: page.evaluate("() => [...document.querySelectorAll('#codeMapModal .cm-pane.step .cm-h')].slice(0, 2).map(h => [h.textContent, h.parentElement.querySelectorAll('.cm-p').length])")      # noqa: E731
page.evaluate("() => [...document.querySelectorAll('#codeMapModal .cm-row.step')].find(r => r.querySelector('.cm-did:not(.own)')).querySelector('.cm-plain .cm-did').click()")
page.wait_for_selector("#codeMapModal .cm-pane.step", timeout=5000)
cm_step = panel()
page.click("#codeMapModal .cm-row.step .cm-did.own")
page.wait_for_function("() => document.querySelector('#codeMapModal .cm-row.step.marked .cm-did.own')", timeout=5000)
cm_own = panel()
check("... a click on a step opens its panel: the two lines under In plain words, and the analyst's own words under them; for the step whose Did is the analyst's own sentence, "
      "only what it showed stands under In plain words", cm_step == [["In plain words", 2], ["Why, in the analyst's words", 1]] and cm_own == [["In plain words", 1], ["Why, in the analyst's words", 1]],
      (cm_step, cm_own))
page.click("#codeMapModal .cm-pane.step .cm-kicker button.x")
page.click("#codeMapModal .cm-res.recorded")
page.wait_for_selector("#codeMapModal .cm-pane.result", timeout=5000)
cm_panel = page.evaluate("() => ({ kicker: document.querySelector('#codeMapModal .cm-kicker span').textContent, est: document.querySelector('#codeMapModal .cm-big').textContent, items: document.querySelectorAll('#codeMapModal .cm-item:not(.final)').length, sizes: [...document.querySelectorAll('#codeMapModal .cm-item .cm-names')].map(e => e.textContent), status: document.querySelector('#codeMapModal .cm-status').textContent })")
check("a result's recipe: the number, its boxes in order with the kernel's sizes, the status 'recorded'",
      cm_panel["kicker"].startswith("How this number was made · cell ") and cm_panel["est"].startswith("+0.") and cm_panel["items"] >= 2 and any("rows" in x or "values" in x or "a number" in x for x in cm_panel["sizes"]) and cm_panel["status"] == "recorded", cm_panel)
page.click("#codeMapModal .cm-switch button[data-view='diagram']")
page.wait_for_selector("#codeMapModal .cm-diag .cm-node.result", timeout=5000)
cm_diag = page.evaluate("() => ({ nodes: document.querySelectorAll('#codeMapModal .cm-node').length, edges: document.querySelectorAll('#codeMapModal .cm-edges path').length, top: Math.min(...[...document.querySelectorAll('#codeMapModal .cm-node.in')].map(n => parseInt(n.style.top, 10))), result: document.querySelector('#codeMapModal .cm-node.result .names').textContent })")
check("the recipe diagram: the input on the top row, boxes and edges laid out by dagre, the result at the bottom", cm_diag["nodes"] >= 3 and cm_diag["edges"] >= 2 and cm_diag["top"] == 0 and cm_diag["result"].startswith("RESULT · cell "), cm_diag)
page.click("#codeMapModal #cmDiagPick")
page.wait_for_selector("#codeMapModal .cm-pick.open .cm-pick-opt", timeout=5000)
cm_pick = page.evaluate("() => { const b = document.querySelector('#codeMapModal #cmDiagPick').getBoundingClientRect(), l = document.querySelector('#codeMapModal .cm-pick-list').getBoundingClientRect(); return { below: l.top >= b.bottom && l.left >= b.left - 1, visible: l.height > 10 && l.width >= b.width - 1, focused: document.activeElement && document.activeElement.classList.contains('cm-pick-opt'), on: document.querySelectorAll('#codeMapModal .cm-pick-opt[aria-selected=\"true\"]').length }; }")
check("the picker's list opens below its button, as wide, the chosen option focused", cm_pick["below"] and cm_pick["visible"] and cm_pick["focused"] and cm_pick["on"] == 1, cm_pick)
page.keyboard.press("Escape")
page.wait_for_timeout(150)
check("Escape closes the list and leaves the map open, the focus on the button", page.evaluate("() => !document.querySelector('#codeMapModal .cm-pick.open') && document.getElementById('codeMapModal').style.display === 'flex' && document.activeElement && document.activeElement.id === 'cmDiagPick'"))
page.click("#codeMapModal .cm-head button.x")
page.wait_for_function("() => document.getElementById('codeMapModal').style.display === 'none'", timeout=5000)
open_maps(page, "workflow")
page.wait_for_selector("#workflowMapModal .wf-node", timeout=5000)
page.hover("#workflowMapModal .wf-node")
box_way = page.evaluate("""() => ({ ways: document.querySelectorAll('#workflowMapModal .wf-node button, #workflowMapModal .wf-node-map').length,
                says: [...document.querySelectorAll('#workflowMapModal .wf-node')].map(n => n.textContent) })""")
page.click("#workflowMapModal .workflow-close")
page.wait_for_function("() => getComputedStyle(document.getElementById('workflowMapModal')).display === 'none'", timeout=5000)
check("a chain's box on the Workflow map has no way into the code trace (0330: it cluttered the boxes) - not under the pointer, not on the open box; the closing card's "
      "button, a report's [cell n] and a cell's name in the Investigation tab are the ways in",
      box_way["ways"] == 0 and box_way["says"] and not any("Code trace" in s for s in box_way["says"]), box_way)
# the lines behind a number (2026-10-24): Open in the notebook from a recipe lights the statements the number rests on
# in the Investigation tab, the RESULT's own line strong, placed inside the cell's code block
page.click(".sp-done .sp-codemap")
page.wait_for_selector("#codeMapModal .cm-res.recorded", timeout=15000)
page.click("#codeMapModal .cm-res.recorded")
page.wait_for_selector("#codeMapModal .cm-pane.result .cm-foot button[data-act='open-nb']", timeout=5000)
lit_cell = page.evaluate("() => document.querySelector('#codeMapModal .cm-pane.result .cm-foot button[data-act=\"open-nb\"]').dataset.cell")
page.click("#codeMapModal .cm-pane.result .cm-foot button[data-act='open-nb']")
page.wait_for_selector(".briefing-content .nb-hl.own", timeout=5000)
lit = page.evaluate("""() => { const own = document.querySelector('.briefing-content .nb-hl.own'); const cell = own.closest('.nb-cell'); const code = cell.querySelector('pre.nb-code code'); const cr = code.getBoundingClientRect(), orr = own.getBoundingClientRect();
                const text = code.textContent.split('\\n'); const cs = getComputedStyle(code); const lh = parseFloat(cs.lineHeight); const line = Math.round((orr.top - cr.top - parseFloat(cs.paddingTop)) / lh) + 1;
                return { idx: cell.querySelector('.nb-cell-idx').textContent.replace(/\\s/g, ''), bars: document.querySelectorAll('.briefing-content .nb-hl').length, own: document.querySelectorAll('.briefing-content .nb-hl.own').length,
                         inside: orr.top >= cr.top - 1 && orr.bottom <= cr.bottom + 1, ownLine: (text[line - 1] || '').trim().slice(0, 7), modal: document.getElementById('codeMapModal').style.display }; }""")
check("Open in the notebook from a recipe: the map closes, the number's cell is lit - its own RESULT line strong and on the RESULT call, the other bars on the statements it rests on, all inside the code block",
      lit["modal"] == "none" and lit["idx"] == "In[" + lit_cell + "]" and lit["own"] == 1 and lit["bars"] >= 2 and lit["inside"] and lit["ownLine"].startswith("RESULT"), (lit_cell, lit))
