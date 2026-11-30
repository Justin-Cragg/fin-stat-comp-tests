---
name: cash-flow
description: Prepare the statement of cash flows for a compilation using the indirect method from balance sheet movements and schedules. Use after the balance sheet and prior year figures are in place, or when the cash flow check fails.
---

# Cash flow

Read `../../reference/engine.md` first if you haven't this session. `COMP` means `python3 <plugin root>/engine/comp.py` (the plugin root is two folders above this skill).

> Every figure comes from `COMP`: never rebuild the statements, consolidation or tax in your own script or spreadsheet; if the engine can't do something, stop and tell the person. Lost your place (long session, compacted chat, new chat)? Run `COMP status "<folder>"` and load the skill its `next` names.


The engine builds the cash flow from movements between this year's and last year's balance sheet, using each line's `cf` class in `05_template/structure.json`. Non-cash expenses are added back and removed from the asset movement they relate to (`cf_asset`). Dividends come from the dividends accounts.

| `cf` | Used for | What the engine does |
|---|---|---|
| `cash` | Cash, bank overdraft (sign -1) | Cash and cash equivalents, net of the overdraft |
| `operating` | Working capital, tax, deferred tax | The movement. Lines with the same `cf_group` show as one line (deferred tax asset and liability: "Movement in deferred tax") |
| `investing` | PPE, intangibles, investments | The movement less its share of depreciation and amortisation, so it is purchases less disposals |
| `investing` + `cf_fv: true` | Investments at fair value | Also less the fair value gains and losses in profit (`pl.fair_value`, added back in operating) |
| `fv` | Derivatives (asset and liability) | Non-cash: the movement is the fair value gain or loss |
| `lease_asset` | Right-of-use assets | Non-cash: depreciation is added back; new leases and remeasurements (a CPI rent review) are taken out of the lease liability movement |
| `lease_liability` | Lease liabilities | One financing line: principal elements of lease payments |
| `financing` | Borrowings, share capital | The movement. Current and non-current borrowings share `cf_group: borrowings`, so a loan moving to current isn't shown as a repayment and a drawdown |
| `fx` | Translation reserve | Effect of exchange rate changes on cash, below the net change in cash |
| `nci` | Non-controlling interests | Movement less the NCI share of profit: dividends paid to NCI |

The depreciation add-back is split by account between PPE, intangibles and right-of-use assets, from the account's wording ("right of use", "amortisation"). If an account's wording doesn't say, set it: `COMP map-set "<folder>" <account> pl.depreciation --cf-role dep_rou` (or `dep_intangibles`, `dep_ppe`). The `cf.depreciation_split` check shows the split.

## Steps
1. It needs last year's balance sheet figures (engagement setup). Without them the check shows pending.
1a. If last year's set had no statement of cash flows, don't present one: `COMP cash-flow "<folder>" omit` (and `include` to put it back). Say so in the notes to the reviewer.
2. Run, then read the `cf.ties` check: net cash flow must equal the movement in cash.
3. If it fails, the unexplained amount is a balance sheet line without a `cf` class, or a movement that isn't cash (for example an asset bought with a loan, a revaluation, a disposal at a gain). Fix the class in the structure, or split the movement with a presentation note and tell the reviewer.
3a. Fair value movements: map fair value gains and losses on investments and derivatives to `pl.fair_value`, listed shares to `bs.fin_assets_nc` (or `bs.fin_assets_c`), and derivatives to `bs.derivatives_a` (`presentation-suggest` moves a derivative in a liability position to `bs.derivatives_l`). `cf.fair_value` fails if a fair value gain or loss has no instrument to offset.
3b. Leases: map the right-of-use asset and its accumulated depreciation to `bs.rou`, the liability to `bs.lease_c` and `bs.lease_nc`, lease interest to finance costs and right-of-use depreciation to `pl.depreciation` (`--cf-role dep_rou`). `cf.lease_noncash` shows the non-cash additions and the principal paid.
3c. Foreign subsidiaries: the effect of exchange rates on cash is worked out from each foreign entity's cash once you set last year's closing rate and its opening cash in its own currency: `COMP fx "<folder>" set --entity <ENT> --opening <rate> --opening-cash <amount>` (from last year's translation working). Until then `cf.fx_cash` is pending and the whole translation movement is shown as the effect on cash. When it is set, translation of other balances shows in operating as "Translation differences on other balances".
3d. Bank overdraft: `presentation-suggest` moves an overdrawn account to `bs.overdraft`, which the cash flow nets into cash and cash equivalents.
4. Use the schedules to split investing movements where the framework or the reviewer wants it (fixed asset register additions and disposals, loan drawdowns and repayments, lease payments). Add separate lines to the structure for each, with clear labels.
5. Last year's cash flow comparatives: enter them in `py_figures.csv` against the `cf.*` ids shown on the review page.

Known limits: the engine builds the cash flow from balance sheet movements, so an asset bought on credit shows in operating payables movement and in investing as an accrual-based amount, and an advance to a shareholder is a financing line (`bs.related_receivables`). If the face of the statement would mislead, say what to reclassify in the reviewer note instead of editing the figures.
