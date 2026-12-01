// a render-only stand-in for marked (the CDN is blocked in the harness): paragraphs, headings, bold, numbered lists,
// quoted lines - as a text's blocks (lexer: their sources joined are the text; 0390) and as markup (parser; parse is the two)
window.marked = (() => {
  const inline = t => t.replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>').replace(/`(.+?)`/g, '<code>$1</code>');
  const item = l => l.match(/^\s*(\d+)\.\s+(.*)$/), head = l => l.match(/^(#{1,3})\s+(.*)$/), quote = l => l.match(/^>\s?(.*)$/), blank = l => l.trim() === '';
  // a text's blocks, in order: a heading; a numbered list - its items, the blank lines between them too; quoted lines;
  // a paragraph; and the blank lines between two blocks
  function lexer(md) {
    const lines = String(md).split('\n'), tokens = [];
    let i = 0;
    const take = (type, n, more) => { tokens.push(Object.assign({ type, raw: lines.slice(i, i + n).join('\n') + (i + n < lines.length ? '\n' : '') }, more)); i += n; };
    while (i < lines.length) {
      const h = head(lines[i]);
      let n = 1, last = 1;
      if (blank(lines[i])) { while (i + n < lines.length && blank(lines[i + n])) n++; take('space', n); }
      else if (h) take('heading', 1, { depth: h[1].length, text: h[2] });
      else if (item(lines[i])) {
        while (i + n < lines.length && (item(lines[i + n]) || blank(lines[i + n]))) { n++; if (item(lines[i + n - 1])) last = n; }
        take('list', last, { items: lines.slice(i, i + last).filter(item).map(l => item(l)[2]) });
      } else if (quote(lines[i])) { while (i + n < lines.length && quote(lines[i + n])) n++; take('blockquote', n, { text: lines.slice(i, i + n).map(l => quote(l)[1]).join(' ') }); }
      else { while (i + n < lines.length && !blank(lines[i + n]) && !item(lines[i + n]) && !head(lines[i + n]) && !quote(lines[i + n])) n++; take('paragraph', n, { text: lines.slice(i, i + n).join(' ') }); }
    }
    return tokens;
  }
  const parser = tokens => tokens.map(t => (t.type === 'heading' ? '<h' + t.depth + '>' + inline(t.text) + '</h' + t.depth + '>'
    : t.type === 'list' ? '<ol>' + t.items.map(x => '<li>' + inline(x) + '</li>').join('') + '</ol>' : t.type === 'blockquote' ? '<blockquote><p>' + inline(t.text) + '</p></blockquote>'
    : t.type === 'paragraph' ? '<p>' + inline(t.text) + '</p>' : '')).join('');
  return { lexer, parser, parse: md => parser(lexer(md)), setOptions() {} };
})();
