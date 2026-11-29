"""Engagement 5 - Kauri Ridge Joinery Limited (fictitious). Single source of truth for all numbers.
Balance date 31 March 2026 (FY2026). Comparative FY2025. NZ IFRS RDR (Tier 2 for-profit). NZ$.
Convention: debit positive, credit negative.
"""
from collections import OrderedDict as OD

def r2(x): return round(x + 0.0, 2)

ENTITY = "Kauri Ridge Joinery Limited"
SHORT = "KRJ"
GST = 0.15
TAX = 0.28

# ---------------------------------------------------------------- chart
# key: (name, section, fs_line)
CHART = OD([
 ("BANK_CHQ", ("Kahikatea Bank - Business Cheque", "BS", "Cash and cash equivalents")),
 ("BANK_SAV", ("Kahikatea Bank - Business Saver", "BS", "Cash and cash equivalents")),
 ("PETTY", ("Petty cash", "BS", "Cash and cash equivalents")),
 ("AR", ("Accounts receivable", "BS", "Trade and other receivables")),
 ("ALLOW", ("Allowance for expected credit losses", "BS", "Trade and other receivables")),
 ("PREPAY", ("Prepayments", "BS", "Trade and other receivables")),
 ("INV", ("Inventory on hand", "BS", "Inventories")),
 ("GST", ("GST", "BS", "GST payable")),
 ("ITAX", ("Income tax", "BS", "Income tax payable / receivable")),
 ("DTA", ("Deferred tax", "BS", "Deferred tax asset")),
 ("SCA_MW", ("Shareholder current account - M Whitfield", "BS", "Shareholder current accounts")),
 ("SCA_GO", ("Shareholder current account - G Oduya", "BS", "Shareholder current accounts")),
 ("PE_COST", ("Plant & equipment - cost", "BS", "Property, plant and equipment")),
 ("PE_AD", ("Plant & equipment - accumulated depreciation", "BS", "Property, plant and equipment")),
 ("MV_COST", ("Motor vehicles - cost", "BS", "Property, plant and equipment")),
 ("MV_AD", ("Motor vehicles - accumulated depreciation", "BS", "Property, plant and equipment")),
 ("OE_COST", ("Office equipment - cost", "BS", "Property, plant and equipment")),
 ("OE_AD", ("Office equipment - accumulated depreciation", "BS", "Property, plant and equipment")),
 ("LI_COST", ("Leasehold improvements - cost", "BS", "Property, plant and equipment")),
 ("LI_AD", ("Leasehold improvements - accumulated depreciation", "BS", "Property, plant and equipment")),
 ("ROU_COST", ("Right-of-use assets - cost", "BS", "Right-of-use assets")),
 ("ROU_AD", ("Right-of-use assets - accumulated depreciation", "BS", "Right-of-use assets")),
 ("CL_COST", ("Customer list (Pacific Cabinetry) - cost", "BS", "Intangible assets")),
 ("CL_AM", ("Customer list - accumulated amortisation & impairment", "BS", "Intangible assets")),
 ("SW_COST", ("Software - KitchenConfig (development)", "BS", "Intangible assets")),
 ("SW_AM", ("Software - accumulated amortisation", "BS", "Intangible assets")),
 ("AP", ("Accounts payable", "BS", "Trade and other payables")),
 ("ACCR", ("Accruals", "BS", "Trade and other payables")),
 ("PAYE", ("PAYE & wages payable", "BS", "Employee entitlements")),
 ("HOL", ("Holiday pay accrual", "BS", "Employee entitlements")),
 ("INC_ADV", ("Customer deposits (income in advance)", "BS", "Contract liabilities")),
 ("CC", ("Business credit card", "BS", "Trade and other payables")),
 ("LOAN", ("Kahikatea Bank - term loan", "BS", "Borrowings")),
 ("HP", ("Hire purchase - Ridgeline Asset Finance", "BS", "Borrowings")),
 ("LL", ("Lease liabilities", "BS", "Lease liabilities")),
 ("SWAP", ("Derivative - interest rate swap", "BS", "Derivative financial instruments")),
 ("CAP", ("Share capital", "BS", "Share capital")),
 ("SBP_RES", ("Share-based payment reserve", "BS", "Share-based payment reserve")),
 ("RE", ("Retained earnings", "BS", "Retained earnings")),
 ("DIV", ("Dividends paid", "BS", "Retained earnings")),
 ("HIST", ("Historical adjustment (Xero conversion)", "BS", "Retained earnings")),
 # P&L
 ("S_KIT", ("Sales - kitchens", "PL", "Revenue")),
 ("S_JOIN", ("Sales - joinery & other", "PL", "Revenue")),
 ("OTH_INC", ("Other income", "PL", "Other income")),
 ("GAIN_DISP", ("Gain/(loss) on disposal of PPE", "PL", "Other income")),
 ("PURCH", ("Purchases - materials", "PL", "Cost of sales")),
 ("STOCK_MOV", ("Inventory movement", "PL", "Cost of sales")),
 ("STOCK_WD", ("Inventory write-down to NRV", "PL", "Cost of sales")),
 ("DWAGES", ("Direct wages", "PL", "Cost of sales")),
 ("SUBCON", ("Subcontractors", "PL", "Cost of sales")),
 ("FREIGHT", ("Freight", "PL", "Cost of sales")),
 ("AWAGES", ("Wages - administration & sales", "PL", "Employee benefits expense")),
 ("SBP", ("Share-based payment expense", "PL", "Employee benefits expense")),
 ("ACC", ("ACC levies", "PL", "Employee benefits expense")),
 ("RENT", ("Rent - premises", "PL", "Occupancy expenses")),
 ("ELEC", ("Electricity", "PL", "Occupancy expenses")),
 ("PHIRE", ("Plant hire", "PL", "Other operating expenses")),
 ("MVLEASE", ("Motor vehicle lease", "PL", "Other operating expenses")),
 ("MVEXP", ("Motor vehicle expenses", "PL", "Other operating expenses")),
 ("INSUR", ("Insurance", "PL", "Other operating expenses")),
 ("REPAIRS", ("Repairs & maintenance", "PL", "Other operating expenses")),
 ("ADVERT", ("Advertising & marketing", "PL", "Other operating expenses")),
 ("ACCTG", ("Accountancy fees", "PL", "Other operating expenses")),
 ("LEGAL", ("Legal fees", "PL", "Other operating expenses")),
 ("BANKFEE", ("Bank fees", "PL", "Other operating expenses")),
 ("OFFICE", ("Office & general", "PL", "Other operating expenses")),
 ("PHONE", ("Telephone & internet", "PL", "Other operating expenses")),
 ("ENT", ("Entertainment", "PL", "Other operating expenses")),
 ("RANDD", ("Research & development expensed", "PL", "Other operating expenses")),
 ("TRAIN", ("Staff training", "PL", "Employee benefits expense")),
 ("BADDEBT", ("Bad debts written off", "PL", "Impairment of receivables")),
 ("ECL", ("Movement in expected credit loss allowance", "PL", "Impairment of receivables")),
 ("FX", ("Foreign exchange (gain)/loss", "PL", "Other operating expenses")),
 ("DEP", ("Depreciation - PPE", "PL", "Depreciation and amortisation")),
 ("DEP_ROU", ("Depreciation - right-of-use assets", "PL", "Depreciation and amortisation")),
 ("AMORT", ("Amortisation - intangibles", "PL", "Depreciation and amortisation")),
 ("IMPAIR", ("Impairment - intangibles", "PL", "Impairment of intangible assets")),
 ("INT_LOAN", ("Interest - term loan & overdraft", "PL", "Finance costs")),
 ("INT_HP", ("Interest - hire purchase", "PL", "Finance costs")),
 ("INT_LEASE", ("Interest - lease liabilities", "PL", "Finance costs")),
 ("FV_SWAP", ("Fair value loss on interest rate swap", "PL", "Finance costs")),
 ("TAX_CUR", ("Income tax expense - current", "PL", "Income tax expense")),
 ("TAX_DEF", ("Income tax expense - deferred", "PL", "Income tax expense")),
])

# ---------------------------------------------------------------- MYOB and Xero charts (system-specific codes and names)
MYOB = OD([  # key -> list of (code, name, share) ; share used where MYOB splits one canonical account
 ("BANK_CHQ", [("1-1110", "Kahikatea Cheque Acct", 1)]),
 ("BANK_SAV", [("1-1120", "Kahikatea Saver", 1)]),
 ("PETTY", [("1-1190", "Petty Cash", 1)]),
 ("AR", [("1-1200", "Trade Debtors", 1)]),
 ("PREPAY", [("1-1300", "Prepayments", 1)]),
 ("INV", [("1-1400", "Stock on Hand", 1)]),
 ("GST", [("2-1310", "GST Collected", None), ("2-1330", "GST Paid", None)]),
 ("ITAX", [("2-1500", "Income Tax Payable", 1)]),
 ("DTA", [("1-1600", "Deferred Tax Asset", 1)]),
 ("SCA_MW", [("2-3110", "Current Acct - M Whitfield", 1)]),
 ("SCA_GO", [("2-3120", "Current Acct - G Oduya", 1)]),
 ("PE_COST", [("1-2110", "Plant & Machinery at Cost", 1)]),
 ("PE_AD", [("1-2120", "Plant & Machinery Accum Dep", 1)]),
 ("MV_COST", [("1-2210", "Motor Vehicles at Cost", 1)]),
 ("MV_AD", [("1-2220", "Motor Vehicles Accum Dep", 1)]),
 ("OE_COST", [("1-2310", "Office Equip & Furniture at Cost", 1)]),
 ("OE_AD", [("1-2320", "Office Equip Accum Dep", 1)]),
 ("LI_COST", [("1-2410", "Leasehold Improvements", 1)]),
 ("LI_AD", [("1-2420", "Leasehold Impr Accum Dep", 1)]),
 ("ROU_COST", [("1-2510", "ROU Asset - Premises", 1)]),
 ("ROU_AD", [("1-2520", "ROU Asset - Accum Dep", 1)]),
 ("CL_COST", [("1-2610", "Customer List - Pacific", 1)]),
 ("CL_AM", [("1-2620", "Customer List - Accum Amort", 1)]),
 ("SW_COST", [("1-2710", "Software Development WIP", 1)]),
 ("AP", [("2-1200", "Trade Creditors", 1)]),
 ("ACCR", [("2-1400", "Accrued Expenses", 1)]),
 ("PAYE", [("2-1610", "PAYE Payable", 0.62), ("2-1620", "Wages Payable", 0.38)]),
 ("HOL", [("2-1650", "Holiday Pay Provision", 1)]),
 ("CC", [("2-1800", "Visa Business Card", 1)]),
 ("LOAN", [("2-2100", "Kahikatea Term Loan", 1)]),
 ("LL", [("2-2300", "Lease Liability - Premises", 1)]),
 ("CAP", [("3-1000", "Share Capital", 1)]),
 ("RE", [("3-8000", "Retained Earnings", 1)]),
 ("S_KIT", [("4-1100", "Sales - Kitchen Installs", 0.81), ("4-1150", "Sales - Kitchen Supply Only", 0.19)]),
 ("S_JOIN", [("4-1200", "Sales - Joinery", 0.74), ("4-1300", "Sales - Other/Repairs", 0.26)]),
 ("OTH_INC", [("8-1000", "Other Income", 1)]),
 ("PURCH", [("5-1100", "Purchases - Timber & Board", 0.58), ("5-1200", "Purchases - Hardware", 0.27), ("5-1300", "Purchases - Benchtops", 0.15)]),
 ("DWAGES", [("5-2100", "Factory Wages", 1)]),
 ("SUBCON", [("5-2200", "Installers - Contract", 1)]),
 ("FREIGHT", [("5-3100", "Freight & Cartage", 1)]),
 ("AWAGES", [("6-1100", "Salaries - Office", 0.55), ("6-1150", "Salaries - Sales", 0.45)]),
 ("ACC", [("6-1300", "ACC Levies", 1)]),
 ("RENT", [("6-2100", "Rent", 1)]),
 ("ELEC", [("6-2200", "Power", 1)]),
 ("PHIRE", [("6-3100", "Equipment Hire", 1)]),
 ("MVLEASE", [("6-3150", "Vehicle Lease", 1)]),
 ("MVEXP", [("6-3210", "Vehicle - Fuel", 0.66), ("6-3220", "Vehicle - R&M", 0.21), ("6-3230", "Vehicle - Rego & RUC", 0.13)]),
 ("INSUR", [("6-4100", "Insurance", 1)]),
 ("REPAIRS", [("6-4200", "Repairs & Maintenance", 1)]),
 ("ADVERT", [("6-4300", "Advertising", 1)]),
 ("ACCTG", [("6-5100", "Accounting Fees", 1)]),
 ("LEGAL", [("6-5200", "Legal Fees", 1)]),
 ("BANKFEE", [("6-5300", "Bank Charges", 1)]),
 ("OFFICE", [("6-6100", "Office Expenses", 0.6), ("6-6150", "Printing & Stationery", 0.4)]),
 ("PHONE", [("6-6200", "Telephone & Internet", 1)]),
 ("ENT", [("6-6300", "Entertainment", 1)]),
 ("DEP", [("6-8100", "Depreciation", 1)]),
 ("DEP_ROU", [("6-8150", "Depreciation - ROU", 1)]),
 ("AMORT", [("6-8200", "Amortisation", 1)]),
 ("INT_LOAN", [("6-9100", "Interest - Bank", 1)]),
 ("INT_LEASE", [("6-9150", "Interest - Lease", 1)]),
 ("DIV", [("3-9000", "Dividends Paid", 1)]),
 ("STOCK_MOV", [("5-1900", "Stock Movement", 1)]),
 ("BADDEBT", [("6-7100", "Bad Debts", 1)]),
 ("TAX_CUR", [("9-1000", "Income Tax Expense - Current", 1)]),
 ("TAX_DEF", [("9-1100", "Income Tax Expense - Deferred", 1)]),
])

XERO = OD([
 ("BANK_CHQ", [("090", "Business Cheque Account", 1)]),
 ("BANK_SAV", [("091", "Business Saver", 1)]),
 ("PETTY", [("092", "Petty Cash", 1)]),
 ("AR", [("610", "Accounts Receivable", 1)]),
 ("PREPAY", [("620", "Prepayments", 1)]),
 ("INV", [("630", "Inventory", 1)]),
 ("GST", [("820", "GST", 1)]),
 ("ITAX", [("830", "Income Tax", 1)]),
 ("DTA", [("640", "Deferred Tax Asset", 1)]),
 ("SCA_MW", [("880", "Shareholder Current Account - Mere", 1)]),
 ("SCA_GO", [("881", "Shareholder Current Account - Grant", 1)]),
 ("PE_COST", [("710", "Plant and Machinery", 1)]),
 ("PE_AD", [("711", "Less Accumulated Depreciation on Plant", 1)]),
 ("MV_COST", [("720", "Motor Vehicles", 1)]),
 ("MV_AD", [("721", "Less Accumulated Depreciation on Motor Vehicles", 1)]),
 ("OE_COST", [("730", "Office Equipment", 1)]),
 ("OE_AD", [("731", "Less Accumulated Depreciation on Office Equipment", 1)]),
 ("LI_COST", [("740", "Leasehold Improvements", 1)]),
 ("LI_AD", [("741", "Less Accumulated Depreciation on Leasehold Improvements", 1)]),
 ("ROU_COST", [("750", "Right of Use Asset", 1)]),
 ("ROU_AD", [("751", "Less Accumulated Depreciation ROU", 1)]),
 ("CL_COST", [("760", "Intangibles - Customer List", 1)]),
 ("CL_AM", [("761", "Less Accumulated Amortisation", 1)]),
 ("SW_COST", [("765", "Software Development (KitchenConfig)", 1)]),
 ("AP", [("800", "Accounts Payable", 1)]),
 ("ACCR", [("810", "Accruals", 1)]),
 ("PAYE", [("825", "PAYE Payable", 0.62), ("826", "Wages Payable", 0.38)]),
 ("HOL", [("827", "Holiday Pay Accrual", 1)]),
 ("CC", [("850", "Kahikatea Visa Business", 1)]),
 ("LOAN", [("900", "Loan - Kahikatea", 1)]),
 ("LL", [("910", "Lease Liability", 1)]),
 ("CAP", [("970", "Share Capital", 1)]),
 ("RE", [("960", "Retained Earnings", 1)]),
 ("HIST", [("840", "Historical Adjustment", 1)]),
 ("DIV", [("980", "Dividends Paid", 1)]),
 ("S_KIT", [("200", "Sales - Kitchens", 1)]),
 ("S_JOIN", [("210", "Sales - Joinery", 1)]),
 ("OTH_INC", [("260", "Other Revenue", 1)]),
 ("PURCH", [("300", "Purchases", 1)]),
 ("DWAGES", [("310", "Wages - Factory", 1)]),
 ("SUBCON", [("320", "Subcontractors", 1)]),
 ("FREIGHT", [("325", "Freight & Courier", 1)]),
 ("AWAGES", [("477", "Wages and Salaries", 1)]),
 ("ACC", [("478", "ACC Levies", 1)]),
 ("RENT", [("469", "Rent", 1)]),
 ("ELEC", [("445", "Light, Power, Heating", 1)]),
 ("PHIRE", [("471", "Equipment Hire", 1)]),
 ("MVLEASE", [("472", "Vehicle Lease Payments", 1)]),
 ("MVEXP", [("449", "Motor Vehicle Expenses", 1)]),
 ("INSUR", [("433", "Insurance", 1)]),
 ("REPAIRS", [("473", "Repairs and Maintenance", 1)]),
 ("ADVERT", [("400", "Advertising", 1)]),
 ("ACCTG", [("412", "Consulting & Accounting", 1)]),
 ("LEGAL", [("441", "Legal expenses", 1)]),
 ("BANKFEE", [("404", "Bank Fees", 1)]),
 ("OFFICE", [("453", "Office Expenses", 0.6), ("461", "Printing & Stationery", 0.4)]),
 ("PHONE", [("489", "Telephone & Internet", 1)]),
 ("ENT", [("420", "Entertainment", 1)]),
 ("INT_LOAN", [("437", "Interest Expense", 1)]),
])

# ---------------------------------------------------------------- Opening balances 1 April 2025 (PY final, as issued, posted in MYOB)

# --- Premises lease (NZ IFRS 16), commenced 1 Apr 2022, 108 monthly payments in advance
PREM_START_PMT = 13000.00
PREM_RATE = 0.065
PREM_N = 108
def pv_due(pmt, r_m, n):
    return pmt * (1 - (1 + r_m) ** -n) / r_m * (1 + r_m)

def lease_schedule_in_advance(pv0, pmts, r_m):
    """pmts: list of payments at start of each month. returns list of dicts per month: open, pmt, interest, close."""
    rows = []
    bal = pv0
    for i, p in enumerate(pmts):
        o = bal
        after = o - p
        intr = after * r_m
        bal = after + intr
        rows.append(dict(m=i, open=o, pmt=p, interest=intr, close=bal))
    return rows

r_p = PREM_RATE / 12
PREM_PV0 = pv_due(PREM_START_PMT, r_p, PREM_N)
_prem_py = lease_schedule_in_advance(PREM_PV0, [PREM_START_PMT] * 36, r_p)   # Apr22 - Mar25
LL_PREM_0325 = _prem_py[-1]["close"]
ROU_PREM_COST = PREM_PV0
ROU_PREM_AD_0325 = PREM_PV0 / PREM_N * 36
# FY26 Apr-Sep at 13,000 ; remeasure 1 Oct 2025: 66 payments of 13,700 remain
_prem_h1 = lease_schedule_in_advance(LL_PREM_0325, [PREM_START_PMT] * 6, r_p)
LL_PREM_0925 = _prem_h1[-1]["close"]
PREM_NEW_PMT = 13700.00
PREM_REMEAS_PV = pv_due(PREM_NEW_PMT, r_p, 66)
PREM_REMEAS_ADJ = PREM_REMEAS_PV - LL_PREM_0925
_prem_h2 = lease_schedule_in_advance(PREM_REMEAS_PV, [PREM_NEW_PMT] * 6, r_p)
LL_PREM_0326 = _prem_h2[-1]["close"]
PREM_INT_H1 = sum(x["interest"] for x in _prem_h1)
PREM_INT_H2 = sum(x["interest"] for x in _prem_h2)
ROU_PREM_DEP_MTH_H1 = PREM_PV0 / PREM_N
ROU_PREM_DEP_H1 = ROU_PREM_DEP_MTH_H1 * 6
ROU_PREM_NBV_0925 = PREM_PV0 - ROU_PREM_AD_0325 - ROU_PREM_DEP_H1
ROU_PREM_DEP_MTH_H2 = (ROU_PREM_NBV_0925 + PREM_REMEAS_ADJ) / 66
ROU_PREM_DEP_H2 = ROU_PREM_DEP_MTH_H2 * 6
# remaining (Apr26-Mar27) for current portion
_prem_next = lease_schedule_in_advance(LL_PREM_0326, [PREM_NEW_PMT] * 60, r_p)
LL_PREM_CURRENT = LL_PREM_0326 - _prem_next[11]["close"]

# --- Ute leases (2 utes) commenced 1 Aug 2025, 36 monthly payments in advance of 2,700 (2 x 1,350), IBR 8.5%
UTE_PMT = 2700.00
UTE_RATE = 0.085
r_u = UTE_RATE / 12
UTE_PV0 = pv_due(UTE_PMT, r_u, 36)
_ute = lease_schedule_in_advance(UTE_PV0, [UTE_PMT] * 36, r_u)
UTE_INT_H1 = sum(x["interest"] for x in _ute[0:2])     # Aug, Sep
UTE_INT_H2 = sum(x["interest"] for x in _ute[2:8])     # Oct-Mar
LL_UTE_0326 = _ute[7]["close"]
LL_UTE_CURRENT = LL_UTE_0326 - _ute[19]["close"]
UTE_DEP_MTH = UTE_PV0 / 36
UTE_DEP_FY = UTE_DEP_MTH * 8

# --- CNC router on hire purchase (PY ERROR: never capitalised; instalments expensed to plant hire)
HP_COST = 186000.00
HP_GST = 27900.00          # paid as deposit, claimed in Feb 2025 GST return (correct)
HP_RATE = 0.0995
r_h = HP_RATE / 12
HP_N = 48
HP_PMT = r2(HP_COST * r_h / (1 - (1 + r_h) ** -HP_N))
def hp_schedule():
    rows = []; bal = HP_COST
    # contract 1 Feb 2025; interest accrues monthly; instalment paid 1st of following month (first 1 Mar 2025)
    months = []
    y, m = 2025, 2
    for i in range(HP_N):
        intr = r2(bal * r_h)
        pmt = HP_PMT if i < HP_N - 1 else r2(bal + intr)
        o = bal
        bal = r2(bal + intr - pmt)
        rows.append(dict(month=f"{y}-{m:02d}", open=o, interest=intr, pmt_date=f"1/{(m % 12) + 1:02d}/{y + (1 if m == 12 else 0)}", pmt=pmt, close=bal))
        m += 1
        if m == 13: m, y = 1, y + 1
    return rows
HP_SCHED = hp_schedule()
# month index 0=Feb25 interest, paid 1 Mar 25. At 31 Mar 2025: interest Feb+Mar accrued, 1 payment made.
HP_BAL_0325 = r2(HP_SCHED[1]["open"] + HP_SCHED[1]["interest"])     # after Mar interest, before 1 Apr payment
HP_INT_PY = r2(HP_SCHED[0]["interest"] + HP_SCHED[1]["interest"])
HP_INSTAL_PY = HP_PMT                    # 1 instalment (1 Mar 2025) expensed in PY
HP_INT_FY26 = r2(sum(HP_SCHED[i]["interest"] for i in range(2, 14)))   # Apr25..Mar26 interest
HP_INSTAL_FY26 = r2(HP_PMT * 12)         # 1 Apr 2025 .. 1 Mar 2026
HP_BAL_0326 = r2(HP_BAL_0325 + HP_INT_FY26 - HP_INSTAL_FY26)
# check
assert abs(HP_BAL_0326 - r2(HP_SCHED[13]["open"] + HP_SCHED[13]["interest"])) < 0.05
# current portion = principal reduction over next 12 instalments (1 Apr 2026 - 1 Mar 2027)
HP_BAL_0327 = r2(HP_SCHED[25]["open"] + HP_SCHED[25]["interest"])
HP_CURRENT = r2(HP_BAL_0326 - HP_BAL_0327)
HP_DEP_PY = r2(HP_COST * 0.20 * 2 / 12)
HP_DEP_FY26 = r2((HP_COST - HP_DEP_PY) * 0.20)
HP_PY_PROFIT_EFFECT = r2(HP_INSTAL_PY - HP_DEP_PY - HP_INT_PY)   # +ve = PY profit increases

# --- Fixed asset register (DV, monthly)
FAR = [
 # id, class, desc, acquired, cost, accum_0325, rate, note
 ("P01", "PE", "Panel saw - sliding table", "2016-05-12", 145000, 92000, 0.13),
 ("P02", "PE", "Edgebander (2018)", "2018-03-02", 98000, 51000, 0.16),
 ("P03", "PE", "Spray booth & extraction", "2019-07-19", 165000, 63000, 0.10),
 ("P04", "PE", "Dust extraction system", "2017-09-01", 72000, 41000, 0.13),
 ("P05", "PE", "Forklift 2.5t", "2020-02-14", 48000, 18500, 0.20),
 ("P06", "PE", "CNC machining centre (5-axis)", "2021-06-30", 412000, 128000, 0.16),
 ("P07", "PE", "Workshop tools & benches (pooled)", "2019-04-01", 86000, 29000, 0.25),
 ("P08", "PE", "Compressor & air reticulation", "2022-08-10", 39000, 6500, 0.16),
 ("P09", "PE", "Carcass clamp & assembly press", "2023-10-05", 175000, 9000, 0.13),
 ("V01", "MV", "2019 double-cab ute (KRJ19)", "2019-03-20", 42000, 22800, 0.30),
 ("V02", "MV", "2021 panel van (KRJ21)", "2021-04-08", 58000, 24700, 0.30),
 ("V03", "MV", "2018 4.5t delivery truck (KRJ18)", "2018-06-15", 86000, 49000, 0.30),
 ("O01", "OE", "Computers & CAD workstations", "2022-11-01", 22400, 17100, 0.50),
 ("O02", "OE", "Office furniture & fitout", "2020-09-01", 25800, 14300, 0.13),
 ("L01", "LI", "Factory fit-out - 14 Kowhai Rd", "2022-04-01", 210000, 64000, 0.10),
]
NEW_EDGEBANDER = ("P10", "PE", "Edgebander - new (replaces P02 capacity)", "2025-11-14", 48500, 0, 0.16)  # 5 months Nov-Mar
ROUTER = ("P11", "PE", "CNC router - Ridgeline HP (not on client FAR)", "2025-02-01", HP_COST, HP_DEP_PY, 0.20)
V01_SALE_DATE = "2026-01-22"; V01_PROCEEDS_INCL = 16100.00; V01_PROCEEDS = r2(V01_PROCEEDS_INCL / 1.15)

def annual_dep(cost, accum, rate): return r2((cost - accum) * rate)
FAR_CALC = []
for a in FAR:
    aid, cls, desc, acq, cost, ad0, rate = a
    ann = annual_dep(cost, ad0, rate)
    h1 = r2(ann * 6 / 12)
    if aid == "V01":
        h2 = r2(ann * 3 / 12)   # Oct-Dec, sold Jan 2026 (monthly to month before sale - policy: dep to date of disposal month start)
    else:
        h2 = r2(ann * 6 / 12)
    FAR_CALC.append(dict(id=aid, cls=cls, desc=desc, acq=acq, cost=cost, ad0=ad0, rate=rate, h1=h1, h2=h2))
p10_ann = r2(48500 * 0.16)
FAR_CALC.append(dict(id="P10", cls="PE", desc=NEW_EDGEBANDER[2], acq=NEW_EDGEBANDER[3], cost=48500, ad0=0, rate=0.16, h1=0, h2=r2(p10_ann * 5 / 12)))
FAR_CALC.append(dict(id="P11", cls="PE", desc=ROUTER[2], acq=ROUTER[3], cost=HP_COST, ad0=HP_DEP_PY, rate=0.20, h1=r2(HP_DEP_FY26 / 2), h2=r2(HP_DEP_FY26 - r2(HP_DEP_FY26 / 2)), router=True))

def dep_by_class(half, include_router):
    out = {"PE": 0, "MV": 0, "OE": 0, "LI": 0}
    for a in FAR_CALC:
        if a.get("router") and not include_router: continue
        out[a["cls"]] = r2(out[a["cls"]] + a[half])
    return out
DEP_H1 = dep_by_class("h1", False)      # recorded in MYOB
DEP_H2_EXCL_ROUTER = dep_by_class("h2", False)
V01 = [a for a in FAR_CALC if a["id"] == "V01"][0]
V01_AD_AT_SALE = r2(V01["ad0"] + V01["h1"] + V01["h2"])
V01_NBV = r2(V01["cost"] - V01_AD_AT_SALE)
V01_GAIN = r2(V01_PROCEEDS - V01_NBV)

# --- Customer list (acquired 1 Apr 2023, 60,000, 10 yrs SL)
CL_COST_V = 60000.0; CL_AM_0325 = 12000.0; CL_AM_H1 = 3000.0; CL_AM_H2 = 3000.0
CL_RECOVERABLE = 12000.0
CL_IMPAIR = r2(CL_COST_V - CL_AM_0325 - CL_AM_H1 - CL_AM_H2 - CL_RECOVERABLE)

# --- Software development (KitchenConfig) capitalised by bookkeeper
SW_ITEMS = [
 # date, supplier, description, amount excl GST, phase (truth)
 ("2025-04-18", "Pūriri Digital Ltd", "Discovery workshop & market research - online configurator concept", 9800.00, "research"),
 ("2025-05-30", "Pūriri Digital Ltd", "Feasibility study & technology options report", 8700.00, "research"),
 ("2025-07-31", "Pūriri Digital Ltd", "Sprint 1-3 build: configurator engine (milestone 1)", 32500.00, "development"),
 ("2025-08-29", "Internal", "Capitalised staff time - CAD designer (J. Mokoena) Aug", 6400.00, "development"),
 ("2025-09-30", "Pūriri Digital Ltd", "Sprint 4-6 build: pricing & quoting module (milestone 2)", 29800.00, "development"),
 ("2025-10-31", "Internal", "Capitalised staff time - CAD designer Sep-Oct", 9600.00, "development"),
 ("2025-11-28", "Pūriri Digital Ltd", "Sprint 7-8: integration with Xero quotes, UAT", 21200.00, "development"),
 ("2025-12-12", "Pūriri Digital Ltd", "Staff training sessions - sales team", 6200.00, "training"),
 ("2026-01-30", "Pūriri Digital Ltd", "Go-live support & hosting setup (go-live 1 Feb 2026)", 8000.00, "development"),
 ("2026-02-20", "Tui Creative Agency", "Launch campaign - social & radio for KitchenConfig", 9800.00, "marketing"),
]
SW_TOTAL = r2(sum(x[3] for x in SW_ITEMS))
SW_CAPITALISABLE = r2(sum(x[3] for x in SW_ITEMS if x[4] == "development"))
SW_EXPENSE_RESEARCH = r2(sum(x[3] for x in SW_ITEMS if x[4] == "research"))
SW_EXPENSE_TRAIN = r2(sum(x[3] for x in SW_ITEMS if x[4] == "training"))
SW_EXPENSE_MKT = r2(sum(x[3] for x in SW_ITEMS if x[4] == "marketing"))
SW_H1 = r2(sum(x[3] for x in SW_ITEMS if x[0] < "2025-10-01"))
SW_H2 = r2(SW_TOTAL - SW_H1)
SW_AMORT = r2(SW_CAPITALISABLE / 5 * 2 / 12)     # 5 yrs SL from 1 Feb 2026

# --- Share-based payments (equity-settled options, granted 1 Jul 2025, vest 1 Jul 2028 on service)
SBP_GRANTS = [("Hemi Walker", "Production Manager", 12000, "employed"), ("Kate Lindqvist", "Sales Manager", 8000, "resigned 20 Feb 2026 - forfeited")]
SBP_FV = 3.40; SBP_EXERCISE = 12.00
SBP_EXPENSE = r2(12000 * SBP_FV * 9 / 36)

# --- Swap: pay fixed 4.10% on 500,000, 1 Jul 2025 - 1 Jul 2028. MTM 31 Mar 2026 per bank
SWAP_MTM = -8640.00

# --- FX: EUR creditor Beschlag Werk GmbH
EUR_AMT = 28400.00; EUR_RATE_TXN = 0.5450; EUR_RATE_YE = 0.5210
EUR_NZD_BOOKED = r2(EUR_AMT / EUR_RATE_TXN)
EUR_NZD_YE = r2(EUR_AMT / EUR_RATE_YE)
FX_LOSS = r2(EUR_NZD_YE - EUR_NZD_BOOKED)

# --- Receivables
TE_AWA_31MAR = 67850.00; TE_AWA_RECEIPT_APR = 14950.00
TE_AWA_UNPAID = r2(TE_AWA_31MAR - TE_AWA_RECEIPT_APR)
ECL_TE_AWA = r2(TE_AWA_UNPAID / 1.15)   # excl GST (GST recoverable on write-off)
SANDSPIT = 11730.00
SANDSPIT_EXCL = r2(SANDSPIT / 1.15); SANDSPIT_GST = r2(SANDSPIT - SANDSPIT_EXCL)
CUST_DEPOSITS = 96400.00   # credit balances in AR at 31 Mar 2026
CUST_DEPOSITS_PY = 88000.00

# --- Inventory
INV_BOOK = 642500.00

# --- Accruals FY26
ACCR_ITEMS = [("Accountancy - FY2026 compilation & tax (Harrow Tane & Co quote)", 19500.00, "ACCTG"),
              ("Power - March 2026 (Waikato Power Co inv. dated 9 Apr 2026)", 5120.00, "ELEC"),
              ("Wages - 27-31 March 2026 (paid 9 Apr)", 23400.00, "DWAGES")]
HOL_PER_PAYROLL = 104850.00
HOL_PY = 96200.00

# --- Holiday pay etc fine. Duplicate power payment
DUP_POWER = 2860.00; DUP_POWER_EXCL = r2(2860 / 1.15); DUP_POWER_GST = r2(2860 - DUP_POWER_EXCL)

# ---------------------------------------------------------------- Opening TB 1 Apr 2025 (PY as issued)
OPEN = OD()
OPEN["BANK_CHQ"] = 84350.00
OPEN["BANK_SAV"] = 120000.00
OPEN["PETTY"] = 300.00
OPEN["AR"] = 712480.00
OPEN["PREPAY"] = 18600.00
OPEN["INV"] = INV_BOOK
OPEN["GST"] = -48920.00
OPEN["ITAX"] = -62400.00
OPEN["SCA_MW"] = -45000.00
OPEN["SCA_GO"] = -12500.00
for cls, ck, ak in (("PE", "PE_COST", "PE_AD"), ("MV", "MV_COST", "MV_AD"), ("OE", "OE_COST", "OE_AD"), ("LI", "LI_COST", "LI_AD")):
    OPEN[ck] = float(sum(a[4] for a in FAR if a[1] == cls))
    OPEN[ak] = -float(sum(a[5] for a in FAR if a[1] == cls))
OPEN["ROU_COST"] = r2(ROU_PREM_COST)
OPEN["ROU_AD"] = -r2(ROU_PREM_AD_0325)
OPEN["CL_COST"] = CL_COST_V
OPEN["CL_AM"] = -CL_AM_0325
OPEN["SW_COST"] = 0.0
OPEN["AP"] = -386400.00
OPEN["ACCR"] = 0.0          # PY accruals (42,300) reversed 1 Apr 2025 - shown net within H1 expenses
OPEN["PAYE"] = -58700.00
OPEN["HOL"] = -HOL_PY
OPEN["CC"] = -6850.00
OPEN["LOAN"] = -780000.00
OPEN["LL"] = -r2(LL_PREM_0325)
# Deferred tax asset PY: holiday pay + (lease liab - ROU)
DTA_PY = r2(TAX * (HOL_PY + (LL_PREM_0325 - (ROU_PREM_COST - ROU_PREM_AD_0325))))
OPEN["DTA"] = DTA_PY
OPEN["CAP"] = -100000.00
OPEN["RE"] = 0.0
OPEN["RE"] = -r2(sum(OPEN.values()))   # retained earnings plug
RE_OPEN_AS_ISSUED = OPEN["RE"]

# ---------------------------------------------------------------- H1 (MYOB, Apr-Sep 2025) P&L as recorded
H1PL = OD([
 ("S_KIT", -2610000.00), ("S_JOIN", -410000.00), ("OTH_INC", -1850.00),
 ("PURCH", 1388000.00), ("DWAGES", 618000.00), ("SUBCON", 112000.00), ("FREIGHT", 33800.00),
 ("AWAGES", 198000.00), ("ACC", 15800.00),
 ("RENT", 78000.00), ("ELEC", 30400.00),
 ("PHIRE", r2(HP_PMT * 6 + 3100.00)), ("MVLEASE", 5400.00),
 ("MVEXP", 47400.00), ("INSUR", 23100.00), ("REPAIRS", 19800.00), ("ADVERT", 14600.00),
 ("ACCTG", 2400.00), ("LEGAL", 1800.00), ("BANKFEE", 3200.00), ("OFFICE", 24100.00), ("PHONE", 6300.00), ("ENT", 4100.00),
 ("DEP", r2(sum(DEP_H1.values()))), ("AMORT", CL_AM_H1),
 ("INT_LOAN", 29800.00),
])
H2PL = OD([
 ("S_KIT", -2470000.00), ("S_JOIN", -350000.00), ("OTH_INC", -r2(2300.00 + V01_PROCEEDS)),
 ("PURCH", 1355000.00), ("DWAGES", 604000.00), ("SUBCON", 121500.00), ("FREIGHT", 31900.00),
 ("AWAGES", 201500.00), ("ACC", 0.0),
 ("RENT", 82200.00), ("ELEC", r2(28500.00 + DUP_POWER_EXCL)),
 ("PHIRE", r2(HP_PMT * 6 + 2450.00)), ("MVLEASE", 16200.00),
 ("MVEXP", 45300.00), ("INSUR", 23100.00), ("REPAIRS", 21400.00), ("ADVERT", 12900.00),
 ("ACCTG", 3600.00), ("LEGAL", 5600.00), ("BANKFEE", 3400.00), ("OFFICE", 25700.00), ("PHONE", 6500.00), ("ENT", 5300.00),
 ("INT_LOAN", r2(27100.00 + 3900.00)),
])
H1_PROFIT = -r2(sum(H1PL.values()))
H2_PROFIT = -r2(sum(H2PL.values()))

# ---------------------------------------------------------------- MYOB BS at 30 Sep 2025 (true cashbook values)
BS0925 = OD()
BS0925["BANK_SAV"] = 60000.00
BS0925["PETTY"] = 300.00
BS0925["AR"] = 701200.00
BS0925["PREPAY"] = 18600.00
BS0925["INV"] = INV_BOOK
BS0925["GST"] = -51300.00
BS0925["ITAX"] = -14400.00
BS0925["SCA_MW"] = -45000.00
BS0925["SCA_GO"] = -12500.00
BS0925["PE_COST"] = OPEN["PE_COST"]; BS0925["PE_AD"] = r2(OPEN["PE_AD"] - DEP_H1["PE"])
BS0925["MV_COST"] = OPEN["MV_COST"]; BS0925["MV_AD"] = r2(OPEN["MV_AD"] - DEP_H1["MV"])
BS0925["OE_COST"] = OPEN["OE_COST"]; BS0925["OE_AD"] = r2(OPEN["OE_AD"] - DEP_H1["OE"])
BS0925["LI_COST"] = OPEN["LI_COST"]; BS0925["LI_AD"] = r2(OPEN["LI_AD"] - DEP_H1["LI"])
BS0925["ROU_COST"] = OPEN["ROU_COST"]; BS0925["ROU_AD"] = OPEN["ROU_AD"]
BS0925["CL_COST"] = CL_COST_V; BS0925["CL_AM"] = r2(-CL_AM_0325 - CL_AM_H1)
BS0925["SW_COST"] = SW_H1
BS0925["DTA"] = OPEN["DTA"]
BS0925["AP"] = -402600.00
BS0925["ACCR"] = 0.0
BS0925["PAYE"] = -61200.00
BS0925["HOL"] = -HOL_PY
BS0925["CC"] = -7420.00
BS0925["LOAN"] = -720000.00
BS0925["LL"] = OPEN["LL"]
BS0925["CAP"] = -100000.00
BS0925["RE"] = RE_OPEN_AS_ISSUED
# bank cheque plug: assets - liabilities = equity (RE incl H1 profit)
BS0925["BANK_CHQ"] = 0.0
BS0925["BANK_CHQ"] = r2(-(sum(BS0925.values()) - H1_PROFIT))
MYOB_TB_0925 = OD(list(BS0925.items()) + list(H1PL.items()))
assert abs(sum(MYOB_TB_0925.values())) < 0.01, sum(MYOB_TB_0925.values())

# ---------------------------------------------------------------- Xero conversion at 1 Oct 2025 (with errors)
PE_AD_TRUE_0925 = BS0925["PE_AD"]
# keying transposition: swap two digits of the thousands
_t = f"{-PE_AD_TRUE_0925:.2f}"
def transpose(s):
    # swap the 2nd and 3rd digits e.g. 4 8 6,xxx -> 4 6 8,xxx
    d = list(s); d[1], d[2] = d[2], d[1]; return "".join(d)
PE_AD_KEYED = -float(transpose(_t))
CONV_AD_ERR = r2(PE_AD_KEYED - PE_AD_TRUE_0925)   # positive => accum depn understated (less credit)
BANK_STMT_0925 = r2(BS0925["BANK_CHQ"] + DUP_POWER)
CONV = OD((k, v) for k, v in BS0925.items())
CONV["PE_AD"] = PE_AD_KEYED
CONV["BANK_CHQ"] = BANK_STMT_0925
CONV["SW_COST"] = SW_H1
CONV["HIST"] = 0.0
CONV["HIST"] = -r2(sum(CONV.values()))
assert abs(CONV["HIST"] - (-(H1_PROFIT + CONV_AD_ERR + DUP_POWER))) < 0.02

# ---------------------------------------------------------------- Xero closing BS at 31 Mar 2026 (as recorded)
XBS = OD()
XBS["BANK_SAV"] = 5000.00
XBS["PETTY"] = 300.00
AR_DEBIT_BALANCES = None  # set in receivables listing
XBS["AR"] = 662700.00
XBS["PREPAY"] = 18600.00
XBS["INV"] = INV_BOOK
XBS["GST"] = -44870.00
XBS["ITAX"] = 96000.00
XBS["SCA_MW"] = -12000.00
XBS["SCA_GO"] = 27500.00
XBS["PE_COST"] = r2(OPEN["PE_COST"] + 48500)
XBS["PE_AD"] = PE_AD_KEYED
XBS["MV_COST"] = OPEN["MV_COST"]; XBS["MV_AD"] = BS0925["MV_AD"]
XBS["OE_COST"] = OPEN["OE_COST"]; XBS["OE_AD"] = BS0925["OE_AD"]
XBS["LI_COST"] = OPEN["LI_COST"]; XBS["LI_AD"] = BS0925["LI_AD"]
XBS["ROU_COST"] = OPEN["ROU_COST"]; XBS["ROU_AD"] = OPEN["ROU_AD"]
XBS["CL_COST"] = CL_COST_V; XBS["CL_AM"] = BS0925["CL_AM"]
XBS["SW_COST"] = SW_TOTAL
XBS["DTA"] = OPEN["DTA"]
XBS["AP"] = -296450.00
XBS["ACCR"] = 0.0
XBS["PAYE"] = -63900.00
XBS["HOL"] = -HOL_PY
XBS["CC"] = -8960.00
XBS["LOAN"] = -660000.00
XBS["LL"] = OPEN["LL"]
XBS["CAP"] = -100000.00
XBS["RE"] = RE_OPEN_AS_ISSUED
XBS["HIST"] = CONV["HIST"]
DIVIDEND = 220000.00
XBS["DIV"] = DIVIDEND
XBS["BANK_CHQ"] = 0.0
XBS["BANK_CHQ"] = r2(-(sum(XBS.values()) - H2_PROFIT))
XERO_TB_0326 = OD(list(XBS.items()) + list(H2PL.items()))
assert abs(sum(XERO_TB_0326.values())) < 0.01

# ---------------------------------------------------------------- GST returns: sales side derived from the ledgers
# Net payable per period is fixed (Aug-Sep and Feb-Mar tie to the GST balances at 30/9 and 31/3). GST on sales is
# 15% of the half-year's ledger sales, other income and (Dec-Jan) the ute sale; purchases are the balancing figure.
def _gst_returns():
    nets = [("Apr-May 2025", "MYOB", 52210.25, "28/06/2025"), ("Jun-Jul 2025", "MYOB", 50884.25, "28/08/2025"),
            ("Aug-Sep 2025", "MYOB", -BS0925["GST"], "28/10/2025"), ("Oct-Nov 2025", "Xero", 48641.78, "15/01/2026"),
            ("Dec 2025-Jan 2026", "Xero", 33408.14, "28/02/2026"), ("Feb-Mar 2026", "Xero", -XBS["GST"], "7/05/2026")]
    h1 = -r2(H1PL["S_KIT"] + H1PL["S_JOIN"] + H1PL["OTH_INC"])
    h2 = -r2(H2PL["S_KIT"] + H2PL["S_JOIN"] + H2PL["OTH_INC"] + V01_PROCEEDS)   # ute added to its own period below
    sales = [r2(h1 * 0.3377), r2(h1 * 0.3262)]
    sales.append(r2(h1 - sum(sales)))
    later = [r2(h2 * 0.3563), r2(h2 * 0.2991)]
    later.append(r2(h2 - sum(later)))
    later[1] = r2(later[1] + V01_PROCEEDS)
    rows = []
    for (period, system, net, filed), s in zip(nets, sales + later):
        out_tax = r2(s * GST)
        rows.append([period, system, out_tax, -r2(out_tax - net), r2(net), filed])
    return rows
GST_RETURNS = _gst_returns()

UNPRESENTED_0326 = [("Chq 004518 Matai Timber Supplies", 9840.00), ("Online pmt - Coastline Freight 30/3", 2565.40)]
BANK_STMT_0326 = r2(XBS["BANK_CHQ"] + sum(x[1] for x in UNPRESENTED_0326))
