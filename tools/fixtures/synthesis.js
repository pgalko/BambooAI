// The gallery's synthesis states (tools/render_gallery.py; docs/SYNTHESIS_DESIGN.md): a thread of six chains on the page -
// a line of five and a branch from the first -, each with its plots as its Plots tab holds them; the synthesis's answers
// are tools/fixtures/synthesis.json. Pick, a chain opened; the Outline; the document - and saved (0382), and its end, where
// the appendix opens with the table of the key numbers (0393), and asked about, with
// a question being typed (0387), and a text of it being changed by hand, and changed (0389); the Workflow map before a
// synthesis is written, with the bar that starts one, and after, with the thread's box, the pointer on it. An invented
// field trial, as the stack's has it.
window.gallerySynthesis = (function () {
  const PAGE = {"thread": "3", "chains": [{"chain_id": "9001", "parentChainId": null, "queryText": "Does regime B raise yield over regime A once soil type is taken into account?", "status": null, "plots": [{"json": "{\"data\": [{\"type\": \"bar\", \"x\": [\"A loam\", \"B loam\", \"A clay\", \"B clay\", \"A sand\", \"B sand\"], \"y\": [5.1, 5.6, 4.6, 5.4, 4.2, 4.5], \"name\": \"yield, t/ha\"}], \"layout\": {\"title\": {\"text\": \"Yield by regime and soil type\"}}}"}, {"json": "{\"data\": [{\"type\": \"bar\", \"x\": [0.3, 0.4, 0.5, 0.6, 0.7, 0.8], \"y\": [40, 210, 640, 700, 330, 80], \"name\": \"yield, t/ha\"}], \"layout\": {\"title\": {\"text\": \"The gap resampled 2,000 times\"}}}"}]}, {"chain_id": "9002", "parentChainId": "9001", "queryText": "And how does regime C compare with A on the same footing?", "status": null, "plots": [{"json": "{\"data\": [{\"type\": \"bar\", \"x\": [\"A loam\", \"C loam\", \"A clay\", \"C clay\", \"A sand\", \"C sand\"], \"y\": [5.1, 5.2, 4.6, 4.6, 4.2, 4.3], \"name\": \"yield, t/ha\"}], \"layout\": {\"title\": {\"text\": \"Yield of regime C and regime A by soil type\"}}}"}]}, {"chain_id": "9003", "parentChainId": "9002", "queryText": "Does the lead of regime B hold in each season?", "status": null, "plots": [{"json": "{\"data\": [{\"type\": \"scatter\", \"x\": [1, 2, 3, 4, 5, 6], \"y\": [0.6, 0.7, 0.5, 0.0, 0.8, 0.6], \"name\": \"yield, t/ha\"}], \"layout\": {\"title\": {\"text\": \"The gap season by season\"}}}"}]}, {"chain_id": "9004", "parentChainId": "9003", "queryText": "How many plots stand behind the comparison?", "status": null, "plots": []}, {"chain_id": "9005", "parentChainId": "9004", "queryText": "Walk through ten small checks of the data, one per turn.", "status": "stopped", "plots": []}, {"chain_id": "9006", "parentChainId": "9001", "queryText": "Keep the soil types apart.", "status": null, "plots": [{"json": "{\"data\": [{\"type\": \"bar\", \"x\": [\"loam\", \"clay\", \"sand\"], \"y\": [0.52, 0.81, 0.31], \"name\": \"yield, t/ha\"}], \"layout\": {\"title\": {\"text\": \"The gap by soil type\"}}}"}]}]};
  const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  // the thread's chains, as the page holds a finished thread: each with the markup of its tabs - here, its plots
  function thread(saved) {
    responses.length = 0;
    PAGE.chains.forEach(c => responses.push({ chain_id: c.chain_id, thread_id: PAGE.thread, parentChainId: c.parentChainId, queryText: c.queryText, status: c.status || undefined,
      bookmark_type: saved ? 'trajectory' : undefined,          // a thread in Saved workflows: each chain carries its mark
      contentOutput: '<div id="content-plot" class="tab-content">' + c.plots.map(p => '<div class="plot-container"><div data-plotly-json="' + esc(p ? p.json : '{}') + '"></div></div>').join('') + '</div>' }));
    currentResponseIndex = 0; lastActiveChainId = responses[0].chain_id;
    Object.assign(currentData, { thread_id: PAGE.thread, chain_id: responses[0].chain_id });
  }
  const kept = d => d.synthesis;
  // what was asked about the document (0387), as the server keeps it with the synthesis: two questions at one passage, one at another
  const said = (passage, quote, question, answer) => ({ tab: 'synthesis', view: '', passage, at: 0, quote, question, answer, cost: 0.004, when: 1795950300 });
  const ASKED = [said('The lead holds in five of the six seasons', 'The lead holds in five of the six seasons', 'Which season is the exception?',
                      'The wet season. There the two regimes come level: with rain enough, how the plots are watered matters less. Chain 3 looked at the lead season by season.'),
                 said('its range takes in zero', 'its range takes in zero', 'What does that say?', 'That the trial cannot tell regime C from regime A: a gap of nothing is among the values it allows.'),
                 said('The lead holds in five of the six seasons', 'matters less', 'By how much less?', 'The document gives no number for it. A new question in the thread would have to measure it.')];
  // words of the document selected, as the mouse selects them
  function select(words) {
    const walker = document.createTreeWalker(document.querySelector('#synthesisModal .sy-doc'), NodeFilter.SHOW_TEXT);
    for (let node = walker.nextNode(); node; node = walker.nextNode()) {
      const k = node.data.indexOf(words);
      if (k < 0) continue;
      const range = document.createRange();
      range.setStart(node, k); range.setEnd(node, k + words.length);
      getSelection().removeAllRanges(); getSelection().addRange(range);
      return range;
    }
    return null;
  }
  async function record() { return kept(await (await window.authService.fetch('/synthesis/' + PAGE.thread)).json()); }
  // the opening as a person changed it by hand (0389): a sentence of their own, with a number that is none of the numbers kept
  const BY_HAND = 'On the same soil, regime B gives about half a tonne more grain per hectare than regime A: +0.57 t/ha, with a range from +0.38 to +0.76 [chain 1]. '
    + 'The lead holds in five of the six seasons [chain 3] and is widest on clay [chain 6]; on sand it is about 0.2 t/ha. Regime C gives no more than A [chain 2].';
  return {
    async pick() {           // Pick, the marks as suggested: the second line folded open, the first chain opened - its numbers and its plots
      thread(); SynthesisUI.records[PAGE.thread] = { record: {} }; SynthesisUI.open();
      await new Promise(r => setTimeout(r, 400));
      document.querySelector('#synthesisModal .sy-chain[data-chain="9001"] .txt').click();
    },
    async outline(left) {    // the Outline the call proposed - or, `left`, its end with a plot of the appendix left out by its × (0399): the tray it then stands in
      thread(); SynthesisUI.records[PAGE.thread] = { record: {} }; SynthesisUI.open();
      await new Promise(r => setTimeout(r, 400));
      document.querySelector('#synthesisModal [data-act="next"]').click();
      if (!left) return;
      await new Promise(r => setTimeout(r, 400));
      document.querySelector('#synthesisModal [data-drop="app"] [data-act="drop-item"][data-id="9006:1"]').click();
      document.querySelector('#synthesisModal .sy-left').scrollIntoView();
    },
    async doc(saved) {       // the document written: the map's box opens it; its bar offers Save - or reads Saved, the thread saved with it
      thread(saved); SynthesisUI.records[PAGE.thread] = { record: await record() }; SynthesisUI.open();
    },
    async appendix() {       // the document's end (0393): the limitations, then the appendix - the table of the key numbers, the supporting plots. Scrolled there once every figure has its picture: one that came later would move what stands under it
      thread(); SynthesisUI.records[PAGE.thread] = { record: await record() }; SynthesisUI.open();
      const drawn = () => Array.from(document.querySelectorAll('#synthesisModal .sy-doc figure .pl')).every(p => (i => !!i && i.complete)(p.querySelector('img')));
      for (let k = 0; k < 40 && !drawn(); k++) await new Promise(r => setTimeout(r, 50));
      document.querySelector('#synthesisModal #sy-limits').scrollIntoView();
    },
    async asked() {          // the document asked about (0387): its passages marked, the note of one open under its paragraph - two questions, the newest open
      thread(); SynthesisUI.records[PAGE.thread] = { record: Object.assign(await record(), { asked: ASKED }) }; SynthesisUI.open();
      await new Promise(r => setTimeout(r, 300));
      document.querySelector('#synthesisModal .sy-doc .xp-mark').click();
    },
    async asking() {         // ... and a question being typed: Ask on a selection has opened the line under the passage's paragraph
      thread(); SynthesisUI.records[PAGE.thread] = { record: await record() }; SynthesisUI.open();
      await new Promise(r => setTimeout(r, 300));
      SynthesisUI.asks.start(SynthesisUI.asks.place(select('is widest on clay')));
      const box = document.querySelector('#synthesisModal .xp-ask input');
      box.value = 'How much wider on clay?'; box.dispatchEvent(new Event('input', { bubbles: true }));
    },
    async editing() {        // a text being changed by hand (0389): Edit on a selection has opened the paragraph where it stands - plain text, Save and Cancel under it
      thread(); SynthesisUI.records[PAGE.thread] = { record: await record() }; SynthesisUI.open();
      await new Promise(r => setTimeout(r, 300));
      SynthesisUI.edits.start(SynthesisUI.edits.part(select('is widest on clay')));
    },
    async edited() {         // ... and changed: the line under the title says the document was edited; a number typed that is none of the numbers kept is marked
      const r = await record();
      r.document = Object.assign({}, r.document, { opening: BY_HAND, edited: 1796036700, flags: Object.assign({}, r.document.flags, { closing: ['0.2'] }) });
      thread(); SynthesisUI.records[PAGE.thread] = { record: r }; SynthesisUI.open();
    },
    async bar() {            // the Workflow map, no synthesis written: the bar at its top that starts one
      thread(); SynthesisUI.records[PAGE.thread] = { record: {} }; MapsUI.toggle();
    },
    async map(pointed) {     // the Workflow map: the thread's box written, over the chains; the pointer on it lights the chains it is written from
      thread(); SynthesisUI.records[PAGE.thread] = { record: await record() }; MapsUI.toggle();
      await new Promise(r => setTimeout(r, 300));
      if (pointed) document.querySelector('#workflowMapModal .wf-thread').dispatchEvent(new MouseEvent('mouseenter'));
    }
  };
})();
