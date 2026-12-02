// selection.js - asking about a selection (2026-11-27, the product owner's pick of three mockups).
//
// Text selected in the content pane gets a small bar beside it: Ask, Copy. The bar takes no focus, so the selection
// stays and copies as on any page. The popup this replaces opened a query box at every mouse-up and put the cursor in
// it, which dropped the selection: nothing could be copied out of a tab.
//
// Ask puts the selection on the query box as a quote and the cursor there - one place to type. The question typed in
// the box is asked about the quoted passage and explained where the passage stands (explain.js): no analysis starts.
// So Ask is on the bar only where a selection can be explained - in the text of a finished analysis' Answer, Code or
// Results tab, and in what was asked there or about a plot; elsewhere the bar copies. A plot is quoted whole, by its
// chat button (content-rendering.js): its name on the box, its picture beside it. The quote goes when the box is
// emptied (core.js emptyComposer), by its ×, and with the analysis it was taken from.
//
// A thread's synthesis has the bar too (0387): in its document Ask opens a line under the paragraph, where the
// question is typed and its answer will stand (synthesis.js) - the query box is not in view there.
//
// Edit is on the bar where the text selected can be changed by hand: in the synthesis's document (0389) and in the
// Answer tab of a finished analysis (0390, edit.js), where it opens the text the selection stands in.
//
// The bar stays with its selection (0391). Where the text is scrolled or the window resized it is put beside the
// selection again, and it goes only when the selection is scrolled out of sight: until then it went at the first
// scroll, also one of a few pixels that nobody meant, as a trackpad or a mouse makes when its button is let go. And
// a press where text can be selected lets go of what is selected: the browser takes a press on selected text for the
// start of dragging that text away, so the same passage selected a second time gave no selection, and no bar.
//
// window.SelectionUI = { initialize, send, unquote, plot }

(function () {
    'use strict';

    const ICON = {
        ask: '<svg viewBox="0 0 24 24"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg>',
        copy: '<svg viewBox="0 0 24 24"><rect x="9" y="9" width="13" height="13" rx="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/></svg>',
        edit: '<svg viewBox="0 0 24 24"><path d="M12 20h9"/><path d="M16.5 3.5a2.12 2.12 0 0 1 3 3L7 19l-4 1 1-4z"/></svg>',
    };
    const WORDS = { ask: 'Ask', copy: 'Copy', copied: 'Copied', edit: 'Edit' };
    const GAP = 8;                              // from the bar to the selection, and to the window's edge
    const COPIED_MS = 900;                      // how long Copy says it has copied before the bar goes
    const LINE = 16;                            // a line of text, in pixels: where the wheel counts in lines

    let bar = null;        // the bar, one for the page
    let pressed = false;   // the press under way began in the content pane, with the main button
    let later = 0;         // the timer that takes the bar away after a copy
    let place = null;      // where the passage quoted on the query box stands, with its words (explain.js place())
    let host = null;       // where the selection the bar stands beside lies (hosts())
    let spot = null;       // how the bar stands by its selection: {dx: the pointer from the selection's left edge, over: it left the selection at its first line, view: what the text scrolls in}

    const byId = id => document.getElementById(id);
    const selected = () => { const s = window.getSelection(); return s && s.rangeCount ? s.toString().trim() : ''; };
    // Where text can be selected for the bar, and what Ask does there. The content pane: the passage goes onto the query
    // box and is explained where it stands (explain.js). The document of a thread's synthesis, while it is on screen:
    // the question is typed under the passage's paragraph (synthesis.js). Each: its element, a selection's place in it -
    // nothing where it cannot be asked about - and Ask on a place; and, where its text can be changed by hand (0389),
    // the text a selection stands in - nothing where it cannot be changed - and Edit on it: in the content pane the
    // part of a finished analysis' report (edit.js, 0390)
    function hosts() {
        const doc = window.SynthesisUI || null, text = doc ? doc.asks.root() : null, report = window.EditUI || null;
        return [{ root: byId('contentOutput'), place: range => window.ExplainUI.place(range), ask: quote, part: range => (report ? report.part(range) : null), edit: at => report.start(at) }]
            .concat(text ? [{ root: text, place: doc.asks.place, ask: doc.asks.start, part: doc.edits.part, edit: doc.edits.start }] : []);
    }
    const hostOf = node => hosts().find(h => h.root.contains(node)) || null;

    function hide() {
        clearTimeout(later);
        bar.classList.remove('on');
    }

    // the selection the bar stands beside is no more: the bar goes. And the quote goes with the analysis it was taken
    // from - another chain on screen, or a run begun
    function settle() {
        if (bar.classList.contains('on') && !selected()) hide();
        if (place && !window.ExplainUI.stands(place)) setQuote(null);
    }

    // what a node's text scrolls in, up and down - the nearest element that does; none where only the page does
    function scrolling(node) {
        for (let el = node.nodeType === 1 ? node : node.parentElement; el && el !== document.body; el = el.parentElement) {
            if (el.scrollHeight > el.clientHeight && /auto|scroll/.test(getComputedStyle(el).overflowY)) return el;
        }
        return null;
    }

    // The bar for a selection the pointer has just made (x, y: where it was let go), with Ask only where the selection
    // can be asked about, and Edit only where its text can be changed, where it lies (`from`)
    function show(range, x, y, from) {
        const box = range.getBoundingClientRect(), line = [...range.getClientRects()].find(r => r.height) || box;
        clearTimeout(later);
        host = from;
        bar.querySelector('.copy span').textContent = WORDS.copy;
        bar.classList.toggle('copies', !host.place(range));
        bar.classList.toggle('edits', !!(host.part && host.part(range)));
        bar.classList.add('on');
        spot = { dx: x - box.left, over: y <= line.bottom, view: scrolling(range.commonAncestorContainer) };
        stand(range);
    }
    // The bar put beside its selection as the selection stands now: outside the end the pointer left it at - over its
    // first line or under its last, not on the selection. Where the window has no room there, at the other end; and
    // where it has none at either - a selection taller than the window - at the window's edge on the pointer's side.
    // Of a selection scrolled partly out of sight, the part in sight is what the bar stands beside; one wholly out of
    // sight has no bar
    function stand(range) {
        const box = range.getBoundingClientRect(), view = spot.view ? spot.view.getBoundingClientRect() : box;
        const top = Math.max(box.top, view.top, 0), bottom = Math.min(box.bottom, view.bottom, window.innerHeight);
        if (bottom <= top) { hide(); return; }
        const w = bar.offsetWidth, h = bar.offsetHeight, low = window.innerHeight - h - GAP;
        const over = top - h - GAP, under = bottom + GAP, [near, far] = spot.over ? [over, under] : [under, over];
        const fits = at => at >= GAP && at <= low;
        bar.style.left = Math.max(GAP, Math.min(box.left + spot.dx - w / 2, window.innerWidth - w - GAP)) + 'px';
        bar.style.top = (fits(near) ? near : fits(far) ? far : Math.max(GAP, Math.min(near, low))) + 'px';
    }

    // The end of a press that began where text can be selected, once the browser has settled what is selected (a click
    // inside a selection clears it only after the mouse-up): the bar for a selection that lies in one such place,
    // wherever the pointer was let go. None for text selected in a field being typed in
    function offer(e) {
        const range = selected() ? window.getSelection().getRangeAt(0) : null, held = range && range.commonAncestorContainer;
        const where = held && (held.nodeType === 1 ? held : held.parentElement);
        const typing = document.activeElement.matches('input, textarea, [contenteditable]');
        const from = where && !typing ? hostOf(where) : null;
        if (from) show(range, e.clientX, e.clientY, from);
        else hide();
    }

    // Copy, as the keyboard does it: the selection itself, a table as a table
    function copy() {
        if (!document.execCommand('copy')) return;
        bar.querySelector('.copy span').textContent = WORDS.copied;
        later = setTimeout(hide, COPIED_MS);
    }

    // Ask, in the content pane: a place onto the query box - the selection's, a plot's -, the cursor there; the left pane
    // opened first where it is folded away. No place: nothing can be asked there
    function quote(at) {
        const pane = byId('leftPanel');
        hide();
        if (!at) return;
        setQuote(at);
        if (pane.classList.contains('collapsed')) byId('collapseButton').click();
        byId('queryInput').focus();
    }

    // The quote on the query box - of a place, or none: its first words on one line, the passage whole under the pointer;
    // where the place is a plot's, the plot's picture beside them, once it is taken
    function setQuote(at) {
        const chip = byId('queryQuote'), words = chip.querySelector('.t'), shot = chip.querySelector('img'), text = at ? at.quote : '';
        place = at;
        chip.classList.toggle('on', !!at);
        words.textContent = text.replace(/\s+/g, ' ');
        words.title = text;
        shot.removeAttribute('src');
        if (at) window.ExplainUI.picture(at).then(image => { if (image && place === at) shot.setAttribute('src', 'data:image/png;base64,' + image); });
    }

    function initialize() {
        bar = document.createElement('div');
        bar.className = 'selection-bar';
        bar.innerHTML = '<button type="button" class="ask">' + ICON.ask + WORDS.ask + '</button><span class="sep"></span>' +
            '<button type="button" class="copy">' + ICON.copy + '<span>' + WORDS.copy + '</span></button><span class="sep"></span>' +
            '<button type="button" class="edit">' + ICON.edit + WORDS.edit + '</button>';
        document.body.appendChild(bar);
        bar.addEventListener('mousedown', e => e.preventDefault());      // a press on the bar is not a click elsewhere: the selection stays
        // Ask, Edit: on the selection as it stands now, where it still can be asked about, or changed
        const act = (find, go) => () => {
            const at = selected() && host && host[find] ? host[find](window.getSelection().getRangeAt(0)) : null;
            hide();
            if (at) host[go](at);
        };
        bar.querySelector('.ask').addEventListener('click', act('place', 'ask'));
        bar.querySelector('.edit').addEventListener('click', act('part', 'edit'));
        bar.querySelector('.copy').addEventListener('click', copy);
        // A press anywhere but on the bar takes the bar away; one with the main button that begins where text can be
        // selected may end as a selection there (the other buttons are the browser's: its own menu, its scrolling).
        // Such a press lets go of what is selected, as a press on the page does - but at once, not when it ends: left
        // selected, a press on it would drag the text away and select nothing. Not a press that adds to the selection
        // (Shift) or opens the browser's menu on it (Ctrl, on a Mac), the second of a double click, or one in a field
        document.addEventListener('mousedown', e => {
            if (bar.contains(e.target)) return;
            hide();
            pressed = e.button === 0 && !!hostOf(e.target);
            if (pressed && selected() && !(e.detail > 1) && !e.shiftKey && !e.ctrlKey && !e.target.closest('input, textarea, [contenteditable]')) window.getSelection().removeAllRanges();
        });
        document.addEventListener('mouseup', e => { if (pressed) { pressed = false; setTimeout(() => offer(e), 0); } });
        // The bar stays with its selection where the text is scrolled or the window resized: put beside it again. It
        // goes with it: Esc, the selection out of sight (stand()) or gone - also gone from under it when its tab is
        // drawn again, as a running analysis draws it, which the browser does not announce
        const follow = () => { if (bar.classList.contains('on') && selected()) stand(window.getSelection().getRangeAt(0)); };
        document.addEventListener('keydown', e => { if (e.key === 'Escape') hide(); });
        document.addEventListener('scroll', e => { if (e.target.contains(window.getSelection().anchorNode)) follow(); }, true);
        window.addEventListener('resize', follow);
        // The wheel turned over the bar scrolls the text the bar stands by, as it does beside the bar: the bar lies over
        // that text and is no part of it. The turn is taken from the browser, which by itself scrolls that text here
        // and nothing there - except a turn it is in the middle of, begun beside the bar: that one it goes on with
        bar.addEventListener('wheel', e => {
            if (!e.cancelable) return;
            const text = spot.view || document.scrollingElement, unit = e.deltaMode === 1 ? LINE : e.deltaMode === 2 ? text.clientHeight : 1;
            e.preventDefault();
            text.scrollBy(e.deltaX * unit, e.deltaY * unit);
        }, { passive: false });
        document.addEventListener('selectionchange', settle);
        new MutationObserver(settle).observe(byId('contentOutput'), { childList: true, subtree: true });
        byId('queryQuote').querySelector('button').addEventListener('click', () => { setQuote(null); byId('queryInput').focus(); });
    }

    window.SelectionUI = {
        initialize,
        // a typed question with a passage quoted on the box: asked about the passage and explained there; says whether it was
        send: question => { if (place) window.ExplainUI.ask(place, question); return !!place; },
        unquote: () => setQuote(null),
        // a plot's chat button: the plot onto the query box, where it can be asked about
        plot: box => quote(window.ExplainUI.figure(box)),
    };
})();
