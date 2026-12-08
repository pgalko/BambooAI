// agent-instructions.js
(function() {
    'use strict';
    
    // Initialize modal
    function initializeModal() {
        if (!document.getElementById('agentInstructionsModal')) {
            const modalHtml = `
                <div id="agentInstructionsModal" class="agent-instructions-modal-container ui-modal-plain">
                    <div class="agent-instructions-modal-content ui-dlg lg">
                        <div class="agent-instructions-header ui-dlg-h">
                            <div><div id="agentInstructionsTitle" class="title">Prompt and reply</div><div class="sub">what the seat received and what it wrote back, from the run log</div></div>
                            <span class="sp"></span>
                            <button class="agent-instructions-close x">&times;</button>
                        </div>
                        <div class="agent-instructions-body ui-dlg-b">
                            <div class="instructions-section">
                                <div class="section-header" data-section="system">
                                    <svg class="expand-icon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                        <polyline points="6 9 12 15 18 9"></polyline>
                                    </svg>
                                    <span>System prompt (the contract)</span>
                                    <button class="copy-btn" data-section="system" title="Copy to clipboard">
                                        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                            <rect x="9" y="9" width="13" height="13" rx="2" ry="2"/>
                                            <path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/>
                                        </svg>
                                    </button>
                                </div>
                                <div class="section-content" id="systemInstructions"></div>
                            </div>
                            <div class="instructions-section">
                                <div class="section-header" data-section="user">
                                    <svg class="expand-icon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                        <polyline points="6 9 12 15 18 9"></polyline>
                                    </svg>
                                    <span>Turn prompt (data, question, note, cells, task)</span>
                                    <button class="copy-btn" data-section="user" title="Copy to clipboard">
                                        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                            <rect x="9" y="9" width="13" height="13" rx="2" ry="2"/>
                                            <path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/>
                                        </svg>
                                    </button>
                                </div>
                                <div class="section-content" id="userInstructions"></div>
                            </div>
                            <div class="tk-strip" id="tokenStrip" style="display: none"></div>
                            <div class="instructions-section" id="thinkingSection" style="display: none">
                                <div class="section-header" data-section="thinking">
                                    <svg class="expand-icon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                        <polyline points="6 9 12 15 18 9"></polyline>
                                    </svg>
                                    <span id="thinkingLabel">Thinking</span>
                                    <button class="copy-btn" data-section="thinking" title="Copy to clipboard">
                                        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                            <rect x="9" y="9" width="13" height="13" rx="2" ry="2"/>
                                            <path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/>
                                        </svg>
                                    </button>
                                </div>
                                <div class="section-content" id="thinkingInstructions"></div>
                            </div>
                            <div class="instructions-section">
                                <div class="section-header" data-section="reply">
                                    <svg class="expand-icon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                        <polyline points="6 9 12 15 18 9"></polyline>
                                    </svg>
                                    <span id="replyLabel">Reply (what the seat wrote back)</span>
                                    <button class="copy-btn" data-section="reply" title="Copy to clipboard">
                                        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                            <rect x="9" y="9" width="13" height="13" rx="2" ry="2"/>
                                            <path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/>
                                        </svg>
                                    </button>
                                </div>
                                <div class="section-content" id="replyInstructions"></div>
                            </div>
                        </div>
                    </div>
                </div>
            `;
            document.body.insertAdjacentHTML('beforeend', modalHtml);
            setupModalControls();
        }
    }
    
    // Setup modal controls
    function setupModalControls() {
        const modal = document.getElementById('agentInstructionsModal');
        const closeBtn = modal.querySelector('.agent-instructions-close');
        
        // Close button
        closeBtn.addEventListener('click', closeModal);
        
        // Background click
        modal.addEventListener('click', function(e) {
            if (e.target === modal) {
                closeModal();
            }
        });
        
        // Section expand/collapse
        modal.querySelectorAll('.section-header').forEach(header => {
            header.addEventListener('click', function(e) {
                if (!e.target.closest('.copy-btn')) {
                    const section = header.closest('.instructions-section');
                    section.classList.toggle('collapsed');
                }
            });
        });
        
        // a token, or a row of the strip's least sure, opens that token's choices; any other click in the dialog shuts them
        modal.addEventListener('click', function(e) {
            const go = e.target.closest('.tk-go');
            if (go) { branchFrom(go); return; }
            const row = e.target.closest('.tk-least');
            const token = row ? Array.from(modal.querySelectorAll('.tk')).find(t => t.dataset.part === row.dataset.part && t.dataset.i === row.dataset.i) : e.target.closest('.tk');
            if (token && row && typeof token.scrollIntoView === 'function') token.scrollIntoView({ block: 'center' });
            if (token) openChoices(token, !!row);
            else if (!e.target.closest('.tk-choices')) closeChoices();
        });

        // Copy buttons
        modal.querySelectorAll('.copy-btn').forEach(btn => {
            btn.addEventListener('click', function(e) {
                e.stopPropagation();
                const section = btn.dataset.section;
                copyToClipboard(section);
            });
        });
    }
    
    // Fetch and display instructions
    async function showInstructions(agent, chainId, call, button) {
        // `button`: the button pressed. The turn of the card it stands on is the turn a choice of the reply's tokens goes on from (0425)
        const card = button && typeof button.closest === 'function' ? button.closest('.sp-turn') : null, turn = card ? card.getAttribute('data-turn') : null;
        if (!chainId) {
            console.error('No chain ID available');
            if (window.showSystemMessage) {
                window.showSystemMessage('Chain ID not available yet. Please try again.', 'error');
            }
            return;
        }
        
        const modal = document.getElementById('agentInstructionsModal');
        const systemContent = document.getElementById('systemInstructions');
        const userContent = document.getElementById('userInstructions');
        const replyContent = document.getElementById('replyInstructions');
        const title = document.getElementById('agentInstructionsTitle');
        
        // Show loading state
        modal.style.display = 'flex';
        title.textContent = `Prompt and reply - ${agent}`;
        systemContent.innerHTML = '<div class="loading">Loading...</div>';
        userContent.innerHTML = '<div class="loading">Loading...</div>';
        replyContent.innerHTML = '<div class="loading">Loading...</div>';
        delete replyContent.dataset.rawContent;              // nothing of the call shown before is left to copy
        showTokens(null);
        
        try {
            const response = await window.authService.fetch(
                `/api/agent-instructions/${chainId}/${agent}` + (call ? `?call=${encodeURIComponent(call)}` : '')
            );
            
            if (!response.ok) throw new Error('Failed to fetch instructions');
            
            const data = await response.json();
            
            // Update title
            title.textContent = `Prompt and reply - ${agent}` + (data.call ? ` (call ${data.call} of ${data.calls})` : '');
            
            // Format and display content
            systemContent.innerHTML = formatInstructionContent(data.system);
            userContent.innerHTML = formatInstructionContent(data.user);
            replyContent.innerHTML = formatReply(data.reply);
            
            // Store raw content for copying
            systemContent.dataset.rawContent = data.system;
            userContent.dataset.rawContent = data.user;
            if (data.reply) replyContent.dataset.rawContent = data.reply;
            showTokens(data.tokens);
            asked = { chain: chainId, turn, mark: data.mark || '', branch: !!data.branch };
            
        } catch (error) {
            console.error('Error fetching instructions:', error);
            systemContent.innerHTML = '<div class="error">Failed to load instructions</div>';
            userContent.innerHTML = '<div class="error">Failed to load instructions</div>';
            replyContent.innerHTML = '<div class="error">Failed to load the reply</div>';
        }
    }
    
    // Format instruction content with special handling
    function formatInstructionContent(content) {
        if (!content) return '<div class="empty">No instructions available</div>';
        
        // Escape HTML first to prevent XSS
        let formatted = escapeHtml(content);
        
        // Highlight XML-like tags
        formatted = highlightXmlTags(formatted);
        
        // Format data sections (no tables, just aligned text)
        formatted = formatDataSections(formatted);
        
        // Convert line breaks for readability - but don't double them
        formatted = formatted.replace(/\n/g, '<br>');
        
        return `<div class="instruction-content">${formatted}</div>`;
    }
    
    // What the seat wrote back (0422), as written: escaped, and nothing else done to it. The section keeps a text's line
    // ends and its spaces, so a cell's code stands as the model indented it - the prompts' formatting trims the lines
    // it takes for data, which code must not be
    function formatReply(content) {
        if (!content) return '<div class="empty">The run log holds no reply for this call</div>';
        return `<div class="instruction-content">${escapeHtml(content)}</div>`;
    }

    // ---- the token view (0423, docs/TOKEN_VIEW_DESIGN.md) ------------------------------------------------------------
    // A call whose tokens were kept - the Analyst's, on a server that runs the model itself, with the switch on - shows
    // what the model wrote token by token: its thinking, then its reply, each token in the colour of the share the model
    // gave it. A strip over the two says what the colours mean and names the tokens the model was least sure of; a
    // click on a token lists the choices it had there. A call without tokens is shown as before: its reply as text.
    let kept = null;                       // the tokens of the call on screen - { thinking, reply, whole } - or null
    let box = null;                        // the choices of the token that was clicked, where they are open
    let asked = null;                      // the call on screen: {chain, turn, mark, branch: a choice of its tokens can be gone on from}
    const WORDS = {
        thinking: n => `Thinking (${n} ${n === 1 ? 'token' : 'tokens'})`, reply: 'Reply (what the seat wrote back)',
        replyOf: n => `Reply (${n} ${n === 1 ? 'token' : 'tokens'})`,
        means: 'The colour shows how sure the model was of each token. Click a token for its other choices.',
        sure: 'sure', unsure: 'unsure', least: 'Least sure', also: 'also', written: 'written', part: { thinking: 'thinking', reply: 'reply' },
        branch: 'Branch', branchSaid: 'Go on from here with this token in place of the one written',
        began: (n, taken) => (n ? `The first ${n} ${n === 1 ? 'token is' : 'tokens are'} kept (underlined) and can still be branched from. ` : '') + `Chosen by hand (ringed): ${taken}.`,
        where: (part, i, n) => `${part} \u00b7 token ${i + 1} of ${n}`,
        notWhole: 'Some tokens of this call came without their numbers.'
    };
    const pct = share => Math.round(share * 100) + '%';
    const quoted = text => '"' + text.replace(/\n/g, '\u21b5') + '"';        // a token as it is named: its spaces kept, a line's end as a mark

    // A share as the two numbers the stylesheet colours a token by: the hue - green where the model was sure, through
    // yellow, to red where it was not - and the strength, faint to strong the same way
    function tint(share) {
        const p = Math.max(0, Math.min(1, share));
        const hue = p >= 0.5 ? 45 + (p - 0.5) * 180 : Math.max(0, (p - 0.2) * 150);
        return `--tk-h:${Math.round(hue)};--tk-a:${Math.min(0.52, 0.1 + (1 - p) * 0.55).toFixed(2)}`;
    }

    // A part of what the model wrote, token by token: each token its own piece, a line's end shown where it was written
    function tokensHtml(part, list) {
        return '<div class="instruction-content tk-run">' + list.map((t, i) =>
            `<span class="tk${t[3] === 'kept' || t[3] === 'chosen' ? ' ' + t[3] : ''}" data-part="${part}" data-i="${i}"` + (typeof t[1] === 'number' ? ` style="${tint(t[1])}"` : '') + '>'
            + escapeHtml(t[0]).replace(/\n/g, '\u21b5\n') + '</span>').join('') + '</div>';
    }

    // The strip: what the colours mean, the scale, and the three tokens with the lowest share - a blank or a line's end
    // is none of them - each with the other choices the model had. For a reply that had a start (0425): how many of its
    // tokens are kept from the reply it went on from, and which were chosen by hand
    function stripHtml(tokens) {
        const begun = ['thinking', 'reply'].reduce((got, part) => got.concat((tokens[part] || []).filter(t => t[3])), []);
        const taken = begun.filter(t => t[3] === 'chosen');
        const all = [];
        ['thinking', 'reply'].forEach(part => (tokens[part] || []).forEach((t, i) => { if (typeof t[1] === 'number' && t[0].trim()) all.push({ part, i, t }); }));
        const least = all.sort((a, b) => a.t[1] - b.t[1]).slice(0, 3);
        const scale = [0.99, 0.8, 0.6, 0.4, 0.2].map(p => `<span class="tk-swatch" style="${tint(p)}"></span>`).join('');
        const row = x => {
            const others = (x.t[2] || []).filter(c => c[0] !== x.t[0] && typeof c[1] === 'number').slice(0, 2);
            return `<button type="button" class="tk-least" data-part="${x.part}" data-i="${x.i}"><span class="w">${WORDS.part[x.part]}</span>`
                + `<span class="tk-chip" style="${tint(x.t[1])}">${escapeHtml(quoted(x.t[0]))}</span><span class="p">${pct(x.t[1])}</span>`
                + (others.length ? `<span class="k">${WORDS.also}</span><span class="o">${others.map(c => escapeHtml(quoted(c[0])) + ' ' + pct(c[1])).join('   ')}</span>` : '') + '</button>';
        };
        return `<div class="tk-means"><span class="t">${WORDS.means}</span><span class="k">${WORDS.sure}</span><span class="tk-scale" aria-hidden="true">${scale}</span><span class="k">${WORDS.unsure}</span></div>`
            + (taken.length ? `<div class="tk-began">${WORDS.began(begun.length - taken.length, taken.map(t => escapeHtml(quoted(t[0]))).join(', '))}</div>` : '')
            + (least.length ? `<div class="tk-leasts"><span class="hd">${WORDS.least}</span><div class="rows">${least.map(row).join('')}</div></div>` : '')
            + (tokens.whole ? '' : `<div class="tk-note">${WORDS.notWhole}</div>`);
    }

    // The call's tokens on screen, or none: the strip, the thinking's section, the reply token by token. With tokens the
    // two prompts are shut, so that what the model wrote is in view - a click opens one -; without, all is as it was
    function showTokens(tokens) {
        const modal = document.getElementById('agentInstructionsModal'), strip = document.getElementById('tokenStrip');
        const section = document.getElementById('thinkingSection'), thinking = document.getElementById('thinkingInstructions');
        closeChoices();
        kept = tokens && ((tokens.thinking || []).length || (tokens.reply || []).length) ? { thinking: tokens.thinking || [], reply: tokens.reply || [], whole: !!tokens.whole } : null;
        const thought = kept ? kept.thinking.length : 0, said = kept ? kept.reply.length : 0;
        modal.classList.toggle('tokens', !!kept);
        strip.style.display = kept ? '' : 'none';
        strip.innerHTML = kept ? stripHtml(kept) : '';
        section.style.display = thought ? '' : 'none';
        thinking.innerHTML = thought ? tokensHtml('thinking', kept.thinking) : '';
        if (thought) thinking.dataset.rawContent = kept.thinking.map(t => t[0]).join(''); else delete thinking.dataset.rawContent;
        document.getElementById('thinkingLabel').textContent = thought ? WORDS.thinking(thought) : 'Thinking';
        document.getElementById('replyLabel').textContent = said ? WORDS.replyOf(said) : WORDS.reply;
        if (said) document.getElementById('replyInstructions').innerHTML = tokensHtml('reply', kept.reply);
        modal.querySelectorAll('.instructions-section').forEach(s => {
            const of = s.querySelector('.section-header').dataset.section;
            s.classList.toggle('collapsed', !!kept && (of === 'system' || of === 'user'));
        });
    }

    function closeChoices() {
        if (box) box.remove();
        box = null;
        const modal = document.getElementById('agentInstructionsModal');
        if (modal) modal.querySelectorAll('.picked').forEach(t => t.classList.remove('picked'));
    }

    // A token's choices: where it stands, the tokens the model rated highest there with their shares, and which was
    // written - listed too where it was none of them. A second click on the token shuts them; `stay` keeps them open
    function openChoices(el, stay) {
        const part = el.dataset.part, i = Number(el.dataset.i), t = kept && kept[part] && kept[part][i];
        const again = el.classList.contains('picked');
        closeChoices();
        if (!t || (again && !stay)) return;
        const rows = (t[2] || []).map((c, k) => ({ text: c[0], share: c[1], written: c[0] === t[0], k })).filter(r => typeof r.share === 'number').slice(0, 3);
        const go = r => (asked && asked.branch && r.text && r.k != null       // a choice that was not written can be gone on from (0425)
            ? `<button type="button" class="ui-btn tk-go" data-choice="${r.k}" title="${WORDS.branchSaid}">${WORDS.branch}</button>` : '');
        if (!rows.some(r => r.written) && typeof t[1] === 'number') rows.push({ text: t[0], share: t[1], written: true });
        box = document.createElement('div');
        box.className = 'tk-choices';
        box.innerHTML = `<div class="at">${WORDS.where(WORDS.part[part], i, kept[part].length)}</div>` + rows.map(r =>
            `<div class="row"><span class="c">${escapeHtml(quoted(r.text))}</span><span class="p">${pct(r.share)}</span>`
            + `<span class="bar" aria-hidden="true"><i style="width:${Math.max(2, Math.round(r.share * 72))}px"></i></span>`
            + (r.written ? `<span class="tag">${WORDS.written}</span>` : go(r)) + '</div>').join('');
        el.classList.add('picked');
        const body = el.closest('.agent-instructions-body');
        body.appendChild(box);
        if (typeof el.getBoundingClientRect === 'function') {     // under the token, and inside the dialog
            const a = el.getBoundingClientRect(), b = body.getBoundingClientRect();
            box.style.left = Math.max(8, Math.min(a.left - b.left + body.scrollLeft, body.clientWidth - 336)) + 'px';
            box.style.top = (a.bottom - b.top + body.scrollTop + 5) + 'px';
        }
    }

    // A choice taken (0425, docs/TOKEN_VIEW_DESIGN.md section 6.3): the analysis goes on from the token whose choices are open,
    // with this choice in place of the token written - a branch, started at once and without a hint (branch.js)
    function branchFrom(button) {
        const modal = document.getElementById('agentInstructionsModal'), picked = modal ? modal.querySelector('.picked') : null;
        if (!picked || !asked || typeof handleQuerySubmit !== 'function') return;
        const token = { chain: asked.chain, turn: asked.turn, mark: asked.mark, part: picked.dataset.part, i: Number(picked.dataset.i), choice: Number(button.dataset.choice) };
        closeModal();
        handleQuerySubmit({ token });
    }

    // Highlight XML tags
    function highlightXmlTags(content) {
        // Match escaped XML-like tags and wrap them
        return content.replace(
            /&lt;([^&]+)&gt;/g,
            '<span class="xml-tag">&lt;$1&gt;</span>'
        );
    }
    
    function formatDataSections(content) {
        // Split content into lines
        const lines = content.split('\n');
        let result = [];
        let dataLines = [];
        let inDataSection = false;
        
        for (let i = 0; i < lines.length; i++) {
            const line = lines[i].trim();
            
            // Check if this line looks like structured data
            const hasMultipleColons = (line.match(/:/g) || []).length >= 2;
            const hasMultiplePipes = (line.match(/\|/g) || []).length >= 2;
            const hasMultipleSpaces = line.includes('  '); // Multiple spaces indicate columns
            
            if (hasMultipleColons || hasMultiplePipes || (hasMultipleSpaces && line.split(/\s{2,}/).length > 2)) {
                if (!inDataSection) {
                    inDataSection = true;
                    dataLines = [];
                }
                dataLines.push(line);
            } else if (inDataSection) {
                // End of data section - format collected lines
                if (dataLines.length > 0) {
                    // Just add the lines with preserved spacing, no special formatting
                    dataLines.forEach(dataLine => {
                        result.push(dataLine);
                    });
                }
                inDataSection = false;
                dataLines = [];
                result.push(lines[i]); // Add current non-data line
            } else {
                result.push(lines[i]);
            }
        }
        
        // Handle any remaining data lines
        if (dataLines.length > 0) {
            dataLines.forEach(dataLine => {
                result.push(dataLine);
            });
        }
        
        return result.join('\n');
    }
    
    // what the page says when a section has been copied (0422: the reply is one of them)
    const COPIED = { system: 'System prompt copied', user: 'Turn prompt copied', thinking: 'Thinking copied', reply: 'Reply copied' };

    // Copy to clipboard
    function copyToClipboard(section) {
        const content = document.getElementById(`${section}Instructions`);
        const rawContent = content.dataset.rawContent;
        
        if (!rawContent) return;
        
        navigator.clipboard.writeText(rawContent).then(() => {
            if (window.showSystemMessage) {
                window.showSystemMessage(COPIED[section] || 'Copied', 'success');
            }
        }).catch(err => {
            console.error('Failed to copy:', err);
            if (window.showSystemMessage) {
                window.showSystemMessage('Failed to copy to clipboard', 'error');
            }
        });
    }
    
    // Close modal
    function closeModal() {
        const modal = document.getElementById('agentInstructionsModal');
        modal.style.display = 'none';
        
        // Reset expanded/collapsed states
        modal.querySelectorAll('.instructions-section.collapsed').forEach(section => {
            section.classList.remove('collapsed');
        });
    }
    
    // Helper function to escape HTML
    function escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }
    
    // the restored-chain path (workflow-management.js) rebinds its buttons and calls this name (2026-09-10)
    window.showAgentInstructions = showInstructions;

    // Setup event delegation for instruction buttons
    function setupButtonHandlers() {
        document.addEventListener('click', function(e) {
            const btn = e.target.closest('.agent-instructions-btn');
            if (btn) {
                const agent = btn.dataset.agent;
                const chainId = btn.dataset.chain;
                const call = btn.dataset.call;
                console.log('Clicked instructions for agent:', agent, 'Chain:', chainId, 'call:', call);
                showInstructions(agent, chainId, call, btn);
            }
        });
    }
    
    // Export for external use if needed
    window.AgentInstructions = {
        showInstructions: showInstructions,
        initialize: function() {
            console.log('Initializing Agent Instructions module...');
            initializeModal();
            setupButtonHandlers();
        }
    };
    // started by the app, with the page's other modules (core.js) - once: started twice it hears every press twice
})();