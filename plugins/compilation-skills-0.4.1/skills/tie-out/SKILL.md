---
name: tie-out
description: Run and explain the tie-out checks on a compilation: casting, cross-casting, statement to note, note to schedule, schedule to TB, comparatives, references and cash flow. Use before review, or when someone asks whether the numbers tie.
---

# Tie-out

Read `../../reference/engine.md` first if you haven't this session. `COMP` means `python3 <plugin root>/engine/comp.py` (the plugin root is two folders above this skill).

> Every figure comes from `COMP`: never rebuild the statements, consolidation or tax in your own script or spreadsheet; if the engine can't do something, stop and tell the person. Lost your place (long session, compacted chat, new chat)? Run `COMP status "<folder>"` and load the skill its `next` names.


Every run checks the whole set. This skill reads the results and drives them to pass or explained.

## Steps
1. Run the compilation (run skill), or read `02_records/checks.csv` for the latest run.
2. Group the non-passing checks by area and deal with them in this order:
   1. Trial balance (balances, mapping)
   2. Statements (balance sheet balances, equity ties)
   3. Prior year (opening retained earnings, comparatives)
   4. Reconciliations (schedule to TB)
   5. Notes (note total to statement line) and note references (`ref.<line>.ties`: a line that refers to a note outside the note's own statement lines, such as depreciation referring to the PPE note, agrees to a figure in that note)
   6. Cash flow
   7. Casting (totals add from displayed, rounded numbers), references, proofing
3. For each `fail`: find the cause using the review page trace, fix it at the source (a new document version, a mapping change, a journal), and re-run. Never change a number to make a check pass. On the review page, clicking a note number shows every statement line that refers to the note against the note figure it should agree to.
   - `ref.<line>.ties` pending means the line refers to a note that shows nothing for that amount. Show it in the note (for a depreciation line, the PPE note's movement table does this), set `note_fig` on the line in `05_template/structure.json` to the note figure it agrees to, or take the reference off the line. A reviewer can explain it if the reference is only a pointer.
4. `pending` means something hasn't arrived. Confirm it's on the client request list.
5. `explained` needs a reviewer's words: `COMP --who "<reviewer>" explain "<folder>" <check_id> "<reason>"`. Run it only after a run, with the reviewer's own words. The explanation is tied to the amounts in that run: if they change, the check fails again and you must go back to the reviewer. Integrity checks (balance sheet balances, mapping, casting, note ties and the others listed in the engine reference) can't be explained; fix the cause.
   - A note line called `Unreconciled difference (...)`, `(TB, schedule pending)` or `Adjustments` is a working label. The `proof.working_labels` check fails while one is in the statements, even if the reconciliation is explained. Fix it at the source (a journal with a note category, or the schedule) before the statements go to the client.
6. Rounding differences up to $2 in displayed totals are marked explained under the firm rounding rule. Larger ones are failures.

## Tell the person
A short summary: how many checks pass, what's failing and the plan for each, and what's pending from the client.
