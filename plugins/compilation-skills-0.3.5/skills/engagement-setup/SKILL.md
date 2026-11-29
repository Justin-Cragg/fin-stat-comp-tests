---
name: engagement-setup
description: Start here for any financial statement compilation (including "complete this engagement" or "prepare the accounts"): create the engagement folder, read last year's signed statements, load prior year figures and pick the template, then follow the skill order. Use when a new client year begins or when you are given a client folder to compile.
---

# Engagement setup

Read `../../reference/engine.md` first if you haven't this session. `COMP` means `python3 <plugin root>/engine/comp.py` (the plugin root is two folders above this skill).

> Every figure comes from `COMP`: never rebuild the statements, consolidation or tax in your own script or spreadsheet; if the engine can't do something, stop and tell the person. Lost your place (long session, compacted chat, new chat)? Run `COMP status "<folder>"` and load the skill its `next` names.


Creates the engagement folder and loads last year's signed statements, so every later skill has comparatives, the PY layout and the list of notes to expect.

## Ask for (only what you can't find)
- Client name, balance date, entities (code and name for each), parent entity, and whether the client sends one consolidated TB or a TB per entity.
- Framework (special purpose, Tier 2, Tier 3). Default to last year's.
- Materiality for journal approvals (journals above it need two approvers). Default: ask; if unknown use 1% of PY revenue and say so.
- Last year's signed statements (PDF or Word). If there are none, say you'll build from the firm template.

## Steps
1. `COMP --who "<person>" init "<folder>" --client "<name>" --balance-date YYYY-MM-DD --framework <fw> --entities "KJL=Kōwhai Joinery Ltd;KJI=Kōwhai Installations Ltd" --parent KJL --materiality 50000 [--tb-supplied-as group]`
   The folder name is `<Client> FY<year>` inside the folder the person uses for the client (OneDrive, SharePoint or a plain folder).
   Groups: straight after `init`, set each foreign subsidiary's currency and each partly owned subsidiary's ownership (`COMP entity-set "<folder>" --entity RJA --currency AUD`, `--entity TBS --ownership 0.75`). The consolidation skill does the rest.
   In a claude.ai chat, make the folder in the outputs folder and copy client files into the sandbox first ("Running in a claude.ai chat" in `reference/engine.md`).
   For a trust, partnership, sole trader or look-through company set the type, so the statements say distributions, allocations or drawings and not "Dividends": `COMP entity-set "<folder>" --entity WFT --type trust` (also `ltc`, `partnership`, `sole-trader`; it is guessed from the name if not set).
2. If last year's statements exist:
   - `COMP py-template "<folder>"` writes `00_prior_year/py_figures_template.csv` with every figure id.
   - Read the signed statements and fill a copy of the template: one row per statement line, every note table line (`note.<note_id>.<line>`), `eq.re.opening` and `eq.re.div`. Amounts as presented (liabilities and equity positive, expenses negative). Put the page reference in `source`. The columns, sign rules and an example are in `reference/engine.md` ("Prior year figures"); fill the whole file and load it once.
   - Save the signed statements themselves with `COMP intake "<folder>" <file> --family "FY<py> signed financial statements" --type py`.
   - `COMP py-load "<folder>" <filled csv>`. It checks PY net assets equal PY equity. Fix any mismatch before going on; it means a number was misread.
   - Compare last year's notes with `02_records/disclosures.csv`. For any note last year had that the catalogue lacks, add it with `COMP note-add` (see the notes skill). For any note in the catalogue last year didn't have, leave it: it only appears if a balance needs it.
   - Copy last year's client-specific wording (accounting policies, directory details, note wording) into `05_template/blocks/*.html` and `05_template/notes/*.html`. Keep `{placeholders}` for names and dates, and replace every number in the wording with a figure placeholder such as `{fig:pl.tax}` (see "Wording placeholders" in `reference/engine.md`). This wording is the client's version of the template.
   - If last year's file has presentation journals, save them as CSV (journal_ref, reason, entity, account, amount, note_category, rule) for the PY roll skill.
   - If last year's signed statements have no statement of cash flows, run `COMP cash-flow "<folder>" omit` so this year's set doesn't add one. Keep it (`include`) only if last year's had one or the person asks.
3. If there are no prior year statements: leave `py_figures.csv` empty, keep the template wording, and tell the person which notes need their judgement (going concern, related parties, subsequent events, contingencies).
4. Hand over to the client request list skill. Once the TBs are in and mapped, the **year-end-adjustments** skill is not optional: load it before the first full draft.

## What comes next
Run `COMP status "<folder>"` whenever you're unsure: its `next` names the skill to load.

The skills run in this order. Load each one (with the Skill tool) when you get to it rather than reading the engine source:
1. client-request-list, then document-intake for each file received;
2. tb-cleanse (mapping) and schedule-reconciliation;
3. py-roll-and-presentation-journals;
4. year-end-adjustments (accruals, own fee, cut-off, drawings, current portion of loans, presentation reclasses, income tax);
5. adjustments-register for approvals;
6. compilation-run, then notes, primary-statements, cash-flow, consolidation (groups), tie-out, proofing and change-impact.

## Tell the person
The folder location, the entities, the framework, how many PY figures loaded, any notes added to the catalogue, and anything you couldn't read from last year's statements.
