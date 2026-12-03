

# ---- the Pathfinder (docs/ARCHITECT_DESIGN.md §2.11-§2.14): the helpers of its section ----
def walk_simplify(page, wa, edition, user):
    """The report in plain language, asked for (0366): Simplify, on the Answer tab of the finished analysis on screen. One call on the server - the Rewriter's, under the analysis' own chain, and
    no query of its own. The plain version is shown at once, and is kept; the call's card stands in the left pane where the run's own cards end, and the run's cost and time are raised by the
    call's on the closing card and the strip. Asked of the server again, it comes back as kept, with no call."""
    state = lambda: page.evaluate("""() => { const b = document.querySelector('#content-answer .simplified-summary-btn'), s = document.querySelector('#streamOutput .sp-stream'), d = s.querySelector(':scope > .sp-done');      // noqa: E731
        const rw = s.querySelector('.sp-turn[data-turn="rewrite"]'), said = d.querySelector('.head .nums').textContent.split(' · '), num = (name, k) => [Number(d.getAttribute(name)), said[said.length - k]];
        const kept = responses[currentResponseIndex] || {};
        return { word: b ? b.querySelector('.simplified-text').textContent : null, hover: b ? b.title : null, turning: b ? b.classList.contains('loading') : null, view: currentData.summaryViewMode, has: !!currentData.simplifiedAnswer,
                 card: rw ? { n: rw.querySelector('.n').textContent, kind: rw.querySelector('.kind').textContent, meta: rw.querySelector('.meta').textContent, seat: rw.querySelector('.sp-prompt').dataset.agent,
                              chain: rw.querySelector('.sp-prompt').dataset.chain, open: rw.hasAttribute('open'), call: rw.querySelector('.sp-prompt').dataset.call,
                              after: [rw.previousElementSibling.getAttribute('data-turn'), ((rw.previousElementSibling.previousElementSibling.querySelector('.in') || {}).textContent || '').slice(0, 6)],
                              then: rw.nextElementSibling.className.split(' ')[0] } : null,
                 cost: num('data-cost', 2), secs: num('data-secs', 1), strip: (document.querySelector('#streamOutput .sp-strip .spent') || {}).textContent,
                 kept: !!kept.simplifiedAnswer, keptCard: /data-turn="rewrite"/.test(kept.streamOutput || ''), chain: String(currentData.chain_id), thread: String(currentData.thread_id) }; }""")
    rows0, month0, was = usage_rows(wa, edition, user), month_queries(page), state()
    check("a finished analysis has no plain version: the Answer tab's button says Simplify, and the left pane has no Rewrite card - the run ended with its report (0366). The Rewriter's one call "
          "in it put its steps into plain words (0367)",
          was["word"] == "Simplify" and was["hover"] == "Write this report in plain language" and was["turning"] is False and was["view"] == "technical" and not was["has"] and was["card"] is None
          and sum(1 for r in rows0 if str(r.get("agent")) == "Rewriter" and str(r.get("chain_id")) == was["chain"]) == 1 and was["cost"] and was["secs"], was)
    page.click("#content-answer .simplified-summary-btn")
    page.wait_for_function("() => currentData.summaryViewMode === 'simplified'", timeout=60000)
    now, new = state(), usage_rows(wa, edition, user)[len(rows0):]
    check("Simplify: the plain version is written by one call - the Rewriter's, logged under the analysis' own chain - and shown as soon as it is there; the button now says Technical. It is no "
          "query of its own: the month's count stands",
          now["word"] == "Technical" and now["hover"] == "Show the technical report" and now["turning"] is False and now["view"] == "simplified" and now["has"]
          and [(str(r.get("agent")), str(r.get("chain_id"))) for r in new] == [("Rewriter", was["chain"])] and month_queries(page) == month0, (now, [(r.get("agent"), r.get("chain_id")) for r in new]))
    spent = was["cost"][0] + float(new[0].get("cost") or 0) if new else None        # the usage row keeps the call's cost to four places
    check("... the call's card stands in the left pane where the run's own cards end - after the replay's row and the card of the steps in plain words, before the closing card -, shut, on the "
          "Rewriter's seat with the button to its prompt, the seat's second in the chain; and the run's cost and time are raised by the call's on the closing card and on the strip",
          now["card"] and (now["card"]["n"], now["card"]["kind"], now["card"]["seat"], now["card"]["chain"], now["card"]["open"]) == ("Rewrite", "plain-language version", "Rewriter", was["chain"], False)
          and now["card"]["after"] == ["plain", "REPLAY"] and now["card"]["then"] == "sp-done" and now["card"]["call"] == "2"
          and "$" in now["card"]["meta"] and now["cost"][0] > was["cost"][0] and abs(now["cost"][0] - spent) < 1e-4 and now["secs"][0] > was["secs"][0]
          and now["strip"] == "$%.2f" % now["cost"][0] == now["cost"][1] and now["kept"] and now["keptCard"], (now, was["cost"], was["secs"], spent))
    again = page.evaluate("""async ([thread, chain]) => { const r = await window.authService.fetch('/simplify', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ thread_id: thread, chain_id: chain }) });
        const lines = (await r.text()).split('\\n').filter(l => l.trim()).map(l => JSON.parse(l)), made = (lines[lines.length - 1] || {}).simplify || {};
        return [r.status, made.text === currentData.simplifiedAnswer, (made.card || {}).seat]; }""", [was["thread"], was["chain"]])
    check("... the server keeps the plain version with the analysis: asked again, it comes back as kept and no call is made",
          again == [200, True, "Rewriter"] and len(usage_rows(wa, edition, user)) == len(rows0) + 1, again)
