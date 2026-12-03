

def check(name, cond, detail=""):
    (passed if cond else failed).append(name)
    print(("  ok   " if cond else "  FAIL ") + name + ("" if cond else f"  <- {str(detail)[:900]}"))


def wait_run_end(page, n_responses, timeout=180000):
    """The run is over for the page: the closing card is up, the `end` event has been handled (the snapshot
    saved) and the chain is in responses[]."""
    wait_text(page, ".sp-done", "Run complete", timeout)
    page.wait_for_function("(n) => typeof queryRunning !== 'undefined' && !queryRunning && typeof responses !== 'undefined' && responses.length >= n",
                           arg=n_responses, timeout=timeout)
    page.wait_for_timeout(300)


def wait_text(page, selector, text, timeout=180000):
    page.wait_for_function("([sel, t]) => [...document.querySelectorAll(sel)].some(e => e.textContent.includes(t))",
                           arg=[selector, text], timeout=timeout)


def wait_position(page, text, timeout=180000):
    """A run's place among the runs the arrows step through, as the top bar says it: "3 of 3" - whole, since a chain's reads
    "chain 3 of 3" (docs/ROUTINES_DESIGN.md §23)."""
    page.wait_for_function("(t) => document.getElementById('chainPosition').textContent === t", arg=text, timeout=timeout)


def usage_rows(wa, edition, user):
    """The usage rows the logger wrote, read from outside the app: the stand-in's journal (hosted) or the SQLite file (local)."""
    if edition == "hosted":
        p = os.path.join(wa, "usage_rows.jsonl")
        return [json.loads(ln) for ln in open(p, encoding="utf-8")] if os.path.exists(p) else []
    import sqlite3
    c = sqlite3.connect(os.path.join(wa, "bambooai.sqlite")); c.row_factory = sqlite3.Row
    return [dict(r) for r in c.execute("select * from usage where bamboo_user_id = ?", (user,))]
