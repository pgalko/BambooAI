# ---- the turn format ----
_, note, act = parse_turn("some thinking\n###NOTE###\n- Question as understood: q\n- Plan: p\n###ACTION###\nCELL\n```python\nprint(1)\n```")
check("parse: note and CELL", note.startswith("- Question") and act.verb == "cell" and act.arg == "print(1)")
check("parse: SHOW / NAMES / ASK / REPORT",
      parse_turn("###NOTE###\nn\n###ACTION###\nSHOW 3")[2].arg == "3"
      and parse_turn("###NOTE###\nn\n###ACTION###\nNAMES")[2].verb == "names"
      and parse_turn("###NOTE###\nn\n###ACTION###\nASK Do you mean training pace?")[2].arg.startswith("Do you mean")
      and parse_turn("###NOTE###\nn\n###ACTION###\nREPORT\nThe answer.\n\nMore.")[2].arg == "The answer.\n\nMore.")
check("parse: a reply without an action is 'invalid', not a crash", parse_turn("just prose")[2].verb == "invalid")
recall_reply = parse_turn("###NOTE###\nn\n###ACTION###\nRECALL cluster bootstrap")[2]
check("parse: RECALL is no action (the old memory is retired, 2.8): the reply is told so, and the contract does not offer it",
      recall_reply.verb == "invalid" and "unknown action" in recall_reply.arg and "RECALL" not in CONTRACT, recall_reply)
th, nt, ac = parse_turn("###THINKING###\nThe last output shows 9 athletes overlap.\n###NOTE###\n- Question as understood: q\n###ACTION###\nNAMES")
check("parse: the THINKING slot is captured as thinking, not as the note", th == "The last output shows 9 athletes overlap." and nt.startswith("- Question") and ac.verb == "names")
check("parse: an empty reply is reported as 'empty reply', distinct from a malformed one", parse_turn("")[2].arg == "empty reply" and parse_turn("prose")[2].arg == "no ###ACTION### block")

# ---- the tree ----
nb = Notebook("t1"); r1 = nb.new_run("q1"); r2 = nb.new_run("q2", parent=r1.id); r3 = nb.new_run("q3 (branch from q1)", parent=r1.id)
check("tree: paths follow parents, a branch does not see its sibling",
      [r.id for r in nb.path(r2.id)] == [r1.id, r2.id] and [r.id for r in nb.path(r3.id)] == [r1.id, r3.id])
d = Notebook.from_dict(json.loads(json.dumps(nb.to_dict())))
check("tree: round-trips through JSON", set(d.runs) == set(nb.runs) and d.runs[r3.id].parent == r1.id)

# ---- the computation path (2026-10-12): the part of the path that ran on the run's data ----
nbd = Notebook("td")
ra = nbd.new_run("first"); ra.data = {"df_id": "A", "name": "summer.csv", "date_range": "2026-07-13 to 2026-10-11", "rows": 92, "columns": [{"name": "t", "dtype": "int64"}, {"name": "v", "dtype": "float64"}]}
ra.turns = [Turn(kind="cell", cell_no=1, code="a = 1"), Turn(kind="cell", cell_no=2, code="b = a + 1")]
rb = nbd.new_run("second", parent=ra.id); rb.data = {"df_id": "A"}
rb.turns = [Turn(kind="cell", cell_no=3, code="c = b + 1")]
rc = nbd.new_run("third, after the data changed", parent=rb.id); rc.data = {"df_id": "B", "name": "winter.csv", "rows": 94}
rc.turns = [Turn(kind="cell", cell_no=4, code="d = 1")]
rd = nbd.new_run("fourth, same data as the third", parent=rc.id); rd.data = {"df_id": "B"}
rd.turns = [Turn(kind="cell", cell_no=5, code="e = d + 1")]
for r in (ra, rb, rc, rd): r.status = "answered"; r.report = "## r\n\nDone."
check("computed_cells: on the same data the whole path (cells 1-3 for the second run); after a change of data only the cells since it (4 for the third, 4-5 for the fourth); path_cells stays the whole record",
      [c.cell_no for c in nbd.computed_cells(rb.id)] == [1, 2, 3] and [c.cell_no for c in nbd.computed_cells(rc.id)] == [4] and [c.cell_no for c in nbd.computed_cells(rd.id)] == [4, 5]
      and [c.cell_no for c in nbd.path_cells(rd.id)] == [1, 2, 3, 4, 5] and nbd.next_cell_no(rd.id) == 6)
check("computed_cells for a follow-up about to start (the data loaded now given): on the frame of the tip, the tip's cells; on another frame, nothing to rehydrate",
      [c.cell_no for c in nbd.computed_cells(rd.id, data={"df_id": "B"})] == [4, 5] and nbd.computed_cells(rd.id, data={"df_id": "C"}) == [] and [c.cell_no for c in nbd.computed_cells(rb.id, data={"df_id": "A"})] == [1, 2, 3])
# the same data under a new frame id (2026-10-12): a favourite continued in a new session, the file uploaded again - the same
# name, rows and columns - is the same data; a window of other rows, or another file of the same shape, is not
again = {"df_id": "A-again", "name": "summer.csv", "date_range": "2026-07-13 to 2026-10-11", "rows": 92, "columns": [{"name": "t", "dtype": "int64"}, {"name": "v", "dtype": "float64"}]}
from analyst.notebook import same_data, data_signature
check("same_data: the same frame id; or the same name, rows, columns and period under another id; not another file of the same shape, not other rows, not a record without rows or columns",
      same_data({"df_id": "A"}, {"df_id": "A"}) and same_data(ra.data, again) and not same_data(ra.data, dict(again, name="winter.csv")) and not same_data(ra.data, dict(again, rows=93))
      and not same_data(ra.data, {"df_id": "A-light", "name": "summer.csv"}) and not same_data({}, ra.data) and data_signature({"df_id": "x"}) == "")
check("computed_cells for a follow-up on the same file uploaded again: the earlier chain's cells are rehydrated (1-2, before the change to B stands)",
      [c.cell_no for c in nbd.computed_cells(ra.id, data=again)] == [1, 2] and [c.cell_no for c in nbd.computed_cells(rd.id, data=again)] == [])
check("earlier_on_other_data: the runs before the last change (the first two for the fourth); none on an unchanged path",
      [r.id for r in nbd.earlier_on_other_data(rd.id)] == [ra.id, rb.id] and nbd.earlier_on_other_data(rb.id) == [])
nbo = Notebook("to")                                     # an earlier run without a data record (before 2026-10-10) counts as on the same data
ro0 = nbo.new_run("old root, no record"); ro0.turns = [Turn(kind="cell", cell_no=1, code="x = 1")]
ro1 = nbo.new_run("newer, on A", parent=ro0.id); ro1.data = {"df_id": "A"}; ro1.turns = [Turn(kind="cell", cell_no=2, code="y = x + 1")]
re_ = nbd.new_run("asked with no data loaded", parent=ra.id)     # the run itself without a record: nothing loaded now, so a chain that had data is on other data
re_.turns = [Turn(kind="cell", cell_no=3, code="x = 1")]
check("an earlier run without a data record counts as on the same data; a run asked with no data loaded stands on nothing of the earlier chain's",
      [c.cell_no for c in nbo.computed_cells(ro1.id)] == [1, 2] and [c.cell_no for c in nbd.computed_cells(re_.id)] == [3] and [r.id for r in nbd.earlier_on_other_data(re_.id)] == [ra.id])
ancd = nbd.render_ancestry(rd.id)
check("the ledger marks the chains before the change as on other data - the file, the period, the rows; the frame's id when the record has nothing else; their cells named as not in the kernel - and keeps the later one plain",
      "[run 1] Q: first\n" in ancd and "On other data (summer.csv, 2026-07-13 to 2026-10-11, 92 rows): its numbers are that data's; its cells 1-2 are not in the kernel (SHOW n re-opens one from the record)" in ancd
      and "On other data (frame A): its numbers are that data's; its cell 3 is not in the kernel" in ancd and ancd.count("On other data") == 2 and "[run 3] Q: third" in ancd and "On other data" not in ancd.split("[run 3]")[1], ancd)
check("the cells view after the change shows the computed cells only (4 as older, 5 whole), never the earlier chains' cells",
      "cell 4" in nbd.render_cells(rd.id) and "cell 5" in nbd.render_cells(rd.id) and "cell 1" not in nbd.render_cells(rd.id) and "--- cell 1" not in nbd.render_cells(rd.id, everything=True), nbd.render_cells(rd.id))
check("other_data_line: one cell says 'its cell n is'; no data on record says so", "its cell 4 is not in the kernel" in nbd.other_data_line(rc) and nbd.other_data_line(ro0).startswith("On other data (not on record): its numbers are that data's"))
# whose data (2026-10-29): the Data tab holds one athlete at a time and a thread may go from one to the next, so the subject's id on
# the load is part of the data's identity, and the ledger says a chain ran on another subject's data - never a name
from analyst.notebook import subject_id_of
one = {"df_id": "S1", "name": "window.csv", "date_range": "2026-01-01 to 2026-03-01", "rows": 60, "columns": [{"name": "t", "dtype": "int64"}],
       "load": {"source": "intervals", "subject": {"source": "intervals", "id": "i0", "name": "The subject"}}}
two = dict(one, df_id="S2", load={"source": "intervals", "subject": {"source": "intervals", "id": "i1", "name": "The other subject"}})
check("subject_id_of reads the load's subject id ('' without one, or with a record that is no record); the same window under two subjects is not the same data; the same subject's window again is; records without a subject still match by the rest",
      subject_id_of(one) == "i0" and subject_id_of({"load": {"subject": "x"}}) == "" and subject_id_of(None) == "" and not same_data(one, two) and same_data(one, dict(one, df_id="S1-again"))
      and data_signature(dict(one, load=None)) == data_signature(dict(two, load=None)) and data_signature(one) != data_signature(two))
nbs = Notebook("subjects")
rs1 = nbs.new_run("the first chain"); rs1.data = one; rs1.turns = [Turn(kind="cell", cell_no=1, code="a = 1")]
rs2 = nbs.new_run("the next, on the other", parent=rs1.id); rs2.data = two; rs2.turns = [Turn(kind="cell", cell_no=2, code="b = 1")]
rs3 = nbs.new_run("then an upload", parent=rs2.id); rs3.data = {"df_id": "U", "name": "u.csv", "rows": 3, "columns": [{"name": "t", "dtype": "int64"}]}
for r in (rs1, rs2, rs3): r.status = "answered"; r.report = "## r\n\nDone."
anc2, anc3 = nbs.render_ancestry(rs2.id), nbs.render_ancestry(rs3.id)
check("the ledger under a chain on another subject's data says so - the window's words, no name; after an upload (no subject on its record) the earlier chains are on 'other data'; the kernel is fresh either way (nothing of the first chain's rehydrated for the second)",
      "On another subject's data (window.csv, 2026-01-01 to 2026-03-01, 60 rows): its numbers are that data's; its cell 1 is not in the kernel" in anc2 and "The subject" not in anc2 and "The other subject" not in anc2
      and "another subject" not in anc3 and anc3.count("On other data (window.csv") == 2 and [c.cell_no for c in nbs.computed_cells(rs2.id)] == [2], (anc2, anc3))
