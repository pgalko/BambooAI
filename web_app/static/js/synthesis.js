// synthesis.js - the synthesis of a thread (analyst/synthesis.py; docs/SYNTHESIS_DESIGN.md).
//
// The chains of a thread put together into one document the person keeps, in three steps, and nothing computed or
// drawn again. Pick: every chain Key, Supporting or Left out - a model's suggestion, the first time, says why -, of
// each its numbers in or out; its plots go where the chain goes (0399: a key chain's into its sections, a supporting
// chain's into the appendix, none of a chain left out); a line of the thread is taken out whole by its tick. Outline:
// the document's title and its sections, and the chains and plots each uses - a plot a row, dragged to its place, a
// plot left out in a tray under the appendix to be dragged back; no number stands there (0394) -, changed as the
// person likes before anything is written -
// and, in a box over Write, the person's instructions for the document (0386): what to lead with, what to stress or
// play down. They go with the writing, and with an outline made again, and are kept with the synthesis.
// Write: the document, a section at a time; then it is shown: the opening, the sections, the limitations, and an
// appendix - the table of the numbers kept, then the plots that stand in no section (0393: the table stood under the
// opening until then). Saving is a step of its own (0382): Save, in the document's bar, saves the thread whole with
// it, and reads Saved from then; a synthesis not saved stays with its thread, and goes with it.
//
// The document can be asked about (0387): text selected in it gets the page's bar (selection.js), and Ask opens a line
// under the paragraph - the question is typed where its answer will stand. One call answers; the passage stays
// marked, and what was asked about it stands in a note under it, as in a tab of an analysis. What was asked is kept
// with the synthesis, and goes when the document is written again.
//
// The document's texts can be changed by hand (0389): the bar's Edit opens the text the selection stands in - the
// title, a heading, a paragraph, a point of the limitations - where it stands, as plain text; Save keeps it with the
// synthesis, Cancel leaves it as it was. No call is made. The line under the title says the document was edited;
// written again it is another, and the question before replacing says that the edits go. The box is the one the
// Answer tab's report is changed in (edit.js, EditUI.box).
//
// The dialog is drawn whole whenever what it shows changes. Three things keep that from being felt (0391). It is not
// drawn under a press: the text pressed on would be taken from under the pointer, and a button pressed would be
// lost. A plot's picture on screen is kept, and every list is scrolled to where it stood once all is in its place: the
// document stays where it was. And a press that began in the dialog does not shut it, wherever it ends.
//
// The dialog is opened from the Workflow map (workflowGraph.js, head()): until a synthesis is written, from the bar at
// the top of the map - Create Synthesis -; then from its box over the chains, which lights the chains it is written
// from under the pointer (0375: one box, dashed until written, did both). In Saved workflows, the card of a thread
// with a synthesis has a Synthesis button: the workflow is brought on screen and the dialog opens on it - the one
// dialog, with every control (0385: until then a reader of its own; fromCard()).
//
// window.SynthesisUI = { head, open, holds, dressCard, asks, edits, build, lines, WORDS, state, records } - the dialog is made on
// first use; the ways in - the map's bar and box, the card's button - carry their own handlers

(function () {
    'use strict';

    const WORDS = {
        title: 'Synthesis', steps: ['Pick', 'Outline', 'Document'],
        sub: n => 'this thread · ' + n + (n === 1 ? ' chain' : ' chains'),
        marks: { key: 'Key', supporting: 'Supporting', out: 'Leave out' },
        mainLine: 'Main line', fromStart: 'Also from the start', fromChain: n => 'From chain ' + n,
        span: ns => ns.length === 1 ? 'chain ' + ns[0] : (ns[ns.length - 1] - ns[0] === ns.length - 1 ? 'chains ' + ns[0] + '–' + ns[ns.length - 1] : ns.length + ' chains'),
        tally: (k, s, o) => [[k, 'key'], [s, 'supporting'], [o, 'left out']].filter(x => x[0]).map(x => x[0] + ' ' + x[1]).join(' · '),
        notIn: 'not included', chain: n => 'chain ' + n, numbers: 'Numbers', plots: 'Plots', suggested: 'Suggested: ',
        count: (n, w) => n + ' ' + w + (n === 1 ? '' : 's'), nothing: 'nothing recorded', noCaption: n => 'Plot ' + n,
        verdict: { reproduced: 'reproduced', differed: 'differed', failed: 'replay failed', stopped: 'stopped', asked: 'asked a question' },
        inIt: 'In the synthesis', tallies: ['key chains', 'supporting', 'left out', 'numbers', 'key plots', 'supporting plots'],
        next: 'Next: outline', again: 'Suggest again', pickHelp: 'Suggest marks every chain with one model call, and says why. Change any mark. A chain\'s plots go with it.',
        noFigure: 'This plot is not on the page.', plotOf: (n, k) => 'chain ' + n + ' · plot ' + k,
        // what the outline says of the parts every synthesis has, each under the heading the document gives it (openingHead, limitsHead, keyNumbers, appendix)
        opening: 'The answer, in a few sentences. Written last, from the sections.',
        table: n => 'A table of the ' + WORDS.count(n, 'number') + ' you kept, each with its chain.',
        limits: 'From the chains\' own limitations and next steps.',
        appendixPart: 'The plots kept that stand in no section. × leaves one out of the synthesis.', appendixNone: 'No plot goes to the appendix.',
        addSection: '+ Section', newSection: 'New section', notPlaced: 'Not in a section', leftOut: 'Left out', dropHere: 'Drag a chain here: a section without one is not written.',
        unwritten: 'Nothing is written yet', outlineHelp: 'Click a name to change it. Drag sections, or the chains and plots between them. In a section × takes an item out of it; elsewhere × leaves it out of the synthesis.',
        write: 'Write', minute: 'About a minute.', query: ' Counts as one query.', outlineAgain: 'Outline again', back: 'Back to pick',
        instructions: { name: 'Custom instructions', optional: '— optional', hint: 'What to lead with, what to stress or play down, what to give in detail.' },
        replace: (when, edited, asked) => {
            const also = [edited ? 'your edits to it' : '', asked ? 'what was asked about it' : ''].filter(Boolean);
            return 'This replaces the synthesis written on ' + when + (also.length ? (also.length > 1 ? ', ' : ', and ') + also.join(' and ') : '') + '.';
        }, replaceYes: 'Replace', replaceNo: 'Keep it',
        ask: { hint: 'Ask about the words you selected', send: 'Ask', wait: 'An answer is being written. Wait for it.' },
        edit: { cited: n => '[chain ' + n + '] stays a link to chain ' + n },
        working: { pick: 'Marking the chains…', outline: 'Making the outline…', write: (d, of) => 'Writing ' + (d < of - 1 ? 'section ' + (d + 1) + ' of ' + (of - 1) : 'the opening') + '…' },
        keyNumbers: 'Appendix: key numbers', what: 'What', chainCol: 'Chain', numberCol: 'Number', limitsHead: 'Limitations and open questions',
        appendix: 'Appendix: supporting plots', contents: 'Contents', openingHead: 'Opening',
        by: (k, s, n, when, edited) => 'Synthesis of ' + (k + s) + ' of the thread\'s ' + n + ' chains: ' + k + ' key, ' + s + ' supporting · written ' + when + (edited ? ' · edited ' + edited : ''),
        since: n => n + (n === 1 ? ' chain was' : ' chains were') + ' added since this was written.', change: 'Change', pdf: 'PDF',
        flag: 'Not among the numbers you kept.', figure: k => WORDS.figureNo(k) + '.',
        figureNo: k => 'Figure ' + k, appendixNo: k => 'A' + k,       // what the document calls a plot: one in the text, one of the appendix (synthesis.py, write)
        busy: 'An analysis is running. Wait for it to end, or stop it.', wait: 'The synthesis is being made. Wait for it.',
        none: 'Nothing came back', unreachable: 'the server could not be reached', gone: 'This chain is not in the thread on the page.',
        box: { written: (n, on) => WORDS.count(n, 'chain') + ' · ' + on, open: 'Open',
               rows: ['Key', 'Supporting', 'Plots', 'Numbers', 'Written'], plots: (a, b) => a + ' in the text, ' + b + ' at the end' },
        bar: { said: 'No synthesis yet: synthesise all chains into single document', go: 'Create Synthesis' },
        keep: { save: 'Save', saving: 'Saving…', saved: 'Saved', tip: 'Save this thread and its synthesis', kept: 'Saved with its thread', tags: ['not saved', 'saved'] },
        pdfKicker: 'Synthesis', pdfChains: 'Chains', pdfPrepared: 'Prepared'
    };
    const ICON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/></svg>';
    const BOOKMARK = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M19 21l-7-5-7 5V5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2z"/></svg>';
    const MARKS = ['key', 'supporting', 'out'];
    const ASK_ICON = '<svg viewBox="0 0 24 24"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg>';
    const SEND_ICON = '<svg viewBox="0 0 24 24"><line x1="12" y1="19" x2="12" y2="5"/><polyline points="5 12 12 5 19 12"/></svg>';
    const QUESTION = 4000;         // characters of a question about the document, at most: as a question is kept (analyst/brief.py, QUESTION_CHARS)
    const INSTRUCTIONS = 1000;     // characters of the person's instructions for the document, at most: as the engine bounds them (analyst/synthesis.py, INSTRUCTIONS_CHARS)
    const TEXT = { title: 200, heading: 140, opening: 12000, section: 12000, limitations: 12000 };      // characters of a text of the document, at most: as the engine keeps one (TITLE_CHARS, HEADING_CHARS, TEXT_CHARS)

    const st = { open: false, thread: null, step: 'pick', chains: [], picks: null, why: {}, outline: null, instructions: '', record: null, figures: {},
                 opened: {}, folded: {}, busy: '', progress: null, confirm: false, saving: false,
                 note: '', line: null, asking: null,        // what was asked about the document: the note that is open, the question being typed, the exchange being written
                 edit: null };                              // the text of the document being changed by hand: which it is, as it was, as the box holds it
    const records = {};            // of each thread the page has asked about: {record} as the server keeps it, or {asking: true}
    let modal = null, opener = null;
    let press = null;              // where a press under way began in the dialog: its element (ensureModal)

    const esc = s => String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
    const say = text => { if (text && typeof showSystemMessage === 'function') showSystemMessage(text); };
    const running = () => typeof queryRunning !== 'undefined' && !!queryRunning;
    const day = t => new Date(t * 1000).toLocaleDateString(undefined, { day: 'numeric', month: 'short', year: 'numeric' });
    const hosted = () => !(typeof isSingleEdition === 'function' && isSingleEdition());
    const post = (url, body) => window.authService.fetch(url, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });

    // ------------------------------------------------------------ the thread on the page
    // the chains the map shows - a box to an analysis, the chain of it last on screen (branch.js) - that have ended
    function items() { return window.BranchUI ? window.BranchUI.items() : responses.slice(); }
    function ended(it) { return it && it.status !== 'framing' && it.status !== 'running' && it.chain_id != null; }
    // a chain's plots as the page holds them, in the order of its Plots tab: a Plotly figure as JSON text - read as
    // the tab reads it (content-rendering.js) -, or a picture. A finished chain's plots do not change: read once a dialog
    const held = {};
    function plotsOf(entry) {
        const key = entry ? String(entry.chain_id) : '';
        if (held[key]) return held[key];
        const d = document.createElement('div');
        d.innerHTML = (entry && entry.contentOutput) || '';
        const tab = d.querySelector('#content-plot');
        return (held[key] = tab ? Array.from(tab.querySelectorAll('.plot-container')).map(c => {
            const j = c.querySelector('[data-plotly-json]'), img = c.querySelector('img.plot-image');
            return j ? { json: j.getAttribute('data-plotly-json').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"') } : (img ? { png: img.getAttribute('src') } : null);
        }).filter(Boolean) : []);
    }
    function entryOf(id) { return responses.find(r => r && String(r.chain_id) === String(id)) || null; }
    // Saved or not (0382): a chain in Saved workflows carries its mark on the page (query-processing.js, storeFavourites).
    // A thread is saved where one of its chains is; its synthesis, where every chain it is written from is - one written
    // from chains added since the thread was last saved is not, until the thread is saved again
    function threadSaved(tid) { return responses.some(r => r && String(r.thread_id) === String(tid) && !!r.bookmark_type); }
    function kept(doc) {
        const ids = doc.kept.key.concat(doc.kept.supporting);
        return ids.length > 0 && ids.every(id => { const e = entryOf(id); return !!(e && e.bookmark_type); });
    }
    // what the server is told of the chains: each by its number on the map, its run, and how many plots the page holds
    function listing() {
        return items().map((it, i) => ended(it) ? { n: i + 1, id: String(it.chain_id), plots: plotsOf(entryOf(it.chain_id)).length } : null).filter(Boolean);
    }
    // The thread's lines: a line follows each chain's first follow-up; any other follow-up starts a line of its own,
    // after the lines begun before it. Each line: the chain it goes on from (none for the first), its chains
    function lines(list) {
        const at = new Map(list.map((it, i) => [String(it.chain_id), i]));
        const kids = {};
        list.forEach(it => { const p = it.parentChainId == null ? '' : String(it.parentChainId); if (at.has(p)) (kids[p] = kids[p] || []).push(it); });
        const queue = list.filter(it => !at.has(it.parentChainId == null ? '' : String(it.parentChainId))).map(it => [it, null]), out = [];
        while (queue.length) {
            queue.sort((a, b) => at.get(String(a[0].chain_id)) - at.get(String(b[0].chain_id)));
            const [start, from] = queue.shift(), line = { from, ns: [], ids: [] };
            for (let cur = start; cur;) {
                line.ns.push(at.get(String(cur.chain_id)) + 1); line.ids.push(String(cur.chain_id));
                const k = kids[String(cur.chain_id)] || [];
                k.slice(1).forEach(x => queue.push([x, cur]));
                cur = k[0];
            }
            out.push(line);
        }
        return out.map((l, k) => Object.assign(l, { name: l.from ? WORDS.fromChain(at.get(String(l.from.chain_id)) + 1) : (k ? WORDS.fromStart : WORDS.mainLine) }));
    }

    // ------------------------------------------------------------ the marks
    function mark(id) { return st.picks.chains[id] || 'out'; }
    // A chain's mark given, and with it its plots' (0399): a key chain's stand in its sections, a supporting chain's in the appendix, a chain left out has
    // none - as the suggestion marks them (analyst/synthesis.py, follow). The mark a chain has, given again, changes nothing: a plot placed otherwise in the
    // outline stays where it was put
    function setMark(id, m) {
        if (mark(id) === m) return;
        st.picks.chains[id] = m;
        ((st.chains.find(c => c.id === id) || {}).plots || []).forEach(p => { st.picks.plots[p.id] = m; });
    }
    function lineOff(mine) { return mine.every(c => st.picks.off.includes(c.id)); }
    function inUse(c) { return mark(c.id) !== 'out' && !st.picks.off.includes(c.id); }
    function tallies() {
        const use = st.chains.filter(inUse), n = m => st.chains.filter(c => inUse(c) && mark(c.id) === m).length;
        const ids = new Set(use.map(c => c.id)), owner = x => x.split(':')[0];
        const plots = m => Object.keys(st.picks.plots).filter(p => st.picks.plots[p] === m && ids.has(owner(p))).length;
        return [n('key'), n('supporting'), st.chains.length - use.length, st.picks.numbers.filter(i => ids.has(owner(i))).length, plots('key'), plots('supporting')];
    }

    // ------------------------------------------------------------ the pieces drawn
    const build = {
        seg(on, id) {
            return '<span class="ui-seg sy-seg">' + MARKS.map(m => '<span data-act="mark" data-id="' + esc(id) + '" data-mark="' + m + '"' +
                (m === on ? ' class="on ' + m + '"' : '') + '>' + WORDS.marks[m] + '</span>').join('') + '</span>';
        },
        head(sub) {
            const steps = '<span class="sy-steps">' + WORDS.steps.map((w, i) => {
                const k = ['pick', 'outline', 'doc'][i], on = st.step === k, off = k === 'doc' && !(st.record && st.record.document);
                return '<span class="' + (on ? 'on' : (off ? 'off' : '')) + '"><i>' + (i + 1) + '</i>' + w + '</span>';
            }).join('') + '</span>';
            return '<div class="sy-head"><div class="l"><span class="title">' + WORDS.title + '</span><span class="sub">' + esc(sub) + '</span></div>' + steps +
                '<span class="sp"></span><button class="x" data-act="close" aria-label="Close">×</button></div>';
        },
        // a plot's caption whole under the pointer, where the card or the chip shows only its first lines
        whole(caption) { return caption ? ' title="' + esc(caption) + '"' : ''; },
        // a chain cited: a chip that brings it on screen - in print, a quiet chip that does nothing
        cite(n, print) { return print ? '<span class="cite fig">' + WORDS.chain(n) + '</span>' : '<span class="sy-cite" data-act="cite" data-n="' + n + '">' + WORDS.chain(n) + '</span>'; },
        // a number as the document and the dialog say it: the estimate, the range, the unit
        value(x) { return esc(x.value) + (x.low != null && x.high != null ? ' <span class="iv">(' + esc(x.low) + ' to ' + esc(x.high) + ')</span>' : '') + (x.unit ? ' ' + esc(x.unit) : ''); },
        pickRow(c) {
            const m = mark(c.id), open = !!st.opened[c.id], verdict = c.status === 'answered' ? c.replay : c.status;
            const meta = [c.numbers.length ? WORDS.count(c.numbers.length, 'number') : '', c.plots.length ? WORDS.count(c.plots.length, 'plot') : ''].filter(Boolean).join(' · ') || WORDS.nothing;
            let body = '';
            if (open) {
                const nums = c.numbers.map(x => '<label class="sy-num' + (st.picks.numbers.includes(x.id) ? '' : ' off') + '"><input type="checkbox" data-act="num" data-id="' + esc(x.id) + '"' +
                    (st.picks.numbers.includes(x.id) ? ' checked' : '') + '><span class="est">' + build.value(x) + '</span><span class="t">' + esc(x.what) + '</span></label>').join('');
                const plots = c.plots.map((p, k) => '<div class="sy-plot' + ((st.picks.plots[p.id] || 'out') === 'out' ? ' off' : '') + '"><div class="th" data-act="zoom" data-plot="' + esc(p.id) + '"></div>' +
                    '<div class="cap"' + build.whole(p.caption) + '>' + esc(p.caption || WORDS.noCaption(k + 1)) + '</div></div>').join('');
                body = '<div class="sy-open">' + (nums ? '<div class="sy-lbl">' + WORDS.numbers + '</div><div class="sy-nums">' + nums + '</div>' : '') +
                    (plots ? '<div class="sy-lbl">' + WORDS.plots + '</div><div class="sy-plots">' + plots + '</div>' : '') + '</div>';
            }
            return '<div class="sy-chain ' + m + (open ? ' open' : '') + '" data-chain="' + esc(c.id) + '"><div class="sy-row"><span class="tw" data-act="unfold" data-id="' + esc(c.id) + '">' + (open ? '▾' : '▸') + '</span>' +
                '<span class="no">' + WORDS.chain(c.n) + '</span><div class="txt" data-act="unfold" data-id="' + esc(c.id) + '"><div class="q">' + esc(c.question) + '</div>' +
                (c.found ? '<div class="c">' + esc(c.found) + '</div>' : '') + (st.why[c.id] ? '<div class="why">' + WORDS.suggested + esc(st.why[c.id]) + '</div>' : '') + '</div>' +
                '<div class="meta"><span>' + esc(meta) + '</span>' + (WORDS.verdict[verdict] ? '<span class="v ' + esc(verdict) + '">' + WORDS.verdict[verdict] + '</span>' : '') + '</div>' +
                build.seg(m, c.id) + '</div>' + body + '</div>';
        },
        pick() {
            const by = {}; st.chains.forEach(c => { by[c.id] = c; });
            const rows = lines(items().filter(ended)).map(line => {
                const mine = line.ids.map(id => by[id]).filter(Boolean);
                if (!mine.length) return '';
                const off = lineOff(mine), folded = !!st.folded[line.ids[0]], t = k => mine.filter(c => mark(c.id) === k).length;
                return '<div class="sy-bh' + (off ? ' off' : '') + '"><span class="tw" data-act="fold" data-id="' + esc(line.ids[0]) + '">' + (folded || off ? '▸' : '▾') + '</span>' +
                    '<input type="checkbox" data-act="line" data-id="' + esc(line.ids[0]) + '"' + (off ? '' : ' checked') + '><b>' + esc(line.name) + '</b><span>' + esc(WORDS.span(line.ns)) + '</span>' +
                    '<span class="not">' + esc(off ? WORDS.notIn : WORDS.tally(t('key'), t('supporting'), t('out'))) + '</span></div>' + (folded || off ? '' : mine.map(build.pickRow).join(''));
            }).join('');
            const n = tallies();
            const side = '<div class="sy-side"><div class="ui-side-label">' + WORDS.inIt + '</div><div class="sy-tally">' + n.map((v, i) => '<span><b>' + v + '</b>' + WORDS.tallies[i] + '</span>').join('') + '</div>' +
                build.working() + '<button class="ui-btn primary sy-wide" data-act="next"' + (st.busy ? ' disabled' : '') + '>' + WORDS.next + '</button>' +
                '<button class="ui-btn sy-wide" data-act="suggest"' + (st.busy ? ' disabled' : '') + '>' + WORDS.again + '</button><div class="help">' + WORDS.pickHelp + '</div></div>';
            return '<div class="sy-body pick"><div class="sy-list">' + rows + '</div>' + side + '</div>';
        },
        working() {
            if (!st.busy) return st.error ? '<div class="sy-error">' + esc(st.error) + '</div>' : '';
            const w = st.busy === 'write' ? WORDS.working.write(st.progress ? st.progress.done : 0, st.progress ? st.progress.of : st.outline.sections.length + 1) : WORDS.working[st.busy];
            return '<div class="sy-working"><i></i>' + esc(w) + '</div>';
        },
        // What the outline places, each dragged to its place and taken out by its ×. A chain is a chip
        chain(id) {
            const c = st.chains.find(x => x.id === id);
            return c ? '<span class="sy-ch ' + (mark(id) === 'key' ? 'key' : 'sup') + '" draggable="true" data-drag="ch" data-id="' + esc(id) + '">' + WORDS.chain(c.n) +
                '<i data-act="drop-item" data-kind="ch" data-id="' + esc(id) + '">×</i></span>' : '';
        },
        // ... and a plot a row (0394): its grip, its picture, what the document will call it - `label` - over its caption, cut to two lines and whole under the pointer.
        // One left out (`out`, 0399) has no ×: it is dragged back
        row(id, label, out) {
            const p = plotOf(id);
            return p ? '<div class="sy-pt" draggable="true" data-drag="pt" data-id="' + esc(id) + '"><span class="grip">⋮⋮</span><span class="pt-th" data-act="zoom" data-plot="' + esc(id) + '"></span>' +
                '<span class="t"><b>' + label + '</b><span class="c"' + build.whole(p.caption) + '>' + esc(p.caption || WORDS.noCaption(id.split(':')[1])) + '</span></span>' +
                (out ? '' : '<i data-act="drop-item" data-kind="pt" data-id="' + esc(id) + '">×</i>') + '</div>' : '';
        },
        outline() {
            const o = st.outline, nKept = st.picks.numbers.filter(i => inUse({ id: i.split(':')[0] })).length;
            // a part every synthesis has, under the heading the document gives it; the appendix's holds its plots, to drag into a section and out again
            const fixed = (h, p, rows) => '<div class="sy-sec fixed"><div class="b"><div class="h">' + esc(h) + '</div><div class="p">' + esc(p) + '</div>' +
                (rows === undefined ? '' : '<div class="sy-rows" data-drop="app">' + (rows || '<span class="sy-hint">' + WORDS.appendixNone + '</span>') + '</div>') + '</div></div>';
            // A section's card (0394): its name and purpose, its chains in a line, and under them its plots as rows, in the
            // order the document will show them, each named as the document will name it - the figures are numbered
            // through the sections. No number stands on a card: a section's are those kept of its chains
            const named = (ids, name) => ids.filter(plotOf).map((id, k) => build.row(id, name(k))).join('');
            let figures = 0;
            const cards = o.sections.map((s, k) => '<div class="sy-sec" draggable="true" data-drag="sec" data-sec="' + k + '"><span class="grip">⋮⋮</span><div class="b">' +
                '<div class="h"><span class="n">' + (k + 1) + '</span><span class="name" contenteditable="true" data-edit="heading" data-sec="' + k + '">' + esc(s.heading) + '</span></div>' +
                '<div class="p" contenteditable="true" data-edit="purpose" data-sec="' + k + '">' + esc(s.purpose) + '</div>' +
                '<div class="items" data-drop="' + k + '">' + s.chains.map(build.chain).join('') + (s.chains.length ? '' : '<span class="sy-hint">' + WORDS.dropHere + '</span>') + '</div>' +
                (s.plots.some(plotOf) ? '<div class="sy-rows" data-drop="' + k + '">' + named(s.plots, () => WORDS.figureNo(figures += 1)) + '</div>' : '') +
                '</div><span class="x" data-act="drop-sec" data-sec="' + k + '">×</span></div>').join('');
            const loose = unplaced();
            const tray = loose.length ? '<div class="sy-tray"><div class="sy-lbl">' + WORDS.notPlaced + '</div><div class="items" data-drop="-1">' + loose.map(build.chain).join('') + '</div></div>' : '';
            // the plots left out stand in a tray under the appendix (0399), each named by its chain: dragged into a section or the appendix, one is back in the synthesis
            const gone = plotsIn(true).filter(plotOf);
            const left = gone.length ? '<div class="sy-left"><div class="sy-lbl">' + WORDS.leftOut + '</div><div class="sy-rows">' +
                gone.map(id => build.row(id, WORDS.chain(st.chains.find(c => c.id === id.split(':')[0]).n), true)).join('') + '</div></div>' : '';
            // in the document's order (parts()): the appendix is the table of the numbers kept - where any is kept: the document has no table of none - and then the plots
            const body = '<div class="sy-outline"><input class="ui-input sy-title" data-edit="title" value="' + esc(o.title) + '">' + fixed(WORDS.openingHead, WORDS.opening) + cards +
                '<button class="ui-btn ghost sm sy-add" data-act="add-sec">' + WORDS.addSection + '</button>' + tray + fixed(WORDS.limitsHead, WORDS.limits) +
                (nKept ? fixed(WORDS.keyNumbers, WORDS.table(nKept)) : '') + fixed(WORDS.appendix, WORDS.appendixPart, named(appendixPlots(), k => WORDS.appendixNo(k + 1))) + left + '</div>';
            const when = st.record && st.record.document ? day(st.record.document.when) : '';
            const ask = st.confirm ? '<div class="sy-confirm">' + esc(WORDS.replace(when, !!st.record.document.edited, (st.record.asked || []).length > 0)) + '<span><button class="ui-btn primary sm" data-act="replace">' + WORDS.replaceYes + '</button>' +
                '<button class="ui-btn sm" data-act="keep">' + WORDS.replaceNo + '</button></span></div>' : '';
            // the person's instructions for the document (0386), over Write: a field of the kit, held while a step is made
            const box = '<div class="ui-field sy-instructions"><label for="sy-instructions">' + WORDS.instructions.name + ' <span class="ui-muted">' + WORDS.instructions.optional + '</span></label>' +
                '<textarea id="sy-instructions" maxlength="' + INSTRUCTIONS + '" placeholder="' + esc(WORDS.instructions.hint) + '"' + (st.busy ? ' disabled' : '') + '>' + esc(st.instructions) + '</textarea></div>';
            const side = '<div class="sy-side"><div class="ui-side-label">' + WORDS.unwritten + '</div><div class="help">' + WORDS.outlineHelp + '</div>' + build.working() + ask + box +
                '<button class="ui-btn primary sy-wide" data-act="write"' + (st.busy || st.confirm ? ' disabled' : '') + '>' + WORDS.write + '</button><div class="help c">' + WORDS.minute + (hosted() ? WORDS.query : '') + '</div>' +
                '<button class="ui-btn sy-wide" data-act="outline-again"' + (st.busy ? ' disabled' : '') + '>' + WORDS.outlineAgain + '</button><button class="ui-btn sy-wide" data-act="back">' + WORDS.back + '</button></div>';
            return '<div class="sy-body outline">' + body + side + '</div>';
        },
        // the document's text: Markdown as the page's HTML, a chain's citation a chip, a number that is not among those kept marked
        text(md, flags, print) {
            let html = typeof markdownToHtml === 'function' ? markdownToHtml(md || '') : '<p>' + esc(md) + '</p>';
            html = html.split(/(<[^>]+>)/).map(seg => seg.startsWith('<') ? seg : seg.replace(/\[chains?\s+([^\]]+)\]/gi, (m, list) => (list.match(/\d+/g) || [])
                .map(n => build.cite(n, print)).join(' '))).join('');
            (print ? [] : flags || []).forEach(n => {
                const re = new RegExp('(^|[^\\d.,])(' + n.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + ')(?![\\d])');
                html = html.split(/(<[^>]+>)/).map(seg => seg.startsWith('<') ? seg : seg.replace(re, '$1<span class="sy-flag" title="' + esc(WORDS.flag) + '">$2</span>')).join('');
            });
            return html;
        },
        // A text of the document that can be changed by hand (0389), as markup: `open`, where it stands - what Edit finds
        // it by (partAt()) -, `rest`. While it is being changed it is hidden and its box follows it: its words stay in the
        // document, so a passage asked about there keeps its mark. In print: the markup alone
        own(open, rest, print, part, sec = null, block = null) {
            if (print) return open + rest;
            const e = st.edit, mine = !!e && e.part === part && e.sec === sec && e.block === block, box = mine ? build.editor(e) : '';
            return open + ' data-part="' + part + '"' + (sec == null ? '' : ' data-sec="' + sec + '"') + (block == null ? '' : ' data-block="' + block + '"') + (mine ? ' hidden' : '') + rest +
                (box && part === 'limitations' ? '<li class="sy-editing">' + box + '</li>' : box);
        },
        // a text of the document block by block (blocks()): on the page each in a box of its own, which Edit opens; in print as it is
        part(md, flags, print, part, sec = null) {
            return blocks(md).map((b, k) => { const html = build.text(b, flags, print); return print ? html : build.own('<div class="sy-block"', '>' + html + '</div>', false, part, sec, k); }).join('\n');
        },
        // The box a text is changed in (edit.js): the text as it was written - plain, a chain cited as [chain 2] -, Save
        // and Cancel under it; where the text cites a chain, the box says that the citation stays a link
        editor(e) {
            const cited = /\[chains?\s+(\d+)/i.exec(e.text);
            return boxes().html({ kind: e.part, text: e.text, max: TEXT[e.part], off: e.saving, save: savable(e), hint: cited ? WORDS.edit.cited(cited[1]) : '' });
        },
        // a figure of the document: in the text after its section - Figure 1 - or in the appendix - A1 -, the same size either way
        figure(id, doc, inText, print) {
            const p = doc.plots[id];
            return '<figure class="' + (print ? 'pdf-chart' : 'sy-fig') + '"><div class="pl" data-figure="' + esc(id) + '"' + (print ? '' : ' data-act="zoom"') + '></div><figcaption><b>' +
                (inText ? WORDS.figure(p.label) : p.label + '.') + '</b> ' +
                esc(p.caption || WORDS.noCaption(id.split(':')[1])) + ' ' + build.cite(p.n, print) + '</figcaption></figure>';
        },
        // The document's parts, in order: each with what the contents call it, where the contents find it, and its
        // markup. The opening, the sections, the limitations - the text -, then the appendix (0393): the table of the
        // numbers kept, and the plots that stand in no section. Until then the table stood right under the opening:
        // where many numbers were kept, they stood between the reader and the text. A document with no number kept
        // has no table, and one with no such plot no plots at its end
        parts(doc, print) {
            const flags = doc.flags || {};
            const section = (s, k) => build.own('<h2 id="sy-s' + k + '"', '>' + (k + 1) + '. ' + esc(s.heading) + '</h2>', print, 'heading', k) +
                build.part(s.text, flags[String(k)], print, 'section', k) + s.figures.map(f => build.figure(f, doc, true, print)).join('');
            const limits = '<h2 id="sy-limits">' + WORDS.limitsHead + '</h2><ul>' +
                doc.limitations.map((p, k) => build.own('<li', '>' + build.text(p, flags.closing, print).replace(/^<p>|<\/p>\s*$/g, '') + '</li>', print, 'limitations', null, k)).join('') + '</ul>';
            const table = () => '<h2 id="sy-numbers">' + WORDS.keyNumbers + '</h2><table class="ui-table sy-numbers"><tr><th>' + WORDS.numberCol + '</th><th>' + WORDS.what + '</th><th>' + WORDS.chainCol + '</th></tr>' +
                doc.numbers.map(i => { const x = doc.facts[i]; return '<tr><td>' + build.value(x) + '</td><td>' + esc(x.what) + '</td><td>' + build.cite(x.n, print) + '</td></tr>'; }).join('') + '</table>';
            const plots = () => '<h2 id="sy-appendix">' + WORDS.appendix + '</h2>' + doc.appendix.map(f => build.figure(f, doc, false, print)).join('');
            return [{ to: 'sy-top', name: WORDS.openingHead, html: build.part(doc.opening, flags.closing, print, 'opening') }]
                .concat(doc.sections.map((s, k) => ({ to: 'sy-s' + k, name: (k + 1) + '. ' + s.heading, html: section(s, k) })),
                        [{ to: 'sy-limits', name: WORDS.limitsHead, html: limits }],
                        doc.numbers.length ? [{ to: 'sy-numbers', name: WORDS.keyNumbers, html: table() }] : [],
                        doc.appendix.length ? [{ to: 'sy-appendix', name: WORDS.appendix, html: plots() }] : []);
        },
        // the document under its title: on the page, and - `print` - as the PDF prints it
        article(doc, print) { return build.parts(doc, print).map(p => p.html).join(''); },
        // what the document says of itself under its title: how many chains, which kind, when it was written - and when it was edited, where it was
        by(doc) { return WORDS.by(doc.kept.key.length, doc.kept.supporting.length, doc.chains, day(doc.when), doc.edited ? day(doc.edited) : ''); },
        doc() {
            const doc = st.record.document, more = Math.max(0, listing().length - doc.chains), parts = build.parts(doc, false);
            // the contents: the document's parts by name, in the document's order - they are the same list
            const toc = '<div class="sy-toc"><div class="ui-side-label">' + WORDS.contents + '</div>' + parts.map(p => '<a data-act="toc" data-to="' + p.to + '">' + esc(p.name) + '</a>').join('') + '</div>';
            // Save, after Change and PDF (0382): a bookmark that reads Save - the thread, with its synthesis -, Saving… while it is stored, and Saved, which is no button, once it is
            const keep = kept(doc) ? '<span class="ui-btn sm sy-keep saved" title="' + esc(WORDS.keep.kept) + '">' + BOOKMARK + WORDS.keep.saved + '</span>'
                : '<button class="ui-btn sm sy-keep" data-act="save" title="' + esc(WORDS.keep.tip) + '"' + (st.saving ? ' disabled' : '') + '>' + BOOKMARK + (st.saving ? WORDS.keep.saving : WORDS.keep.save) + '</button>';
            const bar = '<div class="sy-docbar">' + (more ? '<span class="new"><i></i>' + esc(WORDS.since(more)) + '</span>' : '') + '<span class="sp"></span>' +
                '<button class="ui-btn sm" data-act="change"' + (st.busy ? ' disabled' : '') + '>' + WORDS.change + '</button><button class="ui-btn sm" data-act="pdf">' + WORDS.pdf + '</button>' + keep + '</div>';
            return '<div class="sy-body doc">' + toc + '<div class="sy-docwrap" id="sy-top">' + bar + '<article class="sy-doc">' + build.own('<h1', '>' + esc(doc.title) + '</h1>', false, 'title') + '<p class="sy-by">' +
                esc(build.by(doc)) + '</p>' + parts.map(p => p.html).join('') + '</article></div></div>';
        }
    };
    function plotOf(id) { const c = st.chains.find(x => x.id === id.split(':')[0]); return c ? c.plots.find(x => x.id === id) : null; }
    // the chains that go in and stand in no section of the outline: the person can drag them into one
    function unplaced() {
        const placed = new Set(st.outline.sections.flatMap(s => s.chains));
        return st.chains.filter(inUse).map(c => c.id).filter(id => !placed.has(id));
    }
    // The plots of the chains that go in: those kept, or - `left` - those left out
    function plotsIn(left) { return st.chains.filter(inUse).flatMap(c => c.plots.map(p => p.id)).filter(p => ((st.picks.plots[p] || 'out') === 'out') === left); }
    // The plots the appendix will hold: those kept that stand in no section - first the ones the person put in an order
    // (the outline's `appendix`, 0394), then the rest in the order of their chains (synthesis.py, write)
    function appendixPlots() {
        const inSec = new Set(st.outline.sections.flatMap(s => s.plots));
        const all = plotsIn(false).filter(p => !inSec.has(p));
        const ordered = (st.outline.appendix || []).filter(p => all.includes(p));
        return ordered.concat(all.filter(p => !ordered.includes(p)));
    }
    // The marks an outline is made from: the chains, the lines taken out, the plots. A number ticked or unticked
    // leaves the outline as the person left it (0394; analyst/synthesis.py, fingerprint)
    function planned() { return JSON.stringify([st.picks.chains, st.picks.off, st.picks.plots]); }

    // ------------------------------------------------------------ the dialog
    function ensureModal() {
        if (modal) return modal;
        modal = document.createElement('div'); modal.id = 'synthesisModal'; modal.className = 'ui-modal-plain'; modal.style.display = 'none';
        document.body.appendChild(modal);
        modal.addEventListener('click', onClick);
        modal.addEventListener('change', onChange);
        modal.addEventListener('focusout', onEdit);
        // what is typed is taken as it is typed - the instructions, a question about the document, a text being changed -:
        // the dialog drawn again shows it as it stands. A text's box grows with it, and Save is there while it can be saved
        modal.addEventListener('input', e => {
            const box = e.target, form = box.closest ? box.closest('.xp-ask, .xp-edit') : null;
            if (box.id === 'sy-instructions') st.instructions = box.value;
            else if (st.line && form && form.classList.contains('xp-ask')) st.line.question = box.value;
            else if (st.edit && form && form.classList.contains('xp-edit')) { st.edit.text = box.value; boxes().fit(box); form.querySelector('button[type="submit"]').disabled = !savable(st.edit); }
        });
        modal.addEventListener('submit', e => { e.preventDefault(); if (e.target.closest && e.target.closest('.xp-edit')) amend(); else send(); });
        // A press in the dialog, from where it began until it is over - wherever the pointer is let go; a text dragged
        // ends without a mouse-up. The click that ends it comes before it is over, so the click knows where it began
        modal.addEventListener('mousedown', e => { press = e.target; });
        const over = () => { const on = press; if (on) setTimeout(() => { if (press === on) press = null; pressed(on); }, 0); };
        document.addEventListener('mouseup', over);
        document.addEventListener('dragend', over);
        // The line of a question left with nothing typed goes: at once where the keyboard leaves it. The dialog is not
        // drawn again under a press - the text pressed on would be taken from under the pointer and nothing could be
        // selected, a button pressed would be lost (0391) -, so where a press leaves the line it goes when the press is
        // over (pressed())
        modal.addEventListener('focusout', e => { if (!press && e.target.closest && e.target.closest('.xp-ask')) unasked(); });
        // Enter ends a name of the outline, and saves a title or a heading of the document: each is one line
        modal.addEventListener('keydown', e => {
            if (e.key !== 'Enter' || !e.target.getAttribute) return;
            if (e.target.getAttribute('data-edit')) { e.preventDefault(); e.target.blur(); }
            else if (e.target.closest('.xp-edit.title, .xp-edit.heading')) { e.preventDefault(); amend(); }
        });
        modal.addEventListener('dragstart', onDrag);
        modal.addEventListener('dragover', e => { if (e.target.closest && e.target.closest('[data-drop], .sy-sec')) e.preventDefault(); aim(e); });
        modal.addEventListener('drop', onDrop);
        modal.addEventListener('dragend', () => { dragged = null; aim(null); modal.querySelectorAll('.sy-pt.lifted').forEach(el => el.classList.remove('lifted')); });
        // Escape shuts the dialog, but not while a plot is open full size over it: that view shuts first (content-rendering.js),
        // so the dialog hears the key before it does. A question being typed, or a text being changed, goes first, and the
        // dialog stays
        document.addEventListener('keydown', e => {
            if (e.key !== 'Escape' || !st.open || fullSize()) return;
            e.stopPropagation();
            if (st.line) { st.line = null; draw(); } else if (st.edit) unedit(); else close();
        }, true);
        return modal;
    }
    // The dialog drawn, whole. What stood in it stays where it stood: a plot's picture on screen is kept - made anew
    // it comes a moment later, and the text under it jumps meanwhile (0391) -, and each list is scrolled to where it
    // was once everything that has a height is in its place: the pictures, the notes, the box of a text
    function draw() {
        const m = ensureModal();
        if (!st.open) return;
        const sub = WORDS.sub(items().filter(ended).length);
        const body = st.step === 'doc' ? build.doc() : (st.step === 'outline' ? build.outline() : build.pick());
        const scrolled = Array.from(m.querySelectorAll('.sy-list, .sy-outline, .sy-docwrap, .sy-side')).map(el => [el.className, el.scrollTop]);
        const active = document.activeElement || document.body, cursor = FIELD.test(active.tagName) && m.contains(active) && active.closest('.xp-ask, .xp-edit') ? [active.selectionStart, active.selectionEnd] : null;
        const shown = frames(m).map(el => ({ plot: plotIn(el), picture: el.querySelector('img') }));
        m.innerHTML = '<div class="sy-dlg" data-step="' + st.step + '">' + build.head(sub) + body + '</div>';
        drawPlots(m, shown);
        dress();
        // the field typed in - a question's line, a text's box - is made anew with the dialog: it stays the one typed in, the cursor where it was
        const field = m.querySelector('.xp-ask input, .xp-edit textarea');
        if (field && field.closest('.xp-edit')) boxes().fit(field);
        scrolled.forEach(([cls, top]) => { const el = m.querySelector('.' + cls.split(' ')[0]); if (el && top) el.scrollTop = top; });
        if (field && cursor) { field.focus(); field.setSelectionRange(cursor[0], cursor[1]); }
    }
    const FIELD = /^(INPUT|TEXTAREA)$/;
    // The end of a press that began in the dialog, on `on`, once the browser has settled what it selected: the line of
    // a question with nothing typed goes where the press was a click on the document that selected nothing. A press
    // on what acts on one - a button, a link, a field, a plot, the line itself - is that thing's: what it does is not
    // drawn over. And what a press selected stays selected: the line then goes with what is done next - Ask or Edit
    // on the selection, a click, Escape
    const ACTS = '[data-act], a, button, input, textarea, select, summary, label, .xp-ask';
    function pressed(on) { if (!on.closest(ACTS) && !String(window.getSelection()).trim()) unasked(); }
    function unasked() { if (st.line && !st.line.question.trim()) { st.line = null; draw(); } }
    // The plots - of the chains in Pick and in the outline, as the page holds them; of the document, as kept -, each a
    // picture of the plot drawn at the size it was made for, shrunk where it stands: its words shrink with it, so nothing
    // overlaps. A click opens the plot itself, full size (zoom())
    function figureOf(el) {
        if (el.hasAttribute('data-figure')) return st.figures[el.getAttribute('data-figure')];
        const id = el.getAttribute('data-plot');
        return plotsOf(entryOf(id.split(':')[0]))[Number(id.split(':')[1]) - 1];
    }
    // the boxes of the plots in the dialog, in order; and which plot a box is of: a chain's, or the same one as the document keeps it
    const frames = m => Array.from(m.querySelectorAll('[data-plot], [data-figure]'));
    const plotIn = el => el.getAttribute('data-figure') || el.getAttribute('data-plot');
    // `shown`: the plots that stood in the dialog before it was drawn again, in order, each with its picture: a box
    // that stands where a box of the same plot stood takes that picture as it is
    function drawPlots(m, shown) {
        frames(m).forEach((el, k) => {
            const was = shown[k];
            if (was && was.picture && was.plot === plotIn(el)) { el.appendChild(was.picture); return; }
            const fig = figureOf(el), none = '<div class="sy-nofig">' + WORDS.noFigure + '</div>';
            if (!fig) { el.innerHTML = none; return; }
            if (fig.json && typeof Plotly === 'undefined') return;                   // nothing to draw with: the box stays empty
            picture(fig, false).then(p => { el.innerHTML = p ? '<img src="' + esc(p.src) + '" alt=""' + (p.width ? ' width="' + p.width + '"' : '') + '>' : none; });
        });
    }
    // A plot as a picture: a Plotly figure drawn at its own width and height - the Plots tab's where it gives none - at
    // twice the pixels, on the print layout where it is printed (pdf-export.js); a picture as it is. Drawn once a plot
    const DRAWN = { width: 1100, height: 450 }, drawn = new WeakMap();
    function picture(fig, print) {
        if (fig.png) return Promise.resolve({ src: fig.png, width: 0 });
        if (!print && drawn.has(fig)) return drawn.get(fig);
        let out;
        try {
            const f = JSON.parse(fig.json), lay = f.layout || {}, width = Number(lay.width) || DRAWN.width, height = Number(lay.height) || DRAWN.height;
            out = Plotly.toImage({ data: f.data || [], layout: Object.assign({}, print ? printLayout(lay) : lay, { width, height }) }, { format: 'png', width, height, scale: 2 })
                .then(src => (src ? { src, width } : null), () => null);
        } catch (e) { out = Promise.resolve(null); }
        if (!print) drawn.set(fig, out);
        return out;
    }
    // a plot full size, in the page's own view of one (content-rendering.js): a figure live, to pan and zoom, or the picture
    function zoom(el) {
        const fig = figureOf(el), id = el.getAttribute('data-plot') || el.getAttribute('data-figure');
        if (!fig || typeof showPlotFullscreen !== 'function') return;
        const doc = st.record && st.record.document, n = el.hasAttribute('data-figure') ? (doc.plots[id] || {}).n : (st.chains.find(c => c.id === id.split(':')[0]) || {}).n;
        let shown;
        try { shown = fig.json ? JSON.parse(fig.json) : { png: fig.png }; } catch (e) { return; }
        showPlotFullscreen(WORDS.plotOf(n, id.split(':')[1]), shown);
    }
    function fullSize() { const f = document.getElementById('plotFullscreenModal'); return !!(f && f.classList.contains('visible')); }
    function show() {
        const m = ensureModal();
        opener = document.activeElement && document.activeElement !== document.body ? document.activeElement : null;
        st.open = true; m.style.display = 'flex';
        draw();
        const x = m.querySelector('.sy-head .x');
        if (x && typeof x.focus === 'function') x.focus();
    }
    // shut, the dialog holds nothing: the marks and the notes of a document asked about are not left in the page (0387)
    function close() {
        st.open = false; st.confirm = false;
        if (modal) { modal.style.display = 'none'; modal.innerHTML = ''; }
        if (opener && typeof opener.focus === 'function') { try { opener.focus(); } catch (e) { /* gone */ } }
        opener = null;
    }

    // ------------------------------------------------------------ the server
    function thread() { return typeof currentData !== 'undefined' && currentData && currentData.thread_id != null ? String(currentData.thread_id) : null; }
    // a step that makes model calls: one at a time, never beside an analysis or another call beside the analyses - they share the instance's stream
    const waiting = () => (st.busy === 'ask' ? WORDS.ask.wait : WORDS.wait);
    function blocked() {
        if (st.busy) { say(waiting()); return true; }
        if (running()) { say(WORDS.busy); return true; }
        return ['NextQuestionsUI', 'ExplainUI', 'SimplifyUI'].some(k => window[k] && window[k].holds());
    }
    // A step asked of the server. While it is made the dialog holds its other steps, and the page every analysis
    // (holds()): so the hold is given back where the step does not start - held on, it would keep the page from
    // every analysis until it was loaded again (0385). `live(text)`: what the model writes, as it comes - an answer is
    // shown while it is written. A refusal of the account's says why in its message
    function call(url, body, busy, take, live) {
        let out = {}, sent;
        st.busy = busy; st.error = ''; st.progress = null;
        try { draw(); sent = post(url, body); } catch (e) { st.busy = ''; throw e; }
        return sent.then(r => window.ArchitectUI.readStream(r, d => {
            if (d.type === 'synthesis_progress') { st.progress = { done: Number(d.done) || 0, of: Number(d.of) || 1 }; draw(); }
            else if (d.synthesis) out = d.synthesis;
            else if (d.message || d.error || d.routine_error) out = { error: d.message || d.error || d.routine_error };
            else if (live && typeof d.text === 'string') live(d.text);
        })).catch(() => { out = { error: WORDS.none + ': ' + WORDS.unreachable + '.' }; }).then(() => {
            st.busy = ''; st.progress = null;
            if (out.error || (!out.chains && !out.outline && !out.document && !out.asked)) st.error = out.error || WORDS.none + '.';
            else take(out);
            draw();
            return !out.error;
        });
    }
    function remember(record) { records[st.thread] = { record }; redraw(); }
    // the drawer drawn again where it shows the Workflow map - the one map with the thread's box; on another map
    // nothing is drawn, and a box under the pointer stays lit (maps.js, follow)
    function redraw() { if (window.MapsUI) window.MapsUI.follow('workflow'); }
    // the thread's record as the server keeps it, asked once a thread; the map is drawn again when it comes
    function ask(tid) {
        if (records[tid]) return;
        records[tid] = { asking: true };
        window.authService.fetch('/synthesis/' + encodeURIComponent(tid)).then(r => r.json()).then(d => {
            records[tid] = { record: (d && d.synthesis) || {} };
            redraw();
        }).catch(() => { delete records[tid]; });
    }
    // Create Synthesis, Open: the dialog on the thread on screen - the document where one is written, else Pick
    function open() {
        const tid = thread();
        if (!tid || blocked()) return;
        st.thread = tid; st.record = (records[tid] && records[tid].record) || {}; st.figures = {}; st.error = ''; st.confirm = false; st.outline = null;
        // the chains and the marks are this opening's, from the first: none of a thread opened before, and none missing
        // (0385: Change on a document this page had not written drew Pick from marks no opening had set)
        st.chains = []; st.picks = { chains: {}, numbers: [], plots: {}, off: [] }; st.why = {};
        st.instructions = '';                                        // the person's instructions come with the marks, as the synthesis keeps them (pick)
        st.note = ''; st.line = null; st.asking = null;              // no note open, no question being typed
        st.edit = null;                                              // and no text being changed
        Object.keys(held).forEach(k => delete held[k]);
        if (st.record.document) { st.step = 'doc'; show(); figuresOf(tid); return; }
        st.step = 'pick';
        show();
        pick(false);
    }
    function figuresOf(tid) {
        window.authService.fetch('/synthesis/' + encodeURIComponent(tid) + '/figures').then(r => r.json()).then(d => {
            st.figures = (d && d.figures) || {};
            if (st.open && st.step === 'doc') draw();
        }).catch(() => {});
    }
    function pick(again) {
        if (again && blocked()) return;
        call('/synthesis/pick', { thread_id: st.thread, chains: listing(), again: !!again }, 'pick', out => {
            st.chains = out.chains; st.picks = out.picks; st.why = out.why || {};
            if (!again) st.instructions = String(out.instructions || '');      // as the synthesis keeps them, where the dialog opens; marks suggested again leave the box as it stands
            if (!st.record.picks) st.record = Object.assign({}, st.record, { picks: out.picks });
        });
    }
    function toOutline(again) {
        if (!again && st.outline && st.outlineFor === planned()) { st.step = 'outline'; draw(); return; }      // the marks it is made from are as they were: the outline as the person left it
        if (blocked()) return;
        const asked = planned();
        call('/synthesis/outline', { thread_id: st.thread, chains: listing(), picks: st.picks, again: !!again, instructions: st.instructions }, 'outline', out => { st.outline = out.outline; st.outlineFor = asked; st.step = 'outline'; });
    }
    function write() {
        if (blocked()) return;
        const figures = {}, doc = st.outline;
        doc.sections.forEach(s => s.plots.forEach(p => { figures[p] = null; }));
        Object.keys(st.picks.plots).forEach(p => { if (st.picks.plots[p] !== 'out') figures[p] = null; });
        Object.keys(figures).forEach(p => { const f = plotsOf(entryOf(p.split(':')[0]))[Number(p.split(':')[1]) - 1]; if (f) figures[p] = f; else delete figures[p]; });
        call('/synthesis/write', { thread_id: st.thread, chains: listing(), picks: st.picks, outline: st.outline, figures, instructions: st.instructions }, 'write', out => {
            st.record = out; st.figures = figures; st.step = 'doc';
            remember(out);
            if (threadSaved(st.thread)) save(true);      // a thread in Saved workflows is kept whole with it: no chain the document cites is left out of it. Any other is the person's to save
        });
    }
    // The thread saved whole, its synthesis with it (0382: until then writing one saved its thread unasked, and said
    // nothing of it): Save in the document's bar - and, without a word, a writing in a thread that is saved already.
    // The bar, the map's box and the top bar's pill say Saved once the page's chains carry their marks
    function save(quiet) {
        if (typeof saveToFavourites !== 'function') return;
        st.saving = true; draw();
        Promise.resolve(saveToFavourites('all', !!quiet)).catch(() => false).then(() => { st.saving = false; draw(); redraw(); });
    }

    // ------------------------------------------------------------ what was asked about the document (0387)
    // A passage of the document is asked about as a passage of an analysis is, with that module's tools (explain.js,
    // ExplainUI.text). Ask on a selection opens a line under the passage's paragraph, where the question is typed and
    // its answer will stand; the passage stays marked, and what was asked about it is a note under it - one note open
    // at a time, a click on a marked passage opens its note or shuts it. A question about words selected in a note,
    // or in a marked passage, joins that note. Every drawing of the dialog draws the document afresh, so the marks,
    // the open note and the line are put into it after each (dress()). The exchanges are the synthesis's: the server
    // keeps them, and the record brings them back. The PDF is drawn of its own, and has none of this
    const ASK = { tab: 'synthesis', view: '' };      // where a passage of the document stands, as an exchange says it (analyst/explain.py, SYNTHESIS)
    const tools = () => window.ExplainUI.text;
    const boxes = () => window.EditUI.box;           // the box a text is changed in: its markup, its height, its cursor (edit.js)
    const article = () => (modal && st.open && st.step === 'doc' ? modal.querySelector('.sy-doc') : null);
    // What was asked, as notes: exchanges at one passage are one note, in the order the passages were first asked
    // about, the exchange being written among them; the passage a question is being typed for is a note too, with
    // nothing asked yet
    function notes() {
        const out = [], at = x => { let n = out.find(o => o.key === tools().key(x)); if (!n) out.push(n = { key: tools().key(x), passage: x.passage, at: x.at, asked: [] }); return n; };
        ((st.record && st.record.asked) || []).concat(st.asking ? [st.asking] : []).forEach(x => at(x).asked.push(x));
        if (st.line) at(st.line);
        return out;
    }
    // The document dressed: every passage asked about marked where the text has it - at the document's foot where it
    // has it no more -; the open note under its passage; the line of the question being typed under its passage, or
    // under that passage's note
    function dress() {
        const text = article();
        if (!text) return;
        const T = tools(), all = notes(), marksOf = k => Array.from(text.querySelectorAll('.xp-mark[data-k="' + k + '"]'));
        all.forEach((n, k) => { const map = T.read(text), span = T.find(map, n); if (span) T.wrap(map, span, k); else if (n.asked.length) T.lose(text, n, k); });
        const open = all.findIndex(n => n.key === st.note), typed = st.line ? all.findIndex(n => n.key === T.key(st.line)) : -1;
        let note = null;
        if (open >= 0 && all[open].asked.length && marksOf(open).length) {
            note = document.createElement('div');
            note.className = 'xp-note'; note.dataset.k = open;
            T.put(note, marksOf(open).pop(), text);
            T.fill(note, all[open]);
        }
        if (typed >= 0 && marksOf(typed).length) {
            const line = document.createElement('form');
            line.className = 'xp-note xp-ask'; line.dataset.k = typed;
            line.innerHTML = ASK_ICON + '<input type="text" maxlength="' + QUESTION + '" placeholder="' + esc(WORDS.ask.hint) + '" aria-label="' + esc(WORDS.ask.hint) + '" value="' + esc(st.line.question) + '">' +
                '<button type="submit" title="' + WORDS.ask.send + '" aria-label="' + WORDS.ask.send + '">' + SEND_ICON + '</button>';
            if (note && typed === open) note.after(line); else T.put(line, marksOf(typed).pop(), text);
        }
    }
    // Where a selection in the document can be asked about: its passage - the document's text it holds, and which of
    // its occurrences there - and the words selected. A selection in a note, or one that touches a passage asked
    // about, is at that note's passage: the question is a follow-up. A passage marked for a question still being
    // typed is none asked about: a selection that touches it is its own (0391: the line of a question with nothing
    // typed stays while text is selected). Nothing while a step is being made or a text is being changed, or where
    // the selection lies outside the document
    function passageAt(range) {
        const text = article(), node = range.commonAncestorContainer, el = node.nodeType === 1 ? node : node.parentElement;
        if (!text || st.busy || st.edit || !text.contains(el)) return null;
        const T = tools(), all = notes(), asked = m => all[m.dataset.k] && all[m.dataset.k].asked.length;
        const note = el.closest('.xp-note'), mark = note || Array.from(text.querySelectorAll('.xp-mark')).find(m => asked(m) && range.intersectsNode(m));
        const quote = T.words(range, Array.from(text.querySelectorAll('.xp-note')));      // a selection that runs across a note holds none of its words
        if (mark) { const n = all[mark.dataset.k]; return n ? Object.assign({ passage: n.passage, at: n.at, quote }, ASK) : null; }
        const map = T.read(text), span = T.held(map, range);
        if (!span) return null;
        const passage = map.text.slice(span[0], span[1] + 1);
        return Object.assign({ passage, at: T.count(map.text, passage, span[0]), quote }, ASK);
    }
    // Ask on a selection (selection.js): the line under the passage's paragraph, the cursor in it. A passage asked about
    // before has its note open over the line
    function start(at) {
        if (!article() || st.busy || st.edit) return;
        st.line = Object.assign({ question: '' }, at);
        if (notes().find(n => n.key === tools().key(at)).asked.length) st.note = tools().key(at);
        draw();
        const box = modal.querySelector('.xp-ask input');
        if (box) box.focus();
    }
    // The question typed, asked: the line gives way to the passage's note, open on the question, and the answer is
    // shown in it as it is written; what the server then keeps is what the document is drawn with. Where no answer was
    // made the reason is said, and the question goes
    function send() {
        const where = st.line, question = String((where && where.question) || '').trim();
        if (!where || !question || blocked()) return;
        const mine = st.asking = Object.assign({}, where, { question, answer: '', live: true });
        st.line = null; st.note = tools().key(mine);
        call('/synthesis/ask', { thread_id: st.thread, chains: listing(), passage: mine.passage, at: mine.at, quote: mine.quote, question }, 'ask',
             out => { st.record.asked = out.asked; st.asking = null; },
             text => { const box = article() && article().querySelector('.xp-note .live .a'); mine.answer += text; if (box) box.textContent = mine.answer.trim(); })
            .then(() => { st.asking = null; if (st.error) { say(st.error); st.error = ''; } draw(); });
    }
    // a click on a marked passage: its note opens, or shuts - not where the press ended as a selection, which is the bar's
    function toggle(k) {
        const n = notes()[k];
        if (!n || !n.asked.length || String(window.getSelection()).trim()) return;
        st.note = st.note === n.key ? '' : n.key;
        draw();
    }

    // ------------------------------------------------------------ a text of the document changed by hand (0389)
    // Edit on a selection (selection.js) opens the text the selection stands in, where it stands: the title, a section's
    // heading, a block of the opening or of a section's text, a point of the limitations - not the numbers' table, a
    // figure, or what was asked. The box holds the text as it was written. Save sends the text whole - its other blocks
    // as they are - and the server keeps it (analyst/synthesis.py, edited()): what comes back is what the document is
    // drawn with. A block emptied goes; a blank line in one makes two; each line of a point's box is a point. One text
    // at a time, and no question meanwhile
    //
    // a text as its blocks: what stands between blank lines - a paragraph, a list -, each drawn of its own
    const blocks = md => String(md || '').split(/\n\s*\n/).map(b => b.replace(/^\n+|\s+$/g, '')).filter(Boolean);
    // the text a block is one of - the opening's, a section's -, and the text a place names, as the document has them
    const whole = (doc, w) => (w.part === 'opening' ? doc.opening : (doc.sections[w.sec] || {}).text);
    function sourceOf(doc, w) {
        if (w.part === 'title') return doc.title;
        if (w.part === 'heading') return (doc.sections[w.sec] || {}).heading;
        return w.part === 'limitations' ? doc.limitations[w.block] : blocks(whole(doc, w))[w.block];
    }
    // whether what the box holds can be saved: a title, a heading, and the one block or point a text has left are not left empty
    function savable(e) {
        const doc = st.record.document, n = e.part === 'limitations' ? doc.limitations.length : (e.part === 'opening' || e.part === 'section' ? blocks(whole(doc, e)).length : 1);
        return n > 1 || !!e.text.trim();
    }
    // The text a selection can be changed in by hand: of the texts it runs through, the one that holds most of it
    // (explain.js most(); until 0391 the one it began in - the heading, where a paragraph was selected from its end
    // to the line above), with the words it holds of that text. What it holds of a note, of the numbers' table or of
    // a figure's caption counts for no text. Nothing while a step is being made, or while a text is being changed
    // already
    function partAt(range) {
        const text = article();
        if (!text || st.busy || st.edit) return null;
        const T = tools(), map = T.read(text), at = T.most(map, range, node => node.parentElement.closest('[data-part]')), n = v => (v == null ? null : Number(v));
        return at ? { part: at.part.dataset.part, sec: n(at.part.dataset.sec), block: n(at.part.dataset.block), quote: map.text.slice(at.from, at.to + 1) } : null;
    }
    // Edit on a selection: the text's box in its place, the cursor in it - the words selected are selected in the box
    // where the text has them once, so that typing replaces them. A question being typed, and the open note, go
    function edit(at) {
        const was = article() && !st.busy && !st.edit ? sourceOf(st.record.document, at) : null;
        if (was == null) return;
        st.edit = { part: at.part, sec: at.sec, block: at.block, was, text: was };
        st.line = null; st.note = '';
        draw();
        boxes().aim(modal.querySelector('.xp-edit textarea'), at.quote);
    }
    // Save: the text whole as the box leaves it - and nothing sent where nothing was changed. What the server keeps is
    // what the document is drawn with; where it keeps nothing the reason is said, and the box stays as typed
    function amend() {
        const e = st.edit, doc = st.record.document, tid = st.thread;
        if (!e || e.saving || !savable(e)) return;
        if (e.text === e.was) { unedit(); return; }
        const put = (all, mine) => all.slice(0, e.block).concat(mine, all.slice(e.block + 1));
        const text = e.part === 'title' || e.part === 'heading' ? e.text
            : e.part === 'limitations' ? put(doc.limitations, e.text.split('\n').filter(l => l.trim())).join('\n') : put(blocks(whole(doc, e)), blocks(e.text)).join('\n\n');
        e.saving = true; draw();
        post('/synthesis/edit', { thread_id: tid, part: e.part, section: e.sec, text, as_of: doc.edited || doc.when }).then(r => r.json()).catch(() => null).then(d => {
            const record = d && d.synthesis && d.synthesis.document ? d.synthesis : null, mine = st.edit === e;
            e.saving = false;
            if (record) { records[tid] = { record }; if (st.thread === tid) st.record = record; if (mine) st.edit = null; redraw(); }
            else if (mine) say((d && d.error) || WORDS.none + ': ' + WORDS.unreachable + '.');
            draw();
        });
    }
    // Cancel, Escape: the text as it was
    function unedit() { st.edit = null; draw(); }

    // ------------------------------------------------------------ what the person does
    // A click on the page behind shuts the dialog - not one that ends a press begun in the dialog: text selected to
    // the dialog's edge is let go out there (0391)
    function onClick(e) {
        const t = e.target;
        if (t === modal) { if (!press || press === modal) close(); return; }
        const b = t.closest ? t.closest('[data-act]') : null, mark = !b && t.closest ? t.closest('.xp-mark') : null;
        if (mark) setTimeout(() => toggle(mark.dataset.k), 0);      // what is selected is known once the browser has settled it
        if (!b || b.hasAttribute('disabled')) return;
        const act = b.getAttribute('data-act'), id = b.getAttribute('data-id');
        if (act === 'close') close();
        else if (act === 'mark') { setMark(id, b.getAttribute('data-mark')); draw(); }
        else if (act === 'unfold') { st.opened[id] = !st.opened[id]; draw(); }
        else if (act === 'fold') { st.folded[id] = !st.folded[id]; draw(); }
        else if (act === 'next') toOutline(false);
        else if (act === 'suggest') pick(true);
        else if (act === 'back') { st.step = 'pick'; st.confirm = false; draw(); }
        else if (act === 'outline-again') toOutline(true);
        else if (act === 'write') { if (st.record.document) { st.confirm = true; draw(); } else write(); }
        else if (act === 'replace') { st.confirm = false; write(); }
        else if (act === 'keep') { st.confirm = false; draw(); }
        else if (act === 'change') {
            st.edit = null;                                          // a text being changed is left as it was
            if (!st.chains.length) { st.step = 'pick'; pick(false); } else { st.step = 'pick'; draw(); }
        }
        else if (act === 'unedit') unedit();
        else if (act === 'add-sec') { st.outline.sections.push({ heading: WORDS.newSection, purpose: '', chains: [], plots: [] }); draw(); }
        else if (act === 'drop-sec') { st.outline.sections.splice(Number(b.getAttribute('data-sec')), 1); draw(); }
        else if (act === 'drop-item') { leave(b.getAttribute('data-kind'), id, !!b.closest('.sy-sec[data-sec]')); draw(); }
        else if (act === 'cite') goTo(b.getAttribute('data-n'));
        else if (act === 'toc') { const to = modal.querySelector('#' + b.getAttribute('data-to')); if (to && to.scrollIntoView) to.scrollIntoView({ behavior: 'smooth', block: 'start' }); }
        else if (act === 'pdf') pdf();
        else if (act === 'save') save(false);
        else if (act === 'zoom') zoom(b);
    }
    function onChange(e) {
        const t = e.target, act = t.getAttribute && t.getAttribute('data-act'), id = t.getAttribute && t.getAttribute('data-id');
        if (act === 'num') {
            const at = st.picks.numbers.indexOf(id);
            if (t.checked && at < 0) st.picks.numbers.push(id); else if (!t.checked && at >= 0) st.picks.numbers.splice(at, 1);
            draw();
        } else if (act === 'line') {
            const line = lines(items().filter(ended)).find(l => l.ids[0] === id);
            if (!line) return;
            st.picks.off = t.checked ? st.picks.off.filter(x => !line.ids.includes(x)) : Array.from(new Set(st.picks.off.concat(line.ids)));
            draw();
        }
    }
    function onEdit(e) {
        const t = e.target, what = t.getAttribute && t.getAttribute('data-edit');
        if (!what || !st.outline) return;
        if (what === 'title') st.outline.title = String(t.value || '').trim() || st.outline.title;
        else st.outline.sections[Number(t.getAttribute('data-sec'))][what] = String(t.textContent || '').replace(/\s+/g, ' ').trim() || (what === 'heading' ? WORDS.newSection : '');
    }
    // an item out of every section of the outline: a chain then stands under Not in a section, a plot in the appendix -
    // at its end: it is none of those the person put in an order there -; either can be dragged back
    function take(kind, id) {
        const key = kind === 'ch' ? 'chains' : 'plots';
        st.outline.sections.forEach(s => { s[key] = s[key].filter(x => x !== id); });
        if (kind === 'pt') st.outline.appendix = (st.outline.appendix || []).filter(x => x !== id);
    }
    // × on an item: in a section, the item out of it - a plot to the appendix -; under Not in a section or in the appendix,
    // out of the synthesis: Leave out, as Pick then shows it - a chain's plots out of the sections with it
    function leave(kind, id, inSection) {
        take(kind, id);
        if (kind === 'pt') { place(id, inSection ? 'supporting' : 'out'); return; }
        if (inSection) return;
        setMark(id, 'out');
        st.outline.sections.forEach(s => { s.plots = s.plots.filter(x => x.split(':')[0] !== id); });
        st.outlineFor = planned();
    }
    // a plot's mark as the outline places it - key in a section, supporting in the appendix, out where it is left out -;
    // the outline is kept with the marks it now stands for, and not made again from them
    function place(id, m) { st.picks.plots[id] = m; st.outlineFor = planned(); }
    // A plot dragged over a row stands where it is let go (0394): before that row - or after it, where the pointer is
    // past the row's middle. While it is dragged the row says which, by a line on that side (aim()), and the row it
    // was taken from is dimmed
    let dragged = null, aimed = null;
    const past = (row, e) => { const box = row.getBoundingClientRect(); return e.clientY > box.top + box.height / 2; };
    function aim(e) {
        const row = e && dragged && dragged.kind === 'pt' && e.target.closest ? e.target.closest('.sy-pt') : null;
        const side = row && row.getAttribute('data-id') !== dragged.id ? (past(row, e) ? 'after' : 'before') : '';
        if (aimed && (aimed.row !== row || aimed.side !== side)) aimed.row.classList.remove(aimed.side);
        if (side) row.classList.add(side);
        aimed = side ? { row, side } : null;
    }
    function onDrag(e) {
        const el = e.target.closest ? e.target.closest('[data-drag]') : null;
        if (!el) return;
        dragged = { kind: el.getAttribute('data-drag'), id: el.getAttribute('data-id'), sec: el.getAttribute('data-sec') };
        if (e.dataTransfer) { e.dataTransfer.effectAllowed = 'move'; try { e.dataTransfer.setData('text/plain', dragged.id || dragged.sec); } catch (x) { /* some browsers */ } }
        if (dragged.kind === 'pt') setTimeout(() => { if (dragged && dragged.id === el.getAttribute('data-id')) el.classList.add('lifted'); }, 0);      // once the browser has the row's picture to drag
        e.stopPropagation();
    }
    function onDrop(e) {
        if (!dragged || !st.outline) return;
        e.preventDefault();
        const d = dragged; dragged = null;
        aim(null);
        const card = e.target.closest ? e.target.closest('.sy-sec[data-sec]') : null;
        if (d.kind === 'sec') {
            if (!card) return;
            const from = Number(d.sec), to = Number(card.getAttribute('data-sec')), s = st.outline.sections.splice(from, 1)[0];
            st.outline.sections.splice(to, 0, s);
        } else {
            const into = e.target.closest ? e.target.closest('[data-drop]') : null, where = into ? into.getAttribute('data-drop') : (card ? card.getAttribute('data-sec') : null);
            if (where === null || (where === 'app' && d.kind !== 'pt')) return;          // the appendix holds plots alone
            const at = Number(where), on = d.kind === 'pt' && e.target.closest ? e.target.closest('.sy-pt') : null;
            if (on && on.getAttribute('data-id') === d.id) { draw(); return; }           // let go on itself: it stays where it stands
            const after = on ? past(on, e) : false, beside = on ? on.getAttribute('data-id') : null;
            take(d.kind, d.id);
            if (d.kind === 'ch') { if (at >= 0) st.outline.sections[at].chains.push(d.id); }
            else {
                // in a section a plot stands in the text, key; out of them in the appendix, supporting - there in the order the person gives (the outline's `appendix`)
                const list = at >= 0 ? st.outline.sections[at].plots : appendixPlots().filter(p => p !== d.id), k = beside ? list.indexOf(beside) : -1;
                list.splice(k < 0 ? list.length : k + (after ? 1 : 0), 0, d.id);
                if (!(at >= 0)) st.outline.appendix = list;
                place(d.id, at >= 0 ? 'key' : 'supporting');
            }
        }
        draw();
    }
    // a chain cited in the document: on screen - from the library, the workflow opened at it
    function goTo(n) {
        const doc = st.record && st.record.document, rid = doc && doc.cites[String(n)];
        if (!rid) return;
        if (!entryOf(rid)) { say(WORDS.gone); return; }
        close();
        if (window.MapsUI) window.MapsUI.shut();
        if (typeof navigateToChainId === 'function') navigateToChainId(rid);
    }

    // ------------------------------------------------------------ from the library, and as a PDF
    // A saved thread's synthesis, from its card in Saved workflows: the workflow is brought on screen - at the card's
    // chain, the library shut - and the dialog opens on it as it does from the map: one look, with every control
    // (0385). Until then the document was shown to read, the thread not loaded - no steps, no Change, no Save, and Open
    // the workflow in their place, which the card itself does
    function fromCard(tid, chain) {
        if (blocked()) return;
        window.authService.fetch('/synthesis/' + encodeURIComponent(tid)).then(r => r.json()).then(d => {
            const record = (d && d.synthesis) || {};
            if (!record.document) { say(WORDS.none + '.'); return null; }
            if (window.WorkflowModal && typeof window.WorkflowModal.close === 'function') window.WorkflowModal.close();
            return Promise.resolve(loadThreadContent(tid, chain)).then(() => {
                if (thread() !== String(tid)) return;                 // the workflow did not come: the page has said so
                records[String(tid)] = { record };
                open();
            });
        }, () => say(WORDS.none + ': ' + WORDS.unreachable + '.'));
    }
    async function pdf() {
        const doc = st.record && st.record.document;
        if (!doc || typeof printNode !== 'function') return;
        const box = document.createElement('div');
        box.id = 'pdf-print-container';
        box.innerHTML = '<div class="pdf-header">' + renderPdfHead({ kicker: WORDS.pdfKicker, title: doc.title,
            rows: [[WORDS.pdfChains, build.by(doc)], [WORDS.pdfPrepared, new Date().toLocaleDateString(undefined, { year: 'numeric', month: 'long', day: 'numeric' }) + ' with BambooAI']] }) +
            '</div><div class="markdown-content">' + build.article(doc, true) + '</div><div class="pdf-footer">Generated by BambooAI</div>';
        for (const el of Array.from(box.querySelectorAll('[data-figure]'))) {
            const fig = st.figures[el.getAttribute('data-figure')], p = fig && (fig.png || typeof Plotly !== 'undefined') ? await picture(fig, true) : null;
            el.innerHTML = p ? '<img src="' + esc(p.src) + '" alt="">' : '';
        }
        dressForPrint(box);
        await printNode(box, doc.title, null);
    }

    // ------------------------------------------------------------ the map and the library
    // The thread's synthesis on the Workflow map (workflowGraph.js): nothing until two chains have ended; then, while none
    // is written, the bar at the top of the map that starts one; written, its box - the chains it is written from to
    // light up, and what the panel says of it. Asked of the server once a thread; the map is drawn again when it comes
    function head(list) {
        const tid = thread();
        if (!tid) return null;
        ask(tid);
        if (records[tid].asking) return null;
        const record = records[tid].record, doc = record.document;
        if (!doc && list.filter(ended).length < 2) return null;
        if (!doc) return { written: false, icon: ICON, said: WORDS.bar.said, go: WORDS.bar.go, open };
        const first = e => String(window.BranchUI ? window.BranchUI.first(e).chain_id : e.chain_id);       // a box stands for an analysis, a run for one of its chains
        const index = id => { const e = entryOf(id); return e ? list.findIndex(it => first(it) === first(e)) : -1; };
        const at = ids => ids.map(index).filter(i => i >= 0), named = ids => { const ns = at(ids).map(i => i + 1).sort((a, b) => a - b); return ns.length > 1 ? 'chains ' + ns.slice(0, -1).join(', ') + ' and ' + ns[ns.length - 1] : (ns.length ? 'chain ' + ns[0] : '—'); };
        const lead = String(doc.opening || '').replace(/\s*\[chains?\s+[^\]]+\]/gi, '').replace(/\s+/g, ' ').split(/(?<=[.!?])\s/).slice(0, 2).join(' ');
        const inText = doc.sections.reduce((n, s) => n + s.figures.length, 0), n = doc.kept.key.length + doc.kept.supporting.length;
        const on = new Date(doc.when * 1000).toLocaleDateString(undefined, { day: 'numeric', month: 'short' }), R = (k, v) => window.WorkflowGraph.row(WORDS.box.rows[k], v);
        return { written: true, icon: ICON, sub: WORDS.box.written(n, on), open, mark: BOOKMARK, saved: kept(doc),      // its bookmark: empty until the thread is saved with it
                 lit: { key: at(doc.kept.key), sup: at(doc.kept.supporting) },
                 panel: { title: WORDS.title, go: WORDS.box.open, tags: [[WORDS.count(n, 'chain'), 'kernel'], ['written ' + on, ''], [WORDS.keep.tags[kept(doc) ? 1 : 0], '']],
                          said: doc.title + '\n\n' + lead,
                          rows: R(0, named(doc.kept.key)) + R(1, named(doc.kept.supporting)) + R(2, WORDS.box.plots(inText, doc.appendix.length)) + R(3, String(doc.numbers.length)) +
                                R(4, new Date(doc.when * 1000).toLocaleString(undefined, { day: 'numeric', month: 'short', year: 'numeric', hour: '2-digit', minute: '2-digit' })) } };
    }
    // a saved thread's card, where the thread has a synthesis: its button beside Routine opens it, on its workflow
    function dressCard(card, entry) {
        if (!entry || !entry.synthesis || card.querySelector('.workflow-card-synthesis')) return;
        const after = card.querySelector('.workflow-card-footer .workflow-card-routine');
        const btn = document.createElement('button');
        btn.className = 'workflow-card-synthesis'; btn.title = entry.synthesis.title || '';
        btn.innerHTML = ICON + '<span class="t">' + WORDS.title + '</span>';
        btn.addEventListener('click', e => { e.stopPropagation(); fromCard(entry.thread_id, card.getAttribute('data-chain-id')); });
        if (after && after.nextSibling) after.parentNode.insertBefore(btn, after.nextSibling); else card.querySelector('.workflow-card-footer').appendChild(btn);
    }
    // an analysis may not start while a step of the synthesis is being made: they would share the instance's stream
    function holds() {
        if (!st.busy) return false;
        say(waiting());
        return true;
    }
    window.SynthesisUI = { head, open, holds, dressCard, build, lines, WORDS, state: st, records,
                           // the document as a place where text is selected and asked about (selection.js): its element while it is on screen, a selection's place, Ask on a place
                           asks: { root: article, place: passageAt, start },
                           // ... and changed by hand (0389): the text a selection stands in, Edit on it
                           edits: { part: partAt, start: edit } };
})();
