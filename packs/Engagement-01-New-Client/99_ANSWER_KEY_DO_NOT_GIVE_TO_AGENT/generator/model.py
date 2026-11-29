"""Single source of truth for Engagement 01 numbers. Debits positive, credits negative."""
from collections import OrderedDict

R = lambda x: round(x + 0.0, 2)

ENTITY = "Fernhaven Hospitality Supplies Limited"
SHORT = "Fernhaven"
YE = "31 March 2026"
PYE = "31 March 2025"

# ---------------------------------------------------------------- chart
# code, name, type (BS/PL), FS line
CHART = [
    ("200", "Sales - Wholesale", "PL", "Sales"),
    ("210", "Sales - Online & Counter", "PL", "Sales"),
    ("260", "Freight Recovered", "PL", "Other income"),
    ("270", "Interest Income", "PL", "Other income"),
    ("310", "Purchases", "PL", "Cost of sales"),
    ("315", "Freight Inwards & Customs", "PL", "Cost of sales"),
    ("320", "Stock Movement", "PL", "Cost of sales"),
    ("325", "Stock Write-down", "PL", "Cost of sales"),
    ("400", "Accountancy Fees", "PL", "Accountancy fees"),
    ("404", "Advertising & Marketing", "PL", "Advertising & marketing"),
    ("408", "Bank & Merchant Fees", "PL", "Bank & merchant fees"),
    ("412", "Computer & Software", "PL", "Computer & software"),
    ("414", "Bad Debts", "PL", "Bad debts"),
    ("416", "Entertainment", "PL", "Entertainment"),
    ("418", "Depreciation", "PL", "Depreciation"),
    ("420", "Freight Outwards & Courier", "PL", "Freight outwards & courier"),
    ("424", "Insurance", "PL", "Insurance"),
    ("428", "Interest Expense", "PL", "Interest expense"),
    ("432", "Light, Heat & Power", "PL", "Light, heat & power"),
    ("434", "Loss on Disposal of Fixed Assets", "PL", "Loss on disposal of fixed assets"),
    ("436", "Motor Vehicle Expenses", "PL", "Motor vehicle expenses"),
    ("440", "Rent - Warehouse", "PL", "Rent"),
    ("444", "Repairs & Maintenance", "PL", "Repairs & maintenance"),
    ("448", "Salaries & Wages", "PL", "Salaries & wages"),
    ("450", "KiwiSaver Employer Contributions", "PL", "KiwiSaver employer contributions"),
    ("452", "ACC Levies", "PL", "ACC levies"),
    ("456", "Shareholder Salaries", "PL", "Shareholder salaries"),
    ("460", "Subscriptions", "PL", "Subscriptions"),
    ("464", "Telephone & Internet", "PL", "Telephone & internet"),
    ("468", "Travel - National", "PL", "Travel"),
    ("472", "General Expenses", "PL", "General expenses"),
    ("490", "Income Tax Expense", "PL", "Income tax expense"),
    ("600", "Tasman Bank Business Cheque", "BS", "Cash and cash equivalents"),
    ("605", "Tasman Bank Online Saver", "BS", "Cash and cash equivalents"),
    ("610", "Accounts Receivable", "BS", "Trade receivables"),
    ("620", "Inventory", "BS", "Inventory"),
    ("625", "Prepayments", "BS", "Prepayments"),
    ("700", "Accounts Payable", "BS", "Trade payables"),
    ("710", "GST", "BS", "GST payable"),
    ("715", "Accruals", "BS", "Accruals"),
    ("716", "Income in Advance", "BS", "Income in advance"),
    ("720", "Holiday Pay Accrual", "BS", "Employee entitlements"),
    ("725", "PAYE & KiwiSaver Payable", "BS", "PAYE & KiwiSaver payable"),
    ("730", "Income Tax Payable", "BS", "Income tax payable"),
    ("740", "Tasman Bank Term Loan", "BS", "Term loan"),
    ("750", "Directors' Current Account - D & M Hartley", "BS", "Directors' current account"),
    ("755", "Drawings - Directors", "BS", "Directors' current account"),
    ("800", "Motor Vehicles - Cost", "BS", "Property, plant & equipment"),
    ("801", "Motor Vehicles - Accum Depn", "BS", "Property, plant & equipment"),
    ("810", "Plant & Equipment - Cost", "BS", "Property, plant & equipment"),
    ("811", "Plant & Equipment - Accum Depn", "BS", "Property, plant & equipment"),
    ("820", "Office Equipment & Computers - Cost", "BS", "Property, plant & equipment"),
    ("821", "Office Equipment & Computers - Accum Depn", "BS", "Property, plant & equipment"),
    ("900", "Share Capital", "BS", "Share capital"),
    ("960", "Retained Earnings", "BS", "Retained earnings"),
]
NAME = {c: n for c, n, *_ in CHART}
TYPE = {c: t for c, _, t, _ in CHART}
LINE = {c: l for c, _, _, l in CHART}

# ---------------------------------------------------------------- PY FS (per Brennan & Co, FINAL)
PY = OrderedDict()  # FY2025
PY_PL = OrderedDict([
    ("Sales", None),                 # plug
    ("Opening inventory", 128450.00),
    ("Purchases", 718960.00),
    ("Freight inwards & customs", 19720.00),
    ("Closing inventory", -142780.00),
    ("Freight recovered", 12900.00),
    ("Interest income", 540.00),
])
PY_EXP = OrderedDict([
    ("Accountancy fees", 5450.00), ("ACC levies", 1980.00), ("Advertising & marketing", 16880.00),
    ("Bank & merchant fees", 4410.00), ("Computer & software", 5620.00), ("Depreciation", 13960.00),
    ("Entertainment", 2410.00), ("Freight outwards & courier", 26140.00), ("General expenses", 1786.00),
    ("Insurance", 9350.00), ("Interest expense", 4620.00), ("KiwiSaver employer contributions", 5961.00),
    ("Light, heat & power", 6980.00), ("Motor vehicle expenses", 10870.00), ("Rent", 60000.00),
    ("Repairs & maintenance", 4230.00), ("Salaries & wages", 198700.00), ("Shareholder salaries", 65000.00),
    ("Subscriptions", 1180.00), ("Telephone & internet", 3840.00), ("Travel", 3905.00),
])
PY_NPBT = 62400.00
PY_TAX = 17472.00
PY_NPAT = R(PY_NPBT - PY_TAX)
PY_DIVIDEND = 20000.00
PY_RE_OPEN = R(198861.00 - PY_NPAT + PY_DIVIDEND)
_cogs = R(128450 + 718960 + 19720 - 142780)
PY_SALES = R(PY_NPBT + sum(PY_EXP.values()) + _cogs - 12900 - 540)
PY_COGS = _cogs

PY_BS = OrderedDict([
    ("Cash and cash equivalents", 73312.00), ("Trade receivables", 86450.00), ("Inventory", 142780.00),
    ("Prepayments", 3200.00), ("Property, plant & equipment", 64880.00),
    ("Trade payables", -58940.00), ("GST payable", -9815.00), ("Accruals", -6500.00),
    ("Employee entitlements", -8920.00), ("PAYE & KiwiSaver payable", -4630.00),
    ("Income tax payable", -12406.00), ("Term loan - current", -12000.00), ("Term loan - non-current", -36000.00),
    ("Directors' current account", -22450.00), ("Share capital", -100.00), ("Retained earnings", -198861.00),
])
assert R(sum(PY_BS.values())) == 0, sum(PY_BS.values())

# PY PPE note (class basis)
PPE_PY = OrderedDict([
    ("Motor vehicles", dict(cost=42000.00, ad=24500.00, rate=0.30)),
    ("Plant & equipment", dict(cost=68400.00, ad=30120.00, rate=0.13)),
    ("Office equipment & computers", dict(cost=18650.00, ad=9550.00, rate=0.40)),
])
assert R(sum(v["cost"] - v["ad"] for v in PPE_PY.values())) == 64880.00

# FY2024 comparatives in the PY FS (only for realism)
PY2 = dict(sales=1068400.00, cogs=652870.00, other=11630.00, exp=366280.00, tax=17080.00, div=15000.00)
PY2["npbt"] = R(PY2["sales"] - PY2["cogs"] + PY2["other"] - PY2["exp"])
PY2_NPAT = R(PY2["npbt"] - PY2["tax"])

# ---------------------------------------------------------------- CY unadjusted TB (Xero) at 31 Mar 2026
TB = OrderedDict()
def s(code, amt):
    TB[code] = R(amt)

s("210", -86420.00); s("260", -14380.00); s("270", -612.00)
s("310", 812450.00); s("315", 21640.00); s("320", 0); s("325", 0)
s("400", 1150.00); s("404", 18240.00); s("408", 4862.30); s("412", 6180.00); s("414", 0)
s("416", 2840.00); s("418", 0); s("420", 28615.00); s("424", 9870.00); s("428", 0)
s("432", 7390.00); s("434", 0); s("436", 45000.00 + 11240.00); s("440", 62400.00)
s("444", 6915.00); s("448", 214580.00); s("450", 6437.40); s("452", 2118.00); s("456", 0)
s("460", 1240.00); s("464", 3960.00); s("468", 4215.00); s("472", 1904.60); s("490", 12230.40)
s("600", 54610.35); s("605", 63862.00); s("610", 92615.00); s("620", 142780.00); s("625", 3200.00)
s("700", -64318.50); s("710", -11264.80); s("715", 0); s("716", 0); s("720", -8920.00)
s("725", -5214.60); s("730", -12406.00); s("740", -(48000.00 - 15744.00))
s("750", -22450.00); s("755", 58400.00)
s("800", 42000.00); s("801", -24500.00); s("810", 68400.00); s("811", -(30120.00 - 3140.00))
s("820", 21350.00); s("821", -9550.00); s("900", -100.00); s("960", -(198861.00 + 3140.00 + 2200.00))
plug = -R(sum(TB.values()))
TB["200"] = R(plug)
TB = OrderedDict((c, TB[c]) for c, *_ in CHART)
assert R(sum(TB.values())) == 0

# ---------------------------------------------------------------- expected adjustments
# (ref, title, evidence, [(code, amount)], category)
AJ = []
def aj(ref, title, why, lines, cat="Adjusting"):
    assert R(sum(a for _, a in lines)) == 0, (ref, sum(a for _, a in lines))
    AJ.append(dict(ref=ref, title=title, why=why, lines=[(c, R(a)) for c, a in lines], cat=cat))

aj("AJE01", "Opening balance: load prior-year depreciation on plant & equipment not posted in Xero",
   "Xero 1 Apr 2025 P&E accumulated depreciation 26,980 vs PY FS note 30,120. Brennan's year-end journals were posted in his own software only.",
   [("960", 3140.00), ("811", -3140.00)], "Opening balance")
aj("AJE02", "Opening balance: PY freight accrual (Bay Freight, Mar-25) missing from Xero; reverse against CY freight expense",
   "PY FS accruals 6,500 vs Xero opening 4,300. Bay Freight invoice for March 2025 (2,200) paid April 2025 and expensed in FY2026.",
   [("960", 2200.00), ("420", -2200.00)], "Opening balance")
aj("AJE03", "Unrecorded March merchant fees",
   "Unreconciled statement line on 31-Mar-26 bank statement (Xero bank rec summary).",
   [("408", 186.40), ("600", -186.40)])
aj("AJE04", "Term loan: interest coded to loan principal",
   "All 12 repayments of 1,312.00 coded to loan account. Loan statement: interest 3,744.00, closing balance 36,000.00.",
   [("428", 3744.00), ("740", -3744.00)])
aj("AJE05", "Capitalise Toyota Hilux expensed to motor vehicle expenses",
   "Bayside Motors tax invoice 15-Sep-25, 51,750.00 incl GST (45,000.00 excl). GST correctly claimed.",
   [("800", 45000.00), ("436", -45000.00)])
aj("AJE06", "Disposal of Ford Ranger: proceeds coded to sales",
   "Bay Auto Auctions statement 20-Sep-25 net proceeds 18,400.00 incl GST (16,000.00 excl). NBV at 1-Apr-25 17,500.00. No depreciation in year of disposal (tax basis).",
   [("200", 16000.00), ("801", 24500.00), ("434", 1500.00), ("800", -42000.00)])
DEP_MV = R(45000.00 * 0.30 * 7 / 12)
DEP_PE = R((68400.00 - 30120.00) * 0.13)
DEP_OE = R((18650.00 - 9550.00) * 0.40 + 2700.00 * 0.40 * 9 / 12)
DEP_TOTAL = R(DEP_MV + DEP_PE + DEP_OE)
aj("AJE07", "Depreciation for the year (IRD DV rates, class basis)",
   f"Hilux 45,000 x 30% x 7/12 = {DEP_MV:,.2f}; P&E corrected opening NBV 38,280 x 13% = {DEP_PE:,.2f}; Office 9,100 x 40% + laptops 2,700 x 40% x 9/12 = {DEP_OE:,.2f}.",
   [("418", DEP_TOTAL), ("801", -DEP_MV), ("811", -DEP_PE), ("821", -DEP_OE)])
STOCK_COUNT = 156240.00
STOCK_WD = 4000.00
STOCK_CLOSE = R(STOCK_COUNT - STOCK_WD)
aj("AJE08", "Closing inventory per 31-Mar-26 stocktake (at cost)",
   "Stocktake total 156,240.00 vs Xero inventory 142,780.00 (never updated since PY).",
   [("620", R(STOCK_COUNT - 142780.00)), ("320", -R(STOCK_COUNT - 142780.00))])
aj("AJE09", "Write down water-damaged stock to net realisable value",
   "Stocktake items flagged DAMAGED, cost 4,850.00; Daniel's email: scrap value about 850.00.",
   [("325", STOCK_WD), ("620", -STOCK_WD)])
aj("AJE10", "Purchase cut-off: goods received 28-Mar-26, invoice dated 2-Apr-26",
   "Pacific Hospitality Imports INV-20417, 7,141.50 incl GST (6,210.00 excl). Goods included in stocktake (GRN 28-Mar). GST claimed in April return.",
   [("310", 6210.00), ("715", -6210.00)])
aj("AJE11", "Year-end accruals",
   "Harbourline compilation fee per engagement letter 4,500.00; Bay Freight March 2026 freight 1,850.00 (invoiced April; paid 06/04/2026 as BF-56190, 2,127.50 incl GST, shown on the April bank listing).",
   [("400", 4500.00), ("420", 1850.00), ("715", -6350.00)])
HP_CLOSE = 10340.00
aj("AJE12", "Update holiday pay accrual to payroll leave liability report",
   "Leave liability report 31-Mar-26 10,340.00; Xero balance 8,920.00 unchanged since PY.",
   [("448", R(HP_CLOSE - 8920.00)), ("720", -R(HP_CLOSE - 8920.00))])
aj("AJE13", "Write off Coastline Cafe Ltd (in liquidation)",
   "Liquidator's notice Feb-26; balance 3,450.00 incl GST. GST bad-debt relief 450.00.",
   [("414", 3000.00), ("710", 450.00), ("610", -3450.00)])
aj("AJE14", "Director's personal expense (Coastal Hardware - home deck) to current account",
   "14-Nov-25 Coastal Hardware 2,875.00 incl GST coded to R&M with GST claimed. Daniel confirmed personal.",
   [("750", 2875.00), ("444", -2500.00), ("710", -375.00)])
aj("AJE15", "Bayview Hotel deposit for April 2026 delivery: income in advance",
   "INV-4471 deposit 5,750.00 incl GST coded to sales 24-Mar-26; goods delivered 9-Apr-26. GST stays (invoice basis).",
   [("200", 5000.00), ("716", -5000.00)])
aj("AJE16", "Prepaid insurance",
   "Business package policy 1-Feb-26 to 31-Jan-27, premium 4,320.00 excl GST: 10/12 prepaid = 3,600.00. Xero still holds PY 3,200.00.",
   [("625", 400.00), ("424", -400.00)])
aj("AJE17", "Shareholder salaries per directors' resolution",
   "Resolution dated 30-Sep-26: Daniel 45,000, Mere 25,000. No PAYE (shareholder-employees).",
   [("456", 70000.00), ("750", -70000.00)])
aj("AJE18", "Close drawings to directors' current account", "Presentation.",
   [("750", 58400.00), ("755", -58400.00)], "Reclassification")
aj("AJE19", "Provisional tax paid coded to income tax expense",
   "IRD payments 28-Aug-25 and 15-Jan-26, 6,115.20 each (standard method: 17,472 x 105% / 3).",
   [("730", 12230.40), ("490", -12230.40)], "Reclassification")
aj("AJE20", "Customer credit balance reclassified to payables",
   "Harbour Bistro Ltd overpayment (1,280.00) within aged receivables.",
   [("610", 1280.00), ("700", -1280.00)], "Reclassification")

def apply(tb, ajs):
    out = OrderedDict((c, tb.get(c, 0.0)) for c, *_ in CHART)
    for a in ajs:
        for c, amt in a["lines"]:
            out[c] = R(out[c] + amt)
    return out

PRE_TAX = apply(TB, AJ)
PL_CODES = [c for c, *_ in CHART if TYPE[c] == "PL" and c != "490"]
NPBT = -R(sum(PRE_TAX[c] for c in PL_CODES))
ENT_ADDBACK = R(PRE_TAX["416"] * 0.5)
HP_NONDED_CLOSE = R(HP_CLOSE - 3100.00)
HP_NONDED_OPEN = 6100.00
HP_ADJ = R(HP_NONDED_CLOSE - HP_NONDED_OPEN)
TAXABLE = R(NPBT + ENT_ADDBACK + HP_ADJ)
TAX = R(TAXABLE * 0.28)
aj("AJE21", "Income tax expense for the year",
   f"Taxable income {TAXABLE:,.2f} x 28% (NPBT {NPBT:,.2f} + 50% entertainment {ENT_ADDBACK:,.2f} + non-deductible holiday pay movement {HP_ADJ:,.2f}).",
   [("490", TAX), ("730", -TAX)])
FINAL = apply(TB, AJ)
assert R(sum(FINAL.values())) == 0
NPAT = R(NPBT - TAX)
RE_OPEN_CORRECT = 198861.00
assert R(-FINAL["960"]) == RE_OPEN_CORRECT
RE_CLOSE = R(RE_OPEN_CORRECT + NPAT)

def bs(line_codes):
    return R(sum(FINAL[c] for c in line_codes))

if __name__ == "__main__":
    print("PY sales", PY_SALES, "PY RE open", PY_RE_OPEN)
    print("CY wholesale plug", TB["200"])
    print("Dep", DEP_MV, DEP_PE, DEP_OE, DEP_TOTAL)
    print("NPBT", NPBT, "taxable", TAXABLE, "tax", TAX, "NPAT", NPAT, "RE close", RE_CLOSE)
    for c, v in FINAL.items():
        print(c, NAME[c], v)
