// The report of a finished analysis changed by hand (web_app/static/js/edit.js; analyst/edit.py, 0390): Edit on a
// selection in the Answer tab opens the part of the report the selection begins in, as the text it was written as;
// Save keeps the report as the person left it, and the tab is drawn from what the server then keeps.
// The module driven on the mini DOM with a scripted server, beside the modules it works with as the page loads them -
// explain.js, simplify.js, the pane's chips (stream-pane.js), the brief's cut (architect.js) - and the page's own
// Markdown functions, taken from content-rendering.js, over the stand-in for the Markdown library. Then the page's
// hooks, read from the source. The engine is in test_edit.py; the real thing, in a real browser with the real
// library, is in tests/e2e/test_stack.py. An invented field trial.
// Run: node tests/analyst/test_edit.js
'use strict';
const fs = require('fs'), path = require('path');
const { makeDocument, makeSelection, Element } = require(path.join(__dirname, 'minidom.js'));
const web = path.join(__dirname, '..', '..', 'web_app');
const js = f => fs.readFileSync(path.join(web, 'static', 'js', f), 'utf8'), css = f => fs.readFileSync(path.join(web, 'static', 'css', f), 'utf8');
const results = []; const check = (n, c, d) => results.push([n, !!c, d]);
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
const doc = makeDocument(); global.document = doc;
global.NodeFilter = { SHOW_TEXT: 4 };
// a field as the browser has it, as far as the box asks: what it holds - its text until something is typed -, and its cursor
Object.defineProperty(Element.prototype, 'value', { get() { return this.typed != null ? this.typed : this.textContent; }, set(v) { this.typed = String(v); } });
Element.prototype.setSelectionRange = function (from, to) { this.selectionStart = from; this.selectionEnd = to; };
const { selection, pick, clear } = makeSelection(doc);

// ---- the scripted server: the next request is answered by `server` - a body, 'down', or a promise of one
const calls = []; let server = () => 'down';
const answerOf = async url => { const a = await server(url); if (a === 'down') throw new Error('offline'); return { ok: !a.error, status: a.error ? 400 : 200, json: async () => a }; };
global.window = { getSelection: () => selection, authService: { fetch: (url, opts) => { calls.push([url, opts ? JSON.parse(opts.body) : null]); return answerOf(url); } } };
const said = []; global.showSystemMessage = t => said.push(t);
const set = []; global.renderLatex = el => set.push(el);
const stored = []; global.localforage = { setItem: (k, v) => { stored.push([k, v.length]); return Promise.resolve(); } };
global.MutationObserver = class { observe() {} takeRecords() { return []; } };
global.responses = []; global.currentResponseIndex = -1; global.currentData = {}; global.queryRunning = false;

// ---- content-rendering.js's Markdown functions, the functions themselves, over the stand-in for marked the page's pictures use
const cr = js('content-rendering.js'), fn = name => cr.match(new RegExp('\\nfunction ' + name + '\\([^)]*\\) \\{[\\s\\S]*?\\n\\}\\n'))[0];
const lib = {}; new Function('window', fs.readFileSync(path.join(__dirname, '..', '..', 'tools', 'fixtures', 'marked_stub.js'), 'utf8'))(lib);
const made = new Function('marked', fn('protectLatexDelimiters') + fn('restoreLatexDelimiters') + fn('markdownToHtml') + fn('markdownBlocks')
  + '; return { protectLatexDelimiters, restoreLatexDelimiters, markdownToHtml, markdownBlocks };')(lib.marked);
Object.assign(global, made);

const host = doc.createElement('div'); doc.body.appendChild(host);
host.innerHTML = '<div id="streamOutput"></div><div id="contentOutput"><div id="content-answer" class="tab-content"></div><div id="content-code" class="tab-content"><div class="markdown-content"><pre><code>print(1)</code></pre></div></div></div>';
const $ = id => doc.getElementById(id);
require(path.join(web, 'static', 'js', 'stream-pane.js'));
require(path.join(web, 'static', 'js', 'architect.js'));
global.paneCiteHtml = window.paneCiteHtml; global.paneSourcesHtml = window.paneSourcesHtml;
require(path.join(web, 'static', 'js', 'explain.js'));
require(path.join(web, 'static', 'js', 'simplify.js'));
require(path.join(web, 'static', 'js', 'edit.js'));
const E = window.EditUI, W = E.WORDS;
E.initialize();
// the page's own drawing of the Answer tab (content-rendering.js updateTabContent), as far as this module asks it: the
// report's markup dressed, under the tab's anchor; the page's copy of it; the technical report in view
const draws = [];
global.updateTabContent = (type, md) => {
  const body = window.SimplifyUI.build.dressed(markdownToHtml(md), (currentData.reportHead && currentData.reportHead.sources) || []);
  draws.push([type, md]);
  $('content-answer').children.slice().forEach(c => c.remove());      // what the tab held is out of the page, as in a browser: the mini DOM leaves a replaced element its parent
  $('content-answer').innerHTML = '<h3 class="answer-tab-anchor"></h3><div class="markdown-content content-body">' + body + '</div>';
  currentData.technicalAnswer = '<div class="markdown-content content-body">' + body + '</div>';
  currentData.summaryViewMode = 'technical';
};
const tick = async () => { for (let i = 0; i < 10; i++) await new Promise(r => setImmediate(r)); };

// ---- a finished analysis: its report as the server keeps it, and the page's copy of the chain with the answer drawn from it
const TITLE = 'Regime B gives more grain than regime A';
const OPENING = 'On the same soil, regime B gives **+0.57 t/ha** more grain than regime A [cell 4]. The lead holds in five of the six seasons.';
const LIST = '1. Loam: regime B leads by +0.49 t/ha.\n2. Clay: regime B leads by +0.81 t/ha.';
const REST = 'Six seasons of plot yields, 96 plots in all [cell 2].';
const OWN = '# ' + TITLE + '\n\n' + OPENING + '\n\n## By soil type\n\n' + LIST + '\n\n' + REST;
const REPLAY = '\n\n> Replay reproduced the cited results in a fresh run (6 cells, 9 numbers).';
const PLAIN = '# ' + TITLE + '\n\nRegime B gives about half a tonne more grain per hectare.\n\nIt leads on loam and on clay.';
const view = (text, under, more) => Object.assign({ technical: { text, under }, plain: null, edited: null, title: TITLE, sources: [] }, more);
function chain(id, report) {                 // a chain of the thread on screen, its answer drawn from the report
  const entry = { chain_id: id, thread_id: 't1', reportHead: { title: report.title, sources: [], question: 'Does B raise yield?' }, simplifiedAnswer: null };
  responses.push(entry); currentResponseIndex = responses.length - 1;
  Object.keys(currentData).forEach(k => delete currentData[k]);
  Object.assign(currentData, { chain_id: id, thread_id: 't1', reportHead: entry.reportHead, simplifiedAnswer: null });
  updateTabContent('answer', report.technical.text + report.technical.under);
  entry.technicalAnswer = currentData.technicalAnswer;
  entry.contentOutput = $('contentOutput').innerHTML;
  return entry;
}
const body = () => $('content-answer').querySelector('.markdown-content');
const parts = () => body().elements.map(e => e.tagName + (e.className ? '.' + e.className.split(' ').join('.') : ''));
const form = () => $('content-answer').querySelector('.xp-edit'), field = () => form().querySelector('textarea');
const select = (words, root) => { const r = pick(root || body(), words); return r; };
const type = text => { field().value = text; doc.dispatch('input', field()); };
const submit = () => doc.dispatch('submit', form());
const sent = () => calls[calls.length - 1];

(async () => {
  // ------------------------------------------------------------ the box, the synthesis's too
  const B = E.box;
  check('the box a text is changed in, as markup: the text as it was written - whatever it holds, as text -, Save and Cancel under it; its kind as a class; at the right what the box says of the text',
    B.html({ kind: 'heading', text: 'B <leads> & "wins"', max: 140, save: true, hint: '[cell 4] stays a link' })
      === '<form class="xp-edit heading"><textarea rows="1" maxlength="140">B &lt;leads&gt; &amp; &quot;wins&quot;</textarea><div class="row"><button type="submit" class="ui-btn primary sm">Save</button>'
        + '<button type="button" class="ui-btn sm" data-act="unedit">Cancel</button><span class="hint">[cell 4] stays a link</span></div></form>'
    && B.html({ text: 'x', max: 9, save: true }) === '<form class="xp-edit"><textarea rows="1" maxlength="9">x</textarea><div class="row"><button type="submit" class="ui-btn primary sm">Save</button>'
        + '<button type="button" class="ui-btn sm" data-act="unedit">Cancel</button></div></form>', B.html({ kind: 'heading', text: 'B <leads> & "wins"', max: 140, save: true, hint: '[cell 4] stays a link' }));
  const off = B.html({ text: 'x', max: 9, off: true, save: true }), unsavable = B.html({ text: '', max: 9, save: false }), wide = B.html({ text: '| a |', max: 9, wide: true, save: true });
  check('... while it is being saved the field and both buttons are off; where the text cannot be saved, Save alone; a text whose lines are rows - a table, a block of code - is not broken',
    (off.match(/ disabled/g) || []).length === 3 && (unsavable.match(/ disabled/g) || []).length === 1 && unsavable.includes('<button type="submit" class="ui-btn primary sm" disabled>')
    && wide.includes('<textarea rows="1" maxlength="9" wrap="off">') && !off.includes('wrap='), [off, unsavable, wide]);
  const tall = { scrollHeight: 64, offsetHeight: 22, clientHeight: 20, style: {} }, flat = { scrollHeight: 0, style: { height: '7px' } };
  B.fit(tall); B.fit(flat);
  check('the box is as tall as its text: the text\'s height and the box\'s own lines above and below it; a box that is not laid out is left as it is', tall.style.height === '66px' && flat.style.height === '7px', [tall.style, flat.style]);
  const cursor = (text, quote) => { const f = doc.createElement('textarea'); host.appendChild(f); f.value = text; B.aim(f, quote); const at = [f.selectionStart, f.selectionEnd, doc.activeElement === f]; f.remove(); return at; };
  check('the cursor in the box: the words selected in the page are selected in it where its text has them once, so that typing replaces them; at the text\'s end where it has them twice, or not '
    + 'at all - a passage of markup has none of its marks -, or nothing was selected',
    same(cursor('The lead is widest on clay.', 'widest'), [12, 18, true]) && same(cursor('clay and clay', 'clay'), [13, 13, true]) && same(cursor('**+0.57** t/ha', '+0.57 t/ha'), [14, 14, true])
    && same(cursor('abc', ''), [3, 3, true]), [cursor('The lead is widest on clay.', 'widest'), cursor('clay and clay', 'clay')]);

  // ------------------------------------------------------------ a text as its blocks (content-rendering.js)
  const FORMULAS = 'The means \\(a_{**}\\) and \\(b_{**}\\) hold.';
  const blocks = markdownBlocks(OWN + '\n\n' + FORMULAS);
  check('content-rendering.js markdownBlocks: a text as its blocks - what the page shows as one part each -, their sources joined the text: each with its kind, a heading\'s level and words, '
    + 'its source and its markup; what stands between LaTeX delimiters is kept from the parser, as in the page\'s Markdown',
    blocks.map(b => b.raw).join('') === OWN + '\n\n' + FORMULAS && same(blocks.map(b => b.type), ['heading', 'space', 'paragraph', 'space', 'heading', 'space', 'list', 'space', 'paragraph', 'space', 'paragraph'])
    && same([blocks[0].depth, blocks[0].words, blocks[4].depth, blocks[4].words], [1, TITLE, 2, 'By soil type']) && blocks[6].raw === LIST + '\n' && blocks[6].html.startsWith('<ol><li>Loam')
    && blocks[2].html === '<p>On the same soil, regime B gives <strong>+0.57 t/ha</strong> more grain than regime A [cell 4]. The lead holds in five of the six seasons.</p>'
    && blocks[10].html === '<p>' + FORMULAS + '</p>' && blocks[10].raw === FORMULAS && blocks.map(b => b.html).join('') === markdownToHtml(OWN + '\n\n' + FORMULAS), blocks.map(b => [b.type, b.raw]));

  // ------------------------------------------------------------ where a selection can be changed
  const A = chain(5, view(OWN, REPLAY));
  check('the Answer tab as the page draws it: the report\'s parts top to bottom, the session\'s line under them', same(parts(), ['H1', 'P', 'H2', 'OL', 'P', 'BLOCKQUOTE']), parts());
  const at = E.part(select('holds in five'));
  check('part(): the part of the Answer tab a selection lies in - here the opening paragraph -, with the words selected and the chain it is of',
    at && at.chain === 5 && at.thread === 't1' && at.part === body().elements[1] && at.quote === 'holds in five', at && [at.chain, at.quote]);
  const across = E.part(select('The lead holds in five of the six seasons.By soil'));
  // a paragraph selected from its end to the line above: the selection begins at the title's last letter - or takes in the heading whole
  const fromTitle = E.part(select('AOn the same soil, regime B gives ')), headingToo = E.part(select('By soil typeLoam: regime B leads by +0.49 t/ha.')), mostlyHeading = E.part(select('seasons.By soil type'));
  check('... a selection that runs through several parts is the part\'s that holds most of it (0391), with the words it holds of that part: a paragraph selected from its end to the line '
    + 'above - which begins at the last letter of the title over it, or takes the heading whole - is the paragraph\'s, and Edit opens it. Until then it was the part\'s it began in: the '
    + 'heading. A selection that is mostly a heading\'s is the heading\'s',
    fromTitle && fromTitle.part === body().elements[1] && fromTitle.quote === 'On the same soil, regime B gives' && headingToo && headingToo.part === body().elements[3]
    && headingToo.quote === 'Loam: regime B leads by +0.49 t/ha.' && mostlyHeading && mostlyHeading.part === body().elements[2] && mostlyHeading.quote === 'By soil type',
    [fromTitle && [fromTitle.part.tagName, fromTitle.quote], headingToo && [headingToo.part.tagName, headingToo.quote], mostlyHeading && [mostlyHeading.part.tagName, mostlyHeading.quote]]);
  const inCode = E.part(select('print', $('content-code')));
  body().elements[1].insertAdjacentHTML('beforeend', '<div class="xp-note">a note: what was asked</div>');
  const inNote = E.part(select('what was asked')), beside = E.part(select('holds in five'));
  body().querySelector('.xp-note').remove();
  queryRunning = true; const whileRunning = E.part(select('holds in five')); queryRunning = false;
  A.status = 'framing'; const unfinished = E.part(select('holds in five')); delete A.status;
  body().insertAdjacentHTML('beforeend', '<section class="answer-sources"><h2>Sources</h2><ol><li>a page the report cites</li></ol></section>');
  const inSources = E.part(select('a page the report'));
  body().querySelector('.answer-sources').remove();
  check('... a selection that runs on a word into the next part is its first part\'s; none in another tab, in a note drawn into the text, in the list of sources under the report, while an '
    + 'analysis runs, or of a chain that is no finished analysis - and a note in a part leaves the part\'s own words',
    across && across.part === body().elements[1] && across.quote === 'The lead holds in five of the six seasons.' && inCode === null && inNote === null && inSources === null && beside && beside.quote === 'holds in five' && whileRunning === null && unfinished === null,
    [!!across, inCode, inNote, inSources, whileRunning, unfinished]);
  const provisional = E.part(select('Replay reproduced'));
  check('... before the chain\'s report was read, a line the session put under the report is offered too: the page cannot yet tell it from the report\'s own', !!provisional && provisional.part.tagName === 'BLOCKQUOTE', provisional);

  // ------------------------------------------------------------ Edit: the report read, the box opened
  server = () => ({ report: view(OWN, REPLAY) });
  E.start(E.part(select('holds in five')));
  const early = [calls.length, !!form()];
  await tick();
  check('Edit on a selection, the first on a chain: the chain\'s report is read from the server, then the box stands where the part stood - the part aside, not gone -, holding the part\'s '
    + 'text as it was written: plain, with its marks. The words selected are selected in it, the cursor there; the box says that a citation stays a link',
    same(early, [1, false]) && same(sent(), ['/report/t1/5', null]) && same(parts(), ['H1', 'P.xp-held', 'FORM.xp-edit', 'H2', 'OL', 'P', 'BLOCKQUOTE'])
    && field().value === OPENING && same([field().selectionStart, field().selectionEnd], [OPENING.indexOf('holds in five'), OPENING.indexOf('holds in five') + 13]) && doc.activeElement === field()
    && form().querySelector('.hint').textContent === '[cell 4] stays a link' && field().getAttribute('maxlength') === '20000' && !form().querySelector('[disabled]'), [parts(), field().value, sent()]);
  const second = E.part(select('Six seasons'));
  check('... one text at a time: while a box is open, no other part is offered', second === null, second);
  doc.dispatch('click', field());
  const clickedIn = !!form();
  updateTabContent('answer', OWN + REPLAY);
  const drawnAgain = [!!form(), !!E.part(select('Six seasons')), E.holds()];
  check('a click in the box is no Cancel. A tab drawn again takes the box with it: nothing is being changed then, and a part is offered again', clickedIn && same(drawnAgain, [false, true, false]), [clickedIn, drawnAgain]);
  body().elements[1].after(Object.assign(doc.createElement('div'), { className: 'xp-note', textContent: 'a note under the opening' }));
  const underNote = E.part(select('Six seasons')), stoodUnder = !!underNote && underNote.part.tagName === 'P' && underNote.part.textContent.startsWith('Six seasons');
  body().querySelector('.xp-note').remove();
  const words = body().elements[4].children[0].data;
  body().elements[4].children[0].data = 'Other words stand here.';
  const otherWords = E.part(select('Other words'));
  body().elements[4].children[0].data = words;
  body().innerHTML = markdownToHtml(OWN + REPLAY);                            // as a page before the chips drew it: a citation as text
  const asText = [body().elements[1].textContent.includes('[cell 4]'), !!E.part(select('holds in five')), E.part(select('Replay reproduced'))];
  updateTabContent('answer', OWN + REPLAY);
  check('a part is traced by its place among the tab\'s own parts - a note that stands between two parts is none - and by what it reads as: where the tab holds other words than the report '
    + 'read, the part is not offered. It is told by its letters and digits: an answer an earlier page drew - a citation as text, where a chip stands now - is traced all the same',
    stoodUnder && otherWords === null && same(asText, [true, true, null]), [stoodUnder, otherWords, asText]);
  E.start(E.part(select('holds in five')));
  type(OPENING + ' More.');
  doc.dispatch('keydown', field(), { key: 'Escape' });
  check('Escape leaves the text as it was: the box is gone, the part stands again, and nothing was sent', same(parts(), ['H1', 'P', 'H2', 'OL', 'P', 'BLOCKQUOTE']) && calls.length === 1, parts());
  E.start(E.part(select('By soil type')));
  const heading = [same(parts(), ['H1', 'P', 'H2.xp-held', 'FORM.xp-edit.heading', 'OL', 'P', 'BLOCKQUOTE']), field().value, [field().selectionStart, field().selectionEnd], calls.length, !!form().querySelector('.hint')];
  doc.dispatch('click', form().querySelector('[data-act="unedit"]'));
  check('Edit again on the chain reads nothing: the report is in hand. A heading\'s box holds its words, without its marks; Cancel leaves it as it was',
    same(heading, [true, 'By soil type', [0, 12], 1, false]) && same(parts(), ['H1', 'P', 'H2', 'OL', 'P', 'BLOCKQUOTE']), heading);
  E.start(E.part(select('Clay: regime B')));
  const list = [parts()[3] + '|' + parts()[4], field().value];
  doc.dispatch('keydown', field(), { key: 'Escape' });
  check('a list is one part: its box holds every item, as written', same(list, ['OL.xp-held|FORM.xp-edit', LIST]), list);
  const line = E.part(select('Replay reproduced')), beside5 = E.part(select('.Replay reproduced the cited results'));
  E.start(provisional);
  check('a line the session put under the report is none of the report\'s own text: once the report was read it is not offered, and Edit on it - offered before - opens nothing and says so. '
    + 'What a selection holds of it counts for nothing (0391): one that runs from the report\'s last paragraph far into the line is the paragraph\'s',
    line === null && !form() && same(said.splice(0), [W.fixed]) && beside5 && beside5.part === body().elements[4] && beside5.quote === '.', [line, said, beside5 && [beside5.part.tagName, beside5.quote]]);
  // typing: the box grows
  E.start(E.part(select('holds in five')));
  Object.assign(field(), { scrollHeight: 90, offsetHeight: 24, clientHeight: 20 });
  type(OPENING + '\nA second line.');
  check('what is typed makes the box grow with its text', field().style.height === '94px', field().style.height);

  // ------------------------------------------------------------ Save
  type(OPENING);
  submit();
  check('Save with nothing changed sends nothing: the box is shut', !form() && calls.length === 1, calls.length);
  E.start(E.part(select('holds in five')));
  const BY_HAND = OPENING.replace('The lead holds in five of the six seasons.', 'That is about 12 % more.');
  const KEPT = view(OWN.replace(OPENING, BY_HAND), '\n\n> CHECK: 1 number(s) in this report were not printed by any cell (12). Treat them as unverified.' + REPLAY, { edited: 1796036700, title: TITLE });
  let land = null; server = () => new Promise(done => { land = done; });
  type(BY_HAND + '  \n');
  submit();
  const sending = [same(sent(), ['/report/edit', { thread_id: 't1', chain_id: 5, version: 'technical', text: OWN.replace(OPENING, BY_HAND), as_of: null }]),
    form().querySelectorAll('textarea, button').map(e => e.disabled), E.holds(), said.splice(0)];
  submit(); doc.dispatch('keydown', field(), { key: 'Escape' });
  const twice = [calls.length, !!form()];
  land({ report: KEPT }); await tick();
  check('Save: the version whole goes to the server - its other parts as they are, the part as the box leaves it, without the space typed after it -, with the stamp of the report read. '
    + 'Meanwhile the box is off, nothing is sent twice, Escape leaves it, and an analysis may not start: the reason is said',
    same(sending, [true, [true, true, true], true, [W.wait]]) && same(twice, [2, true]), [sent(), sending, twice]);
  check('... what the server keeps is the report from then on: the tab is drawn from it - the changed part, and under the report what the guards now say -, the box is gone, and a line '
    + 'over the report\'s text, no part of it, says when it was edited',
    same(draws[draws.length - 1], ['answer', KEPT.technical.text + KEPT.technical.under]) && !form() && same(parts(), ['H1', 'P', 'H2', 'OL', 'P', 'BLOCKQUOTE', 'BLOCKQUOTE'])
    && body().elements[1].textContent.includes('That is about 12 % more.') && body().elements[5].textContent.startsWith('CHECK: 1 number(s)')
    && $('content-answer').elements.map(e => e.className).join('|') === 'answer-tab-anchor|answer-edited|markdown-content content-body'
    && $('content-answer').querySelector('.answer-edited').textContent === 'Edited ' + new Date(1796036700 * 1000).toLocaleDateString(undefined, { day: 'numeric', month: 'short', year: 'numeric' })
    && E.holds() === false, [parts(), $('content-answer').elements.map(e => e.className)]);
  const copy = doc.createElement('div'); copy.innerHTML = A.contentOutput;
  check('... and the page\'s copy of the chain holds it: the head\'s title and sources and when the report was edited - what the head held besides stays -, the technical report as drawn, '
    + 'the answer in the chain\'s kept markup - none of what is drawn into the tab -, and the copies are stored',
    same(A.reportHead, { title: TITLE, sources: [], question: 'Does B raise yield?', edited: 1796036700 }) && currentData.reportHead === A.reportHead && A.technicalAnswer === currentData.technicalAnswer
    && A.technicalAnswer.includes('That is about 12 % more.') && copy.querySelector('#content-answer .markdown-content').innerHTML === body().innerHTML
    && !copy.querySelector('.answer-edited, .xp-edit, .xp-held') && A.simplifiedAnswer === null && stored.length === 1 && stored[0][0] === 'responses', [A.reportHead, stored]);
  // the next change is made on the report as kept
  E.start(E.part(select('By soil type')));
  type('  By soil\n type, in short ');
  server = () => ({ report: view(KEPT.technical.text.replace('## By soil type', '## By soil type, in short'), KEPT.technical.under, { edited: 1796036800 }) });
  doc.dispatch('keydown', field(), { key: 'Enter' });
  const headed = sent();
  await tick();
  check('a heading saved - Enter saves it: it is one line -: its words go under its marks again, on one line; the report sent is the one kept, with its stamp, and nothing was read again',
    same(headed, ['/report/edit', { thread_id: 't1', chain_id: 5, version: 'technical', text: KEPT.technical.text.replace('## By soil type', '## By soil type, in short'), as_of: 1796036700 }])
    && calls.length === 3 && body().elements[2].textContent === 'By soil type, in short' && A.reportHead.edited === 1796036800, headed);
  E.start(E.part(select('By soil type, in short')));
  const NOHEAD = KEPT.technical.text.replace('## By soil type\n', '');
  server = () => ({ report: view(NOHEAD, KEPT.technical.under, { edited: 1796036900 }) });
  type('   '); submit();
  const unheaded = sent();
  await tick();
  check('a box emptied takes its part out of the report: the version goes without it - a heading with its marks; the blank lines around it stay as they stand',
    same(unheaded, ['/report/edit', { thread_id: 't1', chain_id: 5, version: 'technical', text: NOHEAD, as_of: 1796036800 }]) && same(parts(), ['H1', 'P', 'OL', 'P', 'BLOCKQUOTE', 'BLOCKQUOTE'])
    && !NOHEAD.includes('##') && NOHEAD.includes('That is about 12 % more.\n\n\n1. Loam'), unheaded);
  E.start(E.part(select('Six seasons')));
  doc.dispatch('keydown', field(), { key: 'Enter' });
  const enterInText = [!!form(), calls.length];
  type('  ');
  server = () => ({ error: 'The report has changed since this page read it. Cancel, then select the text and press Edit again.' });
  submit(); await tick();
  const emptied = sent()[1].text, refused = [!!form(), form().querySelectorAll('textarea, button').map(e => e.disabled), said.splice(0), E.holds()];
  check('in any other text Enter is a line\'s end. A paragraph emptied goes the same way. Where the server keeps nothing - here the report was changed '
    + 'elsewhere - its reason is said, and the box stays as typed, on again',
    same(enterInText, [true, 4]) && emptied === NOHEAD.replace('\n\n' + REST, '\n\n')
    && same(refused, [true, [false, false, false], ['The report has changed since this page read it. Cancel, then select the text and press Edit again.'], false]), [emptied, refused]);
  server = () => 'down';
  type('Six seasons, by hand.'); submit(); await tick();
  const down = [!!form(), said.splice(0)];
  doc.dispatch('click', form().querySelector('[data-act="unedit"]'));
  check('... where the server cannot be reached, that is said, and the box stays', same(down, [true, [W.none + ': ' + W.unreachable + '.']]), down);
  // the report is read again after a refusal - and it has moved on: the tab is drawn from it, and nothing opens
  const MOVED = view(OWN.replace(OPENING, 'Changed elsewhere, in another window.'), REPLAY, { edited: 1796040000 });
  server = () => ({ report: MOVED });
  const n = calls.length;
  E.start(E.part(select('Six seasons')));
  await tick();
  check('after a refusal the report is read again at the next Edit. One changed elsewhere since the page\'s copy was taken is shown as it stands - the tab drawn from it, the copy brought up to '
    + 'date - and that is said; nothing is opened',
    calls.length === n + 1 && same(sent(), ['/report/t1/5', null]) && !form() && same(said.splice(0), [W.moved]) && body().elements[1].textContent === 'Changed elsewhere, in another window.'
    && A.reportHead.edited === 1796040000 && A.technicalAnswer.includes('Changed elsewhere'), [calls.length - n, said, parts()]);
  // no report on the record; the server away
  const C = chain(6, view(OWN, REPLAY));
  server = () => ({ report: null }); E.start(E.part(select('holds in five'))); await tick();
  const gone = [!!form(), said.splice(0)];
  server = () => 'down'; E.start(E.part(select('holds in five'))); await tick();
  check('a chain whose report the record does not hold has nothing to change: that is said; where the server cannot be reached, that is', same(gone, [false, [W.fixed]]) && !form()
    && same(said.splice(0), [W.unread + ': ' + W.unreachable + '.']), gone);

  // ------------------------------------------------------------ the plain version
  const P = chain(7, view(OWN, REPLAY, { plain: { text: PLAIN, under: '' } }));
  P.simplifiedAnswer = currentData.simplifiedAnswer = PLAIN;
  window.SimplifyUI.show('simplified');
  server = () => ({ report: view(OWN, REPLAY, { plain: { text: PLAIN, under: '' } }) });
  E.start(E.part(select('leads on loam')));
  await tick();
  const plainBox = [same(parts(), ['H1', 'P', 'P.xp-held', 'FORM.xp-edit']), field().value];
  const PLAIN2 = PLAIN.replace('It leads on loam and on clay.', 'It leads on loam and on clay, by 95 bags here.');
  server = () => ({ report: view(OWN, REPLAY, { plain: { text: PLAIN2, under: '\n\n> CHECK: 1 number(s) in the plain-language version do not appear in the technical report (95).' }, edited: 1796050000 }) });
  type('It leads on loam and on clay, by 95 bags here.'); submit();
  const plainSent = sent();
  await tick();
  check('with the plain version in view, Edit opens a part of that: the version sent is the plain one, whole. What the server keeps is taken - both versions - and the plain version is in view '
    + 'again, its guard\'s line under it',
    same(plainBox, [true, 'It leads on loam and on clay.']) && same(plainSent, ['/report/edit', { thread_id: 't1', chain_id: 7, version: 'plain', text: PLAIN2, as_of: null }])
    && currentData.summaryViewMode === 'simplified' && same(parts(), ['H1', 'P', 'P', 'BLOCKQUOTE']) && body().elements[2].textContent === 'It leads on loam and on clay, by 95 bags here.'
    && P.simplifiedAnswer === PLAIN2 + '\n\n> CHECK: 1 number(s) in the plain-language version do not appear in the technical report (95).' && currentData.simplifiedAnswer === P.simplifiedAnswer
    && P.reportHead.edited === 1796050000 && $('content-answer').querySelector('.answer-edited') !== null, [plainBox, plainSent, parts()]);

  // ------------------------------------------------------------ a chain shown again; a save that lands on a chain no longer in view
  const S1 = chain(8, view(OWN, REPLAY));
  const PAGES = [{ n: 1, title: 'Designing plot trials', url: 'https://trials.example.org/design', host: 'trials.example.org' }];
  S1.report = view(OWN.replace(OPENING, 'Changed before this copy was shown [1].'), REPLAY, { edited: 1796060000, title: 'Regime B leads', sources: PAGES });
  const before = calls.length;
  E.restore(S1);
  check('a chain shown again with its report beside it - changed since the chain\'s copy of the page was saved (the server sends it then): the tab is drawn from the report - with the '
    + 'pages it now cites under it -, the copy holds it from then on, the tab says when it was edited - and nothing is asked of the server',
    calls.length === before && !('report' in S1) && body().elements[1].textContent.startsWith('Changed before this copy was shown') && S1.reportHead.title === 'Regime B leads' && S1.reportHead.edited === 1796060000
    && same(S1.reportHead.sources, PAGES) && body().querySelector('.answer-sources a').getAttribute('href') === PAGES[0].url && S1.technicalAnswer.includes('class="answer-sources"')
    && S1.technicalAnswer.includes('Changed before this copy was shown') && $('content-answer').querySelector('.answer-edited') !== null, [parts(), S1.reportHead]);
  E.start(E.part(select('Changed before')));
  const inHand = [calls.length, field() ? field().value : null];
  E.restore(S1);
  check('... its report is in hand for Edit, with no reading; shown again while a box is open, the chain has none', same(inHand, [before, 'Changed before this copy was shown [1].']) && E.part(select('Changed before')) !== null, inHand);
  const S2 = chain(9, view(OWN, REPLAY));
  E.restore(S2);
  const plainChain = !$('content-answer').querySelector('.answer-edited');
  currentData.reportHead = S1.reportHead; body().before(Object.assign(doc.createElement('div'), { className: 'answer-edited' })); currentData.reportHead = S2.reportHead; E.restore(S2);
  check('a chain whose report was never changed by hand says nothing over its text - and a line left there by another chain goes', plainChain && !$('content-answer').querySelector('.answer-edited'), null);
  server = () => ({ report: view(OWN, REPLAY) });
  E.start(E.part(select('holds in five'))); await tick();
  server = () => new Promise(done => { land = done; });
  type('Saved while another chain is looked at.'); submit();
  const elsewhere = chain(10, view('# Another chain\n\nIts own text.', ''));
  const drawsBefore = draws.length;
  land({ report: view(OWN.replace(OPENING, 'Saved while another chain is looked at.'), REPLAY, { edited: 1796070000 }) }); await tick();
  const held = doc.createElement('div'); held.innerHTML = S2.contentOutput;
  check('a save that lands while another chain is on screen: the changed chain\'s copy holds the report - its head, its answer in the kept markup - and nothing is drawn over the chain in view',
    draws.length === drawsBefore && body().elements[1].textContent === 'Its own text.' && !$('content-answer').querySelector('.answer-edited') && S2.reportHead.edited === 1796070000
    && S2.technicalAnswer.includes('Saved while another chain') && held.querySelector('#content-answer .markdown-content').elements[1].textContent === 'Saved while another chain is looked at.'
    && elsewhere.reportHead.edited === undefined, [draws.length - drawsBefore, S2.reportHead]);

  // ------------------------------------------------------------ the page's hooks, from the source
  const html = fs.readFileSync(path.join(web, 'templates', 'index.html'), 'utf8'), core = js('core.js'), qp = js('query-processing.js'), wm = js('workflow-management.js'), sel = js('selection.js'),
    ex = js('explain.js'), pdf = js('pdf-export.js'), syn = js('synthesis.js'), src = js('edit.js'), tabs = css('tabs.css'), dialogs = css('dialogs.css'), shell = css('shell.css');
  check('the page loads the module beside the modules it works with and starts it with the others; an analysis does not start while a change is being saved; a chain shown again is dressed '
    + 'with its report after its tabs are drawn and what was asked about it is marked',
    html.indexOf("js/edit.js') }}") > html.indexOf("js/explain.js') }}") && html.indexOf("js/edit.js') }}") < html.indexOf("js/synthesis.js') }}") && core.includes('window.EditUI.initialize();')
    && qp.includes('if (window.EditUI && window.EditUI.holds()) return;') && qp.indexOf('window.EditUI.holds()') < qp.indexOf('window.SelectionUI.send(query)')
    && wm.includes('if (window.EditUI) window.EditUI.restore(response);') && wm.indexOf('window.EditUI.restore(response)') > wm.indexOf('window.ExplainUI.restore(response)'), null);
  check('the page\'s own drawing of the Answer tab, which the tab is drawn again with: the report\'s Markdown as markup, its chips, the brief\'s part cut, the sources under it - what '
    + 'simplify.js build.dressed does to a report drawn afresh -, kept as the technical report, the technical report in view',
    cr.includes("let finalContent = markdownToHtml(data);") && cr.includes("finalContent = paneCiteHtml(finalContent, sources);") && cr.includes("const cut = window.ArchitectUI.cutAnswer(finalContent);")
    && cr.includes("finalContent += paneSourcesHtml(sources);") && cr.includes("currentData.technicalAnswer = '<div class=\"markdown-content content-body\">' + finalContent + '</div>';")
    && cr.includes("currentData.summaryViewMode = 'technical';") && js('simplify.js').includes('plain(text, sources) { return build.dressed(markdownToHtml(text), sources); }'), null);
  check('the bar offers Edit in the content pane where this module says a part can be changed, and Edit there is this module\'s; the export takes its copy of the Answer with a part that '
    + 'stood aside for its box in its place, and says in its head when the report was edited',
    sel.includes("part: range => (report ? report.part(range) : null), edit: at => report.start(at) }]") && sel.includes('report = window.EditUI || null')
    && ex.includes("root.querySelectorAll('.xp-held').forEach(e => e.classList.remove('xp-held'));") && pdf.includes("if (head.edited) prepared.push('edited ' + dayOf(new Date(head.edited * 1000)));"), null);
  check('one box for every text changed by hand: the synthesis draws its box, sizes it and sets its cursor with this module\'s, and has none of its own',
    syn.includes('const boxes = () => window.EditUI.box;') && syn.includes('return boxes().html({ kind: e.part, text: e.text, max: TEXT[e.part], off: e.saving, save: savable(e), hint: cited ? WORDS.edit.cited(cited[1]) : \'\' });')
    && syn.includes("boxes().aim(modal.querySelector('.xp-edit textarea'), at.quote);") && (syn.match(/boxes\(\)\.fit\(/g) || []).length === 2 && !/function fit\(|setSelectionRange\(once|<form class="xp-edit/.test(syn)
    && (src.match(/<form class="xp-edit/g) || []).length === 1, null);
  const rule = (sheet, selector) => { const at = sheet.indexOf('\n' + selector + ' {'); return at < 0 ? '' : sheet.slice(at + selector.length + 3, sheet.indexOf('}', at)); };
  const BOTH = ':is(#contentOutput, #synthesisModal)';
  check('the styles: the box looks the same in the Answer tab and in the synthesis\'s document - one set of rules for both, none the dialog\'s alone -: a field in the text\'s own letters '
    + 'with the model\'s colour around it, Save and Cancel under it, the hint at the right; rows unbroken where the text is a table or code; the part being changed stands aside; the line that '
    + 'says when the report was edited is small and quiet',
    /border: 1px solid var\(--c-model\);[^}]*font: inherit; resize: none; overflow: hidden;/.test(rule(tabs, BOTH + ' .xp-edit textarea')) && /display: flex;/.test(rule(tabs, BOTH + ' .xp-edit .row'))
    && /margin-left: auto;/.test(rule(tabs, BOTH + ' .xp-edit .hint')) && /overflow-x: auto; white-space: pre;/.test(rule(tabs, BOTH + ' .xp-edit textarea[wrap="off"]'))
    && /display: none !important;/.test(rule(tabs, '#content-answer .xp-held')) && !/#synthesisModal \.xp-edit (textarea|\.row|\.hint) \{/.test(dialogs) && !/#synthesisModal \.xp-edit \{/.test(dialogs)
    && /font-size: var\(--fs-meta\); color: var\(--text-tertiary\);/.test(rule(shell, '#content-answer .answer-edited')), [rule(tabs, BOTH + ' .xp-edit textarea'), rule(shell, '#content-answer .answer-edited')]);

  const failed = results.filter(r => !r[1]);
  results.forEach(([n, ok, d]) => console.log((ok ? '  ok   ' : '  FAIL ') + n + (ok || d == null ? '' : '  <- ' + JSON.stringify(d))));
  console.log('\n' + (results.length - failed.length) + ' passed, ' + failed.length + ' failed');
  process.exit(failed.length ? 1 : 0);
})().catch(e => { console.error(e); process.exit(1); });
