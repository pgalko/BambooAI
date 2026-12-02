// edit.js - the report of a finished analysis changed by hand (0390, the product owner: Edit beside Ask and Copy in
// the Answer tab, as in the synthesis; an edit changes the report itself, and no copy of the text before is kept).
//
// Text selected in the Answer tab of a finished analysis gets Edit on the bar (selection.js). Edit opens the part of
// the report the selection is mostly in (0391: until then the part it began in - the heading above, where a paragraph
// was selected from its end to the line over it) - a paragraph, a heading, a list, a table - where it stands, as the
// text it was written as: plain, with its marks; a heading without them. Save keeps it; Cancel, or Escape, leaves it
// as it was.
// In a heading Enter saves. A box emptied takes its part out of the report; a blank line in it makes two parts. One
// text at a time, in the version on screen: the technical report, or its plain version.
//
// The report is the server's (analyst/edit.py). The page reads it when Edit is first pressed on a chain (GET
// /report/<thread>/<chain>): each version's own text, and the lines the session put under it, which are not the
// person's to change. Save sends the version whole - its other parts as they are - with the stamp of the report read
// (POST /report/edit). What comes back is the report from then on: the tab is drawn from it, and the page's copy of
// the chain holds it - both versions, the head's title and sources, when it was edited. The tab says when, in a line
// over the title; the export says it in its head (pdf-export.js).
//
// How a part of the tab is traced to its text: the tab is drawn as it always was. The version is drawn once more, in
// a holder of its own, block by block (content-rendering.js markdownBlocks: the blocks' sources joined are the text),
// each block's element knowing its number, and dressed as the tab is (simplify.js build.dressed). A part
// of the tab is the block that has its place there and reads as it does. A part that is none of the version's own - a
// line of the session, the list of sources - cannot be changed, and Edit says so.
//
// A chain's copy of the page can be older than the record: one saved before its report was changed. The server sends
// the report with such a chain (app.py load_thread), and the tab is drawn from it when the chain is shown.
//
// The box a text is changed in - its markup, its height, its cursor - is the synthesis's too (synthesis.js): lent as
// EditUI.box. The page's words sit in WORDS; nothing here reaches a prompt.
//
// window.EditUI = { initialize, part, start, holds, restore, box, WORDS }

(function () {
    'use strict';

    const WORDS = {
        save: 'Save', cancel: 'Cancel',
        cited: mark => mark + ' stays a link',
        edited: when => 'Edited ' + when,
        fixed: 'This part of the answer cannot be edited.',
        moved: 'The report was changed elsewhere. It is shown as it stands now.',
        unread: 'The report could not be read', none: 'The change was not saved', unreachable: 'the server could not be reached',
        wait: 'A change to the report is being saved. Wait for it.',
    };
    const CHARS = 20000;                                                    // of a text in its box
    const CITED = /\[(?:cells?|figs?)\s+\d[^\]]*\]|\[D\d+\.\d+\]|\[C\.\d+\]/i;      // a citation, as a report writes one
    const VERSION = { technical: 'technical', simplified: 'plain' };        // the Answer tab's two views, as the server names the report's versions
    const WIDE = ['table', 'code'];                                         // the blocks whose lines are not broken in the box: each is a row, or a line of code

    let kept = {};         // chain id -> its report as the server keeps it (analyst/edit.py view()), each version with how it is drawn once that was asked
    let open = null;       // the text being changed: {entry, report: the report it is a text of, version, k: its block, was: the block's text, part: its element in the tab, form, saving}
    let reading = false;   // a report is being read from the server

    // ------------------------------------------------------------ helpers
    function esc(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
    function byId(id) { return document.getElementById(id); }
    function say(text) { if (typeof showSystemMessage === 'function') showSystemMessage(text); }
    function running() { return typeof queryRunning !== 'undefined' && queryRunning; }
    function holder(html) { const d = document.createElement('div'); d.innerHTML = html || ''; return d; }
    const tools = () => window.ExplainUI.text;
    // the text of the Answer tab: what the report is drawn into; and which of the report's versions is on screen
    const answer = () => { const tab = byId('content-answer'); return tab ? tab.querySelector('.markdown-content') : null; };
    const version = () => VERSION[window.ExplainUI.view('answer')];
    // the parts of a text, top to bottom: its elements
    const tops = root => Array.from(root.children).filter(e => e.nodeType === 1);
    // what a part reads as, for telling two parts apart: its letters and digits - none of what is drawn into it
    const letters = part => tools().read(part).text.replace(/[^\p{L}\p{N}]+/gu, '');
    const day = t => new Date(t * 1000).toLocaleDateString(undefined, { day: 'numeric', month: 'short', year: 'numeric' });
    const here = entry => responses[currentResponseIndex] === entry && !running();
    // the text being changed, while its box is in the page: a tab drawn again takes the box with it
    function changing() {
        if (open && !byId('contentOutput').contains(open.form)) open = null;
        return open;
    }

    // ------------------------------------------------------------ the box (the synthesis's too)
    const box = {
        // The box a text is changed in, as markup: the text as it was written, Save and Cancel under it, and at the
        // right what the box says of the text. o: {kind: a class of the text's kind, text, max: its length at most,
        // wide: its lines are not broken, off: it is being saved, save: it can be saved, hint}
        html(o) {
            const off = o.off ? ' disabled' : '';
            return '<form class="xp-edit' + (o.kind ? ' ' + o.kind : '') + '"><textarea rows="1" maxlength="' + o.max + '"' + (o.wide ? ' wrap="off"' : '') + off + '>' + esc(o.text) + '</textarea><div class="row">' +
                '<button type="submit" class="ui-btn primary sm"' + (o.off || !o.save ? ' disabled' : '') + '>' + WORDS.save + '</button>' +
                '<button type="button" class="ui-btn sm" data-act="unedit"' + off + '>' + WORDS.cancel + '</button>' +
                (o.hint ? '<span class="hint">' + esc(o.hint) + '</span>' : '') + '</div></form>';
        },
        // the box as tall as its text: the text's height, and the box's own lines above and below it
        fit(field) { if (field.scrollHeight) { field.style.height = 'auto'; field.style.height = field.scrollHeight + field.offsetHeight - field.clientHeight + 'px'; } },
        // the cursor in the box: the words selected in the page are selected in it where its text has them once, so
        // that typing replaces them; at the text's end otherwise
        aim(field, quote) {
            const was = field.value, k = quote ? was.indexOf(quote) : -1, once = k >= 0 && was.indexOf(quote, k + 1) < 0;
            field.focus();
            field.setSelectionRange(once ? k : was.length, once ? k + quote.length : was.length);
        },
    };

    // ------------------------------------------------------------ a version, as its blocks and as the tab draws it
    // A version drawn as the tab draws it, in a holder of its own: its own text's blocks (content-rendering.js
    // markdownBlocks), and the parts they make - each part of the version's own text knows the block it was drawn
    // from; the lines under the text know none
    function drawn(report, v) {
        const one = report[v];
        if (!one.drawn) {
            const blocks = markdownBlocks(one.text), numbered = blocks.map((b, k) => b.html.replace(/^\s*<[a-z][\w-]*/i, tag => tag + ' data-k="' + k + '"')).join('');
            const made = holder(window.SimplifyUI.build.dressed(numbered + markdownToHtml(one.under), report.sources));
            try { renderLatex(made); } catch (e) { /* the formulas stay as they were written */ }
            one.drawn = { blocks, parts: tops(made) };
        }
        return one.drawn;
    }
    // The block a part of the tab was drawn from: the part has the place among the tab's parts - what is drawn into the
    // tab left out - that its twin has in the version drawn afresh, and reads as the twin does. Nothing for a part
    // that is none of the version's own text, or where the tab holds another text than the report read
    function blockOf(report, v, part) {
        const twin = drawn(report, v).parts[tops(answer()).filter(e => !e.matches(tools().ours)).indexOf(part)], k = twin ? twin.getAttribute('data-k') : null;
        return k != null && letters(twin) === letters(part) ? Number(k) : null;
    }
    // a block's text as its box holds it: as it was written, the blank lines after it left out; a heading's words
    const textOf = b => (b.type === 'heading' ? b.words : b.raw.replace(/\s+$/, ''));
    // The version with one of its blocks as the box leaves it: a heading under its marks again, on one line; any other
    // as typed; the lines that ended the block end it still. A block emptied is gone
    function rebuilt(blocks, k, said) {
        const b = blocks[k], ends = /\n*$/.exec(b.raw)[0];
        const mine = !said.trim() ? '' : (b.type === 'heading' ? '#'.repeat(b.depth) + ' ' + said.replace(/\s+/g, ' ').trim() : said.replace(/\s+$/, '')) + ends;
        return blocks.map((x, i) => (i === k ? mine : x.raw)).join('');
    }

    // ------------------------------------------------------------ the report taken, the tab dressed
    // The Answer tab says when its report was changed by hand: a line over the report's text, no part of it
    function dress() {
        const tab = byId('content-answer'), body = answer(), at = currentData.reportHead && currentData.reportHead.edited;
        let line = tab ? tab.querySelector('.answer-edited') : null;
        if (line && !at) line.remove();
        if (!body || !at) return;
        if (!line) { line = document.createElement('div'); line.className = 'answer-edited'; body.before(line); }
        line.textContent = WORDS.edited(day(at));
    }
    // The report as the server keeps it, taken as a chain's: into the page's copy of the chain - the head's title and
    // sources and when the report was edited, both versions, the answer in the chain's kept markup. Where the chain is
    // on screen (`shown`) it is drawn: the technical report by the page's own function (content-rendering.js), then
    // the version that was on screen, and the tab says when the report was edited
    function take(entry, report, shown) {
        const technical = report.technical.text + report.technical.under, plain = report.plain ? report.plain.text + report.plain.under : null;
        const body = window.SimplifyUI.build.dressed(markdownToHtml(technical), report.sources), markup = holder(entry.contentOutput), keptBody = markup.querySelector('#content-answer .markdown-content');
        entry.reportHead = Object.assign({}, entry.reportHead, { title: report.title, sources: report.sources, edited: report.edited });
        entry.technicalAnswer = '<div class="markdown-content content-body">' + body + '</div>';
        if (plain != null) entry.simplifiedAnswer = plain;
        if (keptBody) { keptBody.innerHTML = body; entry.contentOutput = markup.innerHTML; }
        if (typeof localforage !== 'undefined') Promise.resolve(localforage.setItem('responses', responses)).catch(() => { /* the page's copy is a courtesy */ });
        if (!shown) return;
        const view = currentData.summaryViewMode;
        currentData.reportHead = entry.reportHead;
        if (plain != null) currentData.simplifiedAnswer = plain;
        updateTabContent('answer', technical);
        if (view === 'simplified' && plain != null) window.SimplifyUI.show('simplified');
        dress();
    }

    // ------------------------------------------------------------ Edit
    // The part of the Answer tab a selection can be changed in by hand - of the parts it runs through, the one that
    // holds most of it (explain.js most()) - with the words it holds of that part: {chain, thread, part, quote}.
    // Nothing outside the report's text, in what is drawn into it or in its list of sources; where no finished
    // analysis is on screen or one is running; while a text is being changed already. Once the chain's report was
    // read, a part that is none of the version's own text is no part to change: what the selection holds of it counts
    // for nothing
    function part(range) {
        const entry = window.ExplainUI.finished(), body = answer();
        if (!entry || running() || changing() || !body) return null;
        const T = tools(), report = kept[entry.chain_id], v = version(), own = new Map(), map = T.read(body);
        const of = node => {
            let top = node.parentElement;
            if (top === body || top.closest('.answer-sources')) return null;
            while (top.parentNode !== body) top = top.parentNode;
            if (!own.has(top)) own.set(top, !report || blockOf(report, v, top) != null);
            return own.get(top) ? top : null;
        };
        const at = T.most(map, range, of);
        return at ? { chain: entry.chain_id, thread: entry.thread_id, part: at.part, quote: map.text.slice(at.from, at.to + 1) } : null;
    }
    // Edit on a selection (selection.js): the box of the part it is mostly in, in the part's place, the cursor in it. The
    // chain's report is read first where the page has not read it; one changed elsewhere since the chain's copy was
    // taken is shown as it stands, and nothing is opened
    function start(at) {
        const entry = window.ExplainUI.finished();
        if (changing() || reading || !entry || String(entry.chain_id) !== String(at.chain)) return;
        if (kept[at.chain]) { edit(entry, kept[at.chain], at); return; }
        reading = true;
        window.authService.fetch('/report/' + encodeURIComponent(entry.thread_id) + '/' + encodeURIComponent(entry.chain_id))
            .then(r => r.json()).catch(() => null).then(d => {
                const report = d && d.report ? d.report : null, copy = (entry.reportHead && entry.reportHead.edited) || null;
                reading = false;
                if (!report) { say(d ? WORDS.fixed : WORDS.unread + ': ' + WORDS.unreachable + '.'); return; }
                kept[at.chain] = report;
                if (report.edited !== copy) { take(entry, report, here(entry)); say(WORDS.moved); }
                else if (here(entry)) edit(entry, report, at);
            });
    }
    function edit(entry, report, at) {
        const body = answer(), v = version(), k = body && body.contains(at.part) && report[v] ? blockOf(report, v, at.part) : null;
        if (k == null) { say(WORDS.fixed); return; }
        const b = drawn(report, v).blocks[k], was = textOf(b), cited = CITED.exec(was);
        const form = holder(box.html({ kind: b.type === 'heading' ? 'heading' : '', text: was, max: CHARS, wide: WIDE.includes(b.type), save: true, hint: cited ? WORDS.cited(cited[0]) : '' })).firstElementChild;
        open = { entry, report, version: v, k, was, part: at.part, form };
        at.part.classList.add('xp-held');
        at.part.after(form);
        box.fit(form.querySelector('textarea'));
        box.aim(form.querySelector('textarea'), at.quote);
    }
    // Cancel, Escape: the text as it was
    function shut() {
        if (!open) return;
        open.part.classList.remove('xp-held');
        open.form.remove();
        open = null;
    }
    // Save: the version whole as the box leaves it - nothing is sent where nothing was changed. What the server keeps
    // is the report from then on (take()). Where it keeps nothing the reason is said and the box stays as typed, a
    // text of the report it was opened on; where the server refused, the report is read again at the next Edit
    function save() {
        const o = changing();
        if (!o || o.saving) return;
        const field = o.form.querySelector('textarea'), report = o.report, chain = o.entry.chain_id;
        if (field.value.trim() === o.was.trim()) { shut(); return; }
        const set = off => { o.saving = off; o.form.querySelectorAll('textarea, button').forEach(e => { e.disabled = off; }); };
        set(true);
        window.authService.fetch('/report/edit', { method: 'POST', headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ thread_id: o.entry.thread_id, chain_id: chain, version: o.version, text: rebuilt(drawn(report, o.version).blocks, o.k, field.value), as_of: report.edited }) })
            .then(r => r.json()).catch(() => null).then(d => {
                set(false);
                if (d && d.report) {
                    kept[chain] = d.report;
                    if (open === o) shut();
                    take(o.entry, d.report, here(o.entry));
                } else {
                    if (d) delete kept[chain];
                    say((d && d.error) || WORDS.none + ': ' + WORDS.unreachable + '.');
                }
            });
    }
    // an analysis may not start while a change is being saved: the report it would read is on its way to the record
    function holds() {
        const o = changing();
        if (!o || !o.saving) return false;
        say(WORDS.wait);
        return true;
    }
    // A chain shown again (loadResponseContent): no text is being changed. A report that came with the chain - changed
    // since the chain's copy was saved - is taken and drawn; the tab says when its report was edited
    function restore(entry) {
        const report = entry ? entry.report : null;
        open = null;
        if (!report) { dress(); return; }
        delete entry.report;
        kept[entry.chain_id] = report;
        take(entry, report, true);
    }

    // the box in the content pane: what is typed makes it grow; its Save, its Cancel; Enter in a heading's saves; Escape leaves it
    function initialize() {
        const mine = e => { const o = changing(); return o && e.target.closest && e.target.closest('.xp-edit') === o.form ? o : null; };
        document.addEventListener('input', e => { if (mine(e)) box.fit(e.target); });
        document.addEventListener('submit', e => { if (mine(e)) { e.preventDefault(); save(); } });
        document.addEventListener('click', e => { if (mine(e) && e.target.closest('[data-act="unedit"]')) shut(); });
        document.addEventListener('keydown', e => {
            const o = changing();
            if (!o || o.saving) return;
            if (e.key === 'Escape') shut();
            else if (e.key === 'Enter' && mine(e) && o.form.classList.contains('heading')) { e.preventDefault(); save(); }
        });
    }

    window.EditUI = { initialize, part, start, holds, restore, box, WORDS };
})();
