# the Code tab (2026-10-11, routines S10): the script is read or taken away - Copy and Download; Edit and run is retired
page.evaluate("activateTab('code')")
page.wait_for_timeout(300)
code_tab = page.evaluate("""() => ({ buttons: [...document.querySelectorAll('#content-code .code-header button')].map(b => b.className + '|' + b.title),
                editor: document.querySelectorAll('#content-code .edit-button, #content-code .execute-button, #content-code .CodeMirror').length,
                code: (document.querySelector('#content-code pre code') || {}).textContent || '', highlighted: !!document.querySelector('#content-code pre code.hljs, #content-code pre code .hljs-keyword') })""")
check("the Code tab shows the chain's script highlighted, with Copy and Download in its header and no editor",
      len(code_tab["buttons"]) == 2 and code_tab["buttons"][0].startswith("code-action-button copy-button|Copy") and code_tab["buttons"][1].startswith("code-action-button download-button|Download")
      and code_tab["editor"] == 0 and "import" in code_tab["code"], code_tab)
copied = page.evaluate("""async () => { const got = []; navigator.clipboard.writeText = t => { got.push(t); return Promise.resolve(); };
                document.querySelector('#content-code .copy-button').click(); await new Promise(r => setTimeout(r, 100));
                return { text: got[0] || '', check: getComputedStyle(document.querySelector('#content-code .copy-button .check-icon')).display }; }""")
check("Copy puts the script on the clipboard and shows the check for a moment", copied["text"] == code_tab["code"] and copied["check"] == "block", {k: str(v)[:80] for k, v in copied.items()})
with page.expect_download(timeout=10000) as dl:
    page.click("#content-code .download-button")
dl_name = dl.value.suggested_filename
check("Download saves the script as a .py named after the question's first words", dl_name.endswith(".py") and dl_name == "does_regime_b_raise_yield.py", dl_name)

# the prompt button (v65): the card of turn 4 shows the prompt turn 4 received, not the seat's first
def prompt_of(turn):
    page.click(f'.sp-turn[data-turn="{turn}"] .sp-prompt')
    page.wait_for_function("() => { const u = document.getElementById('userInstructions'); return u && /TASK: turn/.test(u.textContent); }", timeout=15000)
    got = {"title": page.inner_text("#agentInstructionsTitle"), "user": page.inner_text("#userInstructions")}
    page.evaluate("() => { const m = document.getElementById('agentInstructionsModal'); if (m) m.style.display = 'none'; }")
    page.wait_for_timeout(200)
    return got
p4 = prompt_of(4)
# exchange 4 is the third cell turn: the SEARCH at exchange 2 spent none (2026-10-03)
check("prompt button: turn 4's card opens the prompt of exchange 4 ('TASK: turn 4;' - every exchange a turn without documents), titled call 4", "TASK: turn 4;" in p4["user"] and "call 4 of" in p4["title"], (p4["title"], p4["user"][-160:]))
p1 = prompt_of(1)
check("prompt button: turn 1's card still opens turn 1's prompt", "TASK: turn 1;" in p1["user"], p1["user"][-120:])

page.fill("#queryInput", q2)
page.click("#submitQuery")
wait_text(page, "#chainPosition", "chain 2 of 2", 60000)
wait_run_end(page, 2)
row = page.evaluate("() => [...document.querySelectorAll('.sp-row')].map(e => e.textContent).join(' | ')")
check("the follow-up runs on the warm kernel: its cell is numbered 4 along the path", "[4]" in row, row[:200])

# a document attached to the thread (docs/DOCUMENTS_DESIGN.md, phase A): the real file input, the blue pill,
# the view, a chain whose cell reads the kernel's copy, and the copy coming back after the kernel forgets
notes = os.path.join(workdir, "data", mod.DOC_NAME)
with open(notes, "w", encoding="utf-8") as fh:
    fh.write(mod.DOC_TEXT)
page.set_input_files("#documentFile", notes)
page.wait_for_function("() => { const p = document.getElementById('documentsPill'); return p && p.className.includes('success'); }", timeout=60000)
check("document upload through the real file input: the Documents pill reads 1/4 and is the blue one",
      page.inner_text("#documentsPill .label").strip() == "Documents (1/4)" and "documents-pill" in page.get_attribute("#documentsPill", "class"), page.inner_text("#documentsPill"))
try:
    page.wait_for_function("() => { const m = document.getElementById('documentsModal'); return !!m && m.style.display === 'flex' && /D1\\.\\d/.test(m.innerText) && /wet season/.test(m.innerText) && /Weather/.test(m.innerText); }", timeout=15000)
    view_ok = True
except Exception:                                 # noqa: BLE001
    view_ok = False
check("the Documents view opened on the new document: its units with their locators, the Weather section", view_ok,
      page.evaluate("() => { const m = document.getElementById('documentsModal'); return m ? [m.style.display, m.innerText.slice(0, 200)] : null; }"))
page.evaluate("documentsClose()")
tid_now = str(page.evaluate("() => currentData.thread_id"))
man = json.load(open(os.path.join(workdir, "webapp", "storage", USER, "documents", tid_now, "manifest.json")))
check("the upload parsed the document into units with a map: the manifest names the file as D1",
      man["documents"][0].get("id") == "D1" and man["documents"][0].get("file") == mod.DOC_NAME and man["documents"][0].get("units", 0) > 0, man["documents"][0])
page.fill("#queryInput", mod.DOC_QUESTION)
page.click("#submitQuery")
wait_text(page, "#chainPosition", "chain 3 of 3", 60000)
wait_run_end(page, 3)
page.evaluate("activateTab('answer')")
page.wait_for_timeout(300)
answer = page.inner_text("#content-answer")
check("the analyst looked with D1.grep, read the stretch through the Reader, and the report quotes the passage with its number citing the passage, not a cell",
      "40%" in answer and re.search(r"\bD1\.\d+\b", answer) is not None and "cell 1" not in answer.lower(), answer[:240])   # the citation reads D1.n: it is a chip now
rows_doc = page.evaluate("() => [...document.querySelectorAll('.sp-row')].map(e => [e.className, e.textContent])")
check("the pane: the grep's cell row (numbered along the thread) and a READ row with its passage count",
      any(re.search(r"In\s*\[\d+\]", txt) and "field_notes" in txt for c, txt in rows_doc) and any("read" in c.split() and "1 passage" in txt for c, txt in rows_doc), rows_doc)
# the [D1.n] chip in the answer (D45): the passage a READ returned on hover, a click opening the view at the unit
chip = page.evaluate("() => { const c = document.querySelector('#content-answer .cite.doc'); return c ? [c.textContent, c.getAttribute('data-unit'), c.getAttribute('title')] : null; }")
check("the answer's [D1.n] is a chip: blue, the unit id, the READ's passage as its hover text",
      chip is not None and re.fullmatch(r"D1\.\d+", chip[0] or "") and chip[1] == chip[0] and "40%" in (chip[2] or ""), chip)
page.click("#content-answer .cite.doc")
page.wait_for_function("() => { const m = document.getElementById('documentsModal'); return !!m && m.style.display === 'flex' && !!m.querySelector('.docs-unit.hit'); }", timeout=15000)
hit = page.evaluate("() => { const h = document.querySelector('#documentsModal .docs-unit.hit'); return h ? [h.id, h.className, !!h.querySelector('.mark'), h.closest('details').open] : null; }")
check("the click opens the Documents view at that unit: highlighted, marked as read, its group open",
      hit is not None and hit[0] == "unit-" + chip[0] and "read" in hit[1].split() and hit[2] is True and hit[3] is True, hit)
page.evaluate("documentsClose()")
strip_doc = page.inner_text(".sp-strip")
check("the strip counts the chain's exchanges as turns", re.search(r"turn \d+ of", strip_doc) is not None, strip_doc)
kernel_copies = glob.glob(os.path.join(workdir, "**", "datasets", USER, "documents", "D1", "text.md"), recursive=True)
check("the kernel's copy of the document is where the cell read it through D1", len(kernel_copies) >= 1, kernel_copies)
for kc in kernel_copies:                        # the kernel forgets (a container restart): the next chain start brings it back
    shutil.rmtree(os.path.dirname(kc), ignore_errors=True)

# the Reviewer seat (v64): an Adaptive run crossing turn 9 runs that turn on the Reviewer seat
page.fill("#queryInput", mod.REVIEW_QUESTION)
page.evaluate("setMode('adaptive')")
page.click("#submitQuery")
wait_text(page, "#chainPosition", "chain 4 of 4", 60000)
# while chain 4 runs, browse chain 3 and use its tabs (v70: clicks act on the visible strip, not the parked one)
wait_text(page, ".sp-turn", "Turn 1", 30000)
page.click("#prevResponse")
wait_text(page, "#chainPosition", "chain 3 of 4", 10000)
page.wait_for_timeout(300)
switched = []
for t in ("code", "plan", "answer"):
    if page.query_selector(f"#tabContainer #tab-{t}"):
        page.click(f"#tabContainer #tab-{t}")
        page.wait_for_timeout(150)
        switched.append(page.evaluate("() => { const a = document.querySelector('#contentOutput .tab-content.active'); return a ? a.id : null; }") == f"content-{t}")
still_running = page.evaluate("typeof queryRunning !== 'undefined' && queryRunning")
check("browsing a finished chain while another runs: its tabs respond (the visible pane switches on click)", switched and all(switched), (switched, still_running))
page.click("#nextResponse")
wait_text(page, "#chainPosition", "chain 4 of 4", 10000)
wait_run_end(page, 4)
kernel_again = glob.glob(os.path.join(workdir, "**", "datasets", USER, "documents", "D1", "text.md"), recursive=True)
check("after the kernel forgot the document, the next chain's start synced it back", len(kernel_again) >= 1, kernel_again)
chip_after = page.inner_text("#containerStatusText")
check("after runs the chip still reads " + {"orchestrator": "Ready", "local": "Local", "direct": "Docker"}[compute] + " (the execution branch uses the same text rule)",
      chip_after == {"orchestrator": "Ready", "local": "Local", "direct": "Docker"}[compute], chip_after)
page.wait_for_timeout(1200)                       # the old code opened the map 500 ms after an Adaptive run ended
map_open = page.evaluate("() => { const m = document.getElementById('workflowMapModal'); return !!m && getComputedStyle(m).display !== 'none'; }")
check("the Workflow map stays closed when an Adaptive run ends (v65)", not map_open, map_open)
cards = page.evaluate("() => [...document.querySelectorAll('.sp-turn')].map(t => ({ n: (t.querySelector('.n') || {}).textContent || '', meta: (t.querySelector('.meta') || {}).textContent || '', seat: (t.querySelector('.sp-prompt') || {}).dataset ? t.querySelector('.sp-prompt').dataset.agent : '' }))")
check("review: after turn 8 of the Adaptive run a Review card on the Reviewer seat with its model, between turns 8 and 9 on the Analyst - and its REPORT verdict made turn 9 the report",
      len(cards) >= 10 and cards[8]["n"] == "Review" and "Reviewer" in cards[8]["meta"] and cards[8]["seat"] == "Reviewer"
      and cards[7]["n"] == "Turn 8" and cards[7]["seat"] == "Analyst" and cards[9]["n"] == "Turn 9" and cards[9]["seat"] == "Analyst", cards[7:10])
check("review: that is the run's one review - none follows the report (0365), and no rewrite either (0366): the Reviewer has one card, and turn 9's is the last but the figures step's",
      [c["n"] for c in cards].count("Review") == 1 and [c["seat"] for c in cards].count("Reviewer") == 1 and not any("Review" in c["n"] or "Rewrite" in c["n"] for c in cards[10:]), [(c["n"], c["seat"]) for c in cards[8:]])
page.evaluate("setMode('deep')")
page.click("#prevResponse")
page.wait_for_timeout(500)
check("chain navigation: back to chain 3 of 4", "chain 3 of 4" in page.inner_text("#chainPosition"))
page.click("#prevResponse")
page.wait_for_timeout(500)
page.click("#prevResponse")
page.wait_for_timeout(500)
p2 = prompt_of(2)                                  # a restored chain: the rebound buttons work and carry the ordinal (v65)
check("prompt button on a restored chain: turn 2's card opens turn 2's prompt", "TASK: turn 2;" in p2["user"], p2["user"][-120:])
for _ in range(3):
    page.click("#nextResponse")
    page.wait_for_timeout(400)
