

def walk_tutor(page, mod, wa, edition, user):
    """The Pathfinder as a tutor (2026-11-17), with nothing loaded. A bare request: the Pathfinder says what could be looked at, in a message of several lines with choices. It then words the
    question, and its wording is the question at once: the box on the Brief tab shows it as one more version, and a row of the conversation says so; a wording the coach gives goes the same
    way, and a question the Pathfinder writes among the brief's parts is not kept. The coach steps back to an earlier step with the arrow and goes on from it: another way, with nothing of the way left in what
    the Pathfinder reads. The conversation's map shows both ways (0316): the coach goes to the end of the one that was left, goes on from there, comes back, and goes on by hand. The
    analysis then runs under what was agreed and nothing else: with no data there are no standing checks, and the report is not asked how it stands against a brief that expects nothing. A
    question that follows it opens a brief with what the answer was for; the Pathfinder has the saved analyses read, opens the report of the analysis before and speaks from it; told to build
    on it, it brings that analysis into the brief. On every reply of that follow-up the Pathfinder is given the report of the analysis before, whole (0395); asked to show the figures, it
    describes two, and the model that drafts them is given the code of the analysis before."""
    page.evaluate("() => { handleNewConversation(); }")
    page.wait_for_url("**/?new=true", timeout=60000)
    page.wait_for_selector("#queryInput", state="visible", timeout=60000)
    page.app_ready()
    page.wait_for_function("() => /Ready|Local|Docker/.test(document.querySelector('#containerStatusText').textContent)", timeout=60000)
    if page.evaluate("() => document.getElementById('architectSwitch').getAttribute('aria-pressed')") != "true":
        page.click("#architectSwitch")
    page.fill("#queryInput", mod.TUTOR_QUESTION)
    page.click("#submitQuery")
    page.wait_for_selector("#content-brief .ar-brief", timeout=15000)
    architect_said(page, 1)
    tid, cid = page.evaluate("() => [currentData.thread_id, currentData.chain_id]")
    wording = mod.TUTOR_QUESTION + ", season by season"
    read_of = lambda button, mark: (page.click(button),      # noqa: E731 - the prompt behind a button: opened, read once it holds `mark`, and shut
                                    page.wait_for_function("(mark) => { const u = document.getElementById('userInstructions'); return u && u.textContent.includes(mark); }", arg=mark, timeout=15000),
                                    page.inner_text("#userInstructions"),
                                    page.evaluate("() => { const m = document.getElementById('agentInstructionsModal'); if (m) m.style.display = 'none'; const u = document.getElementById('userInstructions'); if (u) u.textContent = ''; }"))[2]
    read_last = lambda: read_of("#streamOutput .sp-stream > .ar-msg.arch .sp-prompt >> nth=-1", "CONVERSATION:")      # noqa: E731
    t0, b0 = talk_on_screen(page), brief_on_screen(page)
    lines = page.evaluate("() => { const m = document.querySelector('#streamOutput .sp-stream > .ar-msg.arch:not(.wait)'), who = m.querySelector('.who').getBoundingClientRect().height;"
                          " return [getComputedStyle(m).whiteSpace, Math.round((m.getBoundingClientRect().height - m.querySelector('.ar-choices').getBoundingClientRect().height - who) / 19.5)]; }")
    rows0 = len(usage_rows(wa, edition, user))
    tell(page, choice=0)
    t1, b1, rec1 = talk_on_screen(page), brief_on_screen(page), thread_run(wa, user, tid, cid)
    asked1 = page.evaluate("() => responses[currentResponseIndex].queryText")
    v1 = rec1.get("framing", {}).get("versions", [])
    check("a bare request: the Pathfinder says what could be looked at, in a message of several lines with choices; the conversation shows the message as written, line for line, and the brief "
          "stands at its one version, under the question as it was asked. The coach picks one, and the Pathfinder words the question: its wording is the question at once - in the box on the Brief "
          "tab, marked as changed, as version 2, a version of the Pathfinder's made from the answer - and the run's question on the record; a row under the Pathfinder's message says the question "
          "was updated, and at which step. Nothing waits to be taken, and no button takes it: one call was made",
          t0["said"] == [["You", mod.TUTOR_QUESTION], ["Pathfinder", mod.TUTOR_FIRST]] and t0["choices"] == mod.TUTOR_CHOICES and lines[0] == "pre-wrap" and lines[1] >= 4 and t0["notes"] == []
          and (b0["v"], b0["title"], b0["heads"], b0["asked"]) == ("1 of 1", mod.TUTOR_QUESTION, [], "What the Analyst will be asked")
          and t1["said"][-2:] == [["You", mod.TUTOR_CHOICES[0]], ["Pathfinder", mod.ARCHITECT_BACK]] and t1["choices"] == mod.ARCHITECT_YES
          and t1["notes"] == [["QUESTION", "updated", "step 2", "ar-msg arch", ""]] and (b1["v"], b1["title"], b1["changed"]) == ("2 of 2", wording, ["question"])
          and rec1.get("question") == wording and asked1 == wording and page.evaluate("() => document.querySelectorAll('.ar-wording, .ar-use').length") == 0
          and [(v["by"], v.get("why"), v["changed"], v["brief"]["question"]) for v in v1] == [("person", None, [], mod.TUTOR_QUESTION), ("architect", "answer", ["question"], wording)]
          and len(usage_rows(wa, edition, user)) == rows0 + 1, (t0, lines, b0, t1["said"][-2:], t1["notes"], b1, rec1.get("question"), v1))
    own = "Plot regime C beside regime A"
    tell(page, mod.ARCHITECT_OWN + own)
    t2, b2, rec2 = talk_on_screen(page), brief_on_screen(page), thread_run(wa, user, tid, cid)
    check("a wording the coach gives: the Pathfinder gives it as its own, and it is the question at once - one more version, and a row to each wording, under the message that gave it; the "
          "conversation still opens on the question as it was asked",
          t2["said"][0] == ["You", mod.TUTOR_QUESTION] and t2["said"][-2:] == [["You", mod.ARCHITECT_OWN + own], ["Pathfinder", mod.ARCHITECT_BACK]]
          and t2["notes"] == [["QUESTION", "updated", "step 2", "ar-msg arch", "ar-msg you"], ["QUESTION", "updated", "step 3", "ar-msg arch", ""]]
          and (b2["v"], b2["title"], b2["changed"]) == ("3 of 3", own, ["question"]) and rec2.get("question") == own, (t2["said"][-2:], t2["notes"], b2, rec2.get("question")))

    # the arrow back to step 2, and the coach goes on from it: another way (0316)
    rows2 = len(usage_rows(wa, edition, user))
    page.click('#content-brief [data-ar="step"][data-step="-1"]')
    b3, t3 = brief_on_screen(page), talk_on_screen(page)
    stepped = [len(usage_rows(wa, edition, user)), thread_run(wa, user, tid, cid).get("framing", {}).get("step")]
    tell(page, choice=0)
    t4, b4, rec4 = talk_on_screen(page), brief_on_screen(page), thread_run(wa, user, tid, cid)
    read4 = read_last()
    f4 = rec4.get("framing", {})
    check("the arrow back (0316): step 2 of 3 is on screen, and both panes are that step's - the first wording in the box, with its pencil; the conversation up to there, its last message the "
          "Pathfinder's question whether that is meant, with its choices to click again, and nothing of the wording the coach gave after; Start analysis names the step. Nothing went to the "
          "server. What the coach does next goes on from the step on screen: they click a choice, and the exchange is a step that follows step 2 - another way, and its third step. The "
          "Pathfinder reads the question and the brief as they stood at step 2 and the conversation up to there: not a word of the step that was left, and no word that the coach went back. Its "
          "reply changes nothing, so no version is made: version 2 is the one in use - on the record, in the box - and its question is the run's. The record keeps the step that was left, "
          "with what was said in it, set aside",
          (b3["v"], b3["title"], b3["start"], b3["changed"]) == ("2 of 3", wording, "Start analysis from step 2", ["question"]) and b3["pens"] > 0 and stepped == [rows2, 3]
          and t3["said"] == t1["said"] and t3["choices"] == mod.ARCHITECT_YES and t3["notes"] == t1["notes"]
          and t4["said"] == t1["said"] + [["You", mod.ARCHITECT_YES[0]], ["Pathfinder", mod.ARCHITECT_WRITTEN]] and t4["notes"] == [["QUESTION", "updated", "step 2", "ar-msg arch", "ar-msg you"]]
          and (b4["v"], b4["title"], b4["start"], b4["changed"]) == ("3 of 3", wording, "Start analysis", [])
          and rec4.get("question") == wording and f4.get("at") == 2 and len(f4.get("versions", [])) == 3
          and steps_of(f4) == [(1, 0, 1, [1], 1), (2, 1, 2, [2], 2), (3, 2, 3, [3], 2), (4, 2, 2, [], 2)] and (f4.get("step"), f4.get("tip")) == (4, 4)
          and list(f4.get("aside", {})) == ["3"] and [t.get("text") for t in f4["aside"]["3"].get("turns", [])] == [mod.ARCHITECT_OWN + own, mod.ARCHITECT_BACK]
          and not any(t.get("who") == "version" for t in f4.get("turns", []))
          and f"QUESTION:\n{wording}\n(first asked as: {mod.TUTOR_QUESTION})\n\nBRIEF (version 2):" in read4
          and f"Pathfinder: {mod.ARCHITECT_BACK}\n(the question was written as: {wording})\n(choices offered: " in read4 and f"\nPerson: {mod.ARCHITECT_YES[0]}\n\nReply with the JSON object." in read4
          and own not in read4 and "went to version" not in read4,
          (b3, stepped, t3["said"][-2:], t4["said"][-2:], t4["notes"], b4["v"], rec4.get("question"), f4.get("at"), steps_of(f4), f4.get("aside"), read4[-600:]))
    tell(page, mod.ARCHITECT_UNREAD)
    b5, t5, rec5 = brief_on_screen(page), talk_on_screen(page), thread_run(wa, user, tid, cid)
    read = read_last()
    check("a question the Pathfinder writes among the brief's parts is not kept: the brief and the run's question stand. The Pathfinder reads the question as it stands, with how it was first asked, "
          "the wording under the message that gave it - and, nothing being loaded, that there is no data",
          (b5["v"], b5["title"], rec5.get("question")) == ("4 of 4", wording, wording) and mod.ARCHITECT_UNREAD_WORDING not in json.dumps(rec5)
          and f"QUESTION:\n{wording}\n(first asked as: {mod.TUTOR_QUESTION})\n\nBRIEF (version 2):" in read and read.startswith("DATA:\n(no dataset attached")
          and f"Pathfinder: {mod.ARCHITECT_BACK}\n(the question was written as: {wording})\n(choices offered: " in read and "not taken yet" not in read and own not in read,
          (b5["v"], b5["title"], rec5.get("question"), read[:300]))

    # the conversation's map (0316; the maps drawer's Pathfinding level, 0327): a box to a step; the way that was left is there to go back to, and to go on from
    cut = lambda text: text if len(text) <= 30 else text[:27] + "..."      # noqa: E731 - what a box says, as the map's drawing cuts it
    open_map = lambda: (open_maps(page, "pathfinding"), page.wait_for_selector("#workflowMapModal .wf-node", timeout=10000))      # noqa: E731
    shut_map = lambda: page.wait_for_function("() => getComputedStyle(document.getElementById('workflowMapModal')).display === 'none'", timeout=5000)      # noqa: E731
    rows_m, rec_m = len(usage_rows(wa, edition, user)), thread_run(wa, user, tid, cid)
    open_map()
    m0 = conversation_map(page)
    page.hover("#workflowMapModal .wf-node >> nth=4")      # the open box under the pointer: what the foot said from the first (0332)
    m_on = conversation_map(page)
    page.hover("#workflowMapModal .wf-node >> nth=2")
    m_over = conversation_map(page)
    page.hover("#workflowMapModal .map-drawer-head")       # the pointer off the boxes
    m_rest = conversation_map(page)
    page.click("#workflowMapModal .wf-node >> nth=2")
    m_picked = conversation_map(page)              # the box picked: the panel holds it, and nothing has gone anywhere
    page.click("#nodeTaskContent .wf-go")
    shut_map()
    b_left, t_left = brief_on_screen(page), talk_on_screen(page)
    open_map()
    m_left = conversation_map(page)                # opened again: the step now on screen is the open box
    page.click("#workflowMapModal .workflow-close")
    shut_map()
    quiet_m = [len(usage_rows(wa, edition, user)) == rows_m, thread_run(wa, user, tid, cid) == rec_m]
    check("the conversation's map (0316; 0327): the maps drawer, its Pathfinding level pressed, holds the conversation's map - the level lit, saying how many steps and where they branch - "
          "with no box of the thread's own on it; the Analysis level is greyed, the brief not being run. A box to a step, joined to the step it follows: on it what the coach said - the question as it was asked on the first - and under it what the step changed. The "
          "step on screen is the open box and the way to it is lit; the step that was left is faint. The panel on the right of the map (0333) says from the first what the step on screen is, as the pointer over "
          "its box has it (0332). Under the pointer a box lights its own way, and the panel says which step it is as the arrows would count it, its tags - on screen, the parts it changed -, "
          "what was said there, what it follows and what follows it, and the Pathfinder's reply, whole (0330), with a button that goes there; the pointer gone, "
          "the way to the step on screen is lit again. A click on the box picks it, and the panel holds it; its button shuts the drawer, and both panes are that step's: the wording the coach gave in the box, the conversation of the way "
          "that was left - and nothing of the way taken since. Opened again, the map has that step open, its way lit and the other way faint, and its panel says what that step is; its cross "
          "shuts it. Its head is the drawer's one head: the switch, then zoom, full screen and the close on one line - nothing on the map. "
          "Nothing went to the server, and the record is as it was",
          m0["open"] and (m0["title"], m0["sub"], m0["says"], m0["foot_go"]) == ("Pathfinding", "5 steps · 1 branch", mod.ARCHITECT_UNREAD, None) and bool(re.fullmatch(r"Step \d+", m0["foot_head"]))
          and m0["foot_tags"][:1] == ["on screen"] and [m0[k] for k in ("foot_head", "foot_tags", "says", "rows")] == [m_on[k] for k in ("foot_head", "foot_tags", "says", "rows")]
          and m0["rows"][:2] == [["Follows", "step 3"], ["Followed by", "none"]]
          and re.fullmatch(r"Workflow\d+ / Chain \d+ / Pathfinding5\* \| Analysis-", m0["switch"]) and list(m0["off"]) == ["analysis"]
          and re.fullmatch(r"Chain \d+ has no turns to go back to", m0["off"]["analysis"]) and m0["head"] == map_head()
          and m0["boxes"] == [[cut(mod.TUTOR_QUESTION), "your question"], [cut(mod.TUTOR_CHOICES[0]), "question"], [cut(mod.ARCHITECT_OWN + own), "question"], [cut(mod.ARCHITECT_YES[0]), ""],
                              [cut(mod.ARCHITECT_UNREAD), ""]]
          and (m0["on"], m0["lit"], m0["thread"], m0["synthesis"]) == ([5], [1, 2, 4, 5], 0, None)
          and m_over["lit"] == [1, 2, 3, 5] and (m_over["foot_head"], m_over["foot_tags"], m_over["foot_go"], m_over["says"]) == ("Step 3", ["question"], "Go to step 3", mod.ARCHITECT_OWN + own)
          and m_over["rows"] == [["Follows", "step 2"], ["Followed by", "none"], ["Pathfinder", mod.ARCHITECT_BACK]]
          and [m_picked[k] for k in ("open", "on", "foot_head", "foot_go")] == [True, [5], "Step 3", "Go to step 3"]
          and m_rest["lit"] == [1, 2, 4, 5] and m_rest["on"] == [5]
          and (b_left["v"], b_left["title"], b_left["start"]) == ("3 of 3", own, "Start analysis") and t_left["said"] == t2["said"] and t_left["notes"] == t2["notes"] and t_left["choices"] == mod.ARCHITECT_YES
          and (m_left["on"], m_left["lit"], m_left["foot_head"], m_left["foot_tags"], m_left["foot_go"], m_left["says"], m_left["rows"]) == ([3], [1, 2, 3], "Step 3", ["on screen", "question"], None, m_over["says"], m_over["rows"])
          and quiet_m == [True, True], (m0, m_on, m_over, m_picked, m_rest["lit"], b_left["v"], b_left["title"], t_left["said"][-2:], m_left, quiet_m))
    tell(page, choice=0)                         # at the end of the way that was left: the coach takes the wording after all
    t_on, b_on, f_on = talk_on_screen(page), brief_on_screen(page), thread_run(wa, user, tid, cid).get("framing", {})
    read_on = read_last()
    open_map()
    m1 = conversation_map(page)
    page.click("#workflowMapModal .wf-node >> nth=4")       # and back to the step they had come from
    page.click("#nodeTaskContent .wf-go")
    shut_map()
    b_home, t_home = brief_on_screen(page), talk_on_screen(page)
    check("the way that was left, gone on from (0316): the coach answers at its end, and the exchange is a step that follows it - the Pathfinder reads the wording the coach gave as the "
          "question, the brief as it stood there and that way's conversation, with nothing of the other way. The map then has six steps, the new one open at the end of its way and the other "
          "way faint. The step the coach had come from gone to - picked, its button pressed -, and both panes are that step's again: its question, its conversation. On the record the step in use is still the last one "
          "spoken from: a step looked at is put in use by what is said or changed next",
          t_on["said"] == t2["said"] + [["You", mod.ARCHITECT_YES[0]], ["Pathfinder", mod.ARCHITECT_WRITTEN]] and (b_on["v"], b_on["title"]) == ("4 of 4", own)
          and steps_of(f_on)[-1] == (6, 3, 3, [], 2) and (f_on.get("step"), f_on.get("tip")) == (6, 6) and sorted(f_on.get("aside", {})) == ["4", "5"] and "at" not in f_on
          and f"QUESTION:\n{own}\n(first asked as: {mod.TUTOR_QUESTION})\n\nBRIEF (version 3):" in read_on and mod.ARCHITECT_UNREAD not in read_on
          and (m1["sub"], m1["on"], m1["lit"]) == ("6 steps · 1 branch", [6], [1, 2, 3, 6]) and m1["boxes"][5] == [cut(mod.ARCHITECT_YES[0]), ""]
          and (b_home["v"], b_home["title"], b_home["start"]) == ("4 of 4", wording, "Start analysis") and t_home["said"] == t5["said"]
          and thread_run(wa, user, tid, cid).get("framing", {}).get("step") == 6,
          (t_on["said"][-2:], b_on["v"], steps_of(f_on), f_on.get("aside", {}).keys(), read_on[:300], m1, b_home["v"], b_home["title"]))

    # the branch button on the Pathfinder's cards (0325): the way to a step with no map opened
    card_buttons = lambda: page.evaluate("""() => { const box = e => e.getBoundingClientRect(), mid = e => box(e).top + box(e).height / 2;
        return [...document.querySelectorAll('#streamOutput .ar-msg.arch')].map(m => { const b = m.querySelector('.sp-branch'), p = m.querySelector('.sp-prompt'), who = m.querySelector('.who');
            return b ? { says: b.title, lit: b.classList.contains('on'), green: getComputedStyle(b).borderTopColor === getComputedStyle(m).borderLeftColor,
                         before: box(b).right <= box(p).left, level: Math.abs(mid(b) - mid(p)) < 1 && box(b).height === box(p).height && Math.abs(box(b).width - box(p).width) < 1,
                         head: box(b).top >= box(who).top - 1 && box(b).bottom <= box(who).bottom + 1 && box(p).right <= box(who).right + 1 && box(who).right - box(p).right < 2 } : null; }); }""")      # noqa: E731
    plain = lambda n: {"says": f"Branch from step {n}", "lit": False, "green": False, "before": True, "level": True, "head": True}      # noqa: E731
    rows_c, cards0 = len(usage_rows(wa, edition, user)), card_buttons()
    page.click("#streamOutput .ar-msg.arch >> nth=1 >> .sp-branch")
    page.wait_for_function("() => document.querySelector('#content-brief .ar-ver b').textContent === '2 of 4'", timeout=10000)
    page.hover("#tab-brief")                                                 # the pointer off the card: a button under it is green too
    b_card, t_card, cards1 = brief_on_screen(page), talk_on_screen(page), card_buttons()
    page.click("#streamOutput .ar-msg.arch >> nth=1 >> .sp-branch")       # lit: the end of the way again
    page.wait_for_function("() => document.querySelector('#content-brief .ar-ver b').textContent === '4 of 4'", timeout=10000)
    page.hover("#tab-brief")
    b_whole, t_whole = brief_on_screen(page), talk_on_screen(page)
    check("the branch button on the Pathfinder's cards (0325): while the brief is not yet run, the Pathfinder's card of every step of the way but its end has one - the Git branch mark, in "
          "the card's head before the button of its prompt, level with it and of its size, the prompt's at the head's end - saying its step. A click, and both panes are that step's: "
          "the conversation ends at that card, whose button is lit in the Pathfinder's green, and the tab is the brief as it stood there. A click on the lit button brings the end of "
          "the way back. Nothing went to the server",
          cards0 == [plain(1), plain(2), plain(3), None]
          and cards1 == [plain(1), dict(plain(2), lit=True, green=True)] and (b_card["v"], b_card["start"]) == ("2 of 4", "Start analysis from step 2") and t_card["said"] == t_home["said"][:4]
          and (b_whole["v"], b_whole["title"], b_whole["start"]) == ("4 of 4", wording, "Start analysis") and t_whole["said"] == t_home["said"] and card_buttons() == cards0
          and len(usage_rows(wa, edition, user)) == rows_c and thread_run(wa, user, tid, cid).get("framing", {}).get("step") == 6,
          (cards0, cards1, b_card["v"], b_card["start"], t_card["said"][-1:], b_whole["v"]))

    # what was agreed, and nothing else: two lines the coach adds by hand, at the step on screen, then the analysis - with nothing loaded
    what_for, period = "I want to see the two side by side.", "the 2025 season"
    brief_type(page, "decision", what_for)
    b_one, f_one = brief_on_screen(page), thread_run(wa, user, tid, cid).get("framing", {})
    brief_type(page, "fixed.period", period)
    b6 = brief_on_screen(page)

    # the question's check (0313): the coach words the question so that it points to an analysis the Analyst is not given. Start analysis has it read first - nothing runs, the Pathfinder
    # words it again - and the next Start runs at once
    pointed = wording + ", " + mod.COLD_POINTER
    brief_type(page, "question", pointed)
    rows_c, said_c = len(usage_rows(wa, edition, user)), page.evaluate("() => document.querySelectorAll('#streamOutput .sp-stream > .ar-msg.arch:not(.wait)').length")
    page.evaluate("""() => { window.__checking = null;
        const watch = new MutationObserver(() => {
            const row = document.querySelector('#streamOutput .sp-stream > .sp-row.pending');
            if (!row) return;
            watch.disconnect();
            const input = document.getElementById('queryInput');
            window.__checking = { row: [...row.children].map(c => c.textContent).filter(Boolean), hold: [input.disabled, input.placeholder], running: queryRunning };
        });
        watch.observe(document.body, { childList: true, subtree: true }); }""")
    page.evaluate("setMode('deep')")
    page.click('#content-brief [data-ar="start"]')
    architect_said(page, said_c + 1)
    checking = page.evaluate("() => window.__checking")
    b7, t7, rec7 = brief_on_screen(page), talk_on_screen(page), thread_run(wa, user, tid, cid)
    f7 = rec7.get("framing", {})
    row7 = page.evaluate("""() => { const rows = [...document.querySelectorAll('#streamOutput .sp-stream > .sp-row.tool.read')].filter(r => r.children[1].textContent === 'CHECK question'), r = rows[rows.length - 1];
        const out = r && r.children[2];
        return r ? { n: rows.length, cls: r.className, text: [...r.children].map(c => c.textContent), under: r.nextElementSibling ? r.nextElementSibling.className : '',
                     whole: out.scrollWidth <= out.clientWidth + 1 && getComputedStyle(out).whiteSpace === 'normal' } : null; }""") or {}
    page.click("#streamOutput .sp-stream > .sp-row.tool.read .sp-prompt[data-agent='Question check'] >> nth=-1")
    page.wait_for_function("() => { const u = document.getElementById('userInstructions'); return u && /QUESTION:/.test(u.textContent); }", timeout=15000)
    given7 = page.inner_text("#userInstructions")
    page.evaluate("() => { const m = document.getElementById('agentInstructionsModal'); if (m) m.style.display = 'none'; const u = document.getElementById('userInstructions'); if (u) u.textContent = ''; }")
    page.wait_for_timeout(200)
    used7 = [r["agent"] for r in usage_rows(wa, edition, user)[rows_c:]]
    held7 = page.evaluate("() => ({ running: queryRunning, n: responses.length, status: responses[0].status, input: [document.getElementById('queryInput').disabled, document.getElementById('queryInput').placeholder] })")
    check("the question's check (0313): the coach words the question so that it points to an analysis the Analyst is not given, and presses Start analysis. The question is read first - a row says "
          "so, the composer is held and says why - by a reader given what the Analyst will be given: the data's word that nothing is loaded, the question, the brief as agreed. Nothing runs: the "
          "conversation holds the read - the words the Analyst cannot place, greyed and whole: the row wraps -, with its seconds and the button to what the reader was given - and under it the Pathfinder's reply, which "
          "took them out: its wording is one more version, the question in the box and the run's. The record keeps the read as a turn, lists both versions as read, and the usage record holds "
          "the two calls, each under its name",
          checking == {"row": ["CHECKING THE QUESTION"], "hold": [True, "The question is being read as the Analyst will read it"], "running": False}
          and held7 == {"running": False, "n": 1, "status": "framing", "input": [False, "Answer, or say what to change"]} and rec7.get("status") == "framing"
          and row7.get("n") == 1 and row7.get("cls") == "sp-row tool read skipped ar-unplaced" and row7["text"][:3] == ["–", "CHECK question", f"the Analyst cannot place “{mod.COLD_POINTER}”"]
          and row7["whole"]
          and re.fullmatch(r"\d+ s", row7["text"][3]) and row7["text"][4:] == ["⌘"] and row7["under"] == "ar-msg arch"
          and t7["said"][-1] == ["Pathfinder", mod.ARCHITECT_PLACED] and t7["notes"][-1][:2] == ["QUESTION", "updated"]
          and (b7["v"], b7["title"], b7["start"]) == ("8 of 8", wording, "Start analysis") and rec7.get("question") == wording
          and [(v["by"], v["changed"], v["brief"]["question"]) for v in f7.get("versions", [])][5:] == [("person", ["question"], pointed), ("architect", ["question"], wording)]
          and [t["who"] for t in f7.get("turns", [])][-2:] == ["reader", "architect"]
          and {k: v for k, v in f7["turns"][-2].items() if k not in ("secs", "cost")} == {"who": "reader", "missing": [mod.COLD_POINTER], "v": 6, "call": 1} and f7.get("read") == [6, 7]
          and used7 == ["Question check", "Pathfinder"]
          and given7.startswith("DATA:\n(no dataset attached") and given7.rstrip().endswith("Reply with the JSON object.")
          and f"\n\nQUESTION:\n{pointed}\n\nBRIEF (agreed with the person before this run):\nWhat the answer is for: {what_for}\nFixed before the run:\n- period: {period}\n\nReply with" in given7,
          (checking, held7, row7, t7["said"][-1], t7["notes"][-1:], b7["v"], b7["title"], f7.get("read"), f7.get("turns", [])[-2:], used7, given7[-500:]))
    rows_s = len(usage_rows(wa, edition, user))
    page.click('#content-brief [data-ar="start"]')
    wait_run_end(page, 1)
    page.wait_for_function("() => responses.length === 1 && !responses[0].status", timeout=60000)
    prompt = turn_prompt(page, 1)
    ran = thread_run(wa, user, tid, cid)
    rep = page.evaluate("""() => { const a = document.getElementById('content-answer');
        return { card: !!document.querySelector('#contentOutput .ar-against') || !!document.querySelector('#content-brief .ar-brief[data-against]'),
                 heads: [...a.querySelectorAll('.markdown-content h2')].map(h => h.textContent), text: a.querySelector('.markdown-content').textContent }; }""")
    page.click("#tab-brief")
    kept = brief_on_screen(page)
    check("a line the coach adds by hand goes on from the step on screen too (0316): added through + Add at the step they came back to, it is one more version - the fourth - made on the brief "
          "that stood there, with its question, and a step that follows that one; the last version is the one in use again, and the next line makes the fifth. The analysis of a brief with "
          "nothing loaded: the Analyst is asked the question of the version the coach went on from, "
          "and reads under it what was agreed and nothing else - what the answer is for, the period that was fixed - with no line for a part that was not said, none for a part left to it, and "
          "none of the checks a run on data makes: the brief shows no such line either. The brief expects nothing, so the report is not asked how it stands against it: no such part, no card, "
          "and no line that says the brief was left unanswered; what did not fit keeps its heading. The Brief tab, read after the run, shows the parts the Analyst got and no other",
          (b_one["v"], b_one["title"], b_one["decision"], b_one["start"]) == ("5 of 5", wording, what_for, "Start analysis") and "at" not in f_one
          and steps_of(f_one)[-1] == (7, 5, 4, [4], 0) and (f_one.get("step"), f_one.get("tip")) == (7, 7) and sorted(f_one.get("aside", {})) == ["3", "6"]
          and [(v["by"], v["brief"]["question"]) for v in f_one.get("versions", [])][2:] == [("architect", own), ("person", wording)]
          and (b6["v"], b6["decision"], b6["period"], b6["measure"], b6["always"]) == ("6 of 6", what_for, period, None, "") and b6["heads"] == ["What it is for", "Period"]
          and f"\n\nQUESTION:\n{wording}\n\nBRIEF (agreed with the person before this run):\nWhat the answer is for: {what_for}\nFixed before the run:\n- period: {period}\n\nYOUR NOTE" in prompt
          and not any(w in prompt for w in ("[always]", "not said", "left to you")) and prompt.startswith("DATA:\n(no dataset attached")
          and ran.get("status") == "answered" and ran.get("question") == wording and ran.get("brief") == {"decision": what_for, "fixed": {"period": period}, "question": wording, "version": 7}
          and ran.get("brief_outcome", {}).get("stated") is False and "does not say how the result stands against the brief" not in ran.get("report", "")
          and not rep["card"] and "Against the brief" not in rep["heads"] and "Did not fit" in rep["heads"] and mod.BARE_DONE in rep["text"]
          and kept["state"] == "run" and kept["heads"] == ["What it is for", "Period"] and (kept["decision"], kept["period"], kept["measure"], kept["thinks"]) == (what_for, period, None, None)
          and (kept["gets"], kept["always"], kept["add"]) == ("", "", ""), (b_one, b6, prompt[:700], ran.get("brief"), ran.get("brief_outcome"), rep["heads"], kept))

    folded = talk_on_screen(page, "#streamOutput .ar-fold .sp-detail")
    fold_head = page.evaluate("() => document.querySelector('#streamOutput .ar-fold summary .kind').textContent")
    kept_way = ran.get("framing", {})
    check("what the run keeps of a conversation that branched (0316): the way to the step it started from, and nothing of the way that was left. The fold above the run names that step - the "
          "eighth of its way - and holds that way's conversation: not the wording the coach gave and then left. On the record the framing's conversation is that way's too - what a later "
          "question may open, and what is remembered of the analysis once it is saved - and the steps of the other way are set aside, with what was said in them",
          fold_head == "brief · step 8" and folded["said"][:4] == t1["said"] and [mod.ARCHITECT_OWN + own] not in [x[1:] for x in folded["said"]] and len(folded["said"]) == 9
          and own not in json.dumps(kept_way.get("turns")) and (kept_way.get("step"), kept_way.get("tip")) == (10, 10) and sorted(kept_way.get("aside", {})) == ["3", "6"]
          and [t.get("text") for t in kept_way["aside"]["3"]["turns"]] == [mod.ARCHITECT_OWN + own, mod.ARCHITECT_BACK] and steps_of(kept_way)[-1] == (10, 9, 7, [7], 2),
          (fold_head, folded["said"], steps_of(kept_way), list(kept_way.get("aside", {}))))
    fold7 = page.evaluate("""() => [...document.querySelectorAll('#streamOutput .ar-fold .sp-detail .sp-row.tool.read')].filter(r => r.children[1].textContent === 'CHECK question').map(r => r.children[2].textContent)""")
    check("Start analysis again (0313): the version the Pathfinder left runs at once - a read holds a start up once: no call of the question check's is made, and the analysis' own calls follow. "
          "What the reader was given is how the Analyst's own first prompt begins, the question apart; the conversation folded above the run keeps the read",
          "Question check" not in [r["agent"] for r in usage_rows(wa, edition, user)[rows_s:]] and len(usage_rows(wa, edition, user)) > rows_s
          and prompt.startswith(given7.rstrip()[:-len("Reply with the JSON object.")].rstrip().replace(pointed, wording) + "\n\nYOUR NOTE")
          and fold7 == [f"the Analyst cannot place “{mod.COLD_POINTER}”"] and ran.get("framing", {}).get("read") == [6, 7] and len(ran.get("framing", {}).get("versions", [])) == 7,
          ([r["agent"] for r in usage_rows(wa, edition, user)[rows_s:]][:4], prompt[:400], given7[:400], fold7, ran.get("framing", {}).get("read")))

    # a question that follows it, the switch still on: the brief starts from what the answer was for; a reading, a part opened, an analysis built on
    report = (thread_run(wa, user, tid, cid).get("report") or "").strip()
    opens = re.sub(r"^#+ *", "", report.splitlines()[0]) if report else ""
    page.fill("#queryInput", mod.FOLLOW_QUESTION)
    page.click("#submitQuery")
    wait_text(page, "#chainPosition", "chain 2 of 2", 15000)
    page.wait_for_selector('#content-brief .ar-brief[data-state="framing"]', timeout=15000)
    architect_said(page, 3)
    f1, t5, s5 = brief_on_screen(page), talk_on_screen(page), saved_on_screen(page)
    cid2 = page.evaluate("() => currentData.chain_id")
    recf = thread_run(wa, user, tid, cid2).get("framing", {})
    pane = page.evaluate("() => [...document.querySelectorAll('#streamOutput .sp-stream > *')].map(x => x.classList.contains('sp-row') ? [...x.children].map(c => c.textContent) : x.className)")
    read2 = read_last()
    saved_n = recf.get("saved") or 0
    check("a question that follows the analysis, typed with the switch on: its brief starts from what the last answer was for and says so - the period fixed for the question before is not in it. "
          "The Pathfinder has the saved analyses read on a follow-up too - their row, the analyses found listed under it, and it goes on at once - then opens the report of the analysis before: a "
          "row that says what was read and how long it is, and again it goes on at once, and speaks from what it read. The record keeps the reading and the part opened as turns of the "
          "conversation - of the part its name, never its text",
          recf.get("versions", [{}])[0] == {"n": 1, "by": "person", "changed": ["from the last brief"], "brief": {"decision": what_for, "question": mod.FOLLOW_QUESTION}}
          and f1["decision"] == what_for and f1["period"] is None and f1["title"] == mod.FOLLOW_QUESTION
          and [t["who"] for t in recf.get("turns", [])] == ["architect", "memory", "architect", "opened", "architect"]
          and recf["turns"][3] == {"who": "opened", "what": "report", "label": "the report", "chars": len(report)} and "## Did not fit" in report and "## Did not fit" not in json.dumps(recf)
          and t5["said"] == [["You", mod.FOLLOW_QUESTION], ["Pathfinder", mod.ARCHITECT_LOOKING], ["Pathfinder", mod.ARCHITECT_OPENING], ["Pathfinder", mod.ARCHITECT_OPENED + opens]]
          and t5["choices"] == mod.ARCHITECT_BUILD and len(pane) == 7 and pane[2][:2] == ["✓", "MEMORY"] and pane[3] == "ar-found" and pane[5] == ["✓", "READ", "the report", f"{len(report):,} characters"]
          and [pane[k] for k in (1, 4, 6)] == ["ar-msg arch"] * 3 and len(s5["left"]) >= 1 and [it["asked"] for it in s5["right"]] == [it["asked"] for it in s5["left"]]
          and s5["built"] == [] and s5["boxes"] == 0, (recf.get("versions", [{}])[0], [t["who"] for t in recf.get("turns", [])], t5, pane, s5))
    check("what the Pathfinder read for the message it wrote from the report: the analysis before in a few lines, with what there is to open - not its report, which it is given (0395) - and a line "
          "to each of its cells; that report as it was written up, whole, in a block of its own after them; that no reading can be made again before the coach has spoken; what it opened, "
          "named in the conversation; and the part it opened, whole, in a block of its own under the conversation",
          f"EARLIER (the analyses this question follows, oldest first):\n[1] Q: {wording}\nFound: " in read2 and "\nTo open: its conversation, its cells:\n[cell 1] " in read2      # the prompt's dialog drops a line's indent
          and f"\n\nLAST REPORT (of [1] under EARLIER, as written up):\n{report.splitlines()[0]}\n" in read2 and read2.index("LAST REPORT (of [1]") < read2.index("\n\nSAVED: ") and read2.count("## Did not fit") == 2
          and f"\n\nSAVED: {saved_n} (no reading can be made now: they were read since the person last spoke)\n\nQUESTION:\n{mod.FOLLOW_QUESTION}\n" in read2 and saved_n >= 1
          and f"Pathfinder: {mod.ARCHITECT_OPENING}\nOpened: the report\n\nOPENED (in view until the person next speaks):\n--- the report ---\n{report.splitlines()[0]}\n" in read2
          and "## Did not fit" in read2.split("OPENED (in view")[-1] and read2.rstrip().endswith("Reply with the JSON object."), read2[-1200:])
    tell(page, choice=0)
    f2, t6, s6 = brief_on_screen(page), talk_on_screen(page), saved_on_screen(page)
    last6 = (thread_run(wa, user, tid, cid2).get("framing", {}).get("versions") or [{}])[-1]
    read3 = read_last()
    first = s5["left"][0] if s5["left"] else {}
    check("'Build on it', the coach's word: the Pathfinder names the analysis, and the brief builds on it - a version of its own, made from the answer: Builds on, with View and a cross, and the tag "
          "under the brief - so the Analyst will get its passages and can open it. The part the Pathfinder opened is no longer in what it reads: the coach has spoken since, and the "
          "conversation says only that it was opened - the report of the analysis before still stands in its own block, once (0395)",
          t6["said"][-2:] == [["You", mod.ARCHITECT_BUILD[0]], ["Pathfinder", mod.ARCHITECT_BUILT]] and f2["changed"] == ["builds"] and s6["built"] == [{**first, "cross": True}]
          and [it["tag"] for it in s6["right"]] == ["built on"] + [""] * (len(s6["right"]) - 1) and len(s6["right"]) == len(s5["right"]) and s6["boxes"] == 0
          and (last6.get("by"), last6.get("why")) == ("architect", "answer") and {(x["thread"], x["run"]) for x in last6.get("brief", {}).get("saved", [])} == {tuple(first.get("view") or ())}
          and all(x.get("accepted") is True for x in last6.get("brief", {}).get("saved", []))
          and "OPENED (" not in read3 and "\nOpened: the report\n" in read3 and read3.count("## Did not fit") == 1
          and f"\n\nLAST REPORT (of [1] under EARLIER, as written up):\n{report.splitlines()[0]}\n" in read3, (t6["said"][-2:], f2["changed"], s6, last6, read3[-500:]))

    # the figures of the follow-up (0395): the model that drafts them is given the code of the analysis before - and that of the saved analysis the brief builds on
    tell(page, mod.ARCHITECT_SHOW)
    page.wait_for_function("() => document.querySelectorAll('#content-brief .ar-fig.drawn .plot svg').length === 2", timeout=30000)
    drafted = read_of('#streamOutput .sp-stream > .sp-row .sp-prompt[data-agent="Draft"]', "FIGURES TO DRAW:")
    fold = lambda text: " ".join(text.split())      # noqa: E731 - the prompt's dialog drops a line's indent
    cells_before = [t for t in thread_run(wa, user, tid, cid).get("turns", []) if t.get("kind") == "cell" and t.get("cell_no") is not None]
    rec_f = thread_run(wa, user, tid, cid2).get("framing", {})
    code_of = drafted.split("THE ANALYSES THE QUESTION FOLLOWS:")[-1].split("A SAVED ANALYSIS THE QUESTION BUILDS ON:")[0]
    check("the figures of a question that follows an analysis (0395): asked to show them, the Pathfinder describes two and a draft of each is drawn. The model that drafts was given, after the "
          "figures in words, the code of the analysis the question follows - each of its cells under its number, off the thread's record - and then that of the saved analysis the brief builds "
          "on: a figure they drew is drafted the way they drew it",
          [t["who"] for t in rec_f.get("turns", [])][-3:] == ["person", "architect", "draft"] and len((rec_f.get("turns") or [{}])[-1].get("drawn", [])) == 2
          and drafted.startswith(f"QUESTION:\n{mod.FOLLOW_QUESTION}\n\nFIGURES TO DRAW:\n1. ") and "\n\nTHE ANALYSES THE QUESTION FOLLOWS:\n--- cell " in drafted and len(cells_before) >= 1
          and all(f"--- cell {t['cell_no']}" in code_of and fold(t["code"]) in fold(code_of) for t in cells_before)
          and "\n\nA SAVED ANALYSIS THE QUESTION BUILDS ON:\n" in drafted and drafted.index("THE ANALYSES THE QUESTION FOLLOWS:") < drafted.index("A SAVED ANALYSIS THE QUESTION BUILDS ON:")
          and drafted.rstrip().endswith("Reply with the cell."), (drafted[:1800], [t["who"] for t in rec_f.get("turns", [])][-3:], [t.get("cell_no") for t in cells_before]))
