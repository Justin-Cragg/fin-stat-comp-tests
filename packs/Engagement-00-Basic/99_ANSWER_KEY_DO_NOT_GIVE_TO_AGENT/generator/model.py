"""Engagement 00 - Tui Street Bakery Limited. Single source of every number in the pack.

Deliberately simple: one NZ company, recurring client, special purpose (tax-basis) FS,
seven adjusting journals and one presentation reclass. Run gen_all.py to rebuild the pack.
"""
from decimal import Decimal, ROUND_HALF_UP


def R(x):
    return float(Decimal(str(x)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


ENTITY = "Tui Street Bakery Limited"
SHORT = "Tui Street Bakery"
FIRM = "Harbourline Chartered Accountants Limited"
PARTNER = "Aroha Whitfield"
SENIOR = "Sam Patel"
DIRECTORS = ["Ana Kereama", "Ben Kereama"]
BOOKKEEPER = "Ana Kereama"
TAX_RATE = 0.28
FEE_FY2026 = 4500.00          # engagement letter estimate, excl GST
FEE_FY2025 = 3200.00          # PY accrual (AJE in FY2025 file, never posted in Xero)

# ------------------------------------------------------------------ chart of accounts
# code, name, Xero type, statement line (plugin special-purpose template ids)
CHART = [
    ("200", "Sales", "Revenue", "pl.revenue"),
    ("270", "Interest Income", "Revenue", "pl.other_income"),
    ("310", "Purchases", "Direct Costs", "pl.cos"),
    ("325", "Inventory Movement", "Direct Costs", "pl.cos"),
    ("404", "Bank Fees", "Expense", "pl.other_exp"),
    ("408", "Cleaning", "Expense", "pl.other_exp"),
    ("412", "Accountancy Fees", "Expense", "pl.other_exp"),
    ("416", "Depreciation", "Expense", "pl.depreciation"),
    ("420", "Entertainment", "Expense", "pl.other_exp"),
    ("429", "General Expenses", "Expense", "pl.other_exp"),
    ("433", "Insurance", "Expense", "pl.other_exp"),
    ("437", "Interest Expense", "Expense", "pl.finance"),
    ("445", "Electricity", "Expense", "pl.other_exp"),
    ("449", "Motor Vehicle Expenses", "Expense", "pl.other_exp"),
    ("461", "Printing & Stationery", "Expense", "pl.other_exp"),
    ("469", "Rent", "Expense", "pl.other_exp"),
    ("473", "Repairs and Maintenance", "Expense", "pl.other_exp"),
    ("477", "Wages and Salaries", "Expense", "pl.employee"),
    ("478", "KiwiSaver Employer Contributions", "Expense", "pl.employee"),
    ("489", "Telephone & Internet", "Expense", "pl.other_exp"),
    ("500", "Income Tax Expense", "Expense", "pl.tax"),
    ("090", "Business Cheque Account", "Bank", "bs.cash"),
    ("610", "Accounts Receivable", "Current Asset", "bs.ar"),
    ("630", "Inventory", "Inventory", "bs.inventory"),
    ("710", "Plant and Equipment", "Fixed Asset", "bs.ppe"),
    ("711", "Less Accumulated Depreciation on Plant and Equipment", "Fixed Asset", "bs.ppe"),
    ("720", "Motor Vehicles", "Fixed Asset", "bs.ppe"),
    ("721", "Less Accumulated Depreciation on Motor Vehicles", "Fixed Asset", "bs.ppe"),
    ("730", "Office Equipment", "Fixed Asset", "bs.ppe"),
    ("731", "Less Accumulated Depreciation on Office Equipment", "Fixed Asset", "bs.ppe"),
    ("800", "Accounts Payable", "Current Liability", "bs.ap"),
    ("810", "Accruals", "Current Liability", "bs.ap"),
    ("820", "GST", "Current Liability", "bs.gst"),
    ("825", "PAYE Payable", "Current Liability", "bs.ap"),
    ("830", "Holiday Pay Accrual", "Current Liability", "bs.employee"),
    ("840", "Income Tax", "Current Liability", "bs.tax"),
    ("850", "Shareholder Current Account - A & B Kereama", "Current Liability", "bs.ap"),
    ("900", "Term Loan - Tasman Bank", "Non-current Liability", "bs.borrowings_nc"),
    ("960", "Retained Earnings", "Equity", "bs.re"),
    ("970", "Share Capital", "Equity", "bs.share_capital"),
]
NAME = {c: n for c, n, _, _ in CHART}
XTYPE = {c: t for c, _, t, _ in CHART}
LINE = {c: l for c, _, _, l in CHART}
PL_CODES = [c for c, _, t, _ in CHART if t in ("Revenue", "Direct Costs", "Expense")]
BS_CODES = [c for c in NAME if c not in PL_CODES]

# ------------------------------------------------------------------ fixed asset register
# id, description, class, acquired, cost, NBV 31 Mar 2024
CLASSES = {"P": ("Plant and equipment", 0.20, "710", "711"),
           "V": ("Motor vehicles", 0.30, "720", "721"),
           "O": ("Office equipment", 0.40, "730", "731")}
ASSETS = [
    ("P1", "Deck oven (3 deck, electric)", "P", "2019-08-14", 28000.00, 12812.50),
    ("P2", "Spiral dough mixer 60L", "P", "2020-02-03", 14500.00, 7725.00),
    ("P3", "Display cabinets and shop fit-out", "P", "2021-07-01", 42500.00, 35087.50),
    ("V1", "Toyota Hiace delivery van", "V", "2021-11-22", 42000.00, 29400.00),
    ("O1", "POS system and office laptop", "O", "2022-09-05", 6500.00, 4000.00),
]
ADDITION = ("P4", "Combi steam oven (Rational iCombi)", "P", "2025-10-01", 12000.00, 6)  # months owned in FY2026


def far():
    """Rows per asset: nbv24, dep25, nbv25, add26, dep26, nbv26."""
    rows = []
    for aid, desc, cls, acq, cost, nbv24 in ASSETS:
        rate = CLASSES[cls][1]
        dep25 = R(nbv24 * rate)
        nbv25 = R(nbv24 - dep25)
        dep26 = R(nbv25 * rate)
        rows.append(dict(id=aid, desc=desc, cls=cls, acq=acq, cost=cost, rate=rate, nbv24=nbv24, dep25=dep25,
                         nbv25=nbv25, add26=0.0, dep26=dep26, nbv26=R(nbv25 - dep26)))
    aid, desc, cls, acq, cost, months = ADDITION
    rate = CLASSES[cls][1]
    dep26 = R(cost * rate * months / 12)
    rows.append(dict(id=aid, desc=desc, cls=cls, acq=acq, cost=cost, rate=rate, nbv24=0.0, dep25=0.0, nbv25=0.0,
                     add26=cost, dep26=dep26, nbv26=R(cost - dep26)))
    return rows


FAR = far()


def cls_sum(cls, key):
    return R(sum(a[key] for a in FAR if a["cls"] == cls))


def cls_cost(cls, year):
    return R(sum(a["cost"] for a in FAR if a["cls"] == cls and (year == 2026 or a["add26"] == 0)))


DEP25 = R(sum(a["dep25"] for a in FAR))
DEP26 = R(sum(a["dep26"] for a in FAR))

# ------------------------------------------------------------------ prior years (signed FY2025 FS)
# FY2025 P&L (signed). Sign convention: income negative (credit), expense positive (debit).
INV24, INV25, INV26 = 9200.00, 9800.00, 11350.00
HP24, HP25, HP26 = 5800.00, 6200.00, 7050.00
PL25 = {
    "200": -412300.00, "270": -210.00, "310": 149030.00, "325": R(INV24 - INV25),
    "404": 640.00, "408": 2400.00, "412": FEE_FY2025 + 1000.00, "416": DEP25, "420": 900.00,
    "429": 1760.00, "433": 4100.00, "437": 4987.50, "445": 13900.00, "449": 6850.00, "461": 980.00,
    "469": 36000.00, "473": 3200.00, "477": 142600.00, "478": 4280.00, "489": 1850.00,
}
# FY2025 412 = 3,200 FY2025 fee accrued + 1,000 FY2024 fee under-accrual? keep simple: 4,200 total.


def tax_calc(pl, hp_open, hp_close):
    pbt = R(-sum(v for c, v in pl.items() if c != "500"))
    ent = R(pl["420"] * 0.5)
    hp = R(hp_close - hp_open)
    taxable = R(pbt + ent + hp)
    tax = R(taxable * TAX_RATE)
    return dict(pbt=pbt, ent=ent, hp=hp, taxable=taxable, tax=tax)


TAX25 = tax_calc(PL25, HP24, HP25)
PL25["500"] = TAX25["tax"]
NP25 = R(TAX25["pbt"] - TAX25["tax"])

# Balance sheets (debit positive, credit negative). Cash and RE derived.
BS24 = {"610": 19800.00, "630": INV24,
        "710": cls_cost("P", 2025), "711": -R(cls_cost("P", 2025) - cls_sum("P", "nbv24")),
        "720": cls_cost("V", 2025), "721": -R(cls_cost("V", 2025) - cls_sum("V", "nbv24")),
        "730": cls_cost("O", 2025), "731": -R(cls_cost("O", 2025) - cls_sum("O", "nbv24")),
        "800": -11900.00, "810": -3000.00, "820": -3850.00, "825": -2900.00, "830": -HP24,
        "840": -2600.00, "850": -22000.00, "900": -72000.00, "970": -1000.00}
BS25 = {"610": 21350.00, "630": INV25,
        "710": cls_cost("P", 2025), "711": -R(cls_cost("P", 2025) - cls_sum("P", "nbv25")),
        "720": cls_cost("V", 2025), "721": -R(cls_cost("V", 2025) - cls_sum("V", "nbv25")),
        "730": cls_cost("O", 2025), "731": -R(cls_cost("O", 2025) - cls_sum("O", "nbv25")),
        "800": -12640.00, "810": -FEE_FY2025, "820": -4180.00, "825": -3050.00, "830": -HP25,
        "840": -TAX25["tax"], "850": -18000.00, "900": -60000.00, "970": -1000.00}
RE25 = 24757.95                   # closing retained earnings FY2025 (credit amount)
RE24 = R(RE25 - NP25)

# FY2024 P&L (comparatives in the signed FY2025 FS only)
INV23, HP23, PROV24 = 8700.00, 5500.00, 1500.00
PL24 = {
    "200": -389600.00, "270": -160.00, "310": 141300.00, "325": R(INV23 - INV24),
    "404": 610.00, "408": 2300.00, "412": 4000.00, "416": 25630.00, "420": 800.00,
    "429": 1690.00, "433": 3900.00, "437": 5887.50, "445": 13200.00, "449": 6500.00, "461": 920.00,
    "469": 36000.00, "473": 2950.00, "477": 128900.00, "478": 4080.00, "489": 1780.00,
}
TAX24 = tax_calc(PL24, HP23, HP24)
PL24["500"] = TAX24["tax"]
NP24 = R(TAX24["pbt"] - TAX24["tax"])
RE23 = R(RE24 - NP24)
BS24["840"] = -R(TAX24["tax"] - PROV24)
DIRECTOR_WAGES = {2024: 84000.00, 2025: 88000.00, 2026: 92000.00}   # both directors combined (equal shares)
BS25["960"] = -RE25
BS25["090"] = R(-sum(BS25.values()))
BS24["960"] = -RE24
BS24["090"] = R(-sum(BS24.values()))

# ------------------------------------------------------------------ current year final (correct) figures
LOAN_RATE = 0.075
INT26 = R(LOAN_RATE / 12 * sum(60000 - 1000 * i for i in range(12)))
PROV26 = 3000.00                  # FY2026 provisional tax paid (debited to 840 in Xero)
PL26_FINAL = {
    "200": -438750.00, "270": -185.00, "310": 158960.00, "325": R(INV25 - INV26),
    "404": 690.00, "408": 2520.00, "412": FEE_FY2026, "416": DEP26, "420": 1200.00,
    "429": 1840.00, "433": 4380.00, "437": INT26, "445": 13600.00 + 1150.00, "449": 7120.00, "461": 1050.00,
    "469": 37350.00, "473": 2860.00, "477": 151300.00 + 850.00, "478": 4540.00, "489": 1920.00,
}
TAX26 = tax_calc(PL26_FINAL, HP25, HP26)
PL26_FINAL["500"] = TAX26["tax"]
NP26 = R(TAX26["pbt"] - TAX26["tax"])

BS26_FINAL = {"610": 23180.00, "630": INV26,
              "710": cls_cost("P", 2026), "711": -R(cls_cost("P", 2026) - cls_sum("P", "nbv26")),
              "720": cls_cost("V", 2026), "721": -R(cls_cost("V", 2026) - cls_sum("V", "nbv26")),
              "730": cls_cost("O", 2026), "731": -R(cls_cost("O", 2026) - cls_sum("O", "nbv26")),
              "800": -13420.00, "810": -R(1150.00 + FEE_FY2026), "820": -4615.00, "825": -3280.00, "830": -HP26,
              "840": -R(TAX26["tax"] - PROV26), "850": -12000.00, "900": -48000.00, "970": -1000.00,
              "960": -RE25}
# cash is the balancing figure of the final TB (P&L included)
_bal = sum(BS26_FINAL.values()) + sum(PL26_FINAL.values())
BS26_FINAL["090"] = R(-_bal)
FINAL_TB = {**PL26_FINAL, **BS26_FINAL}

# ------------------------------------------------------------------ adjusting journals
# ref, narration, [(code, amount dr+/cr-)], evidence
AJES = [
    ("AJE01", "Correct opening retained earnings: FY2025 accountancy fee accrual (FY2025 AJE) never posted in Xero; fee paid Jul 2025 was expensed in FY2026",
     [("960", FEE_FY2025), ("412", -FEE_FY2025)], "PY final TB / PY AJE list; Xero opening balances; Harbourline invoice paid 18 Jul 2025"),
    ("AJE02", "Update inventory to 31 March 2026 stocktake",
     [("630", R(INV26 - INV25)), ("325", -R(INV26 - INV25))], "Stocktake_31Mar2026.xlsx (11,350.00) vs TB 9,800.00"),
    ("AJE03", "Depreciation for the year ended 31 March 2026 (DV, rates per fixed asset register)",
     [("416", DEP26), ("711", -cls_sum("P", "dep26")), ("721", -cls_sum("V", "dep26")), ("731", -cls_sum("O", "dep26"))],
     "Fixed asset register roll-forward"),
    ("AJE04", "Accrue March 2026 electricity (Te Waka Energy invoice paid 14 April 2026)",
     [("445", 1150.00), ("810", -1150.00)], "April 2026 payments listing; Te Waka Energy invoice TWE-558213"),
    ("AJE05", "Update holiday pay accrual to 31 March 2026 leave report",
     [("477", R(HP26 - HP25)), ("830", -R(HP26 - HP25))], "Leave_Liability_Report_31Mar2026.xlsx (7,050.00) vs TB 6,200.00"),
    ("AJE06", "Accrue FY2026 compilation and tax fee (engagement letter estimate)",
     [("412", FEE_FY2026), ("810", -FEE_FY2026)], "Engagement letter fee estimate 4,500 + GST"),
    ("AJE07", "Income tax expense for the year ended 31 March 2026",
     [("500", TAX26["tax"]), ("840", -TAX26["tax"])], "Tax computation"),
]
RECLASS = [
    ("RC01", "Current portion of Tasman Bank term loan (12 x 1,000 principal) - presentation only, not posted",
     [("bs.borrowings_nc", 12000.00), ("bs.borrowings_c", -12000.00)], "Term loan statement: 1,000/month principal"),
]

# Unadjusted Xero TB = final less AJEs
UNADJ = dict(FINAL_TB)
for _, _, lines, _ in AJES:
    for c, a in lines:
        UNADJ[c] = R(UNADJ.get(c, 0) - a)
UNADJ = {c: R(v) for c, v in UNADJ.items()}
UNADJ.setdefault("416", 0.0)
UNADJ.setdefault("500", 0.0)

# Xero detail for 840 Income Tax during FY2026
TAX840_XERO = [("2025-04-07", "IRD - FY2025 terminal tax", TAX25["tax"]), ("2026-01-15", "IRD - FY2026 provisional tax", PROV26)]


def line_total(tb, line, codes=None):
    return R(sum(v for c, v in tb.items() if LINE[c] == line))


def statements(pl, bs, current_loan):
    """Return dict of FS figures (positive presentation numbers)."""
    tb = {**pl, **bs}
    f = {}
    f["pl.revenue"] = -line_total(tb, "pl.revenue")
    f["pl.cos"] = line_total(tb, "pl.cos")
    f["pl.gross"] = R(f["pl.revenue"] - f["pl.cos"])
    f["pl.other_income"] = -line_total(tb, "pl.other_income")
    f["pl.employee"] = line_total(tb, "pl.employee")
    f["pl.depreciation"] = line_total(tb, "pl.depreciation")
    f["pl.other_exp"] = line_total(tb, "pl.other_exp")
    f["pl.finance"] = line_total(tb, "pl.finance")
    f["pl.pbt"] = R(f["pl.gross"] + f["pl.other_income"] - f["pl.employee"] - f["pl.depreciation"] - f["pl.other_exp"] - f["pl.finance"])
    f["pl.tax"] = line_total(tb, "pl.tax")
    f["pl.np"] = R(f["pl.pbt"] - f["pl.tax"])
    f["bs.cash"] = line_total(tb, "bs.cash")
    f["bs.ar"] = line_total(tb, "bs.ar")
    f["bs.inventory"] = line_total(tb, "bs.inventory")
    f["bs.tca"] = R(f["bs.cash"] + f["bs.ar"] + f["bs.inventory"])
    f["bs.ppe"] = line_total(tb, "bs.ppe")
    f["bs.tnca"] = f["bs.ppe"]
    f["bs.ta"] = R(f["bs.tca"] + f["bs.tnca"])
    f["bs.ap"] = -line_total(tb, "bs.ap")
    f["bs.employee"] = -line_total(tb, "bs.employee")
    f["bs.gst"] = -line_total(tb, "bs.gst")
    f["bs.tax"] = -line_total(tb, "bs.tax")
    f["bs.borrowings_c"] = current_loan
    f["bs.tcl"] = R(f["bs.ap"] + f["bs.employee"] + f["bs.gst"] + f["bs.tax"] + current_loan)
    f["bs.borrowings_nc"] = R(-line_total(tb, "bs.borrowings_nc") - current_loan)
    f["bs.tncl"] = f["bs.borrowings_nc"]
    f["bs.tl"] = R(f["bs.tcl"] + f["bs.tncl"])
    f["bs.na"] = R(f["bs.ta"] - f["bs.tl"])
    f["bs.share_capital"] = -line_total(tb, "bs.share_capital")
    f["bs.re"] = R(-tb["960"] + f["pl.np"])
    f["bs.te"] = R(f["bs.share_capital"] + f["bs.re"])
    return f


FS26 = statements(PL26_FINAL, BS26_FINAL, 12000.00)
FS25 = statements(PL25, {**BS25, "960": -RE24}, 12000.00)
FS24_BS = statements({c: 0.0 for c in PL_CODES}, BS24, 12000.00)


def ap_detail(bs):
    return {c: -bs[c] for c in ("800", "810", "825", "850")}


def cash_flow(open_bs, close_bs, np_, dep, tax_exp, interest, additions, prior_fs, cur_fs):
    """Indirect method. Returns ordered dict of lines."""
    d = lambda c: R(close_bs[c] - open_bs[c])
    cf = {}
    cf["Profit before income tax"] = cur_fs["pl.pbt"]
    cf["Depreciation"] = dep
    cf["Interest expense"] = interest
    cf["(Increase)/decrease in trade receivables"] = -d("610")
    cf["(Increase)/decrease in inventories"] = -d("630")
    cf["Increase/(decrease) in trade payables and accruals"] = R(-(d("800") + d("810") + d("825")))
    cf["Increase/(decrease) in GST payable"] = -d("820")
    cf["Increase/(decrease) in employee entitlements"] = -d("830")
    cf["Interest paid"] = -interest
    tax_paid = R(-open_bs["840"] + tax_exp + close_bs["840"])  # opening payable + expense - closing payable
    cf["Income tax paid"] = -tax_paid
    cf["Net cash from operating activities"] = R(sum(cf.values()))
    cf["Purchase of property, plant and equipment"] = -additions
    cf["Net cash used in investing activities"] = -additions
    cf["Repayment of term loan"] = R(open_bs["900"] - close_bs["900"])  # credit balances: -60000 -> -48000 gives -12000
    cf["Net advances from/(repayments to) shareholders"] = R(open_bs["850"] - close_bs["850"])
    cf["Net cash used in financing activities"] = R(cf["Repayment of term loan"] + cf["Net advances from/(repayments to) shareholders"])
    cf["Net increase/(decrease) in cash held"] = R(cf["Net cash from operating activities"] + cf["Net cash used in investing activities"] + cf["Net cash used in financing activities"])
    cf["Cash at the beginning of the year"] = open_bs["090"]
    cf["Cash at the end of the year"] = R(cf["Cash at the beginning of the year"] + cf["Net increase/(decrease) in cash held"])
    assert abs(cf["Cash at the end of the year"] - close_bs["090"]) < 0.005, (cf, close_bs["090"])
    return cf


CF26 = cash_flow(BS25, BS26_FINAL, NP26, DEP26, TAX26["tax"], INT26, 12000.00, FS25, FS26)
CF25 = cash_flow(BS24, BS25, NP25, DEP25, TAX25["tax"], 4987.50, 0.0, FS24_BS, FS25)

if __name__ == "__main__":
    import json
    print("FAR", json.dumps(FAR, indent=1))
    print("DEP25", DEP25, "DEP26", DEP26)
    print("TAX25", TAX25, "NP25", NP25, "RE24", RE24, "cash24", BS24["090"], "cash25", BS25["090"])
    print("TAX26", TAX26, "NP26", NP26, "cash26", BS26_FINAL["090"])
    print("FS26", FS26)
    print("FS25", FS25)
    print("CF26", CF26)
    print("CF25", CF25)
    print("UNADJ sum", R(sum(UNADJ.values())), "FINAL sum", R(sum(FINAL_TB.values())))
    print("UNADJ", UNADJ)
    print("PBT unadj", R(-sum(v for c, v in UNADJ.items() if c in PL_CODES and c != "500")))
