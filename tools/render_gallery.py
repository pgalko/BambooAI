"""Render the interface in its main states to a folder, and compare two folders pixel by pixel.
The guard for changes that must not be visible (the CSS fold): render before, render after, diff.

  python3 tools/render_gallery.py --out /tmp/gallery_before
  python3 tools/render_gallery.py --out /tmp/gallery_after --compare /tmp/gallery_before
"""
import argparse, json, os, re, sys, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('rp', os.path.join(HERE, 'render_page.py')); rp = importlib.util.module_from_spec(spec); spec.loader.exec_module(rp)
FILL = open(os.path.join(HERE, 'fixtures', 'fill_page.js')).read() if os.path.exists(os.path.join(HERE, 'fixtures', 'fill_page.js')) else ''
ARCHITECT = open(os.path.join(HERE, 'fixtures', 'architect.js')).read()       # the Pathfinder's states (2026-11-15): an invented brief and a report against it
DAGRE = open(os.path.join(HERE, 'fixtures', 'dagre_stub.js')).read()             # the maps' layout library, as the harness has it: here the library's address is not reached (2026-11-19, the map of a brief's conversation)
PLOTLY = open(os.path.join(HERE, 'stack', 'browser', 'libs_stub_plotly.js')).read()      # the stack's stand-in for Plotly: here the library's address is not reached (2026-11-18, the drafts of the figures)
PILLS = "const c=document.getElementById('datasetStatusPillsContainer'); c.innerHTML='<div class=\"dataset-status-pill primary-dataset-pill success\"><span class=\"dataset-pill-content clickable-pill-content\"><span>Primary (mtbuller_climate.csv)</span></span><span class=\"dataset-pill-remove-icon\"><svg viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\"><line x1=\"5\" y1=\"12\" x2=\"19\" y2=\"12\"/></svg></span></div><div class=\"dataset-status-pill auxiliary-dataset-pill success\"><span class=\"dataset-pill-content clickable-pill-content\"><span>Auxiliary (wellness.csv)</span></span></div>';"
# the analysis on the page is a finished one - a chain of a thread, its run over: its passages can be asked about (explain.js)
FINISHED = "if (!document.querySelector('.selection-bar')) { SelectionUI.initialize(); ExplainUI.initialize(); SimplifyUI.initialize(); } responses.push({ chain_id: 7, thread_id: 3 }); currentResponseIndex = responses.length - 1; "
# a passage of the answer selected as the mouse selects it: pressed in the content pane, with the first paragraph marked
SELECT = ("activateTab('answer'); " + FINISHED + "const p = document.querySelector('#content-answer p'), r = document.createRange(), b = p.getBoundingClientRect(); r.selectNodeContents(p); "
          "p.dispatchEvent(new MouseEvent('mousedown', { bubbles: true })); getSelection().removeAllRanges(); getSelection().addRange(r); ")
# what was asked about the analysis, as the server keeps it (tools/fixtures/explain.json): its passages marked, then a click on one.
# The answers are Markdown: the stand-in for the library that renders it, whose address is not reached here
MARKED = open(os.path.join(HERE, 'fixtures', 'marked_stub.js')).read()
# the synthesis of a thread (2026-11-29, docs/SYNTHESIS_DESIGN.md): a thread of six chains and its synthesis (tools/fixtures/synthesis.js, synthesis.json)
SYNTHESIS = open(os.path.join(HERE, 'fixtures', 'synthesis.js')).read()
# a report changed by hand in the Answer tab (0390): the report as the server keeps it (tools/fixtures/edit.js, edit.json)
EDIT = open(os.path.join(HERE, 'fixtures', 'edit.js')).read()
ASKED = (MARKED + "activateTab('%s'); " + FINISHED
         + "ExplainUI.restore(responses[currentResponseIndex]); setTimeout(() => document.querySelector('#content-%s .xp-mark').click(), 400);")
# a plot of the analysis, drawn by the page's own function - a figure the library's stand-in draws - with what was asked about it
WINTERS = [1.24, 1.47, 0.66, 0.62, 1.31, 1.02, 0.83, 1.62, 1.55, 0.82, 1.13, 1.29, 0.55, 0.74, 1.48, 1.14, 0.99, 1.67, 1.39,
           0.65, 1.05, 1.2, 0.58, 0.95, 1.66, 1.2, 1.03, 1.6, 1.16, 0.51, 1.05, 1.23, 0.7, 1.19, 1.77, 1.14, 0.97, 1.46]
FIGURE = json.dumps({"data": [{"type": "scatter", "mode": "lines", "name": "winter mean, \u00b0C", "x": list(range(1987, 2025)), "y": WINTERS}],
                     "layout": {"title": {"text": "Winter mean temperature, 38 winters"}}})
PLOT = (PLOTLY + MARKED + "createOrUpdateTab('plot', %s, 'plot_1', 'json'); activateTab('plot'); " % json.dumps(FIGURE) + FINISHED
        + "setTimeout(() => ExplainUI.restore(responses[currentResponseIndex]), 300);")
# the Answer tab's buttons, as the page puts them where an answer is drawn: PDF, and before it the plain version's (simplify.js, 2026-11-28)
BUTTONS = "activateTab('answer'); const a=document.getElementById('content-answer'); a.insertAdjacentHTML('afterbegin','<h3 class=\"answer-tab-anchor\"></h3>'); addPDFExportButton(a); SimplifyUI.dress(a); "
# the code trace of the finished analysis, as its route answers (2026-11-28): the trace is the code map suite's own view of a field trial - its cells, a
# failed attempt, the figures cell - and beside it the steps in plain words (tools/fixtures/trace.json), as a model wrote them when the chain ended
def trace_answer(root):
    view = json.load(open(os.path.join(root, 'tests', 'analyst', 'fixtures', 'codemap', 'expected', 'viewmodel.json')))['trial']
    view.update(chain_id='7', id='7', path=['7'], pathTitles={'7': view['title']}, titles={'7': view['title']})
    return {'/code_map/': {'thread_id': '3', 'chain_id': '7', 'built': 'end', 'map': view, 'plain': json.load(open(os.path.join(HERE, 'fixtures', 'trace.json')))}}
# the prompt dialog's invented turn (0422): what the seat wrote back, and - for the state with its tokens (0423) - what it thought
PROMPT_THINKING = 'The unadjusted table favours B, but the clay plots are mostly in B. I should compare within soil.\nMean or median? Two clay plots look extreme, so the median is safer.'
PROMPT_REPLY = ('###STEP###\nYield differs by soil type, so I compare the regimes within each soil before pooling.\n###NOTE###\n- Data: 36 plots, 3 regimes (A, B, C), 2 soils\n'
                '- Next: yield by regime within soil\n###ACTION###\n```python\nby = df.groupby([\'soil\', \'regime\'])[\'yield_t_ha\']\ntable = by.median().unstack()\n'
                'for soil in table.index:\n    print(soil, table.loc[soil].round(2).to_dict())\n```')
PROMPT_UNSURE = {' favours': (0.64, [[' puts', 0.14], [' shows', 0.09]]), ' mostly': (0.47, [[' all', 0.22], [' over', 0.11]]), 'Mean': (0.58, [['Should', 0.17], ['Use', 0.09]]),
                 ' Two': (0.44, [[' Three', 0.27], [' A', 0.10]]), ' median': (0.41, [[' mean', 0.37], [' trimmed', 0.09]]), ' safer.': (0.52, [[' better.', 0.31], [' more', 0.08]]),
                 ' compare': (0.71, [[' look', 0.12], [' split', 0.08]]), ' pooling.': (0.66, [[' comparing.', 0.15], [' any', 0.07]])}


def prompt_tokens():
    """That turn's tokens as the dialog's route gives them: the thinking and the reply word by word - a line's end a token of its own -, each sure but for the few of
    PROMPT_UNSURE, which name the choices the model had."""
    def run(text, seed):
        made = []
        for k, word in enumerate(re.findall(r'\n| ?[^ \n]+| +', text)):
            share, others = PROMPT_UNSURE.get(word, (round(0.9 + ((k * 37 + seed) % 10) / 100, 2), []))
            made.append([word, share, [[word, share]] + others])
        return made
    return {'thinking': run(PROMPT_THINKING, 3), 'reply': run(PROMPT_REPLY, 7), 'whole': True}


def prompt_started():
    """That turn's tokens for a reply that had a start (0425): its thinking up to ' mostly' kept from the reply it went on from, ' all' chosen there by hand in place
    of it, the rest written after."""
    tokens = prompt_tokens()
    at = next(k for k, t in enumerate(tokens['thinking']) if t[0] == ' mostly')
    tokens['thinking'] = [t + ['kept'] for t in tokens['thinking'][:at]] + [[' all', 0.22, tokens['thinking'][at][2], 'chosen']] + [t + [''] for t in tokens['thinking'][at + 1:]]
    tokens['reply'] = [t + [''] for t in tokens['reply']]
    return tokens


# the page asks the dialog's route, and the answer comes with the turn's tokens
PROMPT_TOKENS = ("{ const asks = window.authService.fetch.bind(window.authService); window.authService.fetch = async (url, how) => { const r = await asks(url, how);"
                 " if (!String(url).includes('/api/agent-instructions/')) return r; const d = await r.json(); d.tokens = %s; return new Response(JSON.stringify(d)); }; } "
                 % json.dumps(prompt_tokens()))
# ... and with the tokens of a reply that had a start, a choice of which the page may offer to go on from
PROMPT_STARTED = PROMPT_TOKENS.replace("d.tokens = %s;" % json.dumps(prompt_tokens()), "d.tokens = %s; d.mark = 'abc123abc123'; d.branch = true;" % json.dumps(prompt_started()))
STATES = {
    'page_answer': BUTTONS,                              # a finished analysis: Simplify beside PDF - its plain version is written when asked for
    # Simplify pressed (tools/fixtures/simplify.json answers): the plain version shown, the button now Technical, the call's card in the left pane and the run's cost raised
    'simplified': MARKED + FINISHED + "Object.assign(currentData, { chain_id: 7, thread_id: 3 }); " + BUTTONS
                  + "currentData.technicalAnswer = a.querySelector('.content-body').outerHTML; document.querySelector('.simplified-summary-btn').click();",
    'trace_steps': FINISHED + "CodeMapUI.open(7);",      # the code trace, its steps in plain words: what each did, what it showed, above what it recorded
    'page_data': "activateTab('dataframe');",
    'gear': "document.querySelector('.rail .settings-button').focus();",
    'composer_adaptive': "setMode('adaptive'); document.getElementById('queryInput').value='How does the warming trend compare?';",
    'composer_running': "setMode('deep'); document.getElementById('submitQuery').classList.add('query-running'); document.getElementById('saveButton').style.display='block';",
    'collapsed': "document.getElementById('collapseButton').click();",
    # asking about a selection (selection.js, 2026-11-27): the bar beside selected text, then the quote Ask puts on the query box
    'select_bar': SELECT + "p.dispatchEvent(new MouseEvent('mouseup', { bubbles: true, clientX: b.left + 120, clientY: b.top + 6 }));",
    'composer_quote': SELECT + "p.dispatchEvent(new MouseEvent('mouseup', { bubbles: true, clientX: b.left + 120, clientY: b.top + 6 })); setTimeout(() => document.querySelector('.selection-bar .ask').click(), 100);",
    # a passage explained (explain.js, 2026-11-27): the passage marked, its note under it - an earlier question one line, the newest open; and a note in the code
    'explain_note': ASKED % ('answer', 'answer'),
    'explain_code': ASKED % ('code', 'code'),
    'explain_plot': PLOT,                                # a plot asked about (2026-11-28): the questions under its figure, in its card; the count on its button
    'answer_editing': MARKED + EDIT + "galleryEdit.editing();",       # a part of the report being changed by hand (0390): its box where the paragraph stood
    'answer_edited': MARKED + EDIT + "galleryEdit.edited();",         # ... and changed: the tab says when, the line under the report names a number typed by hand
    'dlg_account': "showSubscriptionModal(false);",
    'dlg_usage': "UsageUI.open();",                      # the dialog over tools/fixtures/usage.json (2026-10-31)
    'dlg_usage_analyses': "UsageUI.open(); setTimeout(()=>{ document.querySelector('.us-tabs [data-tab=analyses]').click(); setTimeout(()=>{ const it=document.querySelector('.us-list .it'); it && it.click(); }, 200); }, 300);",
    'dlg_workflows': "WorkflowModal.open();",
    'dlg_dataset': "document.getElementById('datasetManagerPill').click(); setTimeout(()=>{ const it=document.querySelector('#primaryDatasetList .dataset-item'); it && it.click(); }, 700);",
    'dlg_dataset_training': "window.TRAINING_MODE = true; document.getElementById('datasetManagerPill').click(); setTimeout(()=>{ document.getElementById('trainingLockName').value = 'field-trial-2026'; }, 700);",     # training mode's group (0410)
    # ... and its answer to a press, as plain text (0416): the page's own action, with the route's refusal of a name in use
    'dlg_dataset_training_refused': "window.TRAINING_MODE = true; document.getElementById('datasetManagerPill').click(); setTimeout(()=>{ const asks = window.authService.fetch.bind(window.authService);"
                                    " window.authService.fetch = (url, how) => String(url).includes('/training/lock') ? Promise.resolve(new Response(JSON.stringify({ message:"
                                    " 'A dataset named field-trial-6-seasons is locked already, and a dataset is never changed. Lock under another name.' }), { status: 400 })) : asks(url, how);"
                                    " document.getElementById('trainingLockName').value = 'field-trial-6-seasons'; document.getElementById('trainingLockButton').click(); }, 700);",
    'dlg_sweatstack': "document.getElementById('sweatstackModal').style.display='flex'; document.getElementById('users-selection').innerHTML='<label class=\"user-option\"><input type=\"checkbox\" checked><svg class=\"check-icon\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"3\"><polyline points=\"20 6 9 17 4 12\"></polyline></svg><span>Athlete A</span></label><label class=\"user-option\"><input type=\"checkbox\"><svg class=\"check-icon\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"3\"><polyline points=\"20 6 9 17 4 12\"></polyline></svg><span>Athlete B</span></label>';",
    'dlg_intervals': "showIntervalsModal(); document.getElementById('intervalsStartDate').value='2025-10-18'; document.getElementById('intervalsEndDate').value='2026-10-16';",     # the load dialogs' shared grammar (2026-10-16)
    'dlg_endura': "document.getElementById('enduraModal').style.display='flex'; document.getElementById('enduraRaceSelect').innerHTML='<option>Spring classic 2026</option>';",
    'dlg_intervals_cfg': "document.getElementById('intervalsConfigModal').style.display='flex';",
    'dlg_prompt': "showAgentInstructions('Analyst', 7, 6);",      # the prompt dialog (0422): a call's prompt, and what the seat wrote back
    # ... and of a call whose tokens the token view kept (0423): the strip, the thinking and the reply in colour, a token's choices open
    'dlg_prompt_tokens': PROMPT_TOKENS + "showAgentInstructions('Analyst', 7, 6); setTimeout(() => { const t = [...document.querySelectorAll('#thinkingInstructions .tk')].filter(x => x.textContent === ' median').pop(); if (t) t.click(); }, 500);",
    # ... and of a reply that had a start (0425): its kept tokens underlined, the chosen one ringed, the strip's line, and a token's choices with their Branch buttons
    'dlg_prompt_started': PROMPT_STARTED + "showAgentInstructions('Analyst', 7, 6); setTimeout(() => { const t = [...document.querySelectorAll('#thinkingInstructions .tk')].filter(x => x.textContent === ' median').pop(); if (t) t.click(); }, 500);",
    'dlg_codebook': "CodebookUI.open();",
    'architect_talk': ARCHITECT + "galleryArchitect.talk();",          # the Pathfinder's first question, with its choices (docs/ARCHITECT_DESIGN.md §2.12)
    'architect_reading': ARCHITECT + "galleryArchitect.reading();",    # a message on its way: the Pathfinder reading, the composer held
    'architect_adding': ARCHITECT + "galleryArchitect.adding();",      # + Add, open: the parts the brief does not show (§2.18)
    'architect_brief': ARCHITECT + "galleryArchitect.brief();",        # the brief after the conversation: the question as the Pathfinder worded it (§2.18), one line open (§2.11)
    'architect_step': ARCHITECT + "galleryArchitect.step();",          # an earlier step of a conversation that branched on screen: both panes are that step's, Start analysis names it (§2.25)
    'architect_map': DAGRE + ARCHITECT + "galleryArchitect.map();",    # its Pathfinding map, in the maps drawer: the way to the step on screen lit, the pointer on the way that was left (§2.25)
    'maps_picked': DAGRE + ARCHITECT + "galleryArchitect.picked();",   # a chain picked on the Workflow map (0375): the switch names it, its brief's steps counted, another chain on screen
    'architect_drawing': ARCHITECT + "galleryArchitect.drawing();",    # a grey window to each figure while its draft is drawn: the reply above the row that says so (§2.20; 0311)
    'architect_draft': PLOTLY + ARCHITECT + "galleryArchitect.draft();",      # the drafts drawn on the Brief tab: one on made-up numbers, marked, one computed (§2.20)
    'architect_checked': ARCHITECT + "galleryArchitect.checked();",    # what the brief rests on, checked against the data: the row, the marks, keep or change (§2.13)
    'architect_checking': ARCHITECT + "galleryArchitect.checking();",  # Start analysis pressed: the question is being read as the Analyst will read it (§2.22)
    'architect_unplaced': ARCHITECT + "galleryArchitect.unplaced();",  # the words the Analyst cannot place, and the Pathfinder's wording after it (§2.22)
    'architect_answer': ARCHITECT + "galleryArchitect.answer();",      # the answer of a run under a brief: nothing in it of what the report says against the brief (0312)
    'architect_outcome': ARCHITECT + "galleryArchitect.outcome();",    # which stands at the foot of that run's Brief tab: how it turned out (§2.21)
    'architect_saving': ARCHITECT + "galleryArchitect.saving();",      # the saved analyses being read: the row with its count and Skip (§3.7)
    'architect_saved': ARCHITECT + "galleryArchitect.saved();",        # what they hold: the analyses found, to read, and the one the brief builds on (§2.18)
    'next_questions': ARCHITECT + "galleryArchitect.next();",          # the panel of next questions in a finished analysis' closing card: the five ways to go, one with questions (§2.24)
    'next_shown': ARCHITECT + "galleryArchitect.next(true);",          # the questions of one way in the list's place, one of them run (§2.24)
    # the investigation pane with a failed cell among its rows (0401): the error's red on the row's mark alone - its border, its cross, its label -, and the turn after it says what went wrong
    'pane_failed': """(function () {
        document.querySelector('#streamOutput .sp-stream').innerHTML = '';      // the rows of this state alone
        const turn = (n, says, code) => { paneTurnStart({turn: n, of: 15, seat: 'Analyst', model: 'provider/model', chain_id: 9001}); paneTurnEnd({turn: n, kind: 'cell', thinking: says, note: '', code: code, elapsed: 9 + n, cost: 0.004}); };
        turn(1, 'Look at the plots of the trial first: how many there are for each regime and soil type.', 'plots.groupby(["regime", "soil_type"]).size()');
        paneCell({cell_no: 1, ok: true, peek: 'regime A 40, regime B 40, regime C 40', elapsed: 0.2, chars: 412, figs: 0});
        turn(2, 'Join the yields to the soil table, so the regimes are compared on the same soil.', 'plots.merge(soils, on="soil")');
        paneCell({cell_no: null, ok: false, error_line: "KeyError: 'soil'", elapsed: 0.1});
        turn(3, 'The last cell failed because the column is named soil_type, not soil. The same join with the right name, then the comparison.', 'plots.merge(soils, on="soil_type")');
        paneCell({cell_no: 2, ok: true, peek: 'B - A within soil: +0.57 t/ha', elapsed: 0.3, chars: 380, figs: 0});
    })();""",
    # a branch from a token (0425): the fold of the turns it keeps, the card of the choices that stand - one made in an earlier branch says so -, its own turn
    'pane_token_branch': """(function () {
        document.querySelector('#streamOutput .sp-stream').innerHTML = '';      // the rows of this state alone
        window.BranchUI.whose = chain => (chain === 9003 ? 'branch 3' : '');
        paneRunStart({mode: 'Deep', of: 15, dollars: 1.5, branch: {of: 9001, turn: 2, hint: '', token: {kept: 19, choices: [
            {at: 11, part: 'thinking', place: 12, chosen: ' all', instead_of: ' mostly', made_in: 9003}, {at: 19, part: 'thinking', place: 20, chosen: ' mean', instead_of: ' median', made_in: 9004}]}}});
        const turn = (n, says, code, kept) => { paneTurnStart({turn: n, of: 15, seat: 'Analyst', model: 'provider/model', chain_id: 9004, kept: kept});
                                                paneTurnEnd({turn: n, kind: 'cell', thinking: says, note: '', code: code, elapsed: 9 + n, cost: 0.004, kept: kept}); };
        turn(1, 'Look at the plots of the trial first: how many there are for each regime and soil type.', 'plots.groupby(["regime", "soil_type"]).size()', true);
        paneCell({cell_no: 1, ok: true, peek: 'regime A 40, regime B 40, regime C 40', elapsed: 0.2, chars: 412, figs: 0, kept: 'kept'});
        turn(2, 'Join the yields to the soil table, so the regimes are compared on the same soil.', 'plots.merge(soils, on="soil_type")', true);
        paneCell({cell_no: 2, ok: true, peek: 'B - A within soil: +0.57 t/ha', elapsed: 0.3, chars: 380, figs: 0, kept: 'kept'});
        turn(3, 'Yield differs by soil type, so the regimes are compared within each soil. This turn takes the mean of each.', 'plots.groupby(["soil_type", "regime"])["yield_t_ha"].mean()');
        paneCell({cell_no: 3, ok: true, peek: 'loam: A 4.21, B 4.78; clay: A 3.64, B 4.02', elapsed: 0.2, chars: 240, figs: 0});
    })();""",
    'synthesis_pick': PLOTLY + SYNTHESIS + "gallerySynthesis.pick();",          # a thread's synthesis: Pick, the marks suggested, a chain opened - its numbers, its plots
    'synthesis_outline': PLOTLY + SYNTHESIS + "gallerySynthesis.outline();",    # the Outline: the title, the parts every synthesis has, the sections and what each uses
    'synthesis_left': PLOTLY + SYNTHESIS + "gallerySynthesis.outline(true);",   # ... and its end, a plot left out (0399): the appendix, and under it the tray the plot stands in, to be dragged back
    'synthesis_doc': PLOTLY + MARKED + SYNTHESIS + "gallerySynthesis.doc();",   # the document: contents, the chains cited, the figures; its bar offers Save
    'synthesis_saved': PLOTLY + MARKED + SYNTHESIS + "gallerySynthesis.doc(true);",      # ... and of a thread saved with it: the bar reads Saved (0382)
    'synthesis_appendix': PLOTLY + MARKED + SYNTHESIS + "gallerySynthesis.appendix();", # ... and its end (0393): the limitations, then the appendix - the key numbers' table, the supporting plots
    'synthesis_asked': PLOTLY + MARKED + SYNTHESIS + "gallerySynthesis.asked();",       # the document asked about (0387): its passages marked, a note open under its paragraph
    'synthesis_asking': PLOTLY + MARKED + SYNTHESIS + "gallerySynthesis.asking();",     # ... and a question being typed in the line under a paragraph
    'synthesis_editing': PLOTLY + MARKED + SYNTHESIS + "gallerySynthesis.editing();",   # a text of the document being changed by hand (0389): its box where the paragraph stood
    'synthesis_edited': PLOTLY + MARKED + SYNTHESIS + "gallerySynthesis.edited();",     # ... and changed: the line under the title says so, a number that is none of those kept is marked
    'synthesis_bar': DAGRE + SYNTHESIS + "gallerySynthesis.bar();",             # the Workflow map before a synthesis is written: the bar that starts one (0375)
    'synthesis_map': DAGRE + SYNTHESIS + "gallerySynthesis.map(true);",         # the Workflow map: the thread's box over the chains, the pointer on it - the chains it is written from lit
}

def render_all(out, light=False):
    os.makedirs(out, exist_ok=True)
    from playwright.sync_api import sync_playwright
    html = rp.static_index(); fixtures = json.load(open(os.path.join(HERE, 'fixtures', 'workflows.json'))); ROOT = rp.ROOT
    fixtures.update(json.load(open(os.path.join(HERE, 'fixtures', 'codebook.json'))))     # the codebook screen's book (2026-10-16), a file of its own
    fixtures.update(json.load(open(os.path.join(HERE, 'fixtures', 'drafts.json'))))       # the plots of the drafts the Pathfinder's state shows (2026-11-18), by the address the page asks
    fixtures.update(json.load(open(os.path.join(HERE, 'fixtures', 'explain.json'))))      # what was asked about the analysis on the page (2026-11-27), by the address the page asks
    fixtures.update(json.load(open(os.path.join(HERE, 'fixtures', 'simplify.json'))))     # its report in plain language, as the server gives it when asked (2026-11-28)
    fixtures.update(trace_answer(ROOT))                                                   # its code trace, with its steps in plain words (2026-11-28)
    fixtures.update(json.load(open(os.path.join(HERE, 'fixtures', 'synthesis.json'))))    # the synthesis of a thread and the answers of its steps (2026-11-29)
    fixtures.update(json.load(open(os.path.join(HERE, 'fixtures', 'edit.json'))))         # a report as the server keeps it, as written and changed by hand (0390)
    fixtures['/get_threads']['threads'][1]['synthesis'] = {'when': 1795950000, 'title': 'Regime B gives more grain than A on the same soil'}      # ... a saved thread with one: its card's button
    fixtures['/training/datasets'] = {'datasets': [      # what is locked, as the route answers (0410): two invented datasets of the field trial
        {'name': 'field-trial-6-seasons', 'locked_at_utc': '2026-12-06T02:10:00Z', 'rows': 720, 'columns': 9, 'bytes': 1843200,
         'holds': {'primary': 1, 'auxiliary': 2, 'context': 1, 'codes': 1, 'codebook': 1, 'document': 1}},
        {'name': 'field-trial-2025', 'locked_at_utc': '2026-11-30T21:45:00Z', 'rows': 240, 'columns': 9, 'bytes': 412000, 'holds': {'primary': 1, 'auxiliary': 1}}]}
    fixtures['/api/agent-instructions/'] = {    # a call's prompt and its reply, as the route answers (0422): an invented turn of the field trial
        'system': 'You are the analyst. A person has asked a question and you have a Python workspace to answer it...',
        'user': 'DATA:\nFile: field_trial.csv\n`df`: DATASET: 36 rows x 6 columns\n\nQUESTION:\nWhich regime gives the highest yield, allowing for the soil?\n\n'
                'TASK: turn 6 of 15 (9 left); spent $0.11 of $1.50.',
        'reply': PROMPT_REPLY,
        'call': 6, 'calls': 9}
    usage_fx = os.path.join(HERE, 'fixtures', 'usage.json')                               # the usage dialog's answers (2026-10-31): a synthetic month, made on demand
    if not os.path.exists(usage_fx):
        import subprocess; subprocess.run([sys.executable, os.path.join(HERE, 'usage_fixture.py'), usage_fx], check=True, env=dict(os.environ, PYTHONPATH=os.path.join(ROOT, 'tools', 'stack', 'fakepkgs')))
    fixtures.update(json.load(open(usage_fx)))
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        for name, js in STATES.items():
            for theme in (['dark', 'light'] if light else ['dark']):
                pg = b.new_page(viewport={'width': 1440, 'height': 900})
                def handle(route):
                    url = route.request.url
                    if url.startswith('http://app.local/static/'):
                        path = os.path.join(ROOT, 'web_app', 'static', url.split('/static/', 1)[1].split('?')[0])
                        if os.path.exists(path):
                            ctype = {'.css': 'text/css', '.js': 'application/javascript', '.svg': 'image/svg+xml', '.png': 'image/png'}.get(os.path.splitext(path)[1], 'application/octet-stream')
                            return route.fulfill(status=200, content_type=ctype, body=open(path, 'rb').read())
                        return route.fulfill(status=404, body='')
                    if url in ('http://app.local/', 'http://app.local/index.html'): return route.fulfill(status=200, content_type='text/html', body=html)
                    if url.startswith('http://app.local/'):
                        for k, v in fixtures.items():
                            if k in url: return route.fulfill(status=200, content_type='application/json', body=json.dumps(v))
                        return route.fulfill(status=200, content_type='application/json', body='{}')
                    return route.abort()
                pg.add_init_script("window.hljs = window.hljs || { highlightBlock() {}, highlightElement() {}, highlightAll() {}, configure() {} };")
                pg.route('**/*', handle); pg.goto('http://app.local/'); pg.wait_for_timeout(500)
                pg.evaluate("document.documentElement.setAttribute('data-theme', '%s')" % theme)
                pg.add_style_tag(content='*, *::before, *::after { animation: none !important; transition: none !important; caret-color: transparent !important; }')
                pg.evaluate("window.handleNewConversation = function () {}; try { if (typeof initializeUIControls === 'function' && !document.querySelector('.menu-overlay')) initializeUIControls(); } catch (e) {} try { if (typeof continueAppInitialization === 'function') continueAppInitialization(); } catch (e) {} if (window.WorkspaceGate) { WorkspaceGate.release(); WorkspaceGate.hide(); }")
                if FILL: pg.evaluate(FILL)
                pg.wait_for_timeout(1600)
                try: pg.evaluate(PILLS + js)
                except Exception as e: print('  [eval]', name, str(e)[:80])
                if os.environ.get('GALLERY_EXTRA_JS'): pg.evaluate(os.environ['GALLERY_EXTRA_JS'])   # e.g. the README shot: the chip as a live page shows it
                pg.wait_for_timeout(1000)
                pg.screenshot(path=os.path.join(out, f'{name}_{theme}.png')); pg.close()
        b.close()
    print('rendered', len(os.listdir(out)), 'images to', out)

def compare(a, b):
    from PIL import Image, ImageChops
    bad = 0
    for f in sorted(os.listdir(a)):
        if not f.endswith('.png') or not os.path.exists(os.path.join(b, f)): continue
        x = Image.open(os.path.join(a, f)).convert('RGB'); y = Image.open(os.path.join(b, f)).convert('RGB')
        if x.size != y.size: print('  DIFF size', f); bad += 1; continue
        diff = ImageChops.difference(x, y); box = diff.getbbox()
        if box:
            n = sum(1 for p in diff.getdata() if p != (0, 0, 0)); bad += 1
            print(f'  DIFF {f}: {n} pixels, box {box}'); diff.point(lambda v: 255 if v else 0).save(os.path.join(b, f.replace('.png', '_diff.png')))
        else: print(f'  same {f}')
    print('\n' + ('IDENTICAL' if not bad else f'{bad} state(s) differ')); return bad

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--out', required=True); ap.add_argument('--compare'); ap.add_argument('--light', action='store_true'); a = ap.parse_args()
    render_all(a.out, a.light)
    if a.compare: sys.exit(1 if compare(a.compare, a.out) else 0)
