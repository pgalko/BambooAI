# The lock of training mode (docs/TRAINING_DESIGN.md §8, 0410), walked in the page: what is on the Data tab is locked under a
# name from the Dataset cache dialog, and an episode is then run on the locked dataset.

def walk_lock(page, st, mod, wa, edition, user, workdir):
    """The walk runs with BAMBOO_TRAINING=on. In the self-hosted edition the Dataset cache dialog then has one more group:
    what is locked, a name box and one action. The table on the Data tab is locked under a name - the folder is there with
    its description and every file's fingerprint -, a name in use is refused in a sentence, and an episode run from the
    command line on the locked dataset ends by itself and names the dataset in its record. On the hosted service the
    switch is ignored: no group, no routes, nothing written."""
    import subprocess
    page.evaluate("() => { handleNewConversation(); }")
    page.wait_for_url("**/?new=true", timeout=60000)
    page.wait_for_selector("#queryInput", state="visible", timeout=60000)
    page.app_ready()
    page.wait_for_function("() => /Ready|Local|Docker/.test(document.querySelector('#containerStatusText').textContent)", timeout=60000)
    page.set_input_files("#primaryFile", st.dataset)
    page.wait_for_selector(".primary-dataset-pill", timeout=60000)
    page.wait_for_timeout(500)
    page.click("#datasetManagerPill")
    page.wait_for_function("() => document.getElementById('datasetManagerModal').style.display === 'flex' && document.getElementById('generatedDatasetList').textContent.trim() !== ''", timeout=30000)
    page.wait_for_timeout(600)
    if edition == "hosted":
        check("on the hosted service training mode does not exist, whatever the switch says: the Dataset cache dialog has no training group, its routes are not there, and "
              "nothing was recorded or locked",
              page.evaluate("() => window.TRAINING_MODE") is False and page.locator("#trainingDatasetList").count() == 0 and page.locator("#trainingLockButton").count() == 0
              and page.evaluate("async () => [(await window.authService.fetch('/training/datasets')).status, (await window.authService.fetch('/training/lock', { method: 'POST' })).status]") == [404, 404]
              and not os.path.exists(os.path.join(wa, "training")), (page.evaluate("() => window.TRAINING_MODE"), os.path.exists(os.path.join(wa, "training"))))
        page.click("#datasetManagerModal .close")
        return
    page.wait_for_function("() => document.getElementById('trainingDatasetList') && document.getElementById('trainingDatasetList').textContent.trim() !== ''", timeout=30000)
    group = page.inner_text(".ds-training")
    check("training mode: the Dataset cache dialog has one more group - nothing locked yet, a name box, the one action, and the line that says runs in the page are recorded",
          "TRAINING DATASETS" in group.upper() and "Nothing locked yet" in group and "Lock what is on the Data tab" in group and "Training mode is on. Runs in the page are recorded." in group
          and page.get_attribute("#trainingLockName", "placeholder") == "Name for the dataset", group)
    page.fill("#trainingLockName", "field-trial-walk")
    page.click("#trainingLockButton")
    wait_text(page, "#trainingLockStatus", "Locked as field-trial-walk.", 60000)
    listed = page.inner_text("#trainingDatasetList")
    at = os.path.join(wa, "training", "datasets", "field-trial-walk")
    described = json.load(open(os.path.join(at, "dataset.json"), encoding="utf-8"))
    main = described["files"][0]
    check("the table on the Data tab is locked under the name: the dialog says so and lists the dataset with what it holds, the name box is empty again, and the folder holds "
          "the table and a description with each file's fingerprint",
          "field-trial-walk" in listed and "720 rows" in listed and "Nothing locked yet" not in listed and page.input_value("#trainingLockName") == ""
          and "success" in page.get_attribute("#trainingLockStatus", "class") and (main["role"], main["path"], main["shown_as"], main["rows"]) == ("primary", "primary.parquet", "field_trial.csv", 720)
          and all(len(f["sha256"]) == 64 and os.path.isfile(os.path.join(at, f["path"])) for f in described["files"]) and described["name"] == "field-trial-walk"
          and described["source"] == {"kind": "upload"}, (listed, described))
    page.fill("#trainingLockName", "field-trial-walk")
    page.keyboard.press("Enter")
    wait_text(page, "#trainingLockStatus", "locked already", 60000)
    check("a name in use is refused in a sentence, on Enter as on the button: a dataset is never changed",
          "error" in page.get_attribute("#trainingLockStatus", "class") and "never changed" in page.inner_text("#trainingLockStatus")
          and page.locator("#trainingDatasetList .ds-locked").count() == 1, page.inner_text("#trainingLockStatus"))
    drawn = page.evaluate("""() => { const line = document.getElementById('trainingLockStatus'), s = getComputedStyle(line), probe = document.createElement('span');
        probe.style.color = 'var(--c-fail)'; line.parentNode.appendChild(probe); const failed = getComputedStyle(probe).color; probe.remove();
        return { frame: [s.borderTopWidth, s.borderRightWidth, s.borderBottomWidth, s.borderLeftWidth], padding: [s.paddingTop, s.paddingRight, s.paddingBottom, s.paddingLeft],
                 behind: s.backgroundColor, colour: s.color, failed: failed }; }""")
    check("the lock's answer is plain text: no frame around it, no padding of a box, nothing behind it - and a refusal keeps the colour of what failed",
          drawn["frame"] == ["0px"] * 4 and drawn["padding"] == ["0px"] * 4 and drawn["behind"] == "rgba(0, 0, 0, 0)" and drawn["colour"] == drawn["failed"], drawn)
    page.click("#datasetManagerModal .close")
    page.click("#datasetManagerPill")
    page.wait_for_function("() => document.getElementById('datasetManagerModal').style.display === 'flex' && document.getElementById('generatedDatasetList').textContent.trim() !== ''", timeout=30000)
    check("the line under the action answers the last press alone: when the dialog is opened again the refusal is gone, and the name with it",
          not page.locator("#trainingLockStatus").is_visible() and page.inner_text("#trainingLockStatus") == "" and page.input_value("#trainingLockName") == ""
          and page.locator("#trainingDatasetList .ds-locked").count() == 1, (page.inner_text("#trainingLockStatus"), page.input_value("#trainingLockName")))
    page.click("#trainingLockButton")
    page.wait_for_function("() => { const s = document.getElementById('trainingLockStatus'); return s.style.display !== 'none' && /error|success/.test(s.className); }", timeout=60000)
    said, stands = page.inner_text("#trainingLockStatus"), page.evaluate("() => document.activeElement && document.activeElement.id")
    page.keyboard.type("f")
    check("with no name the answer is a plain sentence and the cursor stands in the name box; a name typed there clears the line",
          said == "Give the dataset a name." and stands == "trainingLockName" and page.input_value("#trainingLockName") == "f" and not page.locator("#trainingLockStatus").is_visible(),
          (said, stands, page.input_value("#trainingLockName"), page.inner_text("#trainingLockStatus")))
    page.click("#datasetManagerModal .close")
    tasks, out = os.path.join(workdir, "walk_tasks.jsonl"), os.path.join(workdir, "runs", "walk")
    with open(tasks, "w", encoding="utf-8") as fh:
        fh.write(json.dumps({"task_id": "walk-001", "prompt": mod.QUESTIONS[0], "data": "field-trial-walk"}) + "\n")
    ran = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "stack", "episode_launcher.py"), tasks, "--out", out, "--config", os.path.join(wa, "config", user, "LLM_CONFIG.json"),
                          "--data-root", os.path.join(wa, "training", "datasets"), "--compute", "local", "--home", os.path.join(workdir, "episode_home")],
                         capture_output=True, text=True, timeout=300, env=dict(os.environ, STACK_STREAM_DELAY="0"))
    record = os.path.join(out, "episodes", "walk-001", "0")
    summary = json.load(open(os.path.join(record, "episode.json"), encoding="utf-8")) if os.path.exists(os.path.join(record, "episode.json")) else {}
    check("an episode run from the command line on the locked dataset ends by itself, and its record names the dataset with the fingerprints the lock wrote",
          ran.returncode == 0 and (summary.get("termination") or {}).get("status") == "completed" and summary["input_spec"]["dataset"]["name"] == "field-trial-walk"
          and [f["sha256"] for f in summary["input_spec"]["dataset"]["files"]] == [f["sha256"] for f in described["files"]] and summary["metrics"]["committed_cells"] >= 1,
          (ran.returncode, (ran.stdout + ran.stderr)[-500:], summary.get("termination")))
