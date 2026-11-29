---
name: primary-statements
description: Produce the primary financial statements (profit or loss, financial position, changes in equity) for a compilation from the firm template or last year's layout. Use when the TBs are mapped and you need the draft statements, or to change their layout.
---

# Primary statements

Read `../../reference/engine.md` first if you haven't this session. `COMP` means `python3 <plugin root>/engine/comp.py` (the plugin root is two folders above this skill).

> Every figure comes from `COMP`: never rebuild the statements, consolidation or tax in your own script or spreadsheet; if the engine can't do something, stop and tell the person. Lost your place (long session, compacted chat, new chat)? Run `COMP status "<folder>"` and load the skill its `next` names.


The statements are built from `05_template/structure.json`. No number is typed: every line is the sum of the accounts mapped to it, and every total is the sum of its lines.

## Steps
1. Make sure every account is mapped (TB cleanse skill).
2. Run the compilation (run skill). Read the `Statements` checks: the balance sheet balances, and retained earnings in the equity statement agree to the balance sheet.
3. Layout changes for this client go in the engagement copy, `05_template/structure.json`, never in the plugin's template:
   - Add a line: add `{"id": "bs.new_line", "label": "...", "sign": 1 or -1, "cf": "operating|investing|financing"}` in the right place, add it to the relevant `total` list, then map accounts to it.
   - `sign` converts the TB (debit positive) into the presented number: use 1 for assets, and -1 for liabilities, equity, income and expenses. Income then shows positive and expenses show in brackets.
   - `note` links a line to a note id so the note number shows.
   - After a change, run and check casting passes.
4. Lines with nil in both years are hidden automatically.
5. Wording on headings and the cover lives in `05_template/blocks/`.
