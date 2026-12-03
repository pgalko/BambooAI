

def figures_on_screen(page):
    """The figures on the Brief tab as the coach sees them: the part's heading; each panel's number, title and tag - none where it has no draft -, whether it is marked as changed, has its
    cross and stands as a drawn draft - then, of its plot: the key it is kept under, whether a drawing stands in its place and under which title, whether it is marked as made up and what
    stands across it; the line of its grey window, where that shows; the line under it; whether it takes the whole row; and the conversation's rows about the figures."""
    return page.evaluate("""() => { const r = document.querySelector('#content-brief .ar-brief'), figs = [...r.querySelectorAll('.ar-fig')], row = r.querySelector('.ar-figs');
        const shown = x => !!x && getComputedStyle(x).display !== 'none', wide = x => Math.round(x.getBoundingClientRect().width);
        return { head: [...r.querySelectorAll('h3')].map(h => h.textContent).filter(h => /look/.test(h)),
                 figs: figs.map(f => { const plot = f.querySelector('.plot'), drawing = plot && plot.querySelector('svg');
                     return { n: f.querySelector('.n').textContent, title: f.querySelector('.t').textContent, tag: (f.querySelector('.tag') || {}).textContent || '',
                              changed: f.classList.contains('changed'), cross: !!f.querySelector('[data-ar="unfigure"]'), drawn: f.classList.contains('drawn'),
                              plot: plot ? { key: plot.dataset.key, live: !!drawing, head: drawing ? (drawing.querySelector('text') || {}).textContent || '' : '', made: plot.dataset.madeUp === '1',
                                             across: drawing ? [...drawing.querySelectorAll('text[transform]')].map(t => t.textContent) : [] } : null,
                              window: shown(f.querySelector('.ar-wait')) ? f.querySelector('.ar-wait').textContent : '', cap: (f.querySelector('.cap') || {}).textContent || '',
                              row: !!row && wide(f) === wide(row) }; }),
                 rows: [...document.querySelectorAll('#streamOutput .sp-stream > .sp-row.tool.read')].filter(x => x.children[1].textContent === 'FIGURES').map(x => [...x.children].slice(1).map(c => c.textContent)) }; }""")


def walk_draft(page, st, mod, wa, edition, user):
    """The figures and their draft (2026-11-18, docs/ARCHITECT_DESIGN.md §2.19, §2.20), on data. Asked to show the figures, the Pathfinder describes them, and a draft of each is drawn in the
    same exchange: a cell written by the model that drafts, run where no data is, each plot kept beside the thread's record and drawn on the Brief tab - on made-up numbers what the data will
    give, computed what follows from a rule. Asked for another order, the Pathfinder names the figures by their numbers and nothing is drawn again. The coach takes one out with its cross and
    goes back a step. The analysis then runs under the brief: the Analyst reads the figures that stand, the step that draws reads the same lines and nothing of their draft (0379) -
    its first reply leaves one out, and it is asked again before anything runs - and the report holds each agreed figure under its title."""
    page.evaluate("() => { handleNewConversation(); }")
    page.wait_for_url("**/?new=true", timeout=60000)
    page.wait_for_selector("#queryInput", state="visible", timeout=60000)
    page.app_ready()
    page.wait_for_function("() => /Ready|Local|Docker/.test(document.querySelector('#containerStatusText').textContent)", timeout=60000)
    page.set_input_files("#primaryFile", st.dataset)
    page.wait_for_selector(".primary-dataset-pill", timeout=60000)
    page.wait_for_timeout(500)
    if page.evaluate("() => document.getElementById('architectSwitch').getAttribute('aria-pressed')") != "true":
        page.click("#architectSwitch")
    page.fill("#queryInput", mod.FIGURES_QUESTION)
    page.click("#submitQuery")
    page.wait_for_selector("#content-brief .ar-brief", timeout=15000)
    architect_said(page, 1)
    tid, cid = page.evaluate("() => [currentData.thread_id, currentData.chain_id]")
    shut = "() => { const m = document.getElementById('agentInstructionsModal'); if (m) m.style.display = 'none'; const u = document.getElementById('userInstructions'); if (u) u.textContent = ''; }"
    read = lambda button, mark: (page.click(button), page.wait_for_function("(mark) => { const u = document.getElementById('userInstructions'); return u && u.textContent.includes(mark); }", arg=mark, timeout=15000),      # noqa: E731
                                 page.inner_text("#userInstructions"), page.evaluate(shut))[2]
    drawn = lambda n: page.wait_for_function("(n) => document.querySelectorAll('#content-brief .ar-fig.drawn .plot svg').length === n", arg=n, timeout=30000)      # noqa: E731
    want = mod.described("C", "A")
    line, boxes, target = (f["title"] for f in want)
    made = "The numbers are made up. The analysis puts in the real ones."
    lines_of = lambda *figs: "".join(f'{k}. "{f["title"]}" - {"a line chart" if f["kind"] == "line" else "box plots"}; x: {f["x"]}; y: {f["y"]}; holds: {", ".join(s["name"] for s in f["series"])}; '      # noqa: E731
                                     f'to make clear: {f["note"]}\n' for k, f in enumerate(figs, 1))
    f0, rows0 = figures_on_screen(page), len(usage_rows(wa, edition, user))
    # what stands between the reply and its drafts: the first the page shows of the figures, taken as it is drawn
    page.evaluate("""() => { window.__drawing = null;
        const watch = new MutationObserver(() => {
            const live = [...document.querySelectorAll('#content-brief .ar-fig .ar-wait.live')], row = document.querySelector('#streamOutput .sp-stream > .sp-row.pending');
            if (!live.length || !row) return;
            watch.disconnect();
            const input = document.getElementById('queryInput'), above = row.previousElementSibling;
            const words = m => { const c = m.cloneNode(true); c.querySelectorAll('.who, .ar-choices').forEach(x => x.remove()); return c.textContent; };
            window.__drawing = { above: above && above.matches('.ar-msg.arch') ? words(above) : '', row: [...row.children].map(c => c.textContent).filter(Boolean), hold: [input.disabled, input.placeholder],
                figs: live.map(w => { const fig = w.closest('.ar-fig'), box = w.getBoundingClientRect();
                    return [fig.querySelector('.t').textContent, [...fig.children].map(c => c.className), w.textContent, getComputedStyle(w).display, Math.round(box.height),
                            getComputedStyle(w.querySelector('span')).animationName]; }) };
        });
        watch.observe(document.body, { childList: true, subtree: true }); }""")
    tell(page, mod.ARCHITECT_SHOW)
    drawn(3)
    during = page.evaluate("() => window.__drawing")
    check("while the draft is drawn (0311): the Pathfinder's reply stands, the row under it says what is being done - DRAWING A DRAFT - and the composer is held with the same words. Each of "
          "the three figures is its title over a grey window that shows, with one line in its middle - Drawing a draft… - that breathes; none is tagged as a draft, and nothing else is "
          "in its place",
          during == {"above": mod.ARCHITECT_DRAFTING, "row": ["DRAWING A DRAFT"], "hold": [True, "A draft of the figures is being drawn"],
                     "figs": [[title, ["hd", "ar-wait live"], "Drawing a draft…", "grid", 200, "ar-wait"] for title in (line, boxes, target)]}, during)
    f1, t1, b1 = figures_on_screen(page), talk_on_screen(page), brief_on_screen(page)
    ran1 = thread_run(wa, user, tid, cid)
    rec1 = ran1.get("framing", {})
    v1, n1 = (rec1.get("versions") or [{}])[-1], len(rec1.get("versions", []))
    keys = (v1.get("keys") or []) + [None] * 3
    kept = [os.path.join(wa, "storage", user, "drafts", str(tid), str(cid), f"{k}.json") for k in keys[:3]]
    plots = [json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {} for p in kept]
    served = page.evaluate("(u) => window.authService.fetch(u).then(r => r.json().then(j => [r.status, j]))", f"/architect/draft/{tid}/{cid}/{keys[2]}")
    absent = page.evaluate("(u) => window.authService.fetch(u).then(r => r.status)", f"/architect/draft/{tid}/{cid}/000000000000")
    check("asked to show the figures, the Pathfinder describes them and a draft of each is drawn in the same exchange: the Brief tab has a part for them, under a plain heading - a panel to a "
          "figure, numbered, as changed in this version, with a cross, each across the whole row. What the data will give is a draft on made-up numbers: the tag says so, a line under the "
          "figure says so, and the words stand across the plot; the target, which follows from its rule, is a draft with none of that. Each plot is drawn in its figure's place, under its "
          "title; the grey window under it does not show, and nothing of how the Pathfinder described the figure is on the page (0311). A row under the Pathfinder's message says three were "
          "drawn, with the seconds and the button to the draft's prompt, and the reply's choices can still be clicked. Before, the brief had no such part",
          f0["head"] == [] and f0["figs"] == [] and f1["head"] == ["What it will look like"]
          and [(f["n"], f["title"], f["tag"], f["changed"], f["cross"], f["drawn"], f["row"], f["window"]) for f in f1["figs"]]
          == [("1", line, "draft · made-up numbers", True, True, True, True, ""), ("2", boxes, "draft · made-up numbers", True, True, True, True, ""), ("3", target, "draft", True, True, True, True, "")]
          and [f["plot"] for f in f1["figs"]] == [{"key": keys[0], "live": True, "head": line, "made": True, "across": ["made-up numbers"]},
                                                 {"key": keys[1], "live": True, "head": boxes, "made": True, "across": ["made-up numbers"]},
                                                 {"key": keys[2], "live": True, "head": target, "made": False, "across": []}]
          and [f["cap"] for f in f1["figs"]] == [made, made, ""] and not any(f["note"] in page.inner_text("#content-brief") for f in want)
          and len(f1["rows"]) == 1 and f1["rows"][0][:2] == ["FIGURES", "3 drawn"] and bool(re.fullmatch(r"\d+ s", f1["rows"][0][2])) and f1["rows"][0][3:] == ["⌘"]
          and t1["said"][-2:] == [["You", mod.ARCHITECT_SHOW], ["Pathfinder", mod.ARCHITECT_DRAFTING]] and t1["choices"] == mod.ARCHITECT_YES and (b1["v"], n1) == ("2 of 2", 3), (f0, f1, t1["said"][-2:], t1["choices"], b1["v"]))
    check("the draft on the record and on disk: the figures are one more version of the Pathfinder's, each named as changed, each a description and no more, with its key beside the version; "
          "the framing says of each key what its draft is - made up, made up, computed - and which cell drew it (0396), and the round is the conversation's last turn. The cell that drew stands on "
          "the run's record, its "
          "code alone; each plot is a file of its own beside the thread's record, the target's with its rule's numbers and the word that it is computed. The page is served a plot by "
          "its key, and none under a key that has no draft. Two calls were made and logged: the Pathfinder's and the draft's",
          (v1.get("by"), v1.get("why"), v1.get("changed")) == ("architect", "answer", ["figures.0", "figures.1", "figures.2"]) and len(set(keys[:3])) == 3 and None not in keys[:3]
          and [f["title"] for f in v1.get("brief", {}).get("figures", [])] == [line, boxes, target] and "points" not in json.dumps(v1.get("brief", {}))
          and rec1.get("drafts") == {keys[0]: {"basis": "made up", "cell": 1}, keys[1]: {"basis": "made up", "cell": 1}, keys[2]: {"basis": "computed", "cell": 1}} and rec1.get("draft_calls") == 1
          and {k: v for k, v in rec1.get("turns", [{}])[-1].items() if k not in ("secs", "cost")}
          == {"who": "draft", "drawn": [{"title": line, "basis": "made up"}, {"title": boxes, "basis": "made up"}, {"title": target, "basis": "computed"}], "v": n1, "call": 1}
          and ran1.get("drafts") == [{"code": mod.draft_cell([line, boxes, target])}]
          and all(os.path.isfile(p) for p in kept) and [(p.get("layout") or {}).get("meta") for p in plots] == [None, None, "computed"]
          and [(p.get("layout", {}).get("title") or {}).get("text") for p in plots] == [line, boxes, target] and plots[2]["data"][0]["y"] == [4.0, 4.2, 4.41, 4.63, 4.86, 5.11]
          and [t.get("name") for t in plots[0]["data"]] == ["regime C", "regime A"] and served == [200, {"plot": plots[2]}] and absent == 404
          and len(usage_rows(wa, edition, user)) == rows0 + 2, (v1, rec1.get("drafts"), rec1.get("turns", [{}])[-1], ran1.get("drafts"), served, absent, len(usage_rows(wa, edition, user)) - rows0))

    # the draft's prompt; then another order, asked for in words: the Pathfinder names the figures by their numbers, and nothing is drawn again
    asked = read('#streamOutput .sp-stream > .sp-row .sp-prompt[data-agent="Draft"]', "FIGURES TO DRAW:")
    rows1 = len(usage_rows(wa, edition, user))
    tell(page, mod.ARCHITECT_SWAP)
    drawn(3)
    f2 = figures_on_screen(page)
    read2 = read("#streamOutput .sp-stream > .ar-msg.arch .sp-prompt >> nth=-1", "CONVERSATION:")
    ran2 = thread_run(wa, user, tid, cid)
    rec2 = ran2.get("framing", {})
    v2 = (rec2.get("versions") or [{}])[-1]
    check("the draft was written from the question as it stands and the figures in words - the kind, what is on each axis, what it holds, what it is to make clear - and nothing of the data. "
          "Asked for the second figure first, the Pathfinder read the figures each under its number, and what the draft came to as a line of the conversation; its reply names the figures by "
          "number, the first two the other way round: the panels change places with their drafts - each under the key it had - the two that moved marked as changed. One more version of "
          "the Pathfinder's, and one call: nothing was drawn again",
          asked.startswith(f"QUESTION:\n{mod.FIGURES_QUESTION}\n\nFIGURES TO DRAW:\n{lines_of(*want)}\nReply with the cell.") and "regime B" not in asked and "yield_t_ha" not in asked
          and f"\nfigures:\n{lines_of(*want)}".replace("\n1. ", "\n- [1] ").replace("\n2. ", "\n- [2] ").replace("\n3. ", "\n- [3] ") in read2 and "sketched" not in read2
          and f'\nDraft of the figures: drawn - "{line}" (on made-up numbers), "{boxes}" (on made-up numbers), "{target}" (computed)\nPerson: {mod.ARCHITECT_SWAP}' in read2
          and [(f["n"], f["title"], f["changed"], f["drawn"], f["plot"]["key"], f["plot"]["live"]) for f in f2["figs"]]
          == [("1", boxes, True, True, keys[1], True), ("2", line, True, True, keys[0], True), ("3", target, False, True, keys[2], True)]
          and len(f2["rows"]) == 1 and (v2.get("by"), v2.get("changed"), v2.get("keys")) == ("architect", ["figures.0", "figures.1"], [keys[1], keys[0], keys[2]])
          and v2["brief"]["figures"][1] == v1["brief"]["figures"][0] and [t["who"] for t in rec2.get("turns", [])].count("draft") == 1 and rec2.get("draft_calls") == 1 and len(ran2.get("drafts", [])) == 1
          and len(usage_rows(wa, edition, user)) == rows1 + 1, (asked[:700], read2[-1500:], f2, v2))

    # the cross on the third figure, and the arrow back a step
    rows2 = len(usage_rows(wa, edition, user))
    page.click('#content-brief .ar-fig [data-ar="unfigure"][data-path="figures.2"]')
    page.wait_for_function("(n) => { const r = document.querySelector('#content-brief .ar-brief'); return r && JSON.parse(r.dataset.framing).versions.length === n; }", arg=n1 + 2, timeout=15000)
    drawn(2)
    f3, b3 = figures_on_screen(page), brief_on_screen(page)
    v3 = (thread_run(wa, user, tid, cid).get("framing", {}).get("versions") or [{}])[-1]
    page.click('#content-brief [data-ar="step"][data-step="-1"]')
    drawn(3)
    f4, b4 = figures_on_screen(page), brief_on_screen(page)
    page.click('#content-brief [data-ar="step"][data-step="1"]')
    drawn(2)
    f5 = figures_on_screen(page)
    check("the cross on a figure takes it out: one more version, the coach's, that names the part as changed - two panels stay, each with its draft, and no model was called. The arrow back "
          "shows the step before with its three drafts, and Start analysis names that step; the arrow forward shows the two again",
          [(f["title"], f["drawn"], f["plot"]["key"], f["plot"]["live"]) for f in f3["figs"]] == [(boxes, True, keys[1], True), (line, True, keys[0], True)] and not any(f["changed"] for f in f3["figs"])
          and b3["v"] == "4 of 4" and b3["start"] == "Start analysis"
          and (v3.get("by"), v3.get("changed"), v3.get("keys")) == ("person", ["figures"], [keys[1], keys[0]]) and [f["title"] for f in v3.get("brief", {}).get("figures", [])] == [boxes, line]
          and len(usage_rows(wa, edition, user)) == rows2
          and [(f["title"], f["drawn"]) for f in f4["figs"]] == [(boxes, True), (line, True), (target, True)] and b4["v"] == "3 of 4" and b4["start"] == "Start analysis from step 3"
          and [f["title"] for f in f5["figs"]] == [boxes, line], (f3, v3, b4["v"], b4["start"]))

    # Start analysis: the Analyst reads the figures that stand, the step that draws reads them in words - nothing of their draft (0379). The button is lit, and greyed from
    # the click (0381): read in the page, in the moment of the click - the tab is drawn again, without it, as soon as the run starts
    page.evaluate("setMode('deep')")
    lit = page.evaluate("""() => { const b = document.querySelector('#content-brief [data-ar="start"]'), was = !b.disabled; b.click(); return [was, !b.disabled]; }""")
    wait_run_end(page, 1)
    page.wait_for_function("() => responses.length === 1 && !responses[0].status", timeout=60000)
    prompt = turn_prompt(page, 1)
    ran = thread_run(wa, user, tid, cid)
    drew = []
    for k in range(page.locator('.sp-turn .sp-prompt[data-agent="Figures"]').count()):
        drew.append(read(f'.sp-turn .sp-prompt[data-agent="Figures"] >> nth={k}', "THE REPORT, AS WRITTEN:"))
        page.wait_for_timeout(200)
    steps = [(t["kind"], t.get("cell_no"), (t.get("stdout") or "").strip()[:120], [f.get("title") for f in t.get("figures", []) if isinstance(f, dict)]) for t in ran.get("turns", []) if t.get("step") == "figures"]
    lines = lines_of(want[1], want[0])
    drafted = mod.draft_cell([line, boxes, target]).splitlines()[0]      # the first line of the cell that drew the drafts
    answer = page.inner_text("#content-answer")
    page.click("#tab-brief")
    drawn(2)
    f6, b6 = figures_on_screen(page), brief_on_screen(page)
    check("Start analysis under a brief with figures: the button is lit, and greyed from the click (0381). The Analyst reads the two that stand in its BRIEF block, numbered, in words - the "
          "one taken out is not in its prompt, nor the draft's cell. The step that draws reads the same lines under its question, to draw first and under their titles, and nothing of their "
          "draft (0379): the report follows the lines at once, and neither of its prompts holds the cell that drew the drafts or a word of them. Its first reply left the second figure "
          "out: nothing ran, the attempt is on the record with what was left out, and it was asked again with that title; "
          "its next cell drew both from the data, each under its agreed title. The report's Figures part holds the two, with no line about a figure not drawn. The Brief tab, read after "
          "the run, still shows the two drafts - with no cross - and the run keeps the cell that drew them",
          lit == [True, False] and bool(drafted) and ("\nFigures agreed with the person:\n" + lines) in prompt and target not in prompt
          and not any(x in p for x in ("DRAFT", "made-up", drafted) for p in [prompt] + drew)
          and len(drew) == 2 and drew[0].startswith(f"QUESTION:\n{mod.FIGURES_QUESTION}\n\nTHE FIGURES AGREED WITH THE PERSON (draw these first, in this order, each as described and under its title, word for word):\n"
                                                    f"{lines}\nTHE REPORT, AS WRITTEN:\n")
          and "YOUR LAST REPLY LEFT OUT" not in drew[0]
          and f'YOUR LAST REPLY LEFT OUT a figure agreed with the person (attempt 1 of 4): "{line}". Nothing was run.' in drew[1]
          and [s[0] for s in steps] == ["error", "cell"] and steps[0][2] == f'the reply left out a figure agreed with the person: "{line}"' and steps[1][1] is not None and steps[1][3] == [boxes, line]
          and ran.get("status") == "answered" and [f["title"] for f in ran.get("brief", {}).get("figures", [])] == [boxes, line] and ran.get("drafts") == ran1.get("drafts")
          and f"## Figures\n\n- [fig {steps[1][1]}] {boxes[:1].lower() + boxes[1:]}\n- [fig {steps[1][1]}] {line[:1].lower() + line[1:]}" in ran.get("report", "") and "not drawn" not in ran.get("report", "")
          and "Figures" in answer and line[1:] in answer
          and b6["state"] == "run" and [(f["title"], f["cross"], f["drawn"], f["plot"]["key"], f["plot"]["live"], f["tag"]) for f in f6["figs"]]
          == [(boxes, False, True, keys[1], True, "draft · made-up numbers"), (line, False, True, keys[0], True, "draft · made-up numbers")],
          (prompt[:900], [d[:1500] for d in drew], steps, ran.get("report", "")[-400:], f6))

    # a branch of this analysis (0320, docs/BRANCH_DESIGN.md §5): back to its first turn, a hint, with the Pathfinder still switched on
    rows3 = len(usage_rows(wa, edition, user))
    open_turn_map(page)
    turn_box(page, "(sub) => sub.startsWith('Turn 1 ·')")
    page.wait_for_function("() => BranchUI.standing() !== null", timeout=10000)
    page.fill("#queryInput", mod.BRANCH_HINT)
    page.click("#submitQuery")
    wait_run_end(page, 2)
    page.wait_for_function("() => responses.length === 2 && !responses[1].status", timeout=60000)
    of_b = page.evaluate("""() => { const e = responses[currentResponseIndex], s = document.querySelector('#streamOutput .sp-stream'), brief = document.querySelector('#content-brief .ar-brief');
        return { chain: e.chain_id, branch: e.branch, q: e.queryText, on: document.getElementById('architectSwitch').getAttribute('aria-pressed'),
                 first: s.firstElementChild.className, fold: (s.querySelector(':scope > .ar-fold .kind') || {}).textContent || '',
                 turns: [...s.querySelectorAll(':scope > .sp-turn[data-turn], :scope > .sp-kept > .sp-kept-body > .sp-turn[data-turn]')].filter(c => /^\\d+$/.test(c.getAttribute('data-turn')))
                                 .map(c => [Number(c.getAttribute('data-turn')), c.classList.contains('kept')]),
                 kept: (f => f ? [[...s.children].indexOf(f), f.open, [...f.querySelector('summary').children].slice(1).map(c => c.textContent)] : null)(s.querySelector(':scope > .sp-kept')),
                 hints: [...s.querySelectorAll(':scope > .sp-hint')].map(h => h.textContent), tabs: [...document.querySelectorAll('#tabContainer .tab')].map(t => t.textContent.trim()),
                 brief: brief ? [brief.dataset.state, brief.dataset.chain] : null, made: ArchitectUI.mark(e) }; }""")
    ran_b = thread_run(wa, user, tid, of_b["chain"])
    calls_b = [r["agent"] for r in usage_rows(wa, edition, user)[rows3:]]
    check("a branch of a framed analysis (0320): the hint starts it at once - the Pathfinder, switched on, is not asked, and no call reads the question again - and it runs under the same "
          "brief: the brief's row stands above the run, the turn it keeps under that - in its fold, shut (0330) -, then the hint and its own turns; the Brief tab is there for the new "
          "chain, to be read; the record "
          "keeps the brief, with its figures and their drafts, and the question; the report follows the hint, and the figures agreed are drawn again",
          of_b["on"] == "true" and calls_b and "Pathfinder" not in calls_b and "Question check" not in calls_b
          and of_b["branch"] == {"of": cid, "turn": 1, "hint": mod.BRANCH_HINT} and of_b["q"] == mod.FIGURES_QUESTION
          and of_b["first"].startswith("sp-turn ar-fold") and of_b["fold"].startswith("brief · step ") and of_b["turns"][0] == [1, True] and all(not kept for _, kept in of_b["turns"][1:])
          and of_b["kept"] is not None and of_b["kept"][:2] == [1, False] and of_b["kept"][2][:3] == ["Turn 1", "kept", "from the original"]
          and len(of_b["turns"]) >= 3 and of_b["hints"] == ["Branch from turn 1" + mod.BRANCH_HINT] and "Brief" in of_b["tabs"] and of_b["brief"] == ["run", str(of_b["chain"])] and of_b["made"] == "Pathfinder"
          and ran_b.get("status") == "answered" and ran_b.get("branch") == {"of": str(cid), "turn": 1} and ran_b.get("brief") == ran.get("brief") and ran_b.get("drafts") == ran.get("drafts")
          and ran_b.get("question") == ran.get("question") and "## Each soil type on its own" in ran_b.get("report", "")
          and [[f.get("title") for f in t.get("figures", []) if isinstance(f, dict)] for t in ran_b.get("turns", []) if t.get("step") == "figures" and t.get("kind") == "cell"][-1:] == [[boxes, line]],
          (of_b, calls_b, ran_b.get("status"), ran_b.get("branch"), ran_b.get("report", "")[-300:]))
    # the branch's Brief tab (0331): the drafts of the brief it runs under, drawn as on the first run's - their plots kept under its chain too
    page.evaluate("activateTab('brief')")
    try:
        drawn(2)
    except Exception:                                    # noqa: BLE001 - what stands instead is in the check
        pass
    f_b = figures_on_screen(page)
    page.evaluate("activateTab('answer')")
    drafts_of = lambda figs: [(f["title"], f["tag"], f["drawn"], (f["plot"] or {}).get("key"), (f["plot"] or {}).get("live"), f["window"]) for f in figs]      # noqa: E731
    check("a branch of a framed analysis shows the drafts of its brief (0331): its Brief tab draws each figure's draft as the first run's does - they came blank, the page asking for "
          "them under the branch's chain -, and their plots are kept under that chain too",
          drafts_of(f_b["figs"]) == drafts_of(f6["figs"]) and len(f_b["figs"]) == 2 and all((f["plot"] or {}).get("live") for f in f_b["figs"])
          and all(os.path.isfile(os.path.join(wa, "storage", user, "drafts", str(tid), str(of_b["chain"]), f["plot"]["key"] + ".json")) for f in f_b["figs"]),
          (drafts_of(f_b["figs"]), drafts_of(f6["figs"])))

    # ---- the branch saved (0321, docs/BRANCH_DESIGN.md §2, decisions 2 and 13) ----
    # The thread is saved from the branch: both ways are stored, and memory takes the branch - with its hint - and leaves the first run. Opened again in a
    # new workflow, the saved thread is one analysis with its branch; a turn of it is gone back to and the analysis goes on a third way - nothing is locked
    storage, b_id = os.path.join(wa, "storage", user), str(of_b["chain"])
    logs_at = os.path.join(os.path.dirname(wa), "logs", "webapp.log")

    def save_here():
        page.click("#saveButton")
        page.wait_for_selector("#saveMenu", state="visible", timeout=10000)
        page.click("#saveMenu .it[data-act='favourite']")
        page.wait_for_function("() => (responses[currentResponseIndex] || {}).bookmark_type === 'individual' && document.getElementById('saveButton').classList.contains('saved')", timeout=30000)

    def remembered(until):
        view = kept_memory(storage, until)
        return {r["run"]: r for r in view["runs"] if r["thread"] == str(tid)}, view["not_read"].get("left", 0)

    left_before = kept_memory(storage)["not_read"].get("left", 0)
    save_here()
    mem_b, left_b = remembered(lambda v: any(r["run"] == b_id for r in v["runs"]))
    stored = sorted(f[:-5] for f in os.listdir(os.path.join(storage, "favourites", str(tid))))
    check("a thread saved from a branch (0321): both ways are stored - every branch is, with the thread - and memory takes the branch, picked, with the hint it was made under, its "
          "brief and its own report; the first run, which the person left, is no memory and is counted as left",
          stored == sorted([str(cid), b_id]) and list(mem_b) == [b_id] and mem_b[b_id]["marks"] == ["picked"] and mem_b[b_id]["hints"] == [{"turn": 1, "text": mod.BRANCH_HINT}]
          and mem_b[b_id]["question"] == mod.FIGURES_QUESTION and "## Each soil type on its own" in mem_b[b_id]["report"] and mem_b[b_id]["brief"] and left_b == left_before + 1,
          (stored, list(mem_b), mem_b.get(b_id, {}).get("hints"), left_before, left_b))
    saved_b = page.evaluate("(a) => window.authService.fetch('/architect/saved/' + a[0] + '/' + a[1]).then(r => r.json())", [str(tid), b_id])
    page.evaluate("() => { handleNewConversation(); }")
    page.wait_for_url("**/?new=true", timeout=60000)
    page.wait_for_selector("#queryInput", state="visible", timeout=60000)
    page.app_ready()
    page.wait_for_function("() => /Ready|Local|Docker/.test(document.querySelector('#containerStatusText').textContent)", timeout=60000)
    page.set_input_files("#primaryFile", st.dataset)
    page.wait_for_selector(".primary-dataset-pill", timeout=60000)
    page.wait_for_timeout(500)
    page.evaluate("(a) => loadThreadContent(a[0], a[1])", [str(tid), b_id])
    page.wait_for_function("(c) => responses.length === 2 && String(currentData.chain_id) === c && !!document.querySelector('#streamOutput .sp-ids[data-branch]')", arg=b_id, timeout=30000)
    page.wait_for_timeout(500)
    again = page.evaluate("""() => ({ branches: responses.map(r => r.branch ? [String(r.branch.of), r.branch.turn, r.branch.hint] : null), analyses: BranchUI.analyses().map(e => String(e.chain_id)),
        place: BranchUI.place(), hints: [...document.querySelectorAll('#streamOutput .sp-hint')].map(h => h.textContent),
        kept: (f => f ? [f.open, [...f.querySelector('summary').children].slice(1).map(c => c.textContent)] : null)(document.querySelector('#streamOutput .sp-kept')) })""")
    open_maps(page, "workflow")
    page.wait_for_selector("#workflowMapModal .wf-node", timeout=10000)
    thread_boxes = page.evaluate("() => [...document.querySelectorAll('#workflowMapModal .wf-node')].map(n => (n.querySelector('.wf-node-branches') || {}).textContent || '')")
    page.evaluate("MapsUI.shut()")
    map_again = open_turn_map(page)
    page.click("#workflowMapModal .workflow-close")      # the page under the drawer is dimmed and takes no click (0329)
    check("the saved thread opened again (0321): its two chains are one analysis, the branch saying what it went on from, after which turn and under what hint - from the thread's "
          "record; the Workflow map has one box, with its branch; the Analysis map shows both ways, the branch's first turn marked; and the saved analysis, opened to read, says its hint - "
          "its kept turn in the fold, shut, which says where it comes from",
          again["branches"] == [None, [str(cid), 1, mod.BRANCH_HINT]] and again["analyses"] == [b_id] and again["place"] == {"i": 1, "n": 1}
          and again["hints"] == ["Branch from turn 1" + mod.BRANCH_HINT] and again["kept"] is not None and again["kept"][0] is False
          and again["kept"][1][:3] == ["Turn 1", "kept", "from the original"] and thread_boxes == ["1 branch"]
          and map_again["sub"] == f"{len(map_again['boxes'])} turns · 1 branch" and [x[1].split(" · ")[0] for x in map_again["boxes"]] == ["Turn 1", "Turn 2", "Turn 2", "Turn 3"]
          and saved_b.get("hints") == [{"turn": 1, "text": mod.BRANCH_HINT}], (again, thread_boxes, map_again["sub"], map_again["boxes"], saved_b.get("hints")))
    # the branch button on a turn's card (0323): the way to a turn without the map. The branch on screen has one on the turn it kept and one on its own
    # working turn, none on its report or on the cards that are no turns; a click goes back to the turn, a second click on the same button back to the end
    page.click("#streamOutput .sp-kept > summary")                      # the fold of the kept turn, opened by the person
    cards = page.evaluate("""() => [...document.querySelectorAll('#streamOutput .sp-stream > .sp-turn, #streamOutput .sp-kept-body > .sp-turn')].map(c => { const b = c.querySelector(':scope > summary .sp-branch'), p = c.querySelector(':scope > summary .sp-prompt');
        return { turn: c.getAttribute('data-turn'), kept: c.classList.contains('kept'), folded: !!c.parentElement.closest('.sp-kept'), title: b ? b.getAttribute('title') : null,
                 x: b ? Math.round(c.getBoundingClientRect().right - b.getBoundingClientRect().left) : null,
                 before: b && p ? b.getBoundingClientRect().right <= p.getBoundingClientRect().left : null, end: p ? Math.round(p.getBoundingClientRect().right) : null,
                 level: b && p ? Math.abs(b.getBoundingClientRect().top - p.getBoundingClientRect().top) < 1 && Math.abs(b.getBoundingClientRect().height - p.getBoundingClientRect().height) < 1 : null,
                 middle: p ? Math.abs((p.getBoundingClientRect().top + p.getBoundingClientRect().bottom) - (c.querySelector('summary').getBoundingClientRect().top + c.querySelector('summary').getBoundingClientRect().bottom)) < 2 : null }; })""")
    own_btn = "#streamOutput .sp-stream > .sp-turn[data-turn='2'] > summary .sp-branch"
    was_open = page.evaluate("""() => document.querySelector("#streamOutput .sp-stream > .sp-turn[data-turn='2']").open""")
    page.click(own_btn)
    page.wait_for_function("() => BranchUI.standing() !== null", timeout=10000)
    lit = page.evaluate("""(sel) => { const b = document.querySelector(sel), accent = getComputedStyle(document.querySelector('#streamOutput .sp-turn .n')).color;
        return { at: BranchUI.standing().turn, lit: getComputedStyle(b).color === accent, other: getComputedStyle(document.querySelector("#streamOutput .sp-turn[data-turn='1'] > summary .sp-branch")).color === accent,
                 hidden: getComputedStyle(document.querySelector("#streamOutput .sp-stream > .sp-turn[data-turn='3']")).display, words: document.getElementById('queryInput').placeholder,
                 open: document.querySelector("#streamOutput .sp-stream > .sp-turn[data-turn='2']").open }; }""", own_btn)
    page.click(own_btn)
    page.wait_for_function("() => BranchUI.standing() === null", timeout=10000)
    whole = page.evaluate("""() => getComputedStyle(document.querySelector("#streamOutput .sp-stream > .sp-turn[data-turn='3']")).display""")
    by_turn = {c["turn"]: c for c in cards}
    check("the branch button on a turn's card (0323): every turn the analysis can go on from has one - the turn the branch kept and its own working turn -, the report's card and the "
          "cards that are no turns have none; it stands before the prompt's button, on its line and of its height, in the middle of the card's head; the prompt's stays at the card's end, and the kept "
          "turn's - a card with no prompt, in the fold the person opened (0330) - stands as far from its card's end. A click goes back to the turn without opening the card: the pane ends there, the "
          "button is lit, the composer asks for the hint; a second click brings the end back",
          [c["turn"] for c in cards if c["title"]] == ["1", "2"] and by_turn["1"]["kept"] and by_turn["1"]["folded"] and not by_turn["2"]["folded"]
          and by_turn["1"]["title"] == "Branch from turn 1" and by_turn["2"]["title"] == "Branch from turn 2"
          and by_turn["2"]["before"] is True and by_turn["2"]["level"] is True and by_turn["2"]["middle"] is True and by_turn["3"]["middle"] is True
          and abs(by_turn["1"]["x"] - by_turn["2"]["x"]) <= 1 and abs(by_turn["2"]["end"] - by_turn["3"]["end"]) <= 1
          and lit == {"at": 2, "lit": True, "other": False, "hidden": "none", "words": "Say how the analysis should go on from turn 2", "open": was_open} and whole != "none",
          (cards, lit, was_open, whole))
    # nothing is locked: back to the turn both ways share - by the button on its card -, and a third way from it
    more_hint = "Now leave the sandy plots out."
    page.click("#streamOutput .sp-kept-body > .sp-turn[data-turn='1'] > summary .sp-branch")
    page.wait_for_function("() => BranchUI.standing() !== null && BranchUI.standing().turn === 1", timeout=10000)
    page.keyboard.press("Control+m")                       # the drawer opened by the keys, over the page: the hint is typed and sent by the keys too
    page.wait_for_function("() => getComputedStyle(document.getElementById('workflowMapModal')).display !== 'none'", timeout=10000)
    page.fill("#queryInput", more_hint)
    maps_were = page.evaluate("() => getComputedStyle(document.getElementById('workflowMapModal')).display")
    page.press("#queryInput", "Control+Enter")
    wait_run_end(page, 3)
    page.wait_for_function("() => responses.length === 3 && !responses[2].status", timeout=60000)
    third = page.evaluate("""() => { const e = responses[currentResponseIndex];
        return { chain: String(e.chain_id), branch: e.branch ? [String(e.branch.of), e.branch.turn, e.branch.hint] : null, place: BranchUI.place(), n: responses.length,
                 hints: [...document.querySelectorAll('#streamOutput .sp-hint')].map(h => h.textContent), maps: getComputedStyle(document.getElementById('workflowMapModal')).display,
                 fold: !!document.querySelector('#streamOutput .sp-stream > .ar-fold'), tabs: [...document.querySelectorAll('#tabContainer .tab')].map(t => t.textContent.trim()) }; }""")
    ran_3 = thread_run(wa, user, tid, third["chain"])
    log_3 = open(logs_at, encoding="utf-8", errors="replace").read() if os.path.exists(logs_at) else ""
    save_here()
    mem_3, left_3 = remembered(lambda v: any(r["run"] == third["chain"] for r in v["runs"]))
    check("nothing is locked after saving (0321): from a turn of the saved thread - gone back to by its card's button (0323) - the analysis goes on a third way - a branch of the first run, in a kernel that ran the kept cell "
          "again, under the brief, whose row and tab it has; the page counts one analysis with two branches. The maps drawer, open when the hint was sent, shut as the analysis "
          "started (0327). Saved again, the new branch is stored with the others; memory holds the two ways the person saved from, each with its own hint, and the first run stays left",
          third["branch"] == [str(cid), 1, more_hint] and third["place"] == {"i": 1, "n": 1} and third["n"] == 3 and third["hints"] == ["Branch from turn 1" + more_hint] and (maps_were, third["maps"]) == ("flex", "none")
          and third["fold"] and "Brief" in third["tabs"]
          and ran_3.get("status") == "answered" and ran_3.get("branch") == {"of": str(cid), "turn": 1} and ran_3.get("hints") == [{"turn": 1, "text": more_hint}] and ran_3.get("brief") == ran.get("brief")
          and f"A fresh kernel for the branch: the 0 cells before chain {b_id} and the 1 it keeps of it are run again" in log_3
          and sorted(mem_3) == sorted([b_id, third["chain"]]) and mem_3[third["chain"]]["hints"] == [{"turn": 1, "text": more_hint}] and mem_3[b_id]["hints"] == [{"turn": 1, "text": mod.BRANCH_HINT}]
          and mem_3[third["chain"]]["marks"] == ["picked"] and mem_3[b_id]["marks"] == ["picked"] and left_3 == left_before + 1
          and len(os.listdir(os.path.join(storage, "favourites", str(tid)))) == 3,
          (third, ran_3.get("status"), ran_3.get("branch"), ran_3.get("hints"), sorted(mem_3), left_3, [l for l in log_3.splitlines() if "kernel for the branch" in l][-2:]))

    # ---- the code trace and the Investigation tab of a branch (0322, docs/BRANCH_DESIGN.md §6) ----
    # Both show the branch's whole way and now say what of it is the branch's: the step it kept is marked, the hint stands where the person gave it, and the
    # map's header says after which turn the analysis went on - under the number the arrows show for it, one analysis whatever its branches
    page.click("#streamOutput .sp-done .sp-codemap")
    page.wait_for_selector("#codeMapModal .cm-map .cm-row.step", timeout=15000)
    page.wait_for_timeout(300)
    cm_b = page.evaluate("""() => { const m = document.getElementById('codeMapModal');
        return { no: m.querySelector('.cm-chain-no').textContent, branch: (m.querySelector('.cm-branch') || {}).textContent || '', facts: (m.querySelector('.cm-facts') || {}).textContent || '',
                 rows: [...m.querySelectorAll('.cm-map .cm-row')].map(r => [r.className.replace('cm-row ', ''), [...r.querySelectorAll('.cm-cell .sub')].map(s => s.textContent).join('|')]),
                 hint: (m.querySelector('.cm-row.band.hint') || {}).textContent || '',
                 colour: m.querySelector('.cm-row.band.hint .k') ? getComputedStyle(m.querySelector('.cm-row.band.hint .k')).color === getComputedStyle(m.querySelector('.cm-branch')).color : null }; }""")
    page.click("#codeMapModal .cm-map .cm-row.step .cm-cell-no")
    page.wait_for_selector("#codeMapModal .cm-pane.step .cm-big.cell", timeout=5000)
    cm_b["panel"] = page.evaluate("() => document.querySelector('#codeMapModal .cm-pane.step .cm-big.cell').textContent")
    page.keyboard.press("Escape")
    page.wait_for_function("() => document.getElementById('codeMapModal').style.display === 'none'", timeout=5000)
    page.evaluate("paneOpenTab('Investigation')")
    page.wait_for_selector(".briefing-content .nb-cell", timeout=5000)
    inv = page.evaluate("""() => { const nb = document.querySelector('.briefing-content .nb'), kids = [...nb.children], hint = nb.querySelector('.nb-step--hint');
        return { hint: hint ? hint.textContent : '', metas: [...nb.querySelectorAll('.nb-cell-head .nb-cell-meta')].map(x => x.textContent),
                 before: hint ? kids.slice(0, kids.indexOf(hint)).filter(x => x.classList.contains('nb-cell')).length : -1, cells: nb.querySelectorAll('.nb-cell').length }; }""")
    check("the code trace of a branch (0322): its header says the analysis's number as the arrows count it - one analysis, whatever its branches - and after which turn it went on, "
          "and its line of facts how many turns it kept; the step it kept says kept under its turn and in its panel, its own step says nothing; the hint stands in a row of "
          "its own after the kept step, in the header's colour. The Investigation tab says the same: kept in the head of the kept cell, the hint in a row after it",
          cm_b["no"] == "chain 1" and cm_b["branch"] == "branch from turn 1" and " turns, 1 kept · " in cm_b["facts"]
          and cm_b["rows"][:3] == [["step", "turn 1|kept"], ["band hint", ""], ["step", "turn 2"]] and cm_b["hint"] == "Hint · after turn 1 · " + more_hint and cm_b["colour"] is True
          and cm_b["panel"] == "Cell 1 · turn 1 · kept" and not any("kept" in r[1] for r in cm_b["rows"][2:])
          and inv["hint"] == "Your hint " + more_hint and inv["before"] == 1 and inv["metas"][0].endswith(" · kept") and not any("kept" in x for x in inv["metas"][1:]) and inv["cells"] >= 2,
          (cm_b, inv))

    # ---- the maps in one place (0327) ----
    # One button on the left bar opens one drawer; its switch goes between the thread's map and the two maps of the chain on screen - the steps that made its
    # brief, the turns of its analysis -, and so do the arrow keys; the drawer opens where it was left; a chain's box clicked leaves it open
    shown = lambda: page.evaluate("() => getComputedStyle(document.getElementById('workflowMapModal')).display !== 'none'")      # noqa: E731
    page.evaluate("activateTab('brief')")
    ways_in = page.evaluate("""() => ({ above: document.querySelectorAll('#streamOutput .sp-ids button, #streamOutput .sp-turnmap').length,
        brief: [...document.querySelectorAll('#content-brief .ar-ver button')].filter(b => getComputedStyle(b).display !== 'none').map(b => b.getAttribute('data-ar')),
        rail: [document.getElementById('railMapButton').getAttribute('data-tip'), document.getElementById('railMapButton').getAttribute('aria-label')] })""")
    w_map = open_maps(page, "workflow")
    page.click("#workflowMapModal .wf-node")                 # the one analysis's box picked: its chain is on screen already, and the drawer stays
    page.wait_for_timeout(300)
    w_clicked = [shown(), conversation_map(page)["switch"]]
    page.click("#workflowMapModal .workflow-close")
    page.click("#queryInput")
    page.click("#railMapButton")                             # opened again: where it was left, the level in use with the focus
    page.wait_for_function("() => getComputedStyle(document.getElementById('workflowMapModal')).display !== 'none'", timeout=10000)
    page.mouse.move(1200, 620)
    w_again = conversation_map(page)
    p_map = open_maps(page, "pathfinding")
    keys = []
    for k in ("ArrowRight", "ArrowRight", "ArrowLeft"):
        page.keyboard.press(k)
        page.wait_for_timeout(250)
        m = conversation_map(page)
        keys.append([m["title"], m["focus"]])
    a_map = conversation_map(page)
    page.keyboard.press("Control+m")
    page.wait_for_timeout(250)
    shut_m = shown()
    page.keyboard.press("Control+m")
    page.wait_for_timeout(250)
    back_m = conversation_map(page)
    page.click("#workflowMapModal .workflow-close")
    # ---- the drawer over the dimmed page, the map steady under the pointer, the branches' arrows (0329) ----
    open_maps(page, "analysis")
    page.mouse.move(1200, 620)
    frame = "() => { const d = document.getElementById('workflowMapModal'); return [d.querySelector('.wf-zoom-level').textContent, document.getElementById('workflowMapContainer').clientHeight, document.getElementById('workflowDetailsPane').offsetHeight]; }"
    steady = [page.evaluate(frame)]
    said_under = set()
    for i in range(len(a_map["boxes"])):
        page.hover(f"#workflowMapModal .wf-node >> nth={i}")
        page.wait_for_timeout(120)
        steady.append(page.evaluate(frame))
        said_under.add(page.evaluate("() => document.getElementById('workflowDetailsPane').textContent"))
    dim = page.evaluate("""() => { const d = document.getElementById('workflowMapModal'), c = getComputedStyle(d), s = d.querySelector('.workflow-modal-content').getBoundingClientRect(),
        dialog = document.querySelector('.modal.ui-modal'), under = document.elementFromPoint(1200, 620);
        return { bg: c.backgroundColor, dialog: getComputedStyle(dialog).backgroundColor, takes: [c.pointerEvents, getComputedStyle(dialog).pointerEvents], over: [c.left, c.top, c.right, c.bottom],
                 sheet: [Math.round(s.left), Math.round(s.top), Math.round(s.bottom) === innerHeight], under: under === d, tab: (document.querySelector('#tabContainer .tab.active') || {}).id }; }""")
    spot = page.evaluate("""() => { const edge = document.querySelector('#workflowMapModal .workflow-modal-content').getBoundingClientRect().right + 4;
        const r = [...document.querySelectorAll('#tabContainer .tab')].filter(t => !t.classList.contains('active')).map(t => t.getBoundingClientRect()).find(r => r.right > edge + 8);
        return r ? [(Math.max(r.left, edge) + r.right) / 2, r.top + r.height / 2] : null; }""")      # a tab beside the drawer, 900px wide since 0333
    page.mouse.click(spot[0], spot[1])                       # on the dimmed page, where a tab stands: the drawer shuts, and the tab is not gone to
    page.wait_for_timeout(300)
    dimmed_click = [shown(), page.evaluate("() => (document.querySelector('#tabContainer .tab.active') || {}).id")]
    page.click("#datasetManagerPill")                        # a dialog: a click on its dim shuts it too
    page.wait_for_function("() => { const m = document.getElementById('datasetManagerModal'); return !!m && getComputedStyle(m).display !== 'none'; }", timeout=10000)
    page.mouse.click(12, 400)
    page.wait_for_timeout(300)
    cache_shut = page.evaluate("() => getComputedStyle(document.getElementById('datasetManagerModal')).display")
    # the arrows: this analysis went on three ways, and its Investigation tab has the row; the Brief tab's stepper is the measure of its look
    look = """(sel) => { const root = document.querySelector(sel), pick = e => { const c = getComputedStyle(e), r = e.getBoundingClientRect();
        return [c.fontFamily, c.fontSize, c.fontWeight, c.lineHeight, c.letterSpacing, c.textTransform, c.color, c.backgroundColor, c.borderTopColor, c.borderTopWidth, c.borderRadius, c.padding, c.cursor,
                e.tagName === 'BUTTON' ? Math.round(r.width) + 'x' + Math.round(r.height) : ''].join(';'); };
        const kids = [...root.children];
        return { row: pick(root.parentNode).split(';').slice(0, 7), box: pick(root), k: pick(root.querySelector('.k')), b: pick(root.querySelector('b')), off: kids.filter(x => x.disabled).map(pick)[0] || null,
                 on: kids.filter(x => x.tagName === 'BUTTON' && !x.disabled).map(pick)[0] || null,
                 gaps: kids.slice(1).map((c, i) => Math.round(c.getBoundingClientRect().left - kids[i].getBoundingClientRect().right)), top: Math.round(root.getBoundingClientRect().top) }; }"""
    page.evaluate("activateTab('brief')")
    look_brief = page.evaluate(look, "#content-brief .ar-ver")
    page.evaluate("activateTab('plan')")
    row = """() => { const r = document.querySelector('#content-plan .br-top');
        return { chain: String(currentData.chain_id), tab: (document.querySelector('#tabContainer .tab.active') || {}).id, rows: document.querySelectorAll('#content-plan .br-top').length,
                 first: document.getElementById('content-plan').firstElementChild === r, from: (r.querySelector('.label') || {}).textContent || '', said: (r.querySelector('.br-said') || {}).textContent || '',
                 which: r.querySelector('.br-ver b').textContent, name: r.querySelector('.br-ver .k').textContent, off: [...r.querySelectorAll('.br-ver button')].map(b => b.disabled) }; }"""
    arrows = [page.evaluate(row)]
    look_last = page.evaluate(look, "#content-plan .br-ver")
    for _ in range(2):
        page.click("#content-plan .br-ver button >> nth=0")
        page.wait_for_timeout(300)
        arrows.append(page.evaluate(row))
    look_first = page.evaluate(look, "#content-plan .br-ver")
    page.click("#content-plan .br-ver button >> nth=1")
    page.click("#content-plan .br-ver button >> nth=1")
    page.wait_for_timeout(300)
    arrows.append(page.evaluate(row))
    same_look = {part: (look_first if part == "off" else look_last)[part] == look_brief[part] for part in ("row", "box", "k", "b", "on", "off", "gaps", "top")}
    chains3 = page.evaluate("() => BranchUI.members(responses[currentResponseIndex]).map(e => String(e.chain_id))")
    check("the maps drawer lies over the page as a dialog does (0329): the page under it is dimmed with the dialogs' own dim and takes no click - a click there shuts the drawer and goes "
          "no further, as a click on a dialog's dim shuts the dialog. The map is steady under the pointer: from box to box the panel beside it (0333; under it until then) says "
          "something else and keeps its size, so the map's frame and its zoom stay as they were when it was opened",
          dim["bg"] == dim["dialog"] and dim["bg"].startswith("rgba(0, 0, 0, 0.") and dim["takes"] == ["auto", "auto"] and dim["over"] == ["0px"] * 4 and dim["sheet"] == [46, 40, True]
          and dim["under"] is True and dimmed_click == [False, dim["tab"]] and cache_shut == "none"
          and len(steady) == len(a_map["boxes"]) + 1 and len({tuple(s) for s in steady}) == 1 and len(said_under) > 1, (dim, dimmed_click, cache_shut, steady, len(said_under)))
    check("the branches' arrows in the Investigation tab (0329): an analysis that went on three ways has a row at the head of the tab - where the branch on screen went on from and its "
          "hint, then which branch it is between the arrows; the arrows go through the original and the branches in the order they were made, each on its Investigation tab, and "
          "stop at the ends. The row and its arrows look as the Brief tab's do, to the pixel",
          [(x["chain"], x["which"], x["off"]) for x in arrows] == [(chains3[2], "2 of 2", [False, True]), (chains3[1], "1 of 2", [False, False]), (chains3[0], "original", [True, False]),
                                                                  (chains3[2], "2 of 2", [False, True])]
          and all(x["tab"] == "tab-plan" and x["rows"] == 1 and x["first"] and x["name"] == "Branch" for x in arrows)
          and [(x["from"], x["said"]) for x in arrows[:3]] == [("From turn 1", more_hint), ("From turn 1", mod.BRANCH_HINT), ("", "")] and all(same_look.values()),
          (arrows, chains3, same_look, look_brief, look_last, look_first))
    check("the maps in one place (0327): nothing above the analysis or beside the Brief tab's arrows opens a map - the left bar's button, named Maps, is the way in. It opens one drawer, "
          "on the map it was left on, the level in use with the focus. The switch names the chain on screen between the thread's level and that chain's two: Workflow says how many "
          "chains and branches - one analysis, so nothing of a synthesis yet, no box and no bar (0373, 0375); Pathfinding holds the steps that made the brief, a box to each; Analysis the turns of the analysis and its "
          "branches; the panel says from the first what the box in use is (0332). A click on a chain's box leaves the drawer open. The right and left arrow keys go round the levels, "
          "the focus with them; Ctrl+M shuts the drawer and opens it again where it was",
          ways_in == {"above": 0, "brief": ["step", "step"], "rail": ["Maps (⌘M)", "Maps"]}
          and (w_map["title"], w_map["sub"], w_map["synthesis"], w_map["bar"], len(w_map["boxes"])) == ("Workflow", "1 chain · 2 branches", None, None, 1) and w_map["head"] == map_head() and w_map["off"] == {}
          and re.fullmatch(r"Workflow1\* / Chain 1 / Pathfinding\d+ \| Analysis\d+", w_map["switch"]) and w_clicked == [True, w_map["switch"]]
          and (w_again["open"], w_again["title"], w_again["focus"]) == (True, "Workflow", "workflow")
          and p_map["title"] == "Pathfinding" and re.fullmatch(r"\d+ steps?( · \d+ branch(es)?)?", p_map["sub"]) and p_map["sub"].startswith(f"{len(p_map['boxes'])} step") and p_map["synthesis"] is None
          and f"Pathfinding{len(p_map['boxes'])}* |" in p_map["switch"] and bool(re.fullmatch(r"Step \d+", p_map["foot_head"])) and p_map["foot_tags"][:1] == ["on screen"] and p_map["foot_go"] is None and p_map["says"] and p_map["head"] == map_head()
          and keys == [["Analysis", "analysis"], ["Workflow", "workflow"], ["Analysis", "analysis"]]
          and (a_map["title"], a_map["sub"], a_map["synthesis"]) == ("Analysis", f"{len(a_map['boxes'])} turns · 2 branches", None) and a_map["switch"].endswith(f"| Analysis{len(a_map['boxes'])}*")
          and shut_m is False and (back_m["open"], back_m["title"], back_m["focus"]) == (True, "Analysis", "analysis"),
          (ways_in, w_map["switch"], w_map["sub"], w_clicked, w_again["title"], w_again["focus"], p_map["switch"], p_map["sub"], keys, a_map["switch"], a_map["sub"], shut_m, back_m["title"], back_m["focus"]))
