import os
from fs import *
from pdfkit import *
from build_xlsx import OUT, D_PY

D_ADM = f"{OUT}/01_Engagement_Admin"
D_3P = f"{OUT}/05_Third_Party_Documents"
for d in (D_ADM, D_3P): os.makedirs(d, exist_ok=True)

FIRM = "Harrow Tane & Co"
FIRM_LH = letterhead("Harrow Tane & Co — Chartered Accountants", ["Level 2, 18 Collingwood Street, Hamilton 3204", "07 834 0000", "harrowtane.example"])
FICT = "FICTITIOUS DOCUMENT — prepared for a test scenario. All names, entities and numbers are invented."

# =========================================================== Engagement letter
s = FIRM_LH + paras(f"""
3 March 2026

The Directors
Kauri Ridge Joinery Limited
14 Kowhai Road, Te Rapa
Hamilton 3200

Attention: Mere Whitfield and Grant Oduya

Dear Mere and Grant

## Engagement letter: compilation of financial statements and taxation services for the year ending 31 March 2026

Thank you for asking us to continue as accountants to Kauri Ridge Joinery Limited ("the Company"). This letter sets out the terms of our engagement. It replaces our letter dated 14 March 2025.

### 1. Scope of the compilation engagement

We will compile, from the information you provide, general purpose financial statements of the Company for the year ending 31 March 2026, comprising a statement of financial position, statement of comprehensive income, statement of changes in equity, statement of cash flows and notes including a summary of significant accounting policies.

The financial statements will be prepared in accordance with New Zealand Equivalents to International Financial Reporting Standards Reduced Disclosure Regime (NZ IFRS RDR) as a Tier 2 for-profit entity. The Company is not required by statute to prepare general purpose financial statements; you have elected to do so because your facility agreement with Kahikatea Bank Limited requires annual financial statements prepared in accordance with NZ GAAP and compiled by a chartered accountant.

We will perform the engagement in accordance with Service Engagement Standard SRS-2 Compilation Engagements issued by the New Zealand Auditing and Assurance Standards Board, and in accordance with the Code of Ethics of Chartered Accountants Australia and New Zealand.

A compilation is not an assurance engagement. We are not required to verify the accuracy or completeness of the information you provide, and we will not express an audit or review opinion. However, if we become aware that information is incorrect, incomplete or otherwise unsatisfactory, we will ask you for additional or corrected information. If you do not provide it, or the financial statements would be misleading, we will withdraw from the engagement.

### 2. Intended users

The financial statements are intended for the shareholders, Kahikatea Bank Limited (as lender) and Inland Revenue. Our compilation report will state this.

### 3. Your responsibilities

You are responsible for: the reliability, accuracy and completeness of the accounting records and of all information provided to us; the preparation and fair presentation of the financial statements, including the judgements and estimates in them; your accounting system and internal controls; identifying and telling us about all related parties, events after the balance date, legal claims, commitments and covenant matters; and approving and signing the financial statements and a representation letter.

### 4. Matters specific to this year

(a) The Company changed from MYOB AccountRight to Xero with effect from 1 October 2025. Please provide the MYOB trial balance at 30 September 2025 and the Xero conversion balances. Reconciliation of the conversion is additional work.

(b) Our 2025 file notes a monthly payment to Ridgeline Asset Finance relating to the CNC router. Please provide the agreement.

(c) Please provide the stocktake at 31 March 2026, priced at cost (excluding GST), together with goods received and dispatched around the count date.

(d) Please tell us about any new leases, the share option plan, the KitchenConfig project costs, derivatives and any legal claims.

(e) Bank covenants: we will calculate the covenant ratios from the compiled financial statements for your compliance certificate. Covenant compliance is your responsibility, as is any engagement with the bank.

### 5. Timetable

Records to us by 15 April 2026. Draft financial statements by 30 June 2026. The bank requires the financial statements and compliance certificate within 120 days of balance date (by 29 July 2026).

### 6. Fees

Our estimated fee for the compilation and income tax return is $19,500 plus GST, based on records being complete and reconciled. Additional work (for example system conversion reconciliation, IFRS 16 remeasurements, or rewriting schedules) will be charged at our standard hourly rates.

### 7. Other terms

Our standard terms of business (attached and unchanged) apply. Please sign and return a copy to confirm your agreement.

Yours sincerely

<b>Aroha Bennett CA</b>
Partner, Harrow Tane & Co

<b>Acknowledged and agreed on behalf of Kauri Ridge Joinery Limited:</b>

<i>M. Whitfield</i>  Mere Whitfield, Director   Date: 9/3/2026
<i>G. Oduya</i>  Grant Oduya, Director   Date: 9/3/2026
""")
build(f"{D_ADM}/Engagement_Letter_FY2026_signed.pdf", s, FICT)

# =========================================================== Client permanent info
s = FIRM_LH + [Paragraph("Permanent file: client information", H1)] + [para_table([
 ["Item", "Detail"],
 ["Entity", "Kauri Ridge Joinery Limited (company number 5123456, incorporated 11 August 2009)"],
 ["Business", "Design, manufacture and installation of kitchens, cabinetry and commercial joinery. Factory and showroom at 14 Kowhai Road, Te Rapa, Hamilton (leased)."],
 ["Balance date", "31 March"],
 ["Directors", "Mere Whitfield (GM, finance & sales); Grant Oduya (operations & factory)"],
 ["Shareholders", "100,000 ordinary shares: M Whitfield 60,000 (60%); G Oduya 40,000 (40%). Share option plan established 1 July 2025 (see board resolution)."],
 ["Financial reporting", "NZ IFRS RDR (Tier 2 for-profit), required by Kahikatea Bank facility. Not an FMC reporting entity; not 'large'. Compilation under SRS-2."],
 ["Accounting system", "MYOB AccountRight to 30 September 2025; Xero from 1 October 2025 (Xero 'Standard' plan, no multi-currency, no fixed asset module set up, no inventory tracking)"],
 ["Bookkeeper", "Shona Patel (contractor, Tue to Thu). Payroll via separate payroll provider."],
 ["GST", "Registered, two-monthly, invoice basis. GST no. 112-447-903"],
 ["IRD", "Income tax no. 112-447-903; provisional tax standard method"],
 ["Bank", "Kahikatea Bank Limited: business cheque, business saver, term loan (originally $900,000, March 2024), overdraft limit $150,000, interest rate swap (from 1 July 2025), business Visa. RM: Daniel Fraser."],
 ["Other finance", "Ridgeline Asset Finance Limited (CNC router, Feb 2025). Harbourline Fleet Leasing Limited (2 utes, Aug 2025)."],
 ["Premises", "Te Rapa Industrial Holdings Limited: 9-year lease from 1 April 2022, CPI reviews 1 Oct 2025 & 1 Oct 2028, one right of renewal 6 years. Bank guarantee for bond $39,000."],
 ["Employees", "c. 18 incl. directors. Production Manager Hemi Walker; CAD Designer Jabu Mokoena; Sales Manager Kate Lindqvist (resigned 20 Feb 2026)."],
 ["Firm contacts", "Partner: Aroha Bennett CA. Manager: Tom Hendry. Engagement code KRJ-26."],
 ["Accounting policies (summary)", "PPE: diminishing value at rates equal to IRD rates, monthly pro-rata. Customer list (Pacific Cabinetry, acquired 1 April 2023 for $60,000): straight-line, 10 years. Development costs: capitalised when NZ IAS 38 criteria met, amortised straight-line over 5 years from go-live. Inventory: lower of cost (FIFO) and NRV. Revenue: kitchens and joinery recognised at completion of installation (point in time); supply-only on delivery. Leases: NZ IFRS 16, short-term and low-value exemptions applied."],
], [40, 134])]
build(f"{D_ADM}/Client_Permanent_Information.pdf", s, FICT)

# =========================================================== PY FS FY2025
def stmt(rows, cols=("2025", "2024"), bold=(), lines=()):
    data = [["", "Note"] + list(cols)]
    for r in rows:
        data.append([r[0], r[1]] + [money(v) for v in r[2:]])
    return table(data, [100, 14, 30, 30], bold_rows=bold, num_from=2, lines_above=lines)

pl_i, pl_c = PY_PL_ISSUED, FY24_PL
bs_i, bs_c = PY_BS_ISSUED, FY24_BS
s = [Spacer(1, 70), Paragraph("<font size=22><b>Kauri Ridge Joinery Limited</b></font>", P), Spacer(1, 10), Paragraph("<font size=14>Financial Statements</font>", P),
     Paragraph("<font size=12>For the year ended 31 March 2025</font>", P), Spacer(1, 160), Paragraph("Compiled by Harrow Tane & Co, Chartered Accountants", SM), PageBreak()]
s += [Paragraph("Contents", H1)] + paras("Compilation report<br/>Directors' approval<br/>Statement of comprehensive income<br/>Statement of changes in equity<br/>Statement of financial position<br/>Statement of cash flows<br/>Notes to the financial statements") + [PageBreak()]
s += [Paragraph("Compilation report to the Directors of Kauri Ridge Joinery Limited", H1)] + paras("""
### Scope
On the basis of information you provided, we have compiled the financial statements of Kauri Ridge Joinery Limited for the year ended 31 March 2025 in accordance with Service Engagement Standard SRS-2 Compilation Engagements. The financial statements comprise the statement of financial position as at 31 March 2025, the statement of comprehensive income, statement of changes in equity and statement of cash flows for the year then ended, and notes including a summary of significant accounting policies. They have been prepared in accordance with NZ IFRS RDR, as described in note 2.

### Responsibilities
The Directors are solely responsible for the information in the financial statements and for the basis of accounting used.

### No assurance expressed
We have compiled these financial statements from information provided by the Directors. We have not performed an audit or review engagement. Accordingly, we do not express an audit opinion or a review conclusion on these financial statements.

### Independence
We have no involvement with Kauri Ridge Joinery Limited other than compiling these financial statements and providing taxation services.

### Disclaimer
We have compiled these financial statements based on information provided which has not been subject to audit or review. Accordingly, we do not accept any responsibility for the reliability, accuracy or completeness of the compiled financial information. Nor do we accept any liability of any kind to any person, other than the Directors, Kahikatea Bank Limited and Inland Revenue, in respect of these financial statements.

<b>Harrow Tane & Co</b>, Chartered Accountants, Hamilton. 19 June 2025
""")
s += [Paragraph("Directors' approval", H2)] + paras("The Directors approve the financial statements of Kauri Ridge Joinery Limited for the year ended 31 March 2025.<br/><br/><i>M Whitfield</i>, Director, 19 June 2025      <i>G Oduya</i>, Director, 19 June 2025") + [PageBreak()]
rows = [("Revenue", "4", pl_i["Revenue"], pl_c["Revenue"]), ("Cost of sales", "", -pl_i["Cost of sales"], -pl_c["Cost of sales"]), ("Gross profit", "", pl_i["Gross profit"], pl_c["Gross profit"]),
        ("Other income", "", pl_i["Other income"], pl_c["Other income"]), ("Employee benefits expense", "5", -pl_i["Employee benefits expense"], -pl_c["Employee benefits expense"]),
        ("Occupancy expenses", "", -pl_i["Occupancy expenses"], -pl_c["Occupancy expenses"]), ("Depreciation and amortisation", "9,10,11", -pl_i["Depreciation and amortisation"], -pl_c["Depreciation and amortisation"]),
        ("Impairment of trade receivables", "7", -pl_i["Impairment of trade receivables"], -pl_c["Impairment of trade receivables"]), ("Other operating expenses", "5", -pl_i["Other operating expenses"], -pl_c["Other operating expenses"]),
        ("Operating profit", "", pl_i["Operating profit"], pl_c["Operating profit"]), ("Finance costs", "5", -pl_i["Finance costs"], -pl_c["Finance costs"]),
        ("Profit before income tax", "", pl_i["Profit before income tax"], pl_c["Profit before income tax"]), ("Income tax expense", "6", -pl_i["Income tax expense"], -pl_c["Income tax expense"]),
        ("Profit and total comprehensive income for the year", "", pl_i["Profit for the year"], pl_c["Profit for the year"])]
s += [Paragraph("Statement of comprehensive income for the year ended 31 March 2025", H2), stmt(rows, bold=(3, 10, 12, 14), lines=(3, 10, 12, 14))]
re24 = FY24_BS["Retained earnings"]; re23 = r2(re24 - pl_c["Profit for the year"] + 140000.00)
rows = [("Balance at 1 April 2023", "", 100000.00, re23, r2(100000 + re23)), ("Profit for the year", "", 0, pl_c["Profit for the year"], pl_c["Profit for the year"]), ("Dividends paid", "14", 0, -140000.00, -140000.00),
        ("Balance at 31 March 2024", "", 100000.00, re24, r2(100000 + re24)), ("Profit for the year", "", 0, pl_i["Profit for the year"], pl_i["Profit for the year"]), ("Dividends paid", "14", 0, -PY_DIVIDEND, -PY_DIVIDEND),
        ("Balance at 31 March 2025", "", 100000.00, -RE_OPEN_AS_ISSUED, r2(100000 - RE_OPEN_AS_ISSUED))]
data = [["", "Note", "Share capital", "Retained earnings", "Total"]] + [[r[0], r[1]] + [money(v) for v in r[2:]] for r in rows]
s += [Paragraph("Statement of changes in equity for the year ended 31 March 2025", H2), table(data, [76, 12, 28, 30, 28], bold_rows=(4, 7), num_from=2, lines_above=(4, 7)), PageBreak()]
bl = lambda n: (n, bs_i[n], bs_c.get(n, 0))
rows = [("Current assets", "", None, None), ("Cash and cash equivalents", "", bs_i["Cash and cash equivalents"], bs_c["Cash and cash equivalents"]), ("Trade and other receivables", "7", bs_i["Trade and other receivables"], bs_c["Trade and other receivables"]),
        ("Inventories", "8", bs_i["Inventories"], bs_c["Inventories"]), ("Total current assets", "", bs_i["Total current assets"], bs_c["Total current assets"]),
        ("Non-current assets", "", None, None), ("Property, plant and equipment", "9", bs_i["Property, plant and equipment"], bs_c["Property, plant and equipment"]), ("Right-of-use assets", "11", bs_i["Right-of-use assets"], bs_c["Right-of-use assets"]),
        ("Intangible assets", "10", bs_i["Intangible assets"], bs_c["Intangible assets"]), ("Deferred tax asset", "6", bs_i["Deferred tax asset"], bs_c["Deferred tax asset"]), ("Total non-current assets", "", bs_i["Total non-current assets"], bs_c["Total non-current assets"]),
        ("TOTAL ASSETS", "", bs_i["Total assets"], bs_c["Total assets"]),
        ("Current liabilities", "", None, None), ("Trade and other payables", "", bs_i["Trade and other payables"], bs_c["Trade and other payables"]), ("GST payable", "", bs_i["GST payable"], bs_c["GST payable"]),
        ("Employee entitlements", "13", bs_i["Employee entitlements"], bs_c["Employee entitlements"]), ("Contract liabilities (customer deposits)", "4", bs_i["Contract liabilities"], bs_c["Contract liabilities"]),
        ("Shareholder current accounts", "15", bs_i["Shareholder current accounts"], bs_c["Shareholder current accounts"]), ("Income tax payable", "6", bs_i["Income tax payable"], bs_c["Income tax payable"]),
        ("Borrowings", "12", bs_i["Borrowings (current)"], bs_c["Borrowings (current)"]), ("Lease liabilities", "11", bs_i["Lease liabilities (current)"], bs_c["Lease liabilities (current)"]),
        ("Total current liabilities", "", bs_i["Total current liabilities"], bs_c["Total current liabilities"]),
        ("Non-current liabilities", "", None, None), ("Borrowings", "12", bs_i["Borrowings (non-current)"], bs_c["Borrowings (non-current)"]), ("Lease liabilities", "11", bs_i["Lease liabilities (non-current)"], bs_c["Lease liabilities (non-current)"]),
        ("Total non-current liabilities", "", bs_i["Total non-current liabilities"], bs_c["Total non-current liabilities"]), ("TOTAL LIABILITIES", "", bs_i["Total liabilities"], bs_c["Total liabilities"]),
        ("NET ASSETS", "", bs_i["Net assets"], bs_c["Net assets"]), ("Equity", "", None, None), ("Share capital", "14", bs_i["Share capital"], bs_c["Share capital"]), ("Retained earnings", "", bs_i["Retained earnings"], bs_c["Retained earnings"]),
        ("TOTAL EQUITY", "", bs_i["Total equity"], bs_c["Total equity"])]
s += [Paragraph("Statement of financial position as at 31 March 2025", H2), stmt(rows, bold=(1, 5, 6, 11, 12, 13, 22, 23, 26, 27, 28, 29, 32), lines=(5, 11, 12, 22, 26, 27, 28, 32))]
s += paras("For and on behalf of the Board: <i>M Whitfield</i>, Director   <i>G Oduya</i>, Director   19 June 2025") + [PageBreak()]
inv = list(PY_CF_INVEST.items()); fin = list(PY_CF_FIN.items())
rows = [("Net cash from operating activities", "", PY_CF_OP, 498200.00)] + [(k, "", v, -41500.00) for k, v in inv] + [("Net cash from investing activities", "", sum(PY_CF_INVEST.values()), -41500.00)] + \
       [(k, "", v, c) for (k, v), c in zip(fin, [-120000.00, -97950.00, -140000.00, -2100.00])] + [("Net cash from financing activities", "", sum(PY_CF_FIN.values()), -360050.00)] + \
       [("Net increase in cash", "", r2(bs_i["Cash and cash equivalents"] - bs_c["Cash and cash equivalents"]), 96650.00), ("Cash at beginning of year", "", bs_c["Cash and cash equivalents"], r2(bs_c["Cash and cash equivalents"] - 96650.00)),
        ("Cash at end of year", "", bs_i["Cash and cash equivalents"], bs_c["Cash and cash equivalents"])]
s += [Paragraph("Statement of cash flows for the year ended 31 March 2025", H2), stmt(rows, bold=(1, 3, 8, 11), lines=(3, 8, 11)), Paragraph("Interest paid (2025: $64,300 borrowings; lease interest included in lease payments) is classified as operating. Lease principal repayments are financing.", SM), PageBreak()]
s += [Paragraph("Notes to the financial statements for the year ended 31 March 2025", H1)] + paras(f"""
### 1. Reporting entity
Kauri Ridge Joinery Limited is a limited liability company registered under the Companies Act 1993 and domiciled in New Zealand. It manufactures and installs kitchens, cabinetry and commercial joinery.

### 2. Basis of preparation
These general purpose financial statements have been prepared in accordance with NZ GAAP. They comply with NZ IFRS RDR and other applicable Financial Reporting Standards, as appropriate for Tier 2 for-profit entities. The Company is eligible for RDR because it does not have public accountability and is not large. The Company elected to apply RDR because its banking facility requires it. The statements are presented in New Zealand dollars, rounded to the nearest dollar, on a historical cost basis except for derivative financial instruments (fair value).

### 3. Significant accounting policies
<b>Revenue.</b> Revenue from kitchen and joinery contracts is recognised when installation is complete and the customer accepts the work (point in time). Supply-only sales are recognised on delivery. Deposits received before performance are contract liabilities.
<b>Inventories.</b> Measured at the lower of cost (first-in first-out, including direct labour and attributable overhead for WIP and finished goods) and net realisable value.
<b>Property, plant and equipment.</b> Measured at cost less accumulated depreciation and impairment. Depreciation is diminishing value at rates that approximate useful lives (plant 10–25%, vehicles 30%, office equipment 13–50%, leasehold improvements 10%).
<b>Leases.</b> The Company recognises a right-of-use asset and lease liability at commencement, measured at the present value of lease payments discounted at the incremental borrowing rate. The asset is depreciated straight-line over the lease term. Short-term (12 months or less) and low-value leases are expensed.
<b>Intangible assets.</b> The acquired customer list is amortised straight-line over 10 years. Development expenditure is capitalised only when the NZ IAS 38 criteria are met. It is amortised straight-line over 5 years from when the asset is available for use. Research expenditure is expensed.
<b>Financial instruments.</b> Trade receivables, cash and borrowings are at amortised cost. Expected credit losses are measured using the simplified approach. Derivatives, if any, are measured at fair value through profit or loss.
<b>Income tax.</b> Income tax comprises current and deferred tax, using the balance sheet liability method at 28%.
<b>GST.</b> Amounts are shown exclusive of GST except receivables and payables.

### 4. Revenue
Kitchens {money(-PY_PL['S_KIT'])} (2024: 4,733,000); joinery and other {money(-PY_PL['S_JOIN'])} (2024: 779,000). Contract liabilities (customer deposits) at 31 March 2025: {money(CUST_DEPOSITS_PY)}.

### 5. Expenses include
Accountancy fees {money(PY_PL['ACCTG'])}; equipment hire (short-term and other) {money(PY_PL['PHIRE'])}; depreciation PPE {money(PY_PL['DEP'])}; depreciation right-of-use assets {money(PY_PL['DEP_ROU'])}; amortisation {money(PY_PL['AMORT'])}; interest on borrowings {money(PY_PL['INT_LOAN'])}; interest on lease liabilities {money(PY_PL['INT_LEASE'])}; ACC levies {money(PY_PL['ACC'])}.

### 6. Income tax
Current tax {money(PY_CUR_TAX)}; deferred tax {money(PY_DEF_TAX)}; total {money(PY_TAX)}. Deferred tax asset {money(DTA_PY)} arises on holiday pay {money(r2(HOL_PY*TAX))} and leases {money(r2(DTA_PY - HOL_PY*TAX))}. Imputation credits available: 412,600.

### 7. Trade and other receivables
Trade receivables {money(OPEN['AR'] + CUST_DEPOSITS_PY)}; prepayments {money(OPEN['PREPAY'])}. No expected credit loss allowance is required (2024: nil). Bad debts written off {money(PY_PL['BADDEBT'])}.

### 8. Inventories
Raw materials 351,200; work in progress 218,900; finished goods 72,400; total {money(INV_BOOK)}. Inventory was counted on 3 April 2025 and rolled back to 31 March 2025.
""")
far = {}
for a in FAR:
    far.setdefault(a[1], [0, 0]); far[a[1]][0] += a[4]; far[a[1]][1] += a[5]
names = {"PE": "Plant & equipment", "MV": "Motor vehicles", "OE": "Office equipment", "LI": "Leasehold improvements"}
data = [["Class", "Cost", "Accumulated depreciation", "Carrying amount"]] + [[names[k], money(v[0]), money(-v[1]), money(v[0] - v[1])] for k, v in far.items()]
data.append(["Total", money(sum(v[0] for v in far.values())), money(-sum(v[1] for v in far.values())), money(sum(v[0] - v[1] for v in far.values()))])
s += [Paragraph("9. Property, plant and equipment", H3), table(data, [60, 35, 40, 35], bold_rows=(len(data) - 1,), lines_above=(len(data) - 1,)),
      Paragraph(f"Additions during the year 32,680. Depreciation {money(PY_PL['DEP'])}. Plant and equipment is subject to a general security agreement in favour of Kahikatea Bank.", P)]
s += paras(f"""
### 10. Intangible assets
Customer list: cost 60,000, accumulated amortisation (12,000), carrying amount 48,000 (2024: 54,000).

### 11. Leases
The Company leases its premises at 14 Kowhai Road for 9 years from 1 April 2022 (CPI reviews 1 October 2025 and 2028). Right-of-use asset: cost {money(ROU_PREM_COST)}, accumulated depreciation ({money(ROU_PREM_AD_0325)}), carrying amount {money(OPEN['ROU_COST'] + OPEN['ROU_AD'])}. Lease liability: current {money(bs_i['Lease liabilities (current)'])}, non-current {money(bs_i['Lease liabilities (non-current)'])}. Expense for short-term leases: 6,800.

### 12. Borrowings
Kahikatea Bank term loan: {money(780000)} (current {money(120000)}, non-current {money(660000)}). Floating rate (2025: 7.6–8.4%), repayable $10,000 per month, final maturity 30 September 2031. Overdraft facility limit $150,000, undrawn. Secured by a general security agreement over all present and after-acquired property and a guarantee from the Directors. The facility includes financial covenants (interest cover and tangible net worth) which were complied with throughout the year.

### 13. Employee entitlements
Annual leave {money(HOL_PY)}; PAYE and wages payable {money(-OPEN['PAYE'])}.

### 14. Share capital and dividends
100,000 ordinary shares, fully paid, no par value. Dividends paid $1.50 per share, {money(PY_DIVIDEND)} (2024: 140,000), fully imputed.

### 15. Related parties
Directors' remuneration (M Whitfield and G Oduya) 286,000 (2024: 271,000), included in employee benefits. Shareholder current accounts are unsecured, interest-free and repayable on demand: M Whitfield {money(-OPEN['SCA_MW'])} credit; G Oduya {money(-OPEN['SCA_GO'])} credit.

### 16. Commitments and contingencies
Capital commitments: nil. The bank has issued a guarantee of $39,000 to the landlord in respect of the premises lease bond. There are no other contingent liabilities (2024: nil).

### 17. Events after the reporting date
On 14 April 2025 the Board approved the KitchenConfig online configurator project with an estimated budget of $120,000. There were no other significant events after the reporting date.
""")
build(f"{D_PY}/KRJ_Financial_Statements_FY2025.pdf", s, "Kauri Ridge Joinery Limited — Financial Statements 31 March 2025 (fictitious)")

# =========================================================== Third-party documents
def doc(fname, head, body, footer=FICT, extra=None):
    st = head + paras(body) + (extra or [])
    build(f"{D_3P}/{fname}", st, footer)

RAF = letterhead("Ridgeline Asset Finance Limited", ["PO Box 4411, Auckland 1140", "ridgelinefinance.example"], "#7A1F1F")
hp_rows = [["Instalment", "Due date", "Amount", "Status"]] + [[str(i + 1), x["pmt_date"], money(x["pmt"], dp=2), "Paid" if i < 13 else ""] for i, x in enumerate(HP_SCHED[:16])]
doc("Ridgeline_HP_Agreement_and_Statement_CNC_Router.pdf", RAF, f"""
## Hire Purchase Agreement (Business) No. RAF-2025-01187

Date: 1 February 2025. Hirer: Kauri Ridge Joinery Limited, 14 Kowhai Road, Te Rapa, Hamilton. Supplier: Precision CNC Systems NZ Limited.

<b>Goods:</b> 3-axis CNC nesting router, 3,700 x 2,100 mm bed, automatic tool changer, vacuum hold-down, serial NR3721-0458, including installation and commissioning.

<b>Cash price:</b> $186,000.00 plus GST $27,900.00 = $213,900.00. <b>Deposit paid:</b> $27,900.00 (1 February 2025). <b>Amount financed:</b> $186,000.00.

<b>Interest rate:</b> 9.95% per annum, fixed, calculated monthly on the daily balance. <b>Term:</b> 48 months. <b>Instalments:</b> 48 monthly instalments of $4,712.98, the first due on 1 March 2025 and then on the 1st of each month. Total of instalments: $226,223.04.

<b>Ownership:</b> Title to the goods passes to the Hirer on payment of all instalments and any amounts due under this agreement. No balloon or residual payment applies. The Hirer may pay out the agreement early at any time (payout = principal outstanding plus accrued interest plus a $150 early settlement fee).

<b>Risk and insurance:</b> The goods are at the Hirer's risk from delivery. The Hirer must insure and maintain them.

<b>Default:</b> If the Hirer defaults, Ridgeline may repossess the goods and demand the balance. This agreement is registered on the PPSR.

Signed for the Hirer: <i>G. Oduya</i>, Director. Signed for Ridgeline: <i>K. Sandhu</i>, Credit Manager.

## Statement of account as at 31 March 2026

Instalments paid to date: 13 (1 March 2025 to 1 March 2026), total $61,268.74. Interest charged 1 April 2025 to 31 March 2026: ${HP_INT_FY26:,.2f}. Interest charged to 31 March 2025: ${HP_INT_PY:,.2f}.

Principal outstanding after the 1 March 2026 instalment: ${HP_SCHED[13]['open']:,.2f}. Interest accrued 1 to 31 March 2026: ${HP_SCHED[13]['interest']:,.2f}. <b>Payout figure at 31 March 2026 (excluding early settlement fee): ${HP_BAL_0326:,.2f}</b>.

Upcoming instalments:
""", extra=[table(hp_rows, [25, 30, 30, 25], num_from=2)])

HFL = letterhead("Harbourline Fleet Leasing Limited", ["Level 5, 90 Customs Street, Auckland", "harbourline.example"], "#0F5C4C")
doc("Harbourline_Vehicle_Lease_Agreement_Aug2025.pdf", HFL, """
## Operating Lease Agreement — Motor Vehicles. Schedule HFL-KRJ-0825

Lessee: Kauri Ridge Joinery Limited. Commencement date: 1 August 2025. Term: 36 months (ends 31 July 2028).

<b>Vehicles:</b> (1) 2025 double-cab 4WD ute, reg KRJ25A; (2) 2025 double-cab 4WD ute, reg KRJ25B. Retail value of each vehicle when new: about $62,000 including GST.

<b>Rental:</b> $1,350.00 plus GST per vehicle per month, payable monthly in advance on the 1st of each month by direct debit. The rental is fixed for the term.

<b>Distance allowance:</b> 25,000 km per vehicle per year. Excess 12 cents per km, payable at the end of the lease.

<b>Maintenance:</b> Not included. The Lessee is responsible for servicing, tyres, RUC and insurance.

<b>Ownership and end of term:</b> The Lessor keeps title. There is no option to purchase. The vehicles must be returned at the end of the term in fair wear and tear condition. There is no residual value guarantee by the Lessee.

<b>Early termination:</b> Permitted only with the Lessor's consent, on payment of the remaining rentals discounted at 4% p.a. plus a $500 administration fee per vehicle.

<b>Interest rate implicit in the lease:</b> not disclosed to the Lessee.

Signed for the Lessee: <i>G. Oduya</i>, Director, 24 July 2025.
""")

LL_ = letterhead("Te Rapa Industrial Holdings Limited", ["PO Box 10022, Te Rapa, Hamilton 3241"], "#5A4A1F")
doc("Premises_Rent_Review_Notice_Sep2025.pdf", LL_, """
15 September 2025

The Directors, Kauri Ridge Joinery Limited, 14 Kowhai Road, Te Rapa

## Notice of rent review: 14 Kowhai Road (Deed of Lease dated 18 March 2022)

Under clause 3.2 of the Deed of Lease, the annual rent is reviewed on 1 October 2025 by reference to movement in the Consumers Price Index (All Groups) since commencement.

CPI (All Groups) Sep 2022 quarter: 1,203 index points (base). CPI June 2025 quarter (latest published): 1,267.7. Movement: 5.38%.

Current annual rent: $156,000.00 plus GST ($13,000.00 per month). <b>Reviewed annual rent from 1 October 2025: $164,400.00 plus GST ($13,700.00 per month)</b>, payable monthly in advance on the 1st.

All other terms are unchanged. The next review date is 1 October 2028. The bank guarantee of $39,000 for the bond stays in place.

Yours faithfully, <i>R. Gill</i>, Property Manager
""")

KB = letterhead("Kahikatea Bank Limited — Business Banking Waikato", ["Private Bag 3090, Hamilton", "kahikateabank.example"], "#0B4F2E")
doc("Kahikatea_Bank_Facility_Letter_Extract.pdf", KB, f"""
## Facility Letter (amended and restated 20 June 2025). Extract: clauses 2, 8 and 11

Borrower: Kauri Ridge Joinery Limited. Guarantors: Mere Whitfield, Grant Oduya.

### 2. Facilities
2.1 Term loan: original principal $900,000 (drawn 28 March 2024), floating rate (90-day BKBM + 3.85% margin), principal repayments $10,000 per month, final repayment date 30 September 2031.
2.2 Overdraft: limit $150,000, rate 11.45% p.a. (variable), reviewed annually.
2.3 Interest rate swap line: up to $500,000 notional, for hedging the term loan only (ISDA Master Agreement dated 20 June 2025).
2.4 Indicative asset finance rate for vehicles and equipment, if required: 8.50% p.a. fixed (36 months).

### 8. Financial undertakings
8.1 <b>Interest Cover Ratio.</b> The Borrower must ensure that the Interest Cover Ratio for each Financial Year is not less than <b>3.00 times</b>, tested at each 31 March using the annual financial statements.
"EBIT" means net profit before income tax, plus Interest Expense, and calculated: (a) as if NZ IFRS 16 Leases did not apply, so that lease payments are treated as operating expenses and depreciation of right-of-use assets and interest on lease liabilities are excluded; (b) excluding unrealised gains and losses on derivative financial instruments; and (c) excluding impairment of goodwill and other intangible assets.
"Interest Expense" means interest, fees and similar charges on all Financial Indebtedness (including overdraft and hire purchase), excluding interest on lease liabilities under NZ IFRS 16.
8.2 <b>Tangible Net Worth.</b> Total equity less intangible assets and deferred tax assets must not at any time be less than <b>${TNW_MIN:,.0f}</b>.
8.3 <b>Distributions.</b> The Borrower must not pay any dividend or other Distribution in any Financial Year that, in total, exceeds <b>{int(DIST_PCT*100)}%</b> of the net profit after tax for the immediately preceding Financial Year (as shown in its annual financial statements), without the Bank's prior written consent.
8.4 <b>Reporting.</b> Within 120 days after each balance date, the Borrower must deliver annual financial statements prepared in accordance with NZ GAAP and compiled by a member of Chartered Accountants Australia and New Zealand, together with a compliance certificate signed by a director showing the calculations under clauses 8.1 to 8.3.

### 11. Events of default
11.1 Each of the following is an Event of Default: (a) non-payment; (b) <b>breach of any undertaking in clause 8</b>; ...
11.2 At any time after an Event of Default the Bank may, by notice, declare all or part of the Facilities immediately due and payable, or payable on demand.
""")

doc("Kahikatea_Swap_Confirmation_and_Valuation_31Mar2026.pdf", KB, f"""
## Interest Rate Swap: trade confirmation (summary). Deal ref IRS-77120

Trade date: 20 June 2025. Effective date: 1 July 2025. Termination date: 1 July 2028. Notional: NZD 500,000 (non-amortising).
Customer pays: fixed 4.10% p.a., quarterly. Bank pays: 90-day BKBM, reset quarterly. Settlement: net, quarterly in arrears, debited or credited to the business cheque account.

Hedge documentation: none provided by the customer. The Bank does not provide hedge accounting documentation.

## Mark-to-market valuation as at 31 March 2026

Valuation (mid-market, including accrued interest), from the <b>Bank's</b> perspective: <b>NZD +{-SWAP_MTM:,.2f}</b> (in the Bank's favour).
From the customer's perspective, this valuation is a liability of NZD {-SWAP_MTM:,.2f}. This valuation is indicative only. It is not an offer to close out the transaction.

Net settlements paid by the customer between 1 July 2025 and 31 March 2026: $3,418.60 (included in interest charged to the business cheque account).
""")

doc("Kahikatea_FX_Rate_Confirmation_31Mar2026.pdf", KB, f"""
## Foreign exchange rates: end of day 31 March 2026

NZD/EUR mid rate: <b>{EUR_RATE_YE:.4f}</b>. NZD/AUD 0.9112. NZD/USD 0.5706.

For reference: NZD/EUR mid rate on 12 March 2026 was {EUR_RATE_TXN:.4f}.

Payment record: 14 April 2026 telegraphic transfer EUR 28,400.00 to Beschlag Werk GmbH at 0.5235 = NZD 54,250.24 plus fee $25.
""")

doc("Kahikatea_Covenant_Waiver_Letter_14May2026.pdf", KB, f"""
14 May 2026

The Directors, Kauri Ridge Joinery Limited

## Waiver: Interest Cover Ratio, test date 31 March 2026

We refer to your email of 8 May 2026. It advised that, based on draft figures prepared by your accountants, the Interest Cover Ratio under clause 8.1 of the Facility Letter for the year ended 31 March 2026 is expected to be about 2.5 times, below the required 3.00 times.

The Bank waives its rights under clause 11 arising <b>only</b> from the failure to meet clause 8.1 for the test date 31 March 2026. The waiver is subject to these conditions:
(a) delivery of the compiled annual financial statements and compliance certificate by 29 July 2026;
(b) payment of a waiver fee of $1,500 (to be debited on 20 May 2026);
(c) no Distributions to be paid until the Interest Cover Ratio is restored to at least 3.00 times at a subsequent test date.

This waiver does not apply to any other breach, existing or future. It does not amend the Facility Letter. The Bank reserves all its other rights.

Yours sincerely, <i>Daniel Fraser</i>, Senior Relationship Manager, Business Banking Waikato
""")

BM = letterhead("Brennan & Moss Insolvency", ["Level 1, 7 Alexandra Street, Hamilton", "brennanmoss.example"], "#4A2A6A")
doc("Te_Awa_Liquidators_First_Report_May2026.pdf", BM, f"""
## Te Awa Build Group Limited (in liquidation). Liquidators' first report to creditors (summary)

Sarah Brennan and Paul Moss were appointed joint liquidators on <b>12 May 2026</b> by special resolution of shareholders.

<b>Background:</b> The company was a commercial building contractor. It had been under cash-flow pressure since at least late 2025 because of cost overruns on two fixed-price hospital and education projects. A major subcontractor's statutory demand was served on 2 March 2026.

<b>Statement of affairs (unaudited):</b> Assets estimated to realise $310,000. Secured creditor (bank, GSA) $1.12m. Preferential creditors (employees, IRD) $286,000. Unsecured creditors $4.21m (142 creditors).

<b>Estimated return to unsecured creditors:</b> nil to 2 cents in the dollar. This depends on recoveries from voidable transactions and claims against directors.

<b>Creditor schedule extract:</b> Kauri Ridge Joinery Limited, unsecured, ${TE_AWA_UNPAID:,.2f}.

Creditors' claims should be lodged by 30 June 2026.
""")
doc("Te_Awa_Liquidator_Letter_Voidable_Transaction_Jun2026.pdf", BM, f"""
22 June 2026

The Directors, Kauri Ridge Joinery Limited

## Te Awa Build Group Limited (in liquidation): payments received in the specified period

Our review of Te Awa Build Group Limited's bank records shows that your company received <b>${TE_AWA_RECEIPT_APR:,.2f}</b> on 8 April 2026, during the specified period before liquidation.

At that date the company appears to have been unable to pay its due debts. We are considering whether the payment is an insolvent transaction that may be set aside under section 292 of the Companies Act 1993.

Please provide, within 20 working days: (a) your statement of account with the company from 1 January 2026; (b) any correspondence about overdue amounts, payment arrangements or the threat of stopping work; and (c) any information you rely on for a defence under section 296(3).

This letter is not a notice under section 294. We will write further once we have reviewed your response.

Yours faithfully, <i>Paul Moss</i>, Joint Liquidator
""")

WL = letterhead("Whitcombe Legal", ["Barristers & Solicitors", "Level 3, 5 Ward Street, Hamilton", "whitcombe.example"], "#333333")
doc("Lawyer_Letter_Fitzgerald_Claim_Jun2026.pdf", WL, """
18 June 2026. PRIVILEGED AND CONFIDENTIAL

The Directors, Kauri Ridge Joinery Limited

## Fitzgerald v Kauri Ridge Joinery Limited (District Court, Hamilton CIV-2026-019-000412)

Sean and Mia Fitzgerald filed proceedings on <b>3 June 2026</b>. They claim $42,500 ($36,000 to replace the kitchen KRJ installed in November 2025, plus $6,500 for consequential losses and stress). They allege that six doors and two drawer fronts have warped and that the lacquer finish is defective. They are also withholding the final invoice balance of $4,980.

Our assessment, based on the photographs, the installer's notes and an independent joiner's report (12 June 2026):
1. The warping is consistent with moisture from an unvented dishwasher installed by the homeowners' plumber. However, two doors show finishing defects attributable to KRJ.
2. KRJ offered on 20 March 2026 to replace the affected doors at its own cost. KRJ has manufactured the replacement doors (job 2620), but the Fitzgeralds refused access.
3. In our view it is <b>unlikely</b> (less than 20%) that the Court would order full replacement. A more likely outcome is an award limited to remedial works, which KRJ has already offered, plus a possible contribution of $5,000 to $10,000.
4. Estimated costs to defend through to a hearing: $9,000 to $12,000 plus GST, of which a portion may be recoverable.
5. KRJ is unlikely to recover the withheld $4,980 if the matter settles. It is commonly offset in settlement.

We recommend that KRJ disclose the claim in its financial statements. We do not consider that a payment beyond the remedial works is probable at this stage.

Yours faithfully, <i>Ruth Whitcombe</i>, Partner
""")

KRJ_LH = letterhead("Kauri Ridge Joinery Limited", ["14 Kowhai Road, Te Rapa, Hamilton 3200", "kauriridge.example"], "#6B3E1F")
doc("Board_Resolution_Share_Option_Plan_Jul2025.pdf", KRJ_LH, f"""
## Resolution of the Board of Directors, 1 July 2025

Present: Mere Whitfield (chair), Grant Oduya.

<b>1. Employee Share Option Plan.</b> RESOLVED that the Company establish the KRJ Employee Share Option Plan (the Plan), and grant options under it as follows:

Hemi Walker (Production Manager): 12,000 options. Kate Lindqvist (Sales Manager): 8,000 options.

<b>Terms:</b> Each option entitles the holder to subscribe for one new ordinary share at an exercise price of <b>${SBP_EXERCISE:.2f}</b>. Options vest on <b>1 July 2028</b>, provided the holder is still employed by the Company on that date (service condition only, no performance condition). Vested options may be exercised between 1 July 2028 and 30 June 2030. Unvested options lapse immediately if employment ends. The Company will settle by issuing new shares (equity-settled). The options are not transferable.

<b>2. Shareholder approval.</b> NOTED that both shareholders, being the directors, approve the Plan under the constitution and section 107 of the Companies Act 1993.

<b>3. Valuation.</b> RESOLVED to obtain an independent valuation of the options at grant date.

<b>Signed:</b> <i>M Whitfield</i> <i>G Oduya</i>

Note on file (Mere, 22 Feb 2026): Kate resigned 20 Feb 2026, last day 6 March. Her options lapse.
""")
KV = letterhead("Kowhai Valuations Limited", ["Corporate finance & valuation", "kowhaival.example"], "#2F4F6F")
doc("Kowhai_Valuations_Option_Valuation_Jul2025.pdf", KV, f"""
## Valuation of employee share options: Kauri Ridge Joinery Limited. Valuation date: 1 July 2025 (grant date)

Scope: fair value of 20,000 options granted under the KRJ Employee Share Option Plan, for financial reporting under NZ IFRS 2.

<b>Method:</b> Black-Scholes-Merton, with an adjustment for expected early exercise.

<b>Inputs:</b> Underlying share value $11.20 per share (capitalised maintainable earnings, with a minority and marketability discount of 25%). Exercise price $12.00. Expected term 4.0 years. Expected volatility 42.7% (listed building-products peers). Risk-free rate 3.60% (NZ government bond). Expected dividend yield 2.0%.

<b>Fair value per option at grant date: ${SBP_FV:.2f}</b>. Total for 20,000 options: ${SBP_FV*20000:,.2f}.

Forfeiture assumptions are excluded. Under NZ IFRS 2, the entity estimates the number of options expected to vest and revises that estimate at each reporting date.

<i>J. Tamihana</i>, Director, Kowhai Valuations Limited, 28 July 2025
""")
HD = letterhead("Hardware Direct NZ Limited", ["Unit 4, 22 Manchester Street, Hamilton", "hardwaredirect.example"], "#8A4F00")
doc("Hardware_Direct_Arvo_Buyback_Offer_May2026.pdf", HD, f"""
11 May 2026. Attention: Grant Oduya, Kauri Ridge Joinery

## Arvo Soft-Close Series 2: discontinued range, buy-back offer

As you know, the manufacturer discontinued the Arvo Series 2 drawer system in November 2025. It has been replaced by Series 3, which is not compatible with Series 2 runners or fronts. Spare parts for Series 2 will be supported until December 2026 only.

We can offer to buy back unopened Series 2 stock at <b>25% of your original cost</b>, i.e. $3.55 per unit against your cost of $14.20. This offer is open until 30 June 2026 for up to 1,500 units.

We do not expect any resale market for Series 2 after mid-2026.

Regards, <i>Leon Marsh</i>, Account Manager
""")
MT = letterhead("Matai Timber Supplies Limited", ["44 Te Kowhai Road, Hamilton", "mataitimber.example", "GST 98-765-432"], "#3E5A1F")
doc("Matai_Delivery_Docket_and_Invoice_1Apr2026.pdf", MT, """
## Tax invoice MT-INV-55821 / Delivery docket MT-55821

Invoice date: <b>1 April 2026</b>. Delivered: 1 April 2026, 7:40 am, received by J. Mokoena. Customer: Kauri Ridge Joinery Limited (acct KRJ001). Terms: 20th of the month following.

Rimu veneer MDF 18mm 2400x1200, 30 sheets @ $142.50 = $4,275.00
Hoop pine ply 18mm 2400x1200, 25 sheets @ $86.00 = $2,150.00
ABS edging 1mm, 23.9 rolls @ $68.00 = $1,625.00 (part roll)

Subtotal $8,050.00. GST $1,207.50. <b>Total $9,257.50</b>.

Prices: hoop pine ply 18mm list price $86.00 + GST per sheet (unchanged since January 2026).
""")
WP = letterhead("Waikato Power Co", ["Freepost 1100, Hamilton", "waikatopower.example"], "#1F4F7A")
doc("Waikato_Power_Invoice_Mar2026.pdf", WP, """
## Tax invoice 2026-04-0091837. Business account 448812 (14 Kowhai Road)

Invoice date: <b>9 April 2026</b>. Billing period: 1 March 2026 to 31 March 2026 (31 days).

Energy 41,230 kWh: $4,371.10. Daily fixed charges: $461.90. Electricity Authority levy: $12.00. Network charges: $275.00. Total excl GST: <b>$5,120.00</b>. GST: $768.00. Total: $5,888.00.

Due date: 20 April 2026 (direct debit).
""")
doc("Ute_KRJ19_Sale_Agreement_and_Valuation_Jan2026.pdf", KRJ_LH, f"""
## Agreement for sale of motor vehicle

Date: 22 January 2026. Seller: Kauri Ridge Joinery Limited. Buyer: <b>Daniel Reeve</b>, 18 Hillcrest Road, Cambridge.

Vehicle: 2019 double-cab ute, reg KRJ19, odometer 148,200 km. Price: <b>$16,100.00 including GST</b>, paid by bank transfer 22 January 2026. Sold as is, where is.

Signed: <i>G Oduya</i> for the seller. <i>D Reeve</i>, buyer.

## Attached: trade valuation, Waikato Vehicle Valuers, 9 January 2026

2019 double-cab 4WD ute, 148,000 km, good condition. Retail $23,500 to $25,000. <b>Trade/wholesale value $19,500 to $21,000 including GST.</b>
""")
print("pdfs done")
