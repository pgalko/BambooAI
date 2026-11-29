// synthesis.js - the synthesis of a thread (analyst/synthesis.py; docs/SYNTHESIS_DESIGN.md).
//
// The chains of a thread put together into one document the person keeps, in three steps, and nothing computed or
// drawn again. Pick: every chain Key, Supporting or Left out - a model's suggestion, the first time, says why -, of
// each its numbers in or out and its plots marked; a line of the thread is taken out whole by its tick. Outline: the
// document's title and its sections, and what each uses, changed as the person likes before anything is written.
// Write: the document, a section at a time; then it is shown, and the thread is saved with it.
//
// The dialog is opened from the Workflow map: its Synthesis box (workflowGraph.js, head()) is dashed until a synthesis
// is written; with the pointer on it the chains it is written from light up. In Saved workflows, the card of a thread
// with a synthesis has a Synthesis button: the document opens to read, the thread not loaded (read()).
//
// window.SynthesisUI = { head, open, read, holds, dressCard, build, lines, WORDS, state, records } - the dialog is made on
// first use; the ways in - the map's box, the card's button - carry their own handlers

(function () {
    'use strict';

    const WORDS = {
        title: 'Synthesis', steps: ['Pick', 'Outline', 'Document'],
        sub: n => 'this thread · ' + n + (n === 1 ? ' chain' : ' chains'), saved: 'saved workflow',
        marks: { key: 'Key', supporting: 'Supporting', out: 'Leave out' },
        mainLine: 'Main line', fromStart: 'Also from the start', fromChain: n => 'From chain ' + n,
        span: ns => ns.length === 1 ? 'chain ' + ns[0] : (ns[ns.length - 1] - ns[0] === ns.length - 1 ? 'chains ' + ns[0] + '–' + ns[ns.length - 1] : ns.length + ' chains'),
        tally: (k, s, o) => [[k, 'key'], [s, 'supporting'], [o, 'left out']].filter(x => x[0]).map(x => x[0] + ' ' + x[1]).join(' · '),
        notIn: 'not included', chain: n => 'chain ' + n, numbers: 'Numbers', plots: 'Plots', suggested: 'Suggested: ',
        count: (n, w) => n + ' ' + w + (n === 1 ? '' : 's'), nothing: 'nothing recorded', noCaption: n => 'Plot ' + n,
        verdict: { reproduced: 'reproduced', differed: 'differed', failed: 'replay failed', stopped: 'stopped', asked: 'asked a question' },
        inIt: 'In the synthesis', tallies: ['key chains', 'supporting', 'left out', 'numbers', 'key plots', 'supporting plots'],
        next: 'Next: outline', again: 'Suggest again', pickHelp: 'Suggest marks every chain with one model call, and says why. Change any mark.',
        noFigure: 'This plot is not on the page.',
        opening: ['Opening', 'The answer, in a few sentences. Written last, from the sections.'],
        table: n => ['Key numbers', 'A table of the ' + n + ' numbers you kept, each with its chain.'],
        limits: ['Limitations and open questions', 'From the chains\' own limitations and next steps.'],
        appendixOf: n => ['Appendix', n ? 'The ' + n + ' supporting ' + (n === 1 ? 'plot' : 'plots') + '.' : 'Supporting plots, where there are any.'],
        addSection: '+ Section', newSection: 'New section', notPlaced: 'Not in a section', dropHere: 'Drag a chain here: a section without one is not written.',
        unwritten: 'Nothing is written yet', outlineHelp: 'Click a name to change it. Drag sections, or the chains, numbers and plots between them. × takes one out.',
        write: 'Write', minute: 'About a minute.', query: ' Counts as one query.', outlineAgain: 'Outline again', back: 'Back to pick',
        replace: when => 'This replaces the synthesis written on ' + when + '.', replaceYes: 'Replace', replaceNo: 'Keep it',
        working: { pick: 'Marking the chains…', outline: 'Making the outline…', write: (d, of) => 'Writing ' + (d < of - 1 ? 'section ' + (d + 1) + ' of ' + (of - 1) : 'the opening') + '…' },
        keyNumbers: 'Key numbers', what: 'What', chainCol: 'Chain', numberCol: 'Number', limitsHead: 'Limitations and open questions',
        appendix: 'Appendix: supporting plots', contents: 'Contents', openingToc: 'Opening',
        by: (k, s, n, when) => 'Synthesis of ' + (k + s) + ' of the thread\'s ' + n + ' chains: ' + k + ' key, ' + s + ' supporting · written ' + when,
        since: n => n + (n === 1 ? ' chain was' : ' chains were') + ' added since this was written.', change: 'Change', pdf: 'PDF',
        workflow: 'Open the workflow', flag: 'Not among the numbers you kept.', figure: k => 'Figure ' + k + '.',
        busy: 'An analysis is running. Wait for it to end, or stop it.', wait: 'The synthesis is being made. Wait for it.',
        none: 'Nothing came back', unreachable: 'the server could not be reached', gone: 'This chain is not in the thread on the page.',
        box: { written: (n, on) => WORDS.count(n, 'chain') + ' · ' + on, none: 'not written yet', open: 'Open', start: 'Start',
               said: 'One document from what this thread found. You choose the chains, plots and numbers that go in; nothing is computed or drawn again.',
               rows: ['Key', 'Supporting', 'Plots', 'Numbers', 'Written'], plots: (a, b) => a + ' in the text, ' + b + ' at the end' },
        pdfKicker: 'Synthesis', pdfChains: 'Chains', pdfPrepared: 'Prepared'
    };
    const ICON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/></svg>';
    const MARKS = ['key', 'supporting', 'out'];

    const st = { open: false, mode: 'work', thread: null, step: 'pick', chains: [], picks: null, why: {}, outline: null, record: null, figures: {},
                 opened: {}, folded: {}, busy: '', progress: null, confirm: false, reading: null };
    const records = {};            // of each thread the page has asked about: {record} as the server keeps it, or {asking: true}
    let modal = null, opener = null;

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
        seg(on, act, id, small) {
            return '<span class="ui-seg sy-seg' + (small ? ' sm' : '') + '">' + MARKS.map(m => '<span data-act="' + act + '" data-id="' + esc(id) + '" data-mark="' + m + '"' +
                (m === on ? ' class="on ' + m + '"' : '') + '>' + WORDS.marks[m] + '</span>').join('') + '</span>';
        },
        head(sub) {
            const steps = st.mode === 'read' ? '' : '<span class="sy-steps">' + WORDS.steps.map((w, i) => {
                const k = ['pick', 'outline', 'doc'][i], on = st.step === k, off = k === 'doc' && !(st.record && st.record.document);
                return '<span class="' + (on ? 'on' : (off ? 'off' : '')) + '"><i>' + (i + 1) + '</i>' + w + '</span>';
            }).join('') + '</span>';
            const out = st.mode === 'read' ? '<span class="sy-out"><button class="ui-btn sm" data-act="workflow">' + WORDS.workflow + '</button><button class="ui-btn sm" data-act="pdf">' + WORDS.pdf + '</button></span>' : '';
            return '<div class="sy-head"><div class="l"><span class="title">' + WORDS.title + '</span><span class="sub">' + esc(sub) + '</span></div>' + steps +
                '<span class="sp"></span>' + out + '<button class="x" data-act="close" aria-label="Close">×</button></div>';
        },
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
                const plots = c.plots.map((p, k) => '<div class="sy-plot' + ((st.picks.plots[p.id] || 'out') === 'out' ? ' off' : '') + '"><div class="th" data-plot="' + esc(p.id) + '"></div>' +
                    '<div class="cap">' + esc(p.caption || WORDS.noCaption(k + 1)) + '</div>' + build.seg(st.picks.plots[p.id] || 'out', 'plot', p.id, true) + '</div>').join('');
                body = '<div class="sy-open">' + (nums ? '<div class="sy-lbl">' + WORDS.numbers + '</div><div class="sy-nums">' + nums + '</div>' : '') +
                    (plots ? '<div class="sy-lbl">' + WORDS.plots + '</div><div class="sy-plots">' + plots + '</div>' : '') + '</div>';
            }
            return '<div class="sy-chain ' + m + (open ? ' open' : '') + '" data-chain="' + esc(c.id) + '"><div class="sy-row"><span class="tw" data-act="unfold" data-id="' + esc(c.id) + '">' + (open ? '▾' : '▸') + '</span>' +
                '<span class="no">' + WORDS.chain(c.n) + '</span><div class="txt" data-act="unfold" data-id="' + esc(c.id) + '"><div class="q">' + esc(c.question) + '</div>' +
                (c.found ? '<div class="c">' + esc(c.found) + '</div>' : '') + (st.why[c.id] ? '<div class="why">' + WORDS.suggested + esc(st.why[c.id]) + '</div>' : '') + '</div>' +
                '<div class="meta"><span>' + esc(meta) + '</span>' + (WORDS.verdict[verdict] ? '<span class="v ' + esc(verdict) + '">' + WORDS.verdict[verdict] + '</span>' : '') + '</div>' +
                build.seg(m, 'mark', c.id) + '</div>' + body + '</div>';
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
        chip(kind, id, label, extra) {
            return '<span class="sy-' + kind + (extra ? ' ' + extra : '') + '" draggable="true" data-drag="' + kind + '" data-id="' + esc(id) + '">' + label + '<i data-act="drop-item" data-kind="' + kind + '" data-id="' + esc(id) + '">×</i></span>';
        },
        item(kind, id) {
            if (kind === 'ch') { const c = st.chains.find(x => x.id === id); return c ? build.chip('ch', id, WORDS.chain(c.n), mark(id) === 'key' ? 'key' : 'sup') : ''; }
            if (kind === 'n') { const x = numberOf(id); return x ? build.chip('n', id, '<b>' + esc(x.value) + '</b> ' + esc(x.what)) : ''; }
            const p = plotOf(id);
            return p ? build.chip('pt', id, '<span class="pt-th" data-plot="' + esc(id) + '"></span>' + esc(p.caption || WORDS.noCaption(id.split(':')[1]))) : '';
        },
        outline() {
            const o = st.outline, nKept = st.picks.numbers.filter(i => inUse({ id: i.split(':')[0] })).length;
            const fixed = (h, p) => '<div class="sy-sec fixed"><div class="b"><div class="h">' + esc(h) + '</div><div class="p">' + esc(p) + '</div></div></div>';
            const cards = o.sections.map((s, k) => '<div class="sy-sec" draggable="true" data-drag="sec" data-sec="' + k + '"><span class="grip">⋮⋮</span><div class="b">' +
                '<div class="h"><span class="n">' + (k + 1) + '</span><span class="name" contenteditable="true" data-edit="heading" data-sec="' + k + '">' + esc(s.heading) + '</span></div>' +
                '<div class="p" contenteditable="true" data-edit="purpose" data-sec="' + k + '">' + esc(s.purpose) + '</div>' +
                '<div class="items" data-drop="' + k + '">' + s.chains.map(id => build.item('ch', id)).join('') + s.numbers.map(id => build.item('n', id)).join('') + s.plots.map(id => build.item('pt', id)).join('') +
                (s.chains.length ? '' : '<span class="sy-hint">' + WORDS.dropHere + '</span>') + '</div></div><span class="x" data-act="drop-sec" data-sec="' + k + '">×</span></div>').join('');
            const loose = unplaced();
            const tray = loose.length ? '<div class="sy-tray"><div class="sy-lbl">' + WORDS.notPlaced + '</div><div class="items" data-drop="-1">' + loose.map(x => build.item(x[0], x[1])).join('') + '</div></div>' : '';
            const supporting = Object.keys(st.picks.plots).filter(p => st.picks.plots[p] === 'supporting' && inUse({ id: p.split(':')[0] })).length;
            const body = '<div class="sy-outline"><input class="ui-input sy-title" data-edit="title" value="' + esc(o.title) + '">' + fixed(...WORDS.opening) + fixed(...WORDS.table(nKept)) + cards +
                '<button class="ui-btn ghost sm sy-add" data-act="add-sec">' + WORDS.addSection + '</button>' + tray + fixed(...WORDS.limits) + fixed(...WORDS.appendixOf(supporting)) + '</div>';
            const when = st.record && st.record.document ? day(st.record.document.when) : '';
            const ask = st.confirm ? '<div class="sy-confirm">' + esc(WORDS.replace(when)) + '<span><button class="ui-btn primary sm" data-act="replace">' + WORDS.replaceYes + '</button>' +
                '<button class="ui-btn sm" data-act="keep">' + WORDS.replaceNo + '</button></span></div>' : '';
            const side = '<div class="sy-side"><div class="ui-side-label">' + WORDS.unwritten + '</div><div class="help">' + WORDS.outlineHelp + '</div>' + build.working() + ask +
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
        figure(id, doc, wide, print) {
            const p = doc.plots[id];
            return '<figure class="' + (print ? 'pdf-chart' : 'sy-fig' + (wide ? '' : ' small')) + '"><div class="pl" data-figure="' + esc(id) + '"></div><figcaption><b>' + (wide ? WORDS.figure(p.label) : p.label + '.') + '</b> ' +
                esc(p.caption || WORDS.noCaption(id.split(':')[1])) + ' ' + build.cite(p.n, print) + '</figcaption></figure>';
        },
        article(doc, print) {
            const flags = doc.flags || {};
            const table = doc.numbers.length ? '<h2 id="sy-numbers">' + WORDS.keyNumbers + '</h2><table class="ui-table sy-numbers"><tr><th>' + WORDS.numberCol + '</th><th>' + WORDS.what + '</th><th>' + WORDS.chainCol + '</th></tr>' +
                doc.numbers.map(i => { const x = doc.facts[i]; return '<tr><td>' + build.value(x) + '</td><td>' + esc(x.what) + '</td><td>' + build.cite(x.n, print) + '</td></tr>'; }).join('') + '</table>' : '';
            const sections = doc.sections.map((s, k) => '<h2 id="sy-s' + k + '">' + (k + 1) + '. ' + esc(s.heading) + '</h2>' + build.text(s.text, flags[String(k)], print) + s.figures.map(f => build.figure(f, doc, true, print)).join('')).join('');
            const limits = '<h2 id="sy-limits">' + WORDS.limitsHead + '</h2><ul>' + doc.limitations.map(p => '<li>' + build.text(p, flags.closing, print).replace(/^<p>|<\/p>\s*$/g, '') + '</li>').join('') + '</ul>';
            const appendix = doc.appendix.length ? '<h2 id="sy-appendix">' + WORDS.appendix + '</h2><div class="sy-app">' + doc.appendix.map(f => build.figure(f, doc, false, print)).join('') + '</div>' : '';
            return build.text(doc.opening, flags.closing, print) + table + sections + limits + appendix;
        },
        // what the document says of itself under its title: how many chains, which kind, when
        by(doc) { return WORDS.by(doc.kept.key.length, doc.kept.supporting.length, doc.chains, day(doc.when)); },
        doc() {
            const doc = st.record.document, more = st.mode === 'read' ? 0 : Math.max(0, listing().length - doc.chains);
            const toc = '<div class="sy-toc"><div class="ui-side-label">' + WORDS.contents + '</div><a data-act="toc" data-to="sy-top">' + WORDS.openingToc + '</a>' +
                (doc.numbers.length ? '<a data-act="toc" data-to="sy-numbers">' + WORDS.keyNumbers + '</a>' : '') + doc.sections.map((s, k) => '<a data-act="toc" data-to="sy-s' + k + '">' + (k + 1) + '. ' + esc(s.heading) + '</a>').join('') +
                '<a data-act="toc" data-to="sy-limits">' + WORDS.limitsHead + '</a>' + (doc.appendix.length ? '<a data-act="toc" data-to="sy-appendix">' + WORDS.appendix + '</a>' : '') + '</div>';
            const bar = st.mode === 'read' ? '' : '<div class="sy-docbar">' + (more ? '<span class="new"><i></i>' + esc(WORDS.since(more)) + '</span>' : '') + '<span class="sp"></span>' +
                '<button class="ui-btn sm" data-act="change">' + WORDS.change + '</button><button class="ui-btn sm" data-act="pdf">' + WORDS.pdf + '</button></div>';
            return '<div class="sy-body doc">' + toc + '<div class="sy-docwrap" id="sy-top">' + bar + '<article class="sy-doc"><h1>' + esc(doc.title) + '</h1><p class="sy-by">' +
                esc(build.by(doc)) + '</p>' + build.article(doc, false) + '</article></div></div>';
        }
    };
    function numberOf(id) { const c = st.chains.find(x => x.id === id.split(':')[0]); return c ? c.numbers.find(x => x.id === id) : null; }
    function plotOf(id) { const c = st.chains.find(x => x.id === id.split(':')[0]); return c ? c.plots.find(x => x.id === id) : null; }
    // what goes in and stands in no section of the outline: the person can drag it into one. A number and a plot can have
    // the same id ('<run>:<k>'): each kind is looked for among its own
    function unplaced() {
        const placed = key => new Set(st.outline.sections.flatMap(s => s[key]));
        const inSec = { ch: placed('chains'), n: placed('numbers'), pt: placed('plots') };
        const use = st.chains.filter(inUse), ids = new Set(use.map(c => c.id));
        return use.filter(c => !inSec.ch.has(c.id)).map(c => ['ch', c.id])
            .concat(st.picks.numbers.filter(i => ids.has(i.split(':')[0]) && !inSec.n.has(i)).map(i => ['n', i]))
            .concat(Object.keys(st.picks.plots).filter(p => st.picks.plots[p] !== 'out' && ids.has(p.split(':')[0]) && !inSec.pt.has(p)).map(p => ['pt', p]));
    }

    // ------------------------------------------------------------ the dialog
    function ensureModal() {
        if (modal) return modal;
        modal = document.createElement('div'); modal.id = 'synthesisModal'; modal.className = 'ui-modal-plain'; modal.style.display = 'none';
        document.body.appendChild(modal);
        modal.addEventListener('click', onClick);
        modal.addEventListener('change', onChange);
        modal.addEventListener('focusout', onEdit);
        modal.addEventListener('keydown', e => { if (e.key === 'Enter' && e.target.getAttribute && e.target.getAttribute('data-edit')) { e.preventDefault(); e.target.blur(); } });
        modal.addEventListener('dragstart', onDrag);
        modal.addEventListener('dragover', e => { if (e.target.closest && e.target.closest('[data-drop], .sy-sec')) e.preventDefault(); });
        modal.addEventListener('drop', onDrop);
        document.addEventListener('keydown', e => { if (e.key === 'Escape' && st.open) { e.stopPropagation(); close(); } });
        return modal;
    }
    function draw() {
        const m = ensureModal();
        if (!st.open) return;
        const sub = st.mode === 'read' ? WORDS.saved + ' · ' + WORDS.count(st.record.document.chains, 'chain') : WORDS.sub(items().filter(ended).length);
        const body = st.step === 'doc' ? build.doc() : (st.step === 'outline' ? build.outline() : build.pick());
        const scrolled = Array.from(m.querySelectorAll('.sy-list, .sy-outline, .sy-docwrap, .sy-side')).map(el => [el.className, el.scrollTop]);
        m.innerHTML = '<div class="sy-dlg" data-step="' + st.step + '">' + build.head(sub) + body + '</div>';
        scrolled.forEach(([cls, top]) => { const el = m.querySelector('.' + cls.split(' ')[0]); if (el && top) el.scrollTop = top; });
        drawPlots(m);
    }
    // the plots: of the chains in Pick and in the outline, as the page holds them, small and still; of the document, as kept
    function drawPlots(m) {
        Array.from(m.querySelectorAll('[data-plot]')).forEach(el => {
            const id = el.getAttribute('data-plot'), entry = entryOf(id.split(':')[0]);
            put(el, plotsOf(entry)[Number(id.split(':')[1]) - 1], true);
        });
        Array.from(m.querySelectorAll('[data-figure]')).forEach(el => put(el, st.figures[el.getAttribute('data-figure')], false));
    }
    function put(el, fig, small) {
        if (!fig) { el.innerHTML = '<div class="sy-nofig">' + WORDS.noFigure + '</div>'; return; }
        if (fig.png) { el.innerHTML = '<img src="' + esc(fig.png) + '" alt="">'; return; }
        if (typeof Plotly === 'undefined') return;
        try {
            const f = JSON.parse(fig.json);
            const layout = Object.assign({}, f.layout || {}, { autosize: true, width: undefined }, small ? { height: 96, margin: { l: 4, r: 4, t: 4, b: 4 }, showlegend: false, title: '' } : {});
            if (small && layout.xaxis) layout.xaxis = Object.assign({}, layout.xaxis, { title: '' });
            if (small && layout.yaxis) layout.yaxis = Object.assign({}, layout.yaxis, { title: '' });
            Plotly.newPlot(el, f.data || [], layout, small ? { staticPlot: true, displayModeBar: false, responsive: true } : { responsive: true, displayModeBar: true });
        } catch (e) { el.innerHTML = '<div class="sy-nofig">' + WORDS.noFigure + '</div>'; }
    }
    function show() {
        const m = ensureModal();
        opener = document.activeElement && document.activeElement !== document.body ? document.activeElement : null;
        st.open = true; m.style.display = 'flex';
        draw();
        const x = m.querySelector('.sy-head .x');
        if (x && typeof x.focus === 'function') x.focus();
    }
    function close() {
        st.open = false; st.confirm = false; st.reading = null;
        if (modal) modal.style.display = 'none';
        if (opener && typeof opener.focus === 'function') { try { opener.focus(); } catch (e) { /* gone */ } }
        opener = null;
    }

    // ------------------------------------------------------------ the server
    function thread() { return typeof currentData !== 'undefined' && currentData && currentData.thread_id != null ? String(currentData.thread_id) : null; }
    // a step that makes model calls: one at a time, never beside an analysis or another call beside the analyses - they share the instance's stream
    function blocked() {
        if (st.busy) { say(WORDS.wait); return true; }
        if (running()) { say(WORDS.busy); return true; }
        return ['NextQuestionsUI', 'ExplainUI', 'SimplifyUI'].some(k => window[k] && window[k].holds());
    }
    function call(url, body, busy, take) {
        let out = {};
        st.busy = busy; st.error = ''; st.progress = null; draw();
        return post(url, body).then(r => window.ArchitectUI.readStream(r, d => {
            if (d.type === 'synthesis_progress') { st.progress = { done: Number(d.done) || 0, of: Number(d.of) || 1 }; draw(); }
            else if (d.synthesis) out = d.synthesis;
            else if (d.error || d.routine_error) out = { error: d.error || d.routine_error };
        })).catch(() => { out = { error: WORDS.none + ': ' + WORDS.unreachable + '.' }; }).then(() => {
            st.busy = ''; st.progress = null;
            if (out.error || (!out.chains && !out.outline && !out.document)) st.error = out.error || WORDS.none + '.';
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
    // Start, Open: the dialog on the thread on screen - the document where one is written, else Pick
    function open() {
        const tid = thread();
        if (!tid || blocked()) return;
        st.mode = 'work'; st.thread = tid; st.record = (records[tid] && records[tid].record) || {}; st.figures = {}; st.error = ''; st.confirm = false; st.outline = null;
        Object.keys(held).forEach(k => delete held[k]);
        if (st.record.document) { st.step = 'doc'; show(); figuresOf(tid); return; }
        st.step = 'pick'; st.chains = []; st.picks = { chains: {}, numbers: [], plots: {}, off: [] }; st.why = {};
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
            if (!st.record.picks) st.record = Object.assign({}, st.record, { picks: out.picks });
        });
    }
    function toOutline(again) {
        if (!again && st.outline && st.outlineFor === JSON.stringify(st.picks)) { st.step = 'outline'; draw(); return; }      // the marks are as they were: the outline as the person left it
        if (blocked()) return;
        const asked = JSON.stringify(st.picks);
        call('/synthesis/outline', { thread_id: st.thread, chains: listing(), picks: st.picks, again: !!again }, 'outline', out => { st.outline = out.outline; st.outlineFor = asked; st.step = 'outline'; });
    }
    function write() {
        if (blocked()) return;
        const figures = {}, doc = st.outline;
        doc.sections.forEach(s => s.plots.forEach(p => { figures[p] = null; }));
        Object.keys(st.picks.plots).forEach(p => { if (st.picks.plots[p] !== 'out') figures[p] = null; });
        Object.keys(figures).forEach(p => { const f = plotsOf(entryOf(p.split(':')[0]))[Number(p.split(':')[1]) - 1]; if (f) figures[p] = f; else delete figures[p]; });
        call('/synthesis/write', { thread_id: st.thread, chains: listing(), picks: st.picks, outline: st.outline, figures }, 'write', out => {
            st.record = out; st.figures = figures; st.step = 'doc';
            remember(out);
            if (typeof saveToFavourites === 'function') saveToFavourites('all', true);      // the thread is kept with it
        });
    }

    // ------------------------------------------------------------ what the person does
    function onClick(e) {
        const t = e.target;
        if (t === modal) { close(); return; }
        const b = t.closest ? t.closest('[data-act]') : null;
        if (!b || b.hasAttribute('disabled')) return;
        const act = b.getAttribute('data-act'), id = b.getAttribute('data-id');
        if (act === 'close') close();
        else if (act === 'mark') { st.picks.chains[id] = b.getAttribute('data-mark'); draw(); }
        else if (act === 'plot') { st.picks.plots[id] = b.getAttribute('data-mark'); draw(); }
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
            if (!st.chains.length) { st.step = 'pick'; pick(false); } else { st.step = 'pick'; draw(); }
        }
        else if (act === 'add-sec') { st.outline.sections.push({ heading: WORDS.newSection, purpose: '', chains: [], numbers: [], plots: [] }); draw(); }
        else if (act === 'drop-sec') { st.outline.sections.splice(Number(b.getAttribute('data-sec')), 1); draw(); }
        else if (act === 'drop-item') { take(b.getAttribute('data-kind'), id); draw(); }
        else if (act === 'cite') goTo(b.getAttribute('data-n'));
        else if (act === 'toc') { const to = modal.querySelector('#' + b.getAttribute('data-to')); if (to && to.scrollIntoView) to.scrollIntoView({ behavior: 'smooth', block: 'start' }); }
        else if (act === 'pdf') pdf();
        else if (act === 'workflow') openWorkflow(null);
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
    // an item out of every section of the outline: it stands under Not in a section, and can be dragged back
    function take(kind, id) {
        const key = { ch: 'chains', n: 'numbers', pt: 'plots' }[kind];
        st.outline.sections.forEach(s => { s[key] = s[key].filter(x => x !== id); });
    }
    let dragged = null;
    function onDrag(e) {
        const el = e.target.closest ? e.target.closest('[data-drag]') : null;
        if (!el) return;
        dragged = { kind: el.getAttribute('data-drag'), id: el.getAttribute('data-id'), sec: el.getAttribute('data-sec') };
        if (e.dataTransfer) { e.dataTransfer.effectAllowed = 'move'; try { e.dataTransfer.setData('text/plain', dragged.id || dragged.sec); } catch (x) { /* some browsers */ } }
        e.stopPropagation();
    }
    function onDrop(e) {
        if (!dragged || !st.outline) return;
        e.preventDefault();
        const d = dragged; dragged = null;
        const card = e.target.closest ? e.target.closest('.sy-sec[data-sec]') : null;
        if (d.kind === 'sec') {
            if (!card) return;
            const from = Number(d.sec), to = Number(card.getAttribute('data-sec')), s = st.outline.sections.splice(from, 1)[0];
            st.outline.sections.splice(to, 0, s);
        } else {
            const into = e.target.closest ? e.target.closest('[data-drop]') : null, at = into ? Number(into.getAttribute('data-drop')) : (card ? Number(card.getAttribute('data-sec')) : NaN);
            if (Number.isNaN(at)) return;
            take(d.kind, d.id);
            if (at >= 0) st.outline.sections[at][{ ch: 'chains', n: 'numbers', pt: 'plots' }[d.kind]].push(d.id);
        }
        draw();
    }
    // a chain cited in the document: on screen - from the library, the workflow opened at it
    function goTo(n) {
        const doc = st.record && st.record.document, rid = doc && doc.cites[String(n)];
        if (!rid) return;
        if (st.mode === 'read') { openWorkflow(rid); return; }
        if (!entryOf(rid)) { say(WORDS.gone); return; }
        close();
        if (window.MapsUI) window.MapsUI.shut();
        if (typeof navigateToChainId === 'function') navigateToChainId(rid);
    }
    function openWorkflow(chain) {
        const r = st.reading;
        close();
        if (window.WorkflowModal && typeof window.WorkflowModal.close === 'function') window.WorkflowModal.close();
        if (r && typeof loadThreadContent === 'function') loadThreadContent(r.thread, chain || r.chain);
    }

    // ------------------------------------------------------------ the document from the library, and as a PDF
    function read(tid, chain) {
        if (st.busy) { say(WORDS.wait); return; }
        st.mode = 'read'; st.thread = String(tid); st.reading = { thread: String(tid), chain: String(chain) }; st.step = 'doc'; st.figures = {}; st.error = '';
        Promise.all([window.authService.fetch('/synthesis/' + encodeURIComponent(tid)).then(r => r.json()),
                     window.authService.fetch('/synthesis/' + encodeURIComponent(tid) + '/figures').then(r => r.json())]).then(([d, f]) => {
            st.record = (d && d.synthesis) || {};
            st.figures = (f && f.figures) || {};
            if (st.record.document) show(); else say(WORDS.none + '.');
        }).catch(() => say(WORDS.none + ': ' + WORDS.unreachable + '.'));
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
            const fig = st.figures[el.getAttribute('data-figure')];
            let src = fig && fig.png;
            if (fig && fig.json && typeof Plotly !== 'undefined') {
                try { const f = JSON.parse(fig.json); src = await Plotly.toImage({ data: f.data || [], layout: printLayout(f.layout || {}) }, { format: 'png', width: 1000, height: 560, scale: 2 }); } catch (e) { src = null; }
            }
            el.innerHTML = src ? '<img src="' + esc(src) + '" alt="">' : '';
        }
        dressForPrint(box);
        await printNode(box, doc.title, null);
    }

    // ------------------------------------------------------------ the map and the library
    // The Workflow map's box for the thread's synthesis (workflowGraph.js): none until two chains have ended and while
    // none is written; dashed and Start before one is written; written, the chains it is written from to light up and
    // what the panel says of it. Asked of the server once a thread; the map is drawn again when it comes
    function head(list) {
        const tid = thread();
        if (!tid) return null;
        ask(tid);
        if (records[tid].asking) return null;
        const record = records[tid].record, doc = record.document;
        if (!doc && list.filter(ended).length < 2) return null;
        if (!doc) return { written: false, icon: ICON, sub: WORDS.box.none, open, panel: { title: WORDS.title, go: WORDS.box.start, said: WORDS.box.said } };
        const first = e => String(window.BranchUI ? window.BranchUI.first(e).chain_id : e.chain_id);       // a box stands for an analysis, a run for one of its chains
        const index = id => { const e = entryOf(id); return e ? list.findIndex(it => first(it) === first(e)) : -1; };
        const at = ids => ids.map(index).filter(i => i >= 0), named = ids => { const ns = at(ids).map(i => i + 1).sort((a, b) => a - b); return ns.length > 1 ? 'chains ' + ns.slice(0, -1).join(', ') + ' and ' + ns[ns.length - 1] : (ns.length ? 'chain ' + ns[0] : '—'); };
        const lead = String(doc.opening || '').replace(/\s*\[chains?\s+[^\]]+\]/gi, '').replace(/\s+/g, ' ').split(/(?<=[.!?])\s/).slice(0, 2).join(' ');
        const inText = doc.sections.reduce((n, s) => n + s.figures.length, 0), n = doc.kept.key.length + doc.kept.supporting.length;
        const on = new Date(doc.when * 1000).toLocaleDateString(undefined, { day: 'numeric', month: 'short' }), R = (k, v) => window.WorkflowGraph.row(WORDS.box.rows[k], v);
        return { written: true, icon: ICON, sub: WORDS.box.written(n, on), open,
                 lit: { key: at(doc.kept.key), sup: at(doc.kept.supporting) },
                 panel: { title: WORDS.title, go: WORDS.box.open, tags: [[WORDS.count(n, 'chain'), 'kernel'], ['written ' + on, '']],
                          said: doc.title + '\n\n' + lead,
                          rows: R(0, named(doc.kept.key)) + R(1, named(doc.kept.supporting)) + R(2, WORDS.box.plots(inText, doc.appendix.length)) + R(3, String(doc.numbers.length)) +
                                R(4, new Date(doc.when * 1000).toLocaleString(undefined, { day: 'numeric', month: 'short', year: 'numeric', hour: '2-digit', minute: '2-digit' })) } };
    }
    // a saved thread's card, where the thread has a synthesis: its button beside Routine opens the document to read
    function dressCard(card, entry) {
        if (!entry || !entry.synthesis || card.querySelector('.workflow-card-synthesis')) return;
        const after = card.querySelector('.workflow-card-footer .workflow-card-routine');
        const btn = document.createElement('button');
        btn.className = 'workflow-card-synthesis'; btn.title = entry.synthesis.title || '';
        btn.innerHTML = ICON + '<span class="t">' + WORDS.title + '</span>';
        btn.addEventListener('click', e => { e.stopPropagation(); read(entry.thread_id, card.getAttribute('data-chain-id')); });
        if (after && after.nextSibling) after.parentNode.insertBefore(btn, after.nextSibling); else card.querySelector('.workflow-card-footer').appendChild(btn);
    }
    // an analysis may not start while a step of the synthesis is being made: they would share the instance's stream
    function holds() {
        if (!st.busy) return false;
        say(WORDS.wait);
        return true;
    }
    window.SynthesisUI = { head, open, read, holds, dressCard, build, lines, WORDS, state: st, records };
})();
