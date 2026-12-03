# the Pathfinder (2026-11-15, docs/ARCHITECT_DESIGN.md §2.11), last and in a workflow of its own
framed = walk_architect(page, st, mod, wa, edition, USER)
errs.extend(page.evaluate("window.__stackErrors || []"))

# the saved analyses in the Pathfinder (2026-11-16, docs/ARCHITECT_DESIGN.md §3.7): the analysis it framed is saved,
# and a question it bears on is framed in a workflow of its own
walk_saved(page, st, mod, wa, edition, USER, *framed)
errs.extend(page.evaluate("window.__stackErrors || []"))
