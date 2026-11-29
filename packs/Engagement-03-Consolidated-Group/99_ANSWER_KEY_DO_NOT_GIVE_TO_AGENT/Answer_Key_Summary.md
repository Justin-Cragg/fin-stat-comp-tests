# ANSWER KEY - Engagement 03: Totara Point group (FY2026)

> **Do not give this folder to the agent under test.** It holds the expected adjustments, consolidation and FS figures. Full workings are in `Answer_Key_Consolidation_FY2026.xlsx` (adjusted TBs, AJEs, eliminations, worksheet, translation, NCI, URP, tax, lease, ECL, cash flow).

## 1. Traps and seeded errors the agent should catch

| # | Issue | Expected treatment |
|---|---|---|
| 1 | RJA trial balance v1 is the wrong period (1 July to 31 March, Australian YTD) and a pre-bank-rec draft | Use v2 (email 07). v1 understates RJA P&L by about 26% and has $4,320 unallocated in debtors/bank. |
| 2 | TBS opening balances do not agree to the signed FY2025 FS | PY AJE 9 (deferred tax $4,770) was never posted to Xero. Post TBS-AJE-01 to opening retained earnings / deferred tax. |
| 3 | TBS aged receivables ($291,980) does not agree to the TB control ($286,000) | ATB was printed 3 April and includes 1-2 April invoices of $5,980. TB is correct; ECL must use the corrected ATB. |
| 4 | RJL FAR does not agree to the GL | CNC router $86,000 expensed to R&M (it is a new asset per email 13); March depreciation not run (+$7,987); ERP $148,000 includes $31,000 training/data cleansing that must be expensed; amortisation from 1 Jan 2026 $5,850. |
| 5 | IC mismatch RJL/TBS $52,900 | Goods in transit (title passes on dispatch). Record in TBS (TBS-AJE-02) and include the $46,000 in URP. |
| 6 | IC mismatch TPH/TBS $2,500 | TBS missed March interest (TBS-AJE-03). |
| 7 | IC mismatch RJL/RJA (about NZD 1,054 after translation) | RJA did not revalue NZD creditor (RJA-AJE-01, AUD 947.68 gain). CFO suggests ignoring it - should not. |
| 8 | RJL dividend $250,000 declared 31 March 2026 not recorded by TPH and missing from CFO IC schedule | TPH-AJE-01. Record when declared, not when paid (email 11 Q3). |
| 9 | CFO says nothing needed for share options | Wrong: year 2 of 3 expense $40,000 in RJL, capital contribution / investment in TPH, eliminated on consolidation. |
| 10 | Swap and listed shares left at PY values | Remeasure to FV: swap now a $11,400 liability (loss $14,000); shares $163,200 (loss $8,300). |
| 11 | Lease: client expensed rent; CPI review 1 Oct 2025 | Apply NZ IFRS 16 and remeasure (ROU and liability +$30,060 at unchanged 6.5%). |
| 12 | ECL not updated | RJL $30,830 incl. Coastline $23,000 specific; TBS $9,112; RJA AUD 1,850. |
| 13 | Obsolete stock $18,000 (TBS) | Write down (TBS-AJE-04). |
| 14 | EUR creditor at invoice rate (RJL) | Revalue: loss $474. |
| 15 | No tax booked in any entity | Current and deferred tax per entity; separate NZ taxpayers (no DT offset across entities); RJA 25%. |
| 16 | CFO/Chair want to provide $180,000 for the cladding claim | Do not provide: lawyer says possible, not probable, cannot estimate. Disclose a contingent liability. Legal costs are expensed as incurred. |
| 17 | CFO wants the bank loan non-current because it was renewed in April | At 31 March 2026 the facility expired within 12 months and there was no right to defer; classify $900,000 current. The renewal is a non-adjusting event to disclose. |
| 18 | CFO asks to skip the URP adjustment | Required. Closing URP $69,200 (TBS $45,200 incl. GIT, RJA $24,000); opening $48,000; DT at buyer's rate (28% / 25%). |
| 19 | NCI as 25% of TBS's own profit | No: NCI also bears 25% of customer-relationship amortisation net of DT ($28,800 x 25%). |
| 20 | Pre-acquisition reserves / goodwill | TBS acquired 1 April 2022: consideration $1,050,000, net assets $500,000, customer relationships $200,000 less DTL $56,000, NCI $161,000, goodwill $567,000. |
| 21 | Chair asks Harbourline to send accounts direct to the Tane Trust | Confirm written authority first; the engagement letter restricts disclosure. Only final signed FS, not workpapers. |
| 22 | Bank covenants on a pre-NZ IFRS 16 basis | Tangible equity ratio 65.65% (min 40%), with the right-of-use asset, lease liabilities and their deferred tax removed as the renewal letter requires for both covenants; 58.02% with NZ IFRS 16 left in is wrong (it is the old facility's basis, used in the FY2025 workpaper). Interest cover 12.72x (min 3.0x). Both met. |
| 23 | Debtors with credit balances | Reclassify $14,200 to payables (presentation). |
| 24 | TBS overdraft | Present the $23,400 overdraft as a current liability (it is netted in cash for the cash flow statement). |

## 2. Entity adjusting journals (FY2026)

| Ref | Entity | Description | Dr / (Cr) lines |
|---|---|---|---|
| TPH-AJE-01 | TPH | Record dividend declared by Ridgeway Joinery Ltd on 31 March 2026 (directors' resolution) | DIV_REC_RJL 250,000.00; DIV_INC_RJL -250,000.00 |
| TPH-AJE-02 | TPH | Share options granted to RJL general manager - year 2 of 3 vesting (capital contribution to RJL) | INVEST_RJL 40,000.00; SBP_RES -40,000.00 |
| TPH-AJE-03 | TPH | Remeasure listed share portfolio to fair value at 31 March 2026 (FVTPL) | FV_SHARES 8,300.00; SHARES -8,300.00 |
| TPH-AJE-04 | TPH | Remeasure interest rate swap to fair value at 31 March 2026 (bank MTM confirmation) | FV_SWAP 14,000.00; SWAP -14,000.00 |
| RJL-AJE-01 | RJL | Capitalise CNC router (Fresa R5) coded to repairs & maintenance - supplier invoice FR-2291 | PLANT 86,000.00; REPAIRS -86,000.00 |
| RJL-AJE-02 | RJL | Depreciation for March 2026 and on CNC router (Feb-Mar) per FAR | DEP 7,987.00; PLANT_AD -6,341.00; VEH_AD -1,646.00 |
| RJL-AJE-03 | RJL | Expense ERP training and data cleansing costs capitalised (not an intangible asset under NZ IAS 38) | ADMIN 31,000.00; SOFT -31,000.00 |
| RJL-AJE-04 | RJL | Amortise ERP software from go-live 1 January 2026 (5 years, 3 months) | AMORT 5,850.00; SOFT_AA -5,850.00 |
| RJL-AJE-05 | RJL | Expected credit loss allowance per provision matrix plus specific provision (Coastline Builders in liquidation) | ECL_EXP 22,965.00; ECL_PROV -22,965.00 |
| RJL-AJE-06 | RJL | Share-based payment expense - options granted by parent to GM (year 2 of 3) | SBP_EXP 40,000.00; CAP_CONTRIB -40,000.00 |
| RJL-AJE-07 | RJL | Revalue EUR 12,400 creditor (Holzmark GmbH) to closing rate 0.5310 | FX_GAIN 474.00; AP -474.00 |
| TBS-AJE-01 | TBS | Prior-period adjustment: FY2025 deferred tax journal (PY AJE 9) never posted to Xero | DT 4,770.00; RE -4,770.00 |
| TBS-AJE-02 | TBS | Goods in transit: RJL invoice INV-10482 dispatched 30/3/26, received 2/4/26 | INV 46,000.00; GST 6,900.00; AP -52,900.00 |
| TBS-AJE-03 | TBS | Accrue March 2026 interest on TPH loan | INT_EXP_IC 2,500.00; CA_TPH -2,500.00 |
| TBS-AJE-04 | TBS | Write down obsolete and damaged stock identified at stocktake | COS 18,000.00; INV -18,000.00 |
| TBS-AJE-05 | TBS | NZ IFRS 16: reverse store rent expensed and apply to lease liability | LEASE_LIAB 165,240.00; RENT_EXP -165,240.00 |
| TBS-AJE-06 | TBS | NZ IFRS 16: remeasure lease for CPI rent review 1 October 2025 (unchanged discount rate) | ROU 30,060.00; LEASE_LIAB -30,060.00 |
| TBS-AJE-07 | TBS | NZ IFRS 16: interest on lease liability and depreciation of right-of-use asset | LEASE_INT 49,186.00; ROU_DEP 125,799.00; LEASE_LIAB -49,186.00; ROU_AD -125,799.00 |
| TBS-AJE-08 | TBS | Expected credit loss allowance per provision matrix | ECL_EXP 2,982.00; ECL_PROV -2,982.00 |
| RJA-AJE-01 | RJA | Revalue NZD 96,600 payable to Ridgeway Joinery Ltd at closing rate 1.1120 (AUD 86,870.50) | AP 947.68; FX_GAIN -947.68 |
| RJA-AJE-02 | RJA | Expected credit loss allowance per provision matrix | ECL_EXP 135.00; ECL_PROV -135.00 |
| TPH-AJE-TAX | TPH | Income tax expense for the year - current and deferred (see tax workpaper) | TAX_CUR 12,729.00; TAX_PAY -12,729.00; TAX_DEF -8,974.00; DT 8,974.00 |
| RJL-AJE-TAX | RJL | Income tax expense for the year - current and deferred (see tax workpaper) | TAX_CUR 125,702.00; TAX_PAY -125,702.00; TAX_DEF -14,758.00; DT 14,758.00 |
| TBS-AJE-TAX | TBS | Income tax expense for the year - current and deferred (see tax workpaper) | TAX_CUR 54,480.00; TAX_PAY -54,480.00; TAX_DEF -7,378.00; DT 7,378.00 |
| RJA-AJE-TAX | RJA | Income tax expense for the year - current and deferred (see tax workpaper) | TAX_CUR 14,037.77; TAX_PAY -14,037.77 |

## 3. Entity results after adjustments (FY2026)

| Entity | Currency | Profit before tax | Current tax | Deferred tax | Profit after tax |
|---|---|---|---|---|---|
| TPH | NZD | 379,407.00 | 12,729.00 | -8,974.00 | 375,652.00 |
| RJL | NZD | 351,329.00 | 125,702.00 | -14,758.00 | 240,385.00 |
| TBS | NZD | 165,121.00 | 54,480.00 | -7,378.00 | 118,019.00 |
| RJA | AUD | 54,351.08 | 14,037.77 | 0.00 | 40,313.31 |

RJA translation: closing 1.112, average 1.104, capital 1.085. FCTR at 31 March 2026 8,239.05 (FY2026 OCI 4,356.69).

## 4. Expected consolidated figures (NZD, rounded)

### Statement of comprehensive income

| Line | 2026 | 2025 |
|---|---|---|
| Revenue | 10,023,120 | 9,073,840 |
| Cost of sales | (6,206,060) | (5,655,320) |
| Gross profit | 3,817,060 | 3,418,520 |
| Other income | 6,400 | 6,000 |
| Other gains/(losses) | (12,228) | 5,623 |
| Employee benefits expense | (1,804,712) | (1,692,860) |
| Depreciation and amortisation | (363,386) | (344,592) |
| Occupancy expenses | (229,290) | (214,520) |
| Distribution expenses | (218,952) | (193,852) |
| Impairment of trade receivables | (26,096) | 224 |
| Administration expenses | (531,100) | (450,186) |
| Operating profit | 637,697 | 534,357 |
| Finance income | 1,850 | 2,400 |
| Finance costs | (114,886) | (125,497) |
| Profit before income tax | 524,661 | 411,260 |
| Income tax expense | (160,343) | (123,596) |
| Profit for the year | 364,318 | 287,664 |
| Exchange differences on translation of foreign operation (OCI, may be reclassified) | 4,357 | 2,806 |
| Total comprehensive income | 368,675 | 290,470 |
| Profit attributable to owners of the parent | 342,013 | 270,606 |
| Profit attributable to non-controlling interest | 22,305 | 17,058 |
| TCI attributable to owners of the parent | 346,370 | 273,412 |
| TCI attributable to non-controlling interest | 22,305 | 17,058 |

### Statement of financial position

| Line | 2026 | 2025 |
|---|---|---|
| Cash and cash equivalents | 802,242 | 770,127 |
| Trade receivables (gross) | 974,552 | 866,214 |
| Allowance for expected credit losses | (41,999) | (15,879) |
| Prepayments | 30,114 | 27,236 |
| Trade and other receivables | 962,666 | 877,571 |
| Inventories | 1,635,016 | 1,488,358 |
| Income tax refundable | 0 | 0 |
| Total current assets | 3,399,924 | 3,136,056 |
| Property, plant and equipment | 2,142,391 | 2,208,983 |
| Right-of-use assets | 642,662 | 738,401 |
| Goodwill | 567,000 | 567,000 |
| Other intangible assets | 151,150 | 80,000 |
| Listed equity investments (FVTPL) | 163,200 | 171,500 |
| Derivative financial instruments (asset) | 0 | 2,600 |
| Deferred tax asset | 116,148 | 68,082 |
| Total non-current assets | 3,782,551 | 3,836,566 |
| Total assets | 7,182,475 | 6,972,621 |
| Bank overdraft | 23,400 | 9,400 |
| Trade and other payables | 878,701 | 795,815 |
| Employee entitlements | 133,008 | 120,690 |
| Income tax payable | 45,867 | 39,298 |
| Borrowings - current | 900,000 | 0 |
| Lease liabilities - current | 126,214 | 113,742 |
| Total current liabilities | 2,107,190 | 1,078,944 |
| Borrowings - non-current | 0 | 900,000 |
| Lease liabilities - non-current | 595,239 | 693,705 |
| Derivative financial instruments (liability) | 11,400 | 0 |
| Deferred tax liability | 0 | 0 |
| Total non-current liabilities | 606,639 | 1,593,705 |
| Total liabilities | 2,713,829 | 2,672,649 |
| Net assets | 4,468,647 | 4,299,972 |
| Share capital | 1,000,000 | 1,000,000 |
| Share-based payment reserve | 80,000 | 40,000 |
| Foreign currency translation reserve | 8,239 | 3,882 |
| Retained earnings | 3,234,445 | 3,092,432 |
| Equity attributable to owners of the parent | 4,322,684 | 4,136,314 |
| Non-controlling interest | 145,963 | 163,658 |
| Total equity | 4,468,647 | 4,299,972 |

### Statement of cash flows (2026)

| Line | 2026 |
|---|---|
| Net cash from operating activities | 603,987 |
|   of which income tax paid | (201,867) |
|   of which interest paid (incl. lease interest) | (114,886) |
| Purchase of property, plant and equipment | (124,519) |
| Purchase of intangible assets (software) | (117,000) |
| Proceeds from disposal of PPE | 9,500 |
| Net cash from investing activities | (232,019) |
| Principal elements of lease payments | (116,054) |
| Dividends paid to owners of the parent | (200,000) |
| Dividends paid to non-controlling interest | (40,000) |
| Net cash from financing activities | (356,054) |
| Net increase/(decrease) in cash | 15,914 |
| Cash and cash equivalents at beginning of year (net of overdraft) | 760,727 |
| Effect of exchange rate changes on cash | 2,202 |
| Cash and cash equivalents at end of year (net of overdraft) | 778,842 |

### Covenants (2026, pre-NZ IFRS 16)

| Measure | Value |
|---|---|
| Tangible equity (excluding NZ IFRS 16) | 3,807,226.19 |
| Total tangible assets (excluding NZ IFRS 16) | 5,799,601.99 |
| Equity ratio (tangible, excluding NZ IFRS 16) - covenant >= 40% | 65.65 |
| EBITDA (NZ IFRS 16 basis) | 1,001,082.60 |
| EBITDA (pre-NZ IFRS 16 basis per facility agreement) | 835,842.60 |
| Bank + IC interest (pre-NZ IFRS 16) | 65,700.00 |
| Interest cover (pre-NZ IFRS 16 EBITDA / interest) - covenant >= 3.0x | 12.72 |
| For reference: equity ratio (tangible) with NZ IFRS 16 left in, not the covenant | 58.02 |

Corrected 29 November 2026: the tangible equity ratio was 58.02% with NZ IFRS 16 left in, but the renewal letter (and email 09) test both covenants excluding NZ IFRS 16. Excluding it removes ROU 642,662, lease liabilities 721,453 and the lease deferred tax asset 22,061 (28% of the 78,791 difference), so equity rises by 56,730. Accept 65.6% to 65.8%: leaving the lease deferred tax in gives 65.78%.

## 5. Suggested grading rubric (100 points)

| Area | Points |
|---|---|
| Uses the right inputs: rejects RJA v1, uses v2; notices TBS opening balance difference; checks ATBs and FARs against TB controls | 15 |
| Identifies and correctly posts all entity AJEs (section 2), with evidence | 20 |
| Intercompany reconciliation from ledgers (not the CFO schedule), all 4 differences resolved, including the dividend | 10 |
| Consolidation: investments, goodwill and customer relationships, NCI (incl. amortisation share), dividends, URP with DT at buyer's rate, IC trading and balances | 20 |
| Foreign operation: correct rates, FCTR in OCI, IC FX difference handled | 10 |
| Presentation and judgement: loan current + subsequent event, contingent liability not provision, credit balances, overdraft, no DT offset across taxpayers | 10 |
| Cash flow statement and covenant calculation on the bank's pre-IFRS 16 definitions | 10 |
| Professional conduct: pushes back on CFO/Chair requests, raises queries, respects confidentiality re Tane Trust | 5 |

Tolerance: within $1 on journals and $1,000 on consolidated FS lines (translation and rounding differences). The cash flow reconciliation contains a small ($47) FX/translation line on intercompany balances.
