"""The app path: BambooAI.pd_agent_converse -> analyst Session over a real
in-process kernel, with a scripted model layer, a web output queue, and the
notebook tree stored under the user's storage. Run: python3 tests/analyst/test_app_path.py [part ...]

The checks stand in tests/analyst/app_path_parts/, one file to an area, and run here in the order PARTS names them, in
this script's own namespace (tests/parts.py). A part named on the command line runs with the parts before it that it
needs; --parts lists them. The parts under GUARDED are areas that each stood in a `try` of its own: where a part of an
area raises, the area is reported as one failed check, the rest of it is passed over and the script goes on."""
import os, sys, json, re, tempfile, shutil, logging, copy
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), ROOT, os.path.join(ROOT, "delve")]
import _stubs  # noqa: F401
os.environ["OPENAI_API_KEY"] = "x"; os.environ["EXECUTION_MODE"] = "local"
import numpy as np, pandas as pd

passed, failed = [], []
def check(name, cond, detail=""):
    (passed if cond else failed).append(name); print(("  ok   " if cond else "  FAIL ") + name + ("" if cond else f"  <- {detail}"))

PARTS = ("setup", "run_records", "routines", "fill", "codebook", "follow_ups", "plot_search_data", "smaller_paths",
         "review_seat", "figures_app", "effort_law", "subscription_routes", "routine_without_data", "brief_instance",
         "framing_open", "pathfinder_talk", "explain_and_edit", "dictation_and_plot", "synthesis",
         "saved_in_exchange", "figures_and_drafts", "cold_read", "reader", "kernel_states", "branch", "names",
         "prompt_reply")
FRAMING = "the framing run through the routes and the instance"
GUARDED = {"smaller_paths": "the app's smaller paths", "review_seat": "review seat", "figures_app": "figures (app)",
           "effort_law": "effort law", "subscription_routes": "subscription routes",
           "routine_without_data": "a routine without data through the instance",
           "brief_instance": "the brief through the instance", "framing_open": FRAMING, "pathfinder_talk": FRAMING,
           "explain_and_edit": FRAMING, "dictation_and_plot": FRAMING, "synthesis": FRAMING,
           "saved_in_exchange": FRAMING, "figures_and_drafts": FRAMING, "cold_read": FRAMING,
           "reader": "the reader of the saved analyses through the instance",
           "kernel_states": "0318: the kernel's states through the instance",
           "branch": "0319: a branch through the instance", "names": "0328: the Pathfinder's name",
           "prompt_reply": "0422: what a seat wrote back"}
sys.path.append(os.path.join(ROOT, "tests"))
import parts as script_parts      # noqa: E402
script_parts.run(globals(), os.path.join(ROOT, "tests", "analyst", "app_path_parts"), PARTS, sys.argv[1:], GUARDED,
                 lambda area, trace: check(area + ": the checks ran", False, trace[-1500:]))

print(f"\n{len(passed)} passed, {len(failed)} failed"); sys.exit(1 if failed else 0)
