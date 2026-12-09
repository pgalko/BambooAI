# The token view — design v1.0 (2026-12-09; decided with the product owner; in BambooAI from 2.11.0)

A model writes token by token, and at each token it rates every piece of text it could write next. A server that
runs the model itself can say, for each token of a reply, how likely the model rated it and which others it
weighed. The token view shows that: a reply in colour, the tokens the model was sure of faint and green, the ones
it was unsure of strong and red. A click on a token shows the three choices the model had there. A choice can be
taken: the analysis then goes on from that token another way, as a branch (docs/BRANCH_DESIGN.md).

It is for a model on a server of one's own (vLLM). It is off unless switched on, and with it off nothing changes.

**Where it stands.** 0422 gives the dialog its Reply section, as plain text, for every provider. 0423 brings the
switch, the capture and the colours (sections 4 and 5). 0424 brings the engine of the branch from a token: a reply
with a start (sections 6.1, 6.2 and 7). 0425 brings the page's part: the *Branch* button, the card, the tab's row,
the map's mark (section 6.3). It also makes the engine ask again the very call that wrote the reply, under all that
reply was written under (section 6.2). 0426 is the release: BambooAI 2.11.0. 0427 sets down what was measured with the
product on a real server (section 3). 0428 shows the view among the README's pictures. Section 8 has the patches,
section 10 what is open.

## 1. Words

- **Token** — one piece of text as the model writes it: a word, part of one, a mark, the end of a line.
- **Choices** — the three tokens the model rated highest at a place, each with its share. The one it wrote is
  usually among them.
- **Sure, unsure** — the share the model gave the token it wrote. 96%: sure. 38% beside 35%: a close call.
- **Start** — the first part of a reply that is given to the model, which it goes on from: tokens kept from
  another reply, and then a token chosen by hand.
- **Kept token** — a token of a start that another reply wrote. **Chosen token** — the one a person took.
- **Token branch** — a branch that goes on from a token of a turn's reply. It keeps the turns before that turn.

## 2. Decisions (the product owner's, 2026-12-08)

1. **Where it lives.** The dialog behind the ⌘ on a turn's card. It showed the prompt; it now shows the reply too.
   No new button. A button on the cells of the Investigation tab was weighed and left: it reaches only the replies
   that ran a cell, not the report, and the model's thinking has no place there.
2. **What is shown.** The whole of what the model wrote, as written: its thinking, then the reply with its marker
   lines. Not the cell alone.
3. **Every token is coloured.** Green to red by how sure the model was, and faint to strong the same way, so the
   view reads without telling red from green.
4. **A token's choices.** A click on a token shows its three choices with their shares, and a *Branch* button on
   each one that was not written.
5. **Kept tokens stay coloured** and can be branched from. A line under them marks them; a chosen token is ringed.
6. **A token branch throws away what came after its token**, earlier choices included. So a branch carries the
   choices that still stand in the start of its turn, and no others (section 6.2).
7. **The left pane of a token branch** is a branch's pane as it is: the fold of the kept turns, the green card,
   the branch's own turns. The card is headed *Branch from turn 6, at a token* and has one line for each choice
   that stands. The clicks that led there are not shown.
8. **Whose branch.** A branch from a kept token is a branch of the chain that wrote that token.
9. **The map.** A token branch's first turn is a box after the turn before it, as every branch's first turn is.
10. **Apart from `--tokens`** (docs/TRAINING_DESIGN.md, section 14). That switch is the runner's, for training;
    this one is the page's. Neither changes what the other does.

11. **The switch** is a line in `.env`, `BAMBOO_TOKEN_VIEW=on`, off by default (settled 2026-12-09, by its use).

Proposed with these, and to confirm (section 10): the numbers kept when the reply is written; hosted models left
out at first; the two prompts shut when a call's tokens are shown.

The drafts were drawn on a canvas of six frames (*Token view mockups*, 2026-12-08), with an invented field trial.

## 3. What the servers give (tests of 2026-12-08 and 2026-12-09)

**The local server (vLLM)**, asked by plain requests from the product owner's machine:

- Every token of a reply comes with its share and three choices, the thinking included.
- A reply can be gone on from any of its tokens. The completions route takes the prompt and the reply's first
  tokens as numbers, and writes on. It does so inside the thinking as well as in the answer.
- The chat route cannot do it for this model: it refuses to continue a last message.
- The thinking ends with one token of its own. A reply that was gone on from comes back with its tokens as
  numbers, that one among them: by it the thinking is told from the answer.
- **The server does not give the same numbers twice while it is shared.** The same request with the same seed,
  sent twice while another job used the server, gave two replies that parted after 70 tokens. On the tokens they
  share, the numbers differ by up to about 0.1 in log terms. vLLM says so itself: no repeatable results by
  default, for the sake of speed. Its batch invariance mode (`VLLM_BATCH_INVARIANT=1`, in beta, slower) is the way
  to them. An idle server does not repeat itself either: see what was measured on 2026-12-09, below.

**A third probe, 2026-12-09,** of what the build rests on, on the same server:

- A reply read as a stream brings every token with its number, its share and three choices: 130 of 130, the
  thinking's 71 among them. In every piece the numbers and the shares pair up.
- The token that ends the thinking is one token. The piece it comes in carries no text, neither thinking nor
  answer: by that the capture tells it from both.
- The prompt as numbers, asked of the server for the messages (`/tokenize`), is the one the chat route builds, with
  a reasoning effort sent either way.
- A choice's number is had from its text: right for 40 of 40 written tokens, and for the five choices tried.
- A reply gone on from a chosen token comes as a stream, whole, with its numbers and its choices.
- On the wire a token with its choices takes about 540 bytes.

**Measured with the product, 2026-12-09,** on the same server with nothing else using it, the Analyst's seat at
temperature 0. Probes that call the product's own code were run after two analyses, each time on the newest replies of
the run log, and one branch from a token was made on the page:

- **The product writes a reply on.** Its own code went on from a token of the thinking three times, on two replies.
  Each new reply came whole, the longest of some six thousand tokens: the kept tokens first, every new token with its
  number, its share and three choices, the end of the thinking found. Two were turns with a cell to run. One had no
  action line: the model wrote it so. The session meets such a reply as it always does: it says so and asks again, at
  the cost of a turn.
- **The prompt is the first call's.** Rebuilt through `/tokenize`, it is number for number the prompt the chat route
  builds from the same messages (the server gives it back with `return_token_ids`), both times. The first reply of the
  branch made on the page was asked for with the system prompt, the user prompt and the effort of the reply it went on
  from.
- **The shares are the model's own,** from before the temperature and the other sampling settings. A choice that held
  70% was asked for again at the temperatures 0.5 and 1.5: it held 65.5% and 67.3% the first time, 70.2% and 72.7% the
  second. Taken after the temperature, the two would stand 20 points or more apart. It is vLLM's default
  (`--logprobs-mode raw_logprobs`).
- **The numbers cost about 2% of the speed.** The first call's own request, its reply held to 400 tokens, three times
  with them and three times without: the reply came 2.3% slower with them, and the three runs of either way stood
  within a quarter of a percent of each other. On the wire a token takes about 620 bytes with its number and choices,
  about 250 without.
- **An idle server does not repeat itself either.** One place asked six times in a row: the leading choice held
  between 28.4% and 33.1% the first time, between 31.2% and 36.8% the second. Seven places asked three times each: the
  shares stood up to 7.4 points apart the first time and 8.0 the second. At three of the fourteen places the shares
  did not move, and at one the first choice changed. One request with one seed, sent twice, wrote the same 127 tokens
  and then parted; the second time, the same 51.
- **A kept share is as near to the server's answer now as the server's answers are to each other.** The shares a reply
  was kept with, set against three new answers for the same place: up to 7.6 points from the nearest of them the first
  time, where the three stood up to 7.4 apart; 3.4 against 8.0 the second. As far as this server can tell, the model
  sees at a kept token what it saw when it wrote it.

What follows from the server not repeating itself:

- The colours are the numbers of the moment the reply was written. They are kept then, not asked for later.
- A branch keeps the same tokens up to the chosen one. The model's state behind them is computed anew, and is the
  same only as far as the server repeats itself. The page promises the same tokens, not the same state.
- A share is good to a few points. Two choices a point or two apart are a tie.
- A branch is one way the model goes on from the chosen token. Made again from the same token, it can go another way,
  at temperature 0 as well.

**A hosted model through OpenRouter**, one small model tried: numbers for the answer and none for the thinking,
and a started reply is not carried on. Asking for the numbers there also changes which provider answers. So
hosted models are left out at first.

## 4. The capture

As built (0423; `bambooai/token_view.py`, the vLLM adapter, the log manager):

- **The switch.** `BAMBOO_TOKEN_VIEW=on` in `.env`. Off by default, in both editions. A host takes it when it is
  made (`BambooAI.token_view`). A runner's episode turns it off for its host: the token view is the page's.
- **Which calls ask.** The Analyst's own, as with `--tokens`: its turns, and the report that is asked for when a
  run is closed. Only on a seat on vLLM: the wish is handed to the adapter call by call (`choices`), and no other
  adapter takes it.
- **The request** then also carries `logprobs: true` and `top_logprobs: 3`, and `return_token_ids: true` in its
  extra body. The reply is read as a stream, as before. With the switch off the request is what it was.
- **What is kept for each token:** the part of the reply it is of, its number, its text, its logprob, and the
  choices the server names there, each with its text and logprob. The part is what the token's piece of the stream
  carried: thinking, answer, or neither - the token that ends the thinking, the one that ends the turn. The
  tokens stand in the order written, as one run.
- **Whole.** A call's tokens are whole when as many came with a rating as the server counted. Tokens that are not
  whole are kept as they came, and the page says so.
- **Where.** Beside the run log, one file for each chain, one line for each call: `logs/<user>/tokens/<chain>.jsonl`.
  A line has a mark of its own, and the run log's entry of the call keeps that mark (`token_view`): by it the
  dialog's route finds the call's tokens. No token stands in the run log, which is read whole on every click on a
  ⌘ and must stay light; none stands in a run's record either.
- **Size.** About 0.1 MB for 1,000 tokens written, the thinking included. A run of 30 turns: several MB.
- **With `--tokens` in the same call** the request is one, and the record's `token_capture` is what it was.
- **A page's run that is recorded** (training on) notes each request as it went out: with the view on, the three
  fields stand in the note of an Analyst's request (`generation_params`). Nothing else of a record changes.
- **Never in the way.** A line that cannot be written leaves the call without a mark, and the run goes on.
- **The turn keeps the mark too** (0424): the model call hands it back, and it stands in the turn's `usage`
  (`token_view`). A turn a branch keeps carries it along. By it a token is traced to its turn.
- **Removed with the run log** (0425): when the run log is cleared - a new conversation does that - the folder of
  the tokens is removed with it. The marks that named their lines stood in the log's entries, and are gone.

## 5. The view

The dialog is headed *Prompt and reply*. Its sections, top to bottom:

| Section | Holds | Since |
|---|---|---|
| System prompt | the contract, as today, shut | |
| Turn prompt | data, question, note, cells, task, as today, shut | |
| Thinking | what the model thought before it answered | 0423; only where tokens were kept |
| Reply | what the seat wrote back, as written, its marker lines included | 0422, as plain text |

Where a call's tokens were kept (0423, as built):

- **The two prompts are shut** when the dialog opens, so that what the model wrote is in view. A click opens one.
- **A strip** stands over the thinking and the reply. Its first line says what the colours mean, with the scale
  in five steps. Under it, *Least sure*: the three tokens with the lowest share, each with where it stands, its
  share and the other choices the model had. A blank or a line's end is none of them. A click on one goes to the
  token and opens its choices.
- **The thinking and the reply** stand token by token, each token a piece of its own, a line's end shown where it
  was written. Their heads say how many tokens each has. A call without thinking has no section for it.
- **The colour** of a token is the share of the token that was written: green and faint where it is high, through
  yellow to red and strong where it is low. The page sets two numbers on the token, its hue and its strength; the
  stylesheet makes the colour of them, for each theme (`tokens.css`).
- **A token's choices** open on a click, under the token. They say where the token stands (*thinking · token 35
  of 38*) and list the model's first three choices with their shares, *written* beside the one the model wrote. A
  written token that was none of the three is listed after them. A second click shuts them, and so does a click
  elsewhere in the dialog. The *Branch* button beside a choice comes with 0425.
- **Tokens that did not come whole** are shown with a line that says so.

As built (0425):

- **A reply that had a start** shows which of its tokens are kept from the reply it went on from - a line under
  them - and which were chosen by hand - a ring. The strip says how many are kept and which were chosen. Each is
  still coloured by the share the model gave it, and can be gone on from again.
- **Branch.** In a token's choices, each choice that was not written and has text has a *Branch* button, while
  the token view is switched on. Pressed, the dialog shuts and the branch starts at once.

Where no tokens were kept - the switch off, another provider, a call made before - the reply is plain text, and
nothing is greyed out.

## 6. A branch from a token

### 6.1 In the engine

A token branch at token k of turn n is a branch after turn n-1, whose first reply has a start.

- **It keeps turns 1 to n-1**, exactly as a branch after turn n-1 does: the kernel goes back to that state, and
  the loop takes up from what that turn carried.
- **The prompt of turn n is the one the first run had.** Going on without a hint gives the very prompt the first
  run had at the next turn: that is the branches' own test. So the kept tokens stand in the context they were
  written in. A hint that turn n was made under is carried.
- **The start** is the reply's first k-1 tokens as numbers, then the number of the chosen token.
- **How it reaches the model.** The adapter asks the server for the prompt as numbers, puts the start after it,
  and asks the completions route to write on, as a stream. It tells the thinking from the answer by the token
  that ends the thinking. The session receives the reply whole - kept, chosen and new - and reads it as any reply.
- **The first turn of a run** can be branched at a token too: nothing is kept before it.
- **Only where the turn's tokens were kept:** a seat on vLLM, with the switch on when the turn was made.

As built (0424; `token_view.start`, the vLLM adapter, the model layer, the host, the session, the notebook):

- **What is asked.** `pd_agent_converse(chain_id, token)`, the token as the page will name it: the mark of the
  line the reply's tokens were kept as, the part and the place as the page shows them, and which of the model's
  choices is taken. No hint: a branch from a token needs none and takes none.
- **The turn before.** The host finds the turn that keeps that mark, and goes on after the working turn before it.
  The kernel goes to the state that turn left, as for any branch; before a run's first turn, to the state the
  chain before left. `Run.branch` then says turn 0.
- **The start is made from the kept line** (`token_view.start`): the reply's tokens before the place, as they
  were kept - those without text among them -, the choice taken, the token that ended the thinking in that reply,
  and the one that ended the reply.
- **Refused, each with its reason said:** a turn whose tokens were not kept; tokens that did not come whole, or a
  kept token without its number; the token the model wrote; a choice without text; the token view switched off;
  a seat whose server cannot write a reply on; and what refuses any branch (an analysis still running, other
  data loaded). Nothing starts then: no chain, no call.
- **Three requests.** `/tokenize` with the messages, `add_generation_prompt` and the seat's thinking control gives
  the prompt as numbers. `/tokenize` with the choice's text gives its number: a choice the server reads as more
  than one token cannot be taken, nor the token the reply ended with. Then `/v1/completions`, as a stream, with
  the prompt's numbers, the kept tokens' and the choice's, the seat's temperature and sampling, `logprobs: 3` and
  `return_token_ids`.
- **The reply's limit** is the seat's max tokens less what the start holds: the reply can be as long as the one
  it is taken from could.
- **Thinking and answer.** The completions route has no parser for the thinking. Where the start stands in the
  thinking, what comes is thinking until the token that ended the thinking in the first reply, and answer after
  it. That token's own text is neither. A choice that is that token ends the thinking there.
- **What the pane and the session get** is the reply whole: the kept thinking and the kept answer, shown once the
  server has begun to write, then what it writes. The session reads it as any reply.
- **The line of the reply's tokens** holds the kept tokens as they were kept, the chosen one and the new ones, and
  what a run keeps of the start (`start`).
- **Every later reply of the branch is the model's own.** A start is handed to one call.
- **That call is the one that asked for the reply the first time** (0425). Most replies are a turn's. Three are
  not: the report asked for when the turns ran out, the one asked for when a review found the answer established,
  and the one asked for after too many failed cells in a row. A branch from a token of such a report asks for it
  the same way, with the same prompt, and hands that call the start. As 0424 stood, the report was written from
  its first token and the start was dropped.
- **A review is kept, not written again** (0425). Where a review stood between the turn before and the reply, the
  reply was written under it. The branch keeps it with the turns - marked kept, shown in the fold - and reads it
  again: its verdict, what it cost. A branch under a hint has the review written again, as before: the reviewer is
  to read the hint.
- **Where a kept cell prints something else** when it is run again, the prompt is not the first run's to the
  letter: that is so for every branch, and its turn is marked as before.

### 6.2 What a branch carries

A branch from a token throws away everything after that token. Two cases:

- From a **kept** token: nothing of the branch on screen is left in the new one. It has one choice, its own, and
  it is a branch of the chain that wrote the token.
- From a token the branch **wrote itself**: the choice made earlier still stands in front of it. The new branch
  has both.

This is the rule hints follow already: a branch from a turn that an earlier branch only kept carries its own hint
alone (docs/BRANCH_DESIGN.md, section 4).

An example. Four clicks, each made in the reply of turn 6 of the chain that is on screen:

| Click | Made in | Token | The new branch carries |
|---|---|---|---|
| 1 | the original | 35 | the choice at 35 |
| 2 | branch 1 | 27, kept | the choice at 27 |
| 3 | branch 2 | 12, kept | the choice at 12 |
| 4 | branch 3 | 20, written there | the choice at 12, made in branch 3, and the choice at 20 |

**Whose branch (as built, 0424).** All four are recorded as every branch is: as a branch after turn 5, of the chain
turn 5 is a turn of - here the original. That is what the map draws (decision 9), and what the fold of the kept
turns says. Which chain a kept token was written in is told by the choices: each names the chain that was started
with it. Branch 4 carries the choice at 12 with *made in branch 3*. Decision 8 is kept by the choice, not by the
branch's own line.

**The record (as built).** `Run.branch` is `{of, turn, token}`: the chain, the turn before, and what a run keeps
of the start - `{kept, choices}`: how many tokens are kept, and the choices that stand, in order, each with its
place among the reply's tokens (`at`), the same as the page says it (`part`, `place`), the token taken (`chosen`),
the token it stands for (`instead_of`) and the chain that was started with it (`made_in`). The line of the
reply's tokens holds the same under `start`. A hint the reply was written under is carried: the one given at the
turn before included.

### 6.3 On the page

- **The token's box.** *Branch* starts the branch at once: there is no hint to type.
- **The left pane.** The fold of the kept turns, as today. Then the green card, headed *Branch from turn 6, at a
  token*, with one line for each choice that stands: where it is (*thinking · token 35*), and what was taken
  (*" mean" in place of " median"*). A choice made in an earlier branch says so (*made in branch 3*). Then the
  branch's own turns.
- **The Investigation tab's line** names the last choice. The arrows count a token branch as any branch.
- **The map.** The branch's first turn is a box after the turn before it, with the mark *token* where a hint's
  branch has *hint*. The panel says the choices that stand.

As built (0425; `agent-instructions.js`, `query-processing.js`, `branch.js`, `stream-pane.js`, the app's routes):

- **What the dialog is given.** Its route gives, beside a call's tokens, the mark of their line and whether the
  page may offer the branch. For a reply that had a start each token says what it is of it: kept, chosen, or
  written after.
- **The request** is the composer's own send. It carries `branch: {token: {mark, part, i, choice}}` and no text:
  nothing typed is read or emptied. While an analysis runs it starts nothing, and stops nothing.
- **The left pane**, as drawn. The card's head names the turn whose reply was gone on from. A choice made in an
  earlier branch says in which; the last one, the branch's own, does not. From a token of the first reply there
  is no fold: nothing is kept.
- **The turn is the card's.** The dialog reads it from the card its button stands on, on a chain shown again too.
  The server finds the turn itself, by the mark, and its word is the one the chain keeps: the chain and the turn
  gone on from, and what the run keeps of the reply.
- **The Investigation tab's row** says *From turn 6*, then the last choice: *token 35 of the thinking: " mean" in
  place of " median"*.
- **The map.** The first turn of the branch has the mark *token*; the panel has a row for each choice that stands.
  From a token of the first reply that turn follows no turn.
- **Elsewhere.** The code trace's head and the usage record say *from turn 6, at a token*. The trace's record and
  the run's facts carry that as `token: true`; the choices themselves stay on the run.
- **A thread opened again** shows the same: all of it is on the run's record.
- **A branch the server refuses** - the tokens not kept, other data loaded - leaves the chain as it stood: the
  chain begun for it goes, nothing is put in the composer, and the server's sentence is said.

## 7. Training mode

- The record's line of a call with a start says so, with what was kept and what was chosen. A reply with a start
  is not the model's own from its first token, and nothing that reads the record may take it for one.
- `--tokens` and the record's `token_capture` are untouched (decision 10). The runner starts no token branch.

As built (0424): the line of such a call has the field `reply_start`, with what a run keeps of the start. No other
line has the field: a record without a started reply is what it was, key for key. `raw_reasoning` and
`raw_content` hold the reply whole - kept, chosen and new. No capture is made of a reply with a start. The run
log's entry of the call has `reply_start` too.

## 8. The build

| Patch | What it brings |
|---|---|
| 0422 | The dialog shows what the seat wrote back: the Reply section, plain, for every provider. This document. |
| 0423 | The switch, the capture, the tokens' file. The view: the colours, the strip, a token's choices. |
| 0424 | A reply with a start: the adapter's way to the completions route, the session, the record. |
| 0425 | The branch from a token on the page: the button, the pane's card, the tab's line, the map. |
| 0426 | The release, 2.11.0: the version, the README's section and its variable, the switch as a line in a new `.env`. |
| 0427 | Documents only: what was measured with the product on a real server (section 3). |
| 0428 | Documents only: the view among the README's pictures, as tile 7 of a row of two. |

## 9. Tests

Each patch brings its own, in the suites of the files it touches, and one full round. The adapter's part is
tested against a stand-in server that answers as the local one did in section 3. The page's part is tested in the
browser suites and the gallery.

## 10. Open

- **To confirm with the product owner:** the numbers kept when the reply is written; hosted models left out at first;
  the two prompts shut when a call's tokens are shown (built so in 0423, and one line to turn round); whether the
  switch stays, now that the numbers are known to cost about 2% of the speed (section 3).
- **Why an idle server does not repeat itself** was not looked for, and vLLM's batch invariance mode was not tried on
  it.
- **A character written over two tokens:** how its pieces come in a stream is not probed. A token whose piece
  carries no text is left out of the view today, wherever it stands; the file keeps it, with its number.
- **How long a chain's tokens are kept:** as long as the run log's entries that name them (0425). A run log that
  is never cleared keeps them all: nothing prunes a single chain's file yet.
- **A thinking that never ended** (a reply cut inside it): gone on from, all that follows is taken for thinking,
  since no token is known to end it.
- **A reply that ends at the choice:** the token the reply ended with cannot be taken today. Ending a reply early
  is a branch of its own kind, and not built.
- **Another model, another server:** all that this document says of a local server was seen with one model on one vLLM
  server.
