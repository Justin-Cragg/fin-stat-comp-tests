---
name: schedule-reconciliation
description: Reconcile supporting schedules (fixed asset and intangible registers, debtors and creditors ATBs, leases, loans, financial instruments, share-based payments, bank and any other catalogue schedule) to the trial balance for a compilation. Use after schedules arrive or after a run shows reconciliation failures.
---

# Schedule reconciliation

Read `../../reference/engine.md` first if you haven't this session. `COMP` means `python3 <plugin root>/engine/comp.py` (the plugin root is two folders above this skill).

> Every figure comes from `COMP`: never rebuild the statements, consolidation or tax in your own script or spreadsheet; if the engine can't do something, stop and tell the person. Lost your place (long session, compacted chat, new chat)? Run `COMP status "<folder>"` and load the skill its `next` names.


Every schedule in the disclosure catalogue is reconciled the same way: the current version's rows are totalled per entity and compared with the client TB accounts that the note covers. Journals on those accounts are shown separately as reconciling items in the note, never mixed into the schedule.

## Steps
1. Run a build (`COMP run "<folder>" --label "recon check"` or the run skill) and read the `Reconciliations` checks, or open `02_records/reconciliations.csv` for the latest run.
2. For each `fail`:
   - Check the schedule's date and version first. Most differences are an old version or the wrong date. If so, ask the client for the right version and reject the wrong one at intake.
   - Check which accounts the note covers (mapping.csv: accounts mapped to the note's statement line without a note line).
   - Look for a single row or account equal to the difference.
3. If the difference is a genuine error in the client's TB, raise a correcting journal (adjustments register skill) with the schedule as evidence.
4. If the difference is acceptable (for example timing, under tolerance by agreement), the reviewer records why: `COMP --who "<reviewer>" explain "<folder>" recon.<note_id>.<entity> "<reason>"`. Never write an explanation in the reviewer's name without their words.
5. `pending` means no schedule yet: the note is built from TB accounts for now and the request stays open.

A reconciliation can be closed by any number of approved journals. **Never remove a reconciliation to get rid of a failure** (blanking a note's schedule type, or building the note from accounts instead): `recon.unused.*` fails when a schedule received is not used. Leave the failure showing and say what is unexplained.

## Specific schedules
- **Fixed asset and intangible registers**: register NBV by class to the cost and accumulated depreciation accounts. Opening NBV should equal last year's closing.
- **Debtors ATB**: list balances over 90 days and anything in liquidation for the reviewer to consider a provision.
- **Creditors ATB**: flag debit balances for reclassification.
- **Leases**: liability roll (opening + interest − payments = closing) and maturity bands.
- **Share-based payments**: expense for the year equals the reserve movement.
- **Contingencies and commitments**: no TB balance. The check is that a confirmation document is held.
