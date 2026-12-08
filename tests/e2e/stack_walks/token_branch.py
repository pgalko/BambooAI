# the walk of a branch from a token (0425) - see test_stack.py for how the walks are run


def walk_token_branch(page, mod, wa, edition, user):
    """A branch from a token (0425, docs/TOKEN_VIEW_DESIGN.md section 6.3), in a workflow of its own, with nothing loaded: an analysis of two turns - a cell, the
    report -; the dialog of the report's turn shows its reply token by token; a token's choices are opened, and one that was not written is taken with its Branch
    button. The analysis goes on from that token as a branch: the cell's turn kept, the report's reply written on by the model's server from the kept tokens and
    the choice."""
    page.evaluate("() => { handleNewConversation(); }")
    page.wait_for_url("**/?new=true", timeout=60000)
    page.wait_for_selector("#queryInput", state="visible", timeout=60000)
    page.app_ready()
    page.wait_for_function("() => /Ready|Local|Docker/.test(document.querySelector('#containerStatusText').textContent)", timeout=60000)
    if page.evaluate("() => document.getElementById('architectSwitch').getAttribute('aria-pressed')") == "true":
        page.click("#architectSwitch")
    page.fill("#queryInput", mod.ALONE_QUESTION)
    page.click("#submitQuery")
    wait_run_end(page, 1)
    tid = str(page.evaluate("() => currentData.thread_id"))

    def stored():
        with open(os.path.join(wa, "storage", user, "threads", f"{tid}.json"), encoding="utf-8") as fh:
            return json.load(fh)["runs"]

    first = page.evaluate("() => ({ chain: String(responses[0].chain_id), turns: [...document.querySelectorAll('#streamOutput .sp-turn[data-turn]')].map(t => t.getAttribute('data-turn')) })")
    last = [n for n in first["turns"] if n.isdigit()][-1]
    page.click(f'#streamOutput .sp-turn[data-turn="{last}"] .sp-prompt')
    page.wait_for_selector("#agentInstructionsModal .tk", timeout=15000)
    # a token of the thinking where the reply has any - what follows it is then the model's to write again -, else a word of the reply's first sentence
    seen = page.evaluate("""() => { const of = id => [...document.querySelectorAll('#' + id + ' .tk')], thinking = of('thinkingInstructions'), reply = of('replyInstructions');
        const token = thinking.length > 3 ? thinking[2] : reply[3];
        token.click();
        const rows = [...document.querySelectorAll('#agentInstructionsModal .tk-choices .row')];
        return { part: token.dataset.part, i: Number(token.dataset.i), text: token.textContent, thinking: thinking.length, reply: reply.length,
                 shut: [...document.querySelectorAll('#agentInstructionsModal .instructions-section.collapsed .section-header')].map(h => h.dataset.section),
                 rows: rows.map(r => [r.querySelector('.c').textContent, r.querySelector('.tk-go') ? r.querySelector('.tk-go').textContent : (r.querySelector('.tag') || {}).textContent || '']),
                 marked: document.querySelectorAll('#agentInstructionsModal .tk.kept, #agentInstructionsModal .tk.chosen').length, began: document.querySelectorAll('#agentInstructionsModal .tk-began').length }; }""")
    taken = next((r[0] for r in seen["rows"] if r[1] == "Branch"), "")
    page.click("#agentInstructionsModal .tk-choices .tk-go")
    wait_run_end(page, 2)
    page.wait_for_timeout(500)
    after = page.evaluate("""() => { const e = responses[currentResponseIndex] || {}, p = document.getElementById('streamOutput'), card = p.querySelector('.sp-token'), fold = p.querySelector('.sp-kept');
        return { n: responses.length, chain: String(e.chain_id), branch: e.branch || null, asked: e.queryText, dialog: getComputedStyle(document.getElementById('agentInstructionsModal')).display,
                 card: card ? { head: card.querySelector('.hd').textContent, at: [...card.querySelectorAll('.at')].map(x => x.textContent), said: [...card.querySelectorAll('.said')].map(x => x.textContent) } : null,
                 fold: fold ? fold.querySelector('summary').textContent.replace(/\\s+/g, ' ').trim() : '', order: [...p.querySelector('.sp-stream').children].map(x => x.className.split(' ').slice(0, 2).join('.')).slice(0, 3),
                 own: [...p.querySelectorAll('.sp-stream > .sp-turn[data-turn]')].map(t => t.getAttribute('data-turn')), done: (p.querySelector('.sp-done') || {}).textContent || '',
                 box: document.getElementById('queryInput').value }; }""")
    runs = stored()
    run = runs.get(after["chain"]) or {}
    token = (run.get("branch") or {}).get("token") or {}
    choice = (token.get("choices") or [{}])[-1]
    check("a branch from a token (0425), in a browser: the dialog of a turn's reply shows it token by token, the two prompts shut; a token's choices have a Branch button on each one "
          "that was not written. Pressed, the dialog shuts and the analysis goes on at once, with no hint: a chain of its own that keeps the turn before - in its fold -, then the "
          "card of the choice - the turn, where the token is, the token taken and the one it stands for -, then the turn written on from that token, and its closing card",
          seen["shut"] == ["system", "user"] and [r[1] for r in seen["rows"]][:1] == ["written"] and [r[1] for r in seen["rows"]].count("Branch") >= 1 and seen["marked"] == 0 and seen["began"] == 0
          and after["n"] == 2 and after["chain"] != first["chain"] and after["dialog"] == "none" and after["asked"] == mod.ALONE_QUESTION and after["box"] == ""
          and after["card"] is not None and after["card"]["head"] == f"Branch from turn {last}, at a token"
          and after["card"]["at"] == [f"{seen['part']} \u00b7 token {seen['i'] + 1}"] and after["card"]["said"] == [f"{taken} in place of \"{seen['text']}\""]
          and after["order"][:2] == ["sp-turn.sp-kept", "sp-hint.sp-token"] and after["fold"].startswith("Turn 1") and [n for n in after["own"] if n.isdigit()] == [last]
          and "Run complete" in after["done"],
          (seen, after))
    check("... and the record says the same: the branch is a run of its own, after the turn before the reply's, of the chain that turn is a turn of; it keeps what it kept of the "
          "reply and the choice that stands - made in this chain -, the turn before as kept, and no hint; the page's entry has the same",
          run.get("status") == "answered" and (run.get("branch") or {}).get("of") == first["chain"] and (run.get("branch") or {}).get("turn") == int(last) - 1
          and token.get("kept", 0) >= 1 and len(token.get("choices") or []) == 1 and choice.get("part") == seen["part"] and choice.get("place") == seen["i"] + 1
          and "\"" + str(choice.get("chosen")) + "\"" == taken and choice.get("instead_of") == seen["text"] and str(choice.get("made_in")) == after["chain"] and not run.get("hints")
          and [t.get("kept") for t in run.get("turns", []) if not t.get("step")][:2] == ["kept", ""]
          and after["branch"] is not None and str(after["branch"].get("of")) == first["chain"] and after["branch"].get("turn") == int(last) - 1 and after["branch"].get("hint") == ""
          and (after["branch"].get("token") or {}).get("kept") == token.get("kept"), (run.get("branch"), after["branch"], [t.get("kept") for t in run.get("turns", [])]))
    page.click(f'#streamOutput .sp-stream > .sp-turn[data-turn="{last}"] .sp-prompt')
    page.wait_for_selector("#agentInstructionsModal .tk.chosen", timeout=15000)
    begun = page.evaluate("""() => { const m = document.getElementById('agentInstructionsModal');
        return { kept: m.querySelectorAll('.tk.kept').length, chosen: [...m.querySelectorAll('.tk.chosen')].map(t => t.textContent), line: (m.querySelector('.tk-began') || {}).textContent || '',
                 under: getComputedStyle(m.querySelector('.tk.kept') || m.querySelector('.tk')).textDecorationLine, ring: getComputedStyle(m.querySelector('.tk.chosen')).boxShadow !== 'none' }; }""")
    page.evaluate("() => { document.querySelector('#agentInstructionsModal .close-modal, #agentInstructionsModal .agent-instructions-close, #closeAgentInstructions').click(); }")
    check("... and the dialog of the turn that was written on shows what it began with: the tokens kept from the first reply with a line under them, the token chosen by hand ringed, "
          "and the strip saying how many are kept and which was chosen",
          begun["kept"] == seen["i"] and begun["chosen"] == [str(choice.get("chosen"))] and begun["ring"] is True and (begun["under"] == "underline" or begun["kept"] == 0)
          and begun["line"].endswith("Chosen by hand (ringed): " + taken + "."), (begun, taken))
