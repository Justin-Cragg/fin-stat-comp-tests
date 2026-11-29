"""Single source of truth for Engagement 02 - Ridgeline Surveying & Planning Limited.
All figures NZ$. CY = year ended 31 March 2026, PY = 31 March 2025, PPY = 31 March 2024.
"""
from datetime import date
from collections import OrderedDict

def r2(x):
    return round(x + 0.0000001, 2)

TAX_RATE = 0.28

# ---------------------------------------------------------------- chart of accounts
# code: (name, type, FS line)
FS_LINES_PL = [
    "Revenue from services", "Direct project costs", "Other income", "Finance income",
    "Employee benefits expense", "Occupancy costs", "Motor vehicle expenses", "Depreciation",
    "Administration and general expenses", "Finance costs", "Income tax expense",
]
FS_LINES_BS = [
    "Cash and cash equivalents", "Trade and other receivables", "Accrued income (work in progress)",
    "Prepayments", "GST receivable", "Income tax receivable", "Advance to shareholder",
    "Property, plant and equipment",
    "Bank overdraft", "Trade and other payables", "Income in advance", "Employee entitlements",
    "GST payable", "Income tax payable", "Shareholder current accounts",
    "Term loan - current portion", "Related party loan - current",
    "Term loan - non-current portion", "Related party loan - non-current",
    "Share capital", "Retained earnings", "Dividends",
]

COA = OrderedDict([
    ("1000", ("Harbour Bank - Business Cheque", "Bank", "Cash and cash equivalents")),
    ("1010", ("Harbour Bank - Business Visa", "Bank", "Trade and other payables")),
    ("1020", ("Coastal Savings Bank - Business Saver", "Bank", "Cash and cash equivalents")),
    ("1100", ("Accounts Receivable", "Current Asset", "Trade and other receivables")),
    ("1110", ("Accrued Income / Work in Progress", "Current Asset", "Accrued income (work in progress)")),
    ("1120", ("Prepayments", "Current Asset", "Prepayments")),
    ("1200", ("GST", "Current Liability", "GST payable")),
    ("1210", ("Income Tax", "Current Liability", "Income tax payable")),
    ("1300", ("Office Fit-out - Cost", "Fixed Asset", "Property, plant and equipment")),
    ("1305", ("Office Fit-out - Accum Depn", "Fixed Asset", "Property, plant and equipment")),
    ("1310", ("Survey Equipment - Cost", "Fixed Asset", "Property, plant and equipment")),
    ("1315", ("Survey Equipment - Accum Depn", "Fixed Asset", "Property, plant and equipment")),
    ("1320", ("Motor Vehicles - Cost", "Fixed Asset", "Property, plant and equipment")),
    ("1325", ("Motor Vehicles - Accum Depn", "Fixed Asset", "Property, plant and equipment")),
    ("1330", ("Computer Equipment - Cost", "Fixed Asset", "Property, plant and equipment")),
    ("1335", ("Computer Equipment - Accum Depn", "Fixed Asset", "Property, plant and equipment")),
    ("1340", ("Furniture & Fittings - Cost", "Fixed Asset", "Property, plant and equipment")),
    ("1345", ("Furniture & Fittings - Accum Depn", "Fixed Asset", "Property, plant and equipment")),
    ("2000", ("Accounts Payable", "Current Liability", "Trade and other payables")),
    ("2010", ("Accrued Expenses", "Current Liability", "Trade and other payables")),
    ("2020", ("Holiday Pay Accrual", "Current Liability", "Employee entitlements")),
    ("2030", ("PAYE & Payroll Deductions Payable", "Current Liability", "Employee entitlements")),
    ("2070", ("Vehicle Disposal Suspense", "Current Liability", None)),
    ("2100", ("Harbour Bank Term Loan", "Non-current Liability", "Term loan - non-current portion")),
    ("2200", ("Loan - Tane Family Trust", "Non-current Liability", "Related party loan - non-current")),
    ("2600", ("Shareholder Current Account - A Tane", "Current Liability", "Shareholder current accounts")),
    ("2610", ("Shareholder Current Account - M Fitzgerald", "Current Liability", "Shareholder current accounts")),
    ("3000", ("Share Capital", "Equity", "Share capital")),
    ("3100", ("Retained Earnings", "Equity", "Retained earnings")),
    ("3200", ("Dividends Paid", "Equity", "Dividends")),
    ("4000", ("Survey Fees", "Revenue", "Revenue from services")),
    ("4010", ("Planning & Consent Fees", "Revenue", "Revenue from services")),
    ("4020", ("Disbursements Recovered", "Revenue", "Revenue from services")),
    ("4100", ("Interest Received", "Other Income", "Finance income")),
    ("4200", ("Sundry Income", "Other Income", "Other income")),
    ("4210", ("Gain on Disposal of Fixed Assets", "Other Income", "Other income")),
    ("5000", ("Subcontractors", "Direct Costs", "Direct project costs")),
    ("5010", ("Survey Consumables & Pegs", "Direct Costs", "Direct project costs")),
    ("5020", ("LINZ & Council Fees", "Direct Costs", "Direct project costs")),
    ("5110", ("Subcontractor - Drone Survey", "Direct Costs", "Direct project costs")),
    ("6000", ("Accountancy Fees", "Expense", "Administration and general expenses")),
    ("6005", ("Legal Fees", "Expense", "Administration and general expenses")),
    ("6010", ("Advertising & Marketing", "Expense", "Administration and general expenses")),
    ("6020", ("Bank Fees", "Expense", "Administration and general expenses")),
    ("6030", ("Computer Expenses", "Expense", "Administration and general expenses")),
    ("6035", ("Software Subscriptions", "Expense", "Administration and general expenses")),
    ("6040", ("Entertainment", "Expense", "Administration and general expenses")),
    ("6050", ("Insurance", "Expense", "Administration and general expenses")),
    ("6060", ("Printing & Stationery", "Expense", "Administration and general expenses")),
    ("6070", ("Telephone & Internet", "Expense", "Administration and general expenses")),
    ("6080", ("Subscriptions & Memberships", "Expense", "Administration and general expenses")),
    ("6090", ("Training & CPD", "Expense", "Administration and general expenses")),
    ("6100", ("Travel - National", "Expense", "Administration and general expenses")),
    ("6110", ("General Expenses", "Expense", "Administration and general expenses")),
    ("6120", ("Bad Debts", "Expense", "Administration and general expenses")),
    ("6130", ("Donations", "Expense", "Administration and general expenses")),
    ("6140", ("Penalties & Fines", "Expense", "Administration and general expenses")),
    ("6200", ("Rent", "Expense", "Occupancy costs")),
    ("6210", ("Electricity", "Expense", "Occupancy costs")),
    ("6220", ("Cleaning", "Expense", "Occupancy costs")),
    ("6230", ("Repairs & Maintenance - Premises", "Expense", "Occupancy costs")),
    ("6300", ("Wages & Salaries", "Expense", "Employee benefits expense")),
    ("6310", ("KiwiSaver Employer Contributions", "Expense", "Employee benefits expense")),
    ("6320", ("ACC Levies", "Expense", "Employee benefits expense")),
    ("6330", ("Staff Amenities", "Expense", "Employee benefits expense")),
    ("6340", ("Holiday Pay Movement", "Expense", "Employee benefits expense")),
    ("6350", ("Fringe Benefit Tax", "Expense", "Employee benefits expense")),
    ("6400", ("Motor Vehicle - Fuel", "Expense", "Motor vehicle expenses")),
    ("6410", ("Motor Vehicle - Repairs & Maintenance", "Expense", "Motor vehicle expenses")),
    ("6420", ("Motor Vehicle - RUC & Registration", "Expense", "Motor vehicle expenses")),
    ("6430", ("Motor Vehicle - Insurance", "Expense", "Motor vehicle expenses")),
    ("6500", ("Depreciation", "Expense", "Depreciation")),
    ("6600", ("Interest - Term Loan", "Expense", "Finance costs")),
    ("6610", ("Interest - Related Party Loan", "Expense", "Finance costs")),
    ("6620", ("Interest - IRD Use of Money", "Expense", "Finance costs")),
    ("8000", ("Income Tax Expense", "Expense", "Income tax expense")),
])
NEW_CY_ACCOUNTS = {"5110", "6035", "6620", "2070"}   # not in PY mapping
NON_DEDUCTIBLE = {"6040": 0.5, "6140": 1.0}         # share non-deductible

# ---------------------------------------------------------------- fixed assets
# id, class, description, acquired, cost, rate DV, BV at 1 Apr 2024 (None => acquired after)
FA_CLASSES = OrderedDict([
    ("Office fit-out", ("1300", "1305")),
    ("Survey equipment", ("1310", "1315")),
    ("Motor vehicles", ("1320", "1325")),
    ("Computer equipment", ("1330", "1335")),
    ("Furniture & fittings", ("1340", "1345")),
])
ASSETS = [
    # id, class, desc, acquired, cost, rate, bv_1apr24, disposal(date, proceeds ex GST)
    ("FO-01", "Office fit-out", "Office fit-out, 2/88 Cameron Road", date(2019, 7, 15), 85000.00, 0.10, 52268.40, None),
    ("SE-01", "Survey equipment", "Trimble S7 robotic total station", date(2021, 9, 2), 42500.00, 0.25, 20166.00, None),
    ("SE-02", "Survey equipment", "Trimble R12i GNSS rover x2", date(2022, 11, 18), 56800.00, 0.25, 35500.00, None),
    ("SE-03", "Survey equipment", "Leica level & tripods", date(2020, 3, 10), 9850.00, 0.25, 3116.40, None),
    ("SE-04", "Survey equipment", "DJI Matrice 350 RTK drone & L2 sensor", date(2026, 3, 12), 20000.00, 0.50, None, None),
    ("MV-01", "Motor vehicles", "Toyota Hilux SR5 2021 (NBR214)", date(2021, 5, 6), 48000.00, 0.30, 23588.86, (date(2025, 10, 22), 18500.00)),
    ("MV-02", "Motor vehicles", "Toyota Hilux SR 2023 (PLK902)", date(2023, 2, 14), 52000.00, 0.30, 34580.00, None),
    ("MV-03", "Motor vehicles", "Mitsubishi Outlander PHEV 2024 (QRT556)", date(2024, 8, 9), 54500.00, 0.30, None, None),
    ("MV-04", "Motor vehicles", "Ford Ranger XLT 2026 (RGL001)", date(2026, 3, 20), 60000.00, 0.30, None, None),
    ("CE-01", "Computer equipment", "Workstations x6 (CAD)", date(2023, 6, 1), 21600.00, 0.50, 11700.00, None),
    ("CE-02", "Computer equipment", "Server & NAS", date(2022, 4, 20), 8400.00, 0.50, 2100.00, None),
    ("CE-03", "Computer equipment", "Dell Precision 5690 laptop", date(2025, 11, 7), 3200.00, 0.50, None, None),  # client expensed
    ("FF-01", "Furniture & fittings", "Office furniture", date(2019, 7, 15), 18400.00, 0.16, 9310.10, None),
]
# CE-03 is expensed by client (6030); MV-04/SE-04 recorded at cost in TB.

def months_owned(acq, start, end, disposal=None):
    """NZ tax: every month or part month owned in the year, excluding month of disposal."""
    if acq > end:
        return 0
    s = max(acq, start)
    m_start = s.year * 12 + s.month
    last = end
    if disposal and disposal <= end:
        last = disposal
        m_end = last.year * 12 + last.month - 1  # exclude disposal month
    else:
        m_end = last.year * 12 + last.month
    return max(0, m_end - m_start + 1)

def fa_year(start, end, opening):
    """opening: dict id->bv at start (None if not held). Returns rows."""
    rows = []
    for a in ASSETS:
        aid, cls, desc, acq, cost, rate, _, disp = a
        if acq > end:
            continue
        if disp and disp[0] < start:
            continue
        ob = opening.get(aid)
        addition = 0.0
        if ob is None:
            if acq < start:
                continue
            addition = cost
            base = cost
        else:
            base = ob
        m = months_owned(acq, start, end, disp[0] if disp else None)
        dep = r2(base * rate * m / 12)
        bv = r2(base - dep)
        disposal_bv = proceeds = gain = 0.0
        if disp and start <= disp[0] <= end:
            disposal_bv = bv
            proceeds = disp[1]
            gain = r2(proceeds - bv)  # proceeds < cost => depreciation recovered
            bv = 0.0
        rows.append(dict(id=aid, cls=cls, desc=desc, acq=acq, cost=cost, rate=rate, open=ob or 0.0,
                         add=addition, months=m, dep=dep, disp_bv=disposal_bv, proceeds=proceeds,
                         gain=gain, close=bv, disposed=bool(disp and start <= disp[0] <= end)))
    return rows

FA_PY = fa_year(date(2024, 4, 1), date(2025, 3, 31), {a[0]: a[6] for a in ASSETS})
FA_CY = fa_year(date(2025, 4, 1), date(2026, 3, 31), {r["id"]: r["close"] for r in FA_PY})

def fa_class_totals(rows, held_cost_at_end=True):
    out = OrderedDict()
    for cls in FA_CLASSES:
        rs = [r for r in rows if r["cls"] == cls]
        cost = sum(r["cost"] for r in rs if not r["disposed"])
        nbv = r2(sum(r["close"] for r in rs))
        out[cls] = dict(cost=r2(cost), nbv=nbv, accum=r2(cost - nbv), dep=r2(sum(r["dep"] for r in rs)),
                        add=r2(sum(r["add"] for r in rs)), open=r2(sum(r["open"] for r in rs)),
                        disp=r2(sum(r["disp_bv"] for r in rs)))
    return out

FA_PY_T = fa_class_totals(FA_PY)
FA_CY_T = fa_class_totals(FA_CY)

# ---------------------------------------------------------------- term loan
LOAN_RATE = 0.0725
LOAN_PMT = 3100.00
def amortise(opening, start_year, start_month, n):
    rows, bal = [], opening
    y, m = start_year, start_month
    for _ in range(n):
        i = r2(bal * LOAN_RATE / 12)
        p = r2(LOAN_PMT - i)
        bal = r2(bal - p)
        rows.append(dict(date=date(y, m, 15), interest=i, principal=p, closing=bal))
        m += 1
        if m == 13:
            m, y = 1, y + 1
    return rows

LOAN_PPY_CLOSE = 168000.00
LOAN_PY = amortise(LOAN_PPY_CLOSE, 2024, 4, 12)
LOAN_PY_CLOSE = LOAN_PY[-1]["closing"]
LOAN_CY = amortise(LOAN_PY_CLOSE, 2025, 4, 12)
LOAN_CY_CLOSE = LOAN_CY[-1]["closing"]
LOAN_NY = amortise(LOAN_CY_CLOSE, 2026, 4, 12)
LOAN_CY_CURRENT = r2(sum(x["principal"] for x in LOAN_NY))
LOAN_PY_CURRENT = r2(sum(x["principal"] for x in LOAN_CY))
LOAN_PPY_CURRENT = r2(sum(x["principal"] for x in LOAN_PY))
LOAN_CY_INTEREST = r2(sum(x["interest"] for x in LOAN_CY))
LOAN_CY_PRINCIPAL = r2(sum(x["principal"] for x in LOAN_CY))
LOAN_PY_INTEREST = r2(sum(x["interest"] for x in LOAN_PY))

TRUST_LOAN = 80000.00
TRUST_INT = 4800.00

# ---------------------------------------------------------------- PY (FY2025) final TB (post AJEs, account level)
# positive = debit, negative = credit
PY_FINAL = OrderedDict()
def setpy(code, v): PY_FINAL[code] = r2(v)

PY_PL = {
    "4000": -1268450.00, "4010": -471820.00, "4020": -41960.00, "4100": -2410.00, "4200": -3285.00,
    "5000": 171300.00, "5010": 21940.00, "5020": 40115.00,
    "6000": 13900.00, "6005": 6850.00, "6010": 11260.00, "6020": 1180.00, "6030": 15420.00,
    "6040": 6110.00, "6050": 18950.00, "6060": 4980.00, "6070": 10840.00, "6080": 6420.00,
    "6090": 7210.00, "6100": 15980.00, "6110": 4410.00, "6120": 0.0, "6130": 1000.00, "6140": 640.00,
    "6200": 92000.00, "6210": 7420.00, "6220": 5980.00, "6230": 4150.00,
    "6300": 962300.00, "6310": 28870.00, "6320": 6510.00, "6330": 3880.00, "6340": 4215.00, "6350": 6920.00,
    "6400": 22950.00, "6410": 8120.00, "6420": 5340.00, "6430": 6680.00,
    "6610": TRUST_INT,
}
PY_PL["6500"] = r2(sum(r["dep"] for r in FA_PY))
PY_PL["6600"] = LOAN_PY_INTEREST

def pl_npbt(pl):
    return r2(-sum(v for k, v in pl.items() if k[0] in "4567"))

PY_NPBT = pl_npbt(PY_PL)
PY_NDE = r2(sum(PY_PL.get(k, 0) * s for k, s in NON_DEDUCTIBLE.items()))
PY_TAXABLE = r2(PY_NPBT + PY_NDE)
PY_TAX = r2(PY_TAXABLE * TAX_RATE)
PY_PL["8000"] = PY_TAX
PY_NPAT = r2(PY_NPBT - PY_TAX)
PY_TERMINAL = 18764.00
PY_PROV_PAID = r2(PY_TAX - PY_TERMINAL)

PY_BS = {
    "1000": 48215.30, "1010": -3412.65, "1020": 185000.00, "1100": 236480.75, "1110": 62300.00,
    "1120": 14850.00, "1200": -31240.60, "1210": -PY_TERMINAL,
    "2000": -98630.40, "2010": -25700.00, "2020": -58940.00, "2030": -27615.30,
    "2100": -LOAN_PY_CLOSE, "2200": -TRUST_LOAN, "2600": -64200.00, "2610": -5870.00,
    "3000": -1000.00, "3200": 0.0,
}
for cls, (c_cost, c_acc) in FA_CLASSES.items():
    PY_BS[c_cost] = FA_PY_T[cls]["cost"]
    PY_BS[c_acc] = -FA_PY_T[cls]["accum"]
PY_DIV = 40000.00
PY_BS["3200"] = PY_DIV
# closing RE (as per PY FS) = opening RE + NPAT - div. Opening RE is the TB 3100 figure.
_bs_sum = sum(PY_BS.values()) + sum(PY_PL.values())
PY_RE_OPEN = r2(-_bs_sum) * -1  # credit balance negative
PY_BS["3100"] = r2(-_bs_sum)
PY_RE_OPEN_AMT = -PY_BS["3100"]          # positive amount
PY_RE_CLOSE_AMT = r2(PY_RE_OPEN_AMT + PY_NPAT - PY_DIV)

for k in COA:
    if k in PY_BS: setpy(k, PY_BS[k])
    elif k in PY_PL: setpy(k, PY_PL[k])

# PY AJEs (to reconstruct PY unadjusted TB and show format)
PY_AJES = [
    ("PY-AJE01", "Depreciation for the year per fixed asset register",
     [("6500", PY_PL["6500"])] + [(FA_CLASSES[c][1], -r2(sum(r["dep"] for r in FA_PY if r["cls"] == c))) for c in FA_CLASSES]),
    ("PY-AJE02", "Accrued expenses at 31 March 2025 (accountancy, power, March subcontractors)",
     [("6000", 8500.00), ("6210", 2150.00), ("5000", 10450.00), ("2010", -21100.00)]),
    ("PY-AJE03", "Adjust work in progress to job report (WIP 62,300 vs ledger 54,900)",
     [("1110", 7400.00), ("4000", -7400.00)]),
    ("PY-AJE04", "Holiday pay accrual to payroll report", [("6340", 4215.00), ("2020", -4215.00)]),
    ("PY-AJE05", "Accrue legal fees - Holland Beckett-style invoice received after balance date (Wairere boundary dispute)",
     [("6005", 4600.00), ("2010", -4600.00)]),
    ("PY-AJE06", "Insurance prepaid (PI & business package 1 Feb 25 - 31 Jan 26, 10/12 of 17,820)",
     [("1120", 14850.00), ("6050", -14850.00)]),
    ("PY-AJE07", "Income tax expense for the year", [("8000", PY_TAX), ("1210", -PY_TAX)]),
]

PY_UNADJ = OrderedDict((k, v) for k, v in PY_FINAL.items())
for _, _, lines in PY_AJES:
    for c, v in lines:
        PY_UNADJ[c] = r2(PY_UNADJ.get(c, 0) - v)

# ---------------------------------------------------------------- CY client TB (unadjusted, as exported from Xero)
CY_TB = OrderedDict()
SAVER_GROSS_INT, SAVER_RWT = 3150.00, 882.00
SAVER_NET_INT = r2(SAVER_GROSS_INT - SAVER_RWT)
BANK_FEES_UNRECORDED = 87.50
BAYVIEW = 5500.00
KAIMAI_GROSS = 11385.00
LAPTOP = 3200.00

cy = {
    # P&L
    "4010": -512350.00, "4020": -46820.00, "4100": 0.0, "4200": -4150.00,
    "5000": 186420.00, "5010": 23880.00, "5020": 44310.00, "5110": 18900.00,
    "6000": 14700.00, "6005": 7950.00, "6010": 12480.00, "6020": 1264.00, "6030": 12940.00, "6035": 16400.00,
    "6040": 6820.00, "6050": 19800.00, "6060": 5310.00, "6070": 11270.00, "6080": 6940.00, "6090": 8450.00,
    "6100": 17630.00, "6110": 4920.00, "6120": 0.0, "6130": 1500.00, "6140": 1385.00,
    "6200": 96000.00, "6210": 7980.00, "6220": 6240.00, "6230": 3870.00,
    "6300": 985400.00, "6310": 30850.00, "6320": 6940.00, "6330": 4210.00, "6340": 0.0, "6350": 7480.00,
    "6400": 24860.00, "6410": 9340.00, "6420": 6120.00, "6430": 7150.00, "6500": 0.0,
    "6600": r2(12 * LOAN_PMT - SAVER_NET_INT),   # all repayments + net saver interest credited here
    "6610": TRUST_INT, "6620": 412.00, "8000": 0.0,
    # BS
    "1000": -18642.35, "1010": -4186.40, "1020": r2(245000.00 + SAVER_NET_INT),
    "1100": 248915.00, "1110": 62300.00, "1120": 14850.00, "1200": 6318.40,
    "2000": -112480.00, "2010": -21100.00, "2020": -58940.00, "2030": -31206.00,
    "2070": -18500.00, "2100": -LOAN_PY_CLOSE, "2200": -TRUST_LOAN,
    "2600": -71940.00, "2610": 41620.00, "3000": -1000.00, "3200": 0.0,
}
# Provisional tax: standard method, PY RIT x 105% / 3; P1 & P2 paid; PY terminal unpaid at 31/3/26
PROV_INSTALMENT = r2(PY_TAX * 1.05 / 3)
cy["1210"] = r2(-PY_TERMINAL + 2 * PROV_INSTALMENT)
# Fixed assets in client ledger: PY closing + Ranger & drone additions at cost; Hilux not removed
for cls, (c_cost, c_acc) in FA_CLASSES.items():
    cy[c_cost] = FA_PY_T[cls]["cost"]
    cy[c_acc] = -FA_PY_T[cls]["accum"]
cy["1310"] = r2(cy["1310"] + 20000.00)
cy["1320"] = r2(cy["1320"] + 60000.00)
# Opening RE in Xero is PY FS closing RE + 4,600 (PY-AJE05 never posted by client)
cy["3100"] = r2(-(PY_RE_CLOSE_AMT + 4600.00))
# Survey fees is the balancing figure (it's the biggest revenue line)
cy["4000"] = 0.0
cy["4000"] = r2(-sum(cy.values()))
for k in COA:
    if k in cy:
        CY_TB[k] = cy[k]

# ---------------------------------------------------------------- CY expected AJEs
dep_cy = OrderedDict((c, r2(sum(r["dep"] for r in FA_CY if r["cls"] == c))) for c in FA_CLASSES)
hilux = [r for r in FA_CY if r["id"] == "MV-01"][0]
hilux_dep = hilux["dep"]
hilux_accum_py = r2(48000.00 - [r for r in FA_PY if r["id"] == "MV-01"][0]["close"])

WIP_CY_REPORT = 78450.00
WIP_TE_PUNA = 4800.00
WIP_CY = r2(WIP_CY_REPORT - WIP_TE_PUNA)
HOLIDAY_CY = 64385.20
HOLIDAY_WRONG_APR = 66912.75
INS_PREMIUM = 15600.00
INS_PREPAID = r2(INS_PREMIUM * 10 / 12)
ACCR_CY = OrderedDict([("Pohutukawa Partners - FY26 financial statements & IR4 (per engagement letter)", ("6000", 9200.00)),
                       ("Electricity - March 2026 (Meridian-style invoice dated 4 Apr 2026)", ("6210", 2310.00)),
                       ("Kahu Geospatial - March 2026 drone subcontract (inv 2291, 3 Apr 2026)", ("5110", 4350.00)),
                       ("BOP Set-out Services - March 2026 subcontract (inv 0418, 6 Apr 2026)", ("5000", 3500.00))])
ACCR_CY_TOTAL = r2(sum(v[1] for v in ACCR_CY.values()))

AJES = []
def aje(ref, desc, lines, evidence, trap=""):
    assert abs(sum(v for _, v in lines)) < 0.005, (ref, sum(v for _, v in lines))
    AJES.append(dict(ref=ref, desc=desc, lines=[(c, r2(v)) for c, v in lines], evidence=evidence, trap=trap))

aje("AJE01", "Opening retained earnings: PY-AJE05 legal fee accrual ($4,600) never posted in Xero; invoice paid Apr 2025 and expensed to legal fees",
    [("3100", 4600.00), ("6005", -4600.00)],
    "PY workpapers AJE schedule vs CY TB opening RE; Xero opening RE differs from PY FS by $4,600",
    "Opening balances do not agree to PY signed FS")
aje("AJE02", "Reverse PY accrued expenses left in ledger (paid & expensed in FY26)",
    [("2010", 21100.00), ("6000", -8500.00), ("6210", -2150.00), ("5000", -10450.00)],
    "PY accruals listing; 2010 balance unchanged since 31/3/25", "Stale PY accruals")
aje("AJE03", "Accrued expenses at 31 March 2026",
    [(v[0], v[1]) for v in ACCR_CY.values()] + [("2010", -ACCR_CY_TOTAL)],
    "Subsequent payments listing Apr-May 2026; engagement letter fee",
    "Listing also contains Kahu inv 2304 ($3,400) for April work - must NOT be accrued")
aje("AJE04", "Split term loan repayments: principal coded to interest expense",
    [("2100", LOAN_CY_PRINCIPAL), ("6600", -LOAN_CY_PRINCIPAL)],
    "Harbour Bank loan statement 1/4/25-31/3/26", "New bookkeeper coded full P&I to interest")
aje("AJE05", "RWT deducted on Coastal Savings interest: gross up interest income and record RWT credit",
    [("1210", SAVER_RWT), ("4100", -SAVER_RWT)],
    "Coastal Savings annual interest certificate (gross 3,150.00, RWT 882.00)")
aje("AJE06", "Unrecorded March bank fees on cheque account",
    [("6020", BANK_FEES_UNRECORDED), ("1000", -BANK_FEES_UNRECORDED)],
    "Client bank rec unreconciled difference; March bank statement fee lines")
aje("AJE07", "Reverse premature receipt - Bayview Developments paid 9 April 2026, receipted in Xero 31 March",
    [("1100", BAYVIEW), ("1000", -BAYVIEW)],
    "April bank statement (deposit 09/04/2026); client rec shows 'outstanding deposit'",
    "Client bank rec presents it as an outstanding deposit")
aje("AJE08", "Write off Kaimai Homes Ltd (in liquidation 14 May 2026) and claim GST bad debt relief",
    [("6120", r2(KAIMAI_GROSS * 20 / 23)), ("1200", r2(KAIMAI_GROSS * 3 / 23)), ("1100", -KAIMAI_GROSS)],
    "Liquidator's first report email; AR aged listing", "Adjusting event after balance date")
aje("AJE09", "Adjust accrued income (WIP) to job report less Te Puna job abandoned by client",
    [("1110", r2(WIP_CY - 62300.00)), ("4000", -r2(WIP_CY - 62300.00))],
    "WIP job report 31/3/26; Aroha email re Te Puna job", "WIP report includes unbillable $4,800")
aje("AJE10", "Holiday pay accrual to payroll report at 31 March 2026",
    [("6340", r2(HOLIDAY_CY - 58940.00)), ("2020", -r2(HOLIDAY_CY - 58940.00))],
    "Holiday pay liability report as at 31/3/2026 (second version sent by Lisa)",
    "First report sent was run at 30/4/2026 ($66,912.75)")
aje("AJE11", "Insurance: release PY prepayment and recognise CY prepayment (10/12 of $15,600)",
    [("6050", 14850.00), ("1120", -14850.00), ("1120", INS_PREPAID), ("6050", -INS_PREPAID)],
    "Insurance renewal schedule 1/2/26-31/1/27")
aje("AJE12", "Capitalise Dell Precision laptop expensed to computer expenses (over $1,000 low-value threshold)",
    [("1330", LAPTOP), ("6030", -LAPTOP)],
    "GL detail 6030; supplier invoice 7/11/25", "Monitor $890 in same account stays expensed")
aje("AJE13", "Disposal of Toyota Hilux NBR214 - clear suspense, remove cost and accumulated depreciation, depreciation recovered",
    [("2070", 18500.00), ("1325", hilux_accum_py), ("1320", -48000.00), ("6500", hilux_dep), ("4210", -hilux["gain"])],
    "Sale agreement 22/10/25; FA register", "Proceeds parked in suspense account")
_dep_lines = [("6500", r2(sum(dep_cy.values()) - hilux_dep))]
for c in FA_CLASSES:
    amt = dep_cy[c] - (hilux_dep if c == "Motor vehicles" else 0)
    _dep_lines.append((FA_CLASSES[c][1], -r2(amt)))
aje("AJE14", "Depreciation for the year per fixed asset register (excluding Hilux, in AJE13)", _dep_lines,
    "CY fixed asset register")

# Post AJEs 1-14 to get pre-tax adjusted TB, then compute tax
def post(tb, ajes):
    out = OrderedDict(tb)
    for a in ajes:
        for c, v in a["lines"]:
            out[c] = r2(out.get(c, 0) + v)
    return out

_pre = post(CY_TB, AJES)
CY_NPBT = pl_npbt(_pre)
CY_NDE = r2(sum(_pre.get(k, 0) * s for k, s in NON_DEDUCTIBLE.items()))
CY_TAXABLE = r2(CY_NPBT + CY_NDE)
CY_TAX = r2(CY_TAXABLE * TAX_RATE)
aje("AJE15", "Income tax expense for the year", [("8000", CY_TAX), ("1210", -CY_TAX)], "Tax computation")

CY_ADJ = post(CY_TB, AJES)
CY_NPAT = r2(CY_NPBT - CY_TAX)
assert abs(sum(CY_ADJ.values())) < 0.01

# ---------------------------------------------------------------- FS line aggregation + presentational reclasses
def fs_from_tb(tb):
    out = OrderedDict((l, 0.0) for l in FS_LINES_PL + FS_LINES_BS)
    for c, v in tb.items():
        line = COA[c][2]
        if line is None:
            assert abs(v) < 0.005, (c, v)
            continue
        out[line] = r2(out[line] + v)
    return out

# AR credit balances (from aged listing), AP debit balances
AR_CREDITS = [("Papamoa Lifestyle Village Ltd", -2875.00, "Retainer received in advance for stage 3 planning"),
              ("Jensen, R & K", -575.00, "Overpayment of invoice 10422 - refund owing")]
AP_DEBITS = [("Trimble NZ Ltd", 1840.00, "Credit note CN-7781 not yet applied"),
             ("Placemakers Tauranga", 612.50, "Invoice paid twice (Mar 2026)")]

RECLASSES = []
def rc(ref, desc, lines, basis):
    assert abs(sum(v for _, v in lines)) < 0.005, ref
    RECLASSES.append(dict(ref=ref, desc=desc, lines=[(l, r2(v)) for l, v in lines], basis=basis))

_fs_pre = fs_from_tb(CY_ADJ)
bank_od = -CY_ADJ["1000"]
rc("RC01", "Harbour Bank cheque account overdrawn - present as bank overdraft (no right of set-off with Coastal Savings account)",
   [("Cash and cash equivalents", bank_od), ("Bank overdraft", -bank_od)], "Bank rec; different banks")
rc("RC02", "Current portion of Harbour Bank term loan (principal due Apr 2026 - Mar 2027)",
   [("Term loan - non-current portion", LOAN_CY_CURRENT), ("Term loan - current portion", -LOAN_CY_CURRENT)],
   "Amortisation of loan terms (3,100/month, 7.25%)")
rc("RC03", "Tane Family Trust loan - postponement expires 30 June 2026, no right at balance date to defer > 12 months: classify current",
   [("Related party loan - non-current", TRUST_LOAN), ("Related party loan - current", -TRUST_LOAN)],
   "Deed of postponement; extension letter dated after balance date")
mark = CY_ADJ["2610"]
rc("RC04", "M Fitzgerald current account overdrawn - present as advance to shareholder (asset); not netted against A Tane",
   [("Advance to shareholder", mark), ("Shareholder current accounts", -mark)], "TB 2610 debit balance")
ap_deb = r2(sum(x[1] for x in AP_DEBITS))
rc("RC05", "Debit balances in accounts payable - present as other receivables",
   [("Trade and other receivables", ap_deb), ("Trade and other payables", -ap_deb)], "AP aged listing")
rc("RC06", "Credit balances in accounts receivable - retainer to income in advance, overpayment to payables",
   [("Trade and other receivables", 3450.00), ("Income in advance", -2875.00), ("Trade and other payables", -575.00)],
   "AR aged listing")
gst = CY_ADJ["1200"]
rc("RC07", "GST control in debit (refund due - March vehicle & drone purchases) - present as GST receivable",
   [("GST receivable", gst), ("GST payable", -gst)], "GST return Feb-Mar 2026 + AJE08 bad debt relief")
rc("RC08", "Net saver interest credited to term-loan interest expense - gross up finance income and finance costs",
   [("Finance costs", SAVER_NET_INT), ("Finance income", -SAVER_NET_INT)], "Coastal Savings interest certificate")
tax_bal = CY_ADJ["1210"]
if tax_bal > 0:
    rc("RC09", "Income tax account in debit - present as income tax receivable",
       [("Income tax receivable", tax_bal), ("Income tax payable", -tax_bal)], "Tax computation")

def apply_rc(fs, rcs):
    out = OrderedDict(fs)
    for x in rcs:
        for l, v in x["lines"]:
            out[l] = r2(out[l] + v)
    return out

CY_FS = apply_rc(_fs_pre, RECLASSES)

# PY presentational reclasses (from PY file) and PY FS
PY_AR_CREDITS = 2300.00
PY_AP_DEBITS = 1185.00
PY_RECLASSES = [
    dict(ref="PY-RC01", desc="Current portion of Harbour Bank term loan",
         lines=[("Term loan - non-current portion", LOAN_PY_CURRENT), ("Term loan - current portion", -LOAN_PY_CURRENT)]),
    dict(ref="PY-RC02", desc="Debit balances in accounts payable to other receivables",
         lines=[("Trade and other receivables", PY_AP_DEBITS), ("Trade and other payables", -PY_AP_DEBITS)]),
    dict(ref="PY-RC03", desc="Credit balances in accounts receivable (client retainers) to income in advance",
         lines=[("Trade and other receivables", PY_AR_CREDITS), ("Income in advance", -PY_AR_CREDITS)]),
]
PY_FS = apply_rc(fs_from_tb(PY_FINAL), PY_RECLASSES)

# PPY (FY2024) line-level comparatives for the PY FS
PPY_PL = OrderedDict([
    ("Revenue from services", -1652300.00), ("Direct project costs", 219640.00), ("Other income", -2960.00),
    ("Finance income", -1870.00), ("Employee benefits expense", 941200.00), ("Occupancy costs", 104380.00),
    ("Motor vehicle expenses", 39880.00), ("Depreciation", 49210.00), ("Administration and general expenses", 115470.00),
    ("Finance costs", 35100.00),
])
_ppy_npbt = r2(-sum(PPY_PL.values()))
PPY_PL["Income tax expense"] = r2(_ppy_npbt * TAX_RATE + 520.00)
PPY_NPAT = r2(_ppy_npbt - PPY_PL["Income tax expense"])
PPY_DIV = 30000.00
PPY_RE_CLOSE = PY_RE_OPEN_AMT
PPY_RE_OPEN = r2(PPY_RE_CLOSE - PPY_NPAT + PPY_DIV)
PPY_BS = OrderedDict([
    ("Trade and other receivables", 214600.00), ("Accrued income (work in progress)", 54900.00), ("Prepayments", 13200.00),
    ("Property, plant and equipment", r2(sum(a[6] for a in ASSETS if a[6]))),
    ("Bank overdraft", 0.0), ("Trade and other payables", -112950.00), ("Income in advance", -1650.00),
    ("Employee entitlements", -79410.00), ("GST payable", -28770.00), ("Income tax payable", -15120.00),
    ("Shareholder current accounts", -52310.00),
    ("Term loan - current portion", -LOAN_PPY_CURRENT), ("Related party loan - current", 0.0),
    ("Term loan - non-current portion", -r2(LOAN_PPY_CLOSE - LOAN_PPY_CURRENT)),
    ("Related party loan - non-current", -TRUST_LOAN), ("Share capital", -1000.00),
])
PPY_BS["Cash and cash equivalents"] = r2(PPY_RE_CLOSE - sum(PPY_BS.values()))  # plug: net assets = equity

if __name__ == "__main__":
    print("PY NPBT", PY_NPBT, "tax", PY_TAX, "NPAT", PY_NPAT, "RE open", PY_RE_OPEN_AMT, "close", PY_RE_CLOSE_AMT)
    print("Loan PY close", LOAN_PY_CLOSE, "PY current", LOAN_PY_CURRENT, "CY close", LOAN_CY_CLOSE, "CY current", LOAN_CY_CURRENT,
          "CY int", LOAN_CY_INTEREST, "princ", LOAN_CY_PRINCIPAL)
    print("Survey fees CY (client)", CY_TB["4000"])
    print("CY NPBT", CY_NPBT, "NDE", CY_NDE, "tax", CY_TAX, "NPAT", CY_NPAT)
    print("Tax acct after", CY_ADJ["1210"], "GST", CY_ADJ["1200"], "Mark", CY_ADJ["2610"], "bank", CY_ADJ["1000"])
    print("Hilux", hilux)
    print("dep cy", dep_cy, sum(dep_cy.values()))
    print("PPY cash plug", PPY_BS["Cash and cash equivalents"], "PPY NPAT", PPY_NPAT, "PPY RE open", PPY_RE_OPEN)
    for l, v in CY_FS.items(): print(f"  {l:40s} {v:14,.2f}   PY {PY_FS[l]:14,.2f}")
    print("BS check CY", round(sum(v for l, v in CY_FS.items() if l in FS_LINES_BS) + sum(v for l, v in CY_FS.items() if l in FS_LINES_PL), 2))
