---
name: tb-cleanse
description: Cleanse and validate client trial balances for a compilation: check they balance, map every account to a statement line, compare opening balances to last year and flag intercompany. Use after a TB arrives.
---

# TB cleanse

Read `../../reference/engine.md` first if you haven't this session. `COMP` means `python3 <plugin root>/engine/comp.py` (the plugin root is two folders above this skill).

> Every figure comes from `COMP`: never rebuild the statements, consolidation or tax in your own script or spreadsheet; if the engine can't do something, stop and tell the person. Lost your place (long session, compacted chat, new chat)? Run `COMP status "<folder>"` and load the skill its `next` names.


## Steps
1. `COMP tb-check "<folder>"`. It reports, per entity: out-of-balance amounts, TBs not at the balance date, unmapped accounts, opening retained earnings against last year's signed closing, and intercompany accounts that don't net to nil.
2. Unmapped accounts:
   - `COMP map-suggest "<folder>"` shows suggestions from account names (`catalogue/mapping_rules.csv`). Check them. Where most look right, re-run with `--apply`.
   - Map the rest one by one: `COMP map-set "<folder>" <account> <statement line> --name "<name>" [--entity <code>] [--note-line "<label>"] [--cf-role re_opening|dividends]`.
   - Use `--entity` only when the same account code means different things in different entities.
   - Use `--note-line` for accounts that appear as their own line in a note rather than through a schedule (for example the doubtful debts provision, accruals, intercompany).
   - The retained earnings account takes `--cf-role re_opening`; dividends accounts take `--cf-role dividends`.
   - Use last year's statements to decide where an account was presented. If you can't tell, ask, and don't guess on material balances.
   - Suggestions marked `REVIEW` are never applied by `--apply`: the name and the suggested line disagree (an expense sounding name mapped to the balance sheet, a payable mapped to profit or loss, a loan to someone mapped to borrowings). Decide each one with the person or from last year's statements.
   - Keyword matching is a first guess, not a mapping. Read the full list before `--apply`, and remember the balance sheet still balances when a profit or loss account is mapped to the balance sheet, so no check will catch it.
3. Re-run `tb-check` until nothing is unmapped and `conflicts` is empty (one current TB per entity).
4. `04_outputs/tb_queries.md` holds the client queries. Draft them into a client email for the person.
5. Opening retained earnings differences go to the PY roll skill. Intercompany differences go to the consolidation skill.

## Don't
- Don't "fix" an out-of-balance TB yourself. Ask the client for a corrected version and reject the bad one at intake.
