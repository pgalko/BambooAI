// The gallery's states of a report changed by hand (tools/render_gallery.py; analyst/edit.py, 0390): a finished analysis
// whose Answer tab is drawn from its report as the server keeps it - tools/fixtures/edit.json answers, an invented field
// trial as the stack's has it. A part of the report open in its box, where Edit on a selection put it; and a report that
// was changed: the tab says when, and the line under the report names the number typed by hand that no cell printed.
window.galleryEdit = (function () {
  // the analysis on the page: a chain of a thread, its run over, with its report as the server keeps it
  async function page(chain) {
    if (!document.querySelector('.selection-bar')) { SelectionUI.initialize(); ExplainUI.initialize(); SimplifyUI.initialize(); EditUI.initialize(); }
    const report = (await (await window.authService.fetch('/report/3/' + chain)).json()).report;
    const entry = { chain_id: chain, thread_id: 3, contentOutput: document.getElementById('contentOutput').innerHTML, reportHead: { title: report.title, sources: [] } };
    responses.push(entry); currentResponseIndex = responses.length - 1;
    Object.assign(currentData, { chain_id: chain, thread_id: 3, reportHead: entry.reportHead, simplifiedAnswer: null });
    activateTab('answer');
    return { entry, report };
  }
  // the tab's buttons, as the page puts them where an answer is drawn (the library that sets the formulas is not reached here, and the page's own step stops at it)
  function buttons() { const tab = document.getElementById('content-answer'); addPDFExportButton(tab); SimplifyUI.dress(tab); }
  // words of the answer selected, as the mouse selects them
  function select(words) {
    const walker = document.createTreeWalker(document.querySelector('#content-answer .markdown-content'), NodeFilter.SHOW_TEXT);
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
  return {
    async editing() {        // a part of the report being changed by hand: Edit on a selection has opened the paragraph where it stands - plain text, Save and Cancel under it
      const { report } = await page(21);
      updateTabContent('answer', report.technical.text + report.technical.under);
      buttons();
      window.EditUI.start(window.EditUI.part(select('is widest on clay')));
      // the box on a layer of its own: which layers a browser makes for a field varies from run to run, and a few pixels of the box's corners with it - the picture is the same every time
      await new Promise(done => setTimeout(done, 300));
      document.querySelector('#content-answer .xp-edit textarea').style.willChange = 'transform';
    },
    async edited() {         // ... and changed: the tab says when; the line under the report names the number typed that no cell printed
      const { entry, report } = await page(22);
      entry.report = report;
      window.EditUI.restore(entry);
      buttons();
    },
  };
})();
