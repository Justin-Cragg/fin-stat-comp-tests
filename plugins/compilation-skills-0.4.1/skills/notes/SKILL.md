---
name: notes
description: Prepare and manage the notes to the financial statements for a compilation, including adding new notes and supporting schedules that aren't in the catalogue. Use to build note disclosures, add a disclosure the client now needs, or change note wording.
---

# Notes

Read `../../reference/engine.md` first if you haven't this session. `COMP` means `python3 <plugin root>/engine/comp.py` (the plugin root is two folders above this skill).

> Every figure comes from `COMP`: never rebuild the statements, consolidation or tax in your own script or spreadsheet; if the engine can't do something, stop and tell the person. Lost your place (long session, compacted chat, new chat)? Run `COMP status "<folder>"` and load the skill its `next` names.


Notes come from the disclosure catalogue, `02_records/disclosures.csv` (the engagement copy of the firm catalogue). Each row says which statement line(s) the note explains, which schedule supports it, how to read that schedule, and when the note applies. The catalogue is open-ended: any note can be added.

## How a note is built
- Note lines come from the supporting schedule's categories (for example ageing bands from the debtors ATB, asset classes from the fixed asset register).
- Accounts mapped with a `note_line` appear as their own line (for example the doubtful debts provision).
- Journals on the covered accounts appear as their own line, named by the journal's note category.
- Without a schedule yet, the note shows the TB accounts and a pending check.
- The note total must equal the statement line(s). That's checked every run.
- A note with `movement_cols` in the catalogue (the PPE note; `note-add --movement-cols "opening|additions|disposals|depreciation"` for another asset note, kept when `note-add` replaces a note) also shows the movement in carrying amount: opening (last year's carrying amount), additions less disposals, depreciation (the profit or loss lines whose `cf_asset` is the note's statement line) and closing. This is what lets the depreciation line on the statement of financial performance refer to the PPE note and tie to it (`ref.pl.depreciation.ties`). The register gives closing carrying amounts only, so additions less disposals is derived: when it isn't nil, `note.ppe.movement.additions` stays pending until it is agreed to the register's additions and disposals for the year (or a reviewer explains it).
- A statement line that refers to a note outside the note's own statement lines must agree to a figure in it (`ref.<line>.ties`). Set `note_fig` on the line in `05_template/structure.json` when the engine can't tell which note figure that is.
- Notes with no balance (contingencies, commitments, subsequent events) check that a supporting document is held: a current document whose schedule type is the note's (for example `contingencies_confirmation`). Log the client's confirmation with `COMP intake "<folder>" <file> --family "<name>" --type evidence --schedule-type contingencies_confirmation`. If it is already logged (say, an email that also confirms commitments), link it instead: `COMP doc-link "<folder>" D012 v1 --schedule-type "contingencies_confirmation|commitments_schedule"`.

## Wording of note lines
A journal's note category is printed in the statements. Write what the amount **is** ("Customer deposits", "Loss allowance", "Current portion"), never what you did ("... reclassified to ...") and never an account or line code. Run `proof.working_labels` finds the ones that slip through.

## NZ IFRS RDR (Tier 2) sets
Every run of an RDR set checks a disclosure checklist (`disclosure.rdr.*`, also in `04_outputs/<run>/rdr_checklist.md`). Work through each pending item: add the wording or the note (the check says how), or ask the reviewer to explain why it doesn't apply. The usual gaps are a critical judgements and estimates note and the categories of financial instruments: add both with `note-add` and `--include-rule always`. The checklist finds wording, so still read each note for whether it says enough.

## Add a note that isn't in the catalogue
`COMP --who "<who>" note-add "<folder>" <note-id> --title "<Title>" --statement-line bs.xxx[|bs.yyy] --schedule-type <type> --layout long|wide --desc-col "<col>|<alt>" --category-col "<col>" --amount-col "<col>" [--category-cols "Col A|Col B" for wide layouts] --include-rule if_balance|always|if_py --request-item "<what to ask the client for>" --narrative "<first draft wording>"`
- Long layout: one row per item with a category column and an amount column (registers, loan lists).
- Wide layout: categories are columns (ageing bands).
- Notes with no balance: leave `--statement-line` empty and give the evidence document type as `--schedule-type`.
- It also creates `05_template/notes/<note-id>.html` for the wording.
- `note-add` on an existing note id replaces the whole row: give the schedule type and column options again, or the note stops being reconciled (`recon.unused.*` fails).
- If the firm wants the note for every client, tell the person to add the same row to the plugin's `catalogue/disclosures.csv`.

## Wording
Commitments: state dollar totals (payable within one year, later than one year) from the lease or contract, never a month count. Where a number in the wording is deliberately typed (a policy threshold, an amount from a resolution), write `{lit:45,000}` so the proofing check `proof.typed_numbers` knows it isn't a stale figure.

Edit `05_template/notes/<note-id>.html`. Use `{client}`, `{balance_date_long}`, `{year}`, `{prior_year}` placeholders instead of typing names and dates, and figure placeholders instead of typing numbers: `{fig:pl.pbt}` (this year), `{fig:pl.pbt:py}` (last year), `{fig:pl.np:signed}` to keep brackets on a loss. For example, the income tax reconciliation: "Profit before income tax of {fig:pl.pbt} at 28% ...". The number updates when a journal moves the figure, and `proof.typed_numbers` fails on a typed number that matches a figure. Leave `[square bracket]` prompts for anything that needs the preparer; proofing flags them until they're done.

## Exclude a note
Set its `include_rule` to `exclude` in the engagement catalogue (by re-running note-add with `--include-rule exclude`), with the reason in the log.
