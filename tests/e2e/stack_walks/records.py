

def turn_prompt(page, turn):
    """The prompt a turn's card received, through its prompt button."""
    page.click(f'.sp-turn[data-turn="{turn}"] .sp-prompt')
    page.wait_for_function("() => { const u = document.getElementById('userInstructions'); return u && /TASK: turn/.test(u.textContent); }", timeout=15000)
    text = page.inner_text("#userInstructions")
    page.evaluate("() => { const m = document.getElementById('agentInstructionsModal'); if (m) m.style.display = 'none'; const u = document.getElementById('userInstructions'); if (u) u.textContent = ''; }")
    page.wait_for_timeout(200)
    return text


def kept_memory(storage, until=lambda view: True, timeout=15.0):
    """The memory view as the app keeps it for the user (analyst/memory.py), once `until` holds of it: the app brings
    it up to date behind the request that changed what is saved, so the walk waits for it."""
    if ROOT not in sys.path:
        sys.path.append(ROOT)
    from analyst import memory
    end = time.time() + timeout
    while True:
        view = memory.view(storage)
        if until(view) or time.time() > end:
            return view
        time.sleep(0.2)


def footer_time(record, note, words):
    """The run dialog's footer against the routine's record: it says how long the last run took - the check, with no
    run yet - and nothing where that was under a second."""
    r = json.load(open(record))
    took = (r["runs"][-1] if r["runs"] else r["versions"][-1]["run_zero"])["elapsed"]
    return note.startswith(words) if took >= 1 else note == ""
