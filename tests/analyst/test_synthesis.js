// The synthesis of a thread on the page (web_app/static/js/synthesis.js; docs/SYNTHESIS_DESIGN.md): the Workflow map's
// box for it, the dialog's three steps - Pick, Outline, the document - and the document read from Saved workflows.
// The module driven on the mini DOM with a scripted server: what each step sends and what the person sees of what
// comes back, the marks and the outline as the person changes them, the box for the person's instructions for the
// document, the writing's progress, the replacement asked
// before, the chains cited, the box's light on the map, the plots as pictures and full size, the document asked about -
// the line under a paragraph, the note, the marks -, and its texts changed by hand - the box, Save and Cancel, what is
// sent and what comes back (0389). Then the page's hooks,
// read from the source. The real thing, in
// a real browser on the real page, is in tests/e2e/test_stack.py. An invented field trial.
// Run: node tests/analyst/test_synthesis.js
'use strict';
const fs = require('fs'), path = require('path');
const { makeDocument, fragment, makeSelection, Element } = require(path.join(__dirname, 'minidom.js'));
// a field's cursor, as the module sets it (0389): the mini DOM's elements have none, and here alone they are given one - another module asks a field whether it has one
Element.prototype.setSelectionRange = function (from, to) { this.selectionStart = from; this.selectionEnd = to; };
// ... and what a field holds, which the box reads to set the cursor (edit.js, 0390): its text, until something is typed
Object.defineProperty(Element.prototype, 'value', { get() { return this.typed != null ? this.typed : this.textContent; }, set(v) { this.typed = String(v); }, configurable: true });
const web = path.join(__dirname, '..', '..', 'web_app');
const js = f => fs.readFileSync(path.join(web, 'static', 'js', f), 'utf8');
const engine = fs.readFileSync(path.join(web, '..', 'analyst', 'synthesis.py'), 'utf8');
const results = []; const check = (n, c, d) => results.push([n, !!c, d]);
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
const doc = makeDocument(); global.document = doc;
const calls = [], answers = {};
// the scripted server: by the address asked, an answer - {json} for a plain answer, {lines} for a stream -, 'down', or a function of the body
global.window = { authService: { fetch: async (url, opts) => {
  const body = opts && opts.body ? JSON.parse(opts.body) : null; calls.push([url, body]);
  let a = answers[Object.keys(answers).find(k => url === k)];
  if (typeof a === 'function') a = await a(body);
  if (a === 'down' || a === undefined) throw new Error('offline');
  return { ok: true, status: 200, json: async () => a.json, text: async () => (a.lines || []).map(l => JSON.stringify(l)).join('\n') + '\n' }; } } };
const toasts = []; global.showSystemMessage = t => toasts.push(t);
global.responses = []; global.currentResponseIndex = 0; global.currentData = {}; global.queryRunning = false;
global.markdownToHtml = text => String(text).split('\n\n').map(p => '<p>' + p + '</p>').join('');
let single = false; global.isSingleEdition = () => single;
// the save (query-processing.js, saveToFavourites): asked for, and - once the server has the thread - every chain of it on the page marked; `hold` keeps one in flight until `land()`
const saved = []; let hold = false, land = null;
global.saveToFavourites = (target, quiet) => {
  saved.push([target, quiet]);
  const stored = () => { responses.forEach(r => { if (r.status !== 'running') r.bookmark_type = r.bookmark_type || 'trajectory'; }); return true; };
  return hold ? new Promise(done => { land = () => done(stored()); }) : Promise.resolve(stored()); };
const went = []; global.navigateToChainId = c => went.push(['chain', c]); global.loadThreadContent = (t, c) => went.push(['thread', t, c]);
let follows = []; window.MapsUI = { follow: level => { follows.push(level); }, shut: () => went.push(['shut']) };
window.WorkflowModal = { close: () => went.push(['library shut']) };
window.WorkflowGraph = { row: (name, value) => '<div class="wf-info-row"><span>' + name + '</span><b>' + value + '</b></div>' };
let others = false; window.NextQuestionsUI = { holds: () => others };
// the stream reader the page shares (architect.js): a line at a time; how a chain's question was made, as the map's box says it: here, typed
window.ArchitectUI = { readStream: async (r, each) => { (await r.text()).split('\n').filter(l => l.trim()).forEach(l => each(JSON.parse(l))); }, mark: () => '' };
// the plotting library: a picture of a figure made at once, its address counting the pictures made; a plot full size, as the page's own view shows one
const images = []; global.Plotly = { toImage: (fig, opts) => { images.push([fig, opts]); return Promise.resolve('data:image/png;base64,' + images.length); } };
const zoomed = []; global.showPlotFullscreen = (name, fig) => zoomed.push([name, fig]);
// explain.js lends the synthesis its tools for a passage in a text (0387): loaded as the page loads it, with what those
// ask of the page that the mini DOM has not - the filter of the texts' walker, the formulas' renderer, the browser's selection
global.NodeFilter = { SHOW_TEXT: 4 }; global.protectLatexDelimiters = () => ({ placeholders: [] }); global.renderLatex = () => {};
const sel = makeSelection(doc); window.getSelection = () => sel.selection;
require(path.join(web, 'static', 'js', 'explain.js'));
require(path.join(web, 'static', 'js', 'edit.js'));          // the box a text is changed in is this module's (0390)
require(path.join(web, 'static', 'js', 'synthesis.js'));
const S = window.SynthesisUI;
const tick = async () => { for (let i = 0; i < 12; i++) await new Promise(r => setImmediate(r)); };
const $ = s => doc.querySelector(s), $$ = s => doc.querySelectorAll(s);
const click = el => doc.querySelector('#synthesisModal').dispatch('click', el);
// what an element says, its parts apart as a browser lays them out: the text of each element a word of its own
const text = el => { const said = n => (n.nodeType === 3 ? n.data : n.children.map(said).join(' ')); return el ? said(el).replace(/\s+/g, ' ').trim() : null; };

// ---- a thread of five chains on the page: a line of three, a chain from the first, a chain still running; its plots as its Plots tab holds them
const fig = (title, ys) => JSON.stringify({ data: [{ type: 'bar', y: ys }], layout: { title: { text: title } } });
const plotTab = figs => '<div id="content-plot" class="tab-content">' + figs.map(f => '<div class="plot-container"><div data-plotly-json="' + f.replace(/"/g, '&quot;') + '"></div></div>').join('') + '</div>';
const sized = (title, ys, width, height) => JSON.stringify({ data: [{ type: 'bar', y: ys }], layout: { title: { text: title }, width, height } });      // a figure made for a size of its own
const CHAINS = [{ chain_id: 101, thread_id: 't1', parentChainId: null, queryText: 'Does regime B raise yield over A?', contentOutput: plotTab([fig('Yield by regime', [5, 6]), sized('The gap resampled', [1, 2], 900, 380)]) },
                { chain_id: 102, thread_id: 't1', parentChainId: 101, queryText: 'And regime C?', contentOutput: plotTab([fig('Regime C', [5, 5])]) },
                { chain_id: 103, thread_id: 't1', parentChainId: 102, queryText: 'Season by season?', contentOutput: '' },
                { chain_id: 104, thread_id: 't1', parentChainId: 101, queryText: 'Keep the soil types apart.', contentOutput: '<div id="content-plot" class="tab-content"><div class="plot-container"><img class="plot-image" src="data:image/png;base64,AAAA"></div></div>' },
                { chain_id: 105, thread_id: 't1', parentChainId: 103, queryText: 'Still running', status: 'running' }];
CHAINS.forEach(c => responses.push(c));
Object.assign(currentData, { thread_id: 't1', chain_id: 101 });
const num = (n, rid, k, what, value, low, high) => ({ id: rid + ':' + k, at: n + '.' + k, text: what + ': ' + value + (low ? ' (95% CI ' + low + ' to ' + high + ')' : '') + ' t/ha', what, value, low: low || null, high: high || null, interval: low ? '95% CI' : '', unit: 't/ha' });
const MAT = [{ n: 1, id: '101', question: 'Does regime B raise yield over A?', found: 'B gives more grain than A', status: 'answered', replay: 'reproduced', short: '', limits: '',
               numbers: [num(1, '101', 1, 'B - A within soil', '+0.57', '+0.38', '+0.76'), num(1, '101', 2, 'Plots compared', '+120')], plots: [{ id: '101:1', at: '1.1', caption: 'Yield by regime' }, { id: '101:2', at: '1.2', caption: '' }] },
             { n: 2, id: '102', question: 'And regime C?', found: 'C is level with A', status: 'answered', replay: 'differed', short: '', limits: '', numbers: [num(2, '102', 1, 'C - A within soil', '+0.04', '-0.15', '+0.23')],
               plots: [{ id: '102:1', at: '2.1', caption: 'Regime C' }] },
             { n: 3, id: '103', question: 'Season by season?', found: '', status: 'stopped', replay: '', short: '', limits: '', numbers: [], plots: [] },
             { n: 4, id: '104', question: 'Keep the soil types apart.', found: 'Widest on clay', status: 'answered', replay: 'reproduced', short: '', limits: '', numbers: [], plots: [{ id: '104:1', at: '4.1', caption: 'The gap by soil' }] }];
const PICKS = { chains: { 101: 'key', 102: 'supporting', 103: 'out', 104: 'supporting' }, numbers: ['101:1', '102:1'], plots: { '101:1': 'key', '101:2': 'supporting', '102:1': 'supporting', '104:1': 'supporting' }, off: [] };
const WHY = { 101: 'It makes the comparison asked for.', 103: 'It stopped before a report.' };
const OUTLINE = { title: 'B ahead of A; C level', sections: [{ heading: 'B is ahead of A', purpose: 'The main comparison.', chains: ['101', '102'], plots: ['101:1'] },
                                                         { heading: 'C is level with A', purpose: 'The second regime.', chains: ['102'], plots: [] }], appendix: [] };
const DOC = { title: 'B ahead of A; C level', opening: 'B gives more grain than A [chain 1]. C is level with A [chain 2]. A third sentence.', limitations: ['Six seasons only [chain 1].'],
              sections: [{ heading: 'B is ahead of A', text: 'B leads by +0.57 t/ha [chain 1] (Figure 1), not 0.61.', figures: ['101:1'] }, { heading: 'C is level with A', text: 'C is level [chains 2, 4].', figures: [] }],
              numbers: ['101:1', '102:1'], appendix: ['101:2', '102:1'], flags: { 0: ['0.61'] },
              facts: { '101:1': Object.assign({ n: 1 }, num(1, '101', 1, 'B - A within soil', '+0.57', '+0.38', '+0.76')), '102:1': Object.assign({ n: 2 }, num(2, '102', 1, 'C - A within soil', '+0.04', '-0.15', '+0.23')) },
              plots: { '101:1': { n: 1, caption: 'Yield by regime', label: '1' }, '101:2': { n: 1, caption: '', label: 'A1' }, '102:1': { n: 2, caption: 'Regime C', label: 'A2' } },
              cites: { 1: '101', 2: '102', 3: '103', 4: '104' }, kept: { key: ['101'], supporting: ['102', '104'] }, chains: 4, when: 1795950000, cost: 0.04 };

(async () => {
  // ---- the map's box: asked of the server once a thread; none until two chains have ended and while none is written
  answers['/synthesis/t1'] = { json: { synthesis: {} } };
  const first = S.head(CHAINS);
  await tick();
  const startBar = S.head(CHAINS), fewer = S.head(CHAINS.slice(0, 1).concat(CHAINS.slice(4)));
  check('the map\'s part (0375): the thread\'s synthesis is asked of the server once, and the drawer drawn again when it comes - where it shows the Workflow map alone -, meanwhile nothing; '
    + 'none is written, and two chains have ended: no box but the bar that starts one, in the product owner\'s words, its button Create Synthesis; with fewer than two chains ended, nothing',
    first === null && calls.filter(c => c[0] === '/synthesis/t1').length === 1 && same(follows, ['workflow']) && startBar && startBar.written === false
    && startBar.said === 'No synthesis yet: synthesise all chains into single document' && startBar.go === 'Create Synthesis' && !('panel' in startBar) && !('sub' in startBar)
    && /<svg/.test(startBar.icon) && fewer === null && calls.filter(c => c[0] === '/synthesis/t1').length === 1, [first, startBar, fewer, calls]);

  // ---- Start: Pick, the marks suggested at once
  answers['/synthesis/pick'] = body => ({ lines: [{ text: 'a token' }, { synthesis: { chains: MAT, picks: JSON.parse(JSON.stringify(PICKS)), why: WHY } }] });
  calls.length = 0;
  startBar.open(); await tick();
  const rows = () => $$('#synthesisModal .sy-chain').map(c => [c.getAttribute('data-chain'), text(c.querySelector('.no')), (c.querySelector('.sy-seg .on') || {}).textContent || '', c.className.split(' ')[1]]);
  const lines = () => $$('#synthesisModal .sy-bh').map(b => text(b));
  check('Create Synthesis opens the dialog on Pick and asks for the marks at once: the chains that ended, each by its number on the map, the run its box stands for and how many plots the page holds of it - '
    + 'a chain running is none -; nothing else is asked',
    same(calls, [['/synthesis/pick', { thread_id: 't1', chains: [{ n: 1, id: '101', plots: 2 }, { n: 2, id: '102', plots: 1 }, { n: 3, id: '103', plots: 0 }, { n: 4, id: '104', plots: 1 }], again: false }]])
    && $('#synthesisModal').style.display === 'flex' && $('#synthesisModal .sy-dlg').getAttribute('data-step') === 'pick', calls);
  check('Pick: the thread\'s lines - the main line, then the line from a chain -, each with its tick and its tally; a chain\'s row its number, its question and what it found, why it was suggested, '
    + 'its numbers and plots counted, how it ended, and its mark',
    same(lines(), ['▾ Main line chains 1–3 1 key · 1 supporting · 1 left out', '▾ From chain 1 chain 4 1 supporting'])
    && same(rows(), [['101', 'chain 1', 'Key', 'key'], ['102', 'chain 2', 'Supporting', 'supporting'], ['103', 'chain 3', 'Leave out', 'out'], ['104', 'chain 4', 'Supporting', 'supporting']])
    && text($('#synthesisModal .sy-chain[data-chain="101"] .why')) === 'Suggested: It makes the comparison asked for.' && text($('#synthesisModal .sy-chain[data-chain="101"] .meta')) === '2 numbers · 2 plots reproduced'
    && text($('#synthesisModal .sy-chain[data-chain="102"] .meta')) === '1 number · 1 plot differed' && text($('#synthesisModal .sy-chain[data-chain="103"] .meta')) === 'nothing recorded stopped'
    && same($$('#synthesisModal .sy-tally span').map(text), ['1 key chains', '2 supporting', '1 left out', '2 numbers', '1 key plots', '3 supporting plots']), [lines(), rows(), $$('#synthesisModal .sy-tally span').map(text)]);
  click($('#synthesisModal .sy-chain[data-chain="101"] .txt'));
  const opened = { nums: $$('#synthesisModal .sy-chain[data-chain="101"] .sy-num').map(n => [n.querySelector('input').hasAttribute('checked'), text(n)]),
                   plots: $$('#synthesisModal .sy-chain[data-chain="101"] .sy-plot').map(p => [text(p.querySelector('.cap')), p.className, !!p.querySelector('.sy-seg')]) };
  click($('#synthesisModal .sy-chain[data-chain="103"] [data-mark="key"]'));
  const keyed = rows()[2];
  S.state.picks.plots['101:2'] = 'out';      // as a plot the person left out in an outline made before: at Pick a plot has no mark to click (0399)
  const box = $('#synthesisModal .sy-num input[data-id="101:2"]'); box.checked = true; $('#synthesisModal').dispatch('change', box);
  const dimmed = $$('#synthesisModal .sy-chain[data-chain="101"] .sy-plot').map(p => p.className);
  check('a chain opened shows its numbers - each its estimate, its range, its unit and what it is, ticked where it is in - and its plots, each with its caption and no switch of its own '
    + '(0399): a plot goes where its chain goes, and one left out in the outline is dimmed here; a mark changed, a number ticked: the tallies follow',
    same(opened.nums, [[true, '+0.57 (+0.38 to +0.76) t/ha B - A within soil'], [false, '+120 t/ha Plots compared']])
    && same(opened.plots, [['Yield by regime', 'sy-plot', false], ['Plot 2', 'sy-plot', false]]) && same(dimmed, ['sy-plot', 'sy-plot off'])
    && same(keyed, ['103', 'chain 3', 'Key', 'key']) && same(S.state.picks.numbers, ['101:1', '102:1', '101:2'])
    && same($$('#synthesisModal .sy-tally span').map(text), ['2 key chains', '2 supporting', '0 left out', '3 numbers', '1 key plots', '2 supporting plots']), [opened, dimmed, keyed, S.state.picks, $$('#synthesisModal .sy-tally span').map(text)]);
  // a chain's mark gives its plots theirs (0399)
  const marks102 = ['key', 'out', 'supporting'].map(m => { click($('#synthesisModal .sy-chain[data-chain="102"] [data-mark="' + m + '"]')); return [S.state.picks.chains['102'], S.state.picks.plots['102:1']]; });
  click($('#synthesisModal .sy-chain[data-chain="101"] [data-mark="key"]'));
  check('a chain\'s mark gives its plots theirs (0399): Key - they stand in its sections -, Leave out - none goes in -, Supporting - the appendix\'s; as the suggestion marks them. The mark a '
    + 'chain has, clicked again, changes nothing: a plot placed otherwise in the outline stays as it was put',
    same(marks102, [['key', 'key'], ['out', 'out'], ['supporting', 'supporting']]) && S.state.picks.plots['101:1'] === 'key' && S.state.picks.plots['101:2'] === 'out'
    && same($$('#synthesisModal .sy-tally span').map(text), ['2 key chains', '2 supporting', '0 left out', '3 numbers', '1 key plots', '2 supporting plots']), [marks102, S.state.picks.plots]);
  await tick();
  const pic = el => { const i = el && el.querySelector('img'); return i ? [i.getAttribute('src'), i.getAttribute('width')] : null; };
  const thumbs = $$('#synthesisModal .sy-chain[data-chain="101"] .sy-plot').map(p => [p.querySelector('.th').getAttribute('data-act'), pic(p.querySelector('.th')), p.querySelector('.cap').getAttribute('title')]);
  const drawnAs = images.map(([f, o]) => [f.layout.title.text, f.layout.width, f.layout.height, o.width, o.height, o.scale, o.format]);
  click($('#synthesisModal .sy-chain[data-chain="103"] [data-act="mark"][data-mark="supporting"]')); await tick();
  const again = [images.length, pic($('#synthesisModal .sy-chain[data-chain="101"] .sy-plot .th'))];
  click($('#synthesisModal .sy-chain[data-chain="103"] [data-act="mark"][data-mark="key"]'));
  click($('#synthesisModal .sy-chain[data-chain="104"] .txt')); await tick();
  const png = pic($('#synthesisModal .sy-chain[data-chain="104"] .sy-plot .th'));
  click($('#synthesisModal .sy-chain[data-chain="101"] .sy-plot .th')); click($('#synthesisModal .sy-chain[data-chain="104"] .sy-plot .th'));
  click($('#synthesisModal .sy-chain[data-chain="104"] .txt'));
  check('a chain\'s plots are pictures of the plots (0374): each figure drawn at the size it was made for - its own, else the Plots tab\'s, 1100 by 450 - at twice the pixels, and shrunk '
    + 'into its card; a picture of the page\'s is itself; a caption whole under the pointer; drawn once, however often the dialog is drawn again. A click opens the plot full size, in the page\'s '
    + 'own view of one: the figure itself, or the picture, named by its chain and its place',
    same(thumbs, [['zoom', ['data:image/png;base64,1', '1100'], 'Yield by regime'], ['zoom', ['data:image/png;base64,2', '900'], null]])
    && same(drawnAs, [['Yield by regime', 1100, 450, 1100, 450, 2, 'png'], ['The gap resampled', 900, 380, 900, 380, 2, 'png']])
    && same(again, [2, ['data:image/png;base64,1', '1100']]) && same(png, ['data:image/png;base64,AAAA', null])
    && same(zoomed.map(z => [z[0], z[1].data ? z[1].layout.title.text : z[1].png]), [['chain 1 · plot 1', 'Yield by regime'], ['chain 4 · plot 1', 'data:image/png;base64,AAAA']]),
    [thumbs, drawnAs, again, png, zoomed]);
  click($('#synthesisModal .sy-chain[data-chain="103"] [data-mark="out"]'));
  const tick4 = $('#synthesisModal .sy-bh input[data-id="104"]'); tick4.checked = false; $('#synthesisModal').dispatch('change', tick4);
  check('a line taken out by its tick: its chains are out of the synthesis, whatever their marks - it says not included, and its rows are folded away; ticked again, they are back',
    same(S.state.picks.off, ['104']) && lines()[1] === '▸ From chain 1 chain 4 not included' && !$('#synthesisModal .sy-chain[data-chain="104"]')
    && same($$('#synthesisModal .sy-tally span').map(text).slice(0, 3), ['1 key chains', '1 supporting', '2 left out']), [S.state.picks.off, lines()]);
  const again4 = $('#synthesisModal .sy-bh input[data-id="104"]'); again4.checked = true; $('#synthesisModal').dispatch('change', again4);

  // ---- Next: the outline
  answers['/synthesis/outline'] = () => ({ lines: [{ synthesis: { outline: JSON.parse(JSON.stringify(OUTLINE)) } }] });
  calls.length = 0;
  click($('#synthesisModal [data-act="next"]')); await tick();
  const sent = calls[0] && calls[0][1];
  const cards = () => $$('#synthesisModal .sy-sec').map(s => (s.classList.contains('fixed') ? '(' + text(s.querySelector('.h')) + ')'
    : text(s.querySelector('.h')) + ' | ' + text(s.querySelector('.items')) + (s.querySelector('.sy-rows') ? ' | ' + text(s.querySelector('.sy-rows')) : '')));
  check('Next: the marks as the person left them go to the server, which makes the outline; the outline shows the title to change, the parts every synthesis has - dashed -, the sections - a '
    + 'name and a purpose to change in place, its chains as chips and under them its plots as rows (0394) -, and the chains that go in and stand in no section',
    calls.length === 1 && calls[0][0] === '/synthesis/outline' && same(sent.picks, S.state.picks) && sent.again === false && $('#synthesisModal .sy-title').getAttribute('value') === 'B ahead of A; C level'
    && same(cards(), ['(Opening)', '1 B is ahead of A | chain 1 × chain 2 × | ⋮⋮ Figure 1 Yield by regime ×', '2 C is level with A | chain 2 ×',
                      '(Limitations and open questions)', '(Appendix: key numbers)', '(Appendix: supporting plots)']) && text($('#synthesisModal .sy-tray')) === 'Not in a section chain 4 ×',
    [cards(), text($('#synthesisModal .sy-tray'))]);
  // 0393: the fixed parts as the document heads them, in the document's order; the table is the appendix's first part
  const fixedParts = () => $$('#synthesisModal .sy-sec.fixed').map(s => [text(s.querySelector('.h')), text(s.querySelector('.p'))]);
  const numbersKept = S.state.picks.numbers.slice(), outlineWith = kept => { S.state.picks.numbers = kept; const html = S.build.outline(); S.state.picks.numbers = numbersKept; return html; };
  check('the parts every synthesis has stand in the outline in the document\'s order, each under the heading the document gives it (0393): the opening, the sections, the limitations, then '
    + 'the appendix - the table of the numbers kept, which says how many, and the plots. Until then the table came second, as it did in the document. One number is "1 number"; where no '
    + 'number is kept the outline promises no table, as the document then has none',
    same(fixedParts(), [['Opening', 'The answer, in a few sentences. Written last, from the sections.'], ['Limitations and open questions', 'From the chains\' own limitations and next steps.'],
                        ['Appendix: key numbers', 'A table of the 3 numbers you kept, each with its chain.'], ['Appendix: supporting plots', 'The plots kept that stand in no section. × leaves one out of the synthesis.']])
    && numbersKept.length === 3 && outlineWith(numbersKept.slice(0, 1)).includes('<div class="h">Appendix: key numbers</div><div class="p">A table of the 1 number you kept, each with its chain.</div>')
    && !outlineWith([]).includes('key numbers') && outlineWith([]).includes('<div class="h">Appendix: supporting plots</div>') && same(S.state.picks.numbers, numbersKept),
    [fixedParts(), numbersKept]);
  const appendix = () => $$('#synthesisModal .sy-sec.fixed [data-drop="app"] [data-drag="pt"]').map(c => c.getAttribute('data-id'));
  check('... the appendix lists the plots it will hold - those kept that stand in no section, in the order of their chains - each a row with its picture, what the document will call it and '
    + 'its caption (0374, 0394)',
    same(appendix(), ['102:1', '104:1']) && text($('#synthesisModal .sy-sec.fixed [data-drop="app"]')) === '⋮⋮ A1 Regime C × ⋮⋮ A2 The gap by soil ×'
    && $('#synthesisModal .sy-sec.fixed [data-drop="app"] [data-id="102:1"] .pt-th').getAttribute('data-act') === 'zoom', [appendix(), text($('#synthesisModal .sy-sec.fixed [data-drop="app"]'))]);
  check('... the side says nothing is written yet, how to change the outline, and what the writing takes - on the hosted edition, one query',
    text($('#synthesisModal .sy-side')).includes('About a minute. Counts as one query.') && text($('#synthesisModal .sy-side .ui-side-label')) === 'Nothing is written yet', text($('#synthesisModal .sy-side')));
  // the person's instructions for the document (0386): a box over Write
  const wish = () => $('#synthesisModal .sy-side #sy-instructions'), field = () => $('#synthesisModal .sy-side .sy-instructions');
  const sideOrder = $('#synthesisModal .sy-side').elements.map(e => e.getAttribute('data-act') || e.className.split(' ').pop());
  check('... and a box over Write for the person\'s instructions for the document (0386; the product owner chose it of three mockups): a field of the kit - its name, Custom instructions, '
    + 'with the note that it is optional -, empty at first and saying in grey what it is for, a thousand characters at most, as the engine bounds them; the outline was asked for with none',
    sent.instructions === '' && field().classList.contains('ui-field') && text(field().querySelector('label')) === 'Custom instructions — optional'
    && field().querySelector('label').getAttribute('for') === 'sy-instructions' && field().querySelector('label .ui-muted').textContent === '— optional'
    && wish().tagName === 'TEXTAREA' && wish().textContent === '' && wish().getAttribute('placeholder') === 'What to lead with, what to stress or play down, what to give in detail.'
    && wish().getAttribute('maxlength') === '1000' && engine.includes('\nINSTRUCTIONS_CHARS = 1_000 ') && !wish().hasAttribute('disabled')
    && same(sideOrder.slice(sideOrder.indexOf('sy-instructions')), ['sy-instructions', 'write', 'c', 'outline-again', 'back']), [text(field()), sideOrder]);
  const TYPED = 'Lead with regime B.\nKeep the second regime <short> & "plain".';
  wish().value = TYPED; $('#synthesisModal').dispatch('input', wish());
  let left = false; wish().blur = () => { left = true; };
  $('#synthesisModal').dispatch('keydown', wish(), { key: 'Enter', preventDefault() { left = true; } });
  const head = $('#synthesisModal .sy-sec[data-sec="0"] [data-edit="heading"]'); head.textContent = '  B is ahead\n of A, on every soil  ';
  $('#synthesisModal').dispatch('focusout', head);
  const title = $('#synthesisModal .sy-title'); title.value = 'B leads; C does not'; $('#synthesisModal').dispatch('focusout', title);
  // 0394: a card holds its chains and its plots, and no number
  const M = $('#synthesisModal'), rowOf = id => $('#synthesisModal .sy-outline .sy-pt[data-id="' + id + '"]'), row1 = rowOf('101:1');
  check('a section\'s card holds its chains and, under them, its plots - and no number (0394; the product owner chose A of three mockups: every number of a section was a chip on its card, '
    + 'which was messy, and few would go through them one by one). A plot is a row of its card\'s list: a grip, its picture - a click opens it full size -, what the document will call '
    + 'it over its caption - the caption whole under the pointer -, and its ×. The numbers are chosen at Pick: the outline has none to drag, to take out or to leave out, none under Not '
    + 'in a section, and none in what it holds of a section',
    !$('#synthesisModal .sy-outline .sy-n') && !$('#synthesisModal .sy-outline [data-drag="n"]') && !$('#synthesisModal .sy-outline [data-kind="n"]')
    && same($$('#synthesisModal .sy-sec[data-sec="0"] .items [data-drag]').map(c => c.getAttribute('data-drag')), ['ch', 'ch'])
    && row1.parent.className === 'sy-rows' && row1.parent.getAttribute('data-drop') === '0' && row1.parent.parent === $('#synthesisModal .sy-sec[data-sec="0"] .items').parent
    && row1.getAttribute('draggable') === 'true' && row1.getAttribute('data-drag') === 'pt' && same(row1.elements.map(e => e.tag + '.' + e.className), ['span.grip', 'span.pt-th', 'span.t', 'i.'])
    && row1.querySelector('.pt-th').getAttribute('data-act') === 'zoom' && row1.querySelector('.pt-th').getAttribute('data-plot') === '101:1'
    && same(row1.querySelector('.t').elements.map(e => [e.tag, e.className, e.textContent, e.getAttribute('title')]), [['b', '', 'Figure 1', null], ['span', 'c', 'Yield by regime', 'Yield by regime']])
    && row1.querySelector('i').getAttribute('data-act') === 'drop-item' && row1.querySelector('i').getAttribute('data-kind') === 'pt'
    && !$('#synthesisModal .sy-sec[data-sec="1"] .sy-rows') && same(S.state.outline.sections.map(s => Object.keys(s).sort()), [['chains', 'heading', 'plots', 'purpose'], ['chains', 'heading', 'plots', 'purpose']])
    && text($('#synthesisModal .sy-side .help')) === 'Click a name to change it. Drag sections, or the chains and plots between them. In a section × takes an item out of it; elsewhere × leaves it out of the synthesis.',
    [row1.elements.map(e => e.tag + '.' + e.className), text($('#synthesisModal .sy-side .help'))]);
  const tray = text($('#synthesisModal .sy-tray'));
  M.dispatch('dragstart', $('#synthesisModal .sy-tray [data-drag="ch"][data-id="104"]'));
  M.dispatch('drop', $('#synthesisModal .sy-sec[data-sec="1"] .items'));
  click($('#synthesisModal [data-act="add-sec"]'));
  check('the outline changed in place: a name typed, the title typed, a chain dragged into a section - none stands under Not in a section then, and the tray is gone -, a section added, '
    + 'with no chain and no plot yet; what the person changed is kept as it is drawn again',
    S.state.outline.title === 'B leads; C does not' && S.state.outline.sections[0].heading === 'B is ahead of A, on every soil'
    && tray === 'Not in a section chain 4 ×' && same(S.state.outline.sections[1].chains, ['102', '104']) && !$('#synthesisModal .sy-tray') && S.state.outline.sections.length === 3
    && same(S.state.outline.sections[2], { heading: 'New section', purpose: '', chains: [], plots: [] })
    && text($('#synthesisModal .sy-sec[data-sec="2"] .items')) === 'Drag a chain here: a section without one is not written.', [S.state.outline, tray]);
  check('... what is typed into the box is taken as it is typed, and stands in it as typed when the outline is drawn again - a line break and the marks of the page\'s own markup among it; '
    + 'Enter makes a line in the box and does not leave it, as it leaves a name',
    S.state.instructions === TYPED && wish().textContent === TYPED && left === false && !wish().hasAttribute('data-edit'), [S.state.instructions, wish().textContent, left]);
  click($('#synthesisModal [data-drop="app"] [data-act="drop-item"][data-id="102:1"]'));
  const leftOut = [S.state.picks.plots['102:1'], appendix()];
  click($('#synthesisModal .sy-sec[data-sec="0"] [data-act="drop-item"][data-kind="pt"]'));
  const toAppendix = [S.state.picks.plots['101:1'], S.state.outline.sections[0].plots.slice(), appendix(), !!$('#synthesisModal .sy-sec[data-sec="0"] .sy-rows')];
  M.dispatch('dragstart', $('#synthesisModal [data-drop="app"] [data-drag="pt"][data-id="101:1"]'));
  M.dispatch('drop', $('#synthesisModal .sy-sec[data-sec="0"] .items'));
  M.dispatch('dragstart', $('#synthesisModal .sy-sec[data-sec="0"] [data-drag="ch"][data-id="101"]'));
  M.dispatch('drop', $('#synthesisModal [data-drop="app"]'));
  check('... × in the appendix leaves a plot out of the synthesis - Leave out -; × on a plot in a section moves it to the appendix - supporting; a card left with no plot has no list of '
    + 'rows -, and a plot dragged from the appendix into a section stands in the text - key; a chain goes into no appendix (0374)',
    same(leftOut, ['out', ['104:1']]) && same(toAppendix, ['supporting', [], ['101:1', '104:1'], false])
    && S.state.picks.plots['101:1'] === 'key' && same(S.state.outline.sections[0].plots, ['101:1']) && same(appendix(), ['104:1']) && same(S.state.outline.sections[0].chains, ['101', '102'])
    && !$('#synthesisModal .sy-tray'), [leftOut, toAppendix, S.state.picks.plots, appendix()]);
  // ---- 0399: the plots left out stand in a tray under the appendix, and are dragged back
  const leftRows = () => $$('#synthesisModal .sy-left .sy-pt').map(r => [r.querySelector('.t b').textContent, r.getAttribute('data-id'), !!r.querySelector('i')]);
  const leftAt = [text($('#synthesisModal .sy-left .sy-lbl')), leftRows()];
  M.dispatch('dragstart', $('#synthesisModal .sy-left [data-drag="pt"][data-id="101:2"]'));
  M.dispatch('drop', $('#synthesisModal .sy-sec[data-sec="0"] .items'));
  const backIn = [S.state.picks.plots['101:2'], S.state.outline.sections[0].plots.slice(), leftRows().map(r => r[1])];
  M.dispatch('dragstart', $('#synthesisModal .sy-left [data-drag="pt"][data-id="102:1"]'));
  M.dispatch('drop', $('#synthesisModal [data-drop="app"]'));
  const backApp = [S.state.picks.plots['102:1'], appendix(), !!$('#synthesisModal .sy-left')];
  click($('#synthesisModal .sy-sec[data-sec="0"] [data-act="drop-item"][data-kind="pt"][data-id="101:2"]'));      // and out again, as they were: out of the section to the appendix, then out of that
  click($('#synthesisModal [data-drop="app"] [data-act="drop-item"][data-id="101:2"]'));
  click($('#synthesisModal [data-drop="app"] [data-act="drop-item"][data-id="102:1"]'));
  check('the plots left out (0399): under the appendix a tray, Left out, holds the plots that × took out, of the chains that go in - each a row named by its chain, with its grip and '
    + 'no × -; dragged into a section a plot is key and stands in the text, dragged into the appendix it is supporting, and the tray is gone when it holds none. × leaves a plot out again',
    same(leftAt, ['Left out', [['chain 1', '101:2', false], ['chain 2', '102:1', false]]]) && same(backIn, ['key', ['101:1', '101:2'], ['102:1']])
    && same(backApp, ['supporting', ['104:1', '102:1'], false]) && same(leftRows().map(r => r[1]), ['101:2', '102:1']) && same(appendix(), ['104:1'])
    && same(S.state.outline.sections[0].plots, ['101:1']), [leftAt, backIn, backApp, leftRows()]);
  // ---- 0394: a plot is dragged to its place. A row here is sixty pixels high and stands a hundred from the top: 110 is over its upper half, 150 over its lower
  const labelled = sel => $$(sel).map(r => r.querySelector('.t b').textContent + ' ' + r.getAttribute('data-id'));
  const rowsOf = k => labelled('#synthesisModal .sy-sec[data-sec="' + k + '"] .sy-rows .sy-pt'), appRows = () => labelled('#synthesisModal [data-drop="app"] .sy-pt');
  const boxed = el => { el.getBoundingClientRect = () => ({ top: 100, bottom: 160, left: 0, right: 600, width: 600, height: 60 }); return el; };
  const drag = (id, onto, y) => { M.dispatch('dragstart', rowOf(id)); M.dispatch('drop', onto(), y == null ? {} : { clientY: y }); };
  drag('104:1', () => boxed(rowOf('101:1')), 110);
  const upper = [rowsOf(0), appRows(), S.state.picks.plots['104:1'], text($('#synthesisModal [data-drop="app"]'))];
  drag('104:1', () => boxed(rowOf('101:1')), 150);
  const lower = rowsOf(0);
  // while a row is dragged: the row it was taken from is dimmed, and the row under the pointer says on which side the plot will stand
  const sides = () => ['101:1', '104:1'].map(id => ['before', 'after'].filter(c => rowOf(id).classList.contains(c)).join('+'));
  const soon = () => new Promise(r => setTimeout(r, 5));          // the row is dimmed once the browser has its picture: a moment after the drag starts
  M.dispatch('dragstart', rowOf('104:1')); await soon();
  const lifted = rowOf('104:1').classList.contains('lifted') && !rowOf('101:1').classList.contains('lifted');
  const hover = (id, y) => { M.dispatch('dragover', boxed(rowOf(id)), { clientY: y }); return sides(); };
  const overUpper = hover('101:1', 110), overLower = hover('101:1', 150), overItself = hover('104:1', 110);
  hover('101:1', 150);
  M.dispatch('dragend', rowOf('104:1'));
  const ended = [sides(), rowOf('104:1').classList.contains('lifted')];
  M.dispatch('dragstart', $('#synthesisModal .sy-sec[data-sec="0"] [data-drag="ch"][data-id="101"]')); await soon();
  const chainOver = [hover('101:1', 110), !!$('#synthesisModal .lifted')];
  M.dispatch('dragend', $('#synthesisModal .sy-sec[data-sec="0"] [data-drag="ch"][data-id="101"]'));
  drag('101:1', () => boxed(rowOf('101:1')), 150);
  const onItself = rowsOf(0);
  drag('101:1', () => $('#synthesisModal .sy-sec[data-sec="0"] .sy-rows'));
  const toEnd = rowsOf(0);
  drag('101:1', () => $('#synthesisModal .sy-sec[data-sec="1"] .items'));
  const moved = [rowsOf(0), rowsOf(1), S.state.outline.sections.map(s => s.plots.slice())];
  check('a plot dragged over a row stands where it is let go (0394): before that row where the pointer is over its upper half, after it over its lower - until then a plot went to the end '
    + 'of the section it was dropped in, and its place there could not be changed. A plot from the appendix stands in the text then, key. Let go on itself it stays where it stands; '
    + 'on the list and no row, it goes to the end; in another section it stands there. The rows say what the document will call each: the figures are numbered through the sections, '
    + 'in the order they now stand',
    same(upper, [['Figure 1 104:1', 'Figure 2 101:1'], [], 'key', 'No plot goes to the appendix.']) && same(lower, ['Figure 1 101:1', 'Figure 2 104:1']) && same(onItself, lower)
    && same(toEnd, ['Figure 1 104:1', 'Figure 2 101:1']) && same(moved, [['Figure 1 104:1'], ['Figure 2 101:1'], [['104:1'], ['101:1'], []]]), [upper, lower, onItself, toEnd, moved]);
  check('... while a plot is dragged, the row it was taken from is dimmed, and the row under the pointer shows a line on the side the plot will stand: over it or under it. Over the '
    + 'dragged row itself there is none; a chain dragged over a row shows none, and dims nothing. When the drag ends the line and the dimming go',
    lifted && same(overUpper, ['before', '']) && same(overLower, ['after', '']) && same(overItself, ['', '']) && same(ended, [['', ''], false]) && same(chainOver, [['', ''], false]),
    [lifted, overUpper, overLower, overItself, ended, chainOver]);
  // the appendix: the order the person gives its plots
  drag('104:1', () => $('#synthesisModal [data-drop="app"]'));
  drag('101:1', () => boxed(rowOf('104:1')), 150);
  const inAppendix = [appRows(), S.state.outline.appendix.slice(), S.state.picks.plots['101:1'], S.state.picks.plots['104:1'], S.state.outline.sections.map(s => s.plots.length)];
  drag('101:1', () => boxed(rowOf('104:1')), 110);
  const turned = [appRows(), S.state.outline.appendix.slice()];
  drag('101:1', () => $('#synthesisModal .sy-sec[data-sec="0"] .items'));
  const home = [rowsOf(0), appRows(), S.state.outline.appendix.slice(), S.state.picks.plots['101:1']];
  check('... the appendix keeps the order the person gives its plots (0394): a plot dragged there stands before or after the row it is let go on - supporting, and named A1, A2 as the '
    + 'document will name it -, against the order of their chains, which the others keep after them. The outline carries that order to the writing; a plot dragged back into a section '
    + 'is none of it any more',
    same(inAppendix, [['A1 104:1', 'A2 101:1'], ['104:1', '101:1'], 'supporting', 'supporting', [0, 0, 0]]) && same(turned, [['A1 101:1', 'A2 104:1'], ['101:1', '104:1']])
    && same(home, [['Figure 1 101:1'], ['A1 104:1'], ['104:1'], 'key']), [inAppendix, turned, home]);
  click($('#synthesisModal [data-act="drop-sec"][data-sec="2"]'));
  click($('#synthesisModal [data-act="back"]'));
  click($('#synthesisModal .sy-chain[data-chain="102"] .txt'));
  const marked = $('#synthesisModal .sy-chain[data-chain="102"] .sy-plot').className;
  click($('#synthesisModal .sy-chain[data-chain="102"] .txt')); calls.length = 0;
  click($('#synthesisModal [data-act="next"]')); await tick();
  check('back to Pick and on again with the marks as they were - those the outline changed among them: Pick shows a plot left out there dimmed (0399: it has no mark of its own to '
    + 'show) -: the outline as the person left it, and no call', calls.length === 0 && S.state.step === 'outline' && S.state.outline.title === 'B leads; C does not' && marked === 'sy-plot off', [calls.length, marked]);
  // 0394: a number is none of an outline's matter
  click($('#synthesisModal [data-act="back"]'));
  const numberBox = () => $('#synthesisModal .sy-chain[data-chain="101"] [data-act="num"][data-id="101:2"]'), folded101 = !numberBox();
  if (folded101) click($('#synthesisModal .sy-chain[data-chain="101"] .txt'));
  const untick = numberBox(); untick.checked = false; M.dispatch('change', untick);
  if (folded101) click($('#synthesisModal .sy-chain[data-chain="101"] .txt'));
  calls.length = 0; click($('#synthesisModal [data-act="next"]')); await tick();
  const numberOut = [calls.length, S.state.step, S.state.outline.title, S.state.outline.sections.length, S.state.picks.numbers.slice(), text($$('#synthesisModal .sy-sec.fixed')[2].querySelector('.p'))];
  check('a number unticked at Pick leaves the outline as the person left it - no call (0394): an outline is made from the chains and the plots marked. Until then any mark changed brought '
    + 'a new outline, and what the person had changed in it went. The table\'s line says one number fewer',
    same(numberOut, [0, 'outline', 'B leads; C does not', 2, ['101:1', '102:1'], 'A table of the 2 numbers you kept, each with its chain.']), numberOut);

  // ---- Write: a section at a time, then the document; nothing is saved by it
  let release;
  answers['/synthesis/write'] = () => new Promise(r => { release = () => r({ lines: [{ type: 'synthesis_progress', done: 1, of: 3 }, { synthesis: { picks: PICKS, outline: OUTLINE, document: DOC } }] }); });
  answers['/synthesis/t1/figures'] = { json: { figures: {} } };
  calls.length = 0; follows = [];
  click($('#synthesisModal [data-act="write"]')); await tick();
  const w = calls[0][1];
  const during = [text($('#synthesisModal .sy-working')), $('#synthesisModal [data-act="write"]').hasAttribute('disabled'), S.holds(), toasts.slice(-1)[0]];
  const heldBox = [w.instructions, wish().hasAttribute('disabled'), wish().textContent];
  check('Write sends the marks, the outline as the person left it and the plots the document can show - the key and supporting plots of the chains in it, as the page holds them: a figure, or a '
    + 'picture -; while it is written the side says so and nothing starts beside it',
    calls.length === 1 && calls[0][0] === '/synthesis/write' && same(w.outline, S.state.outline) && same(Object.keys(w.figures).sort(), ['101:1', '104:1'])
    && w.figures['101:1'].json === fig('Yield by regime', [5, 6]) && same(w.figures['104:1'], { png: 'data:image/png;base64,AAAA' }) && !('101:2' in w.figures)
    && same(during, ['Writing section 1 of 2…', true, true, 'The synthesis is being made. Wait for it.']), [Object.keys(w.figures), during]);
  check('... and the person\'s instructions go with it, as typed (0386); the box is held while the document is written, and shows them',
    same(heldBox, [TYPED, true, TYPED]), heldBox);
  responses.push({ chain_id: 900, thread_id: 't9', queryText: 'A chain of another thread', bookmark_type: 'individual' });      // in Saved workflows, and no chain of this thread: it makes this thread no saved one
  release(); await tick();
  responses.pop();
  const bar = () => $$('#synthesisModal .sy-docbar .ui-btn').map(text), box0 = S.head(CHAINS), toSave = () => $('#synthesisModal [data-act="save"]');
  const offered = toSave() ? [toSave().getAttribute('title'), toSave().hasAttribute('disabled'), /<svg/.test(toSave().innerHTML)] : null;
  check('the document shown when it comes: the writing saves nothing (0382; until then it saved the thread, and said nothing of it) - no save is asked for, and no chain on the page is marked -, the '
    + 'Workflow map is drawn again with its box, and the third step is the one on. The document\'s bar offers Save after Change and PDF - a bookmark, and what it saves under the pointer -; the '
    + 'map\'s box carries its bookmark, not saved, and its panel says so',
    S.state.step === 'doc' && same(saved, []) && !responses.some(r => r.bookmark_type) && same(follows, ['workflow']) && same(S.records.t1.record.document, DOC)
    && text($('#synthesisModal .sy-steps .on')) === '3 Document' && !S.holds()
    && same(bar(), ['Change', 'PDF', 'Save']) && same(offered, ['Save this thread and its synthesis', false, true])
    && box0.saved === false && /^<svg/.test(box0.mark) && same(box0.panel.tags.map(t => t[0]), ['3 chains', 'written ' + box0.sub.split(' · ')[1], 'not saved']),
    [S.state.step, saved.slice(), follows.slice(), bar(), offered, box0.saved, box0.panel.tags]);
  // ---- Save: the thread whole, with its synthesis - the person's own step
  hold = true; follows = [];
  if (toSave()) click(toSave());
  await tick();
  const meanwhile = [bar(), !!(toSave() && toSave().hasAttribute('disabled')), saved.slice()];
  if (toSave()) click(toSave());          // pressed again while it is stored: nothing more is asked
  await tick();
  if (land) land();
  await tick(); hold = false;
  const box1 = S.head(CHAINS), keptAs = $('#synthesisModal .sy-docbar .sy-keep');
  check('Save (0382): the whole thread is saved - once, and with the page\'s word of it, not quietly -; while it is stored the button reads Saving… and cannot be pressed; stored, the bar reads '
    + 'Saved - no button, and where it is kept under the pointer -, the map is drawn again, its box\'s bookmark is saved and its panel says so',
    same(meanwhile, [['Change', 'PDF', 'Saving…'], true, [['all', false]]]) && same(saved, [['all', false]]) && same(bar(), ['Change', 'PDF', 'Saved']) && !toSave()
    && !!keptAs && keptAs.classList.contains('saved') && keptAs.getAttribute('data-act') === null && keptAs.getAttribute('title') === 'Saved with its thread' && same(follows, ['workflow'])
    && box1.saved === true && same(box1.panel.tags.map(t => t[0]).slice(-1), ['saved']), [meanwhile, saved.slice(), bar(), follows.slice(), box1.saved, box1.panel.tags]);
  delete CHAINS[1].bookmark_type;
  const partly = S.head(CHAINS).saved;
  CHAINS[1].bookmark_type = 'trajectory';
  check('a synthesis is saved where every chain it is written from is in Saved workflows: one written from a chain that is not - added since the thread was saved - is not saved, until the '
    + 'thread is saved again', partly === false && S.head(CHAINS).saved === true, partly);
  const art = $('#synthesisModal .sy-doc');
  check('the document: its title and what it is made of, the opening - each chain cited a chip -, the sections numbered with their figures, a number not among those kept marked, the '
    + 'limitations, and the appendix - the key numbers\' table, then the supporting plots (0393) -; its contents on the left',
    text(art.querySelector('h1')) === 'B ahead of A; C level' && /^Synthesis of 3 of the thread's 4 chains: 1 key, 2 supporting · written /.test(text(art.querySelector('.sy-by')))
    && same(art.querySelectorAll('.sy-cite').map(c => c.getAttribute('data-n')), ['1', '2', '1', '1', '2', '4', '1', '1', '2', '1', '2'])
    && same(art.querySelectorAll('h2').map(text), ['1. B is ahead of A', '2. C is level with A', 'Limitations and open questions', 'Appendix: key numbers', 'Appendix: supporting plots'])
    && same(art.querySelectorAll('.sy-numbers td').map(text), ['+0.57 (+0.38 to +0.76) t/ha', 'B - A within soil', 'chain 1', '+0.04 (-0.15 to +0.23) t/ha', 'C - A within soil', 'chain 2'])
    && same(art.querySelectorAll('.sy-flag').map(text), ['0.61']) && art.querySelector('.sy-flag').getAttribute('title') === 'Not among the numbers you kept.'
    && same(art.querySelectorAll('figcaption').map(text), ['Figure 1. Yield by regime chain 1', 'A1. Plot 2 chain 1', 'A2. Regime C chain 2'])
    && same($$('#synthesisModal .sy-toc a').map(text), ['Opening', '1. B is ahead of A', '2. C is level with A', 'Limitations and open questions', 'Appendix: key numbers', 'Appendix: supporting plots']),
    [text(art.querySelector('.sy-by')), art.querySelectorAll('.sy-cite').map(c => c.getAttribute('data-n')), art.querySelectorAll('figcaption').map(text)]);
  // 0393: the parts of the document, listed once
  const written393 = S.state.record.document, named = doc => S.build.parts(doc, false).map(p => p.to + ' ' + p.name), without = keys => Object.assign({}, written393, keys);
  const printed393 = S.build.article(written393, true), found393 = ['>1. B is ahead of A</h2>', '>2. C is level with A</h2>', 'id="sy-limits"', 'id="sy-numbers"', '<table class="ui-table sy-numbers">', 'id="sy-appendix"']
    .map(x => printed393.indexOf(x));
  const led = $$('#synthesisModal .sy-toc a').map(a => { const to = $('#synthesisModal #' + a.getAttribute('data-to')); return [a.getAttribute('data-to'), to ? to.tag : null]; });
  // a heading as a person may type it: the contents carry it as text
  const drawnWith = doc => { S.state.record.document = doc; const html = S.build.doc(); S.state.record.document = written393; return html; };
  const odd = drawnWith(without({ sections: [Object.assign({}, written393.sections[0], { heading: 'A <b>bold</b> & "B"' })].concat(written393.sections.slice(1)) }));
  check('the table of the key numbers stands in the appendix (0393; the product owner: many numbers clutter the beginning of the document): after the limitations and before the supporting '
    + 'plots, however many numbers there are - until then right under the opening. The document\'s parts are listed once, in order, and the document, its contents and its PDF are made '
    + 'from that list: the contents name every part in the document\'s order and each entry leads to its part, and the PDF prints the same order. A document with no number kept has no '
    + 'table, one with no plot left over no plots at its end. A heading is text in the contents, whatever a person typed into it; in print every part is as the PDF has it - a chain '
    + 'cited a quiet chip, in the table too, a figure on the print layout, nothing to click',
    same(named(written393), ['sy-top Opening', 'sy-s0 1. B is ahead of A', 'sy-s1 2. C is level with A', 'sy-limits Limitations and open questions', 'sy-numbers Appendix: key numbers', 'sy-appendix Appendix: supporting plots'])
    && same(named(without({ numbers: [] })).slice(3), ['sy-limits Limitations and open questions', 'sy-appendix Appendix: supporting plots'])
    && same(named(without({ appendix: [] })).slice(3), ['sy-limits Limitations and open questions', 'sy-numbers Appendix: key numbers'])
    && same(named(without({ numbers: [], appendix: [] })).slice(3), ['sy-limits Limitations and open questions'])
    && S.build.parts(written393, false).map(p => p.html).join('') === S.build.article(written393, false) && !/sy-numbers|sy-appendix/.test(S.build.article(without({ numbers: [], appendix: [] }), true))
    && found393.every((at, k) => at > (k ? found393[k - 1] : -1))
    && !/sy-cite|sy-fig|data-act|data-part/.test(printed393) && printed393.includes('<figure class="pdf-chart">') && printed393.includes('<td><span class="cite fig">chain 1</span></td>')
    && same(led, [['sy-top', 'div'], ['sy-s0', 'h2'], ['sy-s1', 'h2'], ['sy-limits', 'h2'], ['sy-numbers', 'h2'], ['sy-appendix', 'h2']])
    && art.querySelector('#sy-numbers').previousElementSibling.getAttribute('data-part') === 'limitations' && !art.querySelector('ul') && art.querySelector('.sy-numbers').nextElementSibling.id === 'sy-appendix'
    && art.querySelector('.sy-block[data-part="opening"]').nextElementSibling.id === 'sy-s0'
    && odd.includes('<a data-act="toc" data-to="sy-s0">1. A &lt;b&gt;bold&lt;/b&gt; &amp; &quot;B&quot;</a>') && !odd.includes('<b>bold</b>') && S.state.record.document === written393,
    [named(written393), found393, led]);

  await tick();
  const figs = art.querySelectorAll('.sy-fig').map(f => [f.className, f.querySelector('.pl').getAttribute('data-act'), pic(f.querySelector('.pl')) || text(f.querySelector('.pl'))]);
  zoomed.length = 0; click(art.querySelector('.sy-fig .pl'));
  check('the document\'s figures are pictures of the plots, drawn at their own size and shrunk to the document\'s width - those in the text and the appendix\'s alike, one a row -; a plot the '
    + 'page did not send says it is not on the page; a click opens the plot full size (0374)',
    same(figs, [['sy-fig', 'zoom', ['data:image/png;base64,1', '1100']], ['sy-fig', 'zoom', 'This plot is not on the page.'], ['sy-fig', 'zoom', 'This plot is not on the page.']])
    && !art.querySelector('.sy-app') && same(zoomed.map(z => [z[0], z[1].layout.title.text]), [['chain 1 · plot 1', 'Yield by regime']]), [figs, zoomed]);
  const printed = []; images.length = 0;
  global.printLayout = l => Object.assign({}, l, { paper_bgcolor: '#ffffff' }); global.renderPdfHead = m => '<div class="head">' + m.title + '</div>';
  global.dressForPrint = () => {}; global.printNode = async (box, name) => { printed.push([name, box.querySelectorAll('img').map(i => i.getAttribute('src'))]); };
  click($('#synthesisModal [data-act="pdf"]')); await tick();
  check('PDF: the figures as pictures on the print layout - white paper -, at the size the plots were made for (0374); the appendix one a row as on screen',
    same(printed, [['B ahead of A; C level', ['data:image/png;base64,1']]]) && same(images.map(([f, o]) => [f.layout.paper_bgcolor, f.layout.width, f.layout.height, o.width, o.height, o.scale]), [['#ffffff', 1100, 450, 1100, 450, 2]]),
    [printed, images]);
  ['printLayout', 'renderPdfHead', 'dressForPrint', 'printNode'].forEach(k => { delete global[k]; });

  // ---- the document asked about (0387): the bar's Ask opens a line under the paragraph; the answer is a note there
  const modalEl = $('#synthesisModal'), article = () => $('#synthesisModal .sy-doc'), askLine = () => $('#synthesisModal .sy-doc .xp-ask'), askBox = () => askLine() && askLine().querySelector('input');
  const passageMarks = () => $$('#synthesisModal .sy-doc .xp-mark').map(m => m.getAttribute('data-k') + ':' + m.textContent + (m.classList.contains('lost') ? ' (lost)' : ''));
  const notesIn = () => $$('#synthesisModal .sy-doc .xp-note').filter(n => !n.classList.contains('xp-ask'));
  const foldsOf = n => n.querySelectorAll('details').map(d => [d.querySelector('summary').textContent, d.hasAttribute('open'), d.classList.contains('live'), d.querySelector('.a').textContent]);
  const wait = (ms = 5) => new Promise(r => setTimeout(r, ms));
  const type = words => { askBox().value = words; modalEl.dispatch('input', askBox()); };
  const P1 = 'more grain than A', X = (passage, quote, question, answer) => ({ tab: 'synthesis', view: '', passage, at: 0, quote, question, answer, cost: 0.01, when: 1795950100 });
  const at1 = S.asks.place(sel.pick(article(), P1));
  check('the document is a place where text is selected and asked about (0387): while it is on screen its element is the page\'s to offer the bar in; a selection in it has a place - the '
    + 'passage as the document\'s text has it and which of its occurrences, the words selected -, which stands in the synthesis',
    S.asks.root() === article() && !!article() && same(at1, { passage: P1, at: 0, quote: P1, tab: 'synthesis', view: '' }), at1);
  calls.length = 0;
  S.asks.start(at1);
  const opened1 = { marks: passageMarks(), form: askLine().tag, after: askLine().previousElementSibling.tag, block: askLine().previousElementSibling.className + ':' + askLine().previousElementSibling.firstElementChild.tag, focus: doc.activeElement === askBox(), hint: askBox().getAttribute('placeholder'),
                    most: askBox().getAttribute('maxlength'), named: askBox().getAttribute('aria-label'), button: askLine().querySelector('button').getAttribute('type') + ':' + askLine().querySelector('button').getAttribute('title'),
                    notes: notesIn().length, calls: calls.length };
  modalEl.dispatch('submit', askLine()); await tick();
  const emptySent = calls.length;
  type('Why does B lead?');
  doc.dispatch('keydown', doc.body, { key: 'Escape' });
  const escaped = [!!askLine(), passageMarks().length, modalEl.style.display, S.state.line];
  S.asks.start(at1); modalEl.dispatch('focusout', askBox());
  const leftEmpty = [!!askLine(), modalEl.style.display];
  S.asks.start(at1); type('Why does B lead?'); modalEl.dispatch('focusout', askBox());
  const leftTyped = [!!askLine(), S.state.line.question];
  check('Ask on a selection opens a line under the passage\'s paragraph - under the box that holds it, since a text is drawn block by block (0389) - option A of the product owner\'s mockups: the question is typed where its answer will stand. The passage is '
    + 'marked, the line is a form with its field and its button, the cursor in the field, which says what it is for; nothing is asked yet, and with nothing typed nothing is sent. '
    + 'Escape takes the line away and leaves the dialog; so does leaving the field with nothing typed - a question typed stays, as typed',
    same(opened1, { marks: ['0:' + P1], form: 'form', after: 'div', block: 'sy-block:p', focus: true, hint: 'Ask about the words you selected', most: '4000', named: 'Ask about the words you selected', button: 'submit:Ask', notes: 0, calls: 0 }) && emptySent === 0
    && same(escaped, [false, 0, 'flex', null]) && same(leftEmpty, [false, 'flex']) && same(leftTyped, [true, 'Why does B lead?']), [opened1, emptySent, escaped, leftEmpty, leftTyped]);
  // the question sent: the answer is shown as it is written - the reader here stops after each line of the stream until the suite lets it go on
  let answerNow; answers['/synthesis/ask'] = () => new Promise(r => { answerNow = lines => r({ lines }); });
  const plainRead = window.ArchitectUI.readStream, gates = [];
  window.ArchitectUI.readStream = async (r, each) => { for (const l of (await r.text()).split('\n').filter(x => x.trim())) { each(JSON.parse(l)); await new Promise(go => gates.push(go)); } };
  const next = async () => { gates.shift()(); await tick(); };
  let kept1 = false; toasts.length = 0;
  modalEl.dispatch('submit', askLine(), { preventDefault() { kept1 = true; } }); await tick();
  const X1 = X(P1, P1, 'Why does B lead?', 'It leads on every soil.');
  const meantime = { call: calls[calls.length - 1], line: !!askLine(), note: notesIn().map(foldsOf), under: notesIn()[0] && notesIn()[0].previousElementSibling.tag, marks: passageMarks(), holds: S.holds(),
                   said: toasts.slice(-1)[0], change: $('#synthesisModal [data-act="change"]').hasAttribute('disabled'), place: S.asks.place(sel.pick(article(), 'A third sentence')), busy: S.state.busy };
  answerNow([{ text: 'It ' }, { text: 'leads on every soil.' }, { synthesis: { asked: [X1] } }]); await tick();
  const live1 = notesIn().map(foldsOf);
  await next();
  const live2 = notesIn().map(foldsOf);
  await next(); await next();
  window.ArchitectUI.readStream = plainRead;
  const answered = { note: notesIn().map(foldsOf), under: notesIn()[0].previousElementSibling.tag, marks: passageMarks(), record: S.state.record.asked, page: S.records.t1.record.asked, holds: S.holds(),
                     change: $('#synthesisModal [data-act="change"]').hasAttribute('disabled'), line: !!askLine() };
  check('the question sent - by the form, whose own sending the page keeps from the browser: the passage as placed, the words selected and the question go to the server with the thread and '
    + 'its chains. While the answer is written the line has given way to the passage\'s note, open on the question, under the paragraph; nothing starts beside it - the page says an '
    + 'answer is being written -, Change is held, and no other passage can be asked about. The answer shows as it is written',
    kept1 && same(meantime.call, ['/synthesis/ask', { thread_id: 't1', chains: [{ n: 1, id: '101', plots: 2 }, { n: 2, id: '102', plots: 1 }, { n: 3, id: '103', plots: 0 }, { n: 4, id: '104', plots: 1 }],
                                                    passage: P1, at: 0, quote: P1, question: 'Why does B lead?' }])
    && meantime.line === false && same(meantime.note, [[['Why does B lead?', true, true, '']]]) && meantime.under === 'div' && same(meantime.marks, ['0:' + P1]) && meantime.holds === true
    && meantime.said === 'An answer is being written. Wait for it.' && meantime.change === true && meantime.place === null && meantime.busy === 'ask'
    && same(live1, [[['Why does B lead?', true, true, 'It']]]) && same(live2, [[['Why does B lead?', true, true, 'It leads on every soil.']]]), [meantime, live1, live2]);
  check('... answered: what the server keeps is what the document is drawn with - the passage stays marked, and its note stands under the paragraph with the question and the answer; the '
    + 'exchange is the synthesis\'s, on the page\'s copy of its record too; nothing is held any more',
    same(answered, { note: [[['Why does B lead?', true, false, 'It leads on every soil.']]], under: 'div', marks: ['0:' + P1], record: [X1], page: [X1], holds: false, change: false, line: false }), answered);
  sel.clear();
  click($('#synthesisModal .sy-doc .xp-mark')); await wait();
  const shutNote = notesIn().length;
  sel.pick(article(), 'grain'); click($('#synthesisModal .sy-doc .xp-mark')); await wait();
  const stillShut = notesIn().length;
  sel.clear(); click($('#synthesisModal .sy-doc .xp-mark')); await wait();
  const openNote = notesIn().length;
  const inMark = S.asks.place(sel.pick(article(), 'grain than')), at2 = S.asks.place(sel.pick(notesIn()[0], 'every soil'));
  sel.clear(); click($('#synthesisModal .sy-doc .xp-mark')); await wait();
  S.asks.start(inMark);
  const overLine = [notesIn().length, askLine().previousElementSibling === notesIn()[0]];
  doc.dispatch('keydown', doc.body, { key: 'Escape' });
  S.asks.start(at2);
  const underNote = askLine().previousElementSibling === notesIn()[0];
  const X2 = X(P1, 'every soil', 'Also on sand?', 'On sand it cannot be told.');
  answers['/synthesis/ask'] = () => ({ lines: [{ synthesis: { asked: [X1, X2] } }] });
  type('Also on sand?'); modalEl.dispatch('submit', askLine()); await tick();
  const followed = { sent: (c => [c.passage, c.at, c.quote, c.question])(calls[calls.length - 1][1]), note: notesIn().map(foldsOf), marks: passageMarks() };
  check('a click on a marked passage shuts its note, and opens it again - not where the press ended as a selection, which is the bar\'s. Words selected in the marked passage, or in its '
    + 'note, are asked about at that passage: its note opens where it was shut, the line stands under the note, and the answer joins it - the newest open, each earlier question a line',
    same([shutNote, stillShut, openNote], [0, 0, 1]) && same(inMark, { passage: P1, at: 0, quote: 'grain than', tab: 'synthesis', view: '' })
    && same(at2, { passage: P1, at: 0, quote: 'every soil', tab: 'synthesis', view: '' }) && same(overLine, [1, true]) && underNote
    && same(followed, { sent: [P1, 0, 'every soil', 'Also on sand?'], note: [[['Why does B lead?', false, false, 'It leads on every soil.'], ['Also on sand?', true, false, 'On sand it cannot be told.']]], marks: ['0:' + P1] }),
    [shutNote, stillShut, openNote, inMark, at2, overLine, underNote, followed]);
  // the words of a selection, read with the open note where it is (0388)
  const readWith = [], plainWords = sel.selection.toString;
  sel.selection.toString = () => { readWith.push(notesIn().map(n => [n.hidden === true, n.style.visibility || ''])); return plainWords(); };
  const across = S.asks.place(sel.pick(article(), 'sentence.' + notesIn()[0].textContent + '1. B is'));
  const acrossRead = readWith.splice(0), shownAgain = notesIn().map(n => [n.hidden === true, n.style.visibility || '']);
  const below = S.asks.place(sel.pick(article(), 'B leads by')), belowRead = readWith.splice(0);
  S.asks.place(sel.pick(notesIn()[0], 'every soil'));
  const withinRead = readWith.splice(0);
  sel.selection.toString = plainWords;
  check('the words of a selection are read with nothing moved (0388): a selection that runs across the open note holds none of its words - the note is veiled in its place meanwhile, never '
    + 'taken out of the layout, and shown as before -; one under the note, and one in it, leave it as it is. Until then the note was taken out for a moment: the document scrolled under a '
    + 'selection below it, and the bar went as it came',
    across && across.quote === 'sentence.1. B is' && across.passage === 'sentence.1. B is' && same(acrossRead, [[[false, 'hidden']]]) && same(shownAgain, [[false, '']])
    && below && below.quote === 'B leads by' && same(belowRead, [[[false, '']]]) && same(withinRead, [[[false, '']]]), [across, acrossRead, shownAgain, below, belowRead, withinRead]);
  // a second passage, in the limitations - a passage of paragraphs (0400), no list: the line and the note stand under its paragraph, as under one of any text; a question being typed stays when the dialog is drawn again
  const P3 = 'Six seasons only';
  S.asks.start(S.asks.place(sel.pick(article(), P3)));
  const inItem = [askLine().parent.tag, passageMarks()];
  type('Only six?'); sel.clear(); click($('#synthesisModal .sy-doc .xp-mark[data-k="0"]')); await wait();
  const redrawn = [askBox().getAttribute('value'), doc.activeElement === askBox(), notesIn().length];
  const X3 = X(P3, P3, 'Only six?', 'Yes: the trial ran six seasons.');
  answers['/synthesis/ask'] = () => ({ lines: [{ synthesis: { asked: [X1, X2, X3] } }] });
  modalEl.dispatch('submit', askLine()); await tick();
  const second = { note: notesIn().map(foldsOf), within: notesIn()[0].parent.tag, marks: passageMarks() };
  check('... a passage of the limitations is asked about as one of any text is (0400: they are paragraphs, each in its box) - the line, then the note, under the paragraph. A '
    + 'question being typed stays, and the cursor with it, when the dialog is drawn again - here by another note shut. One note is open at a time: the newest asked',
    same(inItem, ['article', ['0:' + P1, '1:' + P3]]) && same(redrawn, ['Only six?', true, 0])
    && same(second, { note: [[['Only six?', true, false, 'Yes: the trial ran six seasons.']]], within: 'article', marks: ['0:' + P1, '1:' + P3] }), [inItem, redrawn, second]);
  // no answer: the reason is said, and the question goes
  const tryAsk = async (answer, words) => { answers['/synthesis/ask'] = answer; toasts.length = 0; S.asks.start(S.asks.place(sel.pick(article(), 'A third sentence'))); type(words); modalEl.dispatch('submit', askLine()); await tick();
    return [toasts.slice(), passageMarks().length, !!askLine(), S.state.record.asked.length, S.holds(), S.state.busy]; };
  const failedAsk = await tryAsk(() => ({ lines: [{ synthesis: { error: 'No answer was written: the provider is away' } }] }), 'Which?');
  const refusedAsk = await tryAsk(() => ({ lines: [{ error: 'authorization_failed', message: 'You need $0.010 per query but your balance is $0.00.' }] }), 'Which?');
  const noServer = await tryAsk('down', 'Which?');
  check('no answer: the reason is said - the server\'s own; a refusal of the account\'s in its message, not its code; a server that cannot be reached -, the question goes with its mark, '
    + 'what was asked before stays, and nothing is held',
    same(failedAsk, [['No answer was written: the provider is away'], 2, false, 3, false, '']) && same(refusedAsk, [['You need $0.010 per query but your balance is $0.00.'], 2, false, 3, false, ''])
    && same(noServer, [['Nothing came back: the server could not be reached.'], 2, false, 3, false, '']), [failedAsk, refusedAsk, noServer]);

  // ---- the box written; a cite; the next Write asks first
  const lit = S.head(CHAINS);
  check('the map\'s box, written: how many chains and the day; the pointer on it lights the boxes it is written from - the key ones and the others apart, by their places -; the panel says its '
    + 'title and the opening\'s first two sentences, without the chips, and the rows of what it holds; its button opens it',
    lit.written === true && /^3 chains · /.test(lit.sub) && same(lit.lit, { key: [0], sup: [1, 3] }) && lit.panel.go === 'Open' && same(lit.panel.tags[0], ['3 chains', 'kernel']) && lit.saved === true
    && lit.panel.said === 'B ahead of A; C level\n\nB gives more grain than A. C is level with A.'
    && same(lit.panel.rows.match(/<span>[^<]*<\/span><b>[^<]*<\/b>/g).slice(0, 4), ['<span>Key</span><b>chain 1</b>', '<span>Supporting</span><b>chains 2 and 4</b>', '<span>Plots</span><b>1 in the text, 2 at the end</b>', '<span>Numbers</span><b>2</b>']),
    lit);
  // ---- the thBox on the map, drawn: at the top, joined to none; the chains moved down under it; the pointer on it lights the chains it names
  const drawer = doc.createElement('div'); doc.body.appendChild(drawer);
  drawer.innerHTML = fragment(fs.readFileSync(path.join(web, 'templates', 'index.html'), 'utf8'), 'workflowMapModal');
  doc.createElementNS = (ns, tag) => doc.createElement(tag);
  global.extractTaskFromResponse = r => ({ task: '', originalQuestion: r.queryText }); global.extractPlotDataFromResponse = () => null;
  require(path.join(__dirname, '..', '..', 'tools', 'fixtures', 'dagre_stub.js')); global.dagre = window.dagre;
  const realGraph = require(path.join(web, 'static', 'js', 'workflowGraph.js')) && window.WorkflowGraph;
  const shown = CHAINS.slice(0, 4), openings = [];
  realGraph.render(doc.getElementById('workflowMapContainer'), shown, 0, null, Object.assign({}, lit, { open: () => openings.push('open') }));
  const wrap = doc.querySelector('#workflowMapContainer .wf-graph'), thBox = wrap.querySelector('.wf-thread'), chainBoxes = wrap.querySelectorAll('.wf-node');
  const span = [Math.min(...chainBoxes.map(b => parseFloat(b.style.left))), Math.max(...chainBoxes.map(b => parseFloat(b.style.left) + parseFloat(b.style.width)))];
  const markOf = b => (m => (m ? [m.className, /^<svg/.test(m.innerHTML)] : null))(b.querySelector('.wf-thread-mark'));      // the box's bookmark: its classes, and that it is the icon
  const drawn = { cls: thBox.className, said: text(thBox), mark: markOf(thBox), top: thBox.style.top, first: parseFloat(chainBoxes[0].style.top), chains: chainBoxes.length, joined: wrap.querySelectorAll('.wf-edge').length,
                  centre: parseFloat(thBox.style.left) + parseFloat(thBox.style.width) / 2 - (span[0] + span[1]) / 2, bar: doc.querySelectorAll('#workflowMapContainer .wf-bar').length };
  thBox.dispatch('mouseenter');
  const over = { lit: wrap.className, key: chainBoxes.map((b, i) => (b.classList.contains('wf-node--key') ? i : -1)).filter(i => i >= 0), sup: chainBoxes.map((b, i) => (b.classList.contains('wf-node--sup') ? i : -1)).filter(i => i >= 0),
                 panel: text(doc.getElementById('nodeTaskContent').querySelector('.wf-title')), go: text(doc.getElementById('nodeTaskContent').querySelector('.wf-go')) };
  thBox.dispatch('mouseleave');
  const after = [wrap.className, chainBoxes.filter(b => /wf-node--(key|sup)/.test(b.className)).length];
  thBox.dispatch('click'); doc.getElementById('nodeTaskContent').querySelector('.wf-go').dispatch('click'); thBox.dispatch('dblclick');
  realGraph.render(doc.getElementById('workflowMapContainer'), shown, 0, null, Object.assign({}, lit, { saved: false }));
  const unsavedMark = markOf(doc.querySelector('#workflowMapContainer .wf-thread'));
  check('the map draws the box: at the top, over the chains and centred on them (0375; at the right until then), joined to no chain - no chain box of its own -, the chains moved down '
    + 'under it, and no bar; the pointer on it lights the boxes it names, key and supporting apart, and the panel says it with its button; the pointer gone, nothing is lit; a click picks it, '
    + 'and its button - or a double click - opens it. The box carries the synthesis\'s bookmark (0382): marked saved where it is, and not where it is not',
    same(drawn.mark, ['wf-thread-mark saved', true]) && same(unsavedMark, ['wf-thread-mark', true])
    && drawn.cls === 'wf-thread' && drawn.said === 'Synthesis 3 chains · ' + lit.sub.split(' · ')[1] && drawn.top === '30px' && drawn.first >= 30 + 82 && drawn.chains === 4 && drawn.joined === 3
    && drawn.centre === 0 && drawn.bar === 0
    && over.lit === 'wf-graph wf-lit' && same(over.key, [0]) && same(over.sup, [1, 3]) && over.panel === 'Synthesis' && over.go === 'Open' && same(after, ['wf-graph', 0])
    && thBox.classList.contains('wf-node--picked') && same(openings, ['open', 'open']), [drawn, over, after, openings]);
  realGraph.render(doc.getElementById('workflowMapContainer'), shown, 0, null, null);
  const none = [doc.querySelectorAll('#workflowMapContainer .wf-thread, #workflowMapContainer .wf-bar').length, parseFloat(doc.querySelector('#workflowMapContainer .wf-node').style.top)];
  realGraph.render(doc.getElementById('workflowMapContainer'), shown, 0, null, Object.assign({}, startBar, { open: () => openings.push('start') }));
  const frame = doc.getElementById('workflowMapContainer'), barEl = frame.querySelector('.wf-bar');
  const barDrawn = { kids: frame.elements.map(e => e.className), said: text(barEl), button: barEl.querySelector('button').getAttribute('type'), box: frame.querySelectorAll('.wf-thread').length,
                     top: parseFloat(frame.querySelector('.wf-node').style.top), panel: text(doc.getElementById('nodeTaskContent').querySelector('.wf-title')) };
  barEl.querySelector('.wf-bar-go').dispatch('click');
  check('... a map given none has no box and no bar, its chains standing from the top. None written yet (0375): a bar over the drawing - in the frame, before the drawing and none of '
    + 'it, so the zoom leaves it as it is - with the icon, the words and its button, Create Synthesis, which opens the dialog; no box, the chains standing from the top as with none; the panel '
    + 'holds the chain in use',
    same(none, [0, 30]) && same(barDrawn, { kids: ['wf-bar', 'wf-graph'], said: 'No synthesis yet: synthesise all chains into single document Create Synthesis', button: 'button', box: 0, top: 30, panel: 'Chain 1' })
    && /^<svg/.test(barEl.innerHTML) && same(openings.slice(-1), ['start']), [none, barDrawn, openings]);

  calls.length = 0;
  click($('#synthesisModal [data-act="change"]'));
  const back = [S.state.step, rows().length];
  click($('#synthesisModal [data-act="next"]')); await tick();
  const boxAgain = [wish().textContent, wish().hasAttribute('disabled')];
  click($('#synthesisModal [data-act="write"]'));
  const asked = [text($('#synthesisModal .sy-confirm')), $('#synthesisModal [data-act="write"]').hasAttribute('disabled'), calls.length];
  click($('#synthesisModal [data-act="keep"]'));
  check('a synthesis written: Change goes back to Pick with the marks, and on to the outline as it was, with no call; Write again first says it replaces the one written - and, where the '
    + 'document was asked about, what was asked with it (0387) -, and Keep it writes nothing',
    same(back, ['pick', 4]) && /^This replaces the synthesis written on .+, and what was asked about it\. Replace Keep it$/.test(asked[0]) && asked[1] === true && asked[2] === 0 && !$('#synthesisModal .sy-confirm') && calls.length === 0
    && S.WORDS.replace('3 Dec 2026', false, false) === 'This replaces the synthesis written on 3 Dec 2026.', [back, asked]);
  wish().value = 'Keep it short.'; $('#synthesisModal').dispatch('input', wish());
  click($('#synthesisModal [data-act="outline-again"]')); await tick();
  const replanned = [calls.map(c => [c[0], c[1].again, c[1].instructions]), wish().textContent];
  // ---- written again in a thread that is saved: the thread is kept whole with it, and nothing is said
  saved.length = 0;
  answers['/synthesis/write'] = { lines: [{ synthesis: { picks: PICKS, outline: OUTLINE, document: DOC } }] };
  click($('#synthesisModal [data-act="write"]')); click($('#synthesisModal [data-act="replace"]')); await tick();
  check('written again in a thread that is in Saved workflows (0382): the thread is saved whole with it, quietly - so a chain added since, and cited, is kept too -, and the bar reads Saved',
    S.state.step === 'doc' && same(saved, [['all', true]]) && same(bar(), ['Change', 'PDF', 'Saved']), [S.state.step, saved.slice(), bar()]);
  check('... and what was asked about the document written before is gone with it (0387): the record that comes back holds none, and the new document has no mark',
    !('asked' in S.state.record) && $$('#synthesisModal .sy-doc .xp-mark').length === 0 && $$('#synthesisModal .sy-doc .xp-note').length === 0, S.state.record.asked);
  const rewritten = (c => [c[0], c[1].instructions])(calls[calls.length - 1]);
  check('the person\'s instructions, a synthesis written (0386): back at the Outline the box holds those it was written under, to change; changed, they go with an outline asked for again - '
    + 'made under them -, stand in the box still, and go with the writing that replaces the document',
    same(boxAgain, [TYPED, false]) && same(replanned, [[['/synthesis/outline', true, 'Keep it short.']], 'Keep it short.']) && same(rewritten, ['/synthesis/write', 'Keep it short.']),
    [boxAgain, replanned, rewritten]);
  // opened again: the marks stand, no note open; a passage the document has no more keeps its note at the foot; the PDF has neither
  click($('#synthesisModal [data-act="close"]'));
  const rootShut = [S.asks.root(), $('#synthesisModal').innerHTML];
  S.records.t1.record.asked = [X1, X2, X3];      // as the server keeps what was asked, and gives it to a page with the record
  S.head(CHAINS).open(); await tick();
  const again387 = [passageMarks(), notesIn().length, !!askLine(), S.state.step];
  sel.clear(); click($('#synthesisModal .sy-doc .xp-mark')); await wait();
  const leftOpen = notesIn().length;
  click($('#synthesisModal [data-act="close"]')); S.head(CHAINS).open(); await tick();
  const openedShut = notesIn().length;
  const whole = S.state.record.document;
  S.state.record.document = Object.assign({}, whole, { opening: 'Another opening, written by hand [chain 1].' });
  click($('#synthesisModal [data-act="close"]')); S.head(CHAINS).open(); await tick();
  const lost = [passageMarks(), $('#synthesisModal .sy-doc .xp-lost') && $('#synthesisModal .sy-doc .xp-lost').parent === article()];
  sel.clear(); click($('#synthesisModal .sy-doc .xp-mark.lost')); await wait();
  const lostNote = [notesIn().map(n => foldsOf(n).length), notesIn()[0] && notesIn()[0].previousElementSibling.className];
  S.state.record.document = whole;
  click($('#synthesisModal [data-act="close"]')); S.head(CHAINS).open(); await tick();
  check('opened again, the document shows what was asked about it: its passages marked, no note open - whatever note the opening before left open - and none of it while the dialog is shut: shut, the dialog holds nothing, so no mark of its own is left in the page. A passage the document has no more keeps '
    + 'its mark at the document\'s foot, and its note opens there. The PDF, drawn of its own, has no mark and no note',
    same(rootShut, [null, '']) && same(again387, [['0:' + P1, '1:' + P3], 0, false, 'doc']) && same([leftOpen, openedShut], [1, 0]) && same(lost, [['1:' + P3, '0:' + P1 + ' (lost)'], true]) && same(lostNote, [[2], 'xp-lost'])
    && !/xp-/.test(S.build.article(whole, true)) && same(passageMarks(), ['0:' + P1, '1:' + P3]), [rootShut, again387, lost, lostNote]);

  // ---- the document's texts changed by hand (0389): the bar's Edit opens the text a selection stands in, where it stands; Save keeps it with the synthesis
  const editBox = () => $('#synthesisModal .sy-doc .xp-edit'), editText = () => editBox() && editBox().querySelector('textarea');
  const editButtons = () => editBox().querySelectorAll('button').map(b => [text(b), b.getAttribute('type'), b.hasAttribute('disabled') || b.disabled === true]);
  const saveButton = () => editBox().querySelector('button[type="submit"]');
  const retype = words => { editText().value = words; modalEl.dispatch('input', editText()); };
  const saveEdit = async () => { modalEl.dispatch('submit', editBox()); await tick(); };
  const blockAt = (part, sec, block) => article().querySelectorAll('[data-part="' + part + '"]').find(e => e.getAttribute('data-sec') === sec && e.getAttribute('data-block') === block);
  const partOf = (root, words) => S.edits.part(sel.pick(root, words));
  const reopen = async () => { click($('#synthesisModal [data-act="close"]')); S.head(CHAINS).open(); await tick(); };
  const A = 'B leads by +0.57 t/ha [chain 1] (Figure 1), not 0.61.', B = 'It holds on every soil [chain 4].', OPENING = whole.opening;
  // a section of two blocks, with more blank lines between them than one; two points; and a passage asked about where its words stood a second time - the document has them once
  S.records.t1.record.document = Object.assign({}, whole, { sections: [Object.assign({}, whole.sections[0], { text: A + '\n\n\n' + B + '\n' }), whole.sections[1]], limitations: ['Six seasons only [chain 1].', 'One site.'] });
  S.records.t1.record.asked = [X1, X2, X3, Object.assign(X('A third sentence', 'A third sentence', 'Which?', 'The third.'), { at: 1 })];
  await reopen();
  const drawn388 = article().querySelectorAll('[data-part]').map(e => [e.tag + (e.className ? '.' + e.className : ''), e.getAttribute('data-part'), e.getAttribute('data-sec'), e.getAttribute('data-block')]);
  const places = [partOf(article().querySelector('h1'), 'ahead of A'), partOf(article(), 'gives more'), partOf(article().querySelector('#sy-s1'), 'is level'), partOf(article(), 'B leads by'),
                  partOf(blockAt('section', '0', '1'), 'every soil'), partOf(article(), 'One site')];
  const noPlace = [partOf(article().querySelector('.sy-numbers'), 'within soil'), partOf(article().querySelector('figcaption'), 'Yield by'), partOf(article().querySelector('.sy-by'), 'Synthesis of'),
                   partOf(article().querySelector('#sy-limits'), 'Limitations'), partOf(article().querySelector('.xp-lost'), 'A third')];
  const twoBlocks = partOf(article(), '0.61.\nIt holds'), raw = n => (n.nodeType === 3 ? n.data : n.children.map(raw).join(''));
  // a paragraph selected from its end to the line above: the selection begins at the heading's last letter, or takes the heading whole; and one that ends in the numbers' table,
  // which follows the limitations (0393)
  const h0 = article().querySelector('#sy-s0'), b0 = blockAt('section', '0', '0'), shownAs = raw(b0).replace(/\s+/g, ' ').trim();      // as the page shows the block: a chain cited is a chip
  const fromHeading = [partOf(article(), raw(h0).slice(-1) + raw(b0)), partOf(article(), raw(h0) + raw(b0)), partOf(article(), raw(h0) + 'B leads')];
  const tableToo = partOf(article(), 'One site.' + raw(article().querySelector('.sy-numbers').previousElementSibling) + raw(article().querySelector('.sy-numbers')).slice(0, 30));
  sel.clear(); click($('#synthesisModal .sy-doc .xp-mark[data-k="1"]')); await wait();
  const inNote = [notesIn()[0].parent.tag, notesIn()[0].previousElementSibling.getAttribute('data-part'), partOf(notesIn()[0], 'ran six')];
  check('the document\'s texts as Edit finds them (0389): the title, each section\'s heading, each block of the opening and of a section\'s text - what stands between blank lines, in a box of '
    + 'its own -, each paragraph of the limitations, a block as those (0400). A selection in one has a place: which text, of which section, which block, and the words selected. One that runs through several texts '
    + 'is the text\'s that holds most of it (0391), with the words it holds of that text: a paragraph selected from its end to the line above - which begins at the heading\'s last '
    + 'letter, or takes the heading whole - is the paragraph\'s, where until then it was the heading\'s; what it holds of the numbers\' table counts for no text. None in the numbers\' table, under a '
    + 'figure, in the line under the title, in a heading every synthesis has, in the line of a passage the document lost - nor in what was asked: its note stands under the paragraph of '
    + 'its passage, in the article and in no text\'s box (0400)',
    same(drawn388, [['h1', 'title', null, null], ['div.sy-block', 'opening', null, '0'], ['h2', 'heading', '0', null], ['div.sy-block', 'section', '0', '0'], ['div.sy-block', 'section', '0', '1'],
                    ['h2', 'heading', '1', null], ['div.sy-block', 'section', '1', '0'], ['div.sy-block', 'limitations', null, '0'], ['div.sy-block', 'limitations', null, '1']])
    && !article().querySelector('[hidden]') && !article().querySelector('.xp-edit')
    && same(places, [{ part: 'title', sec: null, block: null, quote: 'ahead of A' }, { part: 'opening', sec: null, block: 0, quote: 'gives more' }, { part: 'heading', sec: 1, block: null, quote: 'is level' },
                     { part: 'section', sec: 0, block: 0, quote: 'B leads by' }, { part: 'section', sec: 0, block: 1, quote: 'every soil' }, { part: 'limitations', sec: null, block: 1, quote: 'One site' }])
    && same(twoBlocks, { part: 'section', sec: 0, block: 1, quote: 'It holds' }) && same(noPlace, [null, null, null, null, null]) && same(inNote, ['article', 'limitations', null])
    && same(fromHeading, [{ part: 'section', sec: 0, block: 0, quote: shownAs }, { part: 'section', sec: 0, block: 0, quote: shownAs }, { part: 'heading', sec: 0, block: null, quote: raw(h0) }])
    && shownAs === 'B leads by +0.57 t/ha chain 1 (Figure 1), not 0.61.'
    && raw(article().querySelector('.sy-numbers').previousElementSibling) === 'Appendix: key numbers' && same(tableToo, { part: 'limitations', sec: null, block: 1, quote: 'One site.' }),
    [drawn388, places, twoBlocks, noPlace, inNote, fromHeading, tableToo]);
  // Edit: the box in the text's place
  const openingBlock = () => blockAt('opening', null, '0'), asDrawn = text(openingBlock());
  sel.clear(); click($('#synthesisModal .sy-doc .xp-mark[data-k="0"]')); await wait();
  S.asks.start(S.asks.place(sel.pick(article(), 'C is level')));
  const before388 = [notesIn().length, !!askLine()];
  calls.length = 0;
  S.edits.start(partOf(article(), 'gives more'));
  const box388 = { form: editBox().tag + '.' + editBox().className, after: [editBox().previousElementSibling === openingBlock(), openingBlock().hasAttribute('hidden')], holds: editText().textContent,
                   most: editText().getAttribute('maxlength'), buttons: editButtons(), hint: text(editBox().querySelector('.hint')), focus: doc.activeElement === editText(),
                   selected: [editText().selectionStart, editText().selectionEnd], line: !!askLine(), notes: notesIn().length, marks: passageMarks(), inBox: editText().children.length, calls: calls.length };
  const meanwhile388 = [S.asks.place(sel.pick(article().querySelector('h1'), 'ahead of A')), partOf(article().querySelector('h1'), 'ahead of A')];
  S.asks.start({ passage: 'ahead of A', at: 0, quote: 'ahead of A', tab: 'synthesis', view: '' });
  check('Edit on a selection opens the text where it stands, as the product owner\'s mockup drew it: the block is hidden - its words stay in the document, so a passage asked about there '
    + 'keeps its mark - and its box follows it: a form with the text as it was written, plain, a chain cited as [chain 1]; as long as the engine keeps a text at most; Save and Cancel '
    + 'under it, and a word that the citation stays a link. The cursor is in the box, and the words selected are selected there, so typing replaces them. The open note and a question being '
    + 'typed go; nothing is asked of the server. What the box holds is no part of the document\'s text: no passage is marked in it. Meanwhile no passage is asked about and no other text opened',
    same(before388, [1, true])
    && same(box388, { form: 'form.xp-edit opening', after: [true, true], holds: OPENING, most: '12000', buttons: [['Save', 'submit', false], ['Cancel', 'button', false]], hint: '[chain 1] stays a link to chain 1',
                      focus: true, selected: [2, 12], line: false, notes: 0, marks: ['0:' + P1, '1:' + P3, '2:A third sentence (lost)'], inBox: 1, calls: 0 })
    && same(meanwhile388, [null, null]) && !askLine() && S.state.line === null, [before388, box388, meanwhile388]);
  // what is typed; a drawing of the dialog; a text emptied; Escape, Cancel, nothing changed
  retype('B gives much more grain than A [chain 1].');
  editText().setSelectionRange(7, 11);
  sel.clear(); click($('#synthesisModal .sy-doc .xp-mark[data-k="1"]')); await wait();
  const redrawn388 = [editText().textContent, doc.activeElement === editText(), [editText().selectionStart, editText().selectionEnd], notesIn().length, S.state.edit.was === OPENING];
  retype('  \n ');
  const emptied = [saveButton().disabled, S.state.edit.text];
  sel.clear(); click($('#synthesisModal .sy-doc .xp-mark[data-k="1"]')); await wait();      // the dialog drawn again with the box emptied: the box is drawn as it stands (edit.js, 0390)
  const emptiedDrawn = [saveButton().hasAttribute('disabled'), editText().textContent];
  await saveEdit();
  const keptOpen = [calls.length, !!editBox()];
  retype('x');
  const typedAgain = saveButton().disabled;
  doc.dispatch('keydown', doc.body, { key: 'Escape' });
  const escaped388 = [!!editBox(), modalEl.style.display, S.state.edit, openingBlock().hasAttribute('hidden'), text(openingBlock()) === asDrawn];
  doc.activeElement.blur();      // nothing has the cursor: the mini DOM lets a field the dialog no longer holds go on saying it has
  const unfocused = doc.activeElement === doc.body;
  S.edits.start(partOf(article(), 'gives more'));
  const focused = [unfocused, doc.activeElement === editText()];
  retype('Thrown away.');
  click(editBox().querySelector('[data-act="unedit"]'));
  const cancelled = [!!editBox(), text(openingBlock()) === asDrawn];
  S.edits.start(partOf(article(), 'gives more'));
  await saveEdit();
  const unchanged = [!!editBox(), calls.length];
  check('what is typed into the box is taken as it is typed: the dialog drawn again - here by a note opened - shows it, the cursor where it was. Save is there while the text can be saved: '
    + 'the one block a text has is not left empty - in a dialog drawn again neither. Escape takes the box away and leaves the dialog; so does Cancel: the text stands as it was - and a box opened next has the cursor, '
    + 'whatever had it before. Save with nothing changed shuts the box, and sends nothing',
    same(redrawn388, ['B gives much more grain than A [chain 1].', true, [7, 11], 1, true]) && same(emptied, [true, '  \n ']) && same(emptiedDrawn, [true, '  \n ']) && same(keptOpen, [0, true]) && typedAgain === false
    && same(escaped388, [false, 'flex', null, false, true]) && same(focused, [true, true]) && same(cancelled, [false, true]) && same(unchanged, [false, 0]),
    [redrawn388, emptied, keptOpen, typedAgain, escaped388, focused, cancelled, unchanged]);
  // Save: the server's part, as far as the page shows it - the text put where the request says, when it was edited, and the numbers the suite says are not kept
  const kept388 = (flags, stamp) => body => { const d = JSON.parse(JSON.stringify(S.records.t1.record.document));
    if (body.part === 'limitations') d.limitations = body.text.split('\n').map(l => l.replace(/^\s*[-*•]\s+/, '').trim()).filter(Boolean);
    else if (body.section == null) d[body.part] = body.text; else d.sections[body.section][body.part === 'heading' ? 'heading' : 'text'] = body.text;
    return { json: { synthesis: Object.assign({}, S.records.t1.record, { document: Object.assign(d, { edited: stamp, flags }) }) } }; };
  let land388; answers['/synthesis/edit'] = body => new Promise(r => { land388 = () => r(kept388({ 0: ['0.61', '0.9'] }, 1796040000)(body)); });
  const B2 = 'It holds on every soil, by 0.9 [chain 4].';
  S.edits.start(partOf(blockAt('section', '0', '1'), 'every soil')); retype(B2);
  follows.length = 0; calls.length = 0; toasts.length = 0;
  modalEl.dispatch('submit', editBox()); await tick();
  const saving388 = { call: calls.slice(), buttons: editButtons(), held: editText().hasAttribute('disabled'), typed: editText().textContent, holds: S.holds(), said: toasts.length };
  modalEl.dispatch('submit', editBox()); await tick();
  const twice = calls.length;
  land388(); await tick();
  const saved388 = { box: !!editBox(), blocks: article().querySelectorAll('[data-part="section"]').filter(e => e.getAttribute('data-sec') === '0').map(text), flags: article().querySelectorAll('.sy-flag').map(text),
                     by: text(article().querySelector('.sy-by')).replace(/written .+ · edited .+$/, 'written W · edited E'), record: S.state.record.document.sections[0].text, page: S.records.t1.record.document.edited,
                     follows: follows.slice(), asked: S.state.record.asked.length, marks: passageMarks().length };
  check('Save: the text whole goes to the server - the block as the box leaves it among the others as they are, a blank line between two -, with which text it is, of which section, and '
    + 'when the document the page shows was written. While it is kept the box is held and Save is not pressed twice; nothing else is held. What the server keeps is what the document is '
    + 'drawn with: the block as changed, a number in it that is none of the numbers kept marked, and the line under the title says when the document was edited. The page\'s copy of the '
    + 'record has it, the map is drawn again, and what was asked about the document stays',
    same(saving388, { call: [['/synthesis/edit', { thread_id: 't1', part: 'section', section: 0, text: A + '\n\n' + B2, as_of: 1795950000 }]], buttons: [['Save', 'submit', true], ['Cancel', 'button', true]],
                      held: true, typed: B2, holds: false, said: 0 }) && twice === 1
    && same(saved388, { box: false, blocks: ['B leads by +0.57 t/ha chain 1 (Figure 1), not 0.61 .', 'It holds on every soil, by 0.9 chain 4 .'], flags: ['0.61', '0.9'],
                        by: 'Synthesis of 3 of the thread\'s 4 chains: 1 key, 2 supporting · written W · edited E', record: A + '\n\n' + B2, page: 1796040000, follows: ['workflow'], asked: 4, marks: 3 }),
    [saving388, twice, saved388]);
  // a block emptied, a blank line in one; the points; the title and a heading, which Enter saves
  answers['/synthesis/edit'] = body => kept388({}, 1796040000 + calls.length)(body);
  calls.length = 0;
  let entered = 0;
  const sendsOf = async (root, words, typed, key) => { const n = calls.length; S.edits.start(partOf(root, words)); retype(typed);
    if (key) modalEl.dispatch('keydown', editText(), { key, preventDefault() { entered += 1; } }); else modalEl.dispatch('submit', editBox());
    await tick(); return calls.slice(n).map(c => [c[1].part, c[1].section, c[1].text, c[1].as_of]); };
  const split = await sendsOf(blockAt('section', '0', '0'), 'B leads by', 'One.\nStill one.\n\n\nTwo.');
  const gone = await sendsOf(blockAt('section', '0', '2'), 'every soil', '');
  S.edits.start(partOf(article(), 'One site'));
  const inItem388 = (held => [held.tag, held.className, held.getAttribute('data-part'), held.hasAttribute('hidden'), editBox().parent === held.parent])(editBox().previousElementSibling);
  click(editBox().querySelector('[data-act="unedit"]'));
  const points = await sendsOf(article(), 'One site', 'One site only.\n\n- A second farm would tell more.');
  const pointGone = await sendsOf(article(), 'Six seasons', ' ');
  const titleSent = await sendsOf(article().querySelector('h1'), 'ahead of A', 'B leads; C does not', 'Enter');
  const headingSent = await sendsOf(article().querySelector('#sy-s1'), 'is level', 'C matches A', 'Enter');
  const after388 = { toc: $$('#synthesisModal .sy-toc a').map(text), h1: text(article().querySelector('h1')), sec: article().querySelectorAll('[data-part="section"]').map(text), points: article().querySelectorAll('[data-part="limitations"]').map(text),
                     marks: passageMarks(), entered, box: !!editBox() };
  S.edits.start(partOf(article().querySelector('h1'), 'B leads')); retype(' ');
  modalEl.dispatch('keydown', editText(), { key: 'Enter', preventDefault() { entered += 1; } }); await tick();
  const noTitle = [saveButton().disabled, calls.length, editBox().className, entered];
  click(editBox().querySelector('[data-act="unedit"]'));
  S.edits.start(partOf(article(), 'One.')); retype('One more.');
  modalEl.dispatch('keydown', editText(), { key: 'Enter', preventDefault() { entered += 1; } }); await tick();
  const newLine = [calls.length, entered, !!editBox()];
  click(editBox().querySelector('[data-act="unedit"]'));
  check('... a blank line typed in a block makes two of it - a line end alone does not -; a block emptied goes, where its text has another; each line of a box of the limitations is a paragraph of theirs (0400) - a list\'s mark before it dropped -, the box right after the paragraph it hides, and a paragraph emptied goes; a title and a '
    + 'heading are one line: Enter saves them - not an empty one -, and in a block or a paragraph of the limitations Enter is a new line. Each edit says when the document was last edited, as the server said it. '
    + 'The contents on the left follow a heading; a passage asked about that the document has no more keeps its line at the foot',
    same(split, [['section', 0, 'One.\nStill one.\n\nTwo.\n\n' + B2, 1796040000]]) && same(gone, [['section', 0, 'One.\nStill one.\n\nTwo.', 1796040001]])
    && same(points, [['limitations', null, 'Six seasons only [chain 1].\nOne site only.\n- A second farm would tell more.', 1796040002]])
    && same(pointGone, [['limitations', null, 'One site only.\nA second farm would tell more.', 1796040003]])
    && same(titleSent, [['title', null, 'B leads; C does not', 1796040004]]) && same(headingSent, [['heading', 1, 'C matches A', 1796040005]])
    && same(after388, { toc: ['Opening', '1. B is ahead of A', '2. C matches A', 'Limitations and open questions', 'Appendix: key numbers', 'Appendix: supporting plots'], h1: 'B leads; C does not',
                        sec: ['One. Still one.', 'Two.', 'C is level chain 2 chain 4 .'], points: ['One site only.', 'A second farm would tell more.'],
                        marks: ['0:' + P1, '1:' + P3 + ' (lost)', '2:A third sentence (lost)'], entered: 2, box: false })
    && same(noTitle, [true, 6, 'xp-edit title', 3]) && same(newLine, [6, 3, true]) && same(inItem388, ['div', 'sy-block', 'limitations', true, true]),
    [split, gone, points, pointGone, titleSent, headingSent, after388, noTitle, newLine, inItem388]);
  // nothing kept: the reason said, the box as typed
  const tryEdit = async answer => { answers['/synthesis/edit'] = answer; toasts.length = 0; const n = calls.length; S.edits.start(partOf(article(), 'C is level')); retype('C is level with A [chains 2, 4].'); await saveEdit();
    const out = [toasts.slice(), calls.length - n, editText() && editText().textContent, editBox() ? editButtons().map(b => b[2]) : null]; if (editBox()) click(editBox().querySelector('[data-act="unedit"]')); return out; };
  const refused388 = await tryEdit({ json: { error: 'The synthesis has changed since this page read it. Close it and open it again.' } });
  const noServer388 = await tryEdit('down');
  // Escape while a text is being kept: the box goes, and the text is kept all the same
  let land2; answers['/synthesis/edit'] = body => new Promise(r => { land2 = () => r(kept388({}, 1796050000)(body)); });
  S.edits.start(partOf(article(), 'C is level')); retype('C is level with A.'); modalEl.dispatch('submit', editBox()); await tick();
  doc.dispatch('keydown', doc.body, { key: 'Escape' });
  const escapedKeeping = [!!editBox(), modalEl.style.display];
  land2(); await tick();
  const landed = [S.state.record.document.opening, text(openingBlock()), S.state.edit, passageMarks()];
  check('nothing kept: the reason is said - the server\'s own, as when the document has changed since the page read it; a server that cannot be reached - and the box stays as typed, to save '
    + 'again or to leave. Escape while a text is being kept takes the box away, and the text is kept all the same: the document is drawn with it when it comes',
    same(refused388, [['The synthesis has changed since this page read it. Close it and open it again.'], 1, 'C is level with A [chains 2, 4].', [false, false]])
    && same(noServer388, [['Nothing came back: the server could not be reached.'], 1, 'C is level with A [chains 2, 4].', [false, false]])
    && same(escapedKeeping, [false, 'flex']) && same(landed, ['C is level with A.', 'C is level with A.', null, ['0:' + P1 + ' (lost)', '1:' + P3 + ' (lost)', '2:A third sentence (lost)']]),
    [refused388, noServer388, escapedKeeping, landed]);
  // written again, the edits go: the question before says so; in print, the texts as they are kept and nothing of the box
  const edited388 = S.state.record.document, printed388 = S.build.article(edited388, true);
  S.edits.start(partOf(article(), 'One.')); retype('Half typed');
  const offPrint = S.build.article(edited388, true) === printed388;
  await reopen();
  const anew = [!!editBox(), S.state.edit];
  S.edits.start(partOf(article(), 'One.')); retype('Half typed');
  click($('#synthesisModal [data-act="change"]')); await tick();
  const left388 = [S.state.edit, S.state.step];
  click($('#synthesisModal [data-act="next"]')); await tick();
  click($('#synthesisModal [data-act="write"]'));
  const confirm388 = text($('#synthesisModal .sy-confirm'));
  click($('#synthesisModal [data-act="keep"]'));
  const R = S.WORDS.replace;
  check('a document edited by hand, written again: the question before says that it replaces the edits too - and what was asked, where anything was. Change leaves a text being changed '
    + 'as it was, and so does the dialog shut and opened again: no box. In print the texts are as they are kept, block by block, with nothing of the page\'s boxes - also while one is open -, and the line of what it is made of says it was edited',
    same(left388, [null, 'pick']) && same(anew, [false, null]) && /^This replaces the synthesis written on .+, your edits to it and what was asked about it\. Replace Keep it$/.test(confirm388)
    && R('3 Dec 2026', true, false) === 'This replaces the synthesis written on 3 Dec 2026, and your edits to it.'
    && R('3 Dec 2026', true, true) === 'This replaces the synthesis written on 3 Dec 2026, your edits to it and what was asked about it.'
    && R('3 Dec 2026', false, true) === 'This replaces the synthesis written on 3 Dec 2026, and what was asked about it.'
    && offPrint && !/data-part|sy-block|xp-edit| hidden/.test(printed388) && printed388.includes('<p>One.\nStill one.</p>\n<p>Two.</p>') && printed388.includes('<p>One site only.</p>') && !printed388.includes('<li>')
    && / · written .+ · edited .+$/.test(S.build.by(edited388)) && !/edited/.test(S.build.by(whole)), [left388, confirm388, printed388.slice(0, 300)]);
  S.records.t1.record.document = whole; S.records.t1.record.asked = [X1, X2, X3];
  await reopen();

  // ---- the dialog under a press (0391): it is not drawn again there; a press begun in it does not shut it; its pictures stay
  const down = el => modalEl.dispatch('mousedown', el), up = async (how = 'mouseup') => { doc.dispatch(how, doc.body); await wait(); };
  const openingP = () => blockAt('opening', null, '0').querySelector('p'), third = () => S.asks.place(sel.pick(article(), 'A third sentence'));
  const lineFor = () => { sel.clear(); S.asks.start(third()); return askLine(); };            // Ask on words nobody asked about: the line, nothing typed
  let line391 = lineFor();
  down(openingP()); modalEl.dispatch('focusout', askBox()); askBox().blur();                    // a press on the text: the field loses the cursor
  const underPress = [askLine() === line391, S.state.line !== null];
  sel.pick(article(), 'B gives more'); await up();                                              // ... and ends as a selection
  const selected391 = [askLine() === line391, !!S.edits.part(sel.selection.getRangeAt(0))];
  const ownPassage = [S.asks.place(sel.pick(article(), 'third')), S.asks.place(sel.pick(article(), 'grain than')).passage];      // words of the passage the line is for; words of one asked about
  sel.clear(); down(openingP()); await up();                                                    // a click on the text that selects nothing
  const clicked391 = [!!askLine(), S.state.line];
  line391 = lineFor(); askBox().blur();
  const toc = $('#synthesisModal [data-act="toc"]'); let scrolledTo = null; $('#synthesisModal #sy-top').scrollIntoView = how => { scrolledTo = how; };
  down(toc); modalEl.dispatch('focusout', askBox()); click(toc); await up();                    // a press on a button: the button's own
  const onButton = [askLine() === line391, modalEl.contains(toc), scrolledTo];
  const plotBox = $('#synthesisModal .sy-fig .pl');
  down(plotBox); click(plotBox); await up();                                                    // ... and on a plot, which opens full size: no button, and still its own
  onButton.push(askLine() === line391, modalEl.contains(plotBox));
  down(askBox()); askBox().focus(); await up();                                                 // a press in the line's own field
  askBox().blur(); down(askLine()); await up();                                                 // ... and on the line beside its field
  const inField = askLine() === line391;
  askBox().blur(); down(openingP()); await up('dragend');                                       // a press that ended as a text dragged: no mouse-up comes
  const dragged = !!askLine();
  line391 = lineFor(); type('Which?'); askBox().blur(); down(openingP()); await up();           // a question typed stays, whatever the press
  const typed391 = [!!askLine(), S.state.line.question];
  modalEl.dispatch('focusout', askBox());
  doc.dispatch('keydown', doc.body, { key: 'Escape' });
  check('the dialog is not drawn again under a press (0391): the text pressed on would be taken from under the pointer and nothing could be selected, a button pressed would be lost. So '
    + 'the line of a question with nothing typed stays while a press that began in the dialog lasts - though its field loses the cursor - and, where the press selected something, '
    + 'after it: the same line, not one drawn anew, and the bar\'s Edit has its text. It goes when the press is over where that was a click on the text that selected nothing, or a text '
    + 'dragged. A press on a button is the button\'s - the button pressed is still the one in the dialog, and does what it does; so a plot\'s -, and one in the line itself leaves the line; a '
    + 'question typed stays. Words selected in the passage such a line is for are a passage of their own: nothing was asked there yet - at a passage asked about, they are a follow-up',
    same(underPress, [true, true]) && same(selected391, [true, true]) && same(ownPassage, [{ passage: 'third', at: 0, quote: 'third', tab: 'synthesis', view: '' }, P1])
    && same(clicked391, [false, null]) && same(onButton, [true, true, { behavior: 'smooth', block: 'start' }, true, true]) && inField && dragged === false && same(typed391, [true, 'Which?']),
    [underPress, selected391, ownPassage, clicked391, onButton, inField, dragged, typed391]);
  // the page behind the dialog
  down(openingP()); doc.dispatch('mouseup', modalEl); click(modalEl); const letGoOutside = modalEl.style.display; await wait();      // text selected to the dialog's edge, the pointer let go on the page behind: the mouse-up, then the click
  click(modalEl); const noPress = modalEl.style.display;                                       // a click on the page behind, as a script makes one
  S.head(CHAINS).open(); await tick();
  down(modalEl); doc.dispatch('mouseup', modalEl); click(modalEl); const onPageBehind = modalEl.style.display; await wait();      // pressed and let go on the page behind
  S.head(CHAINS).open(); await tick();
  check('a click on the page behind shuts the dialog - not the click that ends a press begun in the dialog (0391): text selected to the dialog\'s edge is let go out there, and the dialog '
    + 'went with it', same([letGoOutside, noPress, onPageBehind], ['flex', 'none', 'none']) && S.state.step === 'doc', [letGoOutside, noPress, onPageBehind]);
  // the pictures: the document's figure as the server keeps it, a picture
  answers['/synthesis/t1/figures'] = { json: { figures: { '101:1': { png: 'data:image/png;base64,ONE' } } } };
  click($('#synthesisModal [data-act="close"]')); S.head(CHAINS).open(); await tick();
  const figure = () => article().querySelector('.sy-fig .pl'), picture391 = figure().querySelector('img');
  const topSet = [];                                                                           // each time the document was scrolled to a place: where to, and what stood in it then
  Object.defineProperty(Element.prototype, 'scrollTop', { configurable: true, get() { return this.at || 0; },
    set(v) { this.at = v; if (this.classList.contains('sy-docwrap')) topSet.push([v, !!figure().querySelector('img'), notesIn().length]); } });
  $('#synthesisModal .sy-docwrap').scrollTop = 420; topSet.length = 0;
  sel.clear(); click($('#synthesisModal .sy-doc .xp-mark[data-k="0"]')); await wait();         // a note opened: the dialog is drawn again
  const kept391 = [!!picture391 && picture391.getAttribute('src'), figure().querySelector('img') === picture391, figure().children.length, topSet];
  delete Element.prototype.scrollTop;
  S.state.record.document = Object.assign({}, S.state.record.document, { sections: [Object.assign({}, S.state.record.document.sections[0], { figures: ['101:2'] }), S.state.record.document.sections[1]] });
  click($('#synthesisModal .sy-doc .xp-mark[data-k="0"]')); await wait();                      // drawn again with another plot where the figure stood - one the server gave no picture of
  const otherPlot = [figure().getAttribute('data-figure'), !!figure().querySelector('img')];
  click($('#synthesisModal [data-act="change"]')); await tick();                               // Pick: other boxes, of the chains' plots
  const inPick = $$('#synthesisModal [data-plot] img'), otherBoxes = [inPick.length > 0, inPick.includes(picture391)];
  answers['/synthesis/t1/figures'] = { json: { figures: {} } };
  click($('#synthesisModal [data-act="close"]')); S.head(CHAINS).open(); await tick();
  check('a plot\'s picture on screen is kept when the dialog is drawn again (0391): the box that stands where a box of the same plot stood takes the picture as it is - made anew it '
    + 'comes a moment later, and the text under it jumps meanwhile, so that Edit or Ask under a figure moved the document. A list is scrolled to where it stood once the pictures and '
    + 'the notes are in their place - once, not before. A box of another plot takes none of them',
    same(kept391, ['data:image/png;base64,ONE', true, 1, [[420, true, 1]]]) && same(otherPlot, ['101:2', false]) && same(otherBoxes, [true, false]), [kept391, otherPlot, otherBoxes]);
  delete S.records.t1.record.asked;
  S.head(CHAINS).open(); await tick();
  went.length = 0;
  const onDoc = S.state.step;
  click($('#synthesisModal .sy-cite[data-n="2"]'));
  check('the map\'s box opens the document; a chain cited there, clicked: the dialog and the drawer shut, and that chain comes on screen', onDoc === 'doc' && same(went, [['shut'], ['chain', '102']])
    && $('#synthesisModal').style.display === 'none', [onDoc, went]);

  // ---- the library: the card's button, which opens the synthesis on its workflow
  const card = doc.createElement('div'); card.setAttribute('data-chain-id', '101'); card.innerHTML = '<div class="workflow-card-footer"><button class="workflow-card-routine"></button><button class="workflow-card-delete"></button></div>';
  const bare = doc.createElement('div'); bare.innerHTML = card.innerHTML;
  S.dressCard(card, { thread_id: 't1', synthesis: { when: 1795950000, title: 'B ahead of A; C level' } }); S.dressCard(card, { thread_id: 't1', synthesis: { when: 1 } }); S.dressCard(bare, { thread_id: 't2', synthesis: null });
  check('Saved workflows: a thread\'s card has a Synthesis button beside Routine where the thread has one - once -, with the title as its hover; a thread without one has none',
    same(card.querySelector('.workflow-card-footer').elements.map(e => e.className), ['workflow-card-routine', 'workflow-card-synthesis', 'workflow-card-delete'])
    && card.querySelector('.workflow-card-synthesis').title === 'B ahead of A; C level' && text(card.querySelector('.workflow-card-synthesis')) === 'Synthesis' && !bare.querySelector('.workflow-card-synthesis'), card.innerHTML);
  answers['/synthesis/t1'] = { json: { synthesis: { picks: PICKS, document: DOC } } }; calls.length = 0; went.length = 0; delete S.records.t1;
  S.state.chains = MAT.slice(); S.state.picks = null;      // what another opening left behind, and what a page that wrote nothing holds: neither is this opening's
  S.state.instructions = 'Left in the box by another opening.';
  const KEPT = 'As it was written.\nWith a second line.';
  answers['/synthesis/pick'] = () => ({ lines: [{ synthesis: { chains: MAT, picks: JSON.parse(JSON.stringify(PICKS)), why: WHY, instructions: KEPT } }] });      // the marks, with the instructions as kept
  card.querySelector('.workflow-card-synthesis').dispatch('click');
  await tick();
  const openedWith = S.state.instructions;
  const fromLibrary = { calls: calls.map(c => c[0]), went: went.slice(), step: S.state.step, steps: !!$('#synthesisModal .sy-steps'), bar: bar(), sub: text($('#synthesisModal .sy-head .sub')),
                        reader: $$('#synthesisModal .sy-out, #synthesisModal [data-act="workflow"]').length, chains: S.state.chains.length };
  check('its button brings the workflow on screen and opens the dialog on it - the one the map opens, with every control (0385: it was a reader of its own - no steps, no Change, no Save, and '
    + 'Open the workflow in their place, which the card itself does): the synthesis is asked for, the library shuts, the thread is loaded at the card\'s chain, and the document stands with its '
    + 'steps and its bar; the chains and the marks of another opening are gone',
    same(fromLibrary, { calls: ['/synthesis/t1', '/synthesis/t1/figures'], went: [['library shut'], ['thread', 't1', '101']], step: 'doc', steps: true, bar: ['Change', 'PDF', 'Saved'],
                        sub: 'this thread · 4 chains', reader: 0, chains: 0 }) && !('read' in S) && !('mode' in S.state), fromLibrary);
  calls.length = 0;
  let threw = '';
  try { click($('#synthesisModal [data-act="change"]')); } catch (e) { threw = String(e); }
  await tick();
  check('Change on a document this page did not write (0385; the first live case: Pick was drawn from marks no opening had set, the drawing failed, and the page was held for good): the marks '
    + 'are asked for as they are kept - no suggestion is made again - and Pick stands with them; nothing is held',
    threw === '' && same(calls.map(c => [c[0], c[1].again]), [['/synthesis/pick', false]]) && S.state.step === 'pick' && rows().length === 4 && S.state.busy === '', [threw, calls, S.state.step]);
  const cameBack = S.state.instructions;
  calls.length = 0;
  click($('#synthesisModal [data-act="next"]')); await tick();
  const atOutline = [wish().textContent, calls.map(c => [c[0], c[1].instructions])];
  click($('#synthesisModal [data-act="back"]'));
  answers['/synthesis/pick'] = () => ({ lines: [{ synthesis: { chains: MAT, picks: JSON.parse(JSON.stringify(PICKS)), why: WHY, instructions: 'Not these.' } }] });
  click($('#synthesisModal [data-act="suggest"]')); await tick();
  check('the person\'s instructions come back with the marks, as the synthesis keeps them (0386): an opening starts with none - not those the opening before left in the box -, and takes them '
    + 'when the marks come; at the Outline the box holds them, and they go with the outline asked for. Marks suggested again leave the box as it stands',
    openedWith === '' && cameBack === KEPT && same(atOutline, [KEPT, [['/synthesis/outline', KEPT]]]) && S.state.instructions === KEPT && S.state.step === 'pick',
    [openedWith, cameBack, atOutline, S.state.instructions]);
  const fetchWas = window.authService.fetch;
  window.authService.fetch = () => { throw new Error('no way out'); };
  let broke = '';
  try { click($('#synthesisModal [data-act="suggest"]')); } catch (e) { broke = e.message; }
  window.authService.fetch = fetchWas;
  check('a step that cannot start gives its hold back (0385): the dialog\'s other steps and the page\'s analyses are not held', broke === 'no way out' && S.state.busy === '' && S.holds() === false,
    [broke, S.state.busy]);
  click($('#synthesisModal [data-act="close"]'));
  calls.length = 0; went.length = 0; toasts.length = 0; queryRunning = true;
  card.querySelector('.workflow-card-synthesis').dispatch('click'); await tick();
  queryRunning = false;
  const heldOut = { calls: calls.length, went: went.length, said: toasts.slice() };
  answers['/synthesis/t1'] = { json: { synthesis: { picks: PICKS } } };
  card.querySelector('.workflow-card-synthesis').dispatch('click'); await tick();
  check('... not while an analysis runs: the page says why, and nothing is asked or loaded. Where the thread\'s synthesis is no more, the page says that nothing came back, and loads nothing',
    same(heldOut, { calls: 0, went: 0, said: ['An analysis is running. Wait for it to end, or stop it.'] }) && same(calls.map(c => c[0]), ['/synthesis/t1']) && went.length === 0
    && toasts[toasts.length - 1] === 'Nothing came back.' && $('#synthesisModal').style.display === 'none', [heldOut, calls, toasts]);

  // ---- nothing beside an analysis or another call; what fails is said
  calls.length = 0; toasts.length = 0; queryRunning = true; delete S.records.t1;
  answers['/synthesis/t1'] = { json: { synthesis: {} } };
  S.head(CHAINS); await tick();
  S.head(CHAINS).open(); await tick();
  queryRunning = false; others = true; S.head(CHAINS).open(); await tick(); others = false;
  check('the dialog does not open while an analysis runs, nor while another call beside the analyses is made: it says why, and nothing is asked',
    same(toasts, ['An analysis is running. Wait for it to end, or stop it.']) && same(calls.map(c => c[0]), ['/synthesis/t1']) && $('#synthesisModal').style.display === 'none', [toasts, calls]);
  answers['/synthesis/pick'] = () => ({ lines: [{ synthesis: { error: 'The suggestion could not be made: the model\'s reply could not be read (it marks no chain).' } }] });
  S.head(CHAINS).open(); await tick();
  const failedPick = text($('#synthesisModal .sy-error'));
  answers['/synthesis/pick'] = 'down';
  click($('#synthesisModal [data-act="suggest"]')); await tick();
  check('a step that fails says why in the side, and the dialog stays; a server that cannot be reached says so',
    failedPick === 'The suggestion could not be made: the model\'s reply could not be read (it marks no chain).' && text($('#synthesisModal .sy-error')) === 'Nothing came back: the server could not be reached.'
    && $('#synthesisModal').style.display === 'flex' && !S.holds(), [failedPick, text($('#synthesisModal .sy-error'))]);
  answers['/synthesis/pick'] = () => ({ lines: [{ error: 'authorization_failed', message: 'You need $0.010 per query but your balance is $0.00. Please add funds to continue.' }] });
  click($('#synthesisModal [data-act="suggest"]')); await tick();
  check('... a refusal of the account\'s says why in its own words, not in its code (0387: the side showed the code)',
    text($('#synthesisModal .sy-error')) === 'You need $0.010 per query but your balance is $0.00. Please add funds to continue.', text($('#synthesisModal .sy-error')));
  const big = doc.createElement('div'); big.id = 'plotFullscreenModal'; big.className = 'plot-fullscreen-modal visible'; doc.body.appendChild(big);
  doc.dispatch('keydown', doc.body, { key: 'Escape' });
  const underBig = $('#synthesisModal').style.display;
  big.classList.remove('visible');
  doc.dispatch('keydown', doc.body, { key: 'Escape' });
  single = true;
  check('Escape shuts the dialog - not while a plot is open full size over it: that view shuts first (0374) -; on the self-hosted edition the writing is no query, and the side does not say it counts',
    underBig === 'flex' && $('#synthesisModal').style.display === 'none'
    && !S.build.outline.toString().includes('Counts as one query') && S.WORDS.query === ' Counts as one query.', null);

  // ---- × on a chain under Not in a section: out of the synthesis, its plots with it; the outline kept with the marks
  delete S.records.t1; answers['/synthesis/t1'] = { json: { synthesis: {} } };
  answers['/synthesis/pick'] = () => ({ lines: [{ synthesis: { chains: MAT, picks: JSON.parse(JSON.stringify(PICKS)), why: WHY } }] });
  S.head(CHAINS); await tick(); S.head(CHAINS).open(); await tick();
  click($('#synthesisModal [data-act="next"]')); await tick();
  $('#synthesisModal').dispatch('dragstart', $('#synthesisModal [data-drop="app"] [data-drag="pt"][data-id="104:1"]'));         // the fourth chain's plot first in the appendix: it goes from there with its chain
  $('#synthesisModal').dispatch('drop', $('#synthesisModal [data-drop="app"] [data-drag="pt"][data-id="101:2"]'));
  const first104 = [appendix(), S.state.outline.appendix.slice()];
  $('#synthesisModal').dispatch('dragstart', $('#synthesisModal [data-drop="app"] [data-drag="pt"][data-id="102:1"]'));         // the second chain's plot into a section: it goes from there with its chain
  $('#synthesisModal').dispatch('drop', $('#synthesisModal .sy-sec[data-sec="0"] .sy-rows'));
  const with102 = S.state.outline.sections.map(s => s.plots.slice());
  click($('#synthesisModal .sy-tray [data-act="drop-item"][data-kind="ch"][data-id="104"]'));
  click($('#synthesisModal .sy-sec[data-sec="0"] [data-act="drop-item"][data-kind="ch"][data-id="102"]'));
  const toTray = text($('#synthesisModal .sy-tray'));
  click($('#synthesisModal .sy-tray [data-act="drop-item"][data-kind="ch"][data-id="102"]'));
  const chainOut = [S.state.picks.chains['104'], S.state.picks.chains['102'], toTray, text($('#synthesisModal .sy-tray')), appendix(), [with102, S.state.outline.sections.map(s => s.plots)], first104,
                    S.state.outlineFor === JSON.stringify([S.state.picks.chains, S.state.picks.off, S.state.picks.plots])];
  click($('#synthesisModal [data-act="back"]'));
  const chainShows = [rows()[1], rows()[3]];
  calls.length = 0; click($('#synthesisModal [data-act="next"]')); await tick();
  check('... × on a chain in a section takes it out of every section; under Not in a section, × leaves it out - Leave out in Pick - and its plots go from the sections with it, and from '
    + 'the appendix, whatever place the person gave them there; on to the outline again, it is as the person left it, and no call (0374): the outline is kept with the marks it is made '
    + 'from - the chains, the lines taken out, the plots (0394)',
    same(chainOut, ['out', 'out', 'Not in a section chain 2 ×', null, ['101:2'], [[['101:1', '102:1'], []], [['101:1'], []]], [['104:1', '101:2', '102:1'], ['104:1', '101:2', '102:1']], true])
    && same(chainShows, [['102', 'chain 2', 'Leave out', 'out'], ['104', 'chain 4', 'Leave out', 'out']]) && calls.length === 0 && S.state.step === 'outline',
    [chainOut, chainShows, calls]);
  click($('#synthesisModal [data-act="back"]'));
  click($('#synthesisModal .sy-chain[data-chain="101"] [data-mark="supporting"]'));
  calls.length = 0; click($('#synthesisModal [data-act="next"]')); await tick();
  check('... a chain\'s mark changed at Pick gives its plots theirs (0399) and brings a new outline, by a call: the plots are the outline\'s matter, as the chains are (0394). A chain left '
    + 'out by its × in the outline has its plots left out with it',
    calls.length === 1 && calls[0][0] === '/synthesis/outline' && same(calls[0][1].picks.plots, { '101:1': 'supporting', '101:2': 'supporting', '102:1': 'out', '104:1': 'out' })
    && S.state.step === 'outline', calls.map(c => [c[0], c[1].picks]));
  doc.dispatch('keydown', doc.body, { key: 'Escape' });

  // ---- the lines of a thread
  const L = S.lines([{ chain_id: 1, parentChainId: null }, { chain_id: 2, parentChainId: 1 }, { chain_id: 3, parentChainId: 2 }, { chain_id: 4, parentChainId: 1 }, { chain_id: 5, parentChainId: null },
                     { chain_id: 6, parentChainId: 4 }, { chain_id: 7, parentChainId: 2 }, { chain_id: 8, parentChainId: 99 }]);
  check('the lines of a thread: a line follows each chain\'s first follow-up; another follow-up starts a line of its own, named for the chain it goes on from; the lines in the order their first '
    + 'chains were asked; a chain asked from no chain on the page starts a line from the start',
    same(L.map(l => [l.name, l.ns]), [['Main line', [1, 2, 3]], ['From chain 1', [4, 6]], ['Also from the start', [5]], ['From chain 2', [7]], ['Also from the start', [8]]]), L.map(l => [l.name, l.ns]));

  // ---- the page's hooks, from the source
  const html = fs.readFileSync(path.join(web, 'templates', 'index.html'), 'utf8'), src = js('synthesis.js'), qp = js('query-processing.js'), nq = js('next-questions.js'), sp = js('simplify.js');
  const wm = js('workflow-management.js'), wmo = js('workflow-modal.js'), wg = js('workflowGraph.js'), pe = js('pdf-export.js');
  check('the page loads the module after dictation\'s; the Workflow map is given its box, a saved thread\'s card its button; nothing starts beside a synthesis being made - not a question, a set '
    + 'of next questions, nor a plain version -; the map\'s own buttons are gone',
    html.indexOf("js/synthesis.js') }}") > html.indexOf("js/dictation.js') }}") && html.indexOf("js/dictation.js') }}") > 0
    && wm.includes("WorkflowGraph.render(document.getElementById('workflowMapContainer'), boxes, at(), null, window.SynthesisUI ? window.SynthesisUI.head(boxes) : null, at(entry));")
    && wmo.includes('if (window.SynthesisUI) window.SynthesisUI.dressCard(card, thread);') && qp.includes('if (window.SynthesisUI && window.SynthesisUI.holds()) return;')
    && nq.includes('if (window.SynthesisUI && window.SynthesisUI.holds()) return Promise.resolve(false);') && sp.includes('(window.SynthesisUI && window.SynthesisUI.holds())')
    && !html.includes('trajectoryButton') && !html.includes('map-drawer-foot') && !/saveTrajectory|updateTrajectoryButtonState/.test(wm), null);
  check('the box is the map\'s own: drawn at the top, over the chains, centred, joined to none, with the icon the module gives it; the bar is the frame\'s, before the drawing (0375); the '
    + 'print is the export\'s - its head, its styles inline, its print', wg.includes('function render(container, responses, activeIndex, of, head, chosen) {')
    && wg.includes("var box = head && head.written ? head : null;") && wg.includes("hb.style.left = ((info.width || 0) - HEAD_WIDE) / 2 + 'px';") && wg.includes('hb.innerHTML = box.icon +')
    && wg.includes("bar.className = 'wf-bar';") && wg.includes('container.appendChild(bar);') && !wg.includes('wf-thread--none')
    && src.includes('dressForPrint(box);') && src.includes('await printNode(box, doc.title, null);') && src.includes('renderPdfHead({') && pe.includes('await printNode(printContainer, headModel.title, button);'), null);
  const shellCss = fs.readFileSync(path.join(web, 'static', 'css', 'shell.css'), 'utf8'), dlgCss = fs.readFileSync(path.join(web, 'static', 'css', 'dialogs.css'), 'utf8');
  check('saving, from the sources (0382): the writing asks for a save only in a thread that is saved already, and Save is the dialog\'s own act; the bookmark is filled by the stylesheet where '
    + 'saved - in the document\'s bar, where Saved is no button to press; on the map\'s box, at its end; on the top bar\'s pill',
    src.includes("if (threadSaved(st.thread)) save(true);") && !src.includes("saveToFavourites('all', true);") && src.includes("else if (act === 'save') save(false);")
    && dlgCss.includes('#synthesisModal .sy-keep.saved svg { fill: currentColor; }') && /#synthesisModal \.sy-keep\.saved, #synthesisModal \.sy-keep\.saved:hover \{[^}]*cursor: default;/.test(dlgCss)
    && shellCss.includes('#workflowMapModal .wf-thread-mark.saved svg { fill: currentColor; }') && /#workflowMapModal \.wf-thread-mark \{[^}]*margin-left: auto;/.test(shellCss)
    && shellCss.includes('.topbar #saveButton.saved svg { fill: currentColor; }'), null);
  check('the words of a selection, from the sources (0388): one function reads them, the Answer tab\'s, lent to the document; nothing in either module takes an element out of the layout to read around it',
    src.includes("const quote = T.words(range, Array.from(text.querySelectorAll('.xp-note')));") && js('explain.js').includes("quote: words(range, Array.from(document.querySelectorAll(NOTE))) };")
    && !/\.hidden = /.test(src) && !/\.hidden = /.test(js('explain.js')) && (js('explain.js').match(/style\.visibility = /g) || []).length === 2, null);
  check('asking about the document, from the sources (0387): the form\'s own sending is kept from the browser and is the question\'s; Escape takes a question being typed away before it '
    + 'shuts the dialog; the document is offered to the page as a place where text is selected; the line is a note with its field and its button; a question is as long as one is kept; '
    + 'the limitations\' heading is the one the engine reads the document under; no function of the module is declared twice',
    src.includes("modal.addEventListener('submit', e => { e.preventDefault(); if (e.target.closest && e.target.closest('.xp-edit')) amend(); else send(); });")
    && src.includes("if (st.line) { st.line = null; draw(); } else if (st.edit) unedit(); else close();")
    && src.includes('asks: { root: article, place: passageAt, start },') && src.includes("line.className = 'xp-note xp-ask';")
    && (names => names.length > 40 && new Set(names).size === names.length)(src.match(/\bfunction [A-Za-z_]\w*/g))      // no function of the module declared twice: the later would take the earlier's calls
    && dlgCss.includes('#synthesisModal .xp-ask { display: flex; align-items: center;') && /#synthesisModal \.xp-ask input \{[^}]*border: none; outline: none; background: none;/.test(dlgCss)
    && /#synthesisModal \.xp-ask button \{[^}]*border-radius: 50%; background: var\(--accent-color\);/.test(dlgCss)
    && src.includes('const QUESTION = 4000;') && fs.readFileSync(path.join(web, '..', 'analyst', 'brief.py'), 'utf8').includes('\nQUESTION_CHARS = 4000 ')
    && engine.includes('\nLIMITS_HEAD = "Limitations and open questions" ') && S.WORDS.limitsHead === 'Limitations and open questions', null);
  check('a text changed by hand, from the sources (0389): a text is as long as the engine keeps one - a title, a heading, a text -; the form\'s own sending is a question\'s or a text\'s; '
    + 'Escape takes a text being changed away before it shuts the dialog; the document is offered to the page as a place whose texts can be changed; what a passage is found in holds '
    + 'nothing of a text\'s box; the box is plain text in the text\'s own letters, as wide as the text; no rule is left of a point\'s box in a list (0400)',
    src.includes('const TEXT = { title: 200, heading: 140, opening: 12000, section: 12000, limitations: 12000 };') && engine.includes('\nTITLE_CHARS, HEADING_CHARS, PURPOSE_CHARS = 200, 140, 400\n')
    && engine.includes('\nTEXT_CHARS = 12_000 ') && src.includes('edits: { part: partAt, start: edit } };')
    && js('explain.js').includes("const OURS = '.xp-note, .xp-lost, .xp-edit';")
    && /:is\(#contentOutput, #synthesisModal\) \.xp-edit textarea \{ display: block; width: 100%; box-sizing: border-box;[^}]*font: inherit; resize: none; overflow: hidden; \}/.test(fs.readFileSync(path.join(web, 'static', 'css', 'tabs.css'), 'utf8'))
    && dlgCss.includes('#synthesisModal .xp-edit.title textarea { font-size: 20px; font-weight: 600; line-height: 1.3; }') && !dlgCss.includes('li.sy-editing'), null);
  const kitCss = fs.readFileSync(path.join(web, 'static', 'css', 'components.css'), 'utf8');
  check('the instructions\' box, from the sources (0386): what is typed is taken as it is typed; the box is a field of the kit, whose rule puts the note beside a field\'s name in plain case - '
    + 'the routine dialog has such a note too, and its own copy of the rule is gone -; the box\'s height, and its look while it is held, are the dialog\'s',
    src.includes("if (box.id === 'sy-instructions') st.instructions = box.value;")
    && kitCss.includes('.ui-field > label .ui-muted { text-transform: none; letter-spacing: 0; }') && !dlgCss.includes('.ui-field > label .ui-muted')
    && js('routines.js').includes('<div class="ui-field"><label>Purpose <span class="ui-muted">')
    && dlgCss.includes('#synthesisModal .sy-instructions textarea { height: 104px; line-height: 1.5; }') && dlgCss.includes('#synthesisModal .sy-instructions textarea:disabled { opacity: .55; }'), null);
  check('the styles: the box has the chain boxes\' look, in the colour of the chains it cites; before it is written the bar - dashed, in that colour, as wide as its words, its button on '
    + 'one line (0375); the pointer on the box dims the boxes it does not name; '
    + 'the dialog lies over the page past the rail and the top bar; a card\'s button is in the box\'s colour',
    shellCss.includes('#workflowMapModal .wf-node, #workflowMapModal .wf-thread { position: absolute;') && shellCss.includes('#workflowMapModal .wf-node:hover, #workflowMapModal .wf-thread:hover {')
    && /#workflowMapModal \.wf-thread \{[^}]*border-color: var\(--chip-kernel-border\);/.test(shellCss) && !shellCss.includes('wf-thread--none')
    && /#workflowMapModal \.wf-bar \{[^}]*width: fit-content; max-width: 100%;[^}]*border: 1px dashed var\(--chip-kernel-border\);/.test(shellCss)
    && /#workflowMapModal \.wf-bar-go \{[^}]*color: var\(--c-kernel\);[^}]*white-space: nowrap;/.test(shellCss)
    && shellCss.includes('#workflowMapModal .wf-lit .wf-node:not(.wf-node--key):not(.wf-node--sup) { opacity: .38; }') && /#workflowMapModal \.wf-node\.wf-node--sup \{[^}]*border-style: dashed;/.test(shellCss)
    && /#synthesisModal \{[^}]*position: fixed; left: 46px; top: 40px;/.test(dlgCss) && dlgCss.includes('#workflowManagerModal .workflow-card-footer .workflow-card-synthesis { color: var(--c-kernel); border-color: var(--chip-kernel-border); }'), null);
  const cr = js('content-rendering.js');
  check('a plot full size is the page\'s own view of one (0374): the Plots tab\'s cards and the synthesis open their plots there; the dialog hears Escape before it, and leaves it to it; '
    + 'the print\'s appendix is one a row',
    cr.includes('function showPlotFullscreen(name, fig) {') && cr.includes("showPlotFullscreen(`Plot ${plotNum}`, plotlyDiv && plotlyDiv.data ? { data: plotlyDiv.data, layout: plotlyDiv.layout } : (plotImage ? { png: plotImage.src } : null));")
    && !cr.includes('fullscreenSourceContainer') && src.includes("showPlotFullscreen(WORDS.plotOf(n, id.split(':')[1]), shown);")
    && src.includes("if (e.key !== 'Escape' || !st.open || fullSize()) return;") && src.includes("if (st.line) { st.line = null; draw(); } else if (st.edit) unedit(); else close();\n        }, true);")
    && !pe.includes('.sy-app') && !/sy-app\b/.test(src) && !src.includes('newPlot'), null);
  check('the styles of the plots (0374): a thumbnail the whole picture shrunk into its box, its shape kept, a click on it opens the plot; a caption cut to its first lines - two in a row '
    + 'of the outline (0394), three on a card -; a figure the picture at the size it was drawn, shrunk to the document, which is wider than its text; a chain\'s chip on one line, and the '
    + 'key numbers\' chain column only as wide as it. The rows of a card stand one under the other; a row dragged is dimmed, and the row it is dragged over carries a line over or '
    + 'under it, in the accent\'s colour (0394). Nothing is left of the styles of a number\'s chip',
    dlgCss.includes('#synthesisModal .sy-plot .th img, #synthesisModal .pt-th img { display: block; width: 100%; height: 100%; object-fit: contain; }')
    && /#synthesisModal \.sy-plot \.th \{[^}]*cursor: zoom-in;/.test(dlgCss) && /#synthesisModal \.pt-th \{[^}]*width: 142px; height: 58px;[^}]*cursor: zoom-in;/.test(dlgCss)
    && /#synthesisModal \.sy-pt \.t \.c \{[^}]*-webkit-line-clamp: 2;/.test(dlgCss) && /#synthesisModal \.sy-plot \.cap \{[^}]*-webkit-line-clamp: 3;/.test(dlgCss)
    && !/\.sy-n\b/.test(dlgCss) && /#synthesisModal \.sy-ch \{[^}]*display: inline-flex;[^}]*font-family: var\(--font-mono\);/.test(dlgCss)
    && /#synthesisModal \.sy-rows \{[^}]*flex-direction: column;/.test(dlgCss) && /#synthesisModal \.sy-pt \{[^}]*position: relative;[^}]*display: flex;/.test(dlgCss)
    && dlgCss.includes('#synthesisModal .sy-pt.lifted { opacity: .35; }') && dlgCss.includes('#synthesisModal .sy-pt.before::before { top: -5px; }')
    && dlgCss.includes('#synthesisModal .sy-pt.after::after { bottom: -5px; }')
    && /#synthesisModal \.sy-pt\.before::before, #synthesisModal \.sy-pt\.after::after \{[^}]*position: absolute;[^}]*height: 2px;[^}]*background: var\(--accent-color\);/.test(dlgCss)
    && dlgCss.includes('#synthesisModal .sy-doc { max-width: 1060px;') && dlgCss.includes('#synthesisModal .sy-doc > :not(.sy-fig) { max-width: 820px; margin-left: auto; margin-right: auto; }')
    && dlgCss.includes('#synthesisModal .sy-fig .pl img { display: block; max-width: 100%; height: auto; }') && /#synthesisModal \.sy-fig \.pl \{[^}]*width: fit-content; max-width: 100%;[^}]*cursor: zoom-in;/.test(dlgCss)
    && /#synthesisModal \.sy-cite \{[^}]*white-space: nowrap;/.test(dlgCss) && dlgCss.includes('#synthesisModal .sy-numbers td:last-child { width: 1%; white-space: nowrap; }')
    && !dlgCss.includes('.sy-app') && !dlgCss.includes('.sy-fig.small'), null);
  const markup = [S.build.pick, S.build.outline, S.build.doc, S.build.head].map(f => f.toString()).join('\n');
  const said = JSON.stringify(S.WORDS) + Object.values(S.WORDS).filter(v => typeof v === 'function').map(f => f(3, 4, 5, 6)).join(' ') + Object.values(S.WORDS.working).concat(Object.values(S.WORDS.box)).filter(v => typeof v === 'function').map(f => f(1, 3)).join(' ');
  check('the module\'s markup has no inline handlers, and what it says is in one place, in plain words - no word of the code\'s',
    !/\son[a-z]+=/.test(markup) && !/JSON|LLM|token|fingerprint|endpoint|payload|material|\bids?\b|\bruns?\b/i.test(said) && S.WORDS.marks.out === 'Leave out' && S.WORDS.next === 'Next: outline', said.match(/JSON|LLM|token|fingerprint|endpoint|payload|material|\bids?\b|\bruns?\b/gi));

  let fails = 0; for (const [n, ok, d] of results) { console.log((ok ? '  ok   ' : '  FAIL ') + n + (ok ? '' : '  <- ' + JSON.stringify(d))); if (!ok) fails++; }
  console.log(`\n${results.length - fails} passed, ${fails} failed`); process.exit(fails ? 1 : 0);
})();
