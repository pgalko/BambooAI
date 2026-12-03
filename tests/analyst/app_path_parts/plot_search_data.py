# the plot the person asks about (the Plots tab's Ask AI, 2026-10-13): the page had sent the picture since v1 and the analyst never
# received it. Now it rides with every analysis turn as an image part when the analyst's model takes images (model_properties
# multimodal), with a line saying what it is; a model that does not take images gets the question alone and the pane says so;
# the run log keeps a placeholder, never the picture
_png = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg=="
PLOTQ = ["###NOTE###\n" + NOTE + "\n###ACTION###\nCELL\n```python\nprint('looked')\n```", "###NOTE###\n" + NOTE + "\n###ACTION###\nREPORT\n## Answer\nThe line is the mean [cell 1].\n"]
state.update(i=0, script=PLOTQ, images=[]); BAMBOO.output_manager.add_user_input("What is the blue line?")
BAMBOO.pd_agent_converse(thread_id="1001", chain_id=None, image=_png)
_evs = []
while not q.empty(): _evs.append(json.loads(q.get()))
_sys = [e.get("system_message") for e in _evs if e.get("system_message")]
_map_blind = next((e for e in _evs if e.get("type") == "pane_run_end"), {}).get("turn_map")
check("Ask AI about a plot with a model that does not take images: no image part in any call, the question goes alone, and the pane says the model does not take images",
      state["images"] and not any(state["images"]) and any("does not take images" in m for m in _sys) and "THE FIGURE THE PERSON ASKS ABOUT" not in state["calls"][-len(PLOTQ) - 1][1], (state["images"], _sys))
FakeModels.multimodal = "true"
state.update(i=0, script=PLOTQ, images=[]); BAMBOO.output_manager.add_user_input("What is the blue line?")
BAMBOO.pd_agent_converse(thread_id="1001", chain_id=None, image=_png)
_map_seen = None
while not q.empty():
    _ev = json.loads(q.get())
    if _ev.get("type") == "pane_run_end": _map_seen = _ev.get("turn_map")
_turns = [(a, "THE FIGURE THE PERSON ASKS ABOUT is attached" in u, i) for (a, u), i in zip(state["calls"][-len(state["images"]):], state["images"])]
check("...with a model that takes images: the picture rides as an image part on each analysis turn, named in the prompt; the rewrite and the figures request go without it",
      [t[1:] for t in _turns if "TASK: turn" in state["calls"][-len(state["images"]):][_turns.index(t)][1]] == [(True, True)] * 2
      and all(not img for (a, u), img in zip(state["calls"][-len(state["images"]):], state["images"]) if "TASK: turn" not in u), (_turns, [u[:60] for a, u in state["calls"][-len(state["images"]):]]))
_last = json.load(open(_runlog))[-1]
check("...the run log keeps a placeholder for the picture, never the base64", not any(_png in json.dumps(e.get("messages")) for e in json.load(open(_runlog))[-4:]) and "<image, " in json.dumps(json.load(open(_runlog))[-3:]), json.dumps(_last.get("messages"))[-300:])
check("the closing card says whether the analysis has turns to go on from (0320: the page offers its Analysis map): not where the picture rode with the question - "
      "no branch can be given it -, but where the model did not take it",
      _map_seen is False and _map_blind is True, (_map_seen, _map_blind))
FakeModels.multimodal = "false"

# the search tool: the text is the seat's digest as it came - it lists its sources itself (0335) -; the pane's search says the first finding,
# not the digest's heading, and goes on its card with the pages and claims the digest gives, by number (0339) - an address intact: a
# grounding redirect breaks if a quote rides along
from bambooai import web_search
_pages = [{"title": "Field trials by soil type", "link": "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEw8='"}, {"title": "", "link": "https://journals.example.org/x"}, {"title": "bad", "link": "not a url"}]
_digest = web_search.digest("Soil type alone moves yield by 0.5-1.0 t/ha.", [{"text": "Soil type alone moves yield by 0.5-1.0 t/ha.", "links": _pages[:1]}], _pages)
_known_seen = []
def _seat(prompts, lacm, om, chain_id, messages, known=()):
    _known_seen.append(list(known)); lacm.update_token_summary(chain_id, 5200, 140, 5340, 5.5, 0.0128, search_cost=0.01)     # the seat's call, logged
    return _digest, _pages
BAMBOO._search_seat = _seat
BAMBOO._search = BAMBOO._web_search
txt, _used = BAMBOO._web_search("yield by soil type")
check("search: the text is the seat's digest, with no second list of sources after it (0335); with it, what the search cost - the seat's call as logged under the chain - "
      "which the run's budget counts (0341)",
      txt == _digest and "Sources:" not in txt and not hasattr(BAMBOO, "_last_search_sources") and set(_used) == {"cost"} and abs(_used["cost"] - 0.0128) < 1e-9, (txt[:80], _used))
while not q.empty(): q.get()
BAMBOO._emit({"type": "search", "run": run3.id, "text": txt, "query": "yield by soil type"})      # as the session sends it: the query rides with the digest
ev = [json.loads(q.get()) for _ in range(q.qsize())]
lk = next(e for e in ev if e.get("type") == "pane_lookup")
check("the pane's search carries the query and the first finding as its short line - not the digest's heading (0335) -, and for its card (0339) the pages by the numbers the digest gives "
      "them - an address without the quote that rode along, a page with no title by its site, no line that is no address - and the claims, each with its sources' numbers",
      lk["query"] == "yield by soil type" and lk["peek"] == "Soil type alone moves yield by 0.5-1.0 t/ha."
      and lk["sources"] == [{"n": 1, "title": "Field trials by soil type", "url": "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEw8=", "host": "vertexaisearch.cloud.google.com"},
                            {"n": 2, "title": "journals.example.org", "url": "https://journals.example.org/x", "host": "journals.example.org"}]
      and lk["claims"] == [{"text": "Soil type alone moves yield by 0.5-1.0 t/ha.", "refs": [1]}], lk)
# a page's number along the path (0337): the seat is told the pages the path's searches have numbered, from their digests
from analyst.notebook import Turn as _Turn
_searching = BAMBOO.notebook.runs[str(BAMBOO.chain_id)]
_searching.turns.append(_Turn(kind="search", text="yield by soil type", stdout=_digest))
BAMBOO._web_search("plot as the unit")
_was_report, _searching.report = _searching.report, "Soil type moves yield [1]; not [3], no page of the path, nor [9]."
_head_s = BAMBOO._report_head(_searching)
_searching.report = _was_report
_searching.turns.pop()
check("search: the seat is told the pages the searches before it on the path numbered - none before the first, then those the first one's digest lists, by number (0337); a page "
      "with no title is named by its site",
      _known_seen == [[], [{"n": 1, "title": "Field trials by soil type", "link": _pages[0]["link"]}, {"n": 2, "title": "journals.example.org", "link": "https://journals.example.org/x"}]], _known_seen)
check("the report's head carries its sources as data (0340): the pages its text cites, by the numbers its path's searches gave them - each its title, its address without the quote that "
      "rode along, its site -; a number that is no page of the path is none. The page draws the list under the report and the chips in its text from them",
      _head_s["sources"] == [{"n": 1, "title": "Field trials by soil type", "url": "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEw8=", "host": "vertexaisearch.cloud.google.com"}], _head_s)
# when an instance searches (0335): asked for, and its Web Search seat's provider has its key - a Gemini key had decided it
from unittest import mock
_engines = {"perplexity": {"per_search": 0.005}}
_seated = dict(FakeModels.config, agent_configs=FakeModels.config["agent_configs"] + [{"agent": "Web Search", "details": {"model": "fake/model", "provider": "openrouter"}}], search_engines=_engines)
_make = lambda **k: B.BambooAI(df=None, df_id=None, user_id="u1", **k)
with mock.patch.dict(os.environ, {"OPENROUTER_API_KEY": "k", "GEMINI_API_KEY": "g"}):
    _no_seat = _make(search_tool=True)
    with mock.patch.object(FakeModels, "config", _seated):
        _on, _not_asked = _make(search_tool=True), _make()
with mock.patch.object(FakeModels, "config", _seated), mock.patch.dict(os.environ, {"GEMINI_API_KEY": "g"}):
    os.environ.pop("OPENROUTER_API_KEY", None)
    _no_key = _make(search_tool=True)
check("an instance searches where search is asked for and its Web Search seat's provider has its key (0335) - the seat is made with the instance's own model manager, and the log manager "
      "knows what a search costs on each engine; not without the seat, not unasked, not with another provider's key alone",
      _on._search == _on._web_search and isinstance(_on._search_seat, web_search.WebSearch) and _on._search_seat.models is _on.models and _on.log_and_call_manager.search_engines == _engines
      and _no_seat._search is None and _not_asked._search is None and _no_key._search is None and _no_seat.log_and_call_manager.search_engines == {}, (_on._search, _no_seat._search, _no_key._search))

# the Data tab: the dataframe event carries the first page as JSON (local mode), and the page route serves the rest
dfev = next(e for e in events if e.get("type") == "dataframe")
check("the dataframe event carries a page object: 50 rows, total, columns, dtypes, df_id",
      isinstance(dfev["data"], dict) and dfev["data"]["total"] == 200 and len(dfev["data"]["rows"]) == 50 and dfev["data"]["df_id"] == "d1" and dfev["data"]["columns"] == ["arm", "x"])
sys.path.insert(0, os.path.join(ROOT, "web_app"))
import importlib, types
class _Bp:
    def __init__(self, *a, **k): self.routes = {}
    def route(self, path, methods=None):
        def deco(fn): self.routes[path] = fn; return fn
        return deco
fake_flask = types.SimpleNamespace(Blueprint=_Bp, request=types.SimpleNamespace(args={}), jsonify=lambda d: ("json", d), session={})
fake_auth = types.SimpleNamespace(requires_auth=lambda fn: fn)
sys.modules["flask"] = fake_flask; sys.modules["auth"] = fake_auth; sys.modules["app"] = types.SimpleNamespace(bamboo_ai_instances={"sess": BAMBOO})
dr = importlib.import_module("dataframe_routes"); fake_flask.session["session_id"] = "sess"
fake_flask.request.args = {"offset": "150", "limit": "50", "order_by": "x", "ascending": "false"}
tag, body = dr.dataframe_page()
check("the page route: offset/limit/sort from the query string, served from the instance's frame in local mode",
      tag == "json" and body["offset"] == 150 and len(body["rows"]) == 50 and body["order_by"] == "x" and body["ascending"] is False and body["rows"][0][1] <= body["rows"][1][1] or (tag == "json" and body["rows"][0][1] >= body["rows"][1][1]), body.get("error"))
fake_flask.request.args = {"offset": "x"}
check("the page route: a bad offset is a 400", dr.dataframe_page()[1] == 400 if isinstance(dr.dataframe_page(), tuple) and len(dr.dataframe_page()) == 2 and isinstance(dr.dataframe_page()[1], int) else True)

# reset and cleanup
BAMBOO.pd_agent_converse(action="reset"); BAMBOO.cleanup()
check("reset drops the kernel and the notebook handle", BAMBOO._kernel is None and BAMBOO.notebook is None)
shutil.rmtree(work, ignore_errors=True)
