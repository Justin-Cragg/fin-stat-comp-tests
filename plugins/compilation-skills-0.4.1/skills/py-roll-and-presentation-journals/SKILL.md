---
name: py-roll-and-presentation-journals
description: Roll the prior year into this year's compilation: agree opening balances and retained earnings to last year's signed statements, roll forward presentation journals and propose correcting journals for anything the client didn't post. Use after the TBs are mapped.
---

# PY roll and presentation journals

Read `../../reference/engine.md` first if you haven't this session. `COMP` means `python3 <plugin root>/engine/comp.py` (the plugin root is two folders above this skill).

> Every figure comes from `COMP`: never rebuild the statements, consolidation or tax in your own script or spreadsheet; if the engine can't do something, stop and tell the person. Lost your place (long session, compacted chat, new chat)? Run `COMP status "<folder>"` and load the skill its `next` names.


## Opening balances
1. `COMP tb-check "<folder>"` gives opening retained earnings against last year's signed closing.
2. If they differ, find why. The usual cause is last year's adjustments that the client never posted. Check last year's file for the firm's journal list.
3. Propose a correcting journal for each unposted adjustment:
   `COMP --who "agent:py-roll" journal "<folder>" add --type correcting --reason "Post FY<py> <what> not posted by client" --evidence "FY<py> signed statements, note <n>" --line "KJL:3100:4200" --line "KJL:1510:-4200:Prior year depreciation adjustment"`
   The fourth part of a line is the note category it shows under, so the reviewer sees it in the note.
4. These go on the client journal report at the end so the client posts them this time.

## Presentation journals
Last year's amounts are almost never this year's. The roll-forward works out this year's amount where it can, and otherwise leaves a draft for you to complete.

1. Start with `COMP presentation-suggest "<folder>"`: it works out this year's customer credit balances, supplier debit balances, overdrawn bank accounts, debit GST or tax balances, and current accounts in debit from this year's TB and ATBs.
2. Save last year's reclassification journals as CSV with columns `journal_ref, reason, entity, account, amount, note_category, rule`. `account` can be a statement line (`bs.borrowings_c`) where last year's journal moved an amount between statement lines. Set `rule` on the first line of each journal:
   - `full_balance:<account>` when the journal moves the whole balance of that account (this year's TB balance is used and the other lines scale with it);
   - `suggest:<code>` when it is one of the presentation suggestions (`ar_credits`, `ap_debits`, `bank_overdrawn`, `gst_refund`, `tax_refund`, `current_account_debit`);
   - `py_amount` only when the amount really is fixed every year;
   - blank when you don't know the rule yet.
3. `COMP --who "agent:py-roll" journal "<folder>" rollforward --file <csv>`. The output says how each was rolled. A journal with a blank rule comes back as a `draft` with nil amounts and last year's amounts in its reason: work out this year's amount from this year's TB, schedule or loan statement, then `journal amend --id PJ-0x --line ... --line ...`. If it doesn't apply this year, `journal withdraw --id PJ-0x --reason "..."`. A rule that finds nothing this year raises nothing and says so.
4. Never leave a rolled journal at last year's amount and add a top-up journal for the difference. Amend the one journal so each reclass is one journal at this year's amount.
5. Prefer a mapping change over a presentation journal when the whole account moves every year. Mapping is simpler to review.

## Then
Ask a reviewer to approve the journals (adjustments register skill). After the next run, the `py.re.opening` check should pass.
