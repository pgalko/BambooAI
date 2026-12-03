

def answer_on_screen(page):
    """The Answer tab as it stands: its parts top to bottom - what is asked about it left out -, the box a part is changed in, the line that says when the report was edited, the
    lines quoted under the report, its text and the passages marked in it."""
    return page.evaluate("""() => { const tab = document.getElementById('content-answer'), body = tab.querySelector('.markdown-content'), form = tab.querySelector('.xp-edit'), field = form && form.querySelector('textarea');
        const line = tab.querySelector('.answer-edited'), shown = e => getComputedStyle(e).display !== 'none';
        return { parts: [...body.children].filter(e => !e.matches('.xp-note, .xp-lost')).map(e => e.tagName + (e.classList.contains('xp-held') ? ' aside' : '')),
                 box: field ? { text: field.value, selected: field.value.slice(field.selectionStart, field.selectionEnd), focus: document.activeElement === field, aside: !shown(form.previousElementSibling),
                                words: [...form.querySelectorAll('button')].map(b => b.textContent), fits: field.scrollHeight <= field.clientHeight + 2 } : null,
                 edited: line ? [line.textContent, shown(line), line.nextElementSibling === body] : null, quotes: [...body.querySelectorAll(':scope > blockquote')].map(q => q.textContent.trim()),
                 text: body.textContent, marks: [...tab.querySelectorAll('.xp-mark')].map(m => m.textContent),
                 bar: [...document.querySelectorAll('.selection-bar.on > *')].filter(shown).map(e => e.className) }; }""")


def walk_edit(page, mod, wa, edition, user):
    """The report of a finished analysis changed by hand (0390), on the analysis the walk ends on - saved first, so that its saved copy of the page is older than the change. Words of the
    report are selected with the mouse; Edit on the bar opens the paragraph where it stands, as it was written; a sentence is typed and saved. No call is made and no query counted. The
    report on the record is the changed one, the guards' line under it names the number typed by hand, the saved analyses read it, and the workflow opened again from Saved workflows
    shows it - its saved copy was made before the change."""
    storage = os.path.join(wa, "storage", user)
    page.evaluate("activateTab('answer')")
    if page.evaluate("() => currentData.summaryViewMode === 'simplified'"):
        page.click("#content-answer .simplified-summary-btn")
        page.wait_for_function("() => currentData.summaryViewMode === 'technical'", timeout=10000)
    tid, cid = page.evaluate("() => [String(currentData.thread_id), String(currentData.chain_id)]")
    if page.evaluate("() => (responses[currentResponseIndex] || {}).bookmark_type !== 'individual'"):
        page.click("#saveButton")
        page.wait_for_selector("#saveMenu", state="visible", timeout=10000)
        page.click("#saveMenu .it[data-act='favourite']")
        page.wait_for_function("() => (responses[currentResponseIndex] || {}).bookmark_type === 'individual' && document.getElementById('saveButton').classList.contains('saved')", timeout=30000)
    fav = os.path.join(storage, "favourites", tid, cid + ".json")
    kept_memory(storage, lambda v: any(r["thread"] == tid and r["run"] == cid for r in v["runs"]))
    rows0, month0, was = len(usage_rows(wa, edition, user)), month_queries(page), thread_run(wa, user, tid, cid)
    own, under = was["report"][:was["report_end"]], [x for x in was["report"][was["report_end"]:].split("\n\n> ")[1:] if not x.startswith("CHECK:")]
    # two words of a paragraph of the report that stand in one piece of its text
    words = page.evaluate(r"""() => { for (const p of document.querySelectorAll('#content-answer .markdown-content > p')) for (const t of p.childNodes) {
        const m = t.nodeType === 3 && t.textContent.match(/[A-Za-z]{3,} [A-Za-z]{3,}/); if (m) return m[0]; } return ''; }""")
    page.click("#tab-answer")                                   # a press elsewhere: nothing is selected when the words are
    select_words(page, "#content-answer .markdown-content", words)
    before = answer_on_screen(page)
    page.click(".selection-bar .edit")
    page.wait_for_selector("#content-answer .xp-edit textarea", timeout=15000)
    page.wait_for_timeout(300)
    opened = answer_on_screen(page)
    block = (opened["box"] or {}).get("text", "")
    check("the report of a finished analysis changed by hand (0390): words selected in the Answer tab get the bar with Edit, after Ask and Copy; Edit opens the paragraph the selection begins "
          "in where it stands - the paragraph aside, the box in its place, as tall as its text - holding the paragraph as it was written, a part of the report on the record; the words "
          "selected are selected in it where it has them once, and the cursor is there; Save and Cancel stand under it, and the bar is gone",
          len(words.split()) == 2 and before["bar"] == ["ask", "sep", "copy", "sep", "edit"] and opened["box"] is not None and words in block and own.count(block) == 1
          and (opened["box"]["selected"] == words if block.count(words) == 1 else opened["box"]["selected"] == "") and opened["box"]["focus"] and opened["box"]["aside"]
          and opened["box"]["words"] == ["Save", "Cancel"] and opened["box"]["fits"] and opened["bar"] == [] and "P aside" in opened["parts"]
          and len(opened["parts"]) == len(before["parts"]) + 1, (words, before["bar"], opened["box"], opened["parts"]))
    typed = " By hand: more by about 7.77."               # the number ends the sentence: the guard reads it there too (0392)
    page.evaluate("() => { const f = document.querySelector('#content-answer .xp-edit textarea'); f.setSelectionRange(f.value.length, f.value.length); }")
    page.keyboard.type(typed)
    page.click("#content-answer .xp-edit button[type=submit]")
    page.wait_for_selector("#content-answer .answer-edited", timeout=15000)
    page.wait_for_timeout(600)
    saved, now = answer_on_screen(page), thread_run(wa, user, tid, cid)
    said = page.evaluate("(t) => 'Edited ' + new Date(t * 1000).toLocaleDateString(undefined, { day: 'numeric', month: 'short', year: 'numeric' })", now.get("edited") or 0)
    kept_under = now["report"][now["report_end"]:].split("\n\n> ")[1:]
    check("... Save keeps the report as the person left it: on the record the report is the changed one - its other parts as they were -, with when it was changed; the guards read it "
          "again, and the number typed by hand that no cell printed is named in their line under the report - it ends its sentence, where the guard read no number until 0392 -, the "
          "session's other lines after it as they stood. No call was made and no "
          "query counted. The tab is drawn from what the server keeps: the sentence typed, the guards' line, no box; a line over the report says when it was edited; the passage asked "
          "about before is marked still",
          now["report"][:now["report_end"]] == own.replace(block, block + typed).strip() and now.get("edited", 0) > 0
          and any(x.startswith("CHECK:") and "(7.77)" in x for x in kept_under) and [x for x in kept_under if not x.startswith("CHECK:")] == under
          and len(usage_rows(wa, edition, user)) == rows0 and month_queries(page) == month0
          and typed.strip() in saved["text"] and saved["box"] is None and any(q.startswith("CHECK:") and "7.77" in q for q in saved["quotes"])
          and saved["edited"] == [said, True, True] and saved["marks"] == before["marks"] and before["marks"] and [x for x in saved["parts"] if x != "BLOCKQUOTE"] == [x for x in before["parts"] if x != "BLOCKQUOTE"],
          (now["report"][-300:], kept_under, saved["edited"], said, saved["marks"], before["marks"], saved["parts"], before["parts"]))
    mem = kept_memory(storage, lambda v: any(r["thread"] == tid and r["run"] == cid and typed.strip() in r["report"] for r in v["runs"]))
    copy = json.load(open(fav))
    stale = typed.strip() not in (copy.get("technicalAnswer") or "") and not (copy.get("reportHead") or {}).get("edited")
    page.evaluate("([t, c]) => loadThreadContent(t, c)", [tid, cid])
    page.wait_for_function("(c) => String(currentData.chain_id) === c && !!document.querySelector('#content-answer .answer-edited')", arg=cid, timeout=30000)
    page.wait_for_timeout(800)
    again = answer_on_screen(page)
    head = page.evaluate("() => (responses[currentResponseIndex].reportHead || {}).edited")
    check("... the saved analyses read the report as it now stands; and the workflow opened again from Saved workflows shows it - its saved copy of the page, made before the change, does "
          "not hold it: the report comes with the chain from the record, the tab is drawn from it and says when it was edited",
          any(r["thread"] == tid and r["run"] == cid and r["report"] == now["report"].strip() for r in mem["runs"]) and stale and typed.strip() in again["text"]
          and again["edited"] == [said, True, True] and any(q.startswith("CHECK:") and "7.77" in q for q in again["quotes"]) and head == now["edited"], (stale, again["edited"], again["quotes"], head))
    page.evaluate("activateTab('answer')")                      # the workflow opens on the tab it was saved on
    page.wait_for_selector("#content-answer .pdf-export-btn", timeout=10000)
    select_words(page, "#content-answer .markdown-content > blockquote", "CHECK")
    quoted = answer_on_screen(page)["bar"]
    page.click("#tab-answer")
    select_words(page, "#content-answer .markdown-content", "By hand")
    offered = answer_on_screen(page)["bar"]
    page.click(".selection-bar .edit")
    page.wait_for_selector("#content-answer .xp-edit textarea", timeout=15000)
    reopened = answer_on_screen(page)["box"]
    page.keyboard.type("Typed and left.")
    page.keyboard.press("Escape")
    page.wait_for_timeout(300)
    left = answer_on_screen(page)
    check("... a line the session put under the report is not the person's to change: the bar there has no Edit. Edit opens the changed paragraph as it now reads, with no reading of the "
          "server; Escape leaves it as it was - no box, the paragraph in its place, nothing sent",
          quoted == ["ask", "sep", "copy"] and offered == ["ask", "sep", "copy", "sep", "edit"] and reopened is not None and reopened["text"] == block + typed and reopened["selected"] == "By hand"
          and left["box"] is None and left["parts"] == again["parts"] and "Typed and left." not in left["text"] and thread_run(wa, user, tid, cid).get("edited") == now["edited"],
          (quoted, offered, reopened, left["parts"]))
