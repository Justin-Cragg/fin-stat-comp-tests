"""Entity-level numbers engine: produces FINAL (correct, post-adjustment) trial balances for each entity
for FY2025 and FY2026 plus 31 March 2024 balance sheets. Debit = positive, credit = negative.
All entities and figures are fictitious."""
from far import far_totals, lease_year, register, FY_END
from collections import OrderedDict

R = lambda x: int(round(x))

NZ_TAX = 0.28
AU_TAX = 0.25

# AUD -> NZD rates (1 AUD = x NZD). Fictitious scenario rates.
FX = dict(hist_capital=1.0850, avg2024=1.0870, close2024=1.0890, avg2025=1.0920, close2025=1.0985,
          avg2026=1.1040, close2026=1.1120)

# ---------------------------------------------------------------------------
# Canonical accounts: key -> (description, statement, FS line)
ACC = OrderedDict([
    # Revenue / income
    ("SALES", ("Sales - external", "PL", "Revenue")),
    ("SALES_IC_TBS", ("Sales - Tasman Build Supplies", "PL", "Revenue")),
    ("SALES_IC_RJA", ("Sales - Ridgeway Joinery Australia", "PL", "Revenue")),
    ("RENT_INC", ("Rental income - Ridgeway Joinery", "PL", "Other income")),
    ("MGMT_INC", ("Management fees - subsidiaries", "PL", "Other income")),
    ("INT_INC_IC", ("Interest income - Tasman Build Supplies", "PL", "Finance income")),
    ("INT_INC", ("Interest income - bank", "PL", "Finance income")),
    ("DIV_INC_TBS", ("Dividend income - Tasman Build Supplies", "PL", "Other income")),
    ("DIV_INC_RJL", ("Dividend income - Ridgeway Joinery", "PL", "Other income")),
    ("DIV_INC_LISTED", ("Dividend income - listed shares", "PL", "Other income")),
    ("FV_SHARES", ("Fair value gain/(loss) - listed shares", "PL", "Other gains/(losses)")),
    ("FV_SWAP", ("Fair value gain/(loss) - interest rate swap", "PL", "Other gains/(losses)")),
    ("FX_GAIN", ("Foreign exchange gain/(loss)", "PL", "Other gains/(losses)")),
    ("GAIN_DISP", ("Gain/(loss) on disposal of PPE", "PL", "Other gains/(losses)")),
    # Expenses
    ("COS", ("Cost of sales", "PL", "Cost of sales")),
    ("WAGES", ("Wages and salaries", "PL", "Employee benefits expense")),
    ("SBP_EXP", ("Share-based payment expense", "PL", "Employee benefits expense")),
    ("DIR_FEES", ("Directors' fees", "PL", "Administration expenses")),
    ("DEP", ("Depreciation - PPE", "PL", "Depreciation and amortisation")),
    ("AMORT", ("Amortisation - software", "PL", "Depreciation and amortisation")),
    ("ROU_DEP", ("Depreciation - right-of-use asset", "PL", "Depreciation and amortisation")),
    ("RENT_EXP_IC", ("Rent - Totara Point Holdings", "PL", "Occupancy expenses")),
    ("RENT_EXP", ("Rent and outgoings", "PL", "Occupancy expenses")),
    ("MGMT_EXP", ("Management fees - Totara Point Holdings", "PL", "Administration expenses")),
    ("INT_EXP_IC", ("Interest - Totara Point Holdings loan", "PL", "Finance costs")),
    ("INT_EXP", ("Interest - bank", "PL", "Finance costs")),
    ("LEASE_INT", ("Interest - lease liability", "PL", "Finance costs")),
    ("FREIGHT", ("Freight and distribution", "PL", "Distribution expenses")),
    ("ADMIN", ("General and administration", "PL", "Administration expenses")),
    ("ENT", ("Entertainment", "PL", "Administration expenses")),
    ("ACCT", ("Accounting and audit fees", "PL", "Administration expenses")),
    ("LEGAL", ("Legal fees", "PL", "Administration expenses")),
    ("RATES_INS", ("Rates and insurance", "PL", "Occupancy expenses")),
    ("REPAIRS", ("Repairs and maintenance", "PL", "Occupancy expenses")),
    ("ECL_EXP", ("Expected credit losses / bad debts", "PL", "Administration expenses")),
    ("TAX_CUR", ("Income tax expense - current", "PL", "Income tax expense")),
    ("TAX_DEF", ("Income tax expense - deferred", "PL", "Income tax expense")),
    # Assets
    ("CASH", ("Bank - cheque account", "BS", "Cash and cash equivalents")),
    ("CASH2", ("Bank - savings / call account", "BS", "Cash and cash equivalents")),
    ("AR", ("Trade receivables - control", "BS", "Trade and other receivables")),
    ("ECL_PROV", ("Allowance for expected credit losses", "BS", "Trade and other receivables")),
    ("CA_TPH", ("Current account - Totara Point Holdings", "BS", "IC")),
    ("CA_RJL", ("Current account - Ridgeway Joinery", "BS", "IC")),
    ("CA_TBS", ("Current account - Tasman Build Supplies", "BS", "IC")),
    ("CA_RJA", ("Current account - Ridgeway Joinery Australia", "BS", "IC")),
    ("DIV_REC_RJL", ("Dividend receivable - Ridgeway Joinery", "BS", "IC")),
    ("INV", ("Inventory", "BS", "Inventories")),
    ("PREPAY", ("Prepayments", "BS", "Trade and other receivables")),
    ("SHARES", ("Listed share portfolio (FVTPL)", "BS", "Other financial assets")),
    ("SWAP", ("Interest rate swap at fair value", "BS", "Derivative financial instruments")),
    ("LAND", ("Land at cost", "BS", "Property, plant and equipment")),
    ("BLDG", ("Buildings at cost", "BS", "Property, plant and equipment")),
    ("BLDG_AD", ("Buildings - accumulated depreciation", "BS", "Property, plant and equipment")),
    ("PLANT", ("Plant and equipment at cost", "BS", "Property, plant and equipment")),
    ("PLANT_AD", ("Plant and equipment - accumulated depreciation", "BS", "Property, plant and equipment")),
    ("VEH", ("Motor vehicles at cost", "BS", "Property, plant and equipment")),
    ("VEH_AD", ("Motor vehicles - accumulated depreciation", "BS", "Property, plant and equipment")),
    ("FITOUT", ("Leasehold improvements at cost", "BS", "Property, plant and equipment")),
    ("FITOUT_AD", ("Leasehold improvements - accumulated depreciation", "BS", "Property, plant and equipment")),
    ("SOFT", ("Software at cost", "BS", "Intangible assets")),
    ("SOFT_AA", ("Software - accumulated amortisation", "BS", "Intangible assets")),
    ("ROU", ("Right-of-use asset - store lease", "BS", "Right-of-use assets")),
    ("ROU_AD", ("Right-of-use asset - accumulated depreciation", "BS", "Right-of-use assets")),
    ("INVEST_RJL", ("Investment in Ridgeway Joinery Ltd", "BS", "IC")),
    ("INVEST_TBS", ("Investment in Tasman Build Supplies Ltd", "BS", "IC")),
    ("INVEST_RJA", ("Investment in Ridgeway Joinery Australia Pty Ltd", "BS", "IC")),
    ("LOAN_TBS", ("Loan to Tasman Build Supplies Ltd", "BS", "IC")),
    # Liabilities
    ("AP", ("Trade payables - control", "BS", "Trade and other payables")),
    ("ACCRUALS", ("Accrued expenses", "BS", "Trade and other payables")),
    ("EMP_ENT", ("Employee entitlements (holiday pay)", "BS", "Employee entitlements")),
    ("GST", ("GST payable/(receivable)", "BS", "Trade and other payables")),
    ("TAX_PAY", ("Income tax payable/(refundable)", "BS", "Current tax")),
    ("DT", ("Deferred tax liability/(asset)", "BS", "Deferred tax")),
    ("DIV_PAY_TPH", ("Dividend payable - Totara Point Holdings", "BS", "IC")),
    ("LOAN_TPH", ("Loan from Totara Point Holdings Ltd", "BS", "IC")),
    ("BANK_LOAN", ("Bank loan - Aotea Commercial Bank", "BS", "Borrowings")),
    ("LEASE_LIAB", ("Lease liability", "BS", "Lease liabilities")),
    # Equity
    ("SC", ("Share capital", "BS", "Share capital")),
    ("CAP_CONTRIB", ("Capital contribution - share options (parent)", "BS", "IC")),
    ("SBP_RES", ("Share-based payment reserve", "BS", "Share-based payment reserve")),
    ("RE", ("Retained earnings - opening", "BS", "Retained earnings")),
    ("DIVIDENDS", ("Dividends declared/paid", "BS", "Retained earnings")),
])

PL_KEYS = [k for k, v in ACC.items() if v[1] == "PL"]


def pl_total(tb):
    return sum(v for k, v in tb.items() if k in PL_KEYS)  # debit positive => loss positive


# ---------------------------------------------------------------------------
# Inputs (final, correct figures). P&L given as positive numbers; sign applied below.
INCOME = {"SALES", "SALES_IC_TBS", "SALES_IC_RJA", "RENT_INC", "MGMT_INC", "INT_INC_IC", "INT_INC", "DIV_INC_TBS",
          "DIV_INC_RJL", "DIV_INC_LISTED", "FV_SHARES", "FV_SWAP", "FX_GAIN", "GAIN_DISP"}

PL_IN = {
    "TPH": {
        2025: dict(RENT_INC=174000, MGMT_INC=246000, INT_INC_IC=30000, INT_INC=2400, DIV_INC_TBS=90000, DIV_INC_RJL=200000,
                   DIV_INC_LISTED=6000, WAGES=205000, DIR_FEES=60000, ACCT=26500, RATES_INS=31800, INT_EXP=63900,
                   ADMIN=17800, ENT=3900, LEGAL=2100),
        2026: dict(RENT_INC=180000, MGMT_INC=264000, INT_INC_IC=30000, INT_INC=1850, DIV_INC_TBS=120000, DIV_INC_RJL=250000,
                   DIV_INC_LISTED=6400, WAGES=218000, DIR_FEES=60000, ACCT=28000, RATES_INS=33500, INT_EXP=61200,
                   ADMIN=19400, ENT=4200, LEGAL=6300),
    },
    "RJL": {
        2025: dict(SALES=3540000, SALES_IC_TBS=1105000, SALES_IC_RJA=520000, COS=2230200 + 884000 + 416000, WAGES=612000,
                   SBP_EXP=40000, RENT_EXP_IC=174000, MGMT_EXP=114000, FREIGHT=108000, ADMIN=141000, ENT=8900,
                   REPAIRS=36500, ACCT=13500, INT_EXP=6200, RATES_INS=24800),
        2026: dict(SALES=3860000, SALES_IC_TBS=1240000, SALES_IC_RJA=640000, COS=2393200 + 992000 + 512000, WAGES=655000,
                   SBP_EXP=40000, RENT_EXP_IC=180000, MGMT_EXP=120000, FREIGHT=118000, ADMIN=152000 + 31000, ENT=9800,
                   REPAIRS=41000, ACCT=14000, INT_EXP=4500, RATES_INS=26300, FX_GAIN=-474),
    },
    "TBS": {
        2025: dict(SALES=4420000, COS=3072000, WAGES=612000, RENT_EXP=17000, MGMT_EXP=90000, INT_EXP_IC=30000,
                   FREIGHT=52000, ADMIN=109000, ENT=5800, ACCT=12000, REPAIRS=17500, RATES_INS=21400),
        2026: dict(SALES=4750000, COS=3277500 + 18000, WAGES=640000, RENT_EXP=18000, MGMT_EXP=96000, INT_EXP_IC=30000,
                   FREIGHT=59000, ADMIN=118000, ENT=6200, ACCT=12500, REPAIRS=19000, RATES_INS=22600, LEGAL=14500),
    },
    "RJA": {  # AUD
        2025: dict(SALES=1020000, COS=610000, WAGES=205000, RENT_EXP=60000, MGMT_EXP=38461.54, FREIGHT=31000,
                   ADMIN=37500, ENT=1500, ACCT=6500, FX_GAIN=-620.00),
        2026: dict(SALES=1280000, COS=790000, WAGES=228000, RENT_EXP=62400, MGMT_EXP=43478.26, FREIGHT=38000,
                   ADMIN=41000, ENT=1800, ACCT=7200, FX_GAIN=947.68),
    },
}

DIVIDENDS = {"TPH": {2025: 150000, 2026: 200000}, "RJL": {2025: 200000, 2026: 250000},
             "TBS": {2025: 120000, 2026: 160000}, "RJA": {2025: 0, 2026: 0}}

# Balance sheet inputs at 31 March (non-cash, non-derived). Positive = normal balance (assets Dr, liabilities Cr)
BS_IN = {
    "TPH": {
        2024: dict(PREPAY=4200, AP=9800, EMP_ENT=11000, GST=10800, ACCRUALS=6200, BANK_LOAN=900000, SHARES=158000, SWAP=9800,
                   CA_RJL=26450, CA_TBS=10550, CA_RJA=3500, LOAN_TBS=500000),
        2025: dict(PREPAY=4600, AP=10400, EMP_ENT=12500, GST=11200, ACCRUALS=6800, BANK_LOAN=900000, SHARES=171500, SWAP=2600,
                   CA_RJL=27600, CA_TBS=11125, CA_RJA=3500, LOAN_TBS=500000),
        2026: dict(PREPAY=4900, AP=12400, EMP_ENT=14000, GST=12600, ACCRUALS=7400, BANK_LOAN=900000, SHARES=163200, SWAP=-11400,
                   CA_RJL=28750, CA_TBS=11700, CA_RJA=4000, LOAN_TBS=500000, DIV_REC_RJL=250000),
    },
    "RJL": {
        2024: dict(AR=448000 + 121000 + 52000, ECL_PROV=7200, INV=560000, PREPAY=10500, AP=255000, ACCRUALS=38000,
                   EMP_ENT=58000, GST=31000, CA_TPH=26450),
        2025: dict(AR=468000 + 138000 + 74500, ECL_PROV=7865, INV=590000, PREPAY=11000, AP=271000, ACCRUALS=42000,
                   EMP_ENT=62000, GST=34100, CA_TPH=27600),
        2026: dict(AR=512000 + 212750 + 96600, ECL_PROV=30830, INV=640000, PREPAY=12300, AP=298000 + 474, ACCRUALS=46000,
                   EMP_ENT=68000, GST=38200, CA_TPH=28750, DIV_PAY_TPH=250000),
    },
    "TBS": {
        2024: dict(AR=248000, ECL_PROV=7800, INV=798000, PREPAY=8500, AP=301000 + 121000, ACCRUALS=33000, EMP_ENT=36000,
                   GST=25500, CA_TPH=10550, LOAN_TPH=500000),
        2025: dict(AR=262000, ECL_PROV=6130, INV=842000, PREPAY=9000, AP=318000 + 138000, ACCRUALS=35000, EMP_ENT=38500,
                   GST=27000, CA_TPH=11125, LOAN_TPH=500000),
        2026: dict(AR=286000, ECL_PROV=9112, INV=905000 + 46000 - 18000, PREPAY=9800, AP=341000 + 159850 + 52900,
                   ACCRUALS=38000, EMP_ENT=41000, GST=29400 - 6900, CA_TPH=11700, LOAN_TPH=500000),
    },
    "RJA": {  # AUD.  AP includes NZD supplier RJL at AUD equivalent (closing-rate revalued)
        2024: dict(AR=98000, ECL_PROV=1000, INV=72000, PREPAY=2000, AP=21000 + 47750.23, EMP_ENT=6000, GST=8500,
                   CA_TPH=3213.96),
        2025: dict(AR=124000, ECL_PROV=1715, INV=95000, PREPAY=2400, AP=26500 + 67819.75, EMP_ENT=7000, GST=10200,
                   CA_TPH=3186.16),
        2026: dict(AR=146000, ECL_PROV=1850, INV=118000, PREPAY=2800, AP=31000 + 86870.50, EMP_ENT=9000, GST=12100,
                   CA_TPH=3597.12),
    },
}
# Note RJA AP to RJL: 52,000/1.0890=47,750.23 ; 74,500/1.0985=67,819.75 ; 96,600/1.1120=86,870.50 ; TPH 3,500/1.089 etc.

SC = {"TPH": 1000000, "RJL": 200000, "TBS": 100000, "RJA": 250000}
RE_2024 = {"TPH": 1890000, "RJL": 1020000, "TBS": 520000, "RJA": 38000.00}  # closing RE at 31 March 2024 (final)
TAX_PAY_2024 = {"TPH": 1200, "RJL": 21500, "TBS": 12800, "RJA": 4100.00}
SBP_ANNUAL = 40000
TBS_COST = 1050000  # 75% acquired 1 April 2022  # options granted 1 April 2024, 3-year cliff vest, FV 120,000

ENT_NONDED = {"TPH": 0.5, "RJL": 0.5, "TBS": 0.5, "RJA": 1.0}


def ppe_balances(e, fy):
    t = far_totals(e, fy)
    out = {}
    m = dict(LAND=("LAND", None), BLDG=("BLDG", "BLDG_AD"), PLANT=("PLANT", "PLANT_AD"), VEH=("VEH", "VEH_AD"),
             FITOUT=("FITOUT", "FITOUT_AD"), SOFT=("SOFT", "SOFT_AA"))
    tax_wdv = 0
    for cat, v in t.items():
        ck, ak = m[cat]
        out[ck] = R(v["cost"])
        if ak:
            out[ak] = -R(v["ad"])
        if cat != "LAND":
            tax_wdv += v["tax_close"]
    return out, t, tax_wdv


def build_entity(e):
    """returns dict fy -> final TB (OrderedDict), plus aux info"""
    years = {}
    aux = {}
    prev_bs = None
    for fy in (2024, 2025, 2026):
        tb = OrderedDict()
        info = {}
        bsin = BS_IN[e][fy]
        ppe, fart, tax_wdv = ppe_balances(e, fy)
        cent = (e == "RJA")
        rnd = (lambda x: round(x, 2)) if cent else R
        # --- balance sheet (non-cash)
        for k, v in ppe.items():
            tb[k] = v
        liab = {"AP", "ACCRUALS", "EMP_ENT", "GST", "BANK_LOAN", "LOAN_TPH", "DIV_PAY_TPH", "ECL_PROV", "CA_TPH"}
        for k, v in bsin.items():
            sign = -1 if k in liab else 1
            if e == "TPH" and k.startswith("CA_"):
                sign = 1
            tb[k] = rnd(sign * v)
        if e == "TBS":
            ly = lease_year(fy)
            tb["ROU"] = R(ly["rou_cost"]); tb["ROU_AD"] = -R(ly["rou_ad"]); tb["LEASE_LIAB"] = -R(ly["liability"])
            info["lease"] = ly
        # equity
        tb["SC"] = -SC[e]
        if e == "TPH":
            tb["INVEST_RJL"] = 200000 + SBP_ANNUAL * (fy - 2024)
            tb["INVEST_TBS"] = TBS_COST
            tb["INVEST_RJA"] = R(250000 * FX["hist_capital"])
            tb["SBP_RES"] = -SBP_ANNUAL * (fy - 2024)
        if e == "RJL":
            tb["CAP_CONTRIB"] = -SBP_ANNUAL * (fy - 2024)
        # --- deferred tax (NZ entities)
        if e != "RJA":
            ca_ppe = sum(v for k, v in ppe.items() if k not in ("LAND",))
            N = ca_ppe - tax_wdv
            N -= abs(bsin.get("ECL_PROV", 0))
            N -= bsin.get("EMP_ENT", 0)
            if e == "TBS":
                N += (tb["ROU"] + tb["ROU_AD"]) + tb["LEASE_LIAB"]
            if e == "TPH":
                N += bsin["SWAP"]
            dt = R(NZ_TAX * N)
            tb["DT"] = -dt
            info["N"] = N; info["tax_wdv"] = tax_wdv; info["ca_ppe"] = ca_ppe; info["dt"] = dt
        if fy == 2024:
            tb["TAX_PAY"] = rnd(-TAX_PAY_2024[e])
            tb["RE"] = rnd(-RE_2024[e])
            tb["CASH"] = rnd(-sum(tb.values()))
            info["re_close"] = RE_2024[e]
            years[fy] = tb; aux[fy] = info; prev_bs = (tb, info)
            continue
        ptb, pinfo = prev_bs
        # --- P&L
        pl = dict(PL_IN[e][fy])
        dep = 0; amort = 0
        pfar = far_totals(e, fy - 1)
        for cat, v in fart.items():
            if cat == "LAND":
                continue
            akey = {"BLDG": "BLDG_AD", "PLANT": "PLANT_AD", "VEH": "VEH_AD", "FITOUT": "FITOUT_AD", "SOFT": "SOFT_AA"}[cat]
            ad_close = -tb[akey]
            ad_open = -ptb.get(akey, 0)
            d = ad_close - ad_open + R(v["ad_disp"])
            if cat == "SOFT":
                amort += d
            else:
                dep += d
            if v["gain"]:
                pl["GAIN_DISP"] = pl.get("GAIN_DISP", 0) + R(v["gain"])
                info.setdefault("disposals", []).append(v)
            info.setdefault("capex", 0)
            info["capex"] += R(v["additions"])
            info.setdefault("proceeds", 0)
            info["proceeds"] += R(v["proceeds"])
        if e == "RJA":
            dep = round(sum(v["dep"] for c, v in fart.items()), 2)
            info["capex"] = sum(v["additions"] for v in fart.values())
        pl["DEP"] = dep
        if amort:
            pl["AMORT"] = amort
        if e == "TBS":
            ly = info["lease"]
            pl["ROU_DEP"] = (-tb["ROU_AD"]) - (-ptb["ROU_AD"])
            pl["LEASE_INT"] = R(ly["interest"])
            remeas = (-tb["LEASE_LIAB"]) - (-ptb["LEASE_LIAB"]) - pl["LEASE_INT"] + ly["payments"]
            info["lease_remeasure_tb"] = remeas
            info["lease_payments"] = ly["payments"]
            assert abs((tb["ROU"] - ptb["ROU"]) - remeas) <= 1, (tb["ROU"] - ptb["ROU"], remeas)
            tb["ROU"] = ptb["ROU"] + remeas
        if e == "TPH":
            pl["FV_SHARES"] = bsin["SHARES"] - BS_IN[e][fy - 1]["SHARES"]
            pl["FV_SWAP"] = bsin["SWAP"] - BS_IN[e][fy - 1]["SWAP"]
        ecl_open = BS_IN[e][fy - 1]["ECL_PROV"] if "ECL_PROV" in BS_IN[e][fy - 1] else 0
        if "ECL_PROV" in bsin:
            pl["ECL_EXP"] = rnd(bsin["ECL_PROV"] - ecl_open)
        for k, v in pl.items():
            tb[k] = rnd(-v if k in INCOME else v)
        pbt = -sum(tb[k] for k in PL_KEYS if k in tb)
        # --- tax
        perm = ENT_NONDED[e] * pl.get("ENT", 0)
        if e == "TPH":
            perm -= (pl["DIV_INC_TBS"] + pl["DIV_INC_RJL"] + pl["DIV_INC_LISTED"])
            perm -= pl["FV_SHARES"]
        if e == "RJL":
            perm += pl["SBP_EXP"]
        if e == "RJA":
            cur = round(AU_TAX * (pbt + perm), 2)
            deft = 0
        else:
            dN = info["N"] - pinfo["N"]
            taxable = pbt + perm - dN
            cur = R(NZ_TAX * taxable)
            deft = info["dt"] - pinfo["dt"]
            info["taxable"] = taxable; info["dN"] = dN
        info["pbt"] = pbt; info["perm"] = perm; info["tax_cur"] = cur; info["tax_def"] = deft
        tb["TAX_CUR"] = cur
        if deft:
            tb["TAX_DEF"] = deft
        npat = pbt - cur - deft
        info["npat"] = npat
        # tax payable: terminal tax = opening balance settled; provisional ~ 80% of current, rounded
        tax_open = -ptb["TAX_PAY"]
        prov = round(cur * 0.8 / 100) * 100 if cur > 0 else 0
        if e == "TPH":
            prov = 6000 if fy == 2026 else 1500
        tax_close = tax_open + cur - tax_open - prov
        info["tax_paid"] = tax_open + prov; info["prov"] = prov; info["terminal"] = tax_open
        tb["TAX_PAY"] = rnd(-tax_close)
        # equity
        re_open = pinfo["re_close"]
        tb["RE"] = rnd(-re_open)
        tb["DIVIDENDS"] = DIVIDENDS[e][fy]
        info["re_open"] = re_open
        info["re_close"] = rnd(re_open + npat - DIVIDENDS[e][fy])
        # cash plug
        tb["CASH"] = 0
        tb["CASH"] = rnd(-sum(tb.values()))
        years[fy] = tb; aux[fy] = info; prev_bs = (tb, info)
    return years, aux


ENTITIES = ["TPH", "RJL", "TBS", "RJA"]
FINAL = {}
AUX = {}
for _e in ENTITIES:
    FINAL[_e], AUX[_e] = build_entity(_e)

# TBS bank presentation: cheque account overdrawn, savings account positive
TBS_OD = {2024: -18600, 2025: -9400, 2026: -23400}
for _fy, _od in TBS_OD.items():
    t = FINAL["TBS"][_fy]
    total = t["CASH"]
    t["CASH"] = _od
    t["CASH2"] = total - _od

if __name__ == "__main__":
    for e in ENTITIES:
        for fy in (2024, 2025, 2026):
            t = FINAL[e][fy]
            a = AUX[e][fy]
            print(e, fy, "cash", t.get("CASH"), t.get("CASH2"), "sum", round(sum(t.values()), 2),
                  "pbt", a.get("pbt"), "tax", a.get("tax_cur"), a.get("tax_def"), "npat", a.get("npat"),
                  "re_close", a.get("re_close"), "DT", t.get("DT"), "taxpay", t.get("TAX_PAY"))
