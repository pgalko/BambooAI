

def drag_row(page, plot, onto, lower):
    """A plot's row of the outline dragged with the mouse, by its grip, onto another row: over its upper half, or - `lower` - its lower (0394). Both rows are brought
    into sight first: a list that is scrolled under a pressed mouse gives the browser another row to drag."""
    row = lambda p: f"#synthesisModal .sy-outline .sy-pt[data-id='{p}']"      # noqa: E731
    page.evaluate("(rows) => rows.forEach(r => document.querySelector(r).scrollIntoView({ block: 'nearest' }))", [row(onto), row(plot)])
    box = page.locator(row(onto)).bounding_box()
    page.drag_and_drop(row(plot) + " .grip", row(onto), target_position={"x": box["width"] / 2, "y": box["height"] - 6 if lower else 6})


def synthesis_on_screen(page):
    """The synthesis dialog as the person sees it (0373): the step on screen and what the head says; in Pick the lines and the chains - each its number, its question, its mark and why -, the
    tallies; in the outline the title and the sections - each its name and the chains it uses -, its parts in order - a section, or the heading of a part every synthesis has (0393) -, the
    kinds of thing that can be dragged there and its plots - a row each: where it stands, which plot, and what the document will call it (0394) -, the
    plots its appendix holds, the side, and the box for the person's instructions - what it holds, and whether it is held (0386) -; the document's title, what it says of itself, its
    headings, its contents (0393), the chains it cites, its figures - each its caption and whether its picture has loaded (0374) -, the rows of its numbers' table; what is being done,
    or what went wrong. None while it is shut."""
    return page.evaluate("""() => { const m = document.getElementById('synthesisModal'); if (!m || getComputedStyle(m).display === 'none') return null;
        const t = e => (e ? e.textContent.replace(/\\s+/g, ' ').trim() : ''), all = s => [...m.querySelectorAll(s)];
        return { step: m.querySelector('.sy-dlg').dataset.step, sub: t(m.querySelector('.sy-head .sub')), lines: all('.sy-bh b').map(t),
                 rows: all('.sy-chain').map(c => [t(c.querySelector('.no')), t(c.querySelector('.q')), t(c.querySelector('.sy-seg .on')), t(c.querySelector('.why'))]),
                 tally: all('.sy-tally span').map(s => t(s.querySelector('b')) + ' ' + t(s.lastChild)), title: (m.querySelector('.sy-title') || {}).value || '', side: t(m.querySelector('.sy-side')),
                 instructions: (b => (b ? [b.value, b.disabled] : null))(m.querySelector('#sy-instructions')),
                 sections: all('.sy-sec:not(.fixed)').map(s => [t(s.querySelector('[data-edit="heading"]')), [...s.querySelectorAll('.items > [data-drag]')].map(i => i.dataset.drag)]),
                 appendix: all('.sy-sec.fixed [data-drop="app"] [data-drag="pt"]').map(c => c.dataset.id),
                 parts: all('.sy-outline .sy-sec').map(s => (s.classList.contains('fixed') ? t(s.querySelector('.h')) : 'a section')),
                 kinds: [...new Set(all('.sy-outline [data-drag]').map(i => i.dataset.drag))].sort(),
                 plots: all('.sy-outline .sy-pt').map(r => [(d => (d ? d.dataset.drop : 'left'))(r.closest('[data-drop]')), r.dataset.id, t(r.querySelector('.t b'))]),      // 'left': in the tray of the plots left out (0399)
                 doc: m.querySelector('.sy-doc') ? { h1: t(m.querySelector('.sy-doc h1')), by: t(m.querySelector('.sy-doc .sy-by')), h2: all('.sy-doc h2').map(t), cites: all('.sy-doc .sy-cite').map(c => c.dataset.n),
                                                     toc: all('.sy-toc a').map(t), above: (n => (n ? n.getBoundingClientRect().top : null))(m.querySelector('.sy-doc .sy-numbers')),
                                                     under: (ns => (ns.length ? ns[ns.length - 1].getBoundingClientRect().bottom : null))(m.querySelectorAll('.sy-doc [data-part="limitations"]')),
                                                     figures: all('.sy-doc figure').map(f => [t(f.querySelector('figcaption')), (i => !!(i && i.complete && i.naturalWidth > 0))(f.querySelector('.pl img'))]),
                                                     numbers: all('.sy-doc .sy-numbers tr').length - 1, ways: all('.sy-docbar .ui-btn').map(t) } : null,
                 working: t(m.querySelector('.sy-working')), error: t(m.querySelector('.sy-error')), steps: !!m.querySelector('.sy-steps') }; }""")


def walk_synthesis(page, mod, wa, edition, user):
    """The synthesis of the thread on screen, its four chains ended (0373, docs/SYNTHESIS_DESIGN.md). Until one is written the Workflow map has a bar at its top whose button, Create
    Synthesis, opens Pick with the marks a call suggested (0375); Next makes the outline, which has a box over Write for the person's instructions for the document (0386): typed into,
    Outline again makes the outline under them, and the writing reads them; a section renamed, Write writes it a section at a time and the document is shown - and nothing is
    saved by it (0382): Save, in the document's bar, saves the thread whole with it, and the bar, the map's box and the top bar's pill read Saved from then. Back on the map the synthesis is
    a box over the chains, centred, and the pointer on it lights the chains it is written from; a chain cited is a click away. In Saved
    workflows the thread's card has a Synthesis button that opens it on its workflow, in the same dialog (0385) - where, past Change, the box holds the instructions it was written under.
    Every call is the Synthesis seat's, under one chain of its own; the writing is the one query. Then a
    chain's box clicked makes the drawer's other maps that chain's, and Go to chain brings it on screen (0375). The document is asked about (0387): words selected in it get the page's
    bar, Ask opens a line under the paragraph, and the answer is a note there, kept with the synthesis. Its texts are changed by hand (0389): the bar's Edit opens the paragraph where
    it stands, as plain text, and Save keeps it with the synthesis - no call, no query. A selection made by hand seldom ends where it was meant to (0391): a paragraph selected from its
    end to the line above is still the paragraph's to change, and words selected twice are selected twice. Returns the thread; the map is left open on the chain that was on screen."""
    tid, on = page.evaluate("() => [String(currentData.thread_id), String(currentData.chain_id)]")
    rows0, month0 = len(usage_rows(wa, edition, user)), month_queries(page)
    open_maps(page, "workflow")
    page.wait_for_selector("#workflowMapModal .wf-bar", timeout=15000)
    m0 = conversation_map(page)
    bar_at = page.evaluate("""() => { const f = document.getElementById('workflowMapContainer'), b = f.querySelector('.wf-bar').getBoundingClientRect(), r = f.getBoundingClientRect();
        const top = Math.min(...[...f.querySelectorAll('.wf-node')].map(n => n.getBoundingClientRect().top));
        return { of_drawing: !!f.querySelector('.wf-graph .wf-bar'), above: b.bottom <= top, centred: Math.abs((b.left + b.right) / 2 - (r.left + f.clientLeft + f.clientWidth / 2)) <= 1,
                 button: getComputedStyle(f.querySelector('.wf-bar-go')).whiteSpace }; }""")
    size = page.viewport_size
    page.set_viewport_size({"width": size["width"], "height": 420})      # a short frame: the drawing is fitted to the room under the bar
    page.wait_for_timeout(500)
    fits = page.evaluate("""() => { const f = document.getElementById('workflowMapContainer'), g = f.querySelector('.wf-graph').getBoundingClientRect(), r = f.getBoundingClientRect();
        return [g.top >= f.querySelector('.wf-bar').getBoundingClientRect().bottom, g.bottom <= r.top + f.clientTop + f.clientHeight - 12]; }""")
    page.set_viewport_size(size)
    page.wait_for_timeout(500)
    check("the Workflow map, no synthesis yet (0375): a bar at its top says so - No synthesis yet: synthesise all chains into single document - with its button, Create Synthesis; it stands "
          "over the chains, centred in the frame and none of the drawing, and in a short frame the drawing is fitted to the room under it; no box stands for a synthesis. The map's foot and "
          "its two buttons are gone",
          m0["bar"] == ["No synthesis yet: synthesise all chains into single document", "Create Synthesis"] and m0["synthesis"] is None and len(m0["boxes"]) == 4
          and bar_at == {"of_drawing": False, "above": True, "centred": True, "button": "nowrap"} and fits == [True, True]
          and page.evaluate("() => !document.querySelector('.map-drawer-foot, #trajectoryButton')"), (m0["bar"], m0["synthesis"], bar_at, fits))
    page.click("#workflowMapModal .wf-bar-go")
    page.wait_for_function("() => { const m = document.getElementById('synthesisModal'); return m && m.querySelector('.sy-chain') && !m.querySelector('.sy-working'); }", timeout=60000)
    pick = synthesis_on_screen(page)
    ids = page.evaluate("() => responses.filter(r => r.chain_id != null).map(r => String(r.chain_id))")
    runs = [thread_run(wa, user, tid, c) for c in ids]
    marks = ["key"] + ["supporting" if r.get("status") == "answered" else "out" for r in runs[1:]]
    word = {"key": "Key", "supporting": "Supporting", "out": "Leave out"}
    check("Create Synthesis: the dialog opens on Pick, the marks suggested by one call - the first chain that answered with numbers key, the other chains that answered supporting, each with why -, the "
          "thread one line, the tallies saying what goes in",
          pick["step"] == "pick" and pick["lines"] == ["Main line"] and runs[0].get("status") == "answered"
          and pick["rows"] == [[f"chain {k + 1}", " ".join(r["question"].split()), word[m], "Suggested: " + mod.SYNTHESIS_WHY[m]] for k, (r, m) in enumerate(zip(runs, marks))]
          and pick["tally"][:3] == [f"{marks.count('key')} key chains", f"{marks.count('supporting')} supporting", f"{marks.count('out')} left out"], (pick, [r.get("status") for r in runs]))
    page.click("#synthesisModal [data-act='next']")
    page.wait_for_function("() => document.querySelector('#synthesisModal .sy-dlg').dataset.step === 'outline' && !document.querySelector('#synthesisModal .sy-working')", timeout=60000)
    outline = synthesis_on_screen(page)
    # the person's instructions for the document (0386): a box over Write. Two lines, typed; the stack's stand-in takes up the first, as asked
    wish = "Lead with the regime that yielded most.\nKeep the method short."
    box = page.evaluate("""() => { const f = document.querySelector('#synthesisModal .sy-side .sy-instructions'), b = f.querySelector('textarea'), w = document.querySelector('#synthesisModal [data-act="write"]');
        const name = f.querySelector('label'), note = name.querySelector('.ui-muted'), r = e => e.getBoundingClientRect();
        return { name: name.textContent.replace(/\\s+/g, ' ').trim(), note: [getComputedStyle(note).textTransform, getComputedStyle(name).textTransform], hint: b.placeholder, most: b.maxLength,
                 over: r(f).bottom <= r(w).top, wide: Math.abs(r(b).width - r(w).width) <= 1, tall: r(b).height >= 100 }; }""")
    page.fill("#synthesisModal #sy-instructions", wish)
    page.click("#synthesisModal [data-act='outline-again']")
    page.wait_for_function("() => document.querySelector('#synthesisModal .sy-dlg').dataset.step === 'outline' && !document.querySelector('#synthesisModal .sy-working') "
                           "&& /As asked/.test(SynthesisUI.state.outline.sections[0].purpose)", timeout=60000)
    replanned = [page.evaluate("() => SynthesisUI.state.outline.sections[0].purpose"), synthesis_on_screen(page)["instructions"]]
    check("the Outline has a box over Write for the person's instructions for the document (0386): Custom instructions, with the note - in plain case - that it is optional, as wide as the "
          "button under it and some lines tall, empty at first and saying what it is for, a thousand characters at most. Typed into, Outline again makes the outline under them - the section's purpose ends on "
          "their first line, as asked - and the box holds them still, both lines",
          outline["instructions"] == ["", False] and box == {"name": "Custom instructions — optional", "note": ["none", "uppercase"], "hint": "What to lead with, what to stress or play down, what to give in detail.",
                                                      "most": 1000, "over": True, "wide": True, "tall": True}
          and replanned == ["The finding of chain 1, and how sure it is. As asked: Lead with the regime that yielded most.", [wish, False]], (outline["instructions"], box, replanned))
    page.click("#synthesisModal .sy-sec[data-sec='0'] [data-edit='heading']")
    page.keyboard.press("Control+A")
    page.keyboard.type("What the trial found")
    page.keyboard.press("Enter")
    renamed = page.evaluate("() => SynthesisUI.state.outline.sections[0].heading")
    # a card holds its chains and its plots, and no number (0394); a row is dragged with the mouse to where it is to stand
    cards = synthesis_on_screen(page)
    was = cards["appendix"]
    # the key chain's plots (0399): the stand-in's outline names the first alone, and the engine puts the others in the section after it
    of_key = page.evaluate("() => SynthesisUI.state.chains.find(c => SynthesisUI.state.picks.chains[c.id] === 'key').plots.map(p => p.id)")
    drag_row(page, was[0], was[-1], lower=True)
    page.wait_for_function("() => (SynthesisUI.state.outline.appendix || []).length > 0", timeout=15000)      # the row was let go: the appendix has an order of the person's
    moved = synthesis_on_screen(page)
    check("... a section's card holds its chains and its plots, and no number (0394): what can be dragged in the outline is a section, a chain or a plot. The plots are rows, each named as "
          "the document will name it - the section's Figure 1 on: every plot of its key chain, in the chain's order (0399: a chain's plots go where the chain goes) -, the appendix's "
          "A1 on: the plots of the supporting chains. A row dragged with the mouse onto the lower half of the appendix's last row stands after it, and the rows are named again in the "
          "order they now stand",
          cards["kinds"] == ["ch", "pt", "sec"] and len(was) >= 2 and len(of_key) >= 2 and not set(was) & set(of_key)
          and cards["plots"][:len(of_key)] == [["0", p, f"Figure {k + 1}"] for k, p in enumerate(of_key)]
          and cards["plots"][len(of_key):] == [["app", p, f"A{k + 1}"] for k, p in enumerate(was)]
          and moved["appendix"] == was[1:] + was[:1] and moved["plots"][len(of_key):] == [["app", p, f"A{k + 1}"] for k, p in enumerate(was[1:] + was[:1])]
          and page.evaluate("() => SynthesisUI.state.outline.appendix") == was[1:] + was[:1], (cards["kinds"], cards["plots"], moved["plots"]))
    left = outline["appendix"][-1:]
    for p in left:                                         # a plot of the appendix left out by its ×: the synthesis goes on without it (0374)
        page.click(f"#synthesisModal [data-drop='app'] [data-act='drop-item'][data-id='{p}']")
    after = synthesis_on_screen(page)["appendix"]
    left_mark = page.evaluate("(p) => p ? SynthesisUI.state.picks.plots[p] : null", left[0] if left else None)
    check("... the outline's appendix lists the plots kept that stand in no section - the supporting ones; × on one leaves it out of the synthesis: it is gone from the appendix and marked "
          "Leave out (0374); the others keep the order they were given",
          len(outline["appendix"]) >= 2 and was == outline["appendix"] and after == [p for p in moved["appendix"] if p not in left] and left_mark == "out", (outline["appendix"], after, left_mark))
    # a plot left out stands in the tray under the appendix (0399) and is dragged back with the mouse - then left out again: the walk goes on without it
    tray = [p for p in synthesis_on_screen(page)["plots"] if p[0] == "left"]
    tray_says = page.evaluate("() => (e => [e.querySelector('.sy-lbl').textContent, !!e.querySelector('.sy-pt i'), e.querySelectorAll('.sy-pt .grip').length])(document.querySelector('#synthesisModal .sy-left'))")
    drag_row(page, left[0], after[-1], lower=True)
    page.wait_for_function("(p) => SynthesisUI.state.picks.plots[p] === 'supporting'", arg=left[0], timeout=15000)
    back = synthesis_on_screen(page)
    page.click(f"#synthesisModal [data-drop='app'] [data-act='drop-item'][data-id='{left[0]}']")
    again = synthesis_on_screen(page)
    check("... a plot left out stands in a tray under the appendix (0399), Left out: a row named by its chain, with its grip and no ×. Dragged with the mouse onto the appendix's last "
          "row it is back in the synthesis - supporting, after that row, and the tray is gone -; × leaves it out again",
          len(tray) == 1 and tray[0][1] == left[0] and bool(re.fullmatch(r"chain \d+", tray[0][2])) and tray_says == ["Left out", False, 1]
          and back["appendix"] == after + left and not [p for p in back["plots"] if p[0] == "left"]
          and again["appendix"] == after and [p[1] for p in again["plots"] if p[0] == "left"] == left
          and page.evaluate("(p) => SynthesisUI.state.picks.plots[p]", left[0]) == "out", (tray, tray_says, back["appendix"], again["appendix"]))
    check("Next: the outline the call proposed - its title, one section for the key chain with the supporting chains in it, its chips -; a section renamed in place, and kept; the side says "
          "what the writing takes" + (" - one query, on the hosted edition" if edition == "hosted" else " - and, on the self-hosted edition, no word of a query"),
          outline["title"] == mod.SYNTHESIS_TITLE and len(outline["sections"]) == 1 and outline["sections"][0][0] == "What chain 1 found"
          and outline["sections"][0][1].count("ch") == marks.count("key") + marks.count("supporting") and renamed == "What the trial found"
          and ("About a minute. Counts as one query." in outline["side"]) == (edition == "hosted") and "About a minute." in outline["side"], (outline, renamed))
    check("... the outline's parts stand in the document's order (0393): the opening, the section, the limitations, then the appendix - the table of the key numbers, and the supporting "
          "plots. Until then the table came second, right under the opening",
          outline["parts"] == ["Opening", "a section", "Limitations and open questions", "Appendix: key numbers", "Appendix: supporting plots"], outline["parts"])
    page.click("#synthesisModal [data-act='write']")
    page.wait_for_function("() => document.querySelector('#synthesisModal .sy-dlg').dataset.step === 'doc'", timeout=120000)
    page.wait_for_function("() => [...document.querySelectorAll('#synthesisModal .sy-doc figure')].every(f => { const i = f.querySelector('.pl img'); return i && i.complete && i.naturalWidth > 0; })", timeout=30000)
    doc = synthesis_on_screen(page)["doc"]
    page.wait_for_timeout(1500)                                # a save behind the writing, were there one, would have reached the server by now
    fav_dir = os.path.join(wa, "storage", user, "favourites", tid)
    saving = lambda: page.evaluate("""() => { const p = document.getElementById('saveButton'), m = document.querySelector('#workflowMapModal .wf-thread .wf-thread-mark'), t = document.getElementById('summaryPopup');
        return { marks: responses.filter(r => r.chain_id != null).map(r => r.bookmark_type || null), pill: [p.querySelector('.save-label').textContent, p.classList.contains('saved'), p.getAttribute('data-tip')],
                 box: m ? m.classList.contains('saved') : null, said: getComputedStyle(t).display !== 'none' ? t.textContent.trim() : '',
                 tall: [...document.querySelectorAll('#synthesisModal .sy-docbar .ui-btn')].map(e => Math.round(e.getBoundingClientRect().height)) }; }""")      # noqa: E731
    unsaved, stored = saving(), glob.glob(os.path.join(fav_dir, "*.json"))
    kept = json.load(open(os.path.join(wa, "storage", user, "syntheses", tid + ".json")))
    shown = json.load(open(os.path.join(wa, "storage", user, "syntheses", tid + ".figures.json")))
    new = usage_rows(wa, edition, user)[rows0:]
    check("Write: the document - its title, what it is made of, the opening citing its chains, the section as renamed with its figure drawn, the limitations, and the appendix: the key "
          "numbers' table - under the limitations on the page, where until 0393 it stood under the opening - and the supporting plots that went there, in the order the outline gave "
          "them (0394), which holds no numbers; the contents name the parts as they stand -, kept with the thread, and the plots it shows with it. The writing saves nothing (0382): "
          "no chain of the thread is in Saved workflows "
          "and the page marks none; the document's bar offers Save after Change and PDF, the map's box carries its bookmark empty, and the top bar's pill reads Save",
          doc["h1"] == mod.SYNTHESIS_TITLE and doc["by"].startswith(f"Synthesis of {4 - marks.count('out')} of the thread's 4 chains: 1 key, {marks.count('supporting')} supporting")
          and doc["h2"] == ["1. What the trial found", "Limitations and open questions", "Appendix: key numbers", "Appendix: supporting plots"] and doc["toc"] == ["Opening"] + doc["h2"]
          and doc["under"] is not None and doc["above"] is not None and doc["under"] <= doc["above"] and "1" in doc["cites"] and doc["numbers"] >= 1
          and doc["figures"] and all(f[1] for f in doc["figures"]) and doc["figures"][0][0].startswith("Figure 1.") and doc["ways"] == ["Change", "PDF", "Save"]
          and kept["document"]["title"] == mod.SYNTHESIS_TITLE and kept["document"]["sections"][0]["heading"] == "What the trial found" and set(shown) == set(kept["document"]["plots"])
          and kept["document"]["appendix"] == after and kept["outline"]["appendix"] == after and all("numbers" not in s for s in kept["outline"]["sections"])
          and not set(left) & set(kept["document"]["plots"])
          and not stored and unsaved["marks"] == [None] * 4 and unsaved["box"] is False and unsaved["pill"] == ["Save", False, "Save this chain"]
          and len(unsaved["tall"]) == 3 and len(set(unsaved["tall"])) == 1, (doc, sorted(shown), stored, unsaved))
    first = wish.splitlines()[0]
    check("... written under the person's instructions (0386): each call of the writing read them - the section ends on their first line, as asked, and the limitations hold it as a paragraph of theirs (0400: they are a passage, and no list) - "
          "and the record keeps them with the document, as typed",
          kept.get("instructions") == wish and kept["document"]["sections"][0]["text"].endswith(" As asked: " + first) and ("Written as asked: " + first) in kept["document"]["limitations"],
          (kept.get("instructions"), kept["document"]["sections"][0]["text"][-140:], kept["document"]["limitations"]))
    page.click("#synthesisModal [data-act='save']")
    page.wait_for_function("() => responses.filter(r => r.chain_id != null).every(r => r.bookmark_type)", timeout=90000)      # the page marks the chains when the server has them
    page.wait_for_function("() => !document.querySelector('#synthesisModal [data-act=\"save\"]')", timeout=10000)
    saved_, ways = saving(), synthesis_on_screen(page)["doc"]["ways"]
    favs = [json.load(open(f)) for f in glob.glob(os.path.join(fav_dir, "*.json"))]
    check("Save, in the document's bar (0382): the thread is saved whole with its synthesis - every chain stored alongside, the page marking them so - and the page says it; the bar reads "
          "Saved - as tall as the buttons beside it -, the map's box carries its bookmark filled, and the top bar's pill reads Saved on a chain kept with its thread",
          len(favs) == 4 and all(d.get("bookmark_type") == "trajectory" for d in favs) and saved_["marks"] == ["trajectory"] * 4 and ways == ["Change", "PDF", "Saved"]
          and saved_["box"] is True and saved_["pill"] == ["Saved", True, "Saved with its thread"] and "Saved the whole thread" in saved_["said"]
          and len(saved_["tall"]) == 3 and len(set(saved_["tall"])) == 1,
          (saved_, ways, [d.get("bookmark_type") for d in favs]))
    check("... every call of the synthesis - the marks, the outline and the outline made again, the section, the opening - on the Synthesis seat, under one chain of its own, which is no "
          "chain of the thread; the writing was the one query of the month's" + (" (the self-hosted edition counts none)" if edition != "hosted" else ""),
          [r["agent"] for r in new] == ["Synthesis"] * 5 and len({str(r["chain_id"]) for r in new}) == 1 and not thread_run(wa, user, tid, new[0]["chain_id"])
          and month_queries(page) == month0 + (1 if edition == "hosted" else 0), ([(r["agent"], r["chain_id"]) for r in new], month0))
    # the document asked about (0387): words selected with the mouse, the page's bar, Ask, the line under the paragraph, the answer a note; then words of the answer
    rows1, month1 = len(usage_rows(wa, edition, user)), month_queries(page)
    words = " ".join(page.evaluate("() => document.querySelector('#synthesisModal .sy-doc .sy-by').nextElementSibling.firstChild.textContent").split()[1:4])
    note_js = """() => { const d = document.querySelector('#synthesisModal .sy-doc'), n = d.querySelector('div.xp-note');
        return { under: n ? n.previousElementSibling.tagName : null, folds: n ? [...n.querySelectorAll('details')].map(x => [x.querySelector('summary').textContent, x.open, x.querySelector('.a').textContent.trim()]) : [],
                 marks: [...new Set([...d.querySelectorAll('.xp-mark')].map(m => m.dataset.k))].map(k => [...d.querySelectorAll('.xp-mark[data-k="' + k + '"]')].map(m => m.textContent).join('')) }; }"""
    def ask_here(root, phrase, question, answers, key="Enter"):
        select_words(page, root, phrase)
        up = page.evaluate("""() => { const b = document.querySelector('.selection-bar'), r = b.getBoundingClientRect();
            return { over: b.contains(document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2)), ask: !b.classList.contains('copies') }; }""")
        page.click(".selection-bar .ask")
        page.wait_for_selector("#synthesisModal .sy-doc .xp-ask input", timeout=5000)
        line = page.evaluate("""() => { const f = document.querySelector('#synthesisModal .sy-doc .xp-ask'), i = f.querySelector('input');
            return { focus: document.activeElement === i, after: f.previousElementSibling.tagName + (f.previousElementSibling.className ? '.' + f.previousElementSibling.className : ''), hint: i.placeholder,
                     box: document.getElementById('queryQuote').classList.contains('on'), bar: document.querySelector('.selection-bar').classList.contains('on') }; }""")
        page.keyboard.type(question)
        page.keyboard.press(key)
        if key == "Enter":
            page.wait_for_function("(n) => { const d = [...document.querySelectorAll('#synthesisModal .sy-doc .xp-note details')]; return d.length === n && !d.some(x => x.classList.contains('live')); }", arg=answers, timeout=90000)
        page.wait_for_timeout(200)
        return up, line
    up1, line1 = ask_here("#synthesisModal .sy-doc", words, "What is this about?", 1)
    asked1 = page.evaluate(note_js)
    up2, line2 = ask_here("#synthesisModal .sy-doc .xp-note .a", "They stand", "Never sent", 1, key="Escape")
    escaped = page.evaluate("() => [!!document.querySelector('#synthesisModal .xp-ask'), getComputedStyle(document.getElementById('synthesisModal')).display, document.querySelectorAll('#synthesisModal .sy-doc .xp-note details').length]")
    up3, line3 = ask_here("#synthesisModal .sy-doc .xp-note .a", "They stand", "Where exactly?", 2)
    asked2 = page.evaluate(note_js)
    asks, record2 = usage_rows(wa, edition, user)[rows1:], json.load(open(os.path.join(wa, "storage", user, "syntheses", tid + ".json")))
    said = lambda phrase, where, before: mod.EXPLAINED.format(passage=phrase, where=where, before=before)      # noqa: E731
    check("the document asked about (0387): words selected in it with the mouse get the page's bar - over the dialog, with Ask -; Ask opens a line under the paragraph - under its box: a text is drawn block by block (0389) -, the cursor in it, "
          "and nothing goes onto the query box. The question sent with Enter, its answer is a note under the paragraph, the passage marked: the call read the words selected and where "
          "they stand - in the synthesis. Words selected in the answer are asked about at that passage: the line stands under the note; Escape takes a question being typed away and "
          "leaves the dialog and the note; sent, the answer joins the note - the call read the first question, and that the passage is its",
          up1 == {"over": True, "ask": True} and line1 == {"focus": True, "after": "DIV.sy-block", "hint": "Ask about the words you selected", "box": False, "bar": False}
          and asked1 == {"under": "DIV", "folds": [["What is this about?", True, said(words, "in the synthesis", 0)]], "marks": [words]}
          and up2 == {"over": True, "ask": True} and line2["after"] == "DIV.xp-note" and escaped == [False, "flex", 1]
          and asked2 == {"under": "DIV", "folds": [["What is this about?", False, said(words, "in the synthesis", 0)], ["Where exactly?", True, said("They stand", "at the passage of [1] again", 1)]], "marks": [words]},
          (words, up1, line1, asked1, line2, escaped, asked2))
    check("... each question was one call beside the synthesis - the Explainer's, under a chain of its own that is neither the synthesis's nor a run of the thread - and a query of the "
          "month's (the self-hosted edition counts none); the synthesis keeps what was asked, at its passage",
          [r["agent"] for r in asks] == ["Explainer"] * 2 and len({str(r["chain_id"]) for r in asks}) == 2 and not {str(r["chain_id"]) for r in asks} & {str(r["chain_id"]) for r in new}
          and not any(thread_run(wa, user, tid, r["chain_id"]) for r in asks) and month_queries(page) == month1 + (2 if edition == "hosted" else 0)
          and [(x["tab"], x["passage"], x["at"], x["quote"], x["question"]) for x in record2.get("asked", [])] == [("synthesis", words, 0, words, "What is this about?"), ("synthesis", words, 0, "They stand", "Where exactly?")]
          and record2["asked"][1]["answer"] == said("They stand", "at the passage of [1] again", 1), ([(r["agent"], r["chain_id"]) for r in asks], month1, record2.get("asked")))
    # words selected under the open note while the note stands at the document's upper edge, partly out of sight (0388)
    edge = page.evaluate("""() => { const s = document.querySelector('#synthesisModal .sy-docwrap'), n = s.querySelector('.sy-doc div.xp-note'), at = e => e.getBoundingClientRect();
        s.scrollTop += at(n).top - at(s).top + 40;
        return [s.scrollTop, Math.round(at(n).top - at(s).top), at(n).bottom > at(s).top]; }""")
    page.wait_for_timeout(300)
    select_words(page, "#synthesisModal .sy-doc", "It found this", into_view=False)
    page.wait_for_timeout(500)
    under = page.evaluate("""() => { const b = document.querySelector('.selection-bar'), s = document.querySelector('#synthesisModal .sy-docwrap');
        return [b.classList.contains('on'), !b.classList.contains('copies'), String(getSelection()), s.scrollTop]; }""")
    check("words selected under the open note while the note stands at the document's upper edge, partly out of sight (0388): the bar comes and stays, with Ask, and the document does "
          "not move - until then the note was taken out of the layout while the words selected were read, the document moved under the selection, and the bar went as soon as it came",
          edge[0] > 0 and edge[1:] == [-40, True] and under == [True, True, "It found this", edge[0]], (edge, under))
    # a selection as a hand makes it (0391): the first paragraph of a section from its last letter upwards, the pointer let go beside the heading over it; then words of it selected twice
    para = "#synthesisModal .sy-doc [data-part='section'][data-sec='0'][data-block='0']"
    page.evaluate("s => document.querySelector(s).scrollIntoView({ block: 'center' })", para)
    page.wait_for_timeout(300)
    ends = page.evaluate("""(sel) => { const last = el => { const w = document.createTreeWalker(el, NodeFilter.SHOW_TEXT), all = []; let n; while ((n = w.nextNode())) if (n.data.trim()) all.push(n);
            const z = all[all.length - 1], k = z.data.trimEnd().length, r = document.createRange(); r.setStart(z, k - 1); r.setEnd(z, k); const b = r.getBoundingClientRect(); return [b.right, b.top + b.height / 2]; };
        const block = document.querySelector(sel), says = e => e.textContent.replace(/\\s+/g, ' ').trim();
        return { last: last(block), heading: last(block.previousElementSibling), over: block.previousElementSibling.dataset.part, says: says(block) }; }""", para)
    page.mouse.move(ends["last"][0] - 1, ends["last"][1])
    page.mouse.down()
    page.mouse.move(ends["heading"][0] + 100, ends["heading"][1], steps=6)
    page.mouse.up()
    page.wait_for_timeout(500)
    upward = page.evaluate("""() => { const b = document.querySelector('.selection-bar'), r = getSelection().getRangeAt(0), at = SynthesisUI.edits.part(r), from = r.startContainer.parentElement.closest('[data-part]');
        return { bar: b.classList.contains('on') && b.classList.contains('edits'), begins: from && from.dataset.part, opens: at && [at.part, at.sec, at.block], words: at && at.quote }; }""")
    twice, some = [], " ".join(ends["says"].split()[:3])
    for _ in range(2):                                    # the second press lands on what the first selected
        select_words(page, para, some, into_view=False)
        page.wait_for_timeout(500)
        twice.append(page.evaluate("() => [document.querySelector('.selection-bar').classList.contains('on'), String(getSelection())]"))
    check("a selection as a hand makes it, in the synthesis's document (0391): a paragraph selected from its last letter upwards, the pointer let go beside the heading over it, begins "
          "at the heading's end - Edit is on the bar, and the text it would open is the paragraph, not the heading: the text that holds most of the selection. The same words selected "
          "a second time, the press on what is selected, are selected again with the bar - until then the browser dragged them, and nothing was selected",
          ends["over"] == "heading" and upward == {"bar": True, "begins": "heading", "opens": ["section", 0, 0], "words": ends["says"]} and twice == [[True, some]] * 2, (ends, upward, twice))
    # the document's texts changed by hand (0389): words selected with the mouse, the bar's Edit, the paragraph as plain text where it stood, typed into, Save
    rows2, month2 = len(usage_rows(wa, edition, user)), month_queries(page)
    block = "#synthesisModal .sy-doc [data-part='section'][data-block='1']"
    was = record2["document"]["sections"][0]["text"].split("\n\n")
    page.click("#synthesisModal .sy-doc .sy-by")          # a click elsewhere: the words selected before are let go - a press on selected words would drag them
    select_words(page, block, "It found this")
    up4 = page.evaluate("""() => { const b = document.querySelector('.selection-bar'), e = b.querySelector('.edit'), r = e.getBoundingClientRect();
        return { edit: getComputedStyle(e).display !== 'none' && e.textContent, lines: [...b.querySelectorAll('.sep')].filter(s => getComputedStyle(s).display !== 'none').length,
                 over: e.contains(document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2)) }; }""")
    page.click(".selection-bar .edit")
    page.wait_for_selector("#synthesisModal .sy-doc .xp-edit textarea", timeout=5000)
    box = page.evaluate("""() => { const f = document.querySelector('#synthesisModal .sy-doc .xp-edit'), t = f.querySelector('textarea'), p = f.previousElementSibling, a = getComputedStyle(t), d = getComputedStyle(document.querySelector('#synthesisModal .sy-doc'));
        return { focus: document.activeElement === t, holds: t.value, selected: t.value.slice(t.selectionStart, t.selectionEnd), stood: [p.dataset.part, p.dataset.sec, p.dataset.block, getComputedStyle(p).display],
                 whole: t.scrollHeight <= t.clientHeight, wide: Math.round(t.getBoundingClientRect().width) === Math.round(f.getBoundingClientRect().width), letters: a.fontSize === d.fontSize && a.fontFamily === d.fontFamily,
                 ways: [...f.querySelectorAll('button')].map(b => b.textContent), hint: (f.querySelector('.hint') || {}).textContent || '', bar: document.querySelector('.selection-bar').classList.contains('on'),
                 marks: [...document.querySelectorAll('#synthesisModal .sy-doc .xp-mark')].map(m => m.textContent).join(''), notes: document.querySelectorAll('#synthesisModal .sy-doc .xp-note').length }; }""")
    page.keyboard.type("By hand it reads")                # typed over the words selected
    page.keyboard.press("Control+End")
    page.keyboard.type(" A lead of 7.77 was hoped for.")
    grown = page.evaluate("() => { const t = document.querySelector('#synthesisModal .sy-doc .xp-edit textarea'); return t.scrollHeight <= t.clientHeight; }")
    page.click("#synthesisModal .sy-doc .xp-edit button[type='submit']")
    page.wait_for_function("() => !document.querySelector('#synthesisModal .xp-edit') && / · edited /.test(document.querySelector('#synthesisModal .sy-doc .sy-by').textContent)", timeout=15000)
    now = was[1].replace("It found this", "By hand it reads") + " A lead of 7.77 was hoped for."
    edited = page.evaluate("""(sel) => { const d = document.querySelector('#synthesisModal .sy-doc'), t = e => e.textContent.replace(/\\s+/g, ' ').trim();
        return { reads: t(d.querySelector(sel)), marked: [...d.querySelectorAll('.sy-flag')].map(t), by: t(d.querySelector('.sy-by')), marks: [...d.querySelectorAll('.xp-mark')].map(m => m.textContent).join(''),
                 shown: getComputedStyle(d.querySelector(sel)).display }; }""", block)
    record3 = json.load(open(os.path.join(wa, "storage", user, "syntheses", tid + ".json")))
    plain = " ".join(re.sub(r"\[chain (\d+)\]", r"chain \1", now).split())
    check("the document's texts changed by hand (0389): words selected in a paragraph get the bar with Edit, after Ask and Copy; Edit opens the paragraph where it stands - the paragraph "
          "out of sight, its box in its place, as wide as the text and in its letters, as tall as its text: the text as it was written, a chain cited in brackets - which the box says stays "
          "a link -, Save and Cancel; the cursor is in it, the words selected selected there, and the bar gone. Typed over them and at its end, the box grows with its text; Save keeps "
          "it: the paragraph reads as typed, a number in it that is none of the numbers kept is marked, the line under the title says the document was edited, and the passage asked "
          "about elsewhere keeps its mark",
          up4 == {"edit": "Edit", "lines": 2, "over": True}
          and box == {"focus": True, "holds": was[1], "selected": "It found this", "stood": ["section", "0", "1", "none"], "whole": True, "wide": True, "letters": True, "ways": ["Save", "Cancel"],
                      "hint": "[chain 1] stays a link to chain 1", "bar": False, "marks": words, "notes": 0}
          and grown and edited["reads"] == plain and "7.77" in edited["marked"] and edited["by"].startswith(doc["by"] + " · edited ") and edited["marks"] == words and edited["shown"] == "block",
          (up4, box, grown, edited, plain))
    check("... kept with the synthesis: the section's text whole - the paragraph before it as it was -, the number marked under its section, the day of the edit; what was asked about the "
          "document stays. No call was made and it is no query of the month's",
          record3["document"]["sections"][0]["text"] == was[0] + "\n\n" + now and "7.77" in record3["document"]["flags"].get("0", [])
          and abs(record3["document"]["edited"] - time.time()) < 600 and {k: v for k, v in record3["document"].items() if k not in ("sections", "flags", "edited")}
          == {k: v for k, v in record2["document"].items() if k not in ("sections", "flags")} and record3["asked"] == record2["asked"]
          and len(usage_rows(wa, edition, user)) == rows2 and month_queries(page) == month2, (record3["document"]["sections"][0]["text"], record3["document"].get("flags"), month2))
    select_words(page, "#synthesisModal .sy-doc h1", mod.SYNTHESIS_TITLE.split(",")[0][5:])
    page.click(".selection-bar .edit")
    page.wait_for_selector("#synthesisModal .sy-doc .xp-edit.title textarea", timeout=5000)
    page.keyboard.type("Never kept")
    titled = page.evaluate("() => { const t = document.querySelector('#synthesisModal .xp-edit textarea'), h = getComputedStyle(document.querySelector('#synthesisModal .sy-doc h1')), a = getComputedStyle(t); return [t.value, a.fontSize === h.fontSize && a.fontWeight === h.fontWeight]; }")
    page.keyboard.press("Escape")
    page.wait_for_timeout(300)
    left = page.evaluate("() => [!!document.querySelector('#synthesisModal .xp-edit'), getComputedStyle(document.getElementById('synthesisModal')).display, document.querySelector('#synthesisModal .sy-doc h1').textContent]")
    record4 = json.load(open(os.path.join(wa, "storage", user, "syntheses", tid + ".json")))
    check("... the title opens the same way, in the title's letters; Escape takes the box away and leaves the dialog: the title stands as it was, and nothing was sent",
          titled == [mod.SYNTHESIS_TITLE.replace(mod.SYNTHESIS_TITLE.split(",")[0][5:], "Never kept"), True] and left == [False, "flex", mod.SYNTHESIS_TITLE] and record4 == record3, (titled, left))
    page.click("#synthesisModal .sy-doc .sy-fig .pl")
    page.wait_for_function("() => document.getElementById('plotFullscreenModal').classList.contains('visible')", timeout=10000)
    page.wait_for_timeout(300)
    big = page.evaluate("() => { const m = document.getElementById('plotFullscreenModal'); return [m.querySelector('#plotFullscreenTitle').textContent, "
                        "!!m.querySelector('#plotFullscreenPlotly svg, img.plot-fullscreen-image'), Number(getComputedStyle(m).zIndex) > Number(getComputedStyle(document.getElementById('synthesisModal')).zIndex)]; }")
    page.keyboard.press("Escape")
    page.wait_for_function("() => !document.getElementById('plotFullscreenModal').classList.contains('visible')", timeout=10000)
    still = page.evaluate("() => getComputedStyle(document.getElementById('synthesisModal')).display")
    check("a figure clicked opens the plot full size over the dialog - the page's own view of one, the plot drawn in it, named by its chain and its place -; Escape shuts that view and leaves "
          "the dialog open (0374)",
          big == ["chain 1 · plot 1", True, True] and still == "flex", (big, still))
    page.keyboard.press("Escape")
    page.wait_for_selector("#workflowMapModal .wf-thread", timeout=15000)
    placed = page.evaluate("""() => { const d = document.getElementById('workflowMapModal'), b = d.querySelector('.wf-thread').getBoundingClientRect(), n = [...d.querySelectorAll('.wf-node')].map(x => x.getBoundingClientRect());
        return { over: n.every(r => r.top >= b.bottom), centred: Math.abs((b.left + b.right) / 2 - (Math.min(...n.map(r => r.left)) + Math.max(...n.map(r => r.right))) / 2) <= 1 }; }""")
    page.hover("#workflowMapModal .wf-thread")
    lit = page.evaluate("""() => { const d = document.getElementById('workflowMapModal'), boxes = [...d.querySelectorAll('.wf-node')];
        return { key: boxes.filter(b => b.classList.contains('wf-node--key')).length, sup: boxes.filter(b => b.classList.contains('wf-node--sup')).length,
                 dim: boxes.filter(b => parseFloat(getComputedStyle(b).opacity) < 1).length }; }""")
    m2 = conversation_map(page)
    page.click("#workflowMapModal .wf-thread")            # picked: the panel holds it while the pointer goes to its button
    check("back on the map the synthesis is a box over the chains, centred on them, and the bar is gone (0375): the box says how many chains, and the day; the pointer on it lights the "
          "chains it is written from, the key one and the supporting ones apart, the others dimmed; its panel names them - and says it is saved (0382) -, and its button opens the document",
          m2["synthesis"][0] == "Synthesis" and m2["synthesis"][1].startswith(f"{4 - marks.count('out')} chains · ") and m2["bar"] is None and placed == {"over": True, "centred": True}
          and (lit["key"], lit["sup"], lit["dim"]) == (1, marks.count("supporting"), marks.count("out")) and (m2["foot_head"], m2["foot_go"]) == ("Synthesis", "Open")
          and ["Key", "chain 1"] in m2["rows"] and m2["foot_tags"][-1:] == ["saved"], (m2["synthesis"], m2["bar"], placed, lit, m2["foot_go"], m2["rows"], m2["foot_tags"]))
    page.click("#nodeTaskContent .wf-go")
    page.wait_for_selector("#synthesisModal .sy-doc .sy-cite", timeout=10000)
    page.click("#synthesisModal .sy-doc .sy-cite[data-n='1']")
    page.wait_for_function("(c) => String(currentData.chain_id) === c", arg=ids[0], timeout=20000)
    cited = page.evaluate("() => [getComputedStyle(document.getElementById('synthesisModal')).display, getComputedStyle(document.getElementById('workflowMapModal')).display, String(currentData.chain_id)]")
    page.evaluate("(c) => navigateToChainId(c)", on)
    page.wait_for_function("(c) => String(currentData.chain_id) === c", arg=on, timeout=20000)
    check("a chain cited in the document, clicked: the dialog and the drawer shut, and that chain is on screen", cited[:2] == ["none", "none"], cited)
    page.evaluate("WorkflowModal.open()")
    page.wait_for_selector(f"#workflowManagerModal .workflow-card[data-thread-id='{tid}'] .workflow-card-synthesis", timeout=20000)
    page.evaluate("() => { SynthesisUI.state.picks = null; SynthesisUI.state.chains = []; }")      # as a page that has only just been loaded holds them: no opening has set any
    page.click(f"#workflowManagerModal .workflow-card[data-thread-id='{tid}'] .workflow-card-synthesis")
    page.wait_for_function("() => { const m = document.getElementById('synthesisModal'); return m && getComputedStyle(m).display !== 'none' && m.querySelector('.sy-doc'); }", timeout=20000)
    from_card = synthesis_on_screen(page)
    library = page.evaluate("() => getComputedStyle(document.getElementById('workflowManagerModal')).display")
    card_marks = page.evaluate("""() => { const d = document.querySelector('#synthesisModal .sy-doc');
        return [[...d.querySelectorAll('.xp-mark')].map(m => m.textContent).join(''), d.querySelectorAll('.xp-note').length]; }""")
    card_edit = page.evaluate("(sel) => { const d = document.querySelector('#synthesisModal .sy-doc'); return [/ · edited /.test(d.querySelector('.sy-by').textContent), d.querySelector(sel).textContent.replace(/\\s+/g, ' ').trim()]; }", block)
    page.click('#synthesisModal [data-act="change"]')      # on a page that has only just loaded the thread: the first live case held the page for good here
    page.wait_for_function("() => document.querySelectorAll('#synthesisModal .sy-chain').length > 0 && !document.querySelector('#synthesisModal .sy-working')", timeout=20000)
    changed, held = synthesis_on_screen(page), page.evaluate("() => SynthesisUI.state.busy")
    calls_before = len(usage_rows(wa, edition, user))
    page.click("#synthesisModal [data-act='next']")      # on to the Outline: the one kept, no call
    page.wait_for_function("() => document.querySelector('#synthesisModal .sy-dlg').dataset.step === 'outline' && !document.querySelector('#synthesisModal .sy-working')", timeout=60000)
    again = [synthesis_on_screen(page)["instructions"], page.evaluate("() => SynthesisUI.state.outline.sections[0].heading"), len(usage_rows(wa, edition, user)) - calls_before]
    page.keyboard.press("Escape")
    page.evaluate("(c) => navigateToChainId(c)", on)
    page.wait_for_function("(c) => String(currentData.chain_id) === c", arg=on, timeout=20000)
    check("Saved workflows: the thread's card has a Synthesis button beside Routine; it brings the workflow on screen and opens the dialog on it - the one the map opens (0385: it was a "
          "reader of its own, with Open the workflow and PDF as its ways out): the library shuts, and the document stands with its steps and its bar - Change, PDF, Saved - and with the "
          "passage asked about marked, its note shut: what was asked comes with the record (0387) - and the paragraph as it was changed by hand, the document saying it was edited (0389). Change, on a "
          "page that has only just loaded the thread, goes to Pick with the marks as they are kept, and nothing is held; on to the Outline - the one kept, as the person left it, and no "
          "call made for it -, the box holds the instructions the synthesis was written under (0386)",
          from_card["step"] == "doc" and from_card["steps"] and from_card["doc"]["ways"] == ["Change", "PDF", "Saved"] and from_card["doc"]["h1"] == mod.SYNTHESIS_TITLE
          and from_card["sub"] == "this thread · 4 chains" and library == "none"
          and changed["step"] == "pick" and [r[2] for r in changed["rows"]] == [{"key": "Key", "supporting": "Supporting", "out": "Leave out"}[m] for m in marks] and held == ""
          and again == [[wish, False], "What the trial found", 0] and card_marks == [words, 0] and card_edit == [True, plain],
          (from_card, library, changed["step"], changed["rows"], held, again, card_marks, card_edit))
    # a chain's box clicked on the Workflow map (0375): one that answered, not on screen
    k = next(i + 1 for i, r in enumerate(runs) if r.get("status") == "answered" and ids[i] != on)
    open_maps(page, "workflow")
    page.click(f"#workflowMapModal .wf-node >> nth={k - 1}")
    page.wait_for_timeout(200)
    w_pick, still = conversation_map(page), page.evaluate("() => String(currentData.chain_id)")
    page.click("#mapLevels [data-level='analysis']")
    page.wait_for_timeout(200)
    a_pick = conversation_map(page)
    page.click("#mapLevels [data-level='workflow']")
    page.wait_for_timeout(200)
    w_back = conversation_map(page)
    page.click("#nodeTaskContent .wf-go")
    page.wait_for_function("() => getComputedStyle(document.getElementById('workflowMapModal')).display === 'none'", timeout=5000)
    gone = page.evaluate("() => [String(currentData.chain_id), BranchUI.place().i]")
    a_on = open_maps(page, "analysis")
    page.click("#workflowMapModal .workflow-close")
    page.evaluate("(c) => navigateToChainId(c)", on)
    page.wait_for_function("(c) => String(currentData.chain_id) === c", arg=on, timeout=20000)
    check("a chain's box clicked on the Workflow map (0375): it is picked, and the drawer's other two maps are of its chain - the switch names it, Analysis counting its turns -, the chain on "
          "screen staying on screen; the Analysis level shows that chain's turns, none of them on screen, so the last has its button; back on the Workflow map the box is still the picked "
          "one, and its button, Go to chain, brings the chain on screen and shuts the drawer. Opened again there, the drawer's Analysis map is the one it showed, the last turn now on screen",
          w_pick["open"] and (w_pick["foot_head"], w_pick["foot_go"]) == (f"Chain {k}", f"Go to chain {k}") and still == on
          and bool(re.fullmatch(rf"Workflow4\* / Chain {k} / Pathfinding\S* \| Analysis\d+", w_pick["switch"]))
          and a_pick["title"] == "Analysis" and a_pick["boxes"] and "on screen" not in a_pick["foot_tags"] and bool(re.fullmatch(r"Go to turn \d+", a_pick["foot_go"] or ""))
          and (w_back["switch"], w_back["foot_head"]) == (w_pick["switch"], f"Chain {k}") and gone == [ids[k - 1], k]
          and (a_on["boxes"], a_on["switch"]) == (a_pick["boxes"], a_pick["switch"]) and a_on["foot_tags"][:1] == ["on screen"],
          (k, w_pick["switch"], w_pick["foot_head"], still, a_pick["switch"], a_pick["foot_tags"], a_pick["foot_go"], w_back["switch"], gone, a_on["switch"], a_on["foot_tags"]))
    open_maps(page, "workflow")
    return tid
