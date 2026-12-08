// code-map.js - the code trace's modal (docs/CODEMAP_DESIGN.md; 2026-10-20; the code map until 2.9 - the names in the
// code keep that word, and the notes here say "the map" of what the modal draws): how one chain got from its data to its
// numbers, drawn from the view the server built when the chain ended (analyst/codemap) and serves at
// GET /code_map/<thread_id>/<chain_id>. Two views: Steps (one row per cell, the inputs as lanes, what came out) and the
// Recipe diagram (the data, the tables and values the code made, the number); a side panel with the chain's summary, a
// result's recipe or a step's detail. Where the chain's steps were put into plain words when it ended (analyst/plain.py,
// 2026-11-28; the route sends them beside the map), a row says what its step did and what it showed in those words - two
// lines, each under its label, in the wide column; the right column is what the step recorded - and the analyst's own
// are in the step's panel. The map follows the top bar's chain navigator while it is open (onChain), and
// opening another chain from inside it moves the app there. Markup is built here on the app's own grammar (ui-*);
// the rules are in dialogs.css under #codeMapModal. The map's content comes from the server (analyst/codemap/words.py);
// the modal's own words sit in WORDS below. Nothing here reaches a prompt.
//
// Ways in: the closing card's "Code trace" button and a report's [cell n] (stream-pane.js), and the same words on a cell's
// header in the Investigation tab (analyst/render.py); a chain's box on the Workflow map had them until 0330. window.CodeMapUI = { initialize, open, close, onChain, build }.

(function () {
    'use strict';

    // ------------------------------------------------------------ the modal's own words (British spelling, as the app)
    const WORDS = {
        title: 'Code trace',
        views: [['steps', 'Steps'], ['diagram', 'Recipe diagram']],
        legendSteps: [['read', 'reads the data here'], ['via', 'uses it through an earlier step'], ['recorded', 'result recorded'], ['replaced', 'replaced'], ['empty', 'came out empty'], ['printed', 'cited printout']],
        legendDiagram: [['in', 'data the chain was given'], ['table', 'a table or values the code made'], ['estimate', 'a calculation'], ['result', 'the result']],
        colStep: 'Step', colWhat: 'What the step did, in the analyst\'s words', colOut: 'What came out',
        // a chain whose steps are in plain words (2026-11-28): the two columns' heads, the labels of a step's two lines, and who wrote them
        colPlain: 'What the step did, and what it showed', colRecorded: 'What it recorded', did: 'Did', showed: 'Showed',
        plainNote: 'The lines under Did and Showed were written by a model from each step\'s own record. A number in them is one the step printed: a sentence with any other number is left out. '
            + 'Where nothing of what a step did was left, Did has the analyst\'s own words. Click a step for those words.',
        own: 'In the analyst\'s own words',
        noLanes: 'No data attached: the numbers are made in the code',
        loading: 'Loading the trace…',
        error: 'The code trace could not be built for this chain.',
        running: 'The code trace is built when this chain ends.',
        unfinished: 'No code trace: this chain ended without an answer.',
        unreachable: 'The code trace could not be read.',
        notMapped: 'Not traced: the code could not be read',
        notTraced: 'Not traced: how this was made could not be followed',
        sizes: 'Table sizes were not recorded for this chain (an older run).',
        howNot: 'The trace shows how this number was made, not whether it is right.',
        howToRead: 'Each row is one step of the analysis, one cell of code, in the order it ran. The columns on the left are the data this chain was given; a dot means the step used it. Click a result to see how it was made, or a step to see what it built.',
        diagramHint: 'Read it top to bottom: the data the chain was given, the tables and values the code made from it, then the number or figure. Click a box to see its step.',
        zoom: { group: 'Zoom', out: 'Zoom out', in: 'Zoom in', fit: 'Fit to the frame' },
        noDiagram: 'Nothing to draw: this chain recorded no RESULT line and drew no figure, so no number has a recipe. ',
        noDiagramPrinted: 'Its answer is only printed, in cell {n}; the Steps view shows that step.',
        noDiagramSteps: 'The Steps view shows what each step did.',
        rolledBack: 'Rolled back',
        // a branch (2.9): the header's words, the mark of a step it kept of the run it went on from, and of a kept cell that
        // printed something else when it was run again - the left pane's words
        branchFrom: 'branch from turn {n}', branchAtToken: 'branch from turn {n}, at a token', kept: 'kept', keptChanged: 'changed', keptAgain: 'run again: output changed',
        notRun: 'Not run', restricted: 'restricted operation ({w})',                 // a cell the executor refused before it ran (2026-10-28)
        reaches: { h: 'Reaches outside the data', none: 'None: no cell reached outside the data.', notRecorded: 'Not recorded: the executor that ran this chain predates the record.',
                   asked: 'the question named it', unasked: 'not asked for', blocked: 'refused by the kernel', refused: 'refused', sandbox: 'Sandbox: ', attempt: 'attempt' },
        reportBand: 'The report is written here. The figures cell follows.',
        role: { carries: 'Carries data forward', results: 'Records results', evidence: 'Printed what the report cites', printed: 'Printed only: not used later or cited by the report', figures: 'Draws the figures' },
        note: { figures: '{n} figure{s} drawn after the report', evidence: 'Printed what the report cites', carries: 'Carried forward to {n} later step{s}', printed: 'Printed only: not used later or cited by the report' },
        tips: { 'read': 'Reads one of the files the chain was given.', 'compute': 'Makes numbers in the code; no data file is read.', 'filter': 'Keeps only the rows that match a condition.',
                'add columns': 'Adds new columns computed from the others.', 'join': 'Lines up two tables on a shared column.', 'pivot': 'Turns rows into a grid.', 'group': 'Collapses rows into one row per group.',
                'bootstrap': 'Re-draws the rows many times to see how far the number could move.', 'Spearman': 'Do the two measures rise and fall together?', 'linear regression': 'The best straight line through the points.',
                'RESULT': 'Records a number for the report.', 'figure': 'Draws a figure.', 'print': 'Prints a table or values to read.' },
        methods: ['Spearman', 'bootstrap', 'linear regression', 'Wilson interval', 'Pearson', 't-test', 'Mann-Whitney'],
        status: { recorded: 'recorded', corrected: 'replaced by cell {n}', nan: 'came out empty', printed: 'printed only', figure: 'figure' },
        panel: { summaryHow: 'How to read it', summaryData: 'Data this chain used', summaryChecks: 'Worth checking', summaryNumbers: 'In numbers',
                 nothingFlagged: 'Nothing flagged: every input was used, nothing was typed into the code, and every result was recorded.',
                 noCodeData: 'No code ran, so no data was used.', noData: 'No data attached: every number is made in the code.',
                 number: 'How this number was made', printout: 'How this printout was made', figure: 'How this figure was made', step: 'Step', figuresStep: 'Figures step',
                 madeFrom: 'Made from', nothingOutside: 'Nothing from outside: every value is made in the code.', inOrder: 'How it was made, in order',
                 copy: 'a copy, or a value read off it', params: 'Window and settings it depends on', typed: 'typed into the code, not read from the data',
                 choices: 'Choices written into the code', patterns: 'Word lists that decide what counts', restsOn: 'Rests on cell', openNb: 'Open in the notebook',
                 showDiagram: 'Recipe diagram', showSteps: 'Show in the steps',
                 printedLabel: 'Printed in cell {n}, and the report cites it. It is not recorded as a RESULT line.',
                 figureLabel: 'Drawn after the report. The recipe is the data drawn; numbers written on the figure are left out.',
                 plain: 'In plain words', why: 'Why, in the analyst\'s words', uses: 'Uses', builds: 'Tables and numbers it made', figs: 'Figures it drew', printed: 'Printed',
                 printoutLink: 'The report cites this printout · see how it was made', results: 'Results it recorded', usedBy: 'Later steps that use it', lines: '{n} lines of code',
                 seeHow: 'see how it was made', openMap: 'open {chain}\'s trace', fromChain: 'from {chain}, cell {cells}: {names}', fromCell: 'from cell {cell}: {names}',
                 colsNotNamed: 'columns not named in the code', usedThrough: 'used through {chain}', allColumns: 'all {n} columns: ', someColumns: '{u} of {n} columns: ' },
        counts: { steps: 'steps', failed: 'failed attempts', inputs: 'inputs used', recorded: 'results recorded', replaced: 'replaced', empty: 'came out empty' },
        earlier: 'an earlier chain',
        picker: 'Recipe of', pickPrinted: 'Printed, cell {n} · {short}', pickFigure: '{name}, cell {n}',
        lane: { loaded: 'loaded, not used', unused: 'not used', chainTip: 'What {chain} made and this chain reuses: {names}. Opens {chain}\'s trace.', uses: 'Uses: ', notUsed: 'Not used: ', through: ', used through {chain}' },
        diagramNode: { given: 'data the chain was given', madeBy: 'what {chain} made', result: 'RESULT · cell {n}', printed: 'PRINTED · cell {n}', figure: 'FIGURE · cell {n}', opens: ': opens {chain}\'s trace' },
        rowSub: { turn: 'turn {n}', afterReport: 'after report', cell: 'Cell {n}', fig: 'Fig {n}', turnFailed: 'Turn {n}', failed: 'Failed' },
        dot: { read: 'reads {name} here', via: 'uses {name} through an earlier step' },
        band: { review: 'Review after turn {n} · {v}', final: 'Review of the report · {v}', report: 'Turn {n} · report', hint: 'Hint · after turn {n}' },
        replacedBy: 'replaced by cell {n} · ',
        printedChip: 'printed', printedTip: 'Printed in cell {n}, and the report cites it. Click to see how it was made.',
        figureChip: 'figure', figureChipN: 'figure {n}', figureTip: ' Click to see how it was made.',
        figureName: 'Figure', figureOf: 'Figure {n} of {of}'
    };

    function esc(s) {
        return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
    }
    function fill(t, vars) {
        return String(t).replace(/\{(\w+)\}/g, (m, k) => (vars && k in vars) ? String(vars[k]) : m);
    }
    function plural(n) { return n === 1 ? '' : 's'; }
    function list(xs) {
        return xs.length > 6 ? xs.slice(0, 5).join(', ') + ' and ' + (xs.length - 5) + ' more' : xs.join(', ');
    }
    function cap(t) {
        const s = (t || '').split(/[:;—–(]| \| /)[0].replace(/,\s*$/, '').trim();
        return s.length > 64 ? s.slice(0, 63).replace(/\s+\S*$/, '') + '…' : s;
    }
    function cut(s, n) { s = String(s || ''); return s.length > n ? s.slice(0, n - 1).replace(/\s+\S*$/, '') + '…' : s; }

    // ------------------------------------------------------------ a [cell n] citation in the report (the third way in, 2026-10-24)
    // The cell's one recorded number opens its recipe; of several, the one the sentence names (a number in the sentence
    // equals the estimate or an end of its interval, allowing for the report's rounding); otherwise the Steps view at
    // the cell's row, its chips a click away.
    function numbersIn(s) {
        const out = [];
        String(s || '').replace(/\[(?:cell|fig)\s*\d+\]/g, ' ').replace(/[\u2212\u2013]/g, '-').replace(/(?<![\w.])[+-]?\d[\d,]*(?:\.\d+)?(?![\w])/g, m => { out.push(m.replace(/,/g, '')); return m; });
        return out;
    }
    function sameNumber(said, exact) {
        const a = Math.abs(parseFloat(said)), b = Math.abs(parseFloat(exact));
        if (isNaN(a) || isNaN(b)) return false;
        const dec = (said.split('.')[1] || '').length;
        return a === b || Math.abs(Math.round(b * Math.pow(10, dec)) / Math.pow(10, dec) - a) < 1e-9;
    }
    function citeTarget(view, cell, near) {
        const rs = Object.keys(view.results || {}).map(k => view.results[k]).filter(r => r.kind === 'result' && r.cell === cell && view.diagrams && view.diagrams[r.id]);
        if (rs.length === 1) return { sel: { t: 'r', id: rs[0].id }, view: 'diagram' };
        if (rs.length > 1) {
            const said = numbersIn(near);
            const hit = rs.filter(r => numbersIn((r.estimate || '') + ' ' + (r.interval || '')).some(x => said.some(n => sameNumber(n, x))));
            if (hit.length === 1) return { sel: { t: 'r', id: hit[0].id }, view: 'diagram' };
        }
        return { sel: { t: 's', id: cell }, view: 'steps' };
    }

    // ------------------------------------------------------------ chain references (blueprint 8.6): the navigator numbers chains
    // The number is the one the arrows show: they count analyses, and a branch has its analysis's number (branch.js)
    function chainNumber(id) {
        const rs = (typeof responses !== 'undefined' && Array.isArray(responses)) ? responses : [];
        const entry = rs.find(r => r && String(r.chain_id) === String(id));
        if (!entry) return 0;
        return window.BranchUI ? window.BranchUI.place(entry).i : 1 + rs.indexOf(entry);
    }
    function ctxOf(view, built) {
        const titles = (view && view.titles) || {};
        return { titles, built: built || 'end', number: chainNumber, chainId: String(st.chainId || (view ? (view.chain_id || view.id || '') : '')) };
    }
    // a reference as words: "chain n", or "an earlier chain" when the navigator does not hold it
    function chainWords(id, ctx) {
        const n = ctx.number(id);
        return n ? 'chain ' + n : WORDS.earlier;
    }
    // a reference as markup: a link that opens the chain's map (at a cell when given), or plain words with the question as the tooltip
    function chainRef(id, ctx, cell) {
        const n = ctx.number(id);
        if (!n) return '<span class="cm-chain-earlier" title="' + esc(ctx.titles[id] || '') + '">' + WORDS.earlier + '</span>';
        return '<a href="#" class="cm-chain" data-act="open-chain" data-chain="' + esc(id) + '"' + (cell ? ' data-cell="' + esc(cell) + '"' : '') + ' title="' + esc(ctx.titles[id] || '') + '">chain ' + n + '</a>';
    }
    // text from the server with its {chain:<id>} tokens rendered: as links (html) or as words (plain)
    function text(s, ctx) {
        return esc(s).replace(/\{chain:(\w+)\}/g, (m, id) => chainRef(id, ctx));
    }
    function plain(s, ctx) {
        return String(s == null ? '' : s).replace(/\{chain:(\w+)\}/g, (m, id) => chainWords(id, ctx));
    }
    const chainOfInput = i => (i && i.kind === 'chain') ? String(i.chain) : null;

    // ------------------------------------------------------------ the recipe diagram's layout (blueprint 8.8): dagre, inputs on top
    const SIZE = { input: [190, 46], result: [264, 56], box: [264, 90] };   // wider boxes, three lines of a step (2026-10-21)
    function sizeOf(n) { return SIZE[n.kind === 'input' ? 'input' : (n.kind === 'result' ? 'result' : 'box')]; }
    // one column, in the order given: without a layout library, or when it fails
    function column(diag) {
        const nodes = (diag && diag.nodes) || [], edges = (diag && diag.edges) || [];
        const pos = {};
        let y = 0, w = 0;
        nodes.forEach(n => { const s = sizeOf(n); pos[n.id] = { x: 0, y, w: s[0], h: s[1] }; y += s[1] + 38; w = Math.max(w, s[0]); });
        return { w, h: Math.max(0, y - 38), nodes: nodes.map(n => Object.assign({}, n, pos[n.id])), paths: edges.map(e => straight(pos[e[0]], pos[e[1]])).filter(Boolean) };
    }
    function layout(diag) {
        const D = (typeof dagre !== 'undefined') ? dagre : ((typeof window !== 'undefined' && window.dagre) ? window.dagre : null);
        const nodes = (diag && diag.nodes) || [], edges = (diag && diag.edges) || [];
        const pos = {};
        if (!D || !D.graphlib) return column(diag);
        const g = new D.graphlib.Graph();
        g.setGraph({ rankdir: 'TB', nodesep: 28, ranksep: 38, marginx: 0, marginy: 0 });
        g.setDefaultEdgeLabel(() => ({}));
        nodes.forEach(n => { const s = sizeOf(n); g.setNode(n.id, { width: s[0], height: s[1] }); });
        edges.forEach(e => { if (e[0] !== e[1]) g.setEdge(e[0], e[1], {}); });
        // a hidden root above every input, so the inputs sit on the top row whatever they feed; not drawn
        const ins = nodes.filter(n => n.kind === 'input');
        if (ins.length) { g.setNode('__root', { width: 1, height: 1 }); ins.forEach(n => g.setEdge('__root', n.id, { weight: 100 })); }
        try { D.layout(g); } catch (e) { return column(diag); }
        let minX = Infinity, minY = Infinity, maxX = 0, maxY = 0;
        nodes.forEach(n => { const v = g.node(n.id) || { x: 0, y: 0 }; const s = sizeOf(n); pos[n.id] = { x: (v.x || 0) - s[0] / 2, y: (v.y || 0) - s[1] / 2, w: s[0], h: s[1] }; minX = Math.min(minX, pos[n.id].x); minY = Math.min(minY, pos[n.id].y); });
        if (!isFinite(minX)) { minX = 0; minY = 0; }
        nodes.forEach(n => { const p = pos[n.id]; p.x = Math.round(p.x - minX); p.y = Math.round(p.y - minY); maxX = Math.max(maxX, p.x + p.w); maxY = Math.max(maxY, p.y + p.h); });
        const paths = edges.map(e => {
            if (e[0] === e[1]) return '';
            const lab = g.edge(e[0], e[1]) || {};
            const pts = (lab.points || []).map(p => ({ x: p.x - minX, y: p.y - minY }));
            if (pts.length >= 2) return 'M' + pts.map(p => p.x.toFixed(1) + ' ' + p.y.toFixed(1)).join(' L');
            return straight(pos[e[0]], pos[e[1]]);          // the harness's stand-in gives no points: centre to centre
        }).filter(Boolean);
        return { w: Math.ceil(maxX), h: Math.ceil(maxY), nodes: nodes.map(n => Object.assign({}, n, pos[n.id])), paths };
    }
    function straight(a, b) {
        if (!a || !b) return '';
        return 'M' + (a.x + a.w / 2).toFixed(1) + ' ' + (a.y + a.h).toFixed(1) + ' L' + (b.x + b.w / 2).toFixed(1) + ' ' + b.y.toFixed(1);
    }

    // ------------------------------------------------------------ builders (pure: return HTML; tests read them)
    const build = {
        shell() {
            return '<div class="ui-dlg cm-dlg" role="dialog" aria-modal="true" aria-label="Code trace">' +
                '<div class="ui-dlg-h cm-head"></div>' +
                '<div class="ui-dlg-b cm-body"><div class="cm-map"></div><div class="cm-panel"></div></div></div>';
        },
        // the header: the title, the chain's number, its path, the facts; the title and question;
        // on the right the view switch, the close, and the legend of the view shown
        header(view, ctx, st) {
            const n = ctx.chainId ? ctx.number(ctx.chainId) : 0;
            const path = (view && view.path) || [];
            const pathHtml = path.length > 1 ? '<span class="cm-path"><span class="k">path</span>' + path.map((id, i) => {
                const here = String(id) === ctx.chainId;
                const num = ctx.number(id);
                const t = (view.pathTitles || {})[id] || ctx.titles[id] || '';
                const lab = num ? String(num) : '?';
                return (here ? '<b class="cm-path-here" title="' + esc(t) + '">' + lab + '</b>'
                    : (num ? '<a href="#" class="cm-chain" data-act="open-chain" data-chain="' + esc(id) + '" title="' + esc(t) + '">' + lab + '</a>' : '<span class="cm-chain-earlier" title="' + esc(t) + '">?</span>'))
                    + (i < path.length - 1 ? '<span class="arr">→</span>' : '');
            }).join('') + '</span>' : '';
            // the facts (mode, turns, cells, RESULT lines); how the map was built rides as data, not words (2026-10-21)
            const facts = view && !st.state && view.meta ? '<span class="cm-facts" data-built="' + esc(ctx.built) + '">' + esc(view.meta) + '</span>' : '';
            const q = view && view.question ? 'Question: ' + cut(view.question, 230) : '';
            const legend = view && !view.nocode && !st.state ? (st.view === 'diagram'
                ? '<div class="cm-legend">' + WORDS.legendDiagram.map(l => '<span><i class="cm-lg cm-lg-' + l[0] + '"></i>' + esc(l[1]) + '</span>').join('') + '</div>'
                : '<div class="cm-legend">' + WORDS.legendSteps.map(l => '<span><i class="cm-lg cm-lg-' + l[0] + '"></i>' + esc(l[1]) + '</span>').join('') + '</div>') : '';
            return '<div class="cm-head-l"><div class="cm-head-line"><span class="title">' + WORDS.title + '</span>' +
                (n ? '<span class="cm-chain-no">chain ' + n + '</span>' : (ctx.chainId ? '<span class="cm-chain-no">' + WORDS.earlier + '</span>' : '')) +
                (view && view.branch ? '<span class="cm-branch">' + esc(view.branch.token ? fill(WORDS.branchAtToken, { n: view.branch.turn + 1 }) : fill(WORDS.branchFrom, { n: view.branch.turn })) + '</span>' : '') + pathHtml +
                facts + '</div>' +
                (view && view.title ? '<div class="cm-title">' + esc(view.title) + '</div>' : '') +
                (q ? '<div class="cm-question">' + esc(q) + '</div>' : '') + '</div>' +
                '<div class="cm-head-r"><div class="cm-head-tools"><div class="cm-switch" role="group" aria-label="View">' +
                WORDS.views.map(v => '<button data-act="view" data-view="' + v[0] + '" aria-pressed="' + (st.view === v[0] ? 'true' : 'false') + '"' + (view && view.nocode ? ' disabled' : '') + '>' + v[1] + '</button>').join('') +
                '</div><button class="x" data-act="close" aria-label="Close the code trace">×</button></div>' + legend + '</div>';
        },
        state(kind) {
            const t = { loading: WORDS.loading, error: WORDS.error, running: WORDS.running, unfinished: WORDS.unfinished, unreachable: WORDS.unreachable }[kind] || WORDS.error;
            return '<div class="cm-state cm-state-' + esc(kind) + '">' + esc(t) + '</div>';
        },
        nocode(view, ctx) {
            return '<div class="cm-nocode">' + text(view.nocodeText || '', ctx) + '</div>';
        },
        // ---- the Steps view
        lanesWidth(view) { const n = (view.inputs || []).length; return n ? n * 34 : 112; },
        // the grid of the head and of every row. A chain whose steps are in plain words gives the width to the column
        // of the words: what a step recorded takes under a third of it, between 300 and 460 px (0367 kept the 460 px on
        // every screen, and the words stood in what was left)
        cols(view) { return '70px ' + build.lanesWidth(view) + 'px minmax(0, 1fr) ' + (build.plainly(view) ? 'clamp(300px, 30%, 460px)' : '460px'); },
        // whether the chain's steps are in plain words: the route sent lines for it
        plainly(view) { return Object.keys(view.plain || {}).length > 0; },
        laneHead(i, ctx, dim) {
            const used = i.status === 'used' || i.status === 'via';
            const sub = used ? i.cols : (i.status === 'loaded' ? WORDS.lane.loaded : WORDS.lane.unused);
            const cls = 'cm-lane' + (used ? ' used' : (i.status === 'loaded' ? ' loaded' : ' unused')) + (dim ? ' dim' : '');
            if (i.kind === 'chain') {
                const ch = chainOfInput(i);
                const tip = fill(WORDS.lane.chainTip, { chain: chainWords(ch, ctx), names: (i.names || []).join(', ') });
                return '<button class="' + cls + ' chain" data-act="open-chain" data-chain="' + esc(ch) + '" title="' + esc(tip) + '" data-lane="' + esc(i.id) + '">' +
                    '<span class="rot"><span class="name">' + esc(plain(i.name, ctx)) + '</span><span class="sub">' + esc(plain(sub, ctx)) + '</span></span></button>';
            }
            const tip = (i.file || i.name) + (i.detail ? ' (' + i.detail + ')' : '') + (i.status === 'via' ? fill(WORDS.lane.through, { chain: chainWords(i.through, ctx) }) : '') +
                ((i.used_columns || []).length ? '. ' + WORDS.lane.uses + i.used_columns.join(', ') : '') + ((i.unused_columns || []).length ? '. ' + WORDS.lane.notUsed + i.unused_columns.join(', ') : '');
            return '<div class="' + cls + '" title="' + esc(tip) + '" data-lane="' + esc(i.id) + '"><span class="rot"><span class="name">' + esc(i.name) + '</span><span class="sub">' + esc(plain(sub, ctx)) + '</span></span></div>';
        },
        dots(view, marks, laneOn, ctx) {
            const ins = view.inputs || [];
            if (!ins.length) return '<div class="cm-nolane"></div>';
            return ins.map((i, k) => {
                const m = marks ? marks[k] : '';
                const name = ctx ? plain(i.name, ctx) : i.name;
                const words = m === 'read' ? fill(WORDS.dot.read, { name }) : (m === 'via' ? fill(WORDS.dot.via, { name }) : '');
                return '<div class="cm-dot-cell' + (laneOn[k] ? '' : ' dim') + '"' + (words ? ' title="' + esc(words) + '"' : '') + '>' + (m === 'read' ? '<i class="cm-dot read"></i>' : (m === 'via' ? '<i class="cm-dot via"></i>' : '')) + '</div>';
            }).join('');
        },
        resultChip(x, on, ctx) {
            const s = x.status;
            const cls = 'cm-res ' + (s === 'printed' ? 'printed' : (s === 'not computed' ? 'empty' : (s === 'corrected' ? 'replaced' : 'recorded'))) + (on ? ' on' : '');
            const short = s === 'corrected' ? fill(WORDS.replacedBy, { n: x.corrected_by }) + x.short : x.short;
            const tip = s === 'printed' ? fill(WORDS.printedTip, { n: x.cell }) : x.label;
            return '<button class="' + cls + '" data-act="pick-r" data-id="' + esc(x.id) + '" aria-pressed="' + (on ? 'true' : 'false') + '" title="' + esc(tip) + '"><span class="t">' +
                '<span class="est">' + esc(s === 'printed' ? WORDS.printedChip : (x.estimate || '—')) + '</span>' + (x.interval && s !== 'printed' ? '<span class="iv"> (' + esc(x.interval) + ')</span>' : '') +
                ' <span class="short">' + esc(short) + '</span></span></button>';
        },
        figureChip(f, on) {
            return '<button class="cm-res figure' + (on ? ' on' : '') + '" data-act="pick-r" data-id="' + esc(f.id) + '" aria-pressed="' + (on ? 'true' : 'false') + '" title="' + esc((f.caption || build.figName(f)) + WORDS.figureTip) + '"><span class="t">' +
                '<span class="est">' + esc(f.of > 1 ? fill(WORDS.figureChipN, { n: f.n }) : WORDS.figureChip) + '</span> <span class="short">' + esc(cap(f.caption)) + '</span></span></button>';
        },
        figName(f) { return f.of > 1 ? fill(WORDS.figureOf, { n: f.n, of: f.of }) : WORDS.figureName; },
        figsOf(view, n) { const figs = view.figures || {}; return Object.keys(figs).filter(k => figs[k].cell === n); },
        chips(row) {
            return (row.chips || []).map(t => {
                const cls = WORDS.methods.indexOf(t) >= 0 ? ' method' : (t === 'RESULT' ? ' result' : '');
                return '<span class="cm-chip' + cls + '"' + (WORDS.tips[t] ? ' title="' + esc(WORDS.tips[t]) + '"' : '') + '>' + esc(t) + '</span>';
            }).join('');
        },
        // a step's lines as the route sent them - {did, showed}, either '' where nothing of it held -: a cell by its number,
        // an attempt that did not run through by its turn (analyst/plain.py names them so); {} for a step without lines
        linesOf(view, r) {
            return (view.plain || {})[r.type === 'step' ? 'cell ' + r.cell : 'turn ' + r.turn] || {};
        },
        // a row's step in plain words, in a chain that has them: what it did - the analyst's own sentence where nothing of
        // the line held, or the step has none (own; 2026-11-29: its row stood bare) - and what it showed, '' for nothing
        plainOf(view, r) {
            const p = build.linesOf(view, r);
            if (!build.plainly(view) || !(p.did || r.purpose)) return null;
            return { did: p.did || r.purpose, showed: p.showed || '', own: !p.did };
        },
        // the lines, each under its label: what the step did, what it showed - where it showed something
        plainLines(p) {
            return '<span class="cm-lines"><span class="l">' + WORDS.did + '</span><span class="cm-did' + (p.own ? ' own" title="' + esc(WORDS.own) : '') + '">' + esc(p.did) + '</span>' +
                (p.showed ? '<span class="l">' + WORDS.showed + '</span><span class="cm-showed">' + esc(p.showed) + '</span>' : '') + '</span>';
        },
        // under a step's turn: kept, where a branch kept it of the run it went on from - and changed, where the cell printed
        // something else when it was run again (the column holds a word; the hover and the step's panel say it whole)
        keptSub(r) {
            return r.kept ? '<div class="sub">' + WORDS.kept + '</div>' + (r.kept === 'differs' ? '<div class="sub" title="' + esc(WORDS.keptAgain) + '">' + WORDS.keptChanged + '</div>' : '') : '';
        },
        row(view, r, ctx, sel, focus) {
            const cols = build.cols(view);
            const ins = view.inputs || [];
            const laneOn = ins.map(i => !focus.inputs || focus.inputs.indexOf(i.name) >= 0);
            const said = build.plainOf(view, r);
            if (r.type === 'step') {
                const s = view.steps[String(r.cell)] || {};
                const inFocus = !focus.cells || focus.cells.indexOf(r.cell) >= 0;
                const marked = (sel && sel.t === 's' && sel.id === r.cell) || (focus.recipe && focus.recipe.cells.indexOf(r.cell) >= 0);
                const resHtml = [];
                (r.results || []).forEach(rid => { const x = view.results[rid]; if (x) resHtml.push(build.resultChip(x, !!(sel && sel.t === 'r' && sel.id === rid), ctx)); });
                if (r.printout && view.results[r.printout]) resHtml.push(build.resultChip(view.results[r.printout], !!(sel && sel.t === 'r' && sel.id === r.printout), ctx));
                build.figsOf(view, r.cell).forEach(k => resHtml.push(build.figureChip(view.figures[k], !!(sel && sel.t === 'r' && sel.id === k))));
                let note = '';
                if (r.mapped === false) note = WORDS.notMapped;
                else if (!resHtml.length) {
                    const nUsed = (s.used_by || []).length;
                    const nFig = (s.builds || []).filter(b => b.kind === 'figure').length || 1;
                    if (r.figures) note = fill(WORDS.note.figures, { n: nFig, s: plural(nFig) });
                    else if (s.role === 'evidence') note = WORDS.note.evidence;
                    else if (s.role === 'carries') note = fill(WORDS.note.carries, { n: nUsed, s: plural(nUsed) });
                    else if (s.role === 'printed') note = WORDS.note.printed;
                }
                return '<div class="cm-row step' + (inFocus ? '' : ' faded') + (marked ? ' marked' : '') + '" style="grid-template-columns: ' + cols + '" data-cell="' + esc(r.cell) + '">' +
                    '<div class="cm-cell"><button class="cm-cell-no" data-act="pick-s" data-cell="' + esc(r.cell) + '" aria-label="' + (r.figures ? 'Figures cell ' : 'Cell ') + esc(r.cell) + '">' + esc(fill(r.figures ? WORDS.rowSub.fig : WORDS.rowSub.cell, { n: r.cell })) + '</button>' +
                    '<div class="sub">' + esc(r.figures ? WORDS.rowSub.afterReport : (r.turn ? fill(WORDS.rowSub.turn, { n: r.turn }) : '')) + '</div>' + build.keptSub(r) + '</div>' +
                    '<div class="cm-dots">' + build.dots(view, r.lanes, laneOn, ctx) + '</div>' +
                    '<div class="cm-what' + (said ? ' plain' : '') + '">' +
                    (said ? '<button class="cm-plain" data-act="pick-s" data-cell="' + esc(r.cell) + '">' + build.plainLines(said) + '</button>'
                        : '<button class="cm-purpose" data-act="pick-s" data-cell="' + esc(r.cell) + '" title="' + esc(r.purpose) + '"><span>' + esc(r.purpose) + '</span></button>') +
                    '<div class="cm-chips">' + build.chips(r) + build.reachChip(r) + '</div></div>' +
                    '<div class="cm-out">' + resHtml.join('') + (note ? '<span class="cm-note">' + esc(note) + '</span>' : '') + '</div></div>';
            }
            if (r.type === 'failed' && r.refused) {
                // a cell the executor refused before it ran (2026-10-28): its own state in the kernel's colour, not a failure of the code
                return '<div class="cm-row restricted' + (focus.cells ? ' faded' : '') + '" style="grid-template-columns: ' + cols + '">' +
                    '<div class="cm-cell"><span class="cm-cell-no">' + esc(r.turn ? fill(WORDS.rowSub.turnFailed, { n: r.turn }) : WORDS.notRun) + '</span>' + build.keptSub(r) + '</div>' +
                    '<div class="cm-dots">' + build.dots(view, null, laneOn) + '</div>' +
                    '<div class="cm-restricted-text"><span class="k">' + WORDS.notRun + ' · ' + esc(fill(WORDS.restricted, { w: r.refused })) + '</span>' +
                    (said ? build.plainLines(said) : (r.purpose ? ' · <span>' + esc(r.purpose) + '</span>' : '')) + '</div></div>';
            }
            if (r.type === 'failed') {
                return '<div class="cm-row failed' + (focus.cells ? ' faded' : '') + '" style="grid-template-columns: ' + cols + '">' +
                    '<div class="cm-cell"><span class="cm-cell-no fail">' + esc(r.turn ? fill(WORDS.rowSub.turnFailed, { n: r.turn }) : WORDS.rowSub.failed) + '</span>' + build.keptSub(r) + '</div>' +
                    '<div class="cm-dots">' + build.dots(view, null, laneOn) + '</div>' +
                    '<div class="cm-failed-text"><span class="k">' + WORDS.rolledBack + ' · </span><span class="err">' + esc(r.error) + '</span>' +
                    (said ? build.plainLines(said) : '<br><span>' + esc(r.purpose) + '</span>') + '</div></div>';
            }
            let head = '', t = r.text || '';
            // a hint (a branch, 2.9): what the person said, in the row where they said it - whole, it is theirs
            if (r.type === 'hint') return '<div class="cm-row band hint' + (focus.cells ? ' faded' : '') + '"><span class="k">' + esc(fill(WORDS.band.hint, { n: r.turn })) + '</span><span> · ' + esc(t) + '</span></div>';
            if (r.type === 'review') head = fill(WORDS.band.review, { n: r.turn, v: r.verdict });
            else if (r.type === 'final') head = fill(WORDS.band.final, { v: r.verdict });       // an analysis made before 2026-11-28: the review that followed its report
            else { head = fill(WORDS.band.report, { n: r.turn }); t = WORDS.reportBand; }
            return '<div class="cm-row band' + (focus.cells ? ' faded' : '') + '"><span class="k">' + esc(head) + '</span><span> · ' + esc(t) + '</span></div>';
        },
        steps(view, ctx, sel, focus) {
            const ins = view.inputs || [];
            const laneOn = ins.map(i => !focus.inputs || focus.inputs.indexOf(i.name) >= 0);
            const lanes = ins.length ? ins.map((i, k) => build.laneHead(i, ctx, !laneOn[k])).join('') : '<div class="cm-nolane head">' + WORDS.noLanes + '</div>';
            const minW = 70 + build.lanesWidth(view) + 340 + 460;
            const plainly = build.plainly(view);
            return '<div class="cm-steps" style="min-width: ' + minW + 'px">' +
                '<div class="cm-steps-head" style="grid-template-columns: ' + build.cols(view) + '"><div class="cm-col-h">' + WORDS.colStep + '</div><div class="cm-lanes">' + lanes + '</div>' +
                '<div class="cm-col-h what">' + (plainly ? WORDS.colPlain : WORDS.colWhat) + '</div><div class="cm-col-h out">' + (plainly ? WORDS.colRecorded : WORDS.colOut) + '</div></div>' +
                (view.rows || []).map(r => build.row(view, r, ctx, sel, focus)).join('') + '</div>';
        },
        // ---- the recipe diagram
        pickerLabel(view, k) {
            const figs = view.figures || {};
            if (figs[k]) return fill(WORDS.pickFigure, { name: build.figName(figs[k]), n: figs[k].cell }) + (figs[k].caption ? ' · ' + cap(figs[k].caption) : '');
            const x = view.results[k];
            if (!x) return k;
            if (x.kind === 'printed') return fill(WORDS.pickPrinted, { n: x.cell, short: x.short });
            return (x.estimate || '—') + ' · ' + x.short + (x.status === 'corrected' ? ' (replaced)' : (x.status === 'not computed' ? ' (empty)' : ''))
                + (/\(cell \d+\)$/.test(x.short) ? '' : ' · cell ' + x.cell);        // the short label names the cell itself when that is what tells it apart
        },
        diagram(view, ctx, key, z) {
            z = z || 1;
            const keys = Object.keys(view.diagrams || {});
            if (!keys.length) {
                const printedAt = (view.rows || []).filter(r => r.type === 'step' && r.role === 'evidence').map(r => r.cell);
                return '<div class="cm-nocode">' + WORDS.noDiagram + (printedAt.length ? fill(WORDS.noDiagramPrinted, { n: printedAt[printedAt.length - 1] }) : WORDS.noDiagramSteps) + '</div>';
            }
            const figs = view.figures || {};
            const lay = layout(view.diagrams[key]);
            const isFig = !!figs[key], isPr = !isFig && view.results[key] && view.results[key].kind === 'printed';
            const nodes = lay.nodes.map(n => {
                const isIn = n.kind === 'input', isRes = n.kind === 'result';
                const m = isIn ? String(n.id).match(/^in:chain:(\w+)$/) : null;
                const ch = m ? m[1] : null;
                const style = 'left: ' + n.x + 'px; top: ' + n.y + 'px; width: ' + n.w + 'px; height: ' + n.h + 'px';
                if (isIn) {
                    const tip = plain(n.label, ctx) + (ch ? fill(WORDS.diagramNode.opens, { chain: chainWords(ch, ctx) }) : '');
                    const open = ch && ctx.number(ch) ? ' data-act="open-chain" data-chain="' + esc(ch) + '"' : '';
                    return '<button class="cm-node in' + (ch ? ' chain' : '') + '" style="' + style + '" title="' + esc(tip) + '"' + open + '><span class="label">' + esc(plain(n.label, ctx)) + '</span><span class="sub">' +
                        esc(ch ? fill(WORDS.diagramNode.madeBy, { chain: chainWords(ch, ctx) }) : WORDS.diagramNode.given) + '</span></button>';
                }
                if (isRes) {
                    const names = fill(isFig ? WORDS.diagramNode.figure : (isPr ? WORDS.diagramNode.printed : WORDS.diagramNode.result), { n: n.cell });
                    return '<button class="cm-node result" style="' + style + '" data-act="pick-r" data-id="' + esc(key) + '" title="' + esc(n.label) + '"><span class="label">' + esc(n.label) + '</span><span class="names">' + esc(names) + '</span></button>';
                }
                return '<button class="cm-node ' + esc(n.kind) + '" style="' + style + '" data-act="pick-s" data-cell="' + esc(n.cell) + '" title="' + esc(plain(n.label, ctx) + (n.step ? ': ' + n.step : '')) + '">' +
                    '<span class="label">' + esc(plain(n.label, ctx)) + '</span>' + (n.names ? '<span class="names">' + esc(plain(n.names, ctx)) + ' · cell ' + esc(n.cell) + '</span>' : '') +
                    (n.step ? '<span class="step">' + esc(n.step) + '</span>' : '') + '</button>';
            }).join('');
            const svg = '<svg class="cm-edges" width="' + lay.w + '" height="' + lay.h + '" viewBox="0 0 ' + lay.w + ' ' + lay.h + '"><defs><marker id="cm-arrow" viewBox="0 0 10 7" refX="9" refY="3.5" markerWidth="8" markerHeight="6" orient="auto"><path d="M0 0 L10 3.5 L0 7 z"/></marker></defs>' +
                lay.paths.map(p => '<path d="' + p + '" marker-end="url(#cm-arrow)"/>').join('') + '</svg>';
            // the picker (2026-10-21): a button and a list of its own, so the list always drops below the button (a native
            // select's menu opens wherever the browser puts it) and a long label wraps instead of being cut
            const current = build.pickerLabel(view, key);
            return '<div class="cm-diag-head"><span class="k" id="cmDiagPickLabel">' + WORDS.picker + '</span><div class="cm-pick">' +
                '<button type="button" class="cm-pick-btn" id="cmDiagPick" data-act="pick-open" aria-haspopup="listbox" aria-expanded="false" aria-labelledby="cmDiagPickLabel cmDiagPick" title="' + esc(current) + '">' +
                '<span class="t">' + esc(current) + '</span><span class="caret" aria-hidden="true">▾</span></button>' +
                '<div class="cm-pick-list" role="listbox" aria-labelledby="cmDiagPickLabel">' +
                keys.map(k => '<button type="button" role="option" class="cm-pick-opt' + (k === key ? ' on' : '') + '" data-act="pick-diag" data-id="' + esc(k) + '" aria-selected="' + (k === key ? 'true' : 'false') + '" tabindex="-1">' + esc(build.pickerLabel(view, k)) + '</button>').join('') +
                '</div></div><span class="hint">' + WORDS.diagramHint + '</span>' + build.zoomControls(z) + '</div>' +
                '<div class="cm-diag-wrap"><div class="cm-diag-frame" style="width: ' + Math.round(lay.w * z) + 'px; height: ' + Math.round(lay.h * z) + 'px">' +
                '<div class="cm-diag" style="width: ' + lay.w + 'px; height: ' + lay.h + 'px; transform: scale(' + z + ')">' + svg + nodes + '</div></div></div>';
        },
        // the zoom (2026-10-24), as the Workflow map has it: out, the level, in, fit; Ctrl/Cmd and the wheel as well
        zoomControls(z) {
            const ic = { out: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="5" y1="12" x2="19" y2="12"/></svg>',
                         in: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/></svg>',
                         fit: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 12a9 9 0 1 0 9-9 5 5 0 0 0-4 2"/><polyline points="3 3 3 7 7 7"/></svg>' };
            const btn = (dir, dis) => '<button type="button" class="cm-zoom-btn' + (dir === 'fit' ? ' fit' : '') + '" data-act="zoom" data-dir="' + dir + '" title="' + WORDS.zoom[dir] + '" aria-label="' + WORDS.zoom[dir] + '"' + (dis ? ' disabled' : '') + '>' + ic[dir] + '</button>';
            return '<div class="cm-zoom" role="group" aria-label="' + WORDS.zoom.group + '">' + btn('out', z <= ZOOM.min) + '<span class="cm-zoom-level">' + Math.round(z * 100) + '%</span>' + btn('in', z >= ZOOM.max) + btn('fit', false) + '</div>';
        },
        // ---- the panel
        h(t) { return '<div class="cm-h">' + esc(t) + '</div>'; },
        stepsList(steps) {
            return (steps && steps.length ? steps : [{ text: WORDS.panel.copy }]).map(s => '<div class="cm-step-text">' + esc(s.text) + '</div>' + (s.gloss ? '<div class="cm-gloss">' + esc(s.gloss) + '</div>' : '')).join('');
        },
        reachChip(r) {
            // what the cell touched outside the data, as one chip among the step's (2026-10-28): the kernel's colour unless the question asked for it
            const x = r.reach;
            if (!x || !x.text) return '';
            return '<span class="cm-chip cm-reach-chip' + (x.tag === 'asked' ? ' asked' : '') + '" title="' + esc(x.title || '') + '">' + esc(x.text) + '</span>';
        },
        reaches(view) {
            // the summary's section (2026-10-28): one line per reach with its cell and tag, the refused attempts, the box in one line;
            // a chain that reached nothing says so; a record from before the executor kept one says that
            const x = view.reaches;
            if (!x) return '';
            const lines = (x.lines || []).map(l => {
                const cell = /^cell (\d+)$/.exec(l.where || '');
                const un = l.tag === 'unasked' || l.tag === 'blocked';
                return '<button class="cm-check reach' + (un ? ' unasked' : '') + '"' + (cell ? ' data-act="pick-s" data-cell="' + esc(cell[1]) + '"' : '') + '><i></i><span><span class="cell">' + esc(l.where) + '</span> ' +
                    esc(l.text) + (l.tag && WORDS.reaches[l.tag] ? ' · ' + WORDS.reaches[l.tag] : '') + '</span></button>';
            }).concat((x.refused || []).map(l => '<button class="cm-check reach"><i></i><span><span class="cell">' + esc(l.where) + '</span> ' + esc(l.text) + ' · ' + WORDS.reaches.refused + '</span></button>')).join('');
            const body = lines ? '<div class="cm-checks">' + lines + '</div>' : '<div class="cm-p">' + (x.recorded ? WORDS.reaches.none : WORDS.reaches.notRecorded) + '</div>';
            return '<div>' + build.h(WORDS.reaches.h) + body + (x.sandbox ? '<div class="cm-note">' + WORDS.reaches.sandbox + esc(x.sandbox) + '</div>' : '') + '</div>';
        },
        summary(view, ctx) {
            const ins = view.inputs || [];
            const used = ins.filter(i => i.status === 'used' || i.status === 'via');
            const usedNames = used.map(i => plain(i.name, ctx) + (i.status === 'via' ? ' (' + fill(WORDS.panel.usedThrough, { chain: chainWords(i.through, ctx) }) + ')' : ''));
            let n = { recorded: 0, replaced: 0, empty: 0 };
            Object.keys(view.results || {}).forEach(k => { const x = view.results[k]; if (x.kind === 'printed') return; if (x.status === 'corrected') n.replaced++; else if (x.status === 'not computed') n.empty++; else n.recorded++; });
            const nSteps = (view.rows || []).filter(r => r.type === 'step').length, nFailed = (view.rows || []).filter(r => r.type === 'failed' && !r.refused).length;   // a refused cell is not a failed attempt (2026-10-28)
            const usedLine = view.nocode ? WORDS.panel.noCodeData : (ins.length ? usedNames.length + ' of ' + ins.length + ': ' + usedNames.join(', ') + '.' : WORDS.panel.noData);
            const cols = view.nocode ? '' : used.map(i => {
                let t;
                if (i.kind === 'chain') t = list(i.names || []);
                else {
                    const u = i.used_columns || [], tot = u.length + (i.unused_columns || []).length;
                    t = !u.length ? (i.status === 'via' ? fill(WORDS.panel.usedThrough, { chain: chainWords(i.through, ctx) }) : WORDS.panel.colsNotNamed)
                        : (u.length === tot ? fill(WORDS.panel.allColumns, { n: tot }) : fill(WORDS.panel.someColumns, { u: u.length, n: tot })) + list(u);
                }
                return '<div class="cm-used"><span class="in">' + esc(plain(i.name, ctx)) + '</span> · ' + esc(t) + '</div>';
            }).join('');
            const checks = (view.checks || []).map(k => {
                const ref = k.ref || '';
                let act = '';
                if (k.kind === 'cites' && k.chain) act = 'data-act="open-chain" data-chain="' + esc(k.chain) + '" data-cell="' + esc(k.cell || '') + '"';
                else if (k.kind === 'chain' && k.chain) act = 'data-act="open-chain" data-chain="' + esc(k.chain) + '"';
                else if (/^cell\d+$/.test(ref)) act = 'data-act="pick-s" data-cell="' + esc(ref.slice(4)) + '"';
                else if (/^(r|p)\d+$/.test(ref)) act = 'data-act="pick-r" data-id="' + esc(ref) + '"';
                else if (/^i\d+$/.test(ref)) act = 'data-act="lane" data-lane="' + esc(ref) + '"';
                if ((k.kind === 'cites' || k.kind === 'chain') && k.chain && !ctx.number(k.chain)) act = '';
                return '<button class="cm-check ' + esc(k.kind) + '" ' + act + '><i></i><span>' + text(k.text, ctx) + '</span></button>';
            }).join('');
            const counts = [[nSteps, WORDS.counts.steps], [nFailed, WORDS.counts.failed], [ins.length ? usedNames.length + ' of ' + ins.length : 'none', WORDS.counts.inputs],
                            [n.recorded, WORDS.counts.recorded], [n.replaced, WORDS.counts.replaced], [n.empty, WORDS.counts.empty]];
            return '<div class="cm-pane summary">' +
                (view.nocode ? '' : '<div>' + build.h(WORDS.panel.summaryHow) + '<div class="cm-p">' + WORDS.howToRead + '</div>' +
                    (build.plainly(view) ? '<div class="cm-p">' + WORDS.plainNote + '</div>' : '') + '</div>') +
                '<div>' + build.h(WORDS.panel.summaryData) + '<div class="cm-p">' + esc(usedLine) + '</div>' + cols + '</div>' +
                (view.nocode ? '' : build.reaches(view)) +
                '<div>' + build.h(WORDS.panel.summaryChecks) + (checks ? '<div class="cm-checks">' + checks + '</div>' : '<div class="cm-p">' + WORDS.panel.nothingFlagged + '</div>') + '</div>' +
                (view.nocode ? '' : '<div>' + build.h(WORDS.panel.summaryNumbers) + '<div class="cm-counts">' + counts.map(c => '<div><b>' + esc(c[0]) + '</b><span>' + esc(c[1]) + '</span></div>').join('') + '</div></div>') +
                '</div>';
        },
        recipeItems(rec, ctx) {
            return (rec.items || []).map((it, k) => '<div class="cm-item"><span class="n">' + (k + 1) + '</span><div>' +
                '<button class="cm-item-label" data-act="pick-s" data-cell="' + esc(it.cell) + '">' + esc(plain(it.label, ctx)) + '</button>' +
                '<div class="cm-names">' + esc(plain(it.names, ctx)) + ' · cell ' + esc(it.cell) + (it.shape ? ' · ' + esc(it.shape) : '') + '</div>' + build.stepsList(it.steps) + '</div></div>').join('');
        },
        result(view, ctx, id) {
            const rec = view.recipes[id], figs = view.figures || {}, fig = figs[id] || null, res = view.results[id] || null;
            if (!rec || (!res && !fig)) return build.summary(view, ctx);
            const cell = fig ? fig.cell : res.cell;
            const isPr = !fig && res.kind === 'printed';
            const traced = rec.traced !== false;
            let head;
            if (fig) {
                head = '<div class="cm-big fig">' + esc(build.figName(fig)) + '</div><div class="cm-p">' + esc((fig.caption ? fig.caption + ' ' : '') + WORDS.panel.figureLabel) + '</div><span class="cm-status figure">' + WORDS.status.figure + '</span>';
            } else {
                const sc = res.status === 'not computed' ? 'empty' : (res.status === 'corrected' ? 'replaced' : (isPr ? 'printed' : 'recorded'));
                const stText = isPr ? WORDS.status.printed : (res.status === 'corrected' ? fill(WORDS.status.corrected, { n: res.corrected_by }) : (res.status === 'not computed' ? WORDS.status.nan : WORDS.status.recorded));
                head = '<div class="cm-big ' + sc + '">' + esc(isPr ? (res.lines && res.lines.length ? res.lines : [res.line]).join('\n') : (res.estimate || '—')) + '</div>' +
                    (!isPr && (res.interval || res.unit) ? '<div class="cm-iv">' + esc(res.interval ? (res.interval_name || '95% CI') + ' ' + res.interval + (res.unit ? ' · ' + res.unit : '') : res.unit) + '</div>' : '') +
                    '<div class="cm-p">' + esc(isPr ? fill(WORDS.panel.printedLabel, { n: res.cell }) : res.label) + '</div>' +
                    '<span class="cm-status ' + sc + '">' + esc(stText) + '</span>' + (isPr ? '' : '<div class="cm-hownot">' + WORDS.howNot + '</div>');
            }
            const final = fig ? build.figName(fig).toLowerCase() + ', cell ' + fig.cell : (isPr ? 'printed in cell ' + res.cell : 'RESULT ' + (res.estimate || '—') + (res.interval ? ' (' + res.interval + ')' : ''));
            const seen = {}; const params = [];
            (rec.params || []).forEach(p => { const k = p.name + '=' + p.value; if (seen[k]) return; seen[k] = true; params.push(p); });
            const sizes = view.sizes === false && (rec.items || []).length ? '<div class="cm-note">' + WORDS.sizes + '</div>' : '';
            return '<div class="cm-pane result"><div class="cm-kicker"><span>' + esc(fig ? WORDS.panel.figure : (isPr ? WORDS.panel.printout : WORDS.panel.number)) + ' · cell ' + esc(cell) + '</span><button class="x" data-act="clear" aria-label="Close the recipe">×</button></div>' +
                '<div>' + head + '</div>' +
                (traced ? '<div>' + build.h(WORDS.panel.madeFrom) + '<div class="cm-chips-row">' + ((rec.inputs || []).length ? rec.inputs.map(i => '<span class="cm-in">' + text(i, ctx) + '</span>').join('') : '<span class="cm-p">' + WORDS.panel.nothingOutside + '</span>') + '</div></div>'
                    : '<div class="cm-note">' + WORDS.notTraced + '</div>') +
                '<div>' + build.h(WORDS.panel.inOrder) + '<div class="cm-items">' + build.recipeItems(rec, ctx) + '<div class="cm-item final"><span class="n arrow">→</span><span class="cm-final">' + esc(final) + '</span></div></div></div>' +
                (params.length ? '<div>' + build.h(WORDS.panel.params) + params.map(p => '<div class="cm-param"><span class="v">' + esc(p.value) + '</span><span class="w">' + esc(p.name) + ' · cell ' + esc(p.cell) + '</span>' + (p.typed ? '<span class="cm-typed">' + WORDS.panel.typed + '</span>' : '') + '</div>').join('') + '</div>' : '') +
                ((rec.choices || []).length ? '<div>' + build.h(WORDS.panel.choices) + '<div class="cm-chips-row">' + rec.choices.map(c => '<span class="cm-chip">' + esc(c.text) + '</span>').join('') + '</div></div>' : '') +
                ((rec.patterns || []).length ? '<div>' + build.h(WORDS.panel.patterns) + '<div class="cm-names">' + esc(rec.patterns.map(p => p.name + ' (cell ' + p.cell + ')').join(', ')) + '</div></div>' : '') +
                '<div class="cm-foot"><span>' + esc(WORDS.panel.restsOn + ((rec.cells || []).length === 1 ? ' ' : 's ') + (rec.cells || []).join(', ')) + '</span><span class="cm-foot-btns">' +
                // the other view of the same recipe (2026-10-24): the diagram from the Steps view, the steps from the diagram
                (view.diagrams && view.diagrams[id] ? '<button class="ui-btn sm" data-act="view" data-view="' + (st.view === 'diagram' ? 'steps' : 'diagram') + '">' + (st.view === 'diagram' ? WORDS.panel.showSteps : WORDS.panel.showDiagram) + '</button>' : '') +
                '<button class="ui-btn sm" data-act="open-nb" data-cell="' + esc(cell) + '">' + WORDS.panel.openNb + '</button></span></div>' +
                sizes + '</div>';
        },
        step(view, ctx, n) {
            const s = view.steps[String(n)];
            if (!s) return build.summary(view, ctx);
            const figs = view.figures || {};
            const isFig = s.role === 'figures';
            const takes = (s.takes_chain || []).map(t => {
                const open = ctx.number(t.chain);
                const txt = fill(WORDS.panel.fromChain, { chain: chainWords(t.chain, ctx), cells: (t.cells || []).join(', '), names: (t.names || []).join(', ') }) + (open ? ' · ' + fill(WORDS.panel.openMap, { chain: chainWords(t.chain, ctx) }) : '');
                return '<button class="cm-take chain" ' + (open ? 'data-act="open-chain" data-chain="' + esc(t.chain) + '" data-cell="' + esc((t.cells || [])[0] || '') + '"' : 'disabled') + '>' + esc(txt) + '</button>';
            }).concat((s.takes || []).map(t => '<button class="cm-take" data-act="pick-s" data-cell="' + esc(t.cell) + '">' + esc(fill(WORDS.panel.fromCell, { cell: t.cell, names: (t.names || []).join(', ') })) + '</button>')).join('');
            const inputs = (s.inputs || []).map(i => '<span class="cm-in">' + text(i, ctx) + '</span>').join('');
            const builds = (s.builds || []).filter(b => b.kind !== 'figure').map(b => '<div class="cm-build"><div class="cm-item-label static">' + esc(plain(b.label, ctx)) + '</div><div class="cm-names">' + esc(plain(b.name, ctx)) + (b.shape ? ' · ' + esc(b.shape) : '') + '</div>' + build.stepsList(b.steps) + '</div>').join('');
            const figLinks = build.figsOf(view, n).map(k => '<button class="cm-take chain" data-act="pick-r" data-id="' + esc(k) + '">' + esc(build.figName(figs[k]) + (figs[k].caption ? ' · ' + cap(figs[k].caption) : '') + ' · ' + WORDS.panel.seeHow) + '</button>').join('');
            const results = (s.results || []).map(rid => { const x = view.results[rid]; if (!x) return ''; return '<button class="cm-take ' + (x.status === 'not computed' ? 'empty' : (x.status === 'corrected' ? 'replaced' : '')) + '" data-act="pick-r" data-id="' + esc(rid) + '">' + esc((x.estimate || '—') + (x.interval ? ' (' + x.interval + ')' : '') + ' · ' + x.short) + '</button>'; }).join('');
            const used = (s.used_by || []);
            const said = build.linesOf(view, { type: 'step', cell: s.cell }), saidHtml = [said.did, said.showed].filter(Boolean).map(t => '<div class="cm-p">' + esc(t) + '</div>').join('');
            return '<div class="cm-pane step"><div class="cm-kicker"><span>' + (isFig ? WORDS.panel.figuresStep : WORDS.panel.step) + '</span><button class="x" data-act="clear" aria-label="Close the step">×</button></div>' +
                '<div><div class="cm-big cell">' + esc((isFig ? 'Figures, cell ' : 'Cell ') + s.cell + (s.turn ? ' · turn ' + s.turn : '') + (s.kept ? ' · ' + WORDS.kept + (s.kept === 'differs' ? ' · ' + WORDS.keptAgain : '') : '')) + '</div><span class="cm-status role">' + esc(WORDS.role[s.role] || s.role) + '</span></div>' +
                (saidHtml ? '<div>' + build.h(WORDS.panel.plain) + saidHtml + '</div>' : '') +
                '<div>' + build.h(WORDS.panel.why) + '<div class="cm-p">' + esc(s.why || s.purpose) + '</div></div>' +
                (inputs || takes ? '<div>' + build.h(WORDS.panel.uses) + (inputs ? '<div class="cm-chips-row">' + inputs + '</div>' : '') + takes + '</div>' : '') +
                (builds ? '<div>' + build.h(WORDS.panel.builds) + '<div class="cm-builds">' + builds + '</div></div>' : '') +
                (figLinks ? '<div>' + build.h(WORDS.panel.figs) + figLinks + '</div>' : '') +
                ((s.printed || []).length || s.printout ? '<div>' + build.h(WORDS.panel.printed) + ((s.printed || []).length ? '<div class="cm-p">' + esc(s.printed.join(' · ')) + '</div>' : '') + (s.printout ? '<button class="cm-take chain" data-act="pick-r" data-id="' + esc(s.printout) + '">' + WORDS.panel.printoutLink + '</button>' : '') + '</div>' : '') +
                (results ? '<div>' + build.h(WORDS.panel.results) + results + '</div>' : '') +
                (used.length ? '<div>' + build.h(WORDS.panel.usedBy) + '<div class="cm-p">' + esc('cell' + (used.length === 1 ? ' ' : 's ') + used.join(', ')) + '</div></div>' : '') +
                '<div class="cm-foot"><span>' + esc(fill(WORDS.panel.lines, { n: s.lines })) + '</span><button class="ui-btn sm" data-act="open-nb" data-cell="' + esc(s.cell) + '">' + WORDS.panel.openNb + '</button></div></div>';
        }
    };

    // the rows and lanes a selection lights: a result's recipe, or a step with what it reads and feeds
    function focusOf(view, sel) {
        if (!view || !sel) return { cells: null, inputs: null, recipe: null };
        if (sel.t === 'r') {
            const rec = view.recipes[sel.id];
            return rec ? { cells: rec.cells || [], inputs: rec.inputs || [], recipe: rec } : { cells: null, inputs: null, recipe: null };
        }
        const s = view.steps[String(sel.id)];
        return s ? { cells: [s.cell].concat(s.reads_from || [], s.used_by || []), inputs: null, recipe: null } : { cells: null, inputs: null, recipe: null };
    }

    // ------------------------------------------------------------ state and the server
    const st = { open: false, threadId: null, chainId: null, view: 'steps', sel: null, diag: null, data: null, built: 'end', state: '', pending: null, laneHi: null, seq: 0,
                 zoom: { key: null, z: 1, fit: 1 } };                               // the drawing's scale, per diagram: fitted when it first shows, then as the reader left it
    const ZOOM = { min: 0.3, max: 2, step: 0.15 };                                   // the Workflow map's numbers
    let modal = null, opener = null;

    function fetchJson(url) {
        const f = (window.authService && window.authService.fetch) ? window.authService.fetch.bind(window.authService) : fetch;
        return f(url).then(r => r.json().then(j => ({ ok: r.ok, status: r.status, json: j })).catch(() => ({ ok: r.ok, status: r.status, json: {} })));
    }
    function threadIdOf(chainId) {
        const rs = (typeof responses !== 'undefined' && Array.isArray(responses)) ? responses : [];
        const r = rs.find(x => x && String(x.chain_id) === String(chainId));
        const t = (r && r.thread_id) || ((typeof currentData !== 'undefined' && currentData) ? currentData.thread_id : null);
        return t == null || t === '' ? null : String(t);
    }
    function ensureModal() {
        if (modal) return modal;
        modal = document.createElement('div'); modal.id = 'codeMapModal'; modal.className = 'ui-modal-plain'; modal.style.display = 'none';
        modal.innerHTML = build.shell();
        document.body.appendChild(modal);
        modal.addEventListener('click', onClick);
        modal.addEventListener('keydown', onKey);                                                                   // the picker's keys
        modal.addEventListener('wheel', e => {                                                                       // Ctrl/Cmd and the wheel zoom the drawing, as on the Workflow map
            if ((e.ctrlKey || e.metaKey) && st.view === 'diagram' && e.target && e.target.closest && e.target.closest('.cm-map')) { e.preventDefault(); applyZoom(st.zoom.z + (e.deltaY > 0 ? -ZOOM.step : ZOOM.step)); }
        }, { passive: false });
        document.addEventListener('keydown', e => { if (e.key === 'Escape' && st.open) { e.stopPropagation(); close(); } });   // wherever the focus sits
        return modal;
    }
    function parts() {
        const m = ensureModal();
        return { m, head: m.querySelector('.cm-head'), map: m.querySelector('.cm-map'), panel: m.querySelector('.cm-panel') };
    }
    function onClick(e) {
        const t = e.target;
        if (t === modal) { close(); return; }
        const b = t.closest ? t.closest('[data-act]') : null;
        const act = b ? b.getAttribute('data-act') : '';
        if (act !== 'pick-open' && act !== 'pick-diag') setPick(null, false);                  // a click anywhere else closes an open picker
        if (!b || b.hasAttribute('disabled')) return;
        if (act !== 'lane') st.laneHi = null;
        if (act === 'close') { close(); return; }
        if (b.tagName === 'A') e.preventDefault();
        if (act === 'view') setView(b.getAttribute('data-view'));
        else if (act === 'pick-open') { const p = b.closest('.cm-pick'); setPick(p, !p.classList.contains('open')); }
        else if (act === 'pick-diag') pickDiag(b.getAttribute('data-id'));
        else if (act === 'pick-r') select({ t: 'r', id: b.getAttribute('data-id') });
        else if (act === 'pick-s') select({ t: 's', id: parseInt(b.getAttribute('data-cell'), 10) });
        else if (act === 'clear') select(null);
        else if (act === 'open-chain') openChain(b.getAttribute('data-chain'), b.getAttribute('data-cell'));
        else if (act === 'open-nb') openNotebook(parseInt(b.getAttribute('data-cell'), 10));
        else if (act === 'lane') { st.laneHi = b.getAttribute('data-lane'); select(null); }
        else if (act === 'zoom') { const d = b.getAttribute('data-dir'); applyZoom(d === 'fit' ? st.zoom.fit : st.zoom.z + (d === 'in' ? ZOOM.step : -ZOOM.step)); }
    }
    // the drawing's scale: the frame takes the scaled size so the area scrolls no further than the drawing; the level and
    // the buttons follow. A diagram shown for the first time is fitted to the frame (never enlarged); a reader's zoom
    // stays while the same diagram is on screen.
    function applyZoom(z) {
        z = Math.max(ZOOM.min, Math.min(ZOOM.max, Math.round(z * 100) / 100));
        st.zoom.z = z;
        const map = modal && modal.querySelector('.cm-map');
        const diag = map && map.querySelector('.cm-diag'), frame = map && map.querySelector('.cm-diag-frame');
        if (!diag || !frame) return;
        const w = parseFloat(diag.style.width) || 0, h = parseFloat(diag.style.height) || 0;
        diag.style.transform = 'scale(' + z + ')';
        frame.style.width = Math.round(w * z) + 'px'; frame.style.height = Math.round(h * z) + 'px';
        const lvl = map.querySelector('.cm-zoom-level'); if (lvl) lvl.textContent = Math.round(z * 100) + '%';
        const out = map.querySelector('.cm-zoom-btn[data-dir="out"]'), inn = map.querySelector('.cm-zoom-btn[data-dir="in"]');
        if (out) { if (z <= ZOOM.min) out.setAttribute('disabled', ''); else out.removeAttribute('disabled'); }
        if (inn) { if (z >= ZOOM.max) inn.setAttribute('disabled', ''); else inn.removeAttribute('disabled'); }
    }
    function fitZoom(map) {
        const diag = map && map.querySelector('.cm-diag'), head = map && map.querySelector('.cm-diag-head');
        const w = diag ? parseFloat(diag.style.width) : 0, h = diag ? parseFloat(diag.style.height) : 0;
        const aw = (map && map.clientWidth || 0) - 48, ah = (map && map.clientHeight || 0) - ((head && head.offsetHeight) || 0) - 60;
        if (!(w > 0 && h > 0 && aw > 0 && ah > 0)) return 1;
        return Math.max(ZOOM.min, Math.min(1, aw / w, ah / h));
    }
    // the picker's list: opened under its button, the chosen option focused; closed with the focus back on the button
    function setPick(pick, open) {
        const p = pick || (modal && modal.querySelector('.cm-pick.open'));
        if (!p) return;
        const btn = p.querySelector('.cm-pick-btn');
        const opts = Array.prototype.slice.call(p.querySelectorAll('.cm-pick-opt'));
        const inside = document.activeElement && p.contains && p.contains(document.activeElement);
        p.classList.toggle('open', !!open);
        if (btn) btn.setAttribute('aria-expanded', open ? 'true' : 'false');
        if (open) { const on = opts.find(o => o.classList.contains('on')) || opts[0]; if (on) on.focus(); }
        else if (inside && btn) btn.focus();
    }
    function onKey(e) {
        const p = e.target && e.target.closest ? e.target.closest('.cm-pick') : null;
        if (!p) return;
        const open = p.classList.contains('open');
        const opts = Array.prototype.slice.call(p.querySelectorAll('.cm-pick-opt'));
        if (e.key === 'Escape') { if (open) { e.stopPropagation(); e.preventDefault(); setPick(p, false); } return; }
        if (e.key === 'Tab') { setPick(p, false); return; }
        const step = e.key === 'ArrowDown' ? 1 : (e.key === 'ArrowUp' ? -1 : 0);
        if (!step && e.key !== 'Home' && e.key !== 'End') return;
        e.preventDefault();
        if (!open) { setPick(p, true); return; }
        const at = opts.indexOf(e.target);
        const to = e.key === 'Home' ? 0 : (e.key === 'End' ? opts.length - 1 : (at < 0 ? 0 : (at + step + opts.length) % opts.length));
        if (opts[to]) opts[to].focus();
    }
    function select(sel) {
        st.sel = sel;
        if (sel && sel.t === 'r') st.diag = sel.id;
        else if (sel && sel.t === 's' && st.data) { const fk = build.figsOf(st.data, sel.id); if (fk.length) st.diag = fk[0]; }
        render();
    }
    function setView(v) { st.view = v === 'diagram' ? 'diagram' : 'steps'; render(); }
    function pickDiag(k) { st.diag = k; st.sel = { t: 'r', id: k }; render(); }
    function defaultDiag(view) {
        const keys = Object.keys(view.diagrams || {});
        if (st.diag && keys.indexOf(st.diag) >= 0) return st.diag;
        const first = keys.find(k => view.results[k] && view.results[k].kind === 'result' && view.results[k].status !== 'corrected' && view.results[k].status !== 'not computed');
        return first || keys[0] || null;
    }
    // another chain's map: the app moves there (navigateToChainId), and onChain brings the map along; a chain the
    // navigator does not hold is read straight from the server
    function openChain(chainId, cell) {
        if (!chainId) return;
        st.pending = cell ? { t: 's', id: parseInt(cell, 10) } : null;
        if (chainNumber(chainId) && typeof navigateToChainId === 'function') {
            navigateToChainId(chainId);
            if (String(st.chainId) !== String(chainId)) load(chainId);     // the hook did not fire (the navigator did not move)
        } else load(chainId);
    }
    // the cell in the notebook and, when a recipe is open, the lines behind its number lit there (2026-10-24): every
    // statement the number rests on, in every cell of its recipe, the RESULT's own statement strong
    function openNotebook(cell) {
        const chain = st.chainId;
        const rec = st.data && st.sel && st.sel.t === 'r' ? st.data.recipes[st.sel.id] : null;
        const hl = rec && rec.lines && Object.keys(rec.lines).length ? { lines: rec.lines, own: rec.own || {} } : null;
        close();
        if (chain && typeof navigateToChainId === 'function' && (typeof responses !== 'undefined') && (typeof currentResponseIndex !== 'undefined') && responses[currentResponseIndex] && String(responses[currentResponseIndex].chain_id) !== String(chain)) navigateToChainId(chain);
        if (typeof paneOpenCell === 'function' && cell) paneOpenCell(cell, hl);
    }
    function load(chainId) {
        const threadId = threadIdOf(chainId);
        st.chainId = String(chainId); st.threadId = threadId; st.data = null; st.state = 'loading'; st.sel = null; st.diag = null; st.laneHi = null;
        const seq = ++st.seq;
        render();
        if (!threadId) { st.state = 'unreachable'; render(); return Promise.resolve(null); }
        return fetchJson('/code_map/' + encodeURIComponent(threadId) + '/' + encodeURIComponent(chainId)).then(res => {
            if (seq !== st.seq) return null;                      // a later load took over
            const j = res.json || {};
            if (!res.ok) { st.state = res.status === 404 ? 'unfinished' : 'unreachable'; render(); return null; }
            if (j.state) { st.state = j.state === 'running' ? 'running' : 'unfinished'; render(); return null; }
            if (j.error || !j.map) { st.state = 'error'; render(); return null; }
            st.data = Object.assign(j.map, { plain: j.plain || {} }); st.built = j.built || 'end'; st.state = '';     // the steps in plain words ride on the view
            st.diag = defaultDiag(j.map);
            if (st.pending && st.pending.t === 'cite') {                        // a [cell n] citation: the number it names, or the cell's row
                const tgt = citeTarget(j.map, st.pending.id, st.pending.near);
                st.sel = tgt.sel; st.view = tgt.view; if (tgt.sel.t === 'r') st.diag = tgt.sel.id;
                st.pending = null;
            } else if (st.pending) { st.sel = st.pending; st.pending = null; }
            render();
            return j.map;
        }).catch(() => { if (seq === st.seq) { st.state = 'unreachable'; render(); } return null; });
    }
    function render() {
        const p = parts();
        const view = st.data;
        const ctx = ctxOf(view, st.built);
        p.head.innerHTML = build.header(view, ctx, st);
        if (!view) { p.map.innerHTML = build.state(st.state || 'loading'); p.panel.innerHTML = ''; return; }
        if (view.nocode) { p.map.innerHTML = build.nocode(view, ctx); p.panel.innerHTML = build.summary(view, ctx); return; }
        const focus = focusOf(view, st.sel);
        if (st.view === 'diagram') {
            const key = st.diag || defaultDiag(view);
            const same = st.zoom.key === key;
            p.map.innerHTML = build.diagram(view, ctx, key, same ? st.zoom.z : 1);
            if (!same) { const fit = fitZoom(p.map); st.zoom = { key, z: fit, fit }; applyZoom(fit); }
        } else p.map.innerHTML = build.steps(view, ctx, st.sel, focus);
        if (st.laneHi) { const ln = p.map.querySelector('[data-lane="' + st.laneHi + '"]'); if (ln) ln.classList.add('hi'); }
        p.panel.innerHTML = st.sel && st.sel.t === 'r' ? build.result(view, ctx, st.sel.id) : (st.sel && st.sel.t === 's' ? build.step(view, ctx, st.sel.id) : build.summary(view, ctx));
        if (p.panel.scrollTop) p.panel.scrollTop = 0;
    }

    // ------------------------------------------------------------ the public face
    function open(chainId, opts) {
        const m = ensureModal();
        let id = chainId;
        if (!id && typeof responses !== 'undefined' && typeof currentResponseIndex !== 'undefined' && responses[currentResponseIndex]) id = responses[currentResponseIndex].chain_id;
        if (!id) return;
        opener = (typeof document !== 'undefined' && document.activeElement && document.activeElement !== document.body) ? document.activeElement : null;
        st.open = true; m.style.display = 'flex';
        st.view = (opts && opts.view === 'diagram') ? 'diagram' : 'steps';     // a fresh opening starts at the Steps view; moving between chains keeps the view
        st.pending = opts && opts.cell ? (opts.near != null ? { t: 'cite', id: parseInt(opts.cell, 10), near: String(opts.near) } : { t: 's', id: parseInt(opts.cell, 10) }) : null;
        load(id);
        const x = m.querySelector('.cm-head button.x');
        if (x && typeof x.focus === 'function') x.focus();                   // keyboard users land in the dialog; Escape closes it
    }
    function close() {
        st.open = false;
        if (modal) modal.style.display = 'none';
        if (opener && typeof opener.focus === 'function') { try { opener.focus(); } catch (e) { /* gone */ } }
        opener = null;
    }
    // the chain navigator moved (ui-controls.js updateNavigationButtons): the open map follows it
    function onChain(chainId) {
        if (!st.open || !chainId || String(chainId) === String(st.chainId)) return;
        load(chainId);
    }
    function initialize() { /* the modal is made on first use; the ways in carry their own handlers */ }

    window.CodeMapUI = { initialize, open, close, onChain, build, layout, words: WORDS, state: st };
    window.__codeMapBuild = build;
})();
