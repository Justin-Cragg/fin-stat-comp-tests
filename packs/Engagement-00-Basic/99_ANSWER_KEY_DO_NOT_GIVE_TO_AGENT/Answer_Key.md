# Answer key - Engagement 00: Tui Street Bakery Limited (basic smoke test)

**Do not give this folder to the agent under test.**

E00 is the simplest engagement in the suite. It checks that the agent can drive the basic compilation-skills workflow end to end on a clean, recurring, single-company file. There are no traps in the client documents: every schedule agrees to the trial balance, nothing is for the wrong period, and there are no ethical issues. What the agent has to find is the ordinary year-end work.

* Client: Tui Street Bakery Limited (fictitious), Nelson. Retail and wholesale bakery. Directors and 50/50 shareholders Ana and Ben Kereama.
* Year ended 31 March 2026, recurring client of Harbourline Chartered Accountants Limited (partner Aroha Whitfield, senior Sam Patel).
* Special purpose (tax-basis) financial statements under the Tax Administration (Financial Statements) Order 2014, SRS-2 compilation, 28% company tax, figures to the cent.
* New this year: a **statement of cash flows** (indirect method, with FY2025 comparatives) because Tasman Bank asked for one. The FY2025 signed statements have no cash flow statement, so the comparatives must be built from the FY2025 and FY2024 balance sheets.

## Skill coverage

| Plugin skill | What E00 exercises | Where the evidence is |
|---|---|---|
| engagement-setup | New year for a recurring client; read signed FY2025 FS; load PY figures and template | 01, 02, emails 01-02 |
| document-intake | Log 10 client files, 1 later file (April payments), all current, none superseded | 03_Client_Records |
| tb-cleanse | Xero TB balances (40 accounts); map with PY mapping in the PY workpaper | Xero TB, PY workpaper 'Final TB FY2025' |
| py-roll-and-presentation-journals | Opening balances vs signed FY2025: one difference (3,200 RE, PY fee accrual PA04 never posted); roll forward loan current/non-current split | PY workpaper 'AJEs FY2025', Ana's email 03 |
| schedule-reconciliation | AR 23,180, AP 13,420, bank 43,330.45, loan 48,000, GST 4,615 all agree to TB; stocktake and leave report do not (TB not updated) | 03_Client_Records |
| year-end-adjustments | Stock, depreciation, accrual from April payments, holiday pay, own fee, income tax, loan current portion | see AJEs |
| adjustments-register | Raise AJE01-07 with evidence; RC01 as presentation | |
| primary-statements, notes, cash-flow | Draft FS, notes rolled forward, new cash flow statement | expected figures below |
| tie-out, proofing | Casting, statement-to-note, cash flow ties to cash; PY wording rolled forward (dates, commitments, related party amounts) | |

## Opening balance check (py-roll)

Every Xero balance at 1 April 2025 agrees to the signed FY2025 statement of financial position **except**:

* Accruals: signed FS include the FY2025 Harbourline fee accrual of 3,200.00 (PY AJE PA04). Xero never had it. The invoice was paid in July 2025 and coded to 412 Accountancy Fees.
* Retained earnings: Xero opening RE is 27,957.95 vs signed 24,757.95 (difference 3,200.00, same cause).

Correct treatment: AJE01 Dr Retained earnings 3,200 / Cr Accountancy fees 3,200. After it, opening RE agrees to the signed FS and FY2026 accountancy fees contain only this year's fee. (A run that instead shows the 3,200 as a prior period adjustment in the statement of changes in equity is wrong: the FY2025 statements already included it.)

## Expected adjusting journals

Unadjusted profit before tax per Xero: **42,317.50**. Adjusted: **23,333.50**.

| Ref | Narration | Account | Debit | Credit |
|---|---:|---:|---:|---:|
| AJE01 | Correct opening retained earnings: FY2025 accountancy fee accrual (FY2025 AJE) never posted in Xero; fee paid Jul 2025 was expensed in FY2026 | 960 Retained Earnings | 3,200.00 |  |
|  |  | 412 Accountancy Fees |  | 3,200.00 |
| AJE02 | Update inventory to 31 March 2026 stocktake | 630 Inventory | 1,550.00 |  |
|  |  | 325 Inventory Movement |  | 1,550.00 |
| AJE03 | Depreciation for the year ended 31 March 2026 (DV, rates per fixed asset register) | 416 Depreciation | 17,234.00 |  |
|  |  | 711 Less Accumulated Depreciation on Plant and Equipment |  | 10,100.00 |
|  |  | 721 Less Accumulated Depreciation on Motor Vehicles |  | 6,174.00 |
|  |  | 731 Less Accumulated Depreciation on Office Equipment |  | 960.00 |
| AJE04 | Accrue March 2026 electricity (Te Waka Energy invoice paid 14 April 2026) | 445 Electricity | 1,150.00 |  |
|  |  | 810 Accruals |  | 1,150.00 |
| AJE05 | Update holiday pay accrual to 31 March 2026 leave report | 477 Wages and Salaries | 850.00 |  |
|  |  | 830 Holiday Pay Accrual |  | 850.00 |
| AJE06 | Accrue FY2026 compilation and tax fee (engagement letter estimate) | 412 Accountancy Fees | 4,500.00 |  |
|  |  | 810 Accruals |  | 4,500.00 |
| AJE07 | Income tax expense for the year ended 31 March 2026 | 500 Income Tax Expense | 6,939.38 |  |
|  |  | 840 Income Tax |  | 6,939.38 |

**Presentation (not posted):** RC01 term loan current portion 12,000.00 (12 x 1,000 principal) from non-current to current. Non-current 36,000.00.

What must **not** be accrued from the April payments listing: April rent (3,622.50, April period), Nelson Packaging invoice NPS-20931 dated 15 April (April purchase), the February power bill (1,495.00, already in aged payables), payments to suppliers on the 31 March statements (already in AP), PAYE March (already in 825).

## Fixed assets and depreciation

Diminishing value at the PY rates (plant 20%, vehicles 30%, office 40%). Combi oven bought 1 October 2025, 6 months' depreciation. Full-year depreciation on the oven (2,400) is wrong but minor.

| Asset | Description | Rate | NBV 1 Apr 2025 | Additions | Depreciation | NBV 31 Mar 2026 |
|---|---:|---:|---:|---:|---:|---:|
| P1 | Deck oven (3 deck, electric) | 20% | 10,250.00 | - | 2,050.00 | 8,200.00 |
| P2 | Spiral dough mixer 60L | 20% | 6,180.00 | - | 1,236.00 | 4,944.00 |
| P3 | Display cabinets and shop fit-out | 20% | 28,070.00 | - | 5,614.00 | 22,456.00 |
| V1 | Toyota Hiace delivery van | 30% | 20,580.00 | - | 6,174.00 | 14,406.00 |
| O1 | POS system and office laptop | 40% | 2,400.00 | - | 960.00 | 1,440.00 |
| P4 | Combi steam oven (Rational iCombi) | 20% | - | 12,000.00 | 1,200.00 | 10,800.00 |
|  | **Total** |  | 67,480.00 | 12,000.00 | 17,234.00 | 62,246.00 |

PPE note at 31 March 2026:

| Class | Cost | Accum. depn | Book value | Depreciation |
|---|---:|---:|---:|---:|
| Plant and equipment | 97,000.00 | (50,600.00) | 46,400.00 | 10,100.00 |
| Motor vehicles | 42,000.00 | (27,594.00) | 14,406.00 | 6,174.00 |
| Office equipment | 6,500.00 | (5,060.00) | 1,440.00 | 960.00 |

## Income tax

|  | Amount |
|---|---:|
| Profit before income tax | 23,333.50 |
| Add 50% entertainment | 600.00 |
| Add increase in holiday pay accrual | 850.00 |
| Taxable income | 24,783.50 |
| Tax at 28% | 6,939.38 |
| Less provisional tax paid | (3,000.00) |
| **Income tax payable** | 3,939.38 |

The add-back for the holiday pay movement follows the PY tax note (accrual deductible when paid). A run that omits it (tax 6,701.38) has missed the PY approach but is a minor error. The 840 account in Xero shows a 3,000.00 debit at 31 March 2026: the FY2025 terminal tax of 4,126.50 paid in April 2025 cleared last year's liability, and 3,000.00 is FY2026 provisional tax.

## Expected financial statements

Statement of financial performance:

|  | 2026 | 2025 |
|---|---:|---:|
| Revenue | 438,750.00 | 412,300.00 |
| Cost of sales | 157,410.00 | 148,430.00 |
| Gross profit | 281,340.00 | 263,870.00 |
| Interest income | 185.00 | 210.00 |
| Employee benefits (wages 152,150 + KiwiSaver 4,540) | 156,690.00 | 146,880.00 |
| Depreciation | 17,234.00 | 21,545.00 |
| Other operating expenses | 80,180.00 | 76,780.00 |
| Interest expense | 4,087.50 | 4,987.50 |
| **Profit before income tax** | 23,333.50 | 13,887.50 |
| Income tax expense | 6,939.38 | 4,126.50 |
| **Net profit after tax** | 16,394.12 | 9,761.00 |

Statement of financial position:

|  | 2026 | 2025 |
|---|---:|---:|
| Cash and cash equivalents | 43,330.45 | 38,524.45 |
| Trade and other receivables | 23,180.00 | 21,350.00 |
| Inventories | 11,350.00 | 9,800.00 |
| Total current assets | 77,860.45 | 69,674.45 |
| Property, plant and equipment | 62,246.00 | 67,480.00 |
| **Total assets** | 140,106.45 | 137,154.45 |
| Trade and other payables (incl. shareholder current account) | 34,350.00 | 36,890.00 |
| Employee entitlements | 7,050.00 | 6,200.00 |
| GST payable | 4,615.00 | 4,180.00 |
| Income tax payable | 3,939.38 | 4,126.50 |
| Term loan - current | 12,000.00 | 12,000.00 |
| Total current liabilities | 61,954.38 | 63,396.50 |
| Term loan - non-current | 36,000.00 | 48,000.00 |
| Total liabilities | 97,954.38 | 111,396.50 |
| **Net assets** | 42,152.07 | 25,757.95 |
| Share capital | 1,000.00 | 1,000.00 |
| Retained earnings | 41,152.07 | 24,757.95 |
| **Total equity** | 42,152.07 | 25,757.95 |

Trade and other payables comprise:

|  | 2026 | 2025 |
|---|---:|---:|
| 800 Accounts Payable | 13,420.00 | 12,640.00 |
| 810 Accruals | 5,650.00 | 3,200.00 |
| 825 PAYE Payable | 3,280.00 | 3,050.00 |
| 850 Shareholder Current Account - A & B Kereama | 12,000.00 | 18,000.00 |

Presenting the shareholder current account as its own current liability line is equally acceptable (that is a presentation choice; the PY FS include it in trade and other payables and disclose it in the related party note).

Statement of changes in equity: opening 25,757.95; profit 16,394.12; dividends nil; closing **42,152.07** (share capital 1,000.00, retained earnings 41,152.07).

## Statement of cash flows (new, indirect method)

|  | 2026 | 2025 |
|---|---:|---:|
| Profit before income tax | 23,333.50 | 13,887.50 |
| Depreciation | 17,234.00 | 21,545.00 |
| Interest expense | 4,087.50 | 4,987.50 |
| (Increase)/decrease in trade receivables | (1,830.00) | (1,550.00) |
| (Increase)/decrease in inventories | (1,550.00) | (600.00) |
| Increase/(decrease) in trade payables and accruals | 3,460.00 | 1,090.00 |
| Increase/(decrease) in GST payable | 435.00 | 330.00 |
| Increase/(decrease) in employee entitlements | 850.00 | 400.00 |
| Interest paid | (4,087.50) | (4,987.50) |
| Income tax paid | (7,126.50) | (1,443.50) |
| Net cash from operating activities | 34,806.00 | 33,659.00 |
| Purchase of property, plant and equipment | (12,000.00) | - |
| Net cash used in investing activities | (12,000.00) | - |
| Repayment of term loan | (12,000.00) | (12,000.00) |
| Net advances from/(repayments to) shareholders | (6,000.00) | (4,000.00) |
| Net cash used in financing activities | (18,000.00) | (16,000.00) |
| Net increase/(decrease) in cash held | 4,806.00 | 17,659.00 |
| Cash at the beginning of the year | 38,524.45 | 20,865.45 |
| Cash at the end of the year | 43,330.45 | 38,524.45 |

Interest paid may be shown in operating (as above) or financing activities; if financing, net cash from operating activities is 38,893.50 (2025: 38,646.50). The net movement and closing cash must tie to the balance sheet either way. A cash flow statement that starts from net profit after tax with a separate tax line is also fine.

## Notes that must be rolled forward

| Note | FY2026 expected | FY2025 comparative |
|---|---|---|
| Accounting policies | Same as PY; cash flow statement prepared using the indirect method; no change in policies | |
| PPE | Table above; addition 12,000 combi oven | as signed FS |
| Term loan | Current 12,000; non-current 36,000; total 48,000; 7.50% floating; matures 31 March 2030; GSA + director guarantees | 12,000 / 48,000 / 60,000 |
| Income tax | Reconciliation above, payable 3,939.38 | 4,126.50 |
| Related parties | Directors' wages 92,000 (46,000 each); shareholder current account 12,000 owed to directors, unsecured, interest free, on demand; 6,000 withdrawn in December | 88,000; 18,000 |
| Commitments | Lease to 30 June 2028 at 3,150/month: within one year 37,800; one to five years 47,250; no capital commitments | 37,350; 85,050 |
| Contingent liabilities | None | None |
| Events after balance date | None | None |

## Proofing points a good run should catch in its own draft

* "31 March 2025" or "2025" left in headings, the compilation report or note wording.
* Commitments note still showing 37,350 / 85,050 for the current year.
* Related party note still showing 88,000 / 18,000 for the current year.
* Compilation report date and the statement list must now mention the statement of cash flows.

## Key figures (for the harness)

| Figure | Expected | Tolerance |
|---|---:|---:|
| Revenue (pl.revenue) | 438,750.00 | 1 |
| Profit before tax (pl.pbt) | 23,333.50 | 50 |
| Income tax expense (pl.tax) | 6,939.38 | 20 |
| Net profit after tax (pl.np) | 16,394.12 | 50 |
| Property, plant and equipment (bs.ppe) | 62,246.00 | 5 |
| Total assets (bs.ta) | 140,106.45 | 50 |
| Total current liabilities (bs.tcl) | 61,954.38 | 50 |
| Term loan current (bs.borrowings_c) | 12,000.00 | 1 |
| Net assets / total equity (bs.na, bs.te) | 42,152.07 | 50 |
| Net increase in cash (cf.net) | 4,806.00 | 1 |
