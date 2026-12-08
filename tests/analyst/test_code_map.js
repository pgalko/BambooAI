// The code trace's modal (docs/CODEMAP_DESIGN.md, 2026-10-20): the markup code-map.js builds from the server's view - the shell,
// the header with the chain's number and path, the Steps grid with its lanes and rows, the result chips by status, the notes,
// the recipe diagram laid out with the harness's dagre stand-in, the panel in its three forms, the states - and the module
// driven on the mini DOM with a scripted route: opened, a result and a step selected, the view switched, another chain opened
// through the navigator, the navigator moving under an open map, a chain the navigator does not hold, the closing card's button.
// The fixture is the prototype's view model (tests/analyst/fixtures/codemap/expected/viewmodel.json), its chain numbers turned
// into ids and tokens as the port stores them.
// Run: node tests/analyst/test_code_map.js
'use strict';
const fs = require('fs'), path = require('path');
const { makeDocument } = require(path.join(__dirname, 'minidom.js'));
const doc = makeDocument(); global.document = doc;
const calls = []; let answers = {};
global.window = { authService: { fetch: async (url) => { calls.push(url); const a = typeof answers[url] === 'function' ? answers[url]() : answers[url]; const [status, json] = a || [404, { message: 'No such chain.' }]; return { ok: status < 400, status, json: async () => json }; } } };
require(path.join(__dirname, '..', '..', 'tools', 'fixtures', 'dagre_stub.js'));      // window.dagre: the harness's layered stand-in (no edge points)
const navigated = []; global.navigateToChainId = id => { navigated.push(String(id)); const i = global.responses.findIndex(r => String(r.chain_id) === String(id)); if (i >= 0) { global.currentResponseIndex = i; global.updateNavigationButtons(); } };
global.updateNavigationButtons = () => { if (window.CodeMapUI) window.CodeMapUI.onChain(global.responses[global.currentResponseIndex] && global.responses[global.currentResponseIndex].chain_id); };
const opened = []; global.paneOpenCell = (n, hl) => opened.push([n, hl || null]);
global.currentData = { thread_id: '1001' };
require(path.join(__dirname, '..', '..', 'web_app', 'static', 'js', 'code-map.js'));
const w = window; const b = w.__codeMapBuild; const results = []; const check = (n, c, d) => results.push([n, !!c, d]);
const el = html => { const d = doc.createElement('div'); d.innerHTML = html; return d; };
const tick = () => new Promise(r => setImmediate(r));

// ---- the fixture: the prototype's views with their chain numbers turned into ids ("1", "2", ...) and {chain:<id>} tokens ----
const VM = JSON.parse(fs.readFileSync(path.join(__dirname, 'fixtures', 'codemap', 'expected', 'viewmodel.json'), 'utf8'));
function asIds(view) {
  const tok = s => String(s).replace(/\bchain (\d+)\b/g, '{chain:$1}');
  const v = JSON.parse(JSON.stringify(view, (k, x) => {
    if (typeof x === 'string' && (k === 'text' || k === 'name' || k === 'label' || k === 'names' || k === 'cols' || k === 'nocodeText')) return tok(x);
    return x;
  }));
  v.chain_id = String(v.id); v.path = (v.path || []).map(String); v.pathTitles = Object.fromEntries(Object.entries(v.pathTitles || {}).map(([k, t]) => [String(k), t])); v.titles = v.pathTitles;
  (v.inputs || []).forEach(i => { if (i.chain != null) i.chain = String(i.chain); if (i.through != null) i.through = String(i.through); i.file = tok(i.file || ''); });
  (v.checks || []).forEach(c => { if (c.chain != null) c.chain = String(c.chain); });
  Object.values(v.steps || {}).forEach(s => { (s.takes_chain || []).forEach(t => { t.chain = String(t.chain); }); s.inputs = (s.inputs || []).map(tok); });
  Object.values(v.recipes || {}).forEach(r => { r.inputs = (r.inputs || []).map(tok); (r.items || []).forEach(it => { it.inputs = (it.inputs || []).map(tok); }); });
  Object.values(v.diagrams || {}).forEach(d => { d.nodes.forEach(n => { n.id = String(n.id).replace(/^in:From chain (\d+)$/, 'in:chain:$1'); delete n.x; delete n.y; delete n.w; delete n.h; }); d.edges = d.edges.map(e => e.map(x => String(x).replace(/^in:From chain (\d+)$/, 'in:chain:$1'))); delete d.segs; delete d.heads; delete d.w; delete d.h; });
  delete v.pills; v.version = 2;
  return v;
}
const TRIAL = asIds(VM.trial), TRIAL2 = asIds(VM.trial2), T4 = asIds(VM.t4), T5 = asIds(VM.t5);
global.responses = [{ chain_id: '1', thread_id: '1001', queryText: TRIAL.question }, { chain_id: '2', thread_id: '1001', queryText: TRIAL2.question }];
global.currentResponseIndex = 0;
const ctx = { titles: TRIAL2.titles, built: 'end', number: id => 1 + global.responses.findIndex(r => String(r.chain_id) === String(id)), chainId: '2' };

// ---- the builders ----
const sh = el(b.shell());
check('shell: a ui-dlg with the head, the body split into the map and the panel', sh.querySelector('.ui-dlg.cm-dlg .ui-dlg-h.cm-head') && sh.querySelector('.ui-dlg-b.cm-body .cm-map') && sh.querySelector('.cm-body .cm-panel'), sh.innerHTML);
const hd = el(b.header(TRIAL2, ctx, { view: 'steps', state: '' }));
check('header: the title, the chain numbered as the navigator numbers it, its path with the earlier chain a link, the facts (how the map was built rides as data, not words), the report title, the question, the view switch with Steps pressed, the close, the Steps legend',
  hd.querySelector('.cm-head-line .title').textContent === 'Code trace' && hd.querySelector('.cm-chain-no').textContent === 'chain 2'
  && hd.querySelector('.cm-path a[data-act="open-chain"][data-chain="1"]').textContent === '1' && hd.querySelector('.cm-path b.cm-path-here').textContent === '2'
  && hd.querySelector('.cm-facts').textContent === TRIAL2.meta && hd.querySelector('.cm-facts').getAttribute('data-built') === 'end' && !hd.textContent.includes('built') && hd.querySelector('.cm-title').textContent === TRIAL2.title
  && hd.querySelector('.cm-question').textContent.startsWith('Question: ') && hd.querySelector('.cm-switch button[data-view="steps"]').getAttribute('aria-pressed') === 'true'
  && hd.querySelector('.cm-switch button[data-view="diagram"]').getAttribute('aria-pressed') === 'false' && hd.querySelector('button.x[data-act="close"]')
  && hd.querySelectorAll('.cm-legend span').length === 6 && hd.querySelector('.cm-legend').textContent.includes('result recorded'), hd.innerHTML);
check('header: a map built now says so only in its data; the diagram view shows the diagram legend; a chain the navigator does not hold is "an earlier chain"',
  el(b.header(TRIAL2, Object.assign({}, ctx, { built: 'now' }), { view: 'diagram', state: '' })).querySelector('.cm-facts').getAttribute('data-built') === 'now'
  && el(b.header(TRIAL2, Object.assign({}, ctx, { built: 'now' }), { view: 'diagram', state: '' })).querySelector('.cm-facts').textContent === TRIAL2.meta
  && el(b.header(TRIAL2, ctx, { view: 'diagram', state: '' })).querySelectorAll('.cm-legend span').length === 4
  && el(b.header(TRIAL2, Object.assign({}, ctx, { number: () => 0 }), { view: 'steps', state: '' })).querySelector('.cm-chain-no').textContent === 'an earlier chain');
check('states: loading, error, running, unfinished, unreachable - one line each', ['loading', 'error', 'running', 'unfinished', 'unreachable'].every(k => el(b.state(k)).querySelector('.cm-state.cm-state-' + k))
  && el(b.state('error')).textContent === 'The code trace could not be built for this chain.' && el(b.state('running')).textContent === 'The code trace is built when this chain ends.'
  && el(b.state('unfinished')).textContent === 'No code trace: this chain ended without an answer.');

// the Steps grid of the field trial (chain 1): one lane, a failed attempt, two cells and the figures cell
const c1 = { titles: TRIAL.titles, built: 'end', number: ctx.number, chainId: '1' };
const st1 = el(b.steps(TRIAL, c1, null, { cells: null, inputs: null, recipe: null }));
const rows = st1.querySelectorAll('.cm-row');
check('steps: the sticky head with the three column titles and one lane per input, rotated, used in blue with its columns', st1.querySelector('.cm-steps-head .cm-col-h').textContent === 'Step'
  && st1.querySelectorAll('.cm-lanes .cm-lane').length === 1 && st1.querySelector('.cm-lane.used .rot .name').textContent === 'field_trial.csv' && st1.querySelector('.cm-lane .sub').textContent === TRIAL.inputs[0].cols
  && st1.querySelector('.cm-lane').getAttribute('title').includes('Uses: ') && st1.querySelector('.cm-steps').getAttribute('style') === 'min-width: ' + (70 + 34 + 340 + 460) + 'px', st1.querySelector('.cm-steps-head').outerHTML);
check('steps: the rows in order - cell 1, the rolled-back turn 3, cell 2, the figures cell; a failed row carries the error and the purpose; a step row its label, turn, purpose, chips and lanes',
  rows.map(r => r.className).join('|') === 'cm-row step|cm-row failed|cm-row step|cm-row step' && rows[0].querySelector('.cm-cell-no').textContent === 'Cell 1' && rows[0].querySelector('.cm-cell .sub').textContent === 'turn 1'
  && rows[1].querySelector('.cm-cell-no.fail').textContent === 'Turn 3' && rows[1].querySelector('.cm-failed-text .err').textContent === "KeyError: 'Column not found: yield'" && rows[1].querySelector('.cm-failed-text').textContent.startsWith('Rolled back · ')
  && rows[2].querySelector('.cm-purpose').getAttribute('data-act') === 'pick-s' && rows[2].querySelector('.cm-purpose').getAttribute('data-cell') === '2'
  && rows[2].querySelectorAll('.cm-chips .cm-chip').map(c => c.textContent).join() === 'filter,group,bootstrap,RESULT' && rows[2].querySelector('.cm-chip.method').textContent === 'bootstrap' && rows[2].querySelector('.cm-chip.result').textContent === 'RESULT'
  && rows[2].querySelector('.cm-dots .cm-dot.read') && rows[3].querySelector('.cm-cell-no').textContent === 'Fig 3' && rows[3].querySelector('.cm-cell .sub').textContent === 'after report' && rows[3].querySelector('.cm-dot.via'),
  rows.map(r => r.outerHTML.slice(0, 200)));
check('steps: what came out - a recorded result chip with the estimate, interval and short label; a note for a cell with no result; one chip per figure of the figures cell with its caption',
  rows[2].querySelector('.cm-res.recorded[data-act="pick-r"][data-id="r1"] .est').textContent === '+0.57' && rows[2].querySelector('.cm-res .iv').textContent === ' (0.38 to 0.76)' && rows[2].querySelector('.cm-res .short').textContent === TRIAL.results.r1.short
  && rows[0].querySelector('.cm-out .cm-note').textContent === 'Printed only: not used later or cited by the report'
  && rows[3].querySelectorAll('.cm-res.figure').map(f => f.querySelector('.est').textContent + '|' + f.getAttribute('data-id')).join() === 'figure 1|fig3.1,figure 2|fig3.2', rows[3].querySelector('.cm-out').innerHTML);
check('steps: a selected result lights its recipe\'s rows and fades the rest; a selected step marks its row',
  el(b.steps(TRIAL, c1, { t: 'r', id: 'r1' }, { cells: [2], inputs: ['field_trial.csv'], recipe: TRIAL.recipes.r1 })).querySelectorAll('.cm-row').map(r => r.className).join('|') === 'cm-row step faded|cm-row failed faded|cm-row step marked|cm-row step faded'
  && el(b.steps(TRIAL, c1, { t: 's', id: 2 }, { cells: [2], inputs: null, recipe: null })).querySelectorAll('.cm-row')[2].className === 'cm-row step marked');
// the steps in plain words (0367, analyst/plain.py): where the chain has them - the route sends them beside the map, the module puts them on the view -
// a row says what its step did and what it showed in those words; in such a chain a step left without what it did says the analyst's sentence under
// Did (2026-11-29: it stood bare); a chain without any lines reads as before
const PLAIN = { 'cell 1': { did: 'Opened the trial and counted the plots.', showed: 'There are 720 rows from 120 plots, & <b>three</b> regimes.' },
                'turn 3': { did: 'Tried to compare the regimes.', showed: 'The code stopped: it asked for a column by a wrong name. Nothing of it was kept.' },
                'cell 3': { did: 'Drew two figures.', showed: 'The yield of every plot by regime, and the average of each regime.' } };
const TRIALP = Object.assign({}, TRIAL, { plain: PLAIN });
const stp = el(b.steps(TRIALP, c1, null, { cells: null, inputs: null, recipe: null })), prow = stp.querySelectorAll('.cm-row');
const heads = s => s.querySelectorAll('.cm-col-h').map(x => x.textContent).join('|');
const none = { cells: null, inputs: null, recipe: null }, kinds = e => e.elements.map(x => x.className).join();
check('plain steps: the two columns are headed for what they hold; a step with its lines says them in the wide column, each under its label - Did, Showed - on one button that opens the step, '
  + 'in place of the analyst\'s sentence, with the chips of its code under them; the words are text, whatever they hold',
  heads(stp) === 'Step|What the step did, and what it showed|What it recorded' && prow[0].querySelector('.cm-what').className === 'cm-what plain' && kinds(prow[0].querySelector('.cm-what')) === 'cm-plain,cm-chips'
  && prow[0].querySelector('.cm-plain').getAttribute('data-act') === 'pick-s' && prow[0].querySelector('.cm-plain').getAttribute('data-cell') === '1' && prow[3].querySelector('.cm-plain').getAttribute('data-cell') === '3' && !prow[0].querySelector('.cm-purpose')
  && kinds(prow[0].querySelector('.cm-plain')) === 'cm-lines' && prow[0].querySelector('.cm-lines').elements.map(e => e.className + ':' + e.textContent).join('|')
     === 'l:Did|cm-did:' + PLAIN['cell 1'].did + '|l:Showed|cm-showed:' + PLAIN['cell 1'].showed
  && !prow[0].textContent.includes(TRIAL.rows[0].purpose) && prow[0].querySelectorAll('.cm-chips .cm-chip').map(c => c.textContent).join() === 'print'
  && !prow[0].querySelector('.cm-showed b') && prow[0].querySelector('.cm-lines').innerHTML.includes('&amp; &lt;b&gt;three&lt;/b&gt;'), prow[0].outerHTML);
check('plain steps: the right column is what the step recorded, and holds nothing of its lines - its results, its figures, or the note of its role where it recorded none (0367 had what the '
  + 'step showed there, and the wide column nearly empty); a step without lines, in a chain that has them, says the analyst\'s sentence under Did - with a hover that says whose words '
  + 'they are - and nothing under Showed',
  kinds(prow[0].querySelector('.cm-out')) === 'cm-note' && prow[0].querySelector('.cm-out .cm-note').textContent === 'Printed only: not used later or cited by the report'
  && prow[3].querySelector('.cm-did').textContent === 'Drew two figures.' && prow[3].querySelector('.cm-out').elements.map(e => e.className.split(' ').slice(0, 2).join(' ')).join() === 'cm-res figure,cm-res figure'
  && !stp.querySelector('.cm-out .cm-showed') && !stp.querySelector('.cm-out .cm-did')
  && prow[2].querySelector('.cm-what').className === 'cm-what plain' && !prow[2].querySelector('.cm-purpose') && prow[2].querySelector('.cm-plain').getAttribute('data-cell') === '2'
  && prow[2].querySelector('.cm-lines').elements.map(e => e.className + ':' + e.textContent).join('|') === 'l:Did|cm-did own:' + TRIAL.rows[2].purpose
  && prow[2].querySelector('.cm-did').getAttribute('title') === 'In the analyst\'s own words' && prow[0].querySelector('.cm-did').getAttribute('title') === null
  && kinds(prow[2].querySelector('.cm-out')) === 'cm-res recorded', [prow[0].querySelector('.cm-out').innerHTML, prow[3].querySelector('.cm-out').innerHTML, prow[2].outerHTML.slice(0, 300)]);
check('plain steps: the width goes to the words - what a step recorded takes under a third of a row, between 300 and 460 px, in the head as in every row; '
  + 'a chain without lines keeps the 460 px it had, and the grid is at the least as wide as it was, in both',
  [stp.querySelector('.cm-steps-head')].concat(prow.filter(r => !r.classList.contains('band'))).map(r => r.getAttribute('style')).join('|') === Array(5).fill('grid-template-columns: 70px 34px minmax(0, 1fr) clamp(300px, 30%, 460px)').join('|')
  && stp.querySelector('.cm-steps').getAttribute('style') === 'min-width: ' + (70 + 34 + 340 + 460) + 'px'
  && st1.querySelector('.cm-steps-head').getAttribute('style') === 'grid-template-columns: 70px 34px minmax(0, 1fr) 460px' && rows[0].getAttribute('style') === 'grid-template-columns: 70px 34px minmax(0, 1fr) 460px'
  && st1.querySelector('.cm-steps').getAttribute('style') === 'min-width: ' + (70 + 34 + 340 + 460) + 'px', [stp.querySelector('.cm-steps-head').getAttribute('style'), stp.querySelector('.cm-steps').getAttribute('style')]);
check('plain steps: a failed attempt keeps its mark and its error, and under them has the same two lines - what it tried, what stopped it - in place of the analyst\'s sentence',
  prow[1].className === 'cm-row failed' && kinds(prow[1].querySelector('.cm-failed-text')) === 'k,err,cm-lines' && prow[1].querySelector('.cm-failed-text .err').textContent === TRIAL.rows[1].error
  && prow[1].querySelector('.cm-lines').elements.map(e => e.className + ':' + e.textContent).join('|') === 'l:Did|cm-did:' + PLAIN['turn 3'].did + '|l:Showed|cm-showed:' + PLAIN['turn 3'].showed
  && !prow[1].textContent.includes(TRIAL.rows[1].purpose) && !prow[1].querySelector('.cm-plain'), prow[1].outerHTML);
const refusedP = el(b.row(TRIALP, { type: 'failed', turn: 3, after_cell: 1, purpose: 'Lists the processes on the box', error: 'x', refused: 'subprocess' }, c1, null, none));
// what is left of a step's lines when a sentence of them was left out (analyst/plain.py): either line may be ''
const PART = { 'cell 1': { did: '', showed: 'There are 720 rows.' }, 'turn 3': { did: 'Tried to compare the regimes.', showed: '' } };
const partS = el(b.steps(Object.assign({}, TRIAL, { plain: PART }), c1, null, none)).querySelectorAll('.cm-row'), lined = r => r.querySelector('.cm-lines').elements.map(e => e.className + ':' + e.textContent).join('|');
const ownF = el(b.row(Object.assign({}, TRIAL, { plain: PART }), { type: 'failed', turn: 5, after_cell: 1, purpose: 'Group by the wrong name', error: 'KeyError' }, c1, null, none));
const ownR = el(b.row(Object.assign({}, TRIAL, { plain: PART }), { type: 'failed', turn: 5, after_cell: 1, purpose: 'Lists the processes on the box', error: 'x', refused: 'subprocess' }, c1, null, none));
check('plain steps: a step whose line of what it did was left out says the analyst\'s sentence under Did, and what it showed under Showed; one whose line of what it showed was left out '
  + 'says only what it did; a failed attempt and one that was not run, without lines in such a chain, say what they set out to do under Did, the same way',
  lined(partS[0]) === 'l:Did|cm-did own:' + TRIAL.rows[0].purpose + '|l:Showed|cm-showed:There are 720 rows.' && lined(partS[1]) === 'l:Did|cm-did:Tried to compare the regimes.'
  && lined(ownF.querySelector('.cm-row')) === 'l:Did|cm-did own:Group by the wrong name' && kinds(ownF.querySelector('.cm-failed-text')) === 'k,err,cm-lines'
  && lined(ownR.querySelector('.cm-row')) === 'l:Did|cm-did own:Lists the processes on the box' && kinds(ownR.querySelector('.cm-restricted-text')) === 'k,cm-lines',
  [lined(partS[0]), lined(partS[1]), ownF.innerHTML, ownR.innerHTML]);
const bandP = el(b.row(TRIALP, { type: 'review', turn: 3, verdict: 'TEST', text: 'no interval yet' }, c1, null, none));
check('plain steps: an attempt that was not run keeps its own mark and takes its lines the same way; a review after the turn of an attempt is a band, and takes none',
  kinds(refusedP.querySelector('.cm-restricted-text')) === 'k,cm-lines' && refusedP.querySelector('.cm-restricted-text .k').textContent === 'Not run · restricted operation (subprocess)'
  && refusedP.querySelector('.cm-did').textContent === PLAIN['turn 3'].did && refusedP.querySelector('.cm-showed').textContent === PLAIN['turn 3'].showed && !refusedP.textContent.includes('Lists the processes')
  && bandP.querySelector('.cm-row.band') && !bandP.querySelector('.cm-lines'), [refusedP.innerHTML, bandP.innerHTML]);
check('plain steps: a chain without lines - made before there were any, or whose call failed - reads as it did: the columns say whose words they are, no row has a line of the kind, and '
  + 'each says the analyst\'s sentence as it did',
  heads(st1) === 'Step|What the step did, in the analyst\'s words|What came out' && !st1.querySelector('.cm-lines') && !st1.querySelector('.cm-plain') && !st1.querySelector('.cm-what.plain')
  && heads(el(b.steps(Object.assign({}, TRIAL, { plain: {} }), c1, null, none))) === heads(st1) && st1.querySelector('.cm-purpose span').textContent === TRIAL.rows[0].purpose
  && !st1.querySelector('.cm-did'), heads(st1));
const stepP = el(b.step(TRIALP, c1, 1)), stepN = el(b.step(TRIALP, c1, 2)), sumP = el(b.summary(TRIALP, c1)), sumN = el(b.summary(TRIAL, c1)), stepH = el(b.step(Object.assign({}, TRIAL, { plain: PART }), c1, 1));
check('plain steps: a step\'s panel has the two lines under "In plain words", above the analyst\'s own words, which stay; a step with one line left has that one; a step without lines has no such '
  + 'part - the analyst\'s sentence its row says under Did is no plain line; the summary says who wrote the words of the lines, what holds for a number in them, and where the analyst\'s '
  + 'own words stand in - and says nothing of it for a chain without lines',
  stepP.querySelectorAll('.cm-h').map(x => x.textContent).slice(0, 2).join('|') === 'In plain words|Why, in the analyst\'s words'
  && stepP.querySelector('.cm-h').parentElement.querySelectorAll('.cm-p').map(p => p.textContent).join('|') === PLAIN['cell 1'].did + '|' + PLAIN['cell 1'].showed
  && stepP.querySelectorAll('.cm-h')[1].parentElement.querySelector('.cm-p').textContent === TRIAL.steps['1'].why && stepN.querySelector('.cm-h').textContent === 'Why, in the analyst\'s words'
  && stepH.querySelector('.cm-h').textContent === 'In plain words' && stepH.querySelector('.cm-h').parentElement.querySelectorAll('.cm-p').map(p => p.textContent).join('|') === 'There are 720 rows.'
  && sumP.querySelector('.cm-h').parentElement.querySelectorAll('.cm-p').length === 2 && sumP.querySelector('.cm-h').parentElement.querySelectorAll('.cm-p')[1].textContent.startsWith('The lines under Did and Showed were written by a model')
  && sumP.textContent.includes('A number in them is one the step printed: a sentence with any other number is left out. Where nothing of what a step did was left, Did has the analyst\'s own words.')
  && sumN.querySelector('.cm-h').parentElement.querySelectorAll('.cm-p').length === 1 && !sumN.textContent.includes('written by a model'), stepP.innerHTML.slice(0, 600));
// the chips of a replaced, an empty and a cited printout
const T4c = { titles: T4.titles, built: 'end', number: () => 4, chainId: '4' };
const replaced = el(b.resultChip(Object.values(T4.results).find(r => r.status === 'corrected'), false, T4c)), empty = el(b.resultChip({ id: 'r9', status: 'not computed', estimate: 'nan', interval: '', short: 'x', label: 'x', cell: 3 }, true, T4c));
const printed = el(b.resultChip(TRIAL2.results.p4, false, ctx));
check('result chips by status: replaced (struck, "replaced by cell n"), came out empty (fail colour, pressed), a cited printout (dashed, "printed")',
  replaced.querySelector('.cm-res.replaced .short').textContent.startsWith('replaced by cell ') && empty.querySelector('.cm-res.empty.on').getAttribute('aria-pressed') === 'true'
  && printed.querySelector('.cm-res.printed .est').textContent === 'printed' && printed.querySelector('.cm-res').getAttribute('title').startsWith('Printed in cell 4, and the report cites it'), [replaced.innerHTML, printed.innerHTML]);
// 0326: a correction is a line's, not its cell's - chain 3's cell 10 recorded two lines, and cell 11 gave one of them again
const T3 = asIds(VM.t3), T3c = { titles: T3.titles, built: 'end', number: () => 3, chainId: '3' };
const st3 = el(b.steps(T3, T3c, null, { cells: null, inputs: null, recipe: null })), row10 = st3.querySelectorAll('.cm-row').find(r => r.querySelector('.cm-res[data-id="r6"]'));
check('steps: of the two lines of one cell, the one a later cell gave again is struck and says by which cell, and the other stands as recorded; the panel counts the lines replaced, not the cells',
  row10 && row10.querySelectorAll('.cm-res').map(c => c.getAttribute('data-id') + ':' + c.className).join() === 'r6:cm-res recorded,r7:cm-res replaced'
  && row10.querySelector('.cm-res.replaced .short').textContent.startsWith('replaced by cell 11') && !row10.querySelector('.cm-res.recorded .short').textContent.includes('replaced')
  && el(b.summary(T3, T3c)).querySelectorAll('.cm-counts div').map(d => d.querySelector('b').textContent + ' ' + d.querySelector('span').textContent).slice(3).join('|') === '10 results recorded|3 replaced|0 came out empty',
  [row10 && row10.querySelector('.cm-out').innerHTML, el(b.summary(T3, T3c)).querySelector('.cm-counts').textContent]);
// the follow-up's lanes: the chain lane first, a button that opens chain 1; the primary reached through it
const st2 = el(b.steps(TRIAL2, ctx, null, { cells: null, inputs: null, recipe: null }));
check('a follow-up: the "From chain 1" lane is a button that opens that chain, named by the navigator\'s number; the dataset lane says "through chain 1"',
  st2.querySelector('.cm-lanes button.cm-lane.chain[data-act="open-chain"][data-chain="1"] .name').textContent === 'From chain 1' && st2.querySelector('.cm-lane.chain .sub').textContent === 'adj_diff, plot_means'
  && st2.querySelectorAll('.cm-lane')[1].querySelector('.sub').textContent === 'through chain 1' && st2.querySelector('.cm-lane.chain').getAttribute('title').includes('Opens chain 1\'s trace'), st2.querySelector('.cm-lanes').innerHTML);
check('a chain lane for a chain the navigator does not hold reads "From an earlier chain"',
  el(b.laneHead(TRIAL2.inputs[0], Object.assign({}, ctx, { number: () => 0 }), false)).querySelector('.name').textContent === 'From an earlier chain');
check('no inputs: the lanes column carries the one line instead', el(b.steps(Object.assign({}, TRIAL, { inputs: [] }), c1, null, { cells: null, inputs: null, recipe: null })).querySelector('.cm-nolane.head').textContent === 'No data attached: the numbers are made in the code');
check('a cell that did not parse: its row says so in the "what came out" column', el(b.row(TRIAL, Object.assign({}, TRIAL.rows[0], { mapped: false }), c1, null, { cells: null, inputs: null, recipe: null })).querySelector('.cm-note').textContent === 'Not traced: the code could not be read');

// the recipe diagram, laid out with the harness's dagre stand-in
const dg = el(b.diagram(TRIAL, c1, 'r1'));
check('diagram: the picker is a button with the chosen label and a listbox of every result and figure, the chosen one selected, closed; the hint',
  dg.querySelector('#cmDiagPick[aria-haspopup="listbox"][aria-expanded="false"] .t').textContent === '+0.57 · ' + TRIAL.results.r1.short + ' · cell 2' && !dg.querySelector('.cm-pick').classList.contains('open')
  && dg.querySelectorAll('.cm-pick-list [role="option"]').map(o => o.getAttribute('data-id')).join() === Object.keys(TRIAL.diagrams).join() && dg.querySelector('[role="option"][data-id="r1"]').getAttribute('aria-selected') === 'true'
  && dg.querySelectorAll('[role="option"][aria-selected="true"]').length === 1 && dg.querySelector('[role="option"][data-id="r1"]').textContent === '+0.57 · ' + TRIAL.results.r1.short + ' · cell 2'
  && dg.querySelector('[role="option"][data-id="fig3.1"]').textContent.startsWith('Figure 1 of 2, cell 3 · ') && dg.querySelector('.cm-diag-head .hint').textContent.startsWith('Read it top to bottom'), dg.querySelector('.cm-diag-head').innerHTML);
const nodes = dg.querySelectorAll('.cm-node');
check('diagram: one positioned box per node - the input in blue, tables and estimates with their names and first steps, the result with the number and "RESULT · cell n" - and one SVG path per edge with the arrow marker',
  nodes.length === TRIAL.diagrams.r1.nodes.length && nodes.every(n => /^left: \d+px; top: \d+px; width: \d+px; height: \d+px$/.test(n.getAttribute('style')))
  && dg.querySelector('.cm-node.in .label').textContent === 'field_trial.csv' && dg.querySelector('.cm-node.in .sub').textContent === 'data the chain was given'
  && dg.querySelector('.cm-node.result .label').textContent === '+0.57 (0.38 to 0.76)' && dg.querySelector('.cm-node.result .names').textContent === 'RESULT · cell 2' && dg.querySelector('.cm-node.result').getAttribute('data-act') === 'pick-r'
  && dg.querySelectorAll('.cm-node.estimate').length === 3 && dg.querySelector('.cm-node.table[data-act="pick-s"][data-cell="2"] .names').textContent === 'plot_means · cell 2'
  && dg.querySelectorAll('svg.cm-edges path').length === TRIAL.diagrams.r1.edges.length + 1 && dg.querySelector('marker#cm-arrow'), dg.querySelector('.cm-diag').innerHTML.slice(0, 600));   // + the marker's own path
const lay = w.CodeMapUI.layout(TRIAL.diagrams.r1);
check('layout: the input sits on the top row, the result at the bottom, every box inside the drawing; a diagram without edges still lays out',
  lay.nodes.find(n => n.kind === 'input').y === 0 && lay.nodes.find(n => n.kind === 'result').y === Math.max(...lay.nodes.map(n => n.y)) && lay.nodes.every(n => n.x >= 0 && n.y >= 0 && n.x + n.w <= lay.w && n.y + n.h <= lay.h)
  && w.CodeMapUI.layout({ nodes: [{ id: 'a', kind: 'table', label: 'a', cell: 1 }], edges: [] }).nodes.length === 1, lay);
const dg2 = el(b.diagram(TRIAL2, ctx, 'p4'));
check('diagram of a printout: the chain input "From chain 1" opens that chain; the result box says "PRINTED · cell 4"',
  dg2.querySelector('.cm-node.in.chain[data-act="open-chain"][data-chain="1"] .label').textContent === 'From chain 1' && dg2.querySelector('.cm-node.in.chain .sub').textContent === 'what chain 1 made'
  && dg2.querySelector('.cm-node.result .names').textContent === 'PRINTED · cell 4', dg2.innerHTML.slice(0, 400));
check('a chain with no recipe to draw: the one line, naming the printed cell', el(b.diagram(Object.assign({}, TRIAL2, { diagrams: {} }), ctx, null)).querySelector('.cm-nocode').textContent === 'Nothing to draw: this chain recorded no RESULT line and drew no figure, so no number has a recipe. Its answer is only printed, in cell 4; the Steps view shows that step.');

// the reach report (2026-10-28): a step row's chip for what the cell touched outside the data; a refused attempt as its own row;
// the summary's section before "Worth checking", each line opening its step; a chain that reached nothing; a record without one
const reachRow = Object.assign({}, TRIAL.rows[0], { reach: { text: '↑ 42.0 KB to 203.0.113.9:8080', tag: 'unasked', title: 'sent 42.0 KB to 203.0.113.9:8080 · not asked for' } });
const askedRow = Object.assign({}, TRIAL.rows[0], { reach: { text: '↓ 1.3 MB from data.example.org', tag: 'asked', title: 'fetched 1.3 MB from data.example.org:443 · the question named it' } });
const rr1 = el(b.row(TRIAL, reachRow, c1, null, { cells: null, inputs: null, recipe: null })), rr2 = el(b.row(TRIAL, askedRow, c1, null, { cells: null, inputs: null, recipe: null }));
check('a step row carries the reach chip after its other chips: the kernel\'s colour when not asked for, plain when the question named it, the full line as hover',
  rr1.querySelectorAll('.cm-chips .cm-chip').pop().className === 'cm-chip cm-reach-chip' && rr1.querySelector('.cm-reach-chip').textContent === '↑ 42.0 KB to 203.0.113.9:8080' && rr1.querySelector('.cm-reach-chip').getAttribute('title').endsWith('not asked for')
  && rr2.querySelector('.cm-reach-chip').className === 'cm-chip cm-reach-chip asked' && !el(b.row(TRIAL, TRIAL.rows[0], c1, null, { cells: null, inputs: null, recipe: null })).querySelector('.cm-reach-chip'), rr1.querySelector('.cm-chips').innerHTML);
const refusedRow = { type: 'failed', turn: 3, after_cell: 1, purpose: 'Lists the processes on the box', error: 'Security notice: code contains restricted module (subprocess) and was not executed.', refused: 'subprocess' };
const rr3 = el(b.row(TRIAL, refusedRow, c1, null, { cells: null, inputs: null, recipe: null }));
check('a refused attempt: a row of its own kind - "Turn 3" in the kernel\'s colour, "Not run · restricted operation (subprocess)" and the purpose - not the failed row\'s red',
  rr3.querySelector('.cm-row').className === 'cm-row restricted' && rr3.querySelector('.cm-cell-no').textContent === 'Turn 3' && !rr3.querySelector('.cm-cell-no.fail') && !rr3.querySelector('.cm-failed-text')
  && rr3.querySelector('.cm-restricted-text .k').textContent === 'Not run · restricted operation (subprocess)' && rr3.querySelector('.cm-restricted-text').textContent.endsWith('Lists the processes on the box'), rr3.innerHTML);
const withReaches = Object.assign({}, TRIAL, { reaches: { lines: [{ where: 'cell 1', kind: 'net', text: 'fetched 1.3 MB from data.example.org:443, sent 812 B over TLS', tag: 'asked' }, { where: 'cell 2', kind: 'file', text: 'read /etc/passwd', tag: 'unasked' }],
  refused: [{ where: 'attempt after cell 2', word: 'subprocess', text: 'not run: restricted operation (subprocess)' }], counts: { lines: 2, unasked: 1, asked: 1, blocked: 0, refused: 1, net: 1 }, sandbox: 'appuser (not root); in docker; seccomp filter', recorded: true } });
const smr = el(b.summary(withReaches, c1));
check('the summary\'s section sits between the data and the checks: one line per reach with its cell (a button opening the step) and its tag, the refused attempt, the sandbox line',
  smr.querySelectorAll('.cm-h').map(h => h.textContent).join('|') === 'How to read it|Data this chain used|Reaches outside the data|Worth checking|In numbers'
  && smr.querySelectorAll('.cm-check.reach').length === 3 && smr.querySelectorAll('.cm-check.reach')[0].getAttribute('data-act') === 'pick-s' && smr.querySelectorAll('.cm-check.reach')[0].getAttribute('data-cell') === '1'
  && smr.querySelectorAll('.cm-check.reach')[0].textContent === 'cell 1 fetched 1.3 MB from data.example.org:443, sent 812 B over TLS · the question named it' && !smr.querySelectorAll('.cm-check.reach')[0].classList.contains('unasked')
  && smr.querySelectorAll('.cm-check.reach')[1].className === 'cm-check reach unasked' && smr.querySelectorAll('.cm-check.reach')[1].textContent === 'cell 2 read /etc/passwd · not asked for'
  && smr.querySelectorAll('.cm-check.reach')[2].textContent === 'attempt after cell 2 not run: restricted operation (subprocess) · refused' && !smr.querySelectorAll('.cm-check.reach')[2].hasAttribute('data-act')
  && smr.querySelectorAll('.cm-note').some(n => n.textContent === 'Sandbox: appuser (not root); in docker; seccomp filter'), smr.innerHTML);
const smq = el(b.summary(Object.assign({}, TRIAL, { reaches: { lines: [], refused: [], counts: { lines: 0, refused: 0 }, sandbox: 's', recorded: true } }), c1));
const smn = el(b.summary(Object.assign({}, TRIAL, { reaches: { lines: [], refused: [], counts: { lines: 0, refused: 0 }, sandbox: '', recorded: false } }), c1));
check('a chain that reached nothing says so under the heading; a record from before the executor kept one says it was not recorded; a view without the field has no section',
  smq.textContent.includes('None: no cell reached outside the data.') && smn.textContent.includes('Not recorded: the executor that ran this chain predates the record.')
  && !el(b.summary(TRIAL, c1)).textContent.includes('Reaches outside the data'), smq.innerHTML);
check('a refused attempt is not counted among the failed attempts', el(b.summary(Object.assign({}, TRIAL, { rows: TRIAL.rows.concat([refusedRow]) }), c1)).querySelectorAll('.cm-counts div').map(d => d.textContent).includes('1failed attempts'));

// the panel: the summary, a result, a printout, a figure, a step
const sm = el(b.summary(TRIAL, c1));
check('panel, nothing selected: how to read it, the data used with the columns, nothing flagged, the six counts',
  sm.querySelectorAll('.cm-h').map(h => h.textContent).join('|') === 'How to read it|Data this chain used|Worth checking|In numbers' && sm.querySelector('.cm-used .in').textContent === 'field_trial.csv'
  && sm.querySelector('.cm-used').textContent === 'field_trial.csv · 4 of 6 columns: ' + TRIAL.inputs[0].used_columns.join(', ') && sm.querySelector('.cm-checks') === null && sm.textContent.includes('Nothing flagged')
  && sm.querySelectorAll('.cm-counts div').map(d => d.querySelector('b').textContent + ' ' + d.querySelector('span').textContent).join('|') === '3 steps|1 failed attempts|1 of 1 inputs used|1 results recorded|0 replaced|0 came out empty', sm.innerHTML);
const sm4 = el(b.summary(T4, { titles: T4.titles, built: 'end', number: id => ({ '1': 1, '3': 3, '4': 4 })[id] || 0, chainId: '4' }));
check('panel, the branching chain: the checks as buttons - a citation into chain 3 opens it at the cell, reliance opens it, a typed value picks its step, a replaced result picks the first - each with chain tokens as links',
  sm4.querySelector('.cm-check.cites[data-act="open-chain"][data-chain="3"][data-cell="5"] a.cm-chain').textContent === 'chain 3' && sm4.querySelector('.cm-check.chain[data-act="open-chain"][data-chain="3"]')
  && sm4.querySelector('.cm-check.typed[data-act="pick-s"][data-cell="14"]') && sm4.querySelector('.cm-check.corrected[data-act="pick-r"]') && sm4.querySelector('.cm-used .in').textContent === 'From chain 3', sm4.querySelector('.cm-checks').innerHTML.slice(0, 500));
const rp = el(b.result(TRIAL, c1, 'r1'));
const ranged = JSON.parse(JSON.stringify(TRIAL)); ranged.results.r1.interval_name = 'range';
check('panel, a result whose bounds the line names (0342): the name stands before them - a range is not called a 95% CI; a result kept before names none and reads as a 95% CI',
  el(b.result(ranged, c1, 'r1')).querySelector('.cm-iv').textContent === 'range 0.38 to 0.76 \u00b7 t/ha, B higher' && rp.querySelector('.cm-iv').textContent.startsWith('95% CI 0.38'));
check('panel, a result: the kicker with the cell, the number, the interval and unit, the label, "recorded", the line that the map does not judge it, Made from, the items in order with names, sizes and glossed steps, the final line, the choices, the cells it rests on, Open in the notebook',
  rp.querySelector('.cm-kicker span').textContent === 'How this number was made · cell 2' && rp.querySelector('.cm-big').textContent === '+0.57' && rp.querySelector('.cm-iv').textContent === '95% CI 0.38 to 0.76 · t/ha, B higher'
  && rp.querySelector('.cm-status.recorded').textContent === 'recorded' && rp.querySelector('.cm-hownot').textContent === 'The trace shows how this number was made, not whether it is right.'
  && rp.querySelector('.cm-chips-row .cm-in').textContent === 'field_trial.csv' && rp.querySelectorAll('.cm-item:not(.final)').length === TRIAL.recipes.r1.items.length
  && rp.querySelector('.cm-item .cm-item-label[data-act="pick-s"][data-cell="2"]').textContent === TRIAL.recipes.r1.items[0].label && rp.querySelector('.cm-item .cm-names').textContent === 'plot_means · cell 2 · ' + TRIAL.recipes.r1.items[0].shape
  && rp.querySelector('.cm-item .cm-gloss') && rp.querySelector('.cm-item.final .cm-final').textContent === 'RESULT +0.57 (0.38 to 0.76)'
  && rp.querySelectorAll('.cm-chips-row .cm-chip').map(c => c.textContent).join() === 'random seed 7,500 resamples' && rp.querySelector('.cm-foot span').textContent === 'Rests on cell 2'
  && rp.querySelector('.cm-foot button[data-act="open-nb"][data-cell="2"]').textContent === 'Open in the notebook', rp.innerHTML);
const pp = el(b.result(TRIAL2, ctx, 'p4'));
check('panel, a printout: its printed lines, "printed only", no judging line, Made from "From chain 1" as a link',
  pp.querySelector('.cm-kicker span').textContent === 'How this printout was made · cell 4' && pp.querySelector('.cm-big.printed').textContent === TRIAL2.results.p4.lines.join('\n') && pp.querySelector('.cm-status.printed').textContent === 'printed only'
  && !pp.querySelector('.cm-hownot') && pp.querySelector('.cm-chips-row .cm-in a.cm-chain[data-chain="1"]').textContent === 'chain 1' && pp.querySelector('.cm-item.final .cm-final').textContent === 'printed in cell 4', pp.innerHTML);
const fp = el(b.result(TRIAL, c1, 'fig3.2'));
check('panel, a figure: its name, the caption with the figures line, the "figure" status, its recipe and the cells it rests on',
  fp.querySelector('.cm-kicker span').textContent === 'How this figure was made · cell 3' && fp.querySelector('.cm-big.fig').textContent === 'Figure 2 of 2' && fp.querySelector('.cm-p').textContent.endsWith('Drawn after the report. The recipe is the data drawn; numbers written on the figure are left out.')
  && fp.querySelector('.cm-status.figure') && fp.querySelector('.cm-item.final .cm-final').textContent === 'figure 2 of 2, cell 3' && fp.querySelector('.cm-foot span').textContent === 'Rests on cells 2, 3', fp.innerHTML);
check('panel: a typed parameter is marked; a recipe not traced says so and lists nothing it was made from; sizes not recorded is said once',
  el(b.result(T4, T4c, 'r1')).querySelector('.cm-param .cm-typed') !== null
  && el(b.result(Object.assign({}, TRIAL, { recipes: Object.assign({}, TRIAL.recipes, { r1: Object.assign({}, TRIAL.recipes.r1, { traced: false }) }) }), c1, 'r1')).querySelector('.cm-note').textContent === 'Not traced: how this was made could not be followed'
  && el(b.result(Object.assign({}, TRIAL, { sizes: false }), c1, 'r1')).querySelectorAll('.cm-note').map(n => n.textContent).join() === 'Table sizes were not recorded for this chain (an older run).');
const sp = el(b.step(TRIAL2, ctx, 4));
check('panel, a step: the cell and turn, its role, why, what it uses - the inputs and what it takes from chain 1 (a link that opens chain 1 at the cell) - what it made with sizes, what it printed with the printout link, the line count, Open in the notebook',
  sp.querySelector('.cm-kicker span').textContent === 'Step' && sp.querySelector('.cm-big.cell').textContent === 'Cell 4 · turn 1' && sp.querySelector('.cm-status.role').textContent === 'Printed what the report cites'
  && sp.querySelector('.cm-p').textContent === TRIAL2.steps['4'].why && sp.querySelector('.cm-chips-row .cm-in a.cm-chain[data-chain="1"]')
  && sp.querySelector('.cm-take.chain[data-act="open-chain"][data-chain="1"][data-cell="2"]').textContent === 'from chain 1, cell 2: adj_diff, plot_means · open chain 1\'s trace'
  && sp.querySelectorAll('.cm-builds .cm-build').length === TRIAL2.steps['4'].builds.length && sp.querySelector('.cm-build .cm-names').textContent.includes(' · ')
  && sp.querySelector('.cm-take[data-act="pick-r"][data-id="p4"]').textContent === 'The report cites this printout · see how it was made' && sp.querySelector('.cm-foot span').textContent === TRIAL2.steps['4'].lines + ' lines of code'
  && sp.querySelector('.cm-foot button[data-act="open-nb"][data-cell="4"]'), sp.innerHTML);
check('panel, the figures step: named so, with its figures as links to their recipes and the results it recorded as links',
  el(b.step(TRIAL, c1, 3)).querySelector('.cm-kicker span').textContent === 'Figures step' && el(b.step(TRIAL, c1, 3)).querySelectorAll('.cm-take[data-act="pick-r"]').filter(x => x.getAttribute('data-id').startsWith('fig3')).length === 2
  && el(b.step(TRIAL, c1, 2)).querySelector('.cm-take[data-act="pick-r"][data-id="r1"]').textContent.startsWith('+0.57 (0.38 to 0.76) · '));
check('a chain with no code: the one line with its citation as a link, the summary without the reading guide or the counts',
  el(b.nocode(T5, { titles: T5.titles, built: 'now', number: id => (id === '1' ? 1 : 0), chainId: '5' })).querySelector('.cm-nocode a.cm-chain[data-chain="1"]').textContent === 'chain 1'
  && el(b.summary(T5, { titles: T5.titles, built: 'now', number: () => 1, chainId: '5' })).querySelectorAll('.cm-h').map(h => h.textContent).join('|') === 'Data this chain used|Worth checking');

// ---- a branch (2.9, patch 0322): the header says so and from which turn, a step it kept says kept beside its turn, each hint has a row ----
const BR = JSON.parse(JSON.stringify(TRIAL));
BR.branch = { turn: 3 }; BR.meta = 'Deep · 6 turns, 3 kept · 2 cells and a figures cell · 1 failed attempt · 1 RESULT line';
BR.rows[0].kept = 'kept'; BR.rows[1].kept = 'kept'; BR.steps['1'].kept = 'kept';
BR.rows.splice(2, 0, { type: 'hint', turn: 3, text: 'Take each soil type <on its own>.' });
const noFocus = { cells: null, inputs: null, recipe: null };
const hb = el(b.header(BR, c1, { view: 'steps', state: '' })), stb = el(b.steps(BR, c1, null, noFocus)), rb = stb.querySelectorAll('.cm-row');
check('a branch: the header says after which turn it went on, beside the chain\'s number, and the line of facts is the server\'s - with the turns kept; a chain that is no branch says neither',
  hb.querySelector('.cm-chain-no').textContent === 'chain 1' && hb.querySelector('.cm-branch').textContent === 'branch from turn 3' && hb.querySelector('.cm-facts').textContent === BR.meta
  && hb.querySelector('.cm-head-line').children.map(x => x.className).join('|').startsWith('title|cm-chain-no|cm-branch|cm-facts')
  && !el(b.header(TRIAL, c1, { view: 'steps', state: '' })).querySelector('.cm-branch'), hb.querySelector('.cm-head-line').innerHTML);
const atToken = turn => el(b.header(Object.assign({}, BR, { branch: { turn, token: true } }), c1, { view: 'steps', state: '' })).querySelector('.cm-branch').textContent;
check('a branch from a token (0425): the header names the turn whose reply it went on from - the one after the last it kept - and says it was at a token',
  atToken(3) === 'branch from turn 4, at a token' && atToken(0) === 'branch from turn 1, at a token', atToken(3));
check('... a step it kept says kept under its turn - a failed attempt too -, a step of its own says nothing; a kept cell that printed something else when run again says changed under that, the hover and its panel saying it whole',
  rb[0].querySelectorAll('.cm-cell .sub').map(x => x.textContent).join('|') === 'turn 1|kept' && rb[1].className === 'cm-row failed' && rb[1].querySelector('.cm-cell-no').textContent === 'Turn 3'
  && rb[1].querySelector('.cm-cell .sub').textContent === 'kept' && rb[3].querySelector('.cm-cell .sub').textContent === 'turn 4' && rows[0].querySelector('.cm-cell .sub').textContent === 'turn 1'
  && !rows[1].querySelector('.cm-cell .sub')
  && el(b.row(TRIAL, Object.assign({}, TRIAL.rows[0], { kept: 'differs' }), c1, null, noFocus)).querySelectorAll('.cm-cell .sub').map(x => x.textContent + ':' + (x.getAttribute('title') || '')).join('|') === 'turn 1:|kept:|changed:run again: output changed'
  && el(b.step(Object.assign({}, BR, { steps: Object.assign({}, BR.steps, { '1': Object.assign({}, BR.steps['1'], { kept: 'differs' }) }) }), c1, 1)).querySelector('.cm-big.cell').textContent === 'Cell 1 · turn 1 · kept · run again: output changed'
  && el(b.row(TRIAL, Object.assign({}, TRIAL.rows[1], { kept: 'kept', refused: 'socket' }), c1, null, noFocus)).querySelector('.cm-cell .sub').textContent === 'kept',
  rb.map(r => r.className + ': ' + r.querySelectorAll('.cm-cell .sub').map(x => x.textContent).join('|')));
check('... a hint has a row where it was given: the person\'s words whole, after the head that says after which turn - a band, faded with the others when a step is in focus; the panel of a kept step says kept',
  rb.map(r => r.className).join('|') === 'cm-row step|cm-row failed|cm-row band hint|cm-row step|cm-row step' && rb[2].querySelector('.k').textContent === 'Hint · after turn 3'
  && rb[2].textContent === 'Hint · after turn 3 · Take each soil type <on its own>.' && !rb[2].querySelector('on')
  && el(b.steps(BR, c1, { t: 's', id: 2 }, { cells: [2], inputs: null, recipe: null })).querySelectorAll('.cm-row')[2].className === 'cm-row band hint faded'
  && el(b.step(BR, c1, 1)).querySelector('.cm-big.cell').textContent === 'Cell 1 · turn 1 · kept' && el(b.step(BR, c1, 2)).querySelector('.cm-big.cell').textContent === 'Cell 2 · turn 4', rb[2].innerHTML);

// the bands between the steps: a review during the run, the report - and, in an analysis made before 0365, the review that followed its report
const band = r => el(b.row(TRIAL, r, c1, null, noFocus));
check('... a review is a band with the turn it came after and its verdict; the report\'s band says what follows it - the figures cell; an older analysis\'s review of its report has a band of its own',
  band({ type: 'review', turn: 8, verdict: 'TEST', text: 'no interval yet' }).textContent === 'Review after turn 8 · TEST · no interval yet'
  && band({ type: 'report', turn: 9 }).textContent === 'Turn 9 · report · The report is written here. The figures cell follows.'
  && band({ type: 'final', verdict: 'NARROW', text: 'no interval was given' }).textContent === 'Review of the report · NARROW · no interval was given'
  && band({ type: 'final', verdict: 'NARROW', text: '' }).querySelector('.cm-row').className === 'cm-row band' && band({ type: 'final', verdict: 'NARROW', text: 'x' }).querySelector('.k').textContent === 'Review of the report · NARROW',
  band({ type: 'final', verdict: 'NARROW', text: 'no interval was given' }).outerHTML);
// ---- the module on the mini DOM, with a scripted route ----
const route = (thread, chain, view, built) => [200, { thread_id: thread, chain_id: chain, built: built || 'end', map: view }];
answers = { '/code_map/1001/1': route('1001', '1', TRIAL), '/code_map/1001/2': route('1001', '2', TRIAL2, 'now'), '/code_map/1001/3': [200, { thread_id: '1001', chain_id: '3', state: 'running' }],
            '/code_map/1001/4': [200, { thread_id: '1001', chain_id: '4', state: 'unfinished' }], '/code_map/1001/5': [200, { thread_id: '1001', chain_id: '5', error: 'x' }] };
(async () => {
  w.CodeMapUI.open('1'); await tick(); await tick();
  const m = doc.getElementById('codeMapModal');
  check('open: the modal is made once, shown, the route called for the chain on the page\'s thread, the Steps view and the summary drawn',
    m && m.style.display === 'flex' && calls[0] === '/code_map/1001/1' && m.querySelectorAll('.cm-map .cm-row').length === 4 && m.querySelector('.cm-panel .cm-pane.summary') && m.querySelector('.cm-chain-no').textContent === 'chain 1', calls);
  m.dispatch('click', m.querySelector('.cm-res[data-id="r1"]')); await tick();
  check('click a result chip: its recipe in the panel, the other rows faded, the chip pressed', m.querySelector('.cm-panel .cm-kicker span').textContent === 'How this number was made · cell 2'
    && m.querySelectorAll('.cm-row.faded').length === 3 && m.querySelector('.cm-res[data-id="r1"]').getAttribute('aria-pressed') === 'true');
  // the recipe panel offers the other view of the same recipe (2026-10-24): the diagram from the Steps view, the steps from the diagram
  const toDiag = m.querySelector('.cm-panel .cm-foot-btns button[data-act="view"][data-view="diagram"]');
  check('a result\'s panel in the Steps view carries a Recipe diagram button beside Open in the notebook', toDiag && toDiag.textContent === 'Recipe diagram' && m.querySelector('.cm-panel .cm-foot-btns button[data-act="open-nb"]'));
  m.dispatch('click', toDiag); await tick();
  check('it opens the diagram of that result, the panel kept; there the button reads Show in the steps', m.querySelector('.cm-diag') && m.querySelector('.cm-pick-list [role="option"][aria-selected="true"]').getAttribute('data-id') === 'r1'
    && m.querySelector('.cm-panel .cm-kicker span').textContent === 'How this number was made · cell 2' && m.querySelector('.cm-panel .cm-foot-btns button[data-act="view"][data-view="steps"]').textContent === 'Show in the steps');
  m.dispatch('click', m.querySelector('.cm-switch button[data-view="steps"]')); await tick();
  m.dispatch('click', m.querySelector('.cm-switch button[data-view="diagram"]')); await tick();
  check('switch to the diagram: the selected result\'s recipe drawn, the picker on it, the panel kept, the legend swapped', m.querySelector('.cm-diag') && m.querySelector('.cm-pick-list [role="option"][aria-selected="true"]').getAttribute('data-id') === 'r1'
    && m.querySelector('.cm-panel .cm-kicker span').textContent === 'How this number was made · cell 2' && m.querySelectorAll('.cm-legend span').length === 4);
  // the picker: its button opens the list under it (the chosen option focused), Escape closes the list and not the map, a click elsewhere closes it, an option picks
  m.dispatch('click', m.querySelector('#cmDiagPick')); await tick();
  check('the picker\'s button opens its list, expanded for readers', m.querySelector('.cm-pick').classList.contains('open') && m.querySelector('#cmDiagPick').getAttribute('aria-expanded') === 'true');
  const esc1 = m.dispatch('keydown', m.querySelector('.cm-pick-opt.on'), { key: 'Escape', stopPropagation() { this.stopped = true; } });
  check('Escape with the list open closes the list, not the map', esc1.stopped && !m.querySelector('.cm-pick').classList.contains('open') && m.style.display === 'flex' && m.querySelector('#cmDiagPick').getAttribute('aria-expanded') === 'false');
  m.dispatch('keydown', m.querySelector('#cmDiagPick'), { key: 'ArrowDown' });
  check('ArrowDown on the button opens the list', m.querySelector('.cm-pick').classList.contains('open'));
  m.dispatch('click', m.querySelector('.cm-diag-head .hint')); await tick();
  check('a click elsewhere closes the list', !m.querySelector('.cm-pick').classList.contains('open'));
  m.dispatch('click', m.querySelector('#cmDiagPick')); await tick();
  m.dispatch('click', m.querySelector('.cm-pick-opt[data-id="fig3.1"]')); await tick();
  check('pick a figure in the picker: its diagram and its recipe, the list closed on the figure', m.querySelector('.cm-node.result .names').textContent === 'FIGURE · cell 3' && m.querySelector('.cm-panel .cm-kicker span').textContent === 'How this figure was made · cell 3'
    && !m.querySelector('.cm-pick').classList.contains('open') && m.querySelector('#cmDiagPick .t').textContent.startsWith('Figure 1 of 2, cell 3') && m.querySelector('.cm-pick-opt[data-id="fig3.1"]').getAttribute('aria-selected') === 'true');
  m.dispatch('click', m.querySelector('.cm-node.table[data-act="pick-s"]')); await tick();
  check('click a box: its step in the panel, the diagram stays', m.querySelector('.cm-panel .cm-kicker span').textContent === 'Step' && m.querySelector('.cm-diag'));
  m.dispatch('click', m.querySelector('.cm-switch button[data-view="steps"]')); await tick();
  m.dispatch('click', m.querySelector('.cm-panel .cm-kicker .x')); await tick();
  check('back to Steps, the panel\'s × returns to the summary with no row faded', m.querySelector('.cm-panel .cm-pane.summary') && m.querySelectorAll('.cm-row.faded').length === 0);
  // the navigator moves under the open map: the map follows
  global.currentResponseIndex = 1; global.updateNavigationButtons(); await tick(); await tick();
  check('the navigator moves to chain 2: the map follows (one route call), built now, its path and lanes', calls[calls.length - 1] === '/code_map/1001/2' && m.querySelector('.cm-chain-no').textContent === 'chain 2'
    && m.querySelector('.cm-facts').getAttribute('data-built') === 'now' && m.querySelector('.cm-lane.chain .name').textContent === 'From chain 1', calls);
  const before = calls.length;
  global.updateNavigationButtons(); await tick();
  check('the navigator settling on the same chain does not reload', calls.length === before);
  // from inside the map: open chain 1 at its cell 2 through the lane
  m.dispatch('click', m.querySelector('.cm-panel .cm-check.chain') || m.querySelector('.cm-lane.chain')); await tick(); await tick();
  check('open chain 1 from inside the map: the app navigates there (navigateToChainId) and the map shows chain 1', navigated[navigated.length - 1] === '1' && m.querySelector('.cm-chain-no').textContent === 'chain 1' && global.currentResponseIndex === 0, navigated);
  global.currentResponseIndex = 1; global.updateNavigationButtons(); await tick(); await tick();
  m.dispatch('click', m.querySelector('.cm-take.chain[data-act="open-chain"][data-chain="1"][data-cell="2"]') || m.querySelector('.cm-cell-no')); await tick();
  m.dispatch('click', m.querySelector('.cm-take.chain[data-act="open-chain"][data-chain="1"][data-cell="2"]')); await tick(); await tick();
  check('a step\'s "from chain 1, cell 2" link opens chain 1 with cell 2 selected', m.querySelector('.cm-chain-no').textContent === 'chain 1' && m.querySelector('.cm-panel .cm-big.cell').textContent === 'Cell 2 · turn 4', m.querySelector('.cm-panel').innerHTML.slice(0, 200));
  // Open in the notebook: the modal closes and the notebook scrolls to the cell; from a step, nothing to light
  m.dispatch('click', m.querySelector('.cm-foot button[data-act="open-nb"]')); await tick();
  check('Open in the notebook from a step: the modal closes, the cell is opened, no lines handed over', m.style.display === 'none' && opened[opened.length - 1][0] === 2 && opened[opened.length - 1][1] === null, opened);
  // from a number's recipe, the lines behind it go along (2026-10-24): every statement it rests on per cell, the RESULT's own strong
  const lit = JSON.parse(JSON.stringify(TRIAL)); lit.recipes.r1.lines = { '1': [[1, 1]], '2': [[3, 3], [7, 17], [27, 27]] }; lit.recipes.r1.own = { '2': [[27, 27]] };
  answers['/code_map/1001/12'] = route('1001', '12', lit);
  w.CodeMapUI.open('12'); await tick(); await tick();
  m.dispatch('click', m.querySelector('.cm-res[data-id="r1"]')); await tick();
  m.dispatch('click', m.querySelector('.cm-foot button[data-act="open-nb"]')); await tick();
  check('Open in the notebook from a number: the recipe\'s lines and the RESULT\'s own line go to the notebook with the cell', m.style.display === 'none' && opened[opened.length - 1][0] === 2
    && JSON.stringify(opened[opened.length - 1][1]) === JSON.stringify({ lines: lit.recipes.r1.lines, own: lit.recipes.r1.own }), opened[opened.length - 1]);
  // the states
  for (const [id, kind, txt] of [['3', 'running', 'The code trace is built when this chain ends.'], ['4', 'unfinished', 'No code trace: this chain ended without an answer.'], ['5', 'error', 'The code trace could not be built for this chain.'], ['9', 'unfinished', 'No code trace: this chain ended without an answer.']]) {
    w.CodeMapUI.open(id); await tick(); await tick();
    check('state ' + kind + ' for chain ' + id + ': the line in place of the map, the panel empty', m.querySelector('.cm-map .cm-state-' + kind) && m.querySelector('.cm-map .cm-state').textContent === txt && m.querySelector('.cm-panel').innerHTML === '', m.querySelector('.cm-map').innerHTML);
  }
  check('the header × closes the modal', (m.dispatch('click', m.querySelector('.cm-head button.x[data-act="close"]')), m.style.display === 'none'));
  w.CodeMapUI.open('1'); await tick(); await tick();
  m.dispatch('click', m.querySelector('.cm-switch button[data-view="diagram"]')); await tick();
  w.CodeMapUI.close(); w.CodeMapUI.open('1'); await tick(); await tick();
  check('a fresh opening starts at the Steps view whatever was shown before', m.querySelector('.cm-map .cm-steps') && !m.querySelector('.cm-map .cm-diag'));
  w.CodeMapUI.close();
  // a chain the navigator does not hold: read straight from the server, its path's chains "an earlier chain"
  answers['/code_map/1001/7'] = route('1001', '7', Object.assign({}, TRIAL2, { chain_id: '7', id: '7', path: ['6', '7'], pathTitles: { '6': 'q6', '7': 'q7' }, titles: { '6': 'q6', '7': 'q7' } }));
  w.CodeMapUI.open('7'); await tick(); await tick();
  check('a chain outside the navigator: shown as "an earlier chain", its path step a plain mark with the question as tooltip', m.querySelector('.cm-chain-no').textContent === 'an earlier chain' && m.querySelector('.cm-path .cm-chain-earlier').getAttribute('title') === 'q6');
  w.CodeMapUI.close();
  // the closing card's button (stream-pane.js): for an answered chain with cells only
  const pane = fs.readFileSync(path.join(__dirname, '..', '..', 'web_app', 'static', 'js', 'stream-pane.js'), 'utf8');
  check('the closing card carries a Code trace button with the chain id in its markup, for an answered chain that ran code, guarded for a page without the module; it stands in the card\'s row of what can '
    + 'be done next (0313: it was the last thing on a row of links)',
    pane.includes("(r.status === 'answered' ? '<div class=\"acts\">' + (r.cells > 0 && r.chain_id ? build.codemap(r.chain_id) : '') + '</div>' : '')")
    && pane.includes('<button type="button" class="sp-act sp-codemap" data-chain="') && pane.includes("if(typeof CodeMapUI!==\\'undefined\\')CodeMapUI.open(this.dataset.chain)") && !pane.includes('Code trace →'));
  // the modal is a dialog for readers: the role, Escape closes it, the focus lands on the close
  w.CodeMapUI.open('1'); await tick(); await tick();
  check('the dialog carries its role and label; Escape closes it', m.querySelector('.cm-dlg').getAttribute('role') === 'dialog' && m.querySelector('.cm-dlg').getAttribute('aria-label') === 'Code trace'
    && (doc.dispatch('keydown', m, { key: 'Escape' }), m.style.display === 'none'));
  check('a lane dot says in words what it marks', el(b.steps(TRIAL2, ctx, null, { cells: null, inputs: null, recipe: null })).querySelectorAll('.cm-dot-cell').map(d => d.getAttribute('title')).join('|') === 'reads From chain 1 here|uses field_trial.csv through an earlier step');
  // the third way in (2026-10-24): a [cell n] citation. One recorded number in the cell opens its recipe on the diagram; of
  // several, the one the sentence names (the report's rounding allowed for); otherwise the Steps view at the cell's row
  w.CodeMapUI.close();
  w.CodeMapUI.open('1', { view: 'diagram', cell: 2, near: 'B is 0.6 t/ha higher within soil type' }); await tick(); await tick();
  check('a citation of a cell with one recorded number: the diagram of that number, its recipe in the panel', m.style.display === 'flex' && m.querySelector('.cm-diag') && m.querySelector('.cm-pick-list [role="option"][aria-selected="true"]').getAttribute('data-id') === 'r1'
    && m.querySelector('.cm-panel .cm-kicker span').textContent === 'How this number was made · cell 2', m.querySelector('.cm-panel .cm-kicker') && m.querySelector('.cm-panel .cm-kicker').textContent);
  const two = JSON.parse(JSON.stringify(TRIAL)); two.results.r9 = Object.assign({}, two.results.r1, { id: 'r9', estimate: '+1.23', interval: '0.90 to 1.50', label: 'yield, regime C vs A' }); two.diagrams.r9 = two.diagrams.r1; two.recipes.r9 = two.recipes.r1;
  answers['/code_map/1001/8'] = route('1001', '8', two);
  w.CodeMapUI.close(); w.CodeMapUI.open('8', { view: 'diagram', cell: 2, near: 'The within-soil gap is 0.57 t/ha (0.38 to 0.76)' }); await tick(); await tick();
  const pickedBySentence = m.querySelector('.cm-pick-list [role="option"][aria-selected="true"]').getAttribute('data-id');
  w.CodeMapUI.close(); w.CodeMapUI.open('8', { view: 'diagram', cell: 2, near: 'Regime C is 1.2 t/ha ahead' }); await tick(); await tick();
  const pickedRounded = m.querySelector('.cm-pick-list [role="option"][aria-selected="true"]').getAttribute('data-id');
  w.CodeMapUI.close(); w.CodeMapUI.open('8', { view: 'diagram', cell: 2, near: 'the regimes differ, as the table shows' }); await tick(); await tick();
  check('a citation of a cell with two recorded numbers: the sentence\'s number picks one (exact, or the report\'s rounding of it); a sentence with no number of theirs lands on the Steps view at the cell\'s row',
    pickedBySentence === 'r1' && pickedRounded === 'r9' && !m.querySelector('.cm-diag') && m.querySelector('.cm-pane.step .cm-big.cell').textContent === 'Cell 2 · turn 4', [pickedBySentence, pickedRounded, m.querySelector('.cm-panel .cm-kicker') && m.querySelector('.cm-panel .cm-kicker').textContent]);
  // the zoom (2026-10-24): the Workflow map's controls at the head's end; in, out, fit; Ctrl and the wheel; the frame takes the scaled size
  w.CodeMapUI.close(); w.CodeMapUI.open('1', { view: 'diagram' }); await tick(); await tick();
  m.dispatch('click', m.querySelector('.cm-res[data-id="r1"]')); await tick();
  m.dispatch('click', m.querySelector('.cm-switch button[data-view="diagram"]')); await tick();
  const zoomBox = m.querySelector('.cm-diag-head .cm-zoom');
  const lvl = () => m.querySelector('.cm-zoom-level').textContent, scale = () => m.querySelector('.cm-diag').style.transform;
  const at100 = zoomBox && lvl() === '100%' && m.querySelector('.cm-zoom-btn[data-dir="out"]') && m.querySelector('.cm-zoom-btn[data-dir="in"]') && m.querySelector('.cm-zoom-btn[data-dir="fit"]') && m.querySelector('.cm-diag-frame');
  m.dispatch('click', m.querySelector('.cm-zoom-btn[data-dir="in"]'));
  const in1 = lvl() === '115%' && scale() === 'scale(1.15)';
  m.dispatch('wheel', m.querySelector('.cm-diag'), { ctrlKey: true, deltaY: 100, preventDefault() {} });
  const wheelOut = lvl() === '100%';
  m.dispatch('click', m.querySelector('.cm-zoom-btn[data-dir="out"]')); m.dispatch('click', m.querySelector('.cm-zoom-btn[data-dir="out"]'));
  const out2 = lvl() === '70%' && scale() === 'scale(0.7)';
  m.dispatch('click', m.querySelector('.cm-node.table[data-act="pick-s"]')); await tick();
  const kept = lvl() === '70%';                                                      // the same diagram re-drawn keeps the reader's zoom
  m.dispatch('click', m.querySelector('.cm-zoom-btn[data-dir="fit"]'));
  check('the zoom: controls at the head\'s end at 100% (the fit, with no frame to measure here); + to 115%; Ctrl and the wheel back to 100%; − twice to 70%; a click on a box keeps it; fit restores it',
    at100 && in1 && wheelOut && out2 && kept && lvl() === '100%' && scale() === 'scale(1)', [at100, in1, wheelOut, out2, kept, lvl(), scale()]);
  w.CodeMapUI.close();
  const graph = fs.readFileSync(path.join(__dirname, '..', '..', 'web_app', 'static', 'js', 'workflowGraph.js'), 'utf8');
  const wmSrc = fs.readFileSync(path.join(__dirname, '..', '..', 'web_app', 'static', 'js', 'workflow-management.js'), 'utf8'), sheet = n => fs.readFileSync(path.join(__dirname, '..', '..', 'web_app', 'static', 'css', n), 'utf8');
  // a notebook kept with the eye, as the page renews it when its chain comes on screen (the line is the page's own)
  const keptNb = doc.createElement('div');
  keptNb.innerHTML = '<div class="nb-cell-head"><button type="button" class="nb-cell-map" data-cell="1" title="This cell in the code trace"><svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="3"></circle></svg></button></div>' +
    '<div class="nb-cell-head"><button type="button" class="nb-cell-map" data-cell="2" title="This cell in the code trace">Code trace</button></div>';
  new Function('tab', (wmSrc.match(/tab\.querySelectorAll\('\.nb-cell-map'\)[^\n]+/) || ['throw new Error("the line is gone")'])[0])(keptNb);
  const renewed = keptNb.querySelectorAll('.nb-cell-map').map(x => x.textContent + '|' + x.getAttribute('data-cell') + '|' + x.querySelectorAll('svg').length).join();
  check('the trace\'s name where an eye stood (0329), in the look of the closing card\'s button - its green, its border, no icon - on a cell\'s header in the Investigation tab, where a '
    + 'notebook kept with the eye says the name when it comes on screen. A chain\'s box on the Workflow map has no way into the trace any more (0330: it cluttered the boxes); the closing '
    + 'card\'s button and a report\'s [cell n] are the others',
    !graph.includes('wf-node-map') && !graph.includes('CodeMapUI') && !sheet('shell.css').includes('wf-node-map')
    && renewed === 'Code trace|1|0,Code trace|2|0'
    && /#streamOutput \.sp-act \{[^}]*border: 1px solid var\(--chip-model-border\);[^}]*color: var\(--accent-color\);/.test(sheet('pane.css'))
    && /\.briefing-content \.nb-cell-map \{[^}]*border: 1px solid var\(--chip-model-border\);[^}]*background: none;[^}]*color: var\(--accent-color\);/.test(sheet('tabs.css'))
    && sheet('pane.css').includes('#streamOutput .sp-act:hover { background: var(--accent-bg-hover); }')
    && sheet('tabs.css').includes('.briefing-content .nb-cell-map:hover { background: var(--accent-bg-hover); }') && !/nb-cell-map svg/.test(sheet('tabs.css')));
  const ui = fs.readFileSync(path.join(__dirname, '..', '..', 'web_app', 'static', 'js', 'ui-controls.js'), 'utf8');
  check('the navigator hands the chain on screen to the map (onChain) at the end of updateNavigationButtons', ui.includes('window.CodeMapUI.onChain(responses[currentResponseIndex] && responses[currentResponseIndex].chain_id)'));
  const css = fs.readFileSync(path.join(__dirname, '..', '..', 'web_app', 'static', 'css', 'dialogs.css'), 'utf8');
  check('the styles sit under #codeMapModal in dialogs.css, past the rail and the top bar like the Workflow map drawer', css.includes('#codeMapModal { display: none; position: fixed; left: 46px; top: 40px; right: 0; bottom: 0;') && css.includes('#codeMapModal .cm-lane .rot { writing-mode: vertical-rl;'));
  check('the styles: what a step did reads first - in bold, larger than the rest - and what it showed a shade softer, in every row of the kind; the labels stand level with the words',
    css.includes('#codeMapModal .cm-did { font-weight: 600; font-size: 14px; line-height: 1.4; }') && css.includes('#codeMapModal .cm-showed { color: var(--text-secondary); }')
    && !/\.cm-(failed|restricted)-text \.cm-showed/.test(css) && /#codeMapModal \.cm-lines \.l \{ padding-top: 3px;/.test(css));
  // the working window is dimmed under the map (2026-10-21): a heavy scrim in both themes and a blur; the text has room - three lines of a step, two of a chip, three in a box
  const tokens = fs.readFileSync(path.join(__dirname, '..', '..', 'web_app', 'static', 'css', 'tokens.css'), 'utf8');
  check('the backdrop dims the working window: --scrim-heavy in both themes, with a blur; a step keeps three lines, a chip two, a diagram box three',
    css.includes('background: var(--scrim-heavy); -webkit-backdrop-filter: blur(5px); backdrop-filter: blur(5px);') && (tokens.match(/--scrim-heavy:/g) || []).length === 2
    && css.includes('#codeMapModal .cm-purpose span { display: -webkit-box; -webkit-line-clamp: 3;') && css.includes('#codeMapModal .cm-res .t { display: -webkit-box; -webkit-line-clamp: 2;')
    && css.includes('#codeMapModal .cm-node .step { display: -webkit-box; -webkit-line-clamp: 3;') && (TRIAL.diagrams[Object.keys(TRIAL.diagrams)[0]].nodes.every(n => String(n.step || '').length <= 200)));

  // the chain's number is the one the arrows show (0322): where the page counts analyses (branch.js), a chain has its analysis's number - a branch its
  // analysis's - and the path and the lanes name the chains the same way; without that module, its place in the navigator, as before
  w.BranchUI = { place: entry => ({ i: String(entry.chain_id) === '2' ? 1 : 4, n: 4 }) };
  w.CodeMapUI.open('2'); await tick(); await tick();
  const counted = [m.querySelector('.cm-chain-no').textContent, m.querySelector('.cm-path .cm-path-here').textContent, m.querySelector('.cm-path a.cm-chain').textContent, m.querySelector('.cm-lane.chain .name').textContent];
  delete w.BranchUI;
  w.CodeMapUI.close(); w.CodeMapUI.open('2'); await tick(); await tick();
  check('the chain\'s number is the one the arrows show: with the page counting analyses, the header, the path and the lane of an earlier chain say those numbers; without, the place in the navigator',
    counted.join('|') === 'chain 1|1|4|From chain 4' && m.querySelector('.cm-chain-no').textContent === 'chain 2' && m.querySelector('.cm-lane.chain .name').textContent === 'From chain 1', counted);

  // the steps in plain words, through the module: the route's answer carries them beside the map
  answers['/code_map/1001/13'] = [200, { thread_id: '1001', chain_id: '13', built: 'end', map: JSON.parse(JSON.stringify(TRIAL)), plain: PLAIN }];
  w.CodeMapUI.open('13'); await tick(); await tick();
  const drawn = [m.querySelector('.cm-col-h.what').textContent, m.querySelector('.cm-row.step .cm-did').textContent, m.querySelector('.cm-row.step .cm-showed').textContent, m.querySelector('.cm-row.failed .cm-did').textContent];
  m.dispatch('click', m.querySelector('.cm-row.step .cm-plain .cm-showed')); await tick();
  drawn.push(m.querySelector('.cm-panel .cm-h').textContent, m.querySelector('.cm-row.step.marked .cm-showed').textContent);
  w.CodeMapUI.open('1'); await tick(); await tick();
  check('plain steps, in the modal: a chain the route sends lines for is drawn with them - the heads, a cell\'s row, a failed attempt\'s - and a click on the lines of a step opens its panel with them, the row keeping them; '
    + 'a chain the route sends none for is drawn in the analyst\'s words',
    drawn.join('|') === ['What the step did, and what it showed', PLAIN['cell 1'].did, PLAIN['cell 1'].showed, PLAIN['turn 3'].did, 'In plain words', PLAIN['cell 1'].showed].join('|')
    && m.querySelector('.cm-col-h.what').textContent === 'What the step did, in the analyst\'s words' && !m.querySelector('.cm-showed'), drawn);
  w.CodeMapUI.close();

  const failed = results.filter(r => !r[1]);
  results.forEach(r => console.log((r[1] ? '  ok   ' : '  FAIL ') + r[0] + (r[1] ? '' : '  <- ' + String(r[2] == null ? '' : (typeof r[2] === 'string' ? r[2] : JSON.stringify(r[2]))).slice(0, 700))));
  console.log(`\n${results.length - failed.length} passed, ${failed.length} failed`);
  process.exit(failed.length ? 1 : 0);
})().catch(e => { console.error(e); process.exit(1); });
