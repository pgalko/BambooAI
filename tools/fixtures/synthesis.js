// The gallery's synthesis states (tools/render_gallery.py; docs/SYNTHESIS_DESIGN.md): a thread of six chains on the page -
// a line of five and a branch from the first -, each with its plots as its Plots tab holds them; the synthesis's answers
// are tools/fixtures/synthesis.json. Pick, a chain opened; the Outline; the document - and saved (0382); the document read from Saved
// workflows; the Workflow map before a synthesis is written, with the bar that starts one, and after, with the thread's
// box, the pointer on it. An invented field trial, as the stack's has it.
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
  async function record() { return kept(await (await window.authService.fetch('/synthesis/' + PAGE.thread)).json()); }
  return {
    async pick() {           // Pick, the marks as suggested: the second line folded open, the first chain opened - its numbers and its plots
      thread(); SynthesisUI.records[PAGE.thread] = { record: {} }; SynthesisUI.open();
      await new Promise(r => setTimeout(r, 400));
      document.querySelector('#synthesisModal .sy-chain[data-chain="9001"] .txt').click();
    },
    async outline() {        // the Outline the call proposed, a section renamed
      thread(); SynthesisUI.records[PAGE.thread] = { record: {} }; SynthesisUI.open();
      await new Promise(r => setTimeout(r, 400));
      document.querySelector('#synthesisModal [data-act="next"]').click();
    },
    async doc(saved) {       // the document written: the map's box opens it; its bar offers Save - or reads Saved, the thread saved with it
      thread(saved); SynthesisUI.records[PAGE.thread] = { record: await record() }; SynthesisUI.open();
    },
    reader() { SynthesisUI.read(PAGE.thread, '9001'); },      // the document from Saved workflows: read only, the workflow a click away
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
