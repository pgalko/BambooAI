# Training and benchmarking — design v1.0 (agreed 2026-12-06)

**Status.** Agreed on 2026-12-06 by the product owner and by the author of the training pipeline. Built: all
eight steps of section 18 (patches 0405 to 0413) and four small patches after them (0414 to 0417), and released
as BambooAI 2.10.0. 2.10.1 mends one fault of that release: a fresh install could not build the client for the
vLLM server (patch 0419, section 18). 2.10.2 mends another: a table that an integration loaded kept the name of a
file uploaded before it, and a lock wrote that name (patch 0420, section 18). 2.11.0 adds one field to a line of
`turns.jsonl`, on a call made in the page only: `reply_start` (section 11). Where the build settled more than
this text said, it stands under *As built* in its section.
The decisions stand in section 19. Before the release the pipeline's agent read the result, and the product owner
tried it on his own machines. What that corrected in this text is marked *after the review*; what was tried
stands in section 23.

**How it came about.** Five drafts in one day: the product owner's decisions, the pipeline author's review of
the second draft and answers to the fourth, and two tests on the serving machine (section 14).

**Readers.** The product owner: Part 1 explains the whole in plain words. The author of the training pipeline:
Parts 2 and 4 are the contract, and section 22 lists what is still open.

**Examples.** Every example uses an invented field trial: 120 plots over 6 seasons, three fertiliser regimes
(A, B, C), yield, soil type, season rainfall.

---

## Part 1 — In plain words

### 1. What this is for

A small model that runs on our own machines is to be trained to do the Analyst's work in BambooAI better. The
training is done by a separate pipeline, outside BambooAI. BambooAI has three jobs in it:

1. **Run questions without the page.** A list of questions, each with its data, run the way the page would run
   them, with nobody watching.
2. **Keep a complete record.** For every call to a model: exactly what was sent, exactly what came back, and what
   BambooAI did with the reply.
3. **Compare two setups.** The same questions under an old and a new model, prompt or version of the code, side by
   side.

The same three jobs serve three uses:

| Use | What happens |
|---|---|
| Benchmark | The task list is run under two setups, and the results are compared |
| Teacher data | The task list is run with a strong hosted model on the Analyst seat. The records of its good runs become training examples |
| Reinforcement learning, later | The local model runs each task several times and each run is marked. The records also carry the tokens the model chose and how likely it rated each |

What BambooAI does **not** do: write the tasks, mark the answers, build the training files, or train. Those
belong to the pipeline.

### 2. The four pieces

1. **The record.** BambooAI already logs every model call. Training mode makes that log complete and keeps it by
   run: one line per call, written as the run goes, and a summary at the end.
2. **Datasets that never change.** A dataset is a folder of files with a small description. Once made it is never
   updated, so a run today and a run in a month see the same data. Data that is loaded in the page is *locked*
   into such a folder from the Dataset cache dialog.
3. **The runner.** A command beside `bambooai serve`. It takes a task list, and runs each task through the same
   engine the page uses.
4. **The comparison.** A command that reads two result folders and prints one table.

```
   datasets (locked)   +   task list   +   setup (one config file)
                              |
                         the runner
                              |
            one episode per task and repeat, each in its own sandbox
                              |
                    the record of every run   <---  the pipeline's marker adds a mark
                              |
                       the comparison              (two result folders, one table)
```

### 3. How it is used

**To compare a new local model with the old one**

```
bambooai run tasks.jsonl --config old_model.json --out runs/old --repeats 3
bambooai run tasks.jsonl --config new_model.json --out runs/new --repeats 3
bambooai compare runs/old runs/new
```

**To make teacher data**

```
bambooai run train_tasks.jsonl --config teacher.json --out runs/teacher
```

The pipeline's marker then marks each run and picks the turns worth learning from.

**To let the local model try each task several times**

```
bambooai run train_tasks.jsonl --config local_sampling.json --out runs/attempts --repeats 8 --workers 4
```

With `--tokens` added when the reinforcement step needs them.

**To compare two prompts, or two versions of the code.** Two copies of the code. Each runs the same task list
into its own folder, and `bambooai compare` reads both. There is no option that swaps a prompt inside one copy.
2.10.0 is the first version that can be measured this way.

**To lock a dataset.** In the page: load the data as today, open the Dataset cache dialog, type a name under
*Training datasets* and press *Lock what is on the Data tab*. Section 8 has the rest.

### 4. Where the models and their settings are set

**In one config file per setup.** It has the same format as the file the app already uses
(`config/local/LLM_CONFIG.json` in the working folder). The easiest way to make one is to copy that file and change
the Analyst's line:

```json
{"agent": "Analyst",
 "details": {"model": "qwen4-35b-a3b", "provider": "vllm",
             "reasoning_effort": "high", "max_tokens": 16000, "temperature": 0}}
```

The runner takes the file with `--config`. Every result folder keeps a copy of the config it ran with, so a result
always says which models and settings produced it.

| Setting | Where it is set |
|---|---|
| Which model a seat uses, and through which provider | the seat's line in the config file |
| Reasoning effort | the same line: `reasoning_effort` |
| Longest reply, thinking and answer together | the same line: `max_tokens` |
| Temperature | the same line: `temperature` |
| Thinking off | the same line: `"reasoning_effort": "none"` |
| Other sampling settings of a vLLM server, such as `top_p` and `top_k` | the same line: `sampling`, for example `{"top_p": 0.95, "top_k": 20}`. The object goes to the server as it stands, through the request's extra body, so BambooAI keeps no list of the server's names. `temperature`, `max_tokens` and the thinking control keep their own fields and are not read from it. New in 2.10.0, read for vLLM only |
| A model's prices, its effort levels, its context size | the model's entry under `model_properties`, in the same file |
| Turn limits of Quick, Deep and Adaptive | `analyst_turns_quick`, `analyst_turns_deep`, `analyst_turns_adaptive`, in the same file; or `max_turns` on one task |
| Mode, web search, figures | on the task (section 9) |
| Keys, and the address of the local model's server | `.env`, as today: `ANTHROPIC_API_KEY`, `OPENROUTER_API_KEY`, `REMOTE_VLLM` |
| Repeats, how many at once, tokens | on the command: `--repeats`, `--workers`, `--tokens` |

One file per stage of the work, for example:

| Stage | File | What it says |
|---|---|---|
| Baseline of the local model | `local.json` | Analyst on vLLM, with the effort and max tokens it will be served with, temperature 0 |
| Teacher data | `teacher.json` | Analyst on a hosted model, through Anthropic or OpenRouter |
| Several attempts per task | `local_sampling.json` | as `local.json`, with a temperature above 0 and, where wanted, `sampling` |
| Reinforcement step | the same file, run with `--tokens` | the served name of the model under training |
| Final test | `local.json` and `trained.json` | the two setups that are compared |

An episode that trains or tests the Analyst calls the Analyst seat and, for a `READ` of the notes, the Reader
seat. So a config file needs those two seats and no others. Every config names the same Reader, on one fixed
model (decision 22). On vLLM a Reader's call never thinks, whatever its line says. In the page nothing changes:
the models come from the level chosen in the account dialog and from the working folder's
`LLM_CONFIG_template.json`, as today.

### 5. What stays as it is

- **Off by default.** With the switch off nothing new is written, shown or sent.
- **Nothing a model reads changes.** No prompt is touched. A test proves that the prompts with the switch on and
  off are the same, byte for byte.
- **The hosted service.** The switch is dead there, in the code: a setting alone cannot turn it on (section 16).
- **The page** changes in one place, the group in the Dataset cache dialog, and only in training mode.
- **No database change, no migration.** One small read-only addition to the executor (image v80).
- **The design checklist** (`docs/DESIGN_CHECKLIST.md`). C5 holds: no benchmark word or example enters anything a
  model reads, because nothing a model reads changes. C6 holds: no structure is added to the harness. G1, the
  comparison at equal spend, gets its tool.

### 6. Vocabulary

| Word | Meaning |
|---|---|
| Training mode | The switch that turns all of this on (section 7) |
| Setup | What is being measured: a version of the code plus one config file |
| Dataset | A folder of files with a description; never changed once made |
| Lock | To save what is on the Data tab as a dataset |
| Task | One question plus the name of its dataset |
| Episode | One run of one task |
| Attempt | A repeat of the same task; attempts are numbered from 0 |
| Record | What an episode leaves: a line per model call and a summary |
| Mark | A marker's verdict on one episode, written by the pipeline |
| Seat, turn | As elsewhere in BambooAI: a role a model fills; one step of the Analyst |
| Thinking text | What a model writes before its answer, when the provider returns it |
| Tokens | The small pieces a model writes in; for reinforcement learning the record keeps which were chosen and how likely each was rated |

---

## Part 2 — The contract

### 7. The switch

One line in the working folder's `.env`:

```
BAMBOO_TRAINING=on
```

Absent or `off` is normal use. With `on`:

- every analysis run from the page leaves a record (section 11) under `training/sessions/`;
- the Dataset cache dialog shows the group *Training datasets* (section 8);
- the commands `bambooai run` and `bambooai compare` work. With the mode off they stop with one line that says how
  to turn it on.

Where `AUTH_MODE=auth0`, the hosted service, the mode is off whatever `.env` says, and the log says so once. The
switch is read by one function, and every part asks that function.

Everything training mode writes stands under one folder of the working folder:

```
training/
  datasets/     the locked datasets
  sessions/     the records of runs made in the page
  runs/         a place for the runner's result folders (any other place works too)
```

### 8. A dataset: a folder that never changes

```
training/datasets/field-trial-6-seasons/
  dataset.json
  primary.parquet
  files/soil_survey.csv
  documents/trial_protocol.pdf
```

```json
{
  "schema_version": "1.0",
  "name": "field-trial-6-seasons",
  "locked_at_utc": "2026-12-06T02:10:00Z",
  "bambooai_version": "2.10.0",
  "source": {"kind": "upload"},
  "files": [
    {"role": "primary", "path": "primary.parquet", "shown_as": "field_trial.csv",
     "rows": 720, "columns": 9, "sha256": "…"},
    {"role": "auxiliary", "path": "files/soil_survey.csv", "placed_at": "soil_survey.csv", "sha256": "…"},
    {"role": "document", "path": "documents/trial_protocol.pdf", "sha256": "…"}
  ]
}
```

**Roles.** `primary`: the main table, at most one. `auxiliary`: a file beside it. `context` and `codes`: the notes
written beside the data, and their codes. `codebook`: the person's list of codes, kept with a dataset that has
codes, so that the count of codes in the prompt reads as it did in the page. `document`: an accompanying
document.

**Data from an integration** has `"source": {"kind": "integration", "integration": "…", "subject": "…",
"window": ["2026-01-01", "2026-06-30"]}`. Its files keep, in `placed_at`, the place the page gave them under the
user's datasets folder.

**The rules**

1. A dataset is never changed. A refresh is a new dataset under a new name. Locking refuses a name in use.
2. The main table is saved as it stood in memory, column types included. A run on the locked copy starts from
   the same table as the run in the page did.
3. Each file is put before the model where the page had it (`shown_as`, `placed_at`), so the data block of the
   prompt reads the same.
4. Each file has a fingerprint (SHA-256), written at the lock and checked before every run. A file that differs
   ends the episode as an infrastructure fault, never as a run.
5. A run is given the listed files and no others.

**Made by hand, or by a generator.** The same folder. Its `dataset.json` needs only `name` and, for each file,
`role` and `path`:

```json
{"name": "field-trial-gen-0042",
 "files": [{"role": "primary", "path": "field_trial.csv"},
           {"role": "auxiliary", "path": "soil_survey.csv"},
           {"role": "context", "path": "context_notes_2026-01-01_to_2026-06-30.csv"},
           {"role": "codes", "path": "context_codes_2026-01-01_to_2026-06-30.csv"}]}
```

What is left out is filled in at the run:

- `shown_as` and `placed_at` default to the file's own name, as for an upload.
- `sha256` is computed and written to the record. `rows`, `columns` and `locked_at_utc` are not needed.
- The main table may be `.csv` or `.parquet` (also `.json`, `.xlsx`). A CSV is read by the executor exactly as a
  CSV that a person uploads in the page, with the column types it infers. Where exact types matter, parquet.

**What a generator must know about the files' names.** BambooAI tells what an auxiliary file is by how its name
begins, not by the role in `dataset.json`:

| A file whose name begins | Is read as | Must hold |
|---|---|---|
| `context_notes_` | The notes written beside the data. The prompt gets a map of them, the kernel gets `CTX` | A CSV with the columns of `docs/CONTEXT_DESIGN.md`, section 3.1. Needed at least: `id` (`C.1`, `C.2`, … in date order), `kind`, `date`, `text`. Useful: `author_role`, `lang`, `text_en`. A column that is absent is read as empty |
| `context_codes_` | The codes on those notes | A CSV with the columns of section 3.2 of that document: `id` (the note's), `code`, `tone`, `quote`, `status`, `direction`, `basis`, `about`, `day` |
| one of the loader's own prefixes (`AUX_KINDS` in `analyst/routines.py`) | That loader's kind of file | A generator avoids these prefixes unless it means them |
| anything else | A file the person attached | Any table |

A dataset has at most one notes file and one codes file. Without a `codebook` file the seed list of codes that
ships with BambooAI is used. A file's role must say what the first two rows of the table say of its name: see
*As built (patch 0415)* below.

**Locked in the page** (training mode only). The Dataset cache dialog gets one group:

- *Training datasets*: the locked datasets, each with its name, what it holds, its size and the day it was locked.
- A name box and one action, *Lock what is on the Data tab*.
- One line: *Training mode is on. Runs in the page are recorded.*

Locking saves the main table, the files on the Data tab, the notes with their codes, and the documents attached
to the thread. To use a dataset on another machine, copy its folder. There is no remove action; a dataset no
longer wanted is deleted as a folder.

Windows and people are varied the way loading already works: the Dataset cache dialog loads any window whose days
it holds with no download (3 m, 6 m, 1 y, or dates), and each window that is wanted is locked under its own name.

**As built (patch 0407).**

- **A dataset with a `document`** is run since patch 0410 (the lock, below). Until then the runner refused one.
  The first task bank has none (decision 19).
- **A file's fingerprint** is checked where the description gives one. Where it gives none, the file's own is
  taken at the run and written to the record. A listed file that is not there is the same fault as a changed
  one: `dataset_changed`.
- **Where the files stand.** The main table is named by `shown_as`. Every other file stands at
  `datasets/<user>/<placed_at>` as the kernel sees it, and the prompt shows that path. `<user>` is the name the
  page has for the person on that machine: `local`, unless `.env` sets `BAMBOO_USER`. So a file reads at the same
  path in an episode as in the page. `placed_at` may hold folders; it may not lead out of the user's files.
- **A `codebook` file** is put where the notes' codes are counted from.
- **A description is checked for its form before anything runs**: a name, a list of files, a known role and a
  path for each, at most one main table, one notes file, one codes file and one list of codes.

**As built (patch 0410): the lock.**

- **In the page.** With training mode on, the Dataset cache dialog has the group *Training datasets* under its
  lists: the locked datasets, a name box and the action *Lock what is on the Data tab*. Each dataset shows its
  name, what it holds, its size and the day it was locked. Enter in the name box does what the button does.
- **A name** is made of letters, digits, dots, dashes and underscores, and begins with a letter or a digit. A
  name in use is refused: a dataset is never changed.
- **The folder** is `training/datasets/<name>/` in the working folder: `primary.parquet`, the other files under
  `files/` at the place each had under the user's files, the documents under `documents/` as they were uploaded,
  the person's list of codes as `codebook.json`, and `dataset.json`. It appears under its name whole, or not at
  all.
- **`dataset.json`** has `bambooai` (`version`, `commit`) where the example above shows `bambooai_version`: the
  same two facts as in a record. `subject` is not written for data from an integration, because the page does
  not know it.
- **The main table** is fetched from the executor as parquet by a new read-only route, `GET /cache/export`
  (image v80). The same route hands back a file beside the table as its bytes: the route that was there reads
  text and stops at 8 MB. Where the kernel runs on this machine the table is written from memory.
- **A main table shown with no name** (data from an integration) is locked with `"shown_as": ""`, and a run
  shows it with no name, as the page did. The name of a file is the uploaded table's alone: until 2.10.2 the
  name of a file uploaded earlier in the same session stayed above the integration's data in the page, and the
  lock wrote it as `shown_as`.
- **The person's list of codes** is locked where the Data tab holds notes.
- **Documents** are those of the thread the page is on. In an episode they are attached to the episode's thread
  in the order listed, by the function the page's upload uses, and so are numbered anew: D1, D2, and so on. A
  document that a thread would refuse (its kind, its size, a fifth one) stops the episode before it starts.
- **The same prompt.** A test locks a Data tab that holds a table, a file, notes with their codes, the list of
  codes and a document. It runs an episode on the locked dataset and holds the episode's first prompt against
  the page's: the same text, to the letter.
- **A run in the page on locked data** says so: `input_spec.dataset` in its record is the dataset's
  description, while the Data tab holds what was locked. A changed Data tab is no longer that dataset.
- **Only what was locked in the page is listed** in the dialog. A folder made by hand or by a generator has no
  time of locking and is not shown there.
- **The two routes** are `GET /training/datasets` and `POST /training/lock`. They exist only where training mode
  is on. On the hosted service they do not exist and the group is not drawn, whatever the switch says.
- **An executor image from before v80** cannot hand the table back. The lock then says so, and what to do:
  restart `bambooai serve`, which builds the new image.
- **A config that holds no seats** is refused by `run` and `episode` before anything runs. The template of seats
  by tier in the working folder is such a file. The page's own config is `config/<user>/LLM_CONFIG.json`.

**As built (patch 0412): the lock's answers.** After the product owner's first use of the dialog:

- **The line under the action answers the last press, and nothing else.** It goes when the dialog is opened
  again, and the name in the box with it. It goes when a name is typed.
- **With no name** the answer is *Give the dataset a name.*
- **A name is looked at before anything is fetched.** One that is refused costs no export of the table.
- **After a refusal** the cursor stands in the name box.

**As built (patch 0415): a notes file is held to its name.**

- **What was wrong.** A file with the role `context` under another name than `context_notes_…` was accepted.
  A host knows the notes by the file's name alone, so the run went through with no notes, and nothing said so.
- **The rule.** A description is refused where a file's name and its role disagree: a `context` file whose
  name does not begin with `context_notes_`, a `codes` file whose name does not begin with `context_codes_`,
  and an `auxiliary` file whose name begins with either.
- **The name that counts** is the one the file is placed under: the last part of `placed_at`, which is the
  file's own name unless the description says otherwise.
- **Where it is asked.** In the one function that reads a description, so before anything runs. `episode` and
  `run` stop with a line that says what the name must begin with. A lock reads what it wrote the same way, so
  what a run would refuse is not locked.
- **What it does not touch.** A dataset without notes. A `document`, the main table and the list of codes:
  none of them is a file beside the table. The loaders' other names: the rule knows the two names of the notes
  and nothing else.

**As built (patch 0416): the lock's answer is plain text.** The line under the action stood
in the framed box of the dialog's other status line, that of a load from the cache. In this group it is text
alone, with no frame and no padding of a box, and its colour says what kind of answer it is. The status line of
a load keeps its box.

### 9. The task list

A text file with one task per line (JSON Lines):

```json
{"task_id": "ft-001",
 "prompt": "Which regime gives the highest yield once soil type is accounted for?",
 "data": "field-trial-6-seasons",
 "mode": "deep", "max_turns": 15,
 "metadata": {"split": "dev", "family": "adjusted-comparison"}}
```

(Shown on several lines for reading; in the file it is one line.)

| Field | Required | Meaning |
|---|---|---|
| `task_id` | yes | Unique in the file. Names the result folder |
| `prompt` | yes | The question, as a person would type it |
| `data` | yes | A dataset's name, looked up under `--data-root`; or a path to a dataset folder, absolute or relative to the task file; or `null` for a question without data |
| `mode` | no | `quick`, `deep` or `adaptive`. Default `deep` |
| `max_turns` | no | Default: the mode's limit in the config |
| `search` | no | Web search. Default `false` |
| `figures` | no | The figures step after the report. Default `false` |
| `metadata` | no | Anything. Copied to the record as it is. The comparison can read a part of the list by it (section 13) |

Not in 2.10.0: a brief, a follow-up question, a model per task.

**As built (patch 0407).** A field the list above does not name is refused, so that a misspelt one is not passed
over. `task_id` must be able to name a folder. Each id is used once in a file, and an empty line is passed over.

### 10. The runner

```
bambooai run TASKS --out DIR [options]
```

| Option | Meaning | Default |
|---|---|---|
| `--config FILE` | The setup's config file (section 4) | the working folder's |
| `--data-root DIR` | Where dataset names are looked up | `training/datasets` |
| `--repeats K` | Attempts per task | 1 |
| `--workers N` | Episodes at once | 1 |
| `--resume` | Skip what is finished; run again what ended on an infrastructure fault | off |
| `--only ID,ID` / `--limit N` | Part of the list | all |
| `--meta KEY=VALUE` | Copied to every record; may be given several times | none |
| `--time-limit SECONDS` | The longest one episode may take | 3600 |
| `--compute docker\|local` | As for `serve`: a container, or a kernel on this machine with no isolation | `docker` |
| `--tokens` | Ask the model's server for tokens (section 14) | off |

**What one episode does**

1. Checks the dataset's fingerprints.
2. Starts a fresh executor container.
3. Puts the dataset's files into it by the routes the page uses.
4. Asks the question through the entry the page uses (`BambooAI.pd_agent_converse`). Web search and the figures
   step are off unless the task turns them on. The number check and the replay always run.
5. Writes the record as the run goes, and the summary at the end.
6. Removes the container.

It never waits for a person. If the Analyst ends on a question to the person, the episode ends there and is
recorded as `asked`.

**One seat, with one exception.** In an episode the only model calls are the Analyst's turns. Off unless the task
asks: web search, the figures step. Always off: the steps put into plain words, the plain version of the report,
next questions. The reviewer runs in the `adaptive` mode only. The exception is a `READ` of the notes or of a
document: it is answered by the Reader seat, which every config names the same (decision 22; section 21,
point 14).

**Kept apart.** One process per episode, with a working folder of its own. One container per episode. The dataset
folder is only read. Nothing reaches the person's own threads, usage or logs. One failing episode never stops the
batch.

**Containers.** Each is started with a port that Docker picks, and the runner reads the port back, so several
episodes starting at once cannot ask for the same one. Each carries a label naming its result folder. It is
removed when its episode ends, also when the time limit is reached or the command is interrupted; a command that
was killed outright leaves containers behind, and the next `run` on the same folder removes those by the label.

**Waiting for the model.** Before the first piece of a reply arrives there is no limit, because a model may think
for minutes and a request may wait its turn on the server. Once a reply has begun, a silence of 120 seconds ends
it (`BAMBOO_STREAM_IDLE_TIMEOUT` in `.env`). The episode's own time limit bounds the whole.

**A request that stalls** (after the review).

- Connecting to the local model's server takes 30 seconds at most. A server that cannot be reached, a connection
  that dropped, a 5xx while the server reloads and a 429 while it is saturated are asked again after 5, 10 and 20
  seconds. If that fails too, the episode ends on a fault of the machines.
- A request that never brings its first piece is not ended by itself, and the time limit is looked at between
  two model calls only. The batch ends such an episode 300 seconds after its time limit and removes its container
  at once. `--resume` runs it again.
- So `--time-limit` is set on purpose: from the `duration_seconds` of a baseline run, with room. Not too tight:
  an episode that reaches the limit between two calls ends as `aborted`, an ending of its own that is not run
  again.

**The result folder**

```
runs/new/
  run.json               the setup: version, commit, the config used, the task file's fingerprint, the options
  batch_index.jsonl      one line per finished episode
  episodes/ft-001/0/     task ft-001, attempt 0
    turns.jsonl
    episode.json
    grade.json           written later by the marker (section 12)
```

**How the command ends**

| Exit code | Meaning |
|---|---|
| 0 | Every episode reached an ending of its own, good or bad |
| 2 | One or more episodes ended on an infrastructure fault. `--resume` runs those again |
| 1 | The batch could not start: a bad task file or config, no executor, the mode off |

`bambooai episode` runs one episode. `run` starts it once per episode; it can also be used for a single try.

**As built (patch 0407): `bambooai episode`.**

```
bambooai episode TASKS --out DIR [--task ID] [--attempt N] [--config FILE] [--data-root DIR]
                 [--meta KEY=VALUE] [--time-limit SECONDS] [--compute docker|local] [--home DIR]
                 [--tokens]
```

- **`--task`** names the task where the file holds more than one. The record goes to
  `DIR/episodes/<task>/<attempt>/`. An episode that is run again replaces its earlier record.
- **`--config`** defaults to the config the page uses in the working folder: `config/<user>/LLM_CONFIG.json`.
- **It ends with** 0 where the run reached an ending of its own, good or bad; with 2 on a fault of the machines
  around it, which is to be run again; with 1, and a line that says why, where it could not start or was
  interrupted.
- **An episode that was no run**, because the dataset was not as described or no executor could be started,
  leaves an empty `turns.jsonl` and a summary that says why.
- **The time limit** is counted from the moment the question is asked. Starting the container and putting the
  files come before it. At the limit the run is stopped before its next model call and ends as `aborted`, with
  the reason; that is an ending of its own. A call that never returns is not cut short by it: the batch of step
  4 ends such a process.
- **Its working folder** is `work/` in the episode's own folder (since patch 0408; a temporary folder before),
  removed when the episode ends. Nothing but the record's two files stays. The container has no datasets volume,
  so nothing of the person's own data is in it.
- **Usage.** The command takes the keys and the model server's address from the working folder's `.env`, and
  writes no usage row, thread or log of the person's own.

**As built (patch 0408): `bambooai run`.**

```
bambooai run TASKS --out DIR [--repeats K] [--workers N] [--resume] [--only ID,ID] [--limit N]
             [--config FILE] [--data-root DIR] [--meta KEY=VALUE] [--time-limit SECONDS]
             [--compute docker|local] [--home DIR] [--tokens]
```

- **One process per episode.** The batch starts `bambooai episode` once for each episode, as a process of its
  own. What that process prints goes to `episode.log` in the episode's folder.
- **Before anything runs** the batch reads the whole task list and every dataset's description. A bad line, an
  id that `--only` names and the list does not hold, or a dataset that cannot be read stops it with one line.
- **The config is copied.** The result folder holds `config.json`: the config file as it was when the batch
  began. Every episode reads that copy, so a change to the original during a long batch changes nothing.
- **`--resume`** goes on in a folder that holds a run. Without it, such a folder is refused. The task list and
  the config must be the ones the folder began with: their fingerprints are held against `run.json`. It passes
  over every episode whose summary names no fault of the machines. It runs the others: those that ended on such
  a fault, those with no summary, those never started. The options are the ones given now, so a larger
  `--repeats` adds attempts to a folder.
- **The index** gains a line when an episode ends. An episode that was run twice has two lines, and the last
  one stands.
- **An episode that does not end.** The episode's own time limit stops a run between two model calls. Where
  its process is still there 300 seconds after that limit, the batch ends it with everything it started, and
  removes its working folder and its container. The batch writes that episode's index line itself: `aborted`,
  with the fault `time_limit`. There is no summary, and `--resume` runs it again.
- **Interrupted.** On Ctrl-C, or a plain kill, the batch starts no further episode and tells the ones under way
  to end. Each removes its container and leaves its lines and no summary. It has no line in the index, and
  `--resume` runs it again. `bambooai episode` used alone ends the same way. A command killed outright
  (`kill -9`) can do none of this: see *Containers* above.
- **Containers** carry two labels: `bambooai.run=<result folder>` and `bambooai.episode=<task>/<attempt>`. The
  batch removes the folder's containers before it starts and when it ends. The image is looked for once, before
  the episodes, and built there where it is absent.
- **One command at a time for a result folder.** Nothing stops a second one, and it would remove the
  containers of the first.
- **What it prints.** A line for each episode as it ends, then one for the whole: how many ended, how many by
  themselves, how many are to be run again.
- **`--tokens`** is there since patch 0411 (section 14).

### 11. The record of a run

**`turns.jsonl`**: one line per call to a model, written when BambooAI has finished acting on the reply. A line,
shortened and wrapped for reading:

```json
{"schema_version": "1.0", "episode_id": "ft-001-0-6f1c", "task_id": "ft-001",
 "call_index": 3, "turn": 4, "seat": "Analyst", "step": "turn",
 "timestamp_utc": "2026-12-06T02:14:09Z",
 "provider": "vllm", "model_requested": "qwen4-35b-a3b", "model_served": "qwen4-35b-a3b",
 "request_messages": [{"role": "system", "content": "…"}, {"role": "user", "content": "…"}],
 "generation_params": {"temperature": 0, "max_tokens": 16000, "reasoning_effort": "high"},
 "raw_content": "###STEP###\n…\n###NOTE###\n…\n###ACTION###\n```python\n…\n```",
 "raw_reasoning": "…",
 "finish_reason": "stop",
 "usage": {"prompt_tokens": 9120, "completion_tokens": 1405, "reasoning_tokens": 610,
           "cached_prompt_tokens": 6100, "cost": 0.0},
 "latency_ms": 18400,
 "parse_status": {"state": "valid", "valid": true, "notes": []},
 "action": {"type": "cell", "accepted_payload": "…the code that ran…"},
 "execution": {"status": "success", "state_committed": true, "cell_id": 3,
               "error_type": null, "error_message": null,
               "stdout": "…", "truncated": false, "logged_results": ["…"], "seconds": 0.8},
 "infra_error": null,
 "token_capture": null}
```

| Field | Meaning |
|---|---|
| `call_index` | Counts every model call of the episode, from 0 |
| `turn` | The Analyst's turn the call belongs to; `null` for a call outside the turns |
| `seat` | The seat that made the call, by its name in the config |
| `step` | `turn`: a turn of the analysis. `forced_report`: the report asked for when the run was closed; it is the Analyst's call and is recorded like a turn, tokens included. `read`: the Reader's call behind a `READ`. `search`: the call behind a web search. `review`, `figures`, `plain`, `rewrite`: the steps of those names. `other`: any other call |
| `request_messages` | The messages as BambooAI built them: one system message, one user message. A server that speaks the OpenAI form (vLLM, OpenRouter) is sent exactly these. For other providers the adapter turns them into the provider's form. An attached picture is recorded as a placeholder |
| `generation_params` | What was sent with the messages, as it was sent: `temperature`, `max_tokens`, the seat's `sampling`, and the thinking control of **this** call (section 21, point 3). For vLLM that is the level's name as the server got it, or `chat_template_kwargs: {"enable_thinking": false}` when thinking is off |
| `raw_content` | The reply's text, before any parsing |
| `raw_reasoning` | The model's thinking text where the provider returns it, else `null`. It is never put into a later prompt |
| `finish_reason` | `stop`; `length`: cut at the max tokens; `declined`: the provider's own filter refused; `null` where the adapter does not say |
| `usage` | As the provider reports it. `reasoning_tokens` where it is reported |
| `parse_status.state` | `valid`: one action, as written. `repaired`: BambooAI took an action from a reply that broke the format. `lost`: no action could be taken, and the turn was spent. `valid` is `true` only for the first |
| `parse_status.notes` | Why. Repaired: `several_actions` (the first ran), `tool_call_form`, `unmarked_report`, `loose_marker` (a marker line written loosely, as `###ACTION`; `raw_content` holds it as written), `bare_cell` (the reply was one python block and nothing else, taken as the cell). Lost: `empty_reply`, `cut_at_length`, `declined`, `no_action_block`, `no_action_under_marker`, `report_without_text`, `report_without_marker`, `unclosed_code_block`, `cell_without_code`, `unknown_action` |
| `action.type` | `cell`, `show`, `names`, `search`, `read`, `ask`, `report`, or `none` |
| `action.accepted_payload` | What BambooAI took from the reply: the code, the cell numbers, the query, the question, or the report |
| `execution.status` | `success`; `error`: the cell failed and was rolled back; `refused`: the executor refused a restricted operation; `skipped`: not run, as a cell that draws a figure during the analysis, or a search past its limit. `null` where the action runs nothing |
| `execution.state_committed` | Whether what the cell made stays in the kernel |
| `execution.stdout` | What the cell printed, or what a `show`, `names`, `search` or `read` returned: whole, as BambooAI's own notebook keeps it. For a cell that failed, what it printed before the error (from 0435 and executor image v81 on; empty before), of which the next prompt shows the end. That is more than the next prompt shows of it. `truncated` is true only at the notebook's guard of 2,000,000 characters |
| `execution.logged_results` | The `RESULT(...)` lines the cell recorded |
| `infra_error` | `null`, or `{category, message}`. Categories: `model_unreachable`, `provider_error`, `executor_unreachable`, `time_limit`, `dataset_changed`, `internal` |
| `token_capture` | Section 14 |
| `reply_start` | Since 2.11.0, and only on a call whose reply had a start. In the page, with the token view on (`docs/TOKEN_VIEW_DESIGN.md`), a person took another choice at a token of a reply, and the analysis went on from that token as a branch. This reply is then not the model's own from its first token: its first tokens are kept from the reply gone on from, one is the choice taken, and the model wrote the rest. `{kept, choices}`: how many tokens are kept, and the choices that stand, each with its place among the reply's tokens (`at`), the same as the page says it (`part`, `place`), the token taken (`chosen`), the token it stands for (`instead_of`) and the chain started with it (`made_in`). `raw_reasoning` and `raw_content` hold the reply whole. Every other line is without the key, and so is every record `bambooai run` and `bambooai episode` write: they start no such branch. `schema_version` stays `1.0` |

The fields `parse_status`, `action` and `execution` are filled for the Analyst's turns. Other calls carry them as
`null`.

**`episode.json`**: one file, written once when the episode ends, under another name first and then renamed, so a
reader never sees half of it.

```json
{"schema_version": "1.0", "episode_id": "ft-001-0-6f1c", "task_id": "ft-001", "attempt_index": 0,
 "external_metadata": {"split": "dev", "family": "adjusted-comparison", "policy_version": "17"},
 "bambooai": {"version": "2.10.0", "commit": "0ffcc1f"},
 "started_at_utc": "2026-12-06T02:12:40Z", "finished_at_utc": "2026-12-06T02:17:26Z",
 "duration_seconds": 286.4,
 "config_snapshot": {
   "seats": {"Analyst": {"provider": "vllm", "model": "qwen4-35b-a3b", "reasoning_effort": "high",
                         "temperature": 0, "max_tokens": 16000}},
   "budget": {"mode": "deep", "turns": 15, "dollars": 1.5},
   "switches": {"search": false, "figures": false, "tokens": false}},
 "input_spec": {
   "prompt": "Which regime gives the highest yield once soil type is accounted for?",
   "dataset": {"name": "field-trial-6-seasons",
               "files": [{"role": "primary", "path": "primary.parquet", "rows": 720, "columns": 9,
                          "sha256": "…"}]}},
 "termination": {"status": "completed", "reason": "the Analyst wrote its report at turn 9 of 15"},
 "final_output": {"title": "…", "report_text": "…", "structured_results": ["…"], "replay_script": "…"},
 "verification": {"replay": {"status": "reproduced", "line": "…"},
                  "checks": {"numbers_clean": true, "lines": []}},
 "metrics": {"turns": 9, "model_calls": 9, "committed_cells": 6, "rolled_back_cells": 1,
             "repaired_replies": 0, "lost_replies": 1, "length_cuts": 0,
             "shows": 1, "ctx_reads": 0, "reads": 0, "searches": 0, "infra_errors": 0,
             "cost": 0.0,
             "tokens_by_seat": {"Analyst": {"prompt": 81200, "completion": 12300, "reasoning": 5200,
                                            "cached": 52000}}}}
```

**How a run can end** (`termination.status`)

| Status | Meaning |
|---|---|
| `completed` | The Analyst wrote its report by its own choice |
| `max_turns` | The turns ran out. The report was written on the last turn, or asked for after it |
| `budget_exhausted` | Nine tenths of the dollar limit were spent, and the report was asked for |
| `too_many_failures` | Five cells in a row failed or, drawing a figure, were not run, and the report was asked for |
| `review_closed` | Adaptive only: the reviewer found the answer established and closed the run |
| `asked` | The Analyst ended on a question to the person |
| `aborted` | The time limit was reached |
| `infra_error` | The model's server, the provider or the executor could not be reached, or the dataset had changed. Not the model's doing; `--resume` runs it again |
| `failed` | An error inside BambooAI |

`verification.replay.status` is `reproduced`, `differed`, `failed` or `not_run`. `verification.checks` holds what
the guards said of the report: `numbers_clean` is true when every number in the report was printed by a cell.

Three of the counters under `metrics` were asked for by the pipeline. `length_cuts`: the Analyst's replies that
were cut at the max tokens. `shows`: the turns that used `SHOW`. `ctx_reads`: the `READ` actions on the
notes; `reads` counts those on documents. The notes can also be opened from a cell, with `CTX.grep` and its
like. No counter sees that; the code of the cell does.

**`batch_index.jsonl`**: one line per finished episode: `task_id`, `attempt_index`, `episode_id`,
`termination_status`, `infra_error`, `episode_dir`, `duration_seconds`.

**`run.json`**: the setup of the whole result folder: BambooAI's version and commit, the config file as it was
used, the task file's fingerprint, the options, the `--meta` values. No key is ever written to any of these files.

**Runs made in the page** leave the same two files under `training/sessions/<thread>-<chain>/`. There `task_id`
is `null`, every seat that was called is recorded, and `input_spec` says what was on the Data tab and, where that
data had been locked, under which name. Since 2.11.0 such a run can be a branch from a token of a reply: the line of
its first call then has `reply_start`.

**When the record itself fails.** In the page the run goes on and the log says so. In the runner the episode ends
as an infrastructure fault.

**As built (patch 0406).** What the build settled beyond the text above:

- **`episode.json` also has `infra_error`**: `null`, or `{category, message}` as on a line. The batch index
  copies it. Where the record itself failed, the category is `internal`.
- **`input_spec`** has three keys. `prompt`: the question. `dataset`: the locked dataset the run was made on,
  `null` until there is one. `data`: what the run ran on as BambooAI keeps it with the run: name, source, rows,
  columns with their types, auxiliary files.
- **`config_snapshot`.** `seats` holds every seat that was called, as the config file has it. `budget` holds the
  mode and all the run's limits: `turns`, `dollars`, `review_every`, `max_failures`, `searches`, `reads`.
- **`generation_params` on vLLM** is the request's own settings exactly as they went out, the fields of
  `sampling` among the others as the server reads them. An example:
  `{"temperature": 0, "max_tokens": 16000, "reasoning_effort": "high", "top_p": 0.95, "top_k": 20}`. For any
  other provider it holds the seat's temperature and max tokens as BambooAI resolved them, and what the adapter
  noted of the thinking control.
- **`model_served`** is the name the server answered under, where the adapter says: vLLM and Gemini. Else `null`.
- **`finish_reason` on vLLM** is the server's own word. For other providers it is `length` or `declined` where
  the adapter tells BambooAI so, else `null`.
- **`raw_reasoning`** is the thinking text as it was streamed to the page. The Reader's and the search's calls
  have none. Where BambooAI asks a model again after an answer that dropped, the line holds the answer that came.
- **`raw_reasoning` differs by provider** (after the review). On vLLM it is the model's own thinking, whole. On
  a Claude model it is the provider's summary of the thinking, and it is there only on the calls where the model
  chose to think: a hosted teacher's line can have none.
- **A `forced_report` line has the shape of a turn** (after the review). Its prompt is the usual one, with
  everything the run found and a last line that asks for the report. The reply is expected in the usual three
  sections, with `REPORT` as its action. `parse_status` is filled as on a turn: `valid`; or `repaired` with
  `unmarked_report`, where the report came as plain text and the whole reply was taken for it; or `lost`, where
  the reply was empty. `action.type` is `report`, `execution` is `null`, and `turn` is one above the limit where
  the turns ran out.
- **`parse_status.notes` can hold two names.** A reply cut at the max tokens carries `cut_at_length` beside what
  it lacked: `empty_reply` when it was cut during the thinking. A marker with nothing under it is
  `no_action_under_marker`.
- **`turn` of a forced report** is the number of the card the page shows it under: one past the turn before it.
- **`execution.status` is `skipped`** also for a `SEARCH` in a run that cannot search. The counters `searches`,
  `reads` and `ctx_reads` count the ones that ran.
- **A call that never came back has no line.** The summary's `infra_error` and `termination` say what happened.
  A reply BambooAI could not finish acting on, because the executor went away, has its line: `parse_status`,
  `action` and `execution` are `null`, and the fault stands under `infra_error`.
- **`aborted`** is also how a run that was stopped in the page ends.
- **`metrics.turns`** counts the Analyst's own calls, a forced report among them.
- **No line has the step `rewrite` yet.** The plain version of a report is written when the person asks for it,
  after the run has ended, and so stands outside the run's record.
- **What was dictated** into the query box is logged with the first call of the run, and has a line: seat
  `Dictation`, step `other`.
- **`bambooai.version`** is the installed package's. `commit` is the commit of the git checkout the code runs
  from, `null` for an installed package.
- **A process killed outright** leaves the lines written so far, each whole, and no summary. The reply BambooAI
  was acting on at that moment has no line.

**As built (patch 0408).**

- **`run.json`** holds `schema_version`, `bambooai` (`version`, `commit`), `started_at_utc`, `tasks` (`file`,
  `sha256`, `count`), `config` (`file`, `sha256`), `options` (`repeats`, `workers`, `only`, `limit`,
  `time_limit`, `compute`) and `meta`. The config itself is the file `config.json` beside it. `options` and
  `meta` are those of the last start. `resumed_at_utc` lists the time of each resume.
- **An index line the batch wrote itself**, for an episode it had to end or whose process left no summary, has
  `episode_id` `null`, and its `infra_error` says why: `time_limit`, or `internal`.
- **`episode_dir`** is counted from the result folder: `episodes/<task>/<attempt>`.
- **A run ended from outside has no summary.** Where the process is being ended (Ctrl-C, a plain kill), it
  leaves what a process killed outright leaves: the lines, and no `episode.json`. This holds for runs made in
  the page too. Before this patch such a run was written down as `aborted`. A summary therefore always means
  that the run came to an end by itself or on a fault.

### 12. Marks

BambooAI does not mark. The pipeline's marker reads an episode's record and writes `grade.json` beside
`episode.json`. It may hold anything. The comparison reads its top-level numbers and true-or-false values, and
nothing below the top level. The form the pipeline will write (decision 18):

```json
{"schema_version": "1.0",
 "passed": true, "operational_gate": true, "method_gate": true,
 "score": 0.85, "answer_score": 1.0, "rubric_score": 0.75,
 "details": {"task_type": "estimation", "invalidating_errors": [],
             "rubric_checks": {"unit_of_analysis": true, "context_checked": true, "scope_qualified": false},
             "notes": "…"}}
```

Each of the six values at the top becomes a row of the comparison. What is under `details` is the marker's own.
BambooAI never writes or changes this file.

**As built (patch 0417): a mark names the episode it marked.**

```json
{"schema_version": "1.0", "episode_id": "ft-001-0-6f1c", "passed": true, "score": 0.85}
```

- **What for.** A mark made before its episode was run again must not be read. BambooAI told that by the two
  files' times: `grade.json` against `episode.json`. That goes wrong where a result folder is copied without its
  times, and where the marker runs on a machine whose clock differs.
- **The rule.** A mark may hold `episode_id`: the `episode_id` of the summary it was made from. Where it does,
  the mark is read when the two are equal and left out when they differ. The files' times are not looked at.
- **A mark that names no episode** is held to the files' times, as before.
- **Why it holds.** An episode that is run again gets a new `episode_id`. The id is text, so it makes no row.

### 13. The comparison

```
bambooai compare runs/old runs/new [--where KEY=VALUE] [--json FILE]
```

An illustration with invented numbers (50 tasks, 3 attempts each):

```
                                    old       new     change    tasks better / same / worse
ended with its own report           82%       94%      +12            6 / 42 / 2
replies valid as written            91%       97%       +6           11 / 37 / 2
replies lost per run                0.9       0.3     -0.6           14 / 33 / 3
  of which cut at the max tokens    0.6       0.1     -0.5           12 / 36 / 2
failed cells per run                1.4       1.1     -0.3            9 / 35 / 6
SHOW per run                        0.4       1.2     +0.8
READ of the notes per run           0.1       0.5     +0.4
replay reproduced                   88%       90%       +2            3 / 45 / 2
number check clean                  76%       84%       +8            7 / 40 / 3
turns per run                      11.2      10.1     -1.1
completion tokens per run        14,300    11,900   -2,400
  of which thinking               6,100     4,200   -1,900
seconds per run                     310       262      -48
mark: passed                        54%       66%      +12            9 / 38 / 3
mark: score                        0.58      0.67    +0.09
  spread between attempts          0.11      0.09
left out: infrastructure faults       2         0
```

**How to read it**

- Episodes are paired by task. A task's value is the mean of its attempts, so the two folders may hold
  different numbers of attempts.
- *Better / same / worse* counts tasks, so one task with an extreme value cannot carry a row.
- *Spread between attempts* says how much attempts of the same task differ. A change smaller than the spread is
  not yet a finding: more attempts are needed.
- Episodes that ended on an infrastructure fault are left out and counted. Tasks found in one folder only are
  named and left out.
- Every number or true-or-false value at the top of `grade.json` becomes a row that starts with *mark:*.

`--json` writes the same numbers to a file for a program.

**As built (patch 0409).**

```
bambooai compare OLD NEW [--json FILE] [--home DIR]
```

- **What is read.** Every `episodes/<task>/<attempt>/episode.json` of each folder, and the `grade.json` beside
  it. The index is not read: an episode that was run twice has two lines there.
- **Above the table** stand the two folders, how many episodes of each were read, and the build that made each
  folder (from its `run.json`).
- **A row's numbers** are means over the tasks that have a value in both folders. A mark's rows are paired over
  the tasks that are marked in both.
- **Marks.** A mark's values become rows in the order the marker wrote them. A true-or-false value becomes a
  share. More of a mark counts as better. Under each mark that is a number stands the spread: the standard
  deviation between a task's attempts, averaged over the tasks with two or more attempts.
- **A mark older than its episode** is not read. That happens when an episode is run again after it was marked.
  The table counts such marks in a line of its own, so that the marker can be run again. A mark that names its
  episode is told by that name, not by the files' times (patch 0417, section 12).
- **Left out and counted:** the episodes that ended on a fault of the machines, and those with no summary.
- **`--json`** writes the table as one object: `old` and `new` (the folder, its episodes, what was left out, the
  build), `tasks` (`both`, `only_old`, `only_new`) and `rows`. A row has `key`, `label`, `form`, `tasks`, `old`,
  `new`, `change` and, where one way is better, `better`, `same` and `worse`. A share is written as it is,
  between 0 and 1.
- **Nothing is written** into a result folder. With training mode off the command stops with one line.

Where each row comes from in `episode.json`:

| Row | From |
|---|---|
| ended with its own report | `termination.status` is `completed` |
| replies valid as written | of `metrics.turns`, those counted neither in `repaired_replies` nor in `lost_replies` |
| replies lost per run | `metrics.lost_replies` |
| of which cut at the max tokens | `metrics.length_cuts`: the replies cut at the max tokens, lost or not |
| failed cells per run | `metrics.rolled_back_cells` |
| SHOW per run | `metrics.shows` |
| READ of the notes per run | `metrics.ctx_reads` |
| replay reproduced | `verification.replay.status` is `reproduced` |
| number check clean | `verification.checks.numbers_clean` |
| turns per run | `metrics.turns` |
| completion tokens per run | the Analyst's `completion` under `metrics.tokens_by_seat` |
| of which thinking | the Analyst's `reasoning` there |
| seconds per run | `duration_seconds` |

**As built (patch 0414): a part of the list.**

```
bambooai compare OLD NEW --where KEY=VALUE [--where KEY=VALUE] [--json FILE] [--home DIR]
```

- **What it is for.** A task list often holds parts that are to be read apart: questions on made-up data and
  questions on real data, or easy ones and hard ones. One run of the whole list gives the table for the whole and,
  with `--where`, the table for each part. Nothing is run twice.
- **A label** is a value of an episode's `external_metadata`: what its task holds under `metadata`, and what the
  run's `--meta` added. BambooAI gives no label a meaning of its own.
- **What is read.** In both folders, the episodes that carry the value. Given several times, every one must
  hold.
- **A value that is no text** is asked for as JSON writes it: `--where hard=true`, `--where seed=3`.
- **A label that an episode does not carry** matches no value.
- **Left out.** An episode that ended on a fault of the machines is counted where it carries the labels. One
  that left no summary carries none to ask: it is counted whatever is asked.
- **The table** says the labels beside its count of tasks: `tasks in both: 12, where source=real`. `--json`
  holds them under `where`, an empty object where none were asked.
- **Where no task is left** in both folders, the command stops with one line that says so.

### 14. Tokens (designed and tested; built last)

Reinforcement learning needs, for every reply, the tokens the model chose and how likely it rated each. Only the
server that runs the model can say. A test on the serving machine, below, showed that the server gives both,
whole and in order, the thinking included.

- The runner's `--tokens` turns the request on for the Analyst's own calls: its turns, and the report that is
  asked for when a run is closed. Other seats' calls carry no tokens. It applies to a seat on vLLM and to no
  other provider.
- The request then also carries `logprobs: true` and `return_token_ids: true`. The second is vLLM's own field and
  goes in the request's extra body.
- The reply is read as a stream, as today. The test showed that a stream gives the same tokens as a reply asked
  for whole.
- The record's `token_capture` holds five things. `prompt_token_ids`: the prompt as the server built it, its
  line about the effort included. `completion_token_ids`: the thinking, the mark that closes it, and the answer,
  as one run in the order written. `completion_logprobs`: one for each completion token. `weight_versions`:
  which weights wrote the tokens, as the server gives it (decision 24). `capture_complete`. For any other
  provider `token_capture` is `null`.
- `capture_complete` is true when the prompt's ids are there and three counts are equal and above none: the
  completion's ids, its probabilities, and the server's own `usage.completion_tokens`. In the test they were.
- With `--tokens` off the request is exactly what it is today.

**Two tests on the serving machine**, made by the product owner on 2026-12-06 with plain requests: vLLM as it is
served there, the model `qwen4-35b-a3b`, the reasoning parser on.

*Test 1: does the reasoning effort reach the server?* The server was asked for the tokens of the prompt it built
(`return_token_ids`) and then to turn them back into text (`/detokenize`), for five requests:

| The request carried | The prompt the server built |
|---|---|
| nothing | `Reasoning effort is set to high.`, and thinking opened |
| `"reasoning_effort": "low"`, the form BambooAI sends for a level | `Reasoning effort is set to low.`, and thinking opened |
| `"chat_template_kwargs": {"reasoning_effort": "low"}` | the same |
| `"reasoning_effort": "none"` | `Reasoning effort is set to off.`, thinking opened and closed at once, and no thinking tokens in the reply |
| `"chat_template_kwargs": {"enable_thinking": false}`, the form BambooAI sends for thinking off | the same as for `none` |

So the level BambooAI sets reaches the model, thinking off included, and the way it is sent stays as it is. The
prompt the server built for the second request, whole:

```
<|im_start|>system
Reasoning effort is set to low.<|im_end|>
<|im_start|>user
Say hi.<|im_end|>
<|im_start|>assistant
<think>
```

With thinking off the last line is `<think></think>`. The server's answer also says how many of the reply's
tokens were thinking (`usage.completion_tokens_details.reasoning_tokens`). The field `return_prompt_text` gave
nothing on this build; the two steps above did.

*Test 2: what comes back when tokens are asked for?* One short question at temperature 0, asked twice: once for
the reply whole, once as a stream.

| | Whole | Stream |
|---|---|---|
| The prompt's ids | 35 | 35, with the first piece |
| The completion's ids | 94 | 94, over 96 pieces |
| Probabilities | 94 | 94 |
| The server's own count of completion tokens | 94, of them 36 thinking | the same |
| The mark that closes the thinking is among the ids | yes | yes |
| The two lists of ids | | the same, token for token |

What else it showed:

- The ids cover the thinking and the answer as one run. The answer followed the closing mark with nothing
  between them.
- A reply asked for whole has its thinking text in `message.reasoning`; a stream has it in `delta.reasoning`.
- Each choice of the answer also carries `weight_versions`.

**As built (patch 0411).**

- **`--tokens`** is an option of `run` and of `episode`. `run` hands it to every episode it starts and notes it
  in `run.json`, among the options of its last start. Each summary says whether its episode asked:
  `config_snapshot.switches.tokens`.
- **Refused early.** With the Analyst's seat on another provider than vLLM the command stops before anything
  runs, with a line that names the provider.
- **Which calls ask.** The Analyst's own: each turn, and the report that is asked for when a run is closed. The
  review, the figures step, a READ, a search and the steps in plain words do not, whatever seat they run on. A
  run in the page never asks.
- **The request** then carries `logprobs: true`, and `return_token_ids: true` in its extra body beside a seat's
  `sampling` and the switch that turns thinking off. `generation_params` in the line shows both, as it shows
  everything the request went out with.
- **Where each part is read from in the stream.** The prompt's ids from the first piece that has them. The
  completion's ids from every piece's choice (`token_ids`), in the order the pieces come. The probabilities from
  the same choice (`logprobs.content`, one `logprob` for each token). `weight_versions` from the last piece that
  names them. The prompt's ids and the versions are looked for on a piece and on its choice: servers differ.
- **A capture that is not whole is kept as it came**, with `capture_complete: false`, and the run goes on. The
  pipeline decides what such a line is worth. A reply cut at the max tokens can be whole: its tokens are the
  ones that came.
- **Only the record holds tokens.** The run log (`logs/`) holds what it always held.
- **Size.** A line with tokens is long: an id for every token of the prompt, and an id and a probability for
  every token of the reply. As a rough guide, a prompt of 20,000 tokens adds about 0.15 MB to its line, and a
  reply of 2,000 tokens about 0.06 MB.
- **Going on with `--resume`.** `--tokens` belongs to a start, as `--workers` does. A run that is gone on in
  without it records no tokens for the episodes of that start, and each summary says so.
- **`weight_versions` is copied as the server sends it** (after the review). BambooAI gives it no meaning.
  Whether it changes when an adapter is loaded anew under the same name is the server's behaviour. Until that is
  seen, the label given with `--meta` is the one to rely on (decision 24).
- **Tested here against a scripted server only.** The adapter reads pieces written by hand in the form the test
  above showed. The commands run with the scripted model, which makes ids up. The real server is the check of
  section 23.

---

## Part 3 — In the code

### 15. What is reused, what is new, what is touched

**Reused as it is**

| Part | What it gives |
|---|---|
| `analyst/session.py` | The turn loop, the parser (`parse_turn`), the guards, the replay. Its model call is a function the host hands in, so it needs no page |
| `bambooai/bambooai.py` | `pd_agent_converse`: the one entry an analysis starts from, for the page and for the runner |
| `bambooai/log_manager.py` | `write_to_log`: the one place every model call of every seat passes |
| `bambooai/models/` | The adapters. They already note what a return value cannot carry (the effort sent, a cut reply, a declined one) on a channel of their own |
| `bambooai/web_output_manager.py` | The model's thinking text is already streamed here, to the page. The record listens |
| `bambooai/executor_client.py` and the executor's routes | Putting a main table, files and documents on the executor, as the page does |
| `bambooai/cli.py` | The working folder, `.env`, building the executor image, starting and stopping its container |
| The Dataset cache dialog and its routes | Loading a window from the cache; the list of what is held |
| The scripted model and the field-trial scenario (`tools/stack/`) | The tests: a model whose replies are known |

**New, all small**

| File | Holds |
|---|---|
| `bambooai/training.py` | The switch; the `training/` folders; reading, checking and writing a dataset's description |
| `bambooai/record.py` | The record: a line per call, the summary |
| `bambooai/runner.py` | The task list, one episode, the batch |
| `bambooai/compare.py` | The comparison |
| `web_app/training_routes.py` | The dialog's two routes: what is locked, and lock |
| Tests | A suite for each of the above |

**Touched**

| File | The change | Why it is safe |
|---|---|---|
| `bambooai/log_manager.py` | `write_to_log` hands the call to the record when there is one, and keeps a reply's tokens out of the run log | One test of an attribute that is empty outside training mode; no call carries tokens there |
| `bambooai/bambooai.py` | Opens and closes the record around a chain; hands it each stored turn; lets it listen to the thinking text. Three attributes the runner sets: figures, plain steps, tokens | Without a record every line is skipped. The attributes default to today's behaviour |
| `analyst/session.py` | A `figures` flag, on by default. One event that says how the run came to its report. The report's event carries what the guards said | The page ignores an event, and a key of one, that it does not know. Nothing a model reads changes |
| `analyst/tools.py` | The marker that ends a cut output has a name | The text is the same |
| `bambooai/models/vllm_models.py` | Notes the reason a reply ended, the count of thinking tokens and the thinking control as it was sent. Tells the session when a reply was cut (decision 11). Sends a seat's `sampling`. With `--tokens`, asks for a reply's tokens and gathers them | Read from what the server already sends; the request is unchanged unless the seat has `sampling` or the run has `--tokens`. The cut reply is the one change to normal use, and a decided one |
| `bambooai/models/__init__.py` | Hands a seat's `sampling` to the adapter, the way a model's own facts are handed over today, and the wish for a call's tokens with it. Names the seat to the log manager with each call | A seat without the key hands over nothing, and a call that does not ask hands over no wish. Only a record reads the seat |
| `bambooai/cli.py` | The commands `run`, `episode`, `compare`. Starting an executor takes a name and a port | `serve` calls it with today's name and port |
| `bambooai/executor_client.py` | Two methods: put a main table (once a few lines inside `web_app/app.py`, moved here so there is one copy), and fetch one. A file beside the table can be sent as its bytes | The page's upload calls the moved lines; the walk covers it |
| `bambooai/utils.py` | One loader of a table file for the kernel on this machine: the four in `web_app/app.py`, moved and made one | The page's upload calls it; the walk in the local edition covers it |
| `containers/executor/code_executor_api.py` | One read-only route that hands back the main table as a file (image v80) | It changes no state. The hosted service never calls it |
| `web_app/app.py` | Tells the page whether training mode is on; registers the two routes when it is. Its upload of a main table and its loading of a table file call their one copy | Off: no route, nothing in the page |
| `web_app/static/js/dataset-manager.js`, one stylesheet, `templates/index.html` | The group | Drawn only when the page was told the mode is on |
| `pyproject.toml` | The version; this document shipped in the package | The package test checks the file list |

**Why the executor is touched.** Locking needs the main table, which lives in the executor's memory. The existing
routes hand it out a page of rows at a time, or would have a script write it among the person's generated
datasets. One route that returns the table as a file is simpler and leaves no trace.

**Not touched.** Every prompt. The stored shape of the notebook. The database. The orchestrator. The adapters
other than vLLM's: what they already note is enough for the record.

**Retired with the release** (decision 12). `benchmarking/20251125_task_eval_BambooAI.yaml`, the hand-scored list
of November 2025, left the repository with 2.10.0 (patch 0413). It stays a guide for the new task list
(section 24), from the repository's history:

```
git show v2.9.7:benchmarking/20251125_task_eval_BambooAI.yaml
```

### 16. Editions

| | Local | Hosted |
|---|---|---|
| The switch | Honoured | Ignored, in the code |
| Runs in the page recorded | In training mode | Never |
| The group in the dialog | In training mode | Never drawn; its routes do not exist |
| `bambooai run`, `compare` | In training mode | Not part of the hosted service |
| The executor image | v80, built at the next `serve` | v80, built with the release as usual. The web app also runs on v79: it never calls the new route |
| Database | Unchanged | Unchanged |

Why the switch is dead on hosted and not merely unused: a record holds pieces of the data. If a setting alone
could turn recording on, one mistake on a hosted box would record users' sessions.

### 17. Tests and acceptance

**No drift.** The scripted field-trial analysis is run with the switch off and with it on. The prompts are the
same byte for byte, and so are the replies and, apart from its times, the stored notebook. With the switch off
no new file exists anywhere. Built as `tests/analyst/test_record.py` (patch 0406), which also compares what the
page is sent, event for event.

**The record.** Every call has a line. A failed cell, a repaired reply, a lost reply, a forced report and a
question to the person are each recorded as what they are. A run stopped in the middle leaves valid lines for
every call that finished.

**The vLLM adapter.** A reply cut at the max tokens tells the session so. A seat's `sampling` is sent and
recorded, and a seat without it sends what it sends today. The thinking control is recorded as it was sent.

**Tokens.** With `--tokens` the request asks, the capture is gathered and says whether it is whole, the Analyst's
own calls alone carry it, and the run log holds none. Without it the request is what it was. Built (patch 0411):
eight checks in `tests/analyst/test_vllm_adapter.py`, four in `tests/analyst/test_record.py`, and the option in
`tests/analyst/test_runner.py`, with its refusal, and in `tests/analyst/test_batch.py`.

**The runner.** One episode. Repeats. Two at once with no file of one in the other. A failing task among three:
the other two finish and the index has three lines. Resume skips what finished. The exit codes. A dataset file
changed after the lock: refused. A folder with five files of which two are listed: the run sees two. Built as
`tests/analyst/test_runner.py` (patch 0407) and `tests/analyst/test_batch.py` (patch 0408). In the second,
every episode is a process of its own with the scripted model, as under `bambooai run`. The names of the notes
(patch 0415): three checks more in the first, and one in `tests/analyst/test_lock.py`.

**The comparison.** Two result folders made by the scripted model, with known differences, give the known table.
Built as `tests/analyst/test_compare.py` (patch 0409). Two folders the suite writes itself, with numbers that can
be worked out by hand, give the known table. Two folders the runner made with the scripted model are then read
as they were written. The labels (patch 0414): five checks more, on two folders whose tasks carry them. A mark
that names its episode (patch 0417): one check more.

**Lock.** The routes; the dialog in the page's test suite; the gallery, both themes; in the walk, a dataset
locked from the Data tab and a task then run on it. Built (patch 0410): `tests/analyst/test_lock.py`; four checks
in `tests/analyst/test_dialogs.js`; the gallery's state `dlg_dataset_training`; the walk's scene `lock`. The whole
walk now runs with training mode's switch on, in both editions. The lock's answers (patch 0412) have a check more
in each of the two suites, and two more in the walk's scene. The answer as plain text (patch 0416): a check more
in `test_dialogs.js`, one more in the walk's scene, which reads the line as the browser draws it, and the
gallery's state `dlg_dataset_training_refused`.

**Hosted.** With `AUTH_MODE=auth0` and the switch on: nothing is recorded, the group is not drawn, the routes do
not exist. Built (patch 0410): the walk's scene `lock` in the hosted edition.

**The specification's own checklist** (its section 8), each line and where it is met:

| Its line | Met by |
|---|---|
| Off by default, no new files | No drift |
| Prompt parity | The record keeps the messages the adapter was given; section 20 says where this differs from "on the wire" |
| No thinking text fed back | No drift, with the thinking text recorded |
| Raw before parse | The record, on a lost reply |
| Only the listed files | The runner |
| Snapshot kept the same | A changed dataset file is refused |
| Resume, one failure does not stop the batch | The runner |
| Killed in the middle | The record |
| Two at once | The runner |
| Tokens absent without a crash | `token_capture` is `null` for a provider that has none |

Every patch passes the full round the project already runs: the battery, the package test, the walk in both
editions, and, where the page changes, the browser suites and the gallery.

### 18. Build order

Each step is one patch that leaves everything working.

1. **The cut reply on vLLM** (decision 11). A patch of its own and the first, so that it is in before any
   baseline is measured. Built: patch 0405.
2. **The record.** The switch, the record, the vLLM adapter's two notes, the test of no drift. Runs in the page
   are recorded from here on. Built: patch 0406.
3. **One episode.** A dataset's description, a task, `bambooai episode`, the figures flag. Built: patch 0407,
   with the episode's own container.
4. **The batch.** `bambooai run`: repeats, workers, resume, the index, the exit codes, the containers a killed
   command left behind. Built: patch 0408.
5. **The comparison.** `bambooai compare`, with marks. Built: patch 0409.
6. **Lock.** The executor's route (v80), the two routes of the dialog, the group. Built: patch 0410.
7. **Tokens.** The server's side is tested (section 14). Built: patch 0411.
8. **The release.** README, this document shipped, the retired list, 2.10.0. Built: patch 0413.

**As built (patch 0413): the release.**

- **This document ships in the package**, as `bambooai_docs/TRAINING_DESIGN.md` beside the code. The help of
  `bambooai run`, `episode` and `compare` ends with where it is on the machine at hand.
- **A new `.env`** holds the switch as a line to uncomment. `bambooai init` never rewrites a `.env` that is
  there: the line is added by hand.
- **The README** has the section *Model training and benchmarking*, the switch among its environment variables,
  the three commands under *Command line*, and a seat's `sampling` in its vLLM part.
- **The version in a record** (`bambooai.version`) is the installed package's. A checkout that was installed for
  development says the version it was installed at, until it is installed again. The commit beside it is the
  checkout's own.

**After the eight steps.** Four small patches, in the same release, and the patch that closes it:

- 0414: `bambooai compare --where`, which reads a part of a task list by its labels (section 13).
- 0415: a dataset is refused where a notes file's name and its role disagree (section 8).
- 0416: the lock's answer in the dialog is plain text, with no frame around it (section 8).
- 0417: a mark may name the episode it marked, and is then told as out of date by that name and not by the
  files' times (section 12).
- 0418: the release with these four in it. The tag sits on it. This text was corrected in it, after the
  pipeline agent's review and after the product owner's checks (section 23).

**After the release.** 2.10.1 (patch 0419). In a fresh install of 2.10.0 the client for the vLLM server could not
be built, and an episode ended on its first turn with a `TypeError` that reads *Invalid timeout*. The adapter made
the client's timeout with another library than the one the client is built on. It now uses the client's own class.
The record, the runner and the comparison are as they were: a machine that runs episodes on the local model needs
2.10.1, and nothing else changes for it.

2.10.2 (patches 0420 and 0421). A table that an integration loaded after a file had been uploaded
in the same session kept the file's name: the page's data block was headed by it, and a lock wrote it as
`shown_as`, beside a `source` that named the integration. The name now goes with the uploaded table alone. A
dataset locked with the wrong name keeps it, because a dataset is never changed, and every episode on it reads
that name. Lock the Data tab again under another name; or, to keep the very same files, copy the dataset's folder
under another name and set `name` and `shown_as` in the copy's `dataset.json`.

---

## Part 4 — For the pipeline's author

### 19. Decisions taken (the product owner, 2026-12-06)

1. BambooAI runs, records and compares. It does not mark. A mark is a file beside the record.
2. The runner never downloads. Data is locked first. The Dataset cache is where a lock takes its data from.
3. Training mode also records the runs made in the page, in the local edition only.
4. Tokens are designed now and built last, after a probe on the serving machine. The probe is made
   (section 14).
5. No guard for private data. Which data goes to a hosted model is a matter of care.
6. Locking is a group in the Dataset cache dialog, shown only in training mode.
7. A change to the executor image is acceptable where it is the simpler way.
8. The local model runs on vLLM. Teachers run through Anthropic and OpenRouter.
9. Two prompts or two versions of the code are compared as two copies of the code.
10. One codebase for both editions. The functions are for local deployments only.
11. The vLLM adapter will tell the session when a reply was cut at the max tokens, as the adapters for hosted
    providers do. In 2.10.0, as a patch of its own, before any baseline is measured (section 21, point 13).
12. The hand-scored list of November 2025 is retired with the release. Until then it is a guide for the new task
    list (section 24).
13. The names stand: `BAMBOO_TRAINING`, `bambooai run`, `bambooai compare`, the folder `training/`.

**The pipeline's author, 2026-12-06**, in answer to the open points of v0.2:

14. One fresh container per episode stays.
15. A seat may carry more sampling settings than a temperature. Asked for: `top_p`, and no seed. Taken up as the
    seat's `sampling` (section 22, point 1).
16. The model under training is served under one name and reloaded for each version. The version stands in
    `--meta`.
17. `episode.json` gains the counters `shows`, `ctx_reads` and `length_cuts`. A cell's output is recorded whole.
18. `grade.json` has its numbers and true-or-false values at the top and everything else under `details`
    (section 12).
19. Tasks with documents are out of the first task bank. The role `document` stays in a dataset's description.
20. A teacher's config sets the model's prices to zero (section 21, point 4). After the review: all four price
    fields, for every model the config names.

**The pipeline's author, 2026-12-06**, in answer to the open points of v0.4:

21. A seat's `sampling` is accepted in place of `top_p` (section 4). It carries the makers' settings for the
    baseline and for several attempts, and settings that cut nothing for the reinforcement step.
22. Every config names a Reader seat, the same fixed model in all of them. A `READ` of the notes is then
    quoted the same way under every setup, and never by the model under test.
23. The baseline is measured twice on the Dev list: at temperature 0, as BambooAI ships it, and at the makers'
    settings with several attempts. Comparing the two says whether thinking that runs on to the max tokens
    comes from the setting or from the model.
24. `weight_versions` is kept in `token_capture` as the server returns it. The version in `--meta` stays the
    pipeline's own label.

**The product owner, 2026-12-06**, at the start of the build:

25. 2.10.0 is built on top of patches 0403 and 0404. They are not released on their own and ship with it.

### 20. Where this differs from the telemetry specification

| The specification | This design | Why |
|---|---|---|
| Section 2: nine switches | One switch in `.env`; the rest are options of the command or fields of a task. No seat filter: every line names its seat | Fewer places to set things |
| Section 3.1: `data_source` object, `overrides` object, `brief` | `data` names a dataset folder; `mode`, `max_turns`, `search`, `figures` stand on the task; no brief in 2.10.0 | One form of data. BambooAI's brief is agreed with a person, in the page |
| Section 3.2, Mode A: files named in the task | The files and their roles stand in the folder's `dataset.json` | Many tasks share one dataset; the roles are said once |
| Section 3.2, Mode B: a connector called from the task | Not in the runner. Integration data is loaded in the page and locked | The cache merges every new load and cleans up by age, so it cannot be the frozen copy; and the runner needs no connector code and no keys |
| Section 3.3: snapshot policies | None. A dataset is the snapshot. Its fingerprints are checked before every run | The same end with one mechanism |
| Section 5.2: the payload "byte for byte on the wire" | The messages as BambooAI built them. For vLLM and OpenRouter that is what goes on the wire | Other adapters convert to the provider's own form; the built messages are the same for every provider |
| Section 5.3: `raw_tool_calls` | Absent | The Analyst has no tools. An action written as a tool call is recorded as `repaired` |
| Section 5.5: `parse_status.valid` true or false | `state`: `valid`, `repaired`, `lost`; `valid` kept | BambooAI repairs some replies and spends a turn on others; the marker should be able to tell them apart |
| Section 5.6: every failed try of a call recorded | The model layer tries a dropped call again by itself. The record has the call once, and the last failure when all tries failed | The tries happen below the place where calls are logged |
| Section 6: six endings | Nine (section 11). `fatal_parse_error` does not exist: a lost reply spends a turn and the run goes on | These are the ways a run really ends |
| Section 6: `artifacts` | The report, the results and the replay script stand in `episode.json` | An episode draws no figures by default |
| Section 7.6: key, address and model as arguments | Model and settings in the config file; keys and the address in `.env` | Keys stay out of commands and files |
| Marking | Outside BambooAI; `grade.json` | Decision 1 |

### 21. What the pipeline must know about BambooAI's behaviour

1. **One call is one example.** The prompt is built anew at every turn. `request_messages` gives the prompt,
   `raw_reasoning` and `raw_content` the reply. There is no growing transcript.
2. **The system message differs by kind of run.** Its sections on documents, on notes beside the data, on a
   brief, on reviews and on a hint are present only when the run has them.
3. **The reasoning effort changes inside a run.** The seat's level is where a run starts. The report turn asks
   for `medium`, or else `high`, and never for more than the seat's own. The call after a reply that came back
   empty, or cut at the max tokens, asks for the nearest level below the one that reply was asked at. For a model
   whose levels are `low`, `high` and `xhigh`, with the seat at `high`: the report turn runs at `high`, and the
   call after a lost reply runs at `low`. Every line of the record carries the level that was sent. The server's
   chat template writes its own line about the level, so a training prompt must be rendered with the level of
   that call.
4. **The prompt shows money.** The user message ends with a task line that states the dollars spent, and the
   report is asked for once nine tenths of the dollar limit are gone. A free local model always reads
   `spent $0.00`. A paid teacher reads other numbers and can be closed early. So a teacher's config sets the
   model's prices to zero (decision 20). Its prompts then read as the local model's will, and the dollar limit
   never closes a run. The turn limit and the max tokens bound the spend, and the true cost is the provider's
   bill.

   After the review, said more exactly:
   - The line reads `TASK: turn 4; up to 15 turns and $1.50 (spent $0.00).` The dollar limit is fixed by the
     mode: 0.30 for quick, 1.50 for deep, 4.00 for adaptive. Once a run has used `READ`, the line also says how
     many reads are left.
   - **A model's entry has four price fields**: `prompt_tokens`, `completion_tokens`, `cache_read_tokens` and
     `cache_write_tokens`. All four are set to 0. With the two cache prices left, a hosted model's cached prompt
     still costs, and the line shows it.
   - **The spend is that of every model call of the run**: the Analyst's, and the Reader's behind each `READ`.
     So the Reader's model has its prices at zero too, in every config of the pipeline.
5. **Temperature is 0 on every seat of the shipped configuration.** Several attempts per task need a temperature
   above 0, set in that run's config. A benchmark should run at the serving setting.
6. **A reply has three states** (section 11). A format slip does not end a run. It is repaired, or it costs a
   turn and the next prompt says what was wrong.
7. **`max_tokens` covers the thinking and the answer together.** A reply cut there has `finish_reason` `length`.
8. **The thinking text and the `###STEP###` text are two things.** The step text is part of the reply and of
   `raw_content`. The thinking text comes from the server beside the reply. Neither is put into a later prompt.
9. **The server splits thinking from answer.** The characters between the two are not kept in the text fields.
   Where they matter, the token ids of section 14 have them. In the test of that section the answer followed
   the mark that closes the thinking with nothing between them.
10. **A cell that draws a figure during the analysis is not run.** The next prompt says that figures come after
    the report. It is recorded as `skipped`. This is so whether or not the figures step itself is on.
11. **After the report.** The number check and the replay always run. The figures step runs only when the task
    asks for it.
12. **A served model name needs its own entry.** BambooAI sends reasoning controls only for a model that the
    config's `model_properties` lists as a reasoning model. An adapter served under a new name therefore needs a
    copy of the base model's entry under that name. The pipeline serves the model under training under one
    name (decision 16), so one entry is enough.
13. **A cut reply on vLLM, fixed in 2.10.0** (decision 11, patch 0405). Until then the adapters for hosted
    providers told the session when a reply was cut at the max tokens, and the vLLM adapter did not. A reply
    cut during the thinking arrived empty, and the session answered that correctly: it said so and lowered the
    effort. A reply cut in the middle of the answer was told only that it had no valid action. From 2.10.0 on,
    a reply cut on vLLM is told that it was cut, and the next call asks for a lower effort, as with the hosted
    providers. A baseline must be measured on a version that has this fix.
14. **A `READ` is answered by a second seat.** `READ CTX …`, on the notes, and `READ D1 …`, on a document, are
    both answered by the Reader seat: a model that quotes the passages word for word. Where the config has no
    Reader seat, the Analyst's own model answers in that role. So a task with notes is not a one-seat task
    whenever the Analyst uses `READ`. The record marks these calls `step: read`, so they are easy to leave out
    of the Analyst's training turns. The notes can also be read from a cell with no model at all (`CTX.grep`).
    Every config therefore names the same Reader seat (decision 22).
15. **The model's makers advise other sampling than BambooAI ships.** A published card for a copy of the model
    gives, for thinking, a temperature of 1.0 with `top_p` 0.95 and `top_k` 20; and for no thinking 0.7, 0.80
    and 20, with a presence penalty of 1.5. Every seat of BambooAI's shipped configuration has temperature 0.
    A request that names no `top_p` or `top_k` gets the server's defaults, and a vLLM server takes those from
    the model's own files unless it is started otherwise. Two things follow. Thinking that runs on to the max
    tokens may in part come from temperature 0, and a baseline at both settings would show it. And sampling
    that cuts nothing needs `top_k` off as well as `top_p` at 1.0, which is why a seat carries `sampling` and
    not `top_p` alone. Hence decisions 21 and 23.
16. **The effort reaches the server.** Tested on 2026-12-06 (section 14, test 1): the level BambooAI sends
    appears in the line the server writes at the top of the prompt, and `none` there reads `off`, with the
    thinking opened and closed at once.

### 22. Open points

None for the pipeline's author. The seven points of v0.2 are decisions 14 to 20, the four of v0.4 decisions 21
to 24.

**For the product owner**

1. **What the README advises for a local thinking model's seat.** Today every shipped seat has temperature 0.
   To decide when the two baselines of decision 23 are in.

### 23. What could not be checked here

- **A container per episode.** The build environment has no running Docker. The tests use the scripted model and
  a kernel on the machine; real containers are the product owner's test.
- **BambooAI's own code against a real vLLM server.** The two tests of section 14 were made by hand, with plain
  requests. The adapter's code is tested here against a scripted server only.
- **The executor image on the training machine.** Nothing in its build file or in its list of packages is tied
  to one kind of processor, but only a build on that machine proves it.
- **A real teacher.** Every reply in the tests is scripted. One episode was tried before the release (below).

**Checks on real machines, and when.** The pipeline proposed to make them once the whole of 2.10.0 is built.
Better with the step each belongs to, so that a fault shows while its patch is fresh:

| Check | When |
|---|---|
| The executor image builds and runs on the training machine | Now, with 2.9.7 as it is: `bambooai serve` there builds an image of the same kind. Again after step 6, which changes the image |
| A reply cut at the max tokens is told so, against the real server | After step 1 |
| A run in the page with the local model leaves a complete record | After step 2 |
| One episode from the command line, in a container of its own | After step 3 |
| Two episodes at once, each in its own container, with no file of one in the other | After step 4 |
| Two result folders of real runs side by side in one table | After step 5 |
| A dataset locked from the Data tab with real Docker (image v80), and an episode then run on it | After step 6 |
| Tokens in the record, against the real server | After step 7 |

The pipeline's first phase, the task bank, does not have to wait for the build. A dataset folder and a task
list are written to sections 8 and 9, and the build will not change those without saying so here.

**Tried on the product owner's machines.** Each check of the table, with its step, on 2026-12-06. Before the
release, on 2026-12-07:

- **Three of the four patches after the eight steps**: the table of a part of a task list (0414); a notes file
  under another name refused, and the episode run once it was renamed (0415); the lock's answer as plain text
  (0416).
- **A seat's sampling.** One episode with `{"top_p": 0.95, "top_k": 20}` and one with
  `{"top_p": 1.0, "top_k": -1}`, each at temperature 1.0. The local model's server took both, and
  `generation_params` shows them as they went out.
- **A hosted teacher.** One episode of three calls, with all four prices of every model at zero. Every call
  costs 0.0, and every prompt reads `spent $0.00`, the later ones included, which read the provider's cache.
  `finish_reason` is `null` on its normal replies. Every reply was `valid`. No call brought thinking text: the
  question was too easy for the model to think.

**Still not tried:** a hosted teacher's thinking text arriving in the record; a hosted teacher over a whole task
list; a mark that names its episode (0417) on real result folders; `weight_versions` after an adapter is loaded
anew.

### 24. The task list: what the product owner asks of it

The task list and its marking are the pipeline's work (decision 1). The product owner asks three things of it.

1. **The answer can be checked.** A question whose answer nobody can verify does not qualify, for the benchmark
   or for teacher data.
2. **The questions resemble real use.** They read as a person would ask them, on data shaped like the data people
   bring.
3. **They are demanding.** They show some sophistication and a degree of difficulty. A list of easy lookups
   measures little and teaches little.

**The old list is a guide.** `benchmarking/20251125_task_eval_BambooAI.yaml`, as it stood until 2.10.0
(section 15 says how to read it from the history), holds 74 questions in 10 kinds of
analysis. Each names the tables it needs, from one to five, and 52 of them need a join. Each was scored by hand:
solved or not, and how many corrections it took. It has no answer key, and most of its questions spell out the
method. Worth keeping for the new list: its kinds of analysis, and its use of several tables at once. To change:
the method is left to the Analyst, because choosing it is what the training is for.

**Three ways an answer can be checked** (a suggestion, in line with the pipeline's own kinds of task):

- **A number from the files.** One right value, computed by a separate reference script.
- **A planted truth.** Data that is built, or real data altered in a copy, so that the right answer is known
  because it was put there. This is the way to a question that is both real in shape and checkable.
- **The method.** For a question with no single right number: what must hold whatever the number is, such as the
  right table, the right unit of analysis and the limits stated, marked against a short list.

**Difficulty can be measured.** A candidate list is run once with the local model and once with the teacher,
with the tools of this design. A question the teacher gets right and the local model often gets wrong is where
training can help. A question that every run passes, or none, says little.

**Real questions come from real use.** A run made in the page in training mode leaves its record (decision 3):
its question, and what data it ran on. Once that data is locked, it is a task that waits for an answer key.
