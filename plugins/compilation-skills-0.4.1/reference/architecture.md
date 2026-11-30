# How the engine fits together

This is the map of the compilation engine (`engine/compkit`) and the approval hook. The docstrings tell you what each function does. This page tells you how the pieces connect: which module uses which, what each command actually runs, where every record table gets written, and what happens step by step in each everyday scenario.

Every diagram here was drawn from the code itself (the `import` lines and the function calls inside each function), not from memory. If the code changes, the diagrams need redrawing. The quickest way is to ask Claude to "redraw architecture.md from the code".

The diagrams are written in Mermaid. They show as pictures on GitHub, in VS Code with a Mermaid extension, and on the published review page of this document.

---

## 1. The big picture in one paragraph

Think of the engine as the engagement's working-paper file with a very strict file clerk. Client documents go in at one end (`intake`) and are kept untouched. Their numbers are copied into a set of CSV "registers" (`02_records`). People and agents change those registers only through commands (map an account, raise a journal, approve a journal, explain a check), and every change is logged. When you ask for a draft (`run`), the engine reads the registers, builds every figure in the statements with a trail showing what it is made of, checks everything, prints the statements, freezes a copy of the registers as a numbered version, and writes a review page. Nothing in a frozen version or a client original is ever edited. Changes always arrive as a new document version or a new journal, and then a new run.

---

## 2. The layers

The code sits in five layers. A module only uses modules in the layers below it, never above. That is why you can read the code from the bottom up.

| Layer | Module | Lines | Its job, in plain terms |
|---|---|---|---|
| Front door | `engine/comp.py` | 10 | Starts the engine. Hands the command line to `cli.main`. |
| Commands | `cli.py` | 671 | One `cmd_*` function per command. Reads the arguments, calls the engine functions below, prints the result as JSON. `cmd_run` is the conductor for a full draft. |
| Statement making | `build.py` | 796 | The calculation heart. Builds the adjusted TB, maps it to statement lines, builds totals, equity, notes, reconciliations and cash flow, records the trace links and runs the number checks. |
| | `render.py` | 380 | Turns the built figures into the statements document (HTML) from the template, then re-checks casting on the rounded, displayed numbers. |
| | `proof.py` | 144 | Scripted proofing of the rendered document: NZ spelling, leftover placeholders and dates, working labels and so on. |
| | `review.py` | 370 | Builds the one review page (`review.html` at the engagement root) from the records and each version's frozen statements: every number clickable down to its source, panels narrowed to the selected figure or note (`scope_index`), note tie-outs (`note_ties`), comparison with every earlier version. The page itself is `review_page/` (HTML, CSS, JS), inlined at build time. |
| | `textdiff.py` | 345 | Cuts the rendered statements into wording blocks and compares two versions: wording added, removed or changed (word by word), notes added, removed or renumbered, statement lines and note references. |
| | `points.py` | 350 | The review points register: import from the page's export (and the journal approvals and rejections in it, applied through `journals.approve`/`reject` after checking each journal's lines hash), respond, clear, withdraw, the section a point belongs to, and the `review.points` check. |
| | `workpaper.py` | 330 | The Excel workpaper `run` writes (`write_workpaper`): TB, journals, consolidation, lead schedules and checks, with the ties as formulas. Output only. |
| | `export.py` | 330 | `export --docx`: the saved version's `doc.html` as a Word document, read back and checked number for number (`to_docx`). |
| | `versions.py` | 335 | Freezes each run, checks frozen runs haven't been touched, writes change reports between runs, and fingerprints sections for sign-off. |
| Registers | `intake.py` | 704 | Logs documents: stores the original, reads TBs and schedules into lines, versions and diffs them. |
| | `journals.py` | 358 | The adjustments register: propose, approve (with the materiality and two-person rules), reject, roll forward, client report. |
| | `requests_.py` | 148 | The client information request list. |
| Foundation | `store.py` | 501 | The engagement folder and its CSV tables (`Engagement` class), the activity log, and small helpers used everywhere (`num` for reading money, `slug`, `today`, `is_person`). Uses nothing else in the engine. |
| Outside the engine | `hooks/approval_guard.py` | 167 | Not part of the engine at all. Claude Code runs it before every shell command or file edit Claude makes, and makes Claude stop and ask the person before any approval, sign-off, explanation or hand edit to the records. It imports nothing from the engine. |

---

## 3. Module dependency map

An arrow means "imports and uses". This is taken directly from the `from .x import ...` lines in each file.

```mermaid
flowchart TD
    comp["comp.py<br/>front door"] --> cli["cli.py<br/>commands"]
    cli --> build["build.py<br/>figures, links, checks"]
    cli --> render["render.py<br/>statements HTML"]
    cli --> proof["proof.py<br/>proofing checks"]
    cli --> review["review.py<br/>review page"]
    cli --> versions["versions.py<br/>freeze and compare"]
    cli --> intake["intake.py<br/>documents"]
    cli --> journals["journals.py<br/>adjustments register"]
    cli --> requests_["requests_.py<br/>client requests"]
    cli --> store["store.py<br/>folder, CSV tables, helpers"]
    render --> build
    requests_ --> build
    build --> intake
    build --> journals
    build --> store
    intake --> store
    journals --> store
    requests_ --> store
    review --> store
    versions --> store
    proof --> store
    hook["hooks/approval_guard.py<br/>runs before Claude's tool calls"] -.- cli
```

What each arrow is used for:

| From | To | What it uses |
|---|---|---|
| `cli` | `build` | `build`, `adjusted_tb`, `load_mapping`, `map_for`, `py_figures`, `tb_conflicts`, `structure`, `statement_lines`, `is_hard`, `explanation_applies`, `base_detail` |
| `cli` | `intake` | `intake`, `set_status`, `diff_versions`, `current_docs` |
| `cli` | `journals` | `add`, `amend`, `withdraw`, `approve`, `reject`, `rollforward`, `client_report`, `pending` |
| `cli` | `suggest` | `suggest`, `propose` (presentation reclasses from this year's TB and ATBs) |
| `cli` | `tax` | `set_item`, `compute`, `propose`, `workpaper_md` (income tax workpaper) |
| `build` | `tax` | `tax_checks` (tax expense agrees to the workpaper, every run) |
| `cli` | `requests_` | `build_requests`, `match_received`, `outstanding`, `mark` |
| `cli` | `render` / `proof` / `review` | `render`, `proof`, `build_page` (only from `cmd_run`) |
| `cli` | `versions` | `next_run_name`, `snapshot`, `change_report`, `section_fingerprints`, `section_extras`, `verify_versions` |
| `build` | `intake` | `current_docs` (which document versions are in use), `diff_versions` and `journals_now_in_tb` (spotting a journal the client has already posted) |
| `build` | `journals` | `approved` (journals that go into the adjusted TB), `pending`, `tampered` |
| `render` | `build` | template helpers only: `structure`, `statement_lines`, `applicable_notes` |
| `requests_` | `build` | `py_figures` (last year's numbers decide what to ask for) |
| everything | `store` | `Engagement` (read, write, log), `num`, `slug`, `today`, `is_person` |

Two things worth noticing:

- **`review.py` and `render.py` never call `build` to calculate.** `cmd_run` builds once and passes the result to them. That way the statements, the review page and the records all show exactly the same numbers.
- **The hook and the engine don't know about each other.** The engine checks rules it can check (the person who raised a journal can't approve it, a name has to look like a person). The hook covers what the engine can't (whether the person in the chat actually said they approve).

---

## 4. Commands and the functions they run

Each row is a command you (or a skill) type as `COMP <command> "<folder>"`. The middle column lists the engine functions the command calls, taken from the code.

| Command | Engine functions it calls | Writes | Used by skill |
|---|---|---|---|
| `init` | `store.init_engagement`, then `Engagement.save_profile` | folder, `profile.json`, empty tables, `05_template` copy | engagement-setup |
| `py-template` | `build.structure`, `build.statement_lines` | `00_prior_year/py_figures_template.csv` | engagement-setup |
| `py-load` | `store.num` on every amount, then `build.py_figures` | `00_prior_year/py_figures.csv` (the old file is kept in `00_prior_year/history`) | engagement-setup |
| `intake` | `intake.intake`, then `requests_.match_received` | `01_received`, `documents`, `tb_lines` or `schedule_lines`, `requests` | document-intake, engagement-setup |
| `doc-status` | `intake.set_status` | `documents` | document-intake |
| `doc-diff` | `intake.diff_versions` | nothing | document-intake |
| `docs` | reads `documents` | nothing | document-intake |
| `tb-check` | `build.adjusted_tb`, `load_mapping`, `map_for`, `py_figures`, `tb_conflicts`, `intake.current_docs` | `04_outputs/tb_queries.md` | tb-cleanse, py-roll, consolidation |
| `map-suggest` | `build.adjusted_tb`, `load_mapping`, `map_for`, `cli._contradiction` | `mapping` (only with `--apply`) | tb-cleanse |
| `map-set` | `build.structure`, `build.statement_lines` (to check the line exists) | `mapping` | tb-cleanse |
| `note-add` | reads and writes the catalogue | `disclosures`, `05_template/notes/<id>.html` | notes, engagement-setup |
| `journal add` | `journals.add` | `adjustments`, `adjustment_lines` | adjustments-register, py-roll, consolidation |
| `journal approve` | `journals.approve` (uses `lines_hash`, `is_person`, `norm_name`) | `adjustments` | adjustments-register (person only) |
| `journal reject` | `journals.reject` | `adjustments` | adjustments-register |
| `journal amend` / `withdraw` | `journals.amend` (re-runs `_validate`) / `journals.withdraw`; raiser only, before approval | `adjustments`, `adjustment_lines` | adjustments-register, py-roll, year-end-adjustments |
| `journal rollforward` | `journals.rollforward`, which works out this year's amount from the `rule` column (`build.adjusted_tb`, `suggest.suggest`) and calls `journals.add` once per PY journal (a `draft` when the rule is blank) | `adjustments`, `adjustment_lines` | py-roll-and-presentation-journals |
| `presentation-suggest` | `suggest.suggest`, and with `--propose` `suggest.propose` (`journals.add` / `amend`) | `adjustments`, `adjustment_lines` (only with `--propose`) | year-end-adjustments, py-roll |
| `tb` | `build.adjusted_tb(include_proposed)`, `build.build` (not saved) | nothing (or `--csv`) | year-end-adjustments, adjustments-register |
| `tax set / show / compute` | `tax.set_item`, `tax.compute`, `tax.propose`, `tax.workpaper_md` | `tax_workpaper`; `adjustments` with `--propose`; `04_outputs/tax_workpaper.md` | year-end-adjustments |
| `doc-link` | reads and writes `documents` (adds a schedule type to an evidence document) | `documents` | notes, document-intake |
| `journal report` | `journals.client_report` | `04_outputs/client_journals*`, marks journals `reported` | adjustments-register |
| `requests build / outstanding / mark` | `requests_.build_requests`, `match_received`, `outstanding`, `mark` | `requests` | client-request-list |
| `run --pro-forma` | `build.build(include_proposed=True)` only | nothing | compilation-run |
| `run` | see section 6: `versions.next_run_name`, `build.build`, `render.render`, `proof.proof`, `points.points_check`, `versions.snapshot`, `versions.change_report`, `review.build_root_page` and more | `figures`, `links`, `checks`, `reconciliations`, `signoffs`, `03_versions/v#` (with `doc.html`), `04_outputs/v#/*`, `review.html` | compilation-run (and everything after it) |
| `review` | `review.build_root_page` | `review.html` | compilation-run, review-points |
| `points` | `points.import_file`, `respond`, `close`, `live`; `review.build_root_page` | `review_points`, `review_point_replies`, `review.html` | review-points (clear and withdraw: person only) |
| `explain` | `build.is_hard`, `build.base_detail`, `store.is_person` | `explanations` | tie-out, schedule-reconciliation (person only) |
| `signoff` | `versions.section_fingerprints`, `section_extras`, `store.is_person`, `points.live` (refuses while a point in the section is open) | `signoffs` | compilation-run (person only) |
| `status` | `intake.current_docs`, `build.tb_conflicts`, `journals.pending`, `requests_.outstanding`, `versions.verify_versions` | nothing | compilation-run |
| `compare` | `versions.change_report` (`compare_versions`: `compute_changes`, `textdiff.compare`, `check_changes`) | `04_outputs/change_report_*` | change-impact |

The primary-statements, cash-flow, notes, tie-out and proofing skills mostly don't have commands of their own. They work on what `run` produces (the checks, the review page, `proof_text.txt`) and fix things at the source: a mapping, a journal, a new document version, a template line, or wording in `05_template`.

---

## 5. The registers: who writes what

Every table in `02_records` has exactly one module that writes it. If a number in a table looks wrong, this tells you which code to look at.

| Table | Written by | Read by |
|---|---|---|
| `documents` | `intake.intake`, `intake.set_status` | almost everything, through `intake.current_docs` |
| `tb_lines` | `intake.intake` | `build.adjusted_tb`, `intake.diff_versions`, `versions.change_report` |
| `schedule_lines` | `intake.intake` | `build.build_notes`, `intake.diff_versions`, `versions.change_report` |
| `mapping` | `cli.cmd_map_set`, `cli.cmd_map_suggest --apply` | `build.load_mapping` |
| `disclosures` | `store.init_engagement` (copies the firm catalogue), `cli.cmd_note_add` | `build.applicable_notes`, `intake.schedule_spec`, `requests_.build_requests` |
| `adjustments`, `adjustment_lines` | `journals.add`, `approve`, `reject`, `client_report` | `journals.approved` (into the adjusted TB), `journals.pending`, `intake.journals_now_in_tb` |
| `requests` | `requests_.build_requests`, `match_received`, `mark` | `requests_.outstanding`, `cmd_status` |
| `explanations` | `cli.cmd_explain` | `cli.cmd_run`, `build.build_notes` |
| `figures`, `links`, `checks`, `reconciliations` | `cli.cmd_run` (one set per run, via `Engagement.replace_run`) | `cmd_signoff`, `cmd_status`, `versions.change_report` |
| `signoffs` | `cli.cmd_signoff`, and `cli.cmd_run` (clears the ones whose section changed) | `cmd_status`, review page |
| `log.csv` | `Engagement.log`, called by every command that changes something | people |

All writes go through `Engagement.write` in `store.py`, which writes to a temporary file first and then swaps it in, so a crash can't leave a half-written table.

---

## 6. The main pipeline: what `run` does

`cmd_run` in `cli.py` is the conductor. It calls the other modules in a fixed order. Everything you see on the review page comes out of this one function.

```mermaid
sequenceDiagram
    autonumber
    participant CLI as cli.cmd_run
    participant V as versions
    participant B as build
    participant R as render
    participant P as proof
    participant ST as store (Engagement)
    participant RV as review
    CLI->>ST: latest_run() (the previous version, for comparison)
    CLI->>V: next_run_name(label), e.g. v4_late_journal_2026-11-27
    CLI->>B: build(eng, run)
    B-->>CLI: figures, links, checks, reconciliations, notes, leaves
    CLI->>R: render(eng, run, result)
    R-->>CLI: statements HTML, casting and reference checks
    CLI->>P: proof(run, html, profile, figures)
    P-->>CLI: proofing checks, plain text for the proofing skill
    Note over CLI: apply reviewers' explanations that still match the amounts
    CLI->>ST: replace_run figures, links, checks, reconciliations
    CLI->>V: section_fingerprints(...) and clear sign-offs whose section changed
    CLI->>V: snapshot(eng, run) freezes 02_records into 03_versions/v#
    CLI->>V: change_report(previous run, this run)
    CLI->>RV: build_page(eng, run, result, html, checks, changes)
    Note over CLI: write 04_outputs/v#/statements.html, proof_text.txt; rebuild review.html at the root
    CLI->>ST: log(who, "run", ...)
```

In plain terms:

1. Work out the new version number from the frozen versions already in `03_versions`.
2. **Build** every figure (section 7).
3. **Render** the statements from the template, then re-add every total from the rounded numbers as printed (casting), and check note numbers and "see note" references.
4. **Proof** the printed text.
5. **Apply explanations.** A failing or pending check becomes "explained" only if a reviewer explained it and the amounts are exactly what they saw (`build.explanation_applies`). Hard checks (balance sheet balances, TB balances, every account mapped and so on, listed in `build.HARD_CHECKS`) are skipped, because they can never be explained away.
6. **Save** this run's figures, links, checks and reconciliations into the registers.
7. **Clear sign-offs** where anything in that statement or note changed. Each sign-off stores a fingerprint of its section's numbers and wording, and the run compares fingerprints.
8. **Freeze** the registers into `03_versions/v#`, with a SHA-256 of every file in `manifest.json` so later tampering shows up in `status`.
9. **Compare** with the previous run and write the change report.
10. **Write** the statements and the proofing text, and rebuild the one review page at the engagement root from the records and every version's frozen statements.

---

## 7. Inside `build`: from TB to statements

`build.build` is the longest function in the engine. It reads in one direction, top to bottom, and each step uses the results of the one before.

```mermaid
flowchart TD
    A["adjusted_tb<br/>current client TB lines + approved journal lines"] --> B["TB-level checks<br/>missing TB, two TBs for one entity,<br/>TB balances, journals balance,<br/>journals waiting, approved journal edited"]
    B --> C["map each line with map_for<br/>entity-specific row first, then the all-entities row"]
    C --> D["tb.mapped check<br/>every account with a balance has a line"]
    D --> E["journal checks<br/>same journal twice,<br/>journal already in client's revised TB,<br/>presentation journal mustn't change profit"]
    E --> F["intercompany nets to nil<br/>groups only"]
    F --> G["statement lines<br/>sum of mapped lines x sign"]
    G --> H["totals and adds<br/>P&L first so retained earnings can add profit"]
    H --> I["bs.balances check"]
    I --> J["equity statement<br/>opening RE, profit, dividends, closing RE<br/>eq.re.ties and py.re.opening checks"]
    J --> K["comparatives present"]
    K --> L["build_notes<br/>schedules, reconciliations, note totals"]
    L --> M["build_cash_flow<br/>indirect method from balance sheet movements"]
    M --> N["missing entity TB?<br/>turn group-level fails into pending"]
```

Three small recorders inside `build` do all the writing, and `build_notes` and `build_cash_flow` are handed the same three:

- `fig(id, label, kind, cy, statement)` records a number in the statements.
- `link(parent, child, kind, amount)` records that a number is made of part of something else.
- `check(id, area, description, ok, detail)` records a pass, fail or pending.

### The adjusted TB

`adjusted_tb` picks the TB versions in use (`intake.current_docs`): a consolidated `GROUP` TB on its own if there is one, otherwise each entity's current TB. It then adds every approved journal line (`journals.approved`), leaving out any approved journal whose lines were edited after approval. Each TB line or journal line is a "leaf": the lowest level of the trace. The client's own TB lines are never changed.

### Notes and reconciliations

```mermaid
flowchart TD
    N0["applicable_notes<br/>catalogue include rule: always, if_balance, if_py, include, exclude"] --> N1{"note has a statement line?"}
    N1 -- no --> N2["narrative note<br/>check a supporting document is held"]
    N1 -- yes --> N3{"schedule received?"}
    N3 -- yes --> N4["note lines from schedule rows<br/>by category"]
    N4 --> N5["reconcile per entity<br/>TB balance vs schedule total<br/>recon.note.entity check, explanation if amounts match"]
    N5 --> N6["unreconciled difference<br/>shown on its own line so the note still adds"]
    N3 -- no --> N7["note lines from TB account names<br/>pending check: schedule not received"]
    N6 --> N8["add journal lines<br/>by note category"]
    N7 --> N8
    N8 --> N9["add accounts mapped straight to a note line"]
    N9 --> N10["keep PY-only categories<br/>so comparatives print"]
    N10 --> N11["note total, note.id.ties check<br/>note total = statement line"]
```

### The trace: figures, links and leaves

Every number in the statements is a row in `figures`. Every "made of" relationship is a row in `links`. Following the links down always ends at a leaf: a TB line, a journal line, a schedule row or a reconciliation difference. Each TB line and schedule row knows its document, version and source row, so the review page can go all the way back to the cell in the client's file.

```mermaid
flowchart LR
    S["bs.ppe<br/>statement line"] -->|tb| T1["TB:D001:v2:14<br/>KJL 1500 Plant at cost"]
    S -->|tb| T2["TB:D001:v2:15<br/>KJL 1510 Accum depn"]
    S -->|journal| J1["JL:AJE001:1<br/>approved correcting journal"]
    S -->|note| NT["note.ppe.total"]
    NT -->|figure| NL1["note.ppe.plant"]
    NT -->|figure| NL2["note.ppe.vehicles"]
    NL1 -->|schedule| SL1["SL:D003:v1:7<br/>fixed asset register row"]
    NL2 -->|schedule| SL2["SL:D003:v1:9"]
    T1 --> DOC["documents: D001 v2<br/>01_received/D001_..._v2_....xlsx"]
    SL1 --> DOC2["documents: D003 v1"]
```

(The account codes above are illustrations. The shape is what the code produces.)

`versions.expand` walks this same tree to break a figure into its leaves when writing change reports, and `review.py` embeds it in the review page so each number can be clicked open.

---

## 8. Scenarios, step by step

Each scenario names the skill that drives it, the commands it runs, and the functions they call.

### 8.1 Setting up an engagement

Skill: **engagement-setup**.

```mermaid
sequenceDiagram
    participant S as Skill (agent)
    participant CLI as cli
    participant ST as store
    participant B as build
    participant RQ as requests_
    S->>CLI: init --client --balance-date --entities --materiality
    CLI->>ST: init_engagement()
    Note over ST: folders 00-05, profile.json, empty tables,<br/>copy firm catalogue into disclosures,<br/>copy template into 05_template
    S->>CLI: py-template
    CLI->>B: structure(), statement_lines()
    Note over CLI: writes a blank PY figures sheet with every figure id
    Note over S: agent fills it from last year's signed statements
    S->>CLI: py-load py_figures.csv
    CLI->>B: py_figures() to prove it reads
    S->>CLI: note-add (for any note last year had that the catalogue doesn't)
    S->>CLI: requests build
    CLI->>RQ: build_requests() uses build.py_figures and the catalogue
    CLI->>RQ: match_received()
```

What to know: the engagement gets its own copy of the template (`05_template`) and catalogue (`disclosures.csv`), so client-specific wording and notes never change the firm's master copies.

### 8.2 Receiving a TB or schedule, and a new version of it

Skill: **document-intake**.

```mermaid
flowchart TD
    I0["intake file --family --type --entity"] --> I1["checks first<br/>file exists, entity known, type valid,<br/>schedule has a schedule type, TB or schedule has an entity"]
    I1 --> I2{"same SHA-256 already logged?"}
    I2 -- yes --> X1["stop: duplicate"]
    I2 -- no --> I3{"family already exists?<br/>_fam_key ignores case, spacing, macrons"}
    I3 -- yes --> I4["same doc id, next version v2, v3...<br/>must keep the same type, entity, schedule type"]
    I3 -- no --> I5["new doc id D00n v1<br/>warn if another current doc covers the same thing"]
    I4 --> I6["read_table<br/>CSV, text or Excel; warns on hidden rows or sheets,<br/>formulas with no values, encoding guesses"]
    I5 --> I6
    I6 --> I7{"type?"}
    I7 -- tb --> I8["parse_tb<br/>debit/credit or balance column, skips totals"]
    I7 -- schedule --> I9["schedule_spec from the catalogue, then parse_schedule<br/>long or wide layout, checks client subtotals"]
    I8 --> I10["copy original to 01_received<br/>never overwritten"]
    I9 --> I10
    I10 --> I11["append lines to tb_lines or schedule_lines<br/>mark older version superseded<br/>add documents row, log"]
    I11 --> I12{"new version?"}
    I12 -- yes --> I13["diff_versions, written to 04_outputs/version_diffs<br/>for a TB, journals_now_in_tb warns if the client<br/>has already posted a journal in the register"]
    I12 -- no --> I14["done"]
    I13 --> I14
    I14 --> I15["cli then runs requests_.match_received<br/>ticks off the matching request"]
```

What to know: the file's lines are read before anything is saved, so a file that can't be read leaves nothing behind. Old versions' lines stay in `tb_lines` and `schedule_lines`; `current_docs` decides which version is used. If the wrong version is current, `doc-status` (`intake.set_status`) rejects or supersedes it and brings the previous one back.

### 8.3 Cleansing the TB and mapping accounts

Skill: **tb-cleanse**.

```mermaid
sequenceDiagram
    participant S as Skill
    participant CLI as cli
    participant B as build
    S->>CLI: tb-check
    CLI->>B: adjusted_tb(), load_mapping(), py_figures(), tb_conflicts()
    Note over CLI: per TB: balances? dated at balance date?<br/>unmapped accounts, opening RE vs PY closing,<br/>intercompany nets to nil
    CLI-->>S: queries (also 04_outputs/tb_queries.md)
    S->>CLI: map-suggest
    CLI->>B: adjusted_tb(), map_for() to find unmapped accounts
    Note over CLI: match names against catalogue/mapping_rules.csv,<br/>longest keyword first. _contradiction flags<br/>e.g. an expense name suggested for the balance sheet
    S->>CLI: map-suggest --apply (saves only unflagged suggestions)
    S->>CLI: map-set ACCOUNT LINE (for the rest, after checking with the person)
    Note over CLI: refuses an unknown line or a total line
```

What to know: a mapping row with a blank entity applies to every entity; an entity-specific row wins over it (`build.map_for`). `cf_role` on a mapping marks the opening retained earnings account and dividends, which the equity statement needs.

### 8.4 Rolling the prior year and presentation journals

Skill: **py-roll-and-presentation-journals**.

1. `tb-check` compares opening retained earnings in the TB (accounts mapped with `cf_role = re_opening`) with last year's closing `bs.re` from `py_figures.csv`. A difference means last year's adjustments weren't posted by the client, or a presentation journal needs rolling forward.
2. `journal rollforward --file py_journals.csv` reads last year's presentation journals and groups the lines by `journal_ref`. The `rule` column decides this year's amount: `full_balance:<account>` scales the journal to this year's TB balance of that account, `suggest:<code>` uses `suggest.suggest`, `py_amount` keeps last year's. With no rule the journal is added as a **draft** with nil amounts, which can't be approved until the raiser amends it. A rule that finds nothing this year raises nothing.
3. Those journals then go through the normal approval in 8.5.
4. At the next run, `build` checks `py.re.opening` (opening RE = PY closing), `py.comparatives`, and that each presentation journal doesn't change profit (`journal.type.<id>`). A presentation journal that changes profit is really a correcting journal.

### 8.5 Proposing and approving a journal, with the hook

Skill: **adjustments-register**. This is the one place where two separate safety nets work together.

```mermaid
sequenceDiagram
    participant Agent as Claude (skill)
    participant Hook as approval_guard.py
    participant Person as Person in the chat
    participant CLI as cli.cmd_journal
    participant J as journals
    Agent->>Hook: Bash: COMP --who "agent:adjustments" journal add --type correcting --line ...
    Hook-->>Agent: no decision words, let it through
    Agent->>CLI: journal add
    CLI->>J: add()
    Note over J: needs a reason and evidence (not for presentation),<br/>must balance overall and per entity,<br/>evidence doc must exist and not be rejected
    J-->>CLI: AJE001 status proposed
    Agent->>Hook: Bash: COMP --who "Sam Reviewer" journal approve --id AJE001
    Hook->>Hook: decide(): engine command + "journal ... approve"
    Hook-->>Person: permission prompt "approve a journal, recorded as Sam Reviewer"
    alt person accepts
        Person-->>Agent: allowed
        Agent->>CLI: journal approve
        CLI->>J: approve()
        Note over J: is_person(by)? not the raiser?<br/>over materiality: first approval moves to<br/>awaiting second approval, needs a different person,<br/>lines_hash stored and must not change
        J-->>CLI: approved (or awaiting second approval)
    else person denies
        Person-->>Agent: denied, step not taken
    end
```

What the hook looks for (`approval_guard.decide`), in plain terms:

- An engine command that contains `journal ... approve` or `reject`, `signoff` or `explain`. It splits chained commands (`&&`, `;`, `|`) so one harmless command can't hide another.
- Python that calls the engine's decision functions directly.
- Encoded or evaluated commands (base64, `eval`) that touch the engine or records.
- Any shell write, or any Edit or Write, into `01_received`, `02_records`, `03_versions`, the PY figures, `profile.json` or `log.csv`, except through the engine.

What the engine itself checks (`journals.approve`): the approver's name looks like a person (`store.is_person`), the approver didn't raise it (`store.norm_name` compares names ignoring case and spacing), over materiality it needs two different people, and the lines haven't changed since the first approval (`journals.lines_hash`).

After approval: every run calls `journals.approved`, which leaves out any approved journal whose lines no longer match the stored hash (`journals.tampered`), and raises a `journal.changed` check. Approved correcting journals go to the client with `journal report` (`journals.client_report`), which marks them `reported`.

### 8.6 Building, rendering and reviewing a draft

Skill: **compilation-run**. This is section 6. After the run, the person opens `review.html` at the engagement root, which shows the latest statements as they will print. Clicking any number opens its trace (section 7) and narrows the side tabs (checks, changes, journals, documents, review points) to that number; clicking a note number shows the note's tie-out. "Compare to" picks any earlier version for the Changes tab, which covers figures, wording and notes, and checks. Review points raised on the page are exported to a file and loaded with `points import` (skill: **review-points**).

Sign-off: `signoff <section>` (person only, behind the hook) stores the section's fingerprint from `versions.section_fingerprints`. A later run clears it automatically if any number or wording in that section changed.

### 8.7 Tie-out, reconciliations and proofing

Skills: **tie-out**, **schedule-reconciliation**, **proofing**.

```mermaid
flowchart TD
    R["run"] --> C{"check status"}
    C -- pass --> OK["nothing to do"]
    C -- pending --> P["something hasn't arrived<br/>is it on the request list?"]
    C -- fail --> H{"hard check?<br/>build.is_hard"}
    H -- yes --> FIX["fix the cause at the source:<br/>new document version, mapping, journal.<br/>Never explainable."]
    H -- no --> Q{"genuine, reviewer happy?"}
    Q -- no --> FIX
    Q -- yes --> E["explain CHECK_ID 'reason'<br/>person only, behind the hook;<br/>stores the check's amounts as seen"]
    E --> R2["next run"]
    FIX --> R2
    R2 --> M{"amounts identical?<br/>build.explanation_applies"}
    M -- yes --> EX["explained"]
    M -- no --> FAIL["fails again: needs a fresh explanation"]
```

- Reconciliation checks (`recon.<note>.<entity>`) are worked out inside `build_notes`, against their own amounts, so the explanation is applied there rather than in `cmd_run`.
- Casting checks come from `render.casting_checks` on the rounded, printed numbers. Differences up to two rounding units are marked as explained rounding; anything bigger fails.
- Proofing checks come from `proof.proof`. The proofing skill then reads `proof_text.txt` for grammar and house style, and fixes wording in `05_template`, never in the numbers.

### 8.8 Something changed: change impact

Skill: **change-impact**. Triggered by a late journal, a revised TB or a revised schedule.

```mermaid
sequenceDiagram
    participant S as Skill
    participant CLI as cli
    participant I as intake
    participant V as versions
    S->>CLI: intake revised TB (same family)
    CLI->>I: intake() makes v2, supersedes v1,<br/>diff_versions, journals_now_in_tb warning
    S->>CLI: run --label "revised TB"
    Note over CLI: full pipeline (section 6), which already<br/>calls change_report(previous, new)
    S->>CLI: compare v3 v4 (any two runs)
    CLI->>V: change_report(old, new)
    Note over V: for each figure that moved by 50c or more,<br/>expand() both runs down to leaves,<br/>match leaves by leaf_key (entity+account, or schedule row key),<br/>list the leaves whose contribution changed.<br/>Also changed comparatives, documents, journals
    V-->>S: moved figures with causes (JSON, CSV, Markdown)
```

What to know: line ids change from version to version (`TB:D001:v1:14` becomes `TB:D001:v2:14`), so `versions.leaf_key` matches lines by what they are (entity and account, or schedule type and row) rather than their id. That is how the report can say "bs.ar moved by 4,200 because KJL 1200 Debtors went from X in D001 v1 to Y in D001 v2".

### 8.9 Groups and consolidation

Skill: **consolidation**.

- With entity TBs, `adjusted_tb` uses each entity's current TB. A missing entity gives a pending `tb.missing.*` check, and group-level checks (`eq.re.ties`, `cf.ties`, `py.re.opening`) show pending rather than fail until every TB is in.
- With a consolidated `GROUP` TB current, it is used on its own and any entity TBs are ignored (the `tb.conflict` check says so).
- Eliminations are journals of type `elimination` (prefix EJ). They need to balance overall but not within each entity.
- `consol.intercompany` checks accounts with "intercompany" in the name net to nil after eliminations.

### 8.10 Client requests and status

Skills: **client-request-list**, **compilation-run**.

- `requests build` (`requests_.build_requests`) adds the standard asks (TB and bank statements per entity, GST, payroll, minutes) plus one per catalogue note that had a balance last year or is always required.
- Every `intake` calls `requests_.match_received`, which ticks off the request with the same schedule type and entity, and reopens it if that document is later rejected.
- `status` pulls everything together: documents, missing TBs, outstanding requests, journals waiting, latest checks, sign-offs still valid, and `versions.verify_versions` (frozen versions untouched).

---

## 9. Helpers you will see everywhere

These live in `store.py` and are used by almost every module.

| Helper | What it does |
|---|---|
| `Engagement(root)` | The engagement folder. `read(table)` and `write(table, rows)` for the CSVs, `log(who, action, detail)` for `log.csv`, `profile()` for `profile.json`, `runs()` and `latest_run()` for `03_versions`, `replace_run(table, run, rows)` to swap one run's rows. |
| `num(text)` | Reads a money amount the way clients write it: `1,234.50`, `(1,234.50)`, `1234-`, `$1,234 Cr`. Refuses anything ambiguous, such as European `1.234,50`. |
| `slug(text)` | Makes a safe id from text, used in file names and figure ids. |
| `is_person(name)` | Rejects placeholders such as `preparer` and anything that looks like an agent. A guard against mistakes, not proof of identity. |
| `norm_name(name)` | Compares names ignoring case and spacing. |
| `sha256(path)` | The fingerprint of a file, used to spot duplicates and to freeze versions. |
| `today()`, `now()` | Dates for records and the log. |

---

## 10. Suggested reading order

If you want to read the code itself, this order builds up from the ground:

1. `store.py`: the folder, the table columns (`SCHEMAS`) and `num`. Everything else stands on this.
2. `intake.py`: `intake`, then `parse_tb` and `current_docs`. How numbers get in.
3. `journals.py`: `add`, `approve`, `approved`. The register and its rules.
4. `build.py`: `adjusted_tb`, then `build` top to bottom, then `build_notes`. How numbers become statements.
5. `cli.py`: `cmd_run`, then `main` to see every command in one place.
6. `versions.py`: `snapshot`, then `change_report` and `expand`.
7. `render.py`, `review.py`, `proof.py`: presentation and checks on the printed document.
8. `hooks/approval_guard.py`: `decide`.
