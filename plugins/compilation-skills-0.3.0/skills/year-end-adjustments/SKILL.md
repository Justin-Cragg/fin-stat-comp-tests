---
name: year-end-adjustments
description: Work through the year-end adjustments a compilation nearly always needs (accruals from payments after balance date, the firm's own fee, cut-off, drawings and current accounts, current portion of loans, presentation reclasses, income tax) and propose a journal for each one found. Use after the TBs are mapped and the PY roll is done, before the first full draft.
---

# Year-end adjustments checklist

Read `../../reference/engine.md` first if you haven't this session. `COMP` means `python3 <plugin root>/engine/comp.py` (the plugin root is two folders above this skill).

A client TB is rarely complete at year end. Work through every item below, in order, for every entity. For each one, either propose a journal or note why none is needed. Raise journals with `--who "agent:year-end-adjustments"`; a person approves them (adjustments register skill). Keep a short list as you go and give it to the person at the end: item, finding, journal raised (or "none: why").

Look at the figures with `COMP tb "<folder>"` (and `--include-proposed` once you have raised some). Don't write your own adjusted TB script.

## 1. Accruals: payments after balance date
- Read the bank statements, payments listing or creditors for the weeks after balance date. Any payment for goods or services received on or before balance date that isn't in AP or accruals is an accrual (Dr the expense, Cr accruals), evidenced by the invoice or the bank line.
- Read supplier invoices dated after balance date for the service period. Part-period invoices accrue the part to balance date.
- Check the PY accruals reversed: a balance in an accruals account that equals last year's is a sign they didn't.

## 2. The firm's own fee
- The compilation and tax fee for this year is an expense of this year unless the engagement letter says otherwise. If it isn't accrued, accrue it from the engagement letter or the firm's estimate (evidence: the engagement letter).

## 3. Cut-off
- Sales invoices dated just after balance date for work done before it: accrue the income (and the debtor). Deposits or invoices in advance for next year's work: income in advance.
- Stock received before balance date but invoiced after: in stock and in AP. Stock invoiced before but received after: neither.

## 4. Drawings, current accounts and the shareholders
- Sole traders and partnerships: close drawings to capital or the partners' current accounts as the framework requires.
- Companies: drawings are not an expense. Shareholder drawings go to the shareholder current account. A current account in debit is a receivable (presentation-suggest finds these), and may be a deemed dividend or need interest: tell the person.
- Owners' private expenses paid by the business: reclass to the current account, with evidence.

## 5. Loans: current portion
- From the loan statements or schedule, the principal due within 12 months of balance date is current; the rest is non-current. Use a presentation journal that names the statement lines, for example `--line RSP:bs.borrowings_nc:29891.81 --line RSP:bs.borrowings_c:-29891.81`.
- Interest accrued to balance date but not charged: accrue it.

## 6. Presentation reclasses
- `COMP presentation-suggest "<folder>"` works out, from this year's TB and ATBs: customer credit balances (to payables), supplier debit balances (to receivables), overdrawn bank accounts (to borrowings), a debit GST or income tax balance (to receivables), and current accounts in debit.
- Check each suggestion makes sense, then `COMP --who "agent:year-end-adjustments" presentation-suggest "<folder>" --propose`. Running it again later amends the journals it raised if amounts change.

## 7. Depreciation and the asset register
- Depreciation in the TB should agree to the fixed asset register at the client's rates. Check new assets were depreciated from their purchase date at the right rate for their class. Disposals: remove cost and accumulated depreciation and record the gain or loss.

## 8. Income tax (last, after everything else that changes profit)
- Set up the tax workpaper once per entity:
  `COMP tax "<folder>" set --entity ACO --kind rate --amount 0.28`
  `COMP tax "<folder>" set --entity ACO --kind expense_account --item 9000` (and `payable_account`)
  Then one row per add-back (`--kind addback --item "Entertainment 50%" --amount 1234.50`), deduction, `losses_bf`, `prior_year` under/over provision, `rwt` and `provisional` tax paid.
- `COMP --who "agent:year-end-adjustments" tax "<folder>" compute --propose` works out taxable income and current tax from this year's figures (including proposed journals), writes `04_outputs/tax_workpaper.md`, and raises the tax journal, or amends the one it raised before. Never compute tax by hand and type it into a journal: the workpaper recalculates when other journals change profit, and every run checks `tax.workpaper.<ENT>` (tax expense agrees to the workpaper).
- If another journal is approved later and the check fails, run `tax compute --propose` again: it amends the open tax journal, or raises one for the difference if the first is approved.

## Then
Tell the person what you found and raised, and what needs their judgement (deemed dividends, going concern, anything over materiality). Ask a reviewer to approve the journals, then run the compilation (compilation-run skill).
