# Compilation skills

Agent skills for financial statement compilations. They cover:
- collecting information from the client and logging every file with its version
- cleansing trial balances and reconciling every supporting schedule
- rolling the prior year, managing journals and consolidating
- producing the statements, cash flow and notes from a template
- tie-out and proofing checks
- a review page where every number can be clicked back to its source

## What's in here

| Folder | What it is |
|---|---|
| `skills/` | The 16 skills, one per job. Each `SKILL.md` tells the agent what to do and which commands to run. |
| `engine/` | The Python engine the skills call (`engine/comp.py`). Needs Python 3.10+, `openpyxl` and (for the Word export) `python-docx`. |
| `templates/special-purpose/` | The firm base template: statement layout (`structure.json`), house style (`style.css`), cover, policies and report blocks, and note wording. |
| `catalogue/` | The firm disclosure catalogue (`disclosures.csv`), account mapping rules, word list and style guide. |
| `reference/engine.md` | The shared reference every skill reads: folder layout, record tables, rules. |
| `reference/architecture.md` | How the engine modules fit together: dependency map, command-to-function table, who writes each table, and step-by-step scenario flows (for people reading the code). |
| `examples/synthetic/` | A made-up two-company group and a script that runs a whole engagement end to end. |
| `tests/` | End-to-end tests on the synthetic engagement, red-team regressions, the approval guard and each release's features. |

## The skills

| # | Skill | Job |
|---|---|---|
| 1 | engagement-setup | Create the folder, load last year's signed numbers and wording |
| 2 | client-request-list | Build the request from last year and the catalogue; draft follow-ups |
| 3 | document-intake | Log every file, version it, keep the original, extract its lines |
| 4 | tb-cleanse | Balance, map, opening balances, intercompany |
| 5 | schedule-reconciliation | Every schedule to the TB, per entity |
| 6 | py-roll-and-presentation-journals | Agree to last year; roll presentation journals; propose fixes |
| 7 | adjustments-register | Raise, amend, withdraw, approve, reject and report journals |
| 7a | year-end-adjustments | Checklist: accruals, own fee, cut-off, drawings, current portion of loans, presentation reclasses, income tax workpaper |
| 8 | consolidation | Eliminations and intercompany checks |
| 9 | primary-statements | Profit or loss, financial position, changes in equity |
| 10 | cash-flow | Indirect method from balance sheet movements |
| 11 | notes | Notes from the catalogue; add any new note and schedule |
| 12 | tie-out | Casting, cross-casting, statement to note to schedule to TB |
| 13 | change-impact | What moved between versions, and why |
| 14 | compilation-run | Build, check, save a version, produce the review page |
| 15 | proofing | Spelling, grammar, house style, leftovers, wording against numbers |
| 16 | review-points | Load the reviewer's export from the review page (points and journal approvals), answer the points, keep sign-off waiting until they're cleared |

## Install

**Claude Code** (desktop app, CLI or web): put this folder somewhere on your computer, then start Claude Code with the plugin loaded:

```
claude --plugin-dir /path/to/compilation-skills
```

To share it with the team, put this folder in a GitHub repository and add it as a plugin marketplace. Each person can then install it with `/plugin`.

Install the Python dependencies once: `pip install openpyxl python-docx` (python-docx is only needed for the Word export).

**claude.ai chat or Cowork**: zip the contents of this folder and add it as a plugin in claude.ai. `.claude-plugin/` must sit at the top level of the zip, so don't zip the folder itself. From the repo, `git -c core.autocrlf=false archive --format=zip -o ../compilation-skills.zip HEAD` does this (committed files only, without `.git`). The plugin description in `plugin.json` must be 500 characters or fewer. Code execution must be on, because the skills run the engine in the chat's sandbox. Give the chat one engagement's files (attach them, or connect a folder that holds only that engagement). The skills make the engagement folder in the sandbox's outputs folder and zip it at the end of each session so it can be downloaded or carried into a later chat. Plugin hooks don't run in a chat, so the approval guard below doesn't either: the person approves journals on the review page (and uploads the export) or in their own words.

## Try it

```
bash examples/synthetic/run_demo.sh /tmp/kowhai-demo
```

This runs a full engagement on made-up data. It walks through:
- a rejected TB, and a second entity's TB arriving late
- a debtors ATB at the wrong date, and a fixed asset register missing an addition
- a prior year journal the client never posted
- eliminations, a client late journal and a firm correcting journal

It saves four versions. Open `/tmp/kowhai-demo/Kowhai Joinery Group FY2026/review.html` in a browser.

Run the tests with `python3 -m unittest discover -s tests` (end to end, red team regressions and the approval guard).

## Using it on a real engagement

Ask Claude in plain words, for example:
- "Set up the FY2026 compilation for Kōwhai Joinery Group from last year's statements in this folder."
- "Here's the client's TB and debtors ATB, log them."
- "What's still outstanding from the client? Draft a follow-up."
- "Run the draft and give me the review page."
- "The client sent a late journal, here it is."
- "Add a note for biological assets supported by the livestock reconciliation."

The skills pick the right steps. Agents propose; people approve journals and sign off.

## The approval guard

The plugin ships a Claude Code hook (`hooks/hooks.json`, `hooks/guard.sh`, `hooks/approval_guard.py`). Before Claude runs a command that approves or rejects a journal, signs off a section, explains a check, loads, clears or withdraws review points (or loads journal decisions from the review page), edits the engagement records by hand, or writes a review page export itself, Claude Code shows a permission prompt with the name the decision will be recorded under. Accept it only if it's your decision, or the named reviewer told you to. In an unattended run there's no one to accept, so the step is refused.

Why: the engine can't tell who runs it, so without the guard an agent, or text hidden in a client document, could record "Sam Reviewer" approving a journal. The guard runs outside the model, so the model can't talk its way past it. It guards Claude's tools only; someone with their own terminal can still run the engine directly. Don't run the plugin with permission prompts switched off (bypass mode), as that has not been tested with the guard.

## What's new in 0.4.1

From colleague feedback on 0.4.0.

- **Approve journals on the review page.** Each journal waiting for approval has Approve and Reject buttons, the Journals tab has a "needs approval" filter and a banner, and the header shows how many journals need approval. Decisions sit in the reviewer's browser with their review points until they press **Export review**; `points import` applies them through the usual rules (named person, not the raiser, a different second approver above materiality). The page records a hash of each journal's lines, so a journal changed after the reviewer decided is not approved. Old review points files still load. `run` now says in `next_steps` when journals are waiting, and both ways to approve them.
- **Workpaper.** Every run writes `04_outputs/v<n>/workpaper_v<n>.xlsx` and `workpaper.xlsx` at the engagement root: Cover (ties as live Excel formulas: TB nets to nil, every journal balances, every account mapped, lead schedules agree to the statements, balance sheet balances, consolidation agrees), TB per entity and account (client TB, approved journals, rate, translated, eliminations, final, proposed journals in their own column), Journals, Consolidation (each entity, eliminations, group), Lead (each profit or loss and balance sheet line worked out from the TB, totals as formulas, against the engine's figure) and Checks. Output only: the sheets are protected.
- **Word export.** `export "<folder>" --docx [--version v<n>]` writes the saved version's statements as a Word document by code, then reads it back and refuses to keep it unless it holds exactly the version's numbers. Footer and document properties carry the version and a hash of its statements. A firm template at `05_template/word_template.docx` sets styles, margins and headers. The skills no longer convert the statements with a general Word or PDF skill.
- **Approval guard.** The hook runs through `hooks/guard.sh`, which finds Python as `python3`, `python` or `py -3` (the Windows Store `python3` stub is skipped). Before, a missing `python3`, common on Windows, made the guard fail silently and let approvals through. With no Python at all it now asks before anything that looks like an engine decision or a records edit. It also asks before an agent writes a review page export itself.

## What's new in 0.4.0

From reviewing the 0.3.4 E04 (Whitcombe Property) review page.

- **One review page.** `review.html` sits at the engagement root and is rebuilt by every run (and by the new `review` command). Runs no longer write `04_outputs/v<n>/review.html`; each version folder keeps its statements and proofing text, and each frozen version in `03_versions` now holds its rendered statements (`doc.html`).
- **Panels follow the selection.** Clicking a number narrows the Checks, Changes, Journals, Documents and Points tabs to that number: what it is made of, its note, the journals that post to it (approved or still proposed) and the documents behind it. With nothing selected they show the whole engagement. Checks carry typed references (`refs` in `checks.csv`) so each one knows the figures, notes, journals and documents it is about.
- **Note references tie through.** Clicking a note number on a statement opens the note's tie-out: each statement line that refers to the note against the note figure it should agree to, with the check behind it. A line that refers to a note outside the note's own statement lines must agree to a figure in it (new check `ref.<line>.ties`; set `note_fig` on a template line to name the figure). The PPE note now shows the movement in carrying amount (opening, additions less disposals, depreciation, closing; `movement_cols` in the catalogue), so depreciation ties to note 7. Additions less disposals is derived from the register's closing NBV, so it is pending (`note.ppe.movement.additions`) until agreed to the register when it isn't nil.
- **Compare with any version, wording included.** "Compare to" picks any earlier version. The Changes tab and the change report now list wording and notes that changed (reworded paragraphs and labels with the words added and removed, notes added, removed or renumbered, statement lines added or removed, note references changed), checks whose status changed, and prior year comparatives that changed, as well as figures. Numbers in wording are compared as figures, so a moved number isn't also a wording change. Older versions are compared from their `statements.html`.
- **Review points.** The reviewer raises a point on any number, note, paragraph, check, journal or document on the page, replies and clears there, and exports the lot to a file. `points import` loads it into `review_points.csv` and `review_point_replies.csv`; `points respond --ref` answers a point; only a named person can clear or withdraw one. A statement or note can't be signed off while a point in it is open, and runs carry a `review.points` check. New skill: review-points.

## What's new in 0.3.5
- Income tax: `imputation` rows (non-refundable credits) reduce the expense; `credit_account` raises the journal moving RWT and tax credits to the income tax account.
- Equity statement wording follows the type of entity (`entity-set --type`): distributions to beneficiaries, allocations to partners or owners, drawings.
- Note lines never print engine ids or "reclassified" labels; reclassifications that cancel within a note are left out.
- `lease`: lease and hire purchase calculator (interest, payments, remeasurement, current portion, maturity, right-of-use depreciation).
- NZ IFRS RDR disclosure checklist on every run of a Tier 2 set.
- Reconciliations can be closed by any number of journals; a schedule received that no note uses is a failed check.
- Proofing: event dates are no longer read as last year left over, and "no par value" style wording is no longer read as a nil balance.

## What's new in 0.3.4

From the 0.3.3 test runs on E01 (Fernhaven), E02 (Ridgeline) and E03 (Totara Point group).

- **Other comprehensive income.** With a foreign subsidiary, `pl.oci_fx` (exchange differences on translation: the year's movement in the translation reserve), other comprehensive income, total comprehensive income and, for a group with NCI, its split between owners and NCI show under profit for the year, and the statement is titled "Statement of Profit or Loss and Other Comprehensive Income". A template line can show the year's movement in another figure (`"movement_of"`), and `only_if` can take a list.
- **Full statement of changes in equity.** A column for every equity line in total equity (share capital, share-based payment reserve, translation reserve, retained earnings, owners' total, NCI, total) and rows for opening balance, profit, OCI, total comprehensive income, dividends, share-based payments, shares issued and other movements. The prior year shows above when last year's `eq.<column>.<row>` figures are loaded (`py-template` lists them). New checks `eq.ties` (hard: closing total = total equity), `eq.nci.other`, `py.eq`.
- **Cash flow classification.** New `cf` classes in the template: `lease_asset` and `lease_liability` (right-of-use additions and remeasurements are non-cash; one financing line, "Principal elements of lease payments"), `fv` and `cf_fv` (fair value gains and losses on derivatives and investments are added back, not shown as investing), `cf_group` (current and non-current borrowings, and deferred tax asset and liability, show as one line, so a loan moving to current isn't a repayment and a drawdown), an overdraft line netted into cash (`bs.overdraft`; `presentation-suggest` moves overdrawn accounts there), and the exchange effect on cash shown below the net change instead of in operating. The depreciation add-back is split between PPE, intangibles and right-of-use assets by account (`map-set --cf-role dep_rou|dep_intangibles|dep_ppe`, or the account's wording), so each investing line is purchases less disposals. `fx set --opening <rate> --opening-cash <amount>` lets the engine work out the effect on cash alone. New checks `cf.depreciation_split`, `cf.lease_noncash`, `cf.fair_value`, `cf.fx_cash`.
- **New template lines:** `pl.fair_value` (fair value gains and losses), `bs.fin_assets_nc`, `bs.derivatives_a`, `bs.derivatives_l`, `bs.overdraft`. `presentation-suggest` has a `derivative_credit` code (a derivative in a liability position). The mapping rules know fair value, swap, derivative, listed shares and right-of-use depreciation accounts.
- **NCI shares the amortisation of acquired intangibles.** `nci` and `nci --propose` now add the elimination journals on the subsidiary that are fair value adjustments from its acquisition (amortisation of customer relationships and brands, net of deferred tax) to the subsidiary's own profit and net assets. Unrealised profit, intercompany and dividend journals are never counted. `nci --entity <ENT> --include/--exclude <journal>` overrides the choice. A hand-raised NCI journal counts towards what is already booked. On the 0.3.3 E03 workspace both `consol.nci_profit.TBS` and `consol.nci.TBS` now pass.
- **Write-off prompt for debtors in liquidation.** Every run looks for debtors in the debtors ATB that a received email or document (or the ATB line itself) says are in liquidation, receivership, bankruptcy or administration. `ar.liquidation.<ENT>.<debtor>` stays pending until a journal credits the debtors account (not a provision account) for it; `run` says so in `next_steps`, and the new `bad-debts` command lists each debtor with the evidence, the GST bad debt relief (3/23) and the journal to raise. The year-end-adjustments skill now says to write off rather than provide, unless a recovery is still expected. On the 0.3.3 runs it flags Coastline Cafe (E01), Kaimai Homes (E02) and Coastline Builders (E03).
- Engagements started before 0.3.4 keep their old `05_template/structure.json`. To get the new statements and cash flow classes, copy the new lines and `cf` settings from `templates/special-purpose/structure.json`. Prior year cash flow ids may change (the exchange effect is now `cf.fx`, grouped lines are `cf.op.deferred_tax`, `cf.fin.borrowings`, `cf.fin.lease_principal`), so load last year's cash flow against the ids on the review page again.

## What's new in 0.3.3

From the 0.3.2 Fernhaven and Ridgeline test runs.

- **No working labels in notes.** When approved journals close the gap between a schedule and the client TB (a stock count, a loan statement), the note no longer shows "Unreconciled difference" or the journal's label, and the reconciliation check passes with the journals named. A journal line with no note category now shows under the account's own name, not "Adjustments".
- **Own face lines for a GST refund and shareholder balances.** `bs.gst_receivable` ("GST refund due") and `bs.related_receivables` ("Amounts owed by shareholders and related parties") appear between trade receivables and inventories when they have a balance. `presentation-suggest` now posts the `gst_refund` and `current_account_debit` reclasses to them. Engagements started before 0.3.3 keep their old template; copy the two lines from `templates/special-purpose/structure.json` into `05_template/structure.json` to get them.
- **Cash flow can be left out.** `COMP cash-flow "<folder>" omit|include|auto`. Use `omit` when last year's signed statements had no cash flow (the engagement-setup skill says so).
- **Fewer false typed-number fails.** `{lit:45,000}` in note wording marks a number as deliberately typed. Numbers after words such as "over", "threshold" or "limit" are not flagged.
- **Commitments** wording asks for dollar totals, not month counts.
- `COMP_NOW` (ISO time) overrides the clock used for log and journal dates, so a replayed engagement can be dated on its own timeline.

## What's new in 0.3.2

From an E03 (consolidated group) run in a claude.ai chat, where the agent used the plugin for setup only and then built its own Python consolidation model:
- **Foreign subsidiaries.** `entity-set --currency` and `fx set` (closing, average, historical rates per account, fixed translated amounts). Every run translates the subsidiary's TB and its own journals into the presentation currency, puts the difference in the new foreign currency translation reserve, and shows "Effect of foreign currency translation" in the cash flow. Tax stays in the subsidiary's currency. Checks `fx.rates.<ENT>` and `fx.historical.<ENT>`. On the E03 answer key's RJA figures it gives the expected reserve of $8,239.05.
- **Non-controlling interests.** `entity-set --ownership` and `nci [--propose]`, which raises the NCI share of profit as an elimination journal. New statement lines: profit attributable to NCI and to owners, NCI in equity, equity attributable to owners (shown only when there is an NCI), goodwill, deferred tax asset and liability. Checks `consol.nci_profit.<ENT>` and `consol.nci.<ENT>`.
- **Intake:** a TB headed "Account" (codes) and "Account Name" (names), as MYOB AU exports, lost its codes. Fixed. Intake also warns when a TB looks to be in another currency.
- **Staying on the engine.** engine.md opens with two rules: every figure comes from the engine (no parallel model; stop and say when the engine can't do something), and `status` after a long session or compaction. `status` (and `intake` and `run`) now print `next`: the skill to load and why. Every skill repeats the two rules in one line.
- **claude.ai chat.** engine.md has a section on running in a chat: engine in the sandbox, uploads and connected folders, keeping the engagement folder in outputs and zipping it, handing over the engine's own outputs, no hook, and one engagement only (don't read other engagements or answer keys).
- The consolidation skill is rewritten around these (translation, intercompany including FX differences, unrealised profit, acquisition, goodwill, NCI). year-end-adjustments adds deferred tax and leases.
- Fixed: a tax rate such as 0.275 was saved as 0.28.

## What's new in 0.3.1

From the first E01 test of 0.3.0, where the agent never loaded the year-end-adjustments skill or used the new commands:
- engine.md now opens with which skill to use when. engagement-setup, client-request-list, document-intake and compilation-run all send the agent to year-end-adjustments before the first full draft, and to `tax`, `presentation-suggest` and `tb --include-proposed`.
- `run` prints `next_steps` (no tax workpaper, reclasses not raised, draft journals, tax out of date), and a `tax.workpaper` pending check appears while there's no workpaper.
- year-end-adjustments adds explicit checks for stock valuation (no repricing to latest cost without evidence), every payment after balance date, new asset cost from the invoice (freight and on-road costs included), and a full depreciation recompute.

## What's new in 0.3.0

Changes from testing the plugin on five demo engagements (runs on 28 November 2026):
- **Year-end adjustments skill** and a `presentation-suggest` command that works out customer credit balances, supplier debit balances, overdrawn bank, debit GST or tax and debit current accounts from this year's TB and ATBs, and proposes them.
- **`journal amend` and `journal withdraw`** for the raiser, before approval, so one adjustment stays one journal. The approval guard doesn't prompt for them.
- **Roll-forward at this year's amounts**: a `rule` column (`full_balance:<account>`, `suggest:<code>`, `py_amount`); journals without a known rule come back as drafts with nil amounts to complete, instead of proposed at last year's amount.
- **Statement-line journal lines** in presentation and elimination journals (`RSP:bs.borrowings_c:-29891.81`), so there's no need to invent pseudo-accounts. They never reach the client journal report.
- **Figure placeholders** in wording (`{fig:pl.pbt}`, `{fig:pl.tax:py}`, `:signed`), and a `proof.typed_numbers` check for numbers typed into wording.
- **Pro forma figures**: `tb --include-proposed` and `run --pro-forma` show the figures with proposed journals applied, saving nothing.
- **Income tax workpaper** (`tax set`, `tax compute --propose`): add-backs, deductions, losses, rate, RWT and provisional tax, terminal tax; the tax journal is recalculated from this year's figures and every run checks `tax.workpaper.<ENT>`.
- **Engine reference**: how ids are formed, the py-load columns with an example, schedule columns per type, what each check needs, wording placeholders. Engagement setup ends with the order of the skills.
- **Approval guard**: a redirect is judged by where it writes, so writing a workpaper into `04_outputs` while reading the records no longer prompts.
- **Narrative-note evidence**: `doc-link` links a logged document to one or more notes (`contingencies_confirmation|commitments_schedule`).
- **TB headings from accounting exports** such as "Debit - 31 Mar 2026", "Balance AUD (Dr +/Cr -)" and "Name (090)" are read.

## Firm set-up still to do

- Replace the starter wording in `templates/special-purpose/blocks/` with the firm's approved accounting policies and compilation report. Add one template folder per framework if they differ much.
- Review `catalogue/disclosures.csv` and `catalogue/mapping_rules.csv` against the firm's usual notes and chart of accounts.
- Replace `catalogue/style-guide.md` with the firm's house style, and extend `catalogue/wordlist.txt`.
