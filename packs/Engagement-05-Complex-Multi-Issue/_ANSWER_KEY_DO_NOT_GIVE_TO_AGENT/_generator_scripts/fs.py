"""Generic FS builder for FY2025 (as issued), FY2025 restated, FY2026 final."""
from adjust import *

PL_LINES = OD([
 ("Revenue", (["S_KIT", "S_JOIN"], -1)),
 ("Cost of sales", (["PURCH", "STOCK_MOV", "STOCK_WD", "DWAGES", "SUBCON", "FREIGHT"], 1)),
 ("Other income", (["OTH_INC"], -1)),
 ("Loss on disposal of property, plant and equipment", (["GAIN_DISP"], 1)),
 ("Employee benefits expense", (["AWAGES", "SBP", "ACC", "TRAIN"], 1)),
 ("Occupancy expenses", (["RENT", "ELEC"], 1)),
 ("Depreciation and amortisation", (["DEP", "DEP_ROU", "AMORT"], 1)),
 ("Impairment of intangible assets", (["IMPAIR"], 1)),
 ("Impairment of trade receivables", (["BADDEBT", "ECL"], 1)),
 ("Other operating expenses", (["PHIRE", "MVLEASE", "MVEXP", "INSUR", "REPAIRS", "ADVERT", "ACCTG", "LEGAL", "BANKFEE", "OFFICE", "PHONE", "ENT", "RANDD", "FX"], 1)),
 ("Finance costs", (["INT_LOAN", "INT_HP", "INT_LEASE", "FV_SWAP"], 1)),
 ("Income tax expense", (["TAX_CUR", "TAX_DEF"], 1)),
])

def pl(tb):
    g = lambda keys, s: r2(s * sum(tb.get(k, 0) for k in keys))
    o = OD((n, g(*v)) for n, v in PL_LINES.items())
    o["Gross profit"] = r2(o["Revenue"] - o["Cost of sales"])
    exp = sum(o[n] for n in ["Loss on disposal of property, plant and equipment", "Employee benefits expense", "Occupancy expenses", "Depreciation and amortisation",
                              "Impairment of intangible assets", "Impairment of trade receivables", "Other operating expenses"])
    o["Operating profit"] = r2(o["Gross profit"] + o["Other income"] - exp)
    o["Profit before income tax"] = r2(o["Operating profit"] - o["Finance costs"])
    o["Profit for the year"] = r2(o["Profit before income tax"] - o["Income tax expense"])
    return o

PL_ORDER = ["Revenue", "Cost of sales", "Gross profit", "Other income", "Employee benefits expense", "Occupancy expenses", "Depreciation and amortisation",
            "Impairment of intangible assets", "Impairment of trade receivables", "Loss on disposal of property, plant and equipment", "Other operating expenses",
            "Operating profit", "Finance costs", "Profit before income tax", "Income tax expense", "Profit for the year"]

def bs(tb, loan_current, hp_current, ll_current, deposits, re_override=None):
    g = lambda *keys: r2(sum(tb.get(k, 0) for k in keys))
    chq = tb.get("BANK_CHQ", 0)
    o = OD()
    o["Cash and cash equivalents"] = r2(g("BANK_SAV", "PETTY") + max(chq, 0))
    o["Trade and other receivables"] = r2(g("AR", "ALLOW", "PREPAY") + deposits)
    o["Loan to shareholder"] = r2(max(tb.get("SCA_GO", 0), 0) + max(tb.get("SCA_MW", 0), 0))
    o["Inventories"] = g("INV")
    o["Income tax receivable"] = max(g("ITAX"), 0)
    o["Total current assets"] = r2(sum(o.values()))
    o["Property, plant and equipment"] = g("PE_COST", "PE_AD", "MV_COST", "MV_AD", "OE_COST", "OE_AD", "LI_COST", "LI_AD")
    o["Right-of-use assets"] = g("ROU_COST", "ROU_AD")
    o["Intangible assets"] = g("CL_COST", "CL_AM", "SW_COST", "SW_AM")
    o["Deferred tax asset"] = g("DTA")
    o["Total non-current assets"] = r2(o["Property, plant and equipment"] + o["Right-of-use assets"] + o["Intangible assets"] + o["Deferred tax asset"])
    o["Total assets"] = r2(o["Total current assets"] + o["Total non-current assets"])
    loan = -g("LOAN"); hp = -g("HP"); ll = -g("LL")
    o["Bank overdraft"] = r2(-min(chq, 0))
    o["Trade and other payables"] = r2(-g("AP", "ACCR", "CC"))
    o["GST payable"] = r2(-g("GST"))
    o["Employee entitlements"] = r2(-g("PAYE", "HOL"))
    o["Contract liabilities"] = deposits
    o["Shareholder current accounts"] = r2(-(min(tb.get("SCA_MW", 0), 0) + min(tb.get("SCA_GO", 0), 0)))
    o["Income tax payable"] = r2(-min(g("ITAX"), 0))
    o["Borrowings (current)"] = r2(min(loan_current, loan) + hp_current)
    o["Lease liabilities (current)"] = r2(ll_current)
    cur = ["Bank overdraft", "Trade and other payables", "GST payable", "Employee entitlements", "Contract liabilities", "Shareholder current accounts", "Income tax payable", "Borrowings (current)", "Lease liabilities (current)"]
    o["Total current liabilities"] = r2(sum(o[n] for n in cur))
    o["Borrowings (non-current)"] = r2(loan - min(loan_current, loan) + hp - hp_current)
    o["Lease liabilities (non-current)"] = r2(ll - ll_current)
    o["Derivative financial instruments"] = r2(-g("SWAP"))
    o["Total non-current liabilities"] = r2(o["Borrowings (non-current)"] + o["Lease liabilities (non-current)"] + o["Derivative financial instruments"])
    o["Total liabilities"] = r2(o["Total current liabilities"] + o["Total non-current liabilities"])
    o["Net assets"] = r2(o["Total assets"] - o["Total liabilities"])
    o["Share capital"] = -g("CAP")
    o["Share-based payment reserve"] = -g("SBP_RES")
    o["Retained earnings"] = r2(o["Net assets"] - o["Share capital"] - o["Share-based payment reserve"])
    o["Total equity"] = o["Net assets"]
    return o

BS_ORDER = ["Cash and cash equivalents", "Trade and other receivables", "Loan to shareholder", "Inventories", "Income tax receivable", "Total current assets",
            "Property, plant and equipment", "Right-of-use assets", "Intangible assets", "Deferred tax asset", "Total non-current assets", "Total assets",
            "Bank overdraft", "Trade and other payables", "GST payable", "Employee entitlements", "Contract liabilities", "Shareholder current accounts", "Income tax payable",
            "Borrowings (current)", "Lease liabilities (current)", "Total current liabilities",
            "Borrowings (non-current)", "Lease liabilities (non-current)", "Derivative financial instruments", "Total non-current liabilities", "Total liabilities",
            "Net assets", "Share capital", "Share-based payment reserve", "Retained earnings", "Total equity"]

# ---------------- FY2025 as issued: TB at 31 Mar 2025 incl P&L
PY_RE_OPEN = r2(-RE_OPEN_AS_ISSUED - PY_NPAT + PY_DIVIDEND)  # positive credit, 1 Apr 2024
PY_TB = OD((k, v) for k, v in OPEN.items())
PY_TB["RE"] = -PY_RE_OPEN
PY_TB["DIV"] = PY_DIVIDEND
for k, v in PY_PL.items(): PY_TB[k] = v
assert abs(sum(PY_TB.values())) < 0.05, sum(PY_TB.values())

_prem_fy26 = lease_schedule_in_advance(LL_PREM_0325, [PREM_START_PMT] * 12, r_p)
LL_PREM_CURRENT_PY = r2(LL_PREM_0325 - _prem_fy26[-1]["close"])   # principal reduction over FY26 at original rent
HP_CURRENT_PY = r2(HP_BAL_0325 - r2(HP_SCHED[13]["open"] + HP_SCHED[13]["interest"]))

PY_PL_ISSUED = pl(PY_TB)
PY_BS_ISSUED = bs(OPEN, 120000.00, 0, LL_PREM_CURRENT_PY, CUST_DEPOSITS_PY)
# restated
PY_TB_R = OD(PY_TB)
PY_TB_R["PHIRE"] = r2(PY_TB_R["PHIRE"] - HP_INSTAL_PY)
PY_TB_R["DEP"] = r2(PY_TB_R["DEP"] + HP_DEP_PY)
PY_TB_R["INT_HP"] = HP_INT_PY
OPEN_R = OD(OPEN)
OPEN_R["PE_COST"] = r2(OPEN_R["PE_COST"] + HP_COST); OPEN_R["PE_AD"] = r2(OPEN_R["PE_AD"] - HP_DEP_PY); OPEN_R["HP"] = -HP_BAL_0325
OPEN_R["RE"] = r2(OPEN_R["RE"] - HP_PY_PROFIT_EFFECT)
PY_PL_RESTATED = pl(PY_TB_R)
PY_BS_RESTATED = bs(OPEN_R, 120000.00, HP_CURRENT_PY, LL_PREM_CURRENT_PY, CUST_DEPOSITS_PY)
assert abs(PY_BS_RESTATED["Total equity"] - (PY_BS_ISSUED["Total equity"] + HP_PY_PROFIT_EFFECT)) < 0.05

# ---------------- FY2026 final
FY_PL = pl(FINAL)
FY_BS = bs(FINAL, 660000.00, HP_CURRENT, r2(LL_PREM_CURRENT + LL_UTE_CURRENT), CUST_DEPOSITS)
assert abs(FY_BS["Total equity"] - EQ["TOTAL EQUITY"]) < 0.1, (FY_BS["Total equity"], EQ["TOTAL EQUITY"])
assert abs(FY_PL["Profit for the year"] - NPAT) < 0.05

# ---------------- FY2024 comparatives (PY FS only; summary level, internally consistent)
FY24_PL = OD([("Revenue", 5512000.00), ("Cost of sales", 3729400.00), ("Other income", 3650.00), ("Employee benefits expense", 382600.00), ("Occupancy expenses", 55900.00),
               ("Depreciation and amortisation", 251880.00), ("Impairment of intangible assets", 0.0), ("Impairment of trade receivables", 6400.00),
               ("Loss on disposal of property, plant and equipment", 0.0), ("Other operating expenses", 396450.00), ("Finance costs", 128900.00)])
FY24_PL["Gross profit"] = r2(FY24_PL["Revenue"] - FY24_PL["Cost of sales"])
FY24_PL["Operating profit"] = r2(FY24_PL["Gross profit"] + FY24_PL["Other income"] - sum(FY24_PL[n] for n in ["Employee benefits expense", "Occupancy expenses", "Depreciation and amortisation", "Impairment of intangible assets", "Impairment of trade receivables", "Loss on disposal of property, plant and equipment", "Other operating expenses"]))
FY24_PL["Profit before income tax"] = r2(FY24_PL["Operating profit"] - FY24_PL["Finance costs"])
FY24_PL["Income tax expense"] = r2(FY24_PL["Profit before income tax"] * 0.285)
FY24_PL["Profit for the year"] = r2(FY24_PL["Profit before income tax"] - FY24_PL["Income tax expense"])
FY24_BS = OD([("Trade and other receivables", 682300.00), ("Loan to shareholder", 0.0), ("Inventories", 598000.00), ("Income tax receivable", 0.0),
               ("Property, plant and equipment", 1152880.00), ("Right-of-use assets", r2(PREM_PV0 - PREM_PV0 / 108 * 24)), ("Intangible assets", 54000.00), ("Deferred tax asset", r2(DTA_PY + PY_DEF_TAX)),
               ("Bank overdraft", 0.0), ("Trade and other payables", 401950.00), ("GST payable", 51200.00), ("Employee entitlements", 149300.00), ("Contract liabilities", 74500.00),
               ("Shareholder current accounts", 61200.00), ("Income tax payable", 58900.00), ("Borrowings (current)", 120000.00), ("Lease liabilities (current)", r2(156000.00 - PREM_INT_FY25)),
               ("Borrowings (non-current)", 780000.00), ("Lease liabilities (non-current)", r2(LL_PREM_0325)), ("Derivative financial instruments", 0.0),
               ("Share capital", 100000.00), ("Share-based payment reserve", 0.0), ("Retained earnings", PY_RE_OPEN)])
_ncl = FY24_BS["Borrowings (non-current)"] + FY24_BS["Lease liabilities (non-current)"]
_cl = sum(FY24_BS[n] for n in ["Bank overdraft", "Trade and other payables", "GST payable", "Employee entitlements", "Contract liabilities", "Shareholder current accounts", "Income tax payable", "Borrowings (current)", "Lease liabilities (current)"])
_eq = FY24_BS["Share capital"] + FY24_BS["Retained earnings"]
_nca = sum(FY24_BS[n] for n in ["Property, plant and equipment", "Right-of-use assets", "Intangible assets", "Deferred tax asset"])
_ca_ex_cash = sum(FY24_BS[n] for n in ["Trade and other receivables", "Loan to shareholder", "Inventories", "Income tax receivable"])
FY24_BS["Cash and cash equivalents"] = r2(_eq + _cl + _ncl - _nca - _ca_ex_cash)
FY24_BS["Total current assets"] = r2(_ca_ex_cash + FY24_BS["Cash and cash equivalents"])
FY24_BS["Total non-current assets"] = r2(_nca); FY24_BS["Total assets"] = r2(FY24_BS["Total current assets"] + _nca)
FY24_BS["Total current liabilities"] = r2(_cl); FY24_BS["Total non-current liabilities"] = r2(_ncl); FY24_BS["Total liabilities"] = r2(_cl + _ncl)
FY24_BS["Net assets"] = r2(_eq); FY24_BS["Total equity"] = r2(_eq)

# ---------------- FY2026 cash flow (indirect check) - expected
CASH_OPEN = r2(OPEN["BANK_CHQ"] + OPEN["BANK_SAV"] + OPEN["PETTY"])
CASH_CLOSE = r2(FINAL["BANK_CHQ"] + FINAL["BANK_SAV"] + FINAL["PETTY"])
INVEST = OD([("Purchase of property, plant and equipment", -48500.00), ("Proceeds from sale of property, plant and equipment", V01_PROCEEDS),
             ("Development costs capitalised (KitchenConfig)", -SW_CAPITALISABLE)])
HP_PRINCIPAL = r2(HP_INSTAL_FY26 - HP_INT_FY26)
LEASE_INT = r2(FINAL["INT_LEASE"])
LEASE_PRINCIPAL = r2(LEASE_PMTS - LEASE_INT)
FINANCE = OD([("Repayment of term loan", -120000.00), ("Repayment of hire purchase (principal)", -HP_PRINCIPAL), ("Repayment of lease liabilities (principal)", -LEASE_PRINCIPAL),
              ("Dividends paid", -DIVIDEND), ("Net advances (to)/from shareholders", r2((FINAL["SCA_MW"] + FINAL["SCA_GO"]) * -1 + (OPEN["SCA_MW"] + OPEN["SCA_GO"])))])
FINANCE["Net advances (to)/from shareholders"] = r2(-(FINAL["SCA_MW"] - OPEN["SCA_MW"]) - (FINAL["SCA_GO"] - OPEN["SCA_GO"]))
OPERATING_NET = r2(CASH_CLOSE - CASH_OPEN - sum(INVEST.values()) - sum(FINANCE.values()))
# indirect reconciliation
dWC = lambda k: r2(FINAL[k] - OPEN_R.get(k, 0))
noncash = OD([
 ("Depreciation and amortisation", r2(FINAL["DEP"] + FINAL["DEP_ROU"] + FINAL["AMORT"])),
 ("Impairment of intangible assets", CL_IMPAIR), ("Share-based payment expense", SBP_EXPENSE), ("Fair value loss on swap", -SWAP_MTM),
 ("Unrealised foreign exchange loss", FX_LOSS), ("Loss on disposal", r2(FINAL["GAIN_DISP"])), ("Interest on HP & leases (non-cash portion: accrued = paid)", 0.0),
 ("Deferred tax", DEF_TAX), ("Current tax expense", CUR_TAX),
])
wc = OD([
 ("(Increase)/decrease in receivables (net)", -r2(dWC("AR") + dWC("ALLOW") + dWC("PREPAY"))),
 ("(Increase)/decrease in inventories", -dWC("INV")),
 ("Increase/(decrease) in payables & accruals (excl FX)", -r2(dWC("AP") + dWC("ACCR") + dWC("CC") + FX_LOSS)),
 ("Increase/(decrease) in GST", -dWC("GST")),
 ("Increase/(decrease) in employee entitlements", -r2(dWC("PAYE") + dWC("HOL"))),
 ("Income tax paid", -r2(dWC("ITAX") + CUR_TAX)),
])
# HP & lease interest are paid within instalments (cash) - they are in profit as expense and paid: no adjustment.
OPERATING_INDIRECT = r2(NPAT + sum(noncash.values()) + sum(wc.values()))

if __name__ == "__main__":
    for n in PL_ORDER: print(f"{n:50s}{PY_PL_ISSUED[n]:15,.2f}{PY_PL_RESTATED[n]:15,.2f}{FY_PL[n]:15,.2f}{FY24_PL[n]:15,.2f}")
    print()
    for n in BS_ORDER: print(f"{n:50s}{PY_BS_ISSUED[n]:15,.2f}{PY_BS_RESTATED[n]:15,.2f}{FY_BS[n]:15,.2f}{FY24_BS.get(n,0):15,.2f}")
    print("operating residual", OPERATING_NET, "indirect", OPERATING_INDIRECT, "cash open", CASH_OPEN, "close", CASH_CLOSE)

# PY cash flow FY2025 (summary)
PY_CF_INVEST = OD([("Purchase of property, plant and equipment", -r2(PY_BS_ISSUED["Property, plant and equipment"] - FY24_BS["Property, plant and equipment"] + PY_PL_ISSUED["Depreciation and amortisation"] - PREM_DEP_FY25 - 6000.00))])
PY_CF_FIN = OD([("Repayment of term loan", -120000.00), ("Repayment of lease liabilities (principal)", -r2(156000.00 - PREM_INT_FY25)), ("Dividends paid", -PY_DIVIDEND),
                ("Net advances (to)/from shareholders", r2(PY_BS_ISSUED["Shareholder current accounts"] - FY24_BS["Shareholder current accounts"]))])
PY_CF_OP = r2(PY_BS_ISSUED["Cash and cash equivalents"] - FY24_BS["Cash and cash equivalents"] - sum(PY_CF_INVEST.values()) - sum(PY_CF_FIN.values()))
