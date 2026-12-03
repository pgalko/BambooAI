# The synthesis of a thread

Built in 0373 (2026-11-29). It replaced the version 1 synthesis, which 0372 took out. Saving it is a step of its
own since 0382 (2026-12-01); since 0385 it is one dialog, from the Workflow map and from Saved workflows alike;
since 0386 the person can say what the document is to make of the material (*Custom instructions*); since 0387 the
document can be asked about (*Asking about the document*); since 0389 its texts can be changed by hand (*Changing
the document by hand*).

A thread grows as the person asks: chains that establish something, chains that check or explain it, first tries,
dead ends, branches. The synthesis puts the thread together into one document the person keeps: what the
exploration found, which chains it rests on, and how sure it is. The person decides what goes in. The model
suggests and writes; it computes nothing, and no plot is drawn again.

Code: `analyst/synthesis.py` (the record, the five calls, the store), `analyst/synthesis.md` (the five calls'
instructions), `analyst/explain.py` (what a question takes of the page, its conversation),
`web_app/synthesis_routes.py`, `bambooai/bambooai.py` (`synthesis`, `_synthesis_seat`),
`web_app/static/js/synthesis.js` (the dialog, the map's bar and box, the card's button), `selection.js` and
`explain.js` (the bar - Ask, Copy, Edit; a passage marked and its note), `workflowGraph.js` (the bar and the box),
`pdf-export.js` (the print both use).

## The three steps

| Step | The person | The model |
|---|---|---|
| **Pick** | marks every chain **Key**, **Supporting** or **Leave out**; of a chain, ticks its numbers - its plots go where the chain goes (0399); takes a line of the thread out with its tick | one call suggests every mark and says why, the first time Pick opens; **Suggest again** asks once more |
| **Outline** | renames, reorders, adds and removes sections; drags chains and plots between them, and a plot to its place among the others - a plot in a section is key, in the appendix supporting; × in the appendix leaves a plot out - into the **Left out** tray under it, from where it is dragged back (0399) -, × under Not in a section a chain; may say, in the box over Write, what the document is to lead with, stress or play down | one call proposes the title and the sections, and the chains and plots each uses: key plots only, and no numbers |
| **Write** | presses Write; a synthesis already written is replaced after asking | one call a section - each written as the next part of one account (0400) -, then one for the opening and the limitations, each under the person's instructions |

Then the document is shown, and **Save** - in its bar, after Change and PDF - saves the thread with it
(*The document and where it is kept*).

Pick shows the thread as lines. A line follows each chain's first follow-up; any other follow-up starts a line of
its own, named for the chain it goes on from ("From chain 4"). The lines stand in the order their first chains were
asked. A chain is listed by its number on the Workflow map, as the map's box says it ("chain 4").

The outline is kept while the marks it is made from stay as they were - the chains, the lines taken out, the
plots: back to Pick and on again, the person's changes are still there. One of those changed since the outline was
made brings a new one - but not those the outline changes itself (0374): a plot moved into a section or out of the
sections, an item left out. A number is none of an outline's matter (0394): one ticked or unticked at Pick leaves
the outline as the person left it, where until then it brought a new one.

**A chain's plots go where the chain goes** (0399). The product owner, with a thread of two chains of two plots each:
a chain the suggestion had left out, turned to Key at Pick, brought none of its plots into the outline - and 'often
only 2 or 3 plots are present in the outline rather than all 4'; 'the outline needs to reflect what was submited from
Pick (automatic or manual)'. Until then every plot had a mark of its own at Pick. The suggestion gave it - told to
mark one or two key plots for a key chain at most -, and a change of the chain's mark left it as it was. His rule, as
built: a chain left out has no plot in the document; a supporting chain's plots are all in the appendix; a key chain's
plots are all in its sections; and whose mark it is makes no difference. So Pick has no switch on a plot. The
suggestion marks chains and numbers, and each plot is marked as its chain (`follow()`); the page marks a chain's plots
the same way when the chain's mark is changed (`setMark()`). The outline's call still says which section shows which
key plot; one it has in no section stands in the first section that holds its chain (`_outline()`), so no plot of a
key chain is lost between the two steps. The Outline is where a single plot is placed otherwise: into another section,
into the appendix, or out by its ×. What × took out stands in a tray under the appendix, **Left out**, a row to a plot
named by its chain; dragged into a section or the appendix it is back in the synthesis. Said to him with the proposal:
a thread with many plots gives a long document until it is pruned at the Outline. The marks of a synthesis made before
are read as they were kept - a plot of a key chain that the suggestion had left out shows in the tray.

**An outline holds no numbers** (0394). The product owner: a section's card listed every number of the section as a
chip; it looked messy, and few would go through them one by one. He thought of dropping them and leaving the plots,
stacked, so that their order can be changed. Of three mockups - A, the plots alone, as rows; B, the numbers behind
one line of the card; C, the plots as pictures side by side - he chose A. The numbers are chosen at Pick, chain by
chain, as before, and every number kept is in the table. What sorting them by section did is done without it: a
section's numbers are those kept of its chains (`write()`). Its writer is given those first, and the table lists the
numbers as the sections take their chains. The call that plans the outline had to hand every number kept to a
section, by id - the longest part of its reply, for a small model the likeliest to go wrong; it names none now.

Every synthesis has an opening, the sections, the limitations and open questions, and an appendix: the table of the
key numbers, then the plots kept that stand in no section. The outline shows these as fixed parts, in the document's
order and under the document's headings - the appendix with its plots -; the model plans none of them, and the page
places them. The table stood right under the opening until 0393. The product owner: for many analyses there are many
key numbers, and they clutter the beginning of the document. It stands in the appendix however many there are: one
place, to be found there every time. A synthesis with no number kept has no table, and its outline promises none.

**The document is one account** (0400). The product owner: the synthesis 'has a very mechanical feel'; 'it should have
a nicer flow in a form of a narrative, including all technical information where necessary. It needs to read from top
to bottom as a story of the Thread. The tone is factual suitable for the audience, but should not feel mechanical.'
Causes: each section was written alone - its call was given its own chains and told to write nothing of the other
sections -, to one shape (what was found, how sure it is, what it means; two or three paragraphs), with a citation
after every statement; the outline put the sections in the order 'a reader needs them', whatever way the thread had
gone; the opening was a summary and the limitations a list. As built, each point agreed with him. The three calls that
plan and write the document are told what it is, in the same sentences - the part `account` of `synthesis.md`, which
the engine puts into each: one account of the exploration from its first question to where it ended - what was asked,
what that showed, what it led to ask next -, for a reader who knows the subject and was not there, factual and in
plain words, with the method and the numbers where the reader needs them. It names no reader's trade: the person's
instructions do that, document by document, and come on top. The outline follows the course of the exploration: every
call reads which chain a chain followed (`FOLLOWS`), the sections stand in the order the thread went, and a section's
purpose says how it follows from the one before. A section is written as the next part: its call reads the sections
written so far, whole (`SO FAR`), the headings and purposes of those to come (`NEXT`), and of each of its chains how
its result was established (`METHOD`: the report's part of that name, without its citations of its own cells). It goes
on from where the text stops - what led to its question, how it was looked at, what it showed and how sure that is -
and ends where the next section can take over; the one shape is gone. A citation stands once for a passage: after the
last of the sentences that rest on the same chain; a sentence that only leads on has none. He was shown one text cited
three ways and chose this. The opening says what the exploration set out to find and what it found. The limitations
are a closing passage of one or two paragraphs, kept a paragraph to an item; the page draws them, and a person changes
them by hand, as the paragraphs of any text - and the points of a document written before stand as paragraphs too. No
call is added: the sections were written one after another before. Every number written is held to the numbers kept,
as it was.

## A chain, as the synthesis reads it

From the run's record (`material()`): the chain it followed, its question, what it found (the report's title), the
report's first part, how its result was established, its limitations and next steps, how it ended (answered and how
its replay went, stopped, failed, or ended on a question), its numbers and its plots. A brief not yet run, and a
chain still running, are none of it.

- **Numbers** are the RESULT records of its cells, less a line a later cell corrected and a line whose number was
  typed into the call. Each keeps its parts - what it measures, the estimate, the range and what the range is, the
  unit - for the page and the document's table.
- **Plots** are as many as the report's Figures part names or the page holds, the larger; the captions come from the
  Figures part. The plots themselves are the page's: the page sends those the document shows when it is written,
  and they are kept with it.

Ids: a chain is its run's id; a number or a plot is `<run>:<k>`, the k-th RESULT record or the k-th plot. A number
and a plot can have the same id; the code keeps them apart by kind. The model reads them by the chain's number on the
page, `4.2`, and its reply is read back to the ids. What the model names that is no chain's, number or plot is
dropped.

## The calls

Five, each with its part of `analyst/synthesis.md`, at a lowered effort (`low`, else `medium`):

- **suggest** reads the first question and every chain - its numbers by id, what its plots show, how it ended - and
  replies with a JSON object: every chain's mark and why (a line at most), and the numbers kept. It marks no plot
  (0399): each is marked as its chain. A chain it does not mark is left out.
- **outline** reads the chains that go in, each with its mark, and only the numbers and plots chosen - a number as
  its line, with no id: the call names none (0394). It replies with the title and two to six sections, each with its
  chains and its key plots. The reply is held to the marks: a section without a chain that goes in is dropped, a key
  plot stands in the first section that names it - a supporting plot in none -, and a key plot the reply has in no
  section in the first that holds its chain (0399); eight sections at most. A number a reply names all the same, or
  an outline kept from before 0394, is let go.
- **section** reads the title and every heading (this one marked), what is written so far and what is to come
  (0400), its chains - each with the chain it followed and how its result was established -, the numbers chosen -
  those kept of its own chains first, chain by chain - and the figures that will stand after it, numbered. It writes
  the next part of the account, two to four paragraphs as a rule, and cites a chain once for a passage, as
  `[chain 4]`.
- **closing** reads the sections, the chains' own limitations and the numbers, and writes the opening (three to five
  sentences: what the exploration set out to find, and what it found) and the limitations, a passage of one or two
  paragraphs.
- **ask** (0387) answers a question about a passage of the written document, in a few plain sentences (*Asking about
  the document*).

The outline, a section and the closing also read the person's instructions for the document, where there are any
(*Custom instructions*).

A reply that cannot be read is asked for once more, told what was wrong; a second ends the step on the reason in
words. **The numbers.** Every number in a section, the opening or the limitations must be one of the numbers kept
(or in a kept plot's caption), as `report.numbers_missing` checks a report; a citation and a figure's number are no
numbers. A text with another is written once more, told which; a number that stays is underlined on the page (the
document's `flags`), with a hover that says it is not among the numbers kept. It is not printed in the PDF.

Key plots stand after the first section that names them, numbered 1, 2, ... in order; the other plots kept are the
appendix, A1, A2, ... - in the order the person gave them in the outline (its `appendix`, 0394), then the rest by
their chains. The key numbers' table lists the numbers as the sections take their chains, then the rest kept; it
opens the appendix, and the plots follow it (0393).

## Custom instructions

Added in 0386. The product owner: the person should be able to state their preferences - what the highlight is, what
to emphasise or play down, what to give in detail - and have them fed to the model that writes the synthesis. Of
three mockups he chose A: one optional box at the Outline, over Write. (B had it at Pick as well, before the outline
is made; C made it the first card of the outline.)

- **The box.** *Custom instructions - optional*, at the Outline, over Write: the person has seen the plan when they
  write them. Empty, it says what it is for: "What to lead with, what to stress or play down, what to give in
  detail." A thousand characters at most.
- **Where they go.** With **Write**, to every call of the writing: each section, then the opening with the
  limitations. With an outline that is made: **Outline again**, or marks changed since the last one. They are the
  last part of the call's prompt, under `INSTRUCTIONS:`. The call that suggests the marks reads none: the box stands
  after it.
- **What a call is told of them** (`analyst/synthesis.md`). They are the person's wishes for the whole document, and
  the call follows those that bear on its own part: the plan; this section; the opening and the limitations. There
  they come before the call's own rules on length and style - in the outline, on the title, the sections and their
  order. They add nothing: an outline uses the chains and plots chosen and leaves none out; a text changes
  no number and adds no fact, cites its chains, and its reply keeps its form. A number that is not among those kept
  is sent back and, where it stays, marked, as before.
- **What they cannot reach.** The parts no call writes: the table of the key numbers, the figures, and where each
  part of the document stands. The page makes those, the same way for every synthesis, so a wish about them changes
  nothing. The product owner's first live use of the box asked for the table to go: the run's log shows the wish in
  every call of the writing, and no call could act on it. 0393 then moved the table for every synthesis.
- **Kept** on the record (`instructions`), as the page last sent them - with an outline or with the writing; a step
  that fails keeps nothing. They come back with the marks (`/synthesis/pick`), so the dialog opens with what it was
  left with: Change on a synthesis written, on to the Outline, and the box holds what it was written under. Typed
  and not sent, they go when the dialog shuts, as the outline's own changes do.
- **As typed.** The text is kept as the person typed it, its lines too, without the space around it
  (`instructed()`). The page takes it as it is typed, so the dialog drawn again shows it as it stands; the box is
  held while a step is made.

## Asking about the document

Added in 0387. The product owner: extend the highlights' Ask and Copy to the synthesis, so that a person can ask
about its content. The query box is out of sight behind the dialog; of three mockups for where the question is
typed he chose A, a line under the paragraph. (B was a line at the foot of the dialog, the passage quoted over it;
C moved the dialog aside to show the page's own query box.)

- **The bar.** Text selected in the document gets the page's selection bar, Ask and Copy (`selection.js`: the
  content pane and the document are its two places). Copy copies as anywhere.
- **Ask** opens a line under the passage's paragraph - in a list, at the end of the item -, the cursor in it: the
  question is typed where its answer will stand. Enter, or the button, sends it. Escape takes the line away and
  leaves the dialog; so does leaving the line with nothing typed - by the keyboard at once, by a press once the
  press is over and was a click on the document that selected nothing (0391: the dialog is not drawn again under a
  press, so the text pressed on can be selected and a button pressed is not lost).
- **The answer** is one call (`answer()`, the `ask` part of `synthesis.md`) on the document, the numbers it keeps,
  the chains it is written from and what was asked before: a few plain sentences, no number the document or its
  chains do not hold, nothing computed. It shows as it is written. What takes a new result, or the document written
  another way, is said and not attempted. No analysis starts.
- **The note.** The passage stays marked, and what was asked about it stands in a note under its paragraph: the
  newest answer open, each earlier question a line. One note is open at a time; a click on a marked passage opens
  its note, or shuts it. Words selected in a marked passage, or in its note, are asked about at that passage, and
  the answer joins the note. This is the Answer tab's look and behaviour, drawn with its tools (`ExplainUI.text`);
  the marks and notes `explain.js` handles itself are the content pane's alone. A selection that runs across a note
  holds none of its words: the note is veiled in its place while they are read, and nothing moves (0388).
- **Kept** with the synthesis (`asked` on the record), each exchange at its passage: the text as the page finds it
  again, and which of its occurrences in the document. A passage the document no longer has keeps its mark and its
  note at the document's foot. The PDF has neither marks nor notes. Written again, the document is another: what
  was asked about the one before goes with it, and the question before replacing says so.
- **A query.** On the hosted edition a question counts as one query, as a question about an analysis does (*Seat,
  chain and charge*).
- **Shut, the dialog holds nothing**: its marks and notes are not left in the page.

## Changing the document by hand

Added in 0389. The product owner: an Edit option beside Ask and Copy, so that a person can change some content. As
his mockup drew it, the paragraph opens where it stands, as plain text, with Save and Cancel.

- **The bar** has **Edit** after Ask and Copy where the text selected can be changed (`selection.js`: a place where
  text is selected may say which text a selection stands in; the content pane said none until 0390, when the
  report in the Answer tab became one - `edit.js`, whose box this dialog draws its own with: `EditUI.box`).
- **What can be changed**: the title, a section's heading, a paragraph of the opening or of a section, a point of
  the limitations. Not the key numbers' table, a figure or its caption, a heading every synthesis has, or what was
  asked.
- **A text is drawn block by block.** What stands between blank lines - a paragraph, a list - is a block, drawn of
  its own in a box that says which text it is a block of (`build.part`, `data-part`). Edit opens the text that
  holds most of the selection (0391, `ExplainUI.text.most`; until then the one it started in - the heading, where a
  paragraph was selected from its end to the line above).
- **The dialog is drawn whole** whenever what it shows changes, and stays where it was (0391): a plot's picture on
  screen is kept - made anew it came a moment later, and the document under a figure jumped by the figure's height
  when Ask or Edit was pressed -, and each list is scrolled to where it stood once the pictures, the notes and the
  box are in their place. A press that began in the dialog does not shut it, wherever it ends.
- **The box** stands where the block stood: the text as it was written - a chain cited as `[chain 2]`, which the box
  says stays a link -, in the text's own letters and as tall as its text. The cursor is in it, and the words
  selected are selected there where the text has them once, so typing replaces them. Save, or Cancel; Escape cancels
  and leaves the dialog. A title and a heading are one line, and Enter saves them. One text at a time: while a box
  is open no passage is asked about and no other text opened.
- **Save sends the text whole**, its other blocks as they are (`POST /synthesis/edit`). A blank line typed in a
  block makes two of it; a block emptied goes; each line of a point's box is a point. A title, a heading, and the
  one block or point a text has left are not left empty. Nothing is sent where nothing was changed.
- **The engine** (`edited()`) keeps the text as a written one is kept - the same bounds, a title and a heading on
  one line -, marks the numbers afresh, and says when the document was edited (`edited`). A number typed that is
  none of the numbers kept is marked on the page, as in a text the model wrote: the numbers marked are one function
  of the document (`flagged()`), the writing's and an edit's. The line under the title then says "edited" and the
  day, in the PDF too. No call is made: an edit is no query.
- **A document that has changed since the page read it** - written again, or edited in another window - is not
  edited. The request says when the document the page shows was written or last edited (`as_of`), and the engine
  refuses a text meant for another. The page says so; opened again, the document is the current one.
- **What was asked about the document stays.** A passage the changed text has no more keeps its note at the
  document's foot (*Asking about the document*).
- **Written again, the document is another**, and the edits go with the one before: the question before replacing
  says so. The text before an edit is not kept.

## The document and where it is kept

`<storage>/<user>/syntheses/<thread>.json`: the marks, the reasons, the outline, the marks it was made for, the
person's instructions, what was asked about the document, and the document - title, opening, limitations, sections
(heading, text, figures), the numbers' order and their parts, the plots' captions and labels, the chains by number
for the citations, the chains it is written from by mark, how many chains the thread had, when it was written and -
where a text of it was changed by hand - edited, and what its calls cost. Beside it
`<thread>.figures.json`, the plots the document shows as the page sent them: a Plotly figure as JSON text, or a PNG
data address. At most 40 MB of plots in all.

A thread has one synthesis. The record is written when the document is: it stays with the thread. A thread that is
not saved is discarded at the next sign-in, its synthesis with it (`web_app/cleanup.py`); a saved thread deleted, or
its last chain, takes its synthesis along.

**Saving** (0382). Until then, writing a synthesis saved its thread whole to Saved workflows, and said nothing: the
person was shown the document with the cross as the one way on, and could not tell whether it was kept. The product
owner had saving made a step of its own, and chose where it shows from mockups (B and D of four).

- *Writing saves nothing* in a thread that is not saved. The synthesis lives with its thread, to open again from the
  Workflow map, and goes with it.
- *Save*, in the document's bar after Change and PDF: a bookmark that reads **Save**. It saves the thread whole
  (`saveToFavourites('all')`, the save of every chain alongside), and the page says so. While it is stored the
  button reads *Saving…*; then the bar reads **Saved**, which is no button.
- *Any save of the thread takes the synthesis along*: a chain picked from the top bar's pill saves the thread too,
  and the clean-up keeps the synthesis of a saved thread.
- *A synthesis is saved where every chain it is written from is in Saved workflows* (`kept()`; a chain saved carries
  its mark on the page, `bookmark_type`). So in a thread that is saved already, writing one saves the thread again,
  quietly: a chain added since, and cited, is kept with the document. Without that, the clean-up would take the
  chain and leave a document citing it.
- *The Workflow map* shows it: the synthesis box carries the bookmark, empty until saved and filled after, and its
  panel has a tag, *not saved* or *saved*.
- *The top bar's pill* reads **Saved**, its bookmark filled, on any chain that is in Saved workflows: one picked
  ("Saved · Save as routine"), and one kept with its thread ("Saved with its thread"). Until 0382 it read Save on
  both, and marked only the one picked. Its menu is as it was.

## The routes

| Route | What |
|---|---|
| `GET /synthesis/<thread>` | the record, `{}` where there is none |
| `GET /synthesis/<thread>/figures` | the plots the document shows |
| `POST /synthesis/pick` | the chains as the synthesis reads them and the marks: suggested the first time, or when asked again; with them, the person's instructions as kept |
| `POST /synthesis/outline` | the outline: made where there is none, the marks changed, or asked again - then under the instructions the page sends, which are kept |
| `POST /synthesis/write` | the document, written under the instructions the page sends; the stream says how far it is (`synthesis_progress`) |
| `POST /synthesis/ask` | a question about a passage of the document, answered: the stream carries the answer as it is written, then everything asked so far |
| `POST /synthesis/edit` | a text of the document as the person changed it by hand: the record as it then stands, or `{"error": ...}` |

Each POST that makes a call is a stream, as an analysis is, and ends on `{"synthesis": ...}` or
`{"synthesis": {"error": ...}}`. The page lists the chains it shows (`{n, id, plots}`); the server reads them from
the record. An edit makes no call: it is answered at once.

## Seat, chain and charge

The calls run on the `Synthesis` seat where the configuration has one (the template has it in its four levels,
with the Rewriter's model), else on the Rewriter's. They are logged as the Synthesis's under one chain of the
synthesis's own, kept by the instance from its first call until the writing ends. The writing is a query - on the
hosted edition one synthesis is one query - and the chain is charged then, the calls of the marks and the outline
with it. The marks and the outline are authorised as a query is and not counted. A synthesis left unwritten is
charged when the instance goes, as a brief with no analysis is. A writing that failed settles its chain too; the
next synthesis starts a chain of its own. Usage lists the chain as "A thread's synthesis".

A question about the document (0387) is a query of its own, as a question about an analysis is: one call on the same
seat, logged as the Explainer's under a chain of its own, authorised, counted and charged when it ends
(`synthesis(..., beside=True)`). The chain of a synthesis being made is left as it is. Usage lists it as "A passage
or a plot explained".

A text changed by hand (0389) is no call, and no query: nothing is asked of the account, and nothing is charged.

Nothing else runs beside a step: the page holds a question, a set of next questions and a plain version while a step
is made, and the dialog does not open while an analysis runs or another call beside the analyses is made. They
share the instance's stream.

## The page

- **The Workflow map** (0375; the product owner chose B of four mockups: one dashed box that both started a
  synthesis and stood for it said little of what it was for). Once two chains have ended, and while no synthesis is
  written, a bar at the top of the map says "No synthesis yet: synthesise all chains into single document", with its
  button **Create Synthesis**, which opens Pick. The bar is the frame's, before the drawing and none of it, so
  zooming leaves it as it is (`wf-bar`). Once one is written the bar is gone, and the synthesis is a box over the
  chains, centred on them and joined to none, saying how many chains and the day (Open); writing it again stays in
  the dialog (Change). The pointer on the box lights the chains it is written from: key ones solid, supporting ones
  dashed, the others dimmed. Its panel names them and says how many plots and numbers it has. The box is the map's
  own, with the chain boxes' look (`wf-thread`); it is no chain box. The page asks for the thread's record once;
  when it comes, the drawer is drawn again only where it shows the Workflow map (`maps.js`, `follow(level)`). The
  map's foot and its two buttons are gone.
- **Plots** are pictures (0374): each drawn at the size it was made for (its own width and height, else 1100 by 450)
  at twice the pixels, and shrunk where it stands, so its words shrink with it and nothing overlaps; made once a
  plot. A thumbnail in Pick and in the outline, its caption cut to a few lines and whole under the pointer; a figure
  in the document as wide as the document, wider than its text, and the appendix one a row. A click on one opens the
  plot full size, in the page's own view of one (`showPlotFullscreen`, content-rendering.js): the figure live, to pan
  and zoom. Escape shuts that view before the dialog.
- **The outline's cards** (0394). A section's card holds its name and purpose, its chains in a line - chips, as
  before - and under them its plots as rows: a grip, the picture, what the document will call it (Figure 1; A1 in
  the appendix) over its caption, its ×. The rows stand in the order the document will show them, and the figures
  are numbered through the sections. A row dragged over another stands where it is let go: before that row where the
  pointer is over its upper half, after it over its lower; on the list and no row, at its end. While it is dragged,
  the row under the pointer carries a line on that side, and the row it was taken from is dimmed. Until then a plot
  dropped into a section went to its end, and its place there could not be changed. The appendix keeps the order its
  plots are given (the outline's `appendix`, which goes to the writing); a plot taken out of a section by its ×
  stands at the appendix's end. Under *Not in a section* stand the chains that go in and stand in none; with none,
  it is not there. Under the appendix, *Left out* holds the plots its × took out (0399), each a row with its grip and
  no ×, named by its chain; with none, it is not there either. At Pick a chain's plots are pictures with their
  captions and no switch; one left out in the outline is dimmed.
- **The dialog** covers the page past the rail and the top bar, as the code trace does. In the document a chain
  cited is a chip; a click shuts the dialog and the drawer and brings that chain on screen. Change goes back to Pick.
  A bar says how many chains were added since it was written; at its end stand Change, PDF and Save (0382).
- **Saved workflows**: the card of a thread with a synthesis has a Synthesis button beside Routine. It brings the
  workflow on screen, at the card's chain, and opens the dialog on it: the one dialog, with its steps and its bar
  (0385, `fromCard()`). Until then the button showed the document to read, the thread not loaded - no steps, no
  Change, no Save, and *Open the workflow* and PDF as its ways out. The product owner: the same synthesis looked two
  ways, and the card itself already opens the workflow. Not while an analysis runs: the page says why.
- **An opening's own state** (0385). Every opening starts from its own chains and marks. Before, they were set only
  where the thread had no synthesis yet, so a document opened on a page that had not written it - a page just loaded,
  or another thread's - kept what the last opening left: Change then drew Pick from marks that were not there, or
  from another thread's. And a step that does not start gives its hold back (`call()`): the hold keeps every
  analysis of the page from starting, and in the first live case it stayed until the page was loaded again.
- **PDF**: the export's own head, styles and print (`renderPdfHead`, `dressForPrint`, `printNode`), the figures as
  the same pictures on the print layout, one a row, the citations as quiet chips; the texts as they are kept, a
  document edited by hand saying so.
- **The document's parts** are listed once, in order (0393, `build.parts`): the opening, each section, the
  limitations, then the appendix's table and its plots - each with its name, the place the contents lead to, and its
  markup. The document, its contents and its PDF are made from that list, so the three cannot disagree; until then
  each stated the order for itself. The outline's fixed parts take their headings from the same words. A passage
  asked about is found by where its words stand in the document: on a synthesis written before 0393, a question
  about words that also stand in the table may show its note at the other place. What was asked goes when the
  synthesis is written again.

## Not done

- Memory does not read a synthesis yet. A saved thread's chains are memory as before; the document is not.
- An edit is not taken back: the text before it is not kept. Writing the synthesis again gives a fresh text.
- The key numbers' table and the figures are not edited by hand: they are the chains' own.
- One thread at a time: no synthesis across threads.

## Tests

`tests/analyst/test_synthesis.py` (the record, the calls, the store), `test_synthesis.js` (the page module on the
mini DOM), `test_app_path.py` (the routes, the seat, the chain and the charge), `test_documents_app.py` (the
cleanup); `test_explain.js` and `test_selection.js` (the tools lent, the bar's second place, its Edit); the stack
walk writes a synthesis of a thread of four chains in a real browser, under instructions typed into the box, asks
about it and changes a paragraph of it by hand; the gallery has its states (`synthesis_pick`, `synthesis_outline`,
`synthesis_doc`, `synthesis_saved`, `synthesis_appendix`, `synthesis_asked`, `synthesis_asking`, `synthesis_editing`,
`synthesis_edited`, `synthesis_bar`, `synthesis_map`, and `synthesis_left`: the outline's end with a plot left out).
