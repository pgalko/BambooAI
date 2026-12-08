// branch.js - the branches of an analysis on the page (docs/BRANCH_DESIGN.md §5; 2.9, 2026-11-21).
//
// An analysis is a line of turns. The Analysis map - a level of the maps drawer (maps.js), in the Workflow map's
// drawing (workflowGraph.js) - shows every turn of it and of the ways it went on: a box to a turn, joined to the turn
// it follows. A click on a turn goes back to it: the chain that holds the turn comes on screen, the left pane ends at
// it, the tabs stay as they are, and the composer takes a hint. Sent, the hint starts a branch - a chain of its own,
// which keeps the turns up to that one and goes on from there another way (the server's part:
// BambooAI.pd_agent_converse with `after`). A click on a turn that ended its chain brings the chain back whole. The
// button on a turn's card goes back to that turn with no map opened.
//
// A branch belongs to its analysis. The Workflow map and the arrows count analyses, and show of each the chain that
// was last on screen. A chain's entry keeps `branch`: {of: the chain whose turn it went on from, turn, hint}. From
// one branch of an analysis to the next, with no map opened: the arrows at the head of its Investigation tab.
//
// The pane itself is not touched by going back: what follows the turn is hidden by a rule of this module's own, so
// nothing of the moment is kept with the chain. The turns a branch keeps stand in one fold (stream-pane.js, 0330): going
// back to one of them opens it, and leaving shuts it again.
//
// A branch can also go on from a token of a turn's reply (0425, docs/TOKEN_VIEW_DESIGN.md §6.3): a choice taken in the dialog of
// the reply's tokens starts it at once, with no hint. Its entry's `branch` has `token` too - what it keeps of the reply and the
// choices that stand -, its turn on the map is marked token, and its row says the last choice.
//
// window.BranchUI = { initialize, map, onChain, hint, token, told, started, announced, heard, unstarted, notStarted, leave, dress, from,
//                     flip, whose, analyses, place, step, items, open, turnsOf, boxes, first, members, owner, standing, WORDS }
// standing(): the turn gone back to - {chain, turn} - or null.

(function () {
    'use strict';

    const WORDS = {
        mapSaid: (n, branches) => n + (n === 1 ? ' turn' : ' turns') + (branches ? ' · ' + branches + (branches === 1 ? ' branch' : ' branches') : ''),
        mapOff: { running: 'An analysis is running', none: n => 'Chain ' + n + ' has no turns to go back to' },
        turn: n => 'Turn ' + n, from: n => 'From turn ' + n, left: n => n + (n === 1 ? ' turn left' : ' turns left'),
        say: n => 'Say how the analysis should go on from turn ' + n,
        end: 'Back to the end', hinted: 'hint', tokened: 'token', onScreen: 'on screen', failed: 'failed', notRun: 'not run',
        goTo: n => 'Go to turn ' + n, turnN: n => 'turn ' + n, turns: n => n + ' turns', theStart: 'the start', none: 'none',
        info: { follows: 'Follows', next: 'Followed by', hint: 'Hint', choice: 'Choice', printed: 'Printed' },
        busyAtToken: 'An analysis is running: wait for it, or stop it, then take the choice again',
        // a choice that stands in a branch from a token (0425): where it is, the token taken and the one it stands for
        choice: c => 'token ' + c.place + ' of the ' + c.part + ': ' + quoted(c.chosen) + ' in place of ' + quoted(c.instead_of),
        busy: 'An analysis is running: wait for it, or stop it, then go back to a turn',
        branchFrom: n => 'Branch from turn ' + n,
        branch: 'Branch', original: 'original', of: (k, n) => k + ' of ' + n, before: 'The branch before', after: 'The branch after',
        theOriginal: 'the original', aBranch: k => 'branch ' + k
    };
    const ICON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><line x1="6" y1="3" x2="6" y2="15"/>' +
        '<circle cx="18" cy="6" r="3"/><circle cx="6" cy="18" r="3"/><path d="M18 9a9 9 0 0 1-9 9"/></svg>';

    let back = null;           // the turn gone back to: {chain, turn} - the chain on screen, and the turn its left pane ends at
    let opened = null;         // the fold of kept turns opened to show the kept turn gone back to
    let going = null;          // a branch asked for, until its run ends: {chain, of, turn, hint, question, parent, framing, announced, error}
    const shown = {};          // of each analysis, the chain last on screen - by the chain id of its first run

    const byId = id => document.getElementById(id);
    const quoted = s => '"' + String(s == null ? '' : s).replace(/\n/g, '\u21b5') + '"';      // a token as it is named: its blanks kept, a line's end as a mark
    // a branch from a token (0425, docs/TOKEN_VIEW_DESIGN.md section 6.3): the choices that stand in its first reply, the last its own
    const choicesOf = b => (b && b.token && Array.isArray(b.token.choices) ? b.token.choices : []);
    const atToken = b => !!(b && b.token);
    // the turn a branch's row and its map name: the turn gone on from - or, from a token, the turn whose reply was gone on from
    const turnSaid = b => (atToken(b) ? b.turn + 1 : b.turn);
    const saidOf = b => (atToken(b) ? choicesOf(b).slice(-1).map(WORDS.choice).join('') : b.hint || '');
    const esc = s => String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
    const same = (a, b) => a != null && b != null && String(a) === String(b);
    const say = text => { if (text && typeof showSystemMessage === 'function') showSystemMessage(text); };
    const holder = html => { const d = document.createElement('div'); d.innerHTML = html || ''; return d; };
    const text = el => (el ? String(el.textContent || '').replace(/\s+/g, ' ').trim() : '');
    const onScreen = () => responses[currentResponseIndex] || null;
    const busy = () => typeof queryRunning !== 'undefined' && !!queryRunning;
    const entryOf = chain => responses.find(r => r && same(r.chain_id, chain)) || null;

    // ------------------------------------------------------------ an analysis: a chain with its branches
    // the chain a turn of `entry` is a turn of its own: the turns a branch keeps are those of the chain it went on from
    function owner(entry, n) {
        for (let i = 0; i < 99 && entry && entry.branch && n <= entry.branch.turn; i++) {
            const of = entryOf(entry.branch.of);
            if (!of || of === entry) break;
            entry = of;
        }
        return entry;
    }
    // the first run of the analysis a chain is of
    function first(entry) { return owner(entry, 0); }
    function members(entry) { const f = first(entry); return responses.filter(r => r && first(r) === f); }
    // the analyses of the thread, in the order they began: of each, the chain last on screen - its newest where none was
    function analyses() {
        const firsts = [];
        responses.forEach(r => { if (r && firsts.indexOf(first(r)) < 0) firsts.push(first(r)); });
        return firsts.map(f => { const all = members(f); return all.find(m => same(m.chain_id, shown[String(f.chain_id)])) || all[all.length - 1]; });
    }
    // where a chain - the one on screen where none is given - stands among the analyses, as the arrows count them
    function place(entry) {
        const all = analyses(), of = entry || onScreen(), f = of ? first(of) : null;
        return { i: all.findIndex(m => first(m) === f) + 1, n: all.length };
    }
    // the chain the arrows go to: of the analysis before, or after, the one last on screen
    function step(direction) {
        const all = analyses(), to = place().i - 1 + direction;
        return all[Math.max(0, Math.min(all.length - 1, to))] || null;
    }
    // The Workflow map's boxes: a box to an analysis - the chain of it last on screen -, joined to the analysis it was
    // asked from, with how many branches it has. Each is a copy that says where its chain stands in the thread (`at`)
    function items() {
        const all = analyses();
        const boxOf = chain => { const e = entryOf(chain), m = e ? all.find(x => first(x) === first(e)) : null; return m ? m.chain_id : chain; };
        return all.map(m => Object.assign({}, m, { at: responses.indexOf(m), branches: members(m).length - 1,
                                                    parentChainId: first(m).parentChainId == null ? null : boxOf(first(m).parentChainId) }));
    }
    // a run of an analysis as the arrows count it: the original, or a branch by its place (0330: the fold of a branch's
    // kept turns says where they come from); '' for a chain not in the thread
    function whose(chain) {
        const e = entryOf(chain), i = e ? members(e).indexOf(e) : -1;
        return i < 0 ? '' : i ? WORDS.aBranch(i) : WORDS.theOriginal;
    }
    // a chain comes on screen
    function show(entry) {
        currentResponseIndex = responses.indexOf(entry);
        lastActiveChainId = entry.chain_id || null;
        loadResponseContent(entry);
        if (typeof updateNavigationButtons === 'function') updateNavigationButtons();
    }
    // a box of the Workflow map clicked
    function open(item) { const entry = responses[item.at]; if (entry) show(entry); }

    // ------------------------------------------------------------ the turns of a chain, read from its left pane
    // Each numbered card is a turn: its number, what it was (the card's own word), what it did (the card's line, and
    // the whole of what it said), the cell it ran - or that its cell failed - and what the cell printed. A card cut off
    // before its turn ended - the run was stopped there - is no turn. Read from the markup the chain keeps (turnsOf), or
    // from the pane itself; the turns a branch keeps are read inside their fold
    function turnsOf(entry) { return turnsIn(holder(entry.streamOutput).querySelector('.sp-stream')); }
    function rowsOf(stream) {
        const out = [];
        Array.prototype.forEach.call(stream ? stream.children : [], el => {
            if (el.nodeType !== 1) return;
            const body = el.classList.contains('sp-kept') ? el.querySelector('.sp-kept-body') : null;
            if (body) Array.prototype.forEach.call(body.children, x => { if (x.nodeType === 1) out.push(x); }); else out.push(el);
        });
        return out;
    }
    function turnsIn(stream) {
        const out = []; let turn = null;
        rowsOf(stream).forEach(el => {
            if (el.classList.contains('sp-turn')) {
                const n = el.getAttribute('data-turn'), said = el.querySelector('.sp-think');
                turn = /^\d+$/.test(n || '') && !el.classList.contains('lost')
                    ? { n: Number(n), kind: text(el.querySelector('summary .kind')), peek: text(el.querySelector('summary .peek')), said: said ? String(said.textContent || '').trim() : '',
                        cell: null, failed: false, out: '' } : null;
                if (turn) out.push(turn);
            } else if (turn && el.classList.contains('sp-row')) {
                if (el.getAttribute('data-cell')) { turn.cell = Number(el.getAttribute('data-cell')); turn.out = text(el.querySelector('.out')); }
                else if (el.classList.contains('fail')) turn.failed = true;
            }
        });
        return out;
    }
    // a turn the analysis can go on from: one that did not end its chain - not the report, not a question to the person
    const can = t => !!t && t.kind !== 'report' && t.kind !== 'question';
    // what a turn did, in a word or two: for its box, and its tag in the drawer's panel - in the colour of cells, of a
    // failure, or none for a cell not run
    const did = t => (t.kind !== 'cell' ? t.kind : t.cell != null ? 'In [' + t.cell + ']' : t.failed ? WORDS.failed : WORDS.notRun);
    const didKind = t => (t.kind !== 'cell' || t.cell != null ? 'kernel' : t.failed ? 'fail' : '');
    // The boxes of the Analysis map: each chain's own turns, in order - a branch's first one joined to the turn it went
    // on from. A branch whose chain is not in the thread - removed from a saved one - has the turns it kept for its
    // own. {key, from: the key of the box it follows, entry: its chain, turn}
    function boxes(entry) {
        const out = [];
        members(entry).forEach(m => {
            const kept = m.branch && entryOf(m.branch.of) ? m.branch.turn : 0;
            let before = kept ? m.branch.of + ':' + kept : null;
            turnsOf(m).filter(t => t.n > kept).forEach(t => { const key = m.chain_id + ':' + t.n; out.push({ key, from: before, entry: m, turn: t }); before = key; });
        });
        return out;
    }
    // the box a chain stands at: the turn gone back to, on screen; else the last of its own - or, where it has none, the turn it went on from
    function boxOf(all, entry) {
        const at = (chain, n) => all.findIndex(b => b.entry === chain && b.turn.n === n);
        if (back && same(back.chain, entry.chain_id)) return at(owner(entry, back.turn), back.turn);
        for (let i = all.length - 1; i >= 0; i--) if (all[i].entry === entry) return i;
        return entry.branch ? at(entryOf(entry.branch.of), entry.branch.turn) : -1;
    }

    // ------------------------------------------------------------ the button on a turn's card
    // Whether a pane's run ended with turns to go on from: the row of its ids says so (stream-pane.js) - or, in a pane
    // kept by a build before the maps had one drawer, the button to the Analysis map that stood there
    const goesOn = pane => !!pane && !!(pane.querySelector('.sp-ids[data-branch]') || pane.querySelector('.sp-turnmap'));
    // Every turn the analysis can go on from has a button beside its prompt's, in such a pane: a run that has just
    // ended, or a chain kept from before the button existed, when it comes on screen. The turns are the map's
    // (turnsIn, can)
    function dress(pane) {
        const stream = goesOn(pane) ? pane.querySelector('.sp-stream') : null;
        if (!stream) return;
        const on = turnsIn(stream).filter(can).map(t => t.n);
        rowsOf(stream).forEach(el => {
            const head = el.classList.contains('sp-turn') ? el.querySelector('summary') : null, n = head ? Number(el.getAttribute('data-turn')) : null;
            if (!head || on.indexOf(n) < 0 || head.querySelector('.sp-branch')) return;
            head.insertAdjacentHTML('beforeend', '<button type="button" class="sp-branch" title="' + WORDS.branchFrom(n) + '" aria-label="' + WORDS.branchFrom(n) + '" ' +
                'onclick="event.preventDefault(); if (window.BranchUI) BranchUI.from(this);">' + ICON + '</button>');
        });
    }
    // The button clicked: to its turn of the chain on screen, as a click on the turn's box of the map; on the turn
    // already gone back to, back to the end. Not while an analysis runs
    function from(button) {
        const card = button && button.closest ? button.closest('.sp-turn') : null, entry = onScreen();
        if (!card || !entry) return;
        if (busy()) { say(WORDS.busy); return; }
        const n = Number(card.getAttribute('data-turn'));
        if (back && same(back.chain, entry.chain_id) && back.turn === n) leave(); else go(entry, n);
    }

    // ------------------------------------------------------------ the arrows in the Investigation tab
    // An analysis that went on more than one way has a row at the head of its Investigation tab: for a branch, the turn
    // it went on from and its hint; then which one is on screen - the original, or a branch by its place among them,
    // in the order they were made - between the arrows to the one before and the one after, as the Brief tab has them
    // for its steps (tabs.css styles the two as one). The row is of the moment a chain comes on screen: how many
    // branches the analysis has is the thread's to say then, so a row the tab was kept with is drawn again
    function arrows(entry) {
        const tab = byId('content-plan'), was = tab ? tab.querySelector('.br-top') : null;
        if (was) was.remove();
        const all = tab && entry ? members(entry) : [], i = all.indexOf(entry);
        if (all.length < 2 || i < 0) return;
        const arrow = (to, glyph, title) => '<button type="button" title="' + title + '" aria-label="' + title + '"' + (all[i + to] ? '' : ' disabled') +
            ' onclick="if (window.BranchUI) BranchUI.flip(' + to + ');">' + glyph + '</button>';
        tab.insertAdjacentHTML('afterbegin', '<div class="br-top">' +
            (entry.branch ? '<span class="label">' + WORDS.from(turnSaid(entry.branch)) + '</span><span class="br-said" title="' + esc(saidOf(entry.branch)) + '">' + esc(saidOf(entry.branch)) + '</span>' : '') +
            '<div class="br-ver"><span class="k">' + WORDS.branch + '</span>' + arrow(-1, '‹', WORDS.before) + '<b>' + (i ? WORDS.of(i, all.length - 1) : WORDS.original) + '</b>' +
            arrow(1, '›', WORDS.after) + '</div></div>');
    }
    // An arrow pressed: the branch made before the one on screen, or after it, comes on screen - on its Investigation tab
    function flip(to) {
        const entry = onScreen(), all = entry ? members(entry) : [], next = all[all.indexOf(entry) + to];
        if (!next) return;
        show(next);
        if (byId('tab-plan')) (typeof activateTabInView === 'function' ? activateTabInView : activateTab)('plan');
    }

    // ------------------------------------------------------------ going back to a turn
    // The left pane ends at the turn: the cards after it, what stands under them, and the row of a hint given later
    // are out of sight. The rule is this module's, in the page's head: the pane's markup stays as the chain keeps it.
    // A turn the branch kept is in the fold of kept turns: the fold opens, the kept turns after it are out of sight,
    // and so is all that stands under the fold; the fold shuts again once the pane is whole
    function ends(n) {
        let rule = byId('branchBack');
        const pane = byId('streamOutput'), card = n == null || !pane ? null
            : rowsOf(pane.querySelector('.sp-stream')).find(el => el.classList.contains('sp-turn') && el.getAttribute('data-turn') === String(n)) || null;
        const fold = card && card.closest ? card.closest('.sp-kept') : null;
        if (opened && opened !== fold) { opened.removeAttribute('open'); opened = null; }
        if (n == null) { if (rule) rule.remove(); return; }
        if (!rule) { rule = document.createElement('style'); rule.id = 'branchBack'; (document.head || document.body).appendChild(rule); }
        if (fold && !fold.hasAttribute('open')) { fold.setAttribute('open', ''); opened = fold; }
        const turn = fold ? '#streamOutput .sp-kept-body > .sp-turn[data-turn="' + n + '"]' : '#streamOutput .sp-stream > .sp-turn[data-turn="' + n + '"]';
        rule.textContent = turn + ' ~ .sp-turn, ' + turn + ' ~ .sp-turn ~ *, ' + (fold ? '#streamOutput .sp-stream > .sp-kept ~ *' : turn + ' ~ .sp-hint') + ' { display: none; } ' +
            turn + ' > summary .sp-branch { color: var(--accent-color); border-color: var(--accent-color); }';      // the button of the turn gone back to is lit
    }
    // the composer's words, kept apart from a hold's: where the composer is held (routines.js), the words wait under the hold's
    function words(input, to) { if (input.getAttribute('data-placeholder') != null) input.setAttribute('data-placeholder', to); else input.placeholder = to; }
    // The composer as the hint's: its words ask for one, and the row under it says from which turn - with how many
    // turns the analysis has left, since the turns kept count as used - in the place of the mode, the Pathfinder's
    // switch and the files, which a branch takes from the analysis it goes on from
    function composer() {
        const input = byId('queryInput'), row = document.querySelector('.icon-row');
        let chip = byId('branchChip');
        document.body.classList.toggle('br-hint', !!back);
        if (input && back) {
            if (input.getAttribute('data-own') == null) input.setAttribute('data-own', input.getAttribute('data-placeholder') != null ? input.getAttribute('data-placeholder') : input.placeholder || '');
            words(input, WORDS.say(back.turn));
        } else if (input && input.getAttribute('data-own') != null) {
            words(input, input.getAttribute('data-own'));
            input.removeAttribute('data-own');
        }
        if (!back) { if (chip) chip.remove(); return; }
        if (!chip && row) { chip = document.createElement('span'); chip.id = 'branchChip'; chip.className = 'br-chip'; row.insertBefore(chip, row.firstElementChild); }
        const strip = byId('streamOutput') ? byId('streamOutput').querySelector('.sp-strip') : null, of = Number(strip && strip.getAttribute('data-of')) || 0;
        if (chip) chip.innerHTML = ICON + '<span>' + WORDS.from(back.turn) + (of > back.turn ? ' · ' + WORDS.left(of - back.turn) : '') + '</span>' +
            '<button type="button" title="' + WORDS.end + '" aria-label="' + WORDS.end + '" onclick="BranchUI.leave()">×</button>';
    }
    function stand(entry, n) {
        back = { chain: entry.chain_id, turn: n };
        ends(n);
        composer();
        const pane = byId('streamOutput'), input = byId('queryInput');
        if (pane) pane.scrollTop = pane.scrollHeight;
        if (input && typeof input.focus === 'function') input.focus();
        window.MapsUI.follow();
    }
    // back to the end of the chain: the pane whole, the composer its own
    function leave() {
        if (!back) return;
        back = null;
        ends(null);
        composer();
        window.MapsUI.follow();
    }
    // To a turn of a chain: the chain comes on screen, and where the analysis can go on from the turn, the left pane
    // ends there and the composer takes the hint; a turn that ended the chain shows it whole
    function go(entry, n) {
        if (onScreen() !== entry) show(entry);
        if (can(turnsOf(entry).find(t => t.n === n))) stand(entry, n); else leave();
    }

    // ------------------------------------------------------------ the Analysis map
    // A level of the maps drawer (maps.js): every turn of an analysis, and of its branches - the analysis of the chain
    // the drawer is of: the one on screen, or the one picked on the Workflow map (0375). A box says what the turn did
    // and, under it, its number and its cell; a branch's first turn carries the mark of a hint. The way to the turn the
    // chain stands at is lit. Under the pointer a box lights its own way and the drawer's foot says what the turn was,
    // the hint it was made under, how many ways the analysis went on from it and what its cell printed. A click goes to
    // the turn and shuts the drawer, which lies over the pane the turn is in: on the map's chain where the turn is on
    // its way, else on the turn's own chain - which comes on screen.
    // What the drawer asks of the level: how many turns; that in words; why the map cannot be shown - an analysis is
    // running, and a turn of a run under way cannot be gone on from, or the chain, the `n`th of its thread, has no
    // turns to go on from -; and the drawing. `entry`: the chain, the one on screen where none is given
    function map(n, entry) {
        const of = entry || onScreen(), all = of && goesOn(holder(of.streamOutput)) ? boxes(of) : [];
        return { n: all.length, said: WORDS.mapSaid(all.length, of ? members(of).length - 1 : 0),
                 off: busy() ? WORDS.mapOff.running : all.length ? '' : WORDS.mapOff.none(n), draw: () => drawMap(of, all) };
    }
    function drawMap(entry, all) {
        const here = entry === onScreen(), on = boxOf(all, entry), row = window.WorkflowGraph.row, backHere = !!(back && same(back.chain, entry.chain_id));
        window.WorkflowGraph.render(byId('workflowMapContainer'), all.map(b => ({ chain_id: b.key, parentChainId: b.from, queryText: b.turn.peek || did(b.turn) })), on, {
            sub: (item, i) => WORDS.turn(all[i].turn.n) + ' · ' + did(all[i].turn),
            tag: (item, i) => (all[i].entry.branch && all[i].turn.n === all[i].entry.branch.turn + 1 ? (atToken(all[i].entry.branch) ? WORDS.tokened : WORDS.hinted) : ''),
            show: (item, i) => {                         // the panel (0333): the turn and its tags, what it said, whole (0330), the turns before and after it, the hint and what its cell printed
                const b = all[i], t = b.turn, before = all.find(x => x.key === b.from), after = all.filter(x => x.from === b.key);
                // there already: the turn gone back to, or the last of the chain on screen where it cannot be gone on from
                window.WorkflowGraph.foot({ title: WORDS.turn(t.n), go: here && i === on && (backHere || !can(t)) ? '' : WORDS.goTo(t.n), said: t.said || t.peek || did(t),
                    tags: (here && i === on ? [[WORDS.onScreen, 'model']] : []).concat([[did(t), didKind(t)]],
                                                                                        b.entry.branch && t.n === b.entry.branch.turn + 1 ? [[atToken(b.entry.branch) ? WORDS.tokened : WORDS.hinted, 'model']] : []),
                    rows: row(WORDS.info.follows, before ? WORDS.turnN(before.turn.n) : WORDS.theStart) +
                          row(WORDS.info.next, after.length === 1 ? WORDS.turnN(after[0].turn.n) : after.length ? WORDS.turns(after.length) : WORDS.none) +
                          (!b.entry.branch ? '' : atToken(b.entry.branch) ? choicesOf(b.entry.branch).map(c => row(WORDS.info.choice, esc(WORDS.choice(c)))).join('')
                                                                         : row(WORDS.info.hint, esc(b.entry.branch.hint))) +
                          (t.out ? row(WORDS.info.printed, esc(t.out), 'wf-info-printed') : '') });
            },
            pick: (item, i) => {
                const b = all[i];
                window.MapsUI.shut();
                go(owner(entry, b.turn.n) === b.entry ? entry : b.entry, b.turn.n);
            }
        });
    }
    // A chain is on screen (updateNavigationButtons): it is the one its analysis shows from now on; a turn gone back to
    // on another chain is left; its turns have their buttons, where it was kept from before they had; and its
    // Investigation tab has the arrows to the other branches of its analysis
    function onChain(entry) {
        if (entry) shown[String(first(entry).chain_id)] = entry.chain_id;
        if (back && !(entry && same(back.chain, entry.chain_id))) { back = null; ends(null); }
        if (!back) opened = null;                       // the pane drawn again: a fold opened for the turn gone back to is the markup's now
        composer();
        if (entry && entry.branch && typeof window.paneFoldKept === 'function') window.paneFoldKept(byId('streamOutput'), whose(entry.branch.of));
        dress(byId('streamOutput'));
        arrows(entry);
    }

    // ------------------------------------------------------------ a hint sent
    // What the composer's send asks first (handleQuerySubmit): with a turn gone back to, what is typed is a hint, and
    // the branch it starts is returned - the chain on screen, the turn, the chain that turn is a turn of its own, the
    // analysis's question and where it attached, and its brief where it has one. The composer is its own again.
    // null where no turn is gone back to
    function hint(typed) {
        const entry = onScreen();
        if (!back || !entry || !same(back.chain, entry.chain_id)) return null;
        return asked(entry, back.turn, { hint: typed });
    }
    // A choice taken in the dialog of a turn's reply (agent-instructions.js; 0425): the branch it starts, as a hint's - it
    // goes on after the turn before that reply, turn 0 before the first, and carries what names the token to the server:
    // the mark of the reply's tokens, the part and the place, the choice. null where that chain is not the one on screen
    function token(t) {
        const entry = onScreen();
        if (!t || !entry || !same(t.chain, entry.chain_id)) return null;
        return asked(entry, Math.max(0, (parseInt(t.turn, 10) || 1) - 1), { hint: '', token: { mark: t.mark, part: t.part, i: t.i, choice: t.choice } });
    }
    // the branch asked for: the chain on screen, the turn, the chain that turn is a turn of its own, the analysis's question and
    // where it attached, its brief where it has one. A turn gone back to is left, and the composer is its own again
    function asked(entry, turn, more) {
        const brief = document.querySelector('#content-brief .ar-brief');
        let framing = null;
        try { framing = brief ? JSON.parse(brief.getAttribute('data-framing') || 'null') : null; } catch (e) { framing = null; }
        going = { chain: entry.chain_id, of: owner(entry, turn).chain_id, turn, question: entry.queryText,
                  parent: entry.parentChainId == null ? null : entry.parentChainId, framing, announced: false, error: '', ...more };
        back = null; ends(null); composer();
        return going;
    }
    // the branch's run has begun on the page (beginLiveChain): its chain is its analysis's from the first moment, and
    // attaches where the analysis did
    function started(branch) {
        const live = typeof liveState !== 'undefined' && liveState.index != null ? responses[liveState.index] : null;
        if (!live) return;
        live.branch = { of: branch.of, turn: branch.turn, hint: branch.hint, ...(branch.token ? { token: { kept: 0, choices: [] } } : {}) };
        live.parentChainId = branch.parent;
        liveState.parent = branch.parent;
        if (typeof updateNavigationButtons === 'function') updateNavigationButtons();
    }
    // The server announces the branch's chain (the `id` message names the chain it goes on from): the branch is
    // started. A framed analysis's branch runs under the same brief: the framing folds above the run and the Brief
    // tab stands, read - what the report says against the brief goes there
    function announced(d) {
        if (!going || d.branch_of == null) return;
        going.announced = true;
        if (going.framing && window.ArchitectUI) window.ArchitectUI.started({ framing: going.framing, chain_id: d.chain_id, thread_id: d.thread_id, queryText: going.question });
    }
    // The run's first word of a branch from a token (stream-pane.js, paneRunStart): the chain and the turn it goes on from, what
    // it keeps of the reply and the choices that stand - the server's to say: it found the turn by the mark of the reply's tokens.
    // The chain keeps them, and its Investigation tab's row is written from them
    function told(b) {
        if (!atToken(b)) return;
        const live = typeof liveState !== 'undefined' && liveState.index != null ? responses[liveState.index] : null;
        [live && live.branch, typeof currentData !== 'undefined' ? currentData.branch : null].forEach(own => { if (own) Object.assign(own, { of: b.of, turn: b.turn, token: b.token }); });
    }
    // an error the server sent: where it announced no branch, this is why
    function heard(error) { if (going) going.error = String(error || ''); }
    // whether a branch was asked for and the server did not start it
    function unstarted() { return !!going && !going.announced; }
    // The server started no branch - it said why, or could not be reached, or the account's limit stood in the way:
    // the chain begun for it leaves the thread, and the chain the hint was typed on is back at its turn, with the
    // hint to send again
    function notStarted(why) {
        const b = going;
        going = null;
        if (!b || b.announced) return;
        if (typeof liveState !== 'undefined') {
            if (liveState.index != null && responses[liveState.index] && responses[liveState.index].status === 'running') responses.splice(liveState.index, 1);
            liveState.running = false; liveState.away = false; liveState.index = null; liveState.holders = null; liveState.data = null; liveState.tasks = null;
        }
        currentData.branch = null;
        const entry = entryOf(b.chain), input = byId('queryInput');
        if (entry) { show(entry); if (!b.token) go(entry, b.turn); }      // a choice taken at a token leaves the chain as it stood
        if (input && !b.token) input.value = b.hint;
        say(why || b.error);
    }

    function initialize() {
        const input = byId('queryInput');
        if (input) input.addEventListener('keydown', e => { if (e.key === 'Escape' && back) leave(); });
    }

    window.BranchUI = { initialize, map, onChain, hint, token, told, started, announced, heard, unstarted, notStarted, leave, analyses, place, step, items, open,
                        dress, from, flip, whose, turnsOf, boxes, first, members, owner, standing: () => back, WORDS };
})();
