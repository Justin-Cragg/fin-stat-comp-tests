---
name: year-end-adjustments
description: Always use before the first full draft of every compilation, once the TBs are mapped. Works through the year-end adjustments a compilation nearly always needs (accruals from payments after balance date, the firm's own fee, cut-off, drawings and current accounts, current portion of loans, presentation reclasses, income tax) and propose a journal for each one found. Use after the TBs are mapped and the PY roll is done, before the first full draft.
---

# Year-end adjustments checklist

Read `../../reference/engine.md` first if you haven't this session. `COMP` means `python3 <plugin root>/engine/comp.py` (the plugin root is two folders above this skill).

> Every figure comes from `COMP`: never rebuild the statements, consolidation or tax in your own script or spreadsheet; if the engine can't do something, stop and tell the person. Lost your place (long session, compacted chat, new chat)? Run `COMP status "<folder>"` and load the skill its `next` names.

A client TB is rarely complete at year end. Work through every item below, in order, for every entity. For each one, either propose a journal or note why none is needed. Raise journals with `--who "agent:year-end-adjustments"`; a person approves them (adjustments register skill). Keep a short list as you go and give it to the person at the end: item, finding, journal raised (or "none: why").

Look at the figures with `COMP tb "<folder>"` (and `--include-proposed` once you have raised some). Don't write your own adjusted TB script.

## 1. Accruals: every payment after balance date
- Go through **every line** of the bank statements or payments listing for at least the first month after balance date, not a sample. For each payment, ask: was the good or service received on or before balance date? If yes and it isn't in AP, accruals or the creditors ATB, accrue it (Dr the expense, Cr accruals), with the invoice or bank line as evidence. Freight, utilities, phone, fuel cards, subcontractors and professional fees are the usual misses.
- Read supplier invoices dated after balance date for their service period. A part-period invoice accrues the part up to balance date.
- Each accrual is its own journal (or one journal with one line per supplier), so each can be traced to its invoice.
- Check the PY accruals reversed: a balance in an accruals account that equals last year's is a sign they didn't.
- Write a short table in your notes: payment date, payee, amount, period it relates to, accrued or not and why. Every post-balance-date payment over $500 should be on it.

## 2. The firm's own fee
- The compilation and tax fee for this year is an expense of this year unless the engagement letter says otherwise. If it isn't accrued, accrue it from the engagement letter or the firm's estimate (evidence: the engagement letter).

## 3. Stock valuation: cost, not latest price
- Stock is valued at the lower of cost and net realisable value. Take cost from the client's stocktake costing, which is usually their system cost or FIFO. **Don't reprice stock to the latest purchase price, a supplier price list or a quote.** Only change the client's stock value when you have evidence that it is wrong: a costing error, wrong quantities, items counted twice, the wrong date, or damaged or obsolete stock below cost.
- If the latest prices suggest the cost basis is off, raise it as a query for the person. Don't post a journal.
- A write-down for NRV needs evidence of the selling price (a sales invoice after balance date, a damage report). Say what it is.
- Make sure the stocktake is dated at balance date. A count on another date needs a roll-back or roll-forward, so ask for it.

## 4. Cut-off
- Sales invoices dated just after balance date for work done before it: accrue the income (and the debtor). Deposits or invoices in advance for next year's work: income in advance.
- Stock received before balance date but invoiced after: in stock and in AP. Stock invoiced before but received after: neither.

- **Debtors in liquidation, receivership or bankruptcy: write them off, don't just provide.** Every run checks the debtors ATB against the documents received; `ar.liquidation.<ENT>.<debtor>` stays pending until a journal writes the debtor off. `COMP bad-debts "<folder>"` lists each one with the evidence and the journal to raise: Dr bad debts (balance less GST), Dr GST (bad debt relief, 3/23 of a GST-inclusive balance for a GST-registered client on the invoice basis), Cr trade debtors, and reverse any provision already made for it. The reason must name the debtor and say "write off". In New Zealand a bad debt is deductible only once it is written off by balance date, and GST relief is claimed when it is written off; a provision gets neither, so it changes the tax workpaper too (no add-back for a write-off).
  - Keep a specific allowance instead only where a recovery is still expected (a liquidator's report that says a dividend is likely). Then say so in the journal reason and your note, add the allowance back in the tax workpaper, and have the reviewer explain the check.
  - Liquidation after balance date but before the statements are finished: the debt was already bad at balance date if the trouble started before it (an adjusting event). Write it off unless the person tells you otherwise, and say what you did.

## 5. Drawings, current accounts and the shareholders
- Sole traders and partnerships: close drawings to capital or the partners' current accounts as the framework requires.
- Companies: drawings are not an expense. Shareholder drawings go to the shareholder current account. A current account in debit is a receivable (presentation-suggest finds these), and may be a deemed dividend or need interest: tell the person.
- Owners' private expenses paid by the business: reclass to the current account, with evidence.

## 6. Loans: current portion
- From the loan statements or schedule, the principal due within 12 months of balance date is current; the rest is non-current. Use a presentation journal that names the statement lines, for example `--line RSP:bs.borrowings_nc:29891.81 --line RSP:bs.borrowings_c:-29891.81`.
- Interest accrued to balance date but not charged: accrue it.

## 7. Presentation reclasses
- `COMP presentation-suggest "<folder>"` works out, from this year's TB and ATBs: customer credit balances (to payables), supplier debit balances (to receivables), overdrawn bank accounts (to borrowings), a debit GST or income tax balance (to receivables), and current accounts in debit.
- Check each suggestion makes sense, then `COMP --who "agent:year-end-adjustments" presentation-suggest "<folder>" --propose`. Running it again later amends the journals it raised if amounts change.

## 8. New assets: cost from the invoice
- Capitalise the full cost on the supplier invoice, excluding GST if the client is GST registered: the price plus freight, delivery, installation, on-road costs, number plates and first registration. Those are part of getting the asset ready for use. Running costs (WoF after the first, insurance, fuel) and finance charges are expenses.
- Recompute the cost from the invoice line by line and show your sum. Don't take a figure from the TB, a bank payment (it may include GST or a trade-in) or the client's register without checking it against the invoice.
- A trade-in: cost is the full price before the trade-in. The trade-in is the disposal proceeds of the old asset.

## 9. Depreciation: recompute it
- Recompute depreciation for every asset class, and for every addition and disposal, at the client's rates (DV or SL as last year). Show the working: opening NBV or cost × rate × months in use / 12.
- Additions are depreciated from the month of purchase. A disposal is depreciated to the month of sale, then its cost and accumulated depreciation come out and the gain or loss is recognised.
- Compare your total with the TB and the register. Post one journal for the difference, with your working as evidence. Don't apply a rate to a total if the register is by asset.

## 10. Income tax (last, after everything else that changes profit)
- Set up the tax workpaper once per entity:
  `COMP tax "<folder>" set --entity ACO --kind rate --amount 0.28`
  `COMP tax "<folder>" set --entity ACO --kind expense_account --item 9000` (and `payable_account`)
  Then one row per add-back (`--kind addback --item "Entertainment 50%" --amount 1234.50`), deduction, `losses_bf`, `prior_year` under/over provision, `rwt` and `provisional` tax paid.
- **Imputation credits and RWT are different.** Imputation credits (and other non-refundable credits) go in as `--kind imputation`: they reduce the tax expense and can't take it below nil. The gross-up is still an `addback`. RWT and other refundable credits go in as `--kind rwt`. If they sit in their own account (say "RWT and foreign tax credits"), add `--kind credit_account --item <code>` and `compute --propose` also raises the journal moving them to the income tax account. A foreign tax credit is limited to the NZ tax on that income: ask the tax team if unsure. Don't stop because a credit doesn't fit: this is how it goes in.
- Set the rate for the entity: companies 0.28, trustee income 0.39 (check the trust's total income for the lower rate), partnerships and look-through companies have no income tax in the entity.
- `COMP --who "agent:year-end-adjustments" tax "<folder>" compute --propose` works out taxable income and current tax from this year's figures (including proposed journals), writes `04_outputs/tax_workpaper.md`, and raises the tax journal, or amends the one it raised before. Never compute tax by hand and type it into a journal: the workpaper recalculates when other journals change profit, and every run checks `tax.workpaper.<ENT>` (tax expense agrees to the workpaper).
- If another journal is approved later and the check fails, run `tax compute --propose` again: it amends the open tax journal, or raises one for the difference if the first is approved.

## 11. Deferred tax, leases and groups (general purpose frameworks)
- Deferred tax: work out temporary differences per entity (assets, provisions, leases, losses) and record the movement with `tax set --kind deferred --amount <expense>`, so the workpaper includes it, then a journal to the deferred tax account mapped to `bs.dta` or `bs.dtl`.
- Leases and hire purchase: don't build your own schedule. `COMP lease "<folder>" --name "Premises" --payment 5000 --payments 108 --rate 0.065 --start 2022-04-01 --timing advance [--remeasure 2025-10-01=5300]` gives this year's interest, payments, remeasurement, closing liability, current / non-current, maturity bands and right-of-use depreciation, and writes the schedule to `04_outputs/leases/`. `--payments` is the number over the whole term. Hire purchase: `--type hire-purchase --principal <amount financed> --timing arrears` (no right-of-use asset). Check the opening liability against last year before using the figures.
- Leases (NZ IFRS 16): agree the lease schedule to the TB (schedule-reconciliation skill), then journal the right-of-use asset (`bs.rou`), the lease liability split current/non-current (`bs.lease_c`, `bs.lease_nc`), depreciation and interest.
- Groups: entity adjustments go in each entity's own currency here; eliminations, translation and NCI are in the consolidation skill.

## Before you hand over
Check each of these is done for every entity, and say which ones you covered: post-balance-date payments reviewed line by line, own fee, stock valuation (no repricing without evidence), cut-off, current accounts, current portion of loans, `presentation-suggest`, new asset cost from the invoice, depreciation recomputed, `tax compute --propose`. Then `COMP tb "<folder>" --include-proposed` and read profit before tax: does it make sense against last year and what you know of the year?

## Then
Tell the person what you found and raised, and what needs their judgement (deemed dividends, going concern, anything over materiality). Ask a reviewer to approve the journals, then run the compilation (compilation-run skill).
