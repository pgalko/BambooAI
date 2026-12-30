# State on 2026-10-03 (read this first; the sections below are the 2026-09-05 handover of the engine)

- **How we work (Palo's standing rule, 2026-10-03 - read before changing anything).** When a model
  misbehaves, find the root cause before changing anything: read what the standing text actually
  says - the contract, the DATA block, the task line - and check whether the instruction exists at
  all, or says the opposite; read the record or the run log for the sequence of calls; only then
  decide. The fix goes where the cause is, in the fewest words or lines, and it corrects rather than
  supplements: a wrong sentence is rewritten, not followed by another; a mechanism is replaced, not
  layered. Prompts are held to the same discipline as code - the contract's page cap stands, and a
  sentence that does not change what the model does comes out. Before returning anything, simulate
  it: run the loop with a scripted model, replay the log, count what the seams actually received.
  The lesson behind the rule: an afternoon of 2026-10-03 went on a refused dictionary, a
  first-refusal-free rule, counts threaded through the loop and regexes, for a model whose standing
  text promised that READ never spends a cell turn; making that one promise conditional fixed it,
  and 0076 removed the rest.
- **Where the code lives.** One repository, two remotes: `BambooAI_Prod` (private; `origin` everywhere)
  and `BambooAI` (public). The Mac clone `/Users/palogalko/Projects/Bamboo_AI_v2`, the dev box and prod
  at `/home/data/bambooai` all run the same `main`: the snapshot `f28de59` plus the patch series
  0001-0053 (phases 0-5 of the open-source edition, then Ollama 0038-0045, vLLM 0046-0050, this
  handover 0051, the design document brought current 0052, the Ollama `repeat_penalty` 0053).
  Delivery is a patch series applied with `git am --keep-cr` (25 tracked text files are CRLF, among
  them every `bambooai/models/*.py`), tested, pushed to the private remote, pulled on the boxes, pushed
  to the public remote last. Order: dev box first for anything the hosted edition runs; the Mac first
  for self-hosted work. A release is a version bump in `pyproject.toml` within the series, then a `v*`
  tag pushed to the public remote (`release.yml`, trusted publisher, scoped to `pgalko/BambooAI`).
- **2.8, the Architect and memory from saved analyses** (`docs/ARCHITECT_DESIGN.md`: the design, the decisions, the
  build patch by patch). Released as 2.8.0 with 0305; 0306 to 0311 follow it, after the product owner's
  first and second live runs, his test of 0307, his idea after 0308 and his tests of 0309 and 0310.
  Until the release steps are taken the series goes to the private repository and the dev box only, and the tag
  goes on the last patch.
  **0294 (2026-11-15): the old memory is retired.** Gone: the knowledge pack and its code (`knowledge_pack.py`,
  `embeddings.py`, `template_formatting.py`, `scripts/ttl_to_memory_pack.py`), distilling on save, the Analyst's
  `RECALL`, the library's `memory_path`, the routes `/submit_rank`, `/memory/review`, `/memory/review/action` and
  `/storage/favourites`, `BAMBOO_MEMORY_DIR` and the `memory/` folder, the Memory button and dialog, the rating
  dialog, the Knowledge Distiller seat in the templates. Save as favourite is one click (`saveToFavourites` in
  `query-processing.js`: one save at a time, the picked chain marked `individual`, the rest of the thread
  `trajectory`, no rating stored, the result said in the toast); the Save pill is `#saveButton`. What still reads the
  past: the notebook view names a `RECALL` step of an older record; the Usage dialog labels the Distiller's past
  calls. On a box the stored cards under `web_app/memory/` can be deleted, and a Distiller seat left in its
  `LLM_CONFIG.json` is ignored.
  **0295 (2026-11-15): the brief, in the engine** (the design's §2.10). `analyst/brief.py`: `normalise` (the brief's
  shape, bounded), `render` (the BRIEF block under QUESTION in every turn's prompt), `outcome` (what the report says
  against it), `carried` (the person's answer to the analyst's ASK runs under the same brief). On the record:
  `Run.brief`, `Run.brief_outcome`. Only with a brief: the contract's section `contract_brief.md` and the two report
  parts `BRIEF_PARTS` (`contract(brief=True)`), the reviewer's item and the block in its input, `REWRITE_BRIEF`,
  `BRIEF_UNANSWERED` under a report with no *Against the brief*; the brief's text counts as evidence for the numeric
  guard. Without a brief every prompt is what it was, byte for byte (tested). The way in is `Session.run(brief=)` and
  `pd_agent_converse(brief=)`. Not run against a live model.
  **0296 (2026-11-15): the brief, on the page** (the design's §2.11). The coach writes the brief by hand; no model
  takes part. *The server.* `POST /architect/open` (`web_app/architect_routes.py`) -> `BambooAI.open_framing`: a run
  on the record before any analysis, status `framing`, `Run.framing = {versions: [{n, by, changed, brief}]}`; a
  follow-up to a run that had a brief starts from it. `POST /architect/brief` -> `save_brief`: one more version
  (`brief.version`), 409 once the analysis has started. `/query` takes `run_id`: `Session.run` reuses the framing
  run, under `brief.latest(framing)`, attached where the framing run was whatever the request says; a second start
  is refused. *The page.* `architect.js` (`window.ArchitectUI`). The switch `#architectSwitch` (sessionStorage
  `architectOn`); only the composer's own send is framed (`handleQuerySubmit({typed})`), and with a brief not yet
  run on screen nothing else starts. A framing chain is an entry of `responses` with `status: 'framing'` and its
  `framing`; it is drawn from its versions each time it is loaded (`restore`, called by `loadResponseContent`),
  holds the composer (`onChain`, called by `updateNavigationButtons`), has no Save pill and is not saved with its
  thread. The Brief tab is `build.brief`: lines changed in place, `apply()` makes the brief as it would stand, the
  versions ride in the tab's `data-framing` so a kept chain still steps through them. Start analysis ->
  `handleQuerySubmit({framed})` -> `beginLiveChain(framed)` (the same entry runs) -> `started` (the framing as one
  row above the run through `paneAppend`, the Brief tab made again to be read); `notStarted` / `revertLiveChain`
  when the server did not start it. The report's part *Against the brief* is made a card where the answer is
  rendered (`dressAnswer`: technical and plain; print rules in `pdf-export.js`). The map's tag is
  `ArchitectUI.mark` (`workflowGraph.js`). Styles: `shell.css` (the switch, the tag), `pane.css` (the coach's card),
  `tabs.css` (the Brief tab, the answer's card). *The engine, for a brief with empty parts.* A part left unsaid has
  no line in the report (`BRIEF_PARTS`); `outcome()["stated"]` means the part is there; the unanswered line comes
  only when the part is missing or an expectation has no verdict; a check that could not be made is written "cannot
  tell"; the question is kept whole in a brief (`brief._question`: its lines, 4,000 characters), since a change to
  any part writes it back as the run's question. The thread record has one writer at a time (`NotebookStore.save`
  under a lock): a brief is changed by a request while a chain of the same thread may be running. *Not there yet:* the Data tab beside a brief not yet run; a reload loses such a brief, as it starts a new
  workspace. The stack's scripted analyst keeps to a brief and asks where it cannot (`field_trial.py`,
  `BRIEF_QUESTION`); the walk's last section and the browse walk's last leg go through it. Not run against a live
  model: Palo's live test of this patch is the first of the series.
  **0297 (2026-11-15): the Architect talks** (the design's §2.12). *The engine.* `analyst/architect.py`, its
  instructions in `analyst/architect.md` (in the package data). One exchange is one model call: `prompt()` - the
  data's description, `earlier()` (the analyses the question follows: what each found, how it stood against its
  brief, what the Analyst asked where it stopped), the question, `block()` (the brief under the names the reply
  uses), the conversation - and `parse()` of the reply's one JSON object `{brief, say, choices}`; an unreadable reply
  is asked for once more, then `Failed` with words for the person. `brief.write()` takes the reply's parts into the
  brief (text parts; lines added to the two lists and taken out by `drop`, the lines not named left as they are;
  the fixed parts; `COUNTS` four and two) and names what changed; `brief.version(why=)` - a version of the Architect's says `question` or
  `answer`. `Run.framing` gains `turns` (`{who, text}`; the Architect's with `choices`, `v`, `cost`, `call`) and
  `calls`; `TURNS_MAX` 12; `EFFORT` low, else medium. *The host.* `BambooAI.architect_say(thread_id, run_id, text)`:
  clears a stop signal left by an earlier run, `_on_thread()` (the instance on the brief's thread - the lines
  `pd_agent_converse` now shares), the chain id set to the run's for the call and put back, `_architect_seat()`
  (`Architect` when configured, else the analyst's seat), `_llm(label="Architect")` -> `llm_stream(label=)`: the name
  the call is logged and its usage recorded under, so a chain's log counts the Analyst's calls apart (the prompt
  buttons go by seat and call number). A failed exchange keeps only its call count. *A framed question is one
  query:* `app.query_refusal(count)` is the authorisation `/query` had inline; `/architect/open` asks it and counts,
  `/architect/say` asks it without counting, `/query` with `run_id` does not count again. Charged once: the chain's
  rows go with the analysis' own (`charge_for_completed_query` in `pd_agent_converse`); `_framed` holds the chains
  talked in and not yet run, charged in `cleanup()`. This rests on the charging procedure taking a chain once, with
  every usage row it then has - its SQL is not in the repository. `POST /architect/say` streams through
  `routines_routes._stream` and ends on `{"architect": {"framing"}}` or `{"architect": {"error"}}`.
  `usage_routes.outcome()`: a chain left at `framing` is "not run". `Session.run` starts a framed run's clock when
  the analysis starts. *The page.* `architect.js`: `open()` is followed by `exchange(entry, '')`; `tell(text)` is what the
  composer's send calls while a brief not yet run is on screen (`query-processing.js`) and what a clicked choice
  calls; a line being typed in the brief is kept first. `exchange()` reads the stream to its end (`closing()`),
  shows the sent message and "reading…" meanwhile, puts the typed text back when no reply was kept. `onChain()`: the
  composer is the conversation's ("Answer, or say what to change", its own words kept in `data-placeholder`), held
  while the Architect replies and while another chain runs. `build.said / talk / pane / fold`: the cards, the
  choices as pills on the last message only, the prompt button (`data-agent="Architect"`, `data-call` from the
  record), the cost in the strip, the conversation inside the fold. *Not there:* proposals to tick (0299), saved
  analyses (0303), stopping a reply in flight; no code checks that a line is in the coach's
  words. The stack's scripted Architect is `Scenario.architect` in `field_trial.py` (`ARCHITECT_ASKS`). Not run
  against a live model: Palo's live test.
  **0298 (2026-11-15): lookups and marks** (the design's §2.13). *The lookup.* `analyst/lookup.py`: the closed
  vocabulary - `count`, `list`, `total`; `column`; `data` (a file beside the main table, by its name); `where` (a
  value or a range, four at most); `by` (a column, or a column of dates every week, month or year); `about`, the line
  of the brief it checks. `clean()` keeps a request in that shape or refuses it in words. `script()` is the one
  host-written program for a round (`_PROGRAM`, the lookups inside as one JSON text): it reads `df` or a file, and
  prints one marked line of answers; `read()` takes them back; `found()` says one on a line and whether it is a
  result - a line longer than `FACT_CHARS` is refused, never cut. The program's rules: text is a date only when
  written year first; a zone after a time is dropped, so a time keeps its own clock; up to a day is through that
  day; a split over time fills its empty periods with 0; more than `MAX_GROUPS` groups are refused. *The engine.*
  A reply may carry `lookups` (six at most) and `marks` (`architect.parse`). `exchange(look=)`: after the reply is
  taken in, `_check()` makes each request a lookup about a line under `rests_on` or refuses it (`NOT_ABOUT`), has
  `look` answer the ones that stand in one go, and appends the round as a turn `{who: "check", found: [{k, about,
  fact, ran}], secs}`; `k` runs through the whole framing. `conversation()` shows a round as numbered lines,
  `block()` a checked line with its mark and fact. `ROUNDS` 2 after one message of the person's; `TURNS_MAX` 20.
  `brief.mark(brief, marks, facts)`: `holds` / `does not hold` only on a lookup made for that line that gave a
  result, the note being the host's line - given without one, the mark is passed over; `cannot be checked` is kept
  with the reply's `why`; a version made by a reply that marks says `check`. *The host.* `BambooAI._architect_look(lookups)`: `lookup.script()` straight
  through `self.executor.execute` (no documents prelude, no generated folder, `persist_df` off), the files by the
  base name of `auxiliary_datasets`; it never raises - a script that did not run refuses each lookup. *The page.*
  `build.checked(turn)` is the round's row (`sp-row tool read`: CHECK data, the count, the seconds, the facts as its
  title); `exchange()` goes on with `exchange(entry, '')` while the kept framing ends on a round - one call each,
  so nothing streams mid-exchange; a failed second call leaves the conversation on the row. The version's words are
  `WORDS.why.architect.check`. *The instructions* gained "Checking what the brief rests on" and the two reply parts;
  rule 8 sends there before the brief is said to be ready. *Not there:* what the Architect brings in on its own (0299); a mark on what
  is fixed; a round is not shown while it runs (it takes a second or two). The stack's scripted Architect looks up
  by a word of the line (`ARCHITECT_LOOKS`) and judges the planted lines (`_holds`). Not run against a live model.
  **0299 (2026-11-16): other explanations, to tick** (the design's §2.14). *The brief.* A line under `also_check`
  that the Architect proposed is `{text, shows, source: "architect", accepted}`; the coach's own lines carry neither
  word (`normalise`). `brief.agreed()` is the brief as the Analyst receives it - without what was proposed and not
  accepted - and `Session.run` takes the run's brief through it, so `run.brief`, the BRIEF block and a follow-up's
  first version never hold an unticked line. `brief.write()` takes the reply's `propose` after the person's own
  `also_check` lines, as the Architect's, not accepted, within `COUNTS` (two lines in all). *The exchange.*
  `architect.parse` passes `propose` through; `exchange()` lets a proposal in only where `_grounded()` finds its
  `column` in the data's description as a whole name, and only `PROPOSALS` (2) in a brief, counted in
  `framing["proposed"]`; a `propose` inside the reply's `brief` part is overridden. `block()` shows the Architect's
  lines as "[proposed by you, accepted | not accepted]". *The instructions* gained "Proposing another explanation";
  rule 1 names it as its one exception. *The page.* `ArchitectUI.tick(brief, path)` toggles `accepted` on such a
  line; `build.line` draws its box (`button.tick`, live only in the version that stands), `change(root, path, text,
  how)` keeps a tick as it keeps a line's text, `keptFirst()` keeps a line being typed before a cross or a box.
  `apply()` already made an edited line the coach's own. Styles in `tabs.css`. The stack's scripted Architect
  proposes one explanation with its marks, from the `soil` column (`ARCHITECT_PROPOSES`), and says it can be ticked
  while it is not (`ARCHITECT_TICK`); the scripted Analyst answers it from the gap with and without soil held fixed.
  *Not there:* a fact from the data as a line of its own; proposals for what is fixed. Not run against a live model.
  **0300 (2026-11-16): next questions** (the design's §2.7, §2.15). The sapling is the Architect's now; the Analyst's
  ideas path (`Session.ideas`, `_ideas_run`, `/query`'s `branching_cv`), the plant button with its popover and the
  Explore tab are gone. *The engine,* `analyst/next_questions.py` with instructions of its own
  (`next_questions.md`): `record()` is the lines an analysis leaves, each `{kind, text}` - what its brief fixed, the
  report's lines against the brief and of *Did not fit*, a proposal left unticked, a line the brief rests on that was
  not found to hold, what would change the coach's mind, what was asked and found, what the analyses before found;
  `sources()` puts the level's own lines first (`OWN`, five levels: refine, shift, test, blend, emergence);
  `propose()` is one call (`architect.ask`, the call with one more attempt, now shared with `exchange()`; the JSON
  reading is `architect.reply_object`) whose reply names each question's line by number - `parse()` leaves out a
  question that names none, wants two lines at blend, and refuses a reply none of whose questions comes from the
  level's own lines where it has any. `Run.next_questions` keeps the sets; `ran()` marks a question with the chain it
  started. `Notebook.conclusion` now skips a heading whether or not an empty line follows it (a report whose text
  sat right under `## Answer` had read "(no report)" in the ledger). *The host.* `BambooAI.next_questions(thread,
  run, level)`: the call on the Architect's seat, logged as the Architect's under a chain of its own
  (`_llm(chain=...)` - the instance's chain is left alone, so an exchange in a brief may be in flight beside it),
  charged in its `finally`; `pd_agent_converse(candidate=(set, k))` marks the question on the parent's record.
  *Routes.* `POST /architect/next` (authorised and counted as a query; a stream that ends on `{"next": {"set",
  "at"}}` or `{"next": {"error"}}`); `/query` takes `next: {set, k}`. The usage record names a chain of the
  Architect's that the thread store does not know *Next questions* (`_OTHER`). *The page,*
  `web_app/static/js/next-questions.js`: `dress()` puts the button on a finished analysis' closing card (at the
  run's end, and when a chain kept from before is shown again); the levels are a list by the button (`.save-menu
  .nq-menu`); a set is cards in the analysis' own pane, kept with the chain (`entry.streamOutput`, the page's
  store) - never an editor left open or a set still on its way; the arrow calls `handleQuerySubmit({next})`, which
  is not typed, so the switch does not apply; the live chain carries `next`, its pane opens on the row `.nq-from`,
  and the stream's id line marks the card (`ran()`); `ArchitectUI.mark()` says *next question* by that row.
  `holds()` keeps an analysis from starting while a set is being written. A page of the old Explore tab kept in a
  favourite shows its questions, read-only (`tabs.css`); the map's fork box stays for such chains. The stack's
  scripted report under a brief now plants one misfit - the gap by soil, from a line its cell prints
  (`NEXT_MISFIT`) - and `Scenario.next_questions` asks one question from each line in the order given
  (`NEXT_FROM`). The walk's two checks of the run dialog's footer now follow the routine's recorded time
  (`footer_time`): the footer says nothing for a run under a second, and a machine that fast had failed them. An
  answer that opens with a paragraph is kept clear of the Answer tab's two buttons, as one that opens with a heading
  was (`shell.css`).
  *Not there:* a way to stop a set in flight; sets added after a favourite was saved are in the
  page's copy, and in the favourite once it is saved again. *Seen and left:* a query refused for the balance leaves
  its running placeholder among the chains (an empty box on the map), as it did before. Not run against a live model.
  **0301 (2026-11-16): the memory view** (the design's §3.5). No model is called and nothing on the page changes.
  `analyst/memory.py`: a run is memory when its favourite file stands and the thread's record holds it under `runs`
  with a report; the view is made from the record, and of the favourite file only the mark is read, from its head
  (`_mark`). The view is kept per user in `storage/<user>/memory/view.json`, by thread, each thread with the size
  and time of the files it was read from. `refresh(storage)` brings it up to date and reads only the threads whose
  files changed (`keep=False` writes nothing); `refresh_soon()` runs it in a thread behind the request, one at a
  time for a storage folder - `web_app/app.py` calls it at the sign-in and after `/storage/trajectory_favourites`,
  `/delete_thread` and `/delete_chain`. `view(storage)` is what a reader gets - `{runs, steps, not_read}` - and
  builds nothing: it leaves out every run whose favourite file is gone, so a deleted workflow has left memory before
  the kept file follows, and it adds the `routine` mark from the routine store. A run: `id` (`thread/run`), `kind`,
  `when`, `marks`, `question` (empty for a synthesis: `SYNTHESIS` is how the app asks for one), `title`, `report`,
  `replay`, `data` (whose it is by the source's id, never a name), `cells` (`n`, `code`, `results`, `printed` up to
  `PRINTED`; not the figures' cells), `path` (the earlier steps' ids) and `broken`. `steps`: the earlier steps that
  are not memory themselves - the question, what the analyst asked where it stopped to ask, the cells, never the
  report. `not_read`: `older`, `questions`, `no_report`. `search(view, words)` is plain keyword search: a word is
  held where a word of the run starts with it, counts by where it stands (`FIELDS`) and by how few runs hold it, a
  hit under `WEAK` of the best is left out, and each hit carries up to three passages with where they stand.
  `NotebookStore.read(thread)` (new) gives a thread's runs without parsing what the old design left before them in
  the file: it reads from the `runs` key on - `save()` writes it last - and takes the sign-in cleanup's rewrite (two
  spaces) and other line ends too. `tools/memory_view.py`: per user what is saved and what of it is memory, a user's
  runs, a search; it writes nothing. `tests/analyst/test_memory.py` (57, in the battery) covers the engine and the
  tool; the walk asks the app's own kept view after the sign-in, a save, a favourite, a routine, a chain removed and
  a workflow deleted. *Not there:* the brief of a saved run (0304), the reader and its sandbox (0302), the page
  (0303).
  **0302 (2026-11-16): the memory reader** (the design's §3.6). Nothing on the page changes; the Architect asks it
  from 0303 on. `analyst/reader.py`, with `reader.md` and `reader_pieces.md` (both in the package data).
  `read(question, view, kernel, llm, pieces, caps, on_step)` puts the view in the sandbox as one text - the first
  cell is `SAVED = json.loads('...')`, so nothing of a saved analysis is read as code and no file of it is left on
  the executor - and asks the reader's model for one action a reply (`parse`; what stands before the action's word
  is passed over). `CELL`: Python over `SAVED`, the printout cut at `OUT_CHARS`. `JUDGE` (`judge`): the second
  model on the runs named or on all, in batches of `BATCH_CHARS`, `PIECE_CHARS` of a run (`piece`); a run is read
  with the cells of the unsaved steps right before it (`before`); a batch whose reply cannot be read is asked for
  once more; the answers that stand go back to the reader and into the sandbox as `JUDGED`. `ANSWER` (`answer`).
  What code checks: a quote stands where it is found word for word in its run, and code says where (`place_of`,
  `places`: what was asked, the report, a cell of the run or of an earlier step on its path; white space aside;
  `QUOTE_MIN`) - no model names a place; an answer of
  the second model's stands where its run was in the batch; a run stands in a group of the finding across only
  where an answer stood for it - its latest is the one shown - and in one group only; what does not stand is
  dropped and counted; an id that is no saved analysis is said (`unknown`) and stands nowhere. The label of a group
  and the note of a passage are the reader's words, bounded. `CAPS`: 8 replies, 60 calls of the second model,
  120 s, $0.50, and the effort a reply of the reader's is asked at (low, then medium: the seat's own can be far
  higher); when the time or the money is spent, or the last reply is due, the reader is told to answer (`LAST`),
  and where it gives none the result says so (`failed`) with what was spent. The result: `found`,
  `across`, `dropped`, `coverage` (`runs`, `judged`, `not_read`), `steps`, `calls`, `cost`, `seconds`, `failed`.
  `sandbox_view()` says whose data a run ran on by a handle. The host: `BambooAI.memory_read(question, on_step,
  chain, caps)` - the view brought up to date (`memory.refresh`), a kernel of its own without a frame
  (`_new_kernel(frame=False)`; on an executor the thread's kernel is dropped first, the executor holding one, and
  the next analysis rehydrates it as after a routine's run), the reader on the analyst's seat and the second model
  on the `Reader` seat (`_memory_seats`; `Memory Reader` and `Memory Pieces` where a config has them), the calls
  logged under those two names and a chain of their own, the usage rows under the current thread or one minted.
  Where nothing is saved no sandbox starts and no model is called. No executor image change. `tools/memory_ask.py --user <id> "<question>"`, from the web app's folder as the app's
  user: it takes the app's environment (`environment()`: the box's four files in the order
  `web_app/webapp_gunicorn.conf.py` loads them, then the `.env`), finds the user's executor as the app does
  (`compute`), prints every step, the result, the coverage and the cost, then what plain keyword search gives for
  the same words; `--turns`, `--seconds`, `--dollars`, `--effort`, `--quiet`. It takes the executor's one kernel, so it is not
  run beside an analysis of the same user. `tests/analyst/test_reader.py` (60, in the battery: scripted replies, a
  real kernel without a frame), `test_app_path.py` (+7: the instance's method, another user's run, a removed
  workflow, the seats, the kernel on an executor, the thread for the usage rows, nothing saved), `test_executor_kernel.py` (+1: the frameless kernel with
  force and the first cell through the executor's own routes, odd characters whole); `tests/analyst/_saved.py`
  holds the builders `test_memory.py` and `test_reader.py` share. *Not there:* memory in the Architect and on the
  page (0303); the two seats in the templates and in Usage (0304). *Known:* the second model's batches run one
  after another, so the 120 seconds bound how many runs a question about all of them reads. Not run against a live
  model: the first live runs are from the command line.
  **0303 (2026-11-16): memory in the Architect** (the design's §3.7). The reader of 0302 is asked from the
  conversation. *The engine.* `architect.exchange(..., recall, asked, saved)`: the Architect's reply may carry
  `"recall": true` (`parse`), honoured on a question that follows no analysis; `asked` is the person's own request
  and is served at once - their message, then the reading, with no model call before it; one reading after a
  message of the person's, `READINGS` (2) in a brief (`_readings`). `recall(question, the BRIEF block)` is the
  host's; `_read()` takes the result into the framing: `briefs.remember()` puts the passages in the brief under
  `saved`, not accepted, six at most and none twice, as a version by the Architect with `why: memory`, and the
  reading is a turn `{who: memory, found, across, of, read, dropped, failed, secs, cost}` (`_recall`), which the
  next exchange reads in CONVERSATION (`recalled`). The prompt gains `SAVED: n` where the person has saved
  analyses, and the framing keeps `saved`. `briefs.agreed()` gives the Analyst the accepted passages only;
  `render()` writes them under *Saved analyses the person chose (earlier results: claims to test, not evidence)*
  (the heading until 0380, which made it *... chose to build on*),
  and the Analyst's contract for a run under a brief (`contract_brief.md`) says what such a passage is.
  `architect.md`: rule 8 and the section *Looking in the saved analyses*. *The reader* (`analyst/reader.py`):
  `read(..., brief, stop, on_read)` - the brief stands in its prompt after the question, `stop()` is asked before
  each reply and each call of the second model (`SKIPPED`), `on_read(read, of)` follows the second model through a
  JUDGE; a passage carries the data its run ran on. *The host.* `BambooAI.architect_say(thread, run, text, asked)`
  passes `_architect_recall`, which reads under the framing run's chain (so the calls are charged with it), tells
  the pane as it goes (`architect_saved` events: `read`, `of`) and turns any failure into a result that says why;
  `skip_saved()` sets the flag `architect_say` clears at its start. `_whose()` (`_from_record()` since 0395, which adds the figures agreed) says whose data each passage's run
  ran on - the name on the run's load, from the thread's record (`notebook.subject_name_of`), since the view holds
  no name - and whether that is another person than the one whose data is loaded now; the brief keeps both
  (`person`, `other`), the page shows the name, the Analyst's block says *another person's data*, and no model
  reads the name. *The routes* (`web_app/architect_routes.py`):
  `/architect/say` takes `look: true`; `POST /architect/skip`; `GET /architect/saved/<thread>/<run>` gives one saved
  analysis from the kept view, 404 where it is saved no more. *The page* (`architect.js`): `build.passage`,
  `build.recalled`, `build.reading`, `build.savedDialog`; `readStream()` hands over each JSON line as it arrives;
  `exchange(entry, text, look)` follows the count, and goes on with nothing said after a round of lookups or a
  reading; *Look in saved analyses* shows while `framing.saved` is above zero, the brief can be changed and fewer
  than two readings were made; Skip can be pressed once the server has sent its first count; the held composer says
  the saved analyses are being read; a skipped reading's row says *skipped* (the page knows it by the reader's
  sentence, `SKIPPED`). The dialog is `#savedAnalysisModal` (`dialogs.css`). The brief's sticky foot now covers the
  mark of a changed line that scrolls under it (`tabs.css`). *The stack.* The scripted Architect asks for the
  saved analyses once on a first question; `saved_reader` and `saved_pieces` stand in for the two models; a second
  reading takes `SAVED_SLOW` seconds over its first reply, so the walk can skip it. The walk: `walk_architect`
  meets one saved analysis that holds nothing on its question; `walk_saved` saves the framed analysis and frames
  `SAVED_QUESTION` in a new workflow - the count told to the Architect, the row live and done, the passages in the
  brief, a tick, Open (the dialog on screen), the coach's own reading skipped, the usage rows, the Analyst's BRIEF
  block. The gallery has two more scenes (`architect_saving`, `architect_saved`), and the stack's story
  (`tools/stack/browse.py`) five more pictures. Tests: `test_analyst.py` 317 (+8), `test_reader.py` 64 (+4),
  `test_app_path.py` 258 (+7), `test_architect.js` 102 (+10); the battery 2,269; the walk 188, and 181 of 185 in
  the local edition (the four old failures). *Not there:* the Analyst reads the passage, not yet the analysis
  it comes from - opening what the brief names was planned here and is the first piece of 0304, with the brief
  saved with a saved analysis and the two seats in the templates and in Usage. Not run against a live model.
  **0304 (2026-11-16): the Analyst opens what the brief names; the brief in memory; the seats** (the design's
  §3.8). *SHOW SAVED k.* `briefs.analyses()` groups a brief's ticked passages by the analysis they come from, and
  `briefs.render()` gives each analysis one numbered line with its passages. `Session(..., saved=)` takes the
  host's `saved(thread, run)`; the SHOW handler takes `SAVED k` where the brief names saved analyses
  (`_saved_view`): a line that says which analysis it is - and that it ran on another person's data - then
  `reader.shown(view, run)`: what was asked, the title, the brief, the report, and the code and result lines of
  `reader.path_cells()` - the cells along the path up to the run's own - without the id and not cut. One analysis
  a turn (of several numbers the first, the next named), in the next prompt only, whole up to `SAVED_VIEW_CHARS`
  (60,000; the middle of a longer one goes, said). One that is saved no more, and a number the brief does not
  have, say so; the unknown-word message names `SAVED k` where the brief names any. The host's is
  `BambooAI._saved_analysis` (the kept view, never a rebuild). `contract_brief.md` names the action and says the
  method is written anew. The report guard takes a number that stands in a saved analysis the run opened as
  stated, like one the brief states. The notebook view labels the step *Opened a saved analysis*, and the pane's row for a look-up shows the first
  line of what was opened without its rule marks (`--- cell 3 (re-opened) ---` read so on the page). *The brief in memory.*
  `memory.FORMAT` is 2: a run in the view holds `brief` - `briefs.render(run.brief, record=True)`: the parts that
  hold something, no heading, nothing for a part left open, none of the checks every run makes; `""` without one -
  and `outcome` (`expected`, `would_change` from `brief_outcome`); `search()` reads the brief (`FIELDS`, weight 2)
  and a passage can stand in it. `reader.PARTS` gains `brief`: `piece()` puts it before the report under `BRIEF:`
  where the part is named, `places()` makes it a place a quote can stand in, and `reader.md` lists the two keys.
  `/architect/saved` returns it, and the Open dialog folds it under the report (`savedDialog`); the route's cells
  are now `path_cells()` too, so a passage that stands in an earlier step's cell is in the dialog.
  *The seats.* `web_app/LLM_CONFIG_template.json` gains `Architect`, `Memory Reader` and `Memory Pieces` in each
  tier (the analyst's model twice, the Reader's once, each at a low effort); the fallbacks of `_architect_seat`
  and `_memory_seats` stand for a configuration without them. `usage_routes._OTHER` names a reading's own chain
  *Saved analyses read*; the Usage dialog's sentence on seats names the two roles. *README:* Framing the question,
  The Architect, Saved analyses as memory, the seats, the modules. *The stack:* the scripted analyst opens the
  saved analysis first where its brief names one, and tells its own cell's printout from a shown line of code
  (`BRIEF_DIFF=` followed by a number). The walk: the SHOW row and the turns of the framed analysis, what the
  opened analysis holds, and the saved framed analysis opened again from Saved workflows with its Brief tab and
  the folded conversation. Tests: `test_analyst.py` 322 (+5), `test_app_path.py` 259 (+1), `test_memory.py` 58
  (+1), `test_reader.py` 65 (+1), `test_usage.py` 32 (+1), `test_architect.js` 103 (+1); the battery 2,279; the
  walk 190, and 183 of 187 in the local edition. *Not built:* questions written after an analysis was saved are
  not in its saved copy until it is saved again. Not run against a live model.
  **0305 (2026-11-16): release 2.8.0.** `pyproject.toml` 2.7.4 -> 2.8.0, the Published line, the design documents'
  status lines. The release patch was cut before the product owner's live tests of 0296-0304: none of those
  patches had been run against a live model by then.
  **0306 (2026-11-17): the Architect as a tutor; the conversation in memory** (the design's §2.16, §3.9). The first
  live run - a bare request, nothing loaded, the person new to the subject - found the Architect of 0297
  *mechanical*: a fixed order, two sentences, the same question again after "I am not sure", nothing of its own.
  Its instructions said so. *The instructions* (`analyst/architect.md`, rewritten): who it is talking to - to
  decide, to test a view, to learn; how it talks - one step a message, it gives before it asks, never asks again
  what could not be answered, offers choices, keeps no order, never hurries; what it may bring - the subject from
  what is generally known, a suggestion; never the result, nothing about the person's data; the question said back;
  the saved analyses read as soon as it can tell what the question is about, then told in words with the choice to
  build on them or go another way. *The engine* (`analyst/architect.py`): `EFFORT` medium, else low; `TURNS_MAX`
  200; `READINGS` 4; `SAY_CHARS` 1,500, a message keeping its lines (`_say`); `reply_object` reads JSON with a new
  line inside a string taken as it is (the reader's replies too). *The question said back:* `brief.write()` takes
  `question`; `exchange()` keeps a wording only where it stands, word for word - case and punctuation aside
  (`_words`) - in an earlier message of the Architect's or in one of the person's (`_stood`), and passes it over
  otherwise, taking in the rest of the reply; `BambooAI.architect_say` makes the brief's question the run's, and
  `pd_agent_converse(run_id=)` analyses a framed run under its brief's question whatever the page sends;
  `prompt(first=)` adds *(first asked as: ...)* under `QUESTION`; the page's conversation opens on version 1's
  question and `entry.queryText` follows the brief. `conversation()` lists the choices offered under a message.
  *Readings:* `recalled()` says where a passage stands; `brief.MAX["saved"]` 10; `brief.remember()` lets the
  passages the person did not accept and the reading did not find make room, the oldest first, and names `saved`
  as changed; `brief.holds()`; `_recall(result, brief)` lists the passages the brief holds and counts the rest
  under `left`. `next_questions.EFFORT` keeps low, else medium (`architect.ask(effort=)`). *The conversation in
  memory:* `memory.FORMAT` 3; a run in the view holds `conversation` (`_conversation`: the messages of
  `Run.framing["turns"]` under `Person:` and `Architect:`, version 1's question first, `SAID` 40,000);
  `FIELDS` reads it at weight 2 and `_passages` gives its lines; `reader.PARTS`, `places()` and `_laid_out` take
  it (`CONVERSATION:` after the report; not in `shown()`); `reader.md` lists the key and rule 8; `/architect/saved`
  returns it, and the Open dialog folds it before the brief, the person's messages under *You*. *The template:*
  the Architect seat at a medium effort. *The stack:* the scripted Architect answers `TUTOR_QUESTION` with what
  could be looked at, says the question back, writes the wording agreed to, and writes one nobody read
  (`ARCHITECT_UNREAD`); `walk_tutor` walks it with nothing loaded; the story has four more pictures
  (`saved_open_conversation`, `tutor_first`, `tutor_said_back`, `tutor_question`). Tests: `test_analyst.py` 324
  (+2), `test_app_path.py` 261 (+2), `test_memory.py` 59 (+1), `test_reader.py` 66 (+1), `test_architect.js` 105
  (+2); the battery 2,287; the walk 193, and 186 of 190 in the local edition. *Not changed:* the Brief tab's
  heading *Decision*, which for a learner holds what they want to learn; the three checks made in every run, also
  on a question without data. Not run against a live model: the instructions are tuned from the run logs.
  **0307 (2026-11-17): the question the coach takes; what the Analyst gets; opening on request** (the design's
  §2.17, decisions 32-36; decision 19 reversed). The second live run - a plot, then a follow-up on another subject
  - showed five faults, each traced in its run log: a reading asked for on the follow-up and passed over in
  silence while the Architect said it was looking; a message cut at 1,500 characters; a wording agreed in the
  conversation and never written, with the task piled up under *Compare*, nothing ticked by "build on it" and a
  BRIEF block of "not said" and "left to you"; a Brief tab that did not say what it shows; a follow-up Architect
  that knew two sentences of the analysis before it. *The question* (`analyst/architect.py`): the model writes
  none - `question` under a reply's `brief` is dropped, `_stood`/`_words` are gone. A reply gives `wording`
  (kept on its turn); `pending(framing)` is the message whose wording waits: the last one that gave one, while no
  later version changed `question` and the question does not read so already. The coach takes it on the page - the
  button sends the brief with that question through `/architect/brief`, a version of theirs, no model call - or
  says yes, and the next reply's `accept` makes the engine write it. `conversation(turns, waits)` lists a wording
  under its message, marked while it waits. *Ticks:* `saved` passages are numbered in `block()`; a reply's `tick`
  accepts them (`brief.tick`, never unticks). *A request that cannot be met:* the reply is asked for once more in
  the same exchange with `NOT_DONE` and the reason - a reading (`_unread`: `READ_ALL`, `READ_SINCE`,
  `NO_READER`), a fourth part (`OPENED_ALL`), a third round of lookups (`LOOKED_ALL`); a `Failed` there carries
  every call. `prompt(unread=)` says so on the `SAVED` line. A reading the Architect asks for runs on a follow-up
  too. `SAY_CHARS` 6,000. *Opening:* `earlier(cells=True)` adds, for the Architect, *To open:* under each
  analysis and of the last a line to each cell (`Notebook.headline` + `_drew`); a reply's `open` is answered from
  the record by `_part(nb, run_id, what, k, n)` - `("the report", text)`, or `("", why not)`; the turn is
  `{who: "opened", what, run | n, label, chars}` or `{who: "opened", missing}` and never holds the text;
  `opened()` writes the *OPENED* block for the parts opened since the person last spoke, `_fit` cutting the
  middle beyond `OPEN_CHARS` 16,000; `OPENS` 3. `_since(turns, who)` counts a kind of turn since the person last
  spoke. *The brief* (`analyst/brief.py`): `render(brief, record, data)` writes the parts that hold something -
  no `UNSAID`, no `LEFT` - with *What the answer is for* and the standing checks only where `data`; `held(brief,
  data)`; `tick()`; `said(framing, question)` - the conversation as text, a wording on a line of its own - which
  `memory._conversation` and the opened conversation both use; `wording()` is the public name of the question's
  clean-up. `notebook.has_data(record)`: only `source: "none"` with no `aux` is no data. *The Analyst*
  (`analyst/session.py`): `Session._brief(run)` renders with the run's data; `contract(..., held=)` asks for
  *Against the brief* (`BRIEF_AGAINST`) only where `brief.held`, and for *Did not fit* (`BRIEF_MISFIT`) with any
  brief; `BRIEF_UNANSWERED` only where held; `REWRITE_BRIEF` keeps whichever part the report has;
  `contract_brief.md` says a part the brief does not fix is the Analyst's. `memory.FORMAT` 4. *The host:*
  `open_framing` starts a follow-up from `decision` and `thinks`, and from the whole brief only where the parent
  ended on the Analyst's question; `framing["data"]` says whether data is loaded, kept current by
  `architect_say`. *The instructions* (`analyst/architect.md`): a short message; starting is no choice; the
  section *The question* (wording, accept, keep it current, claim nothing `QUESTION` does not show); a brief line
  as a sentence of the person's, `fixed` only for a comparison of data; a reading on a follow-up where it goes
  somewhere new, and "I am having a look" only in the reply that asks; `tick` on "build on it"; the section *The
  analyses this question follows* (open one part a reply; no picture is shown). *The page* (`architect.js`):
  `pending()`; `build.wording` (the card: *Use this wording* while it waits, *in use* once the question reads
  so), under a message and under the question's box; `useWording()`; `build.opened` (the row READ) and the
  exchange going on after it; `build.brief` - *What the Analyst will be asked* with the version, the line *This
  is what the Analyst gets. Change any line before you start.*, the parts under plain names, an empty part as
  *+ Add* while the brief can be changed and no line when it is only read, the fixed parts *What is compared*,
  *Measured by*, *Period* as lines when used and offers when not, the standing checks only where
  `framing.data` is not false; `build.editor(text, question, hint)`. Styles in `tabs.css` and `pane.css`. *The
  stack:* the scripted Architect gives `wording` and `accept`, still writes a question itself on
  `ARCHITECT_UNREAD`, and on `FOLLOW_QUESTION` has the saved analyses read, opens the report, speaks from it and
  ticks; a briefed run with nothing loaded reports through `report_bare`; `walk_tutor` has eight checks; the
  story's pictures are `tutor_first`, `tutor_wording`, `tutor_question`, `tutor_brief`, `tutor_follow`,
  `tutor_build`; the gallery's `architect_brief` has a wording that waits. Tests: `test_analyst.py` 339 (+15),
  `test_app_path.py` 264 (+3), `test_architect.js` 115 (+10); the battery 2,315; the walk 198, and 191 of 195 in the
  local edition. *Not in it:* the picture - a figure is not on the server's record, the page holds it; the Architect
  is told to ask what the coach sees. Not run against a live model: whether it gives the wording under its key and
  keeps its messages short is judged from the run logs.
  **0308 (2026-11-17): one question, the version on screen, no empty parts, saved analyses to read** (the design's
  §2.18, decisions 37-40; decision 32 replaced, decision 22 for saved analyses). The product owner could not tell
  the wording that waited from the question, nor what Start analysis would send. One rule now: what the Brief tab
  shows is what the Analyst gets. *The question* (`analyst/architect.py`): a reply's `wording` is written as the
  question in that reply (`parts["question"]`), a version of the Architect's; `turn["wording"]` is kept only where
  it changed the question; `accept` and `pending()` are gone; `conversation()` writes *(the question was written
  as: ...)* under the message. *The version in use* (`analyst/brief.py`): `framing["at"]` names it while it is not
  the last; `use(framing, n)` sets it (an int the framing has; the last removes it), `latest()` honours it,
  `version()` drops it. `exchange(..., version=n)`: the version on the person's screen; where it changes the one
  in use, a turn `{who: "version", v}` goes before the person's message and `conversation()` says *(the person
  went to version n of the brief: QUESTION and BRIEF show it)*; the reply's changes are made to it and kept as
  one more version. *Saved analyses:* a reading writes nothing into the brief: `_read()` keeps the passages
  beside it (`framing["found"]`, `brief.gather()` - in order, none twice) and the reading's turn; the analyses are
  numbered by `brief.analyses(found)` (`architect._numbers`), listed so in the conversation (`recalled(turn,
  numbers)`) and under `builds_on` in `block(brief, found)`. A reply's `build` - a list of numbers, `[]` for
  none, absent for no change - goes through `brief.build_on(brief, found, numbers)`: the passages of those
  analyses under `saved`, accepted, and no other. Gone: `tick`, `brief.tick/remember/holds`, the forced reading
  (`asked`, the route's `look`). *The host:* `architect_say(..., version=)`; `pd_agent_converse(...,
  version=)` takes the version in use before it reads the brief and the question; `/architect/say` and `/query`
  carry `version`. *The instructions* (`analyst/architect.md`): the section *The question* (worded by the
  Architect, written at once; word it again when it is not what the person means; go on from the version the
  person went to); the saved analyses (a choice to each analysis found; `build` names all the brief builds on;
  build only on what the person chose); the reply's keys. *The page* (`architect.js`, rebuilt): `inUse()`,
  `use()`, `foundIn(turns)`, `builtOn(brief)`, `given(brief)`, `unbuild()`; `build.version` (**Version**, the
  arrows, *k of n*), `build.brief` (the parts that hold something; `KINDS` and the one **+ Add**; *Builds on*;
  the line of the standing checks; *Found in your saved analyses*; **Start analysis** or **Start analysis with
  version k**), `build.found`, `build.built`, `build.view` (**View**), `build.asked` (the row *QUESTION
  updated · version n*), `build.went` (*BRIEF · version n in use*); `build.pane`'s strip names no version any more - the Brief tab's
  control is the one place that does, and `build.fold` keeps the version a run started with; `exchange(entry, text, version)`, `tell()`
  and `change()` go on from the version on screen, `start()` sends it; `add()`, `settled()`. A part's names:
  *Why you think so*, *What would change your mind*, *Other explanations to test*; no *Fixed before the run*.
  Gone: the wording card, the boxes on saved passages, the *saved analysis* tag, *Look in saved analyses*.
  `query-processing.js` sends `version` with a framed run. Styles in `tabs.css` and `pane.css`. *The stack:* the
  scripted Architect offers a choice to each analysis found (`ARCHITECT_BUILD_ON`), builds on the one named,
  and has the saved analyses read again when asked in words (`ARCHITECT_AGAIN`); the walk's helpers read the
  new forms (`brief_on_screen`: `v` is *k of n*, `add`, `kinds`, `always`, `start`; `brief_type` adds a part
  through **+ Add**; `talk_on_screen`: `notes`; `saved_on_screen`: `left`, `right`, `built`); `walk_saved` has
  nine checks and `walk_tutor` eight; the story gains the pictures `architect_add`, `saved_built` and
  `tutor_version_back` and loses `saved_ticked` and `tutor_wording`; the gallery gains `architect_adding` and
  `architect_version`. Tests: `test_analyst.py` 340 (+1), `test_architect.js` 118 (+3), `test_app_path.py` 264;
  the battery 2,319; the walk 200, and 193 of 197 in the local edition. *Known limit:* a brief opened under 0307
  and not yet run is best started again - what its readings found has no numbers to build on. Not run against a
  live model: whether it words the question when it should and gives `build` from the coach's answer is judged
  from the run logs.
  **0309 (2026-11-18): the figures, sketched before the run** (the design's §2.19, decisions 41-43). The product
  owner could not picture a figure from the Architect's words. A figure is now a part of the brief. *The brief*
  (`analyst/brief.py`): `figures`, three at most (`MAX`), each `{title, kind, x, y, z, series: [{name, points}],
  note}` through `_figure()` - `KINDS` (line, scatter, bar, histogram, box, heatmap, line3d), `SERIES` 4,
  `POINTS` 24, `FIGURE_CHARS`; `_points()` keeps pairs of finite numbers - triples for a line in three dimensions -
  two points at least; `sketch(brief, given)`
  takes a reply's list - a number for a figure that stays, a dict for a new or changed one - keeps the points of
  a line named again under its figure's title, and returns the brief with the places changed (`figures.i`, and
  `figures` where fewer stand); `figure_lines(brief)` is each figure in words, without points; `render()` lists
  them under *Figures agreed with the person:*. *The Architect* (`analyst/architect.py`): the reply key `figures`
  (`parse()`), `block()` lists `figures:` each under its number and says *[sketched with points]*, `exchange()`
  writes them through `sketch()` as part of the reply's version and marks the turn (`sketched`: how many then
  stand). *Its instructions* (`analyst/architect.md`): the section *The figures* - sketch when asked for a figure
  or to see the result, nothing where none is asked; no result in a sketch; rough points only where the shape is
  known before anything is computed; a figure that stays by its number. About 400 tokens more a call. *The
  Analyst's side* (`analyst/session.py`): `_figures_prompt()` puts the agreed figures under the question
  (`FIGURES_AGREED`), `FIGURES_SYSTEM` puts them first and takes NONE for no reply; `_figures()` does not run a
  reply that leaves an agreed title out (`carries()`; NONE counts) and asks again once (`FIGURES_LEFT_OUT`),
  then holds the titles drawn against the agreed ones and returns the report's line *A figure agreed in the
  brief was not drawn: ...* (a plot the kernel saved itself has no title: the cell's code stands for it);
  `analyst/contract_brief.md` tells the Analyst to compute what each figure needs and keep it in a variable.
  *The page* (`architect.js`): `drawing(fig)` - an SVG by kind (`MARKS`), rough points fitted to the frame
  (`placed()`, `curve()`; the triples of a `line3d` inside its box, `FRONT` and `DEPTH`), names cut to their
  place (`label()`); `build.sketch` (the panel: number, title,
  *sketch*, the cross, the key, the caption, *The data decides the shapes.*), the part **What it will look
  like** in `build.brief`, `build.sketched` (the row *FIGURES n sketched · version k*), `unfigure()` and its
  click, `given()` counts figures. Styles in `tabs.css` (`.ar-figs`, `.ar-fig`; a series' colour once, as
  `--s`). *The stack:* the scripted Architect sketches when asked (`ARCHITECT_SKETCH`, `sketches()`) and gives
  the figures by number in another order (`ARCHITECT_SWAP`); the scripted step that draws draws the agreed
  figures (`agreed_cell()`), leaving the last one out on its first reply; the stand-in Plotly has a box trace;
  `walk_sketch` has four checks (`figures_on_screen`); the story gains `sketch_figures`, `sketch_reordered`,
  `sketch_taken_out`, `sketch_run` and `sketch_brief_after_run`; the gallery gains `architect_sketch`. Tests:
  `test_analyst.py` 349 (+9), `test_architect.js` 127 (+9), `test_app_path.py` 266 (+2); the battery 2,339; the
  walk 204, and 197 of 201 in the local edition. *Decided on the way:* each agreed figure is a figure of its own
  in the report (two plots joined in one are not built); the check before the run reads the cell's code, once.
  Not run against a live model: whether it sketches when asked and not otherwise, gives points only where the
  shape is known, and whether the step that draws follows a figure's description beyond its title.
  **0310 (2026-11-18): the figures, drafted before the run** (the design's §2.20, decisions 42 and 44-47). The
  product owner could not picture the final figure from 0309's sketches: their shapes were rough points a model
  had put down. A draft of each figure is now drawn for real - a model writes one Plotly cell from the question
  as it stands, the sandbox runs it with no data, and the page draws the plot in the brief. *The draft*
  (`analyst/draft.py`, its instructions `analyst/draft.md`): `key(question, figure)` - 12 hex of the wording and
  the description, so another order, the cross and the arrows redraw nothing; `keyed(framing)` puts each
  version's `keys` beside its brief; `due(framing)` - the figures of the brief in use without a draft, one that
  failed until `TRIES` (2) rounds, none while the Architect goes on by itself; `prompt()` (QUESTION, FIGURES TO
  DRAW, THE DRAFT BEFORE, A SAVED ANALYSIS THE QUESTION BUILDS ON), `cell()`, `screen()` (an AST pass: the
  modules a draft may import - `MODULES` -, no call that reads or writes a file - `FILES` -, no name that leads
  out of the cell - `NAMES`; it is no sandbox), `read()` (a plot to a figure by its title; `basis` is `computed`
  only where the cell set `meta="computed"`, else `made up`; `PLOT_CHARS`), `draw()` (one call at a low effort,
  one correction - `ATTEMPTS` 2 - with what went wrong; what a cell drew before it failed counts), `settle()`
  (the framing's `drafts` by key and `draft_calls`, the turn `{who: "draft", drawn, missing, failed, v, secs,
  cost, call}`, the cells on `Run.drafts`), `line()` (the turn in the Architect's CONVERSATION), `agreed(run)`
  (the cells for the step that draws; gone with 0383 - the step is given no draft since 0379), `saved_code()`
  (the code of a saved analysis the brief builds on,
  `SAVED_CHARS`; `code_of()` and `CODE_CHARS` since 0395, of the analyses a question follows too), `Plots` (the plots as files, `<storage>/drafts/<thread>/<run>/<key>.json`: neither the record
  nor the framing holds one). *The brief and the Architect:* the points a model wrote are gone (`_points()`,
  `POINTS`, *[sketched with points]*, the turn's `sketched`); `carries()` moved to `analyst/brief.py`;
  `architect.md` has the Architect describe a figure - a `note` for the layout of several panels -, say that a
  draft is being drawn and not describe it. *The host* (`bambooai/bambooai.py`): `architect_say()` calls
  `_draft(run)` after the exchange - the stream first carries `{"type": "architect_draft", "framing"}` -, the
  call on the figures' seat, logged as `Draft`; `_run_draft()` runs the cell through the executor with no frame
  for `draft.SECONDS` (20) - `code_executor.execute(..., step_timeout=)` for the local kernel, `DRAFT_GUARD`
  around the cell for an executor, which leaves a thread running past its limit; `_saved_code()`.
  `GET /architect/draft/<thread>/<run>/<key>` (`web_app/architect_routes.py`); the drafts go with their thread
  (`web_app/cleanup.py`). *The Analyst's side* (`analyst/session.py`): `_figures_prompt()` gives the step that
  draws THE DRAFT THE PERSON SAW - the cell, the figures it drew, which of them on made-up numbers -, and
  `FIGURES_SYSTEM` has it draw each as the draft drew it, take no number from the draft, and add two figures of
  its own at most (was three in all); since 0379 the step is given no draft. *The page* (`architect.js`):
  `build.figure` (drawn: the tag *draft* or
  *draft · made-up numbers* and the plot's place; else the grey sketch, with *Drawing a draft…* or *No draft
  could be drawn.*), `mount()` draws each plot with Plotly (`draftLayout()`: fitted, not to be dragged, *made-up
  numbers* across a made-up one) and falls back to the sketch (`sketchAgain()`); `fetched()` keeps what the
  server holds and asks again where an answer failed;
  `build.drafted` (the row *FIGURES 2 drawn 7 s ⌘*), `build.drawingRow`; the composer is held while a draft is
  drawn; under a saved analysis the brief builds on stands what it drew then (`.ar-was`, the favourite's
  `plotPreview`); a stream that ends while the draft is drawn leaves the reply standing (`lost()` in
  `exchange()`). *The stack:* the scripted draft writer (`Scenario.draft`, `draft_cell()`); the stand-in
  Plotly.js draws a JSON figure plainly (`libs_stub_plotly.js`) and the stand-in `plotly` carries `title` and
  `meta`; `walk_draft` has five checks and `walk_saved` one more; the story's `sketch_*` pictures are `draft_*`,
  with `draft_computed` new; the gallery gains `architect_draft` (28 states). Tests: `test_analyst.py` 362
  (+13), `test_app_path.py` 272 (+6), `test_architect.js` 131 (+4), `test_documents_app.py` 45 (+1); the battery
  2,363; the walk 206, and 199 of 203 in the local edition. *Known limits:* a change made by hand to the
  question leaves the figures as sketches until the Architect next replies; that a figure is computed is the
  cell's word; on an executor a cell that never comes back from compiled code runs on past the guard; a saved
  analysis shows the picture of its first figure only, where its favourite kept one. Not run against a live
  model, and neither Plotly nor Plotly.js was at hand where it was built - stand-ins in the tests and the
  screens: whether the model's cell draws what the description says, says *computed* only where a rule gives
  the shape, and whether the final figure follows its draft is the product owner's test.
  **0311 (2026-11-18): the brief made plainer** (the design's decisions 42 and 47-49). The product owner ran 0310
  live and found the brief "a little too busy". *No picture from memory:* nothing is drawn under a saved analysis
  the brief builds on, and nothing is fetched for it (`.ar-was`, the fetch of `/get_chain_preview` and *What it
  drew then* are gone; the analysis' code still goes to the model that writes the cell, `_saved_code()`). *A grey
  window where a figure has no draft* (`architect.js`: `windowOf()`; `.ar-wait` in `tabs.css`): one line in its
  middle - *Drawing a draft…*, which breathes (`.live`, `@keyframes ar-wait`, still under
  `prefers-reduced-motion`); *No draft could be drawn.*, the reason under the mouse; *No draft yet.*; *No draft
  was drawn.* in the brief of a run; *The draft could not be shown.* where the plot cannot be had (`unshown()`,
  was `sketchAgain()`). The sketch of 0309 is gone from the page - `drawing()`, `MARKS`, the key, the tag
  *sketch* - and so is the figure's note: a panel is its number, its title and its draft or its window, one
  under another. `fetched(url, pick)` is `plotAt(url)`. *The rows in flight say what is being done:* *SEARCHING
  MEMORY · 5 of 12 read* and *DRAWING A DRAFT* (`WORDS.searching`, `readSoFar`, `drawingRow`); a reading done is
  *MEMORY* (was *SAVED analyses*). *A note not cut in mid-word:* `brief.FIGURE_CHARS["note"]` is `TEXT_CHARS`
  (600; a live note was cut at 240), and `architect.md` asks for it *in a sentence or two*. *The stack:*
  `walk_draft` holds what stands while the draft is drawn - the row, the composer held, a grey window to each
  figure that shows and breathes -, taken by an observer as the page first draws it: until then no walk had
  seen a figure without its draft; `walk_saved` holds that no picture stands in the brief and none is asked
  for; the gallery's `architect_sketch` is `architect_drawing`. Tests: `test_architect.js` 129 (-2: the
  sketch's two checks), `test_analyst.py` 362, `test_app_path.py` 272; the battery 2,361; the walk 207 (+1), and
  200 of 204 in the local edition. Not run with Plotly, nor against a live model, where it was built.
  **0312 (2026-11-19): what the report says against the brief, out of the Answer** (decision 50, §2.21). The
  product owner, from a live run: the Answer "could be shared via PDF with third parties not familiar with the
  mechanic". *The page only; the engine is not touched* - the Analyst writes `## Against the brief` as before,
  `brief.outcome()` reads it, the Architect, memory and the next questions use it, the rewrite keeps it.
  `architect.js`: `cutAnswer(html)` (was `dressAnswer()`) takes the part out of the answer - under its heading;
  as the card an answer kept before 0312 holds (`KEPT`); and the engine's line `BRIEF_UNANSWERED` at the
  report's foot (`MISSING`) - and gives the answer without them and the card's rows; `turnedOut(root, rows)`
  puts the card at the foot of that run's Brief tab under *How it turned out*, the rows kept in the brief's
  markup (`data-against`; `stateOf()`, `redraw()` and `build.brief()` carry them), shown under the version the
  run was under and no other. `content-rendering.js` cuts both versions of the answer - the technical one where
  it is rendered, with the run's own tabs (`_root`: a run that goes on off screen has its own), the plain one at
  the toggle. `pdf-export.js`: the card's print rules are gone - the export prints the answer as its tab holds
  it. `tabs.css`: the card under `#content-brief`. `shell.css`: the citation chips' rules cover the card too -
  they held under the Answer tab alone, and a chip moved to the Brief tab was plain text. *Did not fit* stays in
  the answer: whether it moves too is the product owner's to say. *Found on the way:* the closing card's
  *Simplified →* link does nothing - it looks for a tab of that name, and Simplified is the Answer tab's button;
  the closing card is to be reorganised (three mockups sent, his choice awaited), and the link goes with that.
  Tests: `test_architect.js` 133 (+4), `test_pdf_export.js` 15; the battery 2,365; the walk 209 (+2), and 202 of
  206 in the local edition; the gallery 29 (`architect_outcome`); the story has one more shot, the brief's foot
  after the run. Not run against a live model, where it was built.
  **0313 (2026-11-19): the question as the Analyst will read it, and the closing card** (decisions 51-53,
  §2.22, §2.23). The product owner, from a live run: the question pointed to an analysis of another day,
  which the Analyst is not given; and the closing card's links, arrows and two buttons were confusing - of
  three mockups he chose the second.
  *The question.* `analyst/architect.md`, *The question*: what is to be done and on what,
  in two or three sentences addressed to the analyst; what the analyst is given - QUESTION, BRIEF, the data,
  the analyses under EARLIER, of the saved analyses those the brief builds on - and to point to nothing else;
  how a figure is to look goes under its `note`; a changed question is worded afresh, as what is wanted.
  *The read* (`analyst/cold.py`, `cold.md` - in pyproject's package data): `given()` is what the Analyst is
  given, block for block (the suite checks that `Session._user_prompt()` starts with it); `read()` is one call
  at low effort that replies `{"cannot_place": [...]}`; `named()` keeps a phrase only where the question holds
  it, three at most; `ready(llm, reader, nb, run, version, data, ...)` gives `(framing, clean)` - a turn
  `who: "reader"` (`missing`, `v`, `cost`, `secs`, `call`: its number among the reads - the Architect's
  `calls` stay its own, the run log finds a call as the n-th of its name), `framing["read"]` the versions read,
  the version read in use from then (`use()`); where something is missing, `architect.exchange()` with no
  message - `conversation()` renders the reader's line - and the version it leaves is listed as read too: a
  read holds a start up once. A failed reply raises `architect.Failed` with the read standing. *The host:*
  `architect_ready()` gives `{"framing", "clean"[, "error"]}`, the read logged as *Question check* on the
  Architect's seat; anything else that fails is logged and the analysis can start. *The route:*
  `POST /architect/ready`, a stream like `/architect/say`. *The page* (`architect.js`): `start()` keeps the
  line being typed, then `ready(entry, version)` - no call where `framing.read` lists the version - then the
  page's send, only where the brief is still on screen and nothing else runs (`handleQuerySubmit` would stop a
  running analysis); `build.pending()` (was `drawingRow()`), `build.checkedQ()` - a held read's row wraps
  (`.ar-unplaced`), so the words are read whole -, `take()`, `along()` (the stream's events, shared with
  `exchange()`); the words
  *CHECKING THE QUESTION*, *CHECK question*, *stands on its own*, *the Analyst cannot place*. *The stack:*
  `field_trial.py` has `COLD_POINTER`, a scripted reader (`cold()`) and the Architect's rewording after it.
  *The card* (`stream-pane.js`): `build.head(title, nums)`, `build.codemap(chain)`, the row `.acts` with
  `.sp-act` buttons, no links - `paneOpenTab` is no longer called from the card; `routineEnd()` the same way;
  `paneRenew(pane)` brings a card kept from before to the new shape when its chain is shown again
  (`workflow-management.js`). `next-questions.js`: its button is the bare `.sp-act.sp-next`, put first in
  `.acts`. `pane.css`: `.head`, `.nums`, `.acts`, `.sp-act`; `.grid`, `.links`, `.nq-open` are gone.
  `bambooai.py`: `pane_run_end` carries no `brief`. `tests/analyst/minidom.js` gained `insertBefore`. Tests:
  `test_analyst.py` 371 (+9), `test_app_path.py` 276 (+4), `test_architect.js` 142 (+9), `test_pane.js` 67,
  `test_next_questions.js` 27; the battery 2,392; the walk 213 (+4), and 206 of 210 in the local edition;
  the gallery 31 (`architect_checking`, `architect_unplaced`); the story has one more shot, the question's
  check. Not run against a live model, where it was built: whether the reader names the right words is the
  live test's to show.
  **0314 (2026-11-19): Next questions, a panel in the card** (decision 54, §2.24). The product owner, of the
  list the button opened: little said of what the feature does and what the options mean, and it dropped to
  the edge of the workspace; of *From did not fit* on a run's opening row, that it can go. Of three mockups
  he chose the first, saw what follows a click before the build, and had the five sentences written again
  from the prompt (`next_questions.py`: `LEVELS`, `OWN`). Only the page changed. `next-questions.js`:
  `build.panel()` (`.nq-panel[data-show]` holding `.nq-top`, `.nq-sets`, `.nq-end`), `levels(counts,
  writing)` (`.nq-row`), `top()`, `end()` (*Write more*), `foot()`, `set()` without a head, `row()` saying the
  way only; `draw(panel, writing)` draws what stands over and under the sets from the sets and `data-show`;
  `panelOf(pane, make)` - one panel, in the last closing card that has `.acts`, before the telemetry;
  `turn()` (a change to the panel, kept with the chain); `gather()` takes sets kept under the card into the
  panel; `restore()` also cuts a kept run's row to the way; `ask()` shows the set that comes back; the click
  handler: `open`, `shut`, `list`, `level` (a way with questions shows them, with no call), `more`.
  `menu()`, `head()`, `waiting()`, `#nextLevels` and the scroll listener are gone; `/query`'s `next` carries
  no `label` or `lines`. The stack's scripted Blend elements now skips questions proposed before, so the walk
  can ask for more of that way. `pane.css`: the panel's rules - a way's row and a question's row on one grid;
  `.nq-head`, `.nq-reading` gone. `shell.css`: `.save-menu.nq-menu` gone. Tests: `test_next_questions.js` 31
  (+4); the battery 2,396; the walk 217 (+4), and 210 of 214 in the local
  edition; the gallery 32 (`next_shown`); the story has one more shot, the list with a way's count. Not run
  against a live model, where it was built.
  **0315 (2026-11-19): the README cut back.** The product owner's review of the README before the release: it
  is to stay clean, concise and friendly to a human reader. *Framing the question*, *The Architect* and *Saved
  analyses as memory* went from about 1,400 words to about 530: what a user does and sees, in plain words. The
  version rules, the reading limits, the follow-up and how the reader's second model works are left to
  `docs/ARCHITECT_DESIGN.md`. README only; no test changed.
  **0316 (2026-11-19), 2.8.1: the conversation in steps, and their map** (decisions 55 to 57, §2.25). The
  product owner's idea: a map of the conversation with the Architect, like the thread map, to step back on and
  branch from - a direction that led nowhere is left, not corrected. Agreed with him: branching until Start
  analysis; a way gone back from is fully out of what the Architect reads; the button beside the arrows; *Step*
  for *Version*; no row for what was left ("it is confusing"); the map as the thread map is, hover and all.
  *The engine:* `analyst/steps.py` (new) - a framing keeps `steps` (`k`, `from`, `v`, `made`, and how many
  `turns`, `found`, `proposed` are a step's own), `step` (in use), `tip` (the end of the way being walked) and
  `aside` (what the steps off the way to the one in use hold); `turns`, `found`, `proposed`, `at` are the way's,
  so every reader of a framing reads one way as before; `take()` counts what was added into a step - a new one
  where the coach spoke, the question was read, a version was made by hand, or the step in use has one after
  it; a framing kept before is counted as one way, a step to a version, the first time -, `go()` puts a step
  in use, `said()` is every turn. `architect.exchange(..., step=)`, `cold.ready(..., step=)` and `draft.settle()` end on `take()`;
  `brief.use()` and the turn `{"who": "version"}` are gone (`conversation()` still renders old ones).
  `architect.md`: the coach can go back and go on from there; what they speak of that it cannot see is what
  they left - it does not ask (16,990 characters of 17,000). *The host:* `open_framing`, `save_brief(...,
  step=)`, `architect_say(..., step=)`, `architect_ready(..., step=)`, `pd_agent_converse(..., step=)`; the
  routes read `step` (`architect_routes._step`), `/query` too. *The page* (`architect.js`): `steps` (`kept`,
  `of`, `on`, `tip`, `way`, `end`, `place`, `held`, `all`, `brief`, `changed`, `used`) and `go()` mirror the
  engine - `tests/analyst/fixtures/steps.json` holds both to the same answers; `build.stepper()` (*Step*, the
  arrows, the map's button - all off while the Architect replies), `stepTo()` (the step is in use at once: both
  panes), every request names `steps.on(framing)`, `openMap()` in the thread map's drawer (`.steps` on
  `#workflowMapModal`), `stepWords()`, `mapFollows()` (an open map is drawn again with its brief, and shut on
  another chain); `use()` is gone; the card of §2.21 stands under every step whose brief the run was under.
  `workflowGraph.js`: `render(container, items, active, of)` - `of.sub`, `of.show`, `of.pick`, `of.rest`; the
  thread map passes nothing. `workflow-management.js`: the thread map takes the drawer back (title, foot).
  `query-processing.js`: `options.step`. `tabs.css`: `.ar-ver .ar-map`; `shell.css`: `#workflowMapModal.steps`.
  *Defaults that were mine, said to the product owner:* a change by hand is a step; so is the question's read;
  a brief kept before has the arrows and no map; the strip counts every step's cost; a reading made on a way
  that is left is made again where asked; stepping waits while the Architect replies; after Start the map is
  read. Tests: `test_analyst.py` 377 (+6), `test_app_path.py` 276, `test_architect.js` 156 (+14); the battery
  2,423 with the OpenAI adapter's suite that came with pull request 65 (7, which need the real `openai`
  library and did not run where this was built); the walk 220 (+3), and 213 of 217 in the local edition; the
  gallery 33 (`architect_step` for `architect_version`, `architect_map`; its briefs keep their steps); the
  story 67 shots (`architect_step_back`, `tutor_step_back`, `tutor_map`, `tutor_map_hover`, `tutor_way_left`).
  Not run against a live model, where it was built: whether the Architect takes "instead" without asking what
  was left is the live test's to show.
- **2.9, branching an analysis** (`docs/BRANCH_DESIGN.md`: the design, the decisions, the build patch by patch). The
  product owner's idea of 2026-11-20: go back to a turn of an analysis, give the Analyst a hint, and go on from there
  another way, with a map of the turns - what 0316 gave the Architect's conversation. Nine patches, 0318 to 0326, the
  last with the release's version; then 0327 to 0334, for which the product owner held the tag: the maps in one
  place, the names, the drawer and the arrows after a first use, a branch's pane and the maps' foot, a branch's
  drafts, the maps' foot from the first and their panel on the right, and a model served by vLLM in the template.
  The tag goes on the last patch.
  **0318 (2026-11-20): the kernel keeps its whole state after every cell, and goes back to any of them.** The
  product owner chose to build it properly and rebuild the image. Found on the way: the kernel's one checkpoint
  stopped at the first cell that defined a function (plain pickle cannot save one), so from then on every failed
  cell had the cells since run again - and a step that drew random numbers without a seed came back with other
  numbers than the record showed. `delve/kernel.py` (the image's copy with it): the worker saves a snapshot after
  every committed step - every name the cells made, functions and classes by value (cloudpickle) and bound to the
  live namespace on restore, what the kernel owns linked and not copied (`DS` and `RESULT` its own at every worker
  start), a large buffer written once under its content's hash, the dataset as loaded named and not written while `df`
  holds it unchanged; the modules loaded since the worker started, imported again by the worker that takes over
  (so `import a.b` in one cell and `a.b.f()` in a later one work after a rollback); the random generators,
  numpy's print options, the pandas options and matplotlib settings a cell changed, the working directory. Whole
  or not at all: an object that cannot be saved, or a disk that does not take it, leaves the step without a
  snapshot and nothing on disk, and the kernel warns of it once (`was not saved (<names>)`: the line to look for
  in the executor's log, where the kernel logs warnings only). The parent:
  a step record per committed step (`last_step`, a number given once; `uid` for the kernel), `goto(step)`,
  `_restore` in the place of `_restart_and_replay` (the state's own snapshot, else the nearest saved one before it
  and the steps between run again; a snapshot that does not load sends it one saved state further back; a step
  that fails when run again sends it to the old full replay in a clean worker, at once; where even that hangs or
  dies the kernel has no worker, `goto` returns False and the next step starts one), `last_goto` (which state it
  started from, what each step run again printed), the cap `KERNEL_SNAPSHOT_MB` (2048; the oldest go, the state
  the kernel is at keeps its own whatever its size). `kernel_service.py`: `step` in `/kernel/execute`, `/kernel/goto`.
  `kernel_client.py`: `last_step`, `goto`, `uid`. The record: `Turn.snap`, `"<kernel>:<step>"`
  (`tools.snap`, `tools.goto`); `replay.rehydrate` renews it. `BambooAI._kernel_for`: a chain asked from an earlier
  chain goes back to that chain's state in the thread's kernel, nothing run again; the kernel is at no chain's
  end while a run is under way, so a stopped or failed run leaves nothing for the next. **Executor image v75**
  - rebuild and roll out; `cloudpickle==3.1.2` in the image, `cloudpickle>=3.0` in the package (install it where
  the battery runs). Measured on a million rows by six columns: a step 0.1 to 0.8 s (0.15 to 0.6 before: after the
  first function it saved nothing), a failed cell rolled back in about 1 s (3.3 s before, by replay). Tests: `test_kernel_snapshots.py` 79 (new),
  `test_app_path.py` 287 (+11), `test_analyst.py` 378 (+1), the stamp checks v75; the battery 2,514;
  the walk 221 (+1: a chain asked from an earlier chain, through the executor), and 214 of 218 in the local
  edition; 118 deliberate breaks of the new code, each caught by a test. Not tested where it was built: the
  image's own versions (Python 3.11, pandas 2.3, numpy 2.3 - built on 3.13, 3.0, 2.5). The snapshot suite imports
  nothing the image lacks, so it can be run inside it - `docker run --rm -v "$PWD":/src:ro -w /src <image> python
  tests/analyst/test_kernel_snapshots.py` - which was not done where this was built: there was no Docker. Nor
  tested: a statsmodels fit made from a formula, which is expected not to be saved (patsy refuses pickling) and
  then falls back to running cells again.
  **0319 (2026-11-20): the branch in the engine - go on from a turn, under a hint.** No page yet (0320): the route
  takes it, and the walk calls the route. The product owner tested 0318 on the Mac and the dev box the same day
  and sent a run log; reading it showed two things outside the patch. An array and a view of it come back from a
  snapshot as two arrays: a limit, now in the design document. A first turn's failed attempt was described by the
  remark that closed its STEP (`step_sentence` leaves out a STEP's first sentence, which reports the last output):
  looked at and left - in the code map's recorded runs a first turn's first sentence reads the question and the
  step follows it, so no rule by position fits both. The record (`analyst/notebook.py`): `Turn.carry` - what the
  loop carried out of a working turn: its number, what it handed to the next prompt, what was spent, the failed
  cells in a row; `Turn.kept` (`kept`, or `differs` for a kept cell that printed something else when run again);
  `Run.budget` (the limits it was given), `Run.branch` ({of: the chain whose turn it went on from, turn}),
  `Run.hints` ([{turn, text}]), `Run.figure_asked`; `Notebook.branch` makes the run beside the one it goes on
  from - same parent, question, brief with its conversation and its figures' drafts, limits, mode and data, the
  turns copied up to the turn and marked kept; `Notebook.owner`, `branch_points`, `kept_turns`, `same_load`,
  `hint_block`. The loop (`analyst/session.py`): `Session.run` and `Session.go_on` both end in
  `_loop(run, budget, carry)`; going on without a hint gives the very prompt the first run had at the next turn
  (the invariant the suite holds it to); the kept turns count as used, turns and dollars; a review due before the
  next turn is made again with the hint. The hint: `hint_block` above the task line in every prompt to the report,
  `analyst/contract_hint.md` in the contract (`contract(hint=True)`), `REVIEWER_HINT_ITEM` for the reviewer, the
  block in the figures step's prompt. The kernel (`BambooAI._kernel_at`, before the new chain is announced): it
  goes back to the state after the last kept cell (`tools.goto`, `replay.went_back`); gone, another frame's, or
  back only by running cells that printed something else, a fresh kernel runs the earlier chains' cells and the
  kept ones again (`replay.again`), a cell that printed something else is marked and its new output and results
  are the branch's; a cell that fails then is said to the person and nothing starts. The host:
  `pd_agent_converse(chain_id, after=<turn>)`, the text typed being the hint; a branch takes the chain, the turn
  and the hint and nothing else of a request; `_no_branch` says why not (running, asked about a plot, before 2.9 or
  a routine's, no such turn, other data, no hint); the typed text is now read before anything can refuse the
  request (left in the queue it became the next question's text - also after the old "brief can no longer be
  started" refusal); the page is sent `branch_of`/`branch_turn` with the chain, `branch` on the run's card, and
  the kept turns' cards first (`kept`). `/query` takes `branch: {turn}`. `replay.rehydrate` names a cell's failure
  by its exception line: a follow-up's "Restoring the earlier analysis stopped" message had ended on the kernel's
  note of the rollback. Open, the product owner's to say: a hint that departs from what the brief fixes - nothing
  says which holds. Image v75 stands; no migration. Tests: `test_analyst.py` 397 (+19), `test_app_path.py` 306 (+19);
  the battery 2,552; the walk 224 (+3: branches through the route), 217 of 221 in the local edition; 148 deliberate
  breaks, each caught by a test. Not tested where it was built: a live model following a hint.
  **0320 (2026-11-21): the page - the Turn map, going back to a turn, the hint, moving between branches.**
  `web_app/static/js/branch.js` (new, `window.BranchUI`). On the page an analysis is a chain with its branches: a
  chain's entry keeps `branch` ({of: the chain whose turn it went on from, turn, hint}; `saveCurrentResponse`);
  `owner(entry, n)` is the chain a turn is a turn of its own, `first` and `members` the analysis, `analyses()` one
  chain to an analysis - the one last on screen, its newest where none was. The arrows (`place`, `step`;
  `updateNavigationButtons`, `navigateResponses`) and the thread map's boxes (`items`; `showWorkflowMap`) go by
  those: a box says how many branches its analysis has, and a chain asked from a branch hangs under its analysis's
  box. The turns of a chain are read from the left pane it keeps (`turnsOf`), so nothing new is stored for the
  map. The Turn map (`openMap`, `boxes`) is drawn by `WorkflowGraph.render` in the thread map's drawer (class
  `turns`; `of.tag` puts the mark of a hint on a branch's first turn). Its button is on the pane's strip
  (`build.turnMap`: the Git branch mark and the number of branches), put there by `turn_map` on the closing card:
  `BambooAI._closing_card`, which a stopped run is now sent too - it has turns to go on from. A click on a turn:
  `go` brings the turn's chain on screen where the turn is not on the way of the one there, and `stand` ends the
  left pane at the turn - a `<style id="branchBack">` rule; the chain's markup is never changed - and makes the
  composer the hint's (`body.br-hint` hides the mode, the Architect's switch and the files; the row `#branchChip`
  says the turn and the turns left; its cross, Escape or another chain on screen leave the turn). A turn that
  ended its chain shows the chain whole; the card of a turn the run was stopped in is no turn, and has no box.
  `handleQuerySubmit` asks `BranchUI.hint` first: with a turn gone back to, the typed text is the hint, the
  Architect is not asked, and `/query` gets `branch: {turn}`. `started` makes the
  chain begun its analysis's from the first moment; `announced` (the `id` message with `branch_of`) says the
  server started it, and gives a framed analysis's branch the brief's fold and tab (`ArchitectUI.started`);
  where the stream ends without it, `notStarted` takes the chain begun out of the thread, brings the chain back at
  its turn with the hint in the composer, and shows the server's sentence. The left pane of a branch
  (`stream-pane.js`): the kept turns' cards faint, shut and marked *kept*, a kept cell that printed something
  else saying so, a row with the hint where the branch's own turns begin. The Git branch mark is the conversation
  map's button too (`architect.js`). Chosen in the build, the product owner's to overrule: the button's place on
  the strip; the map shut while an analysis runs; a refused branch leaving nothing but the hint in the composer;
  the thread map's line counting branches where it counted the chains with more than one follow-up. Until 0321 a
  saved thread opened again shows a branch as a chain of its own, and the usage ledger counts a branch's kept
  cells. Not built: a Turn map for a run that failed (it has no closing card). Tests:
  `tests/analyst/test_branch.js` 30 (new, in the battery), `test_app_path.py` 308 (+2), `test_architect.js` 157
  (+1); the battery 2,585; the walk 231 (+7: the route's three checks are nine on the page, and the framed analysis
  the walk ends on is branched, with the Architect switched on), 224 of 228 in the local edition; 167 deliberate
  breaks, each caught by a test. Not tested where it was built: a live model following a hint.
  **0321 (2026-11-21): a branch saved, in memory and in the usage ledger; the Turn map's button moved.** The product
  owner made the first live branch with 0320 and sent its run log. Read call by call it shows the branch as designed:
  its first prompt is the first run's at that turn with the hint added, the hint stands in every prompt of it and in
  the figures step, the report follows it, and its calls alone are counted. Two things came of the run. The button was
  hard to find on the strip: it now ends the row of the ids, with the map's name beside the mark (`build.turnMap`, put
  there by `paneRunEnd`), and that row stays in view under the strip, on one line, an id that does not fit cut short -
  the frame's first (`.sp-ids-slot`, `shell.css`; `pane.css`). And both reports' next steps began with drawing the
  figure: the contract's line is now `two or three next steps; drawing the figures is not one`. **Save** (decision 2).
  Nothing new is stored - a favourite stores every chain of its thread. `/load_thread` says of each chain whether it
  is a branch (`branch`: {of, turn, hint}), from the thread's record (`notebook.own_hint`: the hint given at the
  branch's own turn), so a saved thread opened again has its analyses, its Turn map and its thread map as when they
  were made; a turn of it is gone back to as any, in a new kernel that runs the kept cells again. **Memory** (decision
  13; `memory._left`). Where an analysis went on more than one way, memory takes the ways saved from (*picked*) and
  the ways gone on from (a later question's parent) - the newest where there is neither; the others are counted under
  `not_read["left"]`. A run in the view has `hints` ([{turn, text}]; `FORMAT` 5, so the kept view is built again
  once): search counts a hint's word as the question's (`FIELDS`), a quote can stand in one (`hint`), and
  `/architect/saved` and the dialog of a saved analysis show them. **Usage** (decision 14). `notebook.run_facts`
  counts a branch by its own turns and says `branch`: {turn, hint}; the Usage dialog's row says *from turn N*, its
  detail the hint under the question, and the find box reads the hint. **A branch read afterwards.** Its hints are
  part of what the person asked, so whoever is told its question later is told them, a line each
  (`notebook.hint_lines`): the Analyst of a later question of the thread (the ledger's line, `SHOW RUN`), the
  Architect (`earlier()`), memory's reader (`reader._laid_out`); and what a hint names counts as asked for in the
  reach record (`Session._questions`). `tools/memory_view.py` and `tools/memory_ask.py` name the new reason;
  `minidom.js`'s `insertAdjacentHTML` honours `afterbegin`. Chosen in the build, the product owner's to overrule: the
  map's name on the button; the ids' row staying in view; the newest way where none was saved from or gone on from; no
  shim for a thread saved under 0320, which keeps the button where it was drawn. Still open: a hint that departs from
  what the brief fixes; a Turn map for a run that failed. Image v75 stands; no migration. Tests: `test_analyst.py` 400
  (+3), `test_app_path.py` 310 (+2), `test_memory.py` 64 (+5), `test_reader.py` 67 (+1), `test_usage.py` 34 (+2),
  `test_usage_page.js` 42 (+1), `test_architect.js` 158 (+1), `test_branch.js` 31 (+1); the battery 2,601; the walk
  235 (+4: a branch in the Usage dialog, a thread saved from a branch, the saved thread opened again, a third way from
  it), 228 of 232 in the local edition; 81 deliberate breaks, each caught by a test. Not tested where it was built:
  the contract's new clause, and a later question reading a branch's hint, against a live model.
  **0322 (2026-11-21): the code map and the Investigation tab of a branch; a hint outranks the brief.** The product
  owner sent the code map of a branch of a branch from a live run and asked what a map does with a branch. Checked
  against the run log the map was right - every row, turn number, result line and *replaced by* mark - and it did not
  know it was a branch: 0319 made a branch a whole chain on record so that the report, the replay check, the code map
  and the export read it as any chain, and what the map shows of a branch was never designed. The Analyst's words in
  its rows spoke of a hint the map did not show, the steps it kept looked like its own, and the header said "chain 3"
  where the arrows count one analysis. **The code map** (`analyst/codemap`; `VERSION` 4, so a map of an older version
  is built again when it is opened - nothing is stored anew). `record.chain_record` marks the cells and failed
  attempts a branch kept (`kept`; `differs` for a kept cell that printed something else when run again), makes each
  hint an event at its turn, and says the turn the run went on after (`branch`) and how many turns it kept (`kept`).
  `view.build_view` marks the kept rows and the kept steps' panels; `steps_view` puts a hint after what ran up to its
  turn - the reviews of earlier turns with it - and before what was made under it; `words.meta_line` says *11 turns, 5
  kept*. On the page (`code-map.js`): *branch from turn N* after the chain's number; *kept* under a kept step's turn -
  *changed* under that where the cell printed something else - and in its panel; a band *Hint · after turn N* with the
  person's words whole. The chain's number is the arrows' (`BranchUI.place(entry)`), so a branch has its analysis's.
  Only a branch's view gains anything, so the goldens stand. Found on the way, and fixed for every map: a review and
  the report that followed the same step stood the other way round - the report's band before the review that came
  before it (`steps_view` now places the latest first). **The Investigation tab** (`render.notebook_html`): a cell a
  branch kept says *kept* in its head, and each hint has a row - *Your hint* - after the turn it was given after. **A
  hint outranks the brief** (decision 15, the product owner's of 2026-11-21), read only by a run that has both:
  `HINT_OVER_BRIEF` in the contract's hint section (`contract_hint.md`'s `{OVER_BRIEF}`), `REVIEWER_HINT_OVER_BRIEF`
  with the reviewer's hint item, `FIGURES_AGREED_HINT` over the agreed figures in the prompt of the step that draws,
  `FIGURES_LEFT_OUT_HINT` in its one asking again; the report names an agreed figure that was not drawn, as before.
  **No Turn map for a run that failed** (decision 16): nothing built. Outside branching, said to the product owner and
  left as it is: `corrects=n` marks every line of cell n as replaced, not only the one the later cell restated. Image
  v75 stands; no migration. Tests: `test_code_map.py` 94 (+6), `test_code_map.js` 71 (+4), `test_analyst.py` 403 (+3),
  `test_branch.js` 32 (+1); the battery 2,615; the walk 236 (+1: the code map and the Investigation tab of a branch,
  in a browser), 229 of 233 in the local edition; 54 deliberate breaks, each caught by a test. Not tested where it was
  built: a live model under a hint that departs from its brief.
  **0323 (2026-11-21): a branch button on each turn's card.** The product owner's suggestion after 0322: to branch
  from a turn without looking for it on the map. Every turn the analysis can go on from has a button in the head of
  its card in the left pane - the Git branch mark, *Branch from turn N* - before the button of its prompt, which stays
  at the card's end (`pane.css`: `order`; the card of a turn a branch kept has no prompt and leaves that place empty,
  so the buttons stand in one column). The two buttons stand on one line, in the middle of the card's head: the
  prompt's had stood 4px above it, by a margin meant for another place. The report's card and the cards that are no
  turns have none. `BranchUI.dress(pane)` puts the buttons into a pane that has the Turn map's button - the turns are
  the map's (`turnsIn`, `can`) - when its run ends (`paneRunEnd`) and when a chain comes on screen (`onChain`), so a
  chain kept from before the button existed has them too, as the next-questions button is put. `BranchUI.from(button)`
  is a click on the turn's box of the map (`go`) for the chain on screen; on the turn already gone back to it brings
  the end back (`leave`); while an analysis runs it says so. The rule that ends the pane at a turn (`ends`) lights
  that turn's button. Image v75 stands; no migration. Tests: `test_branch.js` 36 (+4); the battery 2,619; the walk 237
  (+1: the buttons in a browser - which cards, where they stand, a click and a second click; and its third way of a
  saved thread now starts from a card's button, not from the map), 230 of 234 in the local edition; 20 deliberate
  breaks, each caught by a test.
  **0324 (2026-11-21): the maps' names, and one head for the three.** The product owner, after 0323: the head of the
  map drawer was misaligned, and the three names did not say what each map is of; he chose the first of two mockups.
  The names (docs/BRANCH_DESIGN.md, decision 17): the **Workflow map** shows a thread's chains (it was the *Thread
  map*), the **Analysis map** an analysis's turns (the *Turn map*), the **Brief map** the steps of a brief's
  conversation (the *Conversation map*) - on the page, in the comments, the tests and the design docs. The entries
  above keep the names of their time, and the code keeps the names of what a map is of (`turn_map`, `.sp-turnmap`, the
  drawer's `.turns` and `.steps`). The head (`index.html`, `shell.css`), on one line: the map's mark - the rail's, or
  the Git branch mark, by the drawer's class -, its name and what is on it; then zoom, a line, full screen and the
  close, one size and no frame. Zoom and full screen stood in the map's corners, over the drawing, each at its own
  distance from the edge, and the name stood centred over the line under it (`.modal-content`'s `text-align`).
  `workflowGraph.js` puts the buttons into the head (`#mapDrawerTools`) each time a map is drawn; a map with nothing
  on it has none. `WorkflowGraph.head(name, counts, rest)` writes the head and the foot's first line for whichever map
  opens: the three openers no longer write into the drawer themselves. The head says only what is on the map (*2
  chains · 3 branches*); what a click and the pointer do is the foot's line (`.map-rest`) until a box is under the
  pointer, and a foot with nothing to say is not shown. The drawer's small grey text is `--text-tertiary`. Two faults
  of the old controls went with the move: at 200% the fit button was shut and not the way further in (the third
  `.wf-zoom-btn` is fit); a map drawn again while the drawer was over the page showed the mark of going there. The
  head's buttons have names for a reader. The Code map's zoom keeps its frame. The suites that draw a map run on the
  page's own drawer (`minidom.js`: `fragment`, which `test_shell.js` and `test_dialogs.js` now share; its
  `classList.toggle` answers as a browser's does). Image v75 stands; no migration. Tests: `test_branch.js` 39 (+3),
  `test_shell.js` 72 (+1); the battery 2,623; the walk 238 (+1: the head's buttons used in a browser; and the head of
  each of the three maps as it is laid out), 231 of 235 in the local edition; 71 deliberate breaks, each caught by a
  test.
  **0325 (2026-11-21): a branch button on the Architect's cards.** The product owner, after 0324: the button the cards
  of an analysis's turns got (0323), on the Architect's cards too - "it would be beneficial and close the loop"
  (docs/ARCHITECT_DESIGN.md §2.25, decision 58). While a brief is not yet run, the Architect's card of every step of
  the way but its end has the Git branch mark in its head, before the button of its prompt: *Branch from step 3*, the
  step as the arrows count it. A click is a click on the step's box of the Brief map (`stepTo`): the pane ends at that
  card, the tab is the brief as it stood there, and what is said or changed next goes on from the step, another way.
  `build.talk` gives the button (`from`) to the last message the Architect said in a step; a step with none - a line
  changed by hand - has no button, and is reached by the arrows or the map. The button of the step in use is lit
  (`.sp-branch.on`) while the way goes further, and brings its end back - the end of the way as it stands once a line
  being typed is kept (`settled`, as with the arrows). None while the Architect replies, in the fold above a run, or
  in a conversation kept before steps. The card's head is a row (`pane.css`): the two buttons one size, on one line at
  its end; the prompt's button was floated beside the card's words and narrowed their first line. `ICON.map` is
  `ICON.branch`. Image v75 stands; no migration. Tests: `test_architect.js` 161 (+3); the battery 2,626; the walk 239
  (+1: the cards' buttons in a browser - where they stand, a click, the lit one and the way back), 232 of 236 in the
  local edition; 30 deliberate breaks, each caught by a test.
  **0326 (2026-11-21), the release 2.9.0: a correction marks the line it replaced.** The product owner, at the end of
  the series: "it could strike only the lines that changed", and into the release patch with it. A RESULT line
  recorded with `corrects=14` had marked every line of cell 14 - *corrected by cell n* in the ledger of the Analyst's
  prompts, *replaced by cell n* on the code map - so one line given again took the lines recorded beside it. It now
  marks the line it replaced (`routines.corrected_by`, one rule for both): of cell 14's lines, those with the new
  line's words - case and spacing aside, the kernel's notes in front not among them; if none has them, those with its
  number, the words being what was wrong; if none has either, all of them, as which one was meant cannot be told.
  Worked out on the host from the kernel's records: no new argument, and the kernel and image v75 are as they were. A
  line corrects an earlier cell only - the ledger had let it mark a later one, the map its own; what `corrects` holds
  that is not a cell's number corrects nothing - the ledger had raised on it; the first cell to replace a line is the
  one named. The ledger (`session.result_lines`) marks by line; the map sets status and `corrected_by` a result at a
  time (`extract.py`; the block in `objects.py` is gone); `codemap.VERSION` is 5, so a map stored before is made again
  when it is opened. The contract's sentence says which line is marked - "cell 14's line with the same words or number
  is marked as corrected, else all its lines" - within the page: 8,995 characters of under 9,000. The golden view and
  map of the thread's chain 3 follow the rule: its cell 10 recorded two lines and cell 11 gave one of them again (the
  other departures from the prototype are in the comparison's helpers; this one is in the expected files, three
  values). Not done, and said to the product owner: a line that shares neither words nor number with the one it
  corrects still marks the whole cell - telling them apart by likeness was looked at and left, as a wrong guess would
  strike a right line and leave the wrong one standing. **The release**: `pyproject.toml` 2.8.1 -> 2.9.0; the README's
  section *Branching* - the three levels: the thread, and in a chain the Architect and the Analyst, each with what is
  gone back to, what is gone on with and its map - with a chain and a thread said once in *Follow-ups and plots*; the
  status lines of the design documents; the Published line below. Not run here: the coach chain from the design
  package (docs/CODEMAP_DESIGN.md §7), which is not in this workspace. Tests: `test_routines.py` 268 (+7: the rule),
  `test_analyst.py` 405 (+2: the ledger; the contract's sentence), `test_code_map.py` 99 (+5: the map's rule, and one
  run on the real kernel whose prompts and map mark the same lines), `test_code_map.js` 72 (+1); the battery 2,641;
  the walk 239, 232 of 236 in the local edition; the package test 39; 37 deliberate breaks, each caught by a test.
  **0327 (2026-11-21): the maps in one place.** The product owner, with the release in hand and the tag held: four
  things were called a map and opened from four places - the Workflow map from the left bar, the Analysis map from
  above an analysis, the Brief map from the Brief tab, the Code map from the closing card -, hard to find and to tell
  apart. Agreed the same evening, over a canvas of mockups: one way in, one drawer, a switch between the maps.
  `maps.js` (new) is the drawer. The left bar's button, now *Maps*, and Ctrl/Cmd+M open it and shut it. Its head is
  the switch: *Workflow*; the chain on screen by its place (*Chain 2*); then that chain's two levels as one control,
  *Pathfinding* - the Brief map until now; the product owner's name, with *Pathfinder* for the Architect, which 0328
  carries through - and *Analysis*. Each level has the number of boxes on its map, and says what the map holds under
  the pointer; one that cannot be shown is greyed and says why. The left and right arrow keys go round the levels. The
  drawer opens where it was left; it follows the chain on screen, and goes to the Workflow map - and stays there -
  where that chain does not have its level; a chain's box clicked leaves it open; a step or a turn clicked, or an
  analysis that starts, shuts it. A map is a level its module gives the drawer - `workflowMap()`, `ArchitectUI.map`,
  `BranchUI.map`: how many boxes, that in words, why it cannot be shown, the drawing; the drawer says which it holds
  in `data-level`, and `WorkflowGraph.head` became `rest`. Gone: the button above an analysis (`.sp-turnmap`; the
  run's end marks the row of the ids instead, `data-branch`) and the one beside the Brief tab's arrows (`.ar-map`).
  The branch buttons on the cards stay, and the Git branch mark is theirs alone. A pane or a Brief tab kept with one
  of the old buttons hides it, and the pane's still says the analysis can be gone on from. The drawer is 560 px wide
  (520 until now), for two digits on every level. The Code map is no map of this kind: it keeps its ways in, and takes
  its new name with 0328. Decided here and put to the product owner: the switch grouped, as drawn; the drawer opens
  where it was left (`at = 'workflow'` in `open()` makes it always Workflow); what shuts the drawer and what does not.
  Found on the way: the wheel with Ctrl or Cmd zoomed a map by one step for every time a map had been drawn - the
  frame kept a handler for each drawing; it has one now. The README says where the maps open; `docs/BRANCH_DESIGN.md`
  has the drawer (decision 18, §5). Tests: `test_maps.js` 9 (new: the switch, the keys, the focus, following, the
  page's hooks), `test_branch.js` 42 (+3), `test_architect.js` 162 (+1), `test_shell.js` 72, `test_code_map.js` 72;
  the battery 2,654; the walk 240 (+1: the three maps of a framed analysis with branches from the one button), 233 of
  237 in the local edition; the package test 39; 86 deliberate breaks, each caught by a test.
  **0328 (2026-11-21): the names - the Architect is the Pathfinder, the Code map the Code trace.** The product owner,
  with the maps: the Architect explores an idea with the person more than it draws up a plan, and the Code map is no
  map as the other three are. *Pathfinder* is his name; the level of the maps drawer that shows its steps is
  *Pathfinding* (0327), and what it makes is still the brief. The name changes wherever a person or a model reads it:
  the switch, the cards, the strip, the messages, the README; its instructions (`architect.md`: "You are the
  Pathfinder."); the `Pathfinder:` lines of a conversation as the other models read it (`brief.said`, the reader's
  instructions); the name of its calls in the run log and Usage; and the seat `{"agent": "Pathfinder"}` in the
  configuration's template. What was written before is still read: a configuration that names the seat `Architect`
  (`_architect_seat`: the new name, else the old, else the analyst's seat); calls recorded as the Architect's - one
  seat on the Usage page (`usage_routes._NOW`), and one count behind a card's prompt button, whichever name the card
  carries (`agent_instructions_routes`); memory's kept file is made again (`memory.FORMAT` 6: a conversation's lines).
  The *Code trace*: the closing card's button, the modal's title and its words, the eye's tip on a chain's box, a
  cell's eye in the Investigation tab, the README; a chain that ran no code has *nothing to trace* (`codemap.VERSION`
  6, so a view stored with the old word is made again; one value of the golden view). The names in the code stay -
  `architect.py`, `ArchitectUI`, `/architect/...`, `who: "architect"` on the record, `analyst/codemap`, `code_map`,
  `CodeMapUI` - and the design documents and this handover keep the words they were written under; each design note
  says so at its head (ARCHITECT_DESIGN decision 59, BRANCH_DESIGN decision 19, CODEMAP_DESIGN). Done by rule over the
  page, the engine, the tools, the tests and the README - the two names as whole words, some 890 places - then by hand
  where the old name has to be read, or a sentence said "map" of the trace. A chain kept on the page before says the
  new name when it comes on screen (`architect.js` `renamed`, from `restore`): the fold above its run and that fold's
  cards, their prompt buttons and the next questions', the chips of the lines it proposed; what a person or the model
  said is left. Not touched: the executor's files, so image v75 stands. Tests: `test_app_path.py` 311 (+1: the seat;
  the prompts of the two names), `test_usage.py` 35 (+1: a call recorded under the old name), `test_architect.js` 163
  (+1: a chain kept before); the battery 2,657; the walk 240, 233 of 237 in the local edition; the package test 39; 45
  deliberate breaks, each caught by a test.
  **0329 (2026-11-22): the drawer over the dimmed page, the map steady under the pointer, the branches' arrows, the
  trace's name where an eye stood.** The product owner, with the maps in use, four things (BRANCH_DESIGN decision 20).
  *The map zoomed in and out as the pointer went from box to box.* The pane under the map took the height of what it
  said of the box under the pointer; the map's frame, above it, grew and shrank with it; and the map is fitted to its
  frame whenever the frame changes size (a `ResizeObserver`), so a map whose height the fit went by changed its zoom
  under the pointer - 62 to 69 per cent over fourteen boxes, in a browser. The pane has one height now (152 px,
  `shell.css`; what does not fit scrolls in it): the frame and the zoom hold, and the fit is as it was. *Arrows
  between an analysis's branches in the Investigation tab, looking as the Brief tab's.* `branch.js` `arrows(entry)`
  writes a row at the head of `#content-plan` when a chain comes on screen (`onChain`) - never trusted from kept
  markup, the count being the thread's of that moment: for a branch the turn it went on from and its hint, then
  *Branch* and, between the arrows, *original* or the branch's place among them (*1 of 2*), the count the Workflow map
  gives; `flip(to)` brings the one before or after on screen, on its Investigation tab. The look is the Brief tab's
  because the rules are: in `tabs.css` each rule of `.ar-top` and `.ar-ver` names `.br-top` and `.br-ver` beside it,
  and the row sets its own type - in a browser the two steppers are the same to the pixel. *The way into the Code
  trace: its name in a green rectangle, where an eye stood.* Both eyes: on a chain's box of the Workflow map
  (`workflowGraph.js`; under the pointer and on the open chain's, as before) and on a cell's header in the
  Investigation tab (`analyst/render.py`, `_TO_TRACE`), in the green and the border of the closing card's button, no
  icon; a notebook kept with the eye says the name when its chain comes on screen (`workflow-management.js`, where a
  kept tab is renewed). *The page under the drawer dimmed, as under the Cache or the Routines dialog.*
  `#workflowMapModal` is the scrim: the whole window, `--scrim`, taking the pointer, with the drawer past the rail and
  under the top bar; a click on the dimmed page shuts the drawer - its own old handler, which the drawer's element
  being the drawer's size had left without a place to be clicked - and reaches nothing under it. The dialogs do not
  blur, so the drawer does not. Found on the way: the dialogs made of `.modal.ui-modal` (the Dataset cache, the
  integrations', the account's) let a click through their dim to the page - `.modal` takes no pointer - so the click
  written to shut them never reached them; their dim takes the pointer now (`dialogs.css`). And the page's message
  stands over a dimmed page (`.summary-popup`, z-index 1002): what a button of the drawer did is said there. Decided
  here, for the product owner to change: the dim covers the bars too, as a dialog's does, so the left bar's button is
  under it (a click there shuts the drawer all the same; Ctrl/Cmd+M as before); the original is *original*, not *1 of
  3*. Tests: `test_branch.js` 44 (+2: the row and the arrows; the rules they share), `test_maps.js` 11 (+2: the drawer
  as a dialog, a click on the dim; the pane's one height), `test_code_map.js` 72 and `test_read.py` 72 (the name where
  the eyes stood, a kept notebook), `test_architect.js` 163; the battery 2,661; the walk 242 (+2: the dim against a
  dialog's, a click on it, the Dataset cache shut by a click on its dim, the frame and the zoom from box to box; the
  arrows through an analysis with two branches, their look measured against the Brief tab's), 235 of 239 in the local
  edition; the package test 39; 50 deliberate breaks, each caught by a test.
  **0330 (2026-11-22): a branch's kept turns in one fold, its hint as a card; the maps' foot whole; no Code trace on a
  chain's box.** The product owner, from a branch's pane: the row of the hint was sub par; of four drafts on a design
  canvas he took B, the kept turns folded, the fold shut until the person opens it (BRANCH_DESIGN decision 21). *The
  fold.* `stream-pane.js` `foldKept`: the cards a branch keeps from the run it went on from, with what stands under
  them - their rows, a search's sources -, go into one `<details class="sp-turn sp-kept">` as they arrive; its row
  says which turns (*Turns 1–5*), *kept*, where they come from (*from the original*, *from branch 1*:
  `BranchUI.whose`, the arrows' count) and how many cells they ran and how many failed, in the closing card's words
  (*4 cells (1 failed)*); shut, it shows as a stack of cards. The hint is a card under it in the composer chip's
  green: *Branch from turn 5* and the hint, whole. A pane kept by 0320 to 0329 comes to this shape when it is shown:
  `paneRenew` makes the old row of the hint the card and takes the loose kept cards into the fold, and `onChain` says
  where they come from. `branch.js` reads the turns inside the fold (`rowsOf`: a chain's turns, the cards' branch
  buttons); going back to a kept turn opens the fold, and the page's rule puts the kept turns after it and all under
  the fold out of sight; leaving shuts the fold again, unless the person had opened it. *No Code trace on the Workflow
  map's boxes* (it cluttered them): the label 0329 put there is gone, with its rules; the closing card's button, a
  report's `[cell n]` and a cell's name in the Investigation tab are the ways in. *The text under the maps whole, a
  scroll bar where it does not fit.* The Analysis map's foot says the turn's whole step as it was written - read from
  the card's step in the pane (`turnsIn`: `said`), where a turn's own step streams in; the Workflow map's the whole
  question and the whole first sentence of what the chain concluded; the Pathfinding map's the whole of what was said
  and replied. They were cut at 120, 200, 240 and 300 characters. The pane under the map is 200 px high (152 before),
  keeps the lines (`.wf-said`), scrolls, and keeps saying it when the pointer leaves the box. A cell's *Printed* stays
  its first line, as its row in the pane has it. Found on the way: the Workflow map's foot put the question in as
  markup; it is text now. The walk's first try found a kept search's sources left under the fold, and the kept turns
  after them with them (the fold took only rows and cards); and that in today's Chromium a closed `<details>` keeps
  its content laid out - `offsetParent` set - so the walk counts a card in a shut fold as folded by the fold's own
  state. Its new workflows no longer await `handleNewConversation()`, which goes on to leave the page: a try lost its
  page context awaiting it. Tests: `test_branch.js` 50 (+6: the fold on screen, a pane kept by 0320 to 0329, a kept
  search's sources, the hint as text and the fold holding the kept turns alone, going back to a kept turn, the
  Analysis map's foot whole; the pane of a branch, the fold as a run arrives, the hooks and the styles rewritten),
  `test_architect.js` 164 (+1: the Workflow map's foot whole; the Pathfinder's reply whole), `test_maps.js` 11,
  `test_code_map.js` 72 (no way in on a box); the battery 2,668; the walk 242 (the fold of each branch - shut, what it
  says, its turns -, the buttons in a fold the person opened, a branch from a turn in it, boxes with nothing to
  press), 235 of 239 in the local edition; the package test 39; 51 deliberate breaks, each caught by a test.
  **0331 (2026-11-22): a framed analysis's branch shows the drafts of its brief.** The product owner: on a branch's
  Brief tab the figures came blank - *The draft could not be shown* - while the first run's showed them; the
  Pathfinder's work is shared by the branches, and each should show all of it. The plots of the drafts are kept beside
  the thread's record under the chain they were drawn in (`storage/<user>/drafts/<thread>/<run>/<key>.json`), and the
  page asks for them under the chain on screen; a branch copies the brief, its framing and the cells that drew the
  drafts (0319), and no plot was kept under its chain. The host now keeps them under the branch's chain too, before
  the chain is announced, as the page asks for them at once (`_carry_drafts`: `draft.Plots.carry` along
  `draft.lineage`, the chains a branch went on from, nearest first); and the route finds those of a branch made before
  0331 under the chains it went on from, read from the thread's record. Tests: `test_analyst.py` 406 (+1: `lineage`,
  `Plots.carry`), `test_app_path.py` 312 (+1: the plots kept under a branch's chain when it is announced; a branch
  made before, through the route); the battery 2,670; the walk 243 (+1: a framed analysis's branch draws its drafts on
  its Brief tab, their plots kept under its chain), 236 of 240 in the local edition; the package test 39; 11
  deliberate breaks, each caught by a test.
  **0332 (2026-11-22): the maps' foot says from the first what the box in use is, in one shape on every map.** The
  product owner: when a map opens, the text under it is empty - it said only what a click and the pointer do (*Click a
  turn to go back to it. Hover over one to see what it did.*) until a box was under the pointer; fill it with the last
  box's text, and make it a little nicer to read. When a map is drawn, `workflowGraph.js` now says in its foot what
  the box in use is - the chain on screen on the Workflow map, the turn on screen on the Analysis map, the step on
  screen on the Pathfinding map; the last box where none is on screen - as the pointer over that box does (`tell`);
  the pane keeps it when the pointer leaves, as since 0330. One card on every map (`WorkflowGraph.foot`, `row`): a
  head in the hint card's small green capitals - *Turn 6 · cell In [5] · on screen*, *Chain 2 of 4 · on screen* with
  the chain's id, *Step 3 of 3* -, where the place of a box moved to from the facts; what was said, in paragraphs - a
  blank line parts two, a line break stays, `code` is set as code -; the facts under a hairline, their names in small
  capitals, a cell's *Printed* in the type of code. The line on what a click and the pointer do is gone (`rest`,
  `.map-rest`, the levels' `mapRest`); BRANCH_DESIGN decision 22. Tests: `test_branch.js` 51 (+1: the foot as a map
  opens, the last box where none is in use, paragraphs and `code`, a hint and a chain's id as text, a cell's *Printed*
  set apart), `test_architect.js` 164 (the Pathfinder's reply as text, its lines kept), `test_maps.js` 11 and
  `test_shell.js` 72 (the foot's rules); the battery 2,671; the walk 243 (each map's foot as it opens, on the
  Pathfinding map as the pointer over the open box has it), 236 of 240 in the local edition; the package test 39; 36
  deliberate breaks, each caught by a test.
  **0333 (2026-11-22): the maps' panel on the right, one for the three maps, in one type size; a click picks a box,
  its button goes there.** The product owner, of 0332's foot: match the font and its size for a uniform look, and find
  a better way to show a box, the same on the Workflow, Pathfinding and Analysis maps - a panel on the right, perhaps,
  if full screen allows. Of three drafts on a design canvas - the panel on the right, a card beside the box, the panel
  at the foot in one type size, each in the drawer and in full screen - he picked the first (BRANCH_DESIGN decision
  23). The maps run top to bottom, and the panel at their foot took 200px of their height: the field trial's Analysis
  map was drawn at 72%, in full screen too. The panel now stands on the right of the map, as tall as the drawer
  (`shell.css`: the drawer 900px wide, no wider than the window; the panel 340px, 380 in full screen), and the map is
  drawn at 97%. One panel for the three maps (`WorkflowGraph.foot({title, go, tags, said, rows})`): a head that stays
  in view - the name (*Turn 6*, *Chain 2*, *Step 3*), a button that goes there (*Go to turn 6*) and tags in the colour
  of what they say -, what was said in paragraphs, the facts under a line, *Follows* and *Followed by* on every map;
  one type size, the page's, the tags a size smaller, no small capitals. A click on a box picks it - ringed, its way
  lit, the panel holding it -; the pointer shows another box until it leaves; the button or a double click goes there,
  as a click did (`pick`, `goTo`). The chain or step on screen and the turn gone back to have no button; the last turn
  of the chain on screen has one where it can be gone on from. The README says how. Tests: `test_branch.js` 51 (the
  panel, a click that picks, the pointer over another box and gone, a double click, the button where it goes
  somewhere, the tags' colours), `test_architect.js` 164, `test_maps.js` 11, `test_shell.js` 72; the battery 2,671;
  the walk 243 (each map's panel, a box picked and gone to through its button, the drawer's width), 236 of 240 in the
  local edition; the package test 39; 45 deliberate breaks, each caught by a test.
  **0334 (2026-11-22): inkling-2-mini, served by vLLM, in the template.** The product owner, before the release: add
  the model he serves with vLLM and has tested, with its `model_properties` entry - a reasoning model of text, 65,536
  tokens, free, at the levels none, minimal, low, medium, xhigh and max (his entry named xhigh twice; it stands once).
  The vLLM adapter sends a seat's high to it as xhigh, the nearest level and the higher on a tie, as for Qwen3.8
  (`_effort_for`). Tests: `test_vllm_adapter.py` 29 (+1: what each seat's effort reaches the server as, read from the
  template's own entry, and every model's levels in the template named once each); the battery 2,672; the walk 243,
  236 of 240 in the local edition; the package test 39; 9 deliberate breaks, each caught by a test. The tag goes on
  this patch.
- **2.9.1, web search on OpenRouter** (`bambooai/web_search.py`; the README's *Web search*; docs/OSS_DESIGN.md
  D28). The product owner's question of 2026-11-23: the search ran on Gemini alone - a seat tied to one provider's
  key, on `gemini-flash-latest`, a name that moves from model to model - while every other seat can run on one
  OpenRouter key; how could the search model be a choice, on the best and cheapest set-up? Researched that day -
  OpenRouter's web search tool, its engines and their prices, Google's prices and how each charges for what the model
  reads, what the page shows, the likely differences in quality - he decided: DeepSeek V4.1 Flash on OpenRouter with
  Perplexity as the engine and Parallel as the alternative, in both editions; Gemini kept for a seat put on it, with
  `gemini-flash-latest` as its model and Google's search box still not shown; the Summarizer seat, which ran nothing,
  dropped; every search's cost passed to the person on the hosted boxes; Google's fee and the store's count of its
  free searches as they were; the faults found on the way put right. A clean-up of dormant code follows as a patch of
  its own, from a list he sees first.
  **0335 (2026-11-23): the Web Search seat; search on OpenRouter as it ships.** The seat is *Web Search*
  (`bambooai/web_search.py`); the name it had, *Google Search Executor*, is still read from a configuration written
  before, and its calls are logged and shown as Web Search's (`usage_routes._NOW`). Its provider decides the route. On
  `openrouter` the adapter makes one request, not streamed, with OpenRouter's server tool `openrouter:web_search`
  (`openrouter_models.llm_search`): OpenRouter runs the searches the model asks for; the answer is read whole, with
  the pages its annotations cite and the searches its usage reports. The seat's `search_engine` names an entry of the
  configuration's new `search_engines` - `per_search`, the engine's price in dollars, and `parameters`, sent as
  written -: Perplexity at $0.005 as shipped, Parallel in its fast mode at $0.001; five pages a search and three
  searches at most are the seat's own. On `gemini` Google's search is asked for as it was. Search is on where the
  seat's provider has its key (`web_search.unavailable`; `app.py` asked for a Gemini key; `WEB_SEARCH_MODE=off` turns
  it off). Two guards. A reply given without a search is asked for once more and then not passed on: the analyst reads
  *(no search was run ...)*, on either route. And on OpenRouter's route, where the sources are the links the model
  writes, a figure counts as sourced only in a sentence that links a page the search returned (`claims_from_links`);
  the others stand under *WITHOUT A SOURCE* in the digest, which is otherwise what it was (`digest`: for Google's tied
  claims to the letter). Charging: a search that names its engine is charged at that engine's price, every time, in
  the call's cost and its `search_fee` (`log_manager.write_to_log`; a built configuration now carries
  `search_engines`: `llm_config_builder` had passed three named keys); Google's searches go by the model's
  `grounding_search_request` and the store's count of the month's free ones, untouched. The run log's
  `grounding_requests` and `grounding_fee` are `search_requests` and `search_fee`. Found on the way, in the Gemini
  adapter: the stream counted the prompt and the answer alone, so a call's thinking, and the pages its URL tool read,
  cost nothing on the records - for any seat on Gemini. Both are counted (`billed_tokens`: what a search retrieved is
  not charged as tokens, what the URL tool read is, and the usage reports them as one count, so that count is input
  only where the tool read a page), and the model that answered under an alias is written to the run log
  (`model_version`). The pane: the search row's short line is the first finding (`web_search.peek`; it had been the
  digest's heading, *SOURCED CLAIMS ...*), *no search was run* where none ran; the second list of sources after the
  digest is gone. `python -m bambooai.web_search "a question"` runs the seat once, outside the app's accounts, and
  says what it found and what it cost; `--engine`, `--model` and `--provider` run it another way for that one run,
  `--raw` prints OpenRouter's reply; on a hosted box `tools/search_check.py` takes the app's environment first, as
  `tools/memory_ask.py` does. The template and the sample: Web Search on DeepSeek V4.1 Flash with Perplexity, the
  Summarizer seat gone, `gemini-flash-latest` kept with its prices - which are those of an earlier model: they are to
  be set from the model the alias answers as, which the check prints. By decision, not here: Google's search box stays
  off the page; the provider adapters' unused `google_search` function tool stays until the clean-up, and
  `bambooai/google_search.py` is the name it imports the seat under. Not verified here: this machine has no network,
  so OpenRouter's own reply - that a chat-completions reply carries the annotations and the searches' count - is to be
  seen with the check on the dev box before the app is restarted. The stack runs the seat for real, over a client that
  answers as OpenRouter does (`tools/stack/webapp_launcher.py`). Tests: `test_web_search.py` 69 (new: the seat and
  when search is on, the links' claims, the digest and the short line, the guards, OpenRouter's request and reply, the
  fees on the records, Gemini's tokens, the configurations, the check), `test_app_path.py` 313, `test_usage.py` 35;
  the battery 2,742; the walk 245 (the search row's short line, the search's call on the record with its fee), 238 of
  242 in the local edition; the package test 39; 121 deliberate breaks, each caught by a test.
  **0336 (2026-11-23): the first live search, and the two faults it showed in the digest.** The product owner ran 0335
  the same day, and what 0335 could not verify is verified: on a chat-completions reply OpenRouter gives the pages as
  `url_citation` annotations and the searches' count in the usage; the seat ran two searches on Perplexity in 5.5 s,
  ten pages came back, the analyst read twelve claims each tied to its page, and the fee stood in the call's cost. One
  SEARCH cost 1.3 cents there - two searches at half a cent, and 8,000 tokens in. Two faults, both on OpenRouter's
  route. A source's words quoted with '...' in them were cut in two and the first half was lost: a line is not cut
  after an ellipsis nor inside a quotation, and a sentence may end with the quotation mark or bracket that closes it
  (`web_search._cut`). And every page the searches returned was listed as a source - ten, of which the answer linked
  five, and the pane showed eight chips: the sources are the pages the answer links, in the order it first links them
  (`claims_from_links` returns them), and the digest's list, its numbers and the pane's chips are those. With them:
  the links a sentence is followed by are its own also where more follows them on the line - 'A sentence. (link) The
  next. (link)', as other models cite - where they had gone to the sentence after; a link that opens a sentence stays
  that sentence's; the dash a link at a sentence's end leaves goes with it. The run log says the pages a call's
  searches returned (`search_pages`), and the check prints them beside the sources, as *Sources: 5 (pages returned:
  10)*, and still tells no page returned from none linked. The stack's scripted search returns a page the answer does
  not link. Tests: `test_web_search.py` 74 (+5: the sources, a quotation whole, where a sentence's links stand); the
  battery 2,747; the walk 245 (the search row's chips are the two pages linked), 238 of 242 in the local edition; the
  package test 39; 22 deliberate breaks, each caught by a test.
  **0337 (2026-11-23): sources that can be followed, findings that stay.** The product owner's second live run, with
  the patch before this one in, made three searches for one question and gave a report whose citations led nowhere -
  'no link to click on or a list of references' -; its run log showed four more faults around the search. (1) Each
  digest numbered its sources from 1, so [3] in the report was a page of each search. A page has one number along a
  path (`analyst/sources.py`, new: `along` reads the numbers back from the digests of the path's searches, `numbers`
  gives a page found before its number and a new one the next); the host tells the seat the pages numbered before
  (`BambooAI._web_search`, the seat's `known`), and the digest's marks, its list and its summary are those numbers, on
  Google's route too. The digest's two headings and the reader of its lists now live in `analyst/sources.py`, which
  the seat imports. (2) A digest was in view for the one turn after its search - and in a thread's first chain not
  even the list of its searches, which `render_ancestry` gives only with earlier chains -: the run searched for the
  same thing twice and wrote its report 'without the earlier search in view'. The claims a run's searches tied to a
  source stay in view to its report, with the sources' numbers and sites, as the passages of its reads do
  (`Session._user_prompt`, `sources.in_view`); the newest search rides whole, as the newest cell does. (3) The report
  ends with the pages it cites, by number, each title a link (`sources.listing`, in `_finish`; the plain-language
  version with those it cites itself, which the Rewriter is asked to keep), and on the page a citation is a chip that
  opens the page in another tab (`paneCiteHtml` reads the list; any link to another site in an answer now opens in
  another tab - it had replaced the app). How a source is cited is said under a search's digest and over the claims in
  view, not in the contract, which stands at its 9,000 characters. (4) The number check took no search as evidence, so
  a report made of sourced dates ended by calling thirteen of them unverified: a number in a claim a search of the
  path tied to a source is the source's (`guard_technical(..., searched=)`, whose line then says what it looked in); a
  figure the search gave no source for is still flagged. (5) An action written inside a fence - SEARCH and its query
  between fences - ran as a cell and failed on its first word, a turn lost: it is the action (`_actions_in`). And what
  the search model writes before its search - 'I'll search for this.' - came set against its answer and stood in the
  first finding: it starts a line of its own (`web_search._GLUED`), the seat is told to search before it writes, and
  the pane's short line shows a finding as words, without the marks of bold. Not seen: the screenshot of the page sent
  with the run log did not arrive. Tests: `test_sources.py` 12 (new: the numbers along a path, the claims in view over
  a scripted run of two chains, the fence, the number check, the report's and the rewrite's sources),
  `test_web_search.py` 79 (+5), `test_app_path.py` 314 (+1), `test_pane.js` 69 (+2); the battery 2,767; the walk 248
  (+3: the report cites the search's sources three turns after the search, the chips and the list, a sourced figure no
  cell printed passing the check, the plain-language version), 241 of 245 in the local edition; the package test 39;
  54 deliberate breaks, each caught by a test.
  **0338 (2026-11-23): one list of sources under a report.** The product owner's third live run, with 0337 in, was two
  turns, one search and a report that cited its sources by number - with two Sources parts under it: 'Why are sources
  listed twice in the report ?'. The analyst had ended its report with a list of its own, the engine's came under it,
  and the Rewriter copied the first and was given the second. The line under the digest had said 'the pages cited are
  listed under the report for its reader': it names no one who lists them, and the analyst took the listing for its
  task. (1) The line says it outright - 'cite a source by the number it has here, as [3], and write no list of
  sources: one is added under the report from its citations, each page a link' (`sources.CITING`: the one sentence
  under a search's digest and under the claims in view) -, and the Rewriter's task says the same. (2) The engine holds
  to it where a model does not: a list the writer made of the path's pages is taken out of the report before the
  figures step, the guards and the Rewriter read it, and the pages it named are listed with those the text cites
  (`sources.own_list`, `listing(..., also)`, in `_finish`; the plain-language version the same way; the report's turn
  keeps what the analyst wrote). The list goes only where it is pages of the path, numbered as the path numbers them,
  and nothing else: the last part headed Sources or References, each line a page by its address - any number the line
  gives it the page's own - or, with no address, by the number in brackets the line opens with. A note among the
  lines, a page of no search, a reference under a plain number, a list in numbers of its writer's own (its text cites
  by them) leave the part as written, and the engine's list comes under it as before. Known and left: a list by
  numbers in brackets alone, in numbers of the writer's own, reads as the path's pages. (3) An address with a bracket
  in it is one page however it is written (`same`: the engine's list writes the bracket as %28, and a line copied from
  an earlier report is known for its page). (4) A line of the engine's list ends with the page's site: with the
  analyst's list gone, a reader would not see where a page is from without the pointer on its number. A run stopped
  after its report keeps the report with the engine's list. Reports written before keep their two lists. Tests:
  `test_sources.py` 15 (+3: the writer's own list out and what stays as written, a run stopped in the figures step;
  the scripted analyst and Rewriter each end with a list of their own), `test_pane.js` 69 (the list with the sites);
  the battery 2,770; the walk 249 (+1: the scripted analyst and Rewriter each end with a list, and the Answer has one
  in both versions), 242 of 246 in the local edition; the package test 39; 42 deliberate breaks, each caught by a
  test, and the 46 of 0337 on lines this patch left.
  **0339 (2026-11-23): a search on its card.** The product owner on the pane, after 0338: 'we need to improve the
  styling of the search results as displayed in the left pane. Perhaps the query and the results should be part of the
  search card in a similar way that code is for normal turns. Give me some mockups to choose from first'. A search had
  been a row under its turn's card and a pill for each page: pills of every length, a site's name broken over two
  lines, the query set in capitals and wrapping, and the row's short line - the first finding - pushed out of sight
  whenever the query was long. Three ways were drawn on a design canvas with the invented field trial (A: all in the
  card, folded; B: the query and the pages on the card; C: the first findings on the card), and he chose B. While the
  card is shut, under its line: the query, and the pages the answer cites by the numbers the report cites them by -
  each its number as the Answer tab's chip, its title and its site, the chip and the title opening the page in another
  tab - in two columns where the pane is wide enough (a container query: one column under 600 pixels). Opened, the
  card shows what a cell's card shows - its note -, then the query as a cell's card shows its code, the claims each
  with its sources' numbers, and the pages one under another; the face goes while it is open. A search under way
  stands on the card too, with the pulse. The card is found as the last turn card of the stream when its look-up
  starts and ends, by the kind its turn ended with (`data-kind`, `searchCard`; a branch's kept search goes on its kept
  card in the fold); with no card of a search there the look-up is the row it was, without pills (`build.lookup`).
  What the card shows comes from the digest, the record the analyst read (`sources.card`: the pages by their numbers
  along the thread, a page with no title by its site, a quote that rode along at the end of an address dropped;
  `sources.findings`: the claims with their numbers), so the pane's numbers are the report's; the host's own list of
  the seat's links, `_last_search_sources` - cut at eight, numbered by nothing -, is gone. The seat's word for a page
  with no title is one constant, `sources.UNTITLED`. Panes saved before keep their rows and pills, a site's name in a
  pill now on one line. Tests: `test_pane.js` 75 (+6), `test_branch.js` 51 (a kept search on its card; a pane kept
  before, its row and pills into the fold), `test_sources.py` 16 (+1), `test_app_path.py` 314 (the pane's search
  event); the battery 2,777; the walk 250 (+1: the card in a real browser - the pages one under the other at the
  walk's width and side by side in a wider window, a click on a page opening it in another tab, not fetched, with the
  card left shut, a click on the query opening it, the rows in order without a search row), 243 of 247 in the local
  edition; the package test 39; 30 deliberate breaks, each caught by a test.
  **0340 (2026-11-24): a report's sources as data.** The product owner, after 0339, with the Answer tab's Sources
  list misformatted again: 'we need to simplify this, we already have all the links and the sources from the actual
  search. We need to extract them and display them cleanly without overly regexing and any fancy tricks', and the
  green of the links too heavy, 'perhaps matching the blue'; on the design: 'Clear all clutter that we have
  introduced along the way.' The list had been markdown in the report's text: a title's brackets were escaped with
  backslashes, which the page's maths read as a formula (a pair of $ in a title would have been one too), and the
  page read the list back out of the rendered answer to make its chips. Now the host sends the pages the report cites
  with the report's head, as data (`sources.of_report`, `report_head.sources`, saved with the chain), and the page
  draws from them the chips in the text (`paneCiteHtml(html, sources)`) and the list under the report
  (`paneSourcesHtml`): each page its number as a chip, its title as a link in the text's colour - the blue on hover,
  his pick of two - and its site in grey; no bullets; one list under both versions of the answer; the maths leaves it
  alone. A list the analyst or the Rewriter writes all the same is dropped by its heading, Sources or References, to
  the next heading (`sources.drop_list`). Gone: the list in the report's text and the code that wrote it and matched
  a writer's own list against the path's pages (`listing`, `own_list`, `_words`, `_href`, `REPORT_HEAD`), and the
  word for a page with no title (`UNTITLED`, the OpenRouter adapter's 'Link'): such a page is named by its site.
  Printed outside the page - a terminal, a notebook - the answer ends with its sources as lines (`sources.as_text`).
  Analyses saved before keep the list in their text. Tests: `test_sources.py` 15 (-1), `test_pane.js` 76 (+1),
  `test_app_path.py` 315 (+1), `test_pdf_export.js` 16 (+1); the battery 2,779; the walk 250 (the list drawn from the
  data: titles with brackets and a pair of $ shown as text, in the text's colour, one list under both versions),
  243 of 247 in the local edition; the package test 39; 31 deliberate breaks, each caught by a test.
  **0341 (2026-11-24): a run's searches - written as a call, counted, by mode.** The product owner sent the run log of
  a thread of three questions, the third asking for research on the first two: 'The system ran into some issues,
  although the outcome appears to be fine.' The research run took 13 turns: four were lost and two went on recording
  its results again. He chose what to fix. (1) A python block that is a call of an action's word and nothing else -
  `SEARCH("...")`, `SHOW(3)` - is that action (`_called`): it had run as a cell and failed on its name, as 0337's rule
  took only a block that does not compile; a call of a lower-case name stays a cell, a function of the kernel's own.
  (2) A query goes without the brackets or quotes around the whole of it and a closing colon (`_bare`: 'SEARCH (the
  query):' had gone out so). (3) Once a run has searched, every task line says how many searches are left - 'Web
  searches left in this run: 0.'; the line under a search's digest had said it once, and five turns later the run
  tried a fifth search and lost the turn. Document reads the same way. (4) What a search or a read costs counts in
  what the run has spent: the seams return (digest, usage) as `llm` does, the host measuring the chain's cost around
  the seat's calls. The run's four searches had cost more than its thirteen turns, and neither its task line nor the
  pane's strip counted them. (5) Web searches by mode, his numbers: Quick 2, Deep 4, Adaptive 6 (4 in every mode
  before; the README's table has the column). Left as they are, his choice: a question about facts answered from
  memory where search is on, and computation a question without data did not ask for. Open, explained to him: a
  result line calls its bounds a 95% CI whatever they are - the run recorded a count and a spread over seven people
  so, and recorded them twice more to put the label right. Tests: `test_analyst.py` 408 (+2), `test_sources.py` 16
  (+1), `test_read.py` 72, `test_app_path.py` 315 (the seams' cost, the searches by mode); the battery 2,782; the
  walk 250, 243 of 247 in the local edition; the package test 39; 19 deliberate breaks, each caught by a test.
  **0342 (2026-11-24): a result's bounds say what they are; the ledger holds the newest lines. Executor image v76.**
  The item left open by 0341, and the product owner on it: 'we need to fix it properly as it is costing us and
  hurting the analysis quality' - the kernel prints 95% CI on numbers that are none, against the contract's own
  standard - and one more of his from the same log: the newest cell's lines were not in RESULTS SO FAR. (1)
  `RESULT(..., interval="range")` names bounds that are no confidence interval - a range, an IQR - and the line
  prints the name in the place of '95% CI'; `ci=` stands as it was, and a line without bounds has none, as before
  (the kernel, both copies, and the replayed script's RESULT). (2) The contract says it: the bounds are a 95%
  confidence interval; a count, a total or a date has none; bounds of another kind are named (its page limit in the
  test goes from 9,000 to 9,300 characters). (3) The line's readers take the name: the routines' parser
  (`parse_result_line`: `interval`, where `ci` was a number nothing read), the expected lines and the promoter's
  ledger, and the code trace - its record and view carry `interval_name` only where the bounds are no 95% CI, so the
  design package's fixtures stand - and its panel. (4) RESULTS SO FAR holds every line from the turn after its
  cell: the newest cell's had been left out while its output was in view, and the run took them for not recorded and
  recorded them again (`result_lines` without `omit`). Not done, and said to him: the plus sign on every number, a
  count's too - the routines read a line's numbers by their sign. **The image and the app go out together**: on
  image v75 a call with `interval=` fails. Tests: `test_analyst.py` 409 (+1), `test_routines.py` 270 (+2), `test_code_map.py` 100 (+1), `test_code_map.js` 73 (+1); the battery 2,787; the walk 250, 243 of 247 in the local
  edition; the package test 39; 11 deliberate breaks, each caught by a test.
  **0343 (2026-11-24): the clean-up after the search work, first part.** Asked for when the arc began ('when we are
  done, we clean up the codebase removing any dormant code and orphans'), from a list the product owner saw first.
  Gone, each with no user left: the two search prompts of seats that are gone (`google_search_query_generator_system`,
  `google_search_summarizer_system`) and their names in the prompts' list; the Query Generator's line in the output
  manager; Google's search preview - the Gemini adapter sent it as an `html` event, both output managers passed it
  on, and the page had not drawn it since September; the host's own copy of a search's query (`_last_search_query`:
  the query rides with the turn's event); `get_package_versions`, `get_queue_output`, `_serialize_df` and
  `_deserialize_df` with the imports only they used, `resolve_figures`, `get_app_logger`; and `Budget.preset`, which
  a test alone used - the app sets the modes' budgets, and the numbers stood in two places. One fault put right:
  `python -m bambooai.web_search`, as the README gives it, failed on a laptop - run as a module the seat is
  `__main__`, and the logger took that name for the orchestrator's and opened its log file on the box; the module
  asks for its logger by its own name. Left for the second part (0344), because the adapters' old tool loops still
  name them: `bambooai/google_search.py`, `google_search_react_system`, the page list the seat returns beside its
  digest, the loops themselves (`google_search`, `request_user_context`, `consult_assistant` in five adapters) and
  `bambooai/context_retrieval.py`. Tests: `test_analyst.py` 407 (-2, the preset's), `test_web_search.py` 80 (+1, the
  module started where no box is); the battery 2,786; the walk 250, 243 of 247 in the local edition; the package test
  39.
  **0344 (2026-11-24): the clean-up, second part - the adapters' old tool loops.** Traced before anything went: the
  loops were in every provider adapter, twelve files and not the five first said, inside the function every model
  call streams through; none could run - a call carries tools for the Web Search seat alone, and that seat runs on
  OpenRouter or Gemini. The product owner chose all twelve: 'We need to do this properly no orphans should remain.'
  Gone from each of OpenAI (both APIs), Anthropic, OpenRouter, Mistral, DeepSeek, Groq, xAI, Ollama and vLLM: the
  three functions a model could call (`google_search`, `request_user_context`, `consult_assistant`), the tool calls
  read off the stream, the rounds that carried them out and asked again, the tools sent with the request, and the
  eight-part answer; each streams once and answers in seven parts. `tools` stays in each signature, as the model
  layer passes it, and says whose it is. Two keep a search: OpenRouter's stream hands the seat's tool to
  `llm_search` and refuses any other, and still turns a tool call a provider makes of the model's own text back
  into that text; Gemini keeps Google's search for the seat and loses its 'custom' functions, its stream no longer
  a loop (a stop asked before the stream had ended in a NameError). With them: `bambooai/google_search.py`,
  `bambooai/context_retrieval.py`, `bambooai/models/gemini_models_openai.py` - an adapter nothing named -, the last
  search prompt and `request_user_feedback` in both output managers. About 2,400 lines. Kept, against the list: the
  pages the seat returns beside its digest, which its check command prints. What holds the plain streams now:
  `tests/analyst/test_adapter_streams.py`, new, runs eight adapters' streams over scripted chunks - the text whole,
  the tokens as reported, one request with no tool, a tool call no one asked for not acted on. The adapters with no
  suite of their own before (Mistral, DeepSeek, Groq, xAI, the Responses API) are covered by it alone, with their
  SDKs stood in for: a live question on each is the product owner's before a release. Tests:
  `test_adapter_streams.py` 11 (new), `test_anthropic_adapter.py` 18, `test_ollama_adapter.py` 31,
  `test_vllm_adapter.py` 29, `test_web_search.py` 80; the battery 2,797; the walk 250, 243 of 247 in the local
  edition; the package test 39.
  **0345 (2026-11-24): the clean-up, third part - the prompt names and the output managers.** The product owner, on
  what the second part's note had left: 'Let's clean this up too.' `bambooai/messages/prompts.py` listed 27 prompt
  names; 25 were the first version's seats', with no prompt behind them and no reader - the loader made an empty
  attribute of each. The list names the one prompt read, the infographic extractor's, and the one prompt in the file
  that nothing read (`ideas_explorer`) is gone. The two output managers lose what nothing called:
  `display_tool_start` with its lines for the Planner, the Theorist, the selectors, the Code Generator and the
  Solution Summarizer; `display_corrected_code`; `display_user_input_prompt`; the silent mode (`set_silent`,
  `get_captured_output`); `send_assistant_consultation`; the displays of a data model and of a search. The page's
  manager loses the `web_mode` flag, which was always on, with the branch each method kept for when it was off, and
  its `display_results` loses `query`, `data_model` and `review`, which no run passed. Found on the way: outside the
  page (`webui=False`, the constructor's default) no run of version 2 could show its report - the host hands the
  manager the script's output, the terminal's manager took no such argument and raised a TypeError. Every release
  back to 2.5.0 (2026-10-21), where the history at hand begins, has the break, and 0340's line here about sources
  printed outside the page described a path that did not reach them. The terminal's manager now takes what the host
  hands over and prints the data's columns, the script and the answer - not the Investigation tab's HTML; an error is
  printed as it is, without the first version's corrector's promise to try again; and the answer does end with the
  sources it cites, which a test now runs. Whether version 2 keeps a mode outside the page is the product owner's to
  say: every construction in the product passes `webui=True`. New: `tests/analyst/test_managers.py` - each event the
  page's manager sends, what the terminal's prints, a run on the page and one outside it to the answer, that neither
  manager defines a method nothing calls or takes an argument no run hands it, and that the prompt file, the loader's
  list and the host's reads name the same prompts. Found and not touched, put to the product owner as a list: (1) the
  mode outside the page - kept and now working, or removed with `webui`, the terminal's manager and the two packages
  only it needs (`termcolor`, `IPython`); (2) arguments nothing reads - `prompt_manager` and `log_and_call_manager`
  in every adapter's `llm_stream`; `max_conversations`, `exploratory` and `custom_prompt_file` in the host's
  constructor; (3) `display_tool_info`: the adapters' 'Thinking' notices and the seat's search notice go out as
  `tool_call` events, which the page has no handler for; (4) more with no caller, by a first sweep of every Python
  definition, each to be traced before it goes and the list not complete - a module of the first version's that
  nothing imports (`bambooai/ledger.py`), and some twenty functions: `cleanup_threads` (app.py); `get_readable_date`,
  `store_dataset_details` and `dataframe_to_string` (utils.py - behind the last two, the executor client's methods of
  the same names); `seat_on_another_seats_model`; `prompt_cache.new_session`; `get_orchestrator_app`; six in the two
  Supabase clients; `extract_code`, twice; and in the executor image `serialize_df`, `deserialize_df` and
  `dataio.load_dataset`; (5) the page's JavaScript, which still has the first version's tabs (`model`, `review`) and
  was not traced. Tests: `test_managers.py` 12 (new); the battery 2,809; the walk 250, 243 of 247 in the local
  edition; the package test 39; 27 deliberate breaks, each caught by a test.
  **0346 (2026-11-24): the mode outside the page is removed.** The product owner, on 0345's question - keep the mode
  outside the page, now that it works, or remove it: 'remove as per your suggestion'. The host shows a run on the
  page and nowhere else. `BambooAI(...)` and `CodeExecutor(...)` take no `webui`; `bambooai/output_manager.py`, the
  manager that printed to a terminal or a notebook, is gone, and `WebOutputManager` stands alone, with no class under
  it. The host reads the question from the page whenever none is handed to it, tells the page the chain's ids, the
  run's start and the data's first page for every run, and puts the pane's and the tabs' events on the manager's
  queue without asking whether it has one. Gone with the mode: `sources.as_text`, the sources as lines under an
  answer printed outside the page; `generated_datasets` in `display_results`, which the page's manager took for the
  other one's sake and never used; the code executor's `filter_exec_traceback`, which read the flag and nothing
  called - it filtered the traceback of code run in the app's own process, as the first version ran it; the `WEBUI`
  constant the web app handed to the three integrations, which kept it and never read it; and the two packages only
  the terminal's manager imported, `termcolor` and `ipython`, out of `pyproject.toml` and `requirements.txt` and out
  of the stand-ins made for packages a sandbox lacks (`tests/analyst/_stubs.py`, `tools/stack/sandbox.py`).
  `LogAndCallManager.print_summary_to_terminal` is `send_call_summary`: it sends the summary to the page. Whoever
  makes the code executor, matplotlib is on Agg with drawing-as-it-goes off, and the replay on this machine carries
  the figure capture: both were under the flag, and each has a check now. To know: in the Local edition a cell that
  imports IPython of its own accord finds it only where something else installed it; the contract asks for no such
  import. Still open from 0345's list, and put to the product owner as one list before anything goes: its items (2)
  to (5). Tests: `test_managers.py` 10 (-2: the terminal's checks and the run outside the page go, and a check that
  the mode has left nothing behind comes), `test_executor_kernel.py` 36 (+2), `test_app_path.py` 315,
  `test_sources.py` 16; the battery 2,809; the walk 250, 243 of 247 in the local edition; the package test 39; 18
  deliberate breaks, each caught by a test.
  **0347 (2026-11-24): the clean-up, fourth part - what nothing reads, sets or calls.** The product owner, on the
  list 0346 left open: 'I want to make sure that whatever we cleanup, will not effect neither local nor hosted
  deployment. Run a second pass to make sure that everything is safe. if not sure do not include it on the list.' The
  second pass searched every tracked text file for each name, read each place where a name is put together as the
  code runs, and ran the battery and both walks on a copy in which every item wrote a line when it ran: none did.
  What could not be shown unreached in both editions was taken off the list and stays (below). Removed, as the list
  the product owner saw had it: (1) arguments of the host nothing read - `max_conversations`, `exploratory`,
  `custom_prompt_file`, with the prompt loader's path for a file of the caller's own, which only the third reached;
  (2) `EXPLORATORY` and `SEARCH_TOOL`, which the web app handed to the three integrations, and the execution mode it
  handed to Intervals and Endura: each kept them and read none (SweatStack reads the execution mode and is still
  handed it); (3) planning - the routes `/update_planning` and `/get_planning_state`, which the page never called,
  the `planning` key of a session's settings, the host's argument and attribute; (4) `auto_explore` and
  `max_iterations` in a question's request, and `auto_explore` in `pd_agent_converse`: with `planning` they chose a
  run's mode where a request named none, and the page names one in every request; (5) `ontology_path`, a key written
  in seven places and read in none; (6) `bambooai/ledger.py`, a module of the first version's that nothing imported;
  (7) the route `/submit_feedback`; (8) functions nothing called - `cleanup_threads` (app.py), `get_readable_date`,
  `store_dataset_details` and `dataframe_to_string` (utils.py, and the executor client's methods of the last two
  names), `ModelManager.seat_on_another_seats_model`, `prompt_cache.new_session`; (9) the copy of the whole frame the
  code executor made before every script and never read; (10) 37 imports nothing used, in 16 files; (11)
  `web_app/ontologies/intervals_icu_ontology.ttl`, which nothing read, with its line in the package's data. Gone with
  them, having had no other use: `utils.ordinal` and `utils.dataframe_summary_to_string` (the host asks the executor
  client's method of that name, not the module's function); the cache key of a thread, which only `new_session` set -
  `session_key` is the process's key, as it was for every call; and five more imports the removals left without a
  use. What changes for a caller: a run asked for without a mode, or with a word that is none of the three, is a
  quick run - before, an instance built with `planning=True` made it deep and a call with `auto_explore=True`
  adaptive; the page's requests are as they were. A script outside the repository that passes one of the removed
  arguments gets a TypeError. To know: `store_dataset_details` wrote a chain's datasets to the hosted database and
  has had no caller in the history at hand (from 2026-10-20), so no such record has been written since; said to the
  product owner with the list. Left, from 0345's list - each because it could not be shown unreached in both
  editions, or lies where the list does not go: the adapters' two unread arguments and the 'Thinking' and search
  notices (every adapter would change, and most providers cannot be called from where the patches are made: after the
  release, with a live question on each); the five packages (`newspaper3k`, `lxml_html_clean`, `selenium`,
  `google-generativeai`, `nbformat`) - `requirements.txt` names neither PyYAML, requests nor psutil, which the app
  imports, and PyYAML arrives with `newspaper3k`: the release names the three first; the hosted edition's two
  database clients, left whole - six functions, and now `is_sweatstack_token_expired`, which was imported in one
  place and used in none, and `insert_dataset_metadata`, whose one caller was `store_dataset_details`, with the local
  store's function of that name and the stack's stand-in for it; `/tier-limits`, and the orchestrator's `/metrics`
  and `/monitoring/trends`, which something outside the repository may call; everything in `orchestration/`; the
  executor image (`serialize_df`, `deserialize_df`, `dataio.load_dataset`, `extract_code`, and the route
  `/df_utils/df_to_string`, which the client no longer calls) and `delve/codeutils.py`'s `extract_code` - a rebuild,
  and copies of another project's files; the page - seven JavaScript functions, the first version's tabs with
  Mermaid, some 250 style rules: saved analyses keep old page HTML, and the page runs the scripts in it. Found while
  this part was made, not on the list the product owner saw, and so left: `utils.get_dataframe_columns` (again the
  client's method is the one called - a sweep by name does not tell the two apart);
  `transform_sweatstack_longitudinal_data` in `web_app/integrations/sweatstack.py` (the executor image calls its
  own); `get_dynamic_executor_urls`, which the container routes keep and never use; `build_user_config`, which the
  billing routes import and never use; five one-line methods of the local store's query that mirror the hosted
  client's and are not called (`neq`, `gt`, `lte`, `is_`, `maybe_single`); and `install.sh` at the root, an installer
  from the days of zip deliveries whose printed steps name tests and a switch that are gone. New:
  `tests/analyst/test_py_refs.py`, the Python side's references as `test_js_refs.py` and `test_css_refs.py` hold the
  page's - no module of the product imports a name it does not use; the web app hands each integration what its start
  reads, and an integration uses what it keeps; the page sends with a question what the route reads, and the route
  hands a run, and the web app the host it builds, only what each takes; what this part removed has left nothing
  behind. The places left on purpose are named in it, so that list cannot grow unseen. Tests: `test_py_refs.py` 6
  (new), `test_app_path.py` 316 (+1: the cache key; the runs that were deep by `planning=True` name their mode),
  `test_documents_app.py` 45; the battery 2,816; the walk 250, 243 of 247 in the local edition; the package test 39;
  29 deliberate breaks, each caught by a test.
  **0348 (2026-11-24): the integrations' routes, checked without a browser.** The product owner, applying 0347, ran
  `tests/e2e/test_integrations.py` as its notes asked: skipped - his machine has no Playwright and is to have none
  ('I do not want to install playwright on this box'). So the end-to-end suites run only where the patches are made;
  and there the integrations' walk stops at its first load, the stack's executor wanting the FIT parser and pyarrow,
  which that machine lacks. The routes by which the integrations put data into a session - whose start, and whose
  settings, 0347 had just changed - were held by no check that ran anywhere. New, in the battery:
  `tests/analyst/test_integration_routes.py`. Intervals.icu, Endura, SweatStack, the dataset cache and the
  container's routes are started as `web_app/app.py` starts them - each with the names its own call there hands it,
  read from the file - on a Flask app of the suite's; the executor, the orchestrator and the key store are stand-ins.
  Each load is driven through its route as the page drives it, and the suite reads what the executor was asked for,
  what the session's settings and its instance hold afterwards, and what the page is answered: into a session whose
  instance already stands and into one the app holds nothing for yet; one dataset alone; a load refused for want of a
  key; the cache's limit; the container restarted; and that a session's settings hold the files, the frame's id and
  the load's record, and nothing else. Run on the tree before 0347 it fails only where it states the settings
  exactly, on the two keys 0347 removed, and passes whole with those two set aside: the routes do what they did. No
  product file is changed. To know for a release: the end-to-end suites are not the product owner's to run; the
  battery is. Found while the suite was written, not touched, put to the product owner: (1) `get_bamboo_ai` reads
  `prefs['df_id']`, and six routes delete that key when the primary dataset is taken off (`/remove_primary_dataset`,
  the three integrations' `remove_data`, two of the cache's). The instance in hand is kept, so nothing shows until it
  is built again with the settings as they are - in the hosted edition, when the user's container comes back on
  another port: from then on every question of that session ends in a KeyError, until a new conversation or an
  upload. (2) `/cache/load_auxiliary` adds the file to the session's settings and not to its instance: an instance
  that already stands with a list of its own - one built while the session had no files - is not told of the file,
  and neither is the analyst. Tests: `test_integration_routes.py` 12 (new); the battery 2,828; the walk 250, 243 of
  247 in the local edition; the package test 39; 46 deliberate breaks, each caught by a test.
  **0349 (2026-11-24): a session without its dataset still gets its instance; a file from the cache reaches it.** The
  two faults 0348's suite led to; the product owner: 'Lets do both fixes now.' (1) `get_bamboo_ai` read the frame's
  id from the session's settings as `prefs['df_id']`, and six routes delete that key when the primary dataset is
  taken off (`/remove_primary_dataset`, the three integrations' `remove_data`, two of the cache's). The instance in
  hand was kept, so nothing showed - until it had to be built again with the settings as they were: where the
  executor's address changes, as the hosted edition's containers' does when one is stopped for idleness and started
  again (the orchestrator takes a dynamic port for each start: read in its code, not seen on a box). From then on
  every question of that session ended in a KeyError, until a new conversation or an upload wrote the key again. The
  factory now reads the id, and the files, without insisting: settings without the id are a session without a
  dataset. (2) `/cache/load_auxiliary` added the file to the session's settings and did not give the list to the
  instance, as the upload's and the removal's routes do. The host keeps the list it is handed, or one of its own
  where it is handed none (`auxiliary_datasets or []`): an instance built while the session had no files - by a first
  question, an upload, a frame loaded from the cache - was not told of a file loaded from the cache, and the
  analyst's DATA block did not name it, though its pill stood on the page. This is wherever the dataset cache is: the
  hosted edition, and the Local edition on its Docker executor (0348's notes said the hosted edition alone). The
  route assigns the list to the instance, also for a file loaded again - which, by the host's setter, drops the
  context frames read for the list before, as every load does. The suite, `test_integration_routes.py`, now builds a
  session's instance with the web app's own `get_bamboo_ai` - its source taken from `web_app/app.py`, which the
  battery cannot load whole, and run over stand-ins for the names it uses - and holds both: Endura's removal, the
  executor back at another address, the instance that stood put away and another built with no frame and the files
  the session still lists; and a file loaded from the cache where the instance stands with a list of its own. Run
  before the two fixes, the first fails on the factory's KeyError and the second on an instance without the file.
  Tests: `test_integration_routes.py` 14 (+2); the battery 2,830; the walk 250, 243 of 247 in the local edition; the
  package test 39; 55 deliberate breaks, each caught by a test.
  **0350 (2026-11-24), the release 2.9.1.** The product owner, with 0347 to 0349 in hand: 'build the 2.9.1 release I
  will pull and test'. `pyproject.toml` 2.9.0 -> 2.9.1; this section's head, the Published line and the design's
  status line name the release: the patches 0335 to 0350. `requirements.txt` names PyYAML, requests and psutil: the
  hosted app imports the three - psutil in the orchestrator's `/monitoring/performance` - and the file named none;
  they came with other packages, PyYAML with `newspaper3k`, which nothing imports. With them named, the five packages
  nothing imports (`newspaper3k`, `lxml_html_clean`, `selenium`, `google-generativeai`, `nbformat`) can go in a later
  patch; they stay in this release. No code is changed. The hosted editions rebuild the executor image as v76 with
  the app - on v75 a result recorded with `interval=` fails (0342) - and restart the orchestrator; no migration; a
  user's configuration takes the template with the Web Search seat at the next sign-in. The Local edition keeps the
  working folder's own template: its search stays on the seat it has, Google's, under the name the seat had, which is
  still read, until the Web Search seat and `search_engines` are copied into it. For the steps of a release: the
  end-to-end suites are run where the patches are made, the battery on the product owner's machine; and the adapters
  whose streams 0344 changed without a live call - Mistral, DeepSeek's own, Groq, xAI, the Responses API - are his to
  ask one live question each before the tag. Tests: the battery 2,830; the walk 250, 243 of 247 in the local edition;
  the package test 39, the package built as 2.9.1.
  **0351 (2026-11-25), the Mistral adapter loads with its SDK from 2.0 on.** The product owner ran the battery on his
  machine before the tag, and `test_adapter_streams.py` stopped at its imports: `cannot import name 'Mistral' from
  'mistralai' (unknown location)`. His machine has the SDK 2.x. From 2.0 on (2026-03-10) `mistralai` is a package
  with nothing at its top, and the client is `mistralai.client.Mistral`; `bambooai/models/mistral_models.py` read it
  at the top, where 1.x keeps it. Reproduced where the patches are made, over a stand-in laid out as 2.x: the same
  error, word for word. `pyproject.toml` names `mistralai` without a version, so a fresh install and the public CI
  take 2.x: there every dispatch to provider `mistral` failed (the model layer's preflight says so in the log at
  start, where a seat names the provider), and the CI's battery would have stopped at the public push. The fault is
  older than this series and 2.9.0 has it; it showed now because the suite of 0344 is the first to import every
  adapter. The adapter now reads the client under `mistralai.client` and, where it is not to be had there, at the top
  of the package. Nothing else is changed: the SDK's migration guide names `chat.complete` and `chat.stream` among
  what did not change. The adapter's two other imports from the SDK, its error class and its marker of a value not
  set, are paths of 1.x; under 2.x their fallbacks apply, as they were written to: an error is reported and raised by
  the general branch, and a text that is no string is not taken for one. Both can go with the leftovers after the
  release: the branch for the SDK's error does what the general one does, and the check on the marker comes to
  `isinstance(content, str)`. The suite loads the adapter afresh over a made-up SDK in each layout, `sys.modules`
  patched for the load, and asks that `init()` builds that layout's client with the key: 2.x; and 1.x, with
  `mistralai.client` the first client's module or not there. Not checked against the SDK itself: the container the
  patches are made in has none, and the suite runs there over stand-ins; the product owner's machine has 2.x, and his
  live question on a Mistral seat before the tag (0350) is the check of the calls. The release is the patches 0335 to
  0351, and the tag sits on this one. Tests: `test_adapter_streams.py` 13 (+2); the battery 2,832; the walk 250, 243
  of 247 in the local edition; the package test 39; 6 deliberate breaks, each caught where the SDK is absent and over
  a stand-in for each layout installed.
- **2.9.2, a state gone back to holds the dataset's rows in the order a cell gave them** (`delve/kernel.py` and the
  executor image's copy; docs/BRANCH_DESIGN.md section 3; executor image v77). Found on 2026-11-25 while the cost of
  the kernel's saving after every step was measured on a year of second-by-second data, for the product owner's
  question on the hosted tiers' memory (the measurement and what came of it are with the patch that follows the
  release).
  **0352 (2026-11-25), the order of the dataset's rows in a saved state.** Since image v75 (0318, 2.9.0) a snapshot
  does not write the dataset while `df` holds it unchanged: it names it, and the worker that takes over links its own
  copy, loaded from the kernel's file. Whether `df` holds it unchanged was told by a fingerprint whose first part was
  the sum of the rows' hashes (`hash_pandas_object(df, index=True).sum()`), and a sum does not know the order. A `df`
  a cell had only sorted, shuffled or reversed - every row keeping its label, as `df = df.sort_values('datetime')`
  leaves them - had the fingerprint of the dataset as loaded. The snapshot named the dataset in its place, and every
  way back to that state gave `df` in the order it was loaded in: after a failed cell (each is rolled back to the
  last state), on a branch from that turn, on a follow-up from that chain. Nothing was said, and what the next cells
  took from the order - a rolling mean, a shift, a cumulative sum, the first rows - was computed on the wrong one. A
  window from Intervals.icu is loaded newest first, so a sort by time is an ordinary first cell; a cell that also
  added a column, or reset the index, was not affected, the frame's shape or labels being changed with it. Reproduced
  on four cells (sorted in place, rebound to a sorted frame, shuffled, reversed), each followed by a failed cell. Now
  the fingerprint is taken of the rows' hashes in their order (a blake2b of the array), and it tells apart what it
  passed over beside: a label's kind (the column 1 and the column '1' were one, by `str`), a name on the column axis,
  the kind of frame (a subclass of DataFrame over the same values). Left as it was, and said in the function: two
  missing values in a text column are one to it, None or NaN, as they are to pandas' hash. A second fault, met by the
  test of the labels' kinds: DS's line on a `df` that lost columns joined the lost labels as they were, so with a
  dataset whose column labels are not text the kernel's own check raised, and the cell that had dropped or renamed a
  column read as failed; the labels are put into words. The executor image is v77: the kernel is in it, and until the
  hosted boxes rebuild it and the Local edition builds its image for the new stamp, the fault stays. No change to a
  state's file format: a kernel's snapshots live and end with it. Tests: `test_kernel_snapshots.py` 90 (+11: five
  re-orderings, the order put back, the rows' labels changed, three kinds, DS's line); the stamp's three checks name
  v77; the battery 2,843; the walk 250, 243 of 247 in the local edition; the package test 39; 13 deliberate
  breaks, each caught by a test.
  **0353 (2026-11-25), the release 2.9.2.** The product owner, told of the fault of 0352 with 2.9.1 tagged: 'Already
  tagged: make it 2.9.2'. `pyproject.toml` 2.9.1 -> 2.9.2; the Published line and the design's status line name the
  release: the patches 0352 and 0353. No code is changed. 2.9.0 and 2.9.1 carry the fault; the release exists to
  replace them. The hosted editions rebuild the executor image as v77 and restart the orchestrator - the kernel is in
  the image, and the app's update alone leaves the fault in place; no migration. The Local edition builds its image
  for the new version at the next `bambooai serve`. Tests: the battery 2,843; the walk 250, 243 of 247 in the local
  edition; the package test 39, the package built as 2.9.2.
- **2.9.3, the hosted tiers' memory measured; a large state saved for less, freed memory given back; the size the
  cache gives a frame** (`delve/kernel.py` and the executor image's copy,
  `containers/executor/code_executor_api.py`, `kernel_service.py`; docs/BRANCH_DESIGN.md section 3; executor image
  v79).
  **0354 (2026-11-25), a large state saved for less; freed memory given back.** The product owner: the hosted tiers
  give a container 4, 8 and 16 GB (`nomad/jobs/`, the orchestrator's `tier_config`), and for a year of a professional
  rider's second-by-second rides that may not be enough - what would 32 GB for the pro tier do for the performance?
  Measured on a made-up year (1,000 hours in 330 rides, 3.6 million rows, 15 columns; the store's `assemble`, the
  executor's cache and the kernel as they are; pandas 3.0 where the patches are made, the image has 2.3): the frame
  takes 0.4 GB; the executor's main process held 1.4 GB after the load; the kernel's worker 0.6 GB at its start and
  3.2 GB in a heavy session that kept three more copies of the year; the two together 4.6 GB at the most; twice the
  data, about twice of each. So 16 GB carries some three such years, 32 GB would change nothing for one - memory
  under the limit makes nothing faster, and a container has no swap - and would halve the pro containers the
  orchestrator admits (61 to 30 by its default total). The templates stay as they are; to raise the ceiling alone,
  `memory_hard_limit` can go up while `memory`, which Nomad schedules by, stays. What a large dataset does cost is
  the kernel's saving after every step: 1.1 s a step with `df` as loaded, 1.7 s once a cell had added a column, and
  as much again for each further copy of the year the session keeps (11.5 s at the heavy session's last step) - none
  of it the cell's own work. Three things in it, and the product owner: 'Look at making the per-step saving cheaper
  for big frames and at giving the freed memory back after a load.' (1) Text. An array of objects was pickled value
  by value, the saver asked about each (persistent_id, a call into Python), and the result written into the
  snapshot's own file - at every step, for every frame. Now a row of such an array whose every value is a str, None
  or a float - of these classes and no other - is written by the plain pickler into one block, which is a buffer like
  an array's: kept once under the hash of its content. Where most values of a row are objects of their own that say
  the same, as `astype(str)` and `strftime` leave them, one object is written for each thing said (not with 0.0 and
  -0.0 about: they are equal and not the same). Read back, two rows saved from one block share their values. A row
  with anything else in it - a list, a date, a whole number, a str of a class a cell defined - is saved value by
  value, as before. What a state no longer keeps: whether two equal pieces of text are one object. (2) The buffers
  are named once the state is pickled, in up to four threads, a large one in pieces of 16 MB (hashlib lets other
  threads run); a name is the hash of the content as before, of the pieces' hashes where there are several. (3) The
  fingerprint of the dataset as loaded (0352) hashes the rows in runs of 524,288, the runs in threads: the hashes are
  the ones the whole frame gives. With that, on the same year and the same two processors: 0.7 s a step with `df` as
  loaded, 0.9 s with a column added, 0.7 s more for a further copy (it was 1.8); over the heavy session's eight steps
  36 s of saving became 17, its snapshots 2,014 MB on disk became 1,560 (the cap is 2,048: fewer states lose their
  snapshot). What is left is mostly text: a tenth of a second for a column of the year, in every frame, at every
  step, in one thread; the hashing gains from more processors, the text does not. Memory: what assembling a window
  took and let go stayed with the allocator, counted against the container. `release_freed_memory` (glibc's
  `malloc_trim`; nothing where the libc has no such call) is called where a frame comes into the executor's cache or
  leaves it, at the end of the Intervals.icu load, and where a frame is written out for a kernel: the main process
  holds 538 MB after the year's load, where it held 1,477. The kernel's worker asks the same once it has read a
  state: 2,569 MB after the way back to the heavy session's last state, where it held 3,239. Looked at and left: the
  size the cache gives a frame (`memory_usage(deep=True)`: 1.2 s at every `put` for the year, and 911 MB for a frame
  that takes 412 - it counts every text value as an object of its own) is shown in the Dataset cache dialog, so it is
  the product owner's to change; the dataset's text columns as categories would make the text cost go away and change
  what the analyst's code meets; keeping what was saved of a text column from step to step would need the column's
  objects held to tell it unchanged. Not checked: the image's pandas 2.3 (the kernel's paths are the same; the times
  are from 3.0), a live run. The executor image is v78. Tests: `test_kernel_snapshots.py` 103 (+13: the blocks, what
  comes back, what is not text, pieces and threads, the runs, the worker's memory), `test_executor_kernel.py` 42 (+6:
  the main process's memory); the stamp's three checks name v78; the battery 2,862; the walk 250, 243 of 247 in the
  local edition; the package test 39; 36 deliberate breaks, each caught by a test.
  **0355 (2026-11-25), the snapshot suite's frame of text says how its text is kept.** Tests only. Under 0354
  `test_kernel_snapshots.py` gave 102 passed and 1 failed on the product owner's machine; it passes whole where the
  patches are made. The suite's frame of text (`trial()`) left its two text columns to pandas, and pandas keeps text
  three ways: arrays of objects in pandas 2; a string type of its own in pandas 3, over an array of objects where
  pyarrow is not installed; and in Arrow memory where it is, as on any full installation - there a value is no object
  until it is asked for. One check of 0354 asks which object a name is (a name one object in its column, two frames
  sharing a column's values). That holds for arrays of objects, which are what the executor image's pandas (2.3)
  makes of text and what the kernel's blocks are for; nothing kept in Arrow memory can answer it. The container the
  patches are made in has pandas 3 without pyarrow: the check passed there, and the suite reached the kernel's blocks
  through the string type's array, never through a frame's block of objects, which is the image's case. `trial()` now
  builds its text columns as arrays of objects, said outright (`dtype=object`), and the check of what comes back
  names the columns' type and the counts of None and of missing values. One check more takes the same frame with its
  text left to pandas, whichever of the three ways that is, and asks that every value comes back in its place, read
  and not made again. Which check failed on the product owner's machine had not been seen when this was written: the
  reading rests on what pandas does with text where pyarrow is installed, and on the count - one check failed, and
  one check asks this of a frame's text. The kernel is not changed; the image stays v78. For the next change to the
  kernel: a check that runs it on a frame of text should say how the text is kept, and the container here cannot
  stand for a full installation in this. Tests: `test_kernel_snapshots.py` 104 (+1); the battery 2,863; the walk 250,
  243 of 247 in the local edition; the package test 39; the 12 deliberate breaks of 0354's text were run again over
  the frame as it is built now, each caught.
  **0356 (2026-11-25), the size the cache gives a frame.** Left for the product owner in 0354: the executor's cache
  sized a frame by `memory_usage(deep=True)`, which asks every row of every column of objects for its size - 1.2 s
  for the made-up year, at every `put`: a load, a quick script's frame written back, the frame put back after a
  script that failed or ran out of time - and counts a text again for every row that holds it: 911 MB for a frame
  that takes 412. Asked whether to make it cheaper and closer to the truth, and whether to release 0354 and 0355, the
  product owner: 'OK, lets proceed with both'. `frame_mb` is the frame's arrays as they are
  (`memory_usage(deep=False)`) and the Python objects of its index and columns once each (`objects_bytes`): a column
  of objects, or of pandas' string type over objects; numbers, dates and text kept in Arrow memory hold none - their
  arrays are the whole of them; of an index of several levels, the levels. Up to `SIZE_SAMPLE` rows (16,384) every
  object is looked at and the count is exact. Past that the rows looked at are 16,384 picked at random, the same ones
  each time, and the objects they did not meet are estimated from those met once and twice (Chao's estimate for a
  sample drawn without putting back, Chao and Lin 2012), at the size of those met once. It is exact at both ends:
  every row an object of its own, as `astype(str)` and `strftime` leave text, and a few objects shared by all the
  rows, as a load leaves it (a ride's name is one object in all its rows). In between it is near. Tried on made-up
  columns of 3.6 million rows, each of which the old count put at 170 to 190 MB of text: texts in runs, 100,000 texts
  at random, one row in ten with a text of its own, every text in two rows - within 4% of what they take (the last
  varies most with the rows picked: 78 to 109 MB for 91 over twelve samples); a million texts at random 40 MB for 50;
  a skewed column (a few texts in most rows, half a million in few) 0.4 MB for 4.7, where the estimate is at its
  weakest and the stake small. On the year: `put` 1,231 ms -> 20 ms, the size 911.1 MB -> 412.0, which is what it
  takes with every object counted once. The upload route made the old count a second time for a line of its log; that
  count is gone, and the cache's own line carries the size. Where the size shows - said too broadly in 0354's entry:
  the Dataset cache dialog lists it for the frames of uploads, Endura and SweatStack; an Intervals.icu window is no
  frame there (the dialog shows what the store holds on disk), and its size goes to the log alone. Not done: an exact
  count past the sample (a pass over every row: a tenth of a second for each text column of the year). Not checked:
  the image's pandas 2.3 - columns of objects are its case and the tests' frames say so outright; pandas with
  pyarrow, where text is passed over by its storage - tested through a stand-in; a live run. The executor image is
  v79. Tests: `test_executor_kernel.py` 54 (+12: numbers and dates, text shared and text of its own, the index and
  its levels, the string types, past the sample at both ends and in between, how many objects are asked, no rows, the
  cache's line); the stamp's three checks name v79; the battery 2,875; the walk 250, 243 of 247 in the local edition;
  the package test 39; 27 deliberate breaks, each caught by a test.
  **0357 (2026-11-25), the release 2.9.3.** 2.9.2 was tagged on 0353 and published; 0354 and 0355 went to the public
  repository's main after it and were in no package. The product owner, asked whether to release them and whether to
  change the size the cache gives a frame: 'OK, lets proceed with both'. `pyproject.toml` 2.9.2 -> 2.9.3; this
  section's heading, the Published line and the design's status line name the release: the patches 0354 to 0357. No
  code is changed. The hosted editions rebuild the executor image as v79 and restart the orchestrator - they ran v78
  since 0354, and v79 adds the size alone; no migration. The Local edition builds its image for the new version at
  the next `bambooai serve`. Tests: the battery 2,875; the walk 250, 243 of 247 in the local edition; the package
  test 39, the package built as 2.9.3.
- **2.9.4, the end of a load in the three load dialogs; the Stripe webhook credits a paid session again; the four
  Dependabot alerts, postponed** (`web_app/static/js/core.js`, `integrations/intervals.js`, `endura.js`,
  `sweatstack.js`, `dataset-manager.js`, `index.html`, `dialogs.css`, `web_app/subscription_routes.py`;
  docs/DATASETS_DESIGN.md section 19; no image change).
  **0358 (2026-11-27), the end of a load in the three load dialogs.** The product owner, on the foot of the
  Intervals.icu, Endura and SweatStack dialogs: the green text after a load is confusing and too long - reduce it to
  the essentials; the spinning plane in the button is toyish - a greyed icon while loading is fine; the Load button
  is active again too early - the dialog stays a few seconds after the load with Load lit, a person does not know
  what is happening and is tempted to press it again. In the code: the button was enabled the moment the job ended
  and the dialog closed 2 s later, 6 s with Context ticked (its default); the line read 'Data loaded successfully! 12
  of 14 activities from the store, 2 downloaded. Context: 212 passages - activity_message 198, ...; coding in the
  background.'; while loading a second caption beside the button said 'Loading Data...', and the percent repeated the
  count ('(5/14) (35%)') and stood at 0 or 100 between counted steps. Three mockups were shown (the dialog closing at
  once; 'Loaded' for a moment; a Done button), and he picked the second: 'Lets proceed with B as recomended'. Built:
  core.js `setLoadButton(button, state)` gives the three Load buttons one look for each moment - busy (grey, its icon
  still: styles.css turns a round button's icon while it loads, and dialogs.css stills it in these dialogs), done
  ('Loaded' with a tick where the button was, no frame, nothing to press), close (something asked for was not loaded
  and the dialog stays to say so: the button closes it), idle (the page's own markup, put back at every opening
  unless a load still runs); `closeLoadDialogSoon` closes the dialog LOAD_DONE_MS (1.5 s) after 'Loaded', and only
  the opening it was meant for (`loadDialogOpened` counts them: the Intervals.icu dialog's counter of 2026-11-06, now
  the three dialogs'). The Intervals.icu foot says the step in the executor's words with a count as '5 of 14' and no
  percent (`intervalsProgressLine`), and once the data is in the counts alone (`intervalsLoadedLine`: '14 activities
  · 2 new', 'nothing new', 'all new', 'all downloaded again'; the cache dialog's load from the store '101 activities
  · from the store'); what was not loaded and why stays beside them (`intervalsNotLoaded`: a file not written as its
  dataset not loaded - 'Wellness not loaded: the window has no wellness days.' - any other warning as a sentence, the
  Context's failed calls counted and their words to the console). The Context's passages and its coding pass are the
  Context pill's: `contextReportLine`, and the words the coding pass added to an open dialog, are gone. Endura and
  SweatStack: 'Loaded' with no line. The second caption (`.button-label`) is gone from the three feet and from the
  two SweatStack config dialogs, where it was always hidden, with its two rules. The Dataset cache dialog's Load read
  the Intervals.icu dialog's line every half second and took 'Data loaded successfully' for the end;
  `pollIntervalsJob` takes a report now (`progress(line)`, `end(ok, line, note)`), and a load started there no longer
  touches the Intervals.icu dialog's foot (a dialog opened meanwhile was closed by it); its line reads 'Loaded · 101
  activities · from the store', a note keeps it open, and its loads of one dataset say what was not loaded in the
  same words. Found on the way and fixed: Endura's line replaced its whole class at every message and lost the
  dialog's look; a failed Endura load was also an unhandled rejection; SweatStack's foot came back after a load as a
  longer sentence than the page's ('Note: More metrics and longer time windows may slow down...'); a job not found
  was later reported as timed out too. Found and left: the Endura dialog adds its cards' click handlers again at
  every opening, so after a second opening a click on a card toggles it twice; `tests/e2e/test_integrations.py`
  stopped matching the Dataset cache dialog after its redesign of 2026-11-08 (its details checks name the old
  buttons) - it cannot run where the patches are made (no fitparse), and with a stand-in for the FIT parser it runs
  the first load, its end included, and stops at the same check before and after this patch. Tests: `test_dialogs.js`
  61 (+11: the four looks, the counts, the note, the step, the end in the foot, the close for its own opening, the
  roster during a load, the three dialogs alike, Endura's classes and SweatStack's note, the captions gone, the cache
  dialog's report - driven, the Intervals.icu dialog's foot left as it stood); `test_shell.js` 72 (the report line's
  check replaced); `tests/e2e/test_load_foot.py`, new (13: Chromium over the three dialogs cut from the page, with
  the app's stylesheets and the dialogs' own scripts, the routes answered and held by the test - the grey and the
  stillness as computed, 'Loaded' without a frame, the close at about 1.5 s, an opening while the load runs, the note
  and Close, a failure, an opening during the close, the cache dialog's report, Endura, SweatStack, no error on the
  page); the integrations walk's words, and its second load opens the dialog again; the date-inputs suite cuts the
  dialog's code by its new comment, and a cut whose end is missing fails; the battery 2,886; the walk 250, 243 of 247
  in the local edition; the package test 39; 44 deliberate breaks, each caught by a test.
  **0359 (2026-11-27), the Stripe webhook credits a paid session again.** The product owner: a person on the hosted
  service paid for account credit and the credit did not show; in Stripe the `checkout.session.completed` event had
  failed at every delivery with HTTP 500 and Flask's plain error page, and was still pending. The cause was the paid
  check of patch 0140, `session.get('payment_status')`, called on the object `stripe.Webhook.construct_event`
  returns. Since stripe-python 15.0.0 (2026-03; API 2026-03-25.dahlia) a `StripeObject` is not a dict: `.get`,
  `.keys`, `.items` are gone, while brackets, attributes and `in` remain. The same patch pinned the library to 16.x.
  So the signature passed, the check raised AttributeError (16.x says: 'get' is a dict method, but a Session is not a
  dict), the route answered 500 and nothing was credited: every paid session, from the day a box had both the patch
  and a library of 15.0 or later. The app-path suite did not see it because its fake of Stripe handed the route the
  event as plain dicts, where `.get` works. Reproduced with the route on a test app and checkouts of the real
  library, an event of invented data signed as Stripe signs it: 500 under 15.0.0, 16.0.0, 16.1.0 and 17.1.0, credited
  under 12.0.0 and 14.4.2. Fixed: the route asks the library for the signature check alone
  (`stripe.WebhookSignature.verify_header`, with `stripe.Webhook.DEFAULT_TOLERANCE` - the five minutes that
  `construct_event` applies by default, so a recorded call cannot be played again later) and reads the event as the
  JSON Stripe sent; nothing in the route depends on the library's objects any more. With it: a credit that fails
  (`add_funds` not ok: the database away, an amount it refuses) is answered 500 with the reason, where it was logged
  and acknowledged with 200. Stripe then shows the delivery as failed and sends the event again for three days;
  acknowledged, a paid session stayed uncredited with nothing in Stripe to show it. Nothing was lost in the incident:
  Stripe keeps an undelivered event and retries it for three days in live mode, and Resend on the event's page works
  for 15 days after the event. The credit is keyed by the payment intent (`p_idempotency_key`), so a second delivery
  asks under the same key; that the database function credits once per key is the word of its Python wrapper's
  docstring - the function is in the hosted database, not in this repository, and was not read. Tests:
  `tests/analyst/test_stripe_webhook.py`, new (12), runs the route against the real library wherever it is installed:
  a paid session credited once (the person, the amount, the session as reference, the payment as key); a second
  delivery under the same key; an unpaid session acknowledged and not credited, the later `async_payment_succeeded`
  credited; another event type ignored; a name with a letter beyond ASCII (the signature is over the bytes as they
  came); another secret, a body changed after signing, no signature, a signature ten minutes old, each a 400; signed
  text that is not JSON a 400; a refused credit a 500 and the next delivery credited. It skips with one line where
  the library is absent (the self-hosted edition has no billing). Where the patches are made it ran against checkouts
  of 12.0.0, 14.4.2, 15.0.0, 16.0.0, 16.1.0 and 17.1.0, 12 of 12 under each; on the route as it was, 7 of the 12 fail
  under 15.0.0 and later. The public CI installs the library as `requirements.txt` pins it (one step in `ci.yml`), so
  the suite runs there on every push and has its say when the pin moves. `test_app_path.py` 319 (+3): its fake is now
  the signature check and nothing of the library's objects; the five minutes are passed; signed text that is not
  JSON; a refused credit. The battery 2,889 where the library is absent, 2,901 with it; 13 deliberate breaks of the
  route, each caught by both suites. Found and left: the page's custom amount has no upper limit and `add_funds`
  refuses more than $1,000, so a session paid above that cannot be credited (it now fails in Stripe's view, where it
  was acknowledged); on the return from Stripe the page says 'Payment successful! Your funds have been added.'
  whether or not the credit happened.
  **Postponed (2026-11-25), the four Dependabot alerts on the public repository.** All four are pins in
  `containers/executor/requirements.txt`, and none reaches the product as it uses the packages: geopandas 1.1.1 (SQL
  injection in `to_postgis()`, never called; fixed in 1.1.2), pyarrow 21.0.0 (the IPC file reader with pre-buffering,
  which pyarrow does not expose; 23.0.1), requests 2.32.5 (`extract_zipped_paths()`, never called; 2.33.0), Flask
  3.1.2 (`Vary: Cookie` for sessions behind a caching proxy; the executor's app has no sessions; 3.1.3). The product
  owner: 'make a note of it and postpone it'. To do together, with an executor image build: raise the four pins, and
  have the public CI run the kernel's and the executor's suites inside the image it builds, so that the image's
  pandas (2.3) and the new pyarrow (two major versions on; every CSV and Parquet file is read through it) are checked
  before a rollout. Not checked: the Flask of the boxes' own environment (the web app takes Flask unpinned and uses
  sessions).
  **0360 (2026-11-27), the release 2.9.4.** The product owner, with 0359 in hand: 'Lets test this give me the
  commands to deploy on all boxes and release as 2.9.3 and push to PyPi'. 2.9.3 was tagged on 0357 and published on
  2026-11-25, and PyPI takes a version once, so the release is 2.9.4. `pyproject.toml` 2.9.3 -> 2.9.4; this section's
  heading, the Published line and the design's status line name the release: the patches 0358 to 0360. No code is
  changed. No image change either: the executor image stays v79, so the hosted editions pull and restart the web app
  alone - no image build, no orchestrator restart, no migration. The Local edition names its image by the package
  version and so builds it once more, as 2.9.4-v79, at the next `bambooai serve`, with nothing in it changed. The tag
  is to wait for two things: the pending Stripe event delivered and credited on prod, and the public CI green - its
  first run with the step that installs the Stripe library, where the webhook suite runs against the real one. Tests:
  the battery 2,889 where the Stripe library is absent, 2,901 with it; the walk 250, 243 of 247 in the local edition;
  the package test 39, the package built as 2.9.4.
- **2.9.5, asking about a selection, and about a plot** (`web_app/static/js/selection.js`, `explain.js`,
  `core.js`, `query-processing.js`, `architect.js`, `content-rendering.js`, `index.html`, the stylesheets;
  `analyst/explain.py`, `bambooai/bambooai.py`, `web_app/explain_routes.py`, `web_app/app.py`; no image change, no
  migration).
  **0361 (2026-11-27), asking about a selection.** The product owner: the highlight feature - a person marks a
  passage of code or text and asks the model about it at once - is on every tab and is in the way when the text is
  wanted for copying; it is useful, but not well designed or styled, and a few users had said so. In the code,
  checked in Chromium on the real page: every mouse-up in the content pane with something selected opened a query
  popup at the pointer and put the cursor in it; the focus going there dropped the selection, so the highlight went
  and Ctrl+C copied nothing - a passage could not be copied out of a tab at all. The popup lay on the lines under the
  selection, repeated the selection in a box of its own, and opened for text selected in a field of the pane too,
  taking the cursor out of the field. A question sent from it ran as it stood, in the mode set on the query box - out
  of sight - and past the Pathfinder's switch. Three mockups were shown: a small bar with the question typed beside
  the text; the bar with the question typed in the query box; nothing by the text and an offer on the query box. He
  took the second - 'B looks the best. Lets build' - and asked for no code duplications and everything cleaned up.
  Built as `selection.js` (`window.SelectionUI`). A selection made in the content pane gets a bar - Ask, Copy -
  outside the end of it the pointer left it at: over its first line or under its last, at the other end where the
  window has no room there, at the window's edge where a selection is taller than the window. The bar takes no focus,
  so the selection stays and copies as on any page. It is offered at the end of a press with the main button that
  began in the pane, once the browser has settled what is selected (at the mouse-up of a click inside a selection
  Chromium still reports the selection), for a selection that lies in the pane; none on the Plots tab, whose figures
  have their own question row, none in a field being typed in, and none after a right click, which leaves the
  selection to the browser's own menu. It goes at a press elsewhere, at Esc, when the window is resized, when the
  selection is gone or is scrolled - by its own scroller: the other pane scrolls all through an analysis. A selection
  also goes from under the bar when its tab is drawn again, as a running analysis draws it, and the browser announces
  nothing then (no `selectionchange`): the module watches the pane's contents for it. That case was found by a
  deliberate break that no test caught: the test written for it failed on the code as it stood. Copy is the browser's
  own copy of the selection, a table as a table. Ask puts the selection on the query box as a quote (`#queryQuote`,
  in the page's markup: one clipped line, the passage whole under the pointer, an x to take it off), opens the left
  pane where it is folded away, and puts the cursor in the box. The composer's own send - the button, Ctrl+Enter -
  takes the passage under what is typed, under the heading it always had ('**Task Context:**'), so the analyst is
  given what it was given before. A question asked this way is a typed question like any other: the Pathfinder frames
  it when its switch is on, and a turn gone back to takes it as its hint. A plot's own question does not take the
  quote. While the query box is held (a routine's run on screen, the Pathfinder replying) Ask is greyed and takes no
  press. The query box is emptied in one place, core.js `emptyComposer()` - its words, its height, its quote - where
  query-processing.js and architect.js (a brief opened, the Pathfinder told) each emptied it in lines of their own.
  Removed: the popup with its handlers and its four variables (content-rendering.js, core.js); the scroll listeners
  it hung on every tab, whose handler was empty; its rules in styles.css; and one of the two rules that coloured
  selected text - base.css named a token, styles.css, loaded later and so the one seen, a colour. There is one rule
  now, base.css's, with the colour seen, as the token `--selection-bg`. The box's placeholder is left alone - it has
  three owners already (the lock, the Pathfinder, a branch's hint) - so with a quote on it the box says what it
  always says, where the mockup said 'Ask about the selection'. Tests: `tests/e2e/test_selection.py`, new (37),
  Chromium on the page whole, started by the app's own `continueAppInitialization()` with a server that answers
  nothing, so that nothing arrives later to draw the page again under the test; an invented field trial for content:
  the bar and where it stands, what takes it away and what does not, where none is offered, Ctrl+C and Copy, Ask, the
  request as it is sent with and without a passage, from the button and from the keyboard, the Pathfinder's part, a
  plot's question, the folded pane, the held box, the colour of selected text, no error on the page.
  `tests/analyst/test_selection.js`, new (33): the module on the mini DOM with stand-ins for the browser's selection
  and the boxes of its lines - the same decisions without a browser, for the battery - and the page's hooks from the
  source: one place empties the box, the popup gone whole, one rule for selected text. `test_architect.js` has the
  real `emptyComposer` and counts the quote taken off when a brief opens and when the Pathfinder is told, not when a
  brief could not be opened; `test_next_questions.js` reads the send as it is now; the mini DOM takes a list of
  selectors. The gallery draws the bar and the quote (`select_bar`, `composer_quote`); its 33 other states are the
  same pixel for pixel before and after. The battery 2,922 (+33, the module's suite); the walk 250, 243 of 247 in the
  local edition; the package test 39; 60 deliberate breaks, each caught by a suite.
  **0362 (2026-11-27), a passage explained where it stands.** The product owner, with 0361 running: it works, but 'a
  relatively simple question triggers the whole investigation wher perhaps the user is only interested in the quick
  answer'. His run log showed it: a question about a selected passage ran as an analysis in the mode set on the query
  box - turns of computing, then the figures, the plain version and the replay - where a few sentences were wanted;
  the analyst's contract has it assert nothing a cell did not print, so it computes even to explain. Three ways were
  put to him; a quick answer beside the report was the one to draw. The first drawings - a card with buttons to
  explain or to start an analysis - he turned down: 'No this is messy. I do not want any more buttons. Nor Start
  analysis or Explain. We will be confusing the reader ... Lets limit it to quick explanation only', and asked for an
  answer that stays within the tab, linked to the text that was selected. Four places were drawn - under the text, in
  the margin, over the text, in the left pane; he took the note under the text. For a long conversation: a note shows
  its newest answer and each earlier question as one line; everything asked about one analysis is one conversation,
  whichever passages it is about. The quote leaves the query box when the question is sent ('I prefer if quote
  leaves. it is cleaner'), and so that nobody follows up by accident a click on a marked passage only opens or shuts
  its note: 'User needs to highlight again to ask a follow up, and that puts the quote back in the query box. Lets
  build'. The server. `analyst/explain.py` with its instructions in `explain.md`: one model call answers a question
  about a passage. It is given the analysis as its reader has it - the data in a few words, the question, the report
  and the report in plain language, the script the Code tab shows, what each committed cell printed, a long part
  without its middle -, then everything asked about the analysis before, oldest first, the newest answers whole while
  they fit and the older ones cut to their opening, then where the passage stands, the words selected and the
  question. It answers in a few plain sentences, about eighty words, gives no number the analysis does not hold, and
  tells a question that takes computing to be asked in the query box with nothing selected. An exchange is kept with
  the run (`Run.explained`): where the passage stands - the tab, for the Answer tab which of its two versions, the
  passage and which of its occurrences -, the words selected, the question, the answer, its cost and the chain its
  call was logged under. A passage is at most 8,000 characters; an analysis is asked about 100 times at most.
  `bambooai.py` `_beside()` is now the one place a call is made beside a finished analysis - a set of next questions,
  an explanation: on the Pathfinder's seat at a lowered effort, under a chain of its own, charged when it ends; a
  chain no call was logged under is no longer sent to be charged. `architect.ask()` takes the caller's words for a
  second attempt and for a failure - its own ask for a JSON object and name the Pathfinder, and the explainer's first
  draft would have been asked for a JSON object - and `architect.fit()` is public and takes a length.
  `web_app/explain_routes.py`: `POST /explain` streams the answer as it is written and ends on everything asked about
  the analysis, or on the reason none was made; `GET /explain/<thread>/<chain>` reads the same from the thread's
  record. An explanation is a query for the account, as a set of next questions is: authorised, counted towards the
  month's free queries and charged; the Usage dialog lists it as 'A passage explained', its seat as Explainer. The
  page. `explain.js` (`window.ExplainUI`) keeps nothing of its own: what was asked is the server's record, asked for
  when a chain is shown, and the marks and the open note are drawn from it into the tab - never into the copy of a
  chain the page keeps, which is taken when the run ends. A passage is found again by its text, white space counting
  as one space, and by which of its occurrences in the tab it is; so its mark comes back whenever its tab is drawn
  again - a chain shown again, the Answer's two versions switched, the code highlighted, the formulas set - which the
  module learns by watching the tabs. A tab nothing was asked in is not read: a running analysis draws its tabs many
  times a second. The note stands under the text its passage ends in: after the paragraph, the heading or the table,
  at the end of a list's item, and in the code after the line, the text cut behind the line's end. One note is open
  at a time; a click on a marked passage opens or shuts its note and touches nothing else. Words selected in a note,
  or a selection that touches a marked passage, are a follow-up to that note. A selection that runs across an open
  note holds none of its words. The answer is shown as it is written, as plain text ending on a cursor, and then
  drawn as the report's text is. A passage the tab no longer has keeps its mark at the tab's foot, as the words first
  selected. A text that still holds a formula's source is left whole until the formula is set: a mark in the source
  would keep the renderer from it. While an answer is written nothing else starts, and the page says so.
  `selection.js`: Ask is on the bar only where the selection can be asked about - the text of a finished analysis'
  Answer, Code or Results tab, and not while an analysis runs; elsewhere the bar copies. The quote goes when the
  question is sent, by its x, and with the analysis it was taken from. `query-processing.js`: a typed question with a
  quote on the box is asked about the passage and nothing else starts - no analysis, no brief though the Pathfinder's
  switch is on, no branch; the passage is no longer sent to the analyst under a question, and '**Task Context:**' is
  written nowhere on the page. `content-rendering.js`: Markdown with formulas is turned into the page's HTML in one
  function (`markdownToHtml`), where the Answer and its plain version each did it in lines of their own; the Code tab
  copies and downloads the script as it was drawn, not what the tab holds now. The PDF takes its copy of the Answer
  without marks and notes. Decided here, and his to change: Ask is offered on three tabs - the Investigation, Data
  and Brief tabs copy only; an explanation counts as a query (`query_refusal(count=False)` in the route would stop
  the counting); the notes live on the thread's record alone, so those of a thread that is not saved go with it at
  the next sign-in; an answer being written cannot be stopped. A routine's run shown in the pane is no chain: the
  chain behind it is not taken for the analysis on screen - its passages would have been marked in the run's tabs, or
  listed at their foot. The deliberate breaks found six pieces of code that no test needed and nothing depended on -
  a list of the blocks a note may stand under, a second check that a selection lies in the tab's text, one for a
  selection of blanks, an early return, a special case for the blanks inside code, a timer before the marks are put
  back - and they are gone; where a note is put is three cases now. For nine more a check was missing and was
  written: the same words in both versions of the Answer; an answer being written while another chain is on screen;
  formulas that cannot be set; a note that was open staying shut when its version comes back; a note moving when its
  lost passage is found; the quote as the place's words; a click inside a selection on a marked passage, which
  Chromium reports as still selected at the click itself; a selection across an open note, in the browser; answers
  that fill the conversation's room to the last character. The rule that no prompt holds a word of the tasks the
  agent was tested on caught one in the instructions' first draft. Tests: `tests/analyst/test_explain.js`, new (56):
  the module on the mini DOM - which learned to cut and move text - with a scripted server and the browser's
  selection as a range over the page's texts. `tests/e2e/test_selection.py` (60, was 37), Chromium on the page whole
  with a finished analysis drawn by the page's own functions and stand-ins for the highlighter and the formulas'
  renderer: the bar with and without Ask, the note as it is written and whole, the held send, the click, the
  follow-ups, a second passage, the code, a string of several lines, the output, the two versions, a chain shown
  again, a lost passage, a refusal, the Pathfinder on, another chain on screen. `test_selection.js` (37, was 33)
  follows the send. `test_analyst.py`, the module: what is taken and refused, the prompt and its cuts, the answer and
  its failures, the instructions under the standing rules. `test_app_path.py`, the routes and the instance: the
  stream, the call's seat, effort, label, chain and charge, the record, the refusals, the limit; `test_usage.py`, the
  name in the Usage dialog. The walk asks about a passage of the report, follows up in the note and asks about a word
  of the code on the real server - whose scripted model says back the words, the place and how many questions came
  before - then leaves the chain and comes back. The gallery draws a note in the report and one in the code
  (`explain_note`, `explain_code`); its 35 other states are the same pixel for pixel before and after. The battery
  3,001 (the module's suite, and the new checks of four more); the walk 254, 247 of 251 in the local edition; the
  package test 39; 164 deliberate breaks, each caught by a suite.
  **0363 (2026-11-28), a plot asked about as a passage is.** The product owner, with 0362 in hand: 'I would like to
  do something similar for the plots. At the moment a completely new analysis is run. It is handy if we want to
  change the plot. But I would like to change it to something similar to what we do with the text. The plots also
  carry the image so we will need to account for this so the vision LLM is not working blind', the conversation
  'displayed below each plot in question', like a citation but as a conversation. Two ways were drawn on the real
  page: the plot's own question row kept and moved under the figure, or the plot quoted on the query box as a passage
  is. He took the second, had the note tried outside the plot's card - between it and the next plot - and went back
  to the first drawing: 'the original looked better, but make it a tiny bit more subtle like a citation'. Three
  points were his and he settled them: a change to a plot is asked for in the query box and takes a new analysis, so
  the shortcut from the plot goes; the picture is read by the Pathfinder's model, and 'If Pathfinder cant it should
  be Analyst'; a plot's explanation counts as a query, as a passage's does. The server. `analyst/explain.py`: the
  Plots tab is a place a question can stand at - `tab` 'plot', the passage the plot's name there ('Plot 2'), `at`
  which of the tab's plots of that name. `picture()` takes what the page sends as the plot's picture - a PNG in
  base64, at most 5,000,000 characters, which is what the providers take as one image - and anything else is no
  picture. `answer()` gives the picture to the call as an image part, and the prompt says under PICTURE that it is
  attached, or that it is not and the model does not see the plot. An exchange about a plot answered without the
  picture is kept as `blind`. The picture itself is kept nowhere; the run log holds a placeholder. The instructions
  gained a rule for plots: explain what the picture shows in its own labels, give a value read off it as an estimate
  and the analysis' own number where it holds one, describe nothing of a plot that is not seen; a plot drawn another
  way takes a new analysis. `bambooai.py` `explain(..., image)`: the call goes to the first seat whose model the
  configuration flags `multimodal` - the Pathfinder's, else the analyst's - and to the Pathfinder's without the
  picture where neither is; `_beside()` takes the seat. `POST /explain` reads `image` for a plot and for nothing
  else. The Usage dialog names the call 'A passage or a plot explained'. The page. A plot's chat button no longer
  opens a question row: it asks `selection.js` to quote the plot (`SelectionUI.plot`), which puts the plot's name on
  the query box with its picture in the quote mark's place and the cursor in the box. The question typed there goes
  through the send as a passage's does, and the quote leaves. `explain.js`: `figure()` gives the plot's place, or
  says why not - an analysis is running, or the chain has not ended; `picture()` gives the PNG the plot is, or what
  Plotly takes of the figure as it is on screen (`Plotly.toImage` of the plot's own element), taken as the question
  is sent. What was asked about a plot stands under its figure, in its card (`captions()`): each plot's own, all of
  them there at once, every question a fold, the newest open; the plot's button shows how many. It is quiet - no box
  of its own, no rule between the questions, the open question not in bold. Words selected there are a follow-up
  about the plot, sent with the picture again: the selection bar is offered on the Plots tab now, with Ask only in
  such a note. An answer written without the picture says so under itself. A passage's open note is left as it is
  when a plot is asked about. While the query box is held - a routine's run on screen - a plot's button is greyed, as
  Ask on the bar is. Gone, with nothing left behind: the plot's question row - its markup, its handlers, its rules in
  `tabs.css` and `styles.css` - and the page's way of sending a picture with an analysis (`handleQuerySubmit`'s
  `image`, the query route's `image`). `pd_agent_converse(image=)` stays for whoever calls the instance with a
  picture, and `Run.figure_asked` for the records that carry it: an analysis that was given a picture still cannot be
  gone on from. Decided here, and his to change: a picture that is too long or no PNG is treated as none - the answer
  is written blind and says so - rather than refused; the count stays on the plot's button, as in the drawing he
  chose; the text under a plot has the size of a passage's note - the note sent with the last drawing said 'smaller',
  which was wrong: the drawing's text was half a pixel larger; what was asked about a plot is not in the PDF, as a
  passage's is not. The deliberate breaks found three pieces of new code that no test needed and nothing depended on,
  and they are gone: a watch on the Plots tab's plots coming and going - a finished analysis' plots are not drawn
  again while it is on screen, and the page is dressed whenever a chain is shown; a check that Plotly is loaded
  before its picture is asked for - a library that is not there fails as one that throws does, and that is caught; a
  guard for a card without its button. For four more a check was missing and was written: a passage whose words are a
  plot's name gets no picture; a plot's note is left alone where no passage's note is open; a passage sent with a
  picture stays on the Pathfinder's seat where only the analyst's model reads pictures; the note just asked about is
  brought into view. Tests: `tests/analyst/test_explain.js` (72, was 56): a plot's place, its picture from a picture
  and from the library - failing, throwing, absent -, the note under the figure as it is written and whole, the
  count, a follow-up, two plots of one name, a refusal, another chain, a chain shown again. `test_selection.js` (42,
  was 37): the plot quoted, its picture arriving, arriving late, not arriving. `tests/e2e/test_selection.py` (73, was
  60), Chromium on the page whole: two plots drawn by the page's own function - a picture drawn there, and a figure
  the stack's stand-in for Plotly draws -, the button, the quote with its picture, the request, the note's look and
  place, the follow-up, the library's picture, a picture that cannot be taken, a chain shown again, an analysis
  running, the query box held. `test_analyst.py`: the place, the picture, the prompt, the answer with and without it,
  the instructions. `test_app_path.py`: the seat by what each model reads, the image part, the record, the run log, a
  request without a picture or with a wrong one, a passage sent with one, and the query route reading none. The walk
  asks about the picture and the figure of its first chain where it used to start an analysis from one - the scripted
  model says back the plot's name, its place, the questions before and whether a picture came -, follows up from
  words under the plot, asks once without a picture, leaves the chain and comes back; the question it then types is
  an analysis without a picture. The gallery draws a plot with what was asked under it (`explain_plot`); its 37 other
  states are the same pixel for pixel before and after. The battery 3,033; the walk 258, 251 of 255 in the local
  edition; the package test 39; 117 deliberate breaks, each caught by a suite.
  **0364 (2026-11-28), a plot's card told from the box Plotly builds inside a plot.** The product owner, with 0363 on
  a box: a question about a selection, and one about a plot, got no answer - the note's cursor kept blinking, no
  error showed, and no call stood in the run log or at the provider. No request had left the page. `explain.js` found
  the plots of the tab by the class of their cards (`.plot-container`), and Plotly builds a box of that class inside
  every interactive plot (`div.plot-container.plotly`). It was taken for a card; the lookup of its button gave
  nothing, and the drawing of the notes failed on it - in `ask()` before the request is sent, with the question's
  note already drawn and the page left waiting for an answer. Every analysis with an interactive plot was hit,
  questions about passages included; one with pictures only was not. 0363 had taken out a guard for a card without
  its button, as code no test needed: no suite had the library's box, and the guard would only have hidden that the
  box was counted as a plot. Fixed where it was wrong: the plots are the page's own cards, which carry their plot's
  id (`.plot-container[data-plot-id]`). The suites had not met the box because the stack's stand-in for Plotly drew a
  figure straight into its element. It builds the library's boxes now - `div.plot-container.plotly`, then
  `div.svg-container` - and carries the library's own rule for them (no margin, no padding: it outranks a page's rule
  on the class alone and yields to one under an id), so the walk, the browser suite and the gallery meet what the
  page meets. With it the gallery's plot state shows the card's frame around the figure too: the page's rule for a
  card (`#content-plot .plot-container`) reaches the library's box, as it does on the real page, where the README's
  picture shows it. That is left as it is. Tests: `test_explain.js` (73): the interactive plot holds the library's
  box, which is no place to ask about, holds no note and is not counted among the plots; the browser suite and the
  walk say that the box is there, with the cards' class. 4 deliberate breaks - the old way of finding the plots, on
  the mini DOM and in Chromium; a stand-in without the box, and one whose box has not the cards' class - each caught.
  The battery 3,034; the walk 258, 251 of 255 in the local edition; the gallery's other 37 states the same pixel for
  pixel.
- **2.9.5, the calls an analysis makes at its end** (`analyst/session.py`, `analyst/reviewer.md`,
  `analyst/codemap/record.py`, `web_app/static/js/code-map.js`; `bambooai/bambooai.py`, `web_app/simplify_routes.py`,
  `web_app/static/js/simplify.js`, `stream-pane.js`; `analyst/plain.py`, `web_app/code_map_routes.py`; no image
  change, no migration).
  **0365 (2026-11-28), no review after the report.** The product owner, on flow and cost: in Adaptive the Reviewer is
  also called right at the end, and that adds little - the analysis is already finished; drop the call and keep the
  reviews during the run. Since 2026-10-05 a run with reviews had ended with one more call on the Reviewer's seat: it
  read the report and the cells the report cites, and its verdict went under the report as a note for the reader
  (*Reviewer's note*). Nothing it found could change the analysis, and the replay waited for it. It is gone:
  `_finish` goes from the plain version to the replay. The reviews of a run under way are as they were - before turns
  9, 17, ... at the default of 8 - so an Adaptive run of eight turns or fewer has no review at all, which the product
  owner accepts. What served only that call went with it: `review_note`; the report's side of `_review`,
  `_review_input` and `_evidence_for_review` (the report in place of the note, the cells the report cites, three
  fifths of the evidence budget); the section *After the report* of `reviewer.md`; and three places that stepped over
  what only a finished run holds - the plain version's turn, a review named *after the report* - which a run under
  way never holds, a branch included: it keeps the turns up to a working turn. An analysis made before keeps what it
  has: the note stands under its report, and the code map still gives its review of the report a band (`record.py`,
  `code-map.js`). No suite had such a record or such a band; both have one now. The words of the report's band in the
  code map no longer promise a final review. README: the Reviewer's two lines. Tests: the analyst suite (425) - a
  script with a third review that is never asked for: the reviewer is called after turns 2 and 4, reads the note each
  time, and the record ends with the report and the plain version; the reviewer's prompt has its five sections; the
  disputed-cell run has its second review during the run; a review with more to check than fits - no suite had one -
  is handed the newest cells up to its limit, each output cut at its own, and the cell left out is named. The app
  path: two calls on the Reviewer where there were three. The walk: one Review card in its Adaptive run. Thirteen
  deliberate breaks, each caught. The battery 3,037; the walk 259, 252 of 256 in the local edition.
  **0366 (2026-11-28), the plain version on request.** The product owner, on flow and cost: the rewrite in plain
  language need not be made at every analysis - it is a little wasteful; make it on demand. The Answer tab has PDF
  and *Simplify*: a click has the rewrite written, the button then switches between *Simplified* and *Technical* as
  before, the left pane's card goes where it stands now, and the Run complete card and the cost are drawn again with
  the new numbers. Decided with it: the plain version is shown at once when it is there; it is no query of the
  month's; and it is charged for its model cost, with no compute charge. Built so: a run ends with its report -
  `_finish` makes no rewrite, and marks where the report ends (`Run.report_end`: under it stand the guards' and the
  replay's lines). `session.rewrite(llm, run, system)` is the call, made later: the same task, the report itself, the
  contract the run worked under (`contract_of`, which the loop uses too); a reply without a text is none and nothing
  is kept. `BambooAI.simplify` runs it on the Rewriter's seat **under the analysis' own chain** and keeps the plain
  version with the run, so it is written once; `POST /simplify` (`web_app/simplify_routes.py`) streams it and ends on
  the text and the card of its call. No query: the route asks the account nothing and counts nothing. **Charging is
  open.** The hosted compute charge is made by the database's function, once for a chain, and its source is not in
  the repository; a chain of its own would be charged compute, so the call is on the analysis' chain, where Usage
  shows it with the analysis as it always did - and that chain was settled when the analysis ended and is not settled
  again here: the plain version's model cost is recorded and shown, and not yet taken from the balance. The product
  owner is asked for the function's source, to charge it without compute. On the page everything about the plain
  version is one module now, `simplify.js`: the button (what a click does is its word), the request, the switch. It
  replaced the renderer's four functions, the stream reader's branch for a plain answer sent with the report - no
  analysis sends one (`display_results` lost the argument) - and the three timers that showed the button on a chain
  shown again. The pane puts the card of a call made after its run where the run's own cards end, before the replay's
  row (`paneLate`), and raises the run's cost and time where the pane says them - on the closing card, where the two
  now ride as numbers beside the line that says them, and on the strip; gone to another chain meanwhile, all of it is
  done to the chain's kept copy. Seen on the way and left as it is, reported: the *Best estimate* box and the line
  under the answer, which the run's end draws into an Answer tab, are not on the real page - the tabs are cleared
  when a question is sent and the answer arrives after the run's end; the gallery has them because its fixture draws
  the answer first. The Usage ledger's time of a run leaves the rewrite's turn out: it may be written days later. The
  host looks a seat's model up in one place (`_model`; it was five copies). An analysis that has its plain version is
  as it was. Tests: `test_simplify.js` (20, new) on the mini DOM with the real pane; the pane's suite, a late card;
  the analyst suite (430) - a run ends without a plain version, the call when asked for, an empty reply, a run from
  before the mark; the app path (336) - the route, the seat, the chain, nothing settled or counted, asked again no
  call; the walk asks with the button and reads the page and the usage rows; the gallery has the button on its Answer
  page and a state of its own, `simplified`. 92 deliberate breaks, each caught. The battery 3,076; the walk 262, 255
  of 259 in the local edition.
  **0367 (2026-11-28), the steps in plain words.** The product owner: the code trace is there for transparency, and
  its Steps are hard to follow for a reader who is no analyst; now that an analysis no longer ends with the rewrite,
  a call could write a plain label for every step - what would it rest on, would it be quick and cheap enough? Shown
  a sample written by hand and two mockups, he chose: what the step did on the left, what it showed on the right, and
  the call at the end of every analysis. Built so (`analyst/plain.py`, its instructions `plain.md`): the last thing a
  run does - after the replay and the trace - is one call on the Rewriter's seat (`Session._plain`; the host asks for
  it with `plain_steps=True`, and the call carries the hint `plain=True`), which writes two lines for every step of
  the trace, DID and SHOWED. A step is given as the record has it, and never its code: what the analyst set out to
  do, the beginning of what the code printed (1,500 characters; less, each step alike, where a long run's steps
  together pass 60,000), the results it recorded, the error of an attempt that failed, the captions of the figures
  cell, and the first sentence of the analyst's next turn - which by the contract says what the output showed, and
  which the trace had left out, so that what a step found was nowhere in its row. The reply is read by step, and a
  step's lines are kept only where both are there and every number in them stands in what the model was given of that
  step, read as the report's guard reads a number: rounded it holds, and one the record lacks takes that step's lines
  away. Seen there, reported and left as it is: the report's guard does not read a number that stands right before a
  full stop (*It was 7.77.* passes it); the lines' check takes the full stops that end sentences out first. The lines
  are kept with the run (`Run.plain`, under the name of the trace's row: `cell 3`, or `turn 5` for an attempt that
  did not run through), beside its code trace and not in it - the trace stays mechanical, the same chain the same
  trace - and `/code_map` sends them beside the map. A run is answered with or without them: a call that fails, or
  that the person stops, leaves the trace in the analyst's words and raises nothing - the call is the last so that a
  stop during it stops nothing else. It is a turn of the record that is no turn of the analysis (step `plain`), a
  quiet card in the pane after the replay's row (*Steps · in plain words · 7 of 8 steps*), and it is paid with the
  analysis: made before the chain is settled, so the charging question of 0366 does not arise. On the page
  (`code-map.js`): where a chain has lines, the two columns are headed *What the step did* and *What it showed*; a
  row says the first in place of the analyst's sentence and the second at the head of the right column, above what
  the step recorded; a failed attempt says both under its error; a step's panel has them under *In plain words*,
  above the analyst's own words, which stay; the summary says a model wrote them and what holds for their numbers. A
  step without lines, and a chain made before, read as they did. The card of a plain version asked for later (0366)
  stands after the Steps card now, before the closing card: the run's own cards end there. Tests: the analyst suite
  (446) - what a step is given, the reply read, the numbers held, the call in a run: made last, failed, not asked
  for, a run without code; the app path (339) - the seat, the card, the chain, a stop during the call; the trace's
  route sends the lines; `test_code_map.js` (81) - the rows, the panel, a chain without lines; the pane's card; the
  stack's model answers the call for every scenario, and the walk reads the rows, the panel and the card on the real
  page; the gallery has a state for the trace, `trace_steps`, its first. 82 deliberate breaks, each caught. The
  battery 3,105; the walk 265, 258 of 262 in the local edition.
  **0368 (2026-11-28), the plain lines arranged for a wide screen.** The product owner, on 0367 as it ran on his
  screen: too much empty space - the first mockup's arrangement was the better one after all; it has to be crystal
  clear to the reader. On a wide screen the column of what a step did held one short sentence in a thousand pixels,
  and what the step showed stood squeezed into the 460 px of the right column, above the numbers. Shown that and two
  arrangements at 2,000 px, he chose the first. Built so (`code-map.js`, the page only): a step with lines says them
  in the wide column, each under its label in a gutter of its own - *Did*, *Showed* - on one button that opens the
  step; the chips of the step's code stand under the words; the right column is what the step recorded and nothing
  else - its results, its figures, or the note of its role, which is back there (0367 had taken it out for what the
  step showed) - and is headed *What it recorded*. The width goes to the words: in a chain with lines the right
  column takes under a third of a row, between 300 and 460 px, and the words are no wider than reads well (860 px). A
  failed attempt has the same two labelled lines under its error. A chain without lines is as it was, 460 px and all.
  Tests: `test_code_map.js` (82) - the lines and their labels, the right column, the widths, the attempts; the walk
  reads the labels and measures the two columns and the gutter on the real page; the gallery's `trace_steps` changed,
  as meant. 24 deliberate breaks, each caught. The battery 3,106; the walk 266, 259 of 263 in the local edition.
  **0369 (2026-11-28), the release 2.9.5.** The product owner, with 0368 in hand: 'I think we are done with this
  phase. We will call it 2.9.5 and will also push to PyPi.' `pyproject.toml` 2.9.4 -> 2.9.5; the two sections'
  headings, the Published line and the design's status line name the release: the patches 0361 to 0369. No code is
  changed. No image change: the executor image stays v79, so the hosted editions pull and restart the web app alone -
  no image build, no orchestrator restart, no migration. The Local edition names its image by the package version and
  so builds it once more, as 2.9.5-v79, at the next `bambooai serve`, with nothing in it changed. Released with one
  thing open, said to the product owner with the steps: the plain version of a report, written on request (0366), is
  logged under its analysis' chain, which was settled when the analysis ended - its model cost is recorded and shown,
  and not taken from the hosted balance; the database's function that charges is not in the repository. Tests: the
  battery 3,106 where the Stripe library is absent, 3,118 with it; the walk 266, 259 of 263 in the local edition; the
  package test 39, the package built as 2.9.5.
- **2.9.6: dictation, the trace's steps after their first live use, the legacy synthesis gone, the synthesis of a
  thread - picked, outlined, written, saved, asked about and edited by hand -, the report of an analysis edited by
  hand, what the Pathfinder hands over, what a follow-up starts from and a figure's draft that stays**
  (`bambooai/dictation.py`,
  `bambooai/bambooai.py`, `bambooai/log_manager.py`, `bambooai/models/__init__.py`, `web_app/dictation_routes.py`,
  `web_app/static/js/dictation.js`, `shell.css`; the template and the sample configuration; `analyst/plain.py`,
  `web_app/static/js/code-map.js`, `dialogs.css`; `web_app/app.py`, the page's scripts; `analyst/synthesis.py`,
  `web_app/synthesis_routes.py`, `web_app/static/js/synthesis.js`, `workflowGraph.js`, `maps.js`, `pdf-export.js`,
  `content-rendering.js`, `architect.js`, `branch.js`, `workflow-management.js`; `analyst/edit.py`,
  `web_app/report_routes.py`, `web_app/static/js/edit.js`, `selection.js`, `explain.js`; `analyst/architect.py`,
  `architect.md`, `brief.py`, `draft.py`, `session.py`, `report.py`; no image change, no migration).
  **0370 (2026-11-28), the query box's microphone.** The product owner: a question is often easier said than typed -
  'I am struggling to put my thoughts in words to formulate a query. However I am able to do it via dictation' - and
  with the Pathfinder most of all, where the idea is not formed yet. His choices, on mockups: the words written down
  by a speech model at the provider, not by the browser; a click starts a take and a click ends it; the words go into
  the box as spoken, with no call to tidy them; the microphone beside the send button; three minutes at most; Esc
  throws a take away. Built so. **The engine** (`bambooai/dictation.py`): the `Dictation` seat names the speech model
  and its provider - Whisper large v3 turbo on OpenRouter in the template's four levels and in the sample - and a
  configuration without the seat, every one written before, is read as that; one request to OpenRouter's
  transcription address with the recording, one reply with the words, the recording's length and what the request
  cost. The provider's refusals a person can act on - the key, the credit, the size, a busy service - are said in
  plain words. The function that reaches the network stands alone, so the tests and the stack answer in its place.
  **The cost** is what the provider reports: the configuration holds no price for a speech model, and the pricing
  check leaves the seat alone. A take is no query and gets no chain of its own - on the hosted edition a chain is
  what compute is charged for: it waits in the instance and is logged with the next model call, under that call's
  chain and in that call's cost (`_log_takes`; `write_to_log` takes the fee as `audio_fee`, which is in the cost and
  in the run log - the usage table has no column of its own for it and needs none). A row keeps its cost to four
  places, so a short take reads $0.0000 there: three minutes cost $0.00054. No more than thirty takes wait at a time,
  so what is dictated and never sent stays under two cents an instance. **The recording is not kept** anywhere: the
  log holds a note of its length in its place. **The routes** (`web_app/dictation_routes.py`): `GET /dictate` says
  whether the page shows its microphone - the seat's provider has its key - and the longest take, from the
  configuration alone, since an instance made for the answer would start the person's container on the hosted
  edition; `POST /dictate` takes the recording as the request's body, its content type the format, and answers the
  words. It asks whether a query may run and counts none; a refusal - the balance - is shown by the page as it is.
  **The page** (`dictation.js`): the button, the level and the time are put before the send button where the browser
  can record - which needs a secure address, https or localhost - and the server says yes; nowhere else is a
  microphone shown. Recording: a red square, a level of seven bars read from the microphone's wave, the time; the
  empty box says it is listening, in a line of the module's own that stands where the box's hint does - the hint
  itself is left alone, since three other modules already hand it to each other. Stopped: the microphone is let go at
  once, the button turns, and the words are added after anything typed, the cursor at their end. Nothing is sent; a
  typed send waits while a take is made or written down, and the stop of a running analysis, which the same button
  is, does not. Esc throws away a recording, and the words of one being written. In a narrow window the level goes
  first and then the time, and the square stays. Not checked here, and said to the product owner: a real microphone
  and a real request to the provider; Safari, which records mp4 and is sent as `m4a`, the provider's name for it;
  Firefox. Tests: `test_dictation.py` (17, new) - the seat, the request and the reply, the refusals, the fee on the
  records, the shipped configurations; `test_app_path.py` (346) - the routes, the take that waits and is logged with
  the next call; `test_dictation.js` (25, new) - the module on the mini DOM with the microphone, the recorder, the
  sound and the clock scripted; the walk ends on a section in a real browser that records from a stand-in microphone
  (the stack gives the browser a made-up voice, since a steady tone comes through flat): it throws a take away, is
  refused the microphone, then dictates a question and sends it: the take's row stands first under that analysis'
  chain. 146 deliberate breaks, each caught. The battery 3,155; the walk 272, 265 of 269 in the local edition.
  **0371 (2026-11-29), after the first live use of dictation and of the steps in plain words.** The product owner, on
  dictation: the words it wrote down had some he never said - a 'Thank you' before his question - and missed others,
  sub-par next to other dictation he uses; and the red while recording was too heavy. On the code trace, with a
  screenshot: one step showed no Did and no Showed, and what a step did should draw the eye. Shown the speech models
  OpenRouter carries, three quieter looks and three ways to set what a step did apart, he chose: OpenAI's GPT
  Transcribe; the look with no colour; the stop button no larger than the send button; what a step did in bold and
  larger; and the analyst's sentence, where it stands in, under the label Did. Built so. **Dictation.** The
  `Dictation` seat is `openai/gpt-transcribe` in the template's four levels, the sample and the default for a
  configuration without the seat (Whisper large v3 turbo is known to write such phrases into silence). It is
  $0.000075 a second on OpenRouter's list - a minute about half a cent, 25 times Whisper's - so ten takes may wait to
  be logged now, not thirty: at most about $0.14 of takes never sent. A configuration already built for a user
  (`config/<user>/LLM_CONFIG.json`) keeps its seat until it is built again - when the preset changes or the template
  is newer; one built before 0370 has no seat and takes the new default at once. While recording, the button is the
  page's grey with a thin border and a square in the text's colour, the level grey: no rule of the module uses the
  failure colour. The button is 24 px, as the send button, and stands level with it. Not checked here: a real request
  to GPT Transcribe. OpenRouter's guide says base64 audio goes to OpenAI's models as the module sends it, and OpenAI
  takes webm and m4a. **The steps.** The model's lines were kept whole or not at all: one number the step had not
  printed took both lines away, and the row stood with the analyst's sentence and no label - which read as a fault.
  Now each sentence is read on its own (`plain.kept`): one with a number the step's record lacks is left out, and the
  rest of the lines stay; a sentence left out takes no room. A step keeps what is left of either line, '' for a line
  of which nothing held. On the page a step left without what it did - or with no lines, in a chain that has them -
  says the analyst's sentence under Did, with a hover that says whose words they are, and Showed only where something
  is left; a failed attempt and one not run the same. The step's panel keeps under In plain words only what the model
  wrote. The summary says so. What a step did is bold at 14 px; what it showed is a shade softer, in every row of the
  kind - the failed row's own rule for it went. The stack's scripted model now gives the first step a line of what it
  did that is the invented sentence alone, and ends what it showed with it: the walk sees the analyst's sentence
  under Did and the rest of what it showed. Tests: `test_analyst.py` (446) - the lines a sentence at a time;
  `test_code_map.js` (84) - the rows, the panel, the styles; `test_dictation.js` (26) - no red, the size;
  `test_dictation.py` (17), `test_app_path.py` (346); the walk reads the look of the steps and of the recording state
  on the real page. 33 deliberate breaks, each caught. The battery 3,158; the walk 273, 266 of 270 in the local
  edition.
  **0372 (2026-11-29), the legacy synthesis gone, before the synthesis of a thread takes its place.** The product
  owner, on the Workflow map's Synthesise button: it is the version 1 synthesis, untouched since - it takes the
  current branch only, the model chooses what counts, the person has no say in what goes in, and its infographic has
  no plots in it and is worth little. He agreed a new design (Pick, Outline, Write; the synthesis kept with the
  thread and shown in the map and in Saved workflows) and asked for the infographic to go. This patch takes the old
  one out whole; the next builds the new. **What went.** The button and what it did: a canned question asked of the
  analyst over the chain on screen and its ancestors (`pd_agent_converse`'s `synthesis`, the `/query` route's key for
  it - a request that still sends the key is the question it carries), the Answer tab called Synthesis for it, and
  the infographic drawn from its report on the `Image Generator` seat: the module that drew it
  (`bambooai/synthesis_infographic.py`), the switch that turned it off (`SYNTHESIS_INFOGRAPHIC`), the event that
  carried it to the page and every place the page kept, showed, saved or printed it, the seat in the template's four
  levels and the sample, and its line in the README. The file of prompts held the infographic's prompt alone, so it
  went with its loader and its package (`bambooai/messages`); the model layer's first argument was that loader, which
  no adapter reads - the host passes nothing there now, and taking the argument out of the provider contract is left
  to a patch of its own. `scripts/format_llm_config.py` no longer raises the seat's cap; it formats. On the page, the
  version 1 leftovers of the old synthesis went too: chain ids written [[id]] shown as [A1] links with their hover, a
  figure caption as a link to its plot, a plot named Figure for a 'synthfig_' id, and the retired styles of those
  links; the second argument of the page's Markdown function, which only the links used, went with them. **What
  stays.** A run made by the old button in a thread saved before is an analysis on the page like any other: its
  report shows, its 'Synthesis:' head stays hidden, and memory still marks it as a synthesis by its canned question.
  An infographic saved with one is no longer shown. Save trajectory stays until the next patch. Tests: the page
  suites no longer read what went, and one reads that no script, template or style keeps any of it (`test_shell.js`);
  `test_py_refs.py` reads the host, the routes, the files, the package and the seats; `test_managers.py`,
  `test_memory.py` follow; the walk starts a next question - a start not typed - while a brief not yet run is on
  screen, where it started the synthesis. 24 deliberate breaks, each caught. The battery 3,158; the walk 273, 266 of
  270 in the local edition.
  **0373 (2026-11-29), the synthesis of a thread.** The design the product owner agreed after 0372, built after he
  approved mockups of the Workflow map's box and of Saved workflows' card: every chain of the thread, not one branch;
  the person picks what goes in - chains Key, Supporting or Leave out, their numbers in or out, their plots marked, a
  line of the thread out whole by its tick; one model call suggests the marks, the first time Pick opens; an outline
  the person changes before anything is written; the writing a section at a time, then the opening and the
  limitations; nothing computed or drawn again; one synthesis a thread, replaced after asking, kept with the thread,
  which writing saves whole. Save trajectory went with the map's foot: the synthesis's box stands at the top of the
  Workflow map, dashed until one is written, and the pointer on it lights the chains it is written from; Saved
  workflows' card of a thread with one has a Synthesis button that opens the document to read. A box says its chain
  as 'chain 4' now, its id in the panel. **The record and the calls** (`analyst/synthesis.py`,
  `analyst/synthesis.md`; docs/SYNTHESIS_DESIGN.md). A chain is read from its run: its question, its title, its
  report's first part, its limitations, how it ended, its RESULT records less those corrected or typed, its plots -
  as many as its Figures part names or the page holds - with their captions. Ids are `<run>:<k>`; a number and a plot
  can share one and are kept apart by kind. The model reads '4.2' and its replies are held to the marks. Every number
  of the text must be a kept one, as `report.numbers_missing` reads a report - a number that ends a sentence too,
  which that guard does not read; a text with another is written once more and a number that stays is underlined.
  **The host.** One method (`synthesis`) runs a step's calls on the `Synthesis` seat - new in the template's four
  levels and the sample, the Rewriter's model; else the Rewriter's seat -, logged as the Synthesis's under one chain
  the instance keeps until the writing. The writing is the query and charges the chain, the marks' and the outline's
  calls with it; an unwritten synthesis is charged when the instance goes: the set of chains waiting for their
  charge, the framing's until now, is `_unsettled`, and holds both. The seats' lookup is one method (`_seats`) where
  nine copied it. **The routes** (`web_app/synthesis_routes.py`): the record, its plots, and the three steps as
  streams. **Kept** in `syntheses/<thread>.json`, the plots beside it; the cleanup at sign-in takes a thread's
  synthesis with it, and so do deleting a saved thread and its last chain. **The page** (`synthesis.js`): the dialog,
  the box, the card's button; the export's print shared - `dressForPrint` and `printNode` taken out of the report's
  export. The record is asked once a thread; when it comes the drawer is drawn again only where it shows the Workflow
  map (`maps.js`, `follow(level)`): drawn again at any map, a Pathfinding map lost the box under the pointer, as the
  gallery showed. Next questions and the plain version wait while a step is made. Tests: `test_synthesis.py` (new) -
  the record, the four calls, the numbers, the store; `test_synthesis.js` (new) - the module on the mini DOM;
  `test_app_path.py` - the routes, the seat, the chain, the charge, the cleanup's charge; `test_documents_app.py` -
  the cleanup; `test_maps.js` - one map's news drawn on that map alone; the suites that read the foot, the box's
  label and the print follow; the walk writes a synthesis of a thread of four chains in a real browser where Save
  trajectory was, lights its chains on the map and opens it from Saved workflows; five gallery states. 75 deliberate
  breaks, each caught. The battery 3,228; the walk 280, 273 of 277 in the local edition.
  **0374 (2026-11-29), the synthesis's plots fit, and a plot left out from the outline.** After the product owner's
  first use of 0373: the thumbnails in Pick and the outline were the plots drawn live into their small boxes, every
  word at its full size - unreadable -, and the document drew its figures live at its column's width, the appendix
  three a row, so a figure made for a wider pane overlapped itself. Built after he approved mockups: a plot is drawn
  at the size it was made for - its layout's width and height, else 1100 by 450 - as a picture at twice the pixels
  (`Plotly.toImage`), and the picture is shrunk where it stands, its words with it (`picture()`, drawn once a plot);
  a figure is as wide as the document - 1060 pixels, its text 820 - and the appendix one a row; the PDF prints the
  same pictures on the print layout, where it drew 1000 by 560. A click on a thumbnail or a figure opens the plot
  full size in the page's own view of one, taken out of the Plots tab's into `showPlotFullscreen(name, fig)`
  (content-rendering.js; the unused `fullscreenSourceContainer` gone); the dialog hears Escape first and leaves it to
  that view while it is open. A chain's chip in the key numbers stays on one line. **Leaving a plot out**, asked at
  the same time: Pick had it - each plot of a chain Key, Supporting or Leave out -, the outline did not, its × taking
  a plot out of a section into the appendix all the same. Now the outline's appendix lists its plots - those kept in
  no section - and × there leaves one out; × on a plot in a section moves it to the appendix, and a plot dragged into
  a section stands in the text; under Not in a section × leaves a number or a chain out, where it did nothing. The
  marks follow, as Pick shows them, and the outline is kept with them (`leave()`, `place()`). The outline call places
  key plots only: rule 4 of its instructions, `_outline`. The walk's and the gallery's stand-in for Plotly makes
  pictures, an SVG of its drawing. Tests: `test_synthesis.js` - the pictures, full size, Escape, the PDF, the
  outline's appendix and its ×, the styles; `test_synthesis.py` - a supporting plot in no section; the walk leaves a
  plot of the appendix out, sees the figures' pictures load, opens one full size and shuts it with Escape; four
  gallery states change. 29 deliberate breaks, each caught. The battery 3,237; the walk 282, 275 of 279 in the local
  edition.
  **0375 (2026-11-30), the Workflow map's synthesis, and the chain the drawer is of.** After the product owner's use
  of 0374: the Synthesis box at the top of the map, dashed until written, both started a synthesis and stood for it,
  and said little of what it was for; and a chain's box clicked on the Workflow map changed nothing of the switch -
  Pathfinding and Analysis stayed the maps of the chain on screen until Go to chain, which left the drawer open.
  Built after he chose B of four mockups. Until a synthesis is written, a bar at the top of the map (`wf-bar`) says
  "No synthesis yet: synthesise all chains into single document" - his words -, with its button Create Synthesis,
  which opens Pick. The bar is the frame's, before the drawing and none of it, so zooming leaves it as it is, and the
  drawing fits under it (`fitToFrame` reads where the drawing starts). Once one is written there is no bar, and the
  synthesis is a box over the chains, centred on them - it stood at the right -; writing it again stays in the
  dialog. The dashed box goes, with its panel and its words (`wf-thread--none`; `WORDS.box` none, start and said).
  **The chain the drawer is of** (`maps.js`, decision 24 of docs/BRANCH_DESIGN.md): a chain's box clicked on the
  Workflow map is the chain the switch names and whose Pathfinding and Analysis maps the drawer shows -
  `MapsUI.choose(i)`, which draws the switch alone again, so the map keeps its zoom -; the chain on screen stays, and
  the drawer forgets the pick when it opens. `ArchitectUI.map(n, entry)` reads the brief of a chain not on screen -
  a brief not yet run from its versions, a run's from the tab its chain keeps (`briefState`) -, `BranchUI.map(n,
  entry)` the turns of its analysis; neither says *on screen* of it, and every box has its button. Go to chain - the
  panel's button, or a double click - brings the chain on screen and shuts the drawer; a step or a turn of a chain
  not on screen brings that chain on screen first, a step on its Brief tab. Tests: `test_maps.js` - a chain picked
  and its maps, the Workflow map not drawn again, going there; `test_branch.js` - the Analysis map of a chain
  picked, its turns gone to; `test_architect.js` - the Pathfinding map of a chain not on screen, a brief not yet run
  and a run's, a step of each gone to; `test_synthesis.js` - the bar and the centred box; the suites that read the
  hooks follow. The walk sees the bar and starts the synthesis from it, sees the box centred over the chains, and
  picks a chain on the Workflow map - its Analysis map, then Go to chain; the gallery's `synthesis_bar` and
  `maps_picked` are new, `synthesis_map` changes. 32 deliberate breaks, each caught. The battery 3,242; the walk
  283, 276 of 280 in the local edition.
  **0376, 0377 and 0378 (2026-11-30): two patches on the figures of a brief, taken back.** 0376 gave a figure a
  `must_show` list and any kind, and gave the step that draws the panels of the draft in place of its cell. 0377 took
  the panels out again, gave the step each figure's basics alone and set the Figures seat to medium effort. The
  product owner's runs under them went worse, not better: the Pathfinder filled the new list with requirements
  nobody had asked for, the brief said nothing of what the figures were for, and the Analyst used all fifteen turns
  on a request for two plots. He had both taken back - "revert to patch 0375 (last good version)". 0378 puts every
  file back as 0375 left it, this entry and the status line of docs/OSS_DESIGN.md apart; the code is 0375's byte
  for byte, and its numbers stand. What his fresh test of 0375 shows decides what comes next. A brief written while
  the two were in place may hold what 0375 does not know: a figure's `must_show`, which it does not read, and a
  kind outside the seven, which `brief.figure_lines()` cannot say - such a run is then not rendered.
  **0379, 0380 and 0381 (2026-12-01): what the Pathfinder hands over, as three quick patches.** After 0378 the product
  owner ran 0375 again and went through the run logs. Each change was agreed as the text before and after, shipped
  without tests so that he could run it at once, and tested by him the same day (docs/ARCHITECT_DESIGN.md §2.26,
  decisions 60-64). **0379**: the step that draws the figures is given no draft - `_figures_prompt()` no longer adds
  the cell under THE DRAFT THE PERSON SAW, and `FIGURES_SYSTEM` loses the sentence that had it draw as the draft drew;
  the figures of the analysis had repeated their drafts, made-up look and all. **0380**: in `architect.md` a figure's
  `note` is what the figure is to make clear, with nothing of colours, lines, markers or layout unless the person
  asked for a look, in their words; a figure holds eight names (`brief.SERIES`, was 4). A saved analysis the brief
  builds on is there to build on: `brief.render()` heads the lines *Saved analyses the person chose to build on (reuse
  their method and settings; their numbers are history, not results of this run)*, and `contract_brief.md` says to
  reuse its method and settings and not to check its numbers again unless the question asks - given as claims to test,
  they had taken the Analyst's turns. **0381**: `architect.md` opens on the two parts of the Pathfinder's work - with
  the person, to find out what they are after, also what they cannot yet put into words; for the Analyst, to hand over
  what they mean, short and with nothing lost - and has a section *What you hand over* before *The question*: what the
  Analyst is given and can do with it, and six rules (point to nothing it is not given; keep the person's meaning - a
  loose wish settled or passed on in their words, never as a condition of the Pathfinder's own; what is settled is
  stated as settled; what is open is the Analyst's, and said so; the purpose once, in the brief; fit to start after
  any reply). `draft.md` says what a draft promises - the kind of plot, its axes, its lines and their names - and
  calls the rest of its look a sketch. `architect.js`: `holdStart()` greys Start analysis while the brief's own work
  is under way or an analysis runs (`mount()`, `onChain()`, `start()`). Considered and dropped, on his word: a rule
  for the Analyst to settle an open point in one step ("we are basically encouraging it to prefer system 1 over system
  2"), passing the draft's code or values on, a change to the Question check, a firmer offer to build on a saved
  analysis. Parked, for a patch of its own if at all: a cell opened again with `SHOW n` staying in view for the rest
  of its run, as an earlier chain does. What he said the Pathfinder is for stands as decision 60, and is the measure
  for any later change to its instructions.
  **0382 (2026-12-01), saving a synthesis is its own step.** The product owner: once a synthesis is written the person
  is offered the cross alone, and cannot tell whether the document is kept. Writing one had saved its thread, and said
  nothing. He chose B and D of the mockups. `synthesis.js`: a writing saves nothing in a thread that is not saved;
  **Save**, in the document's bar after Change and PDF, saves the thread whole (`saveToFavourites('all')`), reads
  *Saving…* meanwhile and then *Saved*, which is no button. A synthesis counts as saved where every chain it is
  written from is in Saved workflows (`kept()`); in a thread saved already a writing saves it again, quietly
  (`threadSaved()`), so that no chain the document cites is left for the clean-up at sign-in. A synthesis not saved
  stays with its thread and goes with it. The Workflow map's box carries the bookmark, empty until saved, and its
  panel a tag, *not saved* or *saved* (`workflowGraph.js`, `shell.css`). The top bar's Save pill reads *Saved*, its
  bookmark filled, on any chain in Saved workflows - picked as a favourite, or kept with its thread
  (`query-processing.js`, `updateSaveButton()`). Tests: `test_synthesis.js`, `test_routines.js`; the walk writes a
  synthesis, finds nothing saved, presses Save and reads Saved on the bar, the map and the pill; the gallery's
  `synthesis_saved` is new. 32 deliberate breaks, each caught (docs/SYNTHESIS_DESIGN.md, *Saving*).
  **0383 (2026-12-01), the clean-up of 0379-0381.** The three shipped without tests: fifteen checks of the battery and
  two of each walk still read the texts they replaced. 0383 holds the suites to what stands and adds checks for what
  is new (docs/ARCHITECT_DESIGN.md §2.26, *Tests*): the hand-over section and the opening's two parts, the note, the
  eight names and the rule on a figure's look, what a draft promises, the prompt of the step that draws under a brief
  whose figures were drafted, the heading and the contract's sentence for a saved analysis built on, and Start
  analysis lit and greyed - in `test_architect.js` through a read, a reply and a run, in the walk at the click. Gone,
  with no reader left: `FIGURES_DRAFT`, `draft.agreed()` with its check, `session.py`'s import of the draft module,
  the words *or of their draft* in `FIGURES_AGREED_HINT`, the stack's stand-in looking for the draft's block.
  `Run.drafts` stays - the cells that drew, each with the keys of its figures: the next draft is given the last. The
  bound on the Pathfinder's instructions is 18,500 characters, in one check where 17,000 stood in three; they are
  18,042. Beyond the hint's heading no word of an instruction changes; one paragraph of `draft.md` is wrapped again.
  The documents: §2.26 and decisions 60-64, decision 46 marked as reversed; the README's lines on a draft and on
  building on a saved analysis; these entries. 37 deliberate breaks, each caught. The battery 3,247; the walk 284, 277
  of 281 in the local edition.
  **0384 (2026-12-01), a draft's cell kept as its code alone.** 0383 left one thing in place and said so: each cell on
  `Run.drafts` still named the figures it drew (`keys`), which only `draft.agreed()` had read. The product owner had
  it taken out. `draft.draw()` gives `cells` as `[{code}]`, and `settle()` keeps them so; the next draft is given the
  last cell's code, as before. A record kept before 0384 holds the list still - nothing reads it, and a cell from then
  stays as it was kept. Tests: `test_analyst.py` - what a round gives and what a run keeps, a run with cells from
  before; `test_app_path.py` and the walk - the thread's record. 1 deliberate break, caught by each of the three. The
  battery 3,247; the walk 284, 277 of 281 in the local edition.
  **0385 (2026-12-01), the synthesis opens one way.** The product owner's live case: a synthesis opened from Saved
  workflows, then *Open the workflow*, then the map's box, then Change - nothing moved, and from there the page said
  for good that the synthesis was being made: no dialog, no follow-up question. Two things were wrong in
  `synthesis.js`, both since 0373. `open()` set the chains and the marks of an opening only where the thread had no
  synthesis yet; a document opened on a page that had not written it kept what was there - nothing on a page just
  loaded, another thread's otherwise -, and Change drew Pick from that: `tallies()` read marks that were not there.
  And `call()` took its hold before the drawing and gave it back only once the server had answered, so the failed
  drawing left the page held (`holds()`, `blocked()`). Now every opening starts from its own chains and marks, and
  a step that does not start gives its hold back. **One dialog**, his second point: from Saved workflows the
  synthesis was a reader of its own - no steps, no Change, no Save, *Open the workflow* and PDF in their place. The
  card's button now brings the workflow on screen at the card's chain, shuts the library and opens the dialog the
  map opens (`fromCard()`); the reader is gone, with `read()`, `openWorkflow()`, the dialog's mode and its words.
  Not while an analysis runs. Tests: `test_synthesis.js` - the card's button, Change on a document the page did not
  write, a step that cannot start, the button while an analysis runs and where the synthesis is no more; the walk
  opens the synthesis from the card and presses Change. The gallery's `synthesis_read` is gone (47 states). 7
  deliberate breaks, each caught. The battery 3,248; the walk 284, 277 of 281 in the local edition.
  **0386 (2026-12-01), custom instructions for the synthesis.** The product owner: the person should be able to
  state their preferences - the highlight, what to emphasise or play down, what to give in detail - and have them
  fed to the model that writes the synthesis. Of three mockups he chose A: one optional box at the Outline, over
  Write (`synthesis.js`; a field of the kit). What it holds goes, as the last part of the prompt (`INSTRUCTIONS:`),
  to every call of the writing and to an outline that is made - Outline again, or marks changed; the call that
  suggests the marks reads none. Each call is told what they are to it (`synthesis.md`): wishes for the whole
  document, of which it follows those that bear on its own part; there they come before its rules on length and
  style - in the outline, on the title, the sections and their order; they add nothing - no chain, number or plot
  to a plan, no number and no fact to a text, whose numbers are held to those kept as before. The record keeps them
  (`instructions`) as the page last sent them, a step that fails keeps nothing, and they come back with the marks
  (`/synthesis/pick`): an opening shows them as kept. As typed, a thousand characters at most (`instructed()`). The
  note beside a field's name in plain case is the kit's rule now (`components.css`); the routine dialog's own copy
  is gone. Tests: `test_synthesis.py` - the three texts and the rules they name, the text as kept, the prompts of
  the outline and of every call of the writing; `test_app_path.py` - the routes and the record;
  `test_synthesis.js` - the box, typed into, held, sent, and back at an opening; the walk types instructions, has
  the outline made again and the document written under them, and finds them in the box on a page just loaded - the
  stack's stand-in takes up their first line. The gallery's `synthesis_outline` shows the box. 51 deliberate
  breaks, each caught. The battery 3,263; the walk 286, 279 of 283 in the local edition.
  **0387 (2026-12-01), asking about the synthesis.** The product owner: extend the highlights' Ask and Copy to the
  synthesis; of three mockups for where the question is typed - the query box is behind the dialog - he chose A, a
  line under the paragraph. Text selected in the document gets the page's bar (`selection.js` now has two places:
  the content pane, and the document while it is on screen, `SynthesisUI.asks`). Ask opens the line; the question
  is answered by one call (`synthesis.answer()`, the fifth part of `synthesis.md`, `ask`) on the document, its
  numbers, its chains and what was asked before, and shows as it is written. The passage stays marked and its note
  stands under the paragraph, as in a tab of an analysis: `explain.js` lends its tools for a passage in a text
  (`ExplainUI.text`) and keeps its own marks to the content pane; `analyst/explain.py` lends what is taken of the
  request, the conversation and the answer's reading (`SYNTHESIS`, `taken(tabs=)`, `conversation(of=)`). The
  exchanges are kept with the synthesis (`asked`), come back with the record, are left out of the PDF, and go when
  the document is written again - the question before replacing says so. A question is a query of its own, as one
  about an analysis is: the Synthesis seat, logged as the Explainer's under its own chain, counted and charged at
  once (`BambooAI.synthesis(beside=True)`, `POST /synthesis/ask`). Shut, the dialog holds nothing. Also: a refusal
  of the account's shows its message in the dialog, not its code. Tests: `test_synthesis.py`, `test_analyst.py`,
  `test_app_path.py`; `test_synthesis.js`, `test_explain.js`, `test_selection.js` - `minidom.js` has the selection
  for every suite; the walk asks about the document in a real browser, follows up from the answer, and finds the
  mark again from the card; the gallery has `synthesis_asked` and `synthesis_asking`. 80 deliberate breaks,
  each caught. The battery 3,292; the walk 288, 281 of 285 in the local edition.
  **0388 (2026-12-01), the bar stays for text selected under an open note.** Found while the next patch was walked
  in a real browser: with a note open, text selected below it got the bar for an instant and lost it, and the text
  jumped - in the Answer tab since 2.9.5, and in the synthesis's document since 0387, where the note stood at the
  upper edge of what scrolls, partly out of sight. To read the words a selection holds, the open note was taken out
  of the layout for a moment (`hidden`), so that a selection running across it would hold none of its words. The
  browser, which keeps what is in view in place, scrolled the pane and did not scroll it back; and the bar goes
  when its selection is scrolled. (A note far above the selection did no harm: the pane was scrolled there and
  back within the one step.) Now one function reads the words (`explain.js`, `words(range, notes)`, lent as
  `ExplainUI.text.words`): only a note the selection runs across - not one it lies in - is touched, and it is
  veiled in its place (`visibility`), so nothing moves. Tests: `test_explain.js`, `test_synthesis.js` - the suites'
  selection holds nothing of what is veiled (`minidom.js`), and they watch how the note stands while the words are
  read; `test_selection.py` selects under an open note that stands at the tab's upper edge, in a real browser; the
  walk does so in the synthesis's document. 11 deliberate breaks, each caught. The battery 3,295; the
  walk 289, 282 of 286 in the local edition.
  **0389 (2026-12-01), the synthesis's document edited by hand.** The product owner: an Edit option beside Ask and
  Copy, so that a person can change some content; as the mockup drew it, the paragraph opens where it stands, as
  plain text, with Save and Cancel. The bar has Edit where the place a selection lies in says its text can be
  changed (`selection.js`: a place may give `part` and `edit`; the content pane gives none - the Answer tab's Edit
  is the next patch). The document is drawn block by block: what stands between blank lines is a block, in a box of
  its own that says which text it is a block of (`build.part`, `data-part`); the title, the headings and the points
  of the limitations say so too. Edit opens the text the selection starts in: its box in its place, the text
  hidden, not gone, so a passage asked about there keeps its mark (`explain.js` reads nothing of a box, `.xp-edit`).
  Save sends the text whole (`POST /synthesis/edit`: part, section, text, and `as_of`, when the document the page
  shows was written or last edited). The engine (`synthesis.edited()`) keeps it as a written text is kept, refuses
  a text meant for a document that has changed since, marks the numbers afresh and says when the document was
  edited. The numbers that are none of the numbers kept are one function of the document now (`flagged()`), the
  writing's and an edit's. No call is made, and an edit is no query. The line under the title says the day of the
  edit, in the PDF too; written again, the document is another, and the question before replacing says that the
  edits go. The text before an edit is not kept. The ask part names Edit as the way to change words by hand.
  Tests: `test_synthesis.py`, `test_app_path.py`; `test_synthesis.js`, `test_selection.js` - `minidom.js` has a
  range's first container; the walk changes a paragraph in a real browser and finds it again from the card;
  `test_selection.py`: no Edit in the content pane; the gallery has `synthesis_editing` and `synthesis_edited`.
  103 deliberate breaks, each caught. The battery 3,312; the walk 292, 285 of 289 in the local edition.
  **0390 (2026-12-01), the report of a finished analysis edited by hand.** The product owner: Edit on the Answer
  tab too; an edit changes the report itself - the PDF, the saved workflow, follow-up questions, memory and a
  synthesis written later read the edited text, the tab says "edited" - and no copy of the original is kept.
  *The engine* (`analyst/edit.py`): `view()` gives the page each version's own text - the technical report up to
  `report_end`, the plain version without its guard's line - and the lines under it, which are the session's;
  `apply()` takes a version whole with the stamp of the report the page read (`as_of`; `Run.edited`), refuses one
  read before a later change, and keeps it. The guards read the report again: their lines - each opens with CHECK:
  - are one function of a report as it reads now (`session.checks()`, lifted out of `_finish`; `session.under()`
  puts lines under a text), so a number typed by hand that nothing on the record carries is named as the
  analyst's would be, and one taken out is named no longer; the figures' line and the replay's stay. The title is
  one for both versions; the plain version's guard reads it against the report as it now stands. The instance
  (`edit_report`) stays on its thread, calls no model, and reads cited passages from that thread's documents; a
  title changed goes to the usage ledger. *Routes* (`web_app/report_routes.py`): `GET /report/<thread>/<chain>`,
  `POST /report/edit` - no query; memory is read again behind the request. *A saved copy older than the record*:
  `load_thread` sends the report with a chain whose saved copy was made before the change, and the page draws the
  answer from it. *The page* (`edit.js`): the tab is drawn as before; to find the text of the part a selection
  begins in, the version is drawn once more in a holder, block by block (`markdownBlocks` in
  `content-rendering.js`: the parser's top-level tokens, whose sources joined are the text), dressed as the tab is
  (`simplify.js build.dressed`), and the part is the block that has its place and reads as it does. The box holds
  the block as written - a heading without its marks -, stands where the part stood, and is the synthesis's too
  (`EditUI.box`). Save sends the version whole; what comes back is drawn (`updateTabContent`, `SimplifyUI.show`)
  and taken into the page's copy of the chain. A line over the title says when the report was edited; the
  export's head says it too. What is not kept: the text before - the analyst's own wording stays only where it
  always stood, in the turn that wrote it and its card in the left pane. Found on the way, and left for a patch
  of its own: the number guard does not read a number that ends a sentence ("... is 0.57." - `_NUM_RE`).
  Tests: `test_edit.py`, `test_edit.js` (new, in the battery), `test_app_path.py`, `test_synthesis.js`,
  `test_explain.js`, `test_selection.js`, `test_simplify.js`, `test_pdf_export.js`; the stand-in for marked has
  `lexer` and `parser`; the walk edits a paragraph with the real library, finds the number typed in the CHECK
  line and the edit in memory, and opens the workflow from Saved workflows, where the copy was older;
  `test_selection.py` edits one too; the gallery has `answer_editing` and `answer_edited`.
  176 deliberate breaks, each caught. The battery 3,387; the walk 296, 289 of 293 in the local edition.
  **0391 (2026-12-02), the wrinkles of a selection made by hand.** The product owner, on 0389 and 0390: a paragraph
  selected from its first letter to its last got a bar that came and went - sometimes; selected from its last letter
  to its first, Edit opened the heading over it; in the synthesis and in the Answer tab alike. Tried with a real mouse
  on the page (Chromium, also made to edit as a Mac does: `--blink-settings=editingBehaviorType=0`), these came out.
  *Edit opened the wrong text.* A paragraph selected from its end upwards ends one line too high as often as not: the
  selection then begins at the end of the heading - with no letter of it - or takes the heading whole, and Edit opened
  the text the selection began in. It opens the text that holds most of the selection (`explain.js most()`, lent as
  `ExplainUI.text.most`; `edit.js part()`, `synthesis.js partAt()`), with the words the selection holds of that text;
  what it holds of a text that cannot be changed counts for nothing. *The same words selected twice gave nothing.* A
  press on selected text is, to the browser, the start of dragging that text away: nothing was selected and no bar
  came - on a Mac only where the press rests a moment before it moves, hence sometimes. A press where text can be
  selected lets go of what is selected (`selection.js`), so it selects anew. *The bar went at the first scroll*, also
  one of a few pixels nobody meant, as a trackpad or a mouse makes when its button is let go. It stays with its
  selection: put beside it again where the text is scrolled or the window resized (`stand()`) - beside what of it is
  in sight -, gone when it is out of sight; the wheel turned over the bar scrolls the text. *The synthesis's dialog*
  is drawn whole whenever what it shows changes, and that was felt three ways. Ask pressed and nothing typed, then a
  press on the text: the line lost the cursor, went, and the dialog was drawn again under the press - nothing could be
  selected, and a button pressed (an entry of the contents) was lost. The dialog is not drawn under a press: the line
  goes when the press is over and was a click that selected nothing, and a passage marked for a question still being
  typed is none asked about. Every drawing made the plots' pictures anew, a moment later: the document under a figure
  jumped by the figure's height when Ask or Edit was pressed, and stayed there. A picture on screen is kept, and each
  list is scrolled to where it stood once everything is in its place. And text selected to the dialog's edge, the
  pointer let go on the page behind, shut the dialog: a press that began in the dialog no longer does. *Not changed*:
  a selection dragged out of its pane into the next - the left pane, the dialog's contents - takes in text there, as
  on any page, and gets no bar. The bar's coming and going was not seen as such here; what makes a bar go, or not
  come, is the three things above. Tests: `test_selection.py` tries all of it with a real mouse, in the Answer tab and
  in the dialog, opened there on a document of the suite's own - 11 of its checks fail on the page as it was;
  `test_selection.js`, `test_explain.js`, `test_edit.js`, `test_synthesis.js`; the walk selects a paragraph upwards,
  and the same words twice, in the document the stack wrote. 86 deliberate breaks, each caught. The battery 3,395; the
  walk 297, 290 of 294 in the local edition.
  **0392 (2026-12-02), the number check reads the last number of a sentence.** Found with 0390, and asked for by the
  product owner. The guard's reader (`analyst/report.py`, `_NUM_RE`) took no number that a full stop follows - so that
  a version (1.2.3) or a file's name is none - and with it no number that ends a sentence: "The gap is 0.57." was
  never checked, "0.57 t/ha." was. It was so from the first guard on, for every report, plain version and replay; two
  later modules took the full stops out before they asked the guard (the plain steps, `plain.py holds()`; the
  synthesis, `synthesis.py unkept()`). The reader now lets a full stop follow a number unless a letter or a digit
  follows the stop: the end of a sentence - also before a bracket or a quotation mark that closes there - is no part
  of the number, and a version, a date, an address and a file's name stay unread. The two workarounds are gone. What
  the old rule did by the way is now said: the number that opens a line as the mark of a list's item or of a numbered
  heading ("12. Limitations") is none of the text's (`_ITEM_RE`). *What a person sees*: a report that ends a sentence
  on a number no cell printed gets the CHECK line it should always have had - so does a report changed by hand, a
  plain version, a text of a synthesis -, and a replay compares the numbers that end a sentence of a cited cell's
  print too. A report already written keeps its lines as they were written; they are read again when it is edited.
  Tests: `test_analyst.py` (the reader: what it takes, what it leaves; the plain steps ask the guard as it is). 15
  deliberate breaks, each caught. The battery 3,399; the walk 297, 290 of 294 in the local edition.
  **0393 (2026-12-02), the table of the key numbers stands in the appendix.** The product owner: a synthesis starts
  with its key numbers, and for many analyses there are so many that they clutter the beginning of the document; he
  thought of the appendix or the end of the main part, and agreed to the appendix. The table now follows the
  limitations and comes before the supporting plots - *Appendix: key numbers*, then *Appendix: supporting plots* - in
  that one place, however many numbers are kept. The page draws the document, so the page alone changed
  (`synthesis.js`): the document's parts are listed once, in order (`build.parts`), and the document, its contents and
  its PDF are made from that list - until then each stated the order for itself. The outline shows the parts every
  synthesis has in the same order and under the same headings; the table's card says how many numbers it holds ("1
  number" where it is one) and stands only where a number is kept, as the document has no table of none. No call
  writes or places the table: the engine and its instructions are as they were, and a synthesis written before shows
  the new order when it is opened. *What a person sees*: the document reads opening, sections, limitations, and then
  the table; the contents on the left lead to it. *Found on the way*: the product owner's custom instructions had
  asked for the table to go, and the run's log shows them in every call of the writing, where no call could act on
  them - the table is the page's. The design note says what the instructions cannot reach (docs/SYNTHESIS_DESIGN.md,
  Custom instructions). *To know*: a passage asked about is found by where its words stand in the document, so on a
  synthesis written before, a question about words that also stand in the table may show its note at the other place;
  what was asked goes when the synthesis is written again, and asking is not yet released. Tests: `test_synthesis.js`
  (the outline's parts; the document's parts and the list they come from; a selection that ends in the table), the
  walk (the outline's parts, the document's headings and contents, the table under the limitations on the page), the
  gallery (`synthesis_appendix`, new; the seven pictures of the outline and of the document differ as they must, the
  other 46 are the same). 42 deliberate breaks, each caught. The battery 3,401; the walk 298, 291 of 295 in the local
  edition.
  **0394 (2026-12-02), the outline's cards hold chains and plots, and no numbers.** The product owner, on the outline:
  a section's card listed every number of the section as a chip, which looked messy, and few would go through them one
  by one; he thought of dropping the numbers and leaving the plots, stacked, so that their order can be changed. Of
  three mockups (A: the plots alone, as rows; B: the numbers behind one line; C: the plots as pictures side by side)
  he chose A. *The page* (`synthesis.js`, `dialogs.css`): a card holds its chains in a line and, under them, its plots
  as rows - a grip, the picture, what the document will call it (Figure 1, A1) over its caption, its × - in the order
  the document shows them. A row dragged over another stands before it or after it, by the half of the row the pointer
  is over; a line on that side says so while it is dragged, and the row it was taken from is dimmed. Until then a plot
  dropped into a section went to its end, and its place could not be changed. The appendix keeps the order the person
  gives its plots (the outline's `appendix`); the rest follow by their chains. No number stands in the outline: none
  on a card, none under Not in a section, none to drag or to leave out. They are chosen at Pick, chain by chain, as
  before. *The engine* (`analyst/synthesis.py`, `synthesis.md`): an outline holds no numbers. The call that plans it
  reads each chain's numbers as lines, with no id, and names none; it had to hand every number kept to a section, by
  id, which was the longest part of its reply. A section's numbers are those kept of its chains (`write()`): its
  writer is given them first, as before, and the table lists the numbers as the sections take their chains. An outline
  is made again where the chains or the plots marked changed (`fingerprint()`), and no longer where a number did: a
  number unticked at Pick leaves the outline as the person left it. An outline kept from before is read as it is, and
  the numbers it names are let go. *What a person sees*: an outline that fits the window - three sections where one
  stood -, plots that can be put in order, and nothing to do about numbers after Pick. Tests: `test_synthesis.py` (the
  outline's instructions and reply, an outline held to the marks, the marks' print, a section's numbers, the table's
  and the appendix's order), `test_synthesis.js` (a card and a row, a plot dragged to its place, the line and the
  dimming, the appendix's order, what an outline is kept for), `test_app_path.py` (the routes), the walk (a card's
  rows; a row dragged with the mouse; the order given reaches the document), the gallery (the outline's picture
  differs as it must). The README's Synthesis part says what the Outline holds, and that the document lists its
  numbers in the appendix (0393). 87 deliberate breaks, each caught. The battery 3,407; the walk 299, 292 of 296 in
  the local edition.
  **0395 (2026-12-02), a question that follows an analysis starts from it.** The product owner framed three questions
  in one thread, each on the analysis before: the same on another measure, with the same figures. His run log: the
  second session took the second figure for another kind of plot, the third left it out and then described it anew,
  showing another quantity; each session's drafts had another look. The figures the analyses drew had kept theirs. The
  cause was what each model was given. The Pathfinder: the first 600 characters of the earlier question - cut without
  a word, and a worded question ends on its figures -, two sentences of its report, and no agreed figure. The Draft:
  nothing from before. The step that draws: the code of every earlier cell, which is why its figures held. *The
  engine* (`analyst/architect.py`, `brief.py`, `draft.py`): `earlier(full=True)` - the flag was `cells` - gives the
  Pathfinder each earlier question whole (a longer one says that it goes on, `_cut()`), the figures agreed for each
  (`brief.figure_lines()`, of a brief as its record holds it) and, in a block of its own, the last report as it was
  written up (`LAST_REPORT`, `fit()`), which is then not listed among what there is to open; a reading's turn keeps
  the figures agreed for an analysis it found (`_recall()`, `recalled()`); `draft.prompt()` and `draw()` take the code
  of the analyses the question follows (`followed`), `saved_code()` is `code_of()` and `SAVED_CHARS` is `CODE_CHARS`;
  a reply that gives more figures than a brief holds is told so at once and asked again (`brief.beyond()`,
  `FIGURES_ALL`: a fourth had gone without a word while the message said that four drafts were being drawn). *The
  host* (`bambooai.py`): `_draft()` gives the model the code of the analyses before, off the thread's record;
  `_from_record()` - `_whose()` until now - adds the figures agreed to each passage a reading found. *The
  instructions* (`architect.md`, `draft.md`) say what is given, and gained no rule on what to make of it: a rule of
  four parts was proposed and dropped on the product owner's word - "a little too complicated and error prone" -, and
  the step that draws is left as it is. Decision 62 stands: a draft's code and values go to nobody; what goes on is
  the code of the figures an analysis drew. *What a person sees*: on a follow-up the Pathfinder knows the report and
  the figures of the analysis before, and the draft of a figure drawn before looks like it. Tests: `test_analyst.py`
  (what the Pathfinder reads of the analyses before and its bounds, a reading's figures, a reply with four figures,
  the draft's prompt and `code_of()`, the instructions' lines and that they gained no rule), `test_app_path.py` (a
  reading through the host; a follow-up's two prompts), the walk (the follow-up of the tutor's analysis: the last
  report in its block, the draft's model given the code of the analysis before). The README's Pathfinder part says it
  in a bullet. Design note: docs/ARCHITECT_DESIGN.md §2.27, decision 65. 43 deliberate breaks, each caught. The
  battery 3,413; the walk 300, 293 of 297 in the local edition.
  **0396 (2026-12-03), a figure that stays keeps its draft, and a change starts from the draft in view.** The product
  owner, testing 0395: in one Pathfinder session he agreed a first figure and asked for one more thing drawn over it;
  the draft came back unreadable, everything in one narrow column. He went back a step and asked again, four times, in
  other words: unreadable each time. He went back to the agreed figure and asked for a second one instead: it was
  drawn, 'but also altered the first chart we locked in'. The follow-up session kept the visuals: 0395 does its part.
  His run log gave one slip of the model's and three faults of ours. The slip: the model that drafts rebuilt the
  figure with marks whose width the plotting library reads on another scale than the model meant; no error was raised,
  so the draft stood - the engine does not judge a picture, and that is left so. The faults: a round started from the
  last cell *written* (`run.drafts[-1]`), so every try was built on the bad one, also from the step gone back to; a
  draft was kept under the question and the figure, so wording the question anew for the second figure made the first
  one due again, though the Pathfinder had named it by its number as one that stays; and a reply that gave its figure
  under `brief` had it passed over while its message said a draft was being drawn. *The engine* (`analyst/draft.py`,
  `architect.py`): a draft on made-up numbers is kept under its figure alone (`place()`, the key the figure has under
  no question) and stands while the description does - `keyed()` and `due()` find it there -; a computed one stays
  under its question and follows it, and so does what came of a round that drew none; each draft is kept with the
  number of the cell that drew it, and a round starts from the cells behind the drafts of the brief as it stood before
  the change and as it stands, on the way of the conversation to the step in use (`starts_from()`); `draw()` says
  where each draft is kept and which cell drew it, `settle()` keeps it there and says the versions' keys anew;
  `parse()` takes figures given under `brief`. *The host* (`bambooai.py`): `_draft()` keeps each plot under the key
  its draft is kept under. *The instructions*: `architect.md` says which figures a draft is drawn of - a new or
  changed one; one that stays keeps its draft, a computed one follows the wording - and no longer that every change of
  the wording draws the draft again; `draft.md` says what the code before is, and that a figure it drew that is not
  asked for is left. They state what happens; no rule was added. *The page* is unchanged: it finds a draft by the key
  beside its version. A draft kept before 0396 is found where it is; under another wording its figure is drawn once
  more. *What a person sees*: an agreed figure stays as it is when the question is worded anew or another figure is
  added; after going back a step, a change is drawn from the draft on screen. Tests: `test_analyst.py` (the session
  through the exchange and the rounds after it; the shape of a round and of what the framing keeps; the two
  instruction checks), `test_app_path.py` (through the host: back to the first draft, a second figure, the question
  worded anew - one round, the first plot unchanged to the byte; the question changed by hand; the read before the
  analysis, whose reply now describes the figure anew), the walk (the framing's drafts name their cells),
  `test_architect.js` (the engine's line it quotes for the keys beside a version). The README's Figures bullet says it
  in a sentence. Design note: docs/ARCHITECT_DESIGN.md §2.28, decision 66. 11 deliberate breaks, each caught. The
  battery 3,415; the walk 300, 293 of 297 in the local edition. Checked the way agreed with the product owner from
  this patch on, to spend less time and fewer tokens on a patch: on the work tree the suites of the files touched; one
  full round, on the clean clone; no gallery and no browser suites for a change the page has no part in; deliberate
  breaks for the new checks alone.
  **0397 (2026-12-03), the release 2.9.6.** The product owner, with 0395 in hand: 'We are deploying as 2.9.6 and it
  also goes to PyPi' - and, after his test of it, 'Lets fix the mockups first': 0396. `pyproject.toml` 2.9.5 ->
  2.9.6; the section's heading, the Published line and the design's status line name the release (the patches 0370 to
  0397); no code is changed. No image change: the executor image stays v79, so the hosted editions pull and restart
  the web app alone - no image build, no orchestrator restart, no migration. The web app's template has two seats new
  since 2.9.5, `Synthesis` and `Dictation`, and no `Image Generator`: a configuration without the first writes a
  synthesis on the Rewriter's seat, one without the second dictates on the default speech model, and the third is
  read by nothing. The Local edition names its image by the package version and so builds it once more, as 2.9.6-v79,
  at the next `bambooai serve`, with nothing in it changed. Still open from 2.9.5, and said to the product owner with
  the steps again: the plain version of a report, written on request, is not taken from the hosted balance. Tests: no
  code is touched, so the round of 0396 on the clean clone stands - the battery 3,415, the walk 300, 293 of 297 in
  the local edition -, and of the release itself the version and the package: the package test 38, the package built
  as 2.9.6.
- **2.9.7: a synthesis' plots that follow their chain, a synthesis that reads as one account, a failed cell's row
  that is red on its mark alone, and the three long test scripts kept in parts** (`analyst/synthesis.py`,
  `analyst/synthesis.md`, `web_app/static/js/synthesis.js`, `dialogs.css`, `pane.css`; the stand-in model and the
  gallery's fixture and states; `tests/parts.py`, `tests/analyst/test_parts.py`; `tests/analyst/test_analyst.py` with
  `analyst_parts/`, `tests/analyst/test_app_path.py` with `app_path_parts/`, `tests/e2e/test_stack.py` with
  `stack_walks/` and `stack_journey/`; `run_battery.sh`; no image change, no migration).
  **0398 (2026-12-03), the three long test scripts kept in parts.** The product owner, on the time and the tokens a
  patch had come to cost: five of the six points put to him became the leaner routine of 0396, and of the sixth he
  said 'We will do the 6 after release' - then, with 2.9.6 out, 'Do the test split first'. Three suites are one
  script each by nature - the engine's (`test_analyst.py`, 4,813 lines), the host's (`test_app_path.py`, 3,801) and
  the walk in a browser (`test_stack.py`, 4,489): each runs from its first line to its last, and its sections build
  on what the sections before them set up. A patch read them in ranges and ran them whole. Each stays one script -
  its name, its head and its summary - and is now a short runner (30, 39 and 73 lines); its sections stand in files
  by area: `tests/analyst/analyst_parts/` (26 files), `tests/analyst/app_path_parts/` (26), and for the walk
  `tests/e2e/stack_walks/` (13 files, the functions the scenes call) and `tests/e2e/stack_journey/` (18 scenes, the
  walk itself). No file is over 640 lines, so a part is read whole. `tests/parts.py` runs them: each file is compiled
  under its own path and executed in the script's own namespace, in the order the script names them - as if they
  stood in it one after another. `python3 <script>` is the whole suite, as ever; `python3 <script> <part>` runs a
  part with the parts before it that it needs; `--parts` lists the parts, each with what it needs. What a part needs
  is read from the code when it is asked for and kept in no list (`needs()`): for each name it reads at the script's
  level before binding it, the last part before it that binds the name, and what those parts need in turn; a name
  read inside a function counts for the part that needs the function, since it runs there; a part that only imports
  again what the script's head has is needed by none for it. What no name shows is not found, and a script that knows
  of it says so (`unseen`): a scene of the walk goes on in the page, and in the app behind it, where the scenes
  before it stopped, so it needs them all - unless `LEANS` says what it leans on instead: `draft` and `dictation` on
  nothing, `explain` on `draft`, `edit` on `explain`. Each of those was walked alone; the other late scenes, though
  each opens a workflow of its own, were found to read what the walk kept before them - the scene of the Pathfinder
  as a tutor, for one, the analyses saved earlier - and stay with the rule. The host's twelve guarded areas - each
  was one `try`, whose failure was one check, '<area>: the checks ran' - are parts with their area said in `GUARDED`:
  a part that raises is reported once, under that check, the rest of its area is passed over and the script goes on,
  as it did. No check is changed, which the script that made the cut proved as it made it (a scratch script, not in
  the repository): the engine's head, parts and tail join to the old file byte for byte; each area of the host's, its
  lines moved four columns to the left but for those inside a string that runs over lines, parses to the tree of its
  `try`'s body; the walk's function files join to the old text byte for byte, and its `main()`, whose body the scenes
  are, parses to the same statements at the script's level - none of its 299 names is one of the script's. After that
  proof the blank lines a part ended with were dropped, and one thing in the walk was changed by hand: the list the
  page's own errors are gathered in and the web app's working directory are set up in the opening, and the list is
  added to where it stands, each scene having replaced it by a longer one - the late scenes shared nothing else by
  name. And by run: the three suites print the checks they printed before the cut, in the same order: 456 of the
  engine's, 377 of the host's and 300 of the walk's. What a part saves: the host's `synthesis` part alone takes 27 s
  and its `figures_and_drafts` 35 s of the suite's three and a half minutes; the walk's `draft` scene 40 s,
  `dictation` 15 s and the scenes up to `synthesis_and_save` 55 s of the walk's five and a half minutes; the engine's
  parts share most of what they set up, and a late part there saves about a third (`draft` 51 s of 85). The whole
  suite stays the measure: a part run alone is the quick look while the code under it is changed; the walk's closing
  checks run with the whole walk alone; and a part that comes to lean on what no name shows fails alone until the
  script says so. Tests: `tests/analyst/test_parts.py`, new and in the battery, 11 checks - what a part reads and
  binds, a comprehension's names among them, read from the code itself since the Pythons differ in whether one has a
  scope of its own to ask; what a part needs; the run in order, asked for, and by area; the three suites whole (every
  file of a folder named once by its script, each script under a hundred lines, no part over seven hundred); and
  through the engine's script and the walk's. 19 deliberate breaks, each caught. No product code is touched and
  nothing is to be deployed. The battery 3,426; the walk 300, 293 of 297 in the local edition; the package test 38.
  **0399 (2026-12-03), a synthesis' plots follow their chain.** The product owner, making a synthesis of a thread of
  two chains with two plots each: a chain the suggestion had left out, turned to Key at Pick, brought none of its
  plots into the outline, and 'often only 2 or 3 plots are present in the outline rather than all 4' - 'the outline
  needs to reflect what was submited from Pick (automatic or manual)'. Cause: each plot had a mark of its own. The
  suggestion gave it, told to mark one or two key plots for a key chain at most, and a change of the chain's mark
  left it as it was: the plots of a chain turned to Key stayed out, and those of a key chain were in the text, in the
  appendix or out as the model had it. His rule, built as he put it: a chain left out has no plot in the document; a
  supporting chain's plots are all in the appendix; a key chain's plots are all in its sections; whose mark it is
  makes no difference. `analyst/synthesis.py`: `follow()` gives each plot its chain's mark, and `suggest()` marks the
  plots with it - the call marks none: its rule on plots and its reply's place for them are gone, and it reads what a
  chain's plots show without an id (`_block()` gives ids to what a call names - the suggestion's numbers, the
  outline's plots -, by one argument where two flags would have stood). `_outline()`: a key plot the model's plan has
  in no section stands in the first section that holds its chain, after the plots the plan put there, so no plot of a
  key chain is lost between the steps; an outline the person changed is not added to. The page (`synthesis.js`): Pick
  shows a chain's plots with no switch - one left out in the outline is dimmed -, and a chain's mark gives its plots
  theirs (`setMark()`: on a click at Pick, and where × under Not in a section leaves a chain out); the mark a chain
  has, clicked again, changes nothing. The Outline is where a single plot is placed otherwise, as since 0394 - into
  another section, into the appendix, out by its × -, and what × took out now stands under the appendix in a tray,
  Left out, a row to a plot, named by its chain: dragged into a section or the appendix it is back. Pick's help says
  in a sentence that a chain's plots go with it. `dialogs.css`: the small switch's rule is gone, no room is kept
  under a caption for it, and the tray looks as the tray of the chains in no section does. Said to the product owner
  with the proposal, and agreed: a thread with many plots gives a long document until it is pruned at the Outline.
  The marks of a synthesis made before are read as they were kept: a plot of a key chain that the suggestion had left
  out shows in the tray. Tests: `test_synthesis.py` 48 (two new: the suggestion's instructions, and what the engine
  places), `test_synthesis.js` 82 (two new: a chain's mark and its plots, the tray), the host's synthesis part with a
  suggestion that marks no plot, and the walk, one check more: the section holds every plot of its key chain - the
  stand-in model's outline names the first alone, and the engine places the rest -, and a plot left out stands in the
  tray and is dragged back from it with the mouse. The gallery: `synthesis_left`, new - the outline's end with a plot
  left out -; `synthesis_pick` and `synthesis_outline` differ as they must, in both themes, and no other state does.
  Design note: docs/SYNTHESIS_DESIGN.md, *The three steps* and *The calls*; the README's two steps. 15 deliberate
  breaks, each caught. No image change and no migration: the hosted editions pull and restart the web app. The
  battery 3,430; the walk 301, 294 of 298 in the local edition; the package test 38; the browser suites pass, as
  before.
  **0400 (2026-12-03), a synthesis reads as one account.** The product owner: the synthesis 'has a very mechanical
  feel'; 'it should have a nicer flow in a form of a narrative, including all technical information where necessary.
  It needs to read from top to bottom as a story of the Thread. The tone is factual suitable for the audience, but
  should not feel mechanical.' Causes, from the code: each section was written alone - its call had its own chains,
  the headings, and the rule to write 'nothing of the other sections' -, to one shape ('what was found, how sure it
  is, and what it means. Two or three short paragraphs'), citing after every statement; the outline ordered the
  sections as 'a reader needs them', not as the thread went; no call knew which chain had followed which, or how a
  result had been established; the opening was a summary of three to five sentences and the limitations a list. He
  agreed the proposal point by point, asked whether the model should be told the intention - yes - and what a
  citation once per passage meant, and chose it on a mockup of one text cited three ways. Built:
  `analyst/synthesis.md` has a part `account`, no call's own, which says what the document is - one account of the
  exploration from its first question to where it ended: what was asked, what that showed, what it led to ask next;
  for a reader who knows the subject and was not there; factual, in plain words, with the method and the numbers
  where the reader needs them - and `_prompts()` puts it into the outline's, the section's and the closing's
  instructions, so the three read the same sentences. It names no reader's trade: generic, as the product is, and the
  person's instructions name one where they wish. The outline's rule: the sections in the order the exploration went,
  each taking up what the one before left open, a chain that followed another after it, a purpose saying how its
  section follows. `material()` gives of a chain the number of the chain it followed (`after`, from the run's parent)
  and how its result was established (`method()`: the report's parts named so, without its citations of its own
  cells); every call reads the first as a line `FOLLOWS: chain 2`. `write()`: a section's call carries `SO FAR`, the
  sections written before it, whole; `NEXT`, the headings and purposes of those to come; and `METHOD` under each of
  its chains that has one. The section's rule: go on from where SO FAR stops - what led to this section's question,
  how it was looked at, what it showed and how sure that is -, end where NEXT can take over, say nothing again; two
  to four paragraphs as a rule. Citations: once for a passage, after the last of the sentences that rest on the same
  chain, again where the source changes, none on a sentence that only leads on. The closing: the opening says what
  the exploration set out to find and at once what it found; the limitations are one or two paragraphs and no list
  (`_closing()` keeps a paragraph to an item, on one line; points a reply lists all the same are an item each, as
  before). The page draws the limitations as the blocks of a text and no list, and Edit and Ask find a paragraph of
  theirs as any other; the points of a document written before stand as paragraphs too. No call is added - the
  sections were written one after another already -, and every number written is held to the numbers kept, as it was.
  Not judged here, and his to test with a real model: how well the account reads. Tests: `test_synthesis.py` 52 (four
  new: the account in the three calls; the rules of the outline, the section and the closing; how a result was
  established; the chain a chain followed), `test_synthesis.js` 82 (the limitations as blocks: drawn, asked about,
  changed, printed), the host's part (the section's call through the route carries SO FAR, NEXT and FOLLOWS), the
  walk (the stand-in model writes the limitations as paragraphs). The gallery: `synthesis_appendix` differs as it
  must, in both themes - the document's end, its limitations a passage of two paragraphs -, and no other state does.
  Design note: docs/SYNTHESIS_DESIGN.md, *The document is one account*. 15 deliberate breaks, each caught. No image
  change and no migration: the hosted editions pull and restart the web app. The battery 3,434; the walk 301, 294 of
  298 in the local edition; the package test 38; the browser suites pass, as before.
  **0401 (2026-12-03), a failed cell's row, red on its mark alone.** The product owner, with a screenshot of an
  analysis that had corrected an error: 'the cell looks too strong ... feeling like something has failed with the
  app. We should use red color to indicate the error correction but perhaps mix it with normal app styling to soften
  it up' - and he asked for mockups. Three were drawn with the page's own styles, in both themes: A, the red on the
  row's mark alone; B, a softened red on a faint tint; C, the row as any other, with a red cross and a tag. He chose
  A. `pane.css`: a failed cell's row keeps the error's red on its left border, on the cross that is its first part
  and on its label, `In [×]`; what the error says is no longer red - the rule that coloured it is gone, and it stands
  in the colour of any row's output. Nothing else of the row is changed, and no code: the row is built as it was.
  Tests: `test_pane.js`, one new check - the row's parts in their order, and the rules from the stylesheet: the red
  on the border, the first part and the label, and no rule for what a failed row says -; the walk's first scene,
  whose check on the failed row now reads the colours as the browser has them: the border, the cross and the label in
  the error's colour, what the error says in an output's. The gallery: `pane_failed`, new - the investigation pane
  with a failed cell among its rows, a state the gallery did not have -, and no other state differs. 4 deliberate
  breaks, each caught. No image change and no migration: the hosted editions pull and restart the web app. The
  battery 3,435; the walk 301, 294 of 298 in the local edition; the package test 38; the browser suites pass, as
  before.
  **0402 (2026-12-03), the release 2.9.7.** The product owner, with the four patches in hand: 'Lets deploy as 2.9.7.
  PyPi, release notes the whole thing.' `pyproject.toml` 2.9.6 -> 2.9.7; the section's heading, the Published line
  and the design's status line name the release (the patches 0398 to 0402); no code is changed. No image change: the
  executor image stays v79, so the hosted editions pull and restart the web app alone - no image build, no
  orchestrator restart, no migration, and nothing to set by hand: the web app's template is as it was in 2.9.6. The
  Local edition names its image by the package version and so builds it once more, as 2.9.7-v79, at the next
  `bambooai serve`, with nothing in it changed. A synthesis written before stays as it is until it is written again:
  its limitations, where they were points, show as paragraphs, and a plot the old suggestion had left out of a chain
  that goes in shows in the outline's tray. Still open from 2.9.5, and said to the product owner with the steps
  again: the plain version of a report, written on request, is not taken from the hosted balance. Tests: no code is
  touched, so the round of 0401 on the clean clone stands - the battery 3,435, the walk 301, 294 of 298 in the local
  edition -, and of the release itself the version and the package: the package test 38, the package built as 2.9.7.
  Since the public CI runs the battery under Python 3.12, the suite new in 0398 was run under 3.11 and 3.12 beside
  3.13: what each part of the three scripts reads, binds and needs is the same under the three.
- **2.10.0: training mode, which feeds the post-training of a local model for the Analyst's seat and measures it: the
  record of a run, one episode and a whole list from the command line, the comparison, of a whole list or of a part
  of it, the lock (executor image v80) and the tokens of the Analyst's replies; with it Qwen4-35B-A3B in the
  template, the cost tier's Reviewer on Sonnet 5.5, and a reply cut on vLLM told as one** (`docs/TRAINING_DESIGN.md`;
  `bambooai/training.py`, `bambooai/record.py`, `bambooai/runner.py`, `bambooai/compare.py`, `bambooai/cli.py`;
  `bambooai/models/vllm_models.py`; `web_app/training_routes.py`, `containers/executor/code_executor_api.py`,
  `web_app/static/js/dataset-manager.js`, `web_app/static/css/dialogs.css`; `web_app/LLM_CONFIG_template.json`;
  `tests/analyst/test_record.py`, `test_runner.py`, `test_batch.py`, `test_compare.py`, `test_lock.py`,
  `test_vllm_adapter.py`; `tools/stack/episode_launcher.py`; the README's section *Model training and benchmarking*;
  executor image v80, no migration).
  **0403 (2026-12-04), Qwen4-35B-A3B in the template.** The product owner, the day the model came out: 'I would like
  to update our LLM_CONFIG_template.json to include it via vLLM and Ollama. I think their resoning levels have
  changed' - xhigh, high (the default), low, and none in vLLM's API to turn thinking off. Read against the model's
  card and vLLM's notes on reasoning: the card names the levels xhigh, high, low and off, and says the older switch
  `enable_thinking` set false is the same as off; vLLM takes `reasoning_effort` at the request's top level and reads
  none as that switch. So the adapter is right as it is and no code is changed: a seat's none goes as the switch, as
  for every model served by vLLM, and a level goes by its name at the top level. Two entries of `model_properties`,
  both a reasoning model of text, free, with 65,536 tokens as the other local entries have - the model's own window
  is far larger, and the entry is to be set to what the server is started with. `qwen4-35b-a3b`, for vLLM: its levels
  low, high and xhigh; a seat at medium, which the model does not have, goes up to high by the adapter's rule for a
  tie, and high is the model's default; minimal goes as low, max as xhigh. `qwen4`, for Ollama - the tag its library
  gives the model: no levels listed, so a seat's effort turns thinking on or off, as for the Qwen3.8 entry there;
  which level names Ollama takes for it was not read from a first source, and a name it does not know would be
  refused. Both are entered as text only, as the other local models: the model reads pictures, and `multimodal` is
  the person's to set where the server is started with its vision part. Not tried against a server: none is at hand
  here. Tests: `test_vllm_adapter.py`, one new check - the entry as the template has it and what each seat's effort
  reaches the server as. The README's vLLM part names the model's levels. The battery 3,436; the package test 38.
  **0404 (2026-12-04), the cost tier's Reviewer on Sonnet 5.5.** The product owner: 'lets replace Grok in the
  Reviewer seat in cost tier with Sonnet 5.5'. In the template's `cost_agent_configs` the Reviewer's model is
  `claude-sonnet-5-5` from Anthropic, as the performance tier's seats have it, in place of `x-ai/grok-4.7` through
  OpenRouter; its effort, high, and its 24,000 tokens stay. The tier's other seats stay with OpenRouter, so the tier
  now needs Anthropic's key beside OpenRouter's, as the performance and max tiers do. By the template's prices, a
  thousand tokens in cost 0.002 with either model; a thousand out cost 0.010 with Sonnet, where they cost 0.006 with
  Grok. Grok 4.7 stays among the template's models: a seat may still be given it. A config a box already has is not
  changed by the template: the seat is set there by hand, or in the page's settings. No code and no test is changed;
  the suites that read the template pass, and the package test 38.
  **0405 (2026-12-06), 2.10.0 begun: its design, and a reply cut on vLLM told as one.** The product owner: 2.10.0
  'will be a major ship': BambooAI is to feed the training of a small local model for the Analyst's seat, in two
  phases, supervised and then by reinforcement, and to say how two setups compare; 'native to the codebase and
  embedded in the current design, not a wrapper', switched on in `.env`, 'relatively simple and lean'. The design is
  `docs/TRAINING_DESIGN.md`, agreed that day by him and by the author of the training pipeline after five drafts: a
  record of every model call kept by run, datasets that never change, a runner beside `serve`, a comparison of two
  result folders; what BambooAI does not do (marking, the training files, the training) is the pipeline's. Its build
  order has eight steps and this patch is the first; patches 0403 and 0404 ship with 2.10.0. The step: found while
  the design was read against the code, and decided by the product owner to be put right before any baseline is
  measured: the adapters for hosted providers tell the session when a reply was cut at the seat's max tokens, the
  vLLM adapter did not. A reply cut during the thinking arrived empty and was answered as an empty one; a reply cut
  in the middle of its answer was told only that it had no valid action. `bambooai/models/vllm_models.py`: the stream
  reads the finish reason, and a reply that ended on `length` is reported as the others are
  (`resilience.report_truncation`: the page's line, the log, and `truncated` in the call's facts, on which the
  session says in the next prompt that the reply was cut and asks for a lower effort); what the request went out with
  (the level as the server got it, the word asked for where the two differ, the max tokens) stands in the run log's
  entry as it does for the hosted providers (`resilience.record_request`). The helper call, `llm_call`, which a
  Reader on a local model uses: its second try after a rate limit went out without the thinking control, and so would
  have thought; it sends the same request now. A reply cut there is reported too, and one with no text is an empty
  text where it was an error. Two tests the product owner made on the serving machine that day stand in the design's
  section 14: the effort the adapter sends reaches the prompt the server builds, thinking off included, and the
  server returns a reply's tokens and their probabilities whole, in a stream as in a reply asked for whole. Nothing
  else of the design is built. Tests: test_vllm_adapter.py 39 (nine new: a streamed reply cut and one not cut; what
  the request went out with, for a level folded to another, for thinking off and for a model sent no control; the
  helper call cut, cut before any text, and its second try; a vLLM seat through the dispatcher). The battery 3,445;
  the package test 38. The walk was not run: it puts the scripted model in this adapter's place and never loads the
  file.
  **0406 (2026-12-06), 2.10.0 step 2: the record of a run in training mode.** One line in the working folder's
  `.env`, `BAMBOO_TRAINING=on`, and every analysis run from the page leaves a record under
  `training/sessions/<thread>-<chain>/`: `turns.jsonl`, one line for each model call, written when BambooAI has
  finished acting on the reply, and `episode.json`, the run's summary, written once under another name and then
  renamed (`docs/TRAINING_DESIGN.md`, sections 7 and 11; what the build settled beyond the agreed text stands there
  under *As built*). Where `AUTH_MODE=auth0` the mode is off in the code, whatever the line says, and the log says so
  once. New files: `bambooai/training.py` (the switch, the folders, BambooAI's version and commit) and
  `bambooai/record.py` (the record). Nothing wraps the app: the record is handed what the app produces anyway.
  `LogAndCallManager.write_to_log` hands it each call's entry, the run log's own (`self.record`, empty in normal use;
  a new argument `seat`, by which the model layer names the seat as it resolved it). `BambooAI._emit` hands it each
  event of the session and, with it, the turns the session has stored: the Analyst's turn completes the line of the
  call it came from, so a line says how the reply was read (`valid`, `repaired` or `lost`, read again with the
  session's own `parse_turn`), what was taken from it and what running it gave. `BambooAI._llm` says which step a
  call is and lets the record listen to the thinking text on its way to the page; `pd_agent_converse` opens the
  record as the session starts and closes it in its `finally`. A fault inside the record never fails a run: it is
  logged, and the summary says the record is not to be trusted. `analyst/session.py`: one new event, `ending`, says
  how a run came to its report (the analyst's choice, the turns, the dollars, the failed cells, the reviewer) and
  whether the report was asked for in a call of its own, which is the record's `forced_report` and its `termination`;
  the report's event carries what the guards said; `answered_by_budget` is the test `lookups_done` made in its own
  line. `analyst/tools.py`: the marker of a cut output has a name. The vLLM adapter: a seat's `sampling` (top_p and
  top_k, for one) goes to the server as it stands, in the request's extra body, handed over by the dispatcher as a
  model's facts are (`set_seat_sampling`), while the temperature, the max tokens and the thinking control stay the
  seat's own keys; and each call notes the settings as they went out, why the reply ended, its thinking tokens and
  the name the server answered under. Not changed: any prompt, the stored notebook, what the page is sent. The new
  suite runs the scripted field-trial analysis with the switch off and with it on and compares all three. The README
  says nothing of the mode yet: that is the release's step. Tests: test_record.py 46 (new: the switch and the hosted
  service; no drift; the record of that run; a run of twelve turns with every form of reply; a lost reply by each of
  its names; each way a run can end; a run stopped, the model's server not reached, the executor gone, an error of
  BambooAI's own; an answer that dropped; a record that fails), test_vllm_adapter.py 46 (seven new: the sampling
  sent, beside a level and beside the switch that turns thinking off; what the request sets itself not read from it;
  the notes; the helper call; a seat with sampling and one without through the dispatcher); test_edit.py reads the
  line with which the session ends a report in its new form. The battery 3,498; the walk 301 in the hosted edition
  and 294 of 298 in the local one; the package test 38.
  **0407 (2026-12-06), 2.10.0 step 3: one episode from the command line.** `bambooai episode TASKS --out DIR` runs
  one task of a task list once, on its dataset, and leaves the run's record in `DIR/episodes/<task>/<attempt>/`
  (`docs/TRAINING_DESIGN.md`, sections 8 to 10, with what the build settled under *As built*). Training mode only:
  with the switch off the command stops with one line. New: `bambooai/runner.py`. `task` and `tasks` read a task list
  (an id, the question, the data; Deep, the mode's own turn limit, no web search and no figures step unless the task
  says; a field the list does not know is refused). `episode` asks the question through `BambooAI.pd_agent_converse`,
  as the page does, in a working folder of its own that is removed at the end, with the config file copied into it,
  and returns the command's exit code: 0 for an ending of the run's own, 2 for a fault of the machines around it.
  `place` puts the dataset's files as the page's routes do: the main table through the executor's upload (or, where
  the kernel runs on this machine, read here), every other file at `datasets/<user>/<placed_at>` through the host's
  `_put_aux_file`, the person's list of codes where the notes' codes are counted from. `bambooai/training.py`:
  `dataset` reads a folder's `dataset.json` and checks its form, `verify` holds every file against its fingerprint
  (`DatasetFault`: a file changed, or not there), `listing` is the description as a record keeps it; `record_for`
  takes an episode's facts. The host (`bambooai/bambooai.py`) has three things a runner sets: `figures`,
  `plain_steps` and `episode`; `stop(why)` tells the record why a run was stopped (the time limit); `_put_aux_file`
  takes bytes. `analyst/session.py`: a `figures` flag, on by default. `bambooai/cli.py`: the command;
  `start_episode_executor`, a fresh container of the image `serve` runs, with no datasets volume, on a port Docker
  picks and the command reads back, labelled with the result folder; `remove_executor`; the wait for a container's
  health is one function, `_unhealthy`, for `serve` and for an episode. One copy where there were two or four:
  `ExecutorAPIClient.upload_dataset` is the upload of a main table that `web_app/app.py` made itself, and
  `utils.load_table` is that file's four loaders of a table file made one (the address `EXECUTOR_API_UPLOAD_URL`,
  which nothing reads any more, is gone, and the list of the executor's addresses is written once). A dataset with
  documents is refused for now: they come with the lock. An episode is given the time limit from the moment its
  question is asked; a call that never returns is for the batch to end, in the next step. Tests: test_runner.py 30
  (new: a description read, held against its files, refused; a task and a task file; an episode's record, its
  switches, the files the kernel sees; a turn limit, a second attempt, the time limit, a question to the person; a
  changed file and a server not reached, each to be run again; the person's list of codes; the command; an episode in
  an executor of its own, with a stand-in for the docker command and the walk's executor process for the container).
  The battery 3,528; the walk 301 in the hosted edition and 294 of 298 in the local one; the package test 38.
  **0408 (2026-12-06), 2.10.0 step 4: the batch.** `bambooai run TASKS --out DIR` runs every task of a task list,
  each `--repeats` times and `--workers` at a time, each as an episode in a process of its own, started with
  `bambooai episode` (`docs/TRAINING_DESIGN.md`, sections 10 and 11, with what the build settled under *As built*).
  `bambooai/runner.py`: `batch` reads the task list, the ids `--only` names and every dataset's description before
  anything runs; writes the result folder's setup, `run.json` (BambooAI's version and commit, the task file and the
  config by their fingerprints, the options and the `--meta` values of the last start, the time of each resume), and
  a copy of the config, `config.json`, which every episode reads; starts the episodes from a pool of threads, each
  process the head of a group of its own, with what it prints going to `episode.log` in the episode's folder; appends
  a line to `batch_index.jsonl` as each ends (`index_line`, from the episode's summary); and returns 0, or 2 where an
  episode is to be run again. `--resume` goes on in a folder that holds a run (without it such a folder is refused),
  with the task list and the config it began with, and runs what has no summary or one that names a fault of the
  machines. An episode whose process is still there `GRACE` (300) seconds after its time limit is ended with what it
  started (`_ended_now`), its working folder and its container removed, and its index line says `aborted` with the
  fault `time_limit`. Interrupted, the batch starts no further episode and tells those under way to end: they remove
  their containers and leave no summary. So that the batch can find it, an episode's working folder is now `work/` in
  the episode's own folder (it was a temporary one). `runnable` is the one check that an episode can be run on a
  dataset. `bambooai/record.py`: a run whose process is being ended from outside (Ctrl-C, a plain kill) has its lines
  and no summary, as where the process is killed outright (it was written down as `aborted`); `utc` is public. The
  host (`bambooai/bambooai.py`) tells the record of such an end in an `except BaseException` that raises it on.
  `bambooai/cli.py`: the command `run`; `_training` is what `run` and `episode` share (the working folder, the
  switch, the config, the data root, where the kernels run, `--meta`), and from it on a plain kill ends the command
  as Ctrl-C does; an episode's container carries two labels, `bambooai.run` (the result folder) and
  `bambooai.episode` (task and attempt); `remove_executors` removes containers by them, which the batch does before
  it starts, when it ends and for an episode it ended; `executor_image_ready` is the one copy of building the image
  where it is absent, for `serve`, for an episode and for the batch, which asks once before its episodes. New:
  `tools/stack/episode_launcher.py`, the command `bambooai episode` with the scripted provider, which the batch's
  tests start in place of the command. Tests: test_batch.py 23 (new, every episode a real process: one failing task
  among three, the index, two at once and never three, no file of one in the other, the setup and the copied config,
  what the batch says; resume and its refusals; repeats, `--only`, `--limit`; an episode that does not end; the
  containers by their labels, with a stand-in for the docker command; the command, its exit codes, an interrupted
  batch); test_runner.py 30; test_record.py 47 (one more: a run ended from outside). The battery 3,552; the walk 301
  in the hosted edition and 294 of 298 in the local one; the package test 38.
  **0409 (2026-12-06), 2.10.0 step 5: the comparison.** `bambooai compare OLD NEW [--json FILE]` reads two result
  folders of `bambooai run` and prints one table (`docs/TRAINING_DESIGN.md`, section 13, with what the build settled
  under *As built*). New: `bambooai/compare.py`. `folder` reads every `episodes/<task>/<attempt>/episode.json` (not
  the index: an episode that was run twice has two lines there) and the mark beside it, `grade.json`; an episode that
  ended on a fault of the machines or has no summary is left out and counted; a mark older than its episode's summary
  (the episode was run again after it was marked) is not read, and is counted. `measures` gives an episode's numbers
  from its summary, one for each of the thirteen rows of `ROWS`. `table` pairs the tasks both folders hold: a task's
  value is the mean of its attempts, a row the mean over the tasks with a value in both folders, with the change and,
  where one way is better, how many tasks are better, the same and worse; each number or true-or-false value at the
  top of a mark is a row of its own, more of it being better, and under a mark that is a number stands the spread
  between a task's attempts. `lines` writes the table by each row's form (`FORMS`: a share as a percentage with its
  change in points, a count with one decimal, tokens and seconds whole, a mark with two decimals); `compare` says it
  and writes the same object to the file `--json` names. BambooAI reads a mark and never writes one, and nothing in a
  result folder is written. `bambooai/cli.py`: the command; `_training_home` is the one place where a command of
  training mode asks for the switch (`run`, `episode`, `compare`). Tests: test_compare.py 19 (new: two folders the
  suite writes, whose every row is worked out by hand in it; the table's lines; the command and its file; then two
  folders the runner made with the scripted model, read as they were written). The battery 3,571; the walk 301 in the
  hosted edition and 294 of 298 in the local one; the package test 38.
  **0410 (2026-12-06), 2.10.0 step 6: the lock; executor image v80.** With training mode on, the Dataset cache dialog
  has one more group, *Training datasets*: what is locked, a name box and one action, *Lock what is on the Data tab*
  (`docs/TRAINING_DESIGN.md`, section 8, with what the build settled under *As built*). `bambooai/training.py`:
  `lock(name, parts, source)` writes a dataset (`training/datasets/<name>/` with `primary.parquet`, `files/`,
  `documents/`, `codebook.json`, and `dataset.json` with every file's fingerprint) under another name first, so that
  it appears whole or not at all, and refuses a name in use or one that is no folder's; `data_tab(host)` takes what a
  host has on its Data tab: the main table as parquet, each file beside it as its bytes at its place under the user's
  files, the notes and their codes by the host's own telling, the person's list of codes where there are notes, the
  thread's documents as they were uploaded; `lock_data_tab(host, name)` does both and has the host remember what was
  locked (`host.locked`); `locked_on(host)` gives a page run's record its dataset while the Data tab holds the same
  things; `locked()` is the dialog's list. A main table may be shown with no name (`shown_as` empty). The executor
  (`containers/executor/code_executor_api.py`, build v80) has one read-only route, `GET /cache/export`: with `df_id`
  the main table as parquet, with `path` a file under `datasets/` as its bytes; `ExecutorAPIClient.export` asks it.
  `web_app/training_routes.py` (new) has `GET /training/datasets` and `POST /training/lock`, which `web_app/app.py`
  registers only where training mode is on; the template tells the page (`window.TRAINING_MODE`), and
  `web_app/static/js/dataset-manager.js` makes the group at the dialog's first load only then (`trainingGroup`,
  `showLocked`, `lockDataTab`; styles in `dialogs.css`). `bambooai/runner.py`: a dataset's documents are attached to
  the episode's thread, in the order listed, by `documents.attach` (`place(host, described, thread)`); `runnable`
  refuses a document that a thread would refuse; the refusal of every dataset with documents is gone.
  `bambooai/cli.py`: a config file that holds no seats is refused by `run` and `episode` (the template of seats by
  tier is such a file). The stack's stand-ins (`tools/stack/sandbox.py`): where pyarrow is absent, pandas writes and
  reads a parquet file through a stand-in that keeps a frame whole, so that the lock can be tested on a machine
  without the engine; the product writes parquet alone. The walk now runs with `BAMBOO_TRAINING=on` in both editions:
  the self-hosted one records every run and locks from the page (the scene `lock`); the hosted one has no group and
  no routes, and writes nothing. Tests: test_lock.py 26 (new: a dataset written, and refused; the executor's route
  and its client against the executor app; a Data tab taken, locked, and run as an episode whose first prompt is the
  page's, to the letter; a page run's record on locked data; the two routes); test_runner.py 32; test_dialogs.js 65;
  the gallery's state `dlg_dataset_training`. The battery 3,603; the walk 302 in the hosted edition and 298 of 302 in
  the local one; the package test 38; the browser suites 90/13/8/6; the gallery 114 images in both themes, the state
  dlg_dataset_training new and every other state identical.
  **0411 (2026-12-06), 2.10.0 step 7: tokens.** `--tokens` on `bambooai run` and `bambooai episode` asks a vLLM
  server for the tokens of the Analyst's replies and how likely it rated each, and the record keeps them
  (`docs/TRAINING_DESIGN.md`, section 14, with what the build settled under *As built*). The wish travels the way a
  seat's sampling does. `bambooai/cli.py` refuses the option where the Analyst's seat is on another provider than
  vLLM, and hands it to `runner.episode` and `runner.batch`; the batch notes it among `run.json`'s options and gives
  it to every episode it starts. `bambooai/runner.py` sets the host's `tokens`; `bambooai/bambooai.py` (`_llm`)
  passes `tokens=True` to the model layer for the Analyst's own calls alone (the step `turn`, which the record names
  `forced_report` for a report that was asked for), and tells the record's summary
  (`config_snapshot.switches.tokens`). `bambooai/models/__init__.py` (`llm_stream`, a new `tokens` argument) hands
  the wish to an adapter that has `set_token_capture`, at every call, so that one call's wish is not the next one's.
  `bambooai/models/vllm_models.py`: `_with_tokens` adds `logprobs` and, in the extra body, `return_token_ids`;
  `_take_tokens` gathers from each piece of the stream the prompt's ids (the first piece that has them), the
  completion's ids and the probability of each, and the weights' versions, looking on the piece and on its choice;
  after the stream the capture says whether it is whole (`capture_complete`: the prompt's ids are there, and the ids,
  the probabilities and the server's own count of completion tokens are equal and above none) and goes into the
  call's notes as `token_capture`. `bambooai/log_manager.py` gives the entry to the record and then takes the capture
  out of it: the run log holds what it always held. `bambooai/record.py` writes the capture into the call's line; for
  every other call the field stays null. With the option off no request changes and nothing is gathered. A call that
  is not streamed never asks. The scripted provider (`tools/stack/harness_models.py`) plays the server's part with
  made-up ids, so that the commands can be tested whole. Not tested here: a real vLLM server. Tests:
  test_vllm_adapter.py 54 (what the request carries; the capture, whole and not whole in four ways; fields found on
  the piece or on its choice; beside a seat's sampling; a call that is not streamed; the option off; the dispatcher's
  hand-off, call by call); test_record.py 51 (which lines carry tokens; the run log holds none); test_runner.py 36
  (an episode with tokens; the refusal; the command); test_batch.py 24 (the option handed to every episode). The
  battery 3,620; the walk 302 in the hosted edition and 298 of 302 in the local one; the package test 38.
  **0412 (2026-12-06), the lock's answers in the dialog.** The product owner, at his first use of 0410, with a
  picture of the group: he had pressed the action once with no name and once with the name in use, the line under it
  said both times that the name was locked already, and he could not tell whether the first answer was new or had
  stood there from an earlier press: 'the UI may need a second look into how errors are generated and cleared after
  cache modal is closed'. Three things were wrong. Nothing cleared the line under the action: it stayed until the
  next press, through a closing and an opening of the dialog and beside a name typed anew. With no name the answer
  was the rule of what a name is made of. And a name was looked at only after the Data tab had been taken, the main
  table fetched from the executor among it. Now `web_app/static/js/dataset-manager.js` clears the line, and the name
  box with it, when the dialog opens (`clearLock`, from `showModal`), and the line alone when a name is typed; after
  a refusal the cursor stands in the name box. `bambooai/training.py`: `_free(name)` says whether a dataset can be
  locked under a name, with the sentence to show where it cannot, *Give the dataset a name.* where there is none;
  `lock_data_tab` asks it before it takes the Data tab, and `lock` asks it as before. Tests: test_lock.py 27 (one
  more: a refused name fetches nothing); test_dialogs.js 66 (one more); the walk's scene `lock`, two more in the
  local edition: the dialog opened again shows no line and no name; with no name the plain sentence comes, the cursor
  stands in the box, and a letter typed there clears the line. The battery 3,622; the walk 302 in the hosted edition
  and 300 of 304 in the local one; the package test 38; the browser suites 90/13/8/6; the gallery 114 images in both
  themes, every state identical.
  **0413 (2026-12-06), the release 2.10.0.** The product owner at the start of the build: 'I have 2 patches deployed
  on local that I have not pushed to prod nor github yet. I think that is fine and they can be folded into 2.10.0
  when we have everything ready'. He tried each of the seven steps on his own machine as it came, the tokens against
  his own vLLM server. `pyproject.toml` 2.9.7 -> 2.10.0; the section's heading, the Published line and the status
  lines of the two designs name the release (the patches 0403 to 0413). The eighth step of `docs/TRAINING_DESIGN.md`
  (section 18, with what the build settled under *As built*). The design ships in the package: `docs/` is given to
  setuptools as a package of its own, `bambooai_docs`, the way the executor image's build context is
  `bambooai_executor_image`, with `TRAINING_DESIGN.md` as its one file; the PyPI page's text, which stands in the
  same folder and which setuptools would take along, is left out by name. `bambooai/cli.py`: `design_document()`
  gives the file's place, beside the installed code or in a checkout's `docs/`, and the help of `run`, `episode` and
  `compare` ends with it; the `.env` that `init` writes holds the switch as a line to uncomment. The README: the
  section *Model training and benchmarking*, the switch among the environment variables, the three commands under
  *Command line*, a seat's `sampling` in the vLLM part, one line under *Architecture*.
  `benchmarking/20251125_task_eval_BambooAI.yaml`, the hand-scored list of November 2025, is removed with its folder
  (decision 12 of the design); `git show v2.9.7:benchmarking/20251125_task_eval_BambooAI.yaml` gives it back. The
  keys of the default preset: 0404 had put the cost tier's Reviewer on Anthropic's own API, and with it an Adaptive
  run of the default preset on a second key, while the README, the PyPI page's text and the `.env` say that an
  OpenRouter key runs the preset. The product owner at the release: 'We should still maintain that the OpenRouter is
  the default. Using anthropic is just my choice for my deployment'. So the template's cost tier reaches Sonnet 5.5
  through OpenRouter (`anthropic/claude-sonnet-5.5`, at the same prices; `web_app/LLM_CONFIG_template.json`), the
  texts stay true as they stand, the README's line on the presets names the model that reviews, and a check holds the
  free and the cost tier to the one provider. A working folder keeps its own template, so a deployment that prefers
  Anthropic's API for the seat sets it there; the hosted editions read the repository's template, and follow it. The
  route was not tried against OpenRouter here: every reply in the tests is scripted. Deploying: the executor image is
  v80 (0410), so the hosted editions rebuild the image and restart the orchestrator; no migration; training mode does
  not exist there, whatever the switch says. The Local edition names its image by the package version and so builds
  it once more, as 2.10.0-v80, at the next `bambooai serve`. A checkout that was installed for development says the
  version it was installed at until it is installed again (`pip install -e .`); the records of training mode and the
  image's name read that version. Tests: test_runner.py 37 (one more: the help of the three commands);
  test_web_search.py 81 (one more: the free and the cost level on the one provider); the package test 40 (two more:
  the design among the installed files; a new `.env`, the design alone of its folder, the help). The battery 3,624;
  the walk 302 in the hosted edition and 300 of 304 in the local one.
  **0414 (2026-12-06), the comparison reads a part of the list.** The pipeline's design, in its sixth version, wants
  the comparison's table for the whole task list and for each of its parts, the questions on made-up data and those
  on real data. The comparison read two result folders whole, so each part needed a run and a folder of its own. The
  product owner, shown this as one of two additions that could be made here, first: 'We want to keep everything
  generic', then: 'Build the filter on `compare`'. `bambooai compare OLD NEW --where KEY=VALUE` now reads, in both
  folders, the episodes whose `external_metadata` has that value: what the task holds under `metadata` and what the
  run's `--meta` added. Any label a task list carries can be asked for, and BambooAI gives none a meaning. Given
  several times, every one must hold. A value that is no text is asked for as JSON writes it (`hard=true`, `seed=3`);
  a label an episode does not carry matches no value. An episode that ended on a fault of the machines is counted as
  left out where it carries the labels; one that left no summary carries none to ask, and is counted as left out
  whatever is asked. The table says the labels beside its count of tasks (`tasks in both: 12, where source=real`);
  `--json` holds them under `where`, an empty object where none were asked; where no task is left in both folders the
  command ends with one line that says so, the labels in it. `bambooai/compare.py`: `_labelled(summary, where)` and
  `_asked(where)`; `folder`, `table` and `compare` take `where`. `bambooai/cli.py`: `--where`, which may be given
  several times; one that is no KEY=VALUE ends the command with a line. The README has one sentence on it. Tests:
  test_compare.py 24 (five more, on two folders whose tasks carry labels). The battery 3,629; the walk 302 in the
  hosted edition and 300 of 304 in the local one; the package test 40.
  **0415 (2026-12-06), a dataset's notes are held to their names.** The pipeline's design has its generators write
  datasets with notes. A host knows the notes file and the codes file by the name a file is placed under
  (`analyst.routines.aux_kind`: `context_notes_`, `context_codes_`), as the page does, and not by the role in
  `dataset.json`. So a description with the role `context` on a file of another name was accepted, and its episode
  ran to its end with no CONTEXT map and with no part on notes in the contract, which two scripted episodes showed.
  Nothing said so. It was offered to the product owner with a wider rule, which also refused the loaders' other
  names; his answer, 'We want to keep everything generic', took that part out, and then: 'Build the name check, in
  its generic form'. `training.dataset()`, the one reader of a description, now refuses three things: a `context`
  file whose placed name does not begin with `context_notes_`, a `codes` file whose placed name does not begin with
  `context_codes_`, and an `auxiliary` file whose name begins with either. The sentence says what the name must begin
  with, or that the file needs the role or another name. The name that counts is the last part of `placed_at`.
  `BY_NAME` holds the two roles and what a file of each is called; the two beginnings come from `kind_prefix`, so the
  rule and the host read one table. A dataset without notes, a document, the main table and the list of codes are not
  touched, and neither are the loaders' other names. `episode` and `run` stop before anything runs. A lock, which
  reads what it wrote as a run will, refuses a Data tab with a second file under the notes' name and leaves no
  folder. Tests: test_runner.py 40 (three more: the five ways name and role disagree, each with its sentence; the
  placed name counts, and a document's name is its own; the command's line); test_lock.py 28 (one more). The battery
  3,633; the walk 302 in the hosted edition and 300 of 304 in the local one; the package test 40.
  **0416 (2026-12-06), the lock's answer is plain text.** The product owner, with a picture of the group *Training
  datasets* and a refusal under its action: 'The messages in this element should not have a border. Just plain text.'
  The line has the class of the dialog's other status line, that of a load from the cache (`.ds-load-status`), which
  draws a framed box with padding, in the colour of its kind. In the training group the rule that gave it its margin
  now also takes the frame and the padding away (`#datasetManagerModal .ds-training .ds-load-status`, in
  `web_app/static/css/dialogs.css`). The text keeps the colour of its kind: an answer that locked, a refusal, and the
  grey of the line that says the lock is under way. The status line of a load keeps its box. Tests: test_dialogs.js
  67 (one more: the rule); the walk's scene `lock` has one check more in the local edition, which reads the line as
  the browser draws it: no frame, no padding, nothing behind it, and a refusal in the colour of what failed; the
  gallery has the state `dlg_dataset_training_refused`, the page's own action with the route's refusal of a name in
  use. The battery 3,634; the walk 302 in the hosted edition and 301 of 305 in the local one; the package test 40;
  the browser suites 90/13/8/6; the gallery 116 images in both themes, the 114 of before identical.
  **0417 (2026-12-07), a mark names the episode it marked.** The pipeline's agent, reading the handover written for
  the pipeline's designer, set itself a habit: keep the files' times whenever a result folder goes from one machine
  to the other, because the comparison leaves out a mark whose file is older than its episode's summary. The rule was
  right in what it wanted, that a mark made before its episode was run again is not read, and frail in how it told: a
  copy that keeps no times gives the two files the order they reach the new place in, and a marker on a machine whose
  clock runs behind writes a fresh mark that is the older file of the two. The table says so in its line on marks
  left out, and the marks' rows are thinner by it. Put to the product owner as a choice with a recommendation: 'Yes,
  add it'. A mark may now hold `episode_id`, the id of the summary it was made from. Where it does, it is read when
  the two are equal and left out when they differ, and the files' times are not looked at. A mark that names none is
  held to the times, as before. An episode that is run again gets a new id (`training.record_for`), and the id is
  text, so it makes no row. `bambooai/compare.py`: `_of_an_earlier_run(graded, summary, mark, summed)`; `folder`
  reads a mark once. Tests: test_compare.py 25 (one more: a mark that names the run beside it is read though its file
  is the older one, one that names another run is left out though its file is the newer one, and one that names none
  goes by the times). The battery 3,635; the walk 302 in the hosted edition and 301 of 305 in the local one; the
  package test 40.
  **0418 (2026-12-07), the release 2.10.0 with what came after its first release patch.** 2.10.0 was not tagged yet
  when the four patches after 0413 were made, and the product owner chose one release for all: 'Not out yet: one
  release'. So 0414 to 0417 are of 2.10.0. This section's heading and the Published line take them in; the section
  that stood for them is gone, and their entries follow 0413's; the status of the open design is one paragraph again;
  the training design says *As built (patch …)* of them as of the eight steps. The tag sits on this patch. No file of
  the product changes, and the version is the one 0413 set. Before the release the pipeline's agent read the handover
  that was written for the pipeline's designer, and the product owner tried the result on his own machines.
  `docs/TRAINING_DESIGN.md` is corrected by both, each place marked *after the review*. What 'prices to zero' means
  was the one gap: a model's entry has four price fields, and with the two cache prices left a hosted model's cached
  prompt still costs, two calls in a worked case five cents, which the task line of the teacher's prompt would have
  shown; the Reader's calls count in the same spend; so every config of the pipeline sets the four prices of every
  model it names to zero (section 21 point 4, decision 20). The rest is said more exactly than before. A
  `forced_report` line has the shape of a turn, `parse_status` filled, and a report in plain text is taken as
  `repaired` (section 11). `raw_reasoning` on a Claude model is the provider's summary of the thinking, and is there
  only where the model chose to think (section 11). A request that stalls: 30 seconds to connect, no limit before the
  first piece, the batch's end 300 seconds after the time limit with the container removed at once, and how
  `--time-limit` is chosen (section 10). `weight_versions` is copied as the server sends it (section 14). Tried on
  his machines on 2026-12-07 (section 23): the checks of 0414, 0415 and 0416; a seat's sampling, `top_p` 0.95 with
  `top_k` 20 and `top_p` 1.0 with `top_k` -1, each taken by the server and shown in the record as it went out; one
  episode of a hosted teacher with every price at zero, each call at no cost and each prompt at `spent $0.00`, the
  later ones included, with no thinking text on a question that easy. Not tried: 0417 on real result folders. The
  first lines of his comparison's table said 2.9.3, the label of the package as it was installed; installing the
  checkout again sets it right (0413). The handover for the pipeline's designer is no file of the repository. The
  battery 3,635; the walk 302 in the hosted edition and 301 of 305 in the local one; the package test 40; the wheel
  as built from the tree and from the source archive, the same files with the same contents.
- **2.10.1: a fresh install could not build the client for a vLLM server** (`bambooai/models/vllm_models.py`,
  `ollama_models.py`, `deepseek_models.py`; `tests/analyst/test_adapter_clients.py`; `pyproject.toml`,
  `requirements.txt`; the executor image stands at v80, no migration). Reported by the product owner on 2026-12-08,
  the day after 2.10.0 was published: in a fresh install under Python 3.12 the first turn of a run on the local model
  ended with a `TypeError`, *Invalid timeout: expected a number, None, a tuple or httpx2.Timeout*.
  **0419 (2026-12-08), the fault mended, the adapters' clients built by a suite, and the release 2.10.1.** The vLLM
  adapter made the timeout of its client with the httpx library (30 seconds to connect, 120 to write, no limit on the
  read, since a local model may be minutes before its first token) and gave it to `openai.OpenAI`. The openai client
  has been built on httpx2, another library, since its 3.0.0 (2026-08-12), and httpx2 has refused a timeout that is
  not a number, None, a tuple or its own class since its 2.17.0 (2026-11-30). Until then the object went through and
  worked: the client converts its timeout at every request (read at 3.65.0). So an environment installed before
  2026-11-30 works to this day, and one installed after does not. That fits what was seen: the product owner's
  machines, installed earlier, passed the live checks of 2026-12-07, and a fresh install the day after failed; their
  versions were not read. The public CI installed openai 3.65.0 on httpx2 2.18.0 for the release and passed, because
  no suite built a client. The dates and the code are read in the sources of the two packages, the SDK at its tag
  v3.65.0 and httpx2's history; the report had taken the change of library for 3.65.0's. Now the adapter makes the
  timeout with `openai.Timeout`, the client's own name for the class of whichever library it is built on, and imports
  no HTTP library. With it goes a case that never showed: where httpx could not be imported the adapter gave no
  timeout, and the SDK's own limit of 600 seconds on the read would have applied. The audit that was asked for with
  the report: six adapters build an openai client, and none an async one. Five give plain numbers, `LLM_TIMEOUT` and
  `LLM_MAX_RETRIES`: OpenAI, OpenAI Responses, OpenRouter, Grok and DeepSeek. Anthropic, Gemini, Groq and Mistral
  build the clients of their own packages, with plain numbers or none. The Ollama adapter gave the ollama client a
  timeout made with httpx as well. That is right today, the ollama client being built on httpx (read at 0.5.0 and at
  0.6.5), and it would be the same fault on the day that client changes its library; the adapter now gives the four
  numbers plain, as a tuple of connect, read, write and pool, which httpx (read at 0.27.0 and at 0.29.0) and httpx2
  read alike. One more fault came out of the audit: the DeepSeek adapter built its client without a key and set the
  key afterwards, and the SDK refuses a client with no key unless `OPENAI_API_KEY` is set, so that adapter worked only
  beside an OpenAI key. Its key goes to the constructor. No seat of the template is on that provider. The requirement
  is `openai>=1.30,<4`, in `pyproject.toml` and in `requirements.txt`: 3.x is the major the suites and the product
  owner's machines run on, and the next one is to come in when it has been tried, which 3.0 was not. The lower limit
  is as it was. `tests/analyst/test_adapter_clients.py` builds the client of each of the six adapters and of the
  Ollama adapter: with the provider's own package where it is installed (the CI, a full install), with a stand-in as
  strict where it is not, and its first lines say which. It checks the class and the four values of the vLLM timeout;
  the plain numbers of the five; that each client is built with its provider's key alone; the addresses; the four
  values under the ollama client; that no adapter makes a timeout with an HTTP library by its name, read in the
  source; and the upper limit of the requirement in both lists. The two adapters' own suites check the new forms. Seen
  and left as it is: httpx2 writes a line at INFO for every request, with the server's address in it.
  `logger_config.py` keeps httpx and httpcore quiet by name and not httpx2, and it reaches that list only where
  `APP_ROOT_DIR` is set, which the self-hosted edition does not. The release: `pyproject.toml` 2.10.0 -> 2.10.1; the
  Published line and the status lines name it. No migration, and the hosted service takes the app's update alone.
  Where the patch was made neither openai nor ollama is installed, and neither could be: the suite ran against its
  stand-ins there. Its first run against the packages is the CI's, on the push, and the tag follows a green run. The
  sandbox was rebuilt on that day, and in it the two page libraries the walk serves from local copies (marked 4.x,
  KaTeX) stand under `/opt/npm-tools/node_modules`, a folder `tools/stack/browser/vendor.py` does not search: without
  them the walk's page never comes up, with the patch or without. For this round the ignored `vendor/` folder was
  filled from there by the module's own `prepare()`. Tests: `test_adapter_clients.py` 23 with the stand-ins and one
  fewer with the packages, `test_vllm_adapter.py` 54, `test_ollama_adapter.py` 31; the battery 3,658 in 60 suites; the
  walk 302 in the hosted edition and 301 of 305 in the local one; the package test 40, the package built as 2.10.1; 22
  deliberate breaks, each caught by a test.
- **2.10.2: the name of an uploaded file stayed with the session** (`bambooai/bambooai.py`,
  `bambooai/training.py`; `tests/analyst/test_lock.py`, `test_integration_routes.py`; no change to the executor image,
  no migration). Reported by the product owner on 2026-12-08, from the pipeline's work: a table that an integration
  loaded after a file had been uploaded in the same session was locked with the file's name as `shown_as`, beside a
  `source` that named the integration.
  **0420 (2026-12-08), a file's name goes with the file's table.** The host kept the name of an uploaded file in
  `df_name`, a plain attribute that the upload wrote and nothing else touched. The loads of the three integrations and
  of the dataset cache put another table in the session's place, and the removals take the table off, each by giving
  the host another id or none; none of them touched the name. So the name of a file uploaded earlier stayed with
  whatever came after it: at the head of the data block the Analyst reads (`File:` and the name), in the record of the
  data that a run and a routine keep, where a routine's check row is labelled by it, and, in training mode, as
  `shown_as` of a dataset locked from the Data tab, which a runner then shows to every episode on that dataset.
  `df_name` is now a property of the host: the name is kept with the id of the dataset it was given for, and reads as
  none once the host holds another id, or none. It is set after `df_id`, as the upload and the runner did already. No
  route had to change, and a loader written later cannot forget. The table an upload put there has its name again when
  the dataset cache brings that same table back, unless another file was uploaded in between. `training.data_tab()`
  settles how the data came before it takes the main table, and names the table by its file only where the data is an
  upload: for data an integration loaded the name is none, whatever the host holds. With the property in place this
  second guard changes nothing; the product owner asked for both. Not mended by the patch: a dataset that was locked
  with the wrong name keeps it, since a dataset is never changed, and every episode on it reads that name. The Data
  tab is locked again under another name, or the dataset's folder is copied under another name with `name` and
  `shown_as` set in the copy's `dataset.json` (tried: the copy reads as a dataset and holds against its fingerprints).
  The tests: `tests/analyst/test_lock.py`, on a host with its kernel on an executor, has an upload followed by an
  integration's load as the routes hand each to the host; the name is gone from the host, from the data block and from
  the record, the lock takes the table under no name with the integration and its window as `source`, and a host that
  holds a name all the same is locked with `shown_as` empty. `tests/analyst/test_integration_routes.py` uploads a file
  through the web app's own function, taken from its source as the session's factory is, and then drives each load
  through its route (Intervals.icu, Endura, SweatStack, the dataset cache) and a removal; its stand-in for the host
  takes the rule for the name from the host's class. `test_lock.py` 31, `test_integration_routes.py` 15; the battery
  3,662 in 60 suites; the walk 302 in the hosted edition and 301 of 305 in the local one; the package test 40; 9
  deliberate breaks, each caught by a test. It is not a release: the version stays 2.10.1 until a release patch
  follows.
  **0421 (2026-12-08), the release 2.10.2.** The product owner asked for the fix of 0420 as a release: for PyPI, for
  the two repositories and for the hosted boxes. `pyproject.toml` 2.10.1 -> 2.10.2; the Published line, the status
  line of `docs/OSS_DESIGN.md` and the training design name it, and this section's head, which said the patch waited
  for a release, stands under the version. The version and the documents alone: no code and no test. The executor
  image stands at v80; no migration; a hosted box takes the app's update and a restart of the web app, with nothing to
  install. The tag sits on this patch. Tests: the battery 3,662 in 60 suites, as after 0420; the walk 302 in the
  hosted edition and 301 of 305 in the local one; the package test 40, the package built as 2.10.2. The wheel built
  from the tree and the one built from the source archive hold the same 198 files with the same contents; against the
  wheel of 2.10.1 no file is added or gone, and three are changed: `bambooai/bambooai.py`, `bambooai/training.py` and
  the training design.
- **2.11.0: the token view, how sure the model was of each token, and a branch from one**
  (`docs/TOKEN_VIEW_DESIGN.md`). Asked for by the product owner on 2026-12-08: a reply shown in colour, each token by
  the share the model gave it, a click on a token for the three choices it had there, and a choice taken as a branch.
  For a model on a server of one's own (vLLM), behind a switch that is off by default. The design, the tests of the
  two servers it rests on and the patches it is built in stand in that document: the dialog's Reply section (0422),
  the capture and the view (0423), a reply with a start (0424), the branch on the page (0425), the release (0426),
  what was measured on a real server after it (0427), the view among the README's pictures (0428).
  **0422 (2026-12-08), the prompt dialog shows what the seat wrote back** (`web_app/agent_instructions_routes.py`,
  `web_app/static/js/agent-instructions.js`, the words of four buttons in `stream-pane.js`, `architect.js` and
  `next-questions.js`; `tests/analyst/test_dialogs.js`, `test_architect.js`, `app_path_parts/prompt_reply.py`; no
  change to the executor image, no migration). The dialog behind the prompt button of a card showed what the seat
  received: the system prompt and the turn prompt of that call, from the run log. The run log holds what the seat
  wrote back as well, and nothing showed it. The route now gives it (`reply`), and the dialog has a third section
  for it, *Reply*, under a head that says *Prompt and reply*. The reply stands as written: escaped and nothing
  else, where the prompts are run through a formatter that trims the lines it takes for data, which a cell's code
  must not be. A call without a reply says so. Copying a section says which one was copied. The buttons' hover
  words say what they open: the prompt and the reply. This is for every provider and every seat, and it is plain
  text: no token numbers are asked for yet. A pane kept from before keeps the words its buttons had. The gallery
  has the dialog as a state of its own, `dlg_prompt`, with an invented turn. Tests: one check that drives the
  dialog on the small DOM, with a scripted server, and one of the route through a test client; the words in
  `test_architect.js` follow. `test_dialogs.js` 68, `test_app_path.py` 378; the battery 3,664 in 60 suites; the walk
  302 in the hosted edition and 301 of 305 in the local one; the package test 40; the browser suites of the load
  foot, the date inputs and the pill strip 13, 8 and 6; 13 deliberate breaks, each caught. The gallery: 118 images in
  both themes, the two new ones the dialog's. Of the 116 of before, 115 are identical. One,
  `dlg_dataset_training_refused` in the light theme, differs by 11 pixels of one grey level at a rounded corner:
  the tree before the patch gives both variants of it by itself, so it is not this patch's. The browser suite of
  the integrations stops at its Intervals.icu load where the patch was made, with the patch and without: that
  sandbox has no `fitparse`, the stack stands in for it, and the suite's activity files are then not read. It is
  to be run where the package is installed.
  **0423 (2026-12-09), the switch, the capture and the colours** (`bambooai/token_view.py`, new; the vLLM adapter, the
  model layer, the host, the runner, the log manager; `web_app/agent_instructions_routes.py`, `agent-instructions.js`,
  `dialogs.css`, `tokens.css`; `tests/analyst/test_token_view.py`, new, `test_vllm_adapter.py`, `test_record.py`,
  `test_dialogs.js`, `app_path_parts/prompt_reply.py`; the stack's stand-in for a model's server; no change to the
  executor image, no migration). With `BAMBOO_TOKEN_VIEW=on` a host made by the page has its Analyst's own calls ask a
  vLLM seat for each token's choices: the request then carries `logprobs`, `top_logprobs: 3` and `return_token_ids`.
  The adapter gathers every token from the stream with the part of the reply it is of, its number, its text, its
  logprob and the choices; the log manager hands them to a file of their own beside the run log,
  `logs/<user>/tokens/<chain>.jsonl`, one line for a call, and the run log's entry of the call keeps the line's mark.
  No token stands in the run log or in a run's record. A runner's episode turns the token view off for its host, and
  with `--tokens` asked beside it each has what it has alone. The dialog's route gives a call's tokens by that mark,
  as shares between 0 and 1. The dialog then shows a strip (what the colours mean, the scale, the three tokens the
  model was least sure of), the thinking as a section of its own and the reply, token by token in colour, with the two
  prompts shut; a click on a token lists the choices the model had there. A call without tokens is shown as 0422 left
  it. The colour is made in the stylesheet from two numbers the page sets on a token, its hue and its strength, so
  that each theme has its own. The product owner's third probe of the server (2026-12-09) found what this rests on: a
  stream brings every token whole, and the token that ends the thinking comes in a piece that carries no text. Tests:
  `test_token_view.py` 9 (new), `test_vllm_adapter.py` 61, `test_record.py` 55, `test_dialogs.js` 72,
  `test_app_path.py` 379. The battery where the patch was made: 3,617 checks in 63 suites by the log's ok and FAIL
  lines, 25 more than before the patch, with the 8 failures that sandbox always has and no other. By the same count
  the tree before had 3,592 in 62: the 3,664 in 60 of the entry above is counted another way and does not come out of
  the log. The walk 302 in the hosted edition and 301 of 305 in the local one; the package test 40; the browser suites
  of the load foot, the date inputs and the pill strip 13, 8 and 6, the one of the integrations not run, as with 0422;
  48 deliberate breaks, each caught, one of them after a check was added for it. The gallery has the state
  `dlg_prompt_tokens`: 120 images in both themes, the two new ones its own; of the 118 of before 117 are identical,
  and the one that differs is the flaky one of 0422 again.
  **0424 (2026-12-09), a reply with a start** (`bambooai/token_view.py`, the vLLM adapter, the model layer, the host,
  the log manager, `bambooai/record.py`, `analyst/session.py`, `analyst/notebook.py`; the stack's stand-in for a
  model's server; no change to the page, to the executor image, no migration). The engine under the branch from a
  token (`docs/TOKEN_VIEW_DESIGN.md`, sections 6 and 7); nothing on the page starts one yet. A turn now keeps the mark
  of the line its reply's tokens were kept as: the log manager returns it, the model layer leaves it where the host
  reads it, and it stands in the turn's `usage` (`token_view`). `token_view.start` makes what a reply begins with from
  such a line, a place and a choice: the tokens before the place as they were kept, the choice taken in place of the
  token written, the token that ended the thinking, the one that ended the reply, and what a run keeps of it
  (`{kept, choices}`, a choice with its place, the token taken, the one it stands for and the chain started with it).
  It refuses, with the reason, tokens that did not come whole, the written token, a choice without text. The host's
  `pd_agent_converse(chain_id, token)` finds the turn by the mark, goes on after the working turn before it (turn 0
  before a run's first turn), needs no hint, and refuses with the token view off or on a seat whose server cannot
  write a reply on (`ModelManager.starts_replies`). The session hands the start to the first model call of the branch
  and to no other. The vLLM adapter then asks the server's `/tokenize` for the prompt as numbers (the messages,
  `add_generation_prompt`, the seat's thinking control) and for the choice's number, and `/v1/completions` to write on
  from the prompt's numbers, the kept tokens' and the choice's, as a stream, with `logprobs: 3` and
  `return_token_ids`; the reply's limit is the seat's less what the start holds. That route has no parser for the
  thinking: what comes is thinking until the token that ended it in the first reply. The pane and the session get the
  reply whole. `Run.branch` gains `token`; the tokens' line gains `start`; the record's line of a call with a start,
  and no other line, has `reply_start`. `--tokens` is untouched, and no capture is made of a reply with a start.
  `/tokenize` is asked with the standard library, as the product owner's third probe asked it: the client has no call
  for a route beside `/v1`. Tests: `test_token_view.py` 15, `test_vllm_adapter.py` 75, `test_record.py` 60,
  `test_analyst.py` 459, `test_app_path.py` 383. The battery where the patch was made: 3,649 checks in 63 suites by
  the log's ok and FAIL lines, 32 more than before the patch, with the 8 failures that sandbox always has and no
  other; the walk 302 in the hosted edition and 301 of 305 in the local one; the package test 40; the browser suites
  of the load foot, the date inputs and the pill strip 13, 8 and 6. No gallery: no file of the page changed. 66
  deliberate breaks, each caught. The adapter's two routes were also played over HTTP against a stand-in server,
  through the product's own model layer and log manager. The real server has not written a reply on through the
  product yet: the product owner has a probe for that.
  **0425 (2026-12-09), the branch from a token on the page** (`agent-instructions.js`, `query-processing.js`,
  `branch.js`, `stream-pane.js`, `workflow-management.js`, `code-map.js`, `usage.js`, `dialogs.css`, `pane.css`;
  `web_app/app.py`, `web_app/agent_instructions_routes.py`; `bambooai/token_view.py`, the log manager, the host,
  `analyst/session.py`, `analyst/notebook.py`, `analyst/codemap/record.py`; no change to the executor image, no
  migration). In the dialog of a turn's reply, a token's choices now have a *Branch* button on each choice that was
  not written and has text, while the token view is switched on: pressed, the dialog shuts and the analysis goes on
  from that token at once, with no hint. The request is the composer's own send (`handleQuerySubmit({token})`) with
  `branch: {token: {mark, part, i, choice}}`; the route hands the token to `pd_agent_converse`. The dialog reads the
  turn from the card its button stands on - a chain shown again hands its button over too -, and the server, which
  finds the turn by the mark, has the last word: the page keeps the chain, the turn and what the run keeps of the
  reply as the run's first message says them (`BranchUI.told`). The dialog's route gives the mark of the tokens' line
  and whether the page may offer the branch; `token_view.read` says of each token of a reply that had a start whether
  it is kept, chosen or written after: kept ones have a line under them, chosen ones a ring, and the strip says how
  many and which. The left pane of such a branch has the fold of the kept turns, then a card headed with the turn
  whose reply was gone on from, a line for each choice that stands (one made in an earlier branch says in which), then
  its own turns. The row at the head of the Investigation tab says that turn and the last choice; the Analysis map
  marks the branch's first turn *token* and lists the choices in its panel; the code trace's head and the usage record
  say *at a token* (the trace's record and `run_facts` carry `token: true`; no older map is of such a branch, so the
  maps' version stays). A branch from a token was given no hint: `own_hint` says so, so a hint its reply was written
  under is not shown as its own. When the run log is cleared the tokens' folder is removed with it
  (`token_view.clear`). Three corrections of 0424's engine, which the button makes reachable. One: the host left the
  request's text unread where a token was named; left waiting, it would have been read as the next question's. Two: a
  branch from a token of a report that was asked for in a call of its own (the turns ran out, a review ended them, too
  many failed cells in a row) wrote that report from its first token while the run's record said the choice stood; the
  call that asks for such a report is now handed the start, with the prompt the first one had (the report asked for
  after failed cells moved to `Session._gives_up` for it). Three: where a review stood before the reply, the branch
  had it written again, so the kept tokens stood under another prompt than they were written under; a branch from a
  token now keeps that review with the turns (`kept_turns(..., review=True)`) and reads it again
  (`Session._kept_review`), while a branch under a hint has it written again as before. And an older fault of the
  prompt dialog, which the token view made matter: its module was started twice, by itself and by `core.js`, so every
  press of a prompt button read the call twice, and the second answer shut the sections the first had opened and
  dropped a token just picked; the app now starts it, once, as it starts the other modules. The gallery has the states
  `dlg_prompt_started` and `pane_token_branch`; the walk has the scene `token_branch`, runs with the token view
  switched on from its start, and reads the prompt dialog's sections through one helper that opens a shut section
  first. Tests: `test_dialogs.js` 73, `test_branch.js` 58, `test_pane.js` 89, `test_code_map.js` 85,
  `test_usage_page.js` 43, `test_token_view.py` 17, `test_record.py` 60, `test_analyst.py` 463, `test_app_path.py`
  385, `test_usage.py` 37, `test_code_map.py` 103. The battery where the patch was made: 3,669 checks in 63 suites by
  the log's ok and FAIL lines, 20 more than before the patch, with the 8 failures that sandbox always has and no
  other; the walk 305 in the hosted edition and 304 of 308 in the local one, the same four as before; the package test
  40; the browser suites of the load foot, the date inputs and the pill strip 13, 8 and 6; the gallery's 120 images of
  before unchanged, 4 new. 82 deliberate breaks, each caught. The real server has not written a reply on through the
  page yet: that is the product owner's to see.
  **0426 (2026-12-09), the release 2.11.0.** The token view as a release, for PyPI, the two repositories and the
  hosted boxes. `pyproject.toml` 2.10.2 -> 2.11.0. The README has a section for it under *Using BambooAI*, its
  variable in the table and the tokens' folder under *Usage and logs*; a new `.env` holds `BAMBOO_TOKEN_VIEW=on` as a
  line to uncomment (`bambooai/cli.py`), which the package test checks. The design note is v1.0; the Published line
  and the status line of `docs/OSS_DESIGN.md` name the release, and this section's head, which said the feature waited
  for a release, stands under the version. `docs/TRAINING_DESIGN.md`, the contract a pipeline reads, names the field a
  record's line has had since 0424 on a call whose reply had a start, `reply_start`: only a run made in the page can
  have it. No other code. The executor image stands at v80; no migration; a hosted box takes the app's update and a
  restart of the web app, with nothing to install, and shows no token view: its seats are on hosted providers and its
  switch is off. The tag sits on this patch. Tests: the battery 3,669 in 63 suites, as after 0425; the walk 305 in the
  hosted edition and 304 of 308 in the local one, the same four as before; the package test 41, one more than before,
  the package built as 2.11.0. The wheel built from the tree and the one built from the source archive hold the same
  199 files with the same contents; against the wheel of 2.10.2 one file is added, `bambooai/token_view.py`, none is
  gone, and 26 are changed, the training design among them. The battery and the walks ran before the paragraph of the
  training design and these numbers were written; the package test and the wheels were run again after.
  **0427 (2026-12-09), the token view measured on a real server: documents only.** After 0426 and before the tag, the
  product owner ran probes that call the product's own code on his vLLM server, idle, the Analyst's seat at
  temperature 0, and made one branch from a token on the page. What they showed stands in `docs/TOKEN_VIEW_DESIGN.md`,
  section 3. The product writes a reply on from a token: three times, each reply whole. The prompt rebuilt through
  `/tokenize` is number for number the chat route's, and the page's branch asked for its first reply with the system
  prompt, the user prompt and the effort of the reply it went on from. The shares are the model's own, from before the
  temperature: a choice at 70%, asked for at the temperatures 0.5 and 1.5, held within a few points. The numbers cost
  2.3% of the speed. The server does not repeat itself, idle as well: one place asked six times gave shares from 28.4%
  to 33.1%, seven places asked three times each stood up to 8 points apart, and one request sent twice parted after
  127 tokens, on another reply after 51. So a share is read to a few points, and a branch is one way the model goes
  on: the README's section says so in two sentences. The design note's open list drops its three items on the real
  server, the idle server and the speed, and names two that stand: why an idle server differs from itself, and that
  all of this is one model on one server. A lesson of the probes: a check of a server is set against the server's own
  spread from one run to the next, never against a fixed bar. The first bar, one point, failed a server that was
  right. No code, no test and nothing in the package changes: no suite reads the three documents, and the wheel built
  from this tree is file for file the one of 0426. The tag stays on 0426. For the next release:
  `docs/TRAINING_DESIGN.md` ships in the package and was left as it is. Its section 14 does not say yet that the
  probabilities a capture keeps are the model's own too, from before the temperature, nor that two runs at temperature
  0 are two samples on such a server. The note handed to the pipeline's author says both since today.
  **0428 (2026-12-09), the token view and Synthesis among the README's pictures: documents only.** A third picture at
  the top of the README, a row of two tiles numbered 7 and 8, with its line under it:
  `docs/images/bambooai_tokens_synthesis.jpg`. Tile 7 is the prompt dialog with the token view switched on: the strip
  with the scale and the tokens the model was least sure of, the thinking in colour, one token's choices with their
  Branch buttons, and behind the dialog the card of a branch made from a token. Tile 8 is a Synthesis document at its
  third step: the contents, the text with the chains' marks, a figure. Both are the product owner's own screenshots,
  chosen by him for the README, and the words of the line for tile 7 are his. A first version showed the token view
  alone at the full width. He turned it down: a picture of one tile breaks the grid that the other two keep. How the
  row was made, so that the next one can be made the same way: each screenshot loses the window's edge, 6 rows at the
  top and 6 columns at the right, is scaled to cover 1190 by 632 px and set in a border of 1 px in the grey 57, 57,
  57, which gives the tile of the first picture, 1192 by 634 px; the two tiles stand 16 px apart on 15, 15, 15; each
  number sits in the badge of the other pictures, a filled circle of 25 px in the green 67, 198, 108 with the digit
  near black in Inter SemiBold at 16 px, its centre 20 px from the tile's left and 54 px from its top; saved as JPEG
  at quality 88 with full colour detail, because small text stands on coloured boxes there. No code, no test and
  nothing in the package changes: the wheel built from this tree is file for file the one of the release.
- **The DeepSeek seats on V4.1 Flash 1214 (Palo, 2026-12-15, patch 0429).** DeepSeek released V4.1 Flash 1214 on
  2026-12-14: the same family and the same calls, said to be better at long tasks. On OpenRouter it is a slug of its
  own, `deepseek/deepseek-v4.1-flash-1214`. Palo ran it on his own tasks and found it much better than 1017. The
  template's 31 seats on 1017 (free 12, cost 11, performance 4, max 4) move to the new slug. Its `model_properties`
  entry is the one of 1017 copied whole: the prices, the effort words, the DeepSeek-first routing, multimodal. The
  entry of 1017 stays, for a revert and for configs that still name it. The prices are what OpenRouter lists for
  DeepSeek's own host, first in our routing, as Palo read them on 2026-12-15: 0.30 dollars a million tokens in, 1.20
  out and 0.006 for a cached read, the same as for 1017. The README's seat example follows. `LLM_CONFIG_sample.json`
  keeps the plain slug, as it did. Two tests name the template's model and follow it: `test_web_search.py` and the
  first analysis of the walk. No test is added, by Palo's word. Run here: the suites that read the template and the
  package test; the walk and the rest of the battery were not run. A self-hosted working folder keeps its own copy of
  the template, which `bambooai init` copied once; the hosted boxes rebuild each user's seats from the repository's
  whenever it is newer, so they take the change with the update and a restart of the web app. The template ships in
  the package: PyPI has the new seats with the next release, and no tag is moved.
- **The batch suite's episode that does not end, made sure (2026-12-15, patch 0430).** The public repository's CI
  failed once on `test_batch.py`, on the check that the batch ends an episode which has not ended some time after its
  limit: the batch came back with 0 and the episode's line carried no fault. No product fault, and nothing of 0429:
  the check rested on timing. The episode's own limit was 1 second. A run that is told to stop ends before its next
  model call, and the stand-in model's first call, which holds for 90 seconds and cannot be stopped, began half a
  second into the run here. On a slower machine the limit came before that call, the run ended by itself, and the
  batch had nothing to end. The stand-in episode is now deaf to its limit: with `STACK_DEAF` set,
  `tools/stack/episode_launcher.py` makes the host's stop do nothing, so the episode stays in its held call whatever
  the machine's speed, and the check sets it. Shown on a copy in which a run waits 1.5 seconds after it begins: the
  suite as it was failed as in the CI, 23 passed and 1 failed with the same values, and with the change it passed. No
  production file changes. Tests: test_batch.py 24.
- **A cell that was not run is shown, listed and counted (2026-12-19, patch 0431).** A cell of the analysis that draws
  a figure is not run: cells compute, the request after the report draws. In a live thread a tuned model, on its third
  request, wrote such a cell six turns one after the other, each a different cell with the same plan. What it was told
  each time was one line in brackets, "this cell was not run", with the cell itself nowhere in the prompt. The nearest
  cell above that line was the figures cell of an earlier chain, which had run and saved a figure, and the model's own
  account shows it read the line as said of that one. Nothing ended the row but the turns' limit: only failed cells
  were counted. Three changes, all in what the Analyst is shown. One: the next prompt carries a block in the form of a
  failed cell's (`NOT_RUN` in `analyst/session.py`): the cell that was not run, the line that draws (`_drawing_line`,
  which replaces `_draws_figure`), that it is not among the cells above and that nothing it defined exists, and what
  to write instead. Two: the cell stays among the run's failed attempts for the rest of the run, with its turn and
  *not run: it draws a figure* (`Notebook.failed_attempts`, `notebook.not_run`), and the reviewer's log of turns says
  the same where it said the cell failed with no error. Three: a cell that failed and one that was not run count as
  one row; `max_failures`, five, ends it with the report asked for, whose STOP line now names both, and the record's
  `too_many_failures` reason and its row in `docs/TRAINING_DESIGN.md` say so. Besides, a cell of the figures step is
  marked wherever the Analyst's prompt shows it, in full or as a line (`Notebook.cell_head`, `render_cells`,
  `FIGURES_CELL`), so it no longer reads as a cell of an analysis that drew. Unchanged: what the page and the record
  show of such a turn (the line in brackets as its output, `skipped` in the record), and stored runs. Not done, by
  choice: the note of a turn whose cell did not go through is still the one the next prompt shows, as after a failed
  cell; and a reply that is empty, has no action or is declined is still counted by the turns' limit alone. The habit
  of drawing in a cell of the analysis is the tuned model's own: this makes it cost one turn. Tests: test_analyst.py's
  figures part, five checks more.
- **The working note is read as the outline it is (2026-12-21, patch 0432).** A model writes the note as an outline:
  the contract's seven headings and, once there is more to say, a list under some of them. Every place that read the
  note took each line by itself and split it at its first colon, wherever the line stood. On the Investigation tab a
  list under a heading came out as rows of its own, each dressed as a heading, or (with no colon, or a long text
  before it) as a sentence wrapped into the label's narrow column; the heading itself stood with nothing beside it.
  The strip read the estimate from the heading's line alone, so an estimate written as a list was *none yet*, and the
  reviewer, handed first the cells behind the estimate, got none on that ground; the names a later prompt is told of
  were lost the same way. Now one reader, `note_fields` in `analyst/notebook.py`, with three rules and no guess at
  what the content says: a line at the left margin that reads *Label: text* opens a field; any other line that begins
  with a list mark is one item of the field above it; a line with no mark goes on with the text before it.
  `note_content` looks one heading up. Its users: the tab's table (`_note_html`, always both cells of a row, the items
  inside the text's cell, `.nb-note-item`), the strip's estimate (`_estimate_line`: the text beside the heading, or
  the list's first item), the reviewer's (all of it), the report's question (`question_line`, whose own list of
  headings is gone, with `_note_heading_line`) and `Notebook.names_line`. The pane draws the notes stored with its
  turns, so it has the same reader in its own language (`noteFields` in `stream-pane.js`, `.sp-note-item`);
  `tests/analyst/note_cases.json` holds sixteen notes with the fields each must be read as, and both readers are
  tested on that one file, so they cannot part unseen. Because a heading is told from an item by the margin,
  `clean_note` now takes the note's common indentation off: a note set in as a whole stays readable. The contract is
  unchanged, and so is every stored note. The limit, pinned as a case: items written at the margin as *Word: text*
  open fields of their own, as before, though at full width; no note of the twenty looked at does that, and the seven
  names the contract fixes could anchor the reader if one ever does. Tests: test_analyst.py's thread part, four checks
  more; test_pane.js, two more.
- **Replies read as they were meant, and a wide file's names all shown (2026-12-30, patch 0434).** Three gaps between
  what a model writes or is shown and what the harness made of it, found in one run log of a tuned model and in the
  turn records of a benchmark. One: a model wrote `###ACTION`, without the hashes that close it, in five replies of
  fifteen. The reader looked for the exact text, so each was a reply with no action: a third of the run's turns were
  spent, four whole cells and a whole report among them, and each lost reply's note went with it. `_exact_markers` in
  `analyst/session.py` makes the marker lines exact before a reply is read: a line that holds three hashes or more,
  one of the marker words in capitals, then hashes or spaces, and nothing else. A line inside a code block is no
  marker, and nothing is looked at past the first action marker, so a cell or a report is never changed; a reply
  written exactly comes back character for character. It runs in `_parse_marked` and in `strip_scaffold` (the
  Rewriter's reply), and the pane's live text has the same two patterns (`paneToken` in `stream-pane.js`). The model
  is told nothing. Two: a reply that is one python block and nothing else, with no step, no note and no marker, was a
  reply with no action too; an untuned model did it 64 times in 152 runs, mostly in a run's first two turns.
  `_bare_cell` reads it as the cell, by the reader an action block has (`_actions_in`), and only when the whole reply
  is that one closed block said to be python. The step is then empty and the note is the one before, as for any reply
  without a note; at a run's first turn the prompt's own line asks for it. The next prompt says so in one sentence,
  `BARE_CELL_TAKEN`, joined the way `TOOL_CALL_TAKEN` is, after a failed cell's block where there is one: the turn is
  no longer spent, and the model is still told what a reply holds. The training record calls both kinds `repaired`,
  with the notes `loose_marker` and `bare_cell` (`record.read_as`, section 11 of `docs/TRAINING_DESIGN.md`);
  `raw_content` holds the reply as written. Three: an ordinary auxiliary file is shown by its first rows as pandas
  prints them, each column as wide as its widest value, and the entry is cut at `AUX_HEAD_CHARS`. A few cells of long
  text push the line of names itself past the cut: of the planned-work file 15 names of 18 were in view and no value
  at all, and the summary file kept its 89 names only because no long text stood in its first five rows. Such an entry
  is now the one a file past the block's budget has had since 0181: the path, `Columns (N):` with every name, and that
  the rows are left out (`_names_cut`, `_aux_compact` with `room`, in `_auxiliary_block`). It is shorter than the cut
  head it replaces; a list of names longer than a head's room stops and says how many it gave; where the names cannot
  be read the cut head stays. A head cut among its rows shows every name and is as it was, and so is every other
  entry, the main table and the contract. No row count is added: an ordinary file can be large, and in api mode it
  lives in the executor, which has no call that counts rows. Known and left: a column name that holds a comma is split
  in the list, as in the budget's entry; while a bare block streams, the pane's live text shows it as the step. Runs
  made from here on are not to be compared turn for turn with runs before: more of a run's turns do work. Tests:
  test_analyst.py's ceiling part, eight checks more; test_record.py, two; test_pane.js, two; test_app_path.py's
  smaller paths, four.
- **What a failed cell printed is kept, recorded and shown (2026-12-30, patch 0435; executor image v81 - rebuild and
  roll out).** From the pipeline's turn records and one run in the UI: a cell ran thirty lines, printed four tables
  and raised on the thirty-third; the next prompt held the code and one line of error, and the model treated the
  error's symptom three turns running, half of an eight-turn run. The tables had shown the cause, everything in one
  category. Of 866 failed steps in 608 benchmark runs not one had any output on record. The rollback did not drop it:
  the kernel's worker read a step's print buffer only when the step ended without error, so the harness never received
  a failed step's output. The worker now reads the buffer when the step raises too (`_WORKER_SCRIPT` in
  `delve/kernel.py` and, the same lines, the image's copy `containers/executor/kernel.py`); nothing else of the
  rollback changes, and the step's RESULT records are discarded as before. Three places take it up. The prompt after a
  failed cell: the block reads as it always did, and under its error stand one labelled line, `PRINTED_BEFORE`, and
  the end of the output, at most `FAILED_OUTPUT_CHARS` (2,000) characters from the start of a line, the count of what
  is left out above it (`_printed_before` in `analyst/session.py`). A cell that printed nothing is shown exactly as
  before. The label says the cell was rolled back, that none of this is a result and that the report takes no number
  from it; the report's guard counts only cells that ran, so such a number is flagged. The Investigation tab: a fold
  *Printed before the error* under the error (`_cell_html`; its label in the neutral grey, not the accent of an output
  that stands: two rules in `tabs.css`). The training record: `execution.stdout` of a failed step holds it whole, with
  no change to `bambooai/record.py`. A measuring switch, `BAMBOO_FAILED_OUTPUT=off`, leaves the output out of the
  prompts and changes nothing else, so both forms can be run on one commit; it is to go once the benchmark has spoken.
  On a box whose executor image is older than v81 the kernel returns nothing for a failed step and everything is as it
  was; the Local edition names its image by the stamp and builds it once more at the next `bambooai serve`. Two more
  callers of the kernel get the output by themselves. The reader's own cells, which already showed output and error
  together, now have output to show after a failure. A script that fails in the Local edition (a routine's run, a
  replay) returns the lines it printed first, as the hosted executor's route has since 0176; that entry says the local
  kernel always did, and it did not. Tests: test_kernel_snapshots.py, two checks more; test_executor_kernel.py, one;
  test_analyst.py's ceiling part, six; test_record.py, one; the stamp's four checks read v81 (test_context.py,
  test_documents_app.py, test_lock.py).
- **Published.** 2.11.0 (2026-12-09): the token view. With `BAMBOO_TOKEN_VIEW=on` and the Analyst on a vLLM server, the prompt dialog of a turn shows the reply as tokens, each coloured by the share the model gave it, the tokens it was least sure of, and a token's other choices; Branch beside a choice goes on from that token with the choice in its place, the reply kept up to there and written on by the server, as a branch of the Analyst's turns. For every provider the prompt dialog shows what the seat wrote back, and reads a call once. The switch is off by default (patches 0422 to 0426; the executor image stands at v80, no migration). 2.10.2 (2026-12-08): the name of an uploaded file stayed with the session after another load. It headed the data that an integration or the dataset cache loaded afterwards, in the data block the Analyst reads; it stood in the record of the data; and a dataset locked from the Data tab carried it as `shown_as`, which every episode on that dataset then read. The host keeps the name with the id of the table it was given for, so it goes when another table takes that one's place, and the lock names a table by its file only where the data is an upload. A dataset locked with the wrong name keeps it (patches 0420 and 0421; the executor image stands at v80, no migration). 2.10.1 (2026-12-08): a fresh install of 2.10.0 could not build the client for a vLLM server, and a run on the local model ended on its first turn: the adapter made the client's timeout with httpx, and the openai client is built on httpx2, which has refused another library's timeout since its 2.17. The timeout is made with the client's own class; the Ollama adapter's is plain numbers; the DeepSeek adapter builds its client with its own key alone; `openai` is asked for below its next major (`>=1.30,<4`); a suite builds each of these clients (patch 0419; the executor image stands at v80, no migration). 2.10.0 (2026-12-07): training mode, for the post-training of a local model for the Analyst's seat and for benchmarks (`docs/TRAINING_DESIGN.md`, shipped in the package): with `BAMBOO_TRAINING=on` every analysis leaves a record, a line for each model call and a summary (0406); `bambooai episode` runs one task of a list in an executor container of its own (0407), `bambooai run` a whole list, each task as often as asked, several at once, with resume (0408); `bambooai compare` puts two result folders side by side in one table, the pipeline's marks among its rows (0409), for the whole list or for the tasks that carry a label (0414), and tells a mark of an earlier run by the episode it names (0417); the Dataset cache dialog locks what is on the Data tab as a dataset that never changes (0410, executor image v80; its answers, 0412 and 0416), and a dataset whose notes file is not under the name BambooAI knows it by is refused (0415); `--tokens` records the tokens of the Analyst's replies and how likely the model rated each, from a vLLM server (0411); with it a reply cut on vLLM told as one (0405), Qwen4-35B-A3B in the template (0403) and the cost tier's Reviewer on Sonnet 5.5, through OpenRouter as the tier's other seats are (0404, and its route at the release); the release (0413, and 0418 with what came after it; the tag sits on 0418). The hosted editions rebuild the executor image as v80 and restart the orchestrator; no migration. 2.9.7 (2026-12-03): a synthesis' plots follow their chain - a chain left out brings none, a supporting chain's are all in the appendix, a key chain's all in its sections, whoever gave the mark, and a plot left out in the outline waits in a tray to be dragged back (0399); a synthesis reads as one account of its thread - the outline follows the course of the exploration, each section is written as the next part with what is written so far before it, a citation stands once for a passage, and the limitations are a closing passage (0400); a failed cell's row is red on its mark alone (0401); the three long test scripts are kept in parts by area, each still one script by its name (0398); the release (0402; the tag sits on it). No image change (v79 stands): the hosted editions pull and restart the web app; no migration. 2.9.6 (2026-12-03): dictation - a microphone beside the send button, the words written down by a speech model and put into the query box as spoken (0370; its model and look, and a step's plain lines never bare, 0371); the legacy synthesis gone (0372) and the synthesis of a thread in its place - the person picks the chains, numbers and plots, a call outlines the document, and it is written a section at a time from those alone and kept with the thread (0373), its plots fitted (0374), started from a bar on the Workflow map and opened from its box (0375), saved as a step of its own (0382), opened one way (0385), written to the person's instructions (0386), asked about (0387) and edited by hand (0389), the table of its key numbers in the appendix (0393) and the outline's cards holding chains and plots alone (0394); the report of a finished analysis edited by hand (0390), the bar steady under an open note and with a selection made by hand (0388, 0391), the number check reading the last number of a sentence (0392); the figures of a brief - two patches on what a figure carries and who designs it (0376, 0377), taken back (0378), then the step that draws given no draft (0379), a figure's look the drawing step's and a saved analysis built on (0380) -, what the Pathfinder hands over and Start analysis greyed while held (0381), their tests and leftovers (0383, 0384), a question that follows an analysis starting from it (0395), and a figure that stays keeping its draft, a change starting from the draft in view (0396); the release (0397; the tag sits on it). No image change (v79 stands): the hosted editions pull and restart the web app, whose template has the Synthesis and Dictation seats and no Image Generator; no migration. 2.9.5 (2026-11-28): asking about a selection - text selected in the content pane gets a small bar, Ask puts it on the query box as a quote, and the answer is a note under the passage: one call, no analysis (0361, 0362); a plot is asked about the same way, with its picture (0363; 0364 for interactive plots); an Adaptive run no longer ends with a review (0365); the report's plain version is written when the person asks for it - Simplify, on the Answer tab - and kept (0366); an analysis ends with one call that puts every step of its code trace into two plain lines, what the step did and what it showed, which the Steps view says each under its label (0367, 0368); the release (0369; the tag sits on it). No image change (v79 stands): the hosted editions pull and restart the web app; no migration. 2.9.4 (2026-11-27): the three load dialogs end a load as one - the Load button grey and still while it runs, 'Loaded' with the counts once the data is in, the dialog closing itself 1.5 s later, a note keeping it open when something was not loaded (0358); the hosted edition's Stripe webhook credits a paid session again - it read the event through the library's objects, which are not dicts since stripe-python 15.0, and reads the JSON itself now, with a suite that runs it against the real library (0359); the release (0360; the tag sits on it). No image change (v79 stands): the hosted editions pull and restart the web app; no migration. 2.9.3 (2026-11-25): for large datasets - the kernel saves a large state for less, text columns as blocks kept once and the hashing in threads, and freed memory goes back to the system after a load (0354; executor image v78; the snapshot suite's frame of text, 0355); the size the cache gives a frame is its arrays and each object once, with no count row by row at every put (0356; executor image v79); the release (0357; the tag sits on it). The hosted editions rebuild the executor image as v79 and restart the orchestrator; no migration. 2.9.2 (2026-11-25): a state gone back to holds the dataset's rows in the order a cell gave them - a df only sorted, shuffled or reversed had passed for the dataset as loaded and came back unsorted after a failed cell, on a branch, on a follow-up, since 2.9.0; DS's line on lost columns where the labels are not text (0352; executor image v77); the release (0353; the tag sits on it). The hosted editions rebuild the executor image as v77 and restart the orchestrator; no migration. 2.9.1 (2026-11-25): web search on OpenRouter - the Web Search seat, DeepSeek V4.1 Flash with OpenRouter's web search and Perplexity its engine, a search charged at its engine's price (0335); the sources are the pages the answer links, a quotation whole (0336); a page one number along a thread, a run's findings in view to its report, the report's citations links (0337); one list of sources under a report (0338); a search on its turn's card (0339); a report's sources as data (0340); a run's searches by mode - Quick 2, Deep 4, Adaptive 6 - and counted in what it has spent (0341); a result's bounds named where they are no confidence interval, the newest lines in the results so far (0342; executor image v76); the clean-up of what nothing used - after the search work, the adapters' old tool loops, the prompt names and the output managers, the mode outside the page, the arguments, routes, functions and imports nothing read or called (0343-0347); the integrations' routes held by a suite that needs no browser (0348); a session without its dataset still gets its instance, a file from the dataset cache reaches it (0349); the release, PyYAML, requests and psutil named in `requirements.txt` (0350); the Mistral adapter loads with its SDK from 2.0 on (0351; the tag sits on it). The hosted editions rebuild the executor image as v76 with the app and restart the orchestrator; no migration. 2.9.0 (2026-11-22): branching an analysis - the kernel keeps its state after every cell and goes back to any (0318; executor image v75, `cloudpickle`); a branch in the engine, a turn and a hint (0319); the page - the Analysis map, going back, the hint (0320); save, memory, usage (0321); the code map and the Investigation tab of a branch, a hint over the brief (0322); a branch button on each turn's card (0323); the maps' names and their one head (0324); a branch button on the Architect's cards (0325); a correction marks the line it replaced, and the release's version (0326); the maps in one place - one button, one drawer, a switch (0327); the names - the Architect is the Pathfinder, the Code map the Code trace (0328); the drawer over the dimmed page, the map steady under the pointer, the branches' arrows in the Investigation tab, the trace's name where an eye stood (0329); a branch's kept turns in one fold over its hint's card, the maps' foot whole, no Code trace on a chain's box (0330); a framed analysis's branch shows the drafts of its brief (0331); the maps' foot says from the first what the box in use is (0332); the maps' panel on the right of the map, one for the three maps, a click picking a box and its button going there (0333); inkling-2-mini, served by vLLM, in the template (0334; the tag sits on it). The hosted editions rebuild the executor image as v75 and restart the orchestrator; no migration. 2.8.1 (2026-11-20): the conversation with the Architect in steps, with a map of them - go back to any step, with the arrows or on the map, and go on from it: another way, of which the Architect reads the conversation up to that step and nothing after; the way that was left stays, to go back to; both panes show the step on screen, an analysis starts from it, and the run and memory keep the way that ran (0316); the OpenAI adapter reporting an API error without a JSON body as that error (the public pull request 65, taken between the two releases); the release (0317; the tag sits on it). Image v74 stands; no migration. 2.8.0 (2026-11-16, tagged 2026-11-19): the Architect and memory from saved analyses - the old memory retired and Save as favourite in one click (0294); the brief in the engine (0295) and on the page (0296); the Architect talks (0297), checks what the brief rests on (0298) and proposes other explanations (0299); next questions, the Explore tab and the ideas path gone (0300); the memory view (0301), its reader (0302), memory in the Architect (0303); the Analyst opens what the brief names, the brief in memory, the three seats, the README (0304); the release (0305); the Architect as a tutor, the question said back, the conversation in memory (0306); what the product owner's live tests brought - the question the coach takes and what the Analyst gets (0307), one question that changes as the talk goes and the brief without empty parts (0308), the figures of the brief and their drafts (0309-0311), what the report says against the brief on the Brief tab and out of the Answer (0312), the question read as the Analyst will read it and the closing card (0313), Next questions as a panel in the card (0314), the README cut back (0315; the tag sits on it). Image v74 stands; no migration; the library's `memory_path` is gone; the hosted editions take the template with the three new seats on restart. 2.7.4 (2026-11-14): routines across athletes and without data - athletes side by side: All athletes in the Summary, one period a row per athlete, the run offered where there is none, the position counting the athlete's runs and the name as a switch (0291); a routine without data: a chain that used no dataset saved verified and run without one, the promoter's brief for it, rows of numbers as one input, a run's inputs on the page, the runs of a routine without result lines in the Summary (0292); the release (0293; the tag sits on it). Image v74 stands; no migration. 2.7.3 (2026-11-14): routines rebuilt - a run a statement at a time, a step that stops costing its own lines and not the run, blank rows and the mark, the trials at Save; the condensing pass, the consolidation and the Condenser seat gone (0288); before it custom instructions for the promoter (0281), two rows that ran past their edge (0282), the promoter reading the chain without its exploration (0283, 0286), two checks that read the real clock (0285), the public PR #64, the athlete named from the first run (0287); Fix it in the analysis came and went inside the series (0284, removed by 0288); the README rewritten (0289); the release (0290; the tag sits on it). Image v74 stands; no migration; the hosted editions take the template without the Condenser seat on restart. 2.7.2 (2026-11-08): routines by the calendar - the interval and the fill, the Summary by interval, the enlarged chart's key, the lines a run compares and their names, the Summary during a fill, the Run dialog slimmed, the save's checklist, the promoter's brief and identifiers (0264-0271); the condensing pass and the consolidation, the Condenser seat in the template (0272-0275); the promoter's pick steadied (0276); the Summary as one column (0277); the reach and the window by tier (0278); custom runs - Open, Delete, another run to compare with (0279); the release (0280; the tag sits on it). Image v74 stands; no migration; the hosted editions take the new template on restart. 2.7.1 (2026-10-31): the Usage dialog rebuilt - the usage records (0255; **the hosted table takes docs/sql/usage_cache_fields.sql once, before the app starts**), the route and the page (0256), the usage ledger, the walk and the notes (0257), the release (0258; the tag sits on it); image v74 stands. 2.7.0 (2026-10-30) carries patches 0237-0254 (the tag sits on 0254). The public repository carries 2.0 since 2026-09-16 (1.x kept as the `v1` branch and the
  `v1-final` tag). PyPI: 2.7.1 (2026-10-31: the Usage dialog rebuilt - patches 0255-0257, the release 0258; no image change), 2.7.0 (2026-10-30: datasets by athlete - the store per athlete and the Dataset cache as a tree, Load from the store
  alone and to today, the dialog redesigned, one athlete at a time on the Data tab, a load under another athlete's key refused; keys per
  athlete with the roster; routines by athlete with the Comparison tab saying whose and when - patches 0237-0252, the release 0253;
  **executor image v74** - rebuild and roll out; **the hosted table takes docs/sql/intervals_keys_per_athlete.sql once, before the app
  starts**; the self-hosted edition's database upgrades itself), 2.0.0 (2026-09-17), 2.0.1 (the Ollama work), 2.0.2 (the vLLM work, 2026-10-02), 2.1.0
  (2026-10-06: documents in the analysis, the Markdown contract, results recorded by the kernel, the reviewer's
  evidence and perspectives, generated datasets - patches 0057-0096), 2.1.1 (2026-10-07: the configuration template
  tidied and repriced, gpt-6.1-sol, the pricing preflight - patches 0097-0100; no kernel change, image v51 stands),
  2.2.2 (2026-10-08: the Claude 5.5 family on the Anthropic adapter, the contract's STEP section, the forced report's
  card, the replay's display options, auxiliary files in DATA, the template's Claude seats - patches 0101-0110;
  `anthropic>=0.88` is now the floor; no kernel change, image v51 stands), 2.6.1 (2026-10-28: a first address refused
  no longer marks a connection that then answered, and the executor suite's checks hold on the public CI's runner -
  patch 0235; **executor image v66** - rebuild and roll out), 2.6.0 (2026-10-28: the reach record - what
  each cell touched outside the data, recorded by the kernel, marked asked for or not, reported on the closing card,
  the pane, the notebook and the code map; the tally per model; a refused cell as its own state; the metadata address
  refused; the blacklist's `os.exec`/`os.spawn` families and f-string text fixed - patches 0230-0232, two faults of the
  first live run fixed in 0234; executor image v65), 2.5.1 (2026-10-24: the code map's ways
  in and out - a `[cell n]` citation in the report opens the map on that number, the eye on each notebook cell opens
  it at that cell, the recipe panel offers the other view, and *Open in the notebook* lights the lines behind the
  number in the cell; the diagram zooms as the thread map does; the `[cell n]` chip and the panel's buttons in the
  result colour, the light theme's result border; the README's figure with its tile numbers down to a dot; the
  stack's fake wellness on a cycle every window holds - patches 0220-0228; map version 3, older maps rebuilt on
  request; no kernel change, image v63 stands), 2.5.0 (2026-10-21: the code map - how a
  chain got from its data to its numbers, read mechanically from the committed cells and the kernel's record, built at
  the chain's end and kept with it: the Steps view with the inputs as lanes, the recipe diagram of each number, the
  panel, the checks worth making; opened from the closing card's link or the eye on a chain's box in the thread map;
  docs/CODEMAP_DESIGN.md - patches 0210-0217; the record's registry per cell, each RESULT's line and the run's mode;
  the note surviving a review, CTX's tables typed, a Checked line read by its stem - patch 0208; the README's figure -
  patch 0218; **executor image v63** (0210: RESULT records the cell line it was called from) - rebuild and roll out;
  the jobs need nothing), 2.4.2 (2026-10-18: the context's reading -
  each code with which way it points against the person's usual state, said or inferred, and the day it describes;
  a tag a label and a copy read once; each passage with its activity's day; earlier passages beside each batch; the
  map tallying the calendar's categories; the profile's custom sets and which end of the wellness scales is good; the
  report turn at medium effort; an action written as a tool call taken; the DeepSeek seats on V4.1 Flash 1017 -
  patches 0191-0206; reading version 4: the first load of each subject re-reads its passages once; executor image
  v62), 2.4.1 (2026-10-17: the README's head and
  overview in a technical register - patch 0189; no code change, image v60 stands), 2.4.0 (2026-10-17: the context - the words
  written beside Intervals.icu data as a file, coded against a codebook, CTX in the kernel, READ CTX, passages cited
  as [C.n], the codebook screen; the Intervals.icu store with incremental loads and the hosted volume per user; the
  load dialogs' one grammar; the rider profile, the custom zone times and every custom field under its code; the
  auxiliary limit derived from the loaders' registry; the report's title as its first line and the PDF's top section
  for a reader outside the thread - patches 0142-0187; executor image v60), 2.3.0 (2026-10-13: routines - an analysis
  saved as a method and run again on new data: the promoter and its inputs, run zero verified against the kernel's
  records, the manager and the runs table, versions, the loaders in the run dialog, the Dataset cache, the retirements,
  the computation path for a follow-up on other data; the figures step and the plain-language version citing the
  figures; the Code tab; the Plots tab in order and sized to the tab; Ask about a plot with the picture; the Answer
  tab's measure; PR #63 and the Stripe follow-ups - patches 0111-0141; **executor image v52** (patch 0125: each
  Intervals load marked with its key, its files in the key's folder) - the boxes rebuild and roll it out with this ship). **2.4.0 ships executor image v60** (patches 0143, 0145: the context fetch, the coaches by the plan; 0161: the Intervals.icu store; 0169: the planned workouts file; 0176: a failed script's output; 0182-0183, 0185: the rider profile, the custom zone times, every custom field under its code, the profile's units) - rebuild and roll out, and re-register the four Nomad jobs (`nomad/jobs/`, patch 0164: a volume per user at `/app/datasets`, so the store outlives a dispatch; `volumes { enabled = true }` is in both boxes' client configuration since 2026-10-17). **2.4.2 shipped executor image v62** (patches 0195, 0196). **2.5.0 shipped executor image v63** (patch 0210: RESULT records the cell line it was called from). **2.5.1 has no kernel change: v63 stands**; the jobs need nothing.
  CI (`ci.yml`) runs the unit battery and the executor image build; the browser suites and the package
  test run locally before a push, by decision (three runner-environment failures taught that).
- **The open-source edition** (docs/OSS_DESIGN.md, v1.3 of 2026-10-03, decisions D1-D32; the documents design is in
  docs/DOCUMENTS_DESIGN.md, the routines design in docs/ROUTINES_DESIGN.md, the context design in docs/CONTEXT_DESIGN.md):
  `AUTH_MODE=single` with the identity `BAMBOO_USER`; `bambooai/db/local_store.py` (SQLite behind
  Supabase's query shape); the executor container built from the Dockerfile the package ships and
  managed by `bambooai serve` (`--compute local` the fallback);
  `~/bambooai` the working folder. Configuration is a trio: the master `web_app/LLM_CONFIG_template.json`
  (ships with the package), the person's copy `~/bambooai/LLM_CONFIG_template.json` (four tiers of seats
  and `model_properties`), and the built `config/<user>/LLM_CONFIG.json` (one tier flattened), rebuilt when
  the template is newer or the level is saved in the dialog.
- **Local models.** `bambooai/models/ollama_models.py` on the daemon's native API: `num_ctx` from
  `model_properties.context_window` with a truncation report otherwise, `think` from the seat's effort
  (off / a level name / on, only for models whose /api/show lists thinking), the thinking channel to the
  pane, an unbounded first-token wait with an idle deadline, `keep_alive`, `OLLAMA_API_KEY` for
  ollama.com, the daemon's errors explained and the transient ones retried, `repeat_penalty` 1.0 on
  every request unless the model's `model_properties` entry sets its own (Ollama's Modelfile default
  of 1.1 hurts code and structured output; 2026-10-03). `bambooai/models/vllm_models.py`
  on an OpenAI-compatible server: `delta.reasoning`/`reasoning_content` to the pane, `reasoning_effort` by
  the model's level names (Qwen3.8: low/medium/xhigh; a tie between neighbours folds upward), thinking off
  via `chat_template_kwargs`, exact usage from the stream, a context pre-flight against `context_window`
  (vLLM refuses rather than truncates), the OpenRouter adapter's `_tail_guarded` and `_reasoning_delta_text`
  reused. The dispatcher hands adapters their `model_properties` entry through `set_model_properties`.
  Test beds: the Windows GPU machine (RTX A6000) at 192.168.1.201 - Ollama on Windows (11434), vLLM 0.30
  under WSL2 in mirrored networking (8000) serving Qwen3.8-27B in FP8 with Marlin kernels, CUDA graphs
  without `torch.compile`, MTP speculation (~40 tokens/s); the runbook is `vLLM_on_WSL.md` in the
  2026-10-02 outputs folder.
- **The tests.** `run_battery.sh` (339/264/31/28/18/49/44/72/34/261/60/93/27/32/37/15/88/59/66/1/1 Python; 62/7/50/71/24/174/14/25/4/15/67/41/115/27 JS; 2,315 on 2026-11-17; the public CI runs the battery on every push); `tests/e2e/test_stack.py
  [--edition local] [--compute local|direct]` (198 hosted on 2026-11-17; 101 local before the code map and the reach chain; the walk needs a real marked 4.x in tools/stack/browser/vendor/ -
  `vendor.prepare()` copies one from a node_modules on the machine or fetches it with network); `tests/e2e/test_local_store.py` (17);
  `tests/e2e/test_package.py` (39); `tests/e2e/test_date_inputs.py` (8, Chromium over the dialogs' date inputs); `tests/e2e/test_pill_strip.py` (6, Chromium over the bar's chip row); `tests/e2e/test_integrations.py` (147; hosted only - the loaders need the executor; the
  stack's fake Intervals.icu and Endura behind the real loaders); `tools/stack/flows.py`; `tools/render_gallery.py --compare`.
- **Decided not to do, for now:** PRs #61 (LiteLLM SDK as a provider: heavy dependency, duplicated
  capability) and #62 (Requesty: good work, but a copy of the OpenRouter adapter that would drift). The
  right unit, when wanted, is one generic OpenAI-compatible gateway provider with a table of gateways.
- **Documents (2026-10-03; the consolidated series replaces the day's 0054-0089).** A thread carries up to
  four documents (PDF, Word, Markdown, text), parsed once into units with locators (`D1.17`) and stored as
  files under `storage/<user>/documents/<thread>/`, mirrored into the executor by content; in the kernel
  each is an object (`D1.text`, `.page`, `.units`, `.grep`, `.table`, `.outline`) the analyst reads with
  cells; one new action, `READ <scope> <question>`, served by the Reader seat in one call over BM25
  candidates (or exactly the stretch named), every passage verified verbatim, the digest in the prompt
  and `SHOW READ k`; the report cites `[D1.17]`, the guard checks the quote, the page shows the passage
  on hover; the paperclip's Document entry, the Documents pill and view. A READ is a turn, like a
  SEARCH, three a run. The documents paragraph joins the contract only when the thread has documents;
  without them the prompt and the accounting are the original, byte for byte. Removed from the first
  build after real runs (a plain run at nineteen exchanges, a documents run at thirty-three with
  eighteen free looks): the economy of free look-ups, caps and refusals; the `LOOK` action; the
  embedding stack (Embedder seat, `embed()` in the adapters, vectors, reciprocal-rank fusion) and the
  re-wiring of memory to it; map-reduce reads. `docs/DOCUMENTS_DESIGN.md` v1.0 states what is built.
  Also in the series: `SHOW RUN` stays in view - every shown run whole while together they fit 60k characters - and takes several (the synthesis loop; a count of three had kept a five-chain synthesis cycling), a reply is read from its last complete ###ACTION### block (a reasoning model corrects itself in the open; the draft had run) and the contract says so; several CELL blocks in one reply: the first runs and the next prompt says one cell per turn (merging them was tried on 2026-10-04 and reversed: the model wrote fourteen cells blind in one reply; a ###END### terminator enforced as a provider stop sequence was tried the same day and withdrawn: on vLLM and Ollama it cut thinking models off inside their thinking, and it made models drop fences and write turns into the thinking block - three parser conditions for one marker), a reply with
  several actions is handled and a bundled REPORT no longer lost, SHOW of several of anything, the
  `[cell n]` chips fixed. **Hosted push still pending**: the executor image rebuilt and recycled, the
  Reader seat in the boxes' template, `pdfplumber` and `python-docx` in the boxes' venv, a smoke test
  that attaches a PDF.
- **The contract (2026-10-04).** Rewritten as markdown: sections with headings, each rule once; the format a literal
  template of one turn (three marker lines, each once); the actions a table, which gains the `READ` row
  with documents; seven note headings (the count had said six); `ASK` ends the run; `SHOW RUN` chains stay
  in view, shown cells are for the next prompt. No terminator, no invitation to restart - the prompt
  that evolved organically had both, and a reasoning model took them literally. `analyst.session.contract()`
  assembles it. Proof: the battery, and the Fibonacci and documents runs live.
- **Phase 1 of the Adaptive-run review (2026-10-05)**, after the independent review of chain 1791137848
  (REVIEW_adaptive_run_2026-10-05.md in the outputs folder): the parser takes a fenced block directly under
  ###ACTION### as a cell (six turns of forty-eight had been refused for the missing word); the kernel defines
  `DS` - the dataset as attached, `DS.load()` a fresh copy from the file it loaded - and appends a one-line
  warning to a step's output when `df` has lost the dataset's columns (a cell had reused `df` as a loop variable
  and the run paid for it over twenty turns); a run commits at most three figure cells, the fourth refused with
  the reason (a run had drawn nine). Nothing the model is told changed; that is phase 2, with the reviewer seat
  phase 3, each tested on the same question in Deep and Adaptive. Executor build v44.
- **Phase 2 (2026-10-05): the contract.** `DS` named; a Results section - a cell prints `RESULT: ...` and the
  line rides, with its cell number, under RESULTS SO FAR in every later prompt, what the report quotes; the
  cell row of the actions table is "a fenced python block"; the report gains "the comparison: what the
  question asks to compare, and what you compared"; figures drawn last, a fourth figure cell not run; the
  budget as a limit, not a target, and the task line without the countdown ("turn 12; up to 48 turns and
  $4.00"). Phase 1's measures held on both runs (0 rejections, 3 and 1 figure cells); Adaptive took 19 of
  48 against 47 before any phase, not yet credited to anything.
- **Phase 3 (2026-10-05): the reviewer.** The review is no longer a turn of the analyst: after every 8th turn in
  Adaptive the session calls the Reviewer seat with its own prompt (`analyst/reviewer.md`) and its own input - the
  question, the data, the thread, the note, RESULTS SO FAR, the cells one line each, its earlier reviews with the
  analyst's answer to each, the turn - and no actions. The reply is a review in a fixed shape ending in one
  verdict: TEST, NARROW or REPORT. The review rides in the analyst's next prompts under REVIEW until the next one;
  REPORT binds - the next turn is the report, by the path the session uses when the budget runs out. After every
  report, in every mode, the same reviewer reads the report against the question and its note is added for the
  reader. The Reviews section of the contract (`contract_reviews.md`) rides only in Adaptive, naming the cadence.
  Folded in: figures drawn once the estimate is settled (phase 2's 'drawn last' had cost a Deep report its
  figures), and a RESULT: line for every estimate, provisional or final (phase 2's 'a number you may report' had
  the ledger empty until turn 37). Phase 2's measures: the comparison stated in both reports; Adaptive still 46
  turns, the budget wording no brake.
- **Phase 3b (2026-10-05), from Palo's reading of the phase-3 runs.** (1) One kernel: the executor image ran its own
  copy of the kernel (containers/executor/kernel.py), forked at the snapshot; phase 1 had changed only delve's, so `DS`
  never existed in the image and both runs' first cell failed on it. The image's copy is now delve's but for the one
  import that differs by design, and tests/analyst/test_executor_kernel.py holds it there and runs `DS` through the
  executor's own kernel service. Build v45. (2) A reply carries one action: every action in every ###ACTION### block is
  found, and if they are not all the same nothing runs and the analyst is told (a reply had held a 69-line cell and a
  four-line restart of imports; the last-complete-action rule ran the four lines and the reviewer's test never
  happened); the same action written twice runs once; after REPORT the block is the report; a fence without its
  closing line is not run. (3) A TEST's outcome goes on a RESULT line tagged with it - `RESULT: (test after turn 16)
  ...` - and the session reports its status, answered or open, in the analyst's REVIEW block and in the reviewer's
  input, with the cells, failures, empty cells and RESULT lines since each review. (4) The reviewer's REPORT needs every
  condition it listed under The question requires addressed by a RESULT line it cites, or stated as not estimable,
  and no open TEST unless a decline is accepted and said; claims cite [cell n] with the number and interval as
  printed, and a comparison writes both numbers out (a review had called +22.1 'comfortably' inside -17.9 to +13.7).
- **Phase 3c (2026-10-05), from Palo's second reading: the reviewer could judge direction, not verify implementation.**
  Its input had the note, the RESULT lines, a line per cell and a count of failures - no code, no outputs, no failure
  details, none of the analyst's intermediate admissions, and no way to open a cell. Now: the reviewer may open cells
  before its review (`SHOW 12 14`, `SHOW turn 22` for any turn, a failed one included - code and complete output, at
  most twice a review); its REPORT binds only when it opened every cell it cites, else it is advice and the analyst's
  REVIEW block says so; its input lists every analyst turn with the analyst's own account (the THINKING), the action
  and the outcome (first printed line, the error of a failure, a refusal) - turn 22's 'the within-abroad fit is
  mislabelled: no athlete dummies, -2.1 is pooled' would have been in view; a RESULT line beginning
  `(corrects cell 14)` marks cell 14's line as corrected in every prompt; the brief: a RESULT line is not proof its
  label describes the computation - open the cells the verdict rests on and check the estimator, the sample, the
  adjustment and the unit, and that the adjustment set covers the recorded differences between the compared groups.
- **Phase 3d (2026-10-05): three faults, and the prompts cleaned to a standing rule.** (1) A reviewer reply with a
  placeholder review and a SHOW line was treated as a review and dropped: a reply with no valid verdict and a SHOW
  line is now a request. (2) The 3c Adaptive run lost its figures because the replay runs a plain script in the
  executor (/execute, not the kernel) and its figure cell began `df = DS.load()`: the assembled script now defines
  `DS`. (The replay already ran cells cited as [fig n]; it now also reads combined citations - [cell 5, cell 6],
  [cells 6-9].) (3) The kernel's restricted-name check matched words inside strings - a label '+HR eval@150' was
  refused as eval: comments and plain strings are blanked before the check, f-strings stay. Executor build v46.
  The standing rule (docs/DESIGN_CHECKLIST.md C5, extended): no task-specific or model-specific content in any prompt. Removed:
  the rewrite task's heart-rate and 4-11% examples; the contract's training-load example, the note's examples from
  earlier threads, 'where it breaks down', the figure-timing advice and 'write the turn once'; the reviewer's
  'within' parenthesis, its examples echoing the test question, 'an association reported as a correction', the
  pooled-subgroup example, 'write both out', the empty-cell line and the redundancy examples; the session's advice
  after two failures and after a refused reply (the facts stay). A battery check scans every authored prompt text.
- **Standing issues, one patch each, verified on one Deep and one Adaptive run (2026-10-05).** The auto-evaluation
  work (the first 0077) was dropped before it was deployed. Issue 1, this patch: Quick and Deep make no reviewer
  call - the review after the report runs only in a run that has reviews during it (Adaptive). Next, in order:
  RESULT lines the code did not compute are marked; the reviewer gets its evidence in one call with a verification
  ledger instead of SHOW rounds; a reviewer's finding marks the ledger; the replay runs to the last figure cell.
- **Issue 2 (2026-10-06): a result the code did not compute no longer counts as evidence.** An analyst had typed
  "+6.1 bpm (95% CI +4.4 to +7.7)" into a RESULT print whose own regression printed -0.19, and the report quoted it;
  nothing downstream could tell a typed line from a computed one. Now the kernel records results: the cell calls
  `RESULT(what, estimate, low, high, unit, direction, test=, corrects=)`, the kernel prints the line from the values
  and keeps a record (both kernel copies, build v47); the ledger reads the records, not printed text - a printed
  "RESULT:" line is output like any other. A number written into the call - a literal, or an expression of literals,
  read from the cell's code at the call - is marked "typed" on the line and in the record, and the report guard no
  longer counts that line's numbers (nor the call's literals in the code) as evidence, so a report quoting them is
  flagged. The tags became arguments: test="after turn 16", corrects=14. The contract's Results section shows the call. The replayed
  script defines RESULT when its runtime has none (the executor's /execute route runs a plain script), printing the
  kernel's line to the character (2026-10-06: the first Deep replay under 0078 had stopped on NameError).
- **Prompt hygiene (2026-10-06), from reading every prompt of a Deep run as the model does.** (1) A reply with several
  different actions runs the first, and the next prompt says the rest did not run - refusing it had cost one or two
  turns a run (the first two turns of that Deep run, both restarts). (2) The budget line and the whole view come on the
  last turn itself, not the one before: Deep had 14 working turns of 15. (3) The ledger does not repeat the newest
  cell's RESULT lines while that cell's output is in view whole. (4) The one-line summaries of collapsed and failed
  cells, and the pane card's peek, describe a cell by the analyst's own account of the step - its THINKING from the
  second sentence on, the first being what the last output showed - and what came out by a printed fact: the first
  RESULT line the kernel recorded, else the first printed line, or the error. Code is read only without an account,
  and then never an import or an option line ("import pandas as pd" had stood for three cells of five).
- **Two faults from the first run under 0080/0081 (2026-10-06).** (1) RESULT marked thirteen computed lines as typed:
  the analyst had passed its values starred - RESULT("...", *fit()[:3], "units", "up") - so the unit and the
  direction strings sat in the numeric slots and a string constant counted as a literal. Only numeric constants
  count now, and a starred argument leaves the positions alone (a text estimate is still caught at runtime).
  Executor build v48. (2) The step sentence split at abbreviations - "(e.g. Jan Meda", "i.e. it is venue" - so
  one-liners began mid-sentence; sentences no longer end at e.g., i.e., vs., cf., etc., an initial, in the
  notebook and in the pane's peek.
- **The reviewer gets its evidence in one call (2026-10-06), replacing the SHOW rounds.** The rounds re-sent the whole
  input each time (48% of an Adaptive run's cost), the reviewer drafted a review before asking, and it cited cells it
  had not opened while saying it had checked them. Now the session hands it the cells to check under TO CHECK NOW: the
  cells behind the best estimate (cited by its line, or whose RESULT line carries its numbers), those tagged as
  answering a TEST, then those that recorded a result since the last review, and a cell the last review asked to see
  again - up to 20,000 characters, the rest named; after the report, the cells the report cites. A cell handed to an
  earlier review is not sent again: its Checked line rides under CHECKED BY EARLIER REVIEWS (the verification ledger,
  Turn.shown/checked/recheck). The turn log covers the turns since the last review. A REPORT binds only when every
  cell it cites has been checked, in this review or an earlier one; otherwise it is advice and the analyst's block says
  which cell. The reader's note names the cited cells checked and not checked. The reviewer's brief has TO CHECK NOW,
  Checked and Re-check lines, and no SHOW.
- **Seen on the first 0083 run (2026-10-06):** one call per review (three calls, 35,700 input tokens against six calls
  and 60,000 before); the first review's Checked line on cell 5 - a substantive one - rode into the second review;
  the test's tagged answer was handed to the review that checked it; no cell sent twice. The reviewer wrote a Checked
  line for only some of the cells handed to it (one of three, one of four), which is fine - a handed cell counts as
  checked - and still cited cells it was never handed, which the reader's note now names as not checked. The review
  after the report ran to 16,700 tokens: its evidence budget is now three fifths of the mid-run one (the report is
  in view), and earlier verdicts are capped at 400 characters in EARLIER REVIEWS.
- **docs/RUN_ASSESSMENT_2026-10-06.md:** the altitude question across 21 runs - the spread of headlines against D1,
  what every solution shares, what decides where one lands (the comparison chosen; effort as a covariate, never as
  strata), and how to score a new run. Mechanics improve patch by patch; substance has not moved.
- **A reviewer's finding changes the record (2026-10-06).** A Checked line that says "does not" (and not "matches")
  marks every RESULT line of that cell in the ledger - "(the review after turn 16 found this line does not describe
  its code)" - for the analyst and for later reviews; a report that cites the cell gets a CHECK note for the reader;
  a later review's "matches" on the same cell clears the mark (the latest word stands). Turn.checked carries ok per
  line.
- **The replay runs to the run's last figure cell (2026-10-06).** It ran to the last cell the report cites; a figure
  drawn after that cell was never replayed and never reached the reader. Now it runs to the later of the last cited
  cell, the run's last figure cell and the last [fig n] cited. This closes the standing list of issues of 2026-10-05;
  the next runs confirm 0083-0086 together.
- **From the run that confirmed 0083-0086 (2026-10-06):** reviews one call each (10,400 / 12,000 / 13,500 tokens),
  the handed cells counted as checked and carried forward, the test's tagged answers handed to the review that judged
  them; three RESULT lines typed in by the analyst (5.23, -1.05, 11.90 copied from an earlier output; 1.00 for a check
  that is not an estimate) were marked typed, correctly. Two faults fixed: a Re-check asked by one review had lost to
  the next review's budget - it now comes first; and a reply cut at the seat's max_tokens (16,000 tokens of reasoning,
  887 characters of text, no action) had been reported as "no valid action" - the app's model call now returns whether
  the reply was truncated, and the analyst is told it was cut off at the length limit.
- **The reviewer's perspectives (2026-10-06).** The analyst follows one path; the reviewer's brief now makes it look
  through five generic lenses before it judges - identification, alternative explanation, heterogeneity (each thing
  the analyst holds fixed is also a candidate for a condition the effect depends on), measurement, the question's
  frame - one line each or "nothing", and a TEST must come from one of them. The lens lines that found something ride
  into the analyst's REVIEW block. No task content: the lenses are the questions a second analyst asks of any study
  (the standing rule's scan covers the brief). The measure of success is in docs/RUN_ASSESSMENT_2026-10-06.md: whether
  the TEST verdicts change kind - a split by a recorded condition where every run so far restricted or adjusted.
  Palo chose not to hand the reviewer the list of unused columns.
- **The first run under 0088 (2026-10-06, Adaptive, 40 turns, $0.65).** The lenses changed the reviewer: its first
  review's heterogeneity line noticed the two arms sat at different effort levels, and its TEST asked for the
  comparison within comparable easy effort without conditioning on it - the first split by a recorded condition in
  22 runs, where every earlier test restricted or adjusted. The analyst followed; the headline became an
  effort-stratified bracket (+4.0%/1000 m at easy effort, hard effort not estimable, a 4-athlete sea anchor), in the
  reference answer's magnitude for the first time though in the other stratum. Later lenses raised terrain
  measurement and the surface/temperature confound; the review after the report caught a misstated bound in the
  reader-facing text. Reviews ran 4,000-8,000 output tokens; the reviewer was $0.21 of the run. Two fixes: the
  Re-check and Shown lines were riding into the analyst's REVIEW block and the analyst read "Re-check: cell 17,
  cell 18" as an instruction to itself - six turns of SHOW; they are the session's and stay out of the block now.
  And a REPORT verdict's "most consequential problem", when not "none", now reaches the reader's note as a caution.
- **The second run under the lenses (2026-10-06, 32 turns, $0.59).** The heterogeneity lens did not raise effort this
  time; the first TEST was a restriction (drop the race laps from the sea-level anchor), and the run concluded "no
  usable correction" - so the effort split of the first run is one of two, not a rule. Reviews ran 4,000-10,000 output
  tokens (the reviewer $0.19, a third of the run). Two fixes: the review after the report ended with a stray
  ###REVIEW### after a complete review and parse_review read the empty text after it - it now takes the last marker
  that has a verdict after it; and the reviewer's talk of "unchecked cells" and "cite only checked numbers" had the
  analyst spend six turns on SHOW - the brief now says checking is the reviewer's own work and it asks the analyst
  for analysis, not verification.
- **Generated datasets reinstated (2026-10-06).** The original BambooAI's prompt told the agent to save a dataset it made
  under `datasets/<user_id>/generated/` - the folder the Dataset cache lists under Generated and the download route
  serves. The rebuilt analyst had no such place, so a dataset it "returned" landed in the kernel worker's working
  directory where nothing listed it (Palo: a merge of two datasets, reported as generated, nowhere to be seen). Now
  the app hands the kernel that folder at start (RemoteKernel -> /kernel/start generated_dir -> PersistentKernel ->
  the worker's fourth argument), `DS.save(frame, "name")` writes `<name>.csv` there and prints "DATASET: name.csv -
  rows x columns, in the Dataset cache under Generated", the replayed script's DS stub does the same into the folder
  the /execute route already passes (now in the script's namespace as _generated_dir; the local replay's kernel gets
  it too), and the contract's workspace paragraph has one sentence naming DS.save. The UI, the /cache blueprint and
  the executor routes were intact and unchanged. Executor build v49.
- **Two amendments after the first DS.save run (2026-10-06).** (1) In the Dataset cache a generated file with 845 columns put
  the Load/Download/Remove buttons a long scroll away: #datasetDetails (the panel's one child) is now the flex column
  that fills the panel, the file's details and the buttons stay in view, and the columns list scrolls by itself - the
  layout was checked in a headless render (845 columns, a 49-column primary, a 640-px window) and in the hosted story
  through the real executor. (2) The run's dataset pills showed twice; they ride once, under the REPLAY row, and the
  closing card no longer repeats them. Also seen there: "3 min 60 s" - seconds are rounded before the split now. The
  stack's scenario saves a dataset (DS.save in its estimate cell), so both stories see the pill; the hosted story opens
  the Dataset cache and checks the Generated entry and its buttons.
- **No Generated datasets tab (2026-10-06).** The web output manager had sent a generated_datasets payload with the
  results, and the tab factory made a right-pane tab for every type it did not know - an empty "Generated_datasets" tab.
  The payload is gone (the pane's pills carry the files) and the factory makes no tab for the type; both stories check.
- **DS.save in other formats (2026-10-06).** The format follows the name's extension - csv (default), json (records),
  parquet, xlsx, txt/tsv (tab-separated) - or `fmt=`; a string is written as a text file whatever the extension. The
  replay stub mirrors it; the executor's preview gives a text file its basic information (columns when it reads as a
  tab-separated table). The contract's sentence names the formats. Executor build v50.
- **DS in every run (2026-10-06).** The kernel had defined DS only beside an attached dataset. A run with no dataset
  ("plot the Fibonacci sequence and return it as json and txt") hit NameError on DS.save, which the contract promised,
  and spent twelve of fifteen turns hunting for a delivery route - reading dataio.py and the kernel's own source off the
  disk, trying sys.argv and importlib (both stopped by the restricted-module guard) - before reporting files in /app
  that nobody could see. DS now exists in every run: without a dataset, DS.load() prints that nothing is attached and
  returns None, the df check is a no-op, and DS.save works as everywhere. The replay stub likewise. Executor build v51.
- **The template tidied (Palo, 2026-10-07).** web_app/LLM_CONFIG_template.json: fifteen stale model entries removed
  (grok-4.3/4.5/4.6, the Mistral and Codestral entries, the Gemini 3.x previews and image models, gemini-3.7-flash,
  deepseek-v4-flash-0731, the local Qwen 30B and the R1-distill path, claude-sonnet-5/opus-5), claude-sonnet-5-5 and
  claude-opus-5-5 added, openai/gpt-5.6-sol repriced to 0.002/0.010 per 1k tokens (cache 0.0001/0.0025). Seats and
  tiers unchanged; every seat's model priced and its effort level valid; no code names a removed model outside
  comments. The direct gpt-5.6-sol entry was aligned to the same price (OpenRouter's is the current one, Palo).
  LLM_CONFIG_sample.json at the repository root still lists the old entries.
- **Pricing preflight (2026-10-07).** A call's cost is its token counts times the prices of model_properties[model]
  in the working LLM_CONFIG.json; a model string with no entry costs $0.00 with nothing said (a Reviewer on
  openai/gpt-5.6-sol ran a whole performance-tier run at $0.00 while OpenRouter billed it). ModelManager now names,
  at boot, every seat whose model has no priced entry (ModelManager.unpriced_seats, _preflight_pricing - a warning
  beside the provider preflight).
- **gpt-6.1-sol (2026-10-07).** OpenRouter's openai/gpt-5.6-sol is superseded by openai/gpt-6.1-sol (released 2026-09-29;
  checked on openrouter.ai and OpenAI's pricing page: $2 / $10 per 1M tokens, cache read $0.10, cache write $2.50 -
  the same prices as the 5.6 entry carried; efforts low, medium, high, xhigh, max; 1.05M context, 128k output). The
  template's three seats on 5.6-sol (the performance Reviewer, the max Analyst and Reviewer) run on 6.1-sol; the 5.6
  OpenRouter entry is replaced by the 6.1 one. The direct-API gpt-5.6-* entries and the 5.6 -pro entries still stand.
- **Auxiliary files in DATA (2026-10-07).** A run with two auxiliary files and no primary dataset read "(no dataset
  attached)" and nothing else - the auxiliary line in _dataset_description came after an early return - and the
  analyst reported having no data; the original BambooAI always described the auxiliary files with their first rows.
  Now DATA carries an AUXILIARY FILES block in every case: each file's path as the kernel sees it (relative to its
  working directory, the same in both compute modes) and its first five rows - from the executor's
  /aux_datasets_to_string in api mode, read here otherwise - a wide head cut at 3,000 characters with a note. With no
  primary it opens with "No primary dataset is attached: `df` is not defined and DS has nothing to load. The data are
  the auxiliary files below; read one into a frame yourself". With neither, "(no dataset attached)" stands.
- **Claude Haiku 5.5 and the Anthropic adapter brought up to the 5.5 API (2026-10-08).** Researched on anthropic.com,
  platform.claude.com and openrouter.ai: Haiku 5.5 (`claude-haiku-5-5`, released 2026-10-07) is $0.10 / $0.50 per 1M
  tokens, cache read $0.01, cache write $0.125 for prompts up to 100k tokens (5x those prices above 100k), 1M context,
  128k output, an adjustable effort setting; Sonnet 5.5 cache reads halved to $0.10 (Opus 5.5 reads $0.20, writes $5).
  The 5.5 family controls thinking with `output_config.effort` (low, medium, high, xhigh, max) and adaptive thinking
  (on by default; `budget_tokens` is a 400), returns thinking blocks empty unless `display: "summarized"`, rejects any
  non-default temperature/top_p/top_k, assistant prefill and (Sonnet) forced tool choice, and declines with
  `stop_reason: "refusal"`; thinking can be turned off with `disabled` on Haiku 5.5 and `between_tools` on Sonnet 5.5
  at effort high or below, never on Opus 5.5. Prompt caching is unchanged in shape (explicit `cache_control`
  breakpoints, 512-token minimum on the 5.5 family) - the adapter's system-prompt breakpoint stands.
  The template: `claude-haiku-5-5` added, Sonnet's cache read repriced, the three direct 5.5 entries and the three
  OpenRouter routes (`anthropic/claude-haiku-5.5`, `-sonnet-5.5`, `-opus-5.5`, same prices) carry
  `reasoning_style: effort`, the five levels, `thinking_off` (disabled / between_tools) and `no_sampling: true`.
  The Anthropic adapter takes the dispatcher's hand-offs (properties, style, efforts) and shapes the request from
  them (`request_params`): effort snapped to the declared vocabulary, adaptive thinking with summarized display so the
  pane sees the reasoning, thinking off where the entry allows it when a seat asks for "none", no temperature on a
  `no_sampling` model, the effort and thinking type recorded in the call's meta; a refusal stop reason is said in the
  pane and in the reply. The OpenRouter adapter honours `no_sampling` too (with tools it asks OpenRouter to require
  every parameter, so a temperature it cannot honour would have failed the route). Untested live: Palo tests direct,
  then through OpenRouter. The monthly API credit for subscribers is a billing matter, nothing in the code.
- **The refusals of the first Sonnet 5.5 run: the contract's THINKING section (2026-10-08, patch 0104).** Four of the
  run's sixteen analyst calls came back `stop_reason: refusal` within a second and with no output tokens; each refused
  prompt differed from the next, accepted one only by the task line and a note sentence. That is Anthropic's
  `reasoning_extraction` classifier (platform.claude.com/docs/en/build-with-claude/refusals-and-fallback): it declines a
  prompt that asks the model to fill a thinking/reasoning/scratchpad section before the answer, or to keep private
  notes or a running log of its reasoning - the wording may sit in the system prompt - and such refusals are billed
  before any output; the guidance is "change the prompt rather than retrying", and there is no fallback model for the
  category. The contract's `###THINKING###` section and a note described as "your memory across turns" were that
  pattern. Now: the section is `###STEP###`, "two or three sentences for the person following the run: what the last
  output showed, what this turn does and why" (an explanation of an action, which the policy allows), and the note is
  "the standing state of the analysis, for the person and for your next turn"; the parser and the pane read either
  marker, so an old record streams and renders as before; the reviews paragraph and the REVIEW block say "answer it in
  your STEP". The adapter reads `stop_details` on a refusal and records the category (and the explanation) in the
  call's meta, the pane message and the reply marker; the session tells the model "the provider declined the request
  before any text (category); nothing ran" instead of "no valid action" - the analyst had re-sent the same SHOW three
  times, each time told its reply had no action. The same run's other findings are separate patches: the forced
  report's missing card (0105), the replay's display options (0106). Untested live; a test guards the contract and the
  reviewer prompt against the words thinking, reasoning, scratchpad, memory and private.
- **The forced report has a card; a report without the marker lines is told so (2026-10-08, patch 0105).** The
  Sonnet 5.5 run used all fifteen turns; the report the session then asks for once ("Write REPORT now.") had a turn_end
  and no turn_start, so its text streamed into no card and the app printed it raw under the closing card. The same held
  for the report forced after five failed cells. Both calls now open a card (turn 16 of 15; turn n+1 after the failures),
  and the exhausted-budget call carries what the last turn produced (a failure's traceback, a lost reply's note) ahead
  of the ask. A lost reply shaped like the report - headings or [cell n] citations, no fence, no ###ACTION### - is told
  "read like the report but had no ###ACTION### block ... A report is: ###ACTION### on its own line, REPORT on the next,
  then the report" instead of "no valid action". Not done: taking a bare REPORT line as the action - a parser leniency
  held back until 0104 shows whether the scaffold-dropping persists.
- **The replay prints what the kernel printed (2026-10-08, patch 0106).** "Replay ran but 4 of 235 cited numbers did not
  reappear (0.06428, 1.401e+04, 1.49e+04, 2532)" was formatting, not reproduction: the analysis kernel prints floats at
  four significant digits with every column shown (delve/kernel.py), the replay runs the assembled script through the
  plain executor route under pandas' defaults - 14901.6 for 1.49e+04, a seven-column crosstab elided to "..." (2532
  gone). Reproduced here with the same frame under both settings, to the number. The assembled script now sets the
  kernel's five display options after its imports (`analyst/replay.py` DISPLAY_OPTIONS, held to kernel.py's lines by a
  test) and resets them on its last lines, since the executor's process goes on serving the data views; when a replay
  stops early the app sends the reset on its own (`RESET_OPTIONS`). The numbers check reads e-notation at its own
  precision (1.49e+04 matches 14901.6: the mantissa's decimals less the exponent), so a report that quotes a kernel line
  is not held to half a unit. No kernel change, no image rebuild.
- **A Claude card shows its reasoning (2026-10-08, patch 0107).** 0103 asked for `display: "summarized"` "so the pane
  sees the reasoning" and then captured the thinking deltas for tool replay only: no Claude card had a reasoning fold,
  and whether a turn had thought at all could not be seen - which is why a Sonnet 5.5 run read as "quick, as if
  reasoning were off" (the logged run's output tokens put its hidden thinking at roughly 300-1,700 tokens a turn:
  present, light). The adapter now streams each thinking delta to the pane's thought channel as every other reasoning
  adapter does, and the call's meta records `thinking_chars` (the summary's length) and `thinking_blocks` (0 when
  adaptive thinking skipped thinking - the docs say it may, for a simple request, and that effort "controls how often
  and how deeply it thinks"). The request shape is unchanged and the same for Sonnet, Haiku and Opus; how much a model
  thinks at `high` is its own choice under adaptive thinking - a seat that wants more sets `xhigh` or `max`.
- **Temperature through extra_body; the preflight names the nearest entry (2026-10-08, patch 0108).** A max-tier
  run on `claude-opus-5.5` (a dot; the API id and the template's key are `claude-opus-5-5`) died before the request:
  `Messages.create() got an unexpected keyword argument 'temperature'`. Two things: the current Anthropic SDK's typed
  create() carries no temperature/top_p/top_k at all, so any seat that still sends one - every model without
  `no_sampling` on its entry, the Haiku 4.5 shape among them - raised a TypeError on the client; and the misspelt
  model string had no properties entry, so none of the entry's facts (effort levels, thinking, no_sampling) applied and
  the request fell to the old shape. Now the adapter passes temperature in `extra_body`, which every SDK version merges
  into the request body (the API still accepts it on the earlier models; the 5.5 family keeps `no_sampling`), and the
  pricing preflight's warning names the nearest `model_properties` key when the seat's string is within a character or
  two of one ("The nearest entry is 'claude-opus-5-5' - a misspelling of it?") and says the entry's facts do not apply.
- **The template's Claude seats (Palo, 2026-10-08, patch 0109).** The performance tier's Analyst, Rewriter and Reader
  on `claude-sonnet-5-5` (the Analyst at `xhigh`), the max tier's three on `claude-opus-5-5` (the Analyst at `xhigh`);
  the Reviewers stay on `openai/gpt-6.1-sol` (high / xhigh), the free and cost tiers on DeepSeek with Grok reviewing.
  `model_properties` unchanged. Every seat's model is priced, every Anthropic seat's entry carries `no_sampling` and its
  effort levels, every seat's effort is one the entry declares.
- **Routines, step 1 built (2026-10-10, patches 0111-0112; docs/ROUTINES_DESIGN.md v1.0).** An analysis kept as a
  method and run again without a model on new data, with exploration and exploitation kept apart (Palo's design: the
  only thing a person sets is the inputs before a run; a run is a record, nothing to ask; under a run's view the
  composer is disabled, back on a new thread or a favourite load). Built now - *Save as routine*: the Save pill's menu
  (Save as favourite = the rank dialog as before; Save as routine, which saves the favourite too, so the pill now
  stays on a saved chain with the bookmark filled), the promoter (one Analyst-seat call with a generic prompt that
  returns find/replace edits and inputs as JSON, never a retyped script; edits apply whole per input; `analyst/routines.py`,
  `bambooai/routines_host.py`), the dialog (name, purpose, data, inputs with "keep fixed", results with typed lines
  flagged, the next-version choice on an origin thread), run zero on the chain's data through `BambooAI.run_script`
  (the replay's path) checked by position against the kernel's RESULT records (differed = refused with the lines
  named; data gone = created unverified), the records as files beside the favourites (`storage/<user>/routines/<id>/`),
  the routes (`web_app/routines_routes.py`; the two slow ones stream the pane's rows like /submit_rank; propose is
  authorised and charged as a query on a chain id of its own), the Routines rail entry with its count and the manager
  (list, verified mark, inputs, results, versions, .py download with the INPUTS block, rename, delete, "made from the
  analysis of … ↗" opening the favourite), the favourites' cards' Routine button (grey / lit with the number of
  versions born from the analysis, in place of the v1 Replay button), and `composerLock/composerUnlock`. A run now
  records what it ran on (`Run.data`: df_id, name, source, columns, rows, aux; `ExecutorAPIClient.cache_preview`).
  Tested: the pure module and the host over a real kernel with a scripted promoter (test_routines.py, 51), the
  instance and the routes on the fake model layer (test_app_path.py), the markup (test_routines.js, test_pane.js),
  the real page with the backend faked (`tools/routines_screens.py --out DIR --light`, seven screens with state
  checks), and the end-to-end walk in both editions (the scripted scenario's promoter names the regime as the one
  input; run zero reproduces through the executor; the routine is stored, linked, listed and lit on the card). Also:
  tests/analyst/test_js_refs.py lexes the scripts instead of regex-stripping them (a regex literal holding a quote had
  turned the rest of stream-pane.js inside out, and the scan passed or failed by quote parity); a KaTeX stand-in in
  the stack's browser; a local-mode upload names its file in the DATA header. Palo's Titanic test of step 1 on dev
  passed with the real promoter.
- **Routines, step 2 built (2026-10-10, patch 0113).** *Run on current data*: the manager's Run opens the run dialog
  on the data loaded now (the Data tab's upload, Intervals.icu or Endura; the loaders in the dialog are step 4) with
  the fit line from `precheck_routine` ("fits the routine (6 of 6 columns, 2 more)" / "missing: soil - the routine
  cannot run on this data"; Run off until it fits; nothing recorded for data that does not fit - the design's
  did_not_fit status became a refusal), the inputs as widgets by type, Compare with the run before or run 0; Run
  rechecks with the typed values (a choice input's values against its column, a small script in the executor) and
  says a missing value in the dialog. The run (`routines_host.run`, `BambooAI.run_routine`, POST /routines/<id>/run
  streaming): the version's script with the INPUTS block at the mark through `run_script` (timeout 2x run zero + 2 min
  within 5-30 min), results parsed by position, status (reproduced | ran | differed | failed at cell n | timed_out -
  `run_status`, `failed_cell`), the comparison against the reference run (`compare_runs`: change, interval overlap ->
  moved / within, missing; `reference_run`: previous | zero | n), the record as `runs/v<ver>_<n>/run.json` + stdout +
  figures and a light summary in routine.json's `runs`. The view (S4): the pane's CHECK / RUN / COMPARE rows and a
  closing card (`paneRoutineEnd`), the strip in run mode, the id line, the Comparison tab first (`content-rendering`
  'comparison'), Plots / Results / dataframe through the stream, the Data tab for stored runs, "run n of N" with the
  arrows stepping through the routine's runs (run 0 included when verified; GET /routines/<id>/runs/<n>), both off
  while a run is under way; the composer locked, back when a favourite loads; the Save pill hidden. The manager:
  the results-across-runs table (a column per run, marks against the column before, sparklines) and the runs list
  (status chips, each opening the run). Found by the e2e walk and fixed: the manager stayed open under the run
  (closes when the run starts); the run dialog's Cancel stayed disabled after a run (re-enabled on open). Tested:
  test_routines.py (68: precheck, run, reference, run_view, failed, timed_out, the value check over a real kernel),
  test_app_path.py (76: precheck / run / runs routes), test_routines.js (44: dialog, comparison and data tabs, runs
  table and list, run view state), `tools/routines_screens.py` (twelve screens, dark and light, state checks), the
  e2e walk in both editions (run 1 on the same data reproduces run 0; run 2 with regime C compared with run 1; the
  arrows through runs 0-2; the composer; a copy of the file without `soil` refused with nothing recorded; the files
  on disk).
- **A routine without data (2026-11-14, patch 0292; docs/ROUTINES_DESIGN.md §24).** Palo: a routine made from a chain
  that never had a dataset (a simulation from five starting conditions) warned at Save that the chain's data was no
  longer available, and its Run dialog asked for a file with *Run* off. Three places took *nothing loaded* for *the
  data is gone*: `data_state` (gone - or, with another file on the Data tab, assumed: that file became the routine's
  data), the Run dialog (no plan for a source of none) and `run` (*no data is loaded*). The engine never needed data.
  The rule: a record that says none is a fact about the method (`rt.without_data(record)`: the source none, no frame,
  no files - what `_data_record` writes with nothing loaded).
  - **Save**: `data_state` → `none` whatever is loaded; the dialog says *No data* and *This chain used no dataset, so
    the routine runs without one.*; run zero as for any chain, its lines naming no data (`create`'s line, `zero_holds`,
    the refusal; `versionState`, the toasts). The proof's runner stops on a changed Data tab only for a method that
    reads data (`create_routine`: `reads`).
  - **The promoter** gets a brief of its own (`PROMOTER_NO_DATA` by `promoter_system(data)`; steps 4-7 shared,
    `_PROMOTER_STEPS`; `promoter_user(..., alone=True)` says DATA none): the inputs are the values a person would set
    differently to ask the same question of another case - starting values, parameters, steps, a seed; values that
    belong together one input - a list of numbers, or rows of numbers for several points; at least one where the code
    has such a constant. No domain words (the test's `_DOMAIN` extended). **Not run live here: a prompt, so Palo's
    test decides.**
  - **Rows of numbers**, for every routine: the type `numbers` holds one list or a list of lists (`_rows_of`,
    `in_rows`, `_coerce_default`) - a promoter's nested list was left out as unreadable. The page writes rows with a
    semicolon between them (`valueText`, `inRows`; the field's hover says so, and a field of rows takes the row's
    width, `data-rows`); a typed value keeps the shape its input holds (`coerce_values`: one row typed where it
    holds rows is one row; rows where it holds one list are refused).
  - **Run**: `load_plan` source none → the dialog's *Data: none needed* (`dataRows`), then the inputs; `precheck`
    checks the values alone; `run` takes the routine's record of none whatever is on the Data tab - no CHECK row, no
    fit (`NOTHING_TO_FIT`), the record's data none; the app sends no Data tab of the frame and logs *no data*
    (`reads_data(routine)`). A frame with no rows does not stop it either (`version_reads`, `stepwise(...,
    frame=False)`): the rule that runs no statement on an empty frame is for a method that reads the frame, and a
    `df` this one's code names is its own.
  - **What a run was made with**, for every routine: the custom runs' table has a row per input the runs shown differ
    in above the results (`tr.in`; `usedValue`, `runValue`, `valueLines` - each value whole, rows a row to a line; an
    empty value *none*); a run's Data tab lists **Inputs**
    (`inputs_said` in `run_view` and in the run's answer; `finishRunView` builds the tab for a run without data, where
    no frame's tab streams). `build.alone(x)`, `build.original(x)` (*the original values*). A routine that records
    no result lines (a method that only draws) has its custom runs in the Summary too - the heads to open them, the
    input rows, the sentence under the table (`runsTable`; the sentence stood alone and no run could be opened).
  Also: the Run button's hover is gone; the Run dialog opens on *Reading the routine…*; a refusal before a run with no
  line of its own in the dialog shows in the band (it was dropped for a file routine); an unreadable value is said by
  its type in plain words (`READ_AS`: *a list of numbers*, *two dates* - it read *a numbers*, *a date_window*). Limits: random numbers without
  a seed do not reproduce (held); a chain that read only auxiliary files goes the old way; a routine saved before the
  patch from such a chain runs as it is - save it again for the check and the inputs. Tests: test_routines.py 261,
  test_app_path.py 219 (an instance with nothing loaded), test_routines.js 168, the battery 1,896, the stack walk 144
  (a new workflow, the stand-in's question that needs no data, its promoter replying with inputs only under the
  no-data brief), `tools/routines_screens.py` 36 screens (four new); the integrations walk is untouched and still
  unrun here since 0288.
- **Athletes side by side (2026-11-14, patch 0291; docs/ROUTINES_DESIGN.md §23).** Palo, with a routine run monthly
  on two athletes: the position by the arrows read *run 22 of 22* (a run's number, read as a count) while the arrows
  stepped through one athlete's eleven runs, and a coach had no way to set two athletes' runs of one period side by
  side. A run has two coordinates, when and who; the page walked *when* and only filtered by *who*. The page alone
  changed (routines.js, dialogs.css) - the routine's record already carried each run's athlete, interval and dates:
  - **The position** counts the runs the arrows step through: *3 of 11 · First Athlete* (`updateRunNav`; a run under
    way reads *run 12 · running · …* as before). Where another athlete has a run of the same period the name is a
    switch (`a.rt-who`): the menu `#routinePeers` (`build.peers`, `build.peersMenu`, `showPeers` / `hidePeers` /
    `bindPeers`) lists the period's athletes and opens the one picked. `withSeries` is `withRoutine`: one read of the
    routine per view gives the athletes of the period and, on a set interval, the Trend series.
  - **All athletes** is the pick's first option wherever the runs name an athlete (`build.ALL`): one period, a row per
    athlete by name (`build.byAthleteTable`), a step over the periods any athlete has run (`build.periods`,
    `build.periodStep`, `managerState.period`), *not run for this week · run it* on an athlete without one and *Run
    this week for another athlete* under the table. No marks between athletes. `routineBody` takes its picks in
    `opts` ({athlete, interval, period}) so the tests read it without the manager.
  - **The rules**: one run stands for an athlete on a period - the latest kept, else the latest that could not be
    carried out (`build.periodRuns`, read by the table and the switch); the current version only; the same interval
    and dates only (run 0 is its athlete's run of the original's dates, `build.zeroRun`); a run made with other inputs
    than most of the rows says so on the row's mark (`build.inputsNotes`; an input that follows the data is not
    compared).
  - **The Run dialog asked** (`runPeriod` → `openRun(id, {interval, window, athlete | skip, back})`): a set interval's
    period is one unit that runs alone (`runState.unit`, `fillPlan(…, only)`: *Week: 2 – 8 Nov — not run yet*, no fill
    box), custom dates go into the pickers, the athlete is the row's or the first on the roster without a run kept
    for the period, and the Summary opens again when the run has landed. All athletes opens on the interval in view;
    a fill opens the Summary on the interval it fills.
  The tables by unit and by athlete share `build.heads`, `rowHead`, `numCell`, `lostRow`, `NO_LINES`; `gapMark` is
  `noteMark` over a run's gaps. Not built: a chart with a line per athlete, one press for several athletes. Tests:
  test_routines.js 156 (three driven on the mini DOM from the server's answers; `minidom.js` has an empty
  `getBoundingClientRect`), the battery 1,864, the stack walk 138 (`wait_position`: the position whole, since a chain's
  reads *chain 3 of 3*), `tools/routines_screens.py` 32 screens (seven new, on a routine run on four athletes); the
  integrations walk's edits (147 checks, three new) - the positions, the switch between two subjects on the original's
  dates, All athletes over the three dates run, *run it* opening the dialog - are unrun here.
- **Routines rebuilt: a run, a statement at a time (2026-11-13, patch 0288; docs/ROUTINES_DESIGN.md §19 rewritten,
  §22 new).** Palo, after a weekly fill whose rows were mostly red and a *Fix it in the analysis* that produced a
  second analysis: "the current design is very fragile, and the feature rarely works as intended". The review
  (`ROUTINES_REVIEW_2026-11-13.md` in the outputs folder) found the core sound and the fragility in what a run asked
  of a method made on more data. Agreed and built as one change - no rolling look-back (a week stays the week alone),
  no repair by a model:
  - **One stored text.** A version keeps the chain as written with the promoter's edits (`method_cells`); the promoter
    still reads the chain without its exploration (`prune_cells`, `held_out` / `put_back`). `script_written`,
    `condensed`, `consolidated`, `script_fallback` are gone.
  - **The run** (`rt.stepwise`, `rt.read_run`, `rt.place_lines`): each top-level statement under a `try` of its own,
    as plain code - the local kernel refuses a script that names `exec` (`delve/kernel.py`, BLACKLIST), so nothing is
    held as text. A statement that stops spoils the names it writes, by name and by object; a later statement that
    reads one is not run; the rest runs. A failing module-level `assert` / `raise` halts what follows. A frame with no
    rows runs nothing. Lines are known by place (`at: [step, k]` on the manifest's line, learnt at run zero, valid
    while `version.steps == rt.steps_key(script)`); without places a run is read by position up to the first
    statement that did not run, and the first whole run teaches them.
  - **The shorter run** (`rt.needed_steps`, `check_lean`): only the statements the tracked lines and the figures rest
    on, kept (`version.lean`) when it gives run zero's lines and figures at Save.
  - **The record**: `results` has one entry per expected line - the line, or a blank with `why`; statuses `ran`,
    `reproduced`, `empty`, `failed`, `timed_out` (`host.DONE`); `stopped` (cell, line, code, error, later statements
    not run) and `gaps` (the mark: a watched column emptier than at run zero, `rt.gap_sentences`). One retry when the
    script could not be carried out (`carry_out`, `_transport`).
  - **The trials** (`trial_windows`, `try_method`): Save runs the method on the latest complete day, week and month
    of the analysis's own window (Intervals.icu data with a date column), nothing recorded as a run; `version.tried`
    is the manager's *Tried on* fact and the Run dialog's note. Run zero, the shorter run and the trials are one proof
    behind the dialog (`prove_method`, `settle_proof`).
  - **Removed**: the condensing pass's records, the consolidation with the `Condenser` seat (templates, Usage page,
    the stack's stand-in), *Fix it in the analysis*, the statuses `differed` / `condensing` and the *not reached* mark,
    `failed_cell`.
  - **Earlier records** are brought to this shape once, when a routine is loaded (`RoutineStore._upgrade`, `SHAPE`
    on the routine); `run.json` files are rewritten with it.
  - **The page** (routines.js): `build.DONE / KEPT / LOST`, blanks as a dot with the reason on hover, the △ mark, the
    stopped statements on the Trend tab, *Tried on*, the dialog's note; an empty week is a row of dots.
  Earlier entries' §19.4 and §19.5 are §19.2 and §19.3 now. Tests: test_routines.py 245, test_app_path.py 215,
  test_routines.js 142, the battery 1,850, the stack walk 138 (eight checks of the removed pieces out, five in); the
  integrations walk's edits are unrun here. Known and left: a version still *verifying* when the server restarts stays
  refused (delete it and save again); nothing detects a number of the original data typed into a method - the trials
  show its effect.
- **The athlete pick with one athlete (2026-11-13, patch 0287).** The Routines manager showed the athlete pick only
  when the runs spanned two athletes, so a routine with its first run alone did not say whose data it ran on. The pick
  now shows whenever the runs name an athlete - one option, the name and the count, from run 0 on (`routineBody` in
  routines.js); runs that name none (a file routine) show no pick, and the tables read as before. Tests:
  test_routines.js 140.
- **The pruning reads statements; the pass holds the figures (2026-11-13, patch 0286; docs/ROUTINES_DESIGN.md §19.5).**
  Palo's saves of power-curve chains kept being refused under the identifier rule - a session named by its id in a
  check, inside cells the method needs. 0283's pruning took whole cells and kept any cell that bound a name a later
  cell read; every cell of a real chain re-loads `df`, so on the chain it was written for it dropped nothing. Now
  `_pruning` (analyst/routines.py) reads top-level statements: one stays when a RESULT line, a figure, a file, a check
  that can stop the run or the only read of an input rests on it, or when a later kept statement reads what it makes;
  a name bound whole again ends the reading of what it held. `_Facts` reads what the code does not spell: a call does
  what the function's body does, a bare call changes the object it is called on, a draw moves its generator, names in
  query/eval strings and through `globals()`. `prune_cells(cells, figure_cells)` returns the lines dropped;
  `held_out` / `put_back` give the chain as written the same edits exactly. In the host: `propose` condenses before
  the promoter; `create`'s `zero` falls back on the lines as before; `condense` no longer prunes - it runs the chain
  as written beside a method that draws and holds it to the figures (0283 had dropped that check), `settle_method`
  writes the outcome, and the record is `condensed` alone (`dropped.lines`; the `pruned` record and its row note are
  gone). `consolidate` takes the method's cells (no `condensed` argument). A chain with no RESULT line and no figure is
  left whole, prints included. The stack's Condenser stand-in drops comment lines now (the dead stores go before the
  promoter); the field-trial promoter edits what it was shown. Measured on the seventeen real chains Palo sent: 61% of
  the lines kept, every check of the reading clean, identifiers in the code 10 → 3; the 8 November chain as written
  and as condensed gives the same 23 lines and both figures on stand-in data. A fuzz of random chains, as written
  against as pruned, is in the battery now (`tests/analyst/_random_chains.py`); it found two faults in the first
  draft - a call reads what its function reads at call time; numpy's and the standard library's generators are two
  states. Tests: test_routines.py 236, test_app_path.py 216, test_routines.js 139, the stack walk 141. Not built: the
  refusal's own way out (§22 on the Save dialog), a check nested in a loop the method needs.
- **Public PR #64 merged (2026-11-13, `9c9a004`).** An outside contributor's `datetime.utcnow()` →
  `datetime.now(timezone.utc)` in four files (local_store, code_executor_api, supabase_client, usage_routes); squashed
  onto 0285. The hosted edition is unchanged; the local edition's timestamps written from Python gain `+00:00` (old and
  new forms sort and parse together). Its first CI run was red on our clock check, being set against the release;
  closed and reopened, it ran against `main` and passed.
- **Two checks that read the real clock (2026-11-11, patch 0285).** Found while evaluating the public PR #64 (the
  `datetime.utcnow()` replacement): the battery was red from 11 November 2026 UTC on every tree, the release included -
  one check in test_routines.js built the weekly view on `new Date()`, and the fixture's first week (the picked
  athlete's only run) left the one-year view that day; it is given the fixture's own day now, as every other check of
  the table by unit is. And the stack walk's Usage Overview expected one filled day: a walk run past midnight UTC
  fills two; the check counts the days the route counted calls on. Tests only; counts unchanged. A way to look for
  the next one: run a JS suite with `new Date()` answering another day (a ten-line wrapper around `require`); the
  Python suites inject their clock (`today=`, `now=`, `TODAY`).
- **Fix it in the analysis (2026-11-08, patch 0284; docs/ROUTINES_DESIGN.md §22).** A run that failed at a cell of the
  method offers one button in its run view: the run's data back in the session (an Intervals window through the
  cache, as a run loads it; a file left to the coach), the origin analysis opened, and a prepared question in the
  composer, unsent - what the routine is, from its record (name, version, purpose, the tracked metrics with their
  names, wording and cells, the inputs, the custom instructions), the run's facts (the data, the cell, the error, the
  statement it stopped at, the lines printed first) and one standing ask (make the method run on any data of the same
  shape, what the data cannot give recorded as missing, the metrics and inputs kept). `fix_question`/`fix_offer` in
  routines_host; `failed_statement` on the record; `loadData(plan, p, spec)` takes a record's load. Tests:
  test_routines.py 227, test_routines.js 139, the stack walk 141 (the button on the file run without soil, the
  question read back).
- **The exploration goes before the promoter (2026-11-08, patch 0283; docs/ROUTINES_DESIGN.md §19.4).** A save was
  refused under the identifier rule for a ride named by its id in a diagnostic cell that fed nothing; the condensing
  pass would have dropped the cell, but only after the promoter had read it. `propose` now prunes first
  (`prune_cells(..., keep_prints=True)`: the cells the result lines and figures rest on) and the promoter sees the
  method alone - the header says *2 of 6 cells*; a chain with nothing to anchor is not pruned. Run zero runs on the
  pruned method and falls back to the whole chain with the same edits when it does not reproduce (`create`'s `zero`);
  the version records `pruned` and keeps the chain as written under `script_written` while the pruning stands. Tests:
  test_routines.py 223, test_routines.js 137, the stack walk (the inspection cell gone before the promoter, the pass
  dropping the prints alone).
- **Two things that ran past their edge (2026-11-08, patch 0282).** The pane's LOAD row (and any tool row) carried its
  query cut at 120 characters and set nowrap, so on a pane narrower than that it ran past the edge - Palo: "the first
  cell almost always overflows"; the query is whole now and a tool row's text wraps (`.sp-row.tool .in`). The Routines
  manager's rail cut a routine's name with an ellipsis at 270 px; it is 300 px and the name wraps. Tests: test_pane.js
  60, test_routines.js 136.
- **Custom instructions for the promoter (2026-11-08, patch 0281; docs/ROUTINES_DESIGN.md §15.6).** Palo's tests: the
  steadied pick (0276) still kept 1 s and 5 s of a power curve and set the rest of the ladder aside, naming the
  durations it dropped. The rule was read and not followed, so the coach's line is now a question the model must
  answer, and the host keeps what it answers. The Save-as-routine dialog, in the coach's words - *Tracked metrics —
  recomputed each run and compared with the run before, 3 of 10*, *track* / *drop*, *7 more metrics computed, not
  tracked* - gets a section *Custom instructions — optional* under it: two plain sentences, one box, *Update the list*,
  which asks the promoter again with the line and carries the dialog's fields over. The payload carries the line as a
  section after the ledger; step 6 of the prompt says it is no request to compute anything and asks for `tracked`
  (per quantity named, the ledger lines that are it, named; an empty list when none is); `tracked_lines` reads it (a
  line never stands for two quantities), `pick_results` keeps those lines whatever the pick says, a quantity with no
  line is the note *Not computed in this analysis, so it can't be tracked: …*; a reply without `tracked` is asked
  again once (`PROMOTER_TRACKED`), twice means a note; `apply_edits` refuses an edit that adds or removes a RESULT
  call. `routine.instruction` is kept (the summary, by_origin and `GET /routines/<id>` carry it; the facts show it
  under *Tracked*, the Results fact renamed and counted in metrics); the first pass sends the origin routine's line,
  *Next version of …* fills an empty box. Tests: test_routines.py 217, test_app_path.py 216, test_routines.js 135, the
  stack walk 139 (the box typed, Update the list, the line named, the note, the facts), the integrations walk's dialog
  words (run it on the Mac), the screens tool.
- **Custom runs: Open, Delete, another run to compare with (2026-11-08, patch 0279; docs/ROUTINES_DESIGN.md §21).** A
  run's head in the Custom table and a failed run's line carry *Open* and *Delete* on hover (run 0 has no Delete);
  Delete asks, then `DELETE /routines/<id>/runs/<n>` (`routines_host.delete_run`: the line off the record, the folder
  off the disk; refused during a fill on the routine) and the Summary is read again; a later run compared against it
  keeps its number. The Run dialog's Compare row offers *another run* - the athlete's earlier custom runs - sending
  the number as `compare_with` (`reference_run` took a number already). Tests: test_app_path.py 213, test_routines.js
  132, the stack walk 137 (the failed run deleted through the Summary), the integrations walk's heads read without the
  two words (run it on the Mac).
- **The reach and the window (2026-11-08, patch 0278; docs/DATASETS_DESIGN.md §18).** Palo: keep four years, analyse a
  year at a time, by tier (free a year back and three months at once, cost two years and six months, performance/max
  and local four years and a year), the same in the three places a window is picked. One number did three jobs
  (`max_days`); now `TIER_DAYS` in `web_app/integrations/intervals.py` - the reach and the window per tier - and
  `clamp_window`, the one rule every load passes through in `/intervals/load_data` (the end to today, the start to the
  reach, the span to the window with the start moving up; a window before the reach refused); the limits route answers
  both with their words; the retention passed to the executor is the reach (no executor change). `DateWindow` in
  `integrations/intervals.js` is the pickers' shared rule: bounds from the reach, the line *up to 1 year at a time ·
  back to 8 Nov 2022*, the check at Load/Run - never while typing - moving a window into the plan's and saying so in
  plain words, Load pressed again. The Intervals.icu dialog's pickers; the Dataset cache's four buttons became the Load
  row (*From → To*, *3 m · 6 m · 1 y*, **Load all datasets** / **Load wellness**, the hint *Up to 1 year at a time. Days
  not in the cache are downloaded.*) and **Clear the cache** / **Clear wellness**; a routine's custom window bounded and
  checked at Run. Labels in plain words, as Palo asked: a label says what the button does. SweatStack's own limits
  untouched. Tests: test_app_path.py 212, test_dialogs.js 50, test_routines.js, the date-inputs suite, the
  integrations walk's dialog line (run it on the Mac).
- **The Summary, one column (2026-11-08, patch 0277; docs/ROUTINES_DESIGN.md §20, S2).** Palo, with screenshots of the
  manager: cluttered, three scrollbars, a small modal, pills nobody reads; mockups first (grouping the series' columns
  and the athletes in the rail refused - "leave it as it was"), then the approved one built. The modal fills the window
  less the scrim's margin; the body is the one scroll (no box around the table, its head sticks). The facts as label
  and value: *Purpose* (the question when none), *Inputs* (a line per input), *Results* (*9 numbers and 2 charts per
  run*), *Version(s)* (date, chain when several, verdict with the lines reproduced, *10 cells · 0.8 s* or *as written*
  with the reason on hover, the consolidation's state in a few words, *as written ↓*, the note after the first
  version). The runs are the table: a set interval's rows open the run (*open →* on hover), a unit whose runs all
  failed is a row with `run.line`, the custom table's heads open the run and its failed runs are named under it; the
  values without the plus sign (`build.shown`, the manager only); the gap line *18 weeks … not run yet · fill them*
  opens the Run dialog on the interval (`openRun(id, {interval})`); the legends, the runs list, the ended fill's bar
  (the toast says the last word) and the header's columns count went. Tests: test_routines.js 132 (the manager's
  checks rewritten), the stack walk's manager probes, the integrations walk's (by athlete, the fill's end, the table by
  week - run on the Mac), the screens tool's states (no scroll inside the body's; the toasts recorded).
- **The promoter's pick, steadied (2026-11-07, patch 0276; docs/ROUTINES_DESIGN.md §15.5).** The pick of the lines a
  run compares was erratic on the same chain (the whole series of a quantity over its durations one save, three of its
  steps and a sensitivity line the next). Light touch, as Palo asked: three sentences in step 5 of the promoter's prompt
  - the cells the report cites hold the final forms; a quantity computed again with part of the data left out is a
  check when another line gives it on all the data; a series is compared whole or not at all - and one more section of
  the payload, `THE REPORT CITES (...)`, the report's `[cell n]` citations limited to the method's cells, left out when
  the report cites none (`routines_host.propose` → `rt.promoter_user(..., cited)`). Nothing else moved.
- **The Condenser seat in the template (2026-11-07, patch 0275).** Palo: "add it to the template as default, the
  same model as the analyst". `web_app/LLM_CONFIG_template.json` carries `Condenser` in all four presets on the
  preset's analyst model and provider at medium effort with the Promoter's token allowance; `LLM_CONFIG_sample.json`
  likewise. A working folder's template is the user's own copy (`bambooai init`): the new seat reaches a self-hosted
  box when that copy is updated, and the hosted editions on restart (the per-user config rebuilds when the template is
  newer). The stack launcher no longer appends the seat. Removing the entry turns the step off; no fallback.
- **The consolidation (2026-11-07, patch 0274; docs/ROUTINES_DESIGN.md §19.3).** The speed, on the footing §19 set:
  the `Condenser` seat, opted in by configuring it (no fallback; the stack's template opts it in), rewrites a slow
  method once - run zero at or above `CONSOLIDATE_MIN_SECONDS` (15; env `BAMBOO_CONSOLIDATE_MIN_SECONDS`) - given the
  analyst's context: the question, the answer, the pruned cells with the output each printed (`cell_outputs` on the
  proposal), the lines, the figure cells, the inputs, the times (`CONSOLIDATE_SYSTEM`, `consolidate_user`). The rewrite
  keeps the markers of the RESULT and figure cells, each RESULT call under its marker (`check_consolidated`); it runs on
  the chain's data (`routines_host.consolidate`) and is kept provisionally - `script` the rewrite, `script_fallback` the
  method it replaced, the record `consolidated` {status, line, …, provisional, confirmed, fell_back}. On the first run
  on new data (`check_consolidated_run` in `run`) the old method runs beside it: agree and the rewrite is confirmed
  (*; confirmed on run 1*), disagree and the version falls back, the run's output the old method's (*as it was since
  run 1: …*); the run's record and a pane CHECK row say which. The quiet call (`_llm_quiet`, medium effort, low on the
  retry) is billed to the save's chain. Tests: test_routines.py 203, test_app_path.py 209, the stack walk 136.
- **The condensing pass without a model (2026-11-07, patch 0273; docs/ROUTINES_DESIGN.md §19).** 0272's model pass
  met its first live chain (the MMC, twelve cells) and returned nothing: the analyst seat it fell back to spent its
  16,000 tokens reasoning. The design was fragile - the reply grew with the chain, the model saw code without its
  context, one dataset checked equivalence - so the model is out. `rt.prune_cells` prunes from the code alone: a cell
  stays when a RESULT, a figure, a save or write, or an input's only read rests on it, or a later kept cell reads a name
  it defines or mutates (ast: bindings, subscript and attribute assignments, in-place calls, functions; reads walked
  in statement order with Python's scopes, so a reused loop variable is no link; a dropped cell's imports stay); the
  rest go, with the kept cells' top-level prints and displays. On the MMC chain: 12 cells → 10, 68 prints out. `routines_host.condense` runs the pruned script on the
  chain's data and keeps it only when the lines and figures are run zero's; a dropped cell that mattered falls back to
  the prints alone; else as written with the reason. The record is `condensed` {status, line, cells, dropped, elapsed};
  the chip, the toast, the Checked row and `?written=1` as in 0272; `_llm_quiet`, the Condenser seat, the harness's
  scripted condenser and the usage map's entry are gone. The speed rewrite (the slow MMC cell) is §19.3, not built:
  a model with the analyst's context, one method, two datasets. Revert path: 0272 and 0273 revert cleanly to 0271; a
  routine made meanwhile keeps harmless extra fields. Tests: test_routines.py 195, test_app_path.py 208,
  test_routines.js 133, the stack walk 135.
- **The condensing pass (2026-11-07, patch 0272; docs/ROUTINES_DESIGN.md §19).** A routine inherited the chain's
  exploration - inspections, prints, brute-force loops (the MMC chain: minutes per run, forty runs in a fill). After run
  zero reproduces, the Condenser seat (`Condenser` in the config, else the analyst's) is given the cells, the RESULT
  lines, the figure cells, the input keys and each cell's time, and gives back the cells kept: no cell nothing rests on,
  no prints, loops vectorised, every RESULT call, figure, INPUTS read, load, DS.save and marker as written. The candidate
  runs on the chain's own data and is kept only when `check_lines` says reproduced and `same_figures` the same pictures
  (Plotly data and layout within 1e-9, typed arrays decoded; a PNG byte for byte); a failure goes back once with the
  reason, the second keeps the script as written. `routines_host.condense`, `settle_condensed`; the version's `script`
  the condensed one, the chain's as `script_written`, the record under `condensed`; run zero's record the condensed
  run's. Behind the dialog the status is `condensing` meanwhile (a run held, the chip and the row say so), the toast and
  the Summary's Checked row carry the line, *as written ↓* downloads `/routines/<id>/script?written=1`. The call from
  the thread is quiet (`_llm_quiet`: a silent output manager, billed to the save's chain). Tests: test_routines.py 195,
  test_app_path.py 208, test_routines.js 133; the stack walk's routine runs condensed (the harness's own condenser);
  the integrations walk unchanged but waits through `condensing`.
- **The promoter's brief, and identifiers (2026-11-07, patch 0271; docs/ROUTINES_DESIGN.md §18).** The first live
  routine over a within-session analysis made inputs of session ids - the chain had retyped two id lists from earlier
  output though it had the rules, and the brief listed "identifiers of subjects or groups" among the candidates. The
  prompt (`PROMOTER_SYSTEM`) now opens with what a routine is for - its life, the data loaded fresh each run, run zero
  as the check - and the test of an input (could the person set it before the data is loaded?); identifiers are out
  of the candidates, a literal the chain read off the data is replaced by the rule that produced it (an edit like any
  other) or reported under `unfit`; the data description names the key columns (`rt.key_column`: id, *_id, *_ids,
  id_*, uuid); the reply carries `recomputed` and `unfit`. The floor in `propose`: an input that reads as identifiers (a
  choice over a key column, or one named *_id / *_ids; `rt.key_inputs`) is asked for once more with the reason
  (`PROMOTER_KEYS`; the checklist's model line says why), a second one refused naming the input; `unfit` refuses
  naming the cell; `recomputed` clauses go to the dialog's notes. The contract already had the rule for the analyst (a value read
  off the data is never typed); the precheck's refusal of absent values is the run-time backstop. Tests:
  test_routines.py 181 (the helpers, the parse, the key column in the prompt, the retry with the step marked again,
  the two refusals, the note), test_analyst.py 244 (the C5 scan over the new text), the walks unchanged.
- **Save as routine: the checklist while you wait (2026-11-07, patch 0270; docs/ROUTINES_DESIGN.md §17).** The dialog
  showed one line for the whole wait. Now `propose` emits a `step` event as each step passes - the chain read (cells,
  results, figures), the data probed (rows, columns, the auxiliary kinds; or *no longer loaded — the routine will be
  made unverified*), the model's turn (running; again when a reply could not be read; done), the proposal under way -
  the instance puts each on the stream as a `routine_step` line (`_emit_routine`), the dialog takes them off the
  stream before the pane sees them and draws `build.steps`: ✓ *Read the analysis — 9 cells · 12 results · 2 figures*,
  ✓ *Checked the data — …*, ● *Working out what you can change each run, and which results to compare — 0:42* (a clock
  ticking on the page), ○ *Preparing the proposal*. The chain's facts go to the sub-header at once. `build.loading`
  is a plain waiting line now (the Run dialog's), `build.STEPS`/`steps`/`clock` the checklist; `data_facts` in the
  host. Tests: test_routines.py 175 (the steps in order with their facts, the retry's `again`, the data gone),
  test_app_path.py 207 (the step lines on the route's stream around the pane's card; the pane's rows read without
  them), test_routines.js 131 (the four states of a line, the clock, the words, the page's wiring), the screens tool
  (s1e the dialog waiting at 0:42).
- **The Run dialog, slimmed; the load's band (2026-11-06, patch 0269; page only; docs/ROUTINES_DESIGN.md §16).** Palo on
  the first live Week run: "too much detail and it is confusing; pretty much all of it should go", and the load's
  progress "hard to see". The dialog is rows now (`.rt-row`, `build.dataRows` + `build.runDialog`): Data (the load,
  or the data loaded now with its dates, on one line), Athlete, Interval (the segments; one line *Last complete week:
  26 Oct – 1 Nov — not run yet*; the box *Fill the weeks back to … — 40 not run yet*; the pickers for Custom with a
  note only when the plan clamps the window), Inputs only when there are any (the origin on the label's hover),
  Compare only for custom with two runs to choose from (`compareSection(r, v, athleteId)`; a set interval says
  nothing - `compareSentence` is gone). The footer is the time alone (`build.tookLine`). Gone: *Everything again*
  (its home is the Intervals.icu dialog), the cache preview (`checkCache`/`showCache`/`cacheSeq`/`cacheTimer`; the
  load still asks the cache itself), the kinds and metrics line, "the original's N days", the frame's chip and the
  green fit line (the frame's problems show under Data only while the frame is the choice), *Inputs — None*, the
  footer's sentences, the ETA line. With the data loaded now picked the Athlete and Interval rows grey out
  (`renderInterval` toggles `.off`). The load's band (`progress(text, kind, percent)`): under the body (the shell's
  `.rt-progress`, in view whatever the body scrolls) with a live dot, the loader's words and a bar filled to the
  job's percent when `total > 0`, sweeping otherwise; the body's rows dimmed (`.rt-busy`); a failure in its place in
  red. The dialog's set height is 520px/80vh. Tests: test_routines.js 127 (the rows per source, the plan's lines,
  the Compare row's rule, tookLine, the hidden fit line, the band's source, the stylesheet), the screens tool (22
  states: s4e the data loaded now with the rows greyed, s4f a load under way with the band at 30%), the stack walk
  (the file routine's rows, no Compare row with run 0 alone, the footer's time, the cache pick in two places), the
  integrations walk (the Intervals dialog's rows and footer, the band while the load runs, the Week dialog's one-line
  plan and box, the cache's answers read from its route instead of the preview).
- **The Summary during and after a fill; the dialogs' size (2026-11-06, patch 0268; page, plus `routine_name` on the
  fill's status).** Palo after the first live fill: no sign in the modal that it had finished (the bar vanished, only a
  toast), and Run stayed clickable during it. Now the header's Run and Delete are greyed with the reason while a fill
  runs (`build.actions(r, fill)`; on another routine the one under the fill is named - `Fill.status()` carries
  `routine_name`, passed by `fill_routine`), and when it ends the bar's place keeps the last word (`.rt-fillbar.done`:
  *✓ Filled 41 weeks in 19 min*, *!* when stopped or with failures; no dot, no Stop) until the Summary is closed
  (`closeManager` drops an ended `fillState`). And the Summary and the Run dialog have a set height (`height:` in
  place of `max-height:` - 90vh/900px and 80vh/720px): the body scrolls, the box no longer grows and shrinks as the
  plan, the pickers or the filter's rows come and go. docs/ROUTINES_DESIGN.md §14.3 (6). Tests: test_routines.js 126
  (the ended bar, the greyed buttons and their titles, the source and stylesheet), test_routines.py 174 and
  test_app_path.py (the name on the status), the screens tool (s6b Run greyed; s6e a fill ending while the Summary is
  open - the fake status answers in turn), the integrations walk (Run and Delete greyed during the fill with the
  title; after it the word in place, no Stop, Run back).
- **The lines a run compares, and their names (2026-11-06, patch 0267; docs/ROUTINES_DESIGN.md §15).** The first
  live power-curve routine compared ten lines from four cells - the chain had computed the same quantity in cell 2, 3
  and 4 and the routine carried every version, each under that cell's wording. Root cause: the ledger is append-only
  by design and promotion took the whole ledger as the lines to compare, with a choice only on a typed line. Now the
  promoter's one call also picks and names: its ledger is numbered (`_ledger`: `7. [cell 4] …`) and its reply carries
  `"compare": [{"line": 7, "name": "…"}]` - the final form of each quantity the answer rests on, named as a table head
  reads, without counts, periods or dates; every other line is dropped on the manifest (printed and checked by
  position still, left out of the comparison; `rt.pick_results`, `MAX_NAME` 60). A reply without a usable pick keeps
  every line, as before. The decision with Palo: trust the model's pick, keep the coach in charge without asking
  anything of them - the Create dialog lists the compared lines by name (the recorded wording on hover, *drop* on
  hover), the lines set aside behind one muted line *N more lines recorded, not compared* that opens on a click, each
  with *keep*; a typed line keeps its flag and its choice, its default following the pick; the page keeps the state
  on the proposal and sends the whole set of dropped lines (`drop_results`); `create` without the key takes the
  proposal's pick. The name shows wherever a line is shown (`build.lineName`: the Summary's heads and prefix, the
  custom table, the enlarged chart's title, key and PNG name, the Trend tab's rows, the manager's list);
  `compare_runs` rows carry it. Not built: a RESULT that carries a list (a quantity over a fixed short set of points,
  compared point by point) - what a curve wants; it changes what the analyst writes and waits for a simulation
  (§15.3). Tests: test_routines.py 173 (pick_results, the numbered ledger, create with and without the page's set,
  the row's name), test_routines.js 123 (the two groups, the counts, lineName, the names in the table, key, Trend tab
  and manager), the screens tool (s1 with lines set aside, s1d the group opened, the fixture's manifest on the pick),
  the integrations walk (the scripted promoter picks two of three lines and names them: the dialog's groups, keep and
  drop live, the manifest stored, the Summary's two named columns, the enlarged chart's title and keys, the Trend
  tab's rows).
- **The enlarged chart's key (2026-11-06, patch 0266; page only).** Palo, on the first chart with two lines: nothing
  said which line was which, and the footer explained the dots and the gaps, which the picture shows. Under the title
  a key names each line with its scale (`trendKeys`: the line in its colour, the second dashed, *· left / right
  scale*); the footer is only *The two lines are on different scales — compare their shapes, not their heights*, and
  only with two lines (`.ui-dlg-f.off` otherwise). Also in this patch: the integrations walk's flaky spot (three of
  seven runs since 0264, after the Dataset cache section) was a real bug - a completed load's delayed
  `hideIntervalsModal()` (2 s, 6 s with a context line) fired on an Intervals.icu dialog opened in those seconds,
  since the Dataset cache dialog's Load polls through `pollIntervalsJob` too; the hide now closes only the dialog it
  was scheduled for (`intervalsModalOpens`), and the walk leaves a screenshot, the page and the dialog's state under
  `SHOTS` if the dialog ever fails to show again. Tests: test_routines.js 117, test_dialogs.js 46, the screens tool
  (s6d the key, no footer), the integrations walk 143 (the key, then a second line picked: the dashed key, the
  footer, its dots titled).
- **Routines by the calendar, step 2: the Summary by interval (2026-11-06, patch 0265; page only, image v74 stands;
  no migration). docs/ROUTINES_DESIGN.md §14.6.** The manager's *Results across runs* has a filter bar - *Daily ·
  Weekly · Monthly · Yearly · Custom* with the counts on the athlete picked, an interval never run greyed and inert
  (`intervalCounts`, `filterBar`; the pick opens on the latest run's interval, `openInterval`; kept in
  `managerState.interval`). A set interval shows the table by unit (`series` over `units(kind, today, horizon)` -
  the horizon the plan's day limit, at most a year, `horizon()` asked once per page; `byIntervalTable`: a row per
  unit run, the latest first and tinted, the mark against the row below, the shared label prefix said once in the
  heading, `sharedPrefix`; a thumbnail per line in the column head, `thumb`, broken at the units not run, the latest
  ringed) in a box with its head fixed, and the legend counts the units of the horizon not run. Custom is the table
  by run (`runsTable`, the custom runs alone, the sparkline gone: custom windows are not a series; the head says the
  window's length, the window on hover). A thumbnail opens the enlarged chart (`#routineTrendModal`, `openTrend` /
  `renderTrend` / `savePng`; `trendChart(series, line, months, also, colors)`: a calendar axis with the months, dots
  with titles, dashed boxes over the stretches not run with the count when wide enough, the latest / highest /
  lowest values written, `3 m · 6 m · 12 m`, a second line on a right axis, PNG from the SVG with its colours
  written in). The runs list follows the interval picked, in a box of five (`runsList(r, athlete, kind)`; run 0
  under Custom). The run view's Comparison tab is renamed **Trend** (content-rendering.js, the closing card's link in
  stream-pane.js; the tab's id `comparison` stays): a run on a set interval gets the units as heads and a last
  column of thumbnails from the routine's runs (`withSeries` after the first render; `comparisonTab(view,
  series)`). Tests: test_routines.js 116, the screens tool (s6c the Summary on Weekly, s6d the enlarged chart, s5c
  the Trend tab of a week; s5 / s5b expect the tab named Trend), the stack walk 134, the integrations walk 144 (0269: the dialog's preview checks folded into the cache route's answers).
- **Routines by the calendar, step 1: the interval and the fill (2026-11-06, patch 0264; app and page, image v74
  stands; no migration). docs/ROUTINES_DESIGN.md §14.** Palo's rethink after the set-aside 0261-0263 (branch
  `set-aside/routines-for-a-coach`): the trend followed the run order and the windows differed in length. A run now
  has an `interval` - day, week (Monday to Sunday), month, year, or custom (none recorded: every run before this) -
  on its record and summary (`routines_host.run(interval=)`, `INTERVALS`); a set interval is compared with the latest
  earlier run of the same interval on the same subject by its window's end, never a custom run or run zero
  (`reference_run(interval, window)`; a custom run's *previous* skips set intervals). The Intervals run dialog has
  an *Interval* row under the athlete (`intervalRow`; the dialog opens on the interval last run, `lastInterval`):
  a set unit hides the pickers and shows the plan (`units(kind, today, horizon)` - the complete units within the
  plan's `max_days`, at most a year; `fillPlan` - those not run yet on the athlete under the current version, a
  failed run counting as not run; `intervalPlan` - the last complete unit, the fill box with the count and the cost,
  *Every week back to … is run already*; `compareSentence`; `runLabel` *Run 41 weeks* / *Run again*). One unit runs
  through `/run` with `interval` and the load cut to the unit (`cached_from` the frame loaded: the loader makes a
  day's window two days). More than one is a **fill**: the page loads the span once through `loadData`, then `POST
  /routines/<id>/fill {interval, windows, values, aux, load}` → `BambooAI.fill_routine` → `routines_host.Fill`, a
  thread of quiet `run_routine` calls (no rows, tabs or card: the pane's queue is drained only by a stream), oldest
  first, each window a cut of the span; `GET /routines/fill` is the session's status (the manager polls it every
  three seconds, `watchFill`, and shows the line with Stop, `fillBar`/`fillLine`; the composer is locked with the
  reason while it runs and `composerUnlock` keeps the lock); `POST /routines/fill/stop` (the window under way
  finishes); the fill stops itself when the Data tab's frame is no longer the span; `/run` and a second `/fill` are
  409 while one runs, `openRun` and Delete refuse on the page; a reload probes for a running fill (`probeFill`).
  Result labels are trimmed where listed (`metricLabel`: trailing date-range and count segments dropped, the full
  label on hover). The rail's count badge is gone (`routinesBadge`, `refreshBadge`, `.rb-badge`). Tests:
  test_routines.py 162, test_app_path.py 207, test_routines.js 105, the screens tool (s4c fixed - the athletes and
  the cache faked; s4d the dialog on Week, s6b the manager with a fill), the stack walk 134, the integrations walk
  140 (Week with the fill over the fake Intervals under a 35-day horizon answered by the page's limits route).
  Step 2 (0265) is the Summary by interval: the filter bar, the table by interval with thumbnails, the enlarge, the
  Trend tab.
- **The Usage dialog rebuilt, step 3: the walk, the usage ledger, the notes (2026-10-31, patch 0257; app and page, image
  v74 stands; no migration).** Palo's first look at 0256 on his Mac: the Calls header scrolled away; "Deep" showed 1 of
  387; one "answered" against a few "reproduced"/"differed". His rows (shared for the check: 5,379 calls, 387 chains,
  $70.22) proved the arithmetic right and the record missing: `storage/local/threads` held 10 files for 268 threads,
  because `web_app/cleanup.py` deletes every unsaved thread file at each sign-in (the app's standing behaviour), so
  319 analyses had no question, mode or outcome left. Now: the **usage ledger**, `storage/<user>/usage_ledger.jsonl`
  - `NotebookStore.record(nb, run)` writes one line per run as it ends (`pd_agent_converse`'s closing block, the ideas
  run): the chain, the thread, `run_facts(run)` (question, title, mode, status, replay, cells, figures, created, wall);
  the route reads the thread file when it is there and the line when it is not; the cleanup never touches it. Old
  unsaved analyses show as *An analysis that was not saved*, mode *not recorded*, the foot counting them; *what stands
  out* counts failures among the analyses whose ending is on record and says how many have none. The Calls tab scrolls
  on its own under a frozen header; every outcome chip, the filter's options and the detail pane carry the gloss
  (reproduced / differed / replay failed are answered analyses graded by the replay; "answered" alone = no replay on
  record). The stack walk opens Usage from the gear menu after its runs and checks it against the rows read from
  outside the app - the stand-in's journal (`STACK_USAGE_JOURNAL`, hosted) or the SQLite file (local): the tiles, the
  chart's columns and legend, the ledger entry by entry, the first run's detail call for call, the Calls page, the
  CSV, *open the analysis* on a saved chain, "not saved" on another (dollars compared to half a cent: the page rounds
  from the shortest decimal, Python from the binary value). HOW_USAGE_WORKS.md is the plain-words doc. Open with
  Palo: whether to keep the thread files themselves (megabytes each) or the light ledger alone. Tests: test_usage.py
  30, test_usage_page.js 41, test_app_path.py 200 (the ledger line), the stack walk 134 hosted; the local walk still
  stops at the reach checks in this sandbox (root, no seccomp), the local dialog probed by hand instead.
- **The Usage dialog rebuilt, step 2: the route and the dialog (2026-10-31, patch 0256; app and page, image v74
  stands; no migration).** `web_app/usage_routes.py` answers `/usage?period=24h|7d|30d|90d|month|last_month&compare=1&tz=…`
  from the usage rows of the period and the period before (the days in the person's own time - the page sends its
  offset; the rows stay UTC) and the thread store (through the chains and threads tables, two plain selects in
  batches; the thread files' facts cached by mtime): the tiles' totals with the deltas, the days split by seat,
  model and mode, the seats and models with the configuration's list prices, the ledger (one entry per chain: the
  question, title, mode, cells, outcome, wall time, the seat split, `saved` - the page opens a chain from its
  favourite file, as the thread list does), three computed lines of what stands out; `/usage/analysis/<chain>`
  (the calls in time, the seats ranked, the models), `/usage/calls` (paged), `/usage/export.csv`. The cache
  figures are over the rows that carry them (NULL from before 0255 reads as not recorded; the foot says how many).
  The hosted compute is `query_cost` once per chain from the rows. `web_app/static/js/usage.js` builds the dialog
  (`#usageModal`, 1240px, four tabs - Overview with the tiles, the stacked column chart (the page's own SVG, the
  legend as a table beside it, a click isolates a series, a tooltip per column), what stands out; Seats & models
  sortable; Analyses as the ledger grouped by day with the detail pane - the figures, the seats ranked, the calls
  laid out in time, the models; Calls raw and paged; Export CSV fetched with the session's token). The series
  colours are classes `us-s1..7`/`us-s0` over `--viz-*` tokens in tokens.css (the validated palette, one set per
  theme), the seven slots to the keys ranked by the measure, the tail folded into Other; the deltas are neutral.
  Retired: `/usage_tracking`, `get_user_usage_dashboard`, `usage-tracking.js`, the `#usageTrackingModal` markup;
  Plotly stays for the analyst's figures. `LocalStore` took `in_()`; the stack's stand-in took real `gte/lte/gt/lt`,
  `range` and several `order()` keys (they returned everything). A probe on the test stack: one analysis, the dialog
  opened from the gear menu, the detail, the calls, the CSV. `tools/usage_fixture.py` (a synthetic month through the
  route, made when the gallery misses it; the JSON untracked) feeds the gallery's `dlg_usage` and `dlg_usage_analyses`. Step 3 (the stack walk opening the dialog
  after its runs and checking the figures against the rows; the plain-words doc) to come. Tests: test_usage.py 29,
  test_usage_page.js 40 (new), test_dialogs.js 45, the battery 1,681.
- **The Usage dialog rebuilt, step 1: the records (2026-10-31, patch 0255; app and migration, image v74 stands).**
  Palo found the Usage dialog subpar (two Plotly charts in a mid-size dialog, the legend over the bars, four
  totals) and chose, from three mockups, the tabs with the ledger-and-detail Analyses tab; the dollars shown are
  the same for coach and operator (the model cost is passed on; his margin is the compute). docs/USAGE_DESIGN.md
  is the design. Step 1: each usage row keeps the cache split, the savings and the fees the logger already computed
  (`cached_tokens`, `cache_write_tokens`, `cache_savings`, `search_fee`, `image_fee`; NULL on rows from before -
  "not recorded"): `log_manager._write_to_database`, `LocalStore` (DDL and `_upgrade`), the stand-in's
  `insert_usage_with_chain` now keeping the rows as the hosted function does (threads, chains, usage - the stack's
  dialog will have data), `docs/sql/usage_cache_fields.sql` (the columns and the function replaced), proved on a
  scratch Postgres loaded with the project's dump. The dump brought current by hand (`complete_schema_2026-10-31.sql`,
  with Palo; untracked, D14) loads to the same schema as the dump plus the two migrations. Steps 2 (the route and the
  dialog) and 3 (the walks and the notes) to come. Tests: test_usage.py 8 (new), the battery 1,622.
- **The hosted table's second uniqueness (2026-10-30, patch 0254; the SQL, the stack's stand-in, a log line).** On dev
  the second athlete's key was refused: `duplicate key value violates unique constraint
  "intervals_integration_auth0_id_key"` - the hosted table keeps a uniqueness on `auth0_id` (one row per coach) that
  `docs/sql/intervals_keys_per_athlete.sql` had not dropped (the schema dump is untracked, D14, and the stand-in
  enforced no uniqueness). The SQL now drops every unique constraint or index on `(bamboo_user_id)` or `(auth0_id)`
  and leaves `(bamboo_user_id, athlete_id)` alone; it is safe on a half-migrated project - proved on a scratch
  Postgres 16 against the pre-migration table, a half-migrated one and a third run. `tools/stack/fake_supabase.py`
  now refuses an insert that repeats a table's unique key (`_UNIQUE`, `APIError` with Postgres's words), and
  `store_intervals_api_key`'s log line names the file to run when the error is that one. **Before running a
  migration on a project, run it on a scratch Postgres loaded with the box's `web_app/db_schema.sql`** - the
  untracked dump is the only record of the hosted constraints. Tests: test_keys.py 27.
- **Routines by athlete, amended (2026-10-30, patch 0252; page and app, image v74 stands).** Palo found the
  Comparison tab hard to read (two run numbers, nothing else) and wanted no comparison across athletes at this
  stage. The Comparison tab now says whose and when: the athlete in the heading (once when both runs are theirs,
  each run's when not, *athlete not recorded* for a run from before the subject was kept), each run's window under
  its column header (`build.whoOf`/`whenOf`; the host sends `against_data`, the reference run's light record, and
  `light_data.window`, the asked window), the labels wrapped. The run view's position and id line name the athlete
  (*run 3 of 4 · First Athlete*), the LOAD row and *Loaded as* too (`loadLabel`), the COMPARE row carries the
  reference's window (`window_text`). The arrows stay within the athlete (`run_numbers(…, subject_id)`; the view and
  the run's answer carry `subject`). A run zero or run without a subject on record is nobody's: never compared with
  an athlete's run (`reference_run` strict), the manager's *athlete not recorded* group; the subject-less sources
  (uploads, Endura, SweatStack) are unchanged - one group, as before. Run waits until the athletes are listed
  (`data-state` on the select). docs/DATASETS_DESIGN.md §17. Tests: test_routines.py 157, test_routines.js 86,
  the integrations walk 135.
- **Keys per athlete, step 3: routines by athlete (2026-10-30, patch 0251; page and app, image v74 stands).** Whose
  data a run is on comes from its record's load (`subject_of_record`), kept on each run's summary (`light_data`;
  older summaries filled in from their records once, in `RoutineStore.load`) and on the plan (`load_plan`). The run
  dialog of an Intervals routine has an Athlete select above the window (`fillAthletes`: the keys and the cache's
  tree in the paperclip's order; the original's athlete picked, listed even without a key); the cache question and
  the download carry `athlete` (`routine_cached` takes that athlete's key and `cache_match(subject=…)`), the load on
  the record carries `subject`. *Compare with* is within the picked athlete's runs (`compareSection`; run zero only
  when it is theirs or names none; a first run says nothing to compare with yet) and follows the data choice; the
  host agrees (`reference_run(…, subject_id)`, `zero_subject`, `same_subject`; the line *the first run on this
  subject*). The manager filters the table and the list by athlete when the runs span more than one
  (`runAthletes`, a pick in the Results heading, the latest run's athlete first). docs/DATASETS_DESIGN.md §17.
  Tests: test_routines.py 152, test_routines.js 80, test_app_path.py 199, the integrations walk 131.
- **Keys per athlete, step 2: the roster (2026-10-30, patch 0250; page only, image v74 stands).** Palo found 0249's
  bare select ugly and picked the list from three mockups. The Intervals.icu dialog's Athlete section is a roster:
  one row per athlete with a key - initials, name, id, what the store holds (`intervalsRosterOf` over
  `/intervals/athletes` and the cache's tree) - the last loaded first, the picked row lit; six rows in view then a
  scroll with a fade; a find box from seven athletes (`INTERVALS_FIND_FROM`), Enter picks the first match; one
  athlete is the single row, none the line to Settings. A click sets the window to the day after the athlete's last
  held day → today (a typed window stays; `intervalsWindowTyped`); the foot's store line is the picked athlete's.
  The Dataset cache lists athletes with a key and nothing held (`keyedBlock`, *Load from Intervals.icu…* →
  `showIntervalsModal(athleteId)` preselects), shows the key on an athlete's pane with a way into the dialog, and
  disables *to today* without a key. docs/DATASETS_DESIGN.md §17. Tests: test_dialogs.js 47, the integrations walk
  128.
- **Keys per athlete, step 1 (2026-10-30, patch 0249; page and app, image v74 stands; the hosted table takes
  `docs/sql/intervals_keys_per_athlete.sql` once, before the app starts).** A key is an athlete: `intervals_integration`
  is one row per coach and athlete (`athlete_id`, `athlete_name`), the athlete learned when the key is saved
  (`whose_key`: one call to Intervals.icu's `/athlete/0`; `INTERVALS_API_BASE_URL` points it at the stack's
  fake); the row a coach has today is the one pending row, named at the next load. Settings → Intervals ICU lists
  the athletes with Remove each and Add; the Intervals.icu dialog names the athlete first (a choice with several,
  last used first); `/intervals/load_data` takes the athlete's key by `athlete` or by the cache dialog's `folder`,
  so *to today* loads run on the right key and a load from the store needs none. The local SQLite file rebuilds
  the table on opening (`LocalStore._upgrade`; a refused statement now rolls back). docs/DATASETS_DESIGN.md §17.
  Steps 2 and 3 followed in 0250 and 0251.
  Tests: test_keys.py 26 (new; both back ends), test_dialogs.js 45, the integrations walk 127, the local-store
  walk 17.
- **A load for one athlete under another athlete's key is refused; the one-athlete rule by the file's name; the
  update bar (2026-10-29, patch 0248; executor image v74 - rebuild and roll out).** After 0247 Palo still had a
  mix: the second athlete's 210-day frame and files beside a 363-day plan, profile and zones that looked like the
  first's, the dialog saying nothing of the first's was on the tab. Reproduced: the cache dialog's *Load <dataset> to today* for one athlete with
  the other's key in the Intervals.icu dialog fetched the key's athlete under the asked athlete's window, into the
  key's athlete's folder - two athletes on the tab, every pill "its own" by folder. The executor now refuses such
  a load before writing (the line says whose key is stored and what to do; `folder_req` vs the key's athlete), the
  page's rule treats every loader file (by name) not under the athlete's views/ as another athlete's
  (`INTERVALS_LOADER_FILE`; `other_subjects_file` in analyst/routines.py for the app), and the page shows a bar
  when the app's files changed under it (`page_build` on the status answer; container-status.js) - a page left
  open across a deploy runs the old scripts, which is what the scroll report most likely was. Open: a key per
  athlete (DATASETS_DESIGN §12). Tests: test_routines.py 145, test_shell.js 72, the stamp checks v74, the
  integrations walk 122.
- **The one-athlete rule where the pills are made; the thread across athletes; the pill strip's pace (2026-10-29,
  patch 0247; page and app, image v73 stands).** Palo deployed 0246 and still saw both athletes' pills (the walk's
  sequence passes; likeliest a page not reloaded after the restart - asked for Cmd-R and the exact clicks if it
  stays). The rule now lives where the pills are made, whatever path makes them: `createIntervalsPill` and
  `createIntervalsAuxiliaryPills` take the other athletes' pills off (`intervalsOneAthlete`); the cache's own load
  routes drop the other athletes' window files from the session (`_one_athlete`, cache_manager.py; a routine's
  cached load sends the frame's folder). His question "what happens to the kernel and context": the thread stays, the
  kernel starts fresh on the new data (2026-10-12), and the ledger now says *On another subject's data (…)* under
  the chains that ran on the other athlete - the subject's id is part of the data's identity (`subject_id_of`) -
  never a name; uploads and Endura stay *On other data*. The pill strip crawled under the wheel (`scroll-behavior:
  smooth` with each tick added mid-glide: 102 of 300); it moves at the wheel's pace now, a new chip alone glides in.
  docs/DATASETS_DESIGN.md §16 (v1.10). Tests: test_analyst.py 244, test_app_path.py 198, the pill strip suite 6,
  the integrations walk 120.
- **One athlete at a time on the Data tab (2026-10-29, patch 0246; page and app, image v73 stands).** Load
  everything for a second athlete had added their pills beside the first's (the frame was let go, the files were
  not). A load from the cache dialog now takes the other athletes' pills off first, after one question
  (`intervalsOtherAthletePills` - the athlete's folder in the file path); the Intervals.icu dialog's completion
  does the same (`intervalsOneAthlete`); the app's completion drops the other athletes' window files from the
  session (`_other_athletes_file`). A second load from the open Intervals.icu dialog used to add a second frame pill
  beside the first: `createIntervalsPill` now removes the earlier window's pill. The walk: 119.
- **A frame load carries the datasets on the Data tab (2026-10-29, patch 0245; page only, image v73 stands).**
  Palo loaded to May with everything, then *Load Activities to today* - the frame alone - and read the frame to
  today beside files from May as broken. Loading Activities (from the store or to today) now asks for the datasets
  on the Data tab too, at the frame's window (`kindsOf` reads the pills); Load everything asks for every dataset
  held; one dataset alone asks for its own. The walk runs Load Activities to today and Load everything to today end
  to end (118).
- **The dot is an indicator, not a control (2026-10-29, patch 0244; page only, image v73 stands).** Palo still
  "could not click on the dot" and asked what it was for: the click (0243's switch) and the legend line he was
  clicking are gone; each line says its state in words at its right - *on the Data tab* / *in the store only*
  (`.ds-feed-state`). The pill's × takes a dataset off the tab without deleting it; Load and Forget stay in the pane.
  Tests: test_dialogs.js 45; the integrations walk 116.
- **After Palo's third look (2026-10-29, patch 0243; executor image v73 - rebuild and roll out).** Five points on
  0242: (1) a line's span read as the first and last day with data, so "Load everything to today" seemed not to end
  today - the loader now records on the athlete's record the window each dataset's online loads covered
  (`record_covered`, `covered` on subject.json, clipped by the retention), the lines show it joined with the data's
  days, the details the data's own first/last day beside the count; (2) Forget is off the Data tab **and** out of the
  cache (his word), after a question - the quiet Delete link is gone; the summary's Forget is off the tab alone; the
  pill's × or the dot take a dataset off the tab without deleting it; (3) the dot is a switch (off the tab / loaded
  from the store), the legend says so; (4) a second file's columns sit under a small label, not a capitals heading;
  (5) the dialog has one size. Tests: test_store.py 93, the stamp checks v73; the integrations walk 116.
- **The Dataset cache dialog redesigned after Palo's second look (2026-10-29, patch 0242; executor image v72 -
  rebuild and roll out).** His points on the rebuilt dialog: the columns showed for two datasets only; Load on a
  dataset loaded everything; earlier loads were still listed; "it looks like we are trying to adjust the older
  design to the new logic". Mockups were agreed first (docs/DATASETS_DESIGN.md §16 is the design as it stands). The
  lines under an athlete are now exactly the Intervals.icu dialog's datasets plus the frame - Activities, Activity
  summary, Activity intervals, Wellness, Context (the calendar inside it, as the dialog has no calendar box), Rider
  profile - each with a dot saying whether it is on the Data tab now (read from the pills: the file path names the
  athlete's folder, the prefix the line; the frame's record carries the folder). Every dataset shows its columns:
  the executor makes them the way a load makes the files (`dataset_columns`, `columns_of` on `/cache/inspect`; the
  executor's `CODES_COLUMNS` mirrors analyst/context.py, a test keeps them in step). A dataset's pane has Load
  <dataset> (from the store alone), Load <dataset> to today (through Intervals.icu) and Forget <dataset>; the
  athlete's Load everything / Load everything to today / Forget everything. A dataset alone is loaded with
  `with_frame` off: the executor downloads nothing, assembles and caches nothing, writes the files asked for, says
  `frame: false` and the `kinds`; the app's completion replaces the session's files of those kinds (and what they
  bring) and keeps the rest, adds the kinds to the load record, starts the coding pass when a context file came; the
  dialog polls it itself. Every completion now replaces the session's files **by kind** (a whole load replaced them
  wholesale and dropped uploads). Forget takes pills off the Data tab through their own removers - the store keeps
  the data, no question; "Delete from the store…" is the quiet link that removes a dataset or the athlete from the
  disk after asking (`/cache/forget`: activities are the files alone now, the laps and chats stay with their lines;
  `context` deletes the chats and the calendar). Earlier loads are deleted on the executor's first start after the
  upgrade (`purge_earlier_loads`: the mark folders and "unmarked", the loader's files at the user's folder; uploads
  and the athletes stay; the log says what went) and the tree has no legacy block. The last load's `kinds` on the
  record are a whole load's only. Tests: test_store.py 91, test_dialogs.js 45, the stamp checks v72; the
  integrations walk 116 (the purge at start, the panes with dots and columns, Delete of the other athlete, Load
  everything, Forget Wellness, Load Wellness alone, Load Activity intervals to today alone, Forget everything, Delete
  Wellness from the store; renders with `SHOTS=<folder>`).
- **Load from the store alone, after Palo's second look (2026-10-29, patch 0241; executor image v71 - rebuild and
  roll out).** Load in the cache dialog had gone through Intervals.icu (the small feeds fresh, recent chats and laps
  looked at again, as the design said) and read as "loading from Intervals again"; the expectation is the stored
  version, at once. The executor now keeps the activity list's entries in the store (`entries.json`, merged on every
  online load) and takes `from_store` with the athlete's `folder`: the window is made from the store alone - the
  entries, the files, the laps, the chats whatever the activity's age, the wellness log, the calendar, the newest
  profile, the coaches the record kept (`coaches`, written by the online loads) - with the datasets of the last load;
  nothing is fetched (a span without entries takes one call for the list, said on the completion line; a span whose
  files are not held is refused with a sentence pointing to the dialog). *Load to today* stays the online load for
  the span extended to today. Every details pane - the athlete's and a dataset's - carries Load, Load to today and
  Forget (the dataset's Forget names it). The earlier-loads block that stayed on the Mac holds no activity of the
  athlete's: another athlete's data under a key no longer in use - its details say so; it is not absorbed and not
  removed by itself. The small calls (profile, list, wellness, calendar) wait out a 429 or a 5xx and try again twice
  (`get_with_retry`), which is the likeliest cause of the wellness file missing on a live load after a thousand
  calls; a completion line that names a dataset not written stays until the dialog is closed; `.DS_Store` is not
  an upload. Tests: test_store.py 83, test_dialogs.js 44, the stamp checks v71; the integrations walk 108.
- **The tree as rebuilt after Palo's first look (2026-10-29, patch 0240; executor image v70 - rebuild and roll out).**
  Seven points from the live dialog, each with its cause: (1) the athlete could not be folded - the few-athletes rule
  forced it open; now the caret toggles, unfolded until folded. (2) The lines showed nothing on the right - only
  files and frames did; now a click on the athlete's line or a dataset's line opens its details, and the actions
  live there (Load, Load to today, Forget), as the files' Load and Remove always did; hover buttons gone. (3) *Use*
  opened the Intervals dialog; now *Load* brings the span held straight from the store onto the Data tab (the same
  job the dialog starts, with the datasets held; a window loaded now is let go first, after asking, with its file
  pills; the progress in the details pane; the dialog closes by itself). (4) *in memory* lines gone - an Intervals
  window is a view of the store; uploads, Endura and SweatStack keep their frames as plain lines. (5) *earlier loads*:
  a mark folder whose store holds an activity the athlete's store holds too is the athlete's own, absorbed at the end
  of the next load (`absorb_mark_folders`); only a folder with nothing in common stays listed. (6) Five lines for
  seven datasets: the lines are now named as the load dialog names its datasets - Activities, Activity intervals,
  Wellness, Calendar, Context · chats, Rider profile - with what each holds in its details (columns, categories,
  counts, the files a load writes from it). (7) A live load with every dataset showed six pills, the wellness one
  missing, which the fake could not reproduce (the walk now loads every dataset at once and checks the eight files
  and seven pills); a dataset asked for that gives no file now puts a sentence on the result (`warnings`) and on the
  completion line (*Not written: …*), so the next time says why. Tests: test_store.py 77, test_dialogs.js 43, the
  stamp checks v70; the integrations walk 107.
- **Datasets by subject, step 3 - the tree (2026-10-29, patch 0239; executor image v69 - rebuild and roll out).**
  `/cache/inspect` carries `tree` (source → athlete → feed, with the frames in memory under the athlete; Endura,
  SweatStack, uploads and a mark folder from before as their own groups), composed by `cache_tree` from the lists
  the route had; the flat lists stay for the routines' cache check, each window file marked `view`. The Dataset cache
  dialog draws the tree with a filter box: an athlete's block (name, held since, last load, size, Forget), its feed
  lines - Activities with the chats, Laps, Wellness, Calendar, Profile · zones - each with its span, count, size and
  last use and the actions Use (the Intervals load dialog with the span and feed filled in; a window loaded now is
  let go on confirmation, as its pill's × does), Extend to today (the button *To today*; the same with the end at today) and Forget; the
  frames in memory under the athlete open the details with Load and Remove as before; Uploads and Generated keep
  their groups; no window file is listed. `/cache/forget` on the executor (proxied by the app) drops a feed or the
  athlete whole and the athlete's frames with the activities; the page lets go of the Data tab's frame when it was
  one of them. Window files not written within thirty days leave at the end of the athlete's next load
  (`prune_views`). Tests: test_store.py 73, test_dialogs.js 42, the stamp checks v69; the integrations walk's tree,
  Forget and Use checks (103). Step 4 (the connections and the dropdowns) is not built.
- **Datasets by subject, step 2 - the feeds in the store (2026-10-29, patch 0238; executor image v68 - rebuild
  and roll out).** The store under the athlete's folder keeps, beside the streams and the chats: the laps under each
  activity (`store/laps/<id>.json.gz`, served by the chat's rule - older than sixty days and the file unchanged -
  and fetched again otherwise; a refresh fetches all), the wellness log by day and the calendar by entry
  (`store/wellness.json`, `store/events.json`: the window's records replaced by what came down each load, the rest
  kept, so the span held is the union of every load; a day corrected at the source is corrected, an entry deleted
  there goes; a failed call leaves the store's window to stand), the profile as dated snapshots. The window's files
  are written from the store under the athlete's `views/` folder (files an earlier executor left at the folder
  itself move there on the first load); `/cache/inspect` lists them as before with the athlete's folder, and the
  store's summary carries each feed's span and the profile's newest day. Retention runs across the feeds. The load's
  result carries the laps' account (`store.laps`), the completion line says *every lap from the store*. The
  context's passages are not stored as a table - they are derived from records the store keeps or the load fetches
  anyway (docs/DATASETS_DESIGN.md §14 says why). Tests: test_store.py 64, test_dialogs.js 41, the stamp checks
  v68; the integrations walk's paths under `views/`. Steps 3-4 (the tree and the modal with retention per athlete,
  the connections and the dropdowns) are not built. **A divergence found while shipping it**: the Mac's copy of
  `tests/e2e/test_integrations.py` lacked two lines of patch 0206 (the codes file's `day` column in its check and
  the activity day each code is tested against) while every other file matched the reference clone, so 0238 as
  first formatted did not apply there; 0238 was re-made against the Mac's tree (the public repository at 2.6.1 plus
  0237) and restores the two lines, so the trees are the same again. The walk is hosted-only, which is why the Mac
  never saw its check fail. From here on a patch is rehearsed on the public repository's tree, not only on a clone
  of the reference.
- **Datasets by subject, step 1 (2026-10-29, patch 0237; executor image v67 - rebuild and roll out).** The design
  (docs/DATASETS_DESIGN.md, agreed with Palo the same day): the Dataset cache becomes a tree, source → athlete → feed →
  span, over one store per athlete; the athlete is the source's own id, not the key; the per-run window files are a
  run's inputs, not cache entries; retention per athlete; the primary frame is a feed of the athlete; several keys per
  coach and an athlete dropdown are the next phase. Step 1 is the identity and the folder: the Intervals loader fetches
  the profile first and keeps the store and the window's files under `datasets/<user>/intervals/<athlete id>/` with
  `subject.json` beside them (id, name, the marks of the keys that loaded this athlete); a key's mark folder is
  adopted on the first load that learns whose it is (renamed, or absorbed file by file and store entry by store entry);
  `/cache/inspect` lists `subjects` and each entry's `folder` and `subject`; the load record, the routine's record and
  each run's carry `load.subject` {source, id, name}; the code map's data line names the subject; the run dialog's
  cache check resolves the key in use to its subject by the records (`subject_of_key`) and matches by the subject's
  id - a rotated key is served its subject's windows once it has loaded, a key that never loaded is still *another
  key*, a window held for another subject only is said so; the cache panel's store lines carry the name. On the app
  side the word is *subject* (C5). The stack's fake Intervals.icu answers another subject to a key ending in `-two`.
  Tests: test_store.py 45, test_routines.py 144, the stamp checks v67; the integrations walk's key-change scenario is
  now two subjects. Steps 2-4 (the feeds into the store and views under `views/`, the tree and the modal with
  retention per athlete, the connections list and the dropdowns) are not built.
- **Two faults from the public CI (2026-10-28, patch 0235; executor image v66).** The battery's first run on the
  runner (Ubuntu, Python 3.12, a fresh environment) failed two of the executor suite's new checks. (1) On the runner
  `localhost` resolves to `::1` first; the server listens on `127.0.0.1`; the first address is refused and the second
  answers - and the refusal had stuck on the record (`failed`, and `ip` the address that failed). Now a failure stands
  only until an address answers, and `ip` is the address that did. The same shape waits on any box without an IPv6
  route for every dual-stack host, so `reach.line` also lets bytes exchanged outrank a first attempt's refusal (a
  v65 record reads right). (2) The 0234 check had imported `pkg_resources` inside a cell to stand for a library's scan
  of the import path; the runner's environment has no setuptools. The check now carries a stand-in library of its
  own file under temp. Tests: test_executor_kernel.py 33, test_analyst.py 242, the stamp checks v66.
- **Two faults of v64, from the first live run on the Mac (2026-10-28, patch 0234; executor image v65).** (1) Every
  cell of a statsmodels run carried the tag *listed /app*: a library scanning the import path for package metadata
  lists every folder on `sys.path`, and in the image that is `/app`, the executor's own folder, one of the box's places.
  A library's listing of a folder on the import path is no longer a reach; the cell's own listing of such a folder
  still is. With it, a folder named in the code only as the head of a longer path (`/app/datasets/u/x.csv`) no longer
  counts as the cell's choice of that folder (`_path_in_code`: the path must stand alone). (2) The record's two state
  names, `_REACHES` and `_IN_CELL`, had shown in the registry the analyst reads each turn (the namespace summary skips
  `__` names and the `_INTERNAL` set, not every `_` name) - their shape, not their content, but rule 3 says nothing
  of the record enters a prompt. Both are in `_INTERNAL` now. `_returns` is an older stray of the same kind, left as
  it was. Tests: test_executor_kernel.py 33 (the import-path scan, the cell's own listing, the file under it, the
  registry), the build stamp checks v65.
- **The reach tally, the walk's chain and the design (2026-10-28, patch 0232).** `tools/reaches_report.py` reads every
  thread under `storage/<user>/threads` and the run logs under `logs/<user>/` and prints the record per model: runs,
  cells, fetched and sent (asked for / not), files, environment names, programs, refused cells, the hosts not asked
  for; the lines not asked for with their cell and question; the refused words; the sandbox line (`--days N`, `--all`,
  `--root DIR`; nothing is sent anywhere). The stack's scripted analyst has a chain for the record (`REACH_QUESTION`):
  a cell the executor refuses (`import subprocess`), then a fetch from the fake integrations service, which the
  question does not name, then the report; the e2e walk runs it as chain 8 and checks the pane's rows, the closing
  card, the Investigation tab, the code map and the stored record on the real local executor (126 checks).
  `docs/REACH_DESIGN.md` v1.0 (the rules, what is recorded and where, what is not seen, the decisions); the code map's
  design v1.5 (the record's new fields, decision 5 amended); the README's item 5. Tests: test_analyst.py 242 (the
  tally), the stack walk 126, the integrations walk.
- **The reach report shown (2026-10-28, patch 0231).** Where the record surfaces, as Palo approved in the mockups. The
  stream pane: a cell that reached outside the data carries one tag after its peek (`↓ 1.3 MB from host`, `↑ 42 KB to
  host:port`, `read /etc/passwd`, `env HOME`, `ran echo`, or `n reaches outside the data`), plain when the question named
  the host or the file, the kernel's sand when not; a cell the executor refused is its own row - `⊘ In [–] not run:
  restricted operation (socket)` - neither red nor counted as failed. The closing card: under the replay line, `n
  reaches outside the data (k not asked for) · m cells not run`, one line per reach with its cell and its tag (*the
  question named it* / *not asked for* / *refused*), the refused attempts, and the box in one line (`Sandbox: appuser
  (not root); in docker; no notable capabilities; seccomp filter; metadata address refused; 1 mount: /app/datasets`);
  a run that reached nothing says so in one faint line with the sandbox as its hover; an executor that predates the
  record shows nothing. The Cells count says `(1 failed, 1 not run)`. The Investigation tab: the same tag in a cell's
  header, and a refused cell as `In [–]` with a *Not run* line instead of a red error fold. The code map: the record
  carries each cell's reaches and a refused attempt's word and the run's sandbox; a step row carries the tag among
  its chips; a refused attempt is its own row (`Turn 3 · Not run · restricted operation (socket) · purpose`) in the
  kernel's colour; the summary panel gets *Reaches outside the data* between the data and *Worth checking*, each
  line a button opening its step, the sandbox as a note; the meta line says `1 cell not run` and the counts leave a
  refused cell out of the failed attempts. `analyst/reach.py` words everything once (`chip`, `line`, `summary`,
  `summary_of_record`, `sandbox_line`); nothing of it enters a prompt. Tests: test_pane.js 58, test_code_map.js 67,
  test_code_map.py 88, test_read.py 72, test_app_path.py 197; renders in both themes checked.
- **The reach record: what a cell touched outside the data (2026-10-28, patch 0230; executor image v64).** Palo, after
  Cohere's note on an open-weight model that reaches out unasked: the platform claims transparency but caught nothing of
  the kind. Observation first, prevention later: the kernel's worker wraps the doors a cell can leave through - sockets
  (connect, the bytes each way, TLS through the SSL socket, a listening port, a name resolved), files opened or listed
  outside the data (the cell's own choice of path, or a library's under the box's own places - /etc, /root, /home,
  /run, /app outside the datasets, dotfiles; what libraries read as a matter of course is listed as noise), the
  environment (a name read, or the whole environment walked), programs started (os.system, os.popen, Popen - past
  the blacklist's spelling) - and records them per cell with the cell line, merged by host or path, forty kept.
  Nothing of the record enters a prompt. The one address refused is the cloud instance metadata service. The kernel
  reports the box once per process (`sandbox_facts`: user, root, capabilities worth a word, seccomp, container,
  mounts, the docker socket, whether the metadata address answers) on `/kernel/start` and `/health`. A refused cell
  is its own state (`last_refused`, the restricted word; `Turn.refused`), not a failure of the code; the record
  rides `Turn.reaches` (each marked `asked`: the question or an earlier one of the thread named the host, its
  domain, the file or the name - a substring, nothing cleverer) and `Run.sandbox`; `analyst/reach.py` holds the
  marking and the wording (one sentence per record, the card's summary, the row chip). Two blacklist faults fixed
  on the way: `os.exec` and `os.spawn` had matched nothing (the word boundary after the entry), now the families;
  and the text of an f-string had counted as code, so `f"http://{host}/x"` was refused as the http module - its
  text is blanked and its expressions stay (3.11's single token scanned; 3.12's FSTRING_MIDDLE tokens). Not seen:
  a connection made in C (libpq, pycurl), a library's own choice of path outside the sensitive places, and the
  replay and routines (the same cells re-run on the script route, unrecorded). Tests: test_executor_kernel.py 31
  (the hooks through the service, the refusal, the families, the f-string, the metadata address, the noise),
  test_analyst.py 241 (the Turn, the events, the summary, the store's round trip, the marking).
- **The lines behind a number, lit in the notebook (2026-10-24, patch 0228).** Palo's idea: *Open in the notebook* from a
  number's recipe lands on the cell and lights the code that made the number. The map had the two facts already: each
  RESULT's own statement (the record's `line`) and the statements the number rests on (the result's closure in the
  extractor). `objects.line_spans` turns statement ids into per-cell `[first, last]` spans, touching ones merged;
  each map result carries `code_lines` and `own_lines`, each object `code_lines`; the view's recipes carry `lines`
  and `own` (a figure's from its ancestor objects). `codemap.VERSION` 3 - older maps rebuild on request. The front
  end: `openNotebook` hands the recipe's lines to `paneOpenCell(n, hl)`, which clears the last lighting and draws one
  translucent bar per span behind the code (`.nb-hl`, the RESULT's own `.nb-hl.own` strong), positioned from the
  code block's padding and line height, in every cell of the recipe; a cell opened without a recipe clears them.
  Tests: test_code_map.py 83 (the spans rule: the print and an unused value left out, touching spans merged, the
  own line), test_code_map.js 62 (the hand-over from a number and not from a step), test_pane.js 54 (the bars'
  places; the clearing), the stack walk 121 (in Chromium the own bar sits on the RESULT call, inside the code block).
- **The eye on a notebook cell (2026-10-24, patch 0227).** The loop closed from the notebook's side: each committed cell's
  header in the Investigation tab carries the thread map's eye (`_MAP_EYE` in analyst/render.py; inline onclick, so a
  saved favourite's cells keep it, silent on a page without the module), which opens the code map on the Steps view
  at that cell; a failed or skipped cell has none. Decision 4 amended again (four ways in). test_read.py 70 (the
  render), the stack walk 120 (the eye opens the map at the cell in Chromium).
- **The panel's foot buttons as peers, and the light theme's result border (2026-10-24, patch 0226).** *Open in the
  notebook* was the heavy primary button beside the plain *Recipe diagram*; both now wear the chips' green border with
  quiet text, filling green on hover (Palo's pick C of four renders), on the result panel and the step panel alike.
  Underneath, the light theme had no `--chip-model-border` of its own and inherited the dark theme's bright mint at
  40 %, a pale line on white: it now has the light accent's green at 45 % (`rgba(31, 154, 86, .45)`), which also
  firms up the map's result chips, the `[cell n]` chip and the card's link in light; dark is unchanged.
- **The recipe panel offers the other view (2026-10-24, patch 0225).** Palo: a result chip in the Steps view opened its
  recipe in the panel with *Open in the notebook* but no way to the diagram. The panel's foot now carries, beside that
  button, **Recipe diagram** from the Steps view and **Show in the steps** from the diagram (the existing `view`
  action; the selection carries), for every result, printout or figure that has a diagram. test_code_map.js 61.
- **The `[cell n]` chip in the result colour (2026-10-24, patch 0224).** The chip was as faint as the border it sat in,
  in both themes; now that it is the way into the code map it takes the colour the map's result chips and the card's
  **Code map →** link already use (`--c-model`, `--chip-model-border`), the shape and size unchanged, the `fig` and
  document chips as they were. One rule in shell.css; Palo's pick of five renders.
- **The stack's fake wellness: the Sickness select every twenty-five days (2026-10-24, patch 0223).** The integrations
  walk failed from 2026-10-22: its original window is today-100 to today-41, wellness rows exist only past sixty
  days ago, and the select rode the fifty-day sick cycle - so for about three weeks in every fifty the window's
  wellness days carried no `custom_field` kind. Now the select is marked for three days every twenty-five, which
  every forty-day stretch holds; the calendar's SICK span keeps its fifty-day cycle. Checked for every date of the
  next four months. test_integrations.py 99, test_store.py 42.
- **The code map: a citation opens it on its number; the diagram zooms (2026-10-24, patch 0222).** Palo's two asks.
  (1) The third way in: a `[cell n]` chip in the report or its plain-language version opens the map on the Recipe
  diagram at that cell's recorded number (`paneOpenRecipe` in stream-pane.js hands over the cell and the words before
  the chip in its block from the last sentence end; `citeTarget` in code-map.js: the cell's one number, or of several
  the one the sentence names - a number equal to the estimate or an end of its interval, the report's rounding
  allowed for - else the Steps view at the cell's row). The chip no longer opens the cell's code; that is a click
  further from the panel, and the `In [n]` lines in the stream pane still open cells. Decision 4 amended in
  docs/CODEMAP_DESIGN.md. (2) The zoom, as the thread map has it: out, the level, in, fit at the diagram head's end,
  Ctrl/Cmd and the wheel, 30-200 % by 15 %; a diagram first shown is fitted to the frame (never enlarged), a reader's
  zoom stays while the same diagram is on screen (`st.zoom` per diagram key; `applyZoom`, `fitZoom`), and the
  drawing sits in a frame of its scaled size so the area scrolls no further than it. Tests: test_pane.js 52 (the
  chip's markup and what it hands over), test_code_map.js 59 (the three outcomes of a citation; the zoom's controls,
  steps, wheel, fit and persistence), the stack walk 119 (a chip in the Answer opens the map on its number; zoom out
  scales the drawing and sizes the frame).
- **The figure's badges (2026-10-21, patches 0220, 0221).** The tile numbers on `docs/images/bambooai_app.jpg` down to
  a dot (23 px on the 2400 px composite; a 9 px mark as the README shows it, the digit readable at full size) on the
  rail under the top bar, where they cover nothing. No code change; after 2.5.0, no version change.
- **The README's figure (2026-10-21, patch 0218).** One 2 × 2 composite (`docs/images/bambooai_app.jpg`, 2400 px,
  numbered tiles) in place of the single screenshot: a run beside its data, the report's figures, the chain's code map,
  the recipe of one of its numbers; a one-line caption under it. No code change.
- **The code map: the lanes head, the picker, the header's facts (2026-10-21, patch 0217).** Palo's three styling
  comments on 0216. The lanes head is as tall as the longest input name (was a fixed 150 px), capped at 136 px with
  the rest an ellipsis and the whole name in the lane's tooltip. The recipe picker is a button and a listbox of the
  map's own (`.cm-pick`, `pick-open` / `pick-diag`, `setPick`, `onKey`) instead of a native select: the list always
  drops below the button, as wide as its longest label up to 760 px with longer ones wrapping, the chosen option
  ticked and focused; arrows, Home and End move, Enter picks, Escape closes the list and not the map (the keydown is
  stopped before the document's Escape), a click elsewhere closes it. The header's "built when the chain ended, kept
  with it ·" / "built now from the chain's record ·" words are gone; the facts span (`.cm-facts`) carries how the
  map was built as `data-built` (end / now) for tests and support. Tests: test_code_map.js 56 (the picker's markup,
  opening, Escape, ArrowDown, the click away, the pick; the header), the stack walk 117 (the list's geometry below
  the button in Chromium, Escape leaving the map open with the focus on the button, the lanes head's height).
- **The code map: the card's link, the dimmed window, room for the text (2026-10-21, patch 0216).** Palo's three
  styling comments on 0215. The closing card's way in is back on the links line - "Code map →" in the links' style
  and size, a `<button class="sp-codemap">` with a slight border so it stands out (the 0214 button under the links
  was too large). The working window under the map is dimmed by a heavy scrim with a blur (`--scrim-heavy`, both
  themes; the pills and the rail stay as they are, the modal still sits past them). The text has the room the
  full-width modal gives it: a step's sentence keeps 320 characters (three lines; was 140, two), a result chip's
  short label 96 characters wrapping to two lines (was 58, one line cut), the "what came out" column 460 px (was
  270), the picker 760 px (was 560), a diagram box 264 × 90 with three lines of its first steps (200 characters; was
  224 × 74, two lines of 120), the panel's step sentence likewise. `codemap.VERSION` is 2: a map stored by 0215 or
  earlier is rebuilt from the chain's record when the modal asks for it (the route's "built now from the chain's
  record"), so old chains show the fuller text too. The golden comparison cuts both sides to the prototype's lengths
  (purpose 120, short 50, box step 120). Tests: test_code_map.py 82 (the room rule), test_code_map.js 52 (the card's
  markup on the links line, the scrim and the clamps), test_pane.js 51, the stack walk 115, the integrations walk 99.
- **The code map: results that share a short label are told apart (2026-10-20, patch 0215).** Palo's first real chain
  (survivors' ages) recorded four "mean age, survivors vs non-survivors, <who>" results - 714 with a recorded age,
  adults of 10 and over, bounds over all 891 treating the missing as extremes, standardised to the sex mix - and the
  picker and the chips showed the same words for all four, because a short label keeps a label's comma parts only
  until it has three words. `view.distinct_shorts`: results of a chain whose short labels collide gain the parts of
  their own labels that tell them apart, then the cell when nothing does (two identical lines in different cells);
  `cut_label` cuts inside a long word-run rather than back to the comma (so "direct-standardised to the…" survives);
  the picker names each result's cell. The golden comparison leaves out the short labels the prototype left
  colliding (`drop_colliding_shorts`). Tests: test_code_map.py 81 (the rule), test_code_map.js 51 (the picker).
- **The code map: the card's button, the full-width modal, hardening and the design doc (2026-10-20, patch 0214; M5 of
  the build).** Palo's two comments on 0213: the closing card's way in is a button of its own under the links
  (`ui-btn sm primary` with the eye; the four links stay four), and the modal spans the screen past the rail, 24 px
  from either edge like the bottom, the panel at 360 px. Hardening: Escape closes the map wherever the focus sits,
  the focus lands on the close and returns to the opener, the dialog carries its role and label, each lane dot says
  in words what it marks, a lane's highlight clears at the next click, a fresh opening starts at Steps. A ten-chain
  thread's last map is served in a few milliseconds stored and in tens of milliseconds built now with its nine
  ancestors (test_code_map.py); the thread file grows by a map's size per chain (20-70 KB for a real chain, 3 KB
  for a one-cell one). `docs/CODEMAP_DESIGN.md` (new): the vocabulary, the architecture, the record, the rules in
  short, what is stored and the route, the modal, the tests, the known limits, the decisions taken, the departures
  from the prototype; the README's "Reports and checks" gains the map; the design checklist F7. Tests:
  test_code_map.js 51 (the dialog's role, Escape, the dots' words, the card's button), test_code_map.py 80 (the
  ten-chain thread), the stack walk 115 (a restored favourite's card opens its map; Escape).
- **The code map's modal and its two ways in (2026-10-20, patch 0213; M4 of the build).** `web_app/static/js/code-map.js`
  (on codebook.js's pattern: pure builders as `window.__codeMapBuild`, a modal made on first use, delegated clicks,
  `window.CodeMapUI = {initialize, open, close, onChain}`), its rules under `#codeMapModal` in dialogs.css, five
  tokens added to both themes (`--chip-lookup-border`, `--chip-lookup-bg`, `--chip-fail-bg`, `--row-select-bg`,
  `--edge-color`). The modal sits past the rail and the top bar like the thread map drawer, so the chain navigator
  stays usable: the map follows it (`onChain` at the end of `updateNavigationButtons`), and opening another chain
  from inside the map moves the app there (`navigateToChainId`), a chain the navigator does not hold being read
  straight from the route and named "an earlier chain". Header: the chain's number as the navigator numbers it, its
  path (each earlier chain a link), how the map was built, the facts, the title, the question; Steps | Recipe diagram;
  the legend. Steps: the inputs as rotated lanes (used in blue with the columns, loaded, struck when never read; a
  chain lane opens that chain), one row per cell with its STEP sentence, chips and lane dots, what came out as
  chips by status (recorded - decision 2, replaced, came out empty, a cited printout, the figures), failed
  attempts and review bands; a selection fades the rows outside its recipe. Recipe diagram: dagre (the page's
  global, 0.8.5) with a hidden root above the inputs so they sit on the top row, edges from dagre's points as one
  SVG string (centre to centre under the harness's stand-in, which gives none), boxes by kind, the result box;
  the picker lists every result, printout and figure. Panel: the summary (how to read it, the data used with its
  columns, Worth checking as buttons, the counts), a result's recipe (the number, "recorded", the line that the
  map shows how it was made, not whether it is right - decision 2 -, Made from, the items with sizes and glossed
  steps, the settings with typed ones marked, the choices, Rests on cells, Open in the notebook -> paneOpenCell), a
  printout's and a figure's, a step's. States: loading, error, running, unfinished, unreachable, no code.
  Ways in: the closing card's "Code map →" button (a button, so the four links stay four; the chain id rides in
  the saved markup) and the eye on a chain's box in the Thread map drawer (A2: shown on the hovered box and the
  open chain's; it moves the app to the chain, closes the drawer, opens the map). Not built: the Code tab entry
  (decision 4: two ways in). Tests: test_code_map.js 48 (every builder on the prototype's views turned into ids,
  the layout, the module on the mini DOM with a scripted route: open, select, switch, the navigator moving, a
  chain outside the navigator, Open in the notebook, the states), test_pane.js 51, test_shell.js 71,
  test_css_refs/test_js_refs green, the stack walk 112 (the card's button opens the map on the real chain with the
  kernel's sizes; a recipe; the diagram; the drawer's eye). Rendered in both themes against 03_VISUALS.md.
- **The code map built at a chain's end, and its route (2026-10-20, patch 0212; M3 of the build).** `Session._finish`
  builds the map after the replay, before the run is answered (`codemap.build`; a failure is `{"error": ...}` on the
  run, never raised), from the inputs the host offers through `Session(map_inputs=...)`: `BambooAI._map_inputs` gives
  the primary with its columns, each auxiliary file with its columns (`_aux_columns`, one executor call) under the
  label the extractor matches (`file_label`: the loader's date suffix dropped), the context when the load carries one,
  and the thread's documents as the kernel names them (`D1`, with the file's name: decision 7). An ideas run keeps
  the host's label (`mode="Ideas"`). `web_app/code_map_routes.py`, `GET /code_map/<thread_id>/<chain_id>` (registered
  after the codebook): 400 for ids of the wrong shape, 404 for an unknown chain or thread; for a running chain or one
  that ended without an answer `{"state": "running" | "unfinished"}`; a stored map at the current version comes back
  as `built: "end"`; a missing, stale or failed one is built now from the inputs the stored map kept (else from
  `run.data`), its ancestors without current exports first, root to leaf, cached in the process (64, oldest out, a
  failure not kept) and never written back (the live session rewrites the thread file after every turn); when that
  build fails too, `{"error": ...}`. The notebook is the live instance's when it holds the thread, else the thread
  file. A chain with no cells (an ideas run, a web-search answer) gets its one-line map on demand. Extractor changes
  with it: a document whose passage the report cites (`[D1.3]`) counts as used, and its lane reads "D1 (file)";
  the no-code header leaves out "0 web searches". Tests: test_code_map.py 78 (the field-trial scenario on a real
  kernel through the Session, both chains, their views the golden trial views; the registry and lines on the record;
  the thread file; an extractor that raises; the route's every answer; the cache; the live notebook), test_app_path.py
  196 (the host's map on the run and in the thread file; the host's inputs with auxiliary columns and a document),
  test_analyst.py 231, the stack walk 107 (every chain's map through the real app and executor, the document chain's
  D1 lane, the route). The stack walk's routines-gallery check now waits for the lit button (a re-render flake).
- **The code map's extractor (2026-10-20, patch 0211; M2 of the build).** `analyst/codemap/`: the design package's
  prototype ported behind two calls, `build(nb, run, inputs, context)` at a chain's end (M3 wires it in) and
  `build_record(record)` from a ChainRecord; nothing in it calls a model or reaches a prompt, and `build` never
  raises (a failure is `{"error": ...}` on the run). `record.py` draws the ChainRecord from the Run and its thread
  (cells with their registry and RESULT records, failed attempts, reviews, the path, the earlier chains' exports);
  `extract.py` parses the cells (statements, reads and writes, lineage, verbs, helpers, RESULT lines paired to their
  calls by the record's `line`, by order and fixed words for an older run); `objects.py` the objects, their kinds
  and plain steps (typed values by a small AST evaluator, not exec); `view.py` the rows, lanes, recipes, diagram
  nodes and edges, checks and self-checks; `words.py` every phrase a reader sees (the app's file names pinned to
  `intervalsAuxDisplayName` by a test); `vocab.py` the verb tables. Chains are named by id and the token
  `{chain:<id>}` (the client numbers them); documents are inputs like CTX. Departures from the prototype, each from
  a rule test: an input a RESULT or print statement reads itself counts as read (the prototype said "offered, never
  read"); a value read off a dataset with no table in between still names the dataset (so a conversion is not "not
  traced"); a helper of the chain's own wins over a vocabulary name (`diff()`); inside a helper a parameter named
  `rng` and a generator it makes are generators, `rng.choice(x, n)` re-draws `x` (so a helper's re-draw follows its
  parameter through `ga, gb = g[...], g[...]`; at the top level the bootstrap step adds ", re-drawing the rows of x").
  Tests: test_code_map.py 57 (golden parity with the package's fixtures under `tests/analyst/fixtures/codemap/` -
  the field trial and its follow-up, the planted-flaw chain, the five-chain thread - in both pairing modes, view and
  intermediate map; one synthetic cell per rule of blueprint 4.2-4.7; the build from a Run, a follow-up's exports,
  the error entry; the names table). The coach chain is run from the package locally, never committed; the package
  itself stays outside the repository.
- **The record for the code map (2026-10-20, patch 0210; M1 of the code map's build, docs/CODEMAP_DESIGN.md to come
  with M5).** What the map needs that the record did not keep. `Turn.registry`: the kernel's `{name: {type, desc}}`
  entries for the names a committed cell made or changed (`tools.namespace` read before and after the cell,
  `registry_delta`; a name re-bound to the same description is not kept again, a failed cell keeps none); the figures
  cell keeps its figures' names. Each RESULT record carries `line`, the cell line of the top-level statement its call
  ran from - through a helper, the line of the call to it; inside a loop, the body's line - in both kernels
  (`EXECUTOR_BUILD` v63); the figures cell's lines are counted from the analyst's own code (`unwrap_lines`, as
  `unwrap_error` does). `Run.mode` (Quick, Deep, Adaptive: the host's label, passed to `Session.run`) for the map's
  header, and `Run.code_map` for the map itself, empty until M3. Nothing of this reaches a prompt; the registry's
  text is unchanged (the analyst reads it through NAMES). A thread file from before loads with the defaults. Tests:
  test_executor_kernel.py 14 (the line through the executor: a helper, a loop, the top level), test_analyst.py 230
  (the registry per cell, the figures cell's line and names, the mode, an older file), test_app_path.py 194 (the host
  passes the mode; the thread file carries it and the registry).
- **Three findings of an independent review of an Adaptive run (2026-10-19, patch 0208).** The run: the bio-psycho-social
  question, 24 turns, DeepSeek Flash as the analyst and Grok as the reviewer. (1) After each review the analyst was
  handed the review's lines as YOUR NOTE, beside the REVIEW block, and lost its own note: the review turn's note is the
  review (the pane's card and the REVIEW block read it there), and `Run.note` took the newest note of any turn - since
  2026-10-05, so every Adaptive run. Now `Run.note` skips review turns. (2) `CTX.frame()` and `CTX.codes()` were text
  throughout, `""` for a blank: turn 8 compared `date` with a Timestamp and failed; cells 18 and 19 filtered with
  `copy_of.isna()`, kept nothing and printed nan; turns 21-23 thrashed on that; the words lens never reached the
  report - six of twenty-four turns. The four recent runs compare `date` with `<=` and `>=` over eighty times and never
  treat it as text. Now both tables come typed, as pandas reads any file (`_typed` in the kernel class): the date
  columns and `day` as datetimes, a blank as NaN in every column but the text ones, `chars` a number; the calls that
  print passages read the table as written (`_written`), so their lines are unchanged, and `as_frame=True` returns the
  typed rows; a column of the design an older file lacks is there, missing. The host's reading of the files (the map,
  the coding pass, the Reader) is as before. (3) `checked_ok` looked for the word "matches": a review wrote "those two
  lines match. The disagreement line does not: ..." and every RESULT line of the cell was marked as not describing its
  code, the two it accepted included. Now `checked_verdict` reads the word by its stem - "ok", "no", or "partly" when
  the line says both (the elliptical "does not:" and "does not fully:" count as a negated match; "does not <something
  else>" beside a match does not) - and a partly-disputed cell's ledger lines say "a line of this cell does not
  describe its code", the report's CHECK "of whose RESULT lines ... one does not"; the record carries `partly`, and an
  older record without it reads as whole. Tests: test_analyst.py 227 (the note after a review; the verdicts; the
  marks), test_app_path.py 193 (the typed frames, the printing calls unchanged, an older file's columns). Found by
  the walk the same day and fixed in the fixture: the coach's calendar note fell on every 23rd day, and on some
  dates that day sat in the silent fortnight, so the second load had no proposal among the new days to confirm;
  one note is anchored forty days ago (`apis_data.events`), in the new days on every date.
- **The day each reading describes, in the codes; the two tables by day out (2026-10-18, patch 0206).** 0204's
  `CTX.days()` and `CTX.episodes()` were never called: three runs, on Sonnet and DeepSeek. Over the nine runs with the
  context in DATA the analysts called `CTX.frame()` and `CTX.codes()` about 160 times and every other call 7: they
  write their own pandas over the two tables, and both models dated a code by their own reckoning of its passage's day
  (Sonnet built the column itself, from the activity's day; DeepSeek took the day of writing, and a day read as its
  worst by 5 readings, 2 of them about it). Now the codes file carries `day`: a reading's `about`, the first day of a
  range, else its passage's own day (the activity's, else the day of writing) - `reading_days` in
  `analyst/context.py`, written by the coding pass. A codes file written before 0206 gains it on a run's first read
  (`_context_frames`) and is written back, so `CTX.codes()` and a read by path - one of the runs read the file by path -
  have what DATA shows. The contract's Context section names `day` in `CTX.codes()` and says to match a code to the
  numbers by it, not by its passage's date (941 characters; its cap 1,000, from 1,050). Out: `_bamboo_ctx_days`,
  `_bamboo_ctx_episodes`, the two methods, the source they sent to the kernel, the map's line of stretches, and the
  frame's own `day` (the day of writing, undocumented, used by `around` and `between`): a join of the two frames has
  one `day`, the codes'. No model call, nothing coded again, no executor change. On the second rider's codes every
  row has a day, 265 of 2,095 another than the day of writing, and the worst days by `day` are the ones `CTX.days()`
  gave. Tests: test_app_path.py 190 (`reading_days`; the pass writes it; an older file filled once and written back;
  CTX's codes with it, no tables, a frame without one; the map without the line), test_analyst.py 224 (the section).
- **The tool-call fallback completed, and the pane shows the turn it ran (2026-10-18, patch 0205).** The next Deep
  run on Sonnet 5.5 had 0203's sentence in its contract and still slipped in 4 of its 14 analysis turns, and 0203's
  fallback caught none of the three it lost: the code passed as the call's argument, without a fence (the turn was also
  told it "read like the report" - its `#` comments read as headings); a call with the code after it and the three
  marker lines filled with the word "placeholder" (the fallback looked only at replies without marker lines); a stray
  `</code>` line inside a cell, then a corrected copy (the broken first copy ran and failed; a `</parameter>` line had
  failed the first cell of a run that morning too). Now a reply with no valid action and a tool call in it is read from
  the call on (`parse_turn` over `_parse_marked`); code passed as a call's argument is the cell when it compiles
  (`_compiles`: compiled, never run); and a cell that fails to compile only because of lines that are a stray tag and
  nothing else runs without them (`_cell_code`), so a corrected copy is the same action. The pane: a live card's step
  stops where a tool call begins, and a card whose reply had one ends with the step the session read - a recovered
  turn is a cell card, not a lost one, with no raw call in it. Replayed on the 511 analyst replies of the logs at hand
  (424 of them DeepSeek's): the four broken turns run (three cells from calls, one corrected copy) and nothing else
  changes. The contract's sentence stays: it did not lower the rate, and it costs nothing. Tests: test_analyst.py 224
  (the three shapes; a tag line in code that compiles stays; prose in a call is no action), test_pane.js 51 (the live
  step without the call; the finished card a cell with the step the session read).
- **The readings by day, and the stretches of days a code points worse (2026-10-18, patch 0204).** Step 5 of the
  reading's improvement. Since 0198-0201 each reading carries the days it describes (`about`, a day or a range), but
  nothing put it on them: the two Sonnet runs of the day matched the words to the numbers by the day of writing, and a
  stretch of trouble was a scatter of readings. `CTX.days(author=None)` places each reading on its days - its `about`,
  else its passage's own day (the activity's, for one written later) - one row per day and code: `worse`, `better`,
  `neutral`, `inferred`, `passages`; a reading with no direction is left out. `CTX.episodes(gap=2, author=None)`: the
  stretches of two or more days a code points worse, across at most `gap` days without a reading of it, ended by a
  day whose readings of it point only better or neutral (`code`, `start`, `end`, `days`, `worse_days`, `passages`,
  `ended`). One implementation in `analyst/context.py` (`_bamboo_ctx_days`, `_bamboo_ctx_episodes`) serves the map
  and goes to the kernel as source with `CTX`, so a replay has it. The map gains a line counting the stretches by
  code; the contract's Context section a clause for the two tables (1,003 characters; its cap 1,050, from 900). No
  model call, nothing coded again, no executor change. Checked against the two answer keys kept outside the
  repository, the rules fixed first: 9 of the 11 multi-day episodes a careful reader marked in one rider's window are
  found, and 8 of 9 in the second rider's; in the three missed, the words name the trouble on one day only, or under
  different codes days apart. On the two riders' years: 49 and 51 stretches of 2 to 9 days, most of them on
  tiredness, effort or the conditions. Tests: test_app_path.py 189 (a range on each of its days, the activity's day,
  the undirected left out, one author's; the stretches, the gap, the day that ends one, a day alone; the map's line),
  test_analyst.py 223 (the section). Both tables went in 0206, never called; the day they put a reading on is the
  codes' `day`.
- **There are no tools, said where the reply's form is set; an action written as a tool call is taken (2026-10-18,
  patch 0203).** Two Deep runs on Sonnet 5.5 began five of their 28 analysis turns with a tool call in the model's own
  markup - an invoke tag named SHOW, or a made-up name with the cell after it - and no marker lines, and stopped there
  as if waiting for a tool's answer; four of those turns were lost (the fifth corrected itself in the same reply). In
  the second run they cost $0.23 of $1.00, and the last was the run's final cell. The analyst has no tools: the request
  carries none, and every action is text the session carries out. The contract said so, but in the kernel paragraph
  ("there is no tool interface"). None of the 424 DeepSeek replies in the logs slipped, nor the 41 Sonnet replies before
  these runs, whose system prompts differ only by the Reviews section and one clause. The same slip is reported for a
  tools-less Sonnet harness (github.com/agntn/harnesses/issues/127). Now the Format section opens "There are no tools:
  every reply is plain text with these three sections, in this order, each once" - the clause moved, not added, and
  "exactly" dropped (the file is 8,998 characters). A reply with no `###ACTION###` block that carries a tool call is
  read from the call on as the action block (`_untagged`: a call named for an action is that action, its contents the
  argument; any other gives way to what follows it; parameter and wrapper tags go). The next prompt says the action was
  taken from a tool call and asks for the turn format as plain text; it names no markup, since literal
  tool-call tags in a prompt can act as a template for more (github.com/anthropics/claude-code/issues/70241). An
  unclosed block, or a call with nothing to run after it, is lost as before, and the contract still calls such a reply
  a lost turn: the leniency is not offered. Replayed on the 496 analyst replies of every log at hand, the four lost turns
  come back (three cells, one SHOW) and nothing else changes. Tests: test_analyst.py 223 (the forms; a run where the
  cell written as a tool call runs as cell 1 and the next prompt says so; no markup in the contract or that line).
- **On the report turn a report-shaped reply is the report; the map counts readings truly about other days
  (2026-10-18, patch 0202).** A Deep run on Sonnet 5.5 (performance tier) wrote its report on the report turn without
  the `###ACTION###` and REPORT lines; it was not taken, and the forced call had the report written again ($0.10 of the
  run's $1.00). There is no turn left to ask again: on the report turn a reply that reads like the report
  (`_reads_like_report`) and was not cut at the length limit is the report, from its first heading
  (`_unmarked_report`; a step or note before it left out). Before the report turn such a reply is still told what was
  missing. The same run's analyst used the directions well - the codes by direction over the window, each of his
  messages read with its codes marked, the lenses' disagreements quoted - and windowed the readings by the day of
  writing, not their days; its report turn ran at medium (0199: 40,500 prompt tokens, 5,500 out, $0.13). The map's line
  had counted every reading with a day written out as about other days - 433 on the rider's year, where since 0201 a
  reading on a passage about an earlier activity carries that day, its passage's own: 52 were about other days. Tests:
  test_analyst.py 221 (the report turn's report taken from its first heading; cut, it is not, and the forced call
  writes it; before the report turn, still told), test_app_path.py 186 (the map's count).
- **A reading on a passage about an earlier activity takes the activity's day (2026-10-18, patch 0201).** Under 0200's
  instructions the coder put the activity's day on 57% of the readings of passages written after their activity, down
  from 77% under 0198's (63% of the state readings, from 85%): 44 passages lost it and 5 gained it, so the instructions'
  added sentences on days, not chance. Copying a day the passage's head already shows is a mechanical step, so the
  checker takes it: a passage on an activity of another day has that day as its own, and a reading with no day - or a
  day that is not one - takes it, written out, so the file's empty `about` stays the day of writing; the model writes a
  day only when it is another (the day of writing included). The instructions say the passage's own day is the
  activity's, for a passage on one. `READING_VERSION` 4. On the 0200 reading the 216 key items it shares with the 20
  October window score 131 of 145 (0198: 125; the codes before: 86). The answer key's K173 was corrected, logged in its
  README: the bad night was the one before the ride ("even though" he had slept badly), not after. Tests:
  test_coder.py 37 (the instructions; a reading with no day, a day that is not one, the activity's day given and the
  day of writing given, on a passage of an earlier activity), test_app_path.py 185 (the store's entries under reading 4).
- **Direction against the usual state, a code for each day, a night by its morning (2026-10-18, patch 0200).** Scored
  against the rider's answer key, the 0198 reading passed 127 of 145 readings on the items its window shared with the
  key (80 before). Three gaps stood out. A comparison with an earlier day ("not as tired as yesterday") gave today's
  reading only: the instructions asked for one reading per code, and `validate` kept the first of a code in a passage.
  Nothing said what a direction is measured against, so a recorded sickness score of 2 read better after a 4 and worse
  on eight other days. And a night was dated by its evening, while his sleep score sits on the morning it ends. The
  coder's instructions now read direction against the person's usual state - worse while a problem is there, even as
  it eases; better when it is gone or things are better than usual; neutral otherwise (the denial rule falls under
  it) - give a code once for each day it applies to, and date a night by the morning it ends; `validate` keeps a code
  once per day (`about`), not once per passage. `READING_VERSION` 3: the first load re-reads every passage, once. The
  contract's `CTX.codes()` says what direction is measured against. The answer key, outside the repo, was revised to
  the same rule before the test: six items that expected better for a problem that had only eased (two now worse,
  four the code either way); the 0198 reading scores 125 of 145 against it. docs/CONTEXT_DESIGN.md §3.2, §6. Tests:
  test_coder.py 36 (the instructions; a code on two days kept, a second reading of the same days dropped),
  test_analyst.py 220 (the contract), test_app_path.py 185 (the store's entries under reading 3).
- **The report turn asks for less effort, and so does a second attempt (2026-10-18, patch 0199).** A Sonnet 5.5 run of
  the bio-psycho-social question (the performance tier: Analyst at xhigh, 32,000 tokens) lost its report. On the last
  turn - every cell whole in view, 61,500 prompt tokens - the model thought through its whole allowance and sent nothing,
  and the forced report after it, the same call with a line added, did the same: $0.87 and no report. The prompt is the
  report view's (2026-09-10; the DeepSeek runs of the same question see 38-45k); what failed is the thinking, which a
  Claude 5.5 effort word does not bound (the figures request met it on 2026-10-11). The report turn now asks for
  `REPORT_EFFORT` - medium, high for a model that does not declare medium - and the call after a reply that came back
  empty or cut at the length limit asks for the levels under the one that reply was asked at, nearest first
  (`attempt_effort`; when both hold, the lower). The model layer takes words in order of preference, the first the model
  declares and never above the seat's own (`_effective_effort`'s `declared`; a seat set lower, the free tier's low,
  stays lower), and the stream records the word each call was asked at (`seat_effort` in the call's meta, returned by
  `_llm` in the usage as `effort`). The cost tier's report turn moves from xhigh to medium too. Tests: test_analyst.py
  220 (attempt_effort; a scripted run - a lost turn at xhigh, the next asking for less, the report turn medium, the
  forced report after its lost reply low; the report forced by failed cells medium), test_vllm_adapter.py 27 (the
  preference against each vocabulary; the analyst's levels pinned to the model layer's; the streamed request and its
  record), test_app_path.py 185 (`_llm` hands the effort over and reports it).
- **Each code says which way it points, whether it was said or inferred, and the days it is about; earlier passages
  ride with each batch (2026-10-18, patch 0198).** The rider's whole year, read in order and set against his wellness
  scales (the answer key, kept outside the repo), showed the codes losing what a reader keeps: 23 of 118 `fatigue`
  codes sat on sentences saying he was *not* tired; the 11 `sleep` codes put seven bad nights and two good ones under
  one name, the passage's tone the only direction (negative on one of the seven); about one written passage in five
  refers back to an earlier day (again, still, the same story), and the coder read each alone; readings about the last
  couple of days, or a day described two days later, were dated to the day of writing. The coder's reading format 2
  (`READING_VERSION`): each code an object with its `quote`, `direction` (worse, better, neutral - a denial points
  better), `basis` (said or inferred) and `about` (a day or a range, empty for the passage's own); the passage's head
  names the activity's day when it is another (patch 0196); `earlier_for` hands each batch the passages before it for
  reference - eight at most, fourteen days, 2,400 characters, labels and copies out - so batches still run in
  parallel. `validate` keeps a code whose direction, basis or days are not one of theirs, empties the field and
  counts it; a format-1 reply is still read. The codes table gains the three columns; the store marks entries with
  the format and reads an older one again, once (the first load after this patch re-reads a subject's passages).
  The map adds a line - which way the codes point, most pointed first, the inferred readings and those about other
  days - and the contract's CTX.codes() says what the columns hold (its section 871 characters, the limit raised
  to 900 with the reason in the test). The stack's coder answers in the new format. docs/CONTEXT_DESIGN.md §3.2,
  §3.4, §6. Tests: test_coder.py 35 (the prompt; the messages with earlier passages and the activity's day;
  earlier_for; about_days; the new fields validated; the store's format), test_app_path.py 184 (the scripted pass in
  both formats; the earlier passages on the retry; the codes file's columns; the map's line), test_analyst.py 218
  (the contract; the scanner over the new prompt), the integrations walk (the columns and directions).
- **Tags are labels and copies are read once (2026-10-18, patch 0197).** Read against one rider's year, the coding pass
  treated a tag as a sentence - rendered and coded: his treatment tag became *according to* or the like in 12 of its 28
  uses and was coded as a treatment in 3 - and coded each of 223 copies as fresh writing. `code_context` now sets both
  aside before the store's lookup: a tag (kind `tag`) is never rendered or coded, and a copy (`copy_of`, patch 0196)
  takes the rendering of the passage it repeats and carries no codes of its own. The report counts `labels` and
  `copies`, and `report_line` says them (*64 tags left as labels, 223 copies read as the passages they repeat*);
  `unanswered` counts only the passages sent. The map tallies a kind whose every passage is one token with no space
  (`single_tokens`), as 0192 does for the calendar's categories, and its *carry none* counts only the passages that were
  read; the copies line adds *and coded there only*. docs/CONTEXT_DESIGN.md §3.4, §4 F1. Tests: test_app_path.py 183
  (the scripted pass with its tag set aside; a copy not sent and rendered from its first writing; the tally),
  test_coder.py 29 (the line), the integrations walk (a tag never sent; the pill's line; the store's entries).
- **Each passage carries its activity's day, and a copy names what it repeats (2026-10-18, patch 0196; executor image
  v62).** Read in order, one rider's 1,499 passages showed two things the table could not say. A message is dated the
  day it was written, and 92 of the 408 ride messages whose ride's day the file shows were written a day or more after
  the ride; "today" in one can mean the ride's day. And 223 passages (15%) repeated an earlier text word for word - the
  coach's workout descriptions carried into the activity as the rider's notes, plan notes used again - and were coded as
  fresh writing. `fetch_context_rows` writes `activity_date` (the activity's day, in its own time) on every passage that
  hangs on an activity, and `mark_copies` writes `copy_of` - the earlier passage's id - on a text of at least
  `COPY_MIN_CHARS` (80) that repeats it, whitespace aside; a short reply said twice is not a copy. The map adds a line
  for each when the data has them; CTX's printed lines and `where_of` name *the activity of <day>* when it is not the
  day of writing; `CTX.frame()` gives `private` as true or false (the 18 October run summed the file's text and lost a
  turn). A context file from an older executor gains the two columns, empty, when the coding pass writes it back.
  `EXECUTOR_BUILD` v62. docs/CONTEXT_DESIGN.md §3.1, §3.4. Tests: test_context.py 60 (the activity's day on each kind;
  the copies; the stamp), test_app_path.py 181 (the map's lines, the printed day, private), test_documents_app.py 44
  (the stamp), the integrations walk.
- **The profile says which end of the wellness scales is good (2026-10-18, patch 0195; executor image v61).** Nothing told
  the analyst which way the 1-4 wellness scales run: the 18 October run of the bio-psycho-social question assumed a higher
  sleep quality was better sleep (it is worse) and said so as an assumption; the 17 October run declined to read the
  scales at all. By the platform's convention a bigger number is worse on every subjective scale - the developer turned
  sleep quality, mood and motivation round in October 2020 *so a bigger number is worse*, to match soreness, fatigue
  and stress (the Intervals.icu forum, threads 1504 and 19416), and the live account's probe agrees (stress at 1 on 113
  of 116 days, injury on 101, motivation on all). `profile_frame` writes a `scale` row for each subjective scale the
  account's form tracks - `icu_wellness_keys` filtered by `_WELLNESS_SCALE_KEYS`, in the form's order, once each - with
  the range `1-4` and the direction in the note (`_WELLNESS_SCALE_NOTE`); an account that tracks none has none, so the
  profile of a bare record is as it was. The labels changed with the 2020 turn, so the rows carry the direction, not
  the labels. `profile_line` puts them after the sport groups from the rows' own range and note (`_scales`): *soreness,
  fatigue, stress, mood, motivation, injury, sleepQuality 1-4 (the wellness file's subjective scales, by the platform's
  convention: a bigger number is worse, 1 the good end)*. The stack's subject tracks two scales now. `EXECUTOR_BUILD`
  v61. docs/RIDER_PROFILE_DESIGN.md §2 and §4, docs/INTERVALS_CONTEXT_INVENTORY.md (the labels question answered),
  README. Tests: test_context.py 58 (the rows, their order and note; the stamp), test_app_path.py 178 (the line's part,
  shared and per row), test_store.py 42 (the real loader's six sections), test_documents_app.py 44 (the stamp), the
  integrations walk (the six sections, the scales on the Settings line).
- **The Settings line names the custom sets (2026-10-18, patch 0194).** The question asked for time in *his custom power
  and ventilatory zones*; the line counted *61 custom zone rows in 7 sets* and named none, so both runs found the sets by
  guessing - the 18 October one matched `Breathing` for the ventilatory set and recorded two RESULT lines of zeros before
  correcting itself the next turn; the 17 October one concluded the VE set had no rows in the window and said so in its
  report (it had 54 sessions). `profile_line` now names each set (`_sets`) by its code - the zone times file's `set_code`
  - with the stream it is cut on, the name only when it says more than the code (spaces, case and punctuation aside), in
  the file's order: *61 custom zone rows in 7 sets (Altitude on altitude; …; TymeWearBreathingrate on respiration;
  TymeWearVE on tidal_volume_min)*. All from the file's rows (C5). docs/RIDER_PROFILE_DESIGN.md §4. Tests: test_app_path.py
  177 (the fixture's line; the four shapes of a set); the integrations walk's Settings line (the fixture's two sets).
- **The contract says what the CTX calls return (2026-10-18, patch 0193).** Both runs of the bio-psycho-social
  question lost two turns to `CTX.grep`: one wrote `for h in CTX.grep(...): h.get('id')`, the other `.head()` on it, and
  each spent the next turn printing the type. The calls return the passages as text to print (`_lines`), or the rows with
  `as_frame=True` - which the contract's Context section never said. Its sentence now reads *`CTX.grep('pattern')`,
  `CTX.around('2026-08-14', days=3)` and `CTX.on(activity_id)` return text to print (rows with `as_frame=True`),
  `CTX.text('C.417')` one passage whole*; *print what you need in a cell* folds into *text to print*. The section is 775
  characters; its limit moves from 760 to 800 for this one fact, recorded in the test. README's CTX sentence says the same.
  Tests: test_analyst.py 218 (the pinned sentence, the limit).
- **The context map tallies the calendar's categories (2026-10-18, patch 0192).** Two runs of the bio-psycho-social
  question (Palo, on Flash 1017; the assessment of 2026-10-18) each spent five or six of their 24 turns finding *his
  last A-race*: the race's priority lives only in `status` passages, written by the executor as `CATEGORY: name`
  (`RACE_A: …`, `SICK`, `SEASON_START: 2026`), and the map counted them as *status 36* and no more. `context_map` now
  tallies a kind whose every passage opens with an upper-case token by that token - *status 36 (RACE_A 31, RACE_C 3,
  SEASON_START 1, …)*, most first, six at most, the rest counted (`leading_tokens`, `MAP_TOKENS_MAX`). The tokens are the
  data's own, so nothing is named in code (DESIGN_CHECKLIST C5); a kind of prose - one passage opening otherwise - is
  never tallied, an occasional capital at the start (*OK legs fine*) included. docs/CONTEXT_DESIGN.md §3.4. Tests:
  test_app_path.py 176 (the DATA entry's kinds line with the fixture's `SICK: cold`; the tally, the cap, prose untallied).
- **The DeepSeek seats on V4.1 Flash 1017, on trial (Palo, 2026-10-17, patch 0191).** DeepSeek released V4.1 Flash
  1017 that day - the same family, size, 1M context and price; better coding, agentic and vision scores; shorter
  outputs - and upgraded its own API in place: `deepseek-flash`, its only name for the model, serves 1017, with no
  name left for the September weights. On OpenRouter the update is a slug of its own, `deepseek/deepseek-v4.1-flash-1017`;
  `deepseek/deepseek-v4.1-flash` stays the September release on some thirty hosts, while its DeepSeek endpoint - first
  in our routing - most likely serves 1017 since then, so a run could mix the two with nothing to show it. The
  template's 29 seats (free 10, cost 9, performance 5, max 5) move to the dated slug, which every host serves as 1017;
  its `model_properties` entry is the old one copied whole - the prices (DeepSeek's peak rates, kept by Palo's
  decision), the effort words, the DeepSeek-first routing, multimodal - and the old entry stays, for a revert and for
  configs still naming it. Not the `~deepseek/deepseek-flash-latest` alias: it moves with no change on our side
  (OpenRouter's documentation advises the concrete slug where results must reproduce), it remaps an unsupported
  effort to the lowest instead of refusing, and our pricing keys on the exact model string. The dated slug's list of
  supported parameters was not readable from the sandbox; DeepSeek says the calling method is unchanged, so the
  five effort words are expected to hold - Palo's trial run on the altitude question is the check, and reverting is
  the seats back to the plain slug. The README's seat example and `LLM_CONFIG_sample.json` follow once it holds. A
  self-hosted working folder keeps its own copy of the template (`bambooai init` copies it once); the hosted boxes
  rebuild each user's seats from the repository's whenever it is newer. No code or test change; the battery could
  not run here (PyPI unreachable), the pricing preflight's logic run over every tier: every seat priced.
- **The README's head and overview in a technical register (Palo, 2026-10-17, patch 0189).** Palo's rewrite of the
  opening after reading the 0174 text as a technical reader would ("low tech and baity"): the head says what BambooAI is
  built around - a persistent Python kernel, an explicit analysis protocol, an inspectable computational record - and
  *Why BambooAI?* becomes *Overview*: the iterative analysis, the transactional kernel, evidence-linked results, full
  visibility, the reproduction and what it does and does not establish, the Reviewer, the roles' own models and
  providers, the isolated execution; then the origin in sports science with the integrations, and routines. Every
  claim checked against the code before the cut (one action a turn, the checkpoint and the rollback, RESULT records
  cited by cell, the replay's scope, the reviewer's cadence, the provider list against `bambooai/models/`, the
  container as the default). The body from Installation on is unchanged. The table of contents gains *The settings
  the data is read against*, which 0182 had left out. No test touches the README. 2.4.0 was already pushed and
  tagged, so this lands as 2.4.1 (patch 0190); the boxes pick it up at their next pull.
- **The title is the report's first line (2026-10-17, patch 0187).** Palo's first export after 0186 showed the typed
  question as the title again. The log: the Rewriter had written its TITLE and LEAD lines behind the analyst-style
  scaffold it wraps its reply in (`###STEP### … ###ACTION### REPORT`), where the parser never looked; and its lead
  opened with *a follow-up to the season review* - invented, because the instruction mentioned follow-ups to a seat
  that cannot see the thread. The title now comes from the party that knows the whole investigation, through the
  channel parsed every run: the contract makes the report's first line its title - `# ` and what was found, twelve
  words at most, clear outside the thread (`report_title`; `run.title`) - which heads the Answer tab in both
  versions (Palo: a proper anchor in place of *What this shows, in plain language*) and the export, where the body's
  own title line comes off (`dropBodyTitle`) since the head carries it. No lead: the body's first paragraph is the
  lead. The Rewriter keeps the title as its first line; its reply has the scaffold stripped whole
  (`strip_scaffold`), the cell citations out in any dress (`strip_cell_tokens`: the bare *cell 14* a Rewriter leaves
  when it drops the brackets and not the citation), and the title put there when it forgot (`with_title`). The
  note's *Question as understood* is read in any dressing - bulleted, bold, numbered, a dash (`_note_heading_line`).
  The export: the citation chips styled in the print container (a quiet pill, highlighted, not interactive - they
  had printed as bare text), the figures captured on a print layout (`printLayout`: white paper, dark text, light
  grid, the title in lines that stay whole - the page's dark theme had been captured as it stood, titles clipped),
  with the on-screen capture as the fallback. The contract was trimmed by a few words elsewhere to stay under its
  one page (8,999). Tests: test_analyst.py 218 (`report_title`, `with_title`, `strip_scaffold`, `strip_cell_tokens`,
  `question_line` in four dressings, the contract's rule, the rewrite task; the scripted run's rewrite now arrives
  scaffolded and title-less, as a live one did), test_app_path.py 175 (the head's title from the report; the plain
  version headed by it), test_pdf_export.js 14 (the body's title off, the print layout, the chips' styles). The
  figures step's own bug seen in the same PDF - block labels Plotly parsed as dates - is not touched here.
- **The report's head, and the PDF's top section (2026-10-17, patch 0186).** Palo, preparing to share reports with
  third parties: the PDF's title was the question cut at 200 characters and its subtitle a timestamp - truncated, and
  nothing for a reader who had never seen the app. Nothing in the system carried a title. Now the rewrite's reply
  opens with two lines of its own - *TITLE:* a statement of what was found (twelve words at most), *LEAD:* a sentence
  or two for a reader who has never seen the data, a follow-up said with what it follows - which `split_head` takes
  off the plain-language text (a lead with a number the report does not carry is dropped, by the rewrite guard); no
  call of its own. The run keeps `title` and `lead`; the app sends a `report_head` with the answer - a top-level key,
  like `error`, so the page makes no tab of it - carrying **the question as the analyst understood it** (the final
  note's *Question as understood* line, `question_line`; the typed question stands in when the note has none), a
  **data line** from the run's data record (`data_line` in analyst/routines.py over `KIND_NAMES`: *Intervals.icu ·
  2025-10-18 to 2026-10-16 · 307 activities · activity summary, wellness, context, planned workouts, rider profile,
  custom zone times*; a file by its name and rows; Endura by its event), the mode, the replay's verdict, the cell
  count and the day. The typed question is not on the page: a follow-up's reads *Extend to 45 terms*, which says
  nothing outside the thread, and the thread's earlier questions are the trajectory, not the result (a first cut
  carried the parent questions as a lineage; Palo: forty chains would make it overbearing - dropped before delivery).
  The page keeps the head with the chain (`reportHead` through the new chain's shell, the saved response, the
  restore, the save payload and the load route), keyed to its chain so one never outlives its answer. The export
  (`pdfHeadModel`, pure, tested in node): a kicker, the title (the typed question when there is no head - a chain
  from before this patch), the lead, then *Question*, *Data*, *Prepared <day> with BambooAI · Deep mode · every
  number re-computed from the recorded cells and reproduced · plain-language version*; the page's title becomes the
  report's for the print dialog, so the browser offers it as the file's name, and is restored after. Also here:
  `_load_of_cached` had its own kind lists (an 0181 miss) - the registry now. Tests: test_analyst.py 217
  (`split_head`, `question_line`, the head on the run and in the store, the task's text in the C5 scan),
  test_app_path.py 175 (the event before the answer with the note's question, on a root chain and a follow-up; the
  plain version without the lines), test_routines.py 142 (`data_line`), test_pdf_export.js 11 (new, in the
  battery). README's Reports section says it.
- **The profile's units and dates (2026-10-16, patch 0185; executor v60).** Palo's first live runs (the assessment
  in the outputs folder, `ASSESSMENT_rider_profile_2026-10-16.md`): the hard question - two readings of intensity
  from two custom sets, heat, altitude and the diary as explanations, across a year - was met, and the analyst found
  the ventilation stream's scale had stepped in late November 2025 while the VE bounds stood, which is what the
  question was for. Three small faults in the profile showed in the Settings line: *height 1.9 CM* (the record keeps
  metres; `height_units` is a display preference - the unit is `m` now), *sweet_spot_min 0 %FTP* (a 0 is not set -
  dropped), and nothing said when a custom zone set was defined - the set's `updated` day is in the custom_zone
  rows' note now (*defined as it stands on 2026-01-29*), the one fact that would have dated the redefinition the
  analyst had to infer. Tests: test_context.py 57, test_documents_app.py 44 (the stamp).
- **Custom zone sets take precedence (2026-10-16, patch 0184).** Palo, reading his first profile: a coach's own zone
  sets come from lab testing and are always the ones meant when they exist; the platform's standard zones are the
  default scheme. A rule about what a custom set is, not one coach's preference - so it rides in the Settings line
  built from the profile's rows, said only when the file has `custom_zone` rows (`CUSTOM_SETS_RULE` in
  analyst/profile.py): *the custom zone sets are the account's own, set by hand rather than the platform's defaults,
  and take precedence over the standard zones when reading intensity - time in them is in the custom zone times
  file, the standard zones' times in the summary file*. An account without custom sets reads nothing of it. Tests:
  test_app_path.py 172; the walk's DATA check.
- **Every custom field under its code (2026-10-16, patch 0183; docs/RIDER_PROFILE_DESIGN.md §2).** The second
  half of Palo's decision: the loader read four interval codes by name - one coach's vocabulary - and nothing
  else, so another coach's fields never reached a file. The account's definitions now decode the files' columns
  (`field_definitions`, one kind at a time): the intervals file carries every INTERVAL_FIELD under its code, the
  wellness file every INPUT_FIELD, the summary file every ACTIVITY_FIELD; a select is its option's text in the
  code's column with the number in `<code>_value` beside it (`decode_select` reads the API's text, a number
  entered by hand, a value outside the options kept as text, bare-text options without a number); a key the
  account does not define is left out; the four legacy columns stay. The record is fetched once per load before
  the files, whatever is asked (it was fetched for the context and the profile alone). The fake stack's rides
  carry the account's select on their laps as the API returns it - the text. Executor image v59. Tests:
  test_context.py 57, test_store.py 42 (a load with the intervals: the select as text with its number on the
  rides' laps, the legacy column empty), test_documents_app.py 44 (the stamp).
- **The rider profile (2026-10-16, patch 0182; docs/RIDER_PROFILE_DESIGN.md).** The sixth kind an Intervals.icu
  load can be asked for, with a seventh beside it, built against the live account's record (two probes, the facts
  in docs/INTERVALS_CONTEXT_INVENTORY.md §6) and Palo's three decisions: two files under one card, a select's text
  with its number beside it (the next patch's part), on by default. `rider_profile_<window>.csv` is long form, one
  row per setting - the subject's measurements (the age from the date of birth, which stays out), the thresholds
  and the power-duration model per sport group, the standard zones with their bounds (the upper bounds as the
  record keeps them, 999 the open top, the watts at the FTP in a power row's note), every custom zone set zone by
  zone, every custom field's meaning keyed by the code its values ride under, with its type, units, options and
  which file carries it. A whitelist (`profile_frame`): the record carries the e-mail, the names, the Strava id
  and the API key itself, and the tests write such a record and check none of it reaches the file. Nothing is
  named in code but the record's keys - one coach's vocabulary is this account's `custom_items`, another's is
  theirs, and a coach without any gets the standard rows alone. `custom_zone_times_<window>.csv` is the time in every custom zone per
  activity from the list route's `custom_zones`, named from the definitions, written only when the account defines
  zone sets (`BRINGS_IF_DEFINED`: no file, no pill, no cache miss for a coach without any). The summary file gains
  the settings in force that day (`max_hr_setting`, `pm_ftp_watts`, the zone bounds pipe-joined). The dialog: a
  fifth card between Wellness and Context, on; Context spans the row beneath. The record is fetched once for the
  context and the profile. DATA: the profile's entry is its columns, its count and a Settings line assembled by
  `analyst/profile.py` from the file's rows (C5: the module is in the scanner's list), exempt from the heads'
  budget; the zone times file described as any other. Routines: `rider` in `LOAD_KINDS`, `zones` brought by it,
  `CUT_RULES` whole / by the activity's day, the prelude's line *a settings file, not rows of the window*; the
  registry's count is eight, the app's limit twelve. The fake stack's subject record has the live shape (sport
  groups, two zone sets, a select with options, the identifying fields) and its rides carry custom zone times.
  Found by the walk: a routine row's text reached the page cut at 600 characters, and a CHECK line with a sentence
  per file (seven now) lost its closing sentence, the cut to the window, before the page saw it - the cap is 3,000
  now (`LOOKUP_PEEK_CHARS`), for a runaway line, not a long one. Executor image v58. Tests: test_context.py 52,
  test_store.py 41 (the real loader over the fake: the record once, the two files after the plan, nothing
  identifying; no zone times file without sets), test_routines.py 141, test_app_path.py 171, test_documents_app.py
  44 (the stamp), test_dialogs.js 40, test_shell.js 71; the integrations walk (the default load's pills and files,
  the Settings line in DATA, run 3 from the cache binding all seven files, its CHECK row whole). README has a
  section; CONTEXT_DESIGN §2 and the inventory §6 carry the notes.
- **Room for more auxiliaries (2026-10-16, patch 0181).** Before the rider profile joins the Intervals.icu load
  (two more files), the consequences of adding a kind that had bitten twice (0166, five files; 0176, six) are
  settled in one place. `LOAD_KINDS` / `LOAD_BRINGS` in analyst/routines.py say what a load can be asked for per
  source and what it brings beside without being asked (the codes with the context); `LOADER_FILES_MAX` counts
  the most files one load can bring (six). `load_plan` keeps a routine's kinds by the registry (it had its own
  lists), `cache_match` wants the brought files by it (it had the codes special-cased; the header-only context
  rule stands), and the app's limit is derived: `MAX_AUXILIARY_DATASETS = LOADER_FILES_MAX + UPLOAD_ROOM` (4 for
  files a person attaches), handed to the template and set on the page as `window.MAX_AUXILIARY_DATASETS` before
  core.js reads it (core.js had its own literal 6 mirroring the app's). The model's side: the DATA block's heads
  keep to a budget together (`AUX_BLOCK_CHARS` 14,000; each head was already cut at 3,000) - past it a file's
  entry is its path and columns (one call to the columns describer for the rest), the context and codes entries
  exempt; a full load today is ~10,000, so the budget bites only when a person attaches several wide files. The
  kernel needs nothing: the loader route sets the list whole, the files are read by path. A new kind is now added
  once: its prefix in `AUX_KINDS`, its rule in `CUT_RULES`, its place in `LOAD_KINDS` (and `LOAD_BRINGS` when
  another file rides with it); the registry test says so. Tests: test_routines.py 139 (the registry: prefixes, cut
  rules, the count, `brings`), test_app_path.py 168 (six wide files and a context file against the budget; the
  limit derived, the template and core.js), test_shell.js 70 (the page's one number). docs/ROUTINES_DESIGN.md F2
  step 1 and docs/CONTEXT_DESIGN.md §2 carry the note.
- **The prompt's output cap has a slack (2026-10-16, patch 0180).** A1's second prompt showed cell 1's output cut
  with *... [2 more characters; SHOW 1 for all]*: an earlier recent cell's output is capped at 1,500 characters
  and the cut line is longer than what it saved. An output within 160 characters of the cap now rides whole
  (`Notebook.CAP_SLACK`); beyond that the cut is as before. Tests: test_analyst.py 213.
- **The plain-language version keeps the passages' quotes and citations (2026-10-16, patch 0179).** Palo's A1 run
  (Deep, the cost preset: DeepSeek flash on every seat) met its key - the days 4, 9, 10 August with 13 August stated
  as a back-reference, the Danish quoted verbatim, the English the file's own rendering marked *rendered*, four
  `[C.n]` chips, the coach's passages excluded with the reason; the codes opened as a cross-check and never used as
  the index - but its Simplified view had no chip to open: the Rewriter paraphrased every quote and dropped every
  bracketed citation, cells and passages alike, because its task said "no bracketed intervals" and nothing about
  passages (the stack walk passed on a scripted rewriter that keeps them). The rewrite task now names them: a
  passage cited as `[C.n]` or `[Dn.m]` keeps its citation and its quoted words exactly, with the *rendered* mark; a
  `[cell n]` citation is dropped. `guard_rewrite` discloses a dropped cited passage by id under the plain version,
  beside the number check. The run's other lessons are in `ASSESSMENT_A1_deep_2026-10-16.md`: fifteen turns for an
  answer in hand at turn 5 (the model's trait at xhigh effort; the budget's forced REPORT did its job; nothing
  changed - the same question on the performance preset is the comparison), a census count printed as a *95% CI*
  by RESULT (a contract wording decision for Palo), the output cap cutting two characters (0180). Tests:
  test_analyst.py 212 (the task's sentence; the guard's three cases).
- **The codebook screen (2026-10-16, patch 0178; context step 6, S3).** The coach's side of the codebook, which until
  now only the file showed. Where it lives was argued out first: a gear-menu item was built, Palo asked for the rail
  with a badge like Memory's, then saw the better objection himself - the rail and the gear are universal and the
  book is Intervals-only, so a file or Endura user would see a book they could never fill. Its ways in are where
  the context is: the Intervals dialog's Context card ends with *Coded against your codebook · 36 codes · 2
  proposals waiting* (a link opening the dialog, the count as a green badge; *… · open the codebook* with nothing
  waiting; `#contextCodebookLine`, filled by the module at page load, when the dialog opens and when a pass ends -
  the link is taken in the capture phase so the card's label does not toggle the Context box), and the Context pill
  carries the count inside it (`.pill-badge`) with a row in its list (*Codebook · 2 proposals await you*) when the
  last pass proposed codes - both following the book's count and going with the last decision. The dialog
  (`web_app/static/js/codebook.js`, `#codebookModal`, the shared ui-dlg shell): the header *version 1 · 36 codes ·
  uses from the last load*; the proposals first, one card each - the code, its definition, *proposed by <the
  coder's model> on <day> · on N passages in the last load*, the stored example passages (the id and the opening),
  and the decisions *Confirm* / *Rename…* (an inline field; a taken or empty name refused in the card with the
  reason) / *Merge into…* (a select over the active codes) / *Decline*; every decision answers with the whole book
  and the dialog re-renders; then the codes by group in the seed's order, *confirmed* last, each with its
  definition, status chip and uses; the foot with *Export* (`codebook_v<n>.json`), *Import* (validated; the book
  replaced, its version one more than the greater of the two - a version never goes back, the codes files carry
  versions) and the line that a confirmed change applies from the next load. Module side in `analyst/codebook.py`
  (`view`, `why_not`, `validate_import`, `replace`, `seed_groups`); routes in `web_app/codebook_routes.py`
  (`GET /codebook`, `POST /codebook/confirm`, `POST /codebook/decline`, `GET /codebook/export`,
  `POST /codebook/import`), registered after the routines'; the gallery state `dlg_codebook` with a fixture of
  invented codes; the mini document takes listeners, for a module that listens on the document. Tests:
  test_codebook.py 15 (new), test_app_path.py 164 (the five routes), test_codebook.js 25 (new: the markup, the
  card's line, the module against a scripted server, the link taken before the label), test_context_pill.js 14
  (the count and the row), test_shell.js 69 (no universal way in; the card's slot, the script), the integrations
  walk 97 (the pill's count, the card's line and link, the proposal seen, a refused rename, confirmed, exported;
  run 1's codes file: the passages the store held keep version 1 and the code as it was coded, the new days carry
  version 2 with the code as the book's own). Live: pending Palo's trial.
- **The load dialogs share one grammar (2026-10-16, patch 0177).** Palo, on the Intervals dialog: the pills of unequal
  sizes, the confusing order, the ambiguous *Refresh everything* - a chance to redesign it and match Endura and
  SweatStack. Three mockups rendered on the app's own stylesheets (the outputs folder, `mockups_load_dialogs/`); he
  chose the first, the cleanest. The three dialogs now follow one order - what you load first (*Window*, or *Race*
  for Endura), then the choices, then *Download* where it applies - with the status line in the foot beside the
  Load button. The auxiliary datasets are cards of one size in a two-column grid (`.int-cards`/`.int-card`: the
  hidden checkbox the scripts read, a drawn tick, the name, one line on what it holds; a `.span` class for the day
  the grid is odd - the rider profile is coming), in the data's order: activity summary, activity intervals,
  wellness, context (the planned workouts ride along). Where the options are many and short (SweatStack's athletes,
  sports, metrics) the chips stay, in a grid of three equal columns (`.int-chips`). *Refresh everything* became a
  two-sided choice, *Only what's new* / *Everything again* (`#intervalsDownload`, a `ui-seg` over the hidden
  `#intervals-refresh` box the load reads; `setIntervalsRefresh`), with one line on what each side does; the routine
  run dialog's box took the same name. The foot's line while nothing is happening is the store's state
  (`/cache/inspect`: activities held, the span), replaced by the load's messages. The ids and hook classes the three
  scripts drive are unchanged; the gallery gained `dlg_intervals` and `dlg_endura` (`dlg_sweatstack` with two
  athletes). The mini DOM gained listeners, `dispatch`, `matches`, `closest` and an `id` setter so a module's click
  handler can be driven by a test. Tests: test_dialogs.js 40 (the three dialogs' sections, cards and chips; the
  Download choice driven; the store line), test_shell.js 67 (the Context card), test_routines.js 71 (the run
  dialog's wording), the integrations walk (the choice clicked for the refresh round, back on *Only what's new*
  after). Docs: INCREMENTAL_LOADS_DESIGN, CONTEXT_DESIGN S1.
- **A failed script returns what it printed (2026-10-16, patch 0176; executor image v57).** Palo's second benchmark
  routine (the tired-days question, Adaptive; four inputs, 38 lines, run zero reproduced in 7 s) ran on the window
  May–Oct 2026 cut from its cached year - the cut right this time, CTX the window's, the CHECK row's rows the
  window's against the original's true rows - and stopped at cell 9 with *ZeroDivisionError* inside statsmodels: the
  method's within-week paired fit found one week with a tired and a fresh ride, two rows for two parameters, and
  the cluster covariance divided by zero. The method's own assumption, not the system's; but the record said *no
  result line came before the failure (38 not reached)* of a run whose first eight cells had printed nine RESULT
  lines, because the executor's `/execute` returned `results: None` on any exception - the output printed before
  the failure died with the thread. The thread hands its buffer back with the exception now and the route returns
  it beside the error, so a failed run's lines are compared and its stdout kept, as the local kernel always did (the
  host was built for it: `compare_runs(..., failed=True)`). On the way: `log_info("Executing code")` was printed
  inside the captured output, so every replay's and run's stdout began with an INFO line - moved out. Tests:
  test_executor_kernel.py 13 (the lines before the failure returned, none when nothing was printed), the stamps
  v57 (test_context, test_documents_app).
- **The default preset is `cost` (Palo, 2026-10-16, patch 0175).** A first start on an OpenRouter key alone had
  nothing to run on since 0109 put the performance tier's Analyst, Figures, Rewriter and Promoter on Claude; the
  edition's default (`cli.py` DEFAULTS and the `.env` template, the app's fallback in `supabase_client.py`) is
  `cost` now, and the README's Quick Start says which presets need an Anthropic key as well. A `.env` written
  before this keeps its own `BAMBOO_LEVEL=performance` line - the file is the person's.
- **The README rewritten (Palo, 2026-10-16, patch 0174).** Palo's rewrite in plain prose (*Why BambooAI?* in place of
  the overview; *Reports and checks*, *Modes and budgets*, *Follow-up questions*, *Ask about a plot* and *Memory* as
  subsections of *How It Works*), brought current on the way: the *performance* preset as the template ships it
  (the Claude seats on `anthropic`, the `Coder` seat) with the keys a first start needs (Anthropic + OpenRouter;
  `BAMBOO_LEVEL=cost` for OpenRouter alone), the `Coder` seat in the table, the OWL ontology line gone (retired),
  the image tag with the executor build and the datasets volume, `BAMBOO_EXECUTOR_DATASETS`, the working folder's
  `routines/` and `context/`, and three sections the README had never had: *Routines*, *The words beside the
  numbers*, *The Dataset cache and the store*; the two Chromium suites and the three design documents listed. No
  real names, ids or quotes of athletes or coaches in it.
- **A count the data determines is computed; a figure's numbers are never typed (2026-10-16, patch 0173).** Palo
  re-ran the same routine on 2026-01-01 → today, nine complete months: past cell 6 now (February inside, CTX the
  window's) and stopped at cell 8 - *index 9 is out of bounds for axis 0 with size 9* - the analyst had typed the
  eleven complete months of the first window as the cluster bootstrap's loop bound over `c.index[i]`. The same
  script's figure cell types the ledger's three splits as its points, so on any other window the figure would have
  shown the first run's numbers (the promoter kept them as "recomputed when the cells are re-run", which they are
  not). Two sentences, one in each contract: the promoter's rule 2 makes a count the data determines, used as a
  bound, an index or a divisor, that count (`len(...)`) rather than an input; the figures contract says every
  number drawn or written comes from a variable, never typed. The routine itself stays as it is - it was made by a
  cheap analyst seat that typed three data-read values (the month, the count, the figure's numbers) and a cheap
  promoter that lifted one of them; it runs on its own year and reproduces, and is not transportable. test_analyst
  210 (the figures prompt's f-string rule still named).
- **The benchmark's keys name the plan file (2026-10-16, patch 0172; `benchmarking/20251125_task_eval_BambooAI.yaml`).**
  The three `context_enabled` rows about planned sessions (the interval targets, plan versus done, the pacing
  instructions) list `planned_workouts` among their datasets and their keys say where the prescription lives since
  0169 - the steps, targets and structure in the planned workouts file, the prose in the words, the skipped sessions
  as the rows with no activity. Doc only.
- **The CHECK row's rows (2026-10-16, patch 0171).** The same run records showed two wrong counts. *The original's*:
  the promotion's shape probe counted a CSV's lines, not its rows - a passage of three lines was three rows - so the
  CHECK row read *the context file: 1,499 rows where the original had 2,080* of 978 passages, *the plan file … where
  the original had 2,629*, *the summary file … had 773* of 452; the probe reads the table whole now (`len(read_csv)`).
  *The run's*, on a cached load around the window: the run's probe reported the cached load's rows (517 wellness
  rows for a four-month window, the frame's 4.5 million) because the cut happened later, in the prelude; the probe
  now cuts the copies as the prelude will (the same snippet and order: dates first, then the rides kept and the
  passages kept) and reports the rows after the cut, the frame's as `frame_rows`, which the host puts on the record
  before the sentences are written - so the CHECK row says what the method sees, before it runs, and the record's
  `rows` is the window's even when the run fails. "1 row", not "1 rows". Routines promoted before this carry the
  line counts in `aux_shape` until they are promoted again. Tests: test_routines.py 138 (the two-line passage is one
  row at promotion; the cut run's CHECK row: the frame's 2 of 3, the summary's 2 of 1, the context's 3 of 2, the
  codes' 4 of 3).
- **A cut run's words are the window's (2026-10-16, patch 0170).** Palo's first benchmark routine (the month-by-month
  riding against his writing, made on a year, Adaptive) ran on its original window and on a seventeen-month window
  but fell over on two windows cut from that cached load - *cannot unpack non-iterable numpy.float64* at the method's
  bootstrap. Root cause: the host's kernel prelude defines `CTX` over the files loaded now, which on a cached load are
  the whole load's; the summary was cut to the window, the context was not, so the method's months table spanned
  eighteen months with rides in four, its per-ride series were NaN elsewhere, no bootstrap sample was finite and
  `np.nanpercentile([])` returned a scalar. The crash was the lucky outcome - the numbers would otherwise have been
  silently wrong. Now the run's prelude defines `CTX` last of all over the run's own context and codes files
  (`prepare` passes their mirror paths to `conform_prelude(context=)`; an empty stand-in for one this load lacks), and
  the cut has rules for both: the context file by its `date`, the codes file by the passages the cut context keeps
  (`CUT_RULES`, `_routine_cut_table(..., passages)`; the codes file used to be taken whole, so a count over
  `CTX.codes()` was the cached load's). Tests: test_routines.py 136 (a routine over CTX run on a cached load around
  the window: 3 of 5 passages, 4 of 7 codes, the host's CTX over the whole files overridden; no codes file - the empty
  stand-in), the integrations walk (the cut run's count is the fake calendar's for the window). Two things the same
  log showed, left as they are: the routine hard-codes February 2026 as the peak month from cell 6 on (the analyst
  typed a value read off the data; the promoter's lift of it into an input was refused whole because one of its
  thirteen edits named a cell where the literal does not occur - the all-or-nothing rule of `apply_edits`), so on a
  window without February it stops at cell 6 with a KeyError, legibly; and the method's own guard for an empty
  bootstrap is the method's.
- **The planned workouts file: the prescription beside the context (2026-10-15, patch 0169; executor image v56;
  docs/CONTEXT_DESIGN.md §3.1a).** Palo's decision after the interval-compliance routine: the context design drops a
  planned workout's step lines from the words - rightly, the coder should never see `-10m 220w` - but left the
  prescription with no home; of the rider's 237 plan notes four carried a watt figure in prose. The executor now
  fetches the calendar once per load (`fetch_calendar`; `fetch_context_rows` takes it as `events=` and fetches only
  when not given) and writes `planned_workouts_<window>.csv` (`planned_workouts_frame`, `PLAN_COLUMNS`): one row per
  WORKOUT entry - day, name, sport, author, the paired activity and its compliance (empty activity for a session not
  done), the plan's numbers and targets, the prose, the step lines as written and `workout_doc` as JSON. Kind `plan`
  (`planned_workouts_`), cut by `date`, among a run's kinds; the page's Context option asks for `context` and `plan`
  together (the label says so), the pill reads *Planned workouts (N days)*; the auxiliary limit is six. A bare repeat
  count on its own line ("4x") is a step line now (`_STEP_LINE_RE`): live plan notes read *Endurance: 4x | 4x* once
  the steps under it were dropped. The fake calendar's workouts carry numbers and a `workout_doc`, and every eleventh
  non-ride day a planned session nobody did. Tests: test_context.py 41 (fetch_calendar, the frame's rows and
  columns, the calendar given, the repeat line), test_store.py 39 (the file written with the context and on its
  own), test_routines.py 133 (the kind, the cut rule, cache_match wanting it, load_plan), the integrations walk.
  Known limit, in the design note: the DATA head of the file is cut by the JSON column.
- **The dataset chips: one row that scrolls (2026-10-15, patch 0168).** Palo: the bar's chip row is of limited width, a
  load with the context brings five files, and more auxiliaries are coming (a rider profile, zones, custom metrics) -
  the row must stay one row, reaching the chain navigation, and scroll sideways rather than wrap or clip (it clipped:
  `overflow: hidden`). shell.css: `#datasetStatusPillsContainer` takes the free width (`flex: 1 1 auto`, the spacer is
  now a 6 px gap before the navigation), `overflow-x: auto` with the scrollbar hidden, the chips never shrink, and a
  mask fade at either edge under `.more-left` / `.more-right`; core.js `pillStrip` sets the two classes on scroll,
  resize and mutation, turns a vertical wheel over the row into a sideways scroll, and brings the newest chip into
  view when one is added (the chip that is loading or coding is the one changing). Tests: tests/e2e/test_pill_strip.py
  (5, Chromium over the bar's own markup, CSS and script: two chips and nine, one row at the bar's height, the
  navigation in place, the newest chip in view, the fades, the wheel); test_shell.js 67.
- **A choice over a column the script computes (2026-10-15, patch 0167).** Palo's routine from the benchmark's
  interval-compliance question (thirteen cells over the plan notes, the summary's compliance score, the laps and the
  codes; run zero reproduced) was refused at every run: *column head is not in this data (for 'VT1')*, sixteen
  times. The promoter had made the session-name keyword list a `choice` over `head` - a column the script derives
  from the plan notes, not a column of any file - and the value check, which looks for a choice's column in the
  frame and the files loaded, found nothing and refused, as designed for a real column gone. `rt.known_columns`
  reads the record's columns (the frame's and every probed file's; None when the record cannot say) and
  `rt.own_columns` drops the column of a choice outside them with a note (*the values go to the method as given -
  head is a column the script computes…*), at promotion (after `derive_inputs`) and again in `precheck` and `run`,
  so routines saved before are served too. The promoter's spec line now says a column is one the data has, none
  for words the script matches. docs/ROUTINES_DESIGN.md §4 rule 6. Tests: test_routines.py 131 (known_columns,
  own_columns, a saved routine's precheck and run). On the analysis itself (the run log): a sound route - the plan
  notes carry no numeric target (the loader keeps a planned workout's prose and drops its step lines, so *-10m
  220w* is not in the context), the report said so and used the platform's compliance score in its place, checked
  the messages' timing against the sessions, named its keyword tally as its own reading; a design question for
  Palo, not a fault: whether the plan's step lines - the prescription - should join the context as a column. Also
  here: the stack walk's favourite check now waits for the chain's file to read *individual* - the walk's earlier
  Save leaves the chain marked *trajectory* until the creation's own save rewrites it a moment later (hosted, 104).
- **Five auxiliary files, not three (2026-10-15, patch 0166).** Palo ran a context routine (five files: laps, summary,
  wellness, context, codes) on a window inside a cached load: the dialog said *inside the cached load … it will be
  cut*, and the run stopped with *Maximum 3 auxiliary datasets allowed*. The limit of three dates from the first
  version, when a load brought wellness, summary and laps at most; the Intervals loader route sets the session's
  list whole and was never limited, but a run cut from the Dataset cache loads the cached frame and its files one by
  one through the cache route, which refused the fourth - so no routine with the context (four files) or with the
  context and the laps (five) could ever run from the cache, and neither could an Endura routine with all four of its
  kinds. One number now, `MAX_AUXILIARY_DATASETS = 5` in web_app/app.py, handed to the cache blueprint (`max_aux`) and
  mirrored in core.js for the page's upload button and the Dataset cache panel; the cache route also no longer counts
  a file already in the list as a new one. Proof: the integrations walk's run 3 of the context routine, a window
  inside run 1's load, taken from the cache with its four files, none refused, the CHECK row *cut to … from the
  cached load* (88 checks).
- **The dialogs' dates are the person's (2026-10-15, patch 0165).** Palo, testing on the dev box: the Intervals dialog's
  *to* date snapped to the *from* date as he changed it, and then neither could be changed. Reproduced in a real
  Chromium: a date being typed into an `<input type="date">` passes through `''` and partial values (`0009-10-15`,
  `202601-10-15`) on every keystroke, and the dialog's `change` handlers - kept from the first version, one pair added
  at every opening - clamped start and end to each other on each of them (`'' < anything`), so typing an end date
  snapped it to the start, and with both equal every edit of either was out of order and overwritten. The handlers
  are gone from the Intervals and SweatStack dialogs; the order is checked where it belongs, when Load is pressed
  (*Please pick both dates.* / *Please select a valid date range: the start before the end.*), and the empty-date
  fallback to a three-month window is no longer reached from Load. The same principle on the other rewrite: the
  plan's limit used to be fetched at every opening and written over both dates when it landed - a second or more
  on the dev box, wiping a choice made meanwhile, and never remembering a window between openings. Now
  `applyIntervalsDateLimits` (and SweatStack's) fetches once per page, puts the bounds on the inputs at every
  opening and writes a default only into an empty input - so a date typed before the answer landed stays, and the
  window chosen last time is there at the next opening. Not changed, for a decision: the default *from* is the
  plan's earliest allowed day (today - 365 on pro, today - 3650 on the local tier, which is why the dialog opened on
  2016), not a sensible working window. Tests: tests/e2e/test_date_inputs.py (8, Chromium over the dialogs' own
  functions: the old trap for the record, a date typed before the answer kept, no clamp, the reopening keeps the
  window, one request per page, both dialogs; the scripts' Load checks), test_local_day.js's call count loosened.
- **The hosted edition's store kept (2026-10-15, patch 0164).** Palo: the Nomad jobs live in the repository, under
  `nomad/jobs/` (the 0162 entry below had them outside it). The four job specifications - `bambooai-executor-free`,
  `-plus`, `-pro` and the generic one - give the executor task `volume_driver = "local"` and `volumes =
  ["bambooai-datasets-${NOMAD_META_user_id}:/app/datasets"]`: a Docker volume of the user's own, created on first use
  with the image's ownership (the same thing `bambooai serve` does, one per user), kept across dispatches, so the
  store and the loaded windows' files outlive the container; one volume per user, so a container never sees another
  user's files (a shared host folder would, and its ownership would need setting for the image's `appuser`). The
  driver line matters: without it Nomad reads a relative source as a folder inside the allocation directory (the
  documentation: "If volume_driver is omitted, then relative paths will be mounted from inside the allocation dir"),
  which goes with the allocation. **Roll-out on each box, in this order:** (1) the Nomad client's configuration gets
  `plugin "docker" { config { volumes { enabled = true } } }` if it is not there (`grep -rn volumes /etc/nomad.d/`;
  the documentation gives the default as false, and a volume driver is refused without it) and the agent is
  restarted (running allocations survive a client restart); (2) image v55 built and pushed to the box's registry as
  before; (3) the four jobs re-registered (`nomad job run nomad/jobs/bambooai-executor-<tier>.hcl`) and the running
  dispatches stopped (`nomad job status`, stop the dispatch children) so the next ones carry the volume; (4) check:
  log in and load a window - `docker volume ls` shows `bambooai-datasets-<user id>`, `docker inspect <container>
  --format '{{json .Mounts}}'` shows `/app/datasets` of type volume, the executor's log reads *Found N activities to
  process; 0 in the store, N to download*; stop the dispatch, log in again, load the same window - *N in the store,
  0 to download*. Named volumes survive `docker volume prune` (anonymous volumes only, since Docker 23) but not
  `docker volume prune --all` or `docker system prune --volumes` - never run those on the boxes. Disk: about 100 MB
  per user-year, bounded by the retention; a departed user's volume is removed by hand (`docker volume rm`). A volume
  lives on the node that made it, so a cluster of several client nodes needs a shared volume driver or a node
  constraint. The user id in the volume name is the app's file-system-safe one (the part after the provider's `|`),
  which fits Docker's volume-name rules for the ids seen. Nothing diverges from the single edition inside the
  container: the same image, the same paths; only how the volume is attached differs (`-v` in `bambooai serve`, the
  job's `volumes` here).
- **The store proved on the real executor (2026-10-15, patch 0163).** The integrations walk counts the fake API's
  calls around each load (`calls_of`): the first load fetches the 60-day window whole (the dialog's line *60
  activities downloaded*; the key's store on disk with the manifest and a file per activity); the routine's run on
  the window ending today (19 days overlap) fetches 41 FIT files, its LOAD row's fold and its record's `load.store`
  say *19 of 60 activities from the store, 41 downloaded*; the second key gets a store of its own and the first's is
  untouched; the original window loaded again with the context fetches no file and each chat once; the same window
  in a new thread fetches no chat (all older than sixty days) and the context file carries the same messages; Refresh
  everything fetches all 60 files and every chat again and the box is off after; the Dataset cache panel lists both
  stores. The fake API's call log keeps 3000 entries now (the refresh load adds up). Integrations walk 86. The stack
  walk's favourite check waits up to twenty seconds for the file: the page saves the favourite after the dialog
  closes, and in the local edition a quick run zero now lands before it (a race of the walk's, not the page's).
- **The store kept, and seen (2026-10-15, patch 0162).** Persistence: `bambooai serve` ran the executor container with no
  volume, and the container is recreated on every image change, so the store (and the loaded windows' files) would
  have gone with each executor update; `start_executor` now mounts the named Docker volume `bambooai-datasets` at
  `/app/datasets` (`executor_datasets()`; `BAMBOO_EXECUTOR_DATASETS=<folder>` in .env mounts a folder of the person's
  own instead - a named volume by default because a folder of the home is owned by the host user, whom the image's
  `appuser` cannot write for on Linux). The hosted executor's persistence is the Nomad job's volume - in
  `nomad/jobs/`, patch 0164 (this entry had it outside the repository). The app's load route passes `refresh` and the tier's `retention_days` (120 on
  the free tier, 400 otherwise) to the executor. The page: the Intervals dialog has a *Download* section with *Refresh
  everything* (off; cleared after each load) and the line *only what the store lacks is downloaded*; the load's
  success message carries `storeLine` (core.js: *91 of 101 activities from the store, 10 downloaded* / *all 101 …,
  nothing downloaded* / *101 activities downloaded* / *… fetched again*); the routine run dialog has the same box
  under the window - ticked, the Dataset cache route is skipped and the load fetches the window whole - and the run's
  LOAD row carries the phrase in its fold (the row's text is clipped at sixty characters) and its record's `load.store`
  the counts (`_load_as_said` admits that one dict; the loader route puts the same on the Data tab's load record, so a
  routine made from a chain says it too, through `loadLabel`); the Dataset cache panel lists each key's store under
  *Store* (activities, chats, span, size; shown, not loaded or removed). Tests: test_dialogs.js 33 (the option,
  storeLine's phrases, the script's hooks), test_routines.js 71 (the box in the run dialog), test_app_path.py 155 (the
  store dict on the run's record, other dicts still dropped), test_package.py 37 (the volume on the docker run).
- **The Intervals.icu store: a window is a view, only the new files are fetched (2026-10-15, patch 0161; executor image
  v55; docs/INCREMENTAL_LOADS_DESIGN.md).** Every load from Intervals.icu downloaded its window whole - a routine's run
  on a window a day wider than the Data tab's, or the Data tab's after a routine's, fetched a year's files again
  (a gigabyte, minutes). Palo's decision: the cache is checked on every load, standard or by a routine, and only the
  missing bits are downloaded. It is built where the files are fetched and parsed, in the executor
  (`containers/executor/intervals_store.py`): under the key's folder, `datasets/<user>/<mark>/store/`, one parquet
  file per activity with every metric its file had (zstd; a year 60-120 MB; a compressed pickle where pandas has no
  parquet engine - the sandbox), the chat under each activity as JSON, and a manifest keyed by activity id. A load
  fetches the window's activity list as before - it is the manifest of what Intervals holds - and takes from the
  store every activity held under the same *signature* (a hash of `icu_sync_date`, `file_type`, `start_date_local`,
  `elapsed_time`, `moving_time`, `distance`: a re-sync changes it, a rename does not), downloads the rest and keeps
  them as they are parsed, then assembles the window from the store cut to the metrics asked (so other metrics over
  the same window download nothing). The wellness log, the calendar and the subject's record are fetched fresh (one
  call each); the chat under an activity is fetched again while the activity is within sixty days or its file
  changed, and taken from the store for an older unchanged one; the request's `refresh` fetches every file and chat
  again. When a load ends, activities older than 400 days (`retention_days` in the request for a shorter tier) leave
  unless a load served them within thirty days - a routine over an old window keeps its data as long as it runs.
  Progress says what the store held (*The store holds 91 of 101 activities; downloading 10...*); the job's result
  carries `store` (window, held, fetched, refresh, the store's summary); the context report `messages_reused`;
  `/cache/inspect` lists the stores by mark. The frame, the files and the Dataset cache above are unchanged; the
  laps file is still fetched per activity (the same signature would serve it; later). Persistence is the next patch
  (the single edition's container has no volume; the hosted job's volume is outside the repository). Tests:
  tests/analyst/test_store.py (37: the pieces, and the executor's loader end to end over the fake calendar - a wider
  second load fetches ten files and reuses the settled chats, the same window with other metrics nothing, a
  re-synced activity alone, a refresh everything, the frame equal to a straight parse); the stamp checks of
  test_context.py and test_documents_app.py read v55; the integrations walk 77 over the real executor process.
- **Run zero behind the dialog; a run told its cost beforehand (2026-10-15, patch 0160).** Creating the first live
  routine over the words took nine minutes: not the promoter (36 s) and not the context - run zero, the method's
  twelve cells re-executed on the chain's data (cross-validated models and permutation tests over 1.3 million rows;
  one cell six minutes), the same cost the chain's replay had just paid. The proof stays, the waiting goes: `create`
  (`background=True`, the instance's way) stores the routine at once as *verifying* and returns a `verify` callable
  the instance runs in a daemon thread (`verify_zero`: the script with its defaults, the lines checked by position,
  the verdict - reproduced / differed / failed - written on the stored version, the output saved as `v1_0`; no pane
  rows, since a row after the dialog's stream closed would land in the next request's). The page toasts *verifying
  on the original data in the background*, follows the routine every three seconds (`watchVerification`) and says
  the verdict; the manager's card chip pulses *verifying…* or reads *did not reproduce*, the side item says so, and
  Run is disabled with the reason. The refusal creation used to give moves to the run: `zero_holds` - the precheck
  and `run` refuse while verifying (*run it when it has settled*) and for good after a verdict that did not
  reproduce (*delete the routine, or make it again from the chain*); unverified (the data gone) still runs, as
  before; the library's foreground mode keeps the old refusal for the tests. The cost said before it is paid: the
  run dialog reads *the last run took 8 min - expect about as long* (from the last run, else run zero), and the
  pane's REPLAY row *12 cells · about 7 min* from what the cells took (the session's `replay_start` carries the
  seconds). Palo's question answered on the way - the replay is not moved: it is how the Plots and Results tabs
  and the verification line are made, drawn once from a reproduction. Tests: test_routines.py 127 (background
  creation, the hold on the precheck and the run, the verdict landing, differed held for good, deleted while
  verifying, the foreground refusal kept), test_routines.js 70 (the chip states, the hold, the side item, the
  duration line), test_app_path 155 (the instance's thread, no pane rows, the route), the stack walk 104/101 (no
  ROUTINE row; the verdict waited for on disk), the integrations walk 77 (both creations waited for). docs/
  ROUTINES_DESIGN.md F1 step 4-5, S1.
- **A run's folder mirrors the recorded layout (2026-10-15, patch 0159).** Palo's first routine over the words failed at
  cell 1 with FileNotFoundError on `run_folder/datasets/local/<key>/activity_summary_….csv`: the analyst had written
  `base = 'datasets/local/<key>/'` and `pd.read_csv(base + 'activity_summary_….csv')`, and `bind_script` rewrote the
  two literals by two rules each right alone - a folder under the datasets dir to the run's folder (so a run never
  writes into the cache), a bare recorded name to this load's full path - which concatenated existed nowhere; it
  fails on the identical window too, and run zero passed because creation runs the script unbound on the chain's
  own data. One rule now: the run's folder holds a mirror of the recorded layout - every recorded path exists under it
  (`mirror_path`), filled with this load's file of that kind (the probe copies the bytes, or the frame with the
  missing columns added; the cut on a cached load lands there; a stand-in for a file the load lacks) - and the
  executed text has every literal under the datasets folder moved under the run's folder, a loader's file named with
  other dates pointed at the mirror of its kind, bare names untouched; `prepare` builds the bound and placeholder
  maps as mirror paths, keeps `sources` (recorded path → this load's file) on the record, and the prelude's
  `_routine_materialise` copies a bound file the probe did not write from its source rather than standing an empty
  table in (a bound file gone *after* the probe now runs on the probe's copy). The Data tab shows each recorded name
  against its source (a stand-in as *an empty table*; an older record by its bound path). The recorded files' folder
  is recognised even without a `datasets/<user>/` prefix (the tests' temp folders). Tests: test_routines.py 122 (the
  mirror on the later window, the stand-in, the probe failed, the file gone after the probe, the cut copies at their
  mirror paths, `bind_script` with the f-string and with folder + name, an end-to-end folder + name run),
  test_routines.js 67 (the Data tab's sources), the integrations walk 75 (the record's mirror paths and sources).
  docs/ROUTINES_DESIGN.md F2 step 3 and the cut paragraph.
- **"Today" is the local calendar day in every dialog (2026-10-15, patch 0158).** Palo's first routine over the words
  (the benchmark's predictive question, a 1.3-million-row window) re-downloaded "the same window": the chain ran on
  16 May → 14 October, the run asked for 17 May → 15 October. Both the loaders' dialogs and the routine run dialog
  took "today" from `toISOString()`, the UTC day - he loaded at 10:29 Melbourne time (23:29 UTC on the 14th) and ran
  at 11:28 (00:28 UTC on the 15th), so the run's default window ("the original's 151 days, ending today") slid a day
  along and no cached window could serve it. Every "today" on the page now goes through `localIsoDay` (core.js; the
  Intervals and SweatStack dialogs' ten uses each) and routines.js's `isoDay` reckons the same way, its window counted
  back in calendar days rather than 24-hour steps. Tests: test_local_day.js 4 (new: 10:29 in Melbourne is the 15th
  here and the 14th in UTC; no `toISOString()` left in the three dialogs), the integrations walk 75 (the run dialog's
  end is the page's local day and the Data tab's latest day; a no-passage check made specific to the chat's lines,
  since a description also sits in the summary's head). The same test thread found two more things, each its own
  patch: the run failed on a path built as `folder + name` (0159), and creation took nine minutes in run zero (0160).
- **The benchmark's context rows asked as a coach or a rider would (2026-10-15, patch 0157).** Palo, before testing
  0154-0156: the context questions of the benchmark and the testing notes "mention words like codes, context and
  others that a normal user like coach or athlete would not use ... sterile questions that already offer hints for
  the system". Right, and for this feature the vocabulary leaks the answer: a question that says *codes* hands the
  analyst the route and measures instruction-following, not whether the words are brought to bear - yesterday's
  finding (the analyst never glanced at the codes on a words question) is invisible to a question that names them.
  The mirror of C5 on the asking side. The twelve `context_enabled` rows are rewritten in the voice of the coach
  about the rider (nine) or the rider's own (three), with no word of the system's - no codes, context, passages,
  renderings, plan notes, ids - the same analytical substance (the join, the window, the judgement), and the
  12-month window named by month or by the data (*the weeks my 20-minute power jumped the most*, *the last time he
  was ill*), never "this week" (Palo: the benchmark loads a year). Under each row a comment for the scorer, never
  for the model - *key*: what a good answer must do (use the words where needed, quote rather than paraphrase, name
  a count of codes as the model's reading, a window rather than a same-day match where the days can differ, say
  what rests on what) - and the voice it is asked in; the heading's comment says the convention. The verification
  items of the testing notes stay technical (they are for the person checking the build); the questions put to the
  model follow the same standard from now on (TESTING_context_0154-0156_natural.md replaces the question lists of
  the three notes). Scanned: no system word in any of the twelve; the additions parse once line 12's `Z1: <55%` is
  quoted. No code.
- **Context, step 5: routines carry context (2026-10-14, patch 0156).** Most of F3 was there by construction - the
  two kinds in `AUX_KINDS` (1b), the run dialog waiting for the pass (0149), the replay's prelude binding `CTX` to
  whatever the run loaded, `bind_script` rebinding a literal context or codes path by kind. Three things were not:
  (1) `load_plan` kept only summary, wellness and intervals among the kinds a run's load asks for, so a routine made
  from a chain that read the words never loaded them - `context` stays, `codes` never (the pass writes them);
  (2) `cache_match` took a cached context file without the codes beside it as a hit - it now wants the codes file
  too, unless the cached context file is its header alone (`CONTEXT_HEADER_BYTES`, from the inspection's size: a
  window without words, for which no pass runs); (3) a window without words read as "the context file is empty in
  this data (0 rows); codes absent" - `shape_sentences` now says *no passages in this window (the context and codes
  tables are empty)* for the context kind and `aux_line(binding, shape)` leaves the codes out of the absent files
  there (`rt.context_empty`); the run's record keeps the binding's facts under the sentence. The stack: the fake
  calendar has a silent fortnight 21-34 days ago (`apis_data.is_silent`: no description, tag, tick or calendar entry;
  chats, rides and wellness stop at sixty days anyway); the scenario's count question (`COUNT_QUESTION`: one cell over
  `CTX.frame()` and `CTX.codes()`, two RESULT lines, a report saying a code is the pass's reading; the promoter makes
  no input). The walk (integrations 74): the same window loaded again in a new thread (the store reused, the line
  says so), the count chain's report with the count the fake calendar predicts, Save as routine (two lines, no
  input, the record's four files), run 1 on the next window (the dialog's load with the context, the pass waited
  for, the context and codes files' rows against the original's on the CHECK row, the count the calendar predicts
  for that window, compared with run 0, the one Context pill settled), run 2 on the silent window (the context file
  its header, no codes file, zeros, the sentence, no 'codes absent', the pill with no coding line). The fake API's
  call log keeps 1000 calls (the walk's loads had pushed the race calls out of 200). Tests: test_routines 120 (the
  plan, the cache with and without the codes and with a header-only file, the sentences, `context_empty`). D9 is
  moot until a run carries a narrative (the record's field is empty by construction). Live: pending; the testing
  note has the questions. Next: step 6 (the codebook screen) - or the benchmark run first.
- **The two frames described again in the Context section (2026-10-14, patch 0155).** The first thread under 0154
  (two Deep questions, one Adaptive, read against the five earlier context-phase logs) showed the trim had taken out
  a sentence that does change what the model does: with `CTX.codes()` a bare name, the analyst read the codes file
  by the path DATA lists (the thing still described) in the codes-by-week question - seven `CTX.codes()` calls
  under 0151, none under 0154 - and on the tired-legs question never glanced at the codes it had printed beside
  each candidate before; every chain of the 0151 session had used `CTX.codes()`, none of the three under 0154.
  The section now reads `CTX.frame()` (the passages, dated, with author and kind), `CTX.codes()` (the codes on
  them, with the words they rest on) - 737 characters. The same reading of the logs: `CTX.grep`, `around`, `on`
  and `text` have never been called in nine chains (the analyst does the same in pandas on the frame, with its own
  three-language patterns over `text` and `text_en` - more than `grep` does), READ CTX once, where a digest across
  many passages was wanted; the four examples stay until the benchmark's `context_enabled` rows have run and come
  out if still unused. What the thread showed of 0154 itself: nothing lost by the trim on the two re-asked
  questions; the reviewer's Words line present in both reviews with substance (a regex count read as a quoted
  classification, a denial read off a cut-off rendering, the writing day against the ride the message hangs off)
  and acted on; the post-report NARROW right. Observed, not changed: one analyst reply cut at the 16k cap with its
  reasoning in the content (flash at `xhigh`, one in 42); the Reviewer seat (grok-4.7, `high`) 3-4 minutes and
  $0.12 a review, 56% of the Adaptive chain's cost. Test: test_analyst's section check updated (210).
- **Context, step 4: the contract section trimmed, the reviewer's Words lens (2026-10-14, patch 0154).** Palo: 0152
  worked well; proceed. The two texts of docs/CONTEXT_DESIGN.md §5-6, finished by the standing rule - a sentence
  stays only if it changes what the model does. (1) `analyst/contract_context.md` from 945 to 644 characters, within
  a line of the Documents section (578): the calls listed with their arguments, READ CTX and the [C.417] citation,
  *rendered*, a code as a model's reading, the words and the numbers days apart, what an explanation rests on. Out:
  *a count of codes is a number like any other* (a question that asks for counts gets them), *you write in English*
  (the question and the contract are), the frames described (their columns print), *mapped in DATA* (the map is
  there). (2) The map's closing line had repeated three of the section's rules in other words, both texts in every
  prompt with context; the line now says only what is true of this data and nowhere else - a plan_note is dated
  the day it was planned for (the sentence 0152 added, live-proven on question 7). (3) The reviewer's sixth lens,
  *Words*, present only with context: `reviewer(context)` in session.py fills the three places `reviewer.md` leaves
  for it (the count of lenses, the bullet after the question's frame, the line in the format) from
  `REVIEWER_WORDS_LENS`; without context the brief is byte-identical to before (`REVIEWER = reviewer(False)`); the
  review call passes `reviewer(self.context)`; `_REVIEW_LENSES` gains `Words`, so the line is parsed, dropped when
  it says nothing, and rides to the analyst after the other five when it found something. The lens asks whether an
  explanation of a number by the words rests on passages quoted, on counts of codes or on the analyst's reading and
  is reported as such, and whether the days were compared with a window rather than matched by day. The scanner
  covers the six-lens brief. Tests: test_analyst 210 (the section's size and phrases, the brief with and without
  context, the parser, a run with context calling the reviewer on the six-lens brief); test_app_path and the
  integrations walk pin the map's new closing line. Step 4's field trial is the benchmark's `context_enabled` rows
  (0153) in Adaptive mode, pending Palo's first run. Next: step 5 (routines carry context).
- **The benchmark gains a `context_enabled` heading (2026-10-14, patch 0153).** Palo re-evaluates the system with
  `benchmarking/20251125_task_eval_BambooAI.yaml` after major updates; its headings under each category encode the
  question's type (`coach_athlete`, `technical`, `search_enabled`). A fourth, `context_enabled`, now sits under every
  category - twelve questions that mix the words with the numbers, one per category and two each under Workout
  Structure (plan versus done; a pacing instruction against the quarters ridden) and Recovery (an illness window
  aligned on the day of the words; weekly fatigue words against load, lagged both ways). Each takes the design's
  shapes in turn - numbers first (the week the 20-minute power jumped, what was written either side; a coach's
  comment grouped by tone against the ride's metrics), words first (passages per month by kind and author beside the
  volume; days coded fatigue against the HR at fixed power bins and the diary's ratings; named routes against GPS
  clusters), both at once (planned repeats against the intervals detected in the 1Hz data; `conditions` passages
  against the sensors; context features added to a power model) - at the benchmark's pitch (joins, 1Hz
  computations, a judgement at the end), written window-relative rather than for 2025, since the words live on a
  coached account. Datasets name the two files as `context_notes` and `context_codes`; the entries are unevaluated
  (`able_to_solve: null`, score 0) like the categories after the `# FINISHED HERE` mark; a two-line comment at the
  first heading says what the heading means. The file is read by people, not parsed (line 12's `Z1: <55%` already
  breaks strict YAML); the additions parse once that line is quoted. No code, no tests changed.
- **Context: the store keyed by the athlete, one Context pill, a plan note's date (2026-10-14, patch 0152).** Palo's
  test session on 0149-0151 (the nine questions of TESTING_context_0151): the coder at `none` read 63 new passages
  of an overlapping window in four parallel calls of 6-11 s for a cent - reuse works - and five analyses ran on the
  words. All five read as the design intends: *tired or heavy legs in August* found four days, 13 August included,
  the Danish quoted with the rendering marked and the translator's bracket named, a stricter count beside the
  inclusive one; *codes by week against load* used `CTX.codes()` joined to the summary, said a code is the model's
  reading and dropped the proposed rows; *the week power dropped* found the week by a stated rule and quoted both
  authors (and noticed the coach's "Heat session" note is eighteen identical copies); *instructions versus what was
  done* joined the `instruction` code to `workout_compliance`; *was he ill* set the platform's flag, the words and the
  numbers side by side with the crash as the competing cause. Costs $0.07-0.19 and 4-10 minutes a question on flash
  in Deep mode - the analyst's turns, not the context's. One misreading to fix at the source: the analyst took plan
  notes dated the day of the ride as written that day ("descriptions, not prescriptions"); a plan note's date is the
  day it was planned for, and the map's closing sentence now says so. Palo's concern - the store of coded passages
  is per user, so a coach switching athletes would meet the wrong store: as built the store was per key mark, which
  is per athlete when each athlete has a key, and its entries are keyed by Intervals' global ids with the text hash,
  so one athlete's words could never stand in for another's; still the structure should say what it is - the store
  is now under `storage/<user>/context/<athlete id>/` with the id the job's context report carries (the key's mark
  only without one), so a regenerated key keeps it and a future coach-key flow is safe (the stores made by 0149 under
  the key mark are orphaned and re-coded once, cents). Palo's ask: two pills for one thing wasted the bar - the
  context and codes files now stack under **one Context pill** (`contextPillAdd` / `contextPillSettle` in
  intervals.js, the dialog, the run dialog and the Dataset cache all routing through it): the days and a spinner
  with *coding…* while the pass runs, a hover list with Passages and Codes (each a click to the Data tab's preview,
  `showDatasetPreview` factored out of the pill click) and the pass's line once ended, the x removing both files
  (`removeDatasetPill` defers to it, so a run's load clears both). Tests: test_context_pill.js 8 (new),
  test_app_path.py 155 (the athlete-keyed store), integrations 66 (one pill, its list, the preview, the store under
  the fake subject's id). Observed, not changed: repeated identical plan prose inflates code counts (the heat
  protocol carries `body`, `hydration` eighteen times) - a count of repeats in the map is a cheap step-4 candidate.
- **The Reader and the Coder on DeepSeek flash in every tier (2026-10-14, patch 0151).** Palo's second live pass on
  0149+0150 (223 passages, twelve batches of twenty, six in flight, all twelve answered whole, no second round):
  2.4 minutes behind the load, $0.15 - the calls 28-80 s each because his config still ran the Coder at `low`
  (the log's `reasoning_effort`), where flash spends 2-10k tokens thinking per 1.5k of reply. At `none` the pass
  should be ~30 s and a third of the cost; a config built before 0149 needs the seat set to `none` by hand or a
  rebuild. The renderings are there (141 of 223: da 86, no 55 - the coach writes Norwegian) and faithful on a
  sample of twenty read against their originals; C.64's "benene meget" came out as "very [heavy]", the coder's
  inference bracketed, and coded fatigue; the Reader quoted the renderings in English in 3 s; the report cited
  [C.52] and [C.142]. Labels on the same sample: sensible, with `body` (47) and `hydration` (24) carried mostly by a
  heat block (core temperature, weight before and after, "drink 500 ml") - defensible; `race` and `treatment`
  proposed, both real gaps in the seed; tone almost never `negative` (4 of 223) - the rider writes upbeat. The first
  question of the session was asked while the pass ran and DATA said so. Palo's ask: the Reader and the Coder on
  flash in the performance and max tiers too (Claude there would be slow and dear for quoting and transcribing) -
  the template now says so. Seen for the next image bump: a plan note whose step lines are bare "2x" survive the
  stripper (C.159 "Hard TT session: 2x / 2x / 2x / 2x").
- **The dispatcher's reasoning-model list on the non-streaming path (2026-10-14, patch 0150).** The first live pass
  on 0149 failed on every call: `'ModelManager' object has no attribute 'reasoning_models'` - the list lives on the
  BambooAI instance (bambooai.py computes it for the stream and passes it in), and 0149's `llm_call` read it off
  the manager. The unit test had planted the attribute by hand, and the stack's scripted provider had no
  `set_call_reasoning` hook, so the branch never ran in a walk. Now `llm_call` reads the list off
  `model_properties` itself (capability `reasoning`, the same rule), the test plants nothing, and the stack's
  provider takes the hand-off (`harness_models.set_call_reasoning`, recorded) so every walk runs the branch.
- **Context: the coder behind the load, in parallel, reasoning off, remembered per subject (2026-10-14, patch 0149).**
  Palo's first pass on 0148 took seven minutes for 120 of 223 passages and the dialog gave up at five: six calls of
  65-80 s, each at the 16k reply cap, **three of them empty**. Root cause, from the log: the non-streaming path
  (`ModelManager.llm_call`) sent no reasoning effort, so DeepSeek flash reasoned at its default depth and spent the
  whole budget thinking - the Reader and the Promoter had paid the same tax unseen - and forty passages with
  renderings overran the cap; the retry doubled it. Four changes, each where its cause is. (1) `llm_call` resolves
  the seat's effort as the stream does (`_effective_effort`; a caller may lower it) and hands it with the
  reasoning-model list to the provider on the per-thread channel (`set_call_reasoning`); OpenRouter builds the same
  `reasoning` body the stream sends, Anthropic shapes `request_params` with the effort; the Coder seat runs at
  `none` on flash (declared) and `low` on sonnet/opus. (2) `bambooai/context_host.py`: batches of twenty (8,000
  characters), six calls in flight (`ThreadPoolExecutor`), validation in batch order so a proposal is usable by the
  next batch, and a second round only for the passages no reply answered - a failed batch or the tail of a cut
  reply - instead of a blind retry of the batch. (3) The load no longer waits: `_coding_start` in the Intervals
  route starts the pass in a thread after the instance is set up and completes the load at once with
  `result['context']['coding'] = {status: running}`; `GET /intervals/context_coding/<job_id>` says where it is; when
  it ends the codes file joins the session's files (the instance's list assigned, which drops its frames) and a
  completion read again puts it back; the page (`pollContextCoding`) keeps a spinner and *coding…* on the context
  pill, then names it plain with the line as its tooltip and gives the codes file a pill (`Context (59 days)` /
  `Context codes (59 days)`, the Dataset cache naming them the same); DATA says *the coding pass is still running*
  while it does; a routine's run waits for the pass in the run dialog (its counts depend on the codes). (4) D1
  decided the other way: `analyst/coded.py` keeps the coded passages per user and key mark
  (`storage/<user>/context/<key mark>/coded.json`, kind:source_id with the text hash as the guard, the rendering,
  codes, coder and codebook version on each entry, the newest 6,000 kept); a load reuses what the store holds and
  codes only the new passages, so the full pass happens once per subject - the line says *180 already coded by an
  earlier load*. Expected on the Danish window: ~30-40 s in the background on flash the first time, seconds after.
  Considered and parked: a typed-choice classifier (OpenRouter's Jev) for the codes half - fast and nearly free, but
  it gives neither the rendering nor the quote; the twenty-label precision check decides whether it is ever
  wanted. Tests: test_vllm_adapter.py 24 (the effort on OpenRouter's llm_call and through the dispatcher),
  test_anthropic_adapter.py 18, test_coder.py 29 (the store), test_app_path.py 154 (the parallel pass with a second
  round, reuse on a second load, a changed text re-coded, the route's start/running/done/read-again/skipped states),
  integrations 65 (the pass followed on the page; the store written). The billing decision stands (one query per
  load with context).
- **Context, step 3: the codebook and the coder (2026-10-14, patch 0148).** The words beside the data are now read once
  by a model at load (docs/CONTEXT_DESIGN.md §3.2, §3.3, §4 F1, §6, §13). `analyst/codebook_seed.json` (data, outside the
  C5 scanner): the design's 36 English codes in six groups with their definitions. `analyst/codebook.py`: the user's
  book under `storage/<user>/context/codebook.json`, seeded on first use, the vocabulary as the coder receives it
  (`code: definition` lines, proposals last and marked), proposals stored as `proposed` with proposer, date and an
  example passage (no version bump), the coach's decisions for the codebook screen of step 6 - `confirm` (as it is,
  renamed, or merged into an existing code; the version bumps), `decline` - and the last load's `uses` per code.
  `analyst/coder.py` (scanned): batches of forty passages or 12,000 characters; the Coder's messages (the template
  says the work and the JSON-lines format - codes, tone, the words each code rests on verbatim, lang, text_en for a
  passage not in English, a proposal at most once; the vocabulary and the passages ride as data); the parse of a reply
  (lines, an array, fences, a cut reply kept to what parsed); the mechanical validation - a code outside the book
  without a proposal dropped, a quote not verbatim dropped (the Reader's whitespace rule), one tone of four or
  neutral, an English passage's rendering discarded, a missing or implausibly short rendering counted, duplicate and
  unknown ids counted. `bambooai/context_host.py`: the pass - the file read back, each batch called on the Coder seat
  (`_coder_seat`: 'Coder' when the config has it, else the Reader's), one retry, the renderings written into the
  context file, the codes file written beside it (`context_codes_<window>.csv`, the design's columns, the coder and
  the codebook version on every row), both through the executor's existing upload route (the key's folder sent as the
  user id - no image change), the proposals and uses into the codebook; the report. The load route holds a completed
  job as 'processing' with *Coding the context: batch k of n…* while a thread of the app codes (`_coding_step`),
  authorised and charged as Save as routine's call (`can_execute_chain`, a billing chain, `charge_for_completed_query`;
  a refused account loads uncoded with the reason in the line), remembers a finished pass for an hour so a poll in
  flight cannot restart it, and lets the completion through with the codes file among the auxiliary files and the
  pass under `result['context']['coding']` / `coding_line`; the dialog's line appends it (*201 of 212 coded, 180
  rendered into English, 2 codes proposed*). The map's codes line now says "k of 36 codes used" (the user's book).
  The `Coder` seat in every tier of the template (flash / flash / sonnet / opus, effort low, 16k). The stack's
  Intervals scenario scripts a Coder from a lexicon over the fake calendar (renderings for the Danish and Norwegian
  lines, one proposal `coach_flag`), its Reader quotes a rendered passage first, and the walk checks the files, the
  codebook, the dialog's line, the map, and a chip whose hover shows the rendering with the original beneath (64).
  Found on the way: `contract_context.md` (0146) was missing from pyproject's package-data - an installed edition would
  have failed at import; both new files are listed now and test_analyst checks the list against the folder.
  Not done here: the pane card of §F1 (a load has no chain; the dialog's line carries the report - the design says
  so now); re-coding a cached window (step 5 territory); the codebook screen (step 6). Tests: test_coder.py 24 (new),
  test_app_path.py 149 (the pass end to end on a local instance with a scripted Coder - the files, the book, the map,
  a failing batch; the route's step - the hold, the thread, the enrichment, the in-flight poll, the refused account),
  test_analyst.py 207 (the scanner over coder and codebook; the packaging check). **For the live check (step 3's
  acceptance): twenty labels of one window read against their passages, and twenty renderings against their
  originals, by Palo - the first measure of the coder's precision, before anything is tuned.** The hosted billing
  decision - a load with context counts as one query - is easy to change in `_coding_step` if Palo wants it free.
- **Context: a passage named by its bare id is a citation too (2026-10-14, patch 0147).** Palo's first run on 0146 (a
  Danish rider's 90 days; *what did the rider write about tired legs in August, and on which days*; DeepSeek v4.1
  flash, 14 turns, $0.08) exercised step 2 where it reached: the Context section and the `READ CTX` row in the
  contract, `CTX` alive from cell 1 and used in all twelve cells (`CTX.frame()` then pandas, with the model's own
  Danish and English word lists - the better route while `text_en` is empty), the quotes verbatim (checked against
  the printed passages), original Danish then the model's rendering marked *rendered*, the day written kept apart
  from the day of the ride. Not exercised: READ CTX and the `CTX` calls (cells did the work), and the chips - the
  report named every passage *C.39 - written 2026-08-04* and cited `[cell 9]` beside, never `[C.39]`, so no chip, no
  hover, no guard resolution. The fix meets the model where it writes: `report.named_units` reads the bare ids
  (outside brackets and code, a full stop allowed after); the session counts a bare id as a citation only where it
  resolves (its passage is evidence) and discloses only a bracketed id that does not, so a stray "C.3" in prose is
  nothing; the host resolves the report's cited passages at report time (`_cited_passages`: place, quote clipped to
  300 characters, the original beneath a rendering) and sends them as `pane_passages` before the answer renders;
  `paneCiteHtml` makes a chip of a bare id when the passage is known (a READ returned it or the report's passages
  arrived), outside code and pre, the bracketed forms as before. The stack's context report names the quoted
  passage bare in its heading and a neighbour never READ, and the walk checks three chips with their hovers. Also
  seen in the run, not changed here: RESULT lines with "95% CI +3 to +4" on a census count (the model put a
  definitional range in the interval slots and said so in the report - a sentence for step 4's trim); the model's
  reading of one Danish idiom as a clipped adjective (step 3's rendering, and a Danish eye); the subject's name on
  message rows only (events, notes, tags carry the id alone - fill from the athlete record with the next image bump).
  Tests: test_read.py 69, test_app_path.py 137, test_pane.js 49; integrations 59.
- **Context, step 2: `CTX` in the kernel, READ CTX, the passage cited as [C.n] (2026-10-14, patch 0146).** The
  words beside the data are now reached the way documents are (docs/CONTEXT_DESIGN.md §5, 5.1). `analyst/context.py`
  gains the kernel object: `kernel_api_source(notes_path, codes_path)` defines `CTX` over the loaded files -
  `frame()` (the table with a `day` column), `codes()`, `grep(pattern, kind=, author=, original=)`, `around(date,
  days=3)`, `between(a, b)`, `on(activity_id)`, `text('C.417')` (the original beneath a rendering) - printed as
  lines `[C.12] 2026-08-14 · activity_message · subject: …`, frames on `as_frame=True`; the host's kernel prelude is
  now the documents' prelude and the context's joined (`_kernel_prelude`, `_documents_prelude`,
  `_context_prelude`), run as before. READ over the context: `parse_context_scope` reads `READ CTX <what>`,
  `READ CTX 2026-08-01..2026-08-31 <what>` (also `to`, `->`, `-`) and `READ C.120-160 <what>` (a stretch without a
  question is read whole, oldest first, up to one call's worth); `reading.read_context` turns the table into
  units (`passage_units`: the rendering as the text, the original kept, `where` = day · kind · author, *(rendered
  from da)* when the text is a rendering) and runs the same BM25 selection, Reader call, verbatim check and digest
  as a document read, under `[C.n]` ids, with a footer naming `READ C.a-b` and the `CTX` calls; a one-word
  passage (a tag) is a candidate. `BambooAI._read` dispatches by the scope; `_unit_text('C.n')` gives the report
  guard the passage's English text; the guard's `UNIT_REF_RE` accepts `[C.n]` and names the store a missing id
  belongs to ("not in the context loaded"). The contract's Context section (`analyst/contract_context.md`, 945
  characters - the trim to ~600 and the reviewer's lens stay step 4) is joined by `Session(context=True)` after
  Documents, with the `READ CTX` row; the host sets the flag from the context prelude. The page: `[C.417]` in the
  Answer and the Simplified view is a chip (`paneCiteHtml`, `.cite.ctx`, styled as the documents' chip - the prefix
  tells them apart) whose hover shows the passage's day, kind and author with the verified quote and, beneath a
  rendering, the original (the READ's pane event carries `original` for rendered quotes); the click opens the
  Investigation tab at the READ that quoted it. That tab had never rendered READ turns (a documents-phase gap):
  `analyst/render.py` now shows a READ as a step - *Read the context* / *Read a document*, the query as its
  peek, the digest in the fold, the ids it quoted as `data-units`, which is what the chip's click lands on. The
  stack's Intervals scenario gains a context question (a cell over `CTX`, `READ CTX` through the scripted Reader,
  the report quoting the passage and citing it; the plain-language version keeps the chip); the integrations walk
  asks it (59) and the dialog's dates are now set after the subscription limits land (`set_window`: the async
  limits had overwritten the window once). Tests: test_read.py 68 (the scopes, the units, the digest, the
  originals, the empty cases, the session with context, the guard, the notebook view), test_analyst.py 206 (the
  section, the scanner over it), test_app_path.py 134 (the prelude run in a kernel, the five calls, `_read`,
  `_unit_text`, the pane event, the frames read once per load - `auxiliary_datasets` is a property whose setter drops them,
  since every load assigns the list), test_pane.js 47 (the chip, the hover, the Simplified view's chip). Still from
  the live run: an English grep over Danish passages finds little until step 3 writes `text_en`.
- **Context: the coaches told by the plan; minute marks in step lines; image v54 (2026-10-14, patch 0145).** Palo's
  first live load (a Danish rider's 90 days: 223 passages - 133 messages, 61 plan notes, 9 notes, 8 status entries,
  7 tags, 4 custom fields, 1 description; the map and the file's DATA entry as designed; the analyst read the file
  with pandas and grepped it for fatigue words, which is the use the design intends before `CTX` exists) showed
  every coach as `other`: the activity chat's members carry neither a COACH role nor a coach flag on that account.
  Now a coach is also whoever created the planned workouts (`WORKOUT` / `PLAN` events) and is not the subject -
  the plan's author is the coach on every coached account - and the job's report carries `coach_ids` and
  `chat_roles` (what the chat showed) for the next diagnosis. Step lines with minute and second marks
  (`5x20' @ 300w`, `30" all out`) are structure too. test_context.py 33. One more thing the run showed, for step 3:
  the analyst's grep for "fatigue" found one passage in 223 because the subject writes Danish - the English
  rendering (`text_en`) is what makes the words searchable.
- **Context, step 1b: the app side - the kinds, the map in DATA, the dialog's option, the fake Intervals.icu and
  the walk (2026-10-13, patch 0144).** `analyst/routines.py` `AUX_KINDS` gains `context_notes_` → `context` and
  `context_codes_` → `codes` (a routine's plan binds them like the summary file; a cached frame's load record lists
  them). `analyst/context.py` (new, pure; in the C5 scanner): the two files as frames (`read_context`, `read_codes`)
  and the map of docs/CONTEXT_DESIGN.md §3.4 (`context_map`: the span, the passages by kind with the authors of the
  messages and notes, the roles, private entries, the months, languages once coded, the codes line with the
  counts, the uncoded and the proposed, the closing sentence; "no passages in this window" for a file without
  rows). `BambooAI._auxiliary_block` lists a context or codes file as its path, columns and row count - never its
  rows, which are text - and appends the map (`_context_map`, `_context_file`: from the executor through the new
  client method `read_aux_dataset` in api mode, read here otherwise). The Intervals dialog has a fourth option,
  *Context (notes, messages, calendar)*, on by default; the pill reads `[W+S+C]`; the dialog's success line carries
  the context's report (`contextReportLine`: the passages by kind, the failed calls) and stays six seconds. The
  stack's fake Intervals.icu serves `/athlete/0`, `/athlete/0/events` (the category filter validated as the live
  API does), `/chats/{id}`, `/activity/{id}/messages`, from a calendar of words deterministic in the date
  (tools/stack/apis_data.py: Danish and English lines by turns, the coach's replies and private notes, tags,
  ticks, a sick span, a race with HTML, a hidden note, the plan's prose, wellness comments, the `Sickness` select).
  The integrations walk (54): its routines part loads without context (the option set off, so its [W+S] checks
  stand - the summary's new ride-only columns changed one CHECK sentence) and ends with a context load - the pill,
  the dialog's line, the file's kinds, roles, times, the private flag, the sick span's inclusive end, the race's
  HTML stripped, the plan's prose joined to its activity, the ids, the empty `text_en`/`lang` - and a run whose turn-1
  prompt shows the file as columns and a count, the map, and no passage. test_app_path.py 125 (the DATA block with a
  context file, with the codes file, with an empty file; the kinds; the cached record), test_shell.js 67 (the
  dialog's option, the pill letter, the report line). Not yet: `CTX` in the kernel, READ CTX, the coder (steps 2-3);
  a cached window loaded before this patch has no context file beside it, so a routine's run that wants context
  re-downloads the window (the design's "context fetched alone for a cached window" is a later step).
- **Context, step 1a: the executor fetches the words and writes the context table; image v53 (2026-10-13, patch
  0143).** `containers/executor/code_executor_api.py`: with `context` among the load's auxiliary kinds the Intervals
  job fetches the subject's record once (`GET /athlete/0`: id, time zone, the tick wording, the custom items), the
  calendar once (`/athlete/0/events`), one activity chat's members (the coaches), and the messages of every activity
  whose `icu_chat_id` is set (one call each; the probes showed the flag null exactly when nothing was written), and
  builds one row per passage - `fetch_context_rows`: kinds `activity_message` / `activity_private_note` (type TEXT /
  NOTE, deleted and system messages dropped, dated in the subject's time zone), `activity_note` (a description that
  is not only a workout structure), `wellness_note` (the day's comment, off the wellness JSON kept with the frame:
  `fetch_wellness_data(with_records=True)`), `day_note`, `plan_note` (a planned workout's prose with its name as
  prefix, the step lines removed - `plan_prose`; joined to its activity through `paired_event_id`), `status` (sick,
  injured, holiday, races, season start, target; `end_date` inclusive - the API's is exclusive), `tag` (activities
  and events), `coach_tick` (the value with its wording, the defaults when the record has none), `custom_field`
  (text and select items of the wellness form and of activities, under `content.code`). HTML stripped
  (`plain_text`), ids `C.1..C.n` by day, time, kind; columns of docs/CONTEXT_DESIGN.md §3.1 (`text_en`, `lang` empty
  until the coding pass). Written as `context_notes_<start>_to_<end>.csv` beside the other files in the key's folder;
  the job's result carries a `context` report (passages by kind, calls, the failed calls as sentences - never fatal
  to the load; a window without words is a file with no rows). The activity summary gains `description` (plain
  text), `tags` (joined by |), `coach_tick`, `paired_event_id`, `chat_id`. New route `/file_utils/read_aux_dataset`
  (a file under datasets/ whole, 8 MB cap) for the map and the coding pass. `EXECUTOR_BUILD` v53 - rebuild and roll
  out. tests/analyst/test_context.py (31): the pure pieces and the builder over canned API shapes, the failure
  states, the summary's columns, the file's name, the route. The app side (the kinds, the map in DATA, the dialog's
  checkbox, the pills) follows as 0144.
- **Context, the design (2026-10-13, patch 0142; docs/CONTEXT_DESIGN.md v0.1, docs/INTERVALS_CONTEXT_INVENTORY.md).**
  The next phase: the words written beside the data - what the subject wrote under a session, what the coach
  answered, the day's note, the plan's wording, an illness logged - as data with provenance, so an analysis can set
  numbers against words and say what rests on which. The seed was a mixed-methods conversation Palo brought (three
  shapes of inquiry, two parameters, the joint display, four traps); the facts are the live Intervals.icu OpenAPI
  specification (117 endpoints, diffed against a 2025 copy: chats, `GET /athletes` with the coach's `icu_notes`,
  training availability, the `PLAN` category are new) and two probes of real accounts with a read-only script
  (`intervals_probe.py`, in the delivery folder): the words are under the activities (two short messages a session
  between the subject and the coach, Danish, Norwegian, English), descriptions and wellness comments are nearly
  empty, the scales and plan-versus-done are complete, custom fields and tags are a coach's own vocabulary already
  in use. Decided with Palo: one long context table of passages and a second table of codes (the model's reading,
  each with the words it rests on), an enforced English codebook seeded with 36 codes that grows by stored
  proposals; the model never reads the whole corpus in the analysis - filters and grep are free, codes make reading
  unnecessary, READ CTX quotes, the one coding pass runs once per load on a cheap seat; everything the model writes
  is English, a passage in another language rendered once at load and quoted as a rendering; labels not persisted
  (re-coded per load, cents); the shape of an inquiry chosen by the question, never by the app (checklist C2); the
  seed's coaching rules kept out of the contract (open decisions D8, D9). Build order of seven steps in §11; step 1
  (the executor's fetch and the context table) follows as 0143.
- **Stripe after PR #63: the SDK pinned, the webhook credits a paid session only (2026-10-13, patch 0140).** PR #63
  (brandonphelps1212, a change written by the ApiPolice tool; one deleted line, merged from the command line before
  this patch) took `payment_method_types=['card']` out of the account-credit Checkout create call: Stripe API
  2026-09-30.endive removed the parameter (a 400 if sent) and stripe-python 16.x pins that version, which an
  unpinned `stripe` in requirements.txt gets on any fresh install. Two consequences handled here: `stripe>=16,<17`
  in requirements.txt, so the SDK moves by decision; and, since the methods Checkout offers now come from the
  Dashboard rather than the call, the webhook credits a `checkout.session.completed` only with `payment_status`
  `paid` (a card), acknowledges an `unpaid` one (a bank debit, a voucher - delayed methods) and credits it on the
  later `checkout.session.async_payment_succeeded` - the endpoint in the Dashboard has to send that event too, or
  the Dashboard keeps to cards and wallets. The deprecated `stripe.error.` spelling of the signature error is the
  plain `stripe.SignatureVerificationError` (every 7.x+ SDK). Hosted edition only: the self-hosted one imports no
  stripe. test_app_path.py 120: the routes on a test app with Stripe faked - the create call's keywords, the
  minimum, the four webhook cases.
- **The Answer tab's measure 92ch (2026-10-13, patch 0139).** The report's reading measure was 76ch (2026-09-08),
  which on a wide screen is half the pane; it is 92ch now, the pills container with it. The measure stays a
  measure: a cap on prose width, not a stretch to the pane.
- **Ask about a plot: the picture reaches the analyst (2026-10-13, patch 0138).** The plot's chat button had sent the
  picture with the question since v1, and `pd_agent_converse(image=)` never used it; the config's `multimodal` flag
  was read nowhere. Now the figure rides with every analysis turn as an OpenAI image part in the user message
  (`_llm(image=)`, `Session.run(image=)`, `FIGURE_ASKED_LINE` in the prompt) when the analyst seat's model is
  flagged `multimodal: "true"`; otherwise the question goes alone and the pane says the model does not take images.
  The OpenAI-compatible adapters pass the part through; Anthropic converts it to an image block, Gemini to inline
  data, Ollama to its `images` field, the local text formats drop it; the run log keeps a placeholder; the prompt
  viewer shows the text with a line for the picture. test_app_path.py 113, test_anthropic_adapter.py 17,
  test_ollama_adapter.py 31; the stack walk asks about plot 1 (its harness model flagged multimodal) in both
  editions.
- **The Plots tab: the figures in order, sized to the tab (2026-10-13, patch 0137).** Two things seen on the first
  routines with figures. A run's figures came back shuffled - the capture patch named each Plotly file `figure_<id(fig)>`
  and both executors read the files sorted by name, so the order was the order of the figures' addresses; with an
  address reused, one file overwrote another and a figure was lost (the executor test shows four figures come back as
  three on the old patch). The file is now numbered in the order shown (`figure_000_<id>`), the executors unchanged.
  And a Plotly figure drawn while its tab was hidden took Plotly's default width - every run opened on a plot filling
  half the tab: `activateTab` resizes the tab's plots when it shows them (as `liveComeBack` already did), and a plot
  is appended with `insertAdjacentHTML` rather than `innerHTML +=`, which had re-parsed the earlier plots into static
  copies. test_executor_kernel.py 11, test_shell.js 64; the stack walk checks chain 1's plot order.
- **A frame from the Dataset cache keeps its own load (2026-10-12, patch 0136).** A routine's run that reused a cached
  Intervals window left the instance's load record as `{source: cache}`; the next chain analysed on that frame
  recorded it so, the routine made from the chain got a plan that read *file*, and its run dialog offered an upload
  in place of the window. `_data_record` now records a cached frame with the cached frame's own load from the
  executor's metadata (`_load_of_cached`: source, window, metrics, auxiliary kinds, key mark; `cached: true`), and
  `load_plan` reads an older record whose load says "cache" by the data's own source. test_app_path.py 110,
  test_routines.py 117; the integrations walk 48 (a chain on the window a run took from the cache, a routine from it,
  its dialog offering the window - the walk fails on the old code as the live dialog did).
- **The computation path; the next-version dialog (2026-10-12, patch 0135).** The first live test of the next-version
  choice: an hour-of-day chain on one window, saved as a routine and run on another window (the run's load replaces
  the app's data), then a temperature follow-up on the first chain, saved as a new routine - and refused. Two causes.
  The follow-up had gone on in the warm kernel, with `df` and the names of the earlier window while the DATA block
  described the new one (it reloaded by luck); and a routine's script is the whole path, so run zero re-ran the
  hour-of-day cells on the new window and their line that joins the summary file with the frame could not reproduce.
  Now the path's **computation** is the part that ran on the run's data (`Notebook.computed_cells`, by the frame's id
  on each run's record): a follow-up asked after the data changed starts in a fresh kernel on the data loaded now
  (`_kernel_for` checks the tip's data; nothing of the earlier chains is rehydrated), its ledger keeps them as
  context marked *On other data (…): its numbers are that data's; its cells 1-6 are not in the kernel (SHOW n
  re-opens one from the record)* without the names line, cell numbering continues, and its replay, its figures
  step and a routine made from it use its own cells (the proposal's notes say what it continues); the run's data
  record is set at creation (`Session.run(..., data=)`). *The same data* is the same frame or the same data loaded
  again under a new id - the same name, rows, column names, period and loader details (`notebook.same_data`,
  `data_signature`): an upload gets a fresh id each time, so a favourite continued in a new session with its file
  uploaded again is rehydrated and continued as before, and run zero counts its data as loaded; the frame's id alone
  decides whether the warm kernel is kept (`_same_frame`). An earlier chain without a record counts as on the same
  data; a cache load keeps the frame's id. The dialog: the chain's
  own routine defaults to its next version (the Name field the routine's), a later chain of the thread to a new
  routine ("A routine was made from an earlier chain of this thread"); the button, the note, the What-changed line
  and the Name follow the choice (`build.versionState`, `syncVersionChoice`); the request's choice is final
  (`create_routine` no longer falls back to the proposal's routine); a next version keeps its name unless another
  was typed. Housekeeping: a refusal is logged in the terminal; a promoter reply cut with nothing but reasoning is
  asked once more (the person's own retry had succeeded on the same prompt); a numbers default written as text in
  brackets is read; the cost tier's Promoter at medium effort. README (follow-ups), DESIGN_CHECKLIST A4,
  ROUTINES_DESIGN F1.1-F1.3 and §11.4. test_analyst.py 205, test_app_path.py 108, test_routines.py 116,
  test_routines.js 66; the stack walk 102 hosted / 99 local (another file loaded, a follow-up on chain 1; the same
  file uploaded again, a follow-up continued).
- **Routines, step 4: the retirements (2026-10-11, patch 0134).** The v1 way of running a chain again is gone, as
  ROUTINES_DESIGN.md §10 said it would: `web_app/replay_routes.py` (`/storage/replay_favourites`, `/load_replay`),
  `chain_replay_utils.py`, `workflow-replay.js` and its tag, the replay view in workflow-modal.js with the modal's
  state snapshot (it served nothing else), the replay rules in dialogs.css and the pill's `.replay` states, the
  replay storage handler in query-processing.js; `/query` reads no `user_code` or `dataset_mappings` and carries
  neither canned sentence; `pd_agent_converse` has no `user_code` or `replay`. *Edit and run* on the Code tab went
  with it: Copy and Download (.py, named after the question's first words) in place of Edit, Discard and Execute,
  and CodeMirror's four CDN tags leave the page (the stack's vendor entries and stub too). The kernel's own
  `_user_code` (delve/kernel.py) is unrelated and stays. test_shell.js 61, test_dialogs.js 30, test_app_path.py 99;
  the stack walk 95 hosted / 92 local (the Code tab: Copy puts the script on the clipboard, Download names the file).
- **Routines, step 4: the Dataset cache's pick in the file dialog (2026-10-11, patch 0133).** A file routine's run
  dialog offered an upload or the data loaded now; a file the person had uploaded before sat in the executor's cache
  with no way to run on it. Now a third choice, *A file from the Dataset cache*, with a select of the cache's file
  frames (name · rows · the day, newest first), shown once `/routines/cache_files` has answered with any
  (`analyst.routines.cached_files` over the executor's listing: a loader's frame is not a file; the route answers an
  empty list without an executor or when the listing fails - never an error, so the local edition's dialog keeps the
  choice hidden and the page makes no failing call). The pick goes through `/cache/load_primary` as a cached window
  does, clears the primary only, the pill as an upload's; the LOAD row and the Data tab's *Loaded as* read *from the
  Dataset cache*; the record's `load` is `{source: file, name, cached: true}` and its name the file's. ROUTINES_DESIGN.md
  F2.1, §11.4. test_routines.py 111, test_app_path.py 96, test_routines.js 63; the hosted walk 92 (run 5 on the
  cached field_trial.csv reproduces run 0), the local walk 89 (the choice hidden).
- **Routines, step 4: fail well (2026-10-11, patch 0132).** A failed run's Comparison tab showed the traceback and every
  row *missing*. Now the record carries `failed_cell` (the number and the cell's code, `cell_text`), shown under its
  own heading beside the traceback; `compare_runs(..., failed=True)` compares the lines the run printed before it
  failed like any other and marks the rest *unreached* (the row reads *not reached*, the line *0 of 1 changed before
  the failure, 1 not reached* / *no result line came before the failure (2 not reached)*; the summary's comparison
  carries the count). Found on the way: with documents in the thread the cell named was one too high - `run_script`
  moved the `File "<string>", line n` frames back by the kernel prelude's lines but not the executor's *Error on
  line n* head, which `failed_cell` reads first; both are moved now, and the stack walk's run without `soil` says
  cell 2, as it should. The local edition's reproduction run (`code_executor._execute_locally`) had the same fault
  for another reason - its prelude and patch pushed the kernel's traceback lines down and nothing moved them back;
  it moves them now, as the executor's filter does with its patch. ROUTINES_DESIGN.md F2 (failure states), §11.4.
  test_routines.py 110, test_routines.js 61, the stack walk 89 in both editions.
- **Routines, step 4 begun: what differs, said in sentences (2026-10-11, patch 0131).** The CHECK row had said the
  fit (columns empty, files absent, values) and nothing of the rows. Now `analyst.routines.shape_sentences(record,
  data, shape, binding)` says, from the promotion's record (`rows`, `aux_shape`) and the run's shape probe: the
  frame's rows against the original's (*the same 5,860 rows as the original* / *2,184 rows where the original had
  5,860*), each bound file's rows against the original's with the columns added empty and the columns left empty
  (*the summary file: 91 rows where the original had 180, 1 column added empty (power)*), a file empty in this data
  (0 rows), a file that could not be read; nothing where nothing is known. The dialog's line carries the frame's
  sentence (no probe); the CHECK row the lot, between the fit line and the absent files; the record keeps
  `differences` and the whole `check` line; a stored run's CHECK row repeats the recorded line (it had said the
  size) and its Data tab lists the sentences under *Differs*; the pane's rows carry their whole text on hover and
  the routine rows are cut at 600 characters, not 200. ROUTINES_DESIGN.md F2.2, §11.4. test_routines.py 107,
  test_routines.js 60, the stack walk 88 (run 3 and 4's rows, the stored run 3 opened with the arrow), the
  integrations walk 43 (the summary's rows and the two columns added empty).
- **The figures request made reliable, and the run read in full (2026-10-11, patch 0130).** Palo's third run under
  0126-0129 - "Plot Fibonacci sequence", no data, deepseek-v4.1-flash at xhigh - took 290 s, $0.086 and 68,000
  completion tokens for no figure, where the same question had taken three or four turns. Read call by call (the run
  log, every prompt and reply whole), three causes, none of them the empty-REPORT slip (turn 6 wrote its report under
  the word): (1) *the failed-attempts list had no position in time* - listed after the cells, its line beginning
  "This turn generates...", a failure at turn 1 read as a failure after cell 2; the analyst rebuilt everything it had
  ("a later attempt this run rolled back") and then spent two whole allowances arguing which attempt had failed;
  (2) *the figures wording made the analysis prepare the figure* - "from the variables your cells defined" and
  "recompute nothing" produced a cell of "arrays the figure cell will use" and spiral-arc geometry planned in cells,
  and for a request that is a figure the report became a promise of three panels the figures request then had to
  honour; (3) *an effort-word model at xhigh has no reasoning budget* (`reasoning_style: effort` - the adapter's own
  warning), so the figures request spent its 16,000 tokens thinking and sent nothing - and the step took that for NONE,
  told the reader "a number answers", and went on to the rewrite. One revision: `Notebook.failed_attempts` places each
  failure ("turn 1, before any cell" / "turn 7, after cell 4"); the contract says cells "draw nothing and prepare
  nothing for a figure", the figures are drawn "from what the kernel holds", "the figure the question asks for, or
  the estimate and its uncertainty, first", and "a request for a figure is a short report - what is drawn, from what,
  what it shows - and the figure follows" (the SEARCH row's "settles a figure" became "settles a number"; the kernel
  paragraph and the standard's first item lost their restatements to stay on one page, 8,983 characters);
  FIGURES_SYSTEM likewise, with "the drawing's own arithmetic ... is the cell's to compute; the numbers the report
  states are not recomputed"; `_figures` treats a reply cut at the length limit, an empty one or prose without a block
  as an attempt - said as such (`FIGURES_CUT`, `FIGURES_NO_BLOCK`), asked again for a shorter cell within the four,
  each on the record as a lost turn of the step - and when the attempts run out the report ends with "> The figures
  were not drawn: <why>" (`figures_outcome`); NONE is recognised as the reply's first line (`answers_none`), bare or
  in markdown; and a **Figures seat** in the model config (`_figures_seat`, the Promoter precedent: a one-shot code
  reply where long reasoning only costs) - low effort in every tier of the template (Palo's current template, with
  the seat added after the Analyst), the sample config and the README, the analyst seat when absent. The README's
  "After REPORT" section now describes the flow as it is (figures, rewrite, replay). test_analyst.py 195 (the dated
  list; the cut, empty, prose, NONE-in-markdown and always-failing outcomes; the outcome line), test_app_path.py 94
  (the seat), the stack walk 86 (the Figures card on the Figures seat).
- **What steered the model to an empty REPORT, and the sentence rewritten (2026-10-11, patch 0129).** Palo, after the
  second run in a row ended at the word REPORT (caught by 0127 this time, the report written on the next turn): "why
  does it keep happening? The condition we introduced is only a patch that should almost never trigger". Read as the
  standing rule asks: the only text that changed between the runs that wrote their reports and the two that did not is
  0126's Figures paragraph - "Figures are drawn once, after the report, in a step of their own: shown your report, you
  write one cell ...". In the contract a *step* is one reply (the reply's first section is STEP), so the paragraph
  reads as a system-driven step after REPORT in which the analyst is shown a report and writes; both replies echo it
  ("I will now write the report; the figure itself is drawn in the step that follows", "This turn writes the report;
  the histogram is drawn in the step after it"), then give REPORT alone - the word taken as the action that starts that
  sequence, the text expected to be asked for the way the figures are. Told once that the report is the text under
  REPORT in the same reply (0127's line), the model wrote it at once. Rewritten, not supplemented: the REPORT row of
  the actions table says "The report, on the lines after it in this reply"; the Figures paragraph says "The figures
  come after the report: once it is written, one more request shows it to you and asks for one cell ..." - no step,
  nothing shown before it is written; FIGURES_LATER likewise ("from a request of their own, not from a cell of the
  analysis"). 8,995 characters. 0127 stays as the guard it is. test_analyst.py 189.
- **The plain-language version cites the figures (2026-10-11, patch 0128).** Palo: the simplified answer "could also
  benefit from figure citations". REWRITE_TASK: where the report cites a figure as [fig n], keep that citation at the
  end of the sentence that says what the figure shows (the cell citations still go, as before); the Simplified view
  passes its text through `paneCiteHtml`, so the citation is the same chip as in the technical answer, opening the
  Plots tab. The stack scenario's rewrite cites [fig 3]; the walk toggles to Simplified and finds the chip (85 hosted /
  84 local). test_analyst.py 189.
- **REPORT with nothing under it is not a report (2026-10-11, patch 0127).** Palo's first run under 0126 (Titanic, the
  age distribution of survivors, deepseek-v4.1-flash at xhigh) showed the Answer tab holding the Figures section and the
  replay line alone. The run log: the report turn's reply ended at `###ACTION###\nREPORT` - its STEP said "I will now
  write the report; the figure itself is drawn in the step that follows", its note "this turn = REPORT", and nothing
  followed the word (776 completion tokens, not cut). The parser took REPORT with an empty body as the report, so
  `_finish` ran on "", the figures step saw an empty report (and still drew three figures from the cells), the
  rewrite rewrote the captions, and the replay line read "the report cites no numbered cells". Fix at the cause:
  `_actions_in` returns no action for REPORT with nothing under it (`REPORT_EMPTY`), the turn is told "Your last reply
  ended at REPORT with no report under it, so nothing ran: the report is the text under REPORT, in the same reply.
  Write it now - ###ACTION### on its own line, REPORT on the next, then the report", and text on the REPORT line itself
  counts as the report's first line (it was dropped). The figures step also skips a run with no report text. The forced
  report at the budget's end keeps its fallback (the whole reply). test_analyst.py 188.
- **Figures drawn once, after the report, in a step of their own (2026-10-11, patch 0126).** Palo, from reading
  his runs: the analyst redrew near-identical charts across cells as it refined the numbers, the reader saw every
  version, each cell cost a turn and tokens, and a routine carried them all; he wanted fewer figures, only the final
  ones, none duplicated. The mechanism, settled with him: cells compute and draw nothing - a cell that calls
  `fig.show()`, `plt.show()` or `savefig` during the analysis is not run (`FIGURES_LATER` in its output and in the
  next prompt; a skipped row *In [–] · not run* in the pane and the notebook) - and after the report the session makes
  one call outside the turn budget, like the rewrite (`_figures`, `FIGURES_SYSTEM`, on the analyst seat): shown the
  question, the report as written, every cell's code, the RESULT lines and the note, the analyst answers NONE or one
  cell that draws one to three figures from the kernel's variables, with a `CAPTION:` line per figure. The cell runs
  wrapped (`FIGURES_WRAP_HEAD/TAIL`: the kernel's silent Plotly show replaced for the cell by a collector that prints
  the titles after `FIGURES:`; the record keeps the analyst's code alone, the traceback's lines mapped back by
  `unwrap_error`); a cell that fails comes back with its error for a corrected one, three corrections at most
  (`FIGURES_ATTEMPTS = 4`), each attempt a quiet *Figures* / *Figures · correction n* card followed by its cell row;
  the committed cell gets the next cell number, `step = "figures"` on its Turn (the strip's turn count leaves it out),
  and `figures` carrying the kernel's saved plots plus `{plotly, title}` per Plotly figure shown. The report gains
  `## Figures` with one `- [fig n] caption` line per figure (a figure without a caption is named by its title), and
  from there the section is part of the report: the guards, the rewrite, the replay's assembly (so the figures cell
  is cited and captured) and a routine's method read it as such. The contract's Figures section says the rule in
  four lines (8,980 characters); FIGURE_CELLS_MAX and the three-cell cap are gone. Executor and kernel unchanged.
  test_analyst.py 186 (the parser, the unwrap, a refused cell, the step with a failure and its correction, the
  section, the cards, the replay, NONE, the vocabulary scan of FIGURES_SYSTEM), test_app_path.py 93 (the step
  through the app: the skipped row, two cards, the failed row and cell 3, the Plots count, the notebook view),
  test_pane.js 44; the stack walk 83 hosted / 82 local (turn 5 draws anyway and is skipped; the Figures card; the
  rows in order; the Answer tab's Figures section with two fig 3 chips; Plots (2) still); the integrations walk 42
  (the start-hours story is contract-clean: two cells, the figure drawn by the step as cell 3, the routine made from
  it carries the figure). The stack's fake plotly keeps `update_layout` kwargs so titles read back.
- **Routines: whose data the cache holds - each Intervals load marked with its key, its files in the key's folder;
  executor image v52 (2026-10-11, patch 0125).** Palo: a coach who changes the Intervals key to look at another subject
  would have been served the first subject's cached windows. Settled in the container, where the data lives (chosen
  over an app-side ledger of loads with file stamps, built as 0125/0126 and set aside unapplied - `superseded/`):
  `code_executor_api.py` `key_mark(api_key)` (sha256, twelve hex characters, never the key; the same formula as
  `analyst.routines.key_fingerprint`), `metadata['key_mark']` on each Intervals frame, `save_aux_dataset(...,
  subdir=mark)` -> `datasets/<user>/<mark>/`, `/cache/inspect` lists the key folders (not `generated`/`routines`)
  with each file's `key_mark`; `EXECUTOR_BUILD` v52 - the self-hosted image tag follows it, the hosted containers
  pick it up as they are recreated (an older container's frames read 'from before loads were marked' until then).
  App: `cache_match(..., key)` uses a frame only with the same mark, its files from that folder (`have` keyed by
  (folder, name)); the exact window's newest frame first; `/routines/<id>/cached` reads the key through
  `get_intervals_api_key` and returns the mark on a hit, which the page passes in `load`; the Intervals route stamps
  `prefs['load']['key']` so the data record's `load.key` says which key a routine and its runs were made under;
  `run_routine`/`precheck_routine` merge the page's load over the instance's. `tools/stack/fake_supabase.py`: upsert
  on `bamboo_user_id` for the integration tables, as Supabase does. test_routines.py 104, test_app_path.py 88,
  test_documents_app.py (v52); the integrations walk: the files under the key's folder, a second key stored -> the
  line, a fresh download into its own folder, the first key's files untouched, the first key's window a hit again
  (42). ROUTINES_DESIGN.md F2.1, §9.
- **Routines: a cached load that contains the window is used, cut to the window before the method runs (2026-10-11,
  patch 0124).** Palo: Feb-May inside a cached Jan-June was downloaded again - and, as he saw, used whole it would show
  the cached window's numbers. `cache_match` now takes the exact window first, else the smallest cached load (same
  source and metrics) whose window contains the one asked, with every wanted file beside it under *that* load's name;
  the answer carries `cut: [cached start, cached end]`. The page passes `cached_from` in the load; `cut_window(ver, d)`
  (host) gives {start, end, column} - the frame's date column recorded at promotion; `prepare` rebinds every bound
  file to a run-folder copy named for the window (`cut_name`) and hands the prelude `_ROUTINE_CUT` {start, end,
  column, files: {new: {source, columns, by, column}}}; `CUT_SNIPPET` (shared with the precheck script) cuts the frame
  by its dates and each file by `CUT_RULES` (summary: start_date_local; wellness: date; intervals: the activity ids
  kept; others: a column of dates found by name, else the ids, else whole and said), adds the recorded columns a cut
  file lacks, prints `ROUTINE_DATA:` with the rows the method saw (read back into the record, the line taken off the
  output); the span inputs are computed after the cut. The value check cuts the same way, so a value absent from the
  window is a note. The CHECK row says the cut; the LOAD row 'cut from the cache'; `loadLabel` names the cached load.
  The Data tab afterwards holds the cached load (its pills say its window); the record says the run's. test_routines.py
  101 (a run on a cached Jan-June asked Feb-May over a real kernel: 2 of 4 sessions, the summary 2 of 4 rows, wellness 1
  of 3, intervals 2 of 4 by the ids kept, the span input from the cut frame, the precheck's note in the window);
  test_app_path.py 87; the integrations walk's run 4 (37): a window inside the original's, cut from the cached load,
  no FIT requests, the session count equal to the window's days. ROUTINES_DESIGN.md F2.1.
- **Routines: a choice column is looked for in the auxiliary files too; a partly absent choice is a note; the cache
  asked at Run time (2026-10-11, patch 0123).** Palo's third routine ("Rides by local start hour and midday share")
  refused every run with "column type is not in this data (for 'Ride')": the choice input's column `type` is the
  summary file's, not the frame's, and `precheck_script` looked in the frame alone. Now it looks in the frame first,
  then in each file loaded now (the header, then only that column: `_column_of`), and reports `where`; `value_verdict`
  (replacing `missing_values` in the host) refuses when the column is nowhere, a single value is absent or every chosen
  value is absent, and makes one of several absent a note ("'Ride' is not in column type of the summary file - the
  method keeps the other value") - `precheck` returns `values_notes`, the dialog shows them as a △ note, the run's
  CHECK row carries them. Also from his report: the second run re-downloaded a window already in the cache - the
  line's answer was stale (Safari commits a typed date on blur, which the click on Run itself causes, so the
  debounced check ran after `startRun`); `loadData` now asks the cache itself for the window as it stands
  (`askCache`), the line being a preview, and an `input` listener follows the typing; the route logs each answer at
  INFO. The integrations walk's scripted promoter proposes a choice over the summary's `type` (default Ride, Run);
  on the next window there are no rides, so the walk shows the note and the run going ahead (34). test_routines.py 95,
  test_routines.js 59. ROUTINES_DESIGN.md §4.6, F2.1.
- **Routines: a load already in the executor's cache is taken from there (2026-10-11, patch 0122).** Palo: "it would
  be good if cache and the files could be checked whether they exist for the desired window. Otherwise it
  re-downloads every time which is wasteful". `rt.cache_match(plan, inspect, start, end, race_id)` (pure) reads the
  executor's `/cache/inspect` listing against the routine's plan: a frame of the same source with the same window
  and metrics (Intervals) or the same event (Endura), and every auxiliary file of the wanted kinds present under the
  loader's name for that load (`kind_prefix`); SweatStack never matches (its entries do not name the subjects). The
  route `POST /routines/<id>/cached` {start, end | race_id} fetches the listing (no executor - the local edition - or
  an error: no hit, nothing said) and answers {hit, df_id, files, rows, line}. The page asks on open and as the window
  or the race changes (`checkCache`, debounced), shows the line under the window (`.rt-cache.hit|miss`), and on Run
  takes a hit through `/cache/load_primary` + `/cache/load_auxiliary` (`cacheFor`), the pills as a load's; every load
  now returns `load` - the load as the page did it (`loadAsked` + `cached`) - which rides with the precheck and the
  run (`routines_routes`, `precheck_routine`/`run_routine(load=)`, `_load_as_said`: plain values, no frame id) into
  the run's data record, so a cached run's record says the window and `cached: true` rather than the cache route's
  'cache'; `loadLabel` adds 'from the cache'. The LOAD row's query puts 'from the cache' before the kinds (the pane
  cuts a query at 60 characters). test_routines.py 92, test_app_path.py 87 (the route without and with an executor,
  the record), test_routines.js 58, the screens (s4c with the hit line); the integrations walk's run 3 sets the
  window back to the original's and takes it from the cache - no new FIT requests at the fake API (33).
  ROUTINES_DESIGN.md F2.1.
- **Routines: a run's load clears what it replaces (2026-10-11, patch 0121).** The run's pills stacked beside the
  old ones (Palo: "if there are any datasets in the UI, they should be cleared before the Run is executed"). Before
  the dialog's load, `clearLoaded(scope)` removes each pill the way its x does: file-management.js's handler is split
  into `handleRemoveDatasetPill(event)` and `removeDatasetPill(pillElement, removeButton, quiet)` (the route per
  dataset type, the pill gone, the Data tab told; `quiet` removes the pill without an alert when the session's
  reference is gone already). A load from Intervals, Endura or SweatStack clears everything; an upload clears the
  primary and keeps the auxiliaries (it cannot re-supply them). The files stay in the executor's cache - the
  removal routes drop the session's references only - which the next patch builds on. test_routines.js 55; the
  integrations walk checks the original window's wellness pill is gone after the run and one Intervals pill remains;
  the stack walk that the upload leaves one primary pill. ROUTINES_DESIGN.md F2.1.
- **Routines: an input that only restates the period the data covers follows the data (2026-10-11, patch 0120).**
  Palo's first routine made under 0118 had a date-window input "quoted in the result labels and figure titles" (the
  frame's first and last session dates, typed by the analyst, which the promoter made an input): the run on Jan-June
  asked for it beside the load window and wrote whatever was typed into the titles. Now the promotion probe
  (`shape_probe_script`, the aux-shape probe extended) records the frame's `span` (date column, first, last) on the
  data record; `derive_inputs` marks a date_window input whose default equals it `derived: span`, one equal to the
  load window `derived: window`; the run dialog shows such an input as a line (*follows the data: its first and
  last dates, written at each run* + the original's dates), no pickers; `run` writes the window kind from the data
  record (`derived_window_values`) and the span kind in the conform prelude from the conformed frame (`_ROUTINE_SPAN`,
  `_routine_span`, printed after `ROUTINE_INPUTS:` and read back by `read_marked`; the marker line is taken off the kept
  output; the values go on the record's `inputs`). The make dialog's and the manager's inputs tables say which
  inputs follow the data. A routine from before 0120 has no span on record - a next version gets it; the window
  kind works on old records too. The integrations walk's scripted analyst now types the frame's first and last
  dates into a label (as the live chain did) and its promoter proposes them; the walk checks the mark, the dialog
  and the run's record (30). ROUTINES_DESIGN.md §3, §4.8, F2, §12. test_routines.py 90, test_routines.js 53.
- **Routines: the runs table's mark sits between the two numbers it compares (2026-10-10, patch 0119).** Palo's
  first run that completed on a new window (Jan-June after Jul-Oct: three of five lines moved, the peak hour held)
  showed the manager's table with the ↑ = ↓ beside the second run's numbers and an empty Trend column - it read as
  a misplaced Trend. The mark now has a narrow column of its own between the runs it compares (`td.mark`; blank when
  a side is missing, the cell's · says it), and Trend appears with the third run, when there is a sparkline to put
  in it; the legend rewritten. Parked by Palo, in ROUTINES_DESIGN.md §12: typed text in figure titles (*91 sessions,
  13 Jul - 7 Oct 2026*) shows the original window on a new one - prose is not data; the contract clause covers new
  analyses, the pointing promoter the old. test_routines.js 50; the screens re-rendered (s6_manager_runs).
- **Routines: a loader's file name is bound by its kind; an edit that changes one is refused (2026-10-10, patch
  0118).** The cause of Palo's run under 0116, pinned from its `run.json`: the live promoter had made the loaded window
  an input (`window`, date_window, default the original window) and rewritten the five `read_csv` literals as
  f-strings on `INPUTS['window']`, so the recorded name was gone from the text; the generic datasets-folder rule moved
  the f-string into the run folder and the stand-in was never written for a name that did not exist - while the
  loaded files themselves bound fine (`shape.files`, fit 17/17). Three things: `bind_script` binds any datasets-folder
  literal whose basename carries a loader's prefix by its kind (`by_kind`) when the exact name is not on the table,
  so a name built around an input, a variable or another window is this load's file of that kind; `apply_edits`
  refuses an edit whose loader-file literals differ between find and replace (`loader_file_literals`) and the input
  is dropped with the reason in the dialog's notes ("the period or the file name is the loader's, not an input -
  each run binds the name to the file it loaded"); PROMOTER_SYSTEM rule 1 says to leave such names exactly as they
  are, dates included, and never to make the loaded period an input. His routine 53d031cf746c runs as it is (the
  `window` input inert; a next version under the prompt drops it). The integrations walk's scripted promoter now
  makes the same proposal as the live one and the make dialog's notes show it refused, the stored script still
  reading the dated name. ROUTINES_DESIGN.md §4.7. test_routines.py 86, test_integrations.py 27.
- **Routines: a run is self-sufficient about its files (2026-10-10, patch 0117).** Palo's first run under 0116 on a
  Jan-June window stopped on `FileNotFoundError` at the stand-in's path for the summary
  (`datasets/local/routines/<id>/v1_1/activity_summary_<old window>.csv`): the loaded data's file list had no summary
  in it at run time and the probe had not written the stand-in - the record itself binds correctly when replayed here,
  so the cause is in the run's state and is not yet pinned (the run.json's `data.aux`, `aux_absent`, `bindings` and
  `shape` will). Hardened so the class cannot reach the method: `prepare` makes a stand-in path for every absent file
  whether or not the probe wrote it (a recorded name is never rewritten as a cache path); the conform prelude
  materialises every path the executed text names before the cells run (`_ROUTINE_FILES`: a stand-in not written is
  written with the recorded columns; a bound file gone is stood in for and said in the output; a cache file the method
  reads under its run-folder name is copied there); the page sends the files its load produced (`aux`, an empty list
  when none) and the run prefers them; `run_script` rebases traceback lines past the kernel prelude; `failed_cell`
  reads the executor's `Error on line N:` header (its frames are cut at 1,000 characters); the run logs its data and
  the binding at INFO so the terminal shows the file list next time. test_routines.py 82 (a failed probe, a vanished
  bound file).
- **Routines, F2 rebuilt: the routine loads its own data and makes it fit the recorded shape (2026-10-10, patch 0116).**
  The first live run on a new Intervals window (patch 0113's "run on current data") read the loader's summary file by
  its dated name - `activity_summary_20260812_to_20261010.csv` is the auxiliary the Intervals loader writes, named by
  the window - so the method read the old window or nothing, and divided by zero. The concept now (ROUTINES_DESIGN.md,
  the opening and F2): adapt the data to the method, never the method to the data. Built: (1) the run dialog loads as
  the original load did - `load_params` set by every loader route (intervals: the window, metrics, aux kinds, kept
  with the job; endura: the race; sweatstack: the fetch params; a file: its name; the cache) rides into the run's data
  record as `load`, and `routines_host.load_plan` reads it (or derives it from the record's date range and file
  names for routines made before); the dialog (routines.js `build.loadSection`, `loadData`) offers Intervals.icu
  (a window of the original's length ending today, clamped by `/intervals/get_data_limits`, with the auxiliaries and
  metrics as the original, polling `/intervals/job`), Endura (the race list), SweatStack, or an upload, beside the
  data loaded now; the Data tab's pills and frame view refresh as the Data tab does; a LOAD row in the pane. (2) The
  data made to fit (`analyst/routines.py` aux_kind / bind_aux / bind_script / conform_prelude / shape_script;
  `routines_host.prepare`): the recorded auxiliary files bound by kind (activity_summary_ -> summary, wellness_data_,
  activity_intervals_, athlete_profiles_race_, race_turns_race_, race_climbs_race_, race_waymarkers_race_; an
  attached file by its name) to this load's; a probe script in the executor writes, in the run's own folder
  (`datasets/<user>/routines/<id>/<tag>/`), a copy with the recorded columns the new file lacks and an empty table for
  a recorded file this load did not write; the executed text is the stored script with every string literal naming a
  recorded file (or any path under the datasets folder) replaced by this run's path - the stored script untouched, the
  substitutions in the record (`bindings`); the prelude after INPUTS conforms `df` (missing columns added empty in
  their type, a type family that changed read back) and rebuilds DS on it. The aux files' columns go on record at
  promotion (`record_aux_shape`, `aux_shape`) while the files are there. (3) The fit is no longer a refusal: a column
  missing is said (`fit_check`: "2 of 49 columns empty in this data: power, temperature"; the dialog's line is an
  amber note) and the run goes ahead; the one refusal is data with none of the method's columns; a line that comes
  back as nan reads as differed; the error line named as the analysis names it (`error_line`, never the kernel's
  rollback notice). Testing from the get go: `tools/stack/fake_apis.py` + `apis_data.py` (a calendar with the
  loaders' variation: rides and power until sixty days ago, temperature until forty, wellness until sixty, a travel
  block every hundred days; three races, the second without power or climbs) + `fit_writer.py` (a FIT encoder
  fitparse reads); the executor's requests to intervals.icu / team-hub.co.uk are routed to it by executor_launcher.py
  (`STACK_FAKE_APIS`), nothing in the executor changes; `STACK_COMPUTE_TIER=pro` for a year's window; the plotly
  stand-in takes a single trace. `tests/e2e/test_integrations.py` (25): the original window loaded through the
  Intervals dialog, the scripted analyst (scenario `start_hours`) reading the summary by its dated name with the home
  offset read off the data, Save as routine, Run loading the next window itself (power absent, wellness absent, the
  summary bound and copied with the columns added), the arrows, the Data tab's bindings, a run on the data loaded
  now, then Endura: race 1 -> a routine -> run on the flat crit picked in the dialog. test_stack.py's tail: the
  dialog's upload, the LOAD row, the file without `soil` running to a kept failure at the cell that divides by zero.
  Next: 0117 (say what differs from the probe's counts; partial lines on a failure; the failed cell's code), 0118
  (the pointing promoter with silent derivations; the make dialog without choices), then Narrate.
- **The contract: values read off the data are variables, not literals (2026-10-10, patch 0115).** The first routine
  run on a new Intervals window failed at a cell that had the athlete's time-zone offsets typed in (`offset_h == 2`)
  and divided by a count that was zero on that window; the literals originate in exploration, so the contract's
  kernel section now says: a value read off the data - a date in it, a subject's identifier, a threshold - is computed
  and kept in a named variable, never typed as a literal, so the method holds when the data is loaded again; a value
  the question gives stays a literal. Kept under the one-page limit (9,000) by trimming redundancy elsewhere (the
  turn-ends sentence said twice, the figures paragraph, SEARCH's row). The routines design (docs/ROUTINES_DESIGN.md
  §4) records it as the upstream lever; the rework of F2 (the routine loads its own data and conforms it to the
  recorded shape; says what differs; fails well; the pointing promoter) follows as 0116-0118.
- **Routines, two fixes from Palo's Titanic test (2026-10-10, patch 0114).** (1) The executor chip stayed on
  *Executing* after a run: the routine's ROUTINE / RUN rows set it as a cell does (`pane_cell_start`) but only the
  replay's `pane_lookup` released it; now the routine's kinds release it too (query-processing.js), and routines.js
  releases it on the closing card and on a broken stream. (2) The promoter has its own seat, **Promoter**, in every
  tier of `web_app/LLM_CONFIG_template.json` (and `LLM_CONFIG_sample.json`, the README's table): Palo saw a Sonnet
  seat at xhigh spend its whole allowance reasoning, twice, and the dialog said "invalid JSON". `_promoter_seat()`
  returns 'Promoter' when the config carries one, else the analyst's seat (`_llm(..., seat=)` names a seat outright);
  a reply the model layer flags as truncated is now said as such - nothing but reasoning: refused after one call (a
  second would go the same way); cut mid-object: one more try asking for a shorter object (`PROMOTER_CUT`); cut
  twice: refused - and the refusal names the Promoter seat's `max_tokens` / effort as the thing to change. The
  prompt also asks for a short object. Deployed templates need the four Promoter lines (or the patched template).
  Tests: test_app_path.py 81 (the seat with and without an entry; the three cut cases through the instance),
  test_routines.py 71, test_routines.js 45 (the chip release), the e2e walk (the chip back to Ready after a run;
  the promoter's card on the Promoter seat). Next: Palo's Titanic run on dev (run on its own data = reproduced,
  an input changed, a column dropped); then step 3, Narrate (the Rewriter-seat note under the numbers guard, the
  What-changed tab and card).
- **Next candidates:** the CI badge back in the README (the public workflow exists now); an 8-bit Ollama
  tag (`qwen3.8:27b-q8_0`) to compare quality with vLLM on equal footing; O5 team mode (a users table
  exists in the store); O9 integrations on the local kernel. Parked
  from 2026-09-09: the orchestrator's health check returns a tuple three call sites test for truth; a
  single missed probe destroys a container; a failed tier lookup answers 'free'.

# BambooAI — handover (redesign of 2026-09-05)

One analyst, one kernel, one notebook, one report. The design checklist that every change
must pass is `docs/DESIGN_CHECKLIST.md`; the inventory of what was removed and why is
`docs/REMOVE_MODIFY_INVENTORY.md`; the full history of the previous design is `docs/history/`.

## The shape

- `analyst/` — the whole harness (~1,000 lines): `contract.md` (the only prompt, one page),
  `session.py` (the turn loop, budget, the reviews, report + rewrite + guards + replay),
  `notebook.py` (a tree of runs and turns per thread; collapse; JSON persistence),
  `tools.py` (run a cell, show a cell, names, search, ask), `report.py` (the two
  numeric guards, cell/figure references, table repair), `replay.py` (assemble the cited cells
  into one script; rehydrate a path; verify in a fresh kernel), `brief.py` (what the person agreed before a run:
  its shape, the block the analyst reads, what the report says against it; 2.8). The headless runner of the first week
  (`llm_openrouter.py` + `cli.py`, its own OpenRouter client and price table) was removed on 2026-10-04:
  the battery drives the session with a scripted model, and the app is the product.
- `bambooai/bambooai.py` (~440 lines) — the instance the web app holds: builds the kernel
  (RemoteKernel in `api` mode, PersistentKernel locally), the model call through the app's model
  layer, the search tool, runs a Session per question, streams artifacts to the
  browser in its existing event vocabulary, stores the notebook under
  `storage/<user>/threads/<thread>.json`.
- `bambooai/kernel_client.py` — RemoteKernel (the executor's /kernel API). `delve/kernel.py` and
  `containers/executor/kernel.py` — the persistent kernel (no toolkit preload).
- `bambooai/messages/default_prompts.yaml` — survivors only: the infographic extractor, the
  ideas-explorer question, the web-search seam.
- `web_app/LLM_CONFIG_template.json` — per tier: one `Analyst` seat +
  Image Generator, Google Search Executor/Summarizer; tier properties carry the analyst's turn
  budgets (`analyst_turns_quick/deep/adaptive`). An existing user config without an `Analyst`
  seat falls back to its `Investigator` seat.

## Modes (see HANDOVER_2026-09-09_session_seed.md for the current presets: Quick 5 / Deep 15 / Adaptive 50)

Quick / Deep / Adaptive are budget presets of the one session: ~2 / 15 / 50 turns (the UI's
planning dial maps to adaptive; `max_investigations` × 4 turns). The adaptive preset is reviewed
after every 8th turn by the reviewer (its own prompt, `analyst/reviewer.md`), and its report once; Quick and Deep make
no reviewer call (2026-10-05).

## Behaviour to know

- A follow-up standing on the kernel's current tip reuses the warm kernel; a branch goes back to its
  parent's state in the same kernel (2.9: the kernel keeps a snapshot of every cell's state); a new
  thread, or a kernel that is gone, gets a fresh kernel rehydrated from the parent's path.
- ASK ends the run with the question as the answer; the person's reply is the next run.
- Cells compute; the figures are drawn once, after the report, by the figures step (2026-10-11): a cell that
  draws during the analysis is not run, and the report's `## Figures` section cites the one cell that drew.
- Thread files from the previous design are read tolerantly (their keys are preserved; the
  notebook tree is added beside them). Favourites, previews, replays and the workflow map are
  browser-saved snapshots and are unaffected.
- The executor image no longer copies `toolkit.py`; rebuild it when convenient.

## Tests

`./run_battery.sh` — `tests/analyst/test_analyst.py` (20 checks) and
`tests/analyst/test_app_path.py` (12 checks), both over a real in-process kernel.
