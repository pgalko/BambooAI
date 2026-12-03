

def walk_dictation(page, mod, wa, edition, user):
    """Dictation (0370), last and in a workflow of its own, with nothing loaded. The browser records from its stand-in microphone; the app's route, seat and log run for real, and the speech
    service's one request is answered by the stack with the scenario's words. A take thrown away with Esc, a microphone the browser refuses, then a take written down into the box, sent as the
    question it is - and logged with the first call of that analysis."""
    page.evaluate("() => { handleNewConversation(); }")
    page.wait_for_url("**/?new=true", timeout=60000)
    page.wait_for_selector("#queryInput", state="visible", timeout=60000)
    page.app_ready()
    page.wait_for_function("() => /Ready|Local|Docker/.test(document.querySelector('#containerStatusText').textContent)", timeout=60000)
    page.wait_for_selector("#dictateButton", state="visible", timeout=15000)
    if page.evaluate("() => document.getElementById('architectSwitch').getAttribute('aria-pressed')") == "true":
        page.click("#architectSwitch")
    journal = os.path.join(wa, "dictation_takes.jsonl")
    sent = lambda: [json.loads(ln) for ln in open(journal, encoding="utf-8")] if os.path.exists(journal) else []      # noqa: E731
    state = lambda: page.evaluate("""() => { const box = e => { const r = e.getBoundingClientRect(); return { l: r.left, r: r.right, mid: (r.top + r.bottom) / 2, w: r.width, h: r.height }; };      // noqa: E731
        const b = document.getElementById('dictateButton'), send = document.getElementById('submitQuery'), input = document.getElementById('queryInput'), wrap = input.closest('.textarea-container');
        const live = wrap.querySelector('.dictate-live'), says = wrap.querySelector('.dictate-says'), line = says.querySelector('span'), shown = e => getComputedStyle(e).display !== 'none';
        return { button: box(b), send: box(send), title: b.title, off: b.disabled, state: wrap.classList.contains('dictate-recording') ? 'recording' : (wrap.classList.contains('dictate-writing') ? 'writing' : 'idle'),
                 icon: shown(b.querySelector('svg')), mark: shown(b.querySelector('i')), live: shown(live), liveBox: box(live), time: live.querySelector('.t').textContent,
                 bars: [...live.querySelectorAll('.bars b')].map(x => Math.round(x.getBoundingClientRect().height)), says: shown(says) ? line.textContent : null, line: box(line), input: box(input),
                 hint: getComputedStyle(input, '::placeholder').color, dim: getComputedStyle(send).opacity, text: input.value, focus: document.activeElement.id, holds: DictationUI.holds(),
                 colours: (() => { const probe = document.createElement('i'); probe.style.color = 'var(--c-fail)'; document.body.appendChild(probe); const fail = getComputedStyle(probe).color; probe.remove();
                     const mark = getComputedStyle(b.querySelector('i')), bar = getComputedStyle(live.querySelector('.bars b')), own = getComputedStyle(b);
                     return { red: [mark.backgroundColor, bar.backgroundColor, own.backgroundColor, own.boxShadow].filter(c => c.includes(fail)).length, mark: mark.backgroundColor, text: getComputedStyle(input).color,
                              ring: (own.boxShadow.match(/rgba?\\(/g) || []).length }; })(),
                 chains: responses.length, running: queryRunning, popup: getComputedStyle(document.getElementById('summaryPopup')).display !== 'none' ? document.getElementById('summaryContent').textContent : '' }; }""")
    rows0, month0, rest = len(usage_rows(wa, edition, user)), month_queries(page), state()
    told = page.evaluate("async () => { const r = await window.authService.fetch('/dictate'); return [r.status, await r.json()]; }")
    check("dictation (0370): the server says a take can be written down here, three minutes at the most, and the query box has its microphone - a button left of the send button, in line "
          "with it and as large (0371), that says Dictate; at rest there is no level, no time and no line in the box",
          told == [200, {"available": True, "seconds": 180}] and rest["title"] == "Dictate" and rest["state"] == "idle" and rest["icon"] and not rest["mark"] and not rest["live"] and rest["says"] is None
          and 4 <= rest["send"]["l"] - rest["button"]["r"] <= 10 and abs(rest["button"]["mid"] - rest["send"]["mid"]) < 1.5 and (rest["button"]["w"], rest["button"]["h"]) == (rest["send"]["w"], rest["send"]["h"]) == (24, 24)
          and rest["dim"] == "1" and not rest["holds"], (told, rest))
    own_hint = rest["hint"]
    page.click("#dictateButton")
    page.wait_for_function("() => document.querySelector('.textarea-container').classList.contains('dictate-recording')", timeout=10000)
    page.wait_for_function("() => [...document.querySelectorAll('.dictate-live .bars b')].some(b => b.getBoundingClientRect().height > 8)", timeout=10000)      # the stand-in microphone's voice
    page.wait_for_function("() => document.querySelector('.dictate-live .t').textContent === '0:01'", timeout=10000)
    rec = state()
    check("a click starts a take, recorded from the browser's microphone: the button is a red square that says what a click does, the time counts beside it and the level moves with the "
          "sound - both left of the button, clear of it. The empty box says it is listening, where its own hint stood, which is hidden meanwhile; the send button is dimmed. All of it in "
          "the page's neutral colours (0371): the square in the text's colour, one thin ring around the button, no red anywhere",
          rec["state"] == "recording" and rec["title"] == "Stop, and write down what you said" and rec["mark"] and not rec["icon"] and rec["live"] and rec["time"] == "0:01" and len(rec["bars"]) == 7
          and max(rec["bars"]) > 8 and min(rec["bars"]) < max(rec["bars"]) and rec["liveBox"]["r"] < rec["button"]["l"] and abs(rec["liveBox"]["mid"] - rec["button"]["mid"]) < 2
          and rec["says"] == "Listening… press the square when you are done" and abs(rec["line"]["l"] - rec["input"]["l"] - 12) < 1.5 and rec["line"]["mid"] < rec["input"]["mid"] + 2
          and rec["hint"] == "rgba(0, 0, 0, 0)" and own_hint != rec["hint"] and rec["dim"] == "0.35" and rec["holds"]
          and rec["colours"]["red"] == 0 and rec["colours"]["mark"] == rec["colours"]["text"] and rec["colours"]["ring"] == 1 and (rec["button"]["w"], rec["button"]["h"]) == (24, 24), rec)
    page.fill("#queryInput", "Typed before the take")
    page.keyboard.press("Control+Enter")
    page.wait_for_timeout(400)
    held = state()
    page.keyboard.press("Escape")
    page.wait_for_function("() => !DictationUI.holds()", timeout=5000)
    page.wait_for_timeout(400)
    gone = state()
    check("with words typed in the box the line is not shown, and a typed send waits for the take: nothing starts. Esc throws the take away: the microphone is at rest, the box holds what "
          "was typed, nothing went to the speech service and nothing is on the records",
          held["says"] is None and held["state"] == "recording" and held["chains"] == 0 and not held["running"] and held["text"] == "Typed before the take"
          and gone["state"] == "idle" and gone["title"] == "Dictate" and gone["text"] == "Typed before the take" and not gone["live"] and gone["dim"] == "1" and gone["chains"] == 0 and not gone["running"]
          and sent() == [] and len(usage_rows(wa, edition, user)) == rows0, (held, gone, sent()))
    page.evaluate("""() => { window.__mic = navigator.mediaDevices.getUserMedia.bind(navigator.mediaDevices);
        navigator.mediaDevices.getUserMedia = () => Promise.reject(Object.assign(new Error('denied'), { name: 'NotAllowedError' })); }""")
    page.click("#dictateButton")
    page.wait_for_function("() => getComputedStyle(document.getElementById('summaryPopup')).display !== 'none'", timeout=5000)
    refused = state()
    page.evaluate("() => { navigator.mediaDevices.getUserMedia = window.__mic; document.getElementById('summaryPopup').style.display = 'none'; }")
    check("a browser that does not allow the microphone: the page says what to do, in its message box, and no take starts",
          refused["popup"].endswith("The browser did not allow the microphone. Allow it for this site, then press the microphone again.") and refused["state"] == "idle" and not refused["holds"], refused)
    page.fill("#queryInput", "")
    page.click("#dictateButton")
    page.wait_for_function("() => document.querySelector('.textarea-container').classList.contains('dictate-recording')", timeout=10000)
    page.wait_for_timeout(1300)
    page.click("#dictateButton")
    page.wait_for_function("(words) => document.getElementById('queryInput').value === words", arg=mod.DICTATED, timeout=30000)
    page.wait_for_timeout(300)
    done, takes = state(), sent()
    check("a click on the square ends the take and has it written down: the recording goes to the Dictation seat's speech model in one request - the model the template seats, the "
          "recording in the format the browser recorded, and nothing else - and the words stand in the box, with the cursor there. Nothing is sent: no analysis started, no query "
          "counted, nothing on the records yet",
          done["state"] == "idle" and done["text"] == mod.DICTATED and done["focus"] == "queryInput" and done["chains"] == 0 and not done["running"] and done["popup"] == ""
          and len(takes) == 1 and takes[0]["key"] == "stack-search-key" and takes[0]["model"] == "openai/gpt-transcribe" and takes[0]["format"] == "webm" and takes[0]["bytes"] > 1000
          and takes[0]["fields"] == ["input_audio", "model"] and len(usage_rows(wa, edition, user)) == rows0 and month_queries(page) == month0, (done, takes))
    page.click("#submitQuery")
    wait_run_end(page, 1)
    new = usage_rows(wa, edition, user)[rows0:]
    ran = page.evaluate("() => ({ chain: String(responses[0].chain_id), asked: responses[0].queryText, done: document.querySelector('.sp-done').textContent, "
                        "cost: Number(document.querySelector('.sp-done').getAttribute('data-cost')), box: document.getElementById('queryInput').value })")
    first = new[0] if new else {}
    check("sent, the dictated words are the question of an analysis like any typed one. The take is logged with that analysis' first call, under its chain: the Dictation seat's row, with "
          "the speech model, no tokens and the cost the speech service reported - and no other row of the kind. The run's cost on its closing card has the take's in it; one query is "
          "counted, the analysis",
          ran["asked"] == mod.DICTATED and "Replay reproduced" in ran["done"] and ran["box"] == ""
          and (str(first.get("agent")), str(first.get("chain_id")), str(first.get("model")), int(first.get("prompt_tokens") or 0), int(first.get("completion_tokens") or 0)) == ("Dictation", ran["chain"], "openai/gpt-transcribe", 0, 0)
          and abs(float(first.get("cost") or 0) - 0.0004) < 1e-9 and [str(r.get("agent")) for r in new].count("Dictation") == 1 and {str(r.get("chain_id")) for r in new} == {ran["chain"]}
          and abs(ran["cost"] - sum(float(r.get("cost") or 0) for r in new)) < 1e-3 and ran["cost"] >= 0.0004
          and month_queries(page) == month0 + (1 if edition == "hosted" else 0) and len(sent()) == 1, (ran, [(r.get("agent"), r.get("chain_id"), r.get("cost")) for r in new], month0))
