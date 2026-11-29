---
name: cash-flow
description: Prepare the statement of cash flows for a compilation using the indirect method from balance sheet movements and schedules. Use after the balance sheet and prior year figures are in place, or when the cash flow check fails.
---

# Cash flow

Read `../../reference/engine.md` first if you haven't this session. `COMP` means `python3 <plugin root>/engine/comp.py` (the plugin root is two folders above this skill).

> Every figure comes from `COMP`: never rebuild the statements, consolidation or tax in your own script or spreadsheet; if the engine can't do something, stop and tell the person. Lost your place (long session, compacted chat, new chat)? Run `COMP status "<folder>"` and load the skill its `next` names.


The engine builds the cash flow from movements between this year's and last year's balance sheet, using each line's `cf` class in `05_template/structure.json` (operating, investing, financing, cash). Non-cash expenses (depreciation, share-based payments) are added back and removed from the asset movement they relate to (`cf_asset`). Dividends come from the dividends accounts.

## Steps
1. It needs last year's balance sheet figures (engagement setup). Without them the check shows pending.
1a. If last year's set had no statement of cash flows, don't present one: `COMP cash-flow "<folder>" omit` (and `include` to put it back). Say so in the notes to the reviewer.
2. Run, then read the `cf.ties` check: net cash flow must equal the movement in cash.
3. If it fails, the unexplained amount is a balance sheet line without a `cf` class, or a movement that isn't cash (for example an asset bought with a loan, a revaluation, a disposal at a gain). Fix the class in the structure, or split the movement with a presentation note and tell the reviewer.
4. Use the schedules to split investing movements where the framework or the reviewer wants it (fixed asset register additions and disposals, loan drawdowns and repayments, lease payments). Add separate lines to the structure for each, with clear labels.
5. Last year's cash flow comparatives: enter them in `py_figures.csv` against the `cf.*` ids shown on the review page.

Known limits: the engine builds the cash flow from balance sheet movements, so an asset bought on credit shows in operating payables movement and in investing as an accrual-based amount, and an advance to a shareholder is a financing line (`bs.related_receivables`). If the face of the statement would mislead, say what to reclassify in the reviewer note instead of editing the figures.
