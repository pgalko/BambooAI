# Branching an analysis — design v0.16 (2026-11-22; released as 2.9.0, 0326; 0327, the maps in one place; 0328, the names; 0329, the drawer over the page and the branches' arrows; 0330, the kept turns folded and the maps' foot whole; 0331, a branch's drafts; 0332, the maps' foot from the first; 0333, the maps' panel on the right; built: 0318, the kernel's states; 0319, the engine; 0320, the page; 0321, save, memory, usage; 0322, the code map of a branch; 0323, the button on a turn's card; 0324, the maps' names and their one head; 0325, the button on the Architect's cards; fixed: 0352, the order of the dataset's rows in a saved state; 0354, a large state saved for less)

An analysis is a line of turns. The person goes back to any turn, gives the Analyst a hint, and the analysis goes
on from there another way. The first way stays. A map shows every turn of every branch and takes the person to
any of them. This is the product owner's idea of 2026-11-20, agreed with him the same day; the Architect's
conversation got the same on 2026-11-19 (docs/ARCHITECT_DESIGN.md §2.25).

The story in one paragraph. An analysis of the field trial finishes in eight turns, and its figure pools the two
soil types. On the map the person sees that turn 5 did the pooling. They click turn 4: the left pane ends there,
the figure stays on the right. They type *keep the soil types apart* and send. The Analyst is given turns 1 to 4
and the hint, writes turn 5 again, and goes on to a report of its own. The map now shows two branches from turn 4;
a click on a turn of either brings that branch back, tabs and pane. Going back to turn 4 warns the Analyst before
the step; going back to turn 5 keeps the step and has it corrected. It is one move.

## 1. Words

- **Turn** — one reply of the Analyst and what it did, as the left pane numbers them (*Turn 5*).
- **Cell** — a turn's code that ran, numbered along the thread's path (`Turn.cell_no`); the code map's unit.
- **Branch** — a way an analysis went on from one of its turns. The first run is not a branch.
- **Hint** — what the person says when they go on from a turn; it stands in the Analyst's prompts to the report.
- **Step** — the kernel's word: a committed execution, numbered within one kernel. A cell is a step; so are the
  host's prelude and its probe of a warm kernel.
- **State** — what the kernel holds after a step. A **snapshot** is a state saved to disk.

## 2. Decisions (the product owner's, 2026-11-20)

1. The kernel keeps a snapshot after every cell, built properly from the start; the executor image is rebuilt.
2. Every branch is stored when a thread is saved. Nothing is locked after saving.
3. A box on the map is a turn as the left pane numbers them, with its cell number.
4. A branch runs in the mode of the first run, and the turns kept count as used. The Architect is not called for
   a branch, also when it is switched on.
5. Only analyses made after the build can be branched.
6. The map works as the Workflow map and the Pathfinding map do: hover to read, click to go, type to branch.
   (Since decision 23: click to pick, the panel's button - or a double click - to go.)
7. The map is the **Analysis map** (the *Turn map* until decision 17). The Git branch icon is the branch
   buttons' on the cards (it was also on the buttons to this map and to the Pathfinding map, until decision 18).
8. Going back moves the left pane only. The right pane keeps the result, so the person looks at the figure while
   they write the hint.
9. A hint is required.
10. The brief stays: a branch of a framed analysis runs under the same brief.
11. The earliest place to go on from is after turn 1, the latest the turn before the report.
12. The Workflow map and the chain arrows count analyses, not branches.
13. Memory takes the branch the person saved from or went on from. A branch they left is stored for the map only.
    The hint is kept with its branch, and memory shows it.
14. The person pays for the new turns only.
15. A hint outranks the brief (2026-11-21): where it departs from what the brief fixes, the hint holds, and the
    report says where it departs.
16. A run that failed gets no Analysis map (2026-11-21).
17. The maps' names (2026-11-21): the **Workflow map** shows a thread's chains (it was the *Thread map*), the
    **Analysis map** an analysis's turns (the *Turn map*), the **Pathfinding map** the steps that made a brief (the
    *Conversation map*, then the *Brief map* until decision 18). The three have one head, on one line. Nothing
    stands over the map.
18. The maps have one way in (2026-11-21): the button on the left bar, **Maps**, opens one drawer, and a switch in
    its head goes between the Workflow map and the two maps of the chain on screen, Pathfinding and Analysis. The
    buttons that opened a map from above an analysis and from the Brief tab are gone; the branch buttons on the
    cards stay. The Code map is no map of this kind and keeps its own ways in.
19. The names (2026-11-21, 0328): the Architect is the **Pathfinder** (docs/ARCHITECT_DESIGN.md, decision 59) and
    the Code map the **Code trace** (docs/CODEMAP_DESIGN.md). Below, each part keeps the names it was written
    under; what is quoted of the page is as the page says it now.
20. With the maps in use (2026-11-22, 0329), four things: the map must not zoom while the pointer goes from box
    to box - fitted when it is opened, and left; the Investigation tab of an analysis with branches has arrows
    from one branch to the next, looking as the Brief tab's arrows do, so that no map need be opened to move
    between them; the way into the Code trace is its name in a green rectangle, as on the closing card, where an
    eye stood; and the page under the maps drawer is dimmed as under the Cache or the Routines dialog - one look
    and one behaviour for what lies over the page.
21. A branch's pane and the maps' foot (2026-11-22, 0330; the product owner picked B of four drafts): the turns a
    branch keeps stand in one folded row - shut when the pane is drawn, opened by the person - with the hint under
    it as a card in the composer's green, where the branch's own turns begin; a chain's box on the Workflow map has
    no way into the Code trace, which cluttered the boxes; and what the maps' foot says of a box is whole - the
    pane scrolls where it does not fit.
22. The maps' foot from the first (2026-11-22, 0332; the product owner: the foot was empty when a map opened): it
    says what the box in use is - the chain, turn or step on screen, or the last box where none is - as the
    pointer over that box would, and in the same shape on every map: a head that names the box and whether it is
    the one on screen, what was said in paragraphs, and the facts under a line.
23. The maps' panel on the right (2026-11-22, 0333; the product owner: match the font and its size, and find a
    better way to show a box, the same on the three maps - of three drafts on a design canvas, a panel on the right,
    a card beside the box and the panel at the foot in one type size, he picked the first): what a box is stands
    beside the map, as tall as the drawer - the maps run top to bottom, and the panel at their foot took the height
    they are drawn in -; one panel for the three maps, in one type size; a click picks a box, the panel's button or
    a double click goes there.
24. The chain the drawer is of (2026-11-30, 0375; the product owner: Pathfinding and Analysis followed a chain
    clicked on the Workflow map only after Go to chain, and the drawer then stayed open - confusing): a chain's box
    clicked on the Workflow map is the chain whose Pathfinding and Analysis maps the drawer shows, the switch naming
    it; the chain on screen stays. Go to chain is for the workspace: it brings the chain on screen and shuts the
    drawer. The drawer opens on the chain on screen.

Not in the first version: a routine's run; an analysis that was given a picture (until 0363 a plot's chat button started one); branching while the
analysis runs (a stopped analysis can be gone on from). The data the analysis ran on must be loaded.

## 3. The kernel's states (0318, built)

**What it does.** After every committed step the worker saves its whole state, and the kernel can go back to the
state after any of its steps. Nothing is run again to get there, so a step that drew random numbers without a
seed, or took a minute, holds what it held.

**What a snapshot holds.** Every name the cells made: data, functions, lambdas, classes and their instances. The
modules the cells loaded. The random generators (numpy's, Python's). numpy's print options, the pandas options and
matplotlib settings a cell changed, the working directory. **Not:** the files a cell wrote; what a cell changed
inside a library, or in the environment variables; the tie between an array and a view of it - `x = a[:, 0]` and
`a` come back as two arrays with the same values, so a later change of one in place no longer shows in the other;
whether two equal pieces of text in a column are one object (0354).

**How** (`delve/kernel.py`; the executor image's copy differs by one import line).

- A function or a class a cell defined is saved by value, with cloudpickle. On restore its globals are the live
  namespace again, so a name a later cell rebinds is seen by it as it would have been.
- What the kernel owns — its namespace, `RESULT`, its hooks, the process environment — is named in the snapshot
  and linked on restore, never copied. `DS` and `RESULT` are the kernel's own at every worker start, whatever a
  cell bound those names to.
- A large buffer (an array, a block of a frame; 64 KB and over) is written once, under the hash of its content, and
  shared by every snapshot that holds it. The buffers are named once the state is pickled, in up to four threads,
  a large one in pieces of 16 MB (0354).
- A column of text is such a buffer too (0354): a row of an array of objects whose every value is a str, None or a
  float is written by the plain pickler into one block. Value by value, the saver was asked about each of a frame's
  millions of names at every step, and the result was written into the snapshot's own file at every step. Where
  most values are objects of their own that say the same, one object is written for each thing said. A row holding
  anything else is saved value by value, as before.
- The dataset as loaded is not written while `df` holds it unchanged: the kernel's first worker takes its
  fingerprint before the first cell runs. The fingerprint is of the rows' values and labels in their order, the
  column labels and the axes' names with their kinds, the dtypes, the attrs and the kind of frame. (0352: its first
  part was a sum of the rows' hashes, so a `df` a cell had only sorted passed for the dataset as loaded, and a state
  gone back to held it unsorted.) Two missing values in a text column are one to it, None or NaN. A large frame's
  rows are hashed in runs, the runs in threads; the hashes are the whole frame's (0354).
- A worker that read a state gives back to the system the memory the reading took and let go (0354).
- The modules loaded since the worker started are listed beside the snapshot, and the worker that takes over
  imports them before it reads it. A submodule reached through its package (`import a.b`, and `a.b.f()` in a later
  cell) is there again, and so is what an import registered.
- A state is saved whole or not at all. One object that cannot be saved (a generator, an open file, a lock), or a
  disk that does not take it, leaves the step without a snapshot and nothing of the attempt on disk. The kernel
  keeps the names that stood in the way and warns of them once, in its log: *the state after step 4 was not saved
  (stream)*.
- Without cloudpickle nothing is saved: the kernel goes back by running cells again, as it did before 2.9 from the
  first cell that defined a function.

**Steps and going back.** A step gets a number, given once within its kernel; `last_step` is the state the kernel
is at, 0 at the start. `goto(step)` brings the kernel there: from that step's snapshot, or - where that state was
not saved - from the nearest saved state before it, running the steps between again; `last_goto` says which, and
what each printed this time. A snapshot that does not load sends it one saved state further back. A step that
raises, hangs or dies when run again sends it to the last resort: a clean worker and the whole history, the
kernel's behaviour before 2.9, where a step that raises is passed over. Where the history hangs or dies even there,
`goto` returns False and the kernel has no worker until the next step asks for one. A failed cell, a timeout and a
dead worker are all rolled back this way, to the state the kernel was at.

**The cap.** One kernel's snapshots take at most `KERNEL_SNAPSHOT_MB` on disk (2048), in the temporary folder: the
executor container's `/tmp`. Over it the oldest go. The state the kernel is at keeps its own whatever its size, as
the one checkpoint did before 2.9. A snapshot lives as long as its kernel: an hour without use in the executor
(`KERNEL_IDLE_TIMEOUT`), a restart, a thread opened again later all end it.

**Through the executor.** `/kernel/execute` returns `step`; `/kernel/goto` takes one. `RemoteKernel` has
`last_step`, `goto` and `uid`, its session. An image before v75 returns no step, and nothing asks it to go back.

**On the record.** A cell's turn keeps `snap`, `"<kernel>:<step>"` (`analyst/tools.snap`): where a kernel that
still holds that state goes back to. Rehydrating a path in a new kernel renews it for each cell run again.

**In the host** (`BambooAI._kernel_for`). A chain asked from the chain the kernel ended at goes on in the warm
kernel, as before. A chain asked from an earlier one: the kernel goes back to the state that chain ended in -
after the last cell computed on its path, or its start when the path computed nothing. Where the kernel does not
hold that state - it is gone, it is another frame's, the chain is from before 2.9 - the cells are run again in a
fresh kernel, as before. While a run is under way the kernel is at no chain's end, so a run that was stopped or
failed leaves nothing behind for the next one.

**Known limit.** A statsmodels fit made from a formula is expected not to be saved (patsy refuses pickling); a
kernel that holds one falls back to running cells again. Not tested where this was built: statsmodels was not
there.

## 4. The branch in the engine (0319, built)

**The record.** A branch is a run of its own beside the one it goes on from: the same parent, question, brief (with
the conversation that made it and the drafts of its figures), limits (`Run.budget`), mode and data. Its turns are
copies of that run's turns up to the turn, each marked `kept`, then its own. `Run.branch` names the chain whose
turn it goes on from, and the turn; a turn that chain itself kept from another is the other chain's, and so is
the branch (`Notebook.owner`). `Run.hints` holds what the person said, each with its turn: this branch's, and
those the turns it keeps were made under. Report, figures, replay check, code map, routines and export read it as
any chain. The chain it left is not touched.

**What a turn carries.** Each working turn keeps what the loop carried out of it (`Turn.carry`): its number, what
it handed to the next prompt, what was spent by then, the failed cells in a row. The loop of a branch takes up from
the kept turn's carry (`Session.go_on`, `_loop`). So going on without a hint gives the very prompt the first run
had at the next turn: that is the suite's test of it. A turn with a carry can be gone on from (`branch_points`):
every working turn, not the report, not a question to the person. A run made before 0319 has none.

**Limits.** The branch runs under the limits and in the mode of the run it goes on from. The kept turns count as
used: the turn numbers go on, and so does what was spent. The person pays for the new calls only: the kept turns
make none. A review due before the next turn is made again, with the hint; a review among the kept turns is kept.

**The prompt.** The hint stands in every prompt from the next turn to the report, above the task line
(`hint_block`), and the contract gains a section, *A hint from the person* (`analyst/contract_hint.md`). The
reviewer and the figures step are given it too. A branch of a branch carries both hints where it goes on from a
turn made under the first; from a turn the first branch kept - the one it went on from included - it carries its
own alone. The Analyst sees the turns kept and the hint, and nothing of the turns that were left.

**The kernel** (`BambooAI._kernel_at`; before the new chain is announced). The kernel goes back to the state
after the last cell kept (§3); with no cell kept, to the state the chain started from. Where it is gone, or holds
another frame, or had to run cells again to get there and one printed something else, a fresh kernel runs the
earlier chains' cells again, then the kept ones (`replay.again`). A kept cell that printed something else is
marked (`Turn.kept == "differs"`): the branch's record takes the new output and results, the Analyst reads under
the cell's header that it was run again, and a branch of that branch keeps the mark. A cell that fails when run
again leaves no state to go on from: the person is told which, and nothing starts.

**The host and the route.** `pd_agent_converse(chain_id=<the chain>, after=<the turn>)`, the text typed being the
hint; `/query` takes `branch: {turn}`. A branch takes these and nothing else of a request: it starts no brief and
marks no proposed question. Refused, with a sentence for the person: an analysis that is running, one asked about
a plot, one from before 2.9 or a routine's run, a turn that cannot be gone on from (a request that names none
included), other data loaded, no hint. A stopped analysis can be gone on from. The Architect is not called. The
page is sent the new chain with `branch_of` and `branch_turn`, the run's card with the branch and its hint, and
the kept turns' cards first, each marked `kept`; the closing card's time is that of the branch's own turns.

## 5. The page (0320, built)

`web_app/static/js/branch.js`, with the left pane (`stream-pane.js`) and the Workflow map's drawing
(`workflowGraph.js`).

**The Analysis map** is a level of the maps drawer (*The maps in one place*, below). Every turn of the analysis and
of its branches is a box, joined to the turn it follows. A box says what the turn did, and under that its number and
its cell (*Turn 5 · In [4]*), or that the cell failed, or what else the turn was. The first turn of a branch carries
the mark *hint*. The way to the turn on screen is lit. The drawer's panel - on the right of the map since 0333 -
says what that turn is from the first (0332), and under the pointer what a box's turn is: its number; its tags - on
screen, what it was, the hint's mark -; a button that goes there; the whole of what the turn said (0330; its line,
cut, until then), the turn it follows and those that follow it, the hint its branch was given and what its cell
printed. The map can be shown once the run has ended with turns to go on from (`turn_map` on the closing card, which
marks the row of the ids, `data-branch`; a stopped run has a closing card too), and not while an analysis runs.
Until 0327 a button at the end of the row of the ids opened it (0321).

**Going back.** A turn gone to - its box picked and the panel's button pressed, or the box double-clicked (0333; a
click on it until then) - shuts the map. The left pane ends at the turn: the cards after it are hidden by a rule of
the page's, and the chain's own markup is not touched. The right pane stays. The composer takes the hint: its words
ask for one, and the row under it says *From turn 4 · 11 turns left* in the place of the mode, the Architect's
switch and the files. The cross on that row, Escape in the composer, or another chain coming on screen leaves the
turn. A turn that ended its chain - the report, a question to the person - brings the chain back whole. The turn a
run was stopped in ended nothing: it has no box. A turn a branch kept is in the fold of its kept turns (0330): the
fold opens, the kept turns after it and all that stands under the fold are out of sight, and the fold shuts again
once the pane is whole - unless the person had opened it.

**The button on a turn's card** (0323; the product owner, 2026-11-21: to branch without looking for the turn on the
map). Every turn the analysis can go on from has a button in the head of its card in the left pane, the Git branch
mark, before the button of its prompt: the turns a branch kept too, not the report's card or a card that is no turn.
A click goes to the turn as the map's button for it does - the pane ends at the turn, the composer takes the hint -
and its button is lit; a click on the lit button brings the end back. `BranchUI.dress` puts the buttons into a pane
whose run ended with turns to go on from: when its run ends, and when a chain kept from before the button existed
comes on screen.

**The hint sent.** With a turn gone back to, what is typed is the hint: `/query` gets `branch: {turn}` with the
chain on screen, and the Architect is not asked. The new chain is its analysis's from the first moment: its entry
keeps `branch` ({of, turn, hint}), its question is the analysis's, and it attaches where the analysis did. Its left
pane shows the turns kept first, with what stands under them - their rows, a search's sources -, in one fold (0330,
decision 21; `stream-pane.js` `foldKept`): shut, its row says which turns, *kept*, where they come from - *from the
original*, or *from branch 2* as the arrows count it - and how many cells they ran and how many failed, as the
closing card says it. Opened, the cards are faint, shut, marked *kept*, a cell that printed something else when it
was run again saying so. The cards go into the fold as they arrive, and a pane kept by 0320 to 0329 comes to this
shape when it is shown (`paneRenew`, then `onChain`, which knows where the turns come from). Then the hint, as a
card in the composer's green (*Branch from turn 4* and the hint, whole), then the branch's own turns. A framed
analysis's branch has the brief's fold and its Brief tab, with the drafts of the brief's figures: they were drawn
before the analysis's first run, under that run (docs/ARCHITECT_DESIGN.md §2.20), and the host keeps them under the
branch's chain too, before the chain is announced - the page asks for them under the chain on screen (`Plots.carry`,
`lineage`; 0331: a branch's Brief tab showed none). For a branch made before, the route finds them under the chains
it went on from. Where the server starts no branch, nothing of the request stays: the chain is back at its turn, the
hint is in the composer again, and the server's sentence is shown.

**Moving between branches.** On the map a turn on the way of the map's chain - the one on screen, or the one picked
on the Workflow map (decision 24) - goes to that chain; a turn of another branch brings that branch on screen, tabs
and pane.

**The Workflow map and the arrows** count analyses. A box, or a step of the arrows, is an analysis, shown as the
chain of it that was last on screen (the newest where none was). The box says how many branches it has; a chain
asked from a branch hangs under its analysis's box.

**The icon.** The Git branch mark is the branch buttons', on a turn's card and on the Architect's.

**The maps' names and their head** (0324; the product owner, 2026-11-21: the head was misaligned and the three names
did not say what each map is of). The drawer holds one of three maps (decision 17) and has one head for them, on one
line (`index.html`, `shell.css`), with zoom - out, the level, in, fit - a line, full screen, and the close. Zoom and
full screen were in the map's corners, over the drawing: `workflowGraph.js` puts them into the head each time a map
is drawn, and a map with nothing on it has neither. The full-screen button says what a click does, also on a map
drawn again while the drawer is over the page. The drawer's foot said what a click and the pointer do until a box
was under the pointer (*Click a turn to go back to it. Hover over one to see what it did.*); since 0332 it says from
the first what the box in use is (decision 22), and since 0333 it is a panel on the map's right (decision 23). The
small grey text of the drawer is one shade lighter than it was.

**The maps in one place** (0327; the product owner, 2026-11-21: four things called a map opened from four places,
and it was hard to remember which was where). `web_app/static/js/maps.js` is the drawer's one way in, and its head is
a switch (decision 18):

- **The way in.** The button on the left bar, *Maps*, and Ctrl/Cmd+M open the drawer and shut it. It opens on the
  map it was left on, Workflow the first time.
- **The switch.** *Workflow*, then a chain by its place in the thread (*Chain 2*) - the one on screen when the
  drawer opens, then the one whose box is clicked on the Workflow map (decision 24) -, then that chain's two levels
  as one control: *Pathfinding* and *Analysis*. Each level has the number of boxes on its map, and says
  in words what the map holds under the pointer (*3 chains · 1 branch*, *5 steps · 1 branch*, *11 turns · 2
  branches*). The left and right arrow keys go round the levels while the drawer is open, unless the focus is on
  something outside it.
- **A level that cannot be shown** is greyed and says why under the pointer: *Chain 1 was asked without the
  Pathfinder*; *Chain 1's brief was made before version 2.8.1* (it keeps no steps); *The Pathfinder is replying*;
  *Chain 1 has no turns to go back to*; *An analysis is running*. With no chain on screen - a new thread, a
  routine's run - the switch is Workflow alone.
- **Following.** The drawer shows what is on screen: when another chain comes on screen, or the one there changes,
  the map is drawn again - of the chain picked on the Workflow map, where one is. On a level its chain does not
  have, the drawer goes to the Workflow map and stays there. An analysis that starts shuts the drawer: it lies over
  the pane the run is shown in.
- **Clicks.** A click on a box picks it: the panel holds it (0333), and on the Workflow map its chain is the one
  of the drawer's other two maps (decision 24) - the switch alone is drawn again, so the map keeps its zoom. Its
  button in the panel - or a double click on the box - goes there and shuts the drawer, which lies over the pane
  the person then works in: a chain's box brings the chain on screen (until 0375 the drawer stayed open, so its
  other maps were one click away); a step or a turn of a chain not on screen brings that chain on screen first, a
  step on its Brief tab.
- **In the code.** A level is what its module gives the drawer when asked - how many boxes, that in words, why it
  cannot be shown, and its drawing -, given the chain it is of: `workflowMap(entry)` (`workflow-management.js`; the
  chain's box the one its panel holds), `ArchitectUI.map(n, entry)` and `BranchUI.map(n, entry)`. Of a chain not on
  screen, a brief not yet run is read from its versions and a run's from the tab its chain keeps; a turn from its
  pane, as always. `MapsUI.choose(i)` is told of a chain's box clicked on the Workflow map; the drawer forgets it when
  it opens. The drawer says which level it holds in `data-level`. `MapsUI.follow()` is called at the end of
  the page's hook for a chain on screen, when a brief is drawn again, when a turn is gone back to or left, and when
  a routine's run comes on screen. A pane or a Brief tab kept by an earlier build still has its button to a map in
  its markup: the button is hidden, and in a pane it still says the analysis can be gone on from.
- **The drawer** is 560 px wide (520 until then): two digits on every level fit beside the tools, and the chain's
  name gives way first should a number ever be longer.
- **Found on the way.** The wheel with Ctrl or Cmd zoomed by one step for every time a map had been drawn in the
  drawer, the frame having kept a handler for each drawing; it has one now.
- **Over the page, as a dialog** (0329, decision 20). The drawer's own element is the scrim: the whole window,
  in the dialogs' dim (`--scrim`; they do not blur, nor does it), with the drawer past the rail and under the top
  bar. A click on the dimmed page shuts the drawer and reaches nothing under it; the cross, the left bar's button
  and Ctrl/Cmd+M shut it as before. Found on the way: the dialogs made of `.modal.ui-modal` - the Dataset cache,
  the integrations', the account's - let a click through their dim to the page, `.modal` taking no pointer, so
  the click that should shut them never reached them; their dim takes the pointer now, and they shut on a click
  outside as the Routines dialog does. The page's message (`.summary-popup`) stands over a dimmed page: what a
  button of the drawer did is said there.
- **Steady under the pointer** (0329, decision 20). The pane under the map, which says what the box under the
  pointer is, has one height (152 px; 200 px since 0330; what does not fit scrolls in it). It took the height of
  what it said, so the map's frame grew and shrank from box to box, and the map - fitted to its frame whenever the
  frame changes size - changed its zoom under the pointer wherever its height was what the fit went by. The fit is
  as it was: when a map is drawn, and when the drawer itself changes size.
- **The foot says everything** (0330, decision 21). What the pane under the map says of a box is whole, its lines
  kept: on the Analysis map the turn's step as it was written; on the Workflow map the chain's question and the
  first sentence of what it concluded; on the Pathfinding map what was said and the Pathfinder's reply. They were
  cut at 120, 200, 240 and 300 characters. The pane keeps saying it when the pointer leaves the box, so what does
  not fit can be scrolled to. A cell's *Printed* stays its first line, as its row in the left pane has it.
- **The foot from the first** (0332, decision 22). The foot said nothing of a box until one was under the pointer -
  only what a click and the pointer do -, so a map opened with nothing to read under it. Now, when a map is drawn,
  its foot says what the box in use is - the chain on screen on the Workflow map, the turn on screen on the Analysis
  map, the step on screen on the Pathfinding map; the last box where none is on screen - as the pointer over that
  box would. It is one card on every map: a head in the small green capitals of a hint's card - *Turn 6 · cell In
  [5] · on screen*, *Chain 2 of 4 · on screen*, *Step 3 of 3* -, where the place of a box moved to from the facts;
  what was said, in paragraphs - a blank line parts two, a line break stays, `code` is set as code -; and the facts
  under a line, their names in small capitals, a cell's *Printed* in the type of code. `WorkflowGraph.foot` and
  `row` write it for every map; `rest` and its line are gone.
- **The panel on the right** (0333, decision 23). The panel at the map's foot took 200px of the drawer's height, and
  the maps run top to bottom: the map was drawn smaller for it, also in full screen, where the panel's lines ran the
  width of the screen. The panel now stands on the right of the map, as tall as the drawer: 340px wide, 380 in full
  screen; the drawer is 900px wide, no wider than the window. The Analysis map of the field trial is drawn at 97%
  where it was at 72%. One type size, the page's (13px), for the name, what was said, the facts and the button; the
  tags a size smaller; no small capitals - the facts' names are grey words. Its head - the name (*Turn 6*, *Chain
  2*, *Step 3*), the button that goes there (*Go to turn 6*) and the tags - stays in view as the rest scrolls. The
  tags are in the colour of what they say: *on screen* and the hint's mark in the analyst's green, what a turn was
  (*In [5]*, *report*) and the parts a step changed in the colour of cells, a failure in red, the rest - the
  branches, *not run*, *your question* - in grey. The facts: *Follows* and *Followed by* on every map (*the start*,
  *turn 7*, *3 turns*, *none*); then a chain's *Concluded* and *Id*, a turn's *Hint* and *Printed*, in the colour of
  cells, a step's *Pathfinder*, whole; a step's *Changed* became its tags. A click on a box picks it, ringed: the
  panel holds it and its way is lit; under the pointer the panel says what another box is, and the picked one again
  when the pointer leaves (0330 kept the box last under the pointer, so the pane could be scrolled to). The button -
  or a double click on the box - goes there, as a click did; the chain or the step on screen and the turn gone back
  to are there already and have no button, nor has the last turn of the chain on screen where it cannot be gone on
  from; of a chain picked on the Workflow map nothing is on screen, and every box has its button (0375). A map starts
  from the box in use.
- **No way into the Code trace on a box** (0330, decision 21). The label 0329 put on a chain's box of the Workflow
  map cluttered the boxes; the closing card's button, a report's `[cell n]` and a cell's name in the Investigation
  tab are the ways in.

**The arrows in the Investigation tab** (0329, decision 20; `branch.js` `arrows`, `flip`). An analysis that went on
more than one way has a row at the head of its Investigation tab. For a branch it says the turn it went on from
and its hint - whole under the pointer, cut where the row is short. Then *Branch* and, between two arrows, which
one is on screen: *original*, or the branch by its place among them in the order they were made (*2 of 3*), so
the count is the one the Workflow map and the switch give. An arrow brings the one before or the one after on
screen, on its Investigation tab; at either end the arrow is off. The row is drawn each time a chain comes on
screen (`onChain`): how many branches there are is the thread's to say then, so a row kept in a tab's markup is
drawn again, and an analysis of one run has none. It looks as the Brief tab's row and stepper do because the
rules are the same ones: in `tabs.css` each rule of `.ar-top` and `.ar-ver` names `.br-top` and `.br-ver` beside
it, and the row sets its own type size and line height.

## 6. Save, memory, usage (0321, built)

**Save** (decision 2). A thread saved as a favourite stores every chain of it, so every branch. Opened again, the
page is told which chains are branches from the thread's record (`/load_thread`: `branch` of each chain - the chain
and the turn it went on from, and its hint), so the analysis has its branches, its Analysis map and its place on the
Workflow map as when they were made. Nothing is locked: a turn of a saved thread is gone back to as any, the data it
ran on loaded; the kernel is a new one, which runs the kept cells again (§4). The new chain is stored at the next
save.

**Memory** (decision 13; `analyst/memory.py`). Where an analysis went on more than one way, memory takes the ways
the person saved from (the chain on screen at a save: *picked*) and the ways they went on from (a later question
was asked from them); where there is neither - the thread was saved from another analysis - the newest. The other
ways are saved for the page's map only: they are no memory, and are counted as `left`. A way that is alone among
those memory can read is memory as any run is. A run in the view carries `hints`: what the person said, each with
its turn. A hint is read with the question wherever a saved run is read - by the reader's second model, by the
Analyst that opens a saved analysis, in the dialog that shows one - a quote can stand in it (`hint`), and plain
search counts a word of it as a word of the question.

**Usage** (decision 14). The person pays for the branch's own calls: the kept turns make none. The usage ledger's
line of a branch (`notebook.run_facts`) counts its own turns - cells, figures, the time from its start - and says
after which turn it went on, and the hint (`branch`: {turn, hint}). The Usage dialog shows the turn on the branch's
row and the hint under its question.

**Read afterwards.** A branch's hints are part of what the person asked, so whoever is told its question later is
told them too, a line each under the question (`notebook.hint_lines`): the Analyst of a later question of the
thread - in the ledger's line of the chain, and in the chain opened whole (`SHOW RUN`) -, the Architect that frames
one (`EARLIER`), memory's reader. What a hint names - a file, an address - counts as asked for in the reach record,
on the branch and on a question asked from it.

## 7. The code map, the Investigation tab, the hint over the brief (0322, built)

**Why.** A branch's record holds the turns it kept and then its own, so that the report, the replay check, the code
map and the export read it as any chain (§4). The code map of the first live branch of a branch (the product owner,
2026-11-21) was right - every row, number and *replaced by* mark checked against the run log - and did not say it
was a branch: the Analyst's words in its rows spoke of "the hint", and the map showed none; the steps it kept looked
like its own; and its header numbered it "chain 3" where the arrows count one analysis.

**The code map** (`analyst/codemap`, version 4; `docs/CODEMAP_DESIGN.md` §3, §6). The record of a branch says which
cells and failed attempts it kept (`kept`; `differs` for a kept cell that printed something else when it was run
again), each hint as an event at the turn it was given after, the turn the run went on after (`branch`) and how many
turns it kept. The view: a kept step says *kept* under its turn and in its panel; a hint has a row of its own where
the person gave it - after what ran up to its turn, before what was made under it; the header says *branch from turn
N*, and the line of facts *11 turns, 5 kept*. A chain's number is the one the arrows show (`BranchUI.place(entry)`):
a branch has its analysis's. A chain that is no branch has a map as before; a map of an older version is built again
when it is opened.

**The Investigation tab** (`render.notebook_html`). The notebook view of a branch is of its whole way too: a cell it
kept says *kept* in its head, and each hint stands in a row - *Your hint* - after the turn it was given after.

**The hint over the brief** (decision 15). Read only by a run that has both. The contract's hint section gains a
line (`HINT_OVER_BRIEF`): where the hint departs from what BRIEF fixes, the hint is what is computed, and the report
says where it departs. The reviewer is told the same with the hint (`REVIEWER_HINT_OVER_BRIEF`). The step that draws
the figures is given the agreed figures under a heading that says the hint holds where it asks for another drawing
(`FIGURES_AGREED_HINT`); a reply that leaves an agreed figure out is still asked again once, told that a figure the
hint takes out stays out (`FIGURES_LEFT_OUT_HINT`), and the report names an agreed figure that was not drawn, as
before.

## 8. The build

| Patch | What | State |
|---|---|---|
| 0318 | The kernel keeps its state after every cell and goes back to any; executor image v75; cloudpickle. | built |
| 0319 | Engine: a branch after a turn, with a hint. | built |
| 0320 | Page: the Analysis map, going back, the hint, moving between branches; the Git branch icon. | built |
| 0321 | Save, memory, usage; the Analysis map's button at the end of the ids' row. | built |
| 0322 | The code map and the Investigation tab of a branch; a hint outranks the brief. | built |
| 0323 | The branch button on a turn's card. | built |
| 0324 | The maps' names - Workflow map, Analysis map, Brief map - and one head for the three. | built |
| 0325 | The branch button on the Architect's cards, as on a turn's card (docs/ARCHITECT_DESIGN.md §2.25). | built |
| 0326 | A correction of a result marks the line it replaced, not every line of its cell (docs/CODEMAP_DESIGN.md §4). Release 2.9.0. | built |
| 0327 | The maps in one place: one button, one drawer, a switch between Workflow and the chain's Pathfinding and Analysis. | built |
| 0328 | The names: the Architect is the Pathfinder, the Code map the Code trace (decision 19). | built |
| 0329 | The drawer over the dimmed page, as a dialog; the map steady under the pointer; the arrows between branches in the Investigation tab; the Code trace's name where an eye stood (decision 20). | built |
| 0330 | A branch's kept turns in one fold, its hint as a card; the maps' foot whole; no Code trace on a chain's box (decision 21). | built |
| 0331 | A framed analysis's branch shows the drafts of its brief on its Brief tab. | built |
| 0332 | The maps' foot says from the first what the box in use is, in one shape on every map (decision 22). | built |
| 0333 | The maps' panel on the right of the map, one for the three maps in one type size; a click picks a box, its button or a double click goes there (decision 23). | built |

## 9. Tests

`tests/analyst/test_kernel_snapshots.py`: the kernel on its own, through the executor's service, through the
client, and the record. `tests/analyst/test_app_path.py` (0318): the host's use of the states; (0319) a branch
through the instance - the kernel going back, the cells run again, the marks, what is refused. `test_analyst.py`:
a cell's record; (0319) the branch in the engine - the carry, the prompt that is the first run's, the hint, the
reviewer, the kept turns' events; (0320) the closing card's `turn_map`, a stopped run's card.
`tests/analyst/test_branch.js` (0320): the page's part on the mini DOM - the left pane of a branch, the Analysis map,
going back, the hint sent and the branch the server did not start, the analyses the arrows and the Workflow map
count. The walk (`tests/e2e/test_stack.py`): a chain asked from an earlier chain; (0320) branches in a browser -
the Analysis map, going back, a hint sent from a turn whose state the kernel holds and from one it must rebuild,
moving between branches, the Workflow map and the arrows, a branch the server does not start, a request that names
no turn, and a branch of a framed analysis with the Architect switched on. (0321) `test_analyst.py`: a branch's hints
as a later question's Analyst, the Architect and the reach record are given them; `test_memory.py`: the ways memory
takes and the ways left, a run's hints, search; `test_reader.py`: the hint in what is read of a run; `test_usage.py`
and `test_usage_page.js`: a branch's facts and its row; the walk: a thread saved from a branch, the memory view after
it, the saved thread opened again with its branch, a branch more made from it, and a branch in the Usage dialog.
(0322) `test_code_map.py`: a branch's record and its rows - the kept steps, the hints in their places, the header;
`test_code_map.js`: the same on the page, and a chain's number as the arrows count it; `test_analyst.py`: the hint
over the brief in the contract, the reviewer's prompt and the figures step, and the Investigation tab of a branch;
the walk: the code map and the Investigation tab of a branch in a browser. (0323) `test_branch.js`: the button on
a turn's card - which cards have one, a click and a second click, a chain kept from before it; the walk: the buttons
in a browser, and a branch started from one. (0324) `test_branch.js`, now on the page's own drawer: the Workflow
map's head as the page's opener writes it, a thread with no chain; the head's buttons - where they stand, their
names, the zoom's level, full screen and a map drawn again meanwhile; `test_shell.js`: the head's markup and its
styles; the walk: the head of each of the three maps as a browser lays it out, and its buttons used. (0327)
`tests/analyst/test_maps.js`: the drawer's switch - what it says, a greyed level, where the drawer opens, how it
follows the chain on screen, the arrow keys and the focus, the page's hooks; `test_branch.js` and
`test_architect.js`: each level through the switch, a pane kept with the old button, the wheel; the walk: the three
maps of a framed analysis with branches from the one button, the keys, and no button above an analysis or beside
the Brief tab's arrows. (0329) `test_branch.js`: the row and its arrows - the original and each branch, the ends,
a kept row, an analysis of one run, a chain with no Investigation tab - and the rules they share with the Brief
tab's; `test_maps.js`: a click on the dimmed page and one in the drawer, the scrim's rules and a dialog's, the
pane's one height; `test_code_map.js` and `test_read.py`: the trace's name on a box and on a cell, a notebook kept
with the eye; the walk: the dim against a dialog's, a click on the dimmed page that goes no further, the Dataset
cache shut by a click on its dim, the frame and the zoom from box to box, the arrows through an analysis with two
branches, and their look against the Brief tab's, measured. (0330) `test_branch.js`: the fold - in a pane written as
the run's events arrive and in one kept by 0320 to 0329, a kept search's sources, what its row says on screen, going
back to a kept turn and leaving it, a fold the person opened - and the hint's card; the Analysis map's foot with a long step on two lines;
`test_architect.js`: the Workflow map's foot and the Pathfinder's reply, whole; `test_maps.js`: the pane's height
and its lines; `test_code_map.js`: no way into the trace on a box; the walk: the fold of each branch - shut, what it
says, its turns -, the cards' buttons in a fold the person opened, a branch from a turn in it, and the boxes. (0331)
`test_analyst.py`: `lineage` and `Plots.carry`; `test_app_path.py`: the plots kept under a branch's chain before it
is announced, and those of a branch made before found by the route; the walk: a framed analysis's branch draws
its drafts on its Brief tab. (0332) `test_branch.js`, `test_architect.js` and `test_maps.js`: each map's foot as
the map opens - the box in use, the last box where none is -, its head, what was said in paragraphs with `code`,
the facts; `test_shell.js`: the foot's rules; the walk: each map's foot as it opens, on the Pathfinding map as the
pointer over the open box has it.
(0333) `test_branch.js`: the panel (its name, its tags and their colours, its button, what was said and the facts),
a click that picks a box and goes nowhere, the pointer over another box and gone, a double click, the button where
going there changes something; `test_architect.js`: the Pathfinding map's panel and the Workflow map's;
`test_maps.js` and `test_shell.js`: a chain's box picked and gone to, the drawer's width, the panel's rules in one
type size; the walk: each map's panel, a box picked and gone to through its button.
(0352) `test_kernel_snapshots.py`: a `df` that differs from the dataset as loaded only in the order of its rows
(sorted, sorted in place, shuffled, reversed, two rows exchanged), in its rows' labels, in the kind of its column
labels, by a name on the column axis or as another kind of frame comes back as the cell left it; rows put back
in their order are the dataset as loaded again; DS's line on lost columns where the labels are not text.
(0354) `test_kernel_snapshots.py`: a frame's text columns as blocks among its buffers, written once; what comes
back - every value in its place, None and NaN apart, a name one object in its column, two frames sharing a
column's values - read and not made again; one object for each thing said where the values were objects of
their own, numbers among the text, 0.0 beside -0.0; what is not text saved as before (a str of a cell's class,
whole numbers, a list held twice, pd.NA, numpy's NaN, a date, a row of text beside one that is not, another
layout, three axes); a buffer of several pieces, one that differs in its last value, a name whatever the number
of threads; the fingerprint taken in runs; the worker's memory given back. `test_executor_kernel.py`: the main
process gives back where a frame comes into the cache or leaves it, at the end of the Intervals.icu load, where
a kernel starts on a frame - and asks nothing where no frame went, or the libc has no such call.
(0355) `test_kernel_snapshots.py`: the frame of text builds its text columns as arrays of objects, said outright -
what the image's pandas makes of text; the same frame with its text left to pandas (its own string type, Arrow
memory where pyarrow is installed) comes back with every value in its place.
