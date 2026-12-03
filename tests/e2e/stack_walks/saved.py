

# ---- the saved analyses in the Pathfinder (docs/ARCHITECT_DESIGN.md §3.7): the helpers of its section ----
def saved_on_screen(page):
    """The saved analyses the readings found, as the coach sees them: under a reading's row in the conversation an analysis to a line - the day and what was asked then, View; under the brief
    each in full - its passages, the reader's notes, the tag of one the brief builds on; in the brief the analyses it builds on, each with View and its cross. Whether anything of it can be
    ticked, and whether a button has them read."""
    return page.evaluate("""() => { const r = document.querySelector('#content-brief .ar-brief'), text = (l, c) => (l.querySelector(c) || {}).textContent || '';
        const view = l => { const b = l.querySelector('[data-ar="open"]'); return b ? [b.dataset.thread, b.dataset.run] : null; };
        const item = full => it => Object.assign({ asked: text(it, '.q'), view: view(it), label: text(it, '[data-ar="open"]') },
            full ? { tag: text(it, '.tag'), quotes: [...it.querySelectorAll('.qt')].map(x => x.textContent), notes: [...it.querySelectorAll('.why')].map(x => x.textContent) } : {});
        return { left: [...document.querySelectorAll('#streamOutput .sp-stream > .ar-found .it')].map(item(false)), right: [...r.querySelectorAll('.ar-memory .it')].map(item(true)),
                 head: text(r, '.ar-memory h3'), note: text(r, '.ar-memory .note'),
                 built: [...r.querySelectorAll('.ar-built')].map(l => ({ asked: text(l, '.tx'), view: view(l), label: text(l, '[data-ar="open"]'), cross: !!l.querySelector('[data-ar="unbuild"]') })),
                 boxes: document.querySelectorAll('#streamOutput .ar-found .tick, #content-brief .ar-memory .tick, #content-brief .ar-built .tick').length,
                 look: !!document.querySelector('[data-ar="look"]') }; }""")


def saved_row(page):
    """The last row of the conversation, as the coach sees it: its marks, its parts, what it shows on hover, whether the analyses found are listed under it, and the message that follows."""
    return page.evaluate("""() => { const rows = [...document.querySelectorAll('#streamOutput .sp-stream > .sp-row')], r = rows[rows.length - 1];
        const list = r.nextElementSibling && r.nextElementSibling.classList.contains('ar-found') ? r.nextElementSibling : null, next = (list || r).nextElementSibling;
        return { n: rows.length, cls: r.className, text: [...r.children].map(c => c.textContent), title: r.title, found: !!list, after: next ? next.className : '' }; }""")


def as_written(iso):
    """A day as the page writes it: 2026-03-02 -> 2 Mar 2026."""
    return f"{int(iso[8:10])} {'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()[int(iso[5:7]) - 1]} {iso[:4]}" if re.fullmatch(r"\d{4}-\d{2}-\d{2}", iso or "") else iso


def walk_saved(page, st, mod, wa, edition, user, tid, cid2):
    """The analysis a brief started is saved, and a question it bears on is framed in a workflow of its own. The Pathfinder is told how many analyses are saved; with nothing left to ask it has
    them read. A row of the conversation says how far the reading is, then what it found; the analyses found are listed under the row and, in full, under the brief - to read: nothing is ticked.
    The coach views one whole, then answers the Pathfinder - build on that one - and the brief says which analysis it builds on. A second reading, asked for in words, is skipped. The coach
    leaves the analysis out with its cross, goes back one step with the arrow and starts the analysis from there: the Analyst receives the passage of the analysis built on, and no other."""
    storage = os.path.join(wa, "storage", user)
    page.click("#prevResponse")
    page.click("#prevResponse")
    wait_text(page, "#chainPosition", "chain 2 of 4", 10000)
    page.click("#saveButton")
    page.wait_for_selector("#saveMenu", state="visible", timeout=10000)
    page.click("#saveMenu .it[data-act='favourite']")
    page.wait_for_function("() => (responses[currentResponseIndex] || {}).bookmark_type === 'individual' && document.getElementById('saveButton').classList.contains('saved')", timeout=30000)
    mem = kept_memory(storage, lambda v: any(r["run"] == str(cid2) and "picked" in r["marks"] for r in v["runs"]))
    kept = {r["run"]: r for r in mem["runs"] if r["thread"] == str(tid)}
    first = lambda report: re.split(r"(?<=[.!?])\s", next(ln for ln in report.splitlines() if ln.strip() and not ln.startswith("#")), maxsplit=1)[0]      # a report's opening sentence
    framed, later = kept.get(str(cid2), {}), next((r for r in kept.values() if r["question"].startswith("Is regime C above regime A on ")), {})
    quote, other = first(framed.get("report", "-")), first(later.get("report", "-"))
    day, data = framed.get("when", "")[:10], framed.get("data", {}).get("name", "")

    # a question the saved analysis bears on, in a workflow of its own: three answers, and nothing left to ask
    page.evaluate("() => { handleNewConversation(); }")
    page.wait_for_url("**/?new=true", timeout=60000)
    page.wait_for_selector("#queryInput", state="visible", timeout=60000)
    page.app_ready()
    page.wait_for_function("() => /Ready|Local|Docker/.test(document.querySelector('#containerStatusText').textContent)", timeout=60000)
    page.set_input_files("#primaryFile", st.dataset)
    page.wait_for_selector(".primary-dataset-pill", timeout=60000)
    page.wait_for_timeout(500)
    rows0 = len(usage_rows(wa, edition, user))
    page.click("#architectSwitch")
    page.fill("#queryInput", mod.SAVED_QUESTION)
    page.click("#submitQuery")
    page.wait_for_selector("#content-brief .ar-brief", timeout=15000)
    architect_said(page, 1)
    tid3, cid = page.evaluate("() => [currentData.thread_id, currentData.chain_id]")
    page.click("#streamOutput .sp-stream > .ar-msg.arch .sp-prompt")
    page.wait_for_function("() => { const u = document.getElementById('userInstructions'); return u && /CONVERSATION:/.test(u.textContent); }", timeout=15000)
    told = page.inner_text("#userInstructions")
    page.evaluate("() => { const m = document.getElementById('agentInstructionsModal'); if (m) m.style.display = 'none'; const u = document.getElementById('userInstructions'); if (u) u.textContent = ''; }")
    before = saved_on_screen(page)
    tell(page, choice=1)
    tell(page, "skip")
    page.evaluate("""() => { window.__savedRows = []; const pane = document.getElementById('streamOutput');
        new MutationObserver(records => records.forEach(m => m.addedNodes.forEach(n => {
            const row = n.nodeType !== 1 ? null : n.matches('.sp-row.pending') ? n : n.querySelector('.sp-row.pending');
            const text = row ? [...row.children].map(c => c.textContent).filter(Boolean).join(' · ') : '';
            if (text && window.__savedRows[window.__savedRows.length - 1] !== text) window.__savedRows.push(text);
        }))).observe(pane, { childList: true, subtree: true }); }""")
    tell(page, "skip", replies=2)
    live, row, b1, t1, s1 = page.evaluate("() => window.__savedRows"), saved_row(page), brief_on_screen(page), talk_on_screen(page), saved_on_screen(page)
    f1 = thread_run(wa, user, tid3, cid).get("framing", {})
    m1 = next((t for t in f1.get("turns", []) if t["who"] == "memory"), {})
    mine = next((k for k, it in enumerate(s1["right"]) if it["view"] == [str(tid), str(cid2)]), 0)      # where the framed analysis stands among the two found
    asked = [mod.BRIEF_ANSWER, later.get("question")] if mine == 0 else [later.get("question"), mod.BRIEF_ANSWER]
    line = {"asked": f"{as_written(day)} · {mod.BRIEF_ANSWER}", "view": [str(tid), str(cid2)], "label": "View"}
    check("a saved analysis is memory, and the Pathfinder is told how many there are: SAVED, above the question, in what it read for its first message. With nothing left to ask - the coach skipped two "
          "parts - it says that it is looking, and the saved analyses are read: a row of the conversation says that memory is being searched (0311) and how many the second model has read, with Skip; done, "
          "the row says how many analyses were found and how many of the saved ones were read, the passages a line each on hover with what was found across them, and under the row stand the "
          "analyses found, a line each - the day, what was asked then, View. The Pathfinder goes on at once: the brief is ready, and which analysis to build on - a choice to each, and one for none",
          str(cid2) in kept and framed.get("marks") == ["picked"] and framed.get("question") == mod.BRIEF_ANSWER and f"\n\nSAVED: {len(mem['runs'])}\n\nQUESTION:\n{mod.SAVED_QUESTION}\n" in told
          and before == {"left": [], "right": [], "head": "", "note": "", "built": [], "boxes": 0, "look": False}
          and live == [f"SEARCHING MEMORY · 0 of {len(mem['runs'])} read · Skip", "SEARCHING MEMORY · 2 of 2 read · Skip"]
          and row["n"] == 1 and row["cls"] == "sp-row tool read" and row["text"][:3] == ["✓", "MEMORY", f"2 analyses found · read 2 of {len(mem['runs'])}"] and re.fullmatch(r"\d+ s", row["text"][3])
          and sorted(row["title"].split("\n")[:2]) == sorted([f'{day} · {mod.BRIEF_ANSWER}: "{quote}"', f'{day} · {later.get("question")}: "{other}"'])
          and row["title"].split("\n")[2:] == ["What was compared: 2 × it reports a comparison"] and row["found"] and row["after"] == "ar-msg arch"
          and len(s1["left"]) == 2 and s1["left"][mine] == line and s1["left"][1 - mine]["asked"] == f"{as_written(later.get('when', '')[:10])} · {later.get('question')}"
          and t1["said"][-4:] == [["Pathfinder", mod.ARCHITECT_ASKS[2][1]], ["You", "skip"], ["Pathfinder", mod.ARCHITECT_LOOKING], ["Pathfinder", mod.ARCHITECT_READY + mod.ARCHITECT_FOUND]]
          and t1["choices"] == [mod.ARCHITECT_BUILD_ON.format(q) for q in asked] + mod.ARCHITECT_BUILD[1:] and not t1["waiting"], (told[:300], before, live, row, s1["left"], t1["said"][-4:], t1["choices"]))
    check("what the reading found stands under the brief too, in full, to read: Found in your saved analyses, and that the Analyst gets only what the coach builds on; an analysis to a block - the day "
          "and what was asked then, View, the passage word for word as the saved report has it, the reader's note - with nothing to tick, no tag yet, and no button that has them read. The brief "
          "itself is as it was: no version was made - the step marks no line as changed - and it builds on nothing; the record keeps the reading as a turn of the conversation, with what it cost, and the passages found beside the brief",
          b1["v"] == "4 of 4" and b1["changed"] == [] and b1["heads"] == ["What it is for", "What is compared", "Found in your saved analyses"]
          and (s1["head"], s1["note"]) == ("Found in your saved analyses", "For you to read. The Analyst gets only what you build on.") and len(s1["right"]) == 2 and quote in framed.get("report", "")
          and s1["right"][mine] == {**line, "tag": "", "quotes": [quote], "notes": [mod.SAVED_NOTE]} and s1["right"][1 - mine]["quotes"] == [other] and s1["right"][1 - mine]["tag"] == ""
          and [it["asked"] for it in s1["right"]] == [it["asked"] for it in s1["left"]] and s1["built"] == [] and s1["boxes"] == 0 and not s1["look"]
          and [(v["by"], v.get("why")) for v in f1.get("versions", [])] == [("person", None), ("architect", "question"), ("architect", "answer")]
          and [t["who"] for t in f1.get("turns", [])] == ["architect", "person"] * 3 + ["architect", "memory", "architect"]
          and (len(m1.get("found", [])), m1.get("of"), m1.get("read"), m1.get("failed"), m1.get("dropped")) == (2, len(mem["runs"]), 2, "", 0) and m1.get("v") == 3
          and [len(g["runs"]) for g in (m1.get("across") or {}).get("groups", [])] == [2]
          and sorted((x["run"], x["passage"], x["marks"]) for x in f1.get("found", [])) == sorted([(str(cid2), quote, "picked"), (str(later.get("run")), other, "alongside")])
          and not any("saved" in v["brief"] for v in f1["versions"]), (b1, s1, m1, f1.get("found")))

    # the coach views the analysis whole, from the line under the reading's row
    page.click(f'#streamOutput .ar-found [data-ar="open"][data-run="{cid2}"]')
    page.wait_for_function("() => { const m = document.getElementById('savedAnalysisModal'); return !!m && getComputedStyle(m).display !== 'none'; }", timeout=10000)
    dlg = page.evaluate("""() => { const m = document.getElementById('savedAnalysisModal'), box = m.querySelector('.ui-dlg').getBoundingClientRect();
        const top = document.elementFromPoint(box.left + box.width / 2, box.top + 24), under = document.elementFromPoint(8, innerHeight / 2);      // what a click would reach: the dialog, and beside it the scrim
        return { title: m.querySelector('.title').textContent, sub: m.querySelector('.sub').textContent,
                 heads: [...m.querySelectorAll('.markdown-content h2')].map(h => h.textContent), text: m.querySelector('.markdown-content').textContent,
                 folds: [...m.querySelectorAll('.ar-code summary')].map(x => x.textContent), said: [...m.querySelectorAll('.ar-code pre.said')].map(x => x.textContent),
                 code: [...m.querySelectorAll('.ar-code pre:not(.said)')].map(x => x.textContent).join(' '), folded: [...m.querySelectorAll('.ar-code')].every(d => !d.open),
                 seen: box.width > 400 && box.top >= 0 && box.bottom <= innerHeight && !!top && m.contains(top) && under === m,
                 chain: String(currentData.chain_id) }; }""")
    page.click("#savedAnalysisModal .ui-dlg-h .x")
    shut = page.evaluate("() => getComputedStyle(document.getElementById('savedAnalysisModal')).display")
    check("View shows the analysis whole in a dialog over the page - the workflow on screen stays the one being framed: what was asked, the day, the data and how it was saved, the report with the "
          "passage in it, and folded under it the conversation its brief came from - the coach's messages under You - the brief it ran under and the code of its cells; its cross closes it, and "
          "the brief is as it was",
          dlg["title"] == mod.BRIEF_ANSWER and dlg["sub"] == f"{day} · {data} · picked" and "Against the brief" in dlg["heads"] and "Did not fit" in dlg["heads"] and quote in dlg["text"]
          and dlg["folds"] == ["Conversation", "Brief", "Code"] and framed.get("conversation") == f"Person: {mod.BRIEF_ANSWER}\nPathfinder: {mod.ARCHITECT_READY}"
          and dlg["said"][0] == f"You: {mod.BRIEF_ANSWER}\nPathfinder: {mod.ARCHITECT_READY}"
          and dlg["said"][1].startswith("What the answer is for: ") and "left to you" not in dlg["said"][1]
          and "BRIEF_DIFF" in dlg["code"] and dlg["folded"] and dlg["seen"] and dlg["chain"] == str(cid) and shut == "none" and brief_on_screen(page) == b1, (dlg, shut))

    # the coach answers the Pathfinder: build on that one. Its favourite keeps a picture of what it drew - put there by hand here: the stack's stand-in for Plotly makes none
    picture = "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg=="
    fav = os.path.join(storage, "favourites", str(tid), f"{cid2}.json")
    page_copy = json.load(open(fav, encoding="utf-8"))
    json.dump({**page_copy, "plotPreview": picture}, open(fav, "w", encoding="utf-8"))
    previews = []
    watch = lambda request: previews.append(request.url) if "/get_chain_preview/" in request.url else None      # noqa: E731
    page.on("request", watch)
    tell(page, choice=mine)
    page.wait_for_selector("#content-brief .ar-built", timeout=15000)
    page.wait_for_timeout(400)
    page.remove_listener("request", watch)
    under = page.evaluate("""() => { const line = document.querySelector('#content-brief .ar-built'), next = line.nextElementSibling;
        return { pictures: document.querySelectorAll('#content-brief img').length, next: next ? next.className.split(' ')[0] : '' }; }""")
    check("nothing of the analysis the brief builds on is drawn under its line (0311; 0310 had put the picture its favourite keeps there, and a live brief was too busy): the Brief tab holds "
          "no picture, and the page asked the server for none",
          under["pictures"] == 0 and under["next"] != "ar-was" and previews == [], (under, previews))
    b2, t2, s2 = brief_on_screen(page), talk_on_screen(page), saved_on_screen(page)
    last2 = (thread_run(wa, user, tid3, cid).get("framing", {}).get("versions") or [{}])[-1]
    check("the coach chooses by answering the Pathfinder - the choice that names the analysis: the brief builds on it, as one more version - Builds on, with the day and what was asked then, View "
          "and a cross; under the brief that analysis carries the tag 'built on', the other none, and the line under the reading's row stands as it did. On the record the version is the "
          "Pathfinder's, made from the answer, and holds that analysis's passage - the other's is in no version",
          t2["said"][-2:] == [["You", mod.ARCHITECT_BUILD_ON.format(mod.BRIEF_ANSWER)], ["Pathfinder", mod.ARCHITECT_BUILT]] and t2["choices"] == []
          and b2["v"] == "5 of 5" and b2["changed"] == ["builds"] and b2["heads"] == ["What it is for", "What is compared", "Builds on", "Found in your saved analyses"]
          and s2["built"] == [{**line, "cross": True}] and [it["tag"] for it in s2["right"]] == (["built on", ""] if mine == 0 else ["", "built on"]) and s2["left"] == s1["left"] and s2["boxes"] == 0
          and (last2.get("by"), last2.get("why"), last2.get("changed")) == ("architect", "answer", ["saved.0"])
          and [(x["run"], x["passage"], x["accepted"]) for x in last2.get("brief", {}).get("saved", [])] == [(str(cid2), quote, True)], (t2["said"][-2:], b2, s2, last2))

    # a second reading, asked for in words - and skipped
    said = page.evaluate("() => document.querySelectorAll('#streamOutput .sp-stream > .ar-msg.arch:not(.wait)').length")
    page.fill("#queryInput", mod.ARCHITECT_AGAIN)
    page.click("#submitQuery")
    page.wait_for_selector("#streamOutput .sp-row.pending .ar-skip:not([disabled])", timeout=15000)
    mid = page.evaluate("""() => { const s = document.querySelector('#streamOutput .sp-stream'), row = s.querySelector('.sp-row.pending'), msgs = [...s.querySelectorAll('.ar-msg')];
        const last = msgs[msgs.length - 1].cloneNode(true); last.querySelectorAll('.who').forEach(x => x.remove());
        return { last: [msgs[msgs.length - 1].className, last.textContent], wait: !!s.querySelector('.ar-msg.wait'),
                 row: [...row.children].map(c => c.textContent).filter(Boolean), under: row === s.lastElementChild,
                 held: document.getElementById('queryInput').disabled && document.getElementById('queryInput').placeholder }; }""")
    page.click("#streamOutput .sp-row.pending .ar-skip")
    architect_said(page, said + 2)
    row2, t3, s3, b3 = saved_row(page), talk_on_screen(page), saved_on_screen(page), brief_on_screen(page)
    f3 = thread_run(wa, user, tid3, cid).get("framing", {})
    m3 = [t for t in f3.get("turns", []) if t["who"] == "memory"]
    rows = [(r["agent"], str(r["chain_id"])) for r in usage_rows(wa, edition, user)[rows0:]]
    check("one more reading, asked for in words: the reading starts - its row under the coach's words while it goes, the composer held and saying why. Skip ends it: the Pathfinder's message "
          "that it is looking stands above the row, which says it was skipped, with nothing listed under it; the brief and what was found before stand as they were, and the Pathfinder goes on. On "
          "the usage record the brief's chain holds the Pathfinder's calls and the two models of the reading, in order - of the skipped reading no call, or the one that was on its way",
          mid == {"last": ["ar-msg you", mod.ARCHITECT_AGAIN], "wait": False, "row": ["SEARCHING MEMORY", f"0 of {len(mem['runs'])} read", "Skip"], "under": True,
                  "held": "Your saved analyses are being read"}
          and row2["n"] == 2 and row2["cls"] == "sp-row tool read skipped" and row2["text"][:3] == ["–", "MEMORY", "skipped"] and not row2["found"] and row2["after"] == "ar-msg arch"
          and t3["said"][-3:] == [["You", mod.ARCHITECT_AGAIN], ["Pathfinder", mod.ARCHITECT_LOOKING], ["Pathfinder", mod.ARCHITECT_READY]] and s3 == s2
          and b3 == {**b2, "v": "6 of 6", "changed": []}
          and [t["who"] for t in f3.get("turns", [])][-4:] == ["person", "architect", "memory", "architect"] and len(m3) == 2 and (m3[1]["failed"], m3[1]["found"]) == ("The person skipped it.", [])
          and len(f3.get("versions", [])) == 4 and len(f3.get("found", [])) == 2 and f3.get("calls") == 8
          and rows[:11] == [("Pathfinder", str(cid))] * 4 + [("Memory Reader", str(cid))] * 2 + [("Memory Pieces", str(cid)), ("Memory Reader", str(cid))] + [("Pathfinder", str(cid))] * 3
          and rows[11:] in ([("Pathfinder", str(cid))], [("Memory Reader", str(cid)), ("Pathfinder", str(cid))]), (mid, row2, t3["said"][-3:], rows, m3[1:], s3))

    # the coach leaves the analysis out with its cross, then goes back one step with the arrow
    page.click('#content-brief .ar-built [data-ar="unbuild"]')
    page.wait_for_function("() => { const r = document.querySelector('#content-brief .ar-brief'); return r && JSON.parse(r.dataset.framing).versions.length === 5; }", timeout=15000)
    b4, s4 = brief_on_screen(page), saved_on_screen(page)
    page.click('#content-brief [data-ar="step"][data-step="-1"]')
    b5, s5 = brief_on_screen(page), saved_on_screen(page)
    f5 = thread_run(wa, user, tid3, cid).get("framing", {})
    last5 = (f5.get("versions") or [{}])[-1]
    check("the cross on Builds on leaves the analysis out: one more version, the coach's, that builds on nothing - the tag is gone under the brief, where the analyses found stay, to read. The arrow "
          "back shows the step before, where the brief builds on it, and Start analysis names that step",
          b4["v"] == "7 of 7" and s4["built"] == [] and [it["tag"] for it in s4["right"]] == ["", ""] and "Builds on" not in b4["heads"] and b4["start"] == "Start analysis" and s4["left"] == s1["left"]
          and (last5.get("by"), last5.get("changed")) == ("person", ["saved"]) and "saved" not in last5.get("brief", {}) and "at" not in f5
          and b5["v"] == "6 of 7" and s5["built"] == s2["built"] and [it["tag"] for it in s5["right"]] == [it["tag"] for it in s2["right"]] and b5["start"] == "Start analysis from step 6",
          (b4, s4["built"], last5, b5, s5["built"]))

    # Start analysis from step 6: the Analyst receives the passage of the analysis the brief builds on there, and no other
    page.evaluate("setMode('deep')")
    page.click('#content-brief [data-ar="start"]')
    wait_run_end(page, 1)
    page.wait_for_function("() => responses.length === 1 && !responses[0].status", timeout=60000)
    prompt = turn_prompt(page, 1)
    ran = thread_run(wa, user, tid3, cid)
    fold = page.evaluate("""() => ({ head: document.querySelector('#streamOutput .ar-fold summary').textContent,
        rows: [...document.querySelectorAll('#streamOutput .ar-fold .sp-detail .sp-row.tool.read')].map(r => r.className) })""")
    page.click("#tab-brief")
    after = brief_on_screen(page)
    check("Start analysis from step 6 (0316): the analysis runs under the brief of the step on screen, not the last one. The Analyst is given the passage of the analysis that brief builds on, "
          "in its BRIEF block, numbered - the day, what was asked then, where it stands, the passage, the data - as an analysis to build on (0380); the passage of the other analysis found is "
          "nowhere in its prompt, nor on the run's own brief. The question's read is a step that follows step 6 - another way than the cross, which is left - and the analysis starts from "
          "it: the record says which version is in use and which step; the framing folds above the run under that step, the seventh of its way, with both readings' rows inside, and the "
          "Brief tab, read after the run, shows it - with no pencil and no Start analysis",
          f'\nSaved analyses the person chose to build on (reuse their method and settings; their numbers are history, not results of this run):\n1. {day} "{mod.BRIEF_ANSWER}" ({data}): in its report "{quote}"' in prompt and other not in prompt
          and ran.get("status") == "answered" and ran.get("brief", {}).get("version") == 4 and [(x["run"], x["passage"], x["accepted"]) for x in ran.get("brief", {}).get("saved", [])] == [(str(cid2), quote, True)]
          and ran.get("framing", {}).get("at") == 4 and len(ran["framing"].get("versions", [])) == 5
          and steps_of(ran["framing"])[-2:] == [(7, 6, 5, [5], 0), (8, 6, 4, [], 1)] and (ran["framing"].get("step"), ran["framing"].get("tip")) == (8, 8)
          and fold["head"].startswith("Pathfinderbrief · step 7") and fold["rows"] == ["sp-row tool read", "sp-row tool read skipped", "sp-row tool read"]
          and after["state"] == "run" and after["v"] == "7 of 7" and after["pens"] == 0 and not after["start"] and "Builds on" in after["heads"] and "Found in your saved analyses" not in after["heads"],
          (prompt[:900], ran.get("brief", {}).get("saved"), ran.get("framing", {}).get("at"), fold, after))
    opened = next((t for t in ran.get("turns", []) if t["kind"] == "show"), {})
    shown = page.evaluate("() => [...document.querySelectorAll('#streamOutput .sp-row.tool')].map(r => r.textContent).filter(t => /SHOW/.test(t))")
    check("the Analyst opens the saved analysis the passage comes from before it computes (SHOW SAVED 1): what was asked, the brief it ran under - what was agreed, and none of the words its own "
          "analyst was given for a part left open - the report with the passage in it and the code of its cells, as memory holds it; the pane shows the step as a row that says which analysis "
          "was opened; then its own cell, and the report",
          [t["kind"] for t in ran.get("turns", [])][:3] == ["show", "cell", "report"] and opened.get("stdout", "").startswith(f'--- saved analysis 1: {day} "{mod.BRIEF_ANSWER}" ---\nQUESTION: {mod.BRIEF_ANSWER}\n')
          and "\nBRIEF:\nWhat the answer is for: " in opened.get("stdout", "") and "left to you" not in opened.get("stdout", "") and "[always]" not in opened.get("stdout", "")
          and quote in opened.get("stdout", "") and "BRIEF_DIFF" in opened.get("stdout", "") and len(shown) == 1 and f'saved analysis 1: {day} "{mod.BRIEF_ANSWER}"' in shown[0] and "---" not in shown[0],
          (opened.get("stdout", "")[:600], shown, [t["kind"] for t in ran.get("turns", [])]))

    # the framed analysis that was saved, opened again from Saved workflows: its brief came with it
    page.click("#workflowManagerPill")
    page.wait_for_selector(f'#workflowManagerModal .workflow-card[data-thread-id="{tid}"]', timeout=15000)
    page.click(f'#workflowManagerModal .workflow-card[data-thread-id="{tid}"]')
    page.wait_for_function("() => /chain \\d of 4/.test(document.getElementById('chainPosition').textContent) && !document.getElementById('queryInput').disabled", timeout=15000)
    for _ in range(4):
        at, want = page.evaluate("(c) => [currentResponseIndex, responses.findIndex(r => String(r.chain_id) === String(c))]", cid2)
        if at == want:
            break
        page.click("#nextResponse" if want > at else "#prevResponse")
        page.wait_for_timeout(300)
    page.wait_for_selector("#tab-brief", timeout=10000)
    page.click("#tab-brief")
    again = brief_on_screen(page)
    page.click('#content-brief [data-ar="step"][data-step="-1"]')
    before2 = brief_on_screen(page)
    inside = talk_on_screen(page, "#streamOutput .ar-fold .sp-detail")
    check("a framed analysis saved and opened again from Saved workflows: its Brief tab comes with it, to be read - the step it started from, no pencil, no Start analysis - and goes back "
          "through its steps: the first holds the same brief, with the line the Pathfinder changed in it marked; the framing is folded above the run, the conversation inside",
          again["state"] == "run" and again["v"] == "2 of 2" and again["measure"] == "yield" and again["pens"] == 0 and not again["start"] and again["versions"] == 2
          and before2["v"] == "1 of 2" and before2["measure"] == "yield" and before2["changed"] == ["fixed.measure"] and before2["pens"] == 0 and not before2["start"]
          and inside["said"] == [["You", mod.BRIEF_ANSWER], ["Pathfinder", mod.ARCHITECT_READY]], (again, before2["v"], before2["measure"], inside))
