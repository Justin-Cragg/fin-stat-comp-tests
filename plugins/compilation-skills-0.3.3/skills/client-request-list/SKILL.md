---
name: client-request-list
description: Build and chase the client information request for a compilation, from last year's statements and the disclosure catalogue. Use to send the initial request, check what's outstanding, or draft follow-ups.
---

# Client request list

Read `../../reference/engine.md` first if you haven't this session. `COMP` means `python3 <plugin root>/engine/comp.py` (the plugin root is two folders above this skill).

> Every figure comes from `COMP`: never rebuild the statements, consolidation or tax in your own script or spreadsheet; if the engine can't do something, stop and tell the person. Lost your place (long session, compacted chat, new chat)? Run `COMP status "<folder>"` and load the skill its `next` names.


## Build the request
1. `COMP requests "<folder>" build`. It asks for a TB per entity, bank statements, standard items (GST, payroll, minutes, business changes) and, for every note in the catalogue that applied last year or is always required, its supporting schedule (fixed asset register, debtors and creditors ATBs, lease schedule, loans, financial instruments, share-based payments, contingencies, commitments, related parties and anything added to the catalogue).
2. Add anything the person tells you about the business this year (new loan, new lease, acquisition, dispute). Add a catalogue note first if it needs a new schedule (notes skill), then rebuild.
3. Mark items that don't apply: `COMP requests "<folder>" mark --id R012 --status "not needed"`.

## Draft the email
Draft one email to the client listing outstanding items grouped by entity, in plain words, with the balance date. Say which items are holding up the draft (TBs first, then schedules for the biggest balances). Put the draft on a card for the person to review. Never send it yourself.

## Chasing
- `COMP requests "<folder>" outstanding` lists what hasn't arrived (it matches received documents automatically).
- Draft a short follow-up naming only what's still missing. After the person sends it, `COMP requests "<folder>" mark --id <id> --status chased` for each item.
- Don't wait for everything. Once every entity's TB is in, tell the person a draft can run, and name what will show as pending.
- Ask for what year-end adjustments need: bank statements and the payments listing for at least a month after balance date (unrecorded accruals), supplier invoices for new assets (full cost), the stocktake with costing, loan statements (current portion), and last year's tax return or losses.

## Then
When the TBs are in: document-intake for each file, tb-cleanse, py-roll-and-presentation-journals, then load the **year-end-adjustments** skill before the first full draft.
