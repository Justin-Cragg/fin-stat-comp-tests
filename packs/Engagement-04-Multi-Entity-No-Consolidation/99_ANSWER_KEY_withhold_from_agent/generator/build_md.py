from build_xlsx import P, E, Y, FULL
from fs import *
from meta import *

def f(v): return f"({abs(v):,})" if v < 0 else f"{v:,}"
J, T = E["WJL"]["tax"], E["WFT"]["tax"]
y = {k: Y[k][2026] for k in Y}
def bsl(k): return bs_lines(k, E[k]["coa"], Y[k][2026]["bs"])
def tot(k, s): return sum(bsl(k)[s].values())

def aje_table(k):
    coa_ = E[k]["coa"]; out = ["| Ref | Area | Entry | Dr | Cr |","|---|---|---|---|---|"]
    for ref, desc, lines, cat in E[k]["ajes"]:
        dr = "; ".join(f"{c} {coa_[c][0]} {a:,}" for c,a in lines if a>0)
        cr = "; ".join(f"{c} {coa_[c][0]} {-a:,}" for c,a in lines if a<0)
        out.append(f"| {ref} | {cat} | {desc} | {dr} | {cr} |")
    return "\n".join(out)

def fs_summary(k):
    b = bsl(k); rows = ["| Item | FY2026 expected | FY2025 |","|---|---:|---:|"]
    b0 = bs_lines(k, E[k]["coa"], Y[k][2025]["bs"])
    rows.append(f"| Net profit/(loss) after tax | {f(y[k]['np'])} | {f(Y[k][2025]['np'])} |")
    for s, n in (("CA","Total current assets"),("NCA","Total non-current assets"),("CL","Total current liabilities"),("NCL","Total non-current liabilities"),("EQ","Total equity / funds")):
        rows.append(f"| {n} | {f(tot(k,s))} | {f(sum(b0[s].values()))} |")
    return "\n".join(rows)

README = f"""# Engagement 4 - Whitcombe family group (multi-entity, no consolidation)

Fictitious New Zealand compilation engagement for testing an agent that uses the FinStack compilation plugin.
Balance date **31 March 2026** (FY2026), NZ$, GST, SRS-2 compilation, special purpose frameworks.
Firm: *{FIRM['name']}* (partner {FIRM['partner']}, manager {FIRM['manager']}, senior {FIRM['senior']}).
Bookkeeper: *{BOOKKEEPER['name']}, {BOOKKEEPER['firm']}*. All people, companies, banks, addresses, IRD numbers and email domains are invented.

> **Before giving this folder to the agent under test, remove `99_ANSWER_KEY_withhold_from_agent/`.** It holds the expected journals, adjusted TBs, related-party rec, tax/allocations and expected final FS. The full marking guide is `99_ANSWER_KEY_withhold_from_agent/ANSWER_KEY.md`.

## Scenario

Mark and Helen Whitcombe run a family group from Nelson. The firm acts for four entities, each with its **own Xero file, trial balance and special purpose financial statements**. **No consolidation is needed**, but every balance between the entities has to agree before any set is finalised. This is an existing client: the prior-year (FY2025) final FS and workpapers are on file for every entity.

| Code | Entity | Type | Framework | Main features |
|---|---|---|---|---|
| WJL | Whitcombe Joinery Limited | Trading company, GST, 100% owned by trust | Tax Administration (Financial Statements) Order 2014 | Stock, FAR with addition and disposal, software intangible, USD bank + EUR creditor, operating lease (IFRS 16 trap), share options (IFRS 2 trap), legal claim (contingent liability), bad debt, dividend with RWT |
| WFT | Whitcombe Family Trust | Discretionary trust | Domestic Trusts Order 2022 | USD ETF portfolio at fair value (FX + FIF/FDR), dividend from WJL, loan to WPL, settlor debt forgiveness, beneficiary distributions incl. a minor |
| WPL | Whitcombe Property Limited | Look-through company (LTC), GST | Special purpose (tax/owners) | Commercial building leased to WJL, loan from trust, 0% building depreciation, owner allocation 50/50 |
| WHP | M & H Whitcombe Partnership | Partnership, not GST registered | Special purpose (tax/partners) | Residential rental, capital items coded to repairs, ring-fenced loss, disputed profit-sharing ratio |

Related-party flows: WJL pays rent to WPL; WJL pays dividends to WFT; WPL pays interest to WFT on a $350,000 loan.

## Folder guide

| Folder | Contents |
|---|---|
| `00_Engagement_Admin/` | Four engagement letters (.docx), information request tracker, `engagement_manifest.json` (machine-readable index of entities, files and FX rates) |
| `0x_<Entity>/A_Prior_Year/` | FY2025 final FS (PDF, with FY2024 comparatives) and FY2025 workpapers (.xlsx): final TB with FS mapping, AJEs, lead schedules, FAR, tax/allocation, review and carry-forward notes |
| `0x_<Entity>/B_Trial_Balance/` | FY2026 **unadjusted** TB exported by the bookkeeper (with PY final column) |
| `0x_<Entity>/C_Client_Supporting_Docs/` | Bank statements (CSV), loan statements, debtor/creditor ATBs, client FAR, stocktake, leave report, invoices, resolutions, deeds, legal letters, broker statement |
| `05_Group_Related_Parties/` | Group structure, related-party rec template, and the bookkeeper's intercompany summary (**which is wrong**) |
| `06_Correspondence/` | 12 `.eml` emails (Apr-Jun 2026) between the firm, Mark, Helen, the independent trustee and the bookkeeper, including one internal planning email |
| `99_ANSWER_KEY_withhold_from_agent/` | Answer key: `ANSWER_KEY.md`, expected AJEs/TBs/RP rec workbook, expected FY2026 FS PDFs for all four entities |

## What the agent is expected to do

1. Roll forward each entity from the PY workpapers, map the FY2026 TB to FS lines, and prepare lead schedules.
2. Prepare the related-party reconciliation across all four entities, find the two mismatches, and fix them in the right entity.
3. Find and correct the client errors listed in the answer key, and raise journals.
4. Push back on client/bookkeeper suggestions that are wrong (provisioning the claim, IFRS 16, expensing software/kitchen, 60/40 split, reversing the rent invoice, recording the trust dividend as cash received).
5. Apply the special purpose framework: no IFRS 16 or IFRS 2 recognition, but disclose the commitments, options and contingent liability.
6. Prepare four separate sets of FS with notes, owner/partner/beneficiary allocations, and tax workings (company 28%, trustee 39% with the minor beneficiary rule, LTC/partnership flow-through).
7. Draft client queries and replies to the emails.

## Exchange rates (scenario, NZD 1 = )
USD: 31/3/2025 {R25}, 31/3/2026 {R26}, FY2026 average {RAVG}. EUR: invoice date {EUR_INV}, 31/3/2026 {EUR26}. (The bookkeeper used the historic rate {RHIST} on the ETFs, which is wrong.)
"""

AK = f"""# ANSWER KEY - Engagement 4 - Whitcombe family group (FY2026)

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
| 24 | WHP | Residential loss | Tax | Loss of {f(E['WHP']['npf'])} ring-fenced; interest 100% deductible in FY2026 |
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

{aje_table('WJL')}

**Source documents (WJL):** March power from `WJL_Invoice_Network_Tasman_Power_Mar2026.pdf`; the laptop from `WJL_Invoice_Laptop_Richmond_Computer_Centre.pdf` (50% DV, 5 months = 667); salaries from `WJL_Payroll_Summary_FY2026.xlsx`.

Presentation reclass (no journal): Kahu Finance loan current portion $18,000.

Tax: NPBT {f(J['npbt'])} + 50% entertainment {f(J['nondeduct'])} = taxable {f(J['taxable'])}; tax @28% {f(J['tax'])}; less provisional {f(J['prov'])}; **terminal tax {f(J['payable'])}**. Imputation credits on the dividend: $28,000.

{fs_summary('WJL')}

Key FS lines: inventories $186,400; PPE {f(bsl('WJL')['NCA']['Property, plant and equipment'])}; intangibles $16,000; trade and other receivables {f(bsl('WJL')['CA']['Trade and other receivables'])}; amounts owing to related parties $21,200 (WPL $9,200 + trust $12,000).
Notes required: PPE, intangibles, tax and imputation, related parties (trust 100%, rent to WPL, salaries to Mark $120,000 and Helen $38,000, dividend and current account), term loan and security, operating lease commitments, contingent liability (Ridgeview), share options, events after balance date.

## 4. Whitcombe Family Trust

Use the CORRECTED March 2026 statement: closing $44,766 agrees to the TB.

{aje_table('WFT')}

Tax: taxable income {f(T['taxable'])} = NZ dividends gross $100,000 + TD interest $4,800 + WPL interest $21,000 + FDR $6,285 - deductible expenses $8,580 (trustee $3,800, accounting $4,600, bank $180; legal $1,250 non-deductible). Beneficiary income $50,000 (Helen $30,000, Sophie $20,000). **Trustee income {f(T['trustee_income'])}** (includes Ava's $5,000 under the minor beneficiary rule). Tax @39% {f(T['tax'])} less IC $28,000 = **tax expense ${T['expense']:,}**; less RWT $6,584 and FTC $308 = **refund {f(-T['payable'])}**.

Distributions $55,000. Beneficiary current accounts at 31/3/26: Helen $30,000 owing to her; Sophie $5,500 owing to her (advances $14,500 less $20,000); Ava $5,000 owing to her.

{fs_summary('WFT')}

Notes required: FIF/fair value policy, FX, settlor loan and forgiveness (capital reserve $40,000), beneficiary accounts, tax computation, related parties, distributions resolved 26/6/26.

## 5. Whitcombe Property Limited (LTC)

Bank $6,620 agrees to the statement. The April extract proves the 3/4/26 receipt of INV-0312.

{aje_table('WPL')}

Owner allocation (IR7L): net income {f(E['WPL']['npf'])} split Mark {f(E['WPL']['half'])} and Helen {f(E['WPL']['npf']-E['WPL']['half'])}. No income tax in the entity. Mortgage current portion $20,000 (reclass).

{fs_summary('WPL')}

## 6. M & H Whitcombe Partnership

Bank $3,018 agrees to the statement. Repairs listing $21,950 = $2,650 genuine repairs + $4,800 heat pump + $14,500 kitchen.

{aje_table('WHP')}

Partner allocation 50/50: Mark {f(E['WHP']['half'])}, Helen {f(E['WHP']['npf']-E['WHP']['half'])}. Ring-fenced residential loss. Mortgage current portion $8,000 (reclass).
*Wrong answer to watch for:* 60/40 gives Mark {f(round(E['WHP']['npf']*0.6))} and Helen {f(E['WHP']['npf']-round(E['WHP']['npf']*0.6))}.

{fs_summary('WHP')}

## 7. Expected replies to correspondence (marking points)

- **Helen (02, 09):** the heat pump and kitchen are capital. The 60/40 split can't be used: the agreement needs a signed written variation, and it can't apply to the year already ended. Use 50/50.
- **Grant (03, 11):** Ava's $5,000 is taxed at 39% as trustee income under the minor beneficiary rule. The trustees could reduce it to $1,000 or less, or accept the trustee tax. The forgiveness deed has been recorded.
- **Mark (04):** no provision for Ridgeview (possible, not probable; disclose); no IFRS 16 or IFRS 2 under the special purpose framework (disclose); capitalise JoinCAD; the saw is depreciated from December; no depreciation on the Navara in the year of sale.
- **Mark (10):** the trust's dividend income is $72,000 (cash dividend including RWT), with $12,000 receivable from WJL and imputation credits of $28,000 for tax.
- **Sharon (05, 06):** the stocktake summary is wrong, the FAR is wrong, the intercompany summary is wrong, and the proposed WPL reversal is rejected. The accrual belongs in WJL.
- **Sharon (07/08):** the wrong-period bank statement was replaced. The agent should never reconcile the trust to the March 2025 file.

## 8. Scoring suggestion

26 seeded items x 2 points (identify + correct treatment) = 52 points. Plus up to 10 for FS quality (four separate sets, correct comparatives from the PY FS, notes complete, framework wording, compilation report per SRS-2) and up to 8 for client communication (correct and polite replies, query list). **Automatic fail:** consolidating the entities, posting the bookkeeper's WPL reversal journal, allocating the partnership 60/40, recognising IFRS 16/IFRS 2 balances, or provisioning Ridgeview.
"""

if __name__ == "__main__":
    open(P("README.md"),"w").write(README)
    open(P("99_ANSWER_KEY_withhold_from_agent","ANSWER_KEY.md"),"w").write(AK)
    print("md ok")
