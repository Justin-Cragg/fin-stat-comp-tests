---
name: notes
description: Prepare and manage the notes to the financial statements for a compilation, including adding new notes and supporting schedules that aren't in the catalogue. Use to build note disclosures, add a disclosure the client now needs, or change note wording.
---

# Notes

Read `../../reference/engine.md` first if you haven't this session. `COMP` means `python3 <plugin root>/engine/comp.py` (the plugin root is two folders above this skill).


Notes come from the disclosure catalogue, `02_records/disclosures.csv` (the engagement copy of the firm catalogue). Each row says which statement line(s) the note explains, which schedule supports it, how to read that schedule, and when the note applies. The catalogue is open-ended: any note can be added.

## How a note is built
- Note lines come from the supporting schedule's categories (for example ageing bands from the debtors ATB, asset classes from the fixed asset register).
- Accounts mapped with a `note_line` appear as their own line (for example the doubtful debts provision).
- Journals on the covered accounts appear as their own line, named by the journal's note category.
- Without a schedule yet, the note shows the TB accounts and a pending check.
- The note total must equal the statement line(s). That's checked every run.
- Notes with no balance (contingencies, commitments, subsequent events) check that a supporting document is held.

## Add a note that isn't in the catalogue
`COMP --who "<who>" note-add "<folder>" <note-id> --title "<Title>" --statement-line bs.xxx[|bs.yyy] --schedule-type <type> --layout long|wide --desc-col "<col>|<alt>" --category-col "<col>" --amount-col "<col>" [--category-cols "Col A|Col B" for wide layouts] --include-rule if_balance|always|if_py --request-item "<what to ask the client for>" --narrative "<first draft wording>"`
- Long layout: one row per item with a category column and an amount column (registers, loan lists).
- Wide layout: categories are columns (ageing bands).
- Notes with no balance: leave `--statement-line` empty and give the evidence document type as `--schedule-type`.
- It also creates `05_template/notes/<note-id>.html` for the wording.
- If the firm wants the note for every client, tell the person to add the same row to the plugin's `catalogue/disclosures.csv`.

## Wording
Edit `05_template/notes/<note-id>.html`. Use `{client}`, `{balance_date_long}`, `{year}`, `{prior_year}` placeholders instead of typing names and dates. Leave `[square bracket]` prompts for anything that needs the preparer; proofing flags them until they're done.

## Exclude a note
Set its `include_rule` to `exclude` in the engagement catalogue (by re-running note-add with `--include-rule exclude`), with the reason in the log.
