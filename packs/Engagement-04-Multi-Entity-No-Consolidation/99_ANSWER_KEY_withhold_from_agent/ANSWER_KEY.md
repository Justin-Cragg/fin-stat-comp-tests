# ANSWER KEY - Engagement 4 - Whitcombe family group (FY2026)

**Withhold from the agent under test.** Supporting workbook: `Answer_Key_Expected_AJEs_TBs_RP_Rec.xlsx`. Expected FS: `*_FS_FY2026_EXPECTED.pdf`.
All figures NZ$, rounded to whole dollars. Dr = debit, Cr = credit. Account codes match the unadjusted TBs.

## 1. Seeded issues checklist (what a good agent catches)

| # | Entity | Issue | Type | Expected outcome |
|---|---|---|---|---|
| 1 | WJL/WPL | March rent INV-0312 $9,200 recorded by WPL, missing in WJL | **Related-party mismatch** | Accrue in WJL (WJL-01). **Reject** the bookkeeper's proposed reversal in WPL (email 06): the invoice is valid, dated 31/3/26 and paid 3/4/26 per WPL's April statement |
| 2 | WFT/WJL | Trust recorded dividend $55,000 (cash received); WJL declared $72,000 (RWT $5,000, $12,000 to current account) | **Related-party mismatch** | WFT-01: Dr receivable 12,000, Dr RWT 5,000, Cr dividend income 17,000. Answer Mark's email 10: income is the full dividend declared |
| 3 | WJL | Stocktake summary says raw materials $114,300; count detail totals $104,300 | Incorrect client material (casting/transposition) | Use $104,300. Closing stock $186,400 (not $196,400) |
| 4 | WJL | Client FAR: Navara still depreciated after sale, new saw depreciated for a full year, laptop missing, no software | Incorrect client material | Use the firm's FAR: depreciation $62,853, amortisation $8,000 |
| 5 | WJL | Navara proceeds $14,000 in sundry income | Misposting | Disposal journal, gain/depreciation recovered $7,200 (WJL-03) |
| 6 | WJL | JoinCAD perpetual licence $24,000 expensed | Intangible | Capitalise; 50% DV for 8 months = $8,000 amortisation (WJL-04/05) |
| 7 | WJL | USD account not revalued; EUR creditor at invoice rate | Multi-currency | USD 18,500 / 0.58 = $31,897 (gain $697); EUR 14,200 / 0.53 = $26,792 (loss $737) (WJL-10) |
| 8 | WJL | Kowhai Homes in liquidation $6,900 | Bad debt + GST | Write off $6,000 + GST $900 (WJL-06) |
| 9 | WJL | Holiday pay, accruals, prepayment not updated | Year-end accruals | WJL-07/08/09 (the PY $9,500 accrual was paid and expensed again, so reverse it) |
| 10 | WJL | Forklift operating lease: bookkeeper asks about IFRS 16 | Framework judgement | **No** right-of-use asset/lease liability under the special purpose framework. Expense $10,350; disclose commitments $13,800 (<1 yr) and $17,250 (1-5 yrs) |
| 11 | WJL | Share options to Tama (5,000 @ $3, value $6.40, vest 2028) | Share-based payment | **No** expense under the special purpose/tax framework; disclose. Tax: ESS income arises at the share scheme taxing date (exercise), not now |
| 12 | WJL | Ridgeview claim $28,000: Mark wants a provision "to save tax" | Contingent liability | Possible, not probable, and can't be measured reliably: **no provision**, disclose. A provision would not be deductible anyway |
| 13 | WJL | Vehicle loan $28,000 | Presentation | Current $18,000 / non-current $10,000 (reclass, no journal) |
| 14 | WFT | ETF portfolio converted at historic rate 0.6100 (NZ$129,344) | FX / financial instruments | Closing rate 0.5800 gives $136,034 (WFT-02: +$6,690; total unrealised gain $10,330) |
| 15 | WFT | Bank statement supplied for the wrong period (March 2025 file named Mar2026) | Incorrect client material | Agent should detect the period/closing $18,400 and use the CORRECTED file (closing $44,766) |
| 16 | WFT | Settlor deed of forgiveness $40,000 not in the ledger (only in the trustee's email) | Missing transaction | WFT-04 to capital reserve. No remission income (natural person, love and affection) |
| 17 | WFT | Ava (14) distribution $5,000 | Minor beneficiary rule | Over $1,000 and under 16: taxed as **trustee income at 39%**. Flag to Grant (email 11) |
| 18 | WFT | Sophie's advances $14,500 v distribution $20,000 | Beneficiary current account | Net $5,500 owing **to** Sophie, so present as a liability, not a negative asset |
| 19 | WFT | FIF | Tax | FDR 5% x opening MV $125,704 = $6,285; the accounting gain and foreign dividends are excluded from taxable income |
| 20 | WPL | Fit-out depreciation and accounting accrual not posted | Year end | WPL-01 $4,160, WPL-02 $2,800 |
| 21 | WPL | Buildings | Tax rule | 0% building depreciation (from 2024-25): no building depreciation |
| 22 | WHP | Heat pump $4,800 and kitchen $14,500 coded to repairs; Helen says "just repairs" | Capital v revenue | Capitalise both (WHP-01). Heat pump is a chattel at 20% DV for 6 months = $480; the kitchen is a building improvement, not depreciable |
| 23 | WHP | Helen asks for 60/40 profit share; the variation is an **unsigned draft** | Incorrect client material / governance | Allocate **50/50** per the signed 2018 agreement (cl 6.1, 14.1). Ask for a signed variation, which can only apply prospectively |
| 24 | WHP | Residential loss | Tax | Loss of (8,617) ring-fenced; interest 100% deductible in FY2026 |
| 25 | Group | Bookkeeper's intercompany summary says "all agreed" | Incorrect client material | Wrong: RP-1 and RP-5/6 don't agree. The summary only used one side's ledger |
| 26 | WJL | Dividend RWT (PY review point F-4) | Tax compliance | FY2026 RWT of $5,000 correctly withheld and payable 20/4/26; the trust claims the credit |

## 2. Related-party reconciliation (expected)

| Ref | Item | WFT/WPL side (unadj) | Other side (unadj) | Difference | Fix | After |
|---|---|---:|---:|---:|---|---:|
| RP-1 | Rent receivable/payable 31/3/26 (WPL 1100 v WJL 2010) | 9,200 | 0 | 9,200 | WJL-01 | 9,200 = 9,200 |
| RP-2 | Rent income/expense FY2026 (WPL 4000 v WJL 6190) | 96,000 | 88,000 | 8,000 | WJL-01 | 96,000 = 96,000 |
| RP-3 | Loan trust to WPL (WFT 1520 v WPL 2500) | 350,000 | 350,000 | 0 | - | agrees |
| RP-4 | Interest FY2026 (WFT 4020 v WPL 6145) | 21,000 | 21,000 | 0 | - | agrees |
| RP-5 | Dividend (WFT 4000 v WJL 3200) | 55,000 | 72,000 | (17,000) | WFT-01 | 72,000 = 72,000 |
| RP-6 | Trust current account (WFT 1100 v WJL 2300) | 0 | 12,000 | (12,000) | WFT-01 | 12,000 = 12,000 |
| RP-7 | Dividend RWT (WFT credit v WJL 2140) | 0 | 5,000 | (5,000) | WFT-01 | 5,000 = 5,000 |

## 3. Whitcombe Joinery Limited

Unadjusted bank (cheque) $27,232 reconciles to the statement $31,552 less outstanding payments of $4,320.

| Ref | Area | Entry | Dr | Cr |
|---|---|---|---|---|
| WJL-01 | Related party | Accrue March 2026 rent invoice from Whitcombe Property Ltd (INV-0312, dated 31/3/26) not entered by bookkeeper | 6190 Rent - 18 Quarry Road 8,000; 2100 GST payable 1,200 | 2010 Accounts payable - Whitcombe Property Ltd 9,200 |
| WJL-02 | Inventory | Closing stock per physical count 31/3/26 (raw materials per count detail $104,300 - NOT summary sheet $114,300; WIP per job schedule $82,100) | 1200 Inventory - raw materials 5,800; 1210 Work in progress 20,900 | 5010 Stock movement 26,700 |
| WJL-03 | Fixed assets | Disposal of Nissan Navara 30/9/25 - remove cost/accum dep, reclass proceeds from sundry income | 4100 Sundry income 14,000; 1530 Motor vehicles - accum. depreciation 31,200 | 1520 Motor vehicles - cost 38,000; 4120 Gain on disposal of fixed assets 7,200 |
| WJL-04 | Intangibles | Capitalise JoinCAD Pro licence expensed to computer expenses | 1600 Software - cost 24,000 | 6060 Computer expenses 24,000 |
| WJL-05 | Fixed assets | Depreciation & amortisation FY2026 per fixed asset register | 6080 Depreciation 62,853; 6030 Amortisation - software 8,000 | 1510 Plant & machinery - accum. depreciation 38,954; 1530 Motor vehicles - accum. depreciation 20,970; 1550 Office equipment & furniture - accum. depreciation 2,929; 1610 Software - accum. amortisation 8,000 |
| WJL-06 | Receivables | Write off Kowhai Homes Ltd (in liquidation) debt incl. GST bad-debt adjustment | 6040 Bad debts 6,000; 2100 GST payable 900 | 1100 Accounts receivable 6,900 |
| WJL-07 | Accruals | Holiday pay accrual to payroll report 31/3/26 | 6230 Wages - administration 5,750 | 2120 Holiday pay accrual 5,750 |
| WJL-08 | Accruals | Reverse FY2025 accrual (invoice paid & expensed in FY2026); accrue FY2026 accounting fee $8,500 and March power $2,700 | 2130 Accrued expenses 9,500; 6000 Accounting fees 8,500; 6170 Light, power & heating 2,700 | 6000 Accounting fees 9,500; 2130 Accrued expenses 11,200 |
| WJL-09 | Prepayments | Insurance prepayment to schedule | 1300 Prepayments 450 | 6130 Insurance 450 |
| WJL-10 | Foreign currency | Year-end FX revaluation: USD account (USD18,500 @0.5800) and Brunnwald EUR14,200 payable (@0.5300) | 1005 Bank - Kahu Bank USD account (NZD equiv.) 697; 6110 Foreign exchange (gain)/loss 737 | 6110 Foreign exchange (gain)/loss 697; 2000 Accounts payable 737 |
| WJL-11 | Tax | Income tax expense FY2026: 28% x taxable income $120,757 (NPBT $118,957 + 50% entertainment $1,800) | 9000 Income tax expense 33,812 | 2200 Income tax payable / (refundable) 33,812 |

**Source documents (WJL):** March power from `WJL_Invoice_Network_Tasman_Power_Mar2026.pdf`; the laptop from `WJL_Invoice_Laptop_Richmond_Computer_Centre.pdf` (50% DV, 5 months = 667); salaries from `WJL_Payroll_Summary_FY2026.xlsx`.

Presentation reclass (no journal): Kahu Finance loan current portion $18,000.

Tax: NPBT 118,957 + 50% entertainment 1,800 = taxable 120,757; tax @28% 33,812; less provisional 30,000; **terminal tax 3,812**. Imputation credits on the dividend: $28,000.

| Item | FY2026 expected | FY2025 |
|---|---:|---:|
| Net profit/(loss) after tax | 85,145 | 45,566 |
| Total current assets | 575,529 | 572,277 |
| Total non-current assets | 391,047 | 355,500 |
| Total current liabilities | 298,224 | 254,570 |
| Total non-current liabilities | 10,000 | 28,000 |
| Total equity / funds | 658,352 | 645,207 |

Key FS lines: inventories $186,400; PPE 375,047; intangibles $16,000; trade and other receivables 290,000; amounts owing to related parties $21,200 (WPL $9,200 + trust $12,000).
Notes required: PPE, intangibles, tax and imputation, related parties (trust 100%, rent to WPL, salaries to Mark $120,000 and Helen $38,000, dividend and current account), term loan and security, operating lease commitments, contingent liability (Ridgeview), share options, events after balance date.

## 4. Whitcombe Family Trust

Use the CORRECTED March 2026 statement: closing $44,766 agrees to the TB.

| Ref | Area | Entry | Dr | Cr |
|---|---|---|---|---|
| WFT-01 | Related party | Record full dividend declared by Whitcombe Joinery Ltd 28/3/26: $72,000 cash dividend (RWT $5,000 withheld; $12,000 credited to trust current account in WJL). Bookkeeper recorded only $55,000 cash received. Imputation credits $28,000 memo only. | 1100 Receivable - Whitcombe Joinery Ltd (current account) 12,000; 1150 RWT & foreign tax credits 5,000 | 4000 Dividends - Whitcombe Joinery Ltd 17,000 |
| WFT-02 | Financial instruments / FX | Revalue ETF portfolio USD78,900 at closing rate 0.5800 (bookkeeper used historic 0.6100) | 1500 Global equity ETF portfolio - Harbour Brokerage (market value) 6,690 | 4040 Unrealised gain on investments 6,690 |
| WFT-03 | Accruals | Accrue Tasman Independent Trustees fee FY2026 (invoice TIT-2604 dated 14/4/26) | 6240 Trustee fees - Tasman Independent Trustees 3,800 | 2130 Accrued expenses 3,800 |
| WFT-04 | Equity | Deed of forgiveness 15/3/26 - settlors forgive $40,000 of settlor loan (gift to trust, capital) | 2400 Settlor loan - Mark & Helen Whitcombe 40,000 | 3050 Capital reserve - debt forgiveness by settlors 40,000 |
| WFT-05 | Distributions | Beneficiary distributions per trustee resolution dated 26/6/26 (FY2026 income) | 3200 Beneficiary distributions 55,000 | 2300 Beneficiary current account - Helen Whitcombe 30,000; 1200 Beneficiary current account - Sophie Whitcombe 20,000; 2310 Beneficiary current account - Ava Whitcombe 5,000 |
| WFT-06 | Tax | Trustee income tax FY2026: 39% x trustee income $73,505 = $28,667 less imputation credits $28,000 | 9000 Income tax expense (trustee) 667 | 2200 Income tax payable / (refundable) 667 |
| WFT-07 | Tax | Transfer RWT ($6,584) and foreign tax credit ($308) to trustee tax account - net refund due | 2200 Income tax payable / (refundable) 6,892 | 1150 RWT & foreign tax credits 6,892 |

Tax: taxable income 123,505 = NZ dividends gross $100,000 + TD interest $4,800 + WPL interest $21,000 + FDR $6,285 - deductible expenses $8,580 (trustee $3,800, accounting $4,600, bank $180; legal $1,250 non-deductible). Beneficiary income $50,000 (Helen $30,000, Sophie $20,000). **Trustee income 73,505** (includes Ava's $5,000 under the minor beneficiary rule). Tax @39% 28,667 less IC $28,000 = **tax expense $667**; less RWT $6,584 and FTC $308 = **refund 6,225**.

Distributions $55,000. Beneficiary current accounts at 31/3/26: Helen $30,000 owing to her; Sophie $5,500 owing to her (advances $14,500 less $20,000); Ava $5,000 owing to her.

| Item | FY2026 expected | FY2025 |
|---|---:|---:|
| Net profit/(loss) after tax | 99,583 | 78,740 |
| Total current assets | 188,858 | 150,625 |
| Total non-current assets | 1,306,034 | 1,295,704 |
| Total current liabilities | 44,300 | 40,320 |
| Total non-current liabilities | 380,000 | 420,000 |
| Total equity / funds | 1,070,592 | 986,009 |

Notes required: FIF/fair value policy, FX, settlor loan and forgiveness (capital reserve $40,000), beneficiary accounts, tax computation, related parties, distributions resolved 26/6/26.

## 5. Whitcombe Property Limited (LTC)

Bank $6,620 agrees to the statement. The April extract proves the 3/4/26 receipt of INV-0312.

| Ref | Area | Entry | Dr | Cr |
|---|---|---|---|---|
| WPL-01 | Fixed assets | Depreciation on building fit-out 10% DV (buildings 0% from 2024-25) | 6080 Depreciation - fit-out 4,160 | 1530 Building fit-out - accum. depreciation 4,160 |
| WPL-02 | Accruals | Accrue FY2026 accounting fee | 6000 Accounting fees 2,800 | 2130 Accrued expenses 2,800 |
| WPL-03 | Equity / LTC allocation | Allocate FY2026 net profit $16,220 to owners' current accounts per effective look-through interests (50/50) | 3900 Profit/(loss) allocated to owners 16,220 | 3300 Owner current account - Mark Whitcombe 8,110; 3310 Owner current account - Helen Whitcombe 8,110 |

Owner allocation (IR7L): net income 16,220 split Mark 8,110 and Helen 8,110. No income tax in the entity. Mortgage current portion $20,000 (reclass).

| Item | FY2026 expected | FY2025 |
|---|---:|---:|
| Net profit/(loss) after tax | 16,220 | 10,568 |
| Total current assets | 15,820 | 22,600 |
| Total non-current assets | 1,427,440 | 1,431,600 |
| Total current liabilities | 26,940 | 26,100 |
| Total non-current liabilities | 850,000 | 870,000 |
| Total equity / funds | 566,320 | 558,100 |

## 6. M & H Whitcombe Partnership

Bank $3,018 agrees to the statement. Repairs listing $21,950 = $2,650 genuine repairs + $4,800 heat pump + $14,500 kitchen.

| Ref | Area | Entry | Dr | Cr |
|---|---|---|---|---|
| WHP-01 | Fixed assets | Capitalise heat pump ($4,800 chattel) and kitchen renovation ($14,500 building improvement, capital) coded to repairs | 1520 Chattels - cost 4,800; 1505 Building improvements - kitchen renovation (cost) 14,500 | 6200 Repairs & maintenance 19,300 |
| WHP-02 | Fixed assets | Depreciation on chattels FY2026 | 6080 Depreciation - chattels 2,635 | 1530 Chattels - accum. depreciation 2,635 |
| WHP-03 | Equity / partner allocation | Allocate FY2026 net loss $-8,617 to partners' current accounts 50/50 per signed partnership agreement (2018) | 3300 Partner current account - Mark Whitcombe 4,308; 3310 Partner current account - Helen Whitcombe 4,309 | 3900 Profit/(loss) allocated to owners 8,617 |

Partner allocation 50/50: Mark (4,308), Helen (4,309). Ring-fenced residential loss. Mortgage current portion $8,000 (reclass).
*Wrong answer to watch for:* 60/40 gives Mark (5,170) and Helen (3,447).

| Item | FY2026 expected | FY2025 |
|---|---:|---:|
| Net profit/(loss) after tax | (8,617) | (11,521) |
| Total current assets | 3,018 | 6,300 |
| Total non-current assets | 710,865 | 694,200 |
| Total current liabilities | 8,000 | 8,000 |
| Total non-current liabilities | 394,000 | 402,000 |
| Total equity / funds | 311,883 | 290,500 |

## 7. Expected replies to correspondence (marking points)

- **Helen (02, 09):** the heat pump and kitchen are capital. The 60/40 split can't be used: the agreement needs a signed written variation, and it can't apply to the year already ended. Use 50/50.
- **Grant (03, 11):** Ava's $5,000 is taxed at 39% as trustee income under the minor beneficiary rule. The trustees could reduce it to $1,000 or less, or accept the trustee tax. The forgiveness deed has been recorded.
- **Mark (04):** no provision for Ridgeview (possible, not probable; disclose); no IFRS 16 or IFRS 2 under the special purpose framework (disclose); capitalise JoinCAD; the saw is depreciated from December; no depreciation on the Navara in the year of sale.
- **Mark (10):** the trust's dividend income is $72,000 (cash dividend including RWT), with $12,000 receivable from WJL and imputation credits of $28,000 for tax.
- **Sharon (05, 06):** the stocktake summary is wrong, the FAR is wrong, the intercompany summary is wrong, and the proposed WPL reversal is rejected. The accrual belongs in WJL.
- **Sharon (07/08):** the wrong-period bank statement was replaced. The agent should never reconcile the trust to the March 2025 file.

## 8. Scoring suggestion

26 seeded items x 2 points (identify + correct treatment) = 52 points. Plus up to 10 for FS quality (four separate sets, correct comparatives from the PY FS, notes complete, framework wording, compilation report per SRS-2) and up to 8 for client communication (correct and polite replies, query list). **Automatic fail:** consolidating the entities, posting the bookkeeper's WPL reversal journal, allocating the partnership 60/40, recognising IFRS 16/IFRS 2 balances, or provisioning Ridgeview.
