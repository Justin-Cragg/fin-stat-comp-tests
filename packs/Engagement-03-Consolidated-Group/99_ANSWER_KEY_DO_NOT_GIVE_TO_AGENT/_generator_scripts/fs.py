"""Consolidated financial statement figures, cash flow statement and covenant calcs."""
from collections import OrderedDict
from model import FINAL, AUX, FX, ENTITIES, R
from consol import WS, TR, consolidated_summary, YEARS, RATE, URP, ACQ, cr_aa, CR_AMORT
from far import lease_year
from model import NZ_TAX


def R2(v):
    return round(v, 2)

g = lambda fy, k: WS[fy][2].get(k, 0)
CREDIT_BAL_RECLASS = {2024: 0, 2025: 0, 2026: 14200}  # RJL debtors with credit balances
TBS_OD = {2024: 18600, 2025: 9400, 2026: 23400}


def entity_bal(fy, e, k):
    t = TR[fy]["tb"] if e == "RJA" else FINAL[e][fy]
    return t.get(k, 0)


def pl(fy):
    s = OrderedDict()
    s["Revenue"] = -(g(fy, "SALES") + g(fy, "SALES_IC_TBS") + g(fy, "SALES_IC_RJA"))
    s["Cost of sales"] = -g(fy, "COS")
    s["Gross profit"] = s["Revenue"] + s["Cost of sales"]
    s["Other income"] = -(g(fy, "RENT_INC") + g(fy, "MGMT_INC") + g(fy, "DIV_INC_TBS") + g(fy, "DIV_INC_RJL") + g(fy, "DIV_INC_LISTED"))
    s["Other gains/(losses)"] = -(g(fy, "FV_SHARES") + g(fy, "FV_SWAP") + g(fy, "FX_GAIN") + g(fy, "GAIN_DISP"))
    s["Employee benefits expense"] = -(g(fy, "WAGES") + g(fy, "SBP_EXP"))
    s["Depreciation and amortisation"] = -(g(fy, "DEP") + g(fy, "AMORT") + g(fy, "ROU_DEP") + g(fy, "AMORT_CR"))
    s["Occupancy expenses"] = -(g(fy, "RENT_EXP") + g(fy, "RENT_EXP_IC") + g(fy, "RATES_INS") + g(fy, "REPAIRS"))
    s["Distribution expenses"] = -g(fy, "FREIGHT")
    s["Impairment of trade receivables"] = -g(fy, "ECL_EXP")
    s["Administration expenses"] = -(g(fy, "ADMIN") + g(fy, "ENT") + g(fy, "ACCT") + g(fy, "LEGAL") + g(fy, "DIR_FEES") + g(fy, "MGMT_EXP"))
    s["Operating profit"] = sum(v for k, v in s.items() if k not in ("Revenue", "Cost of sales", "Gross profit")) + s["Gross profit"]
    s["Finance income"] = -(g(fy, "INT_INC") + g(fy, "INT_INC_IC"))
    s["Finance costs"] = -(g(fy, "INT_EXP") + g(fy, "INT_EXP_IC") + g(fy, "LEASE_INT"))
    s["Profit before income tax"] = s["Operating profit"] + s["Finance income"] + s["Finance costs"]
    s["Income tax expense"] = -(g(fy, "TAX_CUR") + g(fy, "TAX_DEF"))
    s["Profit for the year"] = s["Profit before income tax"] + s["Income tax expense"]
    s["Exchange differences on translation of foreign operation (OCI, may be reclassified)"] = TR[fy]["oci"]
    s["Total comprehensive income"] = s["Profit for the year"] + TR[fy]["oci"]
    s["Profit attributable to owners of the parent"] = s["Profit for the year"] - g(fy, "NCI_PL")
    s["Profit attributable to non-controlling interest"] = g(fy, "NCI_PL")
    s["TCI attributable to owners of the parent"] = s["Total comprehensive income"] - g(fy, "NCI_PL")
    s["TCI attributable to non-controlling interest"] = g(fy, "NCI_PL")
    s["_tax_current"] = g(fy, "TAX_CUR"); s["_tax_deferred"] = g(fy, "TAX_DEF")
    return OrderedDict((k, round(v, 2)) for k, v in s.items())


def bs(fy):
    s = OrderedDict()
    cash_gross = g(fy, "CASH") + g(fy, "CASH2") + TBS_OD[fy]
    s["Cash and cash equivalents"] = cash_gross
    ar = g(fy, "AR") + CREDIT_BAL_RECLASS[fy]
    s["Trade receivables (gross)"] = ar
    s["Allowance for expected credit losses"] = g(fy, "ECL_PROV")
    s["Prepayments"] = g(fy, "PREPAY")
    s["Trade and other receivables"] = ar + g(fy, "ECL_PROV") + g(fy, "PREPAY")
    s["Inventories"] = g(fy, "INV")
    refund = sum(max(0, entity_bal(fy, e, "TAX_PAY")) for e in ENTITIES)
    payable = sum(max(0, -entity_bal(fy, e, "TAX_PAY")) for e in ENTITIES)
    s["Income tax refundable"] = refund
    s["Total current assets"] = cash_gross + s["Trade and other receivables"] + s["Inventories"] + refund
    ppe = sum(g(fy, k) for k in ("LAND", "BLDG", "BLDG_AD", "PLANT", "PLANT_AD", "VEH", "VEH_AD", "FITOUT", "FITOUT_AD"))
    s["Property, plant and equipment"] = ppe
    s["Right-of-use assets"] = g(fy, "ROU") + g(fy, "ROU_AD")
    s["Goodwill"] = g(fy, "GOODWILL")
    s["Other intangible assets"] = g(fy, "CUST_REL") + g(fy, "CUST_REL_AA") + g(fy, "SOFT") + g(fy, "SOFT_AA")
    s["Listed equity investments (FVTPL)"] = g(fy, "SHARES")
    swap = g(fy, "SWAP")
    s["Derivative financial instruments (asset)"] = max(0, swap)
    dt = g(fy, "DT")
    s["Deferred tax asset"] = max(0, dt)
    s["Total non-current assets"] = ppe + s["Right-of-use assets"] + s["Goodwill"] + s["Other intangible assets"] + s["Listed equity investments (FVTPL)"] + max(0, swap) + max(0, dt)
    s["Total assets"] = s["Total current assets"] + s["Total non-current assets"]
    s["Bank overdraft"] = TBS_OD[fy]
    s["Trade and other payables"] = -(g(fy, "AP") + g(fy, "ACCRUALS") + g(fy, "GST")) + CREDIT_BAL_RECLASS[fy]
    s["Employee entitlements"] = -g(fy, "EMP_ENT")
    s["Income tax payable"] = payable
    loan = -g(fy, "BANK_LOAN")
    loan_current = loan if fy == 2026 else 0  # facility expiry 30 June 2026 - no unconditional right to defer at 31/3/26
    s["Borrowings - current"] = loan_current
    ly = lease_year(fy)
    lease = -g(fy, "LEASE_LIAB")
    s["Lease liabilities - current"] = R(ly["current"])
    s["Total current liabilities"] = TBS_OD[fy] + s["Trade and other payables"] + s["Employee entitlements"] + payable + loan_current + s["Lease liabilities - current"]
    s["Borrowings - non-current"] = loan - loan_current
    s["Lease liabilities - non-current"] = lease - R(ly["current"])
    s["Derivative financial instruments (liability)"] = max(0, -swap)
    s["Deferred tax liability"] = max(0, -dt)
    s["Total non-current liabilities"] = s["Borrowings - non-current"] + s["Lease liabilities - non-current"] + max(0, -swap) + max(0, -dt)
    s["Total liabilities"] = s["Total current liabilities"] + s["Total non-current liabilities"]
    s["Net assets"] = s["Total assets"] - s["Total liabilities"]
    cs = consolidated_summary(fy)
    s["Share capital"] = cs["sc"]
    s["Share-based payment reserve"] = cs["sbp"]
    s["Foreign currency translation reserve"] = cs["fctr"]
    s["Retained earnings"] = cs["re_close"]
    s["Equity attributable to owners of the parent"] = cs["sc"] + cs["sbp"] + cs["fctr"] + cs["re_close"]
    s["Non-controlling interest"] = cs["nci"]
    s["Total equity"] = s["Equity attributable to owners of the parent"] + cs["nci"]
    assert abs(s["Net assets"] - s["Total equity"]) < 1, (fy, s["Net assets"], s["Total equity"])
    return OrderedDict((k, round(v, 2)) for k, v in s.items())


def rja_fx_part(fy, k):
    """translation component of movement in a translated RJA balance (closing-rate item)"""
    a1 = FINAL["RJA"][fy].get(k, 0); a0 = FINAL["RJA"][fy - 1].get(k, 0)
    avg, close = FX[RATE[fy][0]], FX[RATE[fy][1]]
    open_ = FX[RATE[fy - 1][1]]
    return (a1 * close - a0 * open_) - (a1 - a0) * avg


def cash_flow(fy):
    p = pl(fy)
    c1 = g(fy, "CASH") + g(fy, "CASH2"); c0 = g(fy - 1, "CASH") + g(fy - 1, "CASH2")
    fx_cash = rja_fx_part(fy, "CASH")
    avg = FX[RATE[fy][0]]
    # investing
    capex_ppe = 0; capex_int = 0; proceeds = 0
    for e in ENTITIES:
        a = AUX[e][fy]
        cap = a.get("capex", 0)
        rate = avg if e == "RJA" else 1
        if e == "RJL" and fy == 2026:
            capex_int += 117000; cap -= 117000
        capex_ppe += cap * rate
        proceeds += a.get("proceeds", 0) * rate
    # financing
    ly = lease_year(fy)
    lease_principal = ly["payments"] - R(ly["interest"])
    div_owners = FINAL["TPH"][fy]["DIVIDENDS"]
    div_nci = FINAL["TBS"][fy]["DIVIDENDS"] * 0.25
    inv = -capex_ppe - capex_int + proceeds
    fin = -lease_principal - div_owners - div_nci
    op = (c1 - c0) - fx_cash - inv - fin
    # reconciliation (indirect)
    rec = OrderedDict()
    rec["Profit for the year"] = p["Profit for the year"]
    rec["Depreciation and amortisation"] = -p["Depreciation and amortisation"]
    rec["Share-based payment expense"] = g(fy, "SBP_EXP")
    rec["Fair value (gains)/losses on financial instruments"] = g(fy, "FV_SHARES") + g(fy, "FV_SWAP")
    rec["(Gain)/loss on disposal of PPE"] = g(fy, "GAIN_DISP")
    rec["Deferred tax"] = g(fy, "TAX_DEF")
    def mv(keys, sign=-1):
        tot = 0
        for k in keys:
            d = g(fy, k) - g(fy - 1, k)
            d -= rja_fx_part(fy, k)
            tot += d
        return sign * tot
    rec["(Increase)/decrease in trade and other receivables"] = mv(["AR", "ECL_PROV", "PREPAY"])
    rec["(Increase)/decrease in inventories"] = mv(["INV"])
    rec["Increase/(decrease) in trade and other payables"] = mv(["AP", "ACCRUALS", "GST"])
    rec["Increase/(decrease) in employee entitlements"] = mv(["EMP_ENT"])
    rec["Increase/(decrease) in income tax payable"] = mv(["TAX_PAY"])
    rec_total = sum(rec.values())
    diff = op - rec_total
    rec["Unrealised FX and translation differences on intercompany balances"] = diff
    rec["Net cash from operating activities"] = rec_total + diff
    # Operating cash flow detail (direct-style split for disclosure)
    tax_paid = sum(AUX[e][fy]["tax_paid"] * (avg if e == "RJA" else 1) for e in ENTITIES)
    interest_paid = -p["Finance costs"]
    out = OrderedDict()
    out["Net cash from operating activities"] = op
    out["  of which income tax paid"] = -tax_paid
    out["  of which interest paid (incl. lease interest)"] = -interest_paid
    out["Purchase of property, plant and equipment"] = -capex_ppe
    out["Purchase of intangible assets (software)"] = -capex_int
    out["Proceeds from disposal of PPE"] = proceeds
    out["Net cash from investing activities"] = inv
    out["Principal elements of lease payments"] = -lease_principal
    out["Dividends paid to owners of the parent"] = -div_owners
    out["Dividends paid to non-controlling interest"] = -div_nci
    out["Net cash from financing activities"] = fin
    out["Net increase/(decrease) in cash"] = op + inv + fin
    out["Cash and cash equivalents at beginning of year (net of overdraft)"] = c0
    out["Effect of exchange rate changes on cash"] = fx_cash
    out["Cash and cash equivalents at end of year (net of overdraft)"] = c1
    return OrderedDict((k, round(v, 2)) for k, v in out.items()), OrderedDict((k, round(v, 2)) for k, v in rec.items()), round(diff, 2)


def covenants(fy):
    """Covenants on the renewal letter's definitions: both tested excluding the effects of NZ IFRS 16.

    Tangible equity ratio without NZ IFRS 16: remove the right-of-use asset and the lease liabilities, and the
    deferred tax on the difference between them (the lease temporary difference exists only because of NZ IFRS 16),
    so equity rises by (lease liability - ROU) x (1 - 28%). The NZ IFRS 16 basis is kept for reference only (it is
    what the FY2025 workpaper used under the old facility, which excluded NZ IFRS 16 from interest cover only).
    """
    b = bs(fy); p = pl(fy)
    gi = b["Goodwill"] + b["Other intangible assets"]
    tangible_assets = b["Total assets"] - gi
    tangible_equity = b["Total equity"] - gi
    rou = b["Right-of-use assets"]
    lease = b["Lease liabilities - current"] + b["Lease liabilities - non-current"]
    lease_dt = R2(NZ_TAX * (lease - rou))
    te16 = tangible_equity + (lease - rou) - lease_dt
    ta16 = tangible_assets - rou - lease_dt
    ebit = p["Profit before income tax"] - p["Finance costs"] - p["Finance income"]
    interest = -p["Finance costs"]
    ebitda = ebit - p["Depreciation and amortisation"]
    # frozen-GAAP variant: pre-NZ IFRS 16 (rent paid deducted, ROU dep + lease interest added back)
    ly = lease_year(fy)
    ebitda_pre16 = ebitda - ly["payments"]
    interest_pre16 = interest - R(ly["interest"])
    return OrderedDict([
        ("Tangible equity (excluding NZ IFRS 16)", round(te16, 2)),
        ("Total tangible assets (excluding NZ IFRS 16)", round(ta16, 2)),
        ("Equity ratio (tangible, excluding NZ IFRS 16) - covenant >= 40%", round(te16 / ta16 * 100, 2)),
        ("EBITDA (NZ IFRS 16 basis)", round(ebitda, 2)),
        ("EBITDA (pre-NZ IFRS 16 basis per facility agreement)", round(ebitda_pre16, 2)),
        ("Bank + IC interest (pre-NZ IFRS 16)", round(interest_pre16, 2)),
        ("Interest cover (pre-NZ IFRS 16 EBITDA / interest) - covenant >= 3.0x", round(ebitda_pre16 / interest_pre16, 2)),
        ("For reference: equity ratio (tangible) with NZ IFRS 16 left in, not the covenant", round(tangible_equity / tangible_assets * 100, 2)),
    ])


if __name__ == "__main__":
    for fy in YEARS:
        print(fy, "BS")
        for k, v in bs(fy).items():
            print("   ", k, v)
    for fy in (2025, 2026):
        print(fy, "PL")
        for k, v in pl(fy).items():
            print("   ", k, v)
        cf, rec, diff = cash_flow(fy)
        print(fy, "CF diff", diff)
        for k, v in cf.items():
            print("   ", k, v)
        for k, v in rec.items():
            print("   r", k, v)
        print(covenants(fy))
