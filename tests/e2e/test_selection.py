"""Asking about a selection, in a real Chromium on the real page (2026-11-27, the product owner's picks of the
mockups; web_app/static/js/selection.js, explain.js). Text selected in the content pane gets a small bar beside it -
Ask, Copy - which takes no focus, so the selection stays and copies as on any page. Ask puts the selection on the query
box as a quote; the question typed there is answered in a few sentences, in a note under the passage, and the passage
stays marked. No analysis starts. A follow-up is asked the same way: words selected in the note or in the marked
passage, then Ask. A plot is asked about whole (2026-11-28): its chat button puts it on the query box, its picture
goes with the question, and what was asked stands under the plot.

Before, a query popup opened at every mouse-up and took the cursor, which dropped the selection: nothing could be
copied out of a tab, and the popup lay on the text.

The wrinkles of a selection made by hand (0391) are tried with the mouse as a person moves it: a paragraph selected
from its end to the line above, the same words selected twice, the wheel turned, the pointer let go outside - in the
Answer tab, and in the dialog of a thread's synthesis, opened here on a document of the suite's own.

    python3 tests/e2e/test_selection.py        # about two minutes; skips (exit 0) when playwright is not installed
    SHOTS=/tmp/shots python3 tests/e2e/test_selection.py      # and the bar, the quote and the notes as pictures

The page whole - the template with every stylesheet and script, started by the app's own continueAppInitialization() -
with a finished analysis drawn into its tabs by the page's own functions and the backend answered here
(tools/render_page.py's way); the content is an invented field trial.
"""
import importlib.util
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
try:
    from playwright.sync_api import sync_playwright
except Exception:                                          # noqa: BLE001
    print("playwright not installed: the selection suite is skipped")
    sys.exit(0)

results = []


def check(name, cond, detail=""):
    results.append((name, bool(cond)))
    print(("  ok   " if cond else "  FAIL ") + name + ("" if cond else f"  <- {str(detail)[:900]}"))


spec = importlib.util.spec_from_file_location("render_page", os.path.join(ROOT, "tools", "render_page.py"))
render_page = importlib.util.module_from_spec(spec)
spec.loader.exec_module(render_page)
PAGE = render_page.static_index()
SHOTS = os.environ.get("SHOTS")

PHRASE = "on sand the two cannot be told apart"
QUESTION = "Why can they not be told apart?"
REPLY = "On sand the range of the difference runs from below zero to above it, so `B` could be better or worse there."
PLOTS = "\n\n".join(f"Plot {i}: regime {'ABC'[i % 3]} on {('loam', 'clay', 'sand')[i % 3]}, yield {5 + i % 7 / 10:.1f} t/ha, watered every {2 + i % 3} days "
                    "through the season, with the flooded plots kept and flagged." for i in range(1, 41))
ANSWER = ("# Yield under the three watering regimes\n\nRegime B gave the highest yield in this trial. Its lead over regime A is clear on loam and on clay; "
          f"{PHRASE}.\n\nA note on the trial: <input id=\"note\" value=\"regime B on loam\">\n\n1. Loam: the lead of regime B is clear.\n2. Clay: the lead of regime B is clear.\n\n{PLOTS}")
PLAIN = "# Yield under the three watering regimes\n\nRegime B did best. On sand nobody can say which regime is better."
CODE = ('import pandas as pd\n\ndf = DS.load()\nmeans = df.groupby("regime")["yield_t"].mean()\nnote = """the same\nwithin each soil type"""\n'
        'gap = means["B"] - means["A"]\nprint(means, gap)\n')
OUTPUT = "regime B +0.42 t/ha over A  CI [0.18, 0.66]  n=96\nregime C -0.09 t/ha over A  CI [-0.33, 0.15]  n=96\n"
THREAD, CHAIN = 3, 7
# the document of a thread's synthesis (0391): five sections of two paragraphs, a figure under the first - enough to scroll
SYNTHESIS = {"title": "Regime B is ahead of regime A on loam and on clay", "limitations": ["One site and six seasons [chain 1]."],
             "opening": "Across the six seasons regime B gives more grain than regime A on loam and on clay [chain 1]. On sand the two cannot be told apart [chain 1].",
             "sections": [{"heading": ("Loam", "Clay", "Sand", "The flooded plots", "What was left out")[k], "figures": ["7:1"] if k == 0 else [],
                           "text": f"In part {k + 1} of the trial regime B gave more grain than regime A plot for plot, and the lead held in the dry seasons as in the wet ones. "
                                   f"The plots of part {k + 1} were watered every third day through the season.\n\n"
                                   f"Leaving the flooded plots of part {k + 1} out changes nothing about the order of the regimes, and nothing about the size of the lead. "
                                   "They were kept and flagged."} for k in range(5)],
             "numbers": [], "appendix": [], "flags": {}, "facts": {}, "plots": {"7:1": {"n": 1, "caption": "Yield by regime", "label": "1"}}, "cites": {"1": str(CHAIN)},
             "kept": {"key": [str(CHAIN)], "supporting": []}, "chains": 1, "when": 1795950000, "cost": 0.01}
FIGURE = '{"data": [{"type": "bar", "name": "yield, t/ha", "x": ["regime A", "regime B", "regime C"], "y": [6.1, 6.5, 6.0]}], "layout": {"title": {"text": "Mean yield by regime"}}}'
# a picture drawn in the page, as a PNG's base64: three bars of the given height
DRAW = """(tall) => { const c = document.createElement('canvas'); c.width = 600; c.height = 220; const g = c.getContext('2d'); g.fillStyle = '#161616'; g.fillRect(0, 0, 600, 220);
  [0.7, 0.9, 0.6].forEach((v, i) => { g.fillStyle = ['#6aa0e8', '#7fd6a8', '#e0a860'][i]; g.fillRect(90 + i * 150, 200 - v * tall, 110, v * tall); }); return c.toDataURL('image/png').split(',')[1]; }"""
PLOTLY = open(os.path.join(ROOT, "tools", "stack", "browser", "libs_stub_plotly.js"), encoding="utf-8").read()      # the stack's stand-in for the library: its address is not reached here


def route(r):
    url = r.request.url
    if url.startswith("http://app.local/static/"):
        path = os.path.join(ROOT, "web_app", "static", url.split("/static/", 1)[1].split("?")[0])
        if not os.path.exists(path):
            return r.fulfill(status=404, body="")
        kind = {".css": "text/css", ".js": "application/javascript", ".svg": "image/svg+xml", ".png": "image/png"}.get(os.path.splitext(path)[1], "application/octet-stream")
        return r.fulfill(status=200, content_type=kind, body=open(path, "rb").read())
    if url in ("http://app.local/", "http://app.local/index.html"):
        return r.fulfill(status=200, content_type="text/html", body=PAGE)
    if url.startswith("http://app.local/"):
        return r.fulfill(status=200, content_type="application/json", body="{}")
    for library in ("marked", "dagre"):                    # the two libraries the tools keep a stand-in for; the rest are offline
        if library in url:
            return r.fulfill(status=200, content_type="application/javascript", body=open(os.path.join(ROOT, "tools", "fixtures", library + "_stub.js"), "rb").read())
    return r.abort()


# The two libraries that draw on a tab after the page has drawn it, as far as they change the page: the highlighter
# turns the code's text into elements - a string of several lines is one of them -, and the formulas' renderer is there
# to be called (without it the Answer tab is never finished: its buttons are added after the formulas are set)
LIBRARIES = r"""window.hljs = { configure() {}, highlightAll() {}, highlightBlock(el) { this.highlightElement(el); },
  highlightElement(el) { const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;');
    el.innerHTML = esc(el.textContent).replace(/("{3}[\s\S]*?"{3}|"[^"\n]*"|\b(?:import|as|print)\b)/g, m => '<span class="hljs-' + (m[0] === '"' ? 'string' : 'keyword') + '">' + m + '</span>');
    el.classList.add('hljs'); } };
window.renderMathInElement = function () {};"""
# what the suite reads off the page: the bar, the selection, the quote, where the focus is; the marks and the notes
HELPERS = """
window.T = {
  lines(phrase, nth) {      // the boxes of a phrase's lines - its n-th occurrence - in the tab that is on screen
    const walker = document.createTreeWalker(document.querySelector('#contentOutput .tab-content.active'), NodeFilter.SHOW_TEXT); let node, seen = 0;
    while ((node = walker.nextNode())) { let i = -1;
      while ((i = node.textContent.indexOf(phrase, i + 1)) >= 0) { if (seen++ !== (nth || 0)) continue;
        const r = document.createRange(); r.setStart(node, i); r.setEnd(node, i + phrase.length);
        return [...r.getClientRects()].map(b => ({ x: b.x, y: b.y, w: b.width, h: b.height })); } }
    return null; },
  state() {
    const bar = document.querySelector('.selection-bar'), b = bar.getBoundingClientRect(), s = window.getSelection(), quote = document.getElementById('queryQuote');
    const box = s.rangeCount ? s.getRangeAt(0).getBoundingClientRect() : null, ask = bar.querySelector('.ask'), copy = bar.querySelector('.copy');
    const mid = e => { const r = e.getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]; };
    return { on: getComputedStyle(bar).display !== 'none', asks: getComputedStyle(ask).display !== 'none', bar: { x: b.x, y: b.y, w: b.width, h: b.height },
             edits: getComputedStyle(bar.querySelector('.edit')).display !== 'none', lines: [...bar.querySelectorAll('.sep')].filter(e => getComputedStyle(e).display !== 'none').length,
             words: [ask.textContent, copy.textContent], ask: mid(ask), copy: mid(copy),
             selected: s.toString(), box: box && { x: box.x, y: box.y, w: box.width, h: box.height }, focus: document.activeElement.id || document.activeElement.nodeName,
             quote: { on: getComputedStyle(quote).display !== 'none', words: quote.querySelector('.t').textContent, whole: quote.querySelector('.t').title, remove: mid(quote.querySelector('button')),
                      clipped: quote.querySelector('.t').scrollWidth > quote.querySelector('.t').clientWidth, height: quote.getBoundingClientRect().height },
             box_text: document.getElementById('queryInput').value, folded: document.getElementById('leftPanel').classList.contains('collapsed') }; },
  edit() {             // the box a part of the report is changed in (0390): what it holds, what is selected in it, whether the cursor is there and the part stands aside; the tab's line that says
                       // when the report was edited, the lines quoted under the report, and the tab's parts top to bottom
    const tab = document.getElementById('content-answer'), body = tab.querySelector('.markdown-content'), form = tab.querySelector('.xp-edit'), field = form && form.querySelector('textarea');
    return { box: field ? { text: field.value, selected: field.value.slice(field.selectionStart, field.selectionEnd), focus: document.activeElement === field, words: [...form.querySelectorAll('button')].map(b => b.textContent),
                            aside: getComputedStyle(form.previousElementSibling).display === 'none', fits: field.scrollHeight <= field.clientHeight + 2, hint: (form.querySelector('.hint') || {}).textContent || '' } : null,
             edited: (tab.querySelector('.answer-edited') || {}).textContent || '', quotes: [...body.querySelectorAll(':scope > blockquote')].map(q => q.textContent.trim()),
             first: [...body.children].slice(0, 4).map(e => e.tagName + (e.classList.contains('xp-held') ? ' aside' : '')), text: body.textContent }; },
  notes() {            // the marks, each with its note's number, its words and its tab; the notes, each with where it stands and what it holds
    const box = e => { const r = e.getBoundingClientRect(); return { x: r.x, y: r.y, w: r.width, h: r.height }; };
    return { marks: [...document.querySelectorAll('.xp-mark')].map(m => [m.dataset.k, m.textContent, m.closest('.tab-content').id.slice(8), m.classList.contains('lost')]),
             notes: [...document.querySelectorAll('.xp-note')].map(n => ({ k: n.dataset.k, within: n.parentElement.tagName, before: n.previousElementSibling ? n.previousElementSibling.tagName : '', box: box(n),
               shown: getComputedStyle(n).display !== 'none', font: getComputedStyle(n).fontFamily === getComputedStyle(document.getElementById('queryInput')).fontFamily,
               asked: [...n.querySelectorAll('details')].map(d => ({ open: d.open, live: d.classList.contains('live'), q: d.querySelector('summary').textContent, a: d.querySelector('.a').textContent,
                 html: d.querySelector('.a').innerHTML, cursor: getComputedStyle(d.querySelector('.a'), '::after').content !== 'none' })) })),
             said: document.getElementById('summaryPopup').style.display === 'block' ? document.getElementById('summaryContent').textContent : '' }; },
  at(sel, dx) { const r = document.querySelector(sel).getBoundingClientRect(); return [r.x + (dx || 6), r.y + r.height / 2]; },
  plots() {            // the plot cards: each with its name, its chat button and what the button says, and what stands under its figure
    const box = e => { const r = e.getBoundingClientRect(); return { x: r.x, y: r.y, w: r.width, h: r.height }; };
    return [...document.querySelectorAll('#content-plot .plot-container[data-plot-id]')].map(c => { const b = c.querySelector('.plot-query-btn'), n = c.querySelector(':scope > .xp-note'), look = n && getComputedStyle(n);
      return { name: c.querySelector('h3').textContent, button: [box(b).x + box(b).w / 2, box(b).y + box(b).h / 2], count: getComputedStyle(b, '::after').content, look: [getComputedStyle(b).opacity, getComputedStyle(b).pointerEvents],
        row: c.querySelectorAll('.plot-query-form, .plot-query-input, .plot-query-submit').length,
        note: n && { k: n.dataset.k, last: c.lastElementChild === n, after: n.previousElementSibling.className, box: box(n), lines: [look.borderTopWidth, look.borderLeftWidth, look.backgroundColor, look.fontSize],
          asked: [...n.querySelectorAll('details')].map(d => ({ open: d.open, live: d.classList.contains('live'), q: d.querySelector('summary').textContent, a: d.querySelector('.a').textContent,
            rule: getComputedStyle(d).borderTopWidth, blind: d.querySelector('.blind') ? [d.querySelector('.blind').textContent, getComputedStyle(d.querySelector('.blind')).fontSize] : null })) } }; }); },
  chip() {             // the quote on the query box: its words, its picture where one is shown, whether the quote mark is
    const q = document.getElementById('queryQuote'), shot = q.querySelector('img'), b = shot.getBoundingClientRect();
    return { on: getComputedStyle(q).display !== 'none', words: q.querySelector('.t').textContent, picture: getComputedStyle(shot).display !== 'none' ? shot.getAttribute('src') : '', size: [b.width, b.height],
             mark: getComputedStyle(q.querySelector('svg')).display !== 'none', focus: document.activeElement.id || document.activeElement.nodeName }; },
  ends(sel, nth) {     // an element's own text (0391): where its first and its last letter stand, its box, and what it says
    const el = document.querySelectorAll(sel)[nth || 0], walker = document.createTreeWalker(el, NodeFilter.SHOW_TEXT), nodes = []; let n;
    while ((n = walker.nextNode())) if (n.data.trim() && !n.parentElement.closest('.xp-note, .xp-lost, .xp-edit')) nodes.push(n);
    const a = nodes[0], z = nodes[nodes.length - 1], r = document.createRange(), box = b => ({ x: b.x, y: b.y, w: b.width, h: b.height });
    const lead = a.data.length - a.data.trimStart().length, tail = z.data.trimEnd().length;
    r.setStart(a, lead); r.setEnd(a, lead + 1); const first = box(r.getBoundingClientRect());
    r.setStart(z, tail - 1); r.setEnd(z, tail); const last = box(r.getBoundingClientRect());
    return { first, last, box: box(el.getBoundingClientRect()), text: el.textContent.replace(/\\s+/g, ' ').trim() }; },
  dialog() {           // the synthesis's dialog (0391): whether it is open, where its document is scrolled to, the box of a text being changed, the line of a question
    const m = document.getElementById('synthesisModal'), open = !!m && getComputedStyle(m).display !== 'none', wrap = open && m.querySelector('.sy-docwrap');
    const field = open && m.querySelector('.xp-edit textarea'), line = open && m.querySelector('.xp-ask'), says = e => e.textContent.replace(/\\s+/g, ' ').trim();
    return { open, top: wrap ? Math.round(wrap.scrollTop) : null, box: field ? { text: field.value, y: Math.round(field.closest('form').getBoundingClientRect().y) } : null,
             line: line ? { under: says(line.previousElementSibling), focus: document.activeElement === line.querySelector('input'), lines: m.querySelectorAll('.xp-ask').length } : null }; },
  scroller() {         // what scrolls the tab on screen
    let e = document.querySelector('#contentOutput .tab-content.active') || document.getElementById('contentOutput');
    while (e && !(e.scrollHeight > e.clientHeight + 4 && /auto|scroll/.test(getComputedStyle(e).overflowY))) e = e.parentElement;
    return e; },
};
window.__copies = []; window.__shown = 0; window.__clip = [];      // what was copied, how often the bar came on, what a Copy button wrote
new MutationObserver(() => { if (document.querySelector('.selection-bar').classList.contains('on')) window.__shown += 1; }).observe(document.querySelector('.selection-bar'), { attributes: true, attributeFilter: ['class'] });
document.addEventListener('copy', e => window.__copies.push({ at: e.target.id || e.target.nodeName, selected: window.getSelection().toString() }), true);
Object.defineProperty(navigator, 'clipboard', { value: { writeText: t => { window.__clip.push(t); return Promise.resolve(); } }, configurable: true });
"""
# The server, as the page sees it. Every call is kept. A question about a passage is answered as the server answers
# it - the answer in pieces, then everything asked about the analysis so far - or as the suite says (window.__explain);
# what was asked about a chain is given when the page asks for it. The report of the analysis is given as the server
# keeps it (0390), and one changed by hand is kept as sent, the guards' line under it as the suite says
# (window.__checked). The plots of a synthesis's document are given as the suite says (window.__figures, 0391). No
# other call is answered, so nothing arrives later to draw the page again under the test (the
# executor's status check, answered, clears the tabs and opens the Data tab)
def trim(value):
    """A value as a check's detail shows it: a picture's base64 cut short."""
    if isinstance(value, dict):
        return {k: trim(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [trim(v) for v in value]
    return value[:48] + "..." if isinstance(value, str) and len(value) > 400 and " " not in value else value


SERVER = """window.__sent = []; window.__kept = {}; window.__explain = null; window.__reply = ''; window.__ms = 0; window.__report = null; window.__checked = '';
window.authService = Object.assign(window.authService || {}, { fetch: (url, opts) => {
  const body = opts && opts.body ? JSON.parse(opts.body) : null; window.__sent.push([url, body]);
  if (url === '/explain') return window.__explain ? window.__explain(body) : window.__stream(body);
  if (url.startsWith('/explain/')) return Promise.resolve({ ok: true, json: async () => ({ asked: window.__kept[url.split('/').pop()] || [] }) });
  if (url === '/report/edit') window.__report = Object.assign({}, window.__report, { [body.version]: { text: body.text, under: '\\n\\n> ' + window.__checked }, edited: 1796036700 });
  if (url.startsWith('/report/')) return Promise.resolve({ ok: true, json: async () => ({ report: window.__report }) });
  if (/^\\/synthesis\\/[^/]+\\/figures$/.test(url)) return Promise.resolve({ ok: true, json: async () => ({ figures: window.__figures || {} }) });
  return new Promise(() => {}); } });
window.__stream = body => { const key = String(body.chain_id), enc = new TextEncoder(), text = window.__reply, ms = window.__ms, pieces = text.match(/\\S+\\s*/g) || [];
  return Promise.resolve(new Response(new ReadableStream({ start(c) { let i = 0; const step = () => {
    if (i < pieces.length) { c.enqueue(enc.encode(JSON.stringify({ text: pieces[i++], chain_id: 99 }) + '\\n')); setTimeout(step, ms); return; }
    const kept = (window.__kept[key] = (window.__kept[key] || []).concat([Object.assign({ tab: body.tab, view: body.view, passage: body.passage, at: body.at, quote: body.quote, question: body.question, answer: text,
      cost: 0.003, when: 1, chain: 99 }, body.tab === 'plot' && !body.image ? { blind: true } : {})]));      // a plot asked about without its picture: answered blind, as the server keeps it
    c.enqueue(enc.encode(JSON.stringify({ explain: { asked: kept } }) + '\\n')); c.close(); }; step(); } }))); };"""
# a finished analysis: its tabs drawn by the page's own functions, and the chain kept as the page keeps one when its run ends
FILL = """([answer, plain, code, output, thread, chain]) => {
  currentData.simplifiedAnswer = plain; currentData.chain_id = chain; currentData.thread_id = thread; currentData.queryText = 'Which regime gives the highest yield?';
  window.__report = { technical: { text: answer, under: '' }, plain: { text: plain, under: '' }, edited: null, title: 'Yield under the three watering regimes', sources: [] };
  createOrUpdateTab('answer', answer); createOrUpdateTab('code', code); createOrUpdateTab('plot', []); createOrUpdateTab('code_exec_results', output);
  createOrUpdateTab('brief', '<div class="markdown-content"><p>What the answer is for: which regime to keep next season</p></div>');
  document.getElementById('content-plot').innerHTML = '<p>Yield by regime, for each soil type</p>';
  document.getElementById('streamOutput').innerHTML = '<div style="height: 3000px">the analysis, turn by turn</div>';
  activateTab('answer'); }"""
KEEP = """() => { responses.push({ chain_id: currentData.chain_id, thread_id: currentData.thread_id, queryText: currentData.queryText, parentChainId: null,
  tabContent: document.getElementById('tabContainer').innerHTML, contentOutput: document.getElementById('contentOutput').innerHTML, streamOutput: '', taskContents: {},
  technicalAnswer: currentData.technicalAnswer, simplifiedAnswer: currentData.simplifiedAnswer, summaryViewMode: 'technical' }); currentResponseIndex = responses.length - 1; }"""


class Page:
    """The app's page, started, with a finished analysis on it; the mouse as a person moves it."""

    def __init__(self, browser, finished=True, plots=False):
        self.errors = []
        self.page = browser.new_page(viewport={"width": 1440, "height": 900})
        self.page.on("pageerror", lambda e: self.errors.append(str(e)))
        self.page.add_init_script(LIBRARIES + (PLOTLY if plots else ""))
        self.page.route("**/*", route)
        self.page.goto("http://app.local/")
        self.page.wait_for_timeout(600)
        self.page.evaluate("() => {" + SERVER + "}")      # as a function: a script that ends on one would have it called
        self.page.evaluate("window.handleNewConversation = function () {}; initializeUIControls(); if (window.WorkspaceGate) { WorkspaceGate.release(); WorkspaceGate.hide(); }")
        self.page.evaluate("continueAppInitialization()")                     # the app's own start: it starts the modules
        self.page.wait_for_timeout(400)
        self.page.evaluate("() => {" + HELPERS + "}")
        self.page.evaluate(FILL, [ANSWER, PLAIN, CODE, OUTPUT, THREAD, CHAIN])
        self.page.wait_for_selector(".simplified-summary-btn:not(.loading)", timeout=5000)      # the analysis has a plain version: its button switches to it (simplify.js)
        if plots:                                          # two plots, drawn by the page's own function: a picture, and a figure the library draws
            self.pictures = [self.page.evaluate(DRAW, tall) for tall in (200, 120)]
            self.page.evaluate("([png, figure]) => { document.getElementById('content-plot').innerHTML = ''; createOrUpdateTab('plot', png, 'plot_1', 'png'); createOrUpdateTab('plot', figure, 'plot_2', 'json'); }",
                               [self.pictures[0], FIGURE])
            self.page.wait_for_timeout(300)
        if finished:
            self.page.evaluate(KEEP)
        self.offline = len(self.errors)                    # the libraries that are not reached here have said so by now

    def state(self):
        return self.page.evaluate("T.state()")

    def notes(self):
        return self.page.evaluate("T.notes()")

    def lines(self, phrase, nth=0):
        return self.page.evaluate("([p, n]) => T.lines(p, n)", [phrase, nth])

    def tab(self, name):
        self.page.evaluate("t => activateTab(t)", name)
        self.page.wait_for_timeout(200)

    def drag(self, start, end):
        self.page.mouse.move(*start)
        self.page.mouse.down()
        self.page.mouse.move(*end, steps=6)
        self.page.mouse.up()
        self.page.wait_for_timeout(120)
        return self.state()

    def select(self, phrase=PHRASE, nth=0):
        """The phrase, selected with the mouse from its first letter to its last."""
        lines = self.lines(phrase, nth)
        first, last = lines[0], lines[-1]
        return self.drag((first["x"] + 1, first["y"] + first["h"] / 2), (last["x"] + last["w"] - 1, last["y"] + last["h"] / 2))

    def click(self, point):
        self.page.mouse.click(*point)
        self.page.wait_for_timeout(150)
        return self.state()

    def press(self, button, opens=None):
        """A button of the bar pressed, and what it opens waited for. Where no bar is up, or nothing opens, the check that follows says so: nothing is waited out."""
        if not self.state()["on"]:
            return False
        self.page.click(f".selection-bar .{button}")
        try:
            if opens:
                self.page.wait_for_selector(opens, timeout=5000)
        except Exception:                                      # noqa: BLE001
            return False
        self.page.wait_for_timeout(300)
        return True

    def elsewhere(self):
        """A press on the empty part of the tab strip, which clears the selection as any press on the page does."""
        return self.click((1300, 60))

    def ask(self, question, reply=REPLY, ms=0, wait=400):
        """Ask on the bar that is up, the question typed and sent; the server will answer with `reply`, a piece every `ms`."""
        self.page.evaluate("([reply, ms]) => { window.__reply = reply; window.__ms = ms; }", [reply, ms])
        self.click(self.state()["ask"])
        self.page.keyboard.type(question)
        self.page.click("#submitQuery")
        self.page.wait_for_timeout(wait)

    def sent(self):
        return [body for url, body in self.page.evaluate("window.__sent") if url == "/query"]

    def asked(self):
        return [body for url, body in self.page.evaluate("window.__sent") if url == "/explain"]

    def plots(self):
        return self.page.evaluate("T.plots()")

    def chip(self):
        return self.page.evaluate("T.chip()")

    def ask_plot(self, n, question, reply=REPLY, ms=0, wait=500):
        """The n-th plot's chat button pressed, the question typed and sent; the server will answer with `reply`."""
        self.page.evaluate("([reply, ms]) => { window.__reply = reply; window.__ms = ms; }", [reply, ms])
        self.click(self.plots()[n]["button"])
        self.page.wait_for_timeout(150)
        self.page.keyboard.type(question)
        self.page.click("#submitQuery")
        self.page.wait_for_timeout(wait)

    def close(self):
        self.page.close()


with sync_playwright() as pw:
    browser = pw.chromium.launch()

    # ---- the bar
    p = Page(browser)
    check("the app starts the module: one bar on the page, not shown; nothing of the popup it replaces",
          p.page.evaluate("document.querySelectorAll('.selection-bar').length") == 1 and not p.state()["on"] and not p.page.evaluate("!!document.getElementById('selectionPopup')"))
    line = p.lines(PHRASE)[0]
    s = p.select()
    over = s["bar"]["y"] + s["bar"]["h"] <= s["box"]["y"]
    check("text selected with the mouse: the bar - Ask, Copy - stands over the selection, not on it, where the pointer let go, inside the window",
          s["on"] and s["asks"] and s["words"] == ["Ask", "Copy"] and over and abs(s["bar"]["x"] + s["bar"]["w"] / 2 - (line["x"] + line["w"] - 1)) <= 2
          and s["bar"]["y"] >= 8 and s["bar"]["x"] + s["bar"]["w"] <= 1440 - 8, s)
    check("Edit is on the bar here too (0390): the text selected is a part of a finished analysis' report, which can be changed by hand - a line stands between Ask and Copy, and one "
          "after Copy", s["on"] and s["edits"] is True and s["lines"] == 2, s)
    check("the bar takes nothing: the selection is still there, the focus has not moved, and the text is marked in the colour it always was",
          s["selected"] == PHRASE and s["focus"] == "BODY"
          and p.page.evaluate("getComputedStyle(document.querySelector('#content-answer p'), '::selection').backgroundColor") == "rgba(140, 231, 182, 0.3)", s)
    if SHOTS:
        os.makedirs(SHOTS, exist_ok=True)
        p.page.screenshot(path=os.path.join(SHOTS, "selection_bar.png"), clip={"x": 681, "y": 82, "width": 759, "height": 240})
    p.page.keyboard.press("Control+c")
    p.page.wait_for_timeout(100)
    check("Ctrl+C copies the selection, as on any page", p.page.evaluate("window.__copies") == [{"at": "P", "selected": PHRASE}], p.page.evaluate("window.__copies"))
    s = p.click(s["copy"])
    said = s["words"]
    p.page.wait_for_timeout(1100)
    later = p.state()
    check("Copy copies it too, and takes no focus either: the button says Copied, the bar goes a moment later, the selection stays",
          len(p.page.evaluate("window.__copies")) == 2 and p.page.evaluate("window.__copies")[1] == {"at": "P", "selected": PHRASE} and said == ["Ask", "Copied"] and s["on"]
          and s["focus"] == "BODY" and not later["on"] and later["selected"] == PHRASE, (said, s["focus"], later, p.page.evaluate("window.__copies")))
    p.elsewhere()
    s = p.select()
    p.page.keyboard.press("Escape")
    after = p.state()
    check("Esc hides the bar and leaves the selection", s["on"] and s["words"] == ["Ask", "Copy"] and not after["on"] and after["selected"] == PHRASE, (s, after))
    p.elsewhere()
    s = p.select()
    after = p.elsewhere()
    check("a press elsewhere hides it", s["on"] and not after["on"], (s, after))
    s = p.select()
    p.page.evaluate("window.__shown = 0")
    after = p.click((line["x"] + 40, line["y"] + line["h"] / 2))
    check("a click inside the selection clears it, and the bar does not come back even for a moment (the browser still reports the selection at that mouse-up)",
          s["on"] and not after["on"] and after["selected"] == "" and p.page.evaluate("window.__shown") == 0, (s, after, p.page.evaluate("window.__shown")))
    s = p.select()
    p.page.click("#modeSliderPopup .mode-option[data-mode=quick]")
    p.page.wait_for_timeout(150)
    after = p.state()
    check("a button pressed elsewhere on the page does not bring the bar back, whatever is still selected", s["on"] and not after["on"], (s, after))
    p.elsewhere()
    s = p.select()
    p.page.mouse.click(line["x"] + 40, line["y"] + line["h"] / 2, button="right")
    p.page.wait_for_timeout(150)
    after = p.state()
    check("a right click on the selection, for the browser's own menu: the selection stays for its Copy, and the bar goes and does not come back", s["on"] and not after["on"] and after["selected"] == PHRASE, (s, after))
    p.elsewhere()
    p.page.mouse.dblclick(line["x"] + 40, line["y"] + line["h"] / 2)
    p.page.wait_for_timeout(150)
    s = p.state()
    check("a word selected with a double click gets the bar as well", s["on"] and s["selected"].strip() == "sand", s)
    p.elsewhere()

    edge = p.lines("on loam and on clay;")[0]
    s = p.select("on loam and on clay;")
    check("a selection at the pane's right edge: the bar is kept inside the window", s["on"] and edge["x"] + edge["w"] > 1440 - 75 and abs(s["bar"]["x"] + s["bar"]["w"] - (1440 - 8)) <= 1, (edge, s))
    p.elsewhere()

    # ---- where the bar stands for a selection of several lines
    top, bottom = p.lines("Plot 2: regime C")[0], p.lines("Plot 4: regime B")[0]
    s = p.drag((top["x"] + 1, top["y"] + top["h"] / 2), (bottom["x"] + bottom["w"], bottom["y"] + bottom["h"] / 2))
    check("several lines selected downwards: the bar stands under the last line", s["on"] and s["bar"]["y"] >= s["box"]["y"] + s["box"]["h"] and s["box"]["h"] > 3 * line["h"], s)
    p.elsewhere()
    s = p.drag((bottom["x"] + bottom["w"], bottom["y"] + bottom["h"] / 2), (top["x"] + 1, top["y"] + top["h"] / 2))
    check("... selected upwards: over the first line", s["on"] and s["bar"]["y"] + s["bar"]["h"] <= s["box"]["y"] and s["box"]["h"] > 3 * line["h"], s)
    p.elsewhere()
    low = [l for l in (p.lines(f"Plot {i}: regime")[0] for i in range(6, 16)) if l["y"] + l["h"] < 900][-1]      # the last plot whose first line is in view
    s = p.drag((top["x"] + 1, top["y"] + top["h"] / 2), (low["x"] + 300, low["y"] + low["h"] / 2))
    check("no room under a selection that ends at the foot of the window: the bar goes over its first line instead",
          s["on"] and s["box"]["y"] + s["box"]["h"] > 900 - 48 and s["bar"]["y"] + s["bar"]["h"] <= s["box"]["y"], s)
    p.elsewhere()

    # ---- what takes the bar away, and what does not
    s = p.select()
    p.page.evaluate("T.scroller().scrollTop += 60")
    p.page.wait_for_timeout(150)
    after = p.state()
    p.page.evaluate("T.scroller().scrollTop += 900")
    p.page.wait_for_timeout(150)
    far = p.state()
    check("the tab scrolled: the bar stays with its selection (0391) - moved up with it by as much, as far from it as it was - and the selection stays; scrolled out of sight, the bar "
          "goes. Until then it went at the first scroll, also one of a few pixels that nobody meant",
          s["on"] and after["on"] and after["selected"] == PHRASE and round(s["box"]["y"] - after["box"]["y"]) == 60 and round(s["bar"]["y"] - after["bar"]["y"]) == 60
          and round(after["bar"]["x"]) == round(s["bar"]["x"]) and not far["on"] and far["selected"] == PHRASE, (s, after, far))
    p.page.evaluate("T.scroller().scrollTop = 0")
    p.page.wait_for_timeout(150)
    p.elsewhere()
    s = p.select()
    p.page.evaluate("document.getElementById('streamOutput').scrollTop += 200")
    p.page.wait_for_timeout(150)
    after = p.state()
    check("the other pane scrolled, as it does all through an analysis: the bar stays",
          s["on"] and after["on"] and p.page.evaluate("document.getElementById('streamOutput').scrollTop") > 0, (s, after))
    p.page.evaluate("document.querySelector('#content-answer .markdown-content').insertAdjacentHTML('beforeend', '<p>Plot 41: regime C on sand, yield 5.6 t/ha.</p>')")
    p.page.wait_for_timeout(200)
    after = p.state()
    check("the tab added to further down, the selection untouched: the bar stays too", after["on"] and after["selected"] == PHRASE, after)
    p.page.evaluate("window.getSelection().removeAllRanges()")
    p.page.wait_for_timeout(200)
    after = p.state()
    check("the selection cleared by the page itself, with no press and no key: the bar goes", not after["on"] and after["selected"] == "", after)
    p.elsewhere()
    s = p.select()
    p.page.evaluate("(() => { const tab = document.querySelector('#content-answer .markdown-content'); tab.innerHTML = tab.innerHTML; })()")
    p.page.wait_for_timeout(200)
    after = p.state()
    check("the tab drawn again under the selection, as a running analysis draws it: the selection is gone and the bar with it", s["on"] and not after["on"] and after["selected"] == "", (s, after))
    s = p.select()
    p.page.set_viewport_size({"width": 1380, "height": 900})
    p.page.wait_for_timeout(200)
    after = p.state()
    p.page.set_viewport_size({"width": 1440, "height": 900})
    p.page.wait_for_timeout(200)
    check("the window resized: the text moved, and the bar is put beside the selection again (0391) - as far from it as it was",
          s["on"] and after["on"] and after["selected"] == PHRASE and round(after["box"]["x"]) != round(s["box"]["x"])
          and abs((after["bar"]["x"] - after["box"]["x"]) - (s["bar"]["x"] - s["box"]["x"])) < 1 and abs((after["bar"]["y"] - after["box"]["y"]) - (s["bar"]["y"] - s["box"]["y"])) < 1, (s, after))
    p.elsewhere()

    # ---- where no bar is offered, and where it only copies
    note = p.page.evaluate("(() => { const r = document.getElementById('note').getBoundingClientRect(); return [r.x + 30, r.y + r.height / 2]; })()")
    p.page.mouse.dblclick(*note)
    p.page.wait_for_timeout(150)
    s = p.state()
    check("text selected in a field being typed in: no bar", not s["on"] and s["focus"] == "note", s)
    p.elsewhere()
    s = p.drag((line["x"] + line["w"] - 1, line["y"] + line["h"] / 2), (1200, 20))
    check("a selection that reaches out of the content pane: no bar", not s["on"] and len(s["selected"]) > len(PHRASE), s)
    p.elsewhere()
    p.tab("plot")
    s = p.select("Yield by regime")
    check("words selected on the Plots tab that are no part of what was asked there: the bar copies only", s["on"] and not s["asks"] and s["selected"] == "Yield by regime", s)
    p.elsewhere()
    p.tab("brief")
    s = p.select("which regime to keep")
    check("a tab whose text cannot be asked about - the Brief: the bar copies, and has no Ask - Copy alone, no line beside it", s["on"] and not s["asks"] and s["selected"] == "which regime to keep"
          and s["edits"] is False and s["lines"] == 0, s)
    p.elsewhere()
    p.tab("code_exec_results")
    s = p.select("regime B +0.42 t/ha over A")
    check("the Results tab's output: the bar with Ask, as on the Answer and the Code tab", s["on"] and s["asks"] and s["selected"] == "regime B +0.42 t/ha over A" and s["bar"]["y"] + s["bar"]["h"] <= s["box"]["y"], s)
    p.elsewhere()
    p.tab("code")
    s = p.select("groupby")
    in_code = s["on"] and s["asks"]
    p.elsewhere()
    p.tab("answer")
    p.page.evaluate("queryRunning = true")
    s = p.select()
    p.page.evaluate("queryRunning = false")
    check("... and while an analysis runs the bar copies only: nothing can be asked beside it", in_code and s["on"] and not s["asks"], s)
    p.elsewhere()
    check("nothing went wrong on the page on the way", p.errors[p.offline:] == [], p.errors[p.offline:])
    p.close()

    q = Page(browser, finished=False)
    s = q.select()
    check("a page with no finished analysis on it - one being written, or none: the bar copies only", s["on"] and not s["asks"] and s["selected"] == PHRASE, s)
    q.close()

    # ---- Ask: the selection on the query box, the question answered in a note under the passage
    p = Page(browser)
    s = p.select()
    s = p.click(s["ask"])
    check("Ask: the bar goes, the selection sits on the query box as a quote - on one line, whole under the pointer - and the cursor is in the box; nothing is sent",
          not s["on"] and s["quote"]["on"] and s["quote"]["words"] == PHRASE and s["quote"]["whole"] == PHRASE and s["focus"] == "queryInput" and p.sent() == [] and p.asked() == [], (s, p.sent()))
    p.page.keyboard.type(QUESTION)
    if SHOTS:
        p.page.screenshot(path=os.path.join(SHOTS, "selection_quote.png"), clip={"x": 47, "y": 740, "width": 634, "height": 160})
    p.page.evaluate("([reply, ms]) => { window.__reply = reply; window.__ms = ms; }", [REPLY, 150])
    p.page.click("#submitQuery")
    p.page.wait_for_timeout(700)
    s, n = p.state(), p.notes()
    mark = p.page.evaluate("(() => { const r = document.querySelector('.xp-mark').getBoundingClientRect(); return { x: r.x, y: r.y, w: r.width, h: r.height }; })()")
    live = n["notes"][0] if n["notes"] else {}
    check("the question sent: no analysis starts - the server is asked about the passage, with where it stands, the words selected and the question; the box is emptied and the quote with it",
          p.sent() == [] and p.asked() == [{"thread_id": THREAD, "chain_id": CHAIN, "tab": "answer", "view": "technical", "passage": PHRASE, "at": 0, "quote": PHRASE, "question": QUESTION}]
          and s["box_text"] == "" and not s["quote"]["on"], (p.sent(), p.asked(), s))
    check("at once the passage is marked where it stands, and its note is open under its paragraph, on the question; the answer is shown as it is written, ending on a cursor",
          n["marks"] == [["0", PHRASE, "answer", False]] and abs(mark["x"] - line["x"]) <= 1 and abs(mark["y"] - line["y"]) <= 3 and len(n["notes"]) == 1 and live["before"] == "P" and live["within"] == "DIV"
          and live["box"]["y"] >= mark["y"] + mark["h"] and live["font"] and len(live["asked"]) == 1 and live["asked"][0]["q"] == QUESTION and live["asked"][0]["open"] and live["asked"][0]["live"]
          and live["asked"][0]["cursor"] and 0 < len(live["asked"][0]["a"]) < len(REPLY) and REPLY.replace("`", "").startswith(live["asked"][0]["a"].replace("`", "")), (n, mark, line))
    p.page.click("#queryInput")
    p.page.keyboard.type("And on clay?")
    p.page.click("#submitQuery")
    p.page.wait_for_timeout(200)
    held = (p.state(), p.notes())
    check("while the answer is being written nothing else starts: a question sent meanwhile stays in the box, and the page says why",
          held[0]["box_text"] == "And on clay?" and p.sent() == [] and len(p.asked()) == 1 and "An explanation is being written. Wait for it." in held[1]["said"], held)
    p.page.wait_for_timeout(3500)
    n = p.notes()
    done = n["notes"][0] if n["notes"] else {}
    check("the answer whole: drawn as the report's text is - a name from the code as code -, no cursor; the passage stays marked",
          n["marks"] == [["0", PHRASE, "answer", False]] and len(done["asked"]) == 1 and not done["asked"][0]["live"] and not done["asked"][0]["cursor"] and done["asked"][0]["a"] == REPLY.replace("`", "")
          and "<code>B</code>" in done["asked"][0]["html"] and done["asked"][0]["open"], n)
    if SHOTS:
        p.page.screenshot(path=os.path.join(SHOTS, "selection_note.png"), clip={"x": 681, "y": 82, "width": 759, "height": 330})
    p.page.evaluate("document.getElementById('queryInput').value = ''; document.getElementById('summaryPopup').style.display = 'none'")

    # a click on the marked passage shuts its note, and opens it; it puts nothing on the query box
    s = p.click(p.page.evaluate("T.at('.xp-mark', 30)"))
    shut = (len(p.notes()["notes"]), s["quote"]["on"], s["on"])
    s = p.click(p.page.evaluate("T.at('.xp-mark', 30)"))
    again = (len(p.notes()["notes"]), s["quote"]["on"], s["focus"])
    check("a click on the marked passage shuts its note, and another opens it; no quote comes onto the query box, no bar, and nothing is asked",
          shut == (0, False, False) and again == (1, False, "BODY") and len(p.asked()) == 1 and p.sent() == [], (shut, again))

    # a press on the marked passage that ends as a selection is the bar's; a click inside that selection is a click
    words = p.lines("the two")[0]
    s = p.select("the two")
    dragged = (s["selected"], s["on"], len(p.notes()["notes"]))
    s = p.click((words["x"] + 10, words["y"] + words["h"] / 2))
    inside = (s["selected"], len(p.notes()["notes"]))
    p.click(p.page.evaluate("T.at('.xp-mark', 30)"))
    check("words selected inside the marked passage - a press that begins and ends on it - open and shut nothing; a click inside that selection clears it and is read as a click, once the browser has "
          "settled what is selected: the note shuts", dragged == ("the two", True, 1) and inside == ("", 0) and len(p.notes()["notes"]) == 1, (dragged, inside))

    # a selection that runs across the open note holds none of its words
    start, end = p.lines("told apart")[0], p.lines("A note on the trial")[0]
    s = p.drag((start["x"] + 1, start["y"] + start["h"] / 2), (end["x"] + end["w"] - 1, end["y"] + end["h"] / 2))
    across = s["selected"]
    s = p.click(s["ask"])
    quoted = s["quote"]["whole"]
    p.click(s["quote"]["remove"])
    check("a selection that runs across the open note: the browser's selection holds the note's words, the quote on the query box none of them",
          QUESTION in across and quoted.startswith("told apart.") and quoted.endswith("A note on the trial") and QUESTION not in quoted and "range of the difference" not in quoted
          and len(p.notes()["notes"]) == 1 and p.notes()["notes"][0]["shown"], (across, quoted))

    # a follow-up: words selected in the note, then Ask
    s = p.select("better or worse")
    in_note = (s["on"], s["asks"], s["selected"])
    p.ask("Which is more likely?", "Neither: the middle of the range is close to zero.")
    n = p.notes()
    follow = n["notes"][0] if n["notes"] else {}
    check("a follow-up is asked as the first question was - words selected in the note, Ask, the question: the server is told the note's own passage and the words selected, and the answer joins "
          "the note - the earlier question one line, the newest open",
          in_note == (True, True, "better or worse") and p.asked()[1] == {"thread_id": THREAD, "chain_id": CHAIN, "tab": "answer", "view": "technical", "passage": PHRASE, "at": 0, "quote": "better or worse",
                                                                             "question": "Which is more likely?"}
          and len(n["notes"]) == 1 and [(a["q"], a["open"]) for a in follow["asked"]] == [(QUESTION, False), ("Which is more likely?", True)] and n["marks"] == [["0", PHRASE, "answer", False]]
          and follow["asked"][1]["a"] == "Neither: the middle of the range is close to zero." and p.sent() == [], (in_note, p.asked()[1:], n))
    p.click(p.page.evaluate("T.at('.xp-note summary', 40)"))
    opened = [a["open"] for a in p.notes()["notes"][0]["asked"]]
    s = p.select("the two")
    on_mark = (s["on"], s["asks"])
    p.ask("Which two?", "Regime A and regime B.")
    n = p.notes()
    check("an earlier question opens at a click on its line; words selected in the marked passage are a follow-up too, to the same note",
          opened == [True, True] and on_mark == (True, True) and p.asked()[2]["passage"] == PHRASE and p.asked()[2]["quote"] == "the two" and p.asked()[2]["at"] == 0
          and [a["q"] for a in n["notes"][0]["asked"]] == [QUESTION, "Which is more likely?", "Which two?"] and [a["open"] for a in n["notes"][0]["asked"]] == [False, False, True], (opened, on_mark, n))

    # words selected under the open note while the note stands at the tab's upper edge, partly out of sight (0388)
    NEAR = "Plot 2: regime C on sand"
    edge = p.page.evaluate("""() => { const s = T.scroller(), n = document.querySelector('.markdown-content .xp-note'), at = e => e.getBoundingClientRect();
        s.scrollTop += at(n).top - at(s).top + 40;
        return [s.scrollTop, Math.round(at(n).top - at(s).top), at(n).bottom > at(s).top]; }""")
    p.page.wait_for_timeout(300)
    s = p.select(NEAR)
    p.page.wait_for_timeout(500)
    later = p.state()
    below = (s["on"], later["on"], later["asks"], later["selected"], p.page.evaluate("T.scroller().scrollTop"))
    p.page.evaluate("T.scroller().scrollTop = 0")
    p.page.wait_for_timeout(150)
    p.elsewhere()
    check("words selected under the open note while the note stands at the tab's upper edge, partly out of sight (0388): the bar comes and stays, with Ask, and the tab does not move. "
          "Until then the note was taken out of the layout while the words selected were read: the tab moved under the selection, and the bar - which goes when its selection is "
          "scrolled - went as soon as it came",
          edge[0] > 0 and edge[1:] == [-40, True] and below == (True, True, True, NEAR, edge[0]), (edge, below))

    # another passage: in a list, the second place its words stand at
    s = p.select("the lead of regime B is clear", 1)
    p.ask("How clear?", "Its whole range is above zero.")
    n = p.notes()
    check("another passage, the second place its words stand at in the tab: it is marked there, its note opens at the end of its list item, and the first note shuts - both passages stay marked",
          p.asked()[3]["passage"] == "the lead of regime B is clear" and p.asked()[3]["at"] == 1 and n["marks"] == [["0", PHRASE, "answer", False], ["1", "the lead of regime B is clear", "answer", False]]
          and len(n["notes"]) == 1 and n["notes"][0]["k"] == "1" and n["notes"][0]["within"] == "LI" and [a["q"] for a in n["notes"][0]["asked"]] == ["How clear?"]
          and p.page.evaluate("document.querySelector('.xp-mark[data-k=\"1\"]').closest('li').textContent.startsWith('Clay')"), (p.asked()[3:], n))
    p.click(p.page.evaluate("T.at('.xp-mark[data-k=\"0\"]', 30)"))
    n = p.notes()
    check("a click on the first passage opens its note - all three questions, the newest open - and the other shuts", len(n["notes"]) == 1 and n["notes"][0]["k"] == "0" and len(n["notes"][0]["asked"]) == 3, n)

    # the code
    p.tab("code")
    s = p.select("groupby")
    p.ask("What does this do?", "It forms one group of rows for each regime.")
    n = p.notes()
    code = p.page.evaluate("""(() => { const c = document.querySelector('#content-code pre code'), note = c.querySelector('.xp-note'), mark = c.querySelector('.xp-mark').getBoundingClientRect(),
      next = T.lines('note = ')[0]; return { within: note.parentElement === c, under: note.getBoundingClientRect().y >= mark.bottom - 1, over: note.getBoundingClientRect().bottom <= next.y + 1,
      spans: c.querySelectorAll('span[class^=hljs]').length, wraps: getComputedStyle(note).whiteSpace }; })()""")
    check("a passage of the code: marked in the highlighted script, its note under its line and over the next, read as text - not as code - in the page's own font",
          p.asked()[4]["tab"] == "code" and p.asked()[4]["view"] == "" and p.asked()[4]["passage"] == "groupby" and ["2", "groupby", "code", False] in n["marks"] and len(n["notes"]) == 1
          and n["notes"][0]["font"] and code["within"] and code["under"] and code["over"] and code["spans"] > 4 and code["wraps"] == "normal", (p.asked()[4:], code, n))
    if SHOTS:
        p.page.screenshot(path=os.path.join(SHOTS, "selection_note_code.png"), clip={"x": 681, "y": 82, "width": 759, "height": 330})
    p.page.click("#content-code .copy-button")
    p.page.wait_for_timeout(150)
    check("Copy on the Code tab gives the script as it was written, with a note open in it", p.page.evaluate("window.__clip") == [CODE], p.page.evaluate("window.__clip"))
    s = p.select("within each soil type")
    p.ask("What is this?", "The second line of a note kept in a variable.")
    n = p.notes()
    inside = p.page.evaluate("""(() => { const note = document.querySelector('#content-code .xp-note'), mark = document.querySelector('.xp-mark[data-k="3"]').getBoundingClientRect(), next = T.lines('gap = ')[0];
      return [note.getBoundingClientRect().y >= mark.bottom - 1, note.getBoundingClientRect().bottom <= next.y + 1, document.querySelector('#content-code pre code').textContent.replace(note.textContent, '')]; })()""")
    check("a passage inside a string of several lines, which the highlighter keeps as one element: its note stands under its own line all the same, and the script reads as written",
          ["3", "within each soil type", "code", False] in n["marks"] and inside == [True, True, CODE], (inside[:2], n["marks"]))

    # what was printed
    p.tab("code_exec_results")
    s = p.select("CI [0.18, 0.66]")
    p.ask("What is CI?", "The range the difference is likely to lie in.")
    n = p.notes()
    check("a passage of what the script printed: asked about on the Results tab, its note under its line",
          p.asked()[6]["tab"] == "code_exec_results" and p.asked()[6]["passage"] == "CI [0.18, 0.66]" and ["4", "CI [0.18, 0.66]", "code_exec_results", False] in n["marks"]
          and [x["k"] for x in n["notes"]] == ["4"] and n["notes"][0]["within"] == "CODE", (p.asked()[6:], n))

    # the Answer's other version
    p.tab("answer")
    p.page.click(".simplified-summary-btn")
    p.page.wait_for_timeout(400)
    n = p.notes()
    plain_marks = [m for m in n["marks"] if m[2] == "answer"]
    s = p.select("nobody can say")
    p.ask("Why not?", "The plots on sand are few.")
    n2 = p.notes()
    p.page.click(".simplified-summary-btn")
    p.page.wait_for_timeout(400)
    n3 = p.notes()
    check("the Answer in plain language is a text of its own: the technical report's marks are not drawn on it, a passage asked about there is its own, and back in the technical report that "
          "report's marks stand again",
          plain_marks == [] and p.asked()[7]["view"] == "simplified" and p.asked()[7]["passage"] == "nobody can say" and [m for m in n2["marks"] if m[2] == "answer"] == [["5", "nobody can say", "answer", False]]
          and [m for m in n3["marks"] if m[2] == "answer"] == [["0", PHRASE, "answer", False], ["1", "the lead of regime B is clear", "answer", False]], (plain_marks, p.asked()[7:], n2["marks"], n3["marks"]))

    # the chain shown again: the page asks the server what was asked about it
    before = len(p.page.evaluate("window.__sent"))
    p.page.evaluate("loadResponseContent(responses[0])")
    p.page.wait_for_timeout(900)
    n = p.notes()
    gets = [url for url, body in p.page.evaluate("window.__sent")[before:] if url.startswith("/explain/")]
    check("the chain shown again: what was asked about it is asked of the server, and every passage of the technical report, the code and the output is marked again - after the code is highlighted "
          "afresh -, no note open",
          gets == [f"/explain/{THREAD}/{CHAIN}"] and n["notes"] == [] and sorted(m[:3] for m in n["marks"]) == sorted([["0", PHRASE, "answer"], ["1", "the lead of regime B is clear", "answer"], ["2", "groupby", "code"],
                                                                                                                 ["3", "within each soil type", "code"], ["4", "CI [0.18, 0.66]", "code_exec_results"]])
          and p.page.evaluate("document.querySelector('#content-code pre code').textContent") == CODE, (gets, n))

    # a passage the tab no longer has
    p.tab("answer")
    p.page.evaluate("(() => { const b = document.querySelector('#content-answer .markdown-content'); b.innerHTML = b.innerHTML.replace(/cannot be told apart/g, 'differ little'); })()")
    p.page.wait_for_timeout(300)
    n = p.notes()
    lost = p.page.evaluate("(() => { const l = document.querySelector('#content-answer .xp-lost'); return l ? [l === l.parentElement.lastElementChild, l.parentElement.className, l.textContent] : null; })()")
    p.page.evaluate("document.querySelector('#content-answer .xp-mark.lost').click()")
    p.page.wait_for_timeout(250)
    lost_note = p.page.evaluate("(() => { const n = document.querySelector('.xp-note'); return n ? [n.previousElementSibling.className, n.querySelectorAll('details').length] : null; })()")
    p.page.evaluate("(() => { const b = document.querySelector('#content-answer .markdown-content'); b.innerHTML = b.innerHTML.replace(/differ little/g, 'cannot be told apart'); })()")
    p.page.wait_for_timeout(300)
    n2 = p.notes()
    check("a passage the tab no longer has - the report drawn with other words: its mark stands at the tab's foot, as the words first selected, and a click opens its note there. With the words "
          "back, the mark is on them again",
          ["0", PHRASE, "answer", True] in n["marks"] and lost == [True, "markdown-content content-body", PHRASE] and lost_note == ["xp-lost", 3]
          and ["0", PHRASE, "answer", False] in n2["marks"] and p.page.evaluate("document.querySelectorAll('.xp-lost').length") == 0, (n["marks"], lost, lost_note, n2["marks"]))

    # no answer
    p.page.evaluate("""() => { window.__explain = () => Promise.resolve({ ok: false, status: 403, text: async () => JSON.stringify({ error: 'authorization_failed',
      message: 'You have used all 20 of your 20 free queries this month.' }) }); document.getElementById('summaryPopup').style.display = 'none'; }""")
    p.page.evaluate("T.scroller().scrollTop = 0")             # the note opened at the tab's foot had brought the foot into view
    p.page.wait_for_timeout(150)
    marks_before = p.notes()["marks"]
    s = p.select("Plot 2: regime C on sand")
    p.click(s["ask"])
    p.page.keyboard.type("Which plot is this?")
    p.page.click("#submitQuery")
    p.page.wait_for_timeout(400)
    n = p.notes()
    check("a question the account refuses: the page says the refusal in its words, and the question goes with its mark - the other passages stand as they did",
          "You have used all 20 of your 20 free queries this month." in n["said"] and n["marks"] == marks_before and p.sent() == [], (n["said"], n["marks"]))
    p.page.evaluate("() => { window.__explain = null; }")
    check("nothing went wrong on the page on the way", p.errors[p.offline:] == [], p.errors[p.offline:])
    p.close()

    # ---- the quote on the query box
    p = Page(browser)
    s = p.select()
    p.click(s["ask"])
    first, last = p.lines("Plot 1: regime B")[0], p.lines("Plot 3: regime A")[0]
    s = p.drag((first["x"] + 1, first["y"] + first["h"] / 2), (last["x"] + last["w"], last["y"] + last["h"] / 2))
    passage = s["selected"].strip()
    s = p.click(s["ask"])
    check("another Ask takes the first quote's place; a passage of several paragraphs is one clipped line on the box and whole under the pointer",
          s["quote"]["on"] and s["quote"]["whole"] == passage and "\n" in passage and "\n" not in s["quote"]["words"] and s["quote"]["words"].startswith("Plot 1: regime B on clay")
          and s["quote"]["clipped"] and s["quote"]["height"] < 40, s)
    p.page.evaluate("([reply, ms]) => { window.__reply = reply; window.__ms = ms; }", ["None of the three.", 0])
    p.page.keyboard.type("Which of these plots flooded?")
    p.page.keyboard.press("Control+Enter")
    p.page.wait_for_timeout(400)
    n = p.notes()
    check("... sent from the keyboard: the words go as they were selected, the passage as the tab's text has it, marked through its three paragraphs with one note under the last",
          len(p.asked()) == 1 and p.asked()[0]["quote"] == passage and p.asked()[0]["passage"] == "".join(m[1] for m in n["marks"]) and p.sent() == []
          and [m[1] for m in n["marks"]] == [l for l in passage.split("\n") if l.strip()] and len(n["notes"]) == 1 and n["notes"][0]["before"] == "P", (p.asked(), n))
    p.close()

    p = Page(browser)
    s = p.select()
    s = p.click(s["ask"])
    s = p.click(s["quote"]["remove"])
    gone = (s["quote"]["on"], s["focus"])
    p.page.keyboard.type(QUESTION)
    p.page.click("#submitQuery")
    p.page.wait_for_timeout(300)
    check("the quote's × takes it off and leaves the cursor in the box: the question typed then is one for an analysis, and goes alone",
          gone == (False, "queryInput") and [x["query"] for x in p.sent()] == [QUESTION] and p.asked() == [], (gone, p.sent(), p.asked()))
    p.close()

    p = Page(browser)
    s = p.select()
    p.click(s["ask"])
    p.page.click("#submitQuery")
    p.page.wait_for_timeout(300)
    s = p.state()
    check("a quote with no question typed is not sent, and stays on the box", p.sent() == [] and p.asked() == [] and s["quote"]["on"] and p.notes()["marks"] == [], (p.sent(), s))
    p.page.evaluate("document.getElementById('queryInput').value = 'What does the plot show?'; handleQuerySubmit({});")
    p.page.wait_for_timeout(300)
    s = p.state()
    check("a send that is not the composer's own takes the box as it always did - an analysis, without the passage - and the quote leaves: an analysis has begun, and the passage was another one's",
          [x["query"] for x in p.sent()] == ["What does the plot show?"] and p.asked() == [] and s["box_text"] == "" and not s["quote"]["on"], (p.sent(), s))
    p.close()

    # ---- a plot asked about: its chat button puts it on the query box, the question goes with its picture, the answer stands under the plot
    p = Page(browser, plots=True)
    p.tab("plot")
    cards = p.plots()
    boxes = p.page.evaluate("[...document.querySelectorAll('#content-plot .plot-container')].map(b => [b.getAttribute('data-plot-id'), b.className, b.parentElement.className, !!b.querySelector('.plot-header')])")
    check("the Plots tab: each plot is a card with its chat button; the question row a card had is gone, and nothing was asked yet. The figure the library draws stands in a box of the library's own, "
          "which carries the cards' class - as the real library's does - and is no card",
          [c["name"] for c in cards] == ["Plot 1:", "Plot 2:"] and all(c["row"] == 0 and c["note"] is None and c["count"] == "none" and c["look"][1] == "auto" for c in cards)
          and boxes == [["plot_1", "plot-container", "tab-content active", True], ["plot_2", "plot-container", "tab-content active", True], [None, "plot-container plotly", "js-plotly-plot", False]], (cards, boxes))
    s = p.click(cards[0]["button"])
    p.page.wait_for_timeout(200)
    chip = p.chip()
    check("a plot's chat button: the plot is on the query box - its name, and its picture in the quote mark's place -, the cursor in the box; nothing is sent, no bar comes up",
          chip == {"on": True, "words": "Plot 1", "picture": "data:image/png;base64," + p.pictures[0], "size": [46, 20], "mark": False, "focus": "queryInput"} and not s["on"] and p.asked() == [] and p.sent() == [], trim((chip, s["on"])))
    if SHOTS:
        p.page.screenshot(path=os.path.join(SHOTS, "plot_quote.png"), clip={"x": 47, "y": 740, "width": 634, "height": 160})
    p.page.evaluate("([reply, ms]) => { window.__reply = reply; window.__ms = ms; }", ["The bars are the mean yield of each regime. Regime `B` is the tallest.", 150])
    p.page.keyboard.type("What do the bars show?")
    p.page.click("#submitQuery")
    p.page.wait_for_timeout(450)
    live, chip = p.plots()[0], p.chip()
    p.page.wait_for_timeout(2600)
    card, other, n = p.plots()[0], p.plots()[1], p.notes()
    check("the question sent: it is asked about the plot - its place, its name, and its picture as it is on screen - and no analysis starts; the quote leaves the box. The answer is written under the "
          "plot's figure as it comes",
          p.asked() == [{"thread_id": THREAD, "chain_id": CHAIN, "tab": "plot", "view": "", "passage": "Plot 1", "at": 0, "quote": "Plot 1", "question": "What do the bars show?", "image": p.pictures[0]}]
          and p.sent() == [] and chip["on"] is False and chip["picture"] == "" and p.state()["box_text"] == ""
          and live["note"] and [(a["q"], a["open"], a["live"]) for a in live["note"]["asked"]] == [("What do the bars show?", True, True)] and 0 < len(live["note"]["asked"][0]["a"]) < 60, trim((p.asked(), chip, live)))
    check("... and stands there when it is done: in the plot's card, after the figure and the last thing in it; quiet - no box of its own, no ground; in view. The plot's button says one "
          "question; nothing is marked, and the other plot has nothing",
          card["note"]["last"] and card["note"]["after"] == "plot-content" and card["note"]["lines"] == ["0px", "0px", "rgba(0, 0, 0, 0)", "13px"] and card["note"]["box"]["y"] + card["note"]["box"]["h"] <= 900
          and [(a["q"], a["open"], a["live"], a["a"], a["blind"]) for a in card["note"]["asked"]] == [("What do the bars show?", True, False, "The bars are the mean yield of each regime. Regime B is the tallest.", None)]
          and card["count"] == '"1"' and n["marks"] == [] and other["note"] is None and other["count"] == "none", (card, other, n["marks"]))
    if SHOTS:
        p.page.mouse.move(1300, 60)
        p.page.screenshot(path=os.path.join(SHOTS, "plot_note.png"), clip={"x": 681, "y": 82, "width": 759, "height": 420})
    s = p.select("the mean yield")
    asks = s["asks"]
    p.click(s["ask"])
    p.page.wait_for_timeout(200)
    chip = p.chip()
    p.page.evaluate("window.__reply = 'Of the plots under each regime, in t/ha.'; window.__ms = 0;")
    p.page.keyboard.type("The mean of what?")
    p.page.click("#submitQuery")
    p.page.wait_for_timeout(500)
    card = p.plots()[0]
    check("words selected in what stands under a plot: the bar has Ask; they go on the query box with the plot's picture, and the question is a follow-up about the plot - sent with the picture again. "
          "Its answer joins the plot's note, the earlier question one line with no rule between the two, and the button says two",
          asks and chip["words"] == "the mean yield" and chip["picture"] == "data:image/png;base64," + p.pictures[0] and chip["mark"] is False
          and {k: v for k, v in p.asked()[1].items() if k != "question"} == {"thread_id": THREAD, "chain_id": CHAIN, "tab": "plot", "view": "", "passage": "Plot 1", "at": 0, "quote": "the mean yield", "image": p.pictures[0]}
          and [(a["q"], a["open"], a["rule"]) for a in card["note"]["asked"]] == [("What do the bars show?", False, "0px"), ("The mean of what?", True, "0px")] and card["count"] == '"2"', trim((asks, chip, p.asked()[1:], card)))
    p.page.click("#content-plot .plot-container .xp-note details[open] summary")
    p.page.evaluate("() => { document.querySelector('#content-answer .markdown-content').appendChild(document.createElement('i')); }")
    p.page.wait_for_timeout(200)
    shut = [a["open"] for a in p.plots()[0]["note"]["asked"]]
    check("a click on a question shuts it, and it stays shut when the page is looked over again - here because the Answer tab was drawn on", shut == [False, False], shut)

    # the figure the library draws: its picture is the library's, taken as the question is sent
    p.page.evaluate("(png) => { window.__shots = []; Plotly.toImage = (el, how) => { window.__shots.push([el.id, el.classList.contains('js-plotly-plot'), how]); return Promise.resolve('data:image/png;base64,' + png); }; }", p.pictures[1])
    p.click(p.plots()[1]["button"])
    p.page.wait_for_timeout(250)
    chip, before = p.chip(), len(p.page.evaluate("window.__shots"))
    p.page.evaluate("window.__reply = 'The same means, drawn by the library.'; window.__ms = 0;")
    p.page.keyboard.type("And this one?")
    p.page.click("#submitQuery")
    p.page.wait_for_timeout(500)
    cards, shots = p.plots(), p.page.evaluate("window.__shots")
    check("a figure the library draws: its picture is what the library takes of the figure - of the plot's own element, as a PNG - for the quote, and again as the question is sent; each plot has its own "
          "note, both there, and the one just asked about is brought into view",
          chip["words"] == "Plot 2" and chip["picture"] == "data:image/png;base64," + p.pictures[1] and before == 1 and shots == [["plotly-container-plot_2", True, {"format": "png"}]] * 2
          and p.asked()[2] == {"thread_id": THREAD, "chain_id": CHAIN, "tab": "plot", "view": "", "passage": "Plot 2", "at": 0, "quote": "Plot 2", "question": "And this one?", "image": p.pictures[1]}
          and [a["q"] for a in cards[1]["note"]["asked"]] == ["And this one?"] and cards[1]["count"] == '"1"' and len(cards[0]["note"]["asked"]) == 2 and cards[0]["count"] == '"2"'
          and 82 <= cards[1]["note"]["box"]["y"] and cards[1]["note"]["box"]["y"] + cards[1]["note"]["box"]["h"] <= 900, trim((chip, shots, p.asked()[2:], cards)))
    p.page.evaluate("() => { Plotly.toImage = () => Promise.reject(new Error('no canvas')); }")
    p.click(p.plots()[1]["button"])
    p.page.wait_for_timeout(250)
    chip = p.chip()
    p.page.evaluate("window.__reply = 'From the code: one bar for each regime.'; window.__ms = 0;")
    p.page.keyboard.type("How many bars?")
    p.page.click("#submitQuery")
    p.page.wait_for_timeout(500)
    last = p.plots()[1]["note"]["asked"][-1]
    check("a plot whose picture cannot be taken is quoted by its name alone, beside the quote mark, and asked about without a picture; the answer written without it says so under itself, in small letters",
          chip["words"] == "Plot 2" and chip["picture"] == "" and chip["mark"] is True and p.asked()[3]["image"] is None and p.asked()[3]["passage"] == "Plot 2"
          and (last["q"], last["a"], last["blind"]) == ("How many bars?", "From the code: one bar for each regime.", ["Answered without the picture.", "12px"]) and p.plots()[1]["count"] == '"2"', trim((chip, p.asked()[3], last)))

    # the chain shown again: the plots are drawn anew from the chain's copy, and what was asked about them is the server's
    p.page.evaluate("loadResponseContent(responses[0]); activateTab('plot');")
    p.page.wait_for_timeout(900)
    again = p.plots()
    p.click(again[0]["button"])
    p.page.wait_for_timeout(200)
    chip = p.chip()
    p.click(p.state()["quote"]["remove"])
    off = p.chip()
    check("the chain shown again: its plots are drawn anew and what was asked about each stands under it again, the newest question open, the counts on the buttons; a button still quotes its plot. "
          "The quote's × takes the plot off the box, its picture with it",
          [c["name"] for c in again] == ["Plot 1:", "Plot 2:"] and [[(a["q"], a["open"]) for a in c["note"]["asked"]] for c in again]
          == [[("What do the bars show?", False), ("The mean of what?", True)], [("And this one?", False), ("How many bars?", True)]] and [c["count"] for c in again] == ['"2"', '"2"']
          and again[1]["note"]["asked"][1]["blind"] == ["Answered without the picture.", "12px"] and chip["words"] == "Plot 1" and chip["picture"].endswith(p.pictures[0])
          and (off["on"], off["picture"], off["focus"]) == (False, "", "queryInput"), trim((again, chip, off)))
    p.page.keyboard.type("Draw the bars side by side")
    p.page.click("#submitQuery")
    p.page.wait_for_timeout(300)
    check("with the plot off the box, a question typed is one for an analysis - to change a plot, say - and goes alone: no picture rides with an analysis",
          [sorted(x) for x in p.sent()] == [["chain_id", "max_investigations", "mode", "query", "thread_id"]] and p.sent()[0]["query"] == "Draw the bars side by side" and len(p.asked()) == 4, p.sent())
    check("nothing went wrong on the page with the plots", p.errors[p.offline:] == [], p.errors[p.offline:])
    p.close()

    p = Page(browser, plots=True)
    p.tab("plot")
    p.page.evaluate("queryRunning = true")
    s = p.click(p.plots()[0]["button"])
    p.page.wait_for_timeout(200)
    busy = (p.chip()["on"], p.notes()["said"])
    p.page.evaluate("queryRunning = false; document.body.classList.add('composer-locked')")
    look = p.plots()[0]["look"]
    p.click(p.plots()[0]["button"])
    p.page.wait_for_timeout(200)
    held = p.chip()["on"]
    p.page.evaluate("document.body.classList.remove('composer-locked')")
    p.click(p.plots()[0]["button"])
    p.page.wait_for_timeout(200)
    check("while an analysis runs a plot is not quoted, and the page says why; while the query box is held - a routine's run on screen, the Pathfinder replying - a plot's button is greyed and takes no "
          "press; otherwise it quotes its plot",
          busy == (False, "System MessageA plot can be asked about once its analysis has finished.") and look == ["0.4", "none"] and held is False and p.chip()["words"] == "Plot 1" and p.asked() == [], trim((busy, look, held, p.chip())))
    check("nothing went wrong on this page", p.errors[p.offline:] == [], p.errors[p.offline:])
    p.close()

    p = Page(browser)
    p.page.evaluate("() => { window.__framed = []; window.ArchitectUI.isOn = () => true; window.ArchitectUI.open = q => { window.__framed.push(q); }; }")
    s = p.select()
    p.ask(QUESTION, "The range crosses zero.")
    s, n = p.state(), p.notes()
    check("with the Pathfinder on, a question about a passage is still explained where the passage stands: no brief opens, no analysis starts",
          p.page.evaluate("window.__framed") == [] and p.sent() == [] and len(p.asked()) == 1 and s["box_text"] == "" and not s["quote"]["on"] and n["marks"] == [["0", PHRASE, "answer", False]]
          and n["notes"][0]["asked"][0]["a"] == "The range crosses zero.", (p.page.evaluate("window.__framed"), s, n))
    s = p.select("Plot 2: regime C on sand")
    p.click(s["ask"])
    quoted = p.state()["quote"]["on"]
    p.page.evaluate("responses.push({ chain_id: 8, thread_id: 3, status: 'running', queryText: 'Another question', tabContent: '', contentOutput: '', streamOutput: '', taskContents: {} }); "
                    "currentResponseIndex = responses.length - 1; document.querySelector('#content-answer .markdown-content').insertAdjacentHTML('beforeend', '<p>a new analysis writes here</p>');")
    p.page.wait_for_timeout(300)
    s, n = p.state(), p.notes()
    check("another analysis on screen: the quote taken from the first leaves the query box, and none of the first one's marks is drawn", quoted and not s["quote"]["on"] and n["marks"] == [] and n["notes"] == [], (quoted, s, n))
    p.close()

    p = Page(browser)
    p.page.click("#collapseButton")
    p.page.wait_for_timeout(400)
    folded = p.state()["folded"]
    s = p.select()
    s = p.click(s["ask"])
    p.page.wait_for_timeout(400)
    s = p.state()
    check("the left pane folded away: Ask opens it, with the quote on the box and the cursor there",
          folded and not s["folded"] and s["quote"]["on"] and s["focus"] == "queryInput" and p.page.evaluate("document.getElementById('queryInput').getBoundingClientRect().width") > 200, s)
    p.click(s["quote"]["remove"])
    p.page.evaluate("document.body.classList.add('composer-locked')")
    s = p.select()
    look = p.page.evaluate("(() => { const c = getComputedStyle(document.querySelector('.selection-bar .ask')); return [c.opacity, c.pointerEvents]; })()")
    held = p.click(s["ask"])
    copies = len(p.page.evaluate("window.__copies"))
    p.click(held["copy"])
    check("the query box held (a run's view, the Pathfinder replying): Ask is greyed and takes no press, Copy works",
          s["on"] and look == ["0.4", "none"] and not held["quote"]["on"] and held["on"] and len(p.page.evaluate("window.__copies")) == copies + 1, (look, held))
    check("nothing went wrong on this page either", p.errors[p.offline:] == [], p.errors[p.offline:])
    p.close()

    # ---- Edit (0390): the part of the report a selection begins in, changed by hand where it stands (edit.js)
    p = Page(browser)
    PARAGRAPH = f"Regime B gave the highest yield in this trial. Its lead over regime A is clear on loam and on clay; {PHRASE}."
    p.select()
    p.page.click(".selection-bar .edit")
    p.page.wait_for_selector("#content-answer .xp-edit textarea", timeout=5000)
    p.page.wait_for_timeout(200)
    e, s = p.page.evaluate("T.edit()"), p.state()
    read = [url for url, _ in p.page.evaluate("window.__sent") if url.startswith("/report")]
    check("Edit on the bar (0390): the paragraph the selection begins in is open where it stood - aside, its box in its place, as tall as its text - holding the paragraph as it was "
          "written; the words selected are selected in the box and the cursor is there; Save and Cancel stand under it; the bar is gone. The page read the report from the server, once",
          e["box"] is not None and e["box"]["text"] == PARAGRAPH and e["box"]["selected"] == PHRASE and e["box"]["focus"] and e["box"]["aside"] and e["box"]["fits"]
          and e["box"]["words"] == ["Save", "Cancel"] and e["first"] == ["H1", "P aside", "FORM", "P"] and not s["on"] and read == [f"/report/{THREAD}/{CHAIN}"], (e, s["on"], read))
    BY_HAND = "on sand the gap is 12 % either way"
    p.page.evaluate("window.__checked = 'CHECK: 1 number(s) in this report were not printed by any cell (12). Treat them as unverified.'")
    p.page.keyboard.type(BY_HAND)                              # typed over the words selected
    p.page.click("#content-answer .xp-edit button[type=submit]")
    p.page.wait_for_selector("#content-answer .answer-edited", timeout=5000)
    p.page.wait_for_timeout(300)
    e = p.page.evaluate("T.edit()")
    posted = [body for url, body in p.page.evaluate("window.__sent") if url == "/report/edit"]
    check("... typing replaces the words selected. Save sends the report whole - its other parts as they are, the paragraph as typed - with the stamp of the report read; the tab is drawn "
          "from what the server keeps: the paragraph as typed, the guards' line quoted under the report, no box, and over the report the day it was edited",
          len(posted) == 1 and posted[0] == {"thread_id": THREAD, "chain_id": CHAIN, "version": "technical", "text": ANSWER.replace(PHRASE, BY_HAND), "as_of": None}
          and e["box"] is None and BY_HAND in e["text"] and PHRASE not in e["text"] and e["quotes"] == ["CHECK: 1 number(s) in this report were not printed by any cell (12). Treat them as unverified."]
          and e["edited"].startswith("Edited ") and e["first"] == ["H1", "P", "P", "OL"], (posted[0]["text"][:200] if posted else None, e["edited"], e["quotes"], e["first"]))
    p.elsewhere()
    p.page.evaluate("document.querySelector('#content-answer .markdown-content > blockquote').scrollIntoView({ block: 'center' })")      # the line stands under the report, far down the tab
    p.page.wait_for_timeout(200)
    s = p.select("this report were not printed")
    quoted = [s["on"], s["edits"]]
    p.elsewhere()
    p.page.evaluate("T.scroller().scrollTop = 0")
    p.page.wait_for_timeout(200)
    p.select("gave the highest")
    p.page.click(".selection-bar .edit")
    p.page.wait_for_selector("#content-answer .xp-edit textarea", timeout=5000)
    again = p.page.evaluate("T.edit()")["box"]
    p.page.keyboard.type("typed and left")
    p.page.keyboard.press("Escape")
    p.page.wait_for_timeout(200)
    left = p.page.evaluate("T.edit()")
    p.tab("code")
    s = p.select("groupby")
    in_code = [s["on"], s["edits"]]
    check("... a line the guards put under the report is not the person's to change: the bar there has no Edit. Edit again opens the paragraph as it now reads, with no reading of the "
          "server; Escape leaves it as it was, and nothing is sent. In the Code tab the bar has no Edit: only the report is changed by hand",
          quoted == [True, False] and again is not None and again["text"] == PARAGRAPH.replace(PHRASE, BY_HAND) and again["selected"] == "gave the highest" and left["box"] is None
          and "typed and left" not in left["text"] and left["first"] == ["H1", "P", "P", "OL"] and in_code == [True, False]
          and len([1 for url, _ in p.page.evaluate("window.__sent") if url.startswith("/report")]) == 2, (quoted, again, left["first"], in_code))
    check("nothing went wrong on this page either", p.errors[p.offline:] == [], p.errors[p.offline:])
    p.close()

    # ---- the wrinkles of a selection made by hand (0391), in the Answer tab
    p = Page(browser)
    mid = lambda b: b["y"] + b["h"] / 2                        # noqa: E731
    title, para = p.page.evaluate("T.ends('#content-answer .markdown-content > h1')"), p.page.evaluate("T.ends('#content-answer .markdown-content > p')")
    end = (para["last"]["x"] + para["last"]["w"] - 1, mid(para["last"]))
    opened = []                                                # the paragraph under the title selected from its last letter to its first, the pointer let go one line too high
    for where, to in (("beside the title's words", (title["last"]["x"] + title["last"]["w"] + 120, mid(title["last"]))), ("on the title's first letter", (title["first"]["x"] + 1, mid(title["first"])))):
        s = p.drag(end, to)
        p.press("edit", "#content-answer .xp-edit textarea")
        e = p.page.evaluate("T.edit()")
        opened.append((where, s["on"], s["edits"], " ".join(s["selected"].split()), e["box"] and e["box"]["text"], e["first"]))
        p.page.keyboard.press("Escape")
        p.page.wait_for_timeout(200)
    check("a paragraph selected from its last letter to its first, the pointer let go on the line above (0391): the selection then begins at the end of the title - or takes the title "
          "whole - and Edit opened the title, which is where the selection began. Edit opens the text the selection is mostly in: the paragraph",
          [o[1:3] for o in opened] == [(True, True)] * 2 and opened[0][3] == PARAGRAPH and opened[1][3] == title["text"] + " " + PARAGRAPH
          and [o[4] for o in opened] == [PARAGRAPH] * 2 and [o[5] for o in opened] == [["H1", "P aside", "FORM", "P"]] * 2, opened)
    first = p.select()
    again = p.select()                                         # the same words a second time: the press lands on what is selected
    words = p.lines(PHRASE)
    part = p.drag((words[0]["x"] + 60, mid(words[0])), (words[-1]["x"] + words[-1]["w"] - 1, mid(words[-1])))      # ... and from the middle of what is selected to its end
    check("the same words selected a second time (0391): the press lands on what is selected, which the browser takes for the start of dragging the text away - nothing was selected, "
          "and no bar came. A press where text is selected lets go of what is selected: the words are selected anew, and so is a part of them, with the bar each time",
          first["on"] and again["on"] and again["selected"] == PHRASE and part["on"] and 0 < len(part["selected"]) < len(PHRASE) and PHRASE.endswith(part["selected"]), (first["on"], again, part))
    p.page.mouse.click(1300, 60)                               # a click on the tab strip: nothing selected
    s = p.select()
    p.page.mouse.move(1300, 500)                               # the pointer over the tab's text, away from the bar
    p.page.mouse.wheel(0, 40)
    p.page.wait_for_timeout(250)
    a = p.state()
    p.page.mouse.move(a["bar"]["x"] + a["bar"]["w"] / 2, a["bar"]["y"] + a["bar"]["h"] / 2)      # ... and over the bar
    p.page.mouse.wheel(0, 30)
    p.page.wait_for_timeout(250)
    b = p.state()
    moved = [round(s["box"]["y"] - a["box"]["y"]), round(s["bar"]["y"] - a["bar"]["y"]), round(a["box"]["y"] - b["box"]["y"]), round(a["bar"]["y"] - b["bar"]["y"]), p.page.evaluate("T.scroller().scrollTop")]
    check("the wheel turned with a selection made (0391): the text scrolls and the bar stays beside the selection. Turned over the bar itself - which lies over the text and is no part "
          "of it - it scrolls the text all the same", a["on"] and b["on"] and b["selected"] == PHRASE and moved == [40, 40, 30, 30, 70], (moved, a["on"], b["on"]))
    check("nothing went wrong on this page either", p.errors[p.offline:] == [], p.errors[p.offline:])
    p.close()

    # ---- ... and in the dialog of a thread's synthesis: a document of five sections, a figure under the first
    p = Page(browser)
    p.page.evaluate("([doc, picture]) => { window.__figures = { '7:1': { png: 'data:image/png;base64,' + picture } }; SynthesisUI.records[String(currentData.thread_id)] = { record: { document: doc } }; SynthesisUI.open(); }",
                    [SYNTHESIS, p.page.evaluate(DRAW, 200)])
    p.page.wait_for_function("() => { const i = document.querySelector('#synthesisModal .sy-doc .sy-fig .pl img'); return i && i.complete && i.naturalWidth > 0; }", timeout=10000)
    HEADING, BLOCK = "#synthesisModal .sy-doc h2[data-part='heading'][data-sec='1']", "#synthesisModal .sy-doc [data-part='section'][data-sec='1'][data-block='0'] p"
    NEXT = "#synthesisModal .sy-doc [data-part='section'][data-sec='1'][data-block='1'] p"
    dialog = lambda: p.page.evaluate("T.dialog()")             # noqa: E731
    at = lambda sel: p.page.evaluate("s => T.ends(s)", sel)    # noqa: E731
    p.page.evaluate("s => document.querySelector(s).scrollIntoView({ block: 'center' })", BLOCK)      # the second section's first paragraph, under the figure, in the middle of the dialog
    p.page.wait_for_timeout(300)
    head, block, start = at(HEADING), at(BLOCK), dialog()
    same_picture = lambda: p.page.evaluate("() => (document.querySelector('#synthesisModal .sy-doc .sy-fig .pl img') || {}).mine === true")      # noqa: E731
    p.page.evaluate("() => { document.querySelector('#synthesisModal .sy-doc .sy-fig .pl img').mine = true; }")      # the figure's picture as it stands on screen, told by a mark of the suite's own
    s = p.drag((block["last"]["x"] + block["last"]["w"] - 1, mid(block["last"])), (head["last"]["x"] + head["last"]["w"] + 120, mid(head["last"])))
    p.press("edit", "#synthesisModal .xp-edit textarea")
    d, pictures = dialog(), [same_picture()]
    p.page.keyboard.press("Escape")
    p.page.wait_for_timeout(400)
    back = at(BLOCK)
    pictures.append(same_picture())
    check("in the synthesis's document (0391): a paragraph selected from its last letter to its first, the pointer let go beside the heading above - Edit opens the paragraph, not the "
          "heading",
          start["open"] and start["top"] > 100 and s["on"] and s["edits"] and " ".join(s["selected"].split()) == block["text"] and d["box"] is not None and d["box"]["text"] == SYNTHESIS["sections"][1]["text"].split("\n\n")[0],
          (start, s["on"], s["edits"], s["selected"][:60], d))
    check("... and the document stays where it is (0391): the box stands where the paragraph stood, the document is scrolled as it was, and after Escape the paragraph stands where "
          "it did. The figure above it keeps its picture, the one that stood there: made anew it came a moment later, and the document jumped by the figure's height",
          d["box"] is not None and abs(d["box"]["y"] - round(block["box"]["y"])) <= 2 and d["top"] == start["top"] and abs(back["box"]["y"] - block["box"]["y"]) <= 2 and dialog()["top"] == start["top"]
          and pictures == [True, True], (round(block["box"]["y"]), d, round(back["box"]["y"]), dialog()["top"], pictures))
    forward = lambda b: p.drag((b["first"]["x"] + 1, mid(b["first"])), (b["last"]["x"] + b["last"]["w"] - 1, mid(b["last"])))      # noqa: E731
    one, two = forward(at(BLOCK)), forward(at(BLOCK))          # the paragraph selected from its first letter to its last; and again, the press on what is selected
    check("... the same paragraph selected twice: selected each time, with the bar", one["on"] and two["on"] and " ".join(two["selected"].split()) == block["text"], (one["on"], two["on"], two["selected"][:60]))
    if not two["on"]:                                          # (said above: the paragraph selected afresh, so that the rest is tried)
        p.page.mouse.click(*p.page.evaluate("T.at('#synthesisModal .sy-head', 40)"))
        forward(at(BLOCK))
    p.press("ask", "#synthesisModal .xp-ask input")            # Ask: the line under the paragraph, the cursor in it - and nothing is typed
    asked, below = dialog(), at(NEXT)
    s = forward(below)                                         # the next paragraph selected: the press takes the cursor out of the line
    after, still = dialog(), at(NEXT)
    p.press("ask", "#synthesisModal .xp-ask input")
    moved = dialog()
    check("Ask pressed and nothing typed, then the paragraph below selected (0391): the press took the cursor from the line, the line went, and the dialog was drawn again under the "
          "press - nothing was selected. The dialog is not drawn under a press: the paragraph stays where it is and is selected, with the bar, and the line stays until something is done "
          "- Ask on the new selection moves it there",
          asked["line"] is not None and asked["line"]["focus"] and asked["line"]["under"] == block["text"] and s["on"] and s["edits"] and " ".join(s["selected"].split()) == below["text"]
          and abs(still["box"]["y"] - below["box"]["y"]) <= 1 and after["line"] is not None and after["line"]["under"] == block["text"]
          and moved["line"] is not None and moved["line"]["under"] == below["text"] and moved["line"]["lines"] == 1 and moved["line"]["focus"], (asked, s["on"], s["selected"][:60], after, moved))
    entry = p.page.evaluate("() => { const b = [...document.querySelectorAll('#synthesisModal [data-act=\"toc\"]')].pop().getBoundingClientRect(); return [b.x + b.width / 2, b.y + b.height / 2]; }")
    if moved["line"] is None:                                  # (said above: a line opened afresh, so that the rest is tried)
        p.page.mouse.click(*p.page.evaluate("T.at('#synthesisModal .sy-head', 40)"))
        forward(at(NEXT))
        p.press("ask", "#synthesisModal .xp-ask input")
    was = dialog()["top"]
    p.page.mouse.click(*entry)                                 # the line still open with nothing typed: an entry of the contents clicked
    p.page.wait_for_timeout(1200)
    gone = dialog()
    check("... and a button pressed while such a line is open does what it does at the first press (0391): an entry of the contents brings its part into view. Until then the press was "
          "lost - the dialog was drawn again under it", gone["open"] and gone["top"] != was, (was, gone))
    p.page.evaluate("s => document.querySelector(s).scrollIntoView({ block: 'center' })", BLOCK)
    p.page.wait_for_timeout(300)
    block = at(BLOCK)
    panel = p.page.evaluate("() => { const b = document.querySelector('#synthesisModal > *').getBoundingClientRect(); return [b.x, b.y, b.right, b.bottom]; }")
    s = p.drag((block["first"]["x"] + 1, mid(block["first"])), (panel[2] + 14, mid(block["last"])))      # the pointer let go on the page behind the dialog
    out = dialog()
    p.page.mouse.click(panel[2] + 14, 450)                     # a click on the page behind
    p.page.wait_for_timeout(300)
    check("text selected to the dialog's edge, the pointer let go on the page behind (0391): the dialog stays - it was shut -, and the paragraph is selected, with the bar. A click on "
          "the page behind shuts it as before", panel[2] + 14 < 1440 and out["open"] and s["on"] and " ".join(s["selected"].split()) == block["text"] and not dialog()["open"], (panel, out, s["on"], s["selected"][:60], dialog()))
    check("nothing went wrong on this page either", p.errors[p.offline:] == [], p.errors[p.offline:])
    p.close()
    browser.close()

n_fail = sum(1 for _, ok in results if not ok)
print(f"\n{len(results) - n_fail} passed, {n_fail} failed")
sys.exit(1 if n_fail else 0)
