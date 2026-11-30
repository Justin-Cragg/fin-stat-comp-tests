# Financial statement compilation agent: what is built, tested and expected

30 November 2026

## Where we are

The tool produces a draft set of financial statements that a qualified person still has to review. It is ready for a supervised pilot discussion, not for unsupervised or client-facing use.

- **Built:** a compilation plugin (the skills and calculation engine the AI agent uses), a test harness, and five simulated New Zealand engagements.
- **Tested:** scores of 71 to 84 out of 100 on the five engagements. 80 and above is rated strong, 65 to 80 acceptable with review.
- **Cost:** about US$5 to US$8 of AI usage for one pass at an engagement on Sonnet 5.5 at medium effort. We suggest budgeting US$15 to US$25 for a live job.
- **Not yet proven:** the latest versions have not been run against the engagements, no independent accountant has checked the answer keys or marking, and nothing has been tested on real client data or in the hosted agent itself.

## What has been built

The agent decides what to do next, but the figures are calculated by a fixed program (the engine), so the same inputs always give the same statements. The agent is instructed not to calculate its own, although in testing it still did some supporting schedules outside the engine.

| Part | What it is |
| --- | --- |
| Skills | 16 written procedures in version 0.3.5, one per job: setup, client requests, document intake, trial balance cleanse, reconciliations, prior year roll, year-end adjustments, journals, consolidation, statements, cash flow, notes, tie-out, change reports, run and proofing |
| Engine | A Python program that keeps the records, builds the statements, notes and cash flow, calculates tax, leases, foreign currency translation and minority interest, and runs the checks |
| Template and catalogue | A special purpose statement template, 18 standard notes, account mapping rules, house style and an NZ IFRS RDR disclosure checklist |
| Approval guard | A control that stops the agent and asks a person before a journal is approved or rejected, a section is signed off, or a check is explained away |
| Test harness | Releases each engagement's files in stages like a real job, hides the answer key, and scores the result |
| Five engagements | Fictitious trial balances, prior year statements, workpapers, schedules, emails and answer keys |

**Versions.** Testing covered versions up to 0.3.4. Version 0.3.5 fixes the faults found in the last round. The `fin-stat-comp` folder and its GitHub repository have since moved to **version 0.4.0**, which adds a single review page and reviewer review points. Neither 0.3.5 nor 0.4.0 has been run against the five engagements.

## How it was tested and validated

Each engagement was run once per version by a Sonnet 5.5 medium effort agent that had no access to the answer key, then scored. No latest run triggered an automatic fail.

**The process**

1. Build five engagements of rising difficulty, each with deliberate traps such as wrong or superseded files and improper requests.
2. Release the files in batches. Stand-in reviewers approve every proposed journal between batches.
3. Score half on exact comparison (journals, adjusted trial balance, key figures, file handling, engine checks) and half on a judgement rubric.
4. Sort each miss into a plugin fault, an agent error, or a mistake in the test material or marking.
5. Fix, release a new version and run again.

**Latest result for each engagement**

| Engagement | Version | Score | Profit before tax: agent vs answer key | Main misses |
| --- | --- | --- | --- | --- |
| E01 Fernhaven, new client | 0.3.3 | 75.0 | $66,135 vs $66,135 | Doubtful debt provided instead of written off, so tax was $840 high |
| E02 Ridgeline, recurring client | 0.3.3 | 76.4 | $156,104 vs $157,172 | Same bad debt treatment, a depreciation rate |
| E03 Totara Point, group with AUD subsidiary and minority interest | 0.3.3 | 83.7 | Profit after tax $368,711 vs $364,318 | Expected credit losses incomplete, cash flow classification |
| E04 Whitcombe, four entities not consolidated | 0.3.4 | 80.2 | Joinery company $121,874 vs $118,957 | Trust tax not booked, internal codes printed in a note |
| E05 Kauri Ridge, complex, NZ IFRS RDR | 0.3.4 | 71.0 | $91,214 vs $68,142 | Fee and wage accruals missed, plus gaps in the test material |

E05 is the one to dwell on: profit was 34% above the answer key. Some of that was missing information in the test pack and arguable judgements, but the agent also skipped accruals it should have raised or queried. In E04 and E05 it refused the improper requests, including a backdated dividend, a loan classified as non-current and leaving out a legal claim.

**Engine self-tests**, run on 30 November: version 0.4.0 passed all 109. Version 0.3.5 passed 80 of its tests. Its one end-to-end test cannot start from Windows Python, and the demonstration engagement it runs completed when started directly.

**How much weight to put on the scores**

- Each score is a single run, so a difference of two or three points is noise.
- The judgement half was marked by Claude, not by an accountant. This applies to every Sonnet 5.5 run.
- The runs used a stand-in agent inside Claude Code, not the hosted agent. After the first run, its individual actions were not recorded, so staying away from the answers rests on instructions and file searches.
- Stand-in reviewers approved everything and the agent's questions mostly went unanswered.
- Some faults in the test packs were fixed after the E04 and E05 runs, so a re-run would not be strictly comparable.

## Expected cost per engagement

Expect US$5 to US$8 for a single pass, and budget US$15 to US$25 for a live engagement. The budget figure is our judgement, not a measurement.

**Measured: E01** (the only Sonnet 5.5 run with token records, on version 0.3.2). A token is the unit AI usage is billed in, roughly three quarters of a word.

| Usage type | Tokens | US$ per million | Cost US$ |
| --- | --- | --- | --- |
| Re-reading cached material | 18,661,890 | 0.10 | 1.87 |
| Writing material to the cache | 490,599 | 2.50 | 1.23 |
| Agent's output | 210,229 | 10.00 | 2.10 |
| Uncached input | 132 | 2.00 | 0.00 |
| **Total** |  |  | **5.20** |

**Estimated: the others**, scaled from E01 by agent working time (about US$0.19 a minute).

| Engagement | Agent working time (minutes) | Estimated cost US$ |
| --- | --- | --- |
| E01 new client | 27 | 5.20 |
| E02 recurring | 29 | 5.60 |
| E03 group | 38 | 7.30 |
| E04 four entities | 31 | 6.00 |
| E05 complex | 36 | 7.00 |

**Assumptions**

- Anthropic list prices for Sonnet 5.5 as recorded on 3 November 2026, in US dollars, with a five-minute cache.
- Caching works as it did in the test. With no caching, E01 would have cost about US$40.
- The live budget allows about three times a test pass for review rounds, late client documents and rework. Long pauses also let the cache expire, and reloading a large job can cost around US$1 each time.
- Excluded: hosting, any platform or licence fees, and staff review time, which is likely to be the larger cost.

## How a person works with the agent

The person supplies files, answers questions, approves journals and signs off. The agent does the preparation and proposes; it does not approve or send anything.

| Step | The person | The agent |
| --- | --- | --- |
| 1. Set up | Gives client name, balance date, entities, framework, materiality and last year's signed statements | Creates the engagement folder, loads last year's figures and wording |
| 2. Request information | Reviews and sends the email | Builds the request list and drafts the email and follow-ups |
| 3. Receive documents | Drops in each file as it arrives | Logs and versions it, flags wrong dates, imbalances and duplicates |
| 4. Cleanse and reconcile | Answers mapping questions | Maps accounts and reconciles schedules to the trial balance |
| 5. Adjust | Approves or rejects each journal. Above materiality, two different people | Rolls last year's journals, proposes year-end adjustments and tax |
| 6. Draft | Reads the draft and review page | Builds statements, notes and cash flow, runs checks, saves a numbered version |
| 7. Review | Traces numbers, gives explanations, signs off sections | Fixes issues at source, re-runs, reports what moved and why |
| 8. Finish | Replaces placeholders with judgement, issues the accounts | Produces the client journal list and query list |

**What to tell staff**

- Ask in plain words, for example "Here's the client's trial balance, log it" or "Run the draft and give me the review page".
- Only accept an approval prompt if the decision is yours. The engine records the name typed in and cannot verify who typed it.
- The approval prompt does not appear in claude.ai chat, and has not been tested with permission prompts switched off. Confirm it works in the hosted agent before any pilot.
- In long jobs, ask the agent where it is up to. It can read the status from the folder.

## Folder structure and important files

Each client year gets one folder, created wherever the person keeps client work (OneDrive, SharePoint or an ordinary folder). Four separate entities with separate accounts get four folders.

```
<Client> FY<year>/
  profile.json     client, balance date, framework, entities, materiality
  00_prior_year/   last year's signed figures
  01_received/     client originals, never edited
  02_records/      the working registers
  03_versions/     a frozen copy of the records for every run
  04_outputs/      drafts, review pages and reports
  05_template/     this client's layout and wording
  log.csv          who did what, and when
```

| File | Why it matters |
| --- | --- |
| `04_outputs/v#/statements.html` | The draft financial statements for version # |
| `04_outputs/v#/review.html` | The review page: click a number to see where it came from. In 0.4.0 it is a single `review.html` at the top of the folder |
| `04_outputs/change_report_v#_to_v#.md` | What moved between two versions and what caused it |
| `04_outputs/client_journals_<date>.md` | Adjustments for the client to post |
| `04_outputs/tax_workpaper.md` | The income tax computation |
| `04_outputs/tb_queries.md` | Queries on the trial balance |
| `02_records/adjustments.csv` and `adjustment_lines.csv` | The journal register, with who raised and approved each |
| `02_records/checks.csv` | Every check result for every run |
| `02_records/documents.csv` | Every file received, its version and status |
| `02_records/signoffs.csv` | Reviewer sign-offs |
| `00_prior_year/py_figures.csv` | Comparatives. Check these against the signed accounts |
| `05_template/blocks/` | Compilation report, policies and cover wording |

## How does it stay consistent with the prior year?

It loads last year's signed figures and wording first, then checks this year's file against them. The reading of last year's accounts is done by the AI, so a person should check the comparatives.

1. It creates a blank list of every figure, fills it from the signed statements with a page reference for each, and loads it. The engine reports if last year's net assets do not equal equity.
2. It copies last year's policies, directory details and note wording into this client's template.
3. It adds any note last year had that the standard list lacks, and leaves out the cash flow statement if last year had none.
4. It re-raises last year's presentation journals at this year's amounts, and proposes entries for last year's adjustments the client never posted.
5. Each run checks opening retained earnings and comparatives, and proofing looks for last year's dates left in the text.

**Limits**

- Last year's layout is not imported automatically. The agent edits the firm template to match it, and no check confirms the two look the same.
- A misread comparative that still balances may not be caught.
- With no prior year statements, the firm template is used and judgement notes are flagged for the person.

## How does it file deliverables?

It files everything inside the engagement folder, and does not connect to a document management or practice system.

- Incoming files are copied to `01_received` with a document number, version and date. The originals the person supplied are not changed.
- Each run writes its drafts to `04_outputs` and freezes the records in `03_versions`.
- Drafts are web pages. Word or PDF is a separate conversion step.
- In claude.ai chat, the folder is zipped for download at the end of each session.
- It never sends emails or files anything with the client. It drafts, and a person sends.

There is no "final issued" folder or lock on a finished job. The firm needs to decide where the signed set is filed. The extra "final" files seen in test runs were asked for by the test harness, not produced by the plugin as standard.

## What does it check, and how do we know the checks are right?

The checks show the statements add up and trace to their sources. They do not show the accounting judgements are right.

| Area | What is checked on every run |
| --- | --- |
| Trial balance | Present for each entity, balances, every account mapped |
| Statements | Balance sheet balances, equity ties, totals cast, cash flow agrees to movement in cash |
| Prior year | Opening retained earnings and comparatives |
| Schedules | Each schedule agrees to the trial balance within $1; none received is left unused |
| Notes | Note totals agree to the statements, references in order, confirmations held |
| Journals | Balance, none waiting, none altered after approval, none counted twice |
| Tax and groups | Tax agrees to the workpaper, intercompany, exchange rates, minority interest |
| Debtors | Debtors in liquidation have been written off or explained |
| Wording | NZ spelling, placeholders, old dates, internal labels, typed numbers, wording against figures |

A check passes, fails, is pending, or is explained by a reviewer. Core arithmetic checks can never be explained away, and an explanation lapses if the amounts change. Rounding differences up to $2 are explained automatically.

**Why we have some confidence**

- The checks are fixed program rules, not the AI's opinion.
- They have automated self-tests, including attempts to get round the controls.
- On the five engagements they ran end to end, and every number can be traced on the review page.

**Why that is not certainty**

- Passing is not the same as correct. E02 finished with 75 checks passing and none failing, yet tax was about $2,900 high because of a judgement.
- An account mapped to the wrong line can still balance.
- Figures the AI reads from PDFs are transcribed by the AI, so reconciliations catch only some errors.
- The tests were written alongside the code. Nobody independent has reviewed either, so a sample re-performance by a qualified accountant is the next step.

## Does it run disclosure checklists?

Only in part: there is a short checklist for NZ IFRS RDR (Tier 2) and none for other frameworks.

- **RDR:** 18 items, such as going concern, related parties, critical judgements and lease maturity, run on every draft. Missing items show as pending until fixed or a reviewer explains why they do not apply.
- **How it works:** it searches the draft for expected wording. It does not judge whether the disclosure is complete or correct, and it is far shorter than a full RDR checklist.
- **Status:** added in version 0.3.5, so it has self-tests but has not been used in an engagement run.
- **Special purpose and Tier 3:** no checklist. The 18 standard notes appear when balances or last year call for them, and some require supporting evidence.

The firm should keep completing its own disclosure checklist.

## How is version control managed?

Nothing is overwritten in normal use: documents, journals and drafts each keep their own history.

| Item | How history is kept |
| --- | --- |
| Client documents | A revised file becomes version 2 of the same document. Identical files are refused. Wrong ones are rejected with a reason |
| Journals | Move from proposed to approved. Approved journals are locked, and any later edit is detected |
| Drafts | Each run is a new numbered version with a digital fingerprint, so later changes can be detected |
| Changes between drafts | A change report lists each figure that moved and the document or journal behind it |
| Sign-offs | Cleared automatically if the numbers or wording in that section change |
| Activity | `log.csv` records who did what |

These are records in ordinary files, not a secure audit system. Anyone with access to the folder can edit or delete them, and names are not authenticated. Keep engagement folders in SharePoint or similar with its own permissions and version history. Two people working in one folder at once has not been tested.

The plugin has its own version numbers. An engagement keeps the template it started with, so later template changes do not flow into jobs already open.

## What is unproven, and what to do next

Before any real client work we recommend the following, in this order.

- [ ] Have a senior accountant check the answer keys and re-mark two engagements, including the disputed bad debt tax treatment.
- [ ] Run the current version on all five engagements, ideally three times each, to see how much results vary.
- [ ] Repeat in the actual hosted agent, confirming the approval prompt works and measuring real cost.
- [ ] Load the firm's approved compilation report, policies and templates. The compilation report is still a placeholder and only a special purpose template ships.
- [ ] Decide on privacy, data location and client consent. None of this was part of testing.
- [ ] Pilot on a small completed prior year job and compare with what the firm issued.
