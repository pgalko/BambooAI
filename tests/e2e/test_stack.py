"""End to end: the real web app, the real executor and the real page in headless Chromium,
driven through the local stack (tools/stack) with the scripted analyst. Asserts what the person
sees and what lands on disk, plus what the app asked the orchestrator for.

    python3 tests/e2e/test_stack.py            # ~2 minutes; needs playwright + chromium

Skips (exit 0, one line) when playwright is not installed, so run_battery.sh can include it
unconditionally.

What the scenes do stands in tests/e2e/stack_walks/, as functions, and the walk itself in tests/e2e/stack_journey/, in the
order JOURNEY names its scenes; both run here, in this script's own namespace (tests/parts.py). A scene named on the
command line runs with the scenes before it that it needs - `python3 tests/e2e/test_stack.py draft` - and without the
closing checks, which are the whole walk's; --parts lists the scenes. A scene goes on in the page where the scenes
before it stopped, so it needs them all, unless LEANS says what it leans on instead."""
import glob
import json
import os
import re
import shutil
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [os.path.join(ROOT, "tools", "stack"), os.path.join(ROOT, "tools", "stack", "browser")]

try:
    from playwright.sync_api import sync_playwright
except Exception:                                          # noqa: BLE001
    print("playwright not installed: the end-to-end suite is skipped")
    sys.exit(0)

import vendor                                              # noqa: E402
import harness_models                                      # noqa: E402
from stack import Stack                                    # noqa: E402
from browse import open_page                               # noqa: E402

passed, failed = [], []

WALKS = ("common", "dictation", "simplify", "synthesis", "pathfinder", "next_questions", "saved", "tutor", "draft",
         "explain", "edit", "plots", "records", "lock", "token_branch")
JOURNEY = ("opening", "first_analysis", "code_trace", "documents_and_chains", "synthesis_and_save", "routines",
           "routine_runs", "data_and_plots", "branches", "usage_and_memory", "routine_without_data", "pathfinder",
           "tutor", "draft", "explain", "edit", "dictation", "lock", "token_branch", "closing")
# What no name shows: a scene goes on in the page, and in the app behind it, where the scenes before it stopped - so it needs them all, unless it is said here what
# it leans on instead. Each of these was walked so: a scene that makes a workflow of its own and reads nothing the walk kept leans on nothing; one that works on the
# analysis another scene left on screen leans on that scene.
LEANS = {"draft": (), "explain": ("draft",), "edit": ("explain",), "dictation": (), "lock": (), "token_branch": ()}
UNSEEN = {scene: LEANS.get(scene, JOURNEY[:k]) for k, scene in enumerate(JOURNEY[:-1])}
FOLDER = os.path.join(ROOT, "tests", "e2e", "stack_journey")
sys.path.append(os.path.join(ROOT, "tests"))
import parts as script_parts                               # noqa: E402
script_parts.run(globals(), os.path.join(ROOT, "tests", "e2e", "stack_walks"), WALKS)
# the scenes asked for: what the command line holds beside its options and their values
ASKED = [a for k, a in enumerate(sys.argv) if k and a not in ("--edition", "--compute") and sys.argv[k - 1] not in ("--edition", "--compute")]
SCENES = script_parts.pick(FOLDER, JOURNEY[:-1], ASKED, set(globals()), UNSEEN)      # the script ends here on --parts, and on a name that is no scene's
edition = "local" if "--edition" in sys.argv and sys.argv[sys.argv.index("--edition") + 1] == "local" else "hosted"
compute = sys.argv[sys.argv.index("--compute") + 1] if "--compute" in sys.argv else "orchestrator"
vendor.prepare(fetch=bool(os.environ.get("CI")))    # a runner has network and no node_modules: fetch the page's libraries
workdir = tempfile.mkdtemp(prefix=f"bamboo_e2e_{edition}_")
os.environ["BAMBOO_TOKEN_VIEW"] = "on"               # ... and with the token view's (docs/TOKEN_VIEW_DESIGN.md): the Analyst's replies are kept token by token, the
                                                     # prompt dialog shows them, and the scene `token_branch` goes on from one
os.environ["BAMBOO_TRAINING"] = "on"                 # the whole walk runs with training mode's switch on (docs/TRAINING_DESIGN.md): every run of the self-hosted
                                                     # edition is recorded and behaves as before; the hosted service ignores the switch (the scene `lock`)
mod = harness_models.load("field_trial")
q1, q2 = mod.QUESTIONS[0], mod.QUESTIONS[1]
USER = "local" if edition == "local" else "localuser"        # BAMBOO_USER in the local edition; the Auth0 stand-in's id in the hosted one
print(f"edition: {edition}")
print(f"compute: {compute}")
with Stack(workdir=workdir, scenario="field_trial", fresh=True, auto_ports=True, edition=edition, compute=compute) as st:
    with sync_playwright() as pw:
        script_parts.run(globals(), FOLDER, SCENES)
        b.close()
    if not ASKED:
        script_parts.run(globals(), FOLDER, JOURNEY[-1:])
print(f"{len(passed)} passed, {len(failed)} failed")
sys.exit(1 if failed else 0)
