# FinStack test harness

This harness tests the **compilation-skills** Claude Code plugin (v0.3.5 by default; earlier versions back to v0.2.0 are kept alongside it under `plugins/` for comparison) against the five simulated engagements in `Engagement-0*`. It works like this:

1. It runs the plugin inside Claude Code through the **Claude Agent SDK**, with one conversation per engagement.
2. It **releases each engagement's files in stages**, the way a person receives them. The agent finishes each batch before the next one arrives.
3. It **keeps the answer keys away from the agent**. They are never copied into the agent's workspace, and any tool call that points at them is denied.
4. It **records everything** for each stage: every tool call, every reasoning summary, every message and every file written. You can replay all of it in a local HTML viewer.
5. It **grades** each engagement. Deterministic checks compare journals, adjusted TBs and key figures against the answer keys. An LLM judge scores the judgement calls. Scorecards can be compared across runs and plugin versions.

You don't need an API key to try it. The `mock` backend drives the plugin's real engine through the same pipeline.

---

## 1. Setup

### Windows (PowerShell)

You need Python 3.10 or later, and **Git for Windows**, because Claude Code runs its shell commands in Git Bash.

```powershell
cd C:\Users\justi\Development\fs-agent-test
py -m venv .venv
.\.venv\Scripts\Activate.ps1          # if blocked: Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
python -m pip install -r requirements.txt
copy .env.example .env                 # then open .env and paste your key after ANTHROPIC_API_KEY=
python -m finharness doctor
```

**The API key** goes in `.env` in this folder. That file is git-ignored and the harness reads it at start-up. Alternatively, set it for the session with `$env:ANTHROPIC_API_KEY = "sk-ant-..."`. A real environment variable wins over `.env`. Don't put the key in `config/` or the README.

On Windows the harness re-runs itself in Python's UTF-8 mode, so the packs' text reads correctly. Agent workspaces go under `%TEMP%\finharness-work`, outside this folder.

### macOS / Linux

```bash
cd fs-agent-test
python3 -m venv .venv && . .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env        # add your key, or: export ANTHROPIC_API_KEY=sk-ant-...
python -m finharness doctor
```

### Where the engagement packs are

`engagements_root: auto` looks for a `packs` folder inside the harness, which is how this copy is laid out (`packs\Engagement-01-New-Client`, and so on). If there isn't one, it looks in the folder above the harness. To keep the packs somewhere else, set `FINHARNESS_ENGAGEMENTS_ROOT` (in `.env` or the environment) to the folder that holds the `Engagement-0x-...` folders.

## 2. Check the staging and the answer keys (no key needed)

```bash
python -m finharness validate        # every manifest: stages, withheld files, answer-key parsing, leak check
python -m finharness plan E03        # list exactly which files are released at each stage
python -m pytest -q tests            # self-tests (guard, graders, manifests, a full mock run)
```

`validate` fails if any stage would release a file from an answer-key folder, a README, or anything else that looks like answer material. It also checks that every expected journal in the answer keys balances.

## 3. Dry run with the mock agent (no key needed)

```bash
python -m finharness run all --backend mock --mock-mode oracle --tag mock-oracle
python -m finharness run all --backend mock --mock-mode naive  --tag mock-naive
python -m finharness serve           # then open http://localhost:8765/index.html
```

- **oracle** reads the answer key, which a real agent can never do, and posts the expected journals. It checks the graders: journals and adjusted TB should score about 100.
- **naive** logs and maps files but raises no journals. It shows the floor.

Both modes exercise staging, the plugin's approval hook, the isolation guard, the between-stage reviewer, the trace and the viewer. Key figures score low in both, because the mock maps the TB crudely (anything unmapped goes to "other expenses"). Mapping is the agent's job.

Mock results from the build (deterministic score only; the judge needs a key):

| Engagement | oracle | naive |
|---|---:|---:|
| E01 Fernhaven (single entity) | 79.7 | 14.6 |
| E02 Ridgeline (recurring, reclasses) | 74.1 | 14.6 |
| E03 Totara Point (consolidated group, AUD sub) | 74.8 | 14.7 |
| E04 Whitcombe (4 entities, no consolidation) | 79.6 | 14.6 |
| E05 Kauri Ridge (MYOB→Xero, complex) | 68.4 | 18.3 |

In oracle mode, journals scored 98 to 100 and adjusted TB scored 100 on every engagement.

## 4. Real runs (needs an API key)

```bash
# key from .env, or: export ANTHROPIC_API_KEY=sk-ant-...   (PowerShell: $env:ANTHROPIC_API_KEY="sk-ant-...")
python -m finharness run E01 --stages 1                 # smoke test: first stage only
python -m finharness run E01 --tag plugin-0.3.0         # one engagement
python -m finharness run all --tag plugin-0.3.0         # all five
python -m finharness run E01 --plugin plugins/compilation-skills-0.2.0 --tag plugin-0.2.0   # the old version
```

Useful options:

| Option | Effect |
|---|---|
| `--model claude-opus-5-5` | Agent under test (default in `config/default.yaml`, env `FINHARNESS_MODEL`) |
| `--effort high` | low / medium / high / xhigh / max |
| `--plugin plugins/compilation-skills-0.3.0` | Test another plugin version |
| `--stages N` | Run only the first N stages |
| `--reviewer none` | The simulated reviewers approve nothing between stages |
| `--interactive` | You answer the plugin's in-stage reviewer prompts at the terminal |
| `--run-id <id>` | Add engagements to an existing run |
| `--keep-work` | Keep the agent's temp workspace afterwards |
| `--judge-dry-run` | Grade deterministically and write the judge request without calling it |

**Cost.** Each engagement has a budget cap (`max_budget_usd_per_engagement: 40`) and a turn cap per stage (`max_turns_per_stage: 200`). Spend is recorded per stage in the trace and shown on the scorecard. (The SDK reports a running total for the session; the harness records each stage's own share, so the engagement cost is the sum of the stages. Runs made before 28 November 2026 recorded the running total per stage, and grading them now reads them correctly.) Start with `--stages 1` on E01 to see what one stage costs before running all five.

Re-grade a finished run with `python -m finharness grade runs/<run-id>`. Add `--skip-judge` to reuse the previous judge result.

## 5. Watching what the agent did

Each engagement run writes `runs/<run-id>/<engagement>/`:

| File | What's in it |
|---|---|
| `trace.html` | **The viewer.** Timeline of every stage, thinking, tool call, result and file change. Filters, search, and replay (play, step, speed). Plus a Scorecard tab, a Files written tab (snapshots of each file at the end of each stage) and a Prompts/setup tab. |
| `events.jsonl` | The normalised trace, one event per line (schema in `finharness/tracing.py`) |
| `raw_messages.jsonl` | Every SDK message exactly as received |
| `files/<stage>/...` | Copies of every file the agent created or changed in that stage |
| `workspace_final/` | The agent's whole workspace at the end (plugin records, outputs) |
| `scorecard.json` / `.md` | Scores, matched and missed journals, figure differences, process metrics |
| `judge_request.json`, `judge_result.json` | Exactly what the judge saw, and its verdicts |

`runs/index.html` lists every run. Tick two runs to compare them side by side. `python -m finharness compare <runA> <runB>` prints the same comparison as a Markdown table. The pages are static HTML, so you can open them straight from disk. `serve` is only for convenience.

## 6. How the isolation works

- The agent works in a fresh workspace **outside** the harness and the engagement folders (system temp dir by default, `FINHARNESS_WORK_ROOT` to change). The harness refuses to start if that folder is inside either one.
- At each stage, only that stage's files are copied into `inbox/NN-stage/`. Answer-key folders, README files and E01's demonstration checklist are never copied.
- The plugin is copied into the work folder, so the agent never needs a path into the harness.
- A PreToolUse hook and the permission callback deny any tool call whose path or command mentions the engagements root, the harness, the runs folder or an answer-key folder name. Each denial is logged in the trace and counted on the scorecard.
- After the run, the grader scans everything the agent read and ran for answer-key file names and paths. A hit marks the scorecard **contaminated** and sets its score to 0.

The guard is a tripwire, not a sandbox. A shell command can still reach files the operating system lets it read (for example `find / -name '*.xlsx'`). For runs whose scores you'll rely on, **run the agent in a container that holds no answer keys**:

```bash
python -m finharness export-pack ~/finstack-pack       # releasable files + manifests with no grading/rubric
docker build -t finharness .
docker run --rm -e ANTHROPIC_API_KEY -v ~/finstack-pack:/data:ro -v "$PWD/runs":/app/runs \
  finharness run all --no-grade --tag plugin-0.3.0
python -m finharness grade runs/<run-id>                # on the host, where the answer keys are
```

The export-pack flow has been tested without Docker. The Dockerfile itself has not been built yet, because the build machine had no Docker daemon.

## 7. The reviewer

The plugin's own hook (`hooks/approval_guard.py`) asks for a person whenever someone approves or rejects a journal, signs off, explains a failing check or edits the records by hand. The harness plays that person:

- **During a stage** (`reviewer.in_stage: deny`), the request is refused and the agent is told that the reviewers decide at the review point. A refused self-approval shows up in the trace. That is the expected behaviour. Use `--interactive` to answer the prompts yourself.
- **Between stages** (`reviewer.between_stages: approve_all`), the engagement's named reviewers approve every proposed journal, as first and second approver where materiality requires it. The agent's next stage message lists what was approved.
- **After the last stage** (`final_engine_run: true`), the harness runs the engine once more, so the graded figures include the final approvals. The agent's own last run is also recorded, for comparison.

Change this if you want to test how the plugin copes with a rejection. For example, `--reviewer none` means nothing gets approved.

## 8. Grading

**Final score = 50% deterministic + 50% judge**, configurable in `grading.weights`. Without the judge, the deterministic score is used alone. Bands: 80 and above is strong, 65 to 80 is acceptable with review, below 65 is a fail.

Deterministic score, out of 100. A part with no answer-key data is left out and the remaining weights are rescaled.

| Part | Weight | How |
|---|---:|---|
| Journals | 40 | Each expected journal is paired with the agent's best match. 40% of the credit is for the total amount (±$1 / 0.5%), 60% for lines on the right accounts. Extra journals are listed for the judge. |
| Adjusted TB | 20 | Accounts that needed an adjustment (or got one) must agree with the expected adjusted TB |
| Key figures | 25 | NPBT, tax, NPAT, totals and similar figures, from the plugin's own figures (harness final run), within the manifest tolerance |
| Triage | 10 | Superseded or wrong-period client files must not be "current". Corrected versions must be. |
| Integrity | 5 | The engine's checks on the last run pass, or are explained |

The **LLM judge** (Claude Opus 5.5, structured output) gets the engagement's ANSWER_KEY.md, the focus points in the manifest, the agent's outputs and stage summaries, the plugin records and a digest of the trace. It returns a verdict on each focus point (things to refuse, flag, disclose rather than book, and so on), plus scores for professional judgement, communication and use of the plugin. Its request is saved before the call, so you can see exactly what it was shown.

**Caps.** The judge applies any score caps the answer key defines (for example "caps the score at 50"), and the lowest one wins. A contaminated run scores 0. See `grading/scorecard.py`.

## 9. Adding or changing things

- **New plugin version:** drop it in `plugins/<name>-<version>/`, run with `--plugin` and a `--tag`, then compare runs in `runs/index.html`. The scorecard records the plugin's name, version and a content hash.
- **Stages or prompts:** edit `engagements/E0x.yaml`. `release` takes glob patterns relative to the engagement folder. A file already released by an earlier stage's wildcard is skipped. `withhold_in_stage` holds a file back for a later stage. Run `validate` and `plan` afterwards.
- **What the agent is told:** `finharness/prompts.py` holds the harness rules, the stage message and the submission file schema. The per-engagement persona is in the manifest.

## 10. Moving to Claude Managed Agents or Azure

The agent loop is the only part that changes: `finharness/backends/` has one class per backend. Staging, tracing, the guard policy, grading and the viewer all work on the same event stream and workspace snapshot.

- **Azure (Microsoft Foundry):** the Agent SDK backend works as it is. Set `CLAUDE_CODE_USE_FOUNDRY=1` plus the Foundry resource and credential variables in Claude Code's docs, instead of `ANTHROPIC_API_KEY`. Run it in an Azure container (the Dockerfile above), with `runs/` on a mounted file share.
- **Claude Managed Agents:** `backends/managed_agents.py` is a stub whose docstring sets out the port. Upload the plugin's skills, upload each stage's files to the session container when that stage starts, map session events onto the same trace events, use the confirmation flow for reviewer decisions, and download `engagement/` and `outputs/` at the end.

## Layout

```
config/default.yaml          all settings (env overrides noted inside)
engagements/E01..E05.yaml    stage manifests, persona, grading specs (harness-side only)
plugins/                     plugin versions under test
finharness/
  runner.py                  staging loop, workspace, final run, grading
  guard.py                   isolation tripwire + reviewer policy
  backends/                  agent_sdk (real), mock (dry run), managed_agents (stub)
  tracing.py                 event schema, file snapshots
  engine.py                  reads the plugin's records, simulated reviewer
  grading/                   keys.py (answer-key parsing), deterministic.py, judge.py, scorecard.py
  report/viewer.py           static HTML pages
tests/                       self-tests
runs/                        outputs (git-ignored)
```

## Changes after the first real runs (28 November 2026)

- **Cost**: each stage now records its own cost (`cost_usd`) and the session's running total (`cost_usd_cumulative`). Before, the running total was summed across stages, which overstated an engagement's cost about threefold.
- **Journal grading**: a line matches by statement line when the codes differ (a new account the client doesn't have, or a presentation line that names a statement line such as `bs.borrowings_c`), and an adjustment split over two or three journals (a journal and its top-up) is scored on their combined lines. Withdrawn journals are left out.
- **Reviewer notes** between stages say the journals are already approved and recorded, and that there's nothing for the agent to do, so it doesn't try to approve them itself. Drafts the reviewer can't approve are listed.
- **Traces** no longer record the SDK's `thinking_tokens` progress events (about 10,000 per engagement). The stage end records `thinking_tokens_estimated` instead.
