// The synthesis of a thread on the page (web_app/static/js/synthesis.js; docs/SYNTHESIS_DESIGN.md): the Workflow map's
// box for it, the dialog's three steps - Pick, Outline, the document - and the document read from Saved workflows.
// The module driven on the mini DOM with a scripted server: what each step sends and what the person sees of what
// comes back, the marks and the outline as the person changes them, the box for the person's instructions for the
// document, the writing's progress, the replacement asked
// before, the chains cited, the box's light on the map, the plots as pictures and full size. Then the page's hooks,
// read from the source. The real thing, in
// a real browser on the real page, is in tests/e2e/test_stack.py. An invented field trial.
// Run: node tests/analyst/test_synthesis.js
'use strict';
const fs = require('fs'), path = require('path');
const { makeDocument, fragment } = require(path.join(__dirname, 'minidom.js'));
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
const OUTLINE = { title: 'B ahead of A; C level', sections: [{ heading: 'B is ahead of A', purpose: 'The main comparison.', chains: ['101', '102'], numbers: ['101:1'], plots: ['101:1'] },
                                                         { heading: 'C is level with A', purpose: 'The second regime.', chains: ['102'], numbers: ['102:1'], plots: [] }] };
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
                   plots: $$('#synthesisModal .sy-chain[data-chain="101"] .sy-plot').map(p => [text(p.querySelector('.cap')), (p.querySelector('.sy-seg .on') || {}).textContent]) };
  click($('#synthesisModal .sy-chain[data-chain="103"] [data-mark="key"]'));
  const keyed = rows()[2];
  const box = $('#synthesisModal .sy-num input[data-id="101:2"]'); box.checked = true; $('#synthesisModal').dispatch('change', box);
  click($('#synthesisModal .sy-plot [data-id="101:2"][data-mark="out"]'));
  check('a chain opened shows its numbers - each its estimate, its range, its unit and what it is, ticked where it is in - and its plots, each with its caption and its mark; a mark changed, a '
    + 'number ticked, a plot left out: the tallies follow',
    same(opened.nums, [[true, '+0.57 (+0.38 to +0.76) t/ha B - A within soil'], [false, '+120 t/ha Plots compared']]) && same(opened.plots, [['Yield by regime', 'Key'], ['Plot 2', 'Supporting']])
    && same(keyed, ['103', 'chain 3', 'Key', 'key']) && same(S.state.picks.numbers, ['101:1', '102:1', '101:2']) && S.state.picks.plots['101:2'] === 'out'
    && same($$('#synthesisModal .sy-tally span').map(text), ['2 key chains', '2 supporting', '0 left out', '3 numbers', '1 key plots', '2 supporting plots']), [opened, keyed, S.state.picks, $$('#synthesisModal .sy-tally span').map(text)]);
  await tick();
  const pic = el => { const i = el && el.querySelector('img'); return i ? [i.getAttribute('src'), i.getAttribute('width')] : null; };
  const thumbs = $$('#synthesisModal .sy-chain[data-chain="101"] .sy-plot').map(p => [p.querySelector('.th').getAttribute('data-act'), pic(p.querySelector('.th')), p.querySelector('.cap').getAttribute('title')]);
  const drawnAs = images.map(([f, o]) => [f.layout.title.text, f.layout.width, f.layout.height, o.width, o.height, o.scale, o.format]);
  click($('#synthesisModal .sy-chain[data-chain="101"] [data-act="mark"][data-mark="supporting"]')); await tick();
  const again = [images.length, pic($('#synthesisModal .sy-chain[data-chain="101"] .sy-plot .th'))];
  click($('#synthesisModal .sy-chain[data-chain="101"] [data-act="mark"][data-mark="key"]'));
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
  const cards = () => $$('#synthesisModal .sy-sec').map(s => (s.classList.contains('fixed') ? '(' + text(s.querySelector('.h')) + ')' : text(s.querySelector('.h')) + ' | ' + text(s.querySelector('.items'))));
  check('Next: the marks as the person left them go to the server, which makes the outline; the outline shows the title to change, the parts every synthesis has - dashed -, the sections - a '
    + 'name and a purpose to change in place, what each uses as chips -, and what goes in and stands in no section',
    calls.length === 1 && calls[0][0] === '/synthesis/outline' && same(sent.picks, S.state.picks) && sent.again === false && $('#synthesisModal .sy-title').getAttribute('value') === 'B ahead of A; C level'
    && same(cards(), ['(Opening)', '(Key numbers)', '1 B is ahead of A | chain 1 × chain 2 × +0.57 B - A within soil × Yield by regime ×', '2 C is level with A | chain 2 × +0.04 C - A within soil ×',
                      '(Limitations and open questions)', '(Appendix)']) && text($('#synthesisModal .sy-tray')) === 'Not in a section chain 4 × +120 Plots compared ×',
    [cards(), text($('#synthesisModal .sy-tray'))]);
  const appendix = () => $$('#synthesisModal .sy-sec.fixed [data-drop="app"] [data-drag="pt"]').map(c => c.getAttribute('data-id'));
  check('... the appendix lists the plots it will hold - those kept that stand in no section, in the order of their chains - each a chip with its picture and its caption (0374)',
    same(appendix(), ['102:1', '104:1']) && text($('#synthesisModal .sy-sec.fixed [data-drop="app"]')) === 'Regime C × The gap by soil ×'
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
  click($('#synthesisModal .sy-sec[data-sec="1"] [data-act="drop-item"][data-kind="n"]'));
  const tray = text($('#synthesisModal .sy-tray'));
  $('#synthesisModal').dispatch('dragstart', $('#synthesisModal .sy-tray [data-drag="ch"][data-id="104"]'));
  $('#synthesisModal').dispatch('drop', $('#synthesisModal .sy-sec[data-sec="1"] .items'));
  click($('#synthesisModal [data-act="add-sec"]'));
  check('the outline changed in place: a name typed, the title typed, a chip taken out - it stands under Not in a section -, a chain dragged into a section, a section added; what the person '
    + 'changed is kept as it is drawn again',
    S.state.outline.title === 'B leads; C does not' && S.state.outline.sections[0].heading === 'B is ahead of A, on every soil' && same(S.state.outline.sections[1].numbers, [])
    && tray.includes('+0.04 C - A within soil ×') && same(S.state.outline.sections[1].chains, ['102', '104']) && S.state.outline.sections.length === 3 && S.state.outline.sections[2].heading === 'New section'
    && text($('#synthesisModal .sy-sec[data-sec="2"] .items')) === 'Drag a chain here: a section without one is not written.', [S.state.outline, tray]);
  check('... what is typed into the box is taken as it is typed, and stands in it as typed when the outline is drawn again - a line break and the marks of the page\'s own markup among it; '
    + 'Enter makes a line in the box and does not leave it, as it leaves a name',
    S.state.instructions === TYPED && wish().textContent === TYPED && left === false && !wish().hasAttribute('data-edit'), [S.state.instructions, wish().textContent, left]);
  click($('#synthesisModal .sy-tray [data-act="drop-item"][data-kind="n"][data-id="101:2"]'));
  const unticked = [S.state.picks.numbers.slice(), text($('#synthesisModal .sy-tray'))];
  click($('#synthesisModal [data-drop="app"] [data-act="drop-item"][data-id="102:1"]'));
  const leftOut = [S.state.picks.plots['102:1'], appendix()];
  click($('#synthesisModal .sy-sec[data-sec="0"] [data-act="drop-item"][data-kind="pt"]'));
  const toAppendix = [S.state.picks.plots['101:1'], S.state.outline.sections[0].plots.slice(), appendix()];
  $('#synthesisModal').dispatch('dragstart', $('#synthesisModal [data-drop="app"] [data-drag="pt"][data-id="101:1"]'));
  $('#synthesisModal').dispatch('drop', $('#synthesisModal .sy-sec[data-sec="0"] .items'));
  $('#synthesisModal').dispatch('dragstart', $('#synthesisModal .sy-sec[data-sec="0"] [data-drag="n"]'));
  $('#synthesisModal').dispatch('drop', $('#synthesisModal [data-drop="app"]'));
  check('... × under Not in a section leaves a number out - unticked, as Pick shows it -; × in the appendix leaves a plot out of the synthesis - Leave out -; × on a plot in a section moves it '
    + 'to the appendix - supporting -, and a plot dragged from the appendix into a section stands in the text - key; a number goes into no appendix (0374)',
    same(unticked, [['101:1', '102:1'], 'Not in a section +0.04 C - A within soil ×']) && same(leftOut, ['out', ['104:1']]) && same(toAppendix, ['supporting', [], ['101:1', '104:1']])
    && S.state.picks.plots['101:1'] === 'key' && same(S.state.outline.sections[0].plots, ['101:1']) && same(appendix(), ['104:1']) && same(S.state.outline.sections[0].numbers, ['101:1'])
    && text($('#synthesisModal .sy-tray')) === 'Not in a section +0.04 C - A within soil ×', [unticked, leftOut, toAppendix, S.state.picks.plots, appendix()]);
  click($('#synthesisModal [data-act="drop-sec"][data-sec="2"]'));
  click($('#synthesisModal [data-act="back"]'));
  const pickShows = (c, p) => ($('#synthesisModal .sy-chain[data-chain="' + c + '"] .sy-plot [data-id="' + p + '"].on') || {}).textContent;
  click($('#synthesisModal .sy-chain[data-chain="102"] .txt'));
  const marked = pickShows('102', '102:1');
  click($('#synthesisModal .sy-chain[data-chain="102"] .txt')); calls.length = 0;
  click($('#synthesisModal [data-act="next"]')); await tick();
  check('back to Pick and on again with the marks as they were - those the outline changed among them: Pick shows a plot left out there as Leave out -: the outline as the person left it, '
    + 'and no call', calls.length === 0 && S.state.step === 'outline' && S.state.outline.title === 'B leads; C does not' && marked === 'Leave out', [calls, marked]);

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
  check('the document: its title and what it is made of, the opening - each chain cited a chip -, the key numbers\' table, the sections numbered with their figures, a number not among those '
    + 'kept marked, the limitations, the appendix; its contents on the left',
    text(art.querySelector('h1')) === 'B ahead of A; C level' && /^Synthesis of 3 of the thread's 4 chains: 1 key, 2 supporting · written /.test(text(art.querySelector('.sy-by')))
    && same(art.querySelectorAll('.sy-cite').map(c => c.getAttribute('data-n')), ['1', '2', '1', '2', '1', '1', '2', '4', '1', '1', '2'])
    && same(art.querySelectorAll('h2').map(text), ['Key numbers', '1. B is ahead of A', '2. C is level with A', 'Limitations and open questions', 'Appendix: supporting plots'])
    && same(art.querySelectorAll('.sy-numbers td').map(text), ['+0.57 (+0.38 to +0.76) t/ha', 'B - A within soil', 'chain 1', '+0.04 (-0.15 to +0.23) t/ha', 'C - A within soil', 'chain 2'])
    && same(art.querySelectorAll('.sy-flag').map(text), ['0.61']) && art.querySelector('.sy-flag').getAttribute('title') === 'Not among the numbers you kept.'
    && same(art.querySelectorAll('figcaption').map(text), ['Figure 1. Yield by regime chain 1', 'A1. Plot 2 chain 1', 'A2. Regime C chain 2'])
    && same($$('#synthesisModal .sy-toc a').map(text), ['Opening', 'Key numbers', '1. B is ahead of A', '2. C is level with A', 'Limitations and open questions', 'Appendix: supporting plots']),
    [text(art.querySelector('.sy-by')), art.querySelectorAll('.sy-cite').map(c => c.getAttribute('data-n')), art.querySelectorAll('figcaption').map(text)]);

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
  check('a synthesis written: Change goes back to Pick with the marks, and on to the outline as it was, with no call; Write again first says it replaces the one written, and Keep it writes nothing',
    same(back, ['pick', 4]) && /^This replaces the synthesis written on .+\. Replace Keep it$/.test(asked[0]) && asked[1] === true && asked[2] === 0 && !$('#synthesisModal .sy-confirm') && calls.length === 0, [back, asked]);
  wish().value = 'Keep it short.'; $('#synthesisModal').dispatch('input', wish());
  click($('#synthesisModal [data-act="outline-again"]')); await tick();
  const replanned = [calls.map(c => [c[0], c[1].again, c[1].instructions]), wish().textContent];
  // ---- written again in a thread that is saved: the thread is kept whole with it, and nothing is said
  saved.length = 0;
  answers['/synthesis/write'] = { lines: [{ synthesis: { picks: PICKS, outline: OUTLINE, document: DOC } }] };
  click($('#synthesisModal [data-act="write"]')); click($('#synthesisModal [data-act="replace"]')); await tick();
  check('written again in a thread that is in Saved workflows (0382): the thread is saved whole with it, quietly - so a chain added since, and cited, is kept too -, and the bar reads Saved',
    S.state.step === 'doc' && same(saved, [['all', true]]) && same(bar(), ['Change', 'PDF', 'Saved']), [S.state.step, saved.slice(), bar()]);
  const rewritten = (c => [c[0], c[1].instructions])(calls[calls.length - 1]);
  check('the person\'s instructions, a synthesis written (0386): back at the Outline the box holds those it was written under, to change; changed, they go with an outline asked for again - '
    + 'made under them -, stand in the box still, and go with the writing that replaces the document',
    same(boxAgain, [TYPED, false]) && same(replanned, [[['/synthesis/outline', true, 'Keep it short.']], 'Keep it short.']) && same(rewritten, ['/synthesis/write', 'Keep it short.']),
    [boxAgain, replanned, rewritten]);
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
  click($('#synthesisModal .sy-tray [data-act="drop-item"][data-kind="ch"][data-id="104"]'));
  click($('#synthesisModal .sy-sec[data-sec="0"] [data-act="drop-item"][data-kind="ch"][data-id="102"]'));
  const toTray = text($('#synthesisModal .sy-tray'));
  click($('#synthesisModal .sy-tray [data-act="drop-item"][data-kind="ch"][data-id="102"]'));
  const chainOut = [S.state.picks.chains['104'], S.state.picks.chains['102'], toTray, text($('#synthesisModal .sy-tray')), appendix(), S.state.outline.sections.map(s => s.numbers),
                    S.state.outlineFor === JSON.stringify(S.state.picks)];
  click($('#synthesisModal [data-act="back"]'));
  const chainShows = [rows()[1], rows()[3]];
  calls.length = 0; click($('#synthesisModal [data-act="next"]')); await tick();
  check('... × on a chain in a section takes it out of every section; under Not in a section, × leaves it out - Leave out in Pick - with its numbers and plots; on to the outline again, '
    + 'it is as the person left it, and no call (0374)',
    same(chainOut, ['out', 'out', 'Not in a section chain 2 ×', null, ['101:2'], [['101:1'], []], true])
    && same(chainShows, [['102', 'chain 2', 'Leave out', 'out'], ['104', 'chain 4', 'Leave out', 'out']]) && calls.length === 0 && S.state.step === 'outline',
    [chainOut, chainShows, calls]);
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
  const kitCss = fs.readFileSync(path.join(web, 'static', 'css', 'components.css'), 'utf8');
  check('the instructions\' box, from the sources (0386): what is typed is taken as it is typed; the box is a field of the kit, whose rule puts the note beside a field\'s name in plain case - '
    + 'the routine dialog has such a note too, and its own copy of the rule is gone -; the box\'s height, and its look while it is held, are the dialog\'s',
    src.includes("modal.addEventListener('input', e => { if (e.target.id === 'sy-instructions') st.instructions = e.target.value; });")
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
    && src.includes("document.addEventListener('keydown', e => { if (e.key === 'Escape' && st.open && !fullSize()) { e.stopPropagation(); close(); } }, true);")
    && !pe.includes('.sy-app') && !/sy-app\b/.test(src) && !src.includes('newPlot'), null);
  check('the styles of the plots (0374): a thumbnail the whole picture shrunk into its box, its shape kept, a click on it opens the plot; a caption cut to its first lines - two on a chip, '
    + 'three on a card -; a figure the picture at the size it was drawn, shrunk to the document, which is wider than its text; a chain\'s chip on one line, and the key numbers\' chain column '
    + 'only as wide as it',
    dlgCss.includes('#synthesisModal .sy-plot .th img, #synthesisModal .pt-th img { display: block; width: 100%; height: 100%; object-fit: contain; }')
    && /#synthesisModal \.sy-plot \.th \{[^}]*cursor: zoom-in;/.test(dlgCss) && /#synthesisModal \.pt-th \{[^}]*width: 160px; height: 72px;[^}]*cursor: zoom-in;/.test(dlgCss)
    && /#synthesisModal \.sy-pt \.t \{[^}]*-webkit-line-clamp: 2;/.test(dlgCss) && /#synthesisModal \.sy-plot \.cap \{[^}]*-webkit-line-clamp: 3;/.test(dlgCss)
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
