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
| `engine/` | The Python engine the skills call (`engine/comp.py`). Needs Python 3.10+ and `openpyxl`. |
| `templates/special-purpose/` | The firm base template: statement layout (`structure.json`), house style (`style.css`), cover, policies and report blocks, and note wording. |
| `catalogue/` | The firm disclosure catalogue (`disclosures.csv`), account mapping rules, word list and style guide. |
| `reference/engine.md` | The shared reference every skill reads: folder layout, record tables, rules. |
| `reference/architecture.md` | How the engine modules fit together: dependency map, command-to-function table, who writes each table, and step-by-step scenario flows (for people reading the code). |
| `examples/synthetic/` | A made-up two-company group and a script that runs a whole engagement end to end. |
| `tests/` | End-to-end tests on the synthetic engagement, red-team regressions, the approval guard and the 0.3.0 features. |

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

## Install

**Claude Code** (desktop app, CLI or web): put this folder somewhere on your computer, then start Claude Code with the plugin loaded:

```
claude --plugin-dir /path/to/compilation-skills
```

To share it with the team, put this folder in a GitHub repository and add it as a plugin marketplace. Each person can then install it with `/plugin`.

Install the one Python dependency once: `pip install openpyxl`.

## Try it

```
bash examples/synthetic/run_demo.sh /tmp/kowhai-demo
```

This runs a full engagement on made-up data. It walks through:
- a rejected TB, and a second entity's TB arriving late
- a debtors ATB at the wrong date, and a fixed asset register missing an addition
- a prior year journal the client never posted
- eliminations, a client late journal and a firm correcting journal

It saves four versions. Open `/tmp/kowhai-demo/Kowhai Joinery Group FY2026/04_outputs/v4/review.html` in a browser.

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

The plugin ships a Claude Code hook (`hooks/hooks.json`, `hooks/approval_guard.py`). Before Claude runs a command that approves or rejects a journal, signs off a section or explains a check, or edits the engagement records by hand, Claude Code shows a permission prompt with the name the decision will be recorded under. Accept it only if it's your decision, or the named reviewer told you to. In an unattended run there's no one to accept, so the step is refused.

Why: the engine can't tell who runs it, so without the guard an agent, or text hidden in a client document, could record "Sam Reviewer" approving a journal. The guard runs outside the model, so the model can't talk its way past it. It guards Claude's tools only; someone with their own terminal can still run the engine directly. Don't run the plugin with permission prompts switched off (bypass mode), as that has not been tested with the guard.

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
