# BambooAI

<a href="https://pypi.org/project/bambooai/"><img alt="PyPI" src="https://img.shields.io/pypi/v/bambooai"></a> <a href="https://pypi.org/project/bambooai/"><img alt="Python" src="https://img.shields.io/pypi/pyversions/bambooai"></a> <a href="LICENSE"><img alt="MIT" src="https://img.shields.io/badge/license-MIT-green"></a>

<img src="docs/images/logo.png" alt="BambooAI" width="150">

**Hosted version:** [bambooai.org](https://bambooai.org/)

BambooAI is an AI-powered data analysis workbench designed to make the analytical process transparent, reproducible and open to scrutiny. It gives you visibility into how an AI reaches its conclusions, along with the tools to inspect, challenge and refine its work.

At its core is an LLM Analyst working in a persistent Python environment. Given a dataset and a question, the Analyst explores the data, writes and executes code, examines results and develops its analysis iteratively. You can follow the investigation as it unfolds, ask follow-up questions, revisit earlier steps or branch into a different line of enquiry without losing the previous work.

BambooAI preserves the complete computational record: executed code, outputs, figures, intermediate results, working notes and model interactions. Numerical findings are linked to the code that produced them, while a code trace shows how results were derived. At the end of an analysis, the supporting computation is replayed in a fresh Python kernel to check reproducibility.

You retain control over the models, the depth of analysis and the direction of the investigation. Adaptive mode introduces a separate Reviewer model that can challenge assumptions, question the evidence and request further tests. Completed analyses can also be turned into reusable routines and applied to new datasets.

The underlying principle is simple: AI-generated analysis should be open to the same scrutiny as any other analytical work. Reproducible calculations are an important part of that, but the choice of methods, assumptions and interpretation must also remain open to examination.

![BambooAI: a run beside its data and the report's figures; the chain's code trace and the recipe of one of its numbers](docs/images/bambooai_app.jpg)

*1 · a run: the turns and cells on the left, the data on the right · 2 · the report's figures · 3 · the chain's code trace · 4 · the recipe of one of its numbers.*

![BambooAI: the Usage dialog - a month of analyses by day and by seat; one analysis's seats, calls in time and models](docs/images/bambooai_usage.jpg)

*5 · Usage: what a month of analyses cost and where the money and the time went, by day and by seat · 6 · one analysis: its seats, its calls in time, its models.*

![BambooAI: the token view - a reply token by token, coloured by how confident the model was; Synthesis - a thread of analyses written up as one document](docs/images/bambooai_tokens_synthesis.jpg)

*7 · The token view: each token of a reply coloured by how confident the model was. Allows branching and exploration of different trajectories. · 8 · Synthesis: a thread of analyses written up as one document, with its figures. Every finding points back to the chain it rests on.*

## Table of Contents

- [Overview](#overview)
  - [How the analysis works](#how-the-analysis-works)
  - [Inspecting and verifying the work](#inspecting-and-verifying-the-work)
  - [Review and user control](#review-and-user-control)
  - [Framing the question](#framing-the-question)
  - [From exploration to reusable analysis](#from-exploration-to-reusable-analysis)
- [Installation](#installation)
- [Quick Start](#quick-start)
- [Using BambooAI](#using-bambooai)
  - [Runs and actions](#runs-and-actions)
  - [Analysis modes](#analysis-modes)
  - [Reports and verification](#reports-and-verification)
  - [Follow-ups and plots](#follow-ups-and-plots)
  - [The Pathfinder](#the-pathfinder)
  - [Dictation](#dictation)
  - [Branching](#branching)
  - [The token view](#the-token-view)
  - [Synthesis](#synthesis)
  - [Saved analyses as memory](#saved-analyses-as-memory)
  - [Routines](#routines)
- [Configuration](#configuration)
  - [Environment variables](#environment-variables)
  - [Models and seats](#models-and-seats)
  - [Ollama](#ollama)
  - [vLLM](#vllm)
- [Data and integrations](#data-and-integrations)
  - [Documents](#documents)
  - [Intervals.icu context](#intervalsicu-context)
  - [Rider profile](#rider-profile)
  - [Dataset cache and Intervals.icu store](#dataset-cache-and-intervalsicu-store)
- [Where the Code Runs](#where-the-code-runs)
- [Command line](#command-line)
- [Model training and benchmarking](#model-training-and-benchmarking)
- [Architecture](#architecture)
- [Usage and logs](#usage-and-logs)
- [Development](#development)
- [Contributing](#contributing)
- [Contact](#contact)

## Overview

BambooAI is built around the idea that an AI-generated analysis should be something you can examine, reproduce and build upon. Rather than treating the final report as the only output, it preserves the analytical work that led to it.

### How the analysis works

A primary Analyst model investigates a question through a series of steps, using a persistent Python kernel. It can explore datasets, write and execute code, examine results, consult documents and external sources, and decide what to investigate next. Each step builds on what has already been learned.

The Python environment retains variables, dataframes and intermediate calculations throughout the investigation. Successful code executions are committed to the workspace; failed executions are rolled back to the previous state. Follow-up questions can reuse earlier work, while branching allows alternative approaches to be explored without losing the original analysis.

### Inspecting and verifying the work

BambooAI records the analytical process as it happens. The user can inspect executed code, outputs, figures, intermediate results, working notes and model interactions, including token usage, execution time and cost.

Numerical estimates are recorded alongside the computations that produced them. Reports reference those calculations, and an automatically generated code trace follows results through the underlying data transformations and intermediate steps.

Once an analysis is complete, BambooAI reconstructs the supporting computation in a fresh Python kernel and runs it again against the original data. This replay verification checks whether the reported numerical results can be reproduced.

Reproducibility is an important safeguard, but it does not establish that a statistical method was appropriate or that a conclusion was justified. BambooAI makes the underlying evidence available so those questions can be examined independently.

### Review and user control

The analytical workflow is configurable. Users can select models, reasoning settings and analysis depth, and intervene as an investigation develops.

In Adaptive mode, a separate Reviewer model examines the available evidence at regular intervals. It can challenge the Analyst's approach, request additional tests, question assumptions or recommend narrowing a conclusion. The Analyst and Reviewer operate under separate instructions and can use different models.

Other specialised roles handle supporting tasks such as document reading, figure generation and report rewriting. These roles can be configured independently.

### Framing the question

A sound analysis of the wrong question still misleads. The optional **Pathfinder** works on the question before
any code runs. It talks it through with you, like a tutor, and writes a short **brief**: what the answer is for,
what you expect, and what else could explain the result. It checks the brief against the loaded data and looks
through your saved analyses for earlier work on the same subject. The analysis is then held to the brief, and the
result is reported against it.

### From exploration to reusable analysis

An investigation does not have to end with a report. BambooAI can turn completed analyses into reusable routines, preserving the recorded method while allowing selected inputs to change. The original computation can be used to check the routine before applying it to new datasets, without requiring another LLM-driven investigation.

The application supports a range of commercial and open-weight models, including locally hosted models served through Ollama or vLLM. Python execution runs in an isolated container by default, independently of model inference. BambooAI can be deployed locally or used through the hosted service.

BambooAI originated in sports science and physiological data analysis, where repeated measurements, statistical uncertainty and the ability to trace results back to their source are particularly important. Its integrations with Intervals.icu, Endura and SweatStack reflect those origins, but the underlying analytical environment is general-purpose and works with ordinary tabular data, supporting documents and external sources.

## Installation

Requirements: **Python 3.11 or newer**, with **Docker** running (Docker Desktop on macOS and Windows,
Docker Engine on Linux). Docker is where the model-written code runs; see
[Where the Code Runs](#where-the-code-runs) for the alternative.

**Option 1, pip (recommended)**

```bash
pip install bambooai
bambooai serve
```

**Option 2, from the repository**

```bash
git clone https://github.com/pgalko/BambooAI.git && cd BambooAI
python3 -m venv .venv && source .venv/bin/activate
pip install -e .
bambooai serve
```

**Option 3, hosted.** [bambooai.org](https://bambooai.org) runs the same analyst as a service, with
nothing to install.

## Quick Start

1. Run `bambooai serve`. On first use, BambooAI creates `~/bambooai`, generates a `.env` file, builds
   the Docker executor image and opens the app at `http://127.0.0.1:5001`. The initial build can take
   several minutes while it installs the analysis stack, including pandas, NumPy, SciPy, statsmodels,
   scikit-learn, Matplotlib and Plotly.
2. Stop the app with Ctrl+C and add your provider key to `~/bambooai/.env`. An
   [OpenRouter](https://openrouter.ai) key covers the default `cost` preset. The `performance` and `max`
   presets also need an Anthropic key for their Claude seats. Web search and dictation run on OpenRouter as
   well, so the same key covers them.
   For local inference, see [Ollama](#ollama) or [vLLM](#vllm).
3. Start `bambooai serve` again, upload a CSV, Parquet, JSON or XLSX file, and ask a question. Choose
   *Quick*, *Deep* or *Adaptive* in the composer.
4. Use **Models & Compute** in the gear menu to select the `cost`, `performance` or `max` model preset.
   **Usage** shows cost, tokens and time by analysis, model and seat.

The working directory holds configuration and saved work:

```text
~/bambooai/
├── .env                              provider keys and settings, read at startup
├── LLM_CONFIG_template.json          model seats, presets, budgets and model properties
├── bambooai.sqlite                   chains, labels, usage, saved preset, encrypted integration credentials
├── config/<user>/LLM_CONFIG.json     generated configuration for the selected preset
├── storage/<user>/threads/           thread records: runs, cells, reports and replay results
├── storage/<user>/usage_ledger.jsonl  completed-analysis records for Usage
├── storage/<user>/favourites/        saved chains
├── storage/<user>/memory/            the saved analyses as one view, kept for the Pathfinder
├── storage/<user>/routines/          routine versions, runs and results
├── storage/<user>/context/           codebooks and coded Intervals.icu passages
└── logs/<user>/                      model calls, tokens, latency and cost
```

Unsaved threads are discarded on the next start; saved chains and usage records persist. Package
upgrades leave this directory intact. To use another directory, set `BAMBOO_HOME` in your shell
environment or pass `--home DIR` to `bambooai serve`. Executor datasets are stored separately in the
persistent Docker volume `bambooai-datasets`, or in the host directory specified by
`BAMBOO_EXECUTOR_DATASETS`.

## Using BambooAI

### Runs and actions

A question starts a **run** consisting of Analyst **turns**. Each turn receives the question, data
description, working notes, prior cells and outputs, and the remaining budget. Large outputs are
abbreviated in the prompt but remain available through `SHOW`.

| Action | Purpose |
|---|---|
| `CELL` | Execute a Python cell in the persistent kernel. |
| `SHOW n` | Reopen a previous cell's full output. `SHOW SAVED k` opens a saved analysis the brief names. |
| `NAMES` | Inspect variables in the kernel. |
| `SEARCH` | Search the web and return the findings with their sources. |
| `READ` | Read passages from attached documents or Intervals.icu context using the Reader seat. |
| `ASK` | Request input from the user; the answer continues in the next run. |
| `REPORT` | Finish the investigation and write the report. |

The Analyst follows [`analyst/contract.md`](analyst/contract.md), which asks for estimates and
uncertainty, the conditions under which findings hold, supporting cell references and explicit
limitations. It also asks for appropriate treatment of repeated observations, exclusions and causal
claims. These are instructions to the model, not a guarantee that its methods or conclusions are
correct. Calculations take place in `CELL`; report figures are generated afterward.

### Analysis modes

| Mode | Turns in `performance` | Dollar budget | Web searches | Review |
|---|---:|---:|---:|---|
| **Quick** | 4 | $0.30 | 2 | None |
| **Deep** | 15 | $1.50 | 4 | None |
| **Adaptive** | Up to 50 | $4.00 | 6 | Every 8 turns |

Turn limits and Adaptive review frequency come from `tier_properties` in `LLM_CONFIG_template.json`. The
dollar budgets and the web searches are set in the application, **not** in `tier_properties`; what the
searches cost counts toward the dollar budget. The Adaptive depth control can reduce the turn allowance
within the preset's limit.

In Adaptive mode, a separate `Reviewer` examines the work at intervals, including the code and outputs
supporting current results. It can request another test, narrow a claim or recommend reporting. A report
verdict only binds when the cited cells have been checked. The Analyst and Reviewer can use different models.

### Reports and verification

After `REPORT`, BambooAI performs several distinct steps:

- **Figures.** The `Figures` seat uses objects already in the kernel to create up to three Plotly
  figures, or returns `NONE`. Failed figure code can be retried up to three times; failures are
  disclosed in the report.
- **Report versions and export.** On request (**Simplify**, on the Answer tab) the `Rewriter` writes a
  second, less technical version of the Analyst's report, which is kept with the analysis. The Answer
  tab and PDF use the Analyst's report title. The PDF includes the question as understood by the
  Analyst, data source and window, date, mode, replay verdict, figures and citations.
- **Numerical checks.** The technical report's numbers are checked against recorded computational
  evidence; the rewritten report is checked against the technical one. Unmatched values are flagged, not
  silently corrected.
- **Reproduction.** Committed cells are replayed in order in a fresh kernel, through the last cited or
  figure-producing cell. Numerical outputs are compared with the original run. The closing card shows
  the verdict and number of values checked; replayed figures appear in **Plots**.
- **Code trace.** Built from committed code and kernel records, without an LLM. It traces each result to
  its cells, input data, intermediate values and choices such as seeds or thresholds. Open it from the
  closing card, a report's `[cell n]` citation, or the **Code trace** label on a cell. It documents *how* a result was obtained, not whether
  the method was sound. Its Steps view also says, in plain words, what each step did and what it showed:
  the `Rewriter` writes those two lines when the analysis ends, from the step's own record, and a sentence
  with a number the step did not print is left out. Where nothing of what a step did is left, *Did* gives
  the Analyst's own words; those are always one click away.
  See [`docs/CODEMAP_DESIGN.md`](docs/CODEMAP_DESIGN.md).
- **Reach report.** Records activity outside the supplied data: network hosts and transfer sizes, files,
  environment-variable names and spawned programs, with the responsible cells. It also marks refused
  cells and whether a resource was named in the question. Most activity is observed and reported;
  restricted-module use and access to cloud instance metadata can be refused. See
  [`docs/REACH_DESIGN.md`](docs/REACH_DESIGN.md).

These checks catch reproducibility and reporting problems; reproducing a calculation does not validate
its statistical design or interpretation.

### Follow-ups and plots

A follow-up continues from the Python state of the run it is asked from; a new question starts a fresh
workspace. In the app each run is a **chain**, and the chains of one conversation form a **thread**. If
the dataset changes, BambooAI starts a fresh kernel and keeps earlier chains as context, marked as using
other data. Replay and routines then use only calculations made on the current dataset. Data continuity
is determined from file and dataset metadata, not a byte-for-byte file comparison.

To ask what a passage means, select it in the **Answer**, **Code** or **Results** tab of a finished
analysis and press **Ask**. The question you type is answered in a few plain sentences, in a note under
the passage, which stays marked. No analysis starts: it is one short model call on the Pathfinder's
seat. To follow up, select words in the note or in the marked passage and press **Ask** again.

To change the report itself, select text in the **Answer** tab and press **Edit**. The paragraph opens
where it stands, as it was written; **Save** keeps your wording, Cancel leaves it. The report is
checked again as you save: a number you typed that no cell printed is named in the CHECK line under
it. What you saved is the report from then on - in the PDF, for follow-up questions, in Saved
workflows and in a synthesis written later - and the tab says when it was edited. Editing is free. No
copy of the earlier text is kept, so an edit cannot be undone.

A plot is asked about the same way: its chat button puts the plot on the query box, and the answer
stands under the plot. The plot's picture goes with the question when the Pathfinder's model, or else
the Analyst's, has `"multimodal": "true"` in `model_properties`; otherwise the answer is written from
the code and says so. To change a plot, ask for the change in the query box: that takes a new analysis.

### The Pathfinder

Switch **Pathfinder** on beside the mode control and type a question. Nothing runs yet. The Pathfinder talks it
through with you in the left pane, and the brief builds up on its own tab.

- **The question.** The top of the Brief tab is what the Analyst will be asked. The Pathfinder rewrites it as you
  talk, and you can change it with its pencil.
- **The brief.** Under the question: what the answer is for, what you think is going on, what you expect to see.
  Any line can be changed in place.
- **Checks.** What the brief rests on is looked up in the data and marked *holds*, *does not hold* or *cannot be
  checked*. The Pathfinder may also propose up to two other explanations; you tick the ones to test.
- **Figures.** Ask for a figure and a draft appears in the brief. It shows the kind of plot, its axes and what is
  plotted; the final look is the analysis's to choose. A draft drawn on made-up numbers is marked so. A figure you
  leave as it is keeps its draft, and a change to one starts from the draft you are looking at.
- **Follow-ups.** On a question that follows an analysis, the Pathfinder has that analysis's report and the figures
  you agreed for it, and the draft of a figure drawn before is drawn the same way. It also has the agreed figures of
  a saved analysis it finds.
- **Going back.** Each message or change is a step. Go back to any step and continue from there: the conversation
  branches, and the path you left stays on the **Pathfinding map** (see [Branching](#branching)).
- **Start analysis.** The question is first read without the conversation, as the Analyst will read it. If it
  points to something the Analyst does not have, the Pathfinder rewords it and you start again.
- **The result.** The Brief tab shows *How it turned out*: what you expected, and how each other explanation
  fared. The Answer, which you may share, does not show this.

After a run, **Next questions** on the *Run complete* card offers five ways to go on: refine focus, shift angle,
test boundaries, blend elements and follow emergence. Each way gives up to five questions drawn from what the
analysis found or left open. Change one if you like, then run it.

The Pathfinder's messages are a model's, so the brief is yours to correct. Its instructions are in
[`analyst/architect.md`](analyst/architect.md).

### Dictation

Press the microphone beside the send button and say what you want to ask. Press the red square when you are
done: your words appear in the query box as you said them, after anything already typed. Nothing is sent
until you press send, so you can read and correct them first. Esc throws a recording away, and a recording
stops by itself after three minutes. With the Pathfinder on it works the same way.

The recording goes to the `Dictation` seat's speech model (as shipped, OpenAI's GPT Transcribe on OpenRouter,
on the same key as the other seats) and is not kept: the logs hold its length, the words and the cost. At the
shipped model's price a minute of speech costs about half a cent; a take is logged with the next model call. The
microphone shows when `OPENROUTER_API_KEY` is set and the app is opened over https or on this computer
(`127.0.0.1`, `localhost`): a browser gives the microphone to no other address.

### Branching

You can go back and branch at three levels: the **thread**, and within a **chain** the **Pathfinder**'s conversation
and the **Analyst**'s turns. The original path is always kept, and each level has a map of its branches. **Maps** on
the left bar (Ctrl/Cmd+M) opens all three in one drawer: a switch at its top, or the left and right arrow keys, moves
between the thread's map and the two maps of a chain - the one on screen, or the one you click on the thread's map.
Click a box to read it in full in the panel beside the map; its **Go to** button, or a double click, takes you there
and closes the drawer.

| Level | Go back to | Continue with | Map |
|---|---|---|---|
| **Thread** | an earlier chain | a follow-up question | Workflow map |
| **Chain · Pathfinder** | an earlier step of the conversation about the brief | a different answer, or a change to the brief | Pathfinding map |
| **Chain · Analyst** | an earlier turn of the analysis | a hint | Analysis map |

- **Thread.** Open any chain with the chain arrows or from the Workflow map and ask a follow-up. It starts from the
  Python state in which that chain ended.
- **Chain · Pathfinder.** While a question is being framed, step back with the arrows on the Brief tab, on the
  Pathfinding map, or with the branch button on one of the Pathfinder's cards. The Pathfinder no longer sees the path
  you left.
- **Chain · Analyst.** Once an analysis has finished or been stopped, pick a turn on the Analysis map, or use the
  branch button on its card, and type a hint such as *keep the soil types apart*. The Analyst receives the turns up
  to that point and your hint, and writes a report of its own. The kernel returns to the state it held after that
  turn, so earlier cells are re-run only if that state is no longer available, and you pay only for the new turns.
  The branch keeps the original mode and brief and does not call the Pathfinder; where the hint and the brief
  conflict, the hint takes precedence. In the branch's left pane, the turns it keeps sit in one folded row above
  your hint. Arrows at the top of the Investigation tab move between the original and its branches.

Saving a thread keeps all its branches. An analysis can be branched only if it was made with version 2.9 or later
and its data is loaded; routine runs and questions about a plot cannot. See
[`docs/BRANCH_DESIGN.md`](docs/BRANCH_DESIGN.md).

### The token view

A model writes its reply one token at a time and weighs several candidates at each step. With the Analyst on a
[vLLM](#vllm) server and `BAMBOO_TOKEN_VIEW=on`, BambooAI keeps those weights. The prompt button on a turn's card
then shows the reply as tokens, each coloured by how sure the model was of it: green where it was sure, red where
it was not. A strip above the reply lists the tokens it was least sure of.

Click a token to see the other choices the model had there, each with its share. **Branch** beside a choice
continues the analysis from that token, with that choice in place of the one the model wrote: the reply is kept
up to there, and the model writes on. This is a [branch](#branching) of the Analyst's turns, started by a choice
instead of a hint. The left pane, the Investigation tab and the Analysis map show the choice, and a token the
branch kept can be branched from again.

The shares are the model's own, from before the temperature and the other sampling settings. Read them to a few
points: a vLLM server does not promise the same numbers twice, so two choices a point or two apart are a tie, and
a branch made again from the same token can go another way.

The tokens are kept with the run log and go with it when a new thread starts. The token view needs vLLM: a seat
on Ollama or on a hosted provider has none. See [`docs/TOKEN_VIEW_DESIGN.md`](docs/TOKEN_VIEW_DESIGN.md).

### Synthesis

A thread of many chains can be put together into one document: what the exploration found, which chains it rests
on, and how sure it is. Once two chains have ended, **Create Synthesis** at the top of the Workflow map starts one;
once written, it is a box above the chains. You choose what goes in; the model suggests and writes, and computes
nothing. No plot is drawn again.

1. **Pick.** Each chain is **Key**, **Supporting** or **Leave out**. The first time, one model call suggests the
   marks and says why. Open a chain to choose its numbers; a line of the thread can be left out whole. A chain's
   plots go with it: a key chain's into its sections, a supporting chain's into the appendix.
2. **Outline.** One call proposes a title and sections. Rename, reorder or remove them, and drag chains and plots
   between them. Each plot is a row: drag it to change the order. A plot in a section stands in the text; the
   appendix lists the others, and × there leaves one out. A plot left out waits under **Left out** and can be
   dragged back. Under **Custom instructions** you can say what the
   document should lead with, stress, play down or give in detail. The box is optional.
3. **Write.** The document is written as one account of the thread, from its first question to where it ended:
   each section goes on from the one before it; then come the opening and the limitations. All follow your
   instructions. Every number in the text must be one you kept: a section with another is written again, and a
   number that stays is underlined. Instructions shape the text; they add no facts.

The document cites its chains (a click opens one), shows the plots you chose - a click opens one full size -, lists
the numbers you kept in its appendix, and exports to PDF. Select text to **Ask** about it, **Copy** or **Edit** it. A
question is typed under the paragraph and answered there, in a note that is kept with the synthesis and left out of
the PDF. Edit opens the paragraph where it stands, as plain text: Save keeps your wording, and the document says it
was edited. **Save**, beside PDF, saves the thread with it; the thread's card in **Saved workflows** then has a
**Synthesis** button that opens it, on its workflow. A synthesis you do not save stays with its thread, and goes
with it. A thread has one synthesis; writing again replaces it, after asking. On the hosted service a synthesis
counts as one query, and so does each question about it; editing is free. See
[`docs/SYNTHESIS_DESIGN.md`](docs/SYNTHESIS_DESIGN.md).

### Saved analyses as memory

The analyses you save are the Pathfinder's memory. Deleting a saved workflow removes it.

While a brief is written, the Pathfinder can look through them, on its own once it knows the subject or when you
ask. What it finds is shown as exact quotes, each with its analysis and date. A quote that is not word for word in
the record is dropped. Where earlier analyses disagree, it says so and asks which way this one goes. Say *build on
this one* and the brief lists it. The Analyst then reuses its method and settings, and can open its report and
code; its numbers are history, not results of the new run. An analysis of another person's data is marked as such,
without saying whose.

Each look stops after two minutes or $0.50, and **Skip** ends it sooner. `tools/memory_view.py` and
`tools/memory_ask.py` read the same record from the command line.

### Routines

**Save as routine** turns a completed chain into a reusable Python method. The `Promoter` identifies up
to five adjustable inputs, such as dates or thresholds, without turning dataset identifiers into
parameters. Data-dependent values are expected to be computed from the data rather than hardcoded. See
[`docs/ROUTINES_DESIGN.md`](docs/ROUTINES_DESIGN.md).

The routine is saved with a verification state. When the original data is available, *run zero*
re-executes the method and compares its recorded `RESULT` lines. A version still verifying, or one
that fails verification, cannot run. If the original data is unavailable, the version is marked
**unverified** and can run without a verified run zero. A chain that used no dataset, such as a
simulation, is verified the same way and its routine runs without data: the inputs are the values
the code starts from, such as starting conditions, parameters or a seed. The routine keeps the
chain's code as written, with the adjustable inputs in place. A model-free check then tries a
shorter run of only the statements the tracked results and figures depend on, and keeps it for later
runs when it reproduces the same results and figures. For Intervals.icu data, the method is also
tried on a day, a week and a month of the original data, so you can see what a shorter interval will
return before running one.

The routine script runs without an LLM. Select an Intervals.icu athlete and a date window or calendar
interval (day, week, month or year), or a file from the Dataset cache, supply the inputs and run the
script. BambooAI checks the expected columns, auxiliary files and input values before execution. The
script runs one statement at a time: a step that cannot be computed on the new data costs only the
results that depend on it, which are left blank with the reason, and a window with no data is recorded
as an empty run. BambooAI records results, figures and differences from the previous run for the same
athlete (or from run zero). Differences are classified against the previous result interval (outside,
within, or not computed). The first run has no comparison; differences are never calculated across
athletes. Upload-based runs without an athlete form a single comparison group. In the Summary,
**All athletes** shows each athlete's results for the same week, month or dates side by side, and
offers the run for an athlete who has none. Cached data is reused when it covers the requested window.

## Configuration

### Environment variables

Set variables in `~/bambooai/.env`. Use full-line `#` comments; comments appended to values are not
supported.

| Variable | Purpose |
|---|---|
| `OPENROUTER_API_KEY`, `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, `GROQ_API_KEY`, `XAI_API_KEY`, `MISTRAL_API_KEY`, `DEEPSEEK_API_KEY`, `GEMINI_API_KEY` | Keys for the providers used by your seats. |
| `WEB_SEARCH_MODE` | `off` disables web search. Otherwise `SEARCH` is available whenever the `Web Search` seat's provider has its key. |
| `BAMBOO_LEVEL` | Initial model preset: `cost` (default), `performance` or `max`, until one is saved in the app. |
| `BAMBOO_COMPUTE` | `docker` (default) or `local`. |
| `EXECUTOR_PORT` | Published executor port (default `5055`). |
| `BAMBOO_EXECUTOR_DATASETS` | Host directory for executor data, instead of the `bambooai-datasets` Docker volume. |
| `EXECUTION_MODE`, `EXECUTOR_API_BASE_URL` | Use your own executor with `EXECUTION_MODE=api` and its URL. This overrides `BAMBOO_COMPUTE`. |
| `REMOTE_OLLAMA`, `REMOTE_VLLM` | Local model server base URLs, for example `http://localhost:11434`. |
| `BAMBOO_USER` | Identity for per-user paths (default `local`). |
| `BAMBOO_TRAINING` | `on` turns on [training mode](#model-training-and-benchmarking): runs are recorded, and the `run`, `episode` and `compare` commands work. Off by default. |
| `BAMBOO_TOKEN_VIEW` | `on` turns on [the token view](#the-token-view) for an Analyst on vLLM: its replies are kept token by token, with how sure the model was of each. Off by default. |
| `SWEATSTACK_CLIENT_ID`, `SWEATSTACK_CLIENT_SECRET` | SweatStack app registration; the integration is unavailable without these. |
| `APP_PORT` | Web app port (default `5001`). |
| `SESSION_COOKIE_NAME`, `FLASK_SECRET`, `LLM_CONFIG_ENCRYPTION_KEY` | Server settings; the last two secrets are generated on first use. |

### Models and seats

A **seat** is a model role such as `Analyst`, `Reviewer` or `Reader`. Each seat has its own model,
provider, reasoning effort and token limit. The working-folder `LLM_CONFIG_template.json` defines four
seat groups, `free_agent_configs`, `cost_agent_configs`, `performance_agent_configs` and
`max_agent_configs`, plus `tier_properties`, `search_engines` and `model_properties`.

The shipped `performance` configuration illustrates the structure (the keys and values below are kept as
defined in the template):

```json
"performance_agent_configs": [
  {"agent": "Analyst",                   "details": {"model": "claude-sonnet-5-5",                  "provider": "anthropic",   "reasoning_effort": "xhigh",  "max_tokens": 32000, "temperature": 0}},
  {"agent": "Pathfinder",                "details": {"model": "claude-sonnet-5-5",                  "provider": "anthropic",   "reasoning_effort": "medium", "max_tokens": 16000, "temperature": 0}},
  {"agent": "Figures",                   "details": {"model": "claude-sonnet-5-5",                  "provider": "anthropic",   "reasoning_effort": "low",    "max_tokens": 16000, "temperature": 0}},
  {"agent": "Rewriter",                  "details": {"model": "claude-sonnet-5-5",                  "provider": "anthropic",   "reasoning_effort": "low",    "max_tokens": 16000, "temperature": 0}},
  {"agent": "Synthesis",                 "details": {"model": "claude-sonnet-5-5",                  "provider": "anthropic",   "reasoning_effort": "low",    "max_tokens": 16000, "temperature": 0}},
  {"agent": "Reader",                    "details": {"model": "deepseek/deepseek-v4.1-flash-1017",  "provider": "openrouter",  "reasoning_effort": "low",    "max_tokens": 16000, "temperature": 0}},
  {"agent": "Memory Reader",             "details": {"model": "claude-sonnet-5-5",                  "provider": "anthropic",   "reasoning_effort": "low",    "max_tokens": 16000, "temperature": 0}},
  {"agent": "Memory Pieces",             "details": {"model": "deepseek/deepseek-v4.1-flash-1017",  "provider": "openrouter",  "reasoning_effort": "low",    "max_tokens": 16000, "temperature": 0}},
  {"agent": "Coder",                     "details": {"model": "deepseek/deepseek-v4.1-flash-1017",  "provider": "openrouter",  "reasoning_effort": "none",   "max_tokens": 16000, "temperature": 0}},
  {"agent": "Reviewer",                  "details": {"model": "openai/gpt-6.1-sol",                 "provider": "openrouter",  "reasoning_effort": "high",   "max_tokens": 48000, "temperature": 0}},
  {"agent": "Promoter",                  "details": {"model": "claude-sonnet-5-5",                  "provider": "anthropic",   "reasoning_effort": "medium", "max_tokens": 32000, "temperature": 0}},
  {"agent": "Web Search",                "details": {"model": "deepseek/deepseek-v4.1-flash-1017",  "provider": "openrouter",  "reasoning_effort": "none",   "max_tokens":  8000, "temperature": 0, "search_engine": "perplexity"}},
  {"agent": "Dictation",                 "details": {"model": "openai/gpt-transcribe",              "provider": "openrouter"}}
],
"tier_properties": {
  "performance": {"analyst_turns_quick": 4, "analyst_turns_deep": 15, "analyst_turns_adaptive": 50, "analyst_review_every": 8}
},
"search_engines": {
  "perplexity": {"per_search": 0.005, "parameters": {"engine": "perplexity"}},
  "parallel":   {"per_search": 0.001, "parameters": {"engine": "parallel", "mode": "fast"}}
},
"model_properties": {
  "claude-sonnet-5-5": {"capability": "reasoning", "multimodal": "true", "templ_formating": "xml",
                        "prompt_tokens": 0.002, "completion_tokens": 0.01, "cache_read_tokens": 0.0001, "cache_write_tokens": 0.0025,
                        "reasoning_style": "effort", "reasoning_efforts": ["low", "medium", "high", "xhigh", "max"],
                        "thinking_off": "between_tools", "no_sampling": true}
}
```

The default `cost` preset uses OpenRouter throughout (DeepSeek, with Claude Sonnet 5.5 for review);
`performance` uses Claude for several seats, and `max` moves those to Opus. Supported providers include
OpenRouter, OpenAI, Anthropic, Google, Groq, Mistral, xAI, DeepSeek, Ollama and vLLM.

`Pathfinder`, `Memory Reader` and `Memory Pieces` may be left out. The Pathfinder and the reader of the saved
analyses then use the `Analyst` seat, and the reader's second model the `Reader` seat. A config written before 2.9
names the Pathfinder's seat `Architect`, and one written up to 2.9 names `Web Search` as `Google Search Executor`;
both names are still read. `Dictation` may be left out too: a config without it uses the speech model shown above.

| Seat | Function |
|---|---|
| `Analyst` | Investigation, code execution and technical report. |
| `Reviewer` | Periodic review in Adaptive mode. |
| `Figures` | Plotly figures after the report; falls back to `Analyst` if absent. |
| `Rewriter` | The code trace's steps in plain words, at the end of each analysis; the plain-language report version, on request. |
| `Synthesis` | A thread's synthesis: the marks suggested, the outline and the document; see [Synthesis](#synthesis). Falls back to `Rewriter` if absent. |
| `Reader` | Targeted document and context reads (`READ`). |
| `Coder` | Codes Intervals.icu context against the codebook; falls back to `Reader`. |
| `Promoter` | Extracts routine inputs; falls back to `Analyst`. |
| `Web Search` | Answers the Analyst's `SEARCH` with sourced findings; see [Web search](#web-search). |
| `Dictation` | Writes down what is said into the query box's microphone; see [Dictation](#dictation). |

Seat fields are `model`, `provider`, `reasoning_effort`, `max_tokens` and `temperature`. The effort
names (`none`, `low`, `medium`, `high`, `xhigh`, or model-specific levels) are mapped to each provider's
interface. Every configured model must appear in `model_properties`, including pricing per 1,000 tokens
(cached tokens have separate rates), formatting (`xml` or `text`) and reasoning metadata. The template
uses the key `templ_formating` as written. Set `multimodal` to `"true"` for models that read images: a
question about a plot is sent with the plot's picture. `Dictation` is the exception: its seat is a `model` and
a `provider` (OpenRouter), and it needs no `model_properties` entry, since a recording costs what the provider
reports for it.

For short code or JSON replies, a lower reasoning effort may leave more of `max_tokens` available for
the actual answer. In particular, keep `Figures` at a low effort and give `Promoter` enough output
tokens. BambooAI generates `config/<user>/LLM_CONFIG.json` for the chosen preset and rebuilds it when
the template is newer.

### Web search

The `Web Search` seat answers the Analyst's `SEARCH`: its model searches the web and returns findings, each
tied to the page it comes from. The seat's provider decides how the search runs:

- **`openrouter`** (as shipped: DeepSeek V4.1 Flash) uses OpenRouter's web search with any model OpenRouter
  carries, on the same key as the other seats. `search_engine` names the engine: `perplexity` (the default) or
  `parallel`, both defined under `search_engines` with their price per search and the parameters sent to
  OpenRouter. Each search costs that price, on top of the model's tokens.
- **`gemini`** uses Google's own search with a Gemini model, for example `gemini-flash-latest`; it needs
  `GEMINI_API_KEY`, and the model's `grounding_search_request` is the price per search.

A figure counts as sourced only when the answer ties it to a page the search returned, and an answer given
without a search is not passed to the Analyst. A page keeps one number for the whole thread; the report cites
it by that number, each citation opens the page, and the report ends with the list of the pages it cites.
In the left pane the search's card shows its query and the same pages, by the same numbers.
To try the seat outside the app, run this in the working folder; it prints the searches, sources, tokens and
cost:

```bash
python -m bambooai.web_search "average wheat yield per hectare, world, latest year"
```

A working folder created before this version keeps its own template, with search on Gemini. To move it to
OpenRouter, copy the `Web Search` seat and the `search_engines` block from the packaged
`web_app/LLM_CONFIG_template.json` into it, in place of the `Google Search` seats.

### Ollama

Set a seat's provider to `ollama` in `LLM_CONFIG_template.json` and add the model to `model_properties`.
For example, an Analyst using `gpt-oss:20b`:

```json
{
  "agent": "Analyst",
  "details": {
    "model": "gpt-oss:20b",
    "provider": "ollama",
    "reasoning_effort": "high",
    "max_tokens": 16000,
    "temperature": 0
  }
}
```

```json
"gpt-oss:20b": {
  "capability": "reasoning",
  "templ_formating": "text",
  "prompt_tokens": 0.0,
  "completion_tokens": 0.0,
  "context_window": 65536,
  "reasoning_efforts": ["low", "medium", "high"]
}
```

- **Context:** `context_window` controls Ollama's `num_ctx`. Use at least 32,768 tokens for the Analyst
  (65,536 in this example). Without it, Ollama's default may be much smaller and long prompts can be
  truncated; BambooAI warns when detected. Ollama cloud manages context separately.
- **Reasoning:** `reasoning_efforts` lists the supported levels; `reasoning_effort` selects one. Check
  them with `ollama show <model>`. Models with only an on/off thinking switch use that instead; `none`
  disables thinking where supported.
- **Repetition penalty:** BambooAI sends `repeat_penalty: 1.0` to avoid Ollama's default penalty
  affecting code or structured output. Override it in `model_properties` if needed.
- **Cost:** Use `0.0` for local-model token prices. Ollama cloud use is governed by your Ollama account
  and plan.

Ollama defaults to `http://localhost:11434`. For a server on another machine:

```dotenv
REMOTE_OLLAMA=http://<server-address>:11434
```

Pull models on the server itself; for Ollama cloud models served through it, run `ollama signin` there.
To listen beyond the loopback interface, use `OLLAMA_HOST=0.0.0.0` and restrict the network to trusted
clients. All seats using `ollama` share this connection.

To use Ollama cloud without running a local server:

```dotenv
REMOTE_OLLAMA=https://ollama.com
OLLAMA_API_KEY=your_api_key
```

### vLLM

BambooAI connects to vLLM through its OpenAI-compatible API. The following is the tested setup for
Qwen3.8-27B, 8-bit quantisation, a 64k context and a single RTX A6000 (48 GB), using vLLM 0.30:

```bash
vllm serve ~/models/Qwen3.8-27B \
  --quantization fp8 --linear-backend marlin \
  --language-model-only \
  --compilation-config '{"mode": 0, "cudagraph_mode": "FULL"}' \
  --speculative-config '{"method": "mtp", "num_speculative_tokens": 2}' \
  --max-model-len 65536 --max-num-seqs 8 \
  --reasoning-parser qwen3 \
  --served-model-name qwen3.8-27b \
  --host 0.0.0.0 --port 8000
```

`--served-model-name` is the name used in BambooAI's configuration. `--reasoning-parser` returns
thinking separately from the answer. The example uses Marlin kernels for an Ampere GPU, disables vision
components with `--language-model-only`, uses CUDA graphs without `torch.compile`, and enables the
model's multi-token-prediction head. Remove the speculative configuration for models without that head;
adapt GPU-specific flags to your hardware.

Configure the seat and matching model properties:

```json
{
  "agent": "Analyst",
  "details": {
    "model": "qwen3.8-27b",
    "provider": "vllm",
    "reasoning_effort": "high",
    "max_tokens": 16000,
    "temperature": 0
  }
}
```

```json
"qwen3.8-27b": {
  "capability": "reasoning",
  "templ_formating": "text",
  "prompt_tokens": 0.0,
  "completion_tokens": 0.0,
  "context_window": 65536,
  "reasoning_efforts": ["low", "medium", "xhigh"]
}
```

Set `context_window` to match the server's `--max-model-len`. Unlike Ollama, vLLM refuses requests that
exceed the configured context; BambooAI can warn before sending them. With `--reasoning-parser`, effort
levels come from `reasoning_efforts` (Qwen3.8 uses `low`, `medium`, `xhigh`; Qwen4 `low`, `high`, `xhigh`);
unsupported choices are
mapped to a supported level, and `none` disables thinking. A reply that reaches the seat's `max_tokens` is
reported as cut off, as with the hosted providers. Use `0.0` token prices for a self-hosted server.

A seat may also carry `"sampling"`, for example `"sampling": {"top_p": 0.95, "top_k": 20}`: further sampling
settings, sent to the server as they stand.

Set its address in `.env`:

```dotenv
REMOTE_VLLM=http://<server-address>:8000/v1
```

If vLLM uses `--api-key`, also set `VLLM_API_KEY` in `.env`. With every seat on a locally hosted model,
LLM requests stay on your network; Ollama cloud, `SEARCH` and external data integrations still contact
their respective services. Running Python in Docker does not, by itself, keep model requests local.

## Data and integrations

- **Files:** CSV, Parquet, JSON or XLSX as the primary dataset, available as `df` in the kernel and
  browsable in **Data**. Additional uploaded files are available to cells by path.
- **Intervals.icu and Endura:** Add API keys in the app; credentials are encrypted in the working-folder
  database. Intervals.icu supports a separate key per athlete. **Settings → Intervals ICU** lists
  athletes linked to keys; the load dialog shows their cached data and proposes the next window from the
  last held day. Choose a date range to load activities, summary, intervals and wellness data, with
  optional context and profile files.
- **SweatStack:** OAuth integration, requiring `SWEATSTACK_CLIENT_ID` and `SWEATSTACK_CLIENT_SECRET`
  from your own app registration.
- **Web search:** `SEARCH` runs on the `Web Search` seat; see [Web search](#web-search).

### Documents

Attach up to **four documents per thread**, each up to **10 MB**, using the paperclip's **Document**
option. Supported formats are PDF, `.docx`, Markdown and text. Documents are parsed into numbered
passages (`D1.17` means passage 17 of document 1), with page or heading locators. Tables are exposed as
dataframes.

The **Documents** pill opens the document map and passages. The Analyst initially sees the outline,
tables and figure captions, not the full text. Inside the kernel, a document is exposed through
`D1.text`, `D1.page(n)`, `D1.grep(pattern, context=1)`, `D1.units(a, b)`, `D1.table(n)` and
`D1.outline()`.

The Analyst can also issue `READ` to ask the `Reader` seat about selected passages (up to
**three reads per run**). Quotations are checked against the parsed text, and reports can cite `[D1.17]`
alongside `[cell n]`. Citations preview the passage and link to it in Documents.

Files live at `storage/<user>/documents/<thread>/` and are deleted with their thread. Parsing uses
`pdfplumber` and `python-docx`. Scanned PDFs without a text layer are unsupported (no OCR), as is parsed
text over **2 MB**. Older seat templates without `Reader` still work, but `READ` requires adding that
seat.

### Intervals.icu context

With **Context** enabled in an Intervals.icu load (the default), BambooAI includes activity messages,
notes, calendar entries and planned workouts alongside the numerical data. Passages retain their date,
type, author's role and original text. The `Coder` reads them against a user-managed codebook and adds
labels, with English renderings of non-English passages kept beside the originals. Coded passages are
cached per athlete.

In the kernel, `CTX.frame()` returns passages and `CTX.codes()` their classifications. Use
`CTX.grep(pattern)`, `CTX.around(date, days=3)`, `CTX.between(a, b)`, `CTX.on(activity_id)` and
`CTX.text(ref)` to inspect context; search methods also accept `as_frame=True`. `READ CTX what` asks the
`Reader` to find relevant passages. The Analyst first receives a summary of passage counts, types,
languages and codes, not their full text. Reports quote passages under citations such as `[C.417]`,
identifying translated text as rendered. Code counts reflect model classifications, not verified facts.

A separate planned-workout dataset links prescriptions and targets with completed activities, including
compliance, duration, load, steps and structure. If no codebook entry fits a passage, the `Coder` can
assign a provisional code for review. The codebook UI lets you accept, rename, merge or reject
proposals, and import or export JSON. Changes affect subsequent loads; existing passages are not
automatically re-coded. See [`docs/CONTEXT_DESIGN.md`](docs/CONTEXT_DESIGN.md).

### Rider profile

**Rider profile** is enabled by default for Intervals.icu loads. It writes the athlete's settings
alongside the dataset: weight, height, resting HR and age, per-sport FTP and thresholds, zone
boundaries, power-duration estimates, custom zone definitions and custom-field metadata (types, units
and options). When present, a separate file contains time in custom zones per activity. Summary,
interval and wellness files retain custom fields, including option labels and their numeric values.

The profile excludes names, email and credentials. It records that 1 is the favourable end of each
wellness 1–4 scale and makes thresholds available in the Analyst's data description; the summary also
includes settings in force on each day. See
[`docs/RIDER_PROFILE_DESIGN.md`](docs/RIDER_PROFILE_DESIGN.md).

### Dataset cache and Intervals.icu store

The executor retains loaded frames, integration files and datasets written with `DS.save`. The
**Dataset cache** in the side rail groups them by source and athlete, with each dataset's span, contents
and size. Selecting an entry shows its files, columns and available actions:

| Action | Effect |
|---|---|
| **Load dataset** | Put the chosen window (*From → To*, or the *3 m · 6 m · 1 y* picks) on the Data tab. Days already in the cache are reused; missing days are fetched from Intervals.icu, which requires that athlete's API key. |
| **Clear dataset** | Remove it from the cache and the Data tab after confirmation. |
| **×** on a Data pill | Remove the dataset from the Data tab without deleting its cached copy. |

On an athlete's line, **Load all datasets** and **Clear the cache** do the same for everything held. The
Data tab shows one athlete at a time. Switching athletes clears the prior athlete's loaded pills
after confirmation and starts a fresh kernel; the earlier thread history remains. Loading Activities
brings its associated datasets into the same window. Routines reuse a cached load when it already covers
their requested window.

Under the cache, an incremental Intervals.icu store retains parsed activities, messages, laps, wellness
and calendar records, plus profile snapshots. A load retrieves the requested window's activity list,
fetches missing or changed details, and reuses older parsed data. Messages and laps from activities in
the last **60 days** are refreshed; wellness and calendar entries are merged. **Everything again**
forces a fresh fetch of the window.

Load limits are based on the **compute tier**, not the model preset:

| Compute tier | Maximum window per load | How far back you can load |
|---|---|---|
| Free | 3 months | 1 year |
| Plus | 6 months | 2 years |
| Pro / local edition | 1 year | 4 years |

Stored activities older than the tier's reach are pruned unless used by a load in the last **30 days**;
generated window files expire after a month. All executor data survives container and image upgrades in
`bambooai-datasets`. Set `BAMBOO_EXECUTOR_DATASETS` to use a host folder instead. To reset the
Docker-backed cache, remove the volume with `docker volume rm bambooai-datasets` after stopping its
consumers. See [`docs/DATASETS_DESIGN.md`](docs/DATASETS_DESIGN.md) and
[`docs/INCREMENTAL_LOADS_DESIGN.md`](docs/INCREMENTAL_LOADS_DESIGN.md).

## Where the Code Runs

By default, analysis cells, replay and integration data fetching run in the Docker **executor**
(`containers/executor/`), a Flask API with a persistent Python kernel. `bambooai serve` builds an image
tagged `bambooai-executor:<package-version>-<executor-build>` when needed, starts it on `127.0.0.1:5055`
with `/app/datasets` backed by the persistent volume, and stops it when the web app exits.
`--keep-executor` leaves it running; the app's **Restart** control restarts it.

Alternatives:

- **Local subprocess:** `bambooai serve --compute local` or `BAMBOO_COMPUTE=local`. No Docker required,
  but there is no container isolation and executor-hosted integrations are unavailable.
- **Your own executor:** Configure `EXECUTION_MODE=api` and `EXECUTOR_API_BASE_URL` in `.env`. Find the
  image built for your installed package with `docker images bambooai-executor` and substitute its tag
  for `IMAGE_TAG`:

```bash
docker run -p 5055:5000 -v bambooai-datasets:/app/datasets IMAGE_TAG
```

Restrict access to trusted hosts. The web server binds to `127.0.0.1` by default;
`bambooai serve --host 0.0.0.0` exposes it on all interfaces. Provider keys are read from `.env` at
startup rather than entered in the app; integration credentials are managed in the app. When using
remote models, requests may include dataset descriptions, code and outputs. Local execution is not the
same as local inference.

## Command line

```
bambooai serve [--home DIR] [--port N] [--host H] [--compute docker|local] [--keep-executor] [--no-browser]
bambooai init  [--home DIR]      create the working folder and its files without starting
bambooai where                   print the working folder
bambooai run TASKS --out DIR     training mode: run a list of tasks, each as an episode of its own
bambooai episode TASKS --out DIR training mode: run one task once
bambooai compare OLD NEW         training mode: put two result folders side by side in one table
```

The last three are described under [Model training and benchmarking](#model-training-and-benchmarking);
each has `--help`.

## Model training and benchmarking

BambooAI can supply the training of a small local model for the Analyst seat, and measure the result. In
**training mode** it records every run in full, runs lists of tasks from the command line, and compares two
setups. It does not mark answers and it does not train: a separate pipeline reads the records. Training mode
is for a self-hosted installation; the hosted service has none of it.

Turn it on in `~/bambooai/.env`, then restart `bambooai serve`:

```dotenv
BAMBOO_TRAINING=on
```

- **The record.** Every analysis leaves a folder with two files. `turns.jsonl` has one line per model call:
  the prompt, the reply as it came, how it was read, and what its cell did. `episode.json` says how the run
  ended, with its counts and checks. Analyses made in the app are recorded under `training/sessions/`.
- **Locked datasets.** The Dataset cache dialog gains **Lock what is on the Data tab**. It saves a copy that
  never changes under `training/datasets/<name>/`, so every run on it sees the same data.
- **`bambooai run`** runs a list of tasks, each in a fresh executor container, and writes a record for each:

  ```bash
  bambooai run tasks.jsonl --out runs/baseline --repeats 4 --workers 2
  ```

  `--config` names the model setup: the local model for a benchmark, or a frontier model as the teacher that
  writes training data. `--resume` goes on where a run stopped. `--tokens` adds the tokens of the Analyst's
  replies and their probabilities, from a vLLM server. `bambooai episode` runs one task once.
- **`bambooai compare`** puts two result folders side by side in one table:

  ```bash
  bambooai compare runs/baseline runs/trained
  ```

  With `--where source=field` only the tasks that carry that label are read: a value under a task's `metadata`.

A task is one line of JSON: a question, and the locked dataset it is asked on.

```json
{"task_id": "t-001", "prompt": "Which regime gave the highest mean yield?", "data": "field-trial-2026"}
```

The formats, every option and the contract for a training pipeline are in
[`docs/TRAINING_DESIGN.md`](docs/TRAINING_DESIGN.md). The document ships with the package:
`bambooai run --help` says where it is.

## Architecture

```
browser ── HTTP / SSE ── web_app (Flask) ── HTTP ── executor container (Flask API + persistent kernel)
                            │
                            ├── analyst/     the turn loop (session.py), the contract, the notebook,
                            │                the report, the reproduction run, routines, the context
                            ├── bambooai/    model adapters (models/), log manager, config builder,
                            │                the local store (db/local_store.py, SQLite), the hosts
                            │                of routines and of the context's coding pass
                            ├── delve/       the persistent kernel: a subprocess with a snapshot per
                            │                committed cell and rollback of a failed one
                            └── containers/executor/   the executor image
```

- [`analyst/session.py`](analyst/session.py) drives the turn loop using
  [`analyst/contract.md`](analyst/contract.md). Reports, replay, the code trace and routines are
  implemented under `analyst/`.
- [`delve/kernel.py`](delve/kernel.py) runs code in a subprocess and keeps a snapshot of every
  successful cell; failed cells roll back.
- [`bambooai/models/`](bambooai/models/) provides model adapters, reasoning-effort mapping and prompt
  caching. `bambooai/db/local_store.py` uses SQLite behind the same interface as the hosted Supabase
  store.
- `analyst/context.py`, `analyst/coder.py` and `containers/executor/intervals_store.py` implement
  training context, coding and incremental data storage.
- `analyst/architect.py`, `analyst/brief.py`, `analyst/steps.py`, `analyst/lookup.py`, `analyst/draft.py`,
  `analyst/cold.py` and `analyst/next_questions.py` implement the Pathfinder; `analyst/memory.py` and `analyst/reader.py` the memory
  made of saved analyses.
- `analyst/explain.py` answers a question about a selected passage of a finished analysis, or about one of its plots.
- `analyst/plain.py` puts the steps of a finished analysis into plain words for the code trace.
- `bambooai/record.py`, `bambooai/runner.py`, `bambooai/compare.py` and `bambooai/training.py` implement training
  mode: the record of a run, the runner of task lists, the comparison, and locked datasets.
- `tools/stack/` provides an offline test stack with scripted model responses and fake
  Intervals.icu/Endura services.

## Usage and logs

- `logs/<user>/bambooai_run_log.json`: model calls for the current thread, with seat, prompt, response,
  tokens, time and cost. Replaced when a new thread starts.
- `logs/<user>/consolidated_logs.json`: accumulated calls across threads, rotated at 5 MB.
- `logs/<user>/tokens/<chain>.jsonl`: with [the token view](#the-token-view) on, the tokens of the Analyst's
  replies in a chain, each with its share and the other choices. Removed when the run log is replaced.

The **Usage** dialog (gear menu) filters by the last 24 hours, 7, 30 or 90 days, or the current or
previous month. It compares cost, tokens, calls, time and analyses with the preceding period; breaks
metrics down by seat, model, mode or day; and offers per-analysis call timelines, raw records and CSV
export. Prompt-cache savings use recorded token accounting. The closing card opens a run's per-call
telemetry; each turn also exposes the exact prompt used. These figures come from logs, not
model-generated estimates.

## Development

```bash
git clone https://github.com/pgalko/BambooAI.git && cd BambooAI
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]" && python -m playwright install chromium

./run_battery.sh                                                  # unit suites: analyst, kernel, notebook, report, replay
python tests/analyst/test_app_path.py synthesis                   # one part of a long suite, with the parts it needs; --parts lists them
python tests/e2e/test_stack.py --edition local --compute local    # the real app, page and kernel; a scripted model, no network
python tests/e2e/test_stack.py --edition local --compute direct   # the same against an executor process
python tests/e2e/test_stack.py --edition local draft              # one scene of that walk, with the scenes it needs; --parts lists them
python tests/e2e/test_integrations.py                             # the loaders against the fake Intervals.icu and Endura; a routine run on the next window and the next race
python tests/e2e/test_local_store.py                              # the store survives a server restart
python tests/e2e/test_date_inputs.py                              # Chromium over the loaders' date inputs
python tests/e2e/test_load_foot.py                                # Chromium over the end of a load in the loaders' dialogs
python tests/e2e/test_selection.py                                # Chromium over asking about a selection, on the whole page
python tests/e2e/test_pill_strip.py                               # Chromium over the top bar's chip row
python tests/e2e/test_package.py                                  # the wheel in a fresh virtualenv; serve with a docker stand-in
python tools/render_gallery.py --out /tmp/gallery                 # every page state, both themes, for visual comparison
```

CI (`.github/workflows/ci.yml`) runs the test battery and builds the executor image on each push. The
browser suites and packaging test are run locally. Tags matching `v*` publish to PyPI through
`.github/workflows/release.yml`.

Further design and maintenance notes: [`docs/DESIGN_CHECKLIST.md`](docs/DESIGN_CHECKLIST.md),
[`docs/OSS_DESIGN.md`](docs/OSS_DESIGN.md), [`docs/ROUTINES_DESIGN.md`](docs/ROUTINES_DESIGN.md),
[`docs/CONTEXT_DESIGN.md`](docs/CONTEXT_DESIGN.md),
[`docs/INCREMENTAL_LOADS_DESIGN.md`](docs/INCREMENTAL_LOADS_DESIGN.md),
[`docs/CODEMAP_DESIGN.md`](docs/CODEMAP_DESIGN.md), [`docs/REACH_DESIGN.md`](docs/REACH_DESIGN.md),
[`docs/DATASETS_DESIGN.md`](docs/DATASETS_DESIGN.md), [`docs/USAGE_DESIGN.md`](docs/USAGE_DESIGN.md),
[`docs/ARCHITECT_DESIGN.md`](docs/ARCHITECT_DESIGN.md), [`docs/BRANCH_DESIGN.md`](docs/BRANCH_DESIGN.md),
[`docs/TRAINING_DESIGN.md`](docs/TRAINING_DESIGN.md) and [`HANDOVER.md`](HANDOVER.md).

## Contributing

Issues and pull requests are welcome. Keep changes small and readable, run the battery and the
end-to-end story before opening a pull request, and state what you tested.

## Contact

palo@bambooai.io · [Issues](https://github.com/pgalko/BambooAI/issues) ·
[Discussions](https://github.com/pgalko/BambooAI/discussions)

---

<sub>BambooAI 1.x was a Python library used from notebooks (<code>from bambooai import BambooAI</code>). Version 2 replaces it.
The 1.x releases remain installable with <code>pip install "bambooai&lt;2"</code>; the source is on the
<a href="https://github.com/pgalko/BambooAI/tree/v1">v1 branch</a>.</sub>
