---
name: compilation-run
description: Run the financial statement compilation: build the statements, notes and cash flow from the current documents and approved journals, run every check, save a new numbered version and produce the review page. Use whenever new information has arrived or someone wants the latest draft or review page.
---

# Compilation run

Read `../../reference/engine.md` first if you haven't this session. `COMP` means `python3 <plugin root>/engine/comp.py` (the plugin root is two folders above this skill).

> Every figure comes from `COMP`: never rebuild the statements, consolidation or tax in your own script or spreadsheet; if the engine can't do something, stop and tell the person. Lost your place (long session, compacted chat, new chat)? Run `COMP status "<folder>"` and load the skill its `next` names.


Each run is a new numbered version (`v1`, `v2`, ...) that is never overwritten. It can run before every document arrives: anything missing shows as pending.

## Before running
- **Before the first full draft, the year-end-adjustments skill must have been worked through** for every entity (load it with the Skill tool). If you haven't, do that first. The run output's `next_steps` says what's still missing (for example, no tax workpaper).
- Income tax comes from `COMP tax "<folder>" compute --propose`, not a journal you work out yourself. Reclasses come from `COMP presentation-suggest "<folder>" --propose`. Check figures before running with `COMP tb "<folder>" --include-proposed`.
- `COMP status "<folder>"` shows missing TBs, TB conflicts, outstanding requests, journals waiting for approval, sign-offs (and whether each is still valid), whether every saved version is unchanged since it was saved, and the last run.
- Every entity needs a TB before the group figures mean anything. If one is missing you can still run, and say so.
- Journals waiting for approval aren't included. Say so if there are any.
- To see what the figures will be once they're approved, use `COMP run "<folder>" --pro-forma` (or `COMP tb "<folder>" --include-proposed`). It saves nothing and makes no version, so use it as often as you like instead of a draft run.

## Run
`COMP --who "<who>" run "<folder>" --label "<short label>"`, e.g. `--label "late journal"`. The review page opens on the whole engagement; use `--start <figure id>` to open it on one number.

It writes:
- `03_versions/v<n>_<label>_<date>/`: the frozen records and the rendered statements (`doc.html`).
- `04_outputs/v<n>/statements.html`: the statements as they will print. For a PDF, print it from the browser (the page breaks are set).
- `04_outputs/v<n>/workpaper_v<n>.xlsx`, and `workpaper.xlsx` at the engagement root (always the latest): the workpaper. Cover (the ties, as Excel formulas), TB (client TB, approved journals, rate, translated, eliminations, final, and proposed journals in their own column), Journals, Consolidation (each entity, eliminations, group), Lead (each statement line worked out from the TB, against the statements) and Checks. It is output only and its sheets are protected: changes go through the engine and a new run. Give it to anyone who wants the workpaper view of the file.
- `review.html` at the engagement root: the one review page, rebuilt on every run. There is no review page per version.
- `04_outputs/change_report_v<n-1>_to_v<n>.md` from the second run on: figures, wording and notes, and checks that changed.

## The review page
- Clicking a number shows its trace and narrows the Checks, Changes, Journals, Documents and Points tabs to that number (what it is made of, its note, its journals and documents). Clicking a note number in the statements shows how the statement lines tie to the note. Escape or "Show whole engagement" goes back to the whole engagement.
- "Compare to" picks any earlier version. Changes then shows the figures that moved, wording and notes that changed (added, removed, renumbered, reworded), statement lines added or removed, prior year comparatives that changed, checks whose status changed, and new documents and journals.
- The reviewer raises review points on any number, note, paragraph, check, journal or document, and exports them to a file. Load the file with the review-points skill. `points import` and `points respond` rebuild the page; `COMP review "<folder>"` rebuilds it at any time without a new version.

## Word for the client
`COMP --who "<who>" export "<folder>" --docx [--version v<n>]` writes `04_outputs/v<n>/<Client>_financial_statements_v<n>.docx` from the saved version, by code, then reads it back and checks it holds exactly the version's numbers. Use this whenever the person wants Word; never convert or retype the statements yourself with another skill. If the firm has a Word template, it goes in `05_template/word_template.docx` (styles, margins, headers). Wording changes are made in the engagement and a new run, then exported again; tell the person that edits made only in Word aren't in the records.

## Publish the review page
The review page is a single self-contained HTML file. If the Artifact tool is available, publish `review.html` (engagement root) as a private artifact and give the person the link, and update the same artifact on later runs so the link stays the same. Otherwise attach the file. Review points and journal approvals stay in the reviewer's browser until they export them, so tell the reviewer to press Export review and send you the file. When journals are waiting, say so: they can approve them on the page's Journals tab or tell you in the chat.

## Sign-off
When a reviewer says they've reviewed a statement or note, record it: `COMP --who "<reviewer>" signoff "<folder>" <section>` (sections: `pl`, `bs`, `eq`, `cf`, `note.<note_id>`). Sign-offs clear automatically on a later run if any number, label or wording in that section changed. Run it only when the reviewer has told you they've reviewed that section. A section with review points not yet cleared can't be signed off.

## After each run
Read `next_steps` in the output and act on them. If a later journal changed profit, `tax.workpaper.<ENT>` fails: run `tax compute --propose` again so the tax journal is amended.

## Tell the person
The version number, the check summary (pass, fail, pending, explained), what's failing, what's pending from the client, what moved and what wording changed since the last version, open review points, and the review page link.
