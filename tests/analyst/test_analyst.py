"""The analyst package: the tree, the turn format, the loop over a real kernel,
the guards, assembly and replay. Run: python3 tests/analyst/test_analyst.py [part ...]

The checks stand in tests/analyst/analyst_parts/, one file to an area, and run here in the order PARTS names them, in
this script's own namespace (tests/parts.py). A part named on the command line runs with the parts before it that it
needs; --parts lists them."""
import os, sys, json, tempfile, re
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), ROOT, os.path.join(ROOT, "delve")]
import pandas as pd, numpy as np
from analyst import Session, Budget, Notebook, NotebookStore, parse_turn, replay, report
from analyst.notebook import Turn
from analyst.session import contract, READ_ROW, CONTRACT, CONTRACT_DOCUMENTS
from kernel import PersistentKernel

passed, failed = [], []
def check(name, cond, detail=""):
    (passed if cond else failed).append(name); print(("  ok   " if cond else "  FAIL ") + name + ("" if cond else f"  <- {detail}"))


PARTS = ("turns_and_tree", "loop", "ceiling", "thread", "results", "figures", "replay", "budgets_and_guards",
         "reviewer", "vocabulary", "report_turn", "reach", "brief", "pathfinder", "steps", "wording",
         "figures_brief", "draft", "cold_read", "follow_up", "lookups", "alternatives", "next_questions", "explain",
         "branch", "plain_steps")
sys.path.append(os.path.join(ROOT, "tests"))
import parts as script_parts      # noqa: E402
script_parts.run(globals(), os.path.join(ROOT, "tests", "analyst", "analyst_parts"), PARTS, sys.argv[1:])

print(f"\n{len(passed)} passed, {len(failed)} failed")
sys.exit(1 if failed else 0)
