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
`COMP --who "<who>" run "<folder>" --label "<short label>"`, e.g. `--label "late journal"`. Use `--start <figure id>` to choose which number the review page opens on.

It writes:
- `03_versions/v<n>_<label>_<date>/`: the frozen records.
- `04_outputs/v<n>/statements.html`: the statements as they will print. Convert to PDF or Word with the pdf or docx skill when the person asks.
- `04_outputs/v<n>/review.html`: the review page.
- `04_outputs/change_report_v<n-1>_to_v<n>.md` from the second run on.

## Publish the review page
The review page is a single self-contained HTML file. If the Artifact tool is available, publish `04_outputs/v<n>/review.html` as a private artifact and give the person the link, and update the same artifact on later runs so the link stays the same. Otherwise attach the file.

## Sign-off
When a reviewer says they've reviewed a statement or note, record it: `COMP --who "<reviewer>" signoff "<folder>" <section>` (sections: `pl`, `bs`, `eq`, `cf`, `note.<note_id>`). Sign-offs clear automatically on a later run if any number, label or wording in that section changed. Run it only when the reviewer has told you they've reviewed that section.

## After each run
Read `next_steps` in the output and act on them. If a later journal changed profit, `tax.workpaper.<ENT>` fails: run `tax compute --propose` again so the tax journal is amended.

## Tell the person
The version number, the check summary (pass, fail, pending, explained), what's failing, what's pending from the client, what moved since the last version, and the review page link.
