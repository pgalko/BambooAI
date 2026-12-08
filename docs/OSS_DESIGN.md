# BambooAI 2 — the open-source edition: design and decisions

Living document. v1.5, 2026-10-03 (v0.1-v0.7 on 2026-09-14; v0.8-v1.0 on 2026-09-15; v1.1 on 2026-09-16; v1.2-v1.4 on 2026-10-03). Kept in the repository at `docs/OSS_DESIGN.md`; updated as the
design is refined. Decisions are numbered so later notes can refer to them. Each carries a one-line
reason; the reasoning behind the reasons is in the session notes.

## 1. What is being open-sourced

- **D1. The self-hosted edition, not the hosted stack.** Single user by default; a small team on
  their own server as an option. The hosted service — public sign-in, tiers, funds, quotas,
  container scheduling for strangers — stays proprietary. *Reason:* the multi-user machinery is
  infrastructure for strangers; a team on its own server needs none of it, and it is the part with
  the operational burden and the commercial mechanics.
- **D2. The same code, selected by configuration.** The cloud modules (Auth0, Supabase, Stripe,
  the orchestrator) remain in the repository and are dormant without their environment; the
  self-hosted install never configures them. *Reason:* one tree cannot drift; the app already
  degrades to the free tier when Supabase is absent, and the local stack has run without Auth0,
  Supabase and Nomad since 2026-09-09.
- **D3. What the user gets:** the analyst engine, the notebook, the memory pack (retired with 2.8,
  docs/ARCHITECT_DESIGN.md §5), the web app, the
  executor image, the local adapters, the tests and the stack. What they do not get: your `.env`
  files (outside the tree in `/etc/bambooai`) and the Supabase schema (D14).

## 2. The five seams

The self-hosted edition differs from the hosted one at five places. Everything else is shared.

- **D4. Identity.** `AUTH_MODE` gains a single-user mode: a fixed local identity, no Auth0 SDK,
  no sign-in stage in the workspace gate. Team mode (later): a local users table and a login page.
  Today `AUTH_MODE=none` exists but `requires_auth` still demands a token — first piece of work.
- **D5. Compute.** `EXECUTION_MODE=local` becomes reachable from the web app: the same
  `PersistentKernel` in a subprocess on the user's machine, no orchestrator. Docker stays as an
  option — a plain `docker run` of the existing executor image — for people who want isolation.
  Today `get_bamboo_ai` always asks the orchestrator — second piece of work.
- **D6. Accounts and data.** `auth/supabase_client.py` keeps its function names; when Supabase is
  absent its client factories hand out a SQLite client that speaks the same query shape
  (`bambooai/db/local_store.py`), so nothing above them changes. Details in §3.
- **D7. The settings dialog.** Models and Compute tabs stay; Funds and Integrations show only what
  the edition has. **Model keys come from `.env`, not from the dialog:** the key-entry UI (the
  hosted "own keys" path) is hidden in the self-hosted edition. *Reason:* the model layer already
  reads provider keys from the environment; a second way in adds complexity for no gain.
- **D8. Serving.** One process on localhost (`bambooai serve`); no nginx, no gunicorn, no
  Nomad/Consul. The box runs one gunicorn worker already (`GUNICORN_WORKERS=1`), so the per-process
  state is not a concern in either edition.

The environment file confirms the split: of the ~45 variables on the box, about thirty are hosted-only,
four are edition switches (`EXECUTION_MODE`, `AUTH_MODE`, `WEB_SEARCH_MODE`, `APP_PORT`), and the rest
are the user's own keys or generated secrets. No `BAMBOO_EDITION` variable is needed: the absence of the
hosted variables selects the local adapters.

## 3. The database

From the dev schema dump of 2026-09-13 (16 tables, 34 functions, 11 triggers, 49 policies), checked
statement by statement against the code.

- **D9. Nine tables become SQLite tables with the same columns:** `threads`, `chains`, `labels`,
  `dataset_metadata`, `usage` (with `compute_tier`, `query_cost`, `charges_processed` fixed at zero),
  `llm_config`, `sweatstack_integration`, `intervals_integration`, `endura_integration`.
- **D10. Seven tables stay hosted-only:** `users`, `user_subscription`, `tier_limits`, `user_funds`,
  `usage_counters`, `transactions`, `grounding_search_quotas` — with every procedure, the usage
  billing trigger and the row-level-security policies. Locally, the billing functions answer as the
  code already handles today: allowed, no charge, no tier.
- **D11. No triggers or procedures locally.** `insert_usage_with_chain` and
  `delete_label_and_get_chains` become three plain statements each in Python; the SweatStack
  `expires_at` arithmetic moves to Python. Row-level security is not needed: the app talks through
  the service role today and scopes every query by `bamboo_user_id` in code — which is why the same
  functions work unchanged over SQLite, single user or team.
- **D12. The Usage dialog needs nothing new captured.** The log manager already writes every model
  call's tokens, time and cost both to the `usage` table and to the run log; the dashboard's
  aggregation runs unchanged over the local table. "Total Compute Cost" becomes zero or is hidden.
- **D13. The three integration tables carry an `auth0_id` column.** Locally it holds the local user
  id or stays empty — the one place the identity seam reaches the data. Since 2026-10-30
  `intervals_integration` is one row per user *and athlete* (`athlete_id`, `athlete_name`;
  docs/DATASETS_DESIGN.md §17): the hosted table takes `docs/sql/intervals_keys_per_athlete.sql`
  once, the local file rebuilds the table on its first opening.
- **D14. The schema file stays on the box, untracked.** `web_app/db_schema.sql` (the dump shipped in
  v72) is added to `.gitignore` and removed from tracking (`git rm --cached`); neither remote
  receives it from then on. The SQLite schema for the open-source edition is generated from it once
  and is public. A migration (`docs/sql/`) is proved on a scratch Postgres loaded with that dump before
  it touches a project; the dump is brought current by hand with each migration (2026-10-31:
  `complete_schema_2026-10-31.sql`, with the per-athlete keys and the usage records).

## 4. Repositories, history and delivery

- **D15. One repository tree, two remotes.** `BambooAI_Prod` (private) is the box's origin and holds
  unreleased work; `BambooAI` (public) receives the same commits when pushed, at the maintainer's
  chosen delay. No separate "ops" repository: the secrets already live outside the tree, and the
  files inside it (`nomad/`, `install.sh`, `scripts/`) name paths and resources, not secrets.
- **D16. The public history starts from a clean snapshot.** One initial commit of the tree as it
  stands, scanned for secrets, without the schema. The private `main` is reset to the same snapshot
  with the old history kept on `history-pre-oss` (private only). From that commit on, both remotes
  carry identical commits. *Reason:* pushing the private history publishes every past commit.
- **D17. Delivery is a git patch series, applied once, on the box.** `git am --keep-cr` (26 tracked
  text files are CRLF, every `bambooai/models/*.py` among them; without the flag a patch touching
  them does not apply), the battery, restart, commit, push to the private remote. The Mac clone
  pulls from the private remote and pushes to the public one; it never applies the series a second
  time. Template edits on the box are commits by the maintainer, not local drift. The deploy-package
  engine (md5s, anchors, transforms) retires once the repository is the source of truth.
- **D18. The first push over v1.** Tag and branch the old `main` (`v1-final`, `v1`) so v1 stays
  reachable; publish v2 as **2.0.0** on PyPI under the same name. The README (ruled 2026-09-16) is
  written for 2.0 - logo, a screenshot, plain text - with a short note at the bottom that 1.x was a
  different program, still installable as `bambooai<2` and on the `v1` branch. The importable engine
  remains; the terminal runner `analyst/cli.py` was removed on 2026-10-04 as a second model stack. The public push is the last step of the cycle, after
  the dev box, prod and the Mac have run the same commit.
- **D30. The working places.** The box: `/home/data/bambooai`, origin `BambooAI_Prod`. The Mac:
  `/Users/palogalko/Projects/Bamboo_AI_v2`, a clone of `BambooAI_Prod` with `public` as the second
  remote — deliberately outside Dropbox, which corrupts live `.git` folders when it syncs them.
  Phase 0 steps 1-4 (the snapshot on the box and the private remote, the Mac clone) are being
  deployed on 2026-09-14; step 5 (the public push) waits.

## 5. Install and release

- **D19. `pip install bambooai` (or `uvx bambooai`) and one command.** `bambooai serve` creates the
  working folder `~/bambooai`, writes `.env` with generated secrets and the edition's settings and a
  copy of the template, starts one process on localhost and opens the browser; `bambooai init` does
  the folder alone. Keys go in that `.env` (D7). A Docker image built from the same repo is
  the second, equal door. The page's CDN libraries stay on the CDN (vendoring, as the stack does, is
  optional).
- **D20. On-prem models are a headline, not a footnote.** The vLLM and Ollama providers already
  exist; a team can run with nothing leaving the server.
- **D21. Releases by tag.** A tag on the public repo triggers the PyPI build in CI.

## 6. Testing

- **D22. Both editions in every run.** The battery and the stack's end-to-end suite run in local
  mode (the open-source default) and in api mode with the fake orchestrator. CI on GitHub Actions
  (`.github/workflows/ci.yml`) runs the battery and the executor image build, nothing else (ruled
  2026-09-16, after three runs failed on differences between a fresh runner and the machines the
  suites were written on); the browser suites and the package test run locally before every push.
  The stack is the rehearsal rig for both editions and ships with the repository.

## 7. Working method

- **D23. Proprietary first, by construction.** Every change is developed once in the shared tree and
  tested on the stack in both editions. The order in the field (settled 2026-09-15): the series is
  applied on the **dev box** first and tested there (it exists only as local commits until it passes;
  `git reset --hard origin/main` discards it), then prod pulls, then the push to the private remote,
  then the Mac pulls and the self-hosted edition is tested with `bambooai serve`, and the public push
  comes last. `git am --keep-cr` wherever a series is applied; commit where you edit, push before you
  pull elsewhere. There is no step in which the open-source version is edited by hand.
- **D24. Sessions start from a clone and a handover.** Each session begins from the repository (a
  bundle or clone) and the current handover, and ends with a patch series and an updated handover.
  The design document is updated in the same series that changes a decision.

## 8. Decisions settled on 2026-09-14

- **D25. Licence: MIT stays**, as the public repository carries it.
- **D26. SweatStack: bare machinery, the user's own registration.** The integration ships as code;
  the user registers their own app with SweatStack and puts its client id and secret in `.env`.
- **D27. Docker is the default compute; the subprocess kernel is the fallback** (ruled 2026-09-15,
  reversing the 2026-09-14 ruling once the integrations showed why). `bambooai serve` builds the
  executor image from the Dockerfile the package ships - the hosted service's own image - on first
  use, starts or reuses one container published on localhost, waits for its health, points the app
  at it (`EXECUTION_MODE=api`, `EXECUTOR_API_BASE_URL`) and stops it on exit. One compute model in
  both editions: the executor is the only place model-written code runs, and every executor feature -
  the integrations included - works in the self-hosted edition the day it lands. `--compute local`
  (or `BAMBOO_COMPUTE=local`) keeps the kernel-in-a-subprocess path for a machine without Docker,
  documented as no isolation and no integrations. No image is published; nothing in the hosted
  code moves - the work is `bambooai/cli.py`, the package data and the README.
- **D28. Web search is off unless `GEMINI_API_KEY` is set;** with the key, `google_ai` as today.
  The Selenium mode and `SELENIUM_WEBDRIVER_PATH` are dead and go.
  *Since 0335 (2026-11-23, the product owner: the search on OpenRouter, where one key runs every seat):* search is a
  seat, **Web Search**, and is on where that seat's provider has its key; `WEB_SEARCH_MODE=off` turns it off. As
  shipped the seat is DeepSeek V4.1 Flash on OpenRouter, with OpenRouter's web search tool and Perplexity as its
  engine (Parallel the alternative; `search_engines` holds each engine's price per search and its parameters). A
  seat on a Gemini model searches with Google as before. `bambooai/web_search.py`.

## 8a. Still open

- **O9 - closed by D27.** Intervals, Endura and SweatStack fetch their data inside the executor
  container; with Docker the default compute they work in the self-hosted edition as they do in the
  hosted one. On the `--compute local` fallback they answer "needs an executor", which is now a
  stated property of the fallback rather than a gap.

- **O5. Team mode scope** (login, users table, per-user kernels): phase 6, after single-user ships.
- **O6. The template's prices.** `model_properties` ships with the release; self-hosted users own
  their price lines as the maintainer does. Zero for on-prem models is correct.
- **O7. What of the hosted edition's UI text remains visible** (tier names, "Pay as you go") when
  no tiers exist locally. Proposal: the three levels stay as presets of the template; the words
  about paying go.
- **D29. The local identity is `BAMBOO_USER=local` in `.env`** — a constant the user may change —
  used for `storage/<id>` and `config/<id>` (settled 2026-09-14; was O8; `memory/<id>` went with 2.8).

## 8b. Settled since (2026-09-16 to 2026-10-03)

- **D31. The Ollama adapter stays on the daemon's native API** (`/api/chat` through the `ollama`
  client), not on the OpenAI-compatible endpoint (ruled 2026-10-01, checked against docs.ollama.com).
  *Reason:* only the native API takes `options.num_ctx` per request, and the context length has to be
  set per request: a local model's default context depends on the machine's VRAM and can be 4k, the
  daemon truncates a longer prompt silently, and the analyst's prompt is 10-30k tokens with the
  contract at its start.
- **D32. Gateway providers are declined for now.** PR #61 (the LiteLLM SDK as a provider) and PR #62
  (a Requesty adapter) were assessed and set aside (recorded in the handover of 2026-10-03): the
  first is a heavy dependency duplicating what the adapters already do, the second good work but a
  copy of the OpenRouter adapter that would drift from it. *Reason:* a lean code base. If gateways
  are wanted, the unit is one generic OpenAI-compatible provider with a table of gateways, not one
  adapter per gateway.
- **D33. Documents** (2026-10-03) are designed in `docs/DOCUMENTS_DESIGN.md`: up to four per thread,
  parsed into units with locators, objects in the kernel read with cells, one `READ` action served by a
  Reader seat with verbatim passages cited as `[D1.17]`; a `READ` is a turn like a `SEARCH`. A first build
  with free look-ups, a `LOOK` action and an embedding stack was removed the same day after real runs.

## 9. Scope, phase by phase

Each phase is one commit series applied on the box, rehearsed on the stack in both modes, and
leaves the hosted edition working unchanged. "Done" is the acceptance line, not the file list.

### Phase 0 — the snapshot (needs the `BambooAI_Prod` bundle)
- Scan the tree and, separately, the old history for anything key-shaped; report both.
- `web_app/db_schema.sql` into `.gitignore` and out of tracking (D14). `docs/OSS_DESIGN.md` in.
- A fresh initial commit of the tree ("BambooAI 2.0 - initial public snapshot"); the private
  `main` reset to it, the old history on `history-pre-oss`; the exact commands for the box, the
  Mac, and the `v1-final` tag / `v1` branch on the public repo (D16, D18).
- **Done when:** the box runs from the snapshot with the battery green; both remotes show the
  same single commit; the scan is clean; v1 is reachable on GitHub.

### Phase 1 — identity: single-user mode (D4, D7)
- `AUTH_MODE=single`: `requires_auth` passes with the fixed local identity (O8) and no token;
  `/api/auth/status` says so; the browser skips the Auth0 SDK entirely and completes sign-in with
  the local user; the logout control is hidden; the workspace gate starts at "Preparing your
  workspace".
- The page must initialise without Supabase: the subscription check and the balance and usage
  routes answer a fixed local tier instead of 500 (today a Supabase outage blocks the page). This
  is the skeleton of the local accounts backend that phase 3 fills in.
- The settings dialog in single mode: levels as presets, no key entry, no Funds (D7, O7).
- Tests: the app-path suite for the auth mode; the stack gains `--edition local`, which runs the
  real app with `AUTH_MODE=single` and no Auth0 or Supabase stand-ins at all - from then on the
  stack tests the open-source edition for real, next to the hosted one.
- **Done when:** with only `AUTH_MODE=single`, `EXECUTION_MODE=api` and a model key in `.env`,
  the page loads, the gate runs workspace -> executor -> ready, and a question is answered.
- **Status 2026-09-14: done** (commits `fe35aef`, `2e2be56`, `2e33466`). Learned on the way: the
  Supabase and Stripe SDK imports had to become optional (the self-hosted edition does not
  install them - a packaging fact for phase 4); the dialog and the integration grid assumed the
  hosted tiers. The executor still comes through the orchestrator in this phase.

### Phase 2 — compute: the local kernel (D5, D27)
- `EXECUTION_MODE=local` reachable from the web app: `get_bamboo_ai` builds the instance without
  the orchestrator; upload loads the dataframe into the instance; the Data tab pages the local
  frame; the replay runs locally; the executor chip reads "Local" and is Ready at start.
- `EXECUTION_MODE=api` with `EXECUTOR_API_BASE_URL` set uses that executor directly - the Docker
  option, one `docker run` of the existing image, no orchestrator.
- Tests: the stack in local mode needs no executor process; the e2e story runs unchanged.
- **Done when:** the field-trial story completes end to end on the kernel in a subprocess, and
  again against a plain Docker executor.
- **Status 2026-09-14: done** (commits `5886a6a`, `e1d4cb1`, `ed2e046`). Learned on the way: the
  local reproduction run used `exec()` inside the web app's process (v1's design) - it now runs in a
  kernel subprocess; the plotly capture is optional there. Phase 1's dev-box test found that
  `webapp_gunicorn.conf.py` loads `/etc/bambooai/*.env` itself (so `bambooai serve` will not use
  it) and that the per-user folders belong to whoever runs the process - both for phase 4.

### Phase 3 — data: the SQLite backend (D6, D9-D13)
- `auth/supabase_client.py` becomes a facade over two backends selected by the presence of
  `SUPABASE_URL`: the current one, and SQLite in the working folder with the nine tables of D9
  (schema generated from the dump). The usage writer in `bambooai/db/` follows.
- The billing functions answer locally as in D10; the Usage dialog runs unchanged (D12).
- Tests: a unit suite for the SQLite backend; the local-edition e2e covers labels, favourites,
  the Usage dialog and an integration's configuration.
- **Done when:** a saved chain, its label and the Usage dialog survive a restart of the server.
- **Status 2026-09-14: done** (commits `6424c29`, `8c3da64`, `10af511`). The design changed for the
  better on the way: instead of a facade with two implementations of twenty functions, the local
  backend is a SQLite client that speaks Supabase's query-builder shape (`bambooai/db/local_store.py`),
  handed out by the two client factories - every function and route above them, including the label
  routes' inline queries and the usage dashboard, works unchanged. The store is one file,
  `bambooai.sqlite`, in `BAMBOO_DATA_DIR` or the working folder. The level saved from the dialog lives
  there (D7 amended: `BAMBOO_LEVEL` is the default before the first save, not the only source).

### Phase 4 — packaging (D19, D20)
- `pyproject.toml` (the package name `bambooai`, version 2.0.0, curated dependencies; the web app's
  templates and static files as package data), the `bambooai serve` command (working folder,
  default configs, generated secrets, browser), a Dockerfile for the app, the executor image as is.
- **Done when:** `pip install` from a clean virtualenv on a clean machine and `bambooai serve`
  reach the field-trial story with no other step.
- **Status 2026-09-15: built** (commit `ef2496c`); the clean-machine half of "done" is the Mac's
  to confirm (the sandbox has no network for dependencies). The working folder is `~/bambooai`
  (D30 amended: visible, not hidden; `BAMBOO_HOME` overrides; a code checkout is refused as the
  folder). The 1.x `setup.py` is retired.

### Phase 5 — CI and the release (D18, D21, D22)
- GitHub Actions: the battery and the stack's e2e in both modes on every push; the PyPI build on a
  tag. The README rewritten for 2.0 with the v1 note first.
- **Done when:** the public repo is green, `pip install bambooai==2.0.0` works, v1 is reachable.
- **Status 2026-09-16: built.** `.github/workflows/ci.yml` runs the battery and, in a second job,
  builds the executor image, on every push and pull request - nothing else: the first version also
  ran the story in all three compute modes, the persistence and package e2e and the start-up flows,
  and three runs each failed on a difference between a fresh runner and the machines the suites were
  written on (the stubs, the page's libraries, a Python without setuptools), so the browser suites
  and the package test run locally before every push (D22). `release.yml` publishes to PyPI on a `v*`
  tag through a trusted publisher (to be registered on pypi.org: owner `pgalko`, repository
  `BambooAI`, workflow `release.yml`, environment `pypi`). `LICENSE` (MIT) is in the tree; the README
  is the 2.0 one with a screenshot from the gallery. The public push procedure (the Mac, `public`
  remote): `git fetch public`, `git tag v1-final public/main`, `git branch v1 public/main`, `git push
  public v1-final v1`, remove any protection on the public `main`, `git push public main --force`,
  then `git tag v2.0.0 && git push public v2.0.0` when the release is wanted.
- **Status 2026-10-03: released.** The public repository carries 2.0 since 2026-09-16, with 1.x
  reachable as the `v1` branch and the `v1-final` tag; the trusted publisher is registered and PyPI
  has 2.0.0 (2026-09-17), 2.0.1 (the Ollama work) and 2.0.2 (2026-10-02, the vLLM adapter). Both jobs
  of `release.yml` run only when the repository is the public one (2026-10-01): the private remote
  receives every tag too, and its publish step used to fail against the publisher registered for
  `pgalko/BambooAI`. A release is a version bump in `pyproject.toml` within the series, then the tag.
- **Status 2026-10-06: 2.1.0.** Documents in the analysis (Phase 7), the analyst's contract as one page of
  Markdown, results recorded by the kernel (`RESULT(...)`), the reviewer with its evidence handed over in one call,
  a verification ledger and five perspectives, Quick and Deep without a reviewer, generated datasets (`DS.save`) in
  the Dataset cache, and the run's prompts read turn by turn and tidied - patches 0057-0096, executor build v51.
- **Status 2026-10-07: 2.1.1.** The configuration template tidied and repriced, OpenRouter's gpt-6.1-sol on the
  sol seats, and a pricing preflight that names any seat whose model has no price - patches 0097-0100. No kernel
  change: executor build v51 stands.
- **Status 2026-10-08: 2.2.2.** The Claude 5.5 family on the Anthropic adapter (effort, adaptive thinking with its
  summary in the card's reasoning fold, refusals named by category, temperature through extra_body), the contract's
  step section (`###STEP###`, for the person following the run - the THINKING section had tripped the 5.5 models'
  reasoning-extraction classifier), the forced report's card, the replay printing as the kernel prints, auxiliary
  files described in DATA, the template's Claude seats - patches 0101-0110. No kernel change: executor build v51
  stands.
- **Status 2026-10-13: 2.3.0.** Routines (docs/ROUTINES_DESIGN.md): an analysis saved as a method and run again on
  new data - the promoter's edits and inputs, run zero verified against the kernel's records, the manager and the runs
  table, versions, the loaders and the Dataset cache in the run dialog, the retirements, the computation path for a
  follow-up on other data; the figures step; the Code tab; the Plots tab in order; Ask about a plot with the picture;
  PR #63 (Stripe API 2026-09-30) with the SDK pinned and the webhook crediting a paid session only - patches
  0111-0141. Executor build v52 (each Intervals load marked with its key): the image is rebuilt with this ship.
- **Status 2026-12-09: 2.11.0 (patches 0422-0426; executor image v80).** The token view
  (`docs/TOKEN_VIEW_DESIGN.md`). With `BAMBOO_TOKEN_VIEW=on` and the Analyst on a vLLM server, the
  prompt dialog of a turn shows the reply as tokens, each coloured by the share the model gave it,
  the tokens it was least sure of, and a token's other choices. **Branch** beside a choice goes on
  from that token with the choice in its place: a branch of the Analyst's turns whose first reply
  the server writes on from the kept tokens. For every provider the prompt dialog now shows what the
  seat wrote back. The switch is off by default; the executor image is unchanged; no migration.
- **Status 2026-12-08: 2.10.2 (patches 0420 and 0421; executor image v80).** The name of an uploaded
  file stayed with the session after another load: a table that an integration or the dataset cache
  loaded afterwards was headed by it in the data block the Analyst reads, and a dataset locked from
  the Data tab carried it as `shown_as`. The host keeps the name with the id of the table it was
  given for, so it goes when another table takes that one's place; `training.data_tab()` names a
  table by its file only where the data is an upload. The executor image is unchanged; no migration.
- **Status 2026-12-08: 2.10.1 (patch 0419; executor image v80).** A fresh install of 2.10.0 could
  not build the client for a vLLM server, and a run on the local model ended on its first turn. The
  adapter made the client's timeout with the httpx library; the openai client is built on httpx2,
  which has refused another library's timeout since its 2.17 (2026-11-30). The adapter now uses the
  client's own class, `openai.Timeout`. The Ollama adapter gives its timeout as plain numbers, and
  the DeepSeek adapter builds its client with its own key alone. `openai` is asked for below its
  next major (`>=1.30,<4`). `tests/analyst/test_adapter_clients.py` builds each of these clients,
  with the providers' own packages where they are installed. The executor image is unchanged; no
  migration.
- **Status 2026-12-07: 2.10.0 (patches 0403-0418; executor image v80).** Training mode, for the
  post-training of a local model for the Analyst's seat and for benchmarks
  (`docs/TRAINING_DESIGN.md`, agreed 2026-12-06, shipped in the package). With `BAMBOO_TRAINING=on`
  in `.env` every analysis run from the page leaves a record under `training/sessions/`: a line for
  each model call, and a summary. `bambooai episode` runs one task of a task list on a dataset
  folder, in an executor container of its own, and leaves the same record. `bambooai run` runs a
  whole list that way, each task as often as asked and several at once, and goes on where it stopped
  with `--resume`. `bambooai compare` puts two of its result folders side by side in one table. The
  Dataset cache dialog locks what is on the Data tab as a dataset that never changes; for that the
  executor has one read-only route more (image v80). With `--tokens`, `run` and `episode` ask a vLLM
  server for the tokens of the Analyst's replies and how likely it rated each, and the record keeps
  them. The hosted service never records, and has neither the group nor its routes. With the
  release: a reply that a vLLM server cut at the max tokens is told to the session as one, as the
  hosted providers' are; the template has Qwen4-35B-A3B, served by vLLM (`qwen4-35b-a3b`, its levels
  low, high and xhigh) and by Ollama (`qwen4`); and its cost tier's Reviewer is Sonnet 5.5 in place
  of Grok 4.7, through OpenRouter as the tier's other seats are, so that one key runs the default
  preset as before. The hosted editions rebuild the executor image as v80 and restart the
  orchestrator; no migration. In the same release, from the four patches made after its first
  release patch (0414-0417): `bambooai compare` takes `--where KEY=VALUE` and then reads, in both
  result folders, the episodes that carry a label: a value of the task's `metadata` or of the run's
  `--meta`. One run of a task list gives the table for the whole list and for each part of it
  (`docs/TRAINING_DESIGN.md`, section 13). A dataset's description is refused where a notes file's
  name and its role disagree: a host knows the notes and their codes by the name a file is placed
  under (`context_notes_`, `context_codes_`), and a run on such a dataset went through with no notes
  (section 8). The lock's answer in the Dataset cache dialog is plain text, with no frame around it.
  A mark (`grade.json`) may name the episode it marked: the comparison then tells a mark of an
  earlier run by that name, and not by the two files' times, which a copy without its times and a
  clock that differs both upset (section 12). The release's last patch (0418) takes these four in;
  the tag sits on it.
- **Status 2026-12-03: 2.9.7 (patches 0398-0402).** A failed cell's row is red on its mark alone -
  its border, its cross, its label -, and what the error says stands in an output's colour (0401):
  the row no longer looks as if the app had failed. A synthesis reads as one account of its thread
  (0400): the outline follows the course of the exploration, each section is written as the next
  part - its call reads what is written so far and what is to come -, a citation stands once for a
  passage, and the limitations are a closing passage. A synthesis' plots follow their chain (0399):
  a chain left out brings none, a supporting chain's are all in the appendix, a key chain's all in
  its sections, whether the mark is the suggestion's or the person's; Pick has no switch on a plot,
  and the Outline keeps the plots left out in a tray to be dragged back. The three long test scripts
  are kept in parts by area (0398, `tests/parts.py`): each is still one script by its name and runs
  the checks it ran, in the same order, and a part of one can be run with the parts it needs. No
  image change: the hosted editions pull and restart the web app; no migration.
- **Status 2026-12-03: 2.9.6 (patches 0370-0397, of which 0378 takes 0376 and 0377 back
  and 0383 and 0384 are the clean-up of 0379-0381; executor image v79 stands).** Dictation: the
  query box has a microphone beside its send button. What is said is recorded by the browser, written down by the
  Dictation seat's speech model - OpenAI's GPT Transcribe on OpenRouter as shipped, and where a configuration has no
  such seat - and put into the box as spoken, after anything typed; nothing is sent until the person sends it. A take
  is three minutes at most, Esc throws it away, and the recording is not kept. It is no query and no chain of its
  own: its cost, as the provider reports it, is logged with the next model call (`bambooai/dictation.py`,
  `web_app/dictation_routes.py`, `web_app/static/js/dictation.js`). In the code trace's Steps a sentence of a step's
  lines with a number the step did not print is left out alone, and a step left without what it did says the
  analyst's sentence under Did (`analyst/plain.py`, `code-map.js`). The version 1 synthesis is gone - the map's
  Synthesise button, its canned question, the infographic and its Image Generator seat -, and the synthesis of a
  thread takes its place: the person picks the chains, numbers and plots that go in, a model call suggests the marks
  and outlines the document, which is written a section at a time from those alone, nothing computed or drawn again,
  and kept with the thread - on the Workflow map a bar at its top starts one, and once written its box over the
  chains opens it, as a button on the thread's card in Saved workflows does (`analyst/synthesis.py`,
  `web_app/static/js/synthesis.js`; docs/SYNTHESIS_DESIGN.md); its plots are pictures drawn at the size they were made
  for and shrunk as a whole, a click opening one full size, and a plot is left out from the outline's appendix as
  from Pick. A chain's box clicked on the Workflow map is the chain whose Pathfinding and Analysis maps the maps
  drawer shows; Go to chain brings it on screen and shuts the drawer (`maps.js`). Saving a synthesis is a step of its
  own: writing one saves nothing in a thread not yet saved, Save in the document's bar saves the thread whole with it,
  and the bar, the map's box and the top bar's Save pill then read Saved (0382); from Saved workflows a synthesis
  opens on its workflow, in the same dialog (0385); a box at the Outline takes the person's instructions for the
  document - what to lead with, stress or play down -, which the writing follows and the synthesis keeps (0386);
  text selected in the document gets the page's bar, and Ask is typed in a line under the paragraph and answered
  there in a note, kept with the synthesis - a query of its own, as a question about an analysis is (0387). The
  bar stays for text selected under an open note - it came and went at once, in the Answer tab since 2.9.5 and in
  the synthesis's document (0388). Edit, beside Ask and Copy, opens the paragraph where it stands, as plain text,
  and Save keeps it with the synthesis, which then says it was edited - no call, no query (0389). The report of a
  finished analysis is changed the same way, in the Answer tab: Edit opens the part the selection is mostly in, and
  Save keeps the report as the person left it - the report from then on, for the export, a follow-up, the saved
  analyses and a later synthesis. The guards read it again, the tab says when it was edited, and no copy of the
  text before is kept (0390; `analyst/edit.py`, `web_app/static/js/edit.js`). A selection made by hand seldom ends
  where it was meant to (0391): Edit opens the text that holds most of it - not the heading it happens to begin at
  -, the bar stays with its selection when the text is scrolled, the same words can be selected twice, and the
  synthesis's dialog is not drawn again under a press, keeps its place when it is drawn, and is not shut by text
  selected to its edge. The number check reads the last number of a sentence (0392): until then a number right
  before a full stop was read as none, so "The gap is 0.57." was never checked. The synthesis's table of key numbers
  stands in the appendix (0393), after the limitations and before the supporting plots: under the opening, a long
  table stood between the reader and the text. The outline's cards hold chains and plots, and no numbers (0394): a
  plot is a row, dragged to its place - in its section, in another, in the appendix, which keeps the order it is
  given -, and a section's numbers are those kept of its chains.
  What the Pathfinder hands over
  (0379-0381; docs/ARCHITECT_DESIGN.md §2.26): its instructions open on the two parts of its work - with the person,
  then for the Analyst - and say what the Analyst can do with what it is given, so the question states what is settled
  as settled and leaves what is open to the Analyst; the step that draws the figures is given them in words and no
  draft, and chooses how they look; a figure holds eight names; a saved analysis the brief builds on is reused - its
  method and settings -, its numbers history; Start analysis is greyed while pressing it would start nothing. A
  question that follows an analysis starts from it (0395; §2.27): the Pathfinder is given the last report whole,
  each earlier question whole and the figures agreed for it - of a saved analysis it finds, its figures too -, and
  the model that drafts the figures the code of the analyses before, so that a figure drawn before is drafted the
  way it was drawn; a reply that gives more figures than a brief holds is told so at once. No rule was added. A
  figure that stays as it is keeps its draft, and a change starts from the draft in view (0396; §2.28): a draft on
  made-up numbers is kept under its figure alone, a round starts from the cells behind the drafts of the brief the
  change was made to, and figures a reply gives under `brief` are taken. No image change: the hosted editions pull
  and restart the web app; no migration.
- **Status 2026-11-28: 2.9.5 (patches 0361-0369; executor image v79 stands).** Asking about a
  selection: text selected in the content pane gets a small bar - Ask, Copy - that takes no focus, so the selection
  stays and copies as on any page. Ask puts it on the query box as a quote, and the question typed there is answered
  in a few plain sentences, in a note under the passage, which stays marked: one model call, and no analysis starts.
  A follow-up is asked the same way, from words selected in the note or in the marked passage; everything asked about
  an analysis is one conversation, kept with it. A plot is asked about the same way: its chat button puts it on the
  query box, its picture goes with the question - to the Pathfinder's model, or the analyst's where only that one
  reads pictures - and the answer stands under the plot. The popup that opened at every mouse-up, and dropped the
  selection, is gone, and so is the plot's own question row, which started an analysis
  (`web_app/static/js/selection.js`, `explain.js`; `analyst/explain.py`). An Adaptive run no longer ends with a call on
  the Reviewer: the reviews during the run stay, the one after the report is gone. Nor does an analysis end with its
  report rewritten in plain language: the Answer tab's Simplify asks for that version, once, and it is kept
  (`web_app/static/js/simplify.js`, `web_app/simplify_routes.py`). It ends with one short call instead, on the
  Rewriter's seat, that puts every step of its code trace into two plain lines - what the step did, what it showed
  (`analyst/plain.py`). No image change: the hosted editions pull and restart the web app; no migration.
- **Status 2026-11-27: 2.9.4 (patches 0358-0360; executor image v79 stands).** The three load dialogs end a load as
  one: the Load button grey and still while it runs, *Loaded* with the counts once the data is in, the dialog closing
  itself 1.5 s later; something not loaded keeps it open with the note (docs/DATASETS_DESIGN.md section 19). The
  hosted edition's Stripe webhook credits a paid session again: it read the event through the library's objects,
  which are not dicts since stripe-python 15.0; it reads the JSON itself now, and a suite runs it against the real
  library. No image change: the hosted editions pull and restart the web app; no migration.
- **Status 2026-11-25: 2.9.3 (patches 0354-0357; executor image v79).** For large datasets. The kernel saves a large
  state for less: a frame's text columns as blocks kept once, the buffers named in threads, the dataset's fingerprint
  taken in runs of rows; the executor's main process and the kernel's worker give freed memory back to the system
  after a load (docs/BRANCH_DESIGN.md section 3). The hosted tiers' memory was measured on a year of second-by-second
  rides and left as it is (the handover, 0354). The size the executor's cache gives a frame is its arrays and each
  object once, from a sample of the rows past 16,384 - no count row by row at every put (0356). The hosted editions
  rebuild the executor image as v79 and restart the orchestrator; no migration.
- **Status 2026-11-25: 2.9.2 (patches 0352-0353; executor image v77).** A state the kernel goes back to holds the
  dataset's rows in the order a cell gave them: a `df` a cell had only sorted, shuffled or reversed passed for the
  dataset as loaded, and came back in the order it was loaded in - after a failed cell, on a branch, on a follow-up
  (0352; docs/BRANCH_DESIGN.md section 3). 2.9.0 and 2.9.1 carry the fault. The hosted editions rebuild the executor
  image as v77 and restart the orchestrator; no migration.
- **Status 2026-11-25: 2.9.1 (patches 0335-0351; executor image v76).** Web search is a seat, Web Search, on
  OpenRouter as it ships - DeepSeek V4.1 Flash with OpenRouter's web search tool, Perplexity its engine and Parallel
  the alternative - so one OpenRouter key runs the search as it runs every other seat; a seat put on a Gemini model
  searches with Google as before. Search is on where the seat's provider has its key. Each search is charged at its
  engine's price; an answer given without a search is not passed on; a figure counts as sourced only where the answer
  ties it to a page the search returned, and the answer's sources are the pages it links (0336, after the first live
  search); a page has one number along a thread, the claims a run's searches tied to a source stay in its view, and
  its report ends with the pages it cites, each citation a link to its page (0337, after the second). The host sends
  those pages with the report as data, and the page draws the list and the links from them; a list the analyst writes
  is dropped (0338, 0340). In the left pane a search stands on its turn's card, its query and its pages by the same
  numbers (0339). A run may search 2 times in Quick, 4 in Deep and 6 in Adaptive; what its searches cost counts toward
  its dollar budget, and once it has searched its task line says how many searches are left (0341). The Gemini
  adapter counts the thinking and the pages its URL tool read. A result line names what its bounds are where they are
  no confidence interval - `RESULT(..., interval="range")` -, and the results so far hold the newest cell's lines
  (0342, image v76). A run is shown on the page and nowhere else: the mode outside the page - a terminal, a notebook,
  `webui=False` - is removed, with the two packages only it needed, `termcolor` and `ipython` (0346). A run asked
  for without a mode is a quick run: the two older switches that chose one - the host's `planning`, a request's
  `auto_explore` - are gone, with the arguments, routes, functions and imports nothing used (0347). The routes by
  which the integrations load data are held by a suite of the battery, which needs no browser (0348). A session
  whose dataset was taken off still gets its instance when the executor's address changes, and a file loaded from
  the dataset cache reaches the analyst (0349).
  `python -m bambooai.web_search` runs the seat once and says what it found and what it cost (D28). The hosted
  editions rebuild the executor image as v76 with the app and restart the orchestrator; no migration;
  `requirements.txt` names PyYAML, requests and psutil, which the hosted app imports (0350). The Mistral adapter
  takes the SDK's client from where the SDK installed keeps it: under `mistralai.client` from 2.0 on, at the top of
  the package in 1.x (0351).
- **Status 2026-11-22: 2.9.0 (patches 0318-0334).** Branching an analysis (docs/BRANCH_DESIGN.md). The person goes
  back to any turn of an analysis, gives the Analyst a hint, and the analysis goes on from there another way; the
  first way stays, and the Analysis map shows every turn of every branch. The kernel keeps its state after every cell
  and goes back to any, with nothing run again (executor image v75, `cloudpickle`); a follow-up asked from an earlier
  chain starts the same way. A branch runs in the mode and under the brief of the run it goes on from, without the
  Architect; a hint outranks the brief; the person pays for the new turns only. Branches are saved with their thread,
  and memory takes the way saved from or gone on from. The code map and the Investigation tab of a branch say what it
  kept and what the person said. Each turn's card has a branch button, and so has each of the Architect's. The three
  maps are the Workflow map (a thread's chains), the Pathfinding map (the steps that made a brief) and the Analysis
  map (an analysis's turns): one button on the left bar opens them in one drawer, with a switch between them (0327).
  The Architect is the Pathfinder and the Code map the Code trace (0328): on the page, in the prompts, in the README
  and as the seat's name in `LLM_CONFIG`, where a config written before is still read. The drawer lies over a dimmed
  page, as a dialog does, and its map holds its zoom under the pointer; the Investigation tab has arrows between an
  analysis's branches; the Code trace's ways in say its name (0329). A branch's kept turns stand in one fold over
  its hint's card; the maps' foot says everything; a chain's box has no way into the Code trace (0330). A framed
  analysis's branch shows the drafts of its brief (0331). The maps' foot says from the first what the box in use is
  (0332), and is a panel on the right of the map, one for the three maps; a click picks a box, its button goes there
  (0333). The template has inkling-2-mini, a reasoning model served by vLLM (0334). Also in it: a correction of a
  result marks the line it replaced, not every line of its cell - in the ledger of the prompts and on the code map
  (version 5). The README has the three levels of branching: the thread, and in a chain the Architect and the Analyst.
  The hosted editions rebuild the executor image as v75 and restart the orchestrator; no migration.
- **Status 2026-11-20: 2.8.1 (patches 0316-0317).** The conversation with the Architect in steps, with a map of
  them (docs/ARCHITECT_DESIGN.md §2.25). What the person says or changes, with the Architect's reply, is a step.
  They go back to any step - with the arrows on the Brief tab, or on a map of the steps in the Workflow map's
  drawer - and go on from it: another way, of which the Architect reads the conversation up to that step and
  nothing after. The way that was left stays on the map, to go back to and to go on from. Both panes show the
  step on screen; an analysis starts from it, and the run - and memory, once it is saved - keep the way that ran.
  Also in it: the OpenAI adapter reports an API error that has no JSON body - a timeout, a dropped connection - as
  that error (the public pull request 65). Image v74 stands; no migration.
- **Status 2026-11-19: 2.8.0 (patches 0294-0315).** The Architect and memory from saved analyses
  (docs/ARCHITECT_DESIGN.md). An optional step before an analysis frames the question with the person: it talks as
  a tutor would, says the question back in plain words (0306), and writes a brief - the decision, what they think
  and expect, what the view rests on, other explanations, what is fixed. It checks what the brief rests on against
  the loaded data with counts, lists and totals, and may propose two other explanations; the Analyst is held to the
  brief, and the report says how the result stands against it. A finished analysis offers next questions at five
  levels, each from a line the analysis left; the Explore tab and the ideas path are gone. The old memory - the
  cards, distilling on save, `RECALL`, the library's `memory_path` - is retired: memory is the person's saved
  analyses, with the brief and the conversation of a framed one, read by a model with code in a sandbox and by a
  second model on pieces, quoted exactly and checked against the record, and reached through the Architect; the
  Analyst opens only what the person ticked. Save as favourite is one click. Three optional seats (`Architect`,
  `Memory Reader`, `Memory Pieces`). Image v74 stands; no migration. From the product owner's live tests before
  the tag (0307-0315): the question changes as the conversation goes and the brief shows only the parts that hold
  something; a saved analysis is built on by answering the Architect; the figures of a brief are drafted before
  the run; what the report says against the brief is on the Brief tab and not in the Answer; the question is read
  as the Analyst will read it before an analysis starts; next questions are a panel in the closing card.
- **Status 2026-11-14: 2.7.4 (patches 0291-0293).** Routines across athletes and without data
  (docs/ROUTINES_DESIGN.md §23, §24). The Summary's *All athletes* sets each athlete's run of one week, month or set
  of dates side by side and offers the run where there is none; the position by the arrows counts the athlete's own
  runs, and its name switches to another athlete's run of the same period. A chain that used no dataset - a
  simulation - is saved verified and its routine runs without data: the inputs are the values its code starts from
  (the promoter has a brief of its own for such a chain), several points one input as rows of numbers. For every
  routine the custom runs' table says the inputs the runs differ in, a run's Data tab lists its inputs, and a routine
  that records no result lines lists its runs. Image v74 stands; no migration.
- **Status 2026-11-14: 2.7.3 (patches 0281-0290).** Routines rebuilt (docs/ROUTINES_DESIGN.md §19, §22): a version
  keeps the chain's code as written; a run executes it a statement at a time, so a step that cannot be computed on
  the data costs its own lines - blank, with the reason - and not the run; a window with no data is an empty run; a
  column emptier than in the analysis's data is marked; Save proves a shorter run and tries the method on a day, a
  week and a month of the original data. Gone: the condensing pass, the consolidation and the `Condenser` seat of
  2.7.2, and *Fix it in the analysis*, which came and went inside the series. Also: custom instructions for the
  promoter (§15.6), the promoter reading the chain without its exploration, the athlete named from the first run,
  the README rewritten, the public PR #64. Image v74 stands; no migration.
- **Status 2026-11-08: 2.7.2 (patches 0259-0280).** Routines by the calendar (docs/ROUTINES_DESIGN.md §14-§21): a
  run on a day, week, month or year with the units not run yet filled from one load; the Summary by interval with a
  thumbnail per line and the enlarged chart; the promoter picks the lines a run compares and names them; the save's
  checklist; identifiers never inputs; the condensing pass (the cells nothing rests on and the prints go, checked
  against run zero) and the consolidation by the `Condenser` seat, in the template; the Summary as one column; the
  reach and the window per tier (docs/DATASETS_DESIGN.md §18: four years back, a year at a time on pro and local) in
  the Intervals.icu dialog, the Dataset cache's Load row and a routine's custom window; custom runs opened, deleted and
  compared with any earlier one. Image v74 stands; no migration.
- **Status 2026-10-31: 2.7.1 (patches 0255-0258).** The Usage dialog rebuilt (docs/USAGE_DESIGN.md): each model call's row
  keeps the cache split, what the cache saved and the fees (the hosted table takes `docs/sql/usage_cache_fields.sql`
  once; the local file upgrades itself); one `/usage` answer and a dialog of four tabs - the tiles with their deltas,
  a stacked column chart by seat, model or mode, the seats and models with list prices, the ledger of analyses with a
  detail pane, the raw calls, Export CSV - the page's own SVG, Plotly left to the figures; the usage ledger
  (`storage/<user>/usage_ledger.jsonl`, one line per run as it ends) so an analysis keeps its question, mode and
  outcome after its unsaved thread file is discarded; the stack walk checks the dialog against the rows. Image v74 stands.
- **Status 2026-10-30: 2.7.0 (patches 0237-0253).** Keys per athlete (docs/DATASETS_DESIGN.md §17): one Intervals.icu
  key per athlete, named by the service when saved, the hosted table migrated once by `docs/sql/intervals_keys_per_athlete.sql`
  and the local SQLite file by itself; the Intervals.icu dialog opens on a roster of the athletes; the Dataset cache
  lists athletes with a key and nothing held; a routine run picks the athlete, the comparison and the history stay
  within one athlete's runs, the Comparison tab says whose and when, the arrows within the athlete (0249-0252; the
  executor image stays v74). Before that, datasets by subject, steps 1-3 (docs/DATASETS_DESIGN.md):
  the Intervals loader keeps the store and the window's files under the subject's folder, `datasets/<user>/intervals/
  <athlete id>/`, with the subject's record beside them; a key's mark folder is adopted on the first load; the load
  record, the routines and the runs carry whose data; the cache check matches by the subject (0237, v67). The store
  keeps the laps, the wellness log by day, the calendar by entry and the profile's snapshots, and the window's files
  go under the subject's `views/` (0238, v68). The Dataset cache dialog draws the cache as a tree - source → athlete
  → dataset, a click opening the details with Load (from the store alone, nothing fetched), Load to today and
  Forget - from `/cache/inspect`'s `tree`; `/cache/forget`; window files older than a month leave (0239-0241,
  v71). The dialog redesigned after the product owner's second look: the lines are the Intervals.icu dialog's
  datasets plus the frame, each with its columns and a dot for what is on the Data tab; one dataset can be loaded
  alone (`with_frame` off); Forget is off the Data tab and out of the cache; each line says in words whether it is
  on the Data tab; a line's span is the window its loads covered, on the record; earlier loads are deleted on the
  executor's first start; one athlete at a time on the Data tab, the rule where the pills are made, the ledger saying another subject's data, a load for one athlete under another's key refused (0242-0248, v74). **Executor build v74**: the image is rebuilt with this ship.
- **Status 2026-10-28: 2.6.1.** A first address refused no longer marks a connection that then answered (on a box
  without an IPv6 route every dual-stack host would have read as "no connection" under a download that worked); the
  executor suite's checks hold on the public CI's runner - patch 0235. **Executor build v66**: the image is rebuilt
  with this ship.
- **Status 2026-10-28: 2.6.0.** The reach record (docs/REACH_DESIGN.md): the kernel records, per cell, what the cell
  touched outside the data - the hosts and the bytes each way, the files outside the data, the environment names, the
  programs started - each marked whether the question asked for it; a refused cell is its own state, not a failure;
  the record on the closing card, the pane's rows, the Investigation tab and the code map; the tally script per
  model; the cloud instance metadata address refused by the kernel; two blacklist faults fixed (the `os.exec` and
  `os.spawn` families, the text of f-strings) - patches 0230-0232; a library's scan of the import path and the record's
  state names out of the registry - patch 0234. Executor build v65.
- **Status 2026-10-24: 2.5.1.** The code map's ways in and out: a `[cell n]` citation in the report opens the map on
  that number; the eye on each notebook cell opens it at that cell; the recipe panel offers the other view; *Open in
  the notebook* lights the lines behind the number in the cell (map version 3). The diagram zooms as the Workflow map
  does. The `[cell n]` chip and the panel's buttons in the result colour; the light theme's result border. The
  README's figure. The stack's fake wellness on a cycle every window holds - patches 0220-0228. No kernel change:
  executor build v63 stands.
- **Status 2026-10-21: 2.5.0.** The code map (docs/CODEMAP_DESIGN.md): how a chain got from its data to its numbers,
  read mechanically from the committed cells and the kernel's record - no model call, nothing of it in a prompt -
  built at the chain's end and kept with it; the Steps view with the inputs as lanes, the recipe diagram of each
  number, the panel and the checks worth making; opened from the closing card's link or the Workflow map's eye -
  patches 0210-0217. The record's registry per cell, each RESULT's line and the run's mode (0210); the note surviving
  a review, CTX's tables typed (0208); the README's figure (0218). Executor build v63 (0210): the image is rebuilt
  with this ship.
- **Status 2026-10-18: 2.4.2.** The context's reading: each code with which way it points against the person's usual
  state, said or inferred, and the day it describes; a tag a label and a copy read once; each passage with its
  activity's day; earlier passages beside each batch; the calendar's categories on the map; the profile's custom sets
  and which end of the wellness scales is good; the report turn at medium effort; an action written as a tool call
  taken - patches 0191-0206. Reading version 4: the first load of each subject re-reads its passages once. Executor
  build v62 (0195, 0196): the image is rebuilt with this ship.
- **Status 2026-10-17: 2.4.1.** The README's head and overview in a technical register (patch 0189); no code change,
  executor build v60 stands.
- **Status 2026-10-17: 2.4.0.** The context (docs/CONTEXT_DESIGN.md): the words written beside Intervals.icu data -
  messages, notes, the plan's prose, calendar entries, custom fields - as a file of the load, coded against a codebook
  by the Coder seat, `CTX` in the kernel, `READ CTX` through the Reader, passages cited as [C.n] and shown as chips,
  the codebook screen with the coach's decisions; the Intervals.icu store (docs/INCREMENTAL_LOADS_DESIGN.md): a load
  downloads only what the store lacks, the hosted executor's datasets in a Docker volume per user (`nomad/jobs/`); the
  load dialogs' one grammar; the rider profile, the custom zone times and every custom field under its code
  (docs/RIDER_PROFILE_DESIGN.md); the auxiliary limit derived from the loaders' registry; the report's title as its
  first line, heading the Answer tab and the PDF export's top section (title, the question as understood, the data,
  the day and the reproduction verdict) - patches 0142-0187. Executor build v60: the image is rebuilt with this ship,
  and the four Nomad jobs re-registered for the volume.

### Phase 6 — team mode (O5)
- A users table, a login page, per-user kernels (subprocess or Docker), one process.

### Phase 7 — documents in the analysis
- Up to four documents a thread (PDF, Word, Markdown, text) parsed into units with locators and kept as
  thread files; a map of each in every prompt and the objects in the kernel; the READ action with
  verbatim, verified passages; `[D1.17]` citations with the passage on hover; the Reader seat. The
  design is `docs/DOCUMENTS_DESIGN.md`; it is hosted-path work, dev box first.
- **Status 2026-10-03: built and consolidated on the Mac; the hosted push pending.**

Phases 0 and 1 go together; nothing is installable before the identity seam works.
