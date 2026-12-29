// stream-pane.js - the left pane (2026-09-06).
//
// One card per analyst turn: while a turn streams, its thinking shows as prose;
// when it completes, the card collapses to one line (kind + first sentence),
// with the note and the code folded beneath. Kernel results are status rows
// under their turn; look-ups and datasets carry pills; a sticky strip at the
// top shows mode, progress, spend and the analyst's best estimate so far; a
// closing card ends the run. Everything is static HTML (details/summary and
// inline handlers), so a saved favourite restores exactly as it looked.
//
// Server events handled here (all carry chain_id):
//   id               -> paneIds
//   pane_run_start   -> paneRunStart     {mode, of, branch:{of, turn, hint}}    branch: the run goes on from a turn of another (2.9);
//                                        from a token of the next turn's reply it has `token` too: {kept, choices} (0425)
//   pane_turn_start  -> paneTurnStart    {turn, of, seat, model, kept}           kept: a turn a branch keeps from the chain it went on from;
//                                        such turns, and the rows under them, stand in one fold over the hint (0330)
//   text (token)     -> paneToken        content tokens of the live turn
//   thought (token)  -> paneThought      reasoning-channel tokens of the live turn
//   pane_turn_end    -> paneTurnEnd      {turn, kind, peek, elapsed, cost, thinking, note, code, kept}
//   pane_cell        -> paneCell         {cell_no, ok, skipped, refused, peek, elapsed, chars, figs, error_line, reach:{text,tag,title}, kept}
//                                        kept: 'kept', or 'differs' - run again in a new kernel, it printed something else
//   pane_lookup_start -> paneLookupStart {kind, query, model}          a READ or SEARCH under way: a pending row, replaced by the lookup row;
//                                        a SEARCH's on its card (0339)
//   pane_lookup      -> paneLookup       {kind, query, peek, sources:[{n,title,url,host}], claims:[{text,refs}], passages:[{id,where,quote,original}]}
//                                        a SEARCH goes on its turn's card: its pages by the numbers the report cites them by (0339)
//   pane_passages    -> panePassages     {passages:[{id,where,quote,original}]}   the report's cited passages, for the chips' hover
//   pane_heartbeat   -> paneHeartbeat    {turn, of, spent, dollars, estimate, mode}
//   pane_datasets    -> paneDatasets     {files:[{path,name,rows,size}]}
//   pane_run_end     -> paneRunEnd       {turns, of, cells, failed, refused, cost, seconds, replay_status, replay_line, plots, reaches:{lines, refused, counts, sandbox, recorded},
//                                         turn_map}    turn_map: it has turns to go on from - the ids' row says so (data-branch), for branch.js
//   system_message   -> paneSystem(text) ; error -> paneSystem(text, 'error')
// And one call the page makes itself: paneLate(pane, t) - the card of a call made for a run after it ended
// (simplify.js), with the run's cost and time raised by the call's.

(function () {
    'use strict';

    // ------------------------------------------------------------ helpers
    function esc(s) {
        return String(s == null ? '' : s)
            .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
    }
    function jsq(s) {
        // a value inside a single-quoted JS string inside a double-quoted attribute
        return String(s == null ? '' : s).replace(/\\/g, '\\\\').replace(/'/g, "\\'").replace(/"/g, '&quot;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/&(?!(quot|lt|gt|amp);)/g, '&amp;');
    }
    function firstSentence(text, max) {
        const t = String(text || '').replace(/\s+/g, ' ').trim();
        if (!t) return '';
        const m = t.match(/^(.{20,}?[.!?])(\s|$)/);
        const s = (m ? m[1] : t);
        return s.length > (max || 140) ? s.slice(0, (max || 140) - 1) + '…' : s;
    }
    // the step itself: the STEP section from its second sentence on - the first, by the contract's order, is what the last
    // output showed (2026-10-06: the card's peek had described the previous turn); a one-sentence STEP is the step
    function stepSentence(text, max) {
        const t = String(text || '').replace(/\s+/g, ' ').trim();
        if (!t) return '';
        const raw = t.split(/(?<=[.!?])\s+/), parts = [];
        const abbr = /(?:\b(?:e\.g|i\.e|vs|cf|etc|approx|ca|no|fig|figs|eq|ref|dr|mr|ms|st)|\b[A-Z]|\(\w)\.$/i;   // no sentence ends there
        for (const p of raw) { if (parts.length && (abbr.test(parts[parts.length - 1]) || parts[parts.length - 1].length < 4)) parts[parts.length - 1] += ' ' + p; else parts.push(p); }
        const s = parts.length > 1 ? parts.slice(1).join(' ') : t;
        return s.length > (max || 140) ? s.slice(0, (max || 140) - 1) + '…' : s;
    }
    function firstCodeLine(code) {
        const lines = String(code || '').split('\n');
        for (const ln of lines) {
            const s = ln.trim();
            if (s && !s.startsWith('#')) return s;
        }
        return '';
    }
    function fmtSecs(s) {
        s = Number(s || 0);
        if (s < 60) return (s < 10 ? s.toFixed(1) : Math.round(s)) + ' s';
        const whole = Math.round(s);                      // round first: 239.6 s had read "3 min 60 s" (2026-10-06)
        return Math.floor(whole / 60) + ' min ' + (whole % 60) + ' s';
    }
    function fmtCost(c) { return '$' + Number(c || 0).toFixed(2); }
    function count(n, word) { return esc(n) + ' ' + word + (Number(n) === 1 ? '' : 's'); }        // "1 cell", "3 cells"
    function kindLabel(kind) {
        return ({ cell: 'cell', show: 'look-up', names: 'look-up', search: 'search', review: 'review',
                  ask: 'question', report: 'report', rewrite: 'plain-language version', plain: 'in plain words', figures: 'figures', routine: 'routine', error: 'lost' })[kind] || kind || '';
    }
    // The note read as the outline it is: the rules of note_fields in analyst/notebook.py, kept the same by the notes of
    // tests/analyst/note_cases.json, which both are tested on. A line at the left margin that reads 'Label: text' opens a
    // field (a list mark and a model's bold markers not part of it); any other line that begins with a list mark is one
    // item of the field above it; a line with no mark goes on with the text before it
    function noteFields(note) {
        const fields = [];
        String(note || '').split('\n').forEach(raw => {
            const line = raw.replace(/\*\*/g, ''), text = line.trim();
            if (!text) return;
            const mark = /^(?:[-•*]+|\d+[.)])\s+/.exec(text), bare = mark ? text.slice(mark[0].length) : text;
            const label = /^\s/.test(line) ? null : /^(\p{L}[^:\u2014\u2013]{1,39}?)\s*[:\u2014\u2013](?:\s+|$)(.*)$/u.exec(bare);
            if (label) { fields.push({ label: label[1].trim(), text: label[2].trim(), items: [] }); return; }
            if (!fields.length) fields.push({ label: '', text: '', items: [] });
            const field = fields[fields.length - 1];
            if (mark) field.items.push(/^\d/.test(text) ? text : '• ' + bare);
            else if (field.items.length) field.items[field.items.length - 1] += ' ' + text;
            else field.text = (field.text + ' ' + text).trim();
        });
        return fields;
    }
    function noteGrid(note) {         // a field to a row: its label, and beside it its text and then its items, a line each
        const rows = noteFields(note).map(f => '<b>' + esc(f.label) + '</b><span>' + esc(f.text) + f.items.map(x => '<span class="sp-note-item">' + esc(x) + '</span>').join('') + '</span>');
        return rows.length ? '<div class="sp-note">' + rows.join('') + '</div>' : '';
    }
    const ICON_SEARCH = '<svg viewBox="0 0 24 24"><circle cx="11" cy="11" r="7"/><path d="M21 21l-4.3-4.3"/></svg>';
    const ICON_MAP = '<svg viewBox="0 0 24 24"><rect x="3" y="3" width="7" height="6" rx="1.2"/><rect x="14" y="15" width="7" height="6" rx="1.2"/><path d="M10 6h5a3 3 0 0 1 3 3v6"/></svg>';
    // a branch: the Git branch mark (the Analysis map's button, the row of a hint)
    const ICON_BRANCH = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><line x1="6" y1="3" x2="6" y2="15"/>' +
        '<circle cx="18" cy="6" r="3"/><circle cx="6" cy="18" r="3"/><path d="M18 9a9 9 0 0 1-9 9"/></svg>';
    const ICON_DOWNLOAD = '<svg viewBox="0 0 24 24"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg>';

    // ------------------------------------------------------------ builders (pure: return HTML)
    const build = {
        ids(d) {
            const v = (k, val) => '<span><span class="k">' + k + '</span><span class="v" title="click to copy" onclick="navigator.clipboard&&navigator.clipboard.writeText(this.textContent)">' + esc(val || 'N/A') + '</span></span>';
            return '<div class="sp-ids">' + v('Workflow ID:', d.thread_id) + '<span class="sep">·</span>' + v('Chain ID:', d.chain_id) + '<span class="sep">·</span>' + v('Dataframe ID:', d.df_id) + '</div>';
        },
        strip(h) {
            if (h.run != null) {
                // a routine's run (docs/ROUTINES_DESIGN.md S4): no turns, no budget - the run, its version, what it is compared with
                return '<span class="live' + (h.idle ? ' idle' : '') + '"></span><span class="mode">' + esc(h.mode || 'Routine') + '</span>' +
                    '<span>run <b>' + esc(h.run) + '</b>' + (h.version != null ? ' · v' + esc(h.version) : '') + '</span>' +
                    (h.spent != null ? '<span>' + fmtCost(h.spent) + '</span>' : '') +
                    '<span class="est"' + (h.estimate ? ' title="' + esc(h.estimate) + '"' : '') + '><b>' + esc(h.estimate_label || 'Against the run before:') + '</b> ' + esc(h.estimate || 'nothing yet') + '</span>';
            }
            const pct = h.of ? Math.min(100, Math.round(100 * (h.turn || 0) / h.of)) : 0;
            return '<span class="live"></span>' +
                (h.mode ? '<span class="mode">' + esc(h.mode) + '</span>' : '') +
                '<span>turn <b>' + esc(h.turn || 0) + '</b>' + (h.of ? ' of ' + esc(h.of) : '') + '</span>' +
                '<span class="bar"><i style="width:' + pct + '%"></i></span>' +
                '<span><span class="spent">' + fmtCost(h.spent) + '</span>' + (h.dollars ? ' / ' + fmtCost(h.dollars) : '') + '</span>' +
                '<span class="est"' + (h.estimate ? ' title="' + esc(h.estimate) + '"' : '') + '><b>Best estimate so far:</b> ' + esc(h.estimate || 'none yet') + '</span>';
        },
        // what the person said when they went back to a turn: a card where the branch's own turns begin, under the fold of
        // the turns it keeps (0330; a row with a green edge before)
        hint(b) {
            return '<div class="sp-hint"><div class="hd">' + ICON_BRANCH + 'Branch from turn ' + esc(b.turn) + '</div><div class="said">' + esc(b.hint) + '</div></div>';
        },
        // a branch from a token (0425, docs/TOKEN_VIEW_DESIGN.md §6.3): the card says the turn whose reply was gone on from, and each
        // choice that stands - where it is, the token taken and the one it stands for; one made in an earlier branch says in which
        token(b) {
            const all = (b.token && b.token.choices) || [], quoted = s => '"' + String(s == null ? '' : s).replace(/\n/g, '\u21b5') + '"';
            const whose = c => (window.BranchUI && typeof window.BranchUI.whose === 'function' ? window.BranchUI.whose(c.made_in) : '');
            return '<div class="sp-hint sp-token"><div class="hd">' + ICON_BRANCH + 'Branch from turn ' + esc(Number(b.turn) + 1) + ', at a token</div>' +
                all.map((c, k) => '<div class="at">' + esc(c.part) + ' · token ' + esc(c.place) + (k < all.length - 1 && whose(c) ? ' · made in ' + esc(whose(c)) : '') + '</div>' +
                                  '<div class="said">' + esc(quoted(c.chosen) + ' in place of ' + quoted(c.instead_of)) + '</div>').join('') + '</div>';
        },
        // the turns a branch keeps, in one fold, shut (0330): what its row says is written as the turns arrive (keptSays)
        kept() {
            return '<details class="sp-turn sp-kept"><summary><span class="chev"></span><span class="n"></span><span class="kind">kept</span><span class="peek"></span>' +
                '<span class="meta"></span></summary><div class="sp-kept-body"></div></details>';
        },
        runIds(d) {
            const v = (k, val) => '<span><span class="k">' + k + '</span><span class="v">' + esc(val || 'N/A') + '</span></span>';
            return '<div class="sp-ids">' + v('Routine:', d.name) + '<span class="sep">·</span>' + v('Run:', d.run) + (d.df_id ? '<span class="sep">·</span>' + v('Dataframe ID:', d.df_id) : '') + '</div>';
        },
        turnStart(t) {
            // the figures step after the report (2026-10-11): one card per attempt, a correction named as such
            const label = typeof t.turn === 'number' ? 'Turn ' + esc(t.turn) : (t.turn === 'rewrite' ? 'Rewrite' : (t.turn === 'review' ? 'Review' : (t.turn === 'routine' ? 'Routine' :
                          (t.turn === 'plain' ? 'Steps' : (t.turn === 'figures' ? 'Figures' + (t.attempt > 1 ? ' · correction ' + esc(t.attempt - 1) : '') : esc(t.turn))))));
            const seatModel = t.seat ? esc(t.seat) + (t.model ? ' · ' + esc(String(t.model).split('/').pop()) : '') : '';
            return '<details class="sp-turn live' + (t.kept ? ' kept' : '') + (t.quiet ? ' quiet' : '') + (t.review ? ' review' : '') + '"' + (t.quiet || t.kept ? '' : ' open') + ' data-turn="' + esc(t.turn) + '"' +
                (t.review ? ' data-review="1" data-seat-model="' + seatModel + '"' : '') + '>' +
                '<summary><span class="chev"></span><span class="n">' + label + (t.review && t.turn !== 'review' ? ' · review' : '') + '</span>' +
                '<span class="kind">' + (t.quiet ? 'working…' : 'thinking…') + '</span><span class="peek"></span>' +
                '<span class="meta">' + (t.seat ? esc(t.seat) + (t.model ? ' · ' + esc(String(t.model).split('/').pop()) : '') : 'streaming') + '</span>' +
                (t.seat && t.chain_id && !t.kept ? '<button class="agent-instructions-btn sp-prompt" type="button" title="the prompt this turn received and the reply it wrote (run log)" data-agent="' + esc(t.seat) + '" data-chain="' + esc(t.chain_id) + '" data-call="' + esc(t.call || 1) + '" onclick="event.preventDefault();">⌘</button>' : '') +
                '</summary>' +
                '<div class="sp-think"><span class="cursor"></span></div>' +
                '<details class="sp-reasoning"><summary><span class="chev"></span>reasoning</summary><pre class="sp-reasoning-body"></pre></details>' +
                '<div class="sp-detail"></div></details>';
        },
        turnDetail(t) {
            let h = '';
            if (t.note) h += noteGrid(t.note);
            if (t.code) h += '<pre><code class="language-python">' + esc(t.code) + '</code></pre>';
            return h;
        },
        cell(c) {
            // a cell the executor refused before it ran (2026-10-28): its own state, in the kernel's colour - neither ran nor failed
            const refused = !!c.refused;
            const ok = !!c.ok && !refused;
            // a cell the session did not run (2026-10-11: a figure cell during the analysis - figures come after the report)
            const skipped = ok && !!c.skipped;
            const badge = skipped || refused ? 'In&nbsp;[&ndash;]' : (ok ? 'In&nbsp;[' + esc(c.cell_no) + ']' : 'In&nbsp;[&times;]');
            const again = c.kept === 'differs';      // a cell a branch keeps, run again in a new kernel: it printed something else than the first time
            const meta = [again ? 'run again: output changed' : '', c.elapsed != null ? fmtSecs(c.elapsed) : '', ok && !skipped && c.chars != null ? Number(c.chars).toLocaleString() + ' chars' : '',
                          ok && c.figs ? c.figs + ' fig' : '', !ok && !refused ? 'rolled back' : '', skipped || refused ? 'not run' : ''].filter(Boolean).join(' · ');
            // what the cell touched outside the data, as one tag after the peek (2026-10-28); the kernel's colour when the question did not ask for it
            const reach = c.reach && c.reach.text ? '<span class="reach' + (c.reach.tag === 'asked' ? '' : ' unasked') + '" title="' + esc(c.reach.title || '') + '">' + esc(c.reach.text) + '</span>' : '';
            return '<div class="sp-row' + (ok || refused ? '' : ' fail') + (skipped ? ' skipped' : '') + (refused ? ' restricted' : '') + (c.kept ? ' kept' : '') + (again ? ' differs' : '') + '"' + (ok && c.cell_no ? ' data-cell="' + esc(c.cell_no) + '" title="open on the Investigation tab" onclick="if(typeof paneOpenCell===\'function\')paneOpenCell(' + esc(c.cell_no) + ')"' : '') + '>' +
                '<span>' + (skipped ? '–' : (refused ? '⊘' : (ok ? '✓' : '✗'))) + '</span><span class="in">' + badge + '</span>' +
                '<span class="out">' + esc(refused ? ('not run: restricted operation (' + c.refused + ')') : (ok ? (c.peek || '(no output)') : (c.error_line || 'failed'))) + '</span>' + reach +
                '<span class="t"' + (again ? ' title="Run again in a new kernel, this cell printed something else than the first time. The Analyst is told."' : '') + '>' + esc(meta) + '</span></div>';
        },
        lookupStart(l) {
            // a READ or SEARCH in progress (2026-10-03): the row pulses until paneLookup replaces it
            const label = ({ search: 'SEARCH', read: 'READ', replay: 'REPLAY', routine: 'ROUTINE', check: 'CHECK', run: 'RUN', compare: 'COMPARE', load: 'LOAD' })[l.kind] || String(l.kind || '').toUpperCase();
            const doing = ({ search: 'searching the web…', replay: 'reproducing the cited cells in a fresh kernel…', routine: 'checking the method on this chain\'s own data…',
                             check: 'checking the data against the routine…', run: 'running the method on the data loaded now…', compare: 'comparing with the run before…', load: 'loading…' })[l.kind]
                        || (l.kind === 'read' ? 'reading' + (l.model ? ' · Reader on ' + esc(String(l.model).split('/').pop()) : '') + '…' : 'working…');
            return '<div class="sp-row tool pending" data-pending="' + esc(l.kind || '') + '"><span class="live"></span><span class="in">' + label + (l.query ? ' ' + esc(l.query) : '') + '</span>' +
                '<span class="out">' + doing + '</span><span class="t"></span></div>';
        },
        lookup(l) {
            const label = ({ show: 'SHOW', names: 'NAMES', search: 'SEARCH', read: 'READ', replay: 'REPLAY', routine: 'ROUTINE', check: 'CHECK', run: 'RUN', compare: 'COMPARE', load: 'LOAD' })[l.kind] || String(l.kind || '').toUpperCase();
            const glyph = ({ search: '⌕', read: '¶', replay: '↻', routine: '↻', run: '↻', check: '✓', compare: '⇄', load: '⇩' })[l.kind] || '↺';
            const right = l.kind === 'search' && l.sources && l.sources.length ? l.sources.length + ' source' + (l.sources.length === 1 ? '' : 's')
                        : (l.kind === 'read' ? (l.passages && l.passages.length ? l.passages.length + ' passage' + (l.passages.length === 1 ? '' : 's') : 'no passage') : '');
            // the row's text whole on hover: a CHECK row's sentences run past the row (step 4, 2026-10-11); the query whole, wrapping
            // when it is long - a LOAD row names the athlete, the window, the kinds and the load it was cut from (2026-11-08: cut at
            // 120 characters and set nowrap, it ran past the pane)
            let h = '<div class="sp-row tool' + (l.kind === 'read' ? ' read' : '') + '"><span>' + glyph + '</span><span class="in">' + label + (l.query ? ' ' + esc(l.query) : '') + '</span>' +
                '<span class="out" title="' + esc(l.peek || '') + '">' + esc(l.peek || '') + '</span><span class="t">' + esc(right) + '</span></div>';
            return h;
        },
        // A search on its card (0339, the product owner's choice among mockups). It had been a row under its card with a
        // pill for each page: pills of every length, a site's name broken over two lines, the row's short line pushed out
        // by a long query. While the card is shut, under its line: what it searched for, and the pages its answer cites, by
        // the numbers the report cites them by, in two columns (one in a narrow pane). `l`: {query, peek, sources: [{n,
        // title, url, host}], claims: [{text, refs}]}; `pending`: the search under way
        searchFace(l, pending) {
            const pages = l.sources || [];
            const query = '<div class="sq">' + ICON_SEARCH + '<span>' + esc(l.query || '') + '</span></div>';
            const under = pending ? '<div class="sp-wait"><span class="live"></span>searching the web…</div>'
                : (pages.length ? '<ul class="sp-srcs" style="grid-template-rows: repeat(' + Math.ceil(pages.length / 2) + ', auto)">' + pages.map(build.page).join('') + '</ul>'
                                : '<div class="sp-wait">' + esc(l.peek || 'no sources') + '</div>');
            return '<div class="sp-face">' + query + under + '</div>';
        },
        // opened, as a cell's card shows its code: the query, the claims with their sources' numbers, the pages one under another
        searchDetail(l) {
            const by = {}; (l.sources || []).forEach(p => { by[p.n] = p; });
            const claims = (l.claims || []).map(c => '<li>' + esc(c.text) + (c.refs || []).filter(n => by[n]).map(n => build.chip(by[n])).join('') + '</li>').join('');
            return '<div class="sp-query">' + ICON_SEARCH + '<span>' + esc(l.query || '') + '</span></div>' + (claims ? '<ul class="sp-found">' + claims + '</ul>' : '') +
                ((l.sources || []).length ? '<ul class="sp-pages">' + l.sources.map(build.page).join('') + '</ul>' : '');
        },
        // a page: its number as the Answer tab's chip, its title, its site - the chip and the title open it in another tab
        page(p) {
            return '<li class="sp-src">' + build.chip(p) + '<a class="ttl" href="' + esc(p.url || '#') + '" target="_blank" rel="noopener noreferrer" title="' + esc(p.url || '') + '">' +
                esc(p.title || p.host || p.url || '') + '</a><span class="host">' + esc(p.host || '') + '</span></li>';
        },
        chip(p) { return build.cite('web', { n: esc(p.n), url: esc(p.url || '#'), title: esc(p.title || ''), host: esc(p.host || '') }); },
        datasets(d) {
            const files = (d.files || []).map(f => {
                const name = f.name || String(f.path || '').split('/').pop();
                const sz = [f.rows ? f.rows + ' rows' : '', f.size || ''].filter(Boolean).join(' · ');
                return '<span class="sp-pill ds" title="download" onclick="if(typeof downloadFile===\'function\')downloadFile(\'' + jsq(f.path) + '\')">' + ICON_DOWNLOAD +
                    '<span class="t">' + esc(name) + '</span>' + (sz ? '<span class="sz">' + esc(sz) + '</span>' : '') + '</span>';
            });
            return files.length ? '<div class="sp-pills">' + files.join('') + '</div>' : '';
        },
        // A closing card (0313): its title with the run's numbers beside it, then what was reproduced and what the cells
        // reached, then what can be done next. The tabs are the way to the answer: the card links to none (it had a
        // row of links, each with an arrow - they read as a chain, and one of them led nowhere)
        head(title, nums) {
            return '<div class="head"><span class="title">' + title + '</span><span class="nums">' + nums.filter(Boolean).join(' · ') + '</span></div>';
        },
        // the code trace's way in, for a chain that ran code: the chain id rides in the markup, so a card shown again still opens its trace
        codemap(chain) {
            return '<button type="button" class="sp-act sp-codemap" data-chain="' + esc(chain) + '" title="How this chain got from its data to its numbers" onclick="if(typeof CodeMapUI!==\'undefined\')CodeMapUI.open(this.dataset.chain)">' +
                ICON_MAP + 'Code trace</button>';
        },
        runEnd(r) {
            const rep = r.replay_status === 'reproduced' ? 'ok' : (r.replay_status ? 'warn' : '');
            const cellsNote = [r.failed ? esc(r.failed) + ' failed' : '', r.refused ? esc(r.refused) + ' not run' : ''].filter(Boolean).join(', ');
            // an answered run ends on the row of what can be done next: next-questions.js puts its button first in it,
            // the code trace's follows where the run ran code. The dataset pills ride once, under the REPLAY row (2026-10-06).
            // What the run cost and how long its calls and cells took ride on the card as numbers too - the last two of the
            // head's - so that a call made after the run ended can be added to them (paneLate)
            return '<div class="sp-done" data-cost="' + Number(r.cost || 0) + '" data-secs="' + Number(r.seconds || 0) + '">' +
                build.head(r.status === 'asked' ? 'The analyst has a question for you' : (r.status === 'stopped' ? 'Run stopped' : 'Run complete'),
                           [r.of ? esc(r.turns) + ' of ' + esc(r.of) + ' turns' : count(r.turns, 'turn'), count(r.cells || 0, 'cell') + (cellsNote ? ' (' + cellsNote + ')' : ''),
                            r.plots ? count(r.plots, 'plot') : '', fmtCost(r.cost), esc(fmtSecs(r.seconds))]) +
                (r.replay_line ? '<div class="rep ' + rep + '">' + (rep === 'ok' ? '✓ ' : '') + esc(r.replay_line) + '</div>' : '') +
                build.reaches(r.reaches) +
                (r.status === 'answered' ? '<div class="acts">' + (r.cells > 0 && r.chain_id ? build.codemap(r.chain_id) : '') + '</div>' : '') + '</div>';
        },
        reaches(x) {
            // the reach report on the closing card (2026-10-28): what the cells touched outside the data, one line each with
            // its cell and whether the question asked for it; the cells the executor refused; the box in one line. A run
            // that reached nothing says so in one faint line; an executor that predates the record says nothing
            if (!x || !x.recorded && !(x.counts && (x.counts.lines || x.counts.refused))) return '';
            const n = (x.counts || {}).lines || 0, nr = (x.counts || {}).refused || 0, nu = (x.counts || {}).unasked || 0, nb = (x.counts || {}).blocked || 0;
            if (!n && !nr) return '<div class="reaches quiet"' + (x.sandbox ? ' title="Sandbox: ' + esc(x.sandbox) + '"' : '') + '><span class="h">No reaches outside the data</span></div>';
            const head = [n ? n + ' reach' + (n === 1 ? '' : 'es') + ' outside the data' + (nu || nb ? ' (' + [nu ? nu + ' not asked for' : '', nb ? nb + ' refused' : ''].filter(Boolean).join(', ') + ')' : '') : '',
                          nr ? nr + ' cell' + (nr === 1 ? '' : 's') + ' not run' : ''].filter(Boolean).join(' · ');
            const tagText = { asked: 'the question named it', unasked: 'not asked for', blocked: 'refused' };
            const lines = (x.lines || []).map(l => '<div class="r' + (l.tag === 'unasked' || l.tag === 'blocked' ? ' unasked' : '') + '"><span class="c">' + esc(l.where) + '</span><span class="what">' + esc(l.text) + '</span>' +
                (l.tag && tagText[l.tag] ? '<span class="tag">' + tagText[l.tag] + '</span>' : '') + '</div>').join('');
            const refused = (x.refused || []).map(l => '<div class="r"><span class="c">' + esc(l.where) + '</span><span class="what">' + esc(l.text) + '</span><span class="tag">refused</span></div>').join('');
            return '<div class="reaches"><div class="h">' + head + '</div>' + lines + refused + (x.sandbox ? '<div class="sandbox">Sandbox: ' + esc(x.sandbox) + '</div>' : '') + '</div>';
        },
        routineEnd(r) {
            // the closing card of a routine's run (S4): what came out beside its title, the verdict, the comparison
            const bad = r.status === 'failed' || r.status === 'timed_out';
            const title = 'Run ' + esc(r.number) + (r.status === 'failed' ? ' failed' : (r.status === 'timed_out' ? ' timed out' : (r.status === 'empty' ? ' had no data' : ' complete'))) + (r.name ? ' · ' + esc(r.name) : '');
            return '<div class="sp-done' + (bad ? ' warn' : '') + '">' +
                build.head(title, [count(r.results || 0, 'result'), r.compared ? esc(r.moved || r.changed || 0) + ' of ' + esc(r.compared) + ' moved' : '',
                                   r.figures ? count(r.figures, 'figure') : '', esc(fmtSecs(r.elapsed))]) +
                (r.line ? '<div class="rep ' + (r.status === 'reproduced' ? 'ok' : (bad ? 'warn' : '')) + '">' + (r.status === 'reproduced' ? '✓ ' : '') + esc(r.line) + '</div>' : '') +
                (r.comparison_line && r.against != null ? '<div class="rep">against run ' + esc(r.against) + ': ' + esc(r.comparison_line) + '</div>' : '') + '</div>';
        },
        system(text, level) {
            return '<div class="sp-sys' + (level === 'error' ? ' error' : '') + '">' + esc(text) + '</div>';
        },
        cite(kind, ref) {
            // [cell 7] opens the cell, [fig 7] the plots, [D1.17] the Documents view at that unit with the passage a READ
            // returned as its hover text (2026-10-03); [C.417] a passage of the context (docs/CONTEXT_DESIGN.md S2): the
            // hover shows its day, kind and author with the quote - and the original when the quote is a rendering -
            // and the click lands on the READ that quoted it in the Investigation tab (2026-10-14)
            if (kind === 'doc' || kind === 'ctx') {
                const p = unitPassages[ref];
                const fallback = kind === 'doc' ? 'open in the Documents view' : 'a passage of the context: print(CTX.text(\'' + ref + '\')) in a cell';
                const title = p ? (p.where ? p.where + ' — ' : '') + '"' + p.quote + '"' + (p.original ? '\noriginal: "' + p.original + '"' : '') : fallback;
                const open = kind === 'doc' ? "if(typeof documentsOpenUnit==='function')documentsOpenUnit('" + esc(ref) + "')"
                                            : "if(typeof paneOpenPassage==='function')paneOpenPassage('" + esc(ref) + "')";
                return '<span class="cite ' + kind + '" data-unit="' + esc(ref) + '" title="' + esc(title) + '" onclick="' + open + '">' + esc(ref) + '</span>';
            }
            // [cell n] opens the code trace on that number's recipe (2026-10-24, the third way in; the cell's code is a click
            // further, from the trace's panel); the chip hands over itself, so the trace can read the sentence it sits in
            if (kind === 'cell') return '<span class="cite cell" title="How this number was made" onclick="if(typeof paneOpenRecipe===\'function\')paneOpenRecipe(this,' + esc(ref) + ')">cell ' + esc(ref) + '</span>';
            // a web source's number (0337): the chip opens the page in another tab, and its hover names the page. ref: {n,
            // url, title, host}, escaped by build.chip
            if (kind === 'web') return '<a class="cite web" href="' + ref.url + '" target="_blank" rel="noopener noreferrer" title="' + (ref.title ? ref.title + ' — ' : '') + ref.host + '">' + ref.n + '</a>';
            return '<span class="cite ' + kind + '" onclick="if(typeof paneOpenTab===\'function\')paneOpenTab(\'Plots\')">' + kind + ' ' + esc(ref) + '</span>';
        }
    };

    // ------------------------------------------------------------ DOM glue
    let lastStrip = null;          // the last heartbeat, so the strip can be re-rendered
    let liveCard = null;           // the open turn card, while streaming
    let liveRaw = '';              // its content tokens so far
    let hint = null;               // a branch's hint - or, from a token, its choices -, until its card is written: {turn, hint, token}
    let keptFrom = '';             // where a branch's kept turns come from, in words: 'the original', 'branch 2' (branch.js)
    let noteSeen = false;          // the reply reached its structured part
    const TOOL_CALL = /<(?:invoke|function_calls)\b/;     // a tool call in a model's own markup (analyst/session.py, 2026-10-18)

    function pane() { return (typeof liveTargets === 'function') ? liveTargets().stream : document.getElementById('streamOutput'); }
    function ensure() {
        const p = pane();
        if (!p) return null;
        let strip = p.querySelector('.sp-strip');
        if (!strip) {
            // a fresh chain: the pane starts with the strip, the ids line and the stream
            const placeholder = p.querySelector(':scope > div:not([class])');
            if (placeholder && /Ready for your query|New workflow started/.test(placeholder.textContent || '')) placeholder.remove();
            strip = document.createElement('div'); strip.className = 'sp-strip'; strip.style.display = 'none';
            p.appendChild(strip);
            const ids = document.createElement('div'); ids.className = 'sp-ids-slot'; p.appendChild(ids);
            const stream = document.createElement('div'); stream.className = 'sp-stream'; p.appendChild(stream);
        }
        return p;
    }
    function stream() { const p = ensure(); return p ? p.querySelector('.sp-stream') : null; }
    function append(html) {
        const s = stream(); if (!s || !html) return;
        s.insertAdjacentHTML('beforeend', html);
        foldKept(s, keptFrom);           // a turn a branch keeps, or a row under one, goes into the fold
    }
    // A branch's kept turns (0330): the cards it keeps from the run it went on from, with what stands under them - their
    // rows, a search's sources -, stand in one fold over the hint, shut as a finished turn's card is. They go into it as
    // they arrive, and a pane kept from before comes to it when shown again (paneRenew). `from`: where they come from,
    // in words. Returns the fold
    function foldKept(s, from) {
        let fold = s.querySelector(':scope > .sp-kept'), el = fold ? fold.nextElementSibling : s.querySelector(':scope > .sp-turn.kept'), moved = 0;
        const loose = x => !!x && (x.classList.contains('sp-row') || x.classList.contains('sp-pills') || (x.classList.contains('sp-turn') && x.classList.contains('kept')));
        while (loose(el)) {
            if (!fold) { const d = document.createElement('div'); d.innerHTML = build.kept(); fold = d.firstElementChild; s.insertBefore(fold, el); }
            const next = el.nextElementSibling;
            fold.querySelector('.sp-kept-body').appendChild(el);
            el = next; moved++;
        }
        if (fold && (moved || (from && !fold.querySelector('summary .peek').textContent))) keptSays(fold, from);
        return fold;
    }
    // what the fold's row says: which turns, where they come from, and - in the closing card's words - how many cells
    // they ran and how many failed; nothing of cells where none ran
    function keptSays(fold, from) {
        const body = fold.querySelector('.sp-kept-body');
        const ns = Array.from(body.querySelectorAll(':scope > .sp-turn')).map(x => x.getAttribute('data-turn')).filter(n => /^\d+$/.test(n || '')).map(Number);
        const ran = body.querySelectorAll('.sp-row[data-cell]').length, failed = body.querySelectorAll('.sp-row.fail').length;
        fold.querySelector('summary .n').textContent = !ns.length ? 'Turns' : ns.length === 1 ? 'Turn ' + ns[0] : 'Turns ' + Math.min(...ns) + '–' + Math.max(...ns);
        if (from) fold.querySelector('summary .peek').textContent = 'from ' + from;
        fold.querySelector('summary .meta').textContent = ran || failed ? count(ran, 'cell') + (failed ? ' (' + failed + ' failed)' : '') : '';
    }
    // the row a hint was written as before 0330 - "From turn 3" and the words - as today's card
    function renewHints(s) {
        s.querySelectorAll(':scope > .sp-hint').forEach(row => {
            const b = row.querySelector('b');
            if (!b) return;
            const d = document.createElement('div');
            d.innerHTML = build.hint({ turn: (/\d+/.exec(b.textContent) || [''])[0], hint: (row.querySelector('span') || {}).textContent || '' });
            s.insertBefore(d.firstElementChild, row);
            row.remove();
        });
    }

    window.paneAppend = append;          // a row of the page's own in the stream (architect.js: the framing, folded above its run)
    // a branch's pane on screen (branch.js): its kept turns in their fold, which says where they come from
    window.paneFoldKept = function (pane, from) { const s = pane && pane.querySelector('.sp-stream'); return s ? foldKept(s, from) : null; };
    window.paneIds = function (d) {
        const p = ensure(); if (!p) return;
        const slot = p.querySelector('.sp-ids-slot');
        if (slot) slot.innerHTML = build.ids(d);
    };
    function renderStrip(h) {
        const p = ensure(); if (!p) return;
        const strip = p.querySelector('.sp-strip');
        lastStrip = Object.assign({}, lastStrip || {}, h);
        strip.style.display = '';
        strip.innerHTML = build.strip(lastStrip);
        if (lastStrip.of) strip.setAttribute('data-of', lastStrip.of);      // the run's limit of turns, for the page (branch.js: how many are left after a turn)
    }
    window.paneRunStart = function (ev) {
        lastStrip = null;
        Object.keys(unitPassages).forEach(k => delete unitPassages[k]);
        renderStrip({ mode: ev.mode, turn: 0, of: ev.of, spent: 0, dollars: ev.dollars, estimate: '' });
        liveCard = null; liveRaw = ''; noteSeen = false;
        hint = ev.branch && (ev.branch.hint || ev.branch.token) ? { turn: ev.branch.turn, hint: ev.branch.hint, token: ev.branch.token } : null;
        if (ev.branch && window.BranchUI && typeof window.BranchUI.told === 'function') window.BranchUI.told(ev.branch);      // what a branch from a token keeps
        keptFrom = ev.branch && window.BranchUI && typeof window.BranchUI.whose === 'function' ? window.BranchUI.whose(ev.branch.of) : '';
    };
    // the hint's card, once: under the fold of the turns the branch keeps, over its own
    function hinted() { if (hint) { append(hint.token ? build.token(hint) : build.hint(hint)); hint = null; } }
    window.paneHeartbeat = function (h) { renderStrip(h); };
    // a routine's run in the pane (S4): its id line, its strip, its closing card
    window.paneRunIds = function (d) {
        const p = ensure(); if (!p) return;
        const slot = p.querySelector('.sp-ids-slot');
        if (slot) slot.innerHTML = build.runIds(d);
    };
    window.paneRunStrip = function (h) { lastStrip = null; renderStrip(h); liveCard = null; liveRaw = ''; noteSeen = false; };
    window.paneRoutineEnd = function (r) {
        window.paneTurnEnd({ turn: -1 });
        const p = ensure(); if (!p) return;
        if (lastStrip && lastStrip.run != null) renderStrip({ idle: true, estimate: r.comparison_line && r.against != null ? 'run ' + r.against + ' — ' + r.comparison_line : (lastStrip.estimate || '') });
        append(build.routineEnd(r));
    };
    window.paneTurnStart = function (t) {
        window.paneTurnEnd({ turn: -1 });            // a card left open by a lost turn closes quietly
        if (!t.kept) hinted();
        if (typeof t.turn === 'number' && lastStrip) renderStrip({ turn: t.turn });
        // which call of this seat this card is, within the chain (2026-09-10): the prompt button asks the run log
        // for exactly this call, not the seat's first one; cards and log entries are appended in the same order
        const s0 = stream();
        t.call = 1 + (s0 && t.seat ? s0.querySelectorAll('.sp-prompt[data-agent="' + String(t.seat).replace(/"/g, '') + '"]').length : 0);
        append(build.turnStart(t));
        const s = stream(), live = s ? s.querySelectorAll('.sp-turn.live') : [];      // a kept turn's card is in the fold by now
        liveCard = live.length ? live[live.length - 1] : null; liveRaw = ''; noteSeen = false;
    };
    window.paneToken = function (text) {
        if (!liveCard) return false;
        liveRaw += text;
        if (liveCard.classList.contains('quiet')) return true;      // a quiet card (the figures step's code) shows nothing
        if (noteSeen) return true;
        // a marker line written loosely - ###NOTE for ###NOTE### - is the marker, as the reader takes it (_exact_markers in
        // analyst/session.py): three hashes or more, the word in capitals, then hashes or spaces, alone on its line
        const cut = liveRaw.search(/###NOTE###|^[ \t]*#{3,}[ \t]*NOTE[ \t#]*$/m);
        let visible = cut >= 0 ? liveRaw.slice(0, cut) : liveRaw;
        visible = visible.replace(/^\s*(?:###(?:STEP|THINKING)###\s*|#{3,}[ \t]*(?:STEP|THINKING)[ \t#]*(?:\n\s*|$))/, '');      // the step's marker (THINKING until 0104)
        const call = visible.search(TOOL_CALL);
        if (call >= 0) visible = visible.slice(0, call);     // a tool call and its code are no step
        const think = liveCard.querySelector('.sp-think');
        if (think) think.innerHTML = esc(visible) + '<span class="cursor"></span>';
        const peek = liveCard.querySelector('summary .peek');
        if (peek) peek.textContent = firstSentence(visible, 120);
        if (cut >= 0) {
            noteSeen = true;
            const kind = liveCard.querySelector('summary .kind');
            if (kind) kind.textContent = 'writing the note and the next step…';
        }
        return true;
    };
    window.paneThought = function (text) {
        if (!liveCard) return false;
        const body = liveCard.querySelector('.sp-reasoning-body');
        if (body) { body.textContent += text; liveCard.querySelector('.sp-reasoning').classList.add('has'); }
        return true;
    };
    window.paneTurnEnd = function (t) {
        if (!liveCard) return;
        const card = liveCard; liveCard = null;
        if (t.turn === -1) { card.classList.remove('live'); card.classList.add('lost'); card.removeAttribute('open'); return; }
        // a reply with a tool call in it: its step is the one the session read, not the stream (the call and its code);
        // a kept turn streamed nothing here: its step is the one on the record
        ended(card, t, t.kept || TOOL_CALL.test(liveRaw) ? t.thinking || '' : null);
    };
    // A turn's card when its call has ended: shut, on one line - its kind, its first sentence, what it took and cost -
    // with the note and the code folded under it. `said`: its step in words, where the card did not get it as a stream
    function ended(card, t, said) {
        card.classList.remove('live');
        if (said != null) { const th = card.querySelector('.sp-think'); if (th) th.textContent = said; }
        const kind = card.querySelector('summary .kind'); if (kind) kind.textContent = kindLabel(t.kind);
        card.setAttribute('data-kind', t.kind || '');          // a search's look-up goes on its card by it (0339)
        const peek = card.querySelector('summary .peek');
        if (peek) peek.textContent = t.peek || stepSentence(t.thinking, 120) || firstCodeLine(t.code);
        const meta = card.querySelector('summary .meta');
        // a self-review turn keeps its seat and model on the finished card (2026-09-10): the Reviewer's model is visible
        if (meta) meta.textContent = t.kept ? 'kept' : [t.elapsed != null ? fmtSecs(t.elapsed) : '', t.cost != null ? fmtCost(t.cost) : '',
                                                        card.dataset.review === '1' ? (card.dataset.seatModel || '') : ''].filter(Boolean).join(' · ');
        const think = card.querySelector('.sp-think');
        if (think) { const c = think.querySelector('.cursor'); if (c) c.remove(); if (!think.textContent.trim()) think.remove(); }
        const detail = card.querySelector('.sp-detail');
        if (detail) {
            detail.innerHTML = build.turnDetail(t);
            if (window.hljs) detail.querySelectorAll('pre code').forEach(b => { try { window.hljs.highlightElement(b); } catch (e) { /* plain */ } });
        }
        const reasoning = card.querySelector('.sp-reasoning');
        if (reasoning && !reasoning.classList.contains('has')) reasoning.remove();
        card.removeAttribute('open');
    }
    // A call made for a run after it ended (simplify.js: the report in plain language, written when it is asked for):
    // its card, as a turn's is when it has ended, where the run's own cards end - before the rows that stand between the
    // last of them and the closing card: the saved datasets, and the replay's row in a run that made no call after its
    // replay (one made before 0367) - and the run's cost and time raised by the call's where the pane says them: on
    // the closing card and on the strip. `pane`: the run's pane, on screen or as its chain keeps it; `t`: {turn, kind,
    // seat, model, chain_id, elapsed, cost, said: what the call wrote}. A closing card from before the sums rode on it
    // (2026-11-28) keeps the numbers it says
    window.paneLate = function (pane, t) {
        const s = pane.querySelector('.sp-stream'), done = s && s.querySelector(':scope > .sp-done');
        if (!done) return;
        const under = x => !!x && (x.classList.contains('sp-pills') || (x.classList.contains('sp-row') && x.classList.contains('tool')));
        const made = document.createElement('div');
        let at = done;
        while (under(at.previousElementSibling)) at = at.previousElementSibling;
        t.call = 1 + (t.seat ? s.querySelectorAll('.sp-prompt[data-agent="' + String(t.seat).replace(/"/g, '') + '"]').length : 0);
        made.innerHTML = build.turnStart(t);
        ended(s.insertBefore(made.firstElementChild, at), t, t.said || '');
        if (!done.hasAttribute('data-cost')) return;
        const plus = (name, more, places) => Number((Number(done.getAttribute(name)) + Number(more || 0)).toFixed(places));
        const spent = plus('data-cost', t.cost, 6), took = plus('data-secs', t.elapsed, 1), nums = done.querySelector('.head .nums'), strip = pane.querySelector('.sp-strip .spent');
        done.setAttribute('data-cost', spent);
        done.setAttribute('data-secs', took);
        nums.textContent = nums.textContent.split(' · ').slice(0, -2).concat(fmtCost(spent), fmtSecs(took)).join(' · ');
        if (strip) strip.textContent = fmtCost(spent);
    };
    window.paneCell = function (c) { append(build.cell(c)); };
    window.paneSummary = function (text) {
        // the run's call telemetry, kept with the closing card instead of a vanishing popup
        const s = stream(); if (!s || !text) return;
        const done = s.querySelectorAll('.sp-done'); const card = done[done.length - 1];
        const html = '<details class="sp-telemetry"><summary><span class="chev"></span>call telemetry</summary><pre>' + esc(text) + '</pre></details>';
        if (card) card.insertAdjacentHTML('beforeend', html); else append('<div class="sp-done">' + html + '</div>');
    };
    // the passages this chain's READs returned, by unit id: the hover text of a [D1.17] chip in the answer, and
    // the Documents view's read marks. Reset at run start.
    const unitPassages = {};
    window.documentsReadMarks = unitPassages;
    window.paneCite = function (kind, ref) { return build.cite(kind, ref); };
    // [cell n], [fig n], [D1.17] and [C.417] in rendered answer HTML become chips - in the text between tags only, so the
    // stored HTML carries the chips and no later re-render loses them (2026-10-03: a walk at run end had raced the rendering).
    // A passage named by its bare id - "C.39 - written 4 August" - is a chip too when the passage is known (a READ returned
    // it, or the report's cited passages arrived), outside code (2026-10-14: the first live run named every passage so)
    // A web source's number - [3] - is a chip that opens the page where `sources`, the pages the report cites as the host
    // sends them with it ({n, title, url, host}; analyst/sources.py), has a page under that number (0340: the chips had
    // been made from a list read back out of the rendered answer), outside code and outside a link. A link to another
    // site opens in another tab: a click on a source had replaced the app
    window.paneCiteHtml = function (html, sources) {
        html = String(html || '');
        const web = {}; (sources || []).forEach(p => { if (p && p.url) web[p.n] = p; });
        let code = 0, link = 0;
        return html.split(/(<[^>]+>)/).map(seg => {
            if (seg.startsWith('<')) {
                if (/^<(code|pre)\b/i.test(seg)) code++; else if (/^<\/(code|pre)\b/i.test(seg)) code = Math.max(0, code - 1);
                if (/^<a\b/i.test(seg)) { link++; if (/\bhref="https?:/i.test(seg) && !/\btarget=/i.test(seg)) return seg.replace(/>$/, ' target="_blank" rel="noopener noreferrer">'); }
                else if (/^<\/a\b/i.test(seg)) link = Math.max(0, link - 1);
                return seg;
            }
            let out = seg;
            if (!code && !link) out = out.replace(/(?<![\w\]\[])((?:\[\d+\])+)(?![(\[\w])/g, marks => marks.replace(/\[(\d+)\]/g, (m, n) => web[n] ? build.chip(web[n]) : m));
            if (!code) out = out.replace(/(?<![\[\w.])(C\.\d+|D\d+\.\d+)(?![\w\]])(?!\.\d)/g, (m, id) => unitPassages[id] ? build.cite(id.startsWith('C.') ? 'ctx' : 'doc', id) : m);
            return out.replace(/\[(cell|fig)\s*(\d+)\]|\[(D\d+\.\d+)\]|\[(C\.\d+)\]/g, (m, kind, num, unit, passage) =>
                passage ? build.cite('ctx', passage) : (unit ? build.cite('doc', unit) : build.cite(kind, num)));
        }).join('');
    };
    // the report's sources under it (0340): drawn from the same pages, each its number, its title as a link and its site -
    // a title is text, whatever it holds (a title's brackets, escaped for markdown, had been read as a formula)
    window.paneSourcesHtml = function (sources) {
        const pages = (sources || []).filter(p => p && p.url);
        return pages.length ? '<section class="answer-sources"><h2>Sources</h2><ol>' + pages.map(p => '<li>' + build.chip(p) + '<span class="src"><a href="' + esc(p.url) +
            '" target="_blank" rel="noopener noreferrer">' + esc(p.title || p.host || p.url) + '</a><span class="site">' + esc(p.host || '') + '</span></span></li>').join('') + '</ol></section>' : '';
    };
    // the passages the report cites, resolved by the host at report time, so a chip has its hover even when no READ
    // returned the passage (a cell read it); a READ's verified quote is kept where one exists
    window.panePassages = function (d) {
        (d.passages || []).forEach(p => { if (p && p.id && !unitPassages[p.id]) unitPassages[p.id] = { quote: p.quote || '', where: p.where || '', original: p.original || '' }; });
    };
    // the card of the turn that searched (0339): the last turn card in the stream when its search starts and ends - a turn's
    // card closes before its action runs, and a branch's kept search comes right after its kept card
    function searchCard() {
        const s = stream(); if (!s) return null;
        const cards = s.querySelectorAll('.sp-turn:not(.sp-kept)');
        const card = cards.length ? cards[cards.length - 1] : null;
        return card && card.getAttribute('data-kind') === 'search' ? card : null;
    }
    function putFace(card, html) {
        const head = card.querySelector(':scope > summary'); if (!head) return;
        const was = head.querySelector('.sp-face'); if (was) was.remove();
        card.classList.add('search');
        head.insertAdjacentHTML('beforeend', html);
    }
    window.paneLookupStart = function (l) {
        const card = l.kind === 'search' ? searchCard() : null;
        if (card) putFace(card, build.searchFace(l, true));
        else append(build.lookupStart(l));
    };
    window.paneLookup = function (l) {
        (l.passages || []).forEach(p => { if (p && p.id) unitPassages[p.id] = { quote: p.quote || '', where: p.where || '', original: p.original || '' }; });
        const card = l.kind === 'search' ? searchCard() : null;
        if (card) {
            putFace(card, build.searchFace(l));
            const detail = card.querySelector(':scope > .sp-detail');
            if (detail) detail.insertAdjacentHTML('beforeend', build.searchDetail(l));
            return;
        }
        // the pending row this look-up announced itself with goes; the finished row takes its place
        const root = document.getElementById('streamOutput');
        const pend = root && root.querySelectorAll('.sp-row.tool.pending');
        if (pend && pend.length) pend[pend.length - 1].remove();
        append(build.lookup(l));
    };
    window.paneDatasets = function (d) { append(build.datasets(d)); };
    // A closing card kept from before 0313 comes to the shape of today's when its chain is shown again: its title and
    // numbers on one line; no links - the tabs are the way to the answer, and one of the links led nowhere; the code
    // trace's button in the row of what can be done next, with the button next-questions.js had put under the links.
    // The card of a routine's run had links and nothing else to do next: its row goes. A branch kept from before 0330:
    // its kept turns go into their fold, and its hint's row becomes the card
    window.paneRenew = function (pane) {
        if (!pane) return;
        const s = pane.querySelector('.sp-stream');
        if (s) { renewHints(s); foldKept(s, ''); }
        pane.querySelectorAll('.sp-done').forEach(card => {
            const title = card.querySelector('.title'), grid = card.querySelector('.grid'), links = card.querySelector('.links'), under = card.querySelector('.nq-open');
            if (title && grid && title.parentNode === card) {
                const head = document.createElement('div');
                head.className = 'head'; grid.className = 'nums';
                card.insertBefore(head, title); head.appendChild(title); head.appendChild(grid);
            }
            if (!links) return;
            const map = links.querySelector('.sp-codemap'), next = under && under.querySelector('[data-nq="open"]');
            const answered = /^Answer\b/.test((links.querySelector('a') || {}).textContent || '');
            links.innerHTML = map ? build.codemap(map.getAttribute('data-chain')) : '';
            if (next) { next.classList.add('sp-act'); links.insertBefore(next, links.firstElementChild); }
            if (under) under.remove();
            if (answered) links.className = 'acts'; else links.remove();
        });
    };
    window.paneRunEnd = function (r) {
        window.paneTurnEnd({ turn: -1 });
        const p = ensure(); if (!p) return;
        hinted();                                    // a branch that ended before a turn of its own: its hint is said all the same
        if (lastStrip) renderStrip({ turn: r.turns, spent: r.cost != null ? r.cost : lastStrip.spent });
        const ids = p.querySelector('.sp-ids');
        if (r.turn_map && ids) ids.setAttribute('data-branch', '1');      // it has turns to go on from: the mark its Analysis map and its cards' buttons go by (branch.js)
        if (window.BranchUI) window.BranchUI.dress(p);                   // ... and each of them a button on its card
        const strip = p.querySelector('.sp-strip');
        if (strip) { const live = strip.querySelector('.live'); if (live) live.classList.add('idle'); }
        append(build.runEnd(r));
        if (window.NextQuestionsUI) window.NextQuestionsUI.dress(p);      // a finished analysis: the Next questions button on its closing card
        // the same provenance under the answer, where the reader is (2026-09-08)
        const answer = (typeof liveTargets === 'function') ? liveTargets().content.querySelector('#content-answer') : document.getElementById('content-answer');
        if (answer && r.status === 'answered') {
            const body = answer.querySelector('.markdown-content');
            if (body) {
                // the run's best estimate as the page's key figure, above the report
                const est = lastStrip && lastStrip.estimate ? String(lastStrip.estimate).replace(/^best estimate( so far)?:\s*/i, '') : '';
                if (est && !answer.querySelector('.answer-key')) {
                    const key = document.createElement('div'); key.className = 'answer-key';
                    key.innerHTML = '<span class="label">Best estimate</span><span class="value">' + esc(est) + '</span>';
                    const first = body.firstElementChild; const after = first && /^H[12]$/.test(first.tagName) ? first : null;
                    if (after && after.nextSibling) body.insertBefore(key, after.nextSibling); else body.insertBefore(key, body.firstChild);
                }
                // the citation chips are made where the answer is rendered (content-rendering.js, paneCiteHtml)
            }
            let foot = answer.querySelector('.answer-provenance');
            if (!foot) { foot = document.createElement('div'); foot.className = 'answer-provenance'; answer.appendChild(foot); }
            const rep = r.replay_status === 'reproduced' ? 'ok' : (r.replay_status ? 'warn' : '');
            foot.innerHTML = (r.replay_line ? '<span class="' + rep + '">' + (rep === 'ok' ? '✓ ' : '') + esc(r.replay_line) + '</span>' : '') +
                '<span>' + esc(r.cells || 0) + ' cells' + (r.failed ? ', ' + esc(r.failed) + ' failed' : '') + '</span>' +
                (r.plots ? '<span>' + esc(r.plots) + ' figure' + (r.plots === 1 ? '' : 's') + '</span>' : '') +
                '<span>' + fmtCost(r.cost) + ' · ' + esc(fmtSecs(r.seconds)) + '</span>';
        }
    };
    window.paneSystem = function (text, level) { append(build.system(text, level)); };

    // tab helpers the cards call (the right pane's tabs are named as their types)
    window.paneOpenTab = function (name) {
        const tab = Array.from(document.querySelectorAll('.tab, .tab-button, [data-tab]')).find(el => (el.textContent || '').trim().toLowerCase().startsWith(name.toLowerCase()));
        if (tab) tab.click();
    };
    // a [cell n] chip in the report: the code trace on that cell's number. The words before the chip in its block, from
    // the last sentence end, go along so the trace can tell which of the cell's numbers the sentence names; the chain is
    // the one on screen, as the closing card's link has it
    window.paneOpenRecipe = function (el, n) {
        if (!window.CodeMapUI) { window.paneOpenCell(n); return; }                 // a page without the module: the cell, as before
        let before = '';
        try {
            const block = (el.closest && el.closest('p, li, td, th, h1, h2, h3, h4, h5, blockquote, div')) || el.parentNode;
            if (block && typeof document.createRange === 'function') { const r = document.createRange(); r.setStart(block, 0); r.setEndBefore(el); before = r.toString(); }
            else if (block) before = String(block.textContent || '');
        } catch (e) { before = ''; }
        const tail = before.slice(-300);
        let cut = -1, m; const ends = /[.!?;]\s+(?=[A-Z0-9(\[\u201c"\u2212-])/g;     // a sentence end: punctuation, space, then a capital, a digit or a bracket
        while ((m = ends.exec(tail)) !== null) cut = m.index;
        window.CodeMapUI.open(null, { view: 'diagram', cell: n, near: cut >= 0 ? tail.slice(cut + 1) : tail });
    };
    // the cell in the Investigation tab; with `hl` (the code trace's recipe, 2026-10-24: {lines: {cell: [[from, to], ...]},
    // own: {cell: [...]}}) the lines behind the number are lit in every cell of the recipe, the RESULT's own statement
    // strong - bars behind the code, placed by line, so the syntax colouring is untouched; the last lighting is cleared first
    window.paneOpenCell = function (n, hl) {
        window.paneOpenTab('Investigation');
        setTimeout(() => {
            const cellOf = m => Array.from(document.querySelectorAll('.nb-cell-idx')).find(el => (el.textContent || '').replace(/\s/g, '') === 'In[' + m + ']');
            document.querySelectorAll('.nb-hl').forEach(b => b.remove());
            if (hl && hl.lines) Object.keys(hl.lines).forEach(c => paneLightLines(cellOf(c), hl.lines[c], (hl.own || {})[c] || []));
            const head = cellOf(n);
            if (head) head.scrollIntoView({ behavior: 'smooth', block: 'start' });
        }, 150);
    };
    function paneLightLines(head, spans, own) {
        const cell = head && head.closest ? head.closest('.nb-cell') : null;
        const pre = cell && cell.querySelector('pre.nb-code'), code = pre && pre.querySelector('code');
        if (!pre || !code || typeof getComputedStyle !== 'function') return;
        const cs = getComputedStyle(code), pt = parseFloat(cs.paddingTop) || 0, pb = parseFloat(cs.paddingBottom) || 0;
        const count = (code.textContent || '').replace(/\n$/, '').split('\n').length;
        const lh = parseFloat(cs.lineHeight) || ((code.clientHeight - pt - pb) / Math.max(1, count));
        if (!(lh > 0)) return;
        pre.style.position = 'relative';
        const isOwn = (a, b) => (own || []).some(o => o[0] <= a && b <= o[1]);
        (spans || []).forEach(([a, b]) => {
            const bar = document.createElement('div');
            bar.className = 'nb-hl' + (isOwn(a, b) ? ' own' : '');
            bar.style.top = (code.offsetTop + pt + (a - 1) * lh) + 'px'; bar.style.height = ((b - a + 1) * lh) + 'px';
            pre.appendChild(bar);
        });
        (own || []).forEach(([a, b]) => {                    // the RESULT's own statement strong, even inside a wider span
            if ((spans || []).some(([x, y]) => x === a && y === b)) return;
            const bar = document.createElement('div'); bar.className = 'nb-hl own';
            bar.style.top = (code.offsetTop + pt + (a - 1) * lh) + 'px'; bar.style.height = ((b - a + 1) * lh) + 'px';
            pre.appendChild(bar);
        });
    }
    // a [C.417] chip: the Investigation tab at the READ whose digest quoted that passage (its step carries the ids it
    // quoted as data-units), opened and scrolled into view
    window.paneOpenPassage = function (ref) {
        window.paneOpenTab('Investigation');
        setTimeout(() => {
            const step = Array.from(document.querySelectorAll('.nb-step.nb-read')).find(el => (' ' + (el.getAttribute('data-units') || '') + ' ').indexOf(' ' + ref + ' ') >= 0);
            if (!step) return;
            step.open = true;
            step.scrollIntoView({ behavior: 'smooth', block: 'start' });
        }, 150);
    };

    // exposed for tests
    window.__paneBuild = build;
})();
