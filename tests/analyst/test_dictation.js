// Dictation (web_app/static/js/dictation.js; 0370): the query box's microphone. What the person says is recorded by
// the browser, written down by the server (POST /dictate) and put into the box after anything typed there; nothing is
// sent. A click starts a take and a click ends it; so does the longest take the server allows; Esc throws it away.
// The module driven on the mini DOM: the browser's microphone, recorder and sound, the clock and the server are
// scripted here. Then the page's hooks, read from the source. The real thing - a real browser recording from a
// stand-in microphone, on the real page - is in tests/e2e/test_stack.py.
// Run: node tests/analyst/test_dictation.js
'use strict';
const fs = require('fs'), path = require('path');
const { makeDocument } = require(path.join(__dirname, 'minidom.js'));
const web = path.join(__dirname, '..', '..', 'web_app');
const js = f => fs.readFileSync(path.join(web, 'static', 'js', f), 'utf8');
const results = []; const check = (n, c, d) => results.push([n, !!c, d]);
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
const tick = async () => { for (let i = 0; i < 8; i++) await new Promise(r => setImmediate(r)); };

// ---- the page: the query box as the template has it, without its icons
const doc = makeDocument(); global.document = doc;
const host = doc.createElement('div'); doc.body.appendChild(host);
host.innerHTML = '<div class="textarea-container"><div id="queryQuote"></div><textarea id="queryInput"></textarea><div class="icon-row"></div><button id="submitQuery"></button></div>';
const $ = id => doc.getElementById(id);
const input = $('queryInput'), box = doc.querySelector('.textarea-container');
const fired = [], caret = [];
input.value = ''; input.dispatchEvent = e => fired.push(e.type); input.setSelectionRange = (a, b) => caret.push([a, b]);
const toasts = []; global.showSystemMessage = t => toasts.push(t);

// ---- the server: GET /dictate says whether the microphone is shown; POST /dictate answers a take
const calls = []; let available = { available: true, seconds: 180 }, answer = [200, { text: 'Does regime B still lead on clay?' }];
global.window = { authService: { fetch: async (url, opts) => {
  calls.push([url, opts || null]);
  if (!opts) { if (available === 'down') throw new Error('offline'); return { ok: available !== 'refused', json: async () => available }; }
  const a = await (typeof answer === 'function' ? answer() : answer);
  if (a === 'down') throw new Error('offline');
  return { ok: a[0] < 400, status: a[0], json: async () => { if (a[1] === 'not json') throw new Error('not json'); return a[1]; } };
} } };
const posts = () => calls.filter(c => c[1]);

// ---- the browser: the microphone, the recorder, the sound, the clock
const mic = { asked: [], next: null, tracks: [] };          // next: an error's name to refuse with
const media = { getUserMedia: wants => { mic.asked.push(wants);
  if (mic.next) { const e = new Error(mic.next); e.name = mic.next; mic.next = null; return Promise.reject(e); }
  const track = { stopped: false, stop() { this.stopped = true; } }; mic.tracks.push(track);
  return Promise.resolve({ getTracks: () => [track] }); } };
Object.defineProperty(globalThis, 'navigator', { value: {}, configurable: true, writable: true });
const recorders = []; let supported = ['audio/webm;codecs=opus', 'audio/webm', 'audio/mp4'], pieces = ['one ', 'two'];
class Recorder {
  constructor(stream, opts) { if (Recorder.broken) { Recorder.broken = false; throw new Error('NotSupportedError'); } this.stream = stream; this.opts = opts; this.mimeType = opts.mimeType || 'audio/unnamed'; this.state = 'inactive'; this.stops = 0; recorders.push(this); }
  static isTypeSupported(t) { return supported.includes(t); }
  start() { this.state = 'recording'; }
  // the last pieces come, then the stop is told - after the click that asked for it has returned, as in a browser
  stop() { if (this.state !== 'recording') throw new Error('InvalidStateError'); this.state = 'inactive'; this.stops++;
    setImmediate(() => { pieces.forEach(p => this.ondataavailable({ data: new Blob([p]) })); this.ondataavailable({ data: new Blob([]) }); this.onstop(); }); }
}
const sounds = []; let loud = 128;                           // the wave's value: 128 is silence
class Sound { constructor() { this.closed = false; sounds.push(this); }
  createAnalyser() { return { fftSize: 0, getByteTimeDomainData: wave => wave.fill(loud) }; }
  createMediaStreamSource(stream) { this.source = stream; return { connect: to => { this.to = to; } }; }
  close() { this.closed = true; } }
window.AudioContext = Sound;
const timers = []; let cleared = [];
global.setInterval = (fn, ms) => { timers.push({ fn, ms }); return timers.length; };
global.clearInterval = id => cleared.push(id);
const beat = () => timers[timers.length - 1].fn();          // one reading of the level and the time
let now = 1_000_000; const realNow = Date.now; Date.now = () => now;
const pass = seconds => { now += seconds * 1000; };

const text = fs.readFileSync(path.join(web, 'static', 'js', 'dictation.js'), 'utf8');
const load = () => { delete require.cache[require.resolve(path.join(web, 'static', 'js', 'dictation.js'))]; require(path.join(web, 'static', 'js', 'dictation.js')); return window.DictationUI; };
const button = () => $('dictateButton'), live = () => doc.querySelector('.dictate-live'), says = () => doc.querySelector('.dictate-says span').textContent;
const press = () => button().dispatch('click');
const state = () => (box.classList.contains('dictate-recording') ? 'recording' : box.classList.contains('dictate-writing') ? 'writing' : 'idle');
const esc = () => doc.dispatch('keydown', input, { key: 'Escape' });
const bars = () => live().querySelectorAll('.bars b').map(b => b.style.height || '');

(async () => {
  // ---- where the microphone is not shown
  let D = load();
  global.MediaRecorder = Recorder;
  D.initialize(); await tick();
  const noBrowser = [calls.length, !!button()];
  navigator.mediaDevices = media; delete global.MediaRecorder;
  D.initialize(); await tick();
  const noRecorder = [calls.length, !!button()];
  global.MediaRecorder = Recorder;
  available = { available: false, seconds: 180 }; D.initialize(); await tick();
  const off = [calls.length, !!button()];
  available = 'down'; D.initialize(); await tick();
  available = 'refused'; D.initialize(); await tick();
  check('no microphone is shown where the browser cannot record - it has no microphone to give on an address that is not secure, or no recorder - and the server is not asked; nor where '
    + 'the server says dictation cannot run, does not answer, or refuses to say', same([noBrowser, noRecorder, off, calls.length, !!button(), toasts], [[0, false], [0, false], [1, false], 3, false, []]),
    [noBrowser, noRecorder, off, calls.length, !!button(), toasts]);

  // ---- shown
  available = { available: true, seconds: 180 }; calls.length = 0;
  D.initialize(); await tick();
  const kids = box.elements.map(e => e.id || e.className);
  check('where both can, the page asks the server once and the query box gets its microphone: the button before the send button, with the level and the time before it, and the line the '
    + 'empty box shows during a take right before the box. At rest: a microphone that says Dictate, no line, nothing held',
    same(calls, [['/dictate', null]]) && same(kids, ['queryQuote', 'dictate-says', 'queryInput', 'icon-row', 'dictate-live', 'dictateButton', 'submitQuery'])
    && button().title === 'Dictate' && button().getAttribute('aria-label') === 'Dictate' && button().getAttribute('type') === 'button' && !button().disabled && !!button().querySelector('svg')
    && state() === 'idle' && says() === '' && D.holds() === false && live().querySelectorAll('.bars b').length === 7 && live().querySelector('.t').textContent === '0:00', [calls, kids, button().title]);

  // ---- a take: recording
  press(); press(); await tick();
  const rec = recorders[0];
  check('a click asks the browser for the microphone - once, however often it is clicked while the browser asks - and the take starts: recorded in the first format the browser has, at a '
    + 'bit rate for speech; the button is the square that stops, the empty box says it is listening, and a typed send is held',
    same(mic.asked, [{ audio: true }]) && recorders.length === 1 && same(rec.opts, { audioBitsPerSecond: 32000, mimeType: 'audio/webm;codecs=opus' }) && rec.state === 'recording'
    && state() === 'recording' && button().title === 'Stop, and write down what you said' && button().getAttribute('aria-label') === button().title && !button().disabled
    && says() === 'Listening… press the square when you are done' && D.holds() === true && timers.length === 1 && timers[0].ms === 100 && sounds.length === 1 && sounds[0].source === rec.stream,
    [mic.asked, rec.opts, state(), says(), timers.length]);
  pass(14.4); loud = 160; beat(); pass(0.1); loud = 128; beat(); pass(0.1); loud = 192; beat(); pass(0.1); loud = 255; beat();
  check('while it records, the time beside the button counts and the level moves with the voice: a bar for each of the last moments, the newest on the right - silence is the lowest '
    + 'bar, a loud moment the tallest',
    live().querySelector('.t').textContent === '0:14' && same(bars(), ['3px', '3px', '3px', '10px', '3px', '16px', '16px']), [live().querySelector('.t').textContent, bars()]);
  for (let i = 0; i < 9; i++) { pass(0.1); loud = 128 + 16 * (i % 3); beat(); }
  check('... and only the last seven moments are kept', same(bars(), ['10px', '3px', '6px', '10px', '3px', '6px', '10px']), bars());

  // ---- a take: written down
  let release; answer = () => new Promise(r => { release = r; });
  press();
  const atOnce = [state(), button().disabled, button().title, says(), rec.stops, mic.tracks[0].stopped, sounds[0].closed, same(cleared, [1]), D.holds(), posts().length];
  press(); await tick();
  const sent = posts()[0], blob = sent[1].body;
  check('a second click ends the take: the recorder is stopped and the microphone let go at once, the button turns and can not be pressed, the empty box says the words are being written '
    + 'down, and the send is still held. When the last piece has come the recording goes to the server whole, as the request\'s body, with the format it was recorded in',
    same(atOnce, ['writing', true, 'Writing down what you said…', 'Writing down what you said…', 1, true, true, true, true, 0]) && rec.stops === 1 && posts().length === 1
    && sent[0] === '/dictate' && sent[1].method === 'POST' && same(sent[1].headers, { 'Content-Type': 'audio/webm;codecs=opus' }) && blob instanceof Blob && blob.size === 7
    && blob.type === 'audio/webm;codecs=opus' && (await blob.text()) === 'one two' && state() === 'writing', [atOnce, sent[0], sent[1].headers, blob.size, blob.type]);
  release([200, { text: '  Does regime B still lead on clay?\n' }]); await tick();
  check('the words that come back stand in the box as said, without the blanks around them; the box is told so that it grows, has the cursor at the end of the words, and nothing is sent. '
    + 'The microphone is at rest again',
    input.value === 'Does regime B still lead on clay?' && same(fired, ['input']) && same(caret, [[33, 33]]) && doc.activeElement === input && state() === 'idle' && button().title === 'Dictate'
    && !button().disabled && says() === '' && D.holds() === false && same(toasts, []) && calls.length === 2, [input.value, fired, caret, state(), toasts]);

  // ---- after what is typed
  input.value = 'Compare regime B with regime A.  \n'; answer = [200, { text: 'Then tell me whether the soil changes it.' }];
  supported = ['audio/mp4']; press(); await tick(); press(); await tick();
  check('with something typed in the box, the words are added after it, one blank between; a browser that records in another format sends that one',
    input.value === 'Compare regime B with regime A. Then tell me whether the soil changes it.' && same(caret[1], [input.value.length, input.value.length])
    && recorders[1].opts.mimeType === 'audio/mp4' && posts()[1][1].headers['Content-Type'] === 'audio/mp4', [input.value, recorders[1].opts]);
  supported = [];
  input.value = ''; press(); await tick(); press(); await tick();
  check('a browser that has none of the formats asked for records in its own, and that is the format sent', same(recorders[2].opts, { audioBitsPerSecond: 32000 }) && posts()[2][1].headers['Content-Type'] === 'audio/unnamed',
    [recorders[2].opts, posts()[2][1].headers]);
  supported = ['audio/webm;codecs=opus', 'audio/webm', 'audio/mp4'];

  // ---- the longest take
  input.value = ''; const before = posts().length;
  press(); await tick();
  pass(179.9); beat();
  const near = [state(), live().querySelector('.t').textContent, recorders[3].stops];
  pass(1.3); beat(); await tick();
  check('at the longest take the server allows - three minutes - the recording ends by itself and what it holds is written down: the time stood at 2:59 a moment before, and never shows more than '
    + '3:00, however late the reading comes',
    same(near, ['recording', '2:59', 0]) && recorders[3].stops === 1 && posts().length === before + 1 && live().querySelector('.t').textContent === '3:00' && state() === 'idle'
    && input.value === 'Then tell me whether the soil changes it.', [near, recorders[3].stops, live().querySelector('.t').textContent, input.value]);

  // ---- Esc
  input.value = 'kept as typed'; const idleEsc = esc();
  press(); await tick();
  const fresh = live().querySelector('.t').textContent, other = doc.dispatch('keydown', input, { key: 'a' }), typing = [state(), !!other.defaulted, !!other.stopped];
  const n = posts().length, e1 = esc(), right = [state(), D.holds(), recorders[4].stops, mic.tracks[4].stopped, sounds[4].closed];
  await tick();
  check('a new take counts from 0:00, and typing while it records is typing. Esc throws the recording away: the recorder is stopped and the microphone let go, nothing goes to the server, '
    + 'the box is as it was, and nothing is said. That Esc is the take\'s alone - nothing else on the page closes with it -; at rest the key is not touched',
    fresh === '0:00' && same(typing, ['recording', false, false])
    && same(right, ['idle', false, 1, true, true]) && posts().length === n && input.value === 'kept as typed' && e1.defaulted === true && e1.stopped === true && !idleEsc.defaulted && !idleEsc.stopped
    && same(toasts, []) && state() === 'idle', [fresh, typing, right, posts().length - n, e1.defaulted, e1.stopped, idleEsc.defaulted]);
  answer = () => new Promise(r => { release = r; });
  press(); await tick(); press(); await tick();
  const writing = state(), e2 = esc(), after = [state(), D.holds(), button().disabled];
  release([200, { text: 'words that come too late' }]); await tick();
  check('Esc while the words are being written throws them away when they come: the microphone is at rest at once, and the box stays as it was',
    writing === 'writing' && e2.defaulted === true && same(after, ['idle', false, false]) && input.value === 'kept as typed' && state() === 'idle' && same(toasts, []), [writing, after, input.value]);
  answer = () => new Promise(r => { release = r; });
  press(); await tick(); press(); esc(); await tick();
  const early = posts().length;
  check('... and Esc pressed right after the click that ended the take, before its last piece has come: the recording is not sent at all', early === posts().length && state() === 'idle' && posts().length === n + 1, [posts().length - n]);
  // a take thrown away while written down does not take the next take's words with it
  answer = () => new Promise(r => { release = r; });
  press(); await tick(); press(); await tick(); esc();
  const lateOne = release;
  answer = [200, { text: 'the second take' }]; input.value = '';
  press(); await tick(); press(); await tick();
  lateOne([200, { text: 'the first take, thrown away' }]); await tick();
  check('a take thrown away and the one made after it are kept apart: the later one\'s words stand in the box, the earlier one\'s never do', input.value === 'the second take' && state() === 'idle', input.value);

  // ---- the microphone refused, or none
  toasts.length = 0; const takes = recorders.length;
  mic.next = 'NotAllowedError'; press(); await tick();
  mic.next = 'SecurityError'; press(); await tick();
  mic.next = 'NotFoundError'; press(); await tick();
  Recorder.broken = true; press(); await tick();
  const refusals = toasts.slice(), restAfter = [state(), recorders.length - takes, D.holds()];
  press(); await tick();
  const againState = state(); esc(); await tick();
  check('a browser that does not allow the microphone: the page says what to do, in its message box; one that finds no microphone, or cannot make a recorder for it, says that. Nothing '
    + 'is recorded, and the next click asks again',
    same(refusals, ['The browser did not allow the microphone. Allow it for this site, then press the microphone again.',
                    'The browser did not allow the microphone. Allow it for this site, then press the microphone again.', 'No working microphone was found.', 'No working microphone was found.'])
    && same(restAfter, ['idle', 0, false]) && againState === 'recording', [refusals, restAfter, againState]);

  // ---- what the server answers
  toasts.length = 0; input.value = 'as typed';
  const round = async a => { answer = a; press(); await tick(); press(); await tick(); return [state(), input.value, toasts[toasts.length - 1]]; };
  const told = [await round([403, { message: 'You need $0.010 per query but your balance is $0.00. Please add funds to continue.' }]), await round([502, { message: 'The OpenRouter account is out of credit.' }]),
                await round([500, 'not json']), await round('down'), await round([200, { text: '   ' }]), await round([200, {}])];
  check('a take that is not written down: the server\'s reason is shown as it gives it - the balance, the provider\'s refusal -; without a reason, that it was not written down; a '
    + 'server that cannot be reached is said so; and words that are none - the server heard nothing - say to check the microphone. The box is left as it was each time',
    same(told, [['idle', 'as typed', 'You need $0.010 per query but your balance is $0.00. Please add funds to continue.'], ['idle', 'as typed', 'The OpenRouter account is out of credit.'],
                ['idle', 'as typed', 'What you said was not written down.'], ['idle', 'as typed', 'What you said was not written down: the server could not be reached.'],
                ['idle', 'as typed', 'Nothing was heard. Check the microphone and try again.'], ['idle', 'as typed', 'Nothing was heard. Check the microphone and try again.']]) && toasts.length === 6, told);
  pieces = []; toasts.length = 0; const m = posts().length;
  press(); await tick(); press(); await tick();
  check('a recording that holds nothing is not sent: the page says nothing was heard', posts().length === m && same(toasts, ['Nothing was heard. Check the microphone and try again.']) && state() === 'idle', [posts().length - m, toasts]);
  pieces = ['one ', 'two'];

  // ---- a locked box, and a browser without sound
  input.disabled = true; const asked = mic.asked.length;
  press(); await tick();
  input.disabled = false;
  check('a locked query box takes no words: its microphone does not start', mic.asked.length === asked && state() === 'idle', [mic.asked.length - asked, state()]);
  delete window.AudioContext; window.webkitAudioContext = Sound; const heard = sounds.length;
  press(); await tick(); const older = sounds.length - heard; esc(); await tick();
  delete window.webkitAudioContext; toasts.length = 0; answer = [200, { text: 'no level, the words all the same' }]; input.value = '';
  press(); await tick(); pass(5); beat(); const flat = [live().querySelector('.t').textContent, sounds.length - heard]; press(); await tick();
  check('an older browser\'s name for its sound is used where it has that one; a browser without either still records - the time counts, the level stays flat, and the words come',
    older === 1 && same(flat, ['0:05', 1]) && input.value === 'no level, the words all the same' && same(toasts, []), [older, flat, input.value, toasts]);

  // ---- the builders, and the page's hooks
  const parts = D.build.says() + D.build.controls();
  check('the builders: the line for the empty box; the level with its seven bars and the time, and the button with its microphone and the mark that stands for the square and the turning ring',
    D.build.says() === '<div class="dictate-says"><span></span></div>' && (D.build.controls().match(/<b><\/b>/g) || []).length === 7 && /<span class="t">0:00<\/span>/.test(D.build.controls())
    && /<button type="button" id="dictateButton" class="dictate-button"><svg[^>]*>.*<\/svg><i><\/i><\/button>$/.test(D.build.controls()) && !/on[a-z]+=/.test(parts), parts);
  const qp = js('query-processing.js'), core = js('core.js'), page = fs.readFileSync(path.join(web, 'templates', 'index.html'), 'utf8'), css = fs.readFileSync(path.join(web, 'static', 'css', 'shell.css'), 'utf8');
  const hold = 'if (typed && window.DictationUI && window.DictationUI.holds()) return;';
  check('the send path asks the module: a typed send waits while a take is made or written down - after the stop of a running analysis, which the same button is, and before anything '
    + 'else is looked at; a start that types nothing - a brief\'s, a next question\'s - does not wait',
    qp.split(hold).length === 2 && qp.indexOf('stopAutoExplore();') < qp.indexOf(hold) && qp.indexOf(hold) < qp.indexOf('if (!query && !synthesis) {'), null);
  check('the page loads the module after the plain version\'s, and starts it with the others',
    /js\/simplify\.js'\) }}"><\/script>\r?\n\s*<script src="{{ url_for\('static', filename='js\/dictation\.js'\) }}"><\/script>/.test(page) && core.includes('window.DictationUI.initialize();'), null);
  const rule = sel => { const at = css.indexOf(sel + ' {'); return at < 0 ? '' : css.slice(at + sel.length + 2, css.indexOf('}', at)); };
  check('the styles: the button stands left of the send button, in line with it and as large; the level and the time show while a take is recorded; the line shows in an empty box during a take, in '
    + 'the place of the box\'s own hint, which is hidden then; the send button is dimmed during a take, except while it is the stop of a running analysis',
    /right: 38px; bottom: 8px; width: 24px; height: 24px;/.test(rule('.left-panel .dictate-button')) && /width: 24px; height: 24px;/.test(rule('.left-panel #submitQuery'))
    && /bottom: 8px;/.test(rule('.left-panel #submitQuery')) && /display: none;/.test(rule('.left-panel .dictate-live'))
    && /display: flex;/.test(rule('.left-panel .dictate-recording .dictate-live')) && /display: none;/.test(rule('.left-panel .dictate-says'))
    && /display: block;/.test(rule('.left-panel .dictate-recording:has(#queryInput:placeholder-shown) .dictate-says, .left-panel .dictate-writing:has(#queryInput:placeholder-shown) .dictate-says'))
    && /color: transparent;/.test(rule('.left-panel .dictate-recording #queryInput::placeholder, .left-panel .dictate-writing #queryInput::placeholder'))
    && /opacity: \.35;/.test(rule('.left-panel .dictate-recording #submitQuery:not(.query-running):not(.auto-explore-running), .left-panel .dictate-writing #submitQuery:not(.query-running):not(.auto-explore-running)'))
    && /animation: spin-slow/.test(rule('.left-panel .dictate-writing .dictate-button i')) && css.includes('@keyframes spin-slow'), null);
  const ours = css.split('\n').filter(l => l.includes('.dictate-'));
  check('... and in the page\'s neutral colours (2026-11-29: the red was too loud): the stop button grey with a thin border, its square and the level in the text\'s colours - no rule of '
    + 'the module\'s uses the colour of a failure',
    ours.length >= 15 && !ours.some(l => l.includes('--c-fail')) && /background: var\(--bg-tertiary\); box-shadow: 0 0 0 1px var\(--border-color\);/.test(rule('.left-panel .dictate-recording .dictate-button, .left-panel .dictate-recording .dictate-button:hover'))
    && /background: var\(--text-primary\);/.test(rule('.left-panel .dictate-recording .dictate-button i')) && /background: var\(--text-secondary\);/.test(rule('.left-panel .dictate-live .bars b')), ours.filter(l => l.includes('--c-fail')));
  check('... and in a narrow window, where the mode switches reach the button, the level goes first and then the time: the red square is what stays',
    css.includes('@media (max-width: 1200px) { .left-panel .dictate-live .bars { display: none; } }') && css.includes('@media (max-width: 1090px) { .left-panel .dictate-recording .dictate-live { display: none; } }'), null);
  check('the page\'s words are the module\'s own, and none of them reaches a prompt: the module sends the recording and nothing else', (text.match(/authService\.fetch\(/g) || []).length === 2
    && !/JSON\.stringify/.test(text) && /body: blob/.test(text), null);

  Date.now = realNow;
  let fails = 0; for (const [n2, ok, d] of results) { console.log((ok ? '  ok   ' : '  FAIL ') + n2 + (ok ? '' : '  <- ' + JSON.stringify(d))); if (!ok) fails++; }
  console.log(`\n${results.length - fails} passed, ${fails} failed`); process.exit(fails ? 1 : 0);
})();
