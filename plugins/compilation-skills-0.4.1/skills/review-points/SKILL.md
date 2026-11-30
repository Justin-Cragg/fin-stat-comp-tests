---
name: review-points
description: Load the reviewer's export from the review page (review points, and journals they approved or rejected there) and answer the points. Use when the reviewer sends a file exported from the review page, asks what points are still open, or before sign-off.
---

# Review points

Read `../../reference/engine.md` first if you haven't this session. `COMP` means `python3 <plugin root>/engine/comp.py` (the plugin root is two folders above this skill).

> Every figure comes from `COMP`: never rebuild the statements, consolidation or tax in your own script or spreadsheet; if the engine can't do something, stop and tell the person. Lost your place (long session, compacted chat, new chat)? Run `COMP status "<folder>"` and load the skill its `next` names.


The reviewer raises points on the review page (`review.html` at the engagement root): on any number, note, paragraph, check, journal or document, or a general point. The reviewer can also approve or reject each journal that is waiting, on the Journals tab or on the journal itself. The page keeps all of this in the reviewer's browser until they press **Export review**, which saves a file named `review_<client>_<date>.json` (by default to their Downloads folder; older pages called it `review_points_...`). Replies, clears and journal decisions go in the same file.

## Load the file
1. Ask the reviewer where they saved the export if they haven't said. Never go looking through their folders.
2. `COMP --who "<who>" points "<folder>" import --file "<path to the export>"`. Points get numbers `RP001`, `RP002` and so on. Journal decisions in the file are applied through the usual journal rules (named person, not the raiser, a different second approver above materiality); the result lists `approved`, `rejected` and any `problems`, such as a journal whose lines changed after the reviewer decided (it stays proposed: rebuild the page and ask them to decide again). Importing the same file twice changes nothing. Everything is recorded as the reviewer named in the file, so the person is asked to confirm. The import is refused if a point or decision has no reviewer's name.
3. If journals were approved, run the compilation (compilation-run skill) so they are in the figures.
4. `COMP points "<folder>" list --open` lists what isn't cleared, with the thread of replies.

## Work each point
For each open point, read where it is anchored (`anchor_kind`, `anchor_id`, `section`) and what it asks, then do one of these:
- **A number is wrong:** fix it at the source with the skill that owns it: a journal (adjustments-register), a new document version (document-intake), a mapping (tb-cleanse). Never edit a figure.
- **Wording:** change the note or block wording in `05_template` (notes skill, proofing skill).
- **A check the reviewer questions:** fix the cause, or if the reviewer accepts it, they record the explanation themselves (`explain`, tie-out skill).
- **A question:** answer it with the evidence (document id and row, journal, workpaper).

Then answer the point, naming what resolves it:
`COMP --who "<who>" points "<folder>" respond --id RP001 --text "<what was done, or the answer>" --ref <AJE-03|D017|v7>`

Run the compilation again if anything changed (compilation-run skill). `points respond` and `points import` rebuild the review page so the reviewer sees the answers.

## Clearing
Only the reviewer clears a point: on the page (Clear, then export), or `COMP --who "<reviewer>" points "<folder>" clear --id RP001` when they tell you to in this conversation. Never clear or withdraw a point yourself. A reply from the reviewer on an answered point opens it again.

A statement or note can't be signed off while a point in it is open or answered but not cleared, and every run carries a `review.points` check listing the points still open.

## Tell the person
How many points were loaded, which journals were approved or rejected (and any that weren't applied, with why), which points are answered and how, which need the client or the reviewer, and the review page link.

Never write an export file yourself: it holds the reviewer's decisions, so only their review page makes one. The approval guard asks before an agent writes one.
