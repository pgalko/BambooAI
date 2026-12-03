# the synthesis of the thread (0373, docs/SYNTHESIS_DESIGN.md): its four chains put together into one document; written, the thread is saved whole - the map stays open
traj = {"thread": walk_synthesis(page, mod, os.path.join(workdir, "webapp"), edition, USER)}
# what was saved is memory (2.8, docs/ARCHITECT_DESIGN.md §3.5): the view follows behind the save, from the thread's record
record = json.load(open(os.path.join(store_dir, "threads", traj["thread"] + ".json")))["runs"]
reported = sorted(c for c, r in record.items() if (r.get("report") or "").strip())
mem = kept_memory(store_dir, lambda v: len([r for r in v["runs"] if r["thread"] == traj["thread"]]) == len(reported))
mine = {r["run"]: r for r in mem["runs"] if r["thread"] == traj["thread"]}
check("what was saved is memory: behind the save the view holds the thread's chains - each stored alongside, with its question, its report and its cells' code from the record; "
      "a follow-up names the chain it was built on",
      sorted(mine) == reported and len(reported) == 4 and all(r["marks"] == ["alongside"] for r in mine.values())
      and all(r["question"] == record[c]["question"].strip() and r["report"] == record[c]["report"].strip()
              and [x["code"] for x in r["cells"]] == [t["code"] for t in record[c]["turns"] if t["kind"] == "cell" and t.get("cell_no") is not None and t.get("step") != "figures"]
              and r["path"][-1:] == ([f"{traj['thread']}/{record[c]['parent']}"] if record[c].get("parent") else []) for c, r in mine.items())
      and any(r["path"] for r in mine.values()) and any(r["cells"] for r in mine.values()), (reported, {c: (r["marks"], r["path"], len(r["cells"])) for c, r in mine.items()}))
page.click("#workflowMapModal .workflow-close")
page.wait_for_timeout(300)

# Save (2026-10-10, routines): the pill opens its menu; Save as favourite saves at once (2.8: no dialog, no rating)
page.click("#saveButton")
page.wait_for_selector("#saveMenu", state="visible", timeout=10000)
menu_items = page.evaluate("() => [...document.querySelectorAll('#saveMenu .it b')].map(e => e.textContent)")
check("the Save pill opens its menu: Save as favourite and Save as routine", menu_items == ["Save as favourite", "Save as routine"], menu_items)
page.click("#saveMenu .it[data-act='favourite']")
page.wait_for_function("() => (responses[currentResponseIndex] || {}).bookmark_type === 'individual' && document.getElementById('saveButton').classList.contains('saved')", timeout=30000)
saved = page.evaluate("""() => { const p = document.getElementById('saveButton'), t = document.getElementById('summaryPopup');
                return { pill: [getComputedStyle(p).display, p.className, p.textContent.trim()], said: getComputedStyle(t).display !== 'none' ? t.textContent : '',
                         dialog: !!document.getElementById('rankModal'), thread: String(currentData.thread_id), chain: String(currentData.chain_id) }; }""")
fav4 = os.path.join(workdir, "webapp", "storage", USER, "favourites", saved["thread"], saved["chain"] + ".json")
fav4_doc = json.load(open(fav4)) if os.path.exists(fav4) else {}
check("Save as favourite is one click (2.8): no dialog and no rating - the page says it is saved, the chain stored alongside becomes the one picked, and the pill stays, marked saved and reading Saved (0382; its menu still offers Save as routine)",
      saved["pill"][0] != "none" and "saved" in saved["pill"][1].split() and saved["pill"][2] == "Saved" and "Saved as favourite" in saved["said"] and not saved["dialog"]
      and fav4_doc.get("bookmark_type") == "individual" and "rank" not in fav4_doc, (saved, sorted(fav4_doc)[:14]))
mem = kept_memory(store_dir, lambda v: any(r["run"] == saved["chain"] and r["marks"] == ["picked"] for r in v["runs"]))
check("... and in memory the chain is the one picked, the others still alongside",
      {r["run"]: r["marks"] for r in mem["runs"] if r["thread"] == saved["thread"]} == {c: ["picked"] if c == saved["chain"] else ["alongside"] for c in reported},
      {r["run"]: r["marks"] for r in mem["runs"]})
