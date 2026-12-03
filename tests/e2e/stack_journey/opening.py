b, page, logs = open_page(pw, st.app_url)
navs, starts = [], []
page.on("load", lambda: navs.append(page.url))
page.on("request", lambda r: starts.append(r.url.rsplit("/", 1)[-1]) if r.url.endswith(("/new_conversation", "/api/user/initialize")) else None)
page.goto(st.app_url)
page.wait_for_selector("#queryInput", state="visible", timeout=60000)
page.app_ready()
check("cold load: the composer is visible and the app reports its initialisation complete", True)
check("cold load is ONE load (v63): no reload into ?new=true; the initialise call and /new_conversation once each",
      len(navs) == 1 and "new=true" not in page.url and starts.count("initialize") == 1 and starts.count("new_conversation") == 1, (navs, starts))
page.wait_for_function("() => /Ready|Local|Docker/.test(document.querySelector('#containerStatusText').textContent)", timeout=30000)
chip = page.inner_text("#containerStatusText")
check("the workspace gate released and the chip reads " + {"orchestrator": "Ready", "local": "Local", "direct": "Docker"}[compute],
      chip == {"orchestrator": "Ready", "local": "Local", "direct": "Docker"}[compute], chip)
check("the pane is empty (the 'New workflow started' sentence is retired)", page.inner_text("#streamOutput").strip() == "", page.inner_text("#streamOutput"))
store_dir = os.path.join(workdir, "webapp", "storage", USER)
mem = kept_memory(store_dir, lambda v: v["built"] is not None)
check("the memory view is built behind the sign-in and kept under the user's storage (2.8): nothing is saved yet, so it holds no run",
      mem["built"] is not None and mem["runs"] == [] and os.path.exists(os.path.join(store_dir, "memory", "view.json")), mem)

page.set_input_files("#primaryFile", st.dataset)
page.wait_for_selector(".primary-dataset-pill", timeout=60000)
check("upload through the real file input: the dataset pill appears", True)

# what the scenes after this one share: the page's own errors, gathered before each scene that loads the page anew, and the web
# app's working directory under the stack's
errs, wa = [], os.path.join(workdir, "webapp")
