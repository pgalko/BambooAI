// dictation.js - the query box's microphone (2026-11-28, the product owner: a question is often easier said than
// typed, and with the Pathfinder most of all). What the person says is written down by a speech model on the server
// (POST /dictate) and put into the box as spoken.
//
//   idle        a microphone beside the send button. A click asks the browser for the microphone and starts a take
//   recording   the button is a stop button, with a moving level and the time beside it. A click ends the take and has
//               it written down, and so does the longest take the server allows; Esc throws it away
//   writing     the take is with the server, and the button turns. Esc throws away the words that come
//
// The words go into the box after anything typed there. Nothing is sent: the person reads, edits and presses send.
// While a take is made or written down a typed send waits (holds), and the empty box says what is going on.
// The microphone is shown only where dictation can run: the browser can record - which needs a secure address,
// https or localhost - and the server says the speech model can be reached (GET /dictate). The recording is not kept
// anywhere. The page's words sit in WORDS; nothing here reaches a prompt.
//
// window.DictationUI = { initialize, holds, build }

(function () {
    'use strict';

    const WORDS = {
        start: 'Dictate', stop: 'Stop, and write down what you said',
        listening: 'Listening… press the square when you are done', writing: 'Writing down what you said…',
        refused: 'The browser did not allow the microphone. Allow it for this site, then press the microphone again.',
        noMic: 'No working microphone was found.', nothing: 'Nothing was heard. Check the microphone and try again.',
        failed: 'What you said was not written down', unreachable: 'the server could not be reached'
    };
    const TYPES = ['audio/webm;codecs=opus', 'audio/webm', 'audio/mp4', 'audio/ogg;codecs=opus'];      // a take is recorded in the first of these the browser has
    const BITS = 32000;       // bits a second, enough for speech: the longest take is under a megabyte
    const BARS = 7;           // the level's bars: the last moments, the newest on the right
    const TICK = 100;         // milliseconds between two readings of the level and the time
    let limit = 0;            // the longest take, in seconds: the server's
    let state = 'idle';       // idle | recording | writing
    let opening = false;      // the browser is being asked for the microphone
    let take = null;          // the take being recorded: its stream, its recorder and the pieces recorded, when it started, its level
    let awaited = 0;          // the take whose words are awaited; one thrown away meanwhile is not that take any more

    function byId(id) { return document.getElementById(id); }
    function say(text) { if (typeof showSystemMessage === 'function') showSystemMessage(text); }
    function parts(html) { const d = document.createElement('div'); d.innerHTML = html; return [...d.children]; }
    function clock(seconds) { return Math.floor(seconds / 60) + ':' + String(Math.floor(seconds % 60)).padStart(2, '0'); }

    // ------------------------------------------------------------ builders (pure: return HTML)
    const build = {
        // what the empty box says while a take is made or written down: it stands where the box's own hint does
        says() { return '<div class="dictate-says"><span></span></div>'; },
        // the level and the time, and the button: before the send button
        controls() {
            return '<span class="dictate-live"><span class="bars">' + '<b></b>'.repeat(BARS) + '</span><span class="t">' + clock(0) + '</span></span>' +
                '<button type="button" id="dictateButton" class="dictate-button"><svg viewBox="0 0 24 24"><path d="M12 2a3 3 0 0 0-3 3v7a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3Z"/>' +
                '<path d="M19 10v2a7 7 0 0 1-14 0v-2"/><line x1="12" x2="12" y1="19" y2="22"/></svg><i></i></button>';
        }
    };

    // ------------------------------------------------------------ the box as the state has it
    function become(next) {
        const box = byId('queryInput').closest('.textarea-container'), button = byId('dictateButton');
        const word = next === 'recording' ? WORDS.stop : (next === 'writing' ? WORDS.writing : WORDS.start);
        state = next;
        box.classList.toggle('dictate-recording', state === 'recording');
        box.classList.toggle('dictate-writing', state === 'writing');
        box.querySelector('.dictate-says span').textContent = state === 'recording' ? WORDS.listening : (state === 'writing' ? WORDS.writing : '');
        button.title = word;
        button.setAttribute('aria-label', word);
        button.disabled = state === 'writing';
    }
    // The words in the box, after anything typed there; the box grows to them, and the cursor stands at their end
    function put(text) {
        const input = byId('queryInput'), had = input.value.replace(/\s+$/, '');
        input.value = had ? had + ' ' + text : text;
        input.dispatchEvent(new Event('input', { bubbles: true }));
        input.focus();
        input.setSelectionRange(input.value.length, input.value.length);
    }

    // ------------------------------------------------------------ a take
    // How loud the last moment was, 0 to 1: the widest swing of the wave around its middle
    function level(t) {
        let peak = 0;
        t.analyser.getByteTimeDomainData(t.wave);
        for (const v of t.wave) peak = Math.max(peak, Math.abs(v - 128));
        return Math.min(1, peak / 64);
    }
    // The time and the level beside the button; at the longest take the recording ends and is written down
    function tick() {
        const t = take, seconds = (Date.now() - t.started) / 1000, live = document.querySelector('.dictate-live');
        live.querySelector('.t').textContent = clock(Math.min(seconds, limit));
        if (t.analyser) {
            t.levels = t.levels.slice(1).concat(level(t));
            live.querySelectorAll('.bars b').forEach((bar, i) => { bar.style.height = (3 + Math.round(13 * t.levels[i])) + 'px'; });
        }
        if (seconds >= limit) end(true);
    }
    function record(stream) {
        const type = TYPES.find(one => MediaRecorder.isTypeSupported(one)), Sound = window.AudioContext || window.webkitAudioContext;
        const t = { stream, chunks: [], started: Date.now(), levels: new Array(BARS).fill(0), ask: null };
        t.recorder = new MediaRecorder(stream, Object.assign({ audioBitsPerSecond: BITS }, type ? { mimeType: type } : {}));
        t.recorder.ondataavailable = e => { if (e.data && e.data.size) t.chunks.push(e.data); };
        t.recorder.onstop = () => recorded(t);
        t.recorder.start();
        if (Sound) {                                             // the level: the microphone's wave, read as it comes
            t.sound = new Sound();
            t.analyser = t.sound.createAnalyser();
            t.analyser.fftSize = 256;
            t.wave = new Uint8Array(t.analyser.fftSize);
            t.sound.createMediaStreamSource(stream).connect(t.analyser);
        }
        take = t;
        t.ticker = setInterval(tick, TICK);
        become('recording');
        tick();
    }
    // The recording ends: to be written down (keep), or thrown away. The microphone is let go at once
    function end(keep) {
        const t = take;
        take = null;
        clearInterval(t.ticker);
        t.ask = keep ? ++awaited : null;
        become(keep ? 'writing' : 'idle');
        t.recorder.stop();                                       // its last piece comes, then recorded()
        t.stream.getTracks().forEach(track => track.stop());
        if (t.sound) t.sound.close();
    }
    function recorded(t) {
        const blob = new Blob(t.chunks, { type: t.recorder.mimeType });
        if (t.ask !== awaited) return;                           // thrown away
        if (!blob.size) { become('idle'); say(WORDS.nothing); return; }
        window.authService.fetch('/dictate', { method: 'POST', headers: { 'Content-Type': blob.type }, body: blob })
            .then(r => r.json().then(d => [r.ok, d], () => [r.ok, {}]))
            .then(([ok, d]) => {
                const text = String(d.text || '').trim();
                if (t.ask !== awaited) return;
                become('idle');
                if (!ok) say(d.message || WORDS.failed + '.');
                else if (!text) say(WORDS.nothing);
                else put(text);
            }, () => { if (t.ask === awaited) { become('idle'); say(WORDS.failed + ': ' + WORDS.unreachable + '.'); } });
    }

    // ------------------------------------------------------------ the button, and Esc
    function press() {
        if (state === 'recording') { end(true); return; }
        if (state !== 'idle' || opening || byId('queryInput').disabled) return;      // a locked box takes no words
        opening = true;
        navigator.mediaDevices.getUserMedia({ audio: true })
            .then(record)
            .catch(err => say(err && (err.name === 'NotAllowedError' || err.name === 'SecurityError') ? WORDS.refused : WORDS.noMic))      // a take that cannot start, whatever stops it
            .then(() => { opening = false; });
    }
    function onKey(e) {
        if (e.key !== 'Escape' || state === 'idle') return;
        e.preventDefault();
        e.stopPropagation();                                     // this Esc is the take's: nothing else on the page closes with it
        if (state === 'recording') end(false);
        else { awaited++; become('idle'); }
    }
    // A take is being made or written down: a typed send waits for its words
    function holds() { return state !== 'idle'; }

    function initialize() {
        const input = byId('queryInput'), send = byId('submitQuery');
        if (!input || !send || !navigator.mediaDevices || typeof MediaRecorder === 'undefined') return;      // this browser cannot record here: no microphone is shown
        window.authService.fetch('/dictate').then(r => (r.ok ? r.json() : {})).then(d => {
            if (!d.available) return;
            limit = d.seconds;
            input.before(...parts(build.says()));
            send.before(...parts(build.controls()));
            byId('dictateButton').addEventListener('click', press);
            document.addEventListener('keydown', onKey, true);
            become('idle');
        }).catch(() => { /* the server did not say: no microphone is shown */ });
    }

    window.DictationUI = { initialize, holds, build };
})();
