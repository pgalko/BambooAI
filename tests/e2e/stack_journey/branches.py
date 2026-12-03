# the code trace (2026-10-20, M3): built at each chain's end by the host, through the executor's columns call
with_cells = [r for r in runs if any(t_["kind"] == "cell" and t_.get("cell_no") for t_ in r["turns"])]
check("every chain with cells carries its code trace, built at its end with no error, its view naming the chain and the primary by its file",
      with_cells and all(r["code_map"].get("view") and "error" not in r["code_map"] and r["code_map"]["view"]["chain_id"] == r["id"]
                         and r["code_map"]["inputs"][0]["kind"] == "primary" and r["code_map"]["inputs"][0]["name"].endswith(".csv") for r in with_cells),
      [(r["id"], {k_: v for k_, v in r["code_map"].items() if k_ != "view"}) for r in with_cells][:2])
doc_runs = [r for r in with_cells if r["question"] == mod.DOC_QUESTION]
check("the document chain's map lists the document as an input, as the kernel names it, and its cell read it",
      doc_runs and any(i.get("kind") == "document" and i.get("label") == "D1" and i.get("name") == mod.DOC_NAME for i in doc_runs[0]["code_map"]["inputs"])
      and any(i["kind"] == "document" and i["status"] == "used" for i in doc_runs[0]["code_map"]["view"]["inputs"]),
      (doc_runs[0]["code_map"]["inputs"], doc_runs[0]["code_map"]["view"]["inputs"]) if doc_runs else runs)
cm_j = page.evaluate("(a) => window.authService.fetch('/code_map/' + a[0] + '/' + a[1]).then(r => r.json())", [nb["thread_id"], runs[0]["id"]])
check("the route answers the first chain's map as stored at its end", cm_j.get("built") == "end" and cm_j.get("map", {}).get("chain_id") == runs[0]["id"]
      and cm_j["map"]["results"], {k_: v for k_, v in cm_j.items() if k_ != "map"})
check("the fifth run - the follow-up after the data changed - stands on the first, ran on the other file (its own data record), and its replay script holds its cell alone",
      runs[4]["parent"] == runs[0]["id"] and runs[4]["data"].get("name") == "no_soil.csv" and runs[4]["data"].get("df_id") not in (None, runs[0]["data"].get("df_id"))
      and runs[4]["replay_script"].count("# --- cell") == 1 and "adj_diff" not in runs[4]["replay_script"], (runs[4]["data"].get("name"), runs[4]["replay_script"].count("# --- cell")))
check("the sixth run - the follow-up with the same file uploaded again - stands on the first under a new frame id, and its replay script holds chain 1's cells with its own",
      runs[5]["parent"] == runs[0]["id"] and runs[5]["data"].get("name") == "field_trial.csv" and runs[5]["data"].get("df_id") != runs[0]["data"].get("df_id")
      and runs[5]["replay_script"].count("# --- cell") >= 4 and "adj_diff" in runs[5]["replay_script"], (runs[5]["data"].get("name"), runs[5]["replay_script"].count("# --- cell")))
r8 = runs[7]
t8 = [t_ for t_ in r8["turns"] if t_["kind"] == "cell"]
check("the record: the eighth run's refused cell carries the restricted word and no cell number, its fetch cell the reach marked not asked for with the bytes and the line, the run its sandbox, and its map the report",
      len(t8) == 2 and t8[0]["refused"] == "subprocess" and t8[0]["cell_no"] is None and t8[0]["reaches"] == [] and t8[1]["refused"] == "" and len(t8[1]["reaches"]) == 1
      and t8[1]["reaches"][0]["kind"] == "net" and t8[1]["reaches"][0]["asked"] is False and t8[1]["reaches"][0]["in"] > 0 and t8[1]["reaches"][0]["line"] == 2
      and r8["sandbox"].get("uid") is not None and r8["code_map"]["view"]["reaches"]["counts"] == {"lines": 1, "unasked": 1, "asked": 0, "blocked": 0, "refused": 1, "net": 1},
      ([(t_.get("refused"), t_.get("cell_no"), t_.get("reaches")) for t_ in t8], r8.get("sandbox"), (r8.get("code_map") or {}).get("view", {}).get("reaches")))
favs = glob.glob(os.path.join(wa, "storage", USER, "favourites", "*", "*.json"))
check("Save wrote the favourites (one file per chain of the thread)", len(favs) == 4, favs)
check("the old memory is retired (2.8): no favourite carries a rating, and nothing made a memory folder in the working directory",
      all("rank" not in json.load(open(f)) for f in favs) and not os.path.exists(os.path.join(wa, "memory")), sorted(os.listdir(wa)))
gone = page.evaluate("""() => Promise.all([['/submit_rank', 'POST'], ['/memory/review', 'GET'], ['/memory/review/action', 'POST'], ['/storage/favourites', 'POST']]
                .map(([u, m]) => window.authService.fetch(u, { method: m, headers: { 'Content-Type': 'application/json' }, body: m === 'POST' ? '{}' : undefined }).then(r => r.status)))""")
check("its routes are gone: the rating, the memory review and its action, the single-favourite save all answer 404", gone == [404, 404, 404, 404], gone)

# a chain asked from an earlier chain (0318, docs/BRANCH_DESIGN.md §3): the kernel keeps the state of every cell, so
# it goes back to the state that chain ended in - nothing is run again - and what the chain asked after it made is
# not there. Chain 7 is the earlier one; the kernel is at the end of chain 8, whose cell made `calls`
for _ in range(8):
    if page.evaluate("() => document.getElementById('nextResponse').disabled"):
        break
    page.click("#nextResponse")
    page.wait_for_timeout(400)
page.click("#prevResponse")
wait_text(page, "#chainPosition", "chain 7 of 8", 10000)
page.fill("#queryInput", mod.BACK_QUESTION)
page.click("#submitQuery")
wait_text(page, "#chainPosition", "chain 9 of 9", 60000)
wait_run_end(page, 9)
row9 = page.evaluate("() => [...document.querySelectorAll('#streamOutput .sp-row')].map(e => e.textContent).join(' | ')")
logs = {name: open(os.path.join(workdir, "logs", name + ".log"), encoding="utf-8", errors="replace").read() if os.path.exists(os.path.join(workdir, "logs", name + ".log")) else ""
        for name in ("webapp", "executor")}
went = re.findall(r"at step (\d+) from the state after step (\d+), (\d+) step\(s\) run again", logs["executor"])
check("a chain asked from an earlier chain (0318): its cell finds what the first analysis made and nothing of the chain asked after it - the kernel went back to the state the earlier chain ended in, "
      "the app says so, and the executor says it got there from that state's own snapshot with no step run again",
      "PLOTS=" in row9 and "LATER=0" in row9 and "The kernel went back to the state chain" in logs["webapp"]
      and (compute == "local" or (bool(went) and went[-1][0] == went[-1][1] and went[-1][2] == "0")), (row9[:200], went[-2:], compute))

# ---- branches on the page (0320, docs/BRANCH_DESIGN.md §4, §5) ----
# Go back to a turn of an analysis on its Analysis map, type a hint, and the analysis goes on from there another way. First
# from the chain asked just before, whose state the thread's kernel holds: the kernel goes back, no cell is run again.
# Then from the turn of the first analysis that pooled the soil types - a chain on a frame loaded earlier, so a fresh
# kernel runs its kept cells again
def runs_b():
    with open(os.path.join(wa, "storage", USER, "threads", f"{tid_b}.json"), encoding="utf-8") as fh:
        return json.load(fh)["runs"]

def logs_b():
    return {name: open(os.path.join(workdir, "logs", name + ".log"), encoding="utf-8", errors="replace").read() if os.path.exists(os.path.join(workdir, "logs", name + ".log")) else ""
            for name in ("webapp", "executor")}

def cells_of(run):
    return [t for t in run.get("turns", []) if t["kind"] == "cell" and t.get("cell_no") is not None and not t.get("step")]

def entry_b():
    return page.evaluate("() => { const e = responses[currentResponseIndex] || {}; return { chain: e.chain_id, branch: e.branch || null, parent: e.parentChainId, q: e.queryText, n: responses.length }; }")

tid_b = str(page.evaluate("() => currentData.thread_id"))
thread_b = runs_b()
first_b = min((r for r in thread_b.values() if r["question"] == mod.QUESTIONS[0] and not r.get("brief")), key=lambda r: r["created"])
last_b = max((r for r in thread_b.values() if r["question"] == mod.BACK_QUESTION), key=lambda r: r["created"])
n_b = entry_b()["n"]
page.wait_for_timeout(800)                       # the answer's own buttons settle a moment after the run ends
whole = left_pane(page)
# above the analysis (0327; a button to the Analysis map stood there, 0321): the row of the ids alone, on one line under the strip - seen here in a pane too short for its analysis, at its end
head = page.evaluate("""() => { const p = document.getElementById('streamOutput'), row = p.querySelector('.sp-ids'), strip = p.querySelector('.sp-strip');
                const box = e => e.getBoundingClientRect();
                p.style.maxHeight = '240px'; p.scrollTop = p.scrollHeight;
                const out = { scrolled: p.scrollTop > 60, buttons: p.querySelectorAll('.sp-ids button, .sp-strip button, .sp-turnmap').length, goes_on: row.getAttribute('data-branch'),
                              under: Math.abs(box(row).top - box(strip).bottom) < 2, line: box(row).height < 40 };
                p.style.maxHeight = ''; p.scrollTop = p.scrollHeight;
                return out; }""")
map1 = open_turn_map(page)
check("the Analysis map (0320; in the maps drawer, 0327): nothing above a finished analysis opens a map - the row of its ids holds the ids alone, on one line under the strip, and "
      "says the analysis can be gone on from. The maps drawer, its Analysis level pressed, holds the map of the analysis's turns - the level lit, saying how many turns, the "
      "thread's own box not on it; a box to a turn, with its number and its cell under what it did; the last turn is the open box. Its head: the switch, then zoom, "
      "full screen and the close on one line - none of them on the map; the panel on the map's right says from the first what the last turn is, and what it said (0332, 0333)",
      head == {"scrolled": True, "buttons": 0, "goes_on": "1", "under": True, "line": True}
      and map1["title"] == "Analysis" and map1["sub"] == f"{len(map1['boxes'])} turns" and len(map1["boxes"]) >= 2 and map1["synthesis"] is None
      and re.fullmatch(r"Workflow9 / Chain 9 / Pathfinding- \| Analysis" + str(len(map1["boxes"])) + r"\*", map1["switch"]) and map1["off"] == {"pathfinding": "Chain 9 was asked without the Pathfinder"}
      and map1["head"] == map_head() and (map1["foot_head"], map1["foot_tags"], map1["foot_go"]) == (f"Turn {len(map1['boxes'])}", ["on screen", "report"], None) and map1["says"]
      and re.fullmatch(r"Turn 1 · In \[\d+\]", map1["boxes"][0][1]) and map1["boxes"][-1][1] == f"Turn {len(map1['boxes'])} · report" and map1["on"] == [len(map1["boxes"])]
      and map1["lit"] == list(range(1, len(map1["boxes"]) + 1)), (head, map1))
used = page.evaluate("""() => { const d = document.getElementById('workflowMapModal'), q = s => d.querySelector(s), level = () => parseInt(q('.wf-zoom-level').textContent, 10);
                const press = name => q('.map-drawer-tools button[aria-label="' + name + '"]').click(), wide = () => Math.round(q('.workflow-modal-content').getBoundingClientRect().width);
                const full = () => [q('.wf-fullscreen-btn').getAttribute('aria-label'), q('.wf-fullscreen-btn').title, wide() > innerWidth - 100];
                const out = { at: level(), side: Math.abs(wide() - 900) <= 2 };      // at its side: the map and the panel on its right (0333; 560px until then)
                press('Zoom in'); out.more = level(); press('Zoom out'); press('Zoom out'); out.less = level(); press('Fit to the frame'); out.fit = level();
                out.before = full(); press('Full screen'); out.over = full(); press('Leave full screen'); out.back = full();
                return out; }""")
check("the head's buttons, used (0324): zoom in and zoom out move the level in the head by 15, and fit brings the map back to its frame; full screen lays the drawer over the page, and "
      "the button then says the way back; pressed again, the drawer is at its side",
      (used["more"], used["less"], used["fit"]) == (used["at"] + 15, used["at"] - 15, used["at"]) and used["side"] is True
      and (used["before"], used["over"], used["back"]) == (["Full screen", "Full screen", False], ["Leave full screen", "Leave full screen", True], ["Full screen", "Full screen", False]), used)
turn_box(page, "(sub) => sub.startsWith('Turn 1 ·')")
page.wait_for_function("() => BranchUI.standing() !== null", timeout=10000)
back1 = left_pane(page)
shut1 = page.evaluate("() => getComputedStyle(document.getElementById('workflowMapModal')).display")
check("going back to a turn (0320): its box picked and the panel's button pressed (0333; a click on it until then), the drawer shuts and the left pane ends at the turn - the later cards and the closing card are out of sight - while the "
      "tabs stay as they were; the composer asks for a hint, the row under it says from which turn and how many turns are left, and the files' menu, the mode and the "
      "Pathfinder's switch are out of sight; the arrows' count is as it was",
      shut1 == "none" and back1["turns"] == [[1, False]] and back1["hidden"] == back1["cards"] - 1 >= 1 and back1["done"] is False and whole["done"] is True
      and re.fullmatch(r"From turn 1 · \d+ turns left×", back1["chip"]) and back1["words"] == "Say how the analysis should go on from turn 1" and back1["controls"] == [False, False, False]
      and whole["controls"] == [True, True, True] and back1["standing"] == {"chain": int(last_b["id"]), "turn": 1} and back1["tabs"] == whole["tabs"] and back1["position"] == whole["position"] == "chain 9 of 9",
      (shut1, back1, whole))
page.fill("#queryInput", mod.BRANCH_HINT)
page.click("#submitQuery")
wait_run_end(page, n_b + 1)
pane_g, entry_g = left_pane(page), entry_b()
run_g = thread_run(wa, USER, tid_b, str(entry_g["chain"])) or {}
cells_g, logs_g = cells_of(run_g), logs_b()
went_g = re.findall(r"at step (\d+) from the state after step (\d+), (\d+) step\(s\) run again", logs_g["executor"])
check("a hint sent from a turn whose state the kernel holds (0320): the branch runs as a chain of its own - its pane has the kept turn first, in a fold of its own, shut, "
      "saying which turn it holds and where from (0330), then the card of the hint, then its own turns and its closing card; the composer is its own again. It is its "
      "analysis's: the arrows count no new chain, and its entry keeps the chain, "
      "the turn and the hint. The kernel went back - the app says so, the executor says it got there from that state's own snapshot with no step run again - and "
      "the branch's cell finds what the path made and nothing a later chain made",
      pane_g["turns"][:1] == [[2, False]] and pane_g["kept"] == {"open": False, "says": ["Turn 1", "kept", "from the original", "1 cell"], "turns": [1]}
      and pane_g["hints"] == ["Branch from turn 1" + mod.BRANCH_HINT] and pane_g["done"] is True and pane_g["hidden"] == 0 and pane_g["chip"] == ""
      and pane_g["controls"] == [True, True, True] and pane_g["standing"] is None and pane_g["position"] == "chain 9 of 9" and entry_g["n"] == n_b + 1
      and entry_g["branch"] == {"of": int(last_b["id"]), "turn": 1, "hint": mod.BRANCH_HINT} and entry_g["q"] == mod.BACK_QUESTION and str(entry_g["parent"]) == str(last_b.get("parent"))
      and run_g.get("branch") == {"of": last_b["id"], "turn": 1} and run_g.get("status") == "answered" and [c.get("kept") for c in cells_g] == ["kept", ""]
      and "KEPT=1 LATER=0" in cells_g[-1]["stdout"] and f"The kernel went back to the state after turn 1 of chain {last_b['id']}" in logs_g["webapp"]
      and (compute == "local" or (bool(went_g) and went_g[-1][0] == went_g[-1][1] and went_g[-1][2] == "0")),
      (pane_g, entry_g, run_g.get("branch"), run_g.get("status"), [c.get("kept") for c in cells_g], went_g[-2:], compute))
map2 = open_turn_map(page)
tags2 = page.evaluate("() => [...document.querySelectorAll('#workflowMapModal .wf-node')].map(x => (x.querySelector('.wf-node-made') || {}).textContent || '')")
n1 = len(map1["boxes"])
check("the Analysis map of an analysis with a branch (0320): the two ways from turn 1 - the first run's turns, and the branch's own joined to the turn it went on from, the first "
      "of them marked with its hint; the line under the name counts the branch; the branch's last turn is the open box and the way to it is lit, the way that was left faint",
      map2["sub"] == f"{len(map2['boxes'])} turns · 1 branch" and len(map2["boxes"]) == n1 + len(pane_g["turns"]) and tags2 == [""] * n1 + ["hint"] + [""] * (len(map2["boxes"]) - n1 - 1)
      and map2["boxes"][n1][1].startswith("Turn 2 · In [") and map2["on"] == [len(map2["boxes"])] and map2["lit"] == [1] + list(range(n1 + 1, len(map2["boxes"]) + 1)), (map2, tags2))
turn_box(page, f"(sub) => sub === 'Turn {n1} · report'")
page.wait_for_function("(c) => String(currentData.chain_id) === String(c)", arg=last_b["id"], timeout=10000)
first_way = left_pane(page)
check("moving between branches (0320): the last turn of the way that was left, gone to, brings that chain back, tabs and pane, whole",
      first_way["turns"] == [[n, False] for n in range(1, n1 + 1)] and first_way["hidden"] == 0 and first_way["done"] is True and first_way["hints"] == [] and first_way["standing"] is None
      and first_way["answer"] == whole["answer"] > 0 and pane_g["answer"] != whole["answer"] and first_way["position"] == "chain 9 of 9"
      and entry_b()["chain"] == int(last_b["id"]), (first_way, whole["answer"], pane_g["answer"]))

# the first analysis, after the turn that pooled the soil types
page.evaluate("(c) => navigateToChainId(c)", int(first_b["id"]))
page.wait_for_function("(c) => String(currentData.chain_id) === String(c)", arg=first_b["id"], timeout=10000)
at_first = left_pane(page)["position"]
open_turn_map(page)
turn_box(page, f"(sub) => sub.startsWith('Turn {mod.BRANCH_TURN} ·')")
page.wait_for_function("() => BranchUI.standing() !== null", timeout=10000)
back_b = left_pane(page)
page.fill("#queryInput", mod.BRANCH_HINT)
page.click("#submitQuery")
wait_run_end(page, n_b + 2)
pane_b, entry_b2 = left_pane(page), entry_b()
run_b = thread_run(wa, USER, tid_b, str(entry_b2["chain"])) or {}
cells_b, logs_2 = cells_of(run_b), logs_b()
check("a branch of the first analysis, after the turn that pooled the soil types (0320): the pane ended at that turn while the hint was typed; the branch's pane has its "
      "four kept turns first, in their fold, shut, then the hint, then its own; a fresh kernel ran its kept cells again and they printed what they had, so none is marked; its "
      "cell finds what they made, the function among it; the report follows the hint and its replay reproduces; the first analysis is as it was",
      back_b["turns"] == [[n, False] for n in range(1, mod.BRANCH_TURN + 1)] and back_b["position"] == at_first
      and pane_b["turns"] == [[5, False], [6, False]] and pane_b["kept"] is not None and pane_b["kept"]["open"] is False and pane_b["kept"]["turns"] == list(range(1, mod.BRANCH_TURN + 1))
      and pane_b["kept"]["says"][:3] == [f"Turns 1–{mod.BRANCH_TURN}", "kept", "from the original"] and re.fullmatch(r"2 cells( \(\d+ failed\))?", pane_b["kept"]["says"][3])
      and pane_b["hints"] == [f"Branch from turn {mod.BRANCH_TURN}" + mod.BRANCH_HINT]
      and pane_b["position"] == at_first and entry_b2["branch"] == {"of": int(first_b["id"]), "turn": mod.BRANCH_TURN, "hint": mod.BRANCH_HINT} and entry_b2["q"] == mod.QUESTIONS[0]
      and run_b.get("branch") == {"of": first_b["id"], "turn": mod.BRANCH_TURN} and run_b.get("hints") == [{"turn": mod.BRANCH_TURN, "text": mod.BRANCH_HINT}]
      and run_b.get("parent") == first_b.get("parent") and run_b.get("status") == "answered" and run_b.get("replay_status") == "reproduced"
      and [c.get("kept") for c in cells_b] == ["kept", "kept", ""] and "KEPT=1 LATER=0" in cells_b[-1]["stdout"] and "APART_LOAM=" in cells_b[-1]["stdout"]
      and "## Each soil type on its own" in run_b.get("report", "") and (thread_run(wa, USER, tid_b, first_b["id"]) or {}).get("turns") == first_b["turns"]
      and f"a branch of chain {first_b['id']} after turn {mod.BRANCH_TURN}" in logs_2["webapp"]
      and f"A fresh kernel for the branch: the 0 cells before chain {first_b['id']} and the 2 it keeps of it are run again" in logs_2["webapp"],
      (back_b, pane_b, entry_b2, run_b.get("branch"), run_b.get("status"), run_b.get("replay_status"), [c.get("stdout", "")[-60:] for c in cells_b[-1:]]))

# the Workflow map and the arrows count analyses
open_maps(page, "workflow")
page.wait_for_selector("#workflowMapModal .wf-thread", timeout=15000)
thread_drawer = conversation_map(page)
written_b = (lambda d: len(d["kept"]["key"]) + len(d["kept"]["supporting"]))(json.load(open(os.path.join(store_dir, "syntheses", tid_b + ".json")))["document"])
thread_map = page.evaluate("""() => { const d = document.getElementById('workflowMapModal'), boxes = [...d.querySelectorAll('.wf-node')];
                return { boxes: boxes.length, branches: boxes.map(x => (x.querySelector('.wf-node-branches') || {}).textContent || '').filter(Boolean),
                         on: boxes.filter(x => x.classList.contains('wf-node--active')).map(x => x.querySelector('.wf-node-chain').textContent),
                         at: boxes.findIndex(x => x.classList.contains('wf-node--active')) + 1, level: d.getAttribute('data-level') }; }""")
rail_at = page.evaluate("() => { const r = document.getElementById('railMapButton').getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }")
page.mouse.click(rail_at[0], rail_at[1])       # where the left bar's button stands, under the drawer's dim (0329)
page.click("#nextResponse")
page.wait_for_timeout(500)
stepped = left_pane(page)["position"]
page.click("#prevResponse")
page.wait_for_timeout(500)
came_back = [left_pane(page)["position"], entry_b()["chain"]]
check("the Workflow map and the arrows count analyses, not branches (0320): eleven chains in the thread, nine boxes - the two analyses that went on another way each saying "
      "so -, the open box that of the analysis on screen, showing the branch; the arrows step to the next analysis and back to the branch that was on screen. The drawer's "
      "Workflow level is lit and says how many chains and branches; the thread's synthesis is a box on it, written at four chains - how many chains it is written from - and no bar; the head is the drawer's one head, and its panel says from the first "
      "what the chain on screen is - its place, its id and its question (0332, 0333); a click where the left bar's button stands - the page is dimmed under the drawer (0329) - shuts the drawer",
      thread_map["boxes"] == 9 and entry_b2["n"] == n_b + 2 == 11 and thread_drawer["sub"] == "9 chains · 2 branches" and thread_map["branches"] == ["1 branch", "1 branch"]
      and thread_drawer["head"] == map_head() and thread_drawer["title"] == "Workflow" and thread_drawer["says"]
      and bool(re.fullmatch(r"Chain \d", thread_drawer["foot_head"])) and thread_drawer["foot_tags"][:1] == ["on screen"] and thread_drawer["foot_go"] is None
      and ["Id", str(entry_b2["chain"])] in thread_drawer["rows"]
      and thread_map["on"] == [f"chain {thread_map['at']}"] and tid_b == traj["thread"] and thread_drawer["synthesis"][0] == "Synthesis"
      and thread_drawer["synthesis"][1].startswith(f"{written_b} chains · ") and thread_drawer["bar"] is None and thread_map["level"] == "workflow"
      and page.evaluate("() => getComputedStyle(document.getElementById('workflowMapModal')).display") == "none"
      and stepped != at_first and came_back == [at_first, entry_b2["chain"]], (thread_map, at_first, stepped, came_back))

# a branch the server does not start: the request is changed on its way so that it names a turn the analysis never had
open_turn_map(page)
turn_box(page, "(sub, mark) => mark === 'hint'")
page.wait_for_function("() => BranchUI.standing() !== null", timeout=10000)
runs_were = len(runs_b())
page.evaluate("""() => { const send = window.authService.fetch;
                window.authService.fetch = function (url, o) { if (url === '/query') { const b = JSON.parse(o.body); if (b.branch) { b.branch.turn = 99; o = Object.assign({}, o, { body: JSON.stringify(b) }); window.authService.fetch = send; } }
                                                               return send.call(window.authService, url, o); }; }""")
page.fill("#queryInput", "this one is refused")
page.click("#submitQuery")
page.wait_for_function("() => !queryRunning && BranchUI.standing() !== null && document.getElementById('queryInput').value === 'this one is refused'", timeout=60000)
page.wait_for_timeout(300)
refused = left_pane(page)
said_no = page.evaluate("() => document.getElementById('summaryContent').textContent")
check("a branch the server does not start (0320): it says why - the person reads it - and nothing is kept of the request: no chain on the page or on the record; the chain the "
      "hint was typed on is back at its turn, the hint in the composer to send again",
      "Turn 99 cannot be gone on from" in said_no and entry_b()["n"] == n_b + 2 and len(runs_b()) == runs_were and entry_b()["chain"] == entry_b2["chain"]
      and refused["standing"] == {"chain": entry_b2["chain"], "turn": 5} and refused["turns"] == [[5, False]] and refused["kept"]["open"] is False and refused["chip"].startswith("From turn 5")
      and refused["position"] == at_first, (said_no[-200:], refused, entry_b()))
page.click("#branchChip button")
page.fill("#queryInput", "")
left_it = left_pane(page)
sent_n = page.evaluate("""async (a) => { const r = await window.authService.fetch('/query', { method: 'POST', headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ query: a.hint, thread_id: a.thread, chain_id: a.chain, branch: { turn: null } }) }); return (await r.text()).split('\\n').filter(l => l.trim()).map(l => JSON.parse(l)); }""",
                       {"hint": mod.BRANCH_HINT, "thread": int(tid_b), "chain": int(first_b["id"])})
check("the cross on the composer's row leaves the turn: the pane is whole, the composer its own; and a request whose branch names no turn is refused by the server - what was "
      "typed is not asked as a question, no chain is made",
      left_it["standing"] is None and left_it["chip"] == "" and left_it["hidden"] == 0 and left_it["controls"] == [True, True, True]
      and any(str(m.get("error", "")).startswith("Turn 0 cannot be gone on from: this analysis can go on from turns 1 to ") for m in sent_n)
      and not any(m.get("type") == "id" for m in sent_n) and len(runs_b()) == runs_were, (left_it, [m for m in sent_n if m.get("error") or m.get("type") == "id"]))
page.evaluate("(c) => navigateToChainId(c)", int(last_b["id"]))      # the chain the walk goes on from
page.wait_for_function("(c) => String(currentData.chain_id) === String(c)", arg=last_b["id"], timeout=10000)
