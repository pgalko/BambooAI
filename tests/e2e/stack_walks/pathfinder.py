

def brief_on_screen(page):
    """The Brief tab as the coach sees it: the step on screen of how many on its way and the name of the button to the map beside the arrows, the parts that hold something - a part with nothing in it has no line - and what can be changed; each line the brief
    rests on with its mark, the fact beside it and whether the fact is in red; each other explanation with what it would show, its box - ticked, unticked or none - and who brought it in; the one
    control that adds a part, with its list while that is open; the line of what a run on data always tests; what Start analysis reads."""
    return page.evaluate("""() => { const r = document.querySelector('#content-brief .ar-brief'); if (!r) return null;
        const line = p => { const l = r.querySelector('.ar-line[data-path="' + p + '"] .tx'); return l ? l.textContent : null; };
        const text = c => (r.querySelector(c) || {}).textContent || '';
        const anchor = l => { const t = l.querySelector('.tx').cloneNode(true), f = t.querySelector('.fact'), m = l.querySelector('.mk'); if (f) f.remove();
            return [t.textContent, m ? m.title : '', f ? f.textContent : '', !!(f && f.classList.contains('no'))]; };
        return { state: r.dataset.state, v: text('.ar-ver b'), label: text('.ar-ver .k'), beside: [...r.querySelectorAll('.ar-ver button')].map(x => x.getAttribute('data-ar')).join(), title: text('h1 .tx'), asked: text('.ar-top .label'), gets: text('.ar-gets'),
                 heads: [...r.querySelectorAll('h3')].map(h => h.textContent), always: text('.ar-always'), add: text('[data-ar="more"]'),
                 kinds: [...r.querySelectorAll('.ar-kinds [data-ar="add"]')].map(k => k.textContent),
                 decision: line('decision'), thinks: line('thinks'), rests: line('rests_on.0'), expects: line('expects'), would: line('would_change'),
                 anchors: [...r.querySelectorAll('.ar-line[data-path^="rests_on."]')].map(anchor),
                 rivals: [...r.querySelectorAll('.ar-line[data-path^="also_check."]')].map(l => { const a = anchor(l), box = l.querySelector('.tick'), by = l.querySelector('.src');
                     return [a[0], a[2], box ? (box.classList.contains('on') ? 'ticked' : 'unticked') : '', by ? by.textContent : '']; }),
                 compare: line('fixed.comparison'), measure: line('fixed.measure'), period: line('fixed.period'), pens: r.querySelectorAll('.pen').length, start: text('[data-ar="start"]'),
                 changed: [...r.querySelectorAll('.ar-line.changed')].map(l => l.dataset.path || 'builds'), versions: JSON.parse(r.dataset.framing).versions.length }; }""")


def brief_type(page, path, text):
    """Change one line of the brief as a coach does - its pencil, or + Add and the part's name where the brief does not show the part - type, Enter - and wait for the version the server makes
    of it."""
    n = page.evaluate("() => JSON.parse(document.querySelector('#content-brief .ar-brief').dataset.framing).versions.length")
    pen = f'#content-brief .ar-line[data-path="{path}"] [data-ar="edit"]'
    if page.locator(pen).count():
        page.click(pen)
    else:
        page.click('#content-brief [data-ar="more"]')
        page.click(f'#content-brief .ar-kinds [data-ar="add"][data-path="{path}"]')
    page.fill("#content-brief .ar-input", text)
    page.keyboard.press("Enter")
    page.wait_for_function("(n) => { const r = document.querySelector('#content-brief .ar-brief'); return r && JSON.parse(r.dataset.framing).versions.length === n + 1 && !r.querySelector('.editing'); }",
                           arg=n, timeout=15000)


def talk_on_screen(page, within="#streamOutput"):
    """The conversation as the coach sees it: who said what, the choices on offer, the buttons to the Pathfinder's prompts, and the rows that say the question was updated, and at which step -
    each with what stands above it and under it."""
    return page.evaluate("""(within) => { const s = document.querySelector(within);
        const words = m => { const c = m.cloneNode(true); c.querySelectorAll('.who, .ar-choices').forEach(x => x.remove()); return c.textContent; };
        const cls = x => x ? x.className : '';
        return { said: [...s.querySelectorAll('.ar-msg')].map(m => [m.classList.contains('arch') ? 'Pathfinder' : 'You', words(m)]), choices: [...s.querySelectorAll('.ar-choice')].map(c => c.textContent),
                 notes: [...s.querySelectorAll('.sp-row.tool.read')].filter(r => /^(QUESTION|BRIEF)$/.test(r.children[1].textContent))
                     .map(r => [...r.children].slice(1).map(c => c.textContent).concat([cls(r.previousElementSibling), cls(r.nextElementSibling)])),
                 waiting: !!s.querySelector('.ar-msg.wait'), prompts: s.querySelectorAll('.ar-msg.arch .sp-prompt').length }; }""", within)


def conversation_map(page):
    """A map as the person sees it in the maps drawer - the Workflow map, the Pathfinding map (docs/ARCHITECT_DESIGN.md §2.25), the Analysis map: whether the drawer is open; the level
    it is on, by its name, and what that level says, under the pointer, is on its map; the switch (0327) - each level with its number, * the one in use, - one that cannot be shown, the
    chain on screen named between them - and why a level cannot be shown; each box - what it says and what stands under that -, which box is the open one, which are lit and not faint;
    what the drawer's panel says (0333) - the box's name, its tags, its button, what was said, paragraph by paragraph, and its rows; how many of the Workflow map's own marks it has, and
    the thread's synthesis (0373, 0375): its box - its name and what it says under that - and the bar that starts one - its words and its button -, each none where the map has none. And
    the head: the buttons by their names, whether the switch's parts and the buttons stand in that order on the head's middle line, how many of the buttons stand on the
    map, and whether the foot is filled."""
    return page.evaluate("""() => { const d = document.getElementById('workflowMapModal'), bar = document.getElementById('mapLevels'), boxes = [...d.querySelectorAll('.wf-node')];
        const nth = keep => boxes.map((x, i) => keep(x) ? i + 1 : 0).filter(Boolean), used = bar.querySelector('.map-level[aria-pressed="true"]');
        const said = x => x.textContent + (x.getAttribute('aria-pressed') === 'true' ? '*' : '') + (x.getAttribute('aria-disabled') ? '-' : '');
        return { open: getComputedStyle(d).display !== 'none', title: used ? used.firstChild.textContent : '', sub: used ? used.title : '',
                 switch: [...bar.children].map(x => (x.classList.contains('map-of-chain') ? [...x.children] : [x]).map(said).join(' | ')).join(' / '),
                 off: Object.fromEntries([...bar.querySelectorAll('.map-level[aria-disabled]')].map(x => [x.dataset.level, x.title])),
                 focus: document.activeElement && document.activeElement.classList.contains('map-level') ? document.activeElement.dataset.level : document.activeElement.id || document.activeElement.tagName,
                 boxes: boxes.map(x => [x.querySelector('.wf-node-label').textContent, x.querySelector('.wf-node-chain').textContent]),
                 on: nth(x => x.classList.contains('wf-node--active')), lit: nth(x => parseFloat(getComputedStyle(x).opacity) === 1),
                 foot_head: (d.querySelector('#nodeTaskContent .wf-title') || {}).textContent || '', foot_tags: [...d.querySelectorAll('#nodeTaskContent .wf-tag')].map(t => t.textContent),
                 foot_go: (d.querySelector('#nodeTaskContent .wf-go') || {}).textContent || null, says: [...d.querySelectorAll('#nodeTaskContent .wf-said p')].map(p => p.textContent).join('\\n\\n'),
                 rows: [...d.querySelectorAll('#nodePlotPreview .wf-info-row')].map(r => [...r.children].map(c => c.textContent)),
                 thread: d.querySelectorAll('.wf-node-made, .wf-edge-label').length,
                 synthesis: (b => b ? [b.querySelector('.wf-node-label').textContent, b.querySelector('.wf-node-chain').textContent] : null)(d.querySelector('.wf-thread')),
                 bar: (b => b ? [b.querySelector('.wf-bar-t').textContent, b.querySelector('.wf-bar-go').textContent] : null)(d.querySelector('.wf-bar')),
                 head: (() => { const box = e => e.getBoundingClientRect(), h = box(d.querySelector('.map-drawer-head'));
                     const tools = [...d.querySelectorAll('.map-drawer-tools button')], parts = [...bar.querySelectorAll('.map-level, .map-chain')].concat(tools);
                     return { names: tools.map(b => b.getAttribute('aria-label')),
                              line: parts.every(e => box(e).width > 0 && box(e).top >= h.top && box(e).bottom <= h.bottom && Math.abs(box(e).top + box(e).height / 2 - (h.top + 22)) <= 2),
                              order: parts.every((e, i) => i === 0 || box(e).left >= box(parts[i - 1]).right),
                              on_map: [...d.querySelectorAll('.wf-zoom-controls, .wf-fullscreen-btn')].filter(e => d.querySelector('.workflow-body').contains(e)).length,
                              filled: !!d.querySelector('#nodeTaskContent .wf-head') }; })() }; }""")


def map_head():
    """The drawer's head as every map has it (0324; its switch, 0327): the switch's parts, then zoom, full screen and the close, in that order on one line - none of them on the map -
    and the foot filled from the first (0332)."""
    return {"names": ["Zoom out", "Zoom in", "Fit to the frame", "Full screen", "Close"], "line": True, "order": True, "on_map": 0, "filled": True}


def open_maps(page, level=None):
    """The maps drawer as the person sees it (0327): opened with the button on the left bar where it is shut, and - where a level is named - with that level pressed."""
    if page.evaluate("() => getComputedStyle(document.getElementById('workflowMapModal')).display === 'none'"):
        page.click("#railMapButton")
        page.wait_for_function("() => getComputedStyle(document.getElementById('workflowMapModal')).display !== 'none'", timeout=10000)
        page.mouse.move(1200, 620)                            # off the button, onto the dimmed page right of the drawer: its tooltip would lie over the drawer
    if level:
        page.click(f"#mapLevels [data-level='{level}']")
        page.wait_for_function("(l) => document.getElementById('workflowMapModal').getAttribute('data-level') === l", arg=level, timeout=10000)
        page.mouse.move(1200, 620)
    page.wait_for_timeout(200)
    return conversation_map(page)


def steps_of(framing):
    """The steps of a framing on the record, each as its number, the step it follows, the version in use at its end, the versions it made and how many turns are its own."""
    return [(x["k"], x["from"], x["v"], x["made"], x["turns"]) for x in framing.get("steps", [])]


def architect_said(page, n):
    """Wait until the Pathfinder has replied n times in the brief on screen and the composer is the coach's again."""
    page.wait_for_function("(n) => document.querySelectorAll('#streamOutput .sp-stream > .ar-msg.arch:not(.wait)').length === n && !document.getElementById('queryInput').disabled", arg=n, timeout=30000)


def tell(page, text=None, choice=None, replies=1):
    """Say something to the Pathfinder as a coach does - type it and send it, or click a choice - and wait for its reply:
    two of them where it has the data looked up and goes on."""
    n = page.evaluate("() => document.querySelectorAll('#streamOutput .sp-stream > .ar-msg.arch:not(.wait)').length")
    if choice is not None:
        page.click(f"#streamOutput .ar-choice >> nth={choice}")
    else:
        page.fill("#queryInput", text)
        page.click("#submitQuery")
    architect_said(page, n + replies)


def month_queries(page):
    """The queries the account has used this month, as the app reports them: the hosted stand-in counts them, the self-hosted edition counts none."""
    return page.evaluate("async () => { const r = await window.authService.fetch('/api/monthly-usage'); const d = await r.json(); return (d.data || {}).queries_used || 0; }")


def composer(page):
    return page.evaluate("""() => { const q = document.getElementById('queryInput'); return { locked: q.disabled, placeholder: q.placeholder, send: document.getElementById('submitQuery').disabled,
        framing: document.body.classList.contains('ar-framing'), save: getComputedStyle(document.getElementById('saveButton')).display, position: document.getElementById('chainPosition').textContent }; }""")


def left_pane(page):
    """The left pane as the person sees it, with a turn gone back to or without (docs/BRANCH_DESIGN.md §5): the numbered turn cards in sight - each with whether
    the chain kept it from another -, how many cards the pane holds and how many of them the page's rule puts out of sight (a card in the shut fold of a
    branch's kept turns is folded, not out of sight: a closed <details> keeps its content laid out, offsetParent and all), the fold - open or shut, what
    its row says, its turns (0330) -, the hints in sight, whether the closing card is; the composer - the row of the turn gone back to, its words, and
    whether the files' menu, the mode and the Pathfinder's switch are in sight; the turn the page stands at; the arrows' count; how long the tabs' markup
    is, and the answer's text."""
    return page.evaluate("""() => { const vis = e => !!e && getComputedStyle(e).display !== 'none' && e.offsetParent !== null;
        const s = document.querySelector('#streamOutput .sp-stream'), fold = s.querySelector(':scope > .sp-kept'), folded = e => !!fold && !fold.open && fold.contains(e);
        const cards = [...s.querySelectorAll(':scope > .sp-turn[data-turn], :scope > .sp-kept > .sp-kept-body > .sp-turn[data-turn]')];
        return { turns: cards.filter(e => /^\\d+$/.test(e.getAttribute('data-turn')) && vis(e) && !folded(e)).map(e => [Number(e.getAttribute('data-turn')), e.classList.contains('kept')]),
                 cards: cards.length, hidden: cards.filter(e => !vis(e) && !folded(e)).length,
                 kept: fold ? { open: fold.open, says: [...fold.querySelector('summary').children].slice(1).map(c => c.textContent),
                                turns: [...fold.querySelectorAll('.sp-kept-body > .sp-turn[data-turn]')].map(e => Number(e.getAttribute('data-turn'))) } : null,
                 hints: [...s.querySelectorAll(':scope > .sp-hint')].filter(vis).map(e => e.textContent), done: vis(s.querySelector('.sp-done')),
                 chip: (document.getElementById('branchChip') || {}).textContent || '', words: document.getElementById('queryInput').placeholder,
                 controls: ['.attach-menu-container', '#modeSliderPopup', '#architectSwitch'].map(q => vis(document.querySelector('.left-panel ' + q))),
                 standing: BranchUI.standing(), position: document.getElementById('chainPosition').textContent,
                 tabs: document.getElementById('contentOutput').innerHTML.length, answer: ((document.querySelector('#content-answer .markdown-content') || {}).textContent || '').length }; }""")


def open_turn_map(page):
    """The Analysis map of the analysis on screen, as the person sees it: the maps drawer, its Analysis level pressed."""
    return open_maps(page, "analysis")


def turn_box(page, keep):
    """Go to the Analysis map's first box that `keep` - a JS test of (its second line, its mark) - says yes to: the box clicked, and the panel's button pressed (0333; a click on
    the box went there)."""
    page.evaluate("(keep) => { const f = eval(keep); [...document.querySelectorAll('#workflowMapModal .wf-node')].find(x => f(x.querySelector('.wf-node-chain').textContent, "
                  "(x.querySelector('.wf-node-made') || {}).textContent || '')).click(); }", keep)
    page.click("#nodeTaskContent .wf-go")
    page.wait_for_timeout(300)


def thread_run(wa, user, thread_id, run_id):
    path = os.path.join(wa, "storage", user, "threads", f"{thread_id}.json")
    return (json.load(open(path, encoding="utf-8"))["runs"] if os.path.exists(path) else {}).get(str(run_id)) or {}


def walk_architect(page, st, mod, wa, edition, user):
    """A question typed with the Pathfinder on opens its brief and runs nothing. The Pathfinder fills the brief from the question
    and asks for what is missing, one question a message; the coach answers with a click or in words, and adds lines by hand.
    With nothing left to ask the Pathfinder has the data looked up and marks what the brief rests on: a line that does not
    hold (the planted false premise), one that holds, one that cannot be checked. With the marks it proposes another
    explanation, which the coach ticks. The coach keeps the view, asks for a change in words, and changes lines by hand;
    the arrows go through the steps of the conversation, and both panes show the one on screen.
    Start analysis runs the same chain under the brief. First with a measure the
    data does not have: the analyst stops and asks. The answer, typed with the switch still on, opens a brief that starts from
    the last one; the Pathfinder takes the answer into it, the analysis runs, and its report says how the result stands
    against the brief."""
    page.evaluate("() => { handleNewConversation(); }")      # not awaited: the page goes under it (0330: a walk lost its context awaiting it)
    page.wait_for_url("**/?new=true", timeout=60000)
    page.wait_for_selector("#queryInput", state="visible", timeout=60000)
    page.app_ready()
    page.wait_for_function("() => /Ready|Local|Docker/.test(document.querySelector('#containerStatusText').textContent)", timeout=60000)
    page.set_input_files("#primaryFile", st.dataset)
    page.wait_for_selector(".primary-dataset-pill", timeout=60000)
    page.wait_for_timeout(500)
    rows0 = len(usage_rows(wa, edition, user))
    own = page.evaluate("() => document.getElementById('queryInput').placeholder")
    counted = [month_queries(page)]             # the month's queries, read as the section goes
    asks = [ask for _, ask in mod.ARCHITECT_ASKS]

    # the switch, then the question: its brief, the Pathfinder's first turn, and nothing run
    off = page.evaluate("() => document.getElementById('architectSwitch').getAttribute('aria-pressed')")
    page.click("#architectSwitch")
    page.fill("#queryInput", mod.BRIEF_QUESTION)
    page.click("#submitQuery")
    page.wait_for_selector("#content-brief .ar-brief", timeout=15000)
    architect_said(page, 1)
    counted.append(month_queries(page))         # the brief opened
    b1, c1, t1 = brief_on_screen(page), composer(page), talk_on_screen(page)
    page.click('#content-brief [data-ar="more"]')
    kinds = brief_on_screen(page)["kinds"]
    page.click('#content-brief [data-ar="more"]')
    p1 = page.evaluate("""() => ({ strip: document.querySelector('#streamOutput .sp-strip').textContent, tabs: [...document.querySelectorAll('#tabContainer .tab')].map(t => t.textContent),
        on: document.getElementById('architectSwitch').getAttribute('aria-pressed'), n: responses.length, status: responses[0].status, running: queryRunning,
        typed: document.getElementById('queryInput').value, thread: currentData.thread_id, chain: currentData.chain_id })""")
    tid, cid = p1["thread"], p1["chain"]
    rec1 = thread_run(wa, user, tid, cid)
    new1 = usage_rows(wa, edition, user)[rows0:]
    check("the Pathfinder's switch, off until it is pressed; a question typed with it on opens its brief and runs nothing: one tab - Brief - with the question as its title and, beside it, which step "
          "of the conversation is on screen: Step, 1 of 1, between its arrows, and nothing after them (the conversation's map is the maps drawer's, 0327) - the pane's strip names none. The Pathfinder takes its first turn at once: it writes what the question states - the two regimes compared - as a version of its own, and "
          "asks the first thing missing, with the two courses the question names as choices. The brief shows the parts that hold something and no other - here what is compared; + Add opens the list "
          "of the parts not there, each under its plain name, and closes again; one line says what a run on data always tests",
          off == "false" and p1["on"] == "true" and re.fullmatch(r"Pathfinder(\$\d+\.\d\d)?", p1["strip"]) and p1["tabs"] == ["Brief"] and p1["n"] == 1 and p1["status"] == "framing" and not p1["running"] and p1["typed"] == ""
          and t1["said"] == [["You", mod.BRIEF_QUESTION], ["Pathfinder", asks[0]]] and t1["choices"] == ["Switch to regime C", "Keep regime A"] and not t1["waiting"] and t1["notes"] == []
          and b1["state"] == "framing" and (b1["label"], b1["v"], b1["beside"]) == ("Step", "1 of 1", "step,step") and b1["title"] == mod.BRIEF_QUESTION and b1["compare"] == "regime C against regime A"
          and b1["changed"] == ["fixed.comparison"] and [b1[k] for k in ("decision", "thinks", "expects", "would", "measure", "period")] == [None] * 6
          and b1["asked"] == "What the Analyst will be asked" and b1["gets"] == "This is what the Analyst gets. Change any line before you start."
          and b1["always"] == "Always tested on data: chance, measurement error, how the cases were chosen." and b1["heads"] == ["What is compared"] and (b1["add"], b1["kinds"]) == ("+ Add", [])
          and kinds == ["What it is for", "What you think", "Why you think so", "What you expect to see", "What would change your mind", "Another explanation to test", "Measured by", "Period"]
          and brief_on_screen(page)["kinds"] == [] and b1["start"] == "Start analysis", (off, p1, t1, b1, kinds))
    f1 = rec1.get("framing", {})
    check("the brief is a run on the thread's record before any analysis: status framing, the question, the versions - the Pathfinder's saying it was made from the question - and the conversation, which is one step so far (0316): the question, "
          "with the Pathfinder's first turn and the version it made; its one model call "
          "is on the usage record as the Pathfinder's, under the brief's own chain; the composer is the conversation's, and there is nothing to save",
          rec1.get("status") == "framing" and rec1.get("question") == mod.BRIEF_QUESTION and rec1.get("turns") == [] and [(v["n"], v["by"], v.get("why")) for v in f1.get("versions", [])] == [(1, "person", None), (2, "architect", "question")]
          and [(t["who"], t["text"], t.get("choices"), t.get("call")) for t in f1.get("turns", [])] == [("architect", asks[0], ["Switch to regime C", "Keep regime A"], 1)] and f1.get("calls") == 1
          and steps_of(f1) == [(1, 0, 2, [1, 2], 1)] and (f1.get("step"), f1.get("tip")) == (1, 1)
          and [(r["agent"], str(r["chain_id"])) for r in new1] == [("Pathfinder", str(cid))]
          and not c1["locked"] and not c1["send"] and c1["placeholder"] == "Answer, or say what to change" and c1["framing"] and c1["save"] == "none", (rec1.get("status"), f1, new1, c1))

    # the conversation: a choice clicked, an answer typed, two lines added by hand; the last answer, and the check against the data
    tell(page, choice=0)
    b2, t2 = brief_on_screen(page), talk_on_screen(page)
    because = "C does better than A because the C plots got the most rain."      # the planted false premise: the B plots got the most
    tell(page, because)
    b3 = brief_on_screen(page)
    rain, same, green = "The C plots got the most rain.", "Each regime has the same number of plots.", "The C plots looked greener last season."
    for text in (same, green):
        brief_type(page, "rests_on.+", text)
    expects = "C yields at least 0.3 t/ha more than A."
    tell(page, expects, replies=2)
    b4, t4 = brief_on_screen(page), talk_on_screen(page)
    row4 = page.evaluate("""() => { const rows = [...document.querySelectorAll('#streamOutput .sp-stream > *')], at = rows.findIndex(x => x.classList.contains('sp-row'));
        return { n: document.querySelectorAll('#streamOutput .sp-row').length, text: [...rows[at].children].map(c => c.textContent), title: rows[at].title,
                 before: rows[at - 1].className, saved: [...rows[at + 1].children].map(c => c.textContent), savedClass: rows[at + 1].className, after: rows[at + 2].className,
                 last: at + 2 === rows.length - 1 }; }""")
    rain_fact, same_fact = "total of rainfall_mm by regime: A 100,448 · B 102,189 · C 100,570", "rows by regime: A 240 · B 240 · C 240"
    not_held = f"One line does not hold: {rain.rstrip('.')} ({rain_fact.split(': ')[1]}). Keep what you think, or change it?"
    its = [mod.ARCHITECT_PROPOSES["text"], mod.ARCHITECT_PROPOSES["shows"]]
    check("a choice clicked is the coach's answer: it is said in the pane, written into the part that was asked for - which the brief now shows, under its name - as one more version, the exchange the conversation's second step - and the next "
          "question follows - one to a message, no choices where the question names none",
          t2["said"][2:] == [["You", "Switch to regime C"], ["Pathfinder", asks[1]]] and t2["choices"] == [] and b2["v"] == "2 of 2"
          and b2["decision"] == "Switch to regime C" and b2["changed"] == ["decision"] and b2["heads"] == ["What it is for", "What is compared"], (t2, b2))
    check("an answer typed in the composer goes the same way, in the coach's words: what they think and what it rests on from one answer - a line not yet checked, with no mark",
          b3["v"] == "3 of 3" and b3["thinks"] == "C does better than A." and b3["rests"] == rain and b3["changed"] == ["thinks", "rests_on.0"] and b3["anchors"] == [[rain, "", "", False]], b3)
    check("with nothing left to ask the Pathfinder checks what the brief rests on: it says so, the data is looked up - one row in the conversation, the two things looked up, what each found on hover - the "
          "saved analyses are read - a row of their own: the one that is saved holds nothing on this, so nothing is found and the brief gains nothing - and it goes on at once, with no word from the coach. The premise planted in the answer does not hold, and the brief shows it before any analysis: the mark, and in red the numbers the data gave; a line "
          "that holds has its fact too; a line nothing loaded records cannot be checked, and says why. The answer and all the Pathfinder did with it are one step - the sixth: each line the coach added by hand was a step "
          "of its own - and the tab marks every line that step changed",
          b4["v"] == "6 of 6" and b4["changed"] == ["rests_on.0", "rests_on.1", "rests_on.2", "expects", "also_check.0"] and b4["expects"] == expects and b4["would"] is None
          and b4["anchors"] == [[rain, "does not hold", rain_fact, True], [same, "holds", same_fact, False], [green, "cannot be checked", mod.ARCHITECT_UNRECORDED, False]]
          and t4["said"] == [["You", mod.BRIEF_QUESTION], ["Pathfinder", asks[0]], ["You", "Switch to regime C"], ["Pathfinder", asks[1]], ["You", because], ["Pathfinder", asks[2]], ["You", expects],
                             ["Pathfinder", mod.ARCHITECT_CHECKING], ["Pathfinder", not_held]] and t4["prompts"] == 5 and t4["choices"] == mod.ARCHITECT_KEEP and not t4["waiting"]
          and row4["n"] == 2 and row4["text"][:3] == ["✓", "CHECK data", "2 things looked up"] and re.fullmatch(r"\d+ s", row4["text"][3]) and row4["title"] == rain_fact + "\n" + same_fact
          and row4["savedClass"] == "sp-row tool read" and row4["saved"][:3] == ["✓", "MEMORY", "nothing found · 1 saved"] and re.fullmatch(r"\d+ s", row4["saved"][3])
          and row4["before"] == "ar-msg arch" and row4["after"] == "ar-msg arch" and row4["last"], (b4, t4, row4))
    tell(page, choice=0)
    b_kept, t_kept = brief_on_screen(page), talk_on_screen(page)
    check("the coach keeps the view: nothing in the brief changes - the line stays, with its mark that it does not hold; the exchange is a step that changed nothing, so the tab marks no line "
          "as changed - and the Pathfinder says the brief is ready, and that what it proposed can be ticked",
          b_kept["v"] == "7 of 7" and b_kept["changed"] == [] and b_kept["anchors"] == b4["anchors"] and t_kept["said"][-2:] == [["You", "Keep it"], ["Pathfinder", mod.ARCHITECT_READY + mod.ARCHITECT_TICK]] and t_kept["choices"] == []
          and t_kept["prompts"] == 6, (b_kept, t_kept))
    page.click('#content-brief .ar-line[data-path="also_check.0"] .tick')
    page.wait_for_function("() => { const r = document.querySelector('#content-brief .ar-brief'); return r && JSON.parse(r.dataset.framing).versions.length === 9; }", timeout=15000)
    b_tick = brief_on_screen(page)
    check("with its marks the Pathfinder proposed another explanation, from a column the data has: in the brief as its own - its mark, what it would show - with an empty box, nothing accepted. The coach "
          "ticks it: one more version, theirs, the box ticked",
          b4["rivals"] == [its + ["unticked", "Pathfinder"]] and b_kept["rivals"] == b4["rivals"]
          and b_tick["v"] == "8 of 8" and b_tick["changed"] == ["also_check.0"] and b_tick["rivals"] == [its + ["ticked", "Pathfinder"]], (b4["rivals"], b_tick))
    tell(page, "The measure is protein content of the grain.")
    b5, t_measure = brief_on_screen(page), talk_on_screen(page)
    typed = [("would_change", "a gap under 0.1 t/ha"), ("also_check.+", "Rainfall differed between the C and A plots."), ("fixed.comparison", "regime C against regime A, within soil type")]
    for path, text in typed:
        brief_type(page, path, text)
    b9 = brief_on_screen(page)
    rec9 = thread_run(wa, user, tid, cid)
    f9 = rec9.get("framing", {})
    last = (f9.get("versions") or [{}])[-1]
    check("a change asked for in words is made, and no other; the coach's own changes follow by hand, a version and a step each, the last change marked - a part the brief did not show is added through "
          "+ Add - on top of what the Pathfinder wrote",
          b5["v"] == "9 of 9" and b5["measure"] == "protein content of the grain" and b5["changed"] == ["fixed.measure"] and b5["decision"] == "Switch to regime C"
          and b5["expects"] == expects and b5["anchors"] == b4["anchors"] and b5["rivals"] == b_tick["rivals"] and t_measure["said"][-1] == ["Pathfinder", mod.ARCHITECT_READY]
          and b9["v"] == "12 of 12" and b9["changed"] == ["fixed.comparison"] and b9["would"] == typed[0][1] and b9["compare"] == typed[2][1]
          and b9["rivals"] == [its + ["ticked", "Pathfinder"], [typed[1][1], "", "", ""]]
          and b9["thinks"] == "C does better than A." and b9["measure"] == "protein content of the grain" and b9["period"] is None
          and re.fullmatch(r"Pathfinder(\$\d+\.\d\d)?", page.inner_text("#streamOutput .sp-strip").replace("\n", "").replace(" ", "")), (b5, b9))
    arch_rows = [r for r in usage_rows(wa, edition, user)[rows0:]]
    counted.append(month_queries(page))         # seven exchanges later
    found9 = next((t.get("found", []) for t in f9.get("turns", []) if t["who"] == "check"), [])
    check("the record keeps every version with who made it and from what, the lines as the coach gave them with what the check found, and the conversation in order - the round of lookups a turn of its own, "
          "each lookup under its number with the line it was made for, the reading of the saved analyses after it; the steps of the conversation (0316) - an exchange each, with the versions it made and the turns that are its own, and each change by "
          "hand a step that holds no turn - one way, the last step in use; the run is still a brief - seven calls of the Pathfinder's, the reader's two under the same chain, and none of the "
          "analyst's",
          rec9.get("status") == "framing"
          and [(v["by"], v.get("why")) for v in f9["versions"]] == [("person", None), ("architect", "question")] + [("architect", "answer")] * 2 + [("person", None)] * 2
                                                                    + [("architect", "answer"), ("architect", "check"), ("person", None), ("architect", "answer")] + [("person", None)] * 3
          and [v["changed"] for v in f9["versions"]][2:10] == [["decision"], ["thinks", "rests_on.0"], ["rests_on.1"], ["rests_on.2"], ["expects"], ["also_check.0", "rests_on.0", "rests_on.1", "rests_on.2"],
                                                               ["also_check.0"], ["fixed.measure"]]
          and last["brief"].get("also_check") == [{"text": its[0], "shows": its[1], "source": "architect", "accepted": True}, {"text": typed[1][1]}] and f9.get("proposed") == 1
          and last["brief"].get("rests_on") == [{"text": rain, "source": "person", "mark": "does not hold", "note": rain_fact}, {"text": same, "source": "person", "mark": "holds", "note": same_fact},
                                                {"text": green, "source": "person", "mark": "cannot be checked", "note": mod.ARCHITECT_UNRECORDED}]
          and last["brief"].get("fixed") == {"comparison": typed[2][1], "measure": "protein content of the grain"}
          and [t["who"] for t in f9["turns"]] == ["architect", "person"] * 3 + ["architect", "check", "memory", "architect", "person", "architect", "person", "architect"]
          and [(t["found"], t["across"], t["of"], t["read"], t["failed"]) for t in f9["turns"] if t["who"] == "memory"] == [([], None, 1, 0, "")]
          and found9 == [{"k": 1, "about": rain, "fact": rain_fact, "ran": True}, {"k": 2, "about": same, "fact": same_fact, "ran": True}]
          and [t.get("call") for t in f9["turns"] if t["who"] == "architect"] == [1, 2, 3, 4, 5, 6, 7] and f9.get("calls") == 7
          and steps_of(f9) == [(1, 0, 2, [1, 2], 1), (2, 1, 3, [3], 2), (3, 2, 4, [4], 2), (4, 3, 5, [5], 0), (5, 4, 6, [6], 0), (6, 5, 8, [7, 8], 5), (7, 6, 8, [], 2), (8, 7, 9, [9], 0),
                               (9, 8, 10, [10], 2), (10, 9, 11, [11], 0), (11, 10, 12, [12], 0), (12, 11, 13, [13], 0)] and (f9.get("step"), f9.get("tip")) == (12, 12) and "aside" not in f9
          and [(r["agent"], str(r["chain_id"])) for r in arch_rows] == [("Pathfinder", str(cid))] * 4 + [("Memory Reader", str(cid))] * 2 + [("Pathfinder", str(cid))] * 3,
          (rec9.get("status"), f9.get("versions"), f9.get("turns"), arch_rows))
    page.click('#content-brief [data-ar="step"][data-step="-1"]')
    b8 = brief_on_screen(page)
    for _ in range(3):                          # three more: the step where the coach ticked the box, before they named the measure
        page.click('#content-brief [data-ar="step"][data-step="-1"]')
    b_at8, t_at8 = brief_on_screen(page), talk_on_screen(page)
    for _ in range(4):
        page.click('#content-brief [data-ar="step"][data-step="1"]')
    t_end = talk_on_screen(page)
    page.click('#content-brief .ar-line[data-path="decision"] [data-ar="edit"]')
    page.fill("#content-brief .ar-input", "something else")
    page.keyboard.press("Escape")
    back = brief_on_screen(page)
    f_walked = thread_run(wa, user, tid, cid).get("framing", {})
    check("the arrows go through the steps of the conversation (0316): the one before shows the comparison as the Pathfinder wrote it, with its pencils, the line that step changed marked, and "
          "Start analysis names the step - the analysis would start from the step on screen. Three steps further back, before the coach named the measure, both panes are that step's: the "
          "brief without the measure, the box just ticked, and the conversation up to there - its last message the Pathfinder's word that the brief is ready, and nothing of what was said "
          "after. Stepping alone changes nothing on the record. Forward again to the last step the conversation is whole and the button names no step; Escape leaves a line as it was",
          b8["v"] == "11 of 12" and b8["compare"] == "regime C against regime A" and b8["pens"] > 0 and b8["start"] == "Start analysis from step 11" and b8["changed"] == ["also_check.1"]
          and (b_at8["v"], b_at8["measure"], b_at8["changed"], b_at8["start"]) == ("8 of 12", None, ["also_check.0"], "Start analysis from step 8") and b_at8["rivals"] == b_tick["rivals"]
          and t_at8["said"] == t_kept["said"] and len(t_at8["said"]) == len(t_measure["said"]) - 2 and t_end["said"] == t_measure["said"]
          and back["v"] == "12 of 12" and back["start"] == "Start analysis" and back["pens"] > 0 and back["decision"] == "Switch to regime C" and back["versions"] == 13
          and "at" not in f_walked and (f_walked.get("step"), f_walked.get("tip")) == (12, 12), (b8, b_at8, t_at8["said"][-2:], back, f_walked.get("step")))
    page.click("#streamOutput .sp-stream > .ar-msg.arch .sp-prompt")
    page.wait_for_function("() => { const u = document.getElementById('userInstructions'); return u && /CONVERSATION:/.test(u.textContent); }", timeout=15000)
    read = {"system": page.inner_text("#systemInstructions"), "user": page.inner_text("#userInstructions")}
    page.evaluate("() => { const m = document.getElementById('agentInstructionsModal'); if (m) m.style.display = 'none'; const u = document.getElementById('userInstructions'); if (u) u.textContent = ''; }")
    check("what the Pathfinder read for its first message, through the message's button: its instructions, then the data's description, the question, the brief as it stood and the conversation - nothing yet",
          read["system"].startswith("You are the Pathfinder.") and read["user"].startswith("DATA:\n") and ("QUESTION:\n" + mod.BRIEF_QUESTION + "\n\nBRIEF (version 1):\ndecision: (empty)") in read["user"]
          and "fixed.comparison: (empty)" in read["user"] and "CONVERSATION:\n(nothing yet)" in read["user"] and "EARLIER" not in read["user"], (read["system"][:80], read["user"][-500:]))

    # nothing else starts from a brief not yet run - a start that was not typed, a next question's, neither; its box on the Workflow map
    page.evaluate("handleQuerySubmit({ next: { text: 'Does the lead hold?', set: 0, k: 0 } })")
    page.wait_for_timeout(300)
    held = page.evaluate("() => ({ running: queryRunning, n: responses.length, toast: document.getElementById('summaryContent').textContent })")
    page.evaluate("closePopup()")
    open_maps(page, "workflow")
    page.wait_for_selector("#workflowMapModal .wf-node", timeout=10000)
    box = page.evaluate("""() => { const n = document.querySelector('#workflowMapModal .wf-node'); return { made: (n.querySelector('.wf-node-made') || {}).textContent, notrun: n.classList.contains('wf-node--notrun'),
        buttons: n.querySelectorAll('button').length, nodes: document.querySelectorAll('#workflowMapModal .wf-node').length }; }""")
    page.evaluate("MapsUI.shut()")
    check("a brief not yet run: nothing else starts from it - a next question neither -, and the page says so; on the Workflow map it is one box, marked 'not run', with nothing "
          "on it to press",
          not held["running"] and held["n"] == 1 and "This brief has not been run" in held["toast"] and box == {"made": "not run", "notrun": True, "buttons": 0, "nodes": 1}, (held, box))

    # Start analysis: the same chain runs under the brief - and stops on its question, the measure not being in the data
    page.click('#content-brief [data-ar="start"]')
    wait_text(page, ".sp-done", "The analyst has a question for you", 180000)
    page.wait_for_function("() => !queryRunning && responses.length === 1 && !responses[0].status", timeout=60000)
    page.wait_for_timeout(400)
    a1 = page.evaluate("""() => ({ n: responses.length, chain: responses[0].chain_id, first: document.querySelector('#streamOutput .sp-stream').firstElementChild.className,
        fold: document.querySelector('#streamOutput .ar-fold summary').textContent, tabs: [...document.querySelectorAll('#tabContainer .tab')].map(t => t.textContent),
        answer: (document.getElementById('content-answer') || {}).textContent || '', rows: [...document.querySelectorAll('#streamOutput .sp-row')].length,
        checked: document.querySelectorAll('#streamOutput .ar-fold .sp-detail .sp-row.tool.read').length,
        read: [...document.querySelectorAll('#streamOutput .ar-fold .sp-detail .sp-row.tool.read')].slice(-1).map(r => [r.className].concat([...r.children].map(c => c.textContent)))[0],
        cards: [...document.querySelectorAll('#streamOutput .sp-turn[data-turn]')].map(t => t.querySelector('summary .kind').textContent) })""")
    folded = talk_on_screen(page, "#streamOutput .ar-fold .sp-detail")
    counted.append(month_queries(page))         # its analysis started and ended
    c2 = composer(page)
    page.click("#tab-brief")
    kept = brief_on_screen(page)
    asked = thread_run(wa, user, tid, cid)
    prompt1 = turn_prompt(page, 1)
    check("Start analysis runs the brief's own chain - still one chain, under the same id - with the framing folded to one row above the run, which names the step the analysis started from - the thirteenth - the conversation inside it, to be read - its last row "
          "the question's check (0313): read before the analysis started, it stands on its own, and is that thirteenth step; the analyst, held to a measure the data does not have, puts nothing in its place: it looks, then asks",
          a1["n"] == 1 and str(a1["chain"]) == str(cid) and a1["first"] == "sp-turn ar-fold" and a1["fold"].startswith("Pathfinderbrief · step 13") and a1["cards"] == ["cell", "question"]
          and len(folded["said"]) == 13 and folded["said"][0] == ["You", mod.BRIEF_QUESTION] and folded["said"][-1] == ["Pathfinder", mod.ARCHITECT_READY] and folded["choices"] == [] and folded["prompts"] == 7
          and a1["checked"] == 3 and a1["read"][:4] == ["sp-row tool read", "✓", "CHECK question", "stands on its own"] and a1["read"][5:] == ["⌘"]
          and "the data records none" in a1["answer"] and "Shall I use yield?" in a1["answer"] and a1["tabs"][0] == "Brief" and "Answer" in a1["tabs"], (a1, folded))
    check("the analyst read the brief under the question - what was agreed, what each line it rests on is worth after the check, the explanation the coach ticked with what it would show beside their own, the "
          "parts that were fixed and no line for one that was not - through its own first turn's button, the Pathfinder's calls counted apart; the run keeps the version it was started with, the question asked, every version of "
          "the framing, and the read of its question as the conversation's last turn (0313) - a step of its own, which the analysis started from (0316)",
          "QUESTION:\n" + mod.BRIEF_QUESTION + "\n\nBRIEF (agreed with the person before this run):\nWhat the answer is for: Switch to regime C\n" in prompt1
          and "Fixed before the run:\n- comparison: regime C against regime A, within soil type\n- measure: protein content of the grain\n\n" in prompt1 and "left to you" not in prompt1 and "not said" not in prompt1
          and f"What it rests on:\n- {rain} [checked against the data: does not hold - {rain_fact}]\n- {same} [checked against the data: holds - {same_fact}]\n- {green} [cannot be checked - {mod.ARCHITECT_UNRECORDED}]\n" in prompt1
          and f"Also check:\n- {its[0]}: it would show {its[1]}\n- Rainfall differed between the C and A plots.\n- chance [always]" in prompt1
          and asked.get("status") == "asked" and asked.get("brief", {}).get("version") == 13 and asked["brief"].get("fixed", {}).get("measure") == "protein content of the grain"
          and len(asked.get("framing", {}).get("versions", [])) == 13 and len(asked["framing"].get("turns", [])) == 15
          and {k: v for k, v in asked["framing"]["turns"][-1].items() if k not in ("secs", "cost")} == {"who": "reader", "missing": [], "v": 13, "call": 1} and asked["framing"].get("read") == [13]
          and steps_of(asked["framing"])[-1] == (13, 12, 13, [], 1) and (asked["framing"].get("step"), asked["framing"].get("tip")) == (13, 13)
          and [t["kind"] for t in asked.get("turns", [])] == ["cell", "ask"], (asked.get("status"), asked.get("brief"), prompt1[:400]))
    check("after the run the Brief tab stays, to be read: the step the analysis started from, no pencil, no Start analysis; the composer is the coach's own again, for the answer",
          kept["state"] == "run" and kept["v"] == "13 of 13" and kept["pens"] == 0 and not kept["start"] and kept["add"] == "" and kept["measure"] == "protein content of the grain" and kept["anchors"] == b4["anchors"]
          and kept["rivals"] == b9["rivals"]
          and not c2["locked"] and not c2["framing"]
          and c2["placeholder"] == own, (kept, c2))

    # the answer, typed with the switch still on: a brief of its own, from the last one, and the Pathfinder takes the answer into it
    page.fill("#queryInput", mod.BRIEF_ANSWER)
    page.click("#submitQuery")
    wait_text(page, "#chainPosition", "chain 2 of 2", 15000)
    page.wait_for_selector('#content-brief .ar-brief[data-state="framing"]', timeout=15000)
    architect_said(page, 1)
    counted.append(month_queries(page))         # the answer's brief opened
    f2, t5 = brief_on_screen(page), talk_on_screen(page)
    cid2 = page.evaluate("() => currentData.chain_id")
    rec_f2 = thread_run(wa, user, tid, cid2)
    v2 = rec_f2.get("framing", {}).get("versions", [{}, {}])
    check("the coach's answer, typed with the switch on, opens a brief of its own under the analysis it answers: it starts from the last brief and says so, with the answer as its title. The Pathfinder, which reads "
          "what the analyst asked, changes the part the answer settles - the measure - and nothing else, and says the brief is ready",
          f2["v"] == "1 of 1" and f2["title"] == mod.BRIEF_ANSWER and f2["decision"] == "Switch to regime C" and f2["expects"] == expects and f2["rivals"] == b9["rivals"]
          and f2["compare"] == typed[2][1] and f2["measure"] == "yield" and f2["changed"] == ["fixed.measure"] and f2["start"] and t5["said"] == [["You", mod.BRIEF_ANSWER], ["Pathfinder", mod.ARCHITECT_READY]]
          and rec_f2.get("status") == "framing" and str(rec_f2.get("parent")) == str(cid) and v2[0].get("changed") == ["from the last brief"] and v2[0]["brief"]["fixed"]["measure"] == "protein content of the grain"
          and (v2[1].get("by"), v2[1].get("why")) == ("architect", "question"), (f2, t5, rec_f2.get("parent"), v2))
    page.click("#streamOutput .sp-stream > .ar-msg.arch .sp-prompt")
    page.wait_for_function("() => { const u = document.getElementById('userInstructions'); return u && /CONVERSATION:/.test(u.textContent); }", timeout=15000)
    read2 = page.inner_text("#userInstructions")
    page.evaluate("() => { const m = document.getElementById('agentInstructionsModal'); if (m) m.style.display = 'none'; const u = document.getElementById('userInstructions'); if (u) u.textContent = ''; }")
    check("on a follow-up the Pathfinder is given the analyses the question follows: the first question, and that the analyst stopped and asked - with what it asked - then the answer as the question and the "
          "last brief as the one that stands",
          "EARLIER (the analyses this question follows, oldest first):\n[1] Q: " + mod.BRIEF_QUESTION + "\nThe analyst stopped and asked: The brief fixes the measure as protein content" in read2
          and "QUESTION:\n" + mod.BRIEF_ANSWER + "\n\nBRIEF (version 1):\ndecision: Switch to regime C\n" in read2 and "fixed.measure: protein content of the grain" in read2, read2[-900:])
    page.click("#prevResponse")
    wait_text(page, "#chainPosition", "chain 1 of 2", 10000)
    away = composer(page)
    page.click("#nextResponse")
    wait_text(page, "#chainPosition", "chain 2 of 2", 10000)
    page.wait_for_selector('#content-brief .ar-brief[data-state="framing"]', timeout=10000)
    again, home, t6 = brief_on_screen(page), composer(page), talk_on_screen(page)
    check("away from the brief and back with the arrows: on the first chain the composer is its own and the Save pill shows; back on the brief it is drawn again from its versions, with its conversation, and "
          "the composer is the conversation's",
          not away["locked"] and not away["framing"] and away["save"] != "none" and away["placeholder"] == own and not home["locked"] and home["framing"] and home["save"] == "none"
          and home["placeholder"] == "Answer, or say what to change" and again == f2 and t6 == t5, (away, home))
    page.evaluate("setMode('deep')")
    page.click('#content-brief [data-ar="start"]')
    wait_run_end(page, 2)
    page.wait_for_function("() => responses.length === 2 && !responses[1].status", timeout=60000)
    counted.append(month_queries(page))         # its analysis ran

    # the report against the brief: on the run's Brief tab, and not in the Answer (0312)
    rep = page.evaluate("""() => { const a = document.getElementById('content-answer'), tab = document.querySelector('#content-brief .ar-brief'), card = tab.querySelector('.ar-against');
        return { rows: card ? [...card.querySelectorAll('.r')].map(r => [r.querySelector('.k').textContent, r.querySelector('.t').textContent, r.querySelector('.v').textContent]) : null,
                 label: card ? card.querySelector('.label').textContent : null, heads: [...a.querySelectorAll('.markdown-content h2')].map(h => h.textContent),
                 cites: card ? card.querySelectorAll('.cite.cell').length : 0, text: a.querySelector('.markdown-content').textContent,
                 cards: [a.querySelectorAll('.ar-against').length, tab.querySelectorAll('.ar-against').length], last: tab.lastElementChild === card,
                 kept: (() => { const d = document.createElement('div'), told = x => JSON.stringify([...x.querySelectorAll('.r')].map(r => r.textContent)); d.innerHTML = tab.dataset.against || ''; return !!card && told(d) === told(card); })(),
                 raw: currentData.technicalAnswer || '',
                 done: [...document.querySelectorAll('.sp-done')].pop().textContent,
                 card: (() => { const c = [...document.querySelectorAll('.sp-done')].pop(), box = x => x.getBoundingClientRect(), t = c.querySelector('.head .title'), n = c.querySelector('.head .nums');
                     return { parts: [...c.children].map(x => x.className || x.tagName.toLowerCase()), title: t.textContent, nums: n.textContent, line: Math.abs(box(t).bottom - box(n).bottom) < 4, beside: box(n).left > box(t).right,
                              right: Math.abs(box(n).right - box(c.querySelector('.rep')).right) < 2, links: c.querySelectorAll('a').length,
                              buttons: [...c.querySelectorAll('.acts > button')].map(b => [b.textContent, b.className, getComputedStyle(b).borderTopStyle, Math.round(box(b).top)]) }; })(),
                 peek: [...document.querySelectorAll('#streamOutput .sp-row[data-cell] .out')].map(e => e.textContent).join(' | ') }; }""")
    nums = re.search(r"BRIEF_DIFF=(-?[\d.]+) BRIEF_LO=(-?[\d.]+) BRIEF_HI=(-?[\d.]+)", rep["peek"])
    d, lo, hi = (float(x) for x in nums.groups()) if nums else (None, None, None)
    want = None if d is None else ("met" if lo >= 0.3 else ("not met" if hi < 0.3 else "cannot tell"))
    seen = None if d is None else ("seen" if hi < 0.1 else ("not seen" if lo >= 0.1 else "cannot tell"))
    rows = rep["rows"] or []
    check("the report says how the result stands against the brief, and the page shows it as a card at the foot of the run's Brief tab, under How it turned out (0312; it stood in the answer): what "
          "was expected with its verdict - the one the kernel's interval gives against the 0.3 the coach expected - and what would change their mind; then a row for each Also check - the "
          "explanation the Pathfinder proposed and the coach ticked, the coach's own, and the three standing ones - 'cannot tell' marked where the report says so; the cell citations stay chips. "
          "The rows ride in the brief's own markup",
          rep["label"] == "How it turned out" and rep["cards"] == [0, 1] and rep["last"] and rep["kept"] and len(rows) == 7 and rows[0][0] == "You expected" and rows[0][2] == want and f"{d:.3f}" in rows[0][1]
          and rows[1][0] == "Would change your mind" and rows[1][2] == seen and rows[2][0] == "Also checked" and rows[2][1].startswith(f"{its[0]}: the gap is ") and f"{d:.3f} within soil type" in rows[2][1]
          and rows[3][1].startswith("Rainfall differed between the C and A plots: mean rainfall was")
          and [r[0] for r in rows[3:]] == ["", "", "", ""] and [r[1].split(":")[0] for r in rows[4:]] == ["chance", "measurement error", "how the cases compared came to be chosen"]
          and [r[2] for r in rows[2:]] == ["", "", "", "cannot tell", ""] and rep["cites"] >= 4, (rows, want, seen, rep["peek"]))
    said = [r[1].split(":")[0] for r in rows[2:]]        # how each check's line opens: the words that would give the part away
    check("the answer is the analyst's own without the part (0312: the answer is what goes to other people): the opening says what the result means for the decision, Did not fit keeps its heading, "
          "and nothing of the part is left - no heading, no card, none of its lines - on the tab and in the copy the page keeps for the toggle",
          "For the decision - Switch to regime C - " in rep["text"] and "Did not fit" in rep["heads"] and "Against the brief" not in rep["heads"] and len(said) == 5
          and not any(x in rep["text"] or x in rep["raw"] for x in ["Against the brief", "How it turned out", "Would change their mind", "ar-against"] + [s + ":" for s in said])
          and "Replay reproduced" in rep["done"], (rep["heads"], rep["done"][:200], said, rep["text"][:600]))
    card = rep["card"]
    check("the closing card (0313, the product owner's choice of three mockups): its title, and on the same line, beside it and out to the card's right, the run's numbers - turns, cells, cost, time, a "
          "dot between each; then what was reproduced, the line that nothing was reached, and one row of what can be done next: Next questions and Code trace, two buttons alike, side by side, in that "
          "order. No link to a tab and no arrow: the tabs are the way to the answer and to the brief",
          card["parts"][:4] == ["head", "rep ok", "reaches quiet", "acts"] and card["title"] == "Run complete" and bool(re.fullmatch(r"\d+(?: of \d+)? turns? · \d+ cells?(?: \([^)]*\))?(?: · \d+ plots?)? · \$\d+\.\d\d · (?:\d+ min )?[\d.]+ s", card["nums"]))
          and card["line"] and card["beside"] and card["right"] and card["links"] == 0 and "→" not in rep["done"] and "Simplified" not in rep["done"] and "Brief" not in rep["done"]
          and [b[0] for b in card["buttons"]] == ["Next questions", "Code trace"] and [b[1] for b in card["buttons"]] == ["sp-act sp-next", "sp-act sp-codemap"]
          and [b[2] for b in card["buttons"]] == ["solid", "solid"] and card["buttons"][0][3] == card["buttons"][1][3], card)
    page.click("#tab-answer")
    page.wait_for_selector("#content-answer .simplified-summary-btn:not(.loading)", timeout=15000)
    page.evaluate("() => { window.__printed = []; window.print = () => { window.__printed.push(document.getElementById('pdf-print-container').textContent); }; }")
    printed = lambda n: (page.click("#content-answer .pdf-export-btn"), page.wait_for_function("(n) => window.__printed.length === n", arg=n, timeout=20000),      # noqa: E731
                         page.wait_for_function("() => !document.getElementById('pdf-print-container')", timeout=10000), page.evaluate("() => window.__printed[window.__printed.length - 1]"))[3]
    paper = printed(1)
    walk_simplify(page, wa, edition, user)
    plain = page.evaluate("() => ({ text: document.querySelector('#content-answer .content-body').textContent, cards: document.querySelectorAll('#content-answer .ar-against').length, "
                          "wrote: currentData.simplifiedAnswer || '', tab: document.querySelectorAll('#content-brief .ar-against .r').length })")
    paper_plain = printed(2)
    page.click("#content-answer .simplified-summary-btn")
    page.wait_for_function("() => currentData.summaryViewMode === 'technical'", timeout=5000)
    again = page.evaluate("() => ({ text: document.querySelector('#content-answer .content-body').textContent, cards: document.querySelectorAll('#content-answer .ar-against').length, "
                          "tab: document.querySelectorAll('#content-brief .ar-against .r').length })")
    gone = lambda text: not any(x in text for x in ["Against the brief", "How it turned out", "Would change their mind", "You expected"] + [s + ":" for s in said])      # noqa: E731
    check("the plain-language version is the answer without the part too (0312): the rewrite keeps the part under its heading, and the page cuts it where it shows the answer - no card, no heading, "
          "none of its lines; toggled back, the technical answer has none either, and the card on the Brief tab stood through both. What the PDF button hands the printer is the answer as its tab "
          "holds it, in either version: the report's opening, and not a word of the part",
          "## Against the brief" in plain["wrote"] and plain["cards"] == 0 and gone(plain["text"]) and "Did not fit" in plain["text"] and plain["tab"] == 7
          and again["cards"] == 0 and gone(again["text"]) and "For the decision - Switch to regime C - " in again["text"] and again["tab"] == 7
          and "For the decision - Switch to regime C - " in paper and gone(paper) and "Did not fit" in paper and gone(paper_plain) and "Did not fit" in paper_plain and paper != paper_plain,
          (plain["text"][:400], plain["wrote"][:300], again["text"][:200], paper[:400], paper_plain[:400]))
    page.click("#tab-brief")
    page.wait_for_function("() => document.getElementById('content-brief').classList.contains('active')", timeout=5000)
    ran2 = brief_on_screen(page)
    turned = lambda: page.evaluate("""() => { const r = document.querySelector('#content-brief .ar-brief'), c = r.querySelector('.ar-against');      // noqa: E731
        return [r.querySelector('.ar-ver b').textContent, c ? getComputedStyle(c).display : '', c ? c.querySelectorAll('.r').length : 0, !!r.dataset.against, c ? Math.round(c.getBoundingClientRect().width) > 300 : false]; }""")
    under2 = turned()
    chip = page.evaluate("""() => { const c = document.querySelector('#content-brief .ar-against .cite.cell'), s = c ? getComputedStyle(c) : null;
        return c ? [c.textContent, s.display, s.borderTopLeftRadius, s.borderTopStyle, s.cursor] : null; }""")
    page.click('#content-brief .ar-against .cite.cell')
    page.wait_for_selector("#codeMapModal .cm-diag .cm-node.result, #codeMapModal .cm-pane.step", timeout=15000)
    mapped = page.evaluate("() => ({ open: document.getElementById('codeMapModal').style.display === 'flex', kicker: (document.querySelector('#codeMapModal .cm-panel .cm-kicker span') || {}).textContent || '' })")
    page.keyboard.press("Escape")
    page.wait_for_function("() => document.getElementById('codeMapModal').style.display === 'none'", timeout=5000)
    page.click('#content-brief [data-ar="step"][data-step="-1"]')
    page.wait_for_function("() => document.querySelector('#content-brief .ar-ver b').textContent === '1 of 2'", timeout=5000)
    under1 = turned()
    page.click('#content-brief [data-ar="step"][data-step="1"]')
    page.wait_for_function("() => document.querySelector('#content-brief .ar-ver b').textContent === '2 of 2'", timeout=5000)
    check("the Brief tab after the run, read by the coach (0312): under the brief the analysis ran under, the card of how it turned out shows at the tab's foot, a grid across it. A citation "
          "in it is the chip it was in the answer - it looks like one, and a click opens the code trace on its cell. The arrow back shows the step before - the last step was the question's "
          "read, which changed nothing - with the same brief, so the card stands under it too (0316); the arrow forward shows the last step again, from the tab's own markup",
          under2 == ["2 of 2", "grid", 7, True, True] and under1 == ["1 of 2", "grid", 7, True, True] and turned() == under2
          and bool(chip) and re.fullmatch(r"cell \d+", chip[0]) and chip[1:] == ["inline-block", "8px", "solid", "pointer"] and mapped["open"] and chip[0] in mapped["kicker"].lower(),
          (under2, under1, turned(), chip, mapped))
    done2 = thread_run(wa, user, tid, cid2)
    prompt2 = turn_prompt(page, 1)
    check("the Brief tab holds the brief the run was started with, to be read: the step it started from - the question's read, which changed no line - with the measure as the Pathfinder changed "
          "it; the record keeps that version on the run, with what the report said against it and the one result it said did not fit",
          ran2["state"] == "run" and ran2["v"] == "2 of 2" and ran2["measure"] == "yield" and ran2["changed"] == [] and ran2["pens"] == 0 and not ran2["start"]
          and done2.get("status") == "answered" and done2.get("brief", {}).get("version") == 2 and done2["brief"]["fixed"]["measure"] == "yield"
          and done2.get("brief_outcome", {}).get("stated") is True and done2["brief_outcome"].get("expected") == want and done2["brief_outcome"].get("would_change") == seen
          and len(done2["brief_outcome"].get("checks", [])) == 5 and len(done2["brief_outcome"].get("did_not_fit", [])) == 1 and done2["brief_outcome"]["did_not_fit"][0].startswith(mod.NEXT_MISFIT + ": ")
          and "BRIEF (agreed with the person before this run):" in prompt2 and "- measure: yield\n" in prompt2, (ran2, done2.get("brief_outcome"), prompt2[:300]))

    # a chain kept before 0312: its answer holds the card, its Brief tab none - made here from the chain as the page keeps it, shown again, and put back as it was
    kept_old = page.evaluate("""async () => { const e = responses[currentResponseIndex], was = { contentOutput: e.contentOutput, technicalAnswer: e.technicalAnswer };
        const d = document.createElement('div'); d.innerHTML = e.contentOutput;
        const tab = d.querySelector('#content-brief .ar-brief'), card = tab.querySelector('.ar-against'), body = d.querySelector('#content-answer .markdown-content');
        const rows = () => [...document.querySelectorAll('#content-brief .ar-against .r')].map(r => r.querySelector('.t').textContent);
        const before = rows();
        card.querySelector('.label').textContent = 'Against the brief'; tab.removeAttribute('data-against');
        body.insertBefore(card, [...body.querySelectorAll('h2')].find(h => h.textContent === 'Did not fit'));
        e.contentOutput = d.innerHTML; e.technicalAnswer = body.outerHTML;
        const old = { answer: d.querySelectorAll('#content-answer .ar-against').length, tab: d.querySelectorAll('#content-brief .ar-against').length, rides: tab.hasAttribute('data-against') };
        loadResponseContent(e);
        await new Promise(r => setTimeout(r, 600));
        const a = document.getElementById('content-answer'), t = document.querySelector('#content-brief .ar-brief'), c = t.querySelector('.ar-against');
        const shown = { answer: a.querySelectorAll('.ar-against').length, text: a.querySelector('.markdown-content').textContent, raw: currentData.technicalAnswer || '', tab: t.querySelectorAll('.ar-against').length,
                        label: c ? c.querySelector('.label').textContent : '', last: t.lastElementChild === c, rides: t.hasAttribute('data-against'), same: JSON.stringify(rows()) === JSON.stringify(before),
                        chips: c ? c.querySelectorAll('.cite.cell').length : 0, heads: [...a.querySelectorAll('.markdown-content h2')].map(h => h.textContent) };
        Object.assign(e, was); loadResponseContent(e);
        await new Promise(r => setTimeout(r, 600));
        return { old, shown, back: [document.querySelectorAll('#content-answer .ar-against').length, rows().length, JSON.stringify(rows()) === JSON.stringify(before)] }; }""")
    check("a chain kept from before 0312, shown again: its answer held the card and its Brief tab none. The card leaves the answer - on the tab and in the copy kept for the toggle - and stands at the "
          "foot of the chain's Brief tab under How it turned out, its rows and their chips as they were, and rides in the brief's markup from then on; Did not fit keeps its place in the answer",
          kept_old["old"] == {"answer": 1, "tab": 0, "rides": False}
          and (kept_old["shown"]["answer"], kept_old["shown"]["tab"], kept_old["shown"]["label"], kept_old["shown"]["last"], kept_old["shown"]["rides"], kept_old["shown"]["same"]) == (0, 1, "How it turned out", True, True, True)
          and kept_old["shown"]["chips"] >= 4 and "Did not fit" in kept_old["shown"]["heads"] and "ar-against" not in kept_old["shown"]["raw"]
          and not any(x in kept_old["shown"]["text"] for x in ["Against the brief", "You expected", "Would change your mind"]) and kept_old["back"] == [0, 7, True], kept_old)
    # a closing card kept before 0313 - its numbers in a grid, a row of links with the code trace's button last, the Next questions button under them - shown again, and put back
    kept_card = page.evaluate("""async () => { const e = responses[currentResponseIndex], was = e.streamOutput;
        const d = document.createElement('div'); d.innerHTML = e.streamOutput;
        const c = [...d.querySelectorAll('.sp-done')].pop(), chain = c.querySelector('.sp-codemap').dataset.chain, tele = c.querySelector('.sp-telemetry'), old = document.createElement('div');
        old.className = 'sp-done';
        old.innerHTML = '<div class="title">Run complete</div><div class="grid"><span>Turns <b>2</b></span><span>Cells <b>1</b></span><span>Cost <b>$0.05</b></span><span>Time <b>2.6 s</b></span></div>' +
            '<div class="rep ok">✓ Replay reproduced.</div><div class="reaches quiet"><span class="h">No reaches outside the data</span></div>' +
            '<div class="links"><a href="#">Answer →</a><a href="#">Brief →</a><a href="#">Simplified →</a><a href="#">Investigation →</a><button class="sp-codemap" data-chain="' + chain + '">Code trace →</button></div>' +
            '<div class="nq-open"><button type="button" class="sp-next" data-nq="open" title="Questions that could follow this analysis">Next questions</button></div>';
        if (tele) old.appendChild(tele.cloneNode(true));
        c.replaceWith(old); e.streamOutput = d.innerHTML;
        loadResponseContent(e);
        await new Promise(r => setTimeout(r, 400));
        const now = [...document.querySelectorAll('#streamOutput .sp-done')].pop(), box = x => x.getBoundingClientRect(), t = now.querySelector('.head .title'), n = now.querySelector('.head .nums');
        const shown = { parts: [...now.children].map(x => x.className || x.tagName.toLowerCase()), links: now.querySelectorAll('a').length, arrows: /→/.test(now.textContent), nums: n ? n.textContent : '',
                        line: !!t && !!n && Math.abs(box(t).bottom - box(n).bottom) < 4 && box(n).left > box(t).right, chain: (now.querySelector('.acts .sp-codemap') || { dataset: {} }).dataset.chain === chain,
                        buttons: [...now.querySelectorAll('.acts > button')].map(b => [b.textContent, getComputedStyle(b).borderTopStyle, Math.round(box(b).top)]) };
        e.streamOutput = was; loadResponseContent(e);
        await new Promise(r => setTimeout(r, 400));
        return { shown, back: [...[...document.querySelectorAll('#streamOutput .sp-done')].pop().querySelectorAll('.acts > button')].map(b => b.textContent) }; }""")
    kc = kept_card["shown"]
    check("a closing card kept from before 0313, shown again, comes to today's shape: its title and its numbers on one line; no link and no arrow; one row of what can be done next - Next questions "
          "and Code trace, two buttons alike, side by side, the code trace's with its chain; the telemetry last",
          kc["parts"] == ["head", "rep ok", "reaches quiet", "acts"] + (["sp-telemetry"] if "sp-telemetry" in kc["parts"] else []) and kc["links"] == 0 and not kc["arrows"] and kc["line"] and kc["chain"]
          and kc["nums"].startswith("Turns 2") and [b[0] for b in kc["buttons"]] == ["Next questions", "Code trace"] and [b[1] for b in kc["buttons"]] == ["solid", "solid"]
          and kc["buttons"][0][2] == kc["buttons"][1][2] and kept_card["back"] == ["Next questions", "Code trace"], kept_card)

    # the Workflow map: one box to a question, each saying how it was made; a typed question with the switch off runs at once
    open_maps(page, "workflow")
    page.wait_for_selector("#workflowMapModal .wf-node", timeout=10000)
    boxes = page.evaluate("() => [...document.querySelectorAll('#workflowMapModal .wf-node')].map(n => [(n.querySelector('.wf-node-made') || {}).textContent || '', n.classList.contains('wf-node--notrun'), n.querySelectorAll('button').length])")
    page.evaluate("MapsUI.shut()")
    page.click("#architectSwitch")
    page.fill("#queryInput", "How many plots are there?")
    page.click("#submitQuery")
    wait_text(page, "#chainPosition", "chain 3 of 3", 60000)
    wait_run_end(page, 3)
    plain = page.evaluate("""() => ({ tabs: [...document.querySelectorAll('#tabContainer .tab')].map(t => t.textContent), fold: !!document.querySelector('#streamOutput .ar-fold'), card: !!document.querySelector('#contentOutput .ar-against'),
        on: document.getElementById('architectSwitch').getAttribute('aria-pressed'), done: [...document.querySelectorAll('.sp-done')].pop().textContent })""")
    third = thread_run(wa, user, tid, page.evaluate("() => currentData.chain_id"))
    counted.append(month_queries(page))         # a plain question ran
    steps = [b - a for a, b in zip(counted, counted[1:])]
    by_chain = {}
    for r in usage_rows(wa, edition, user)[rows0:]:
        by_chain.setdefault(str(r["chain_id"]), []).append(r["agent"])
    check("the Workflow map: two questions, two boxes - a Pathfinder run and its analysis share one - each marked Pathfinder, nothing on either to press (0330: the code trace's way in "
          "left the boxes); the switch off again, a typed question runs at once, "
          "as before: no brief on the page or on the run. On the usage record each framed chain holds the Pathfinder's calls, the one call that read its question before the analysis (0313) and its analysis' "
          "own, under the one chain; the plain one holds no call of the Pathfinder's",
          boxes == [["Pathfinder", False, 0], ["Pathfinder", False, 0]] and plain["on"] == "false" and "Brief" not in plain["tabs"] and not plain["fold"] and not plain["card"]
          and "Brief" not in plain["done"] and third.get("status") == "answered" and third.get("brief") == {} and third.get("framing") == {}
          and by_chain.get(str(cid), [])[:10] == ["Pathfinder"] * 4 + ["Memory Reader"] * 2 + ["Pathfinder"] * 3 + ["Question check"] and "Pathfinder" not in by_chain.get(str(cid), [])[9:]
          and "Question check" not in by_chain.get(str(cid), [])[10:] and len(by_chain.get(str(cid), [])) > 10
          and by_chain.get(str(cid2), [])[:2] == ["Pathfinder", "Question check"] and "Pathfinder" not in by_chain.get(str(cid2), [])[1:] and len(by_chain.get(str(cid2), [])) > 2
          and all("Pathfinder" not in v for k, v in by_chain.items() if k not in (str(cid), str(cid2))), (boxes, plain, third.get("brief"), by_chain))
    check("a framed question is one query of the month's: counted when its brief opens - not at each exchange with the Pathfinder, and not again when its analysis starts; a plain question counts when it runs "
          "(the self-hosted edition counts none)",
          steps == ([1, 0, 0, 1, 0, 1] if edition == "hosted" else [0] * 6), (counted, steps))
    walk_next_questions(page, mod, wa, edition, user, tid, cid2)
    return tid, cid2
