"""Entity adjusting journal entries (FY2026) and derived client (unadjusted) trial balances."""
from collections import OrderedDict
from copy import deepcopy
from model import FINAL, AUX, BS_IN, R
from far import far_totals

FY = 2026


def aje(ref, entity, desc, lines, kind, source, finding):
    return dict(ref=ref, entity=entity, desc=desc, lines=[(k, round(a, 2)) for k, a in lines if round(a, 2) != 0], kind=kind,
                source=source, finding=finding)


def build_ajes():
    A = []
    fk, ak = FINAL["TPH"][FY], AUX["TPH"][FY]
    fr, ar = FINAL["RJL"][FY], AUX["RJL"][FY]
    ft, at = FINAL["TBS"][FY], AUX["TBS"][FY]
    fa, aa = FINAL["RJA"][FY], AUX["RJA"][FY]
    pk, pr, pt = FINAL["TPH"][FY - 1], FINAL["RJL"][FY - 1], FINAL["TBS"][FY - 1]
    # ---------------- TPH
    A.append(aje("TPH-AJE-01", "TPH", "Record dividend declared by Ridgeway Joinery Ltd on 31 March 2026 (directors' resolution)",
                 [("DIV_REC_RJL", 250000), ("DIV_INC_RJL", -250000)], "Correction", "RJL dividend resolution; IC schedule",
                 "Intercompany mismatch: RJL shows $250,000 dividend payable, TPH has no receivable or income."))
    A.append(aje("TPH-AJE-02", "TPH", "Share options granted to RJL general manager - year 2 of 3 vesting (capital contribution to RJL)",
                 [("INVEST_RJL", 40000), ("SBP_RES", -40000)], "Correction", "Share option deed; PY workpaper",
                 "CFO advised nothing needed for options - incorrect; IFRS 2 expense continues each year of vesting."))
    A.append(aje("TPH-AJE-03", "TPH", "Remeasure listed share portfolio to fair value at 31 March 2026 (FVTPL)",
                 [("FV_SHARES", 171500 - 163200), ("SHARES", -(171500 - 163200))], "Correction", "Broker portfolio valuation 31/3/26",
                 "Portfolio still carried at PY fair value."))
    A.append(aje("TPH-AJE-04", "TPH", "Remeasure interest rate swap to fair value at 31 March 2026 (bank MTM confirmation)",
                 [("FV_SWAP", 2600 - (-11400)), ("SWAP", -(2600 - (-11400)))], "Correction", "Bank swap MTM confirmation",
                 "Swap still at PY asset of $2,600; now a liability of $11,400."))
    # ---------------- RJL
    A.append(aje("RJL-AJE-01", "RJL", "Capitalise CNC router (Fresa R5) coded to repairs & maintenance - supplier invoice FR-2291",
                 [("PLANT", 86000), ("REPAIRS", -86000)], "Correction", "FAR v GL reconciliation; supplier invoice",
                 "FAR includes the router but the GL expensed it - FAR does not agree to the TB."))
    # depreciation: client ran depreciation to February only, excluding new router
    fin_plant = (-fr["PLANT_AD"]) - (-pr["PLANT_AD"])
    fin_veh = (-fr["VEH_AD"]) - (-pr["VEH_AD"]) + 38000  # incl. disposed ute AD written back (fully depreciated)
    router = round(86000 / 120 * 2)
    cl_plant = R((fin_plant - router) * 11 / 12)
    cl_veh = R(fin_veh * 11 / 12)
    A.append(aje("RJL-AJE-02", "RJL", "Depreciation for March 2026 and on CNC router (Feb-Mar) per FAR",
                 [("DEP", (fin_plant - cl_plant) + (fin_veh - cl_veh)), ("PLANT_AD", -(fin_plant - cl_plant)),
                  ("VEH_AD", -(fin_veh - cl_veh))], "Correction", "FAR depreciation schedule",
                 "Bookkeeper confirmed depreciation only run to end of February."))
    A.append(aje("RJL-AJE-03", "RJL", "Expense ERP training and data cleansing costs capitalised (not an intangible asset under NZ IAS 38)",
                 [("ADMIN", 31000), ("SOFT", -31000)], "Correction", "ERP project cost breakdown",
                 "Training ($22,000) and data migration cleansing ($9,000) do not meet capitalisation criteria."))
    A.append(aje("RJL-AJE-04", "RJL", "Amortise ERP software from go-live 1 January 2026 (5 years, 3 months)",
                 [("AMORT", 5850), ("SOFT_AA", -5850)], "Correction", "ERP go-live confirmation", "No amortisation posted."))
    A.append(aje("RJL-AJE-05", "RJL", "Expected credit loss allowance per provision matrix plus specific provision (Coastline Builders in liquidation)",
                 [("ECL_EXP", BS_IN["RJL"][FY]["ECL_PROV"] - BS_IN["RJL"][FY - 1]["ECL_PROV"]),
                  ("ECL_PROV", -(BS_IN["RJL"][FY]["ECL_PROV"] - BS_IN["RJL"][FY - 1]["ECL_PROV"]))], "Correction",
                 "Aged debtors; liquidator's notice", "Allowance not updated since PY."))
    A.append(aje("RJL-AJE-06", "RJL", "Share-based payment expense - options granted by parent to GM (year 2 of 3)",
                 [("SBP_EXP", 40000), ("CAP_CONTRIB", -40000)], "Correction", "Share option deed", "Not recorded."))
    A.append(aje("RJL-AJE-07", "RJL", "Revalue EUR 12,400 creditor (Holzmark GmbH) to closing rate 0.5310",
                 [("FX_GAIN", 474), ("AP", -474)], "Correction", "Aged creditors (EUR); FX rates",
                 "Foreign currency creditor left at invoice rate."))
    # ---------------- TBS
    A.append(aje("TBS-AJE-01", "TBS", "Prior-period adjustment: FY2025 deferred tax journal (PY AJE 9) never posted to Xero",
                 [("DT", 4770), ("RE", -4770)], "Opening balance", "PY workpapers v client TB opening balances",
                 "TBS opening retained earnings and deferred tax do not agree to PY financial statements."))
    A.append(aje("TBS-AJE-02", "TBS", "Goods in transit: RJL invoice INV-10482 dispatched 30/3/26, received 2/4/26",
                 [("INV", 46000), ("GST", 6900), ("AP", -52900)], "Correction", "IC reconciliation; RJL dispatch docket",
                 "Intercompany mismatch RJL v TBS $52,900."))
    A.append(aje("TBS-AJE-03", "TBS", "Accrue March 2026 interest on TPH loan",
                 [("INT_EXP_IC", 2500), ("CA_TPH", -2500)], "Correction", "IC reconciliation; loan agreement",
                 "Intercompany mismatch TPH v TBS $2,500 - only 11 interest charges recorded."))
    A.append(aje("TBS-AJE-04", "TBS", "Write down obsolete and damaged stock identified at stocktake",
                 [("COS", 18000), ("INV", -18000)], "Correction", "Stocktake memo 31/3/26", "Inventory at lower of cost and NRV."))
    ly = at["lease"]
    A.append(aje("TBS-AJE-05", "TBS", "NZ IFRS 16: reverse store rent expensed and apply to lease liability",
                 [("LEASE_LIAB", ly["payments"]), ("RENT_EXP", -ly["payments"])], "Correction", "Lease schedule", "Rent paid expensed."))
    A.append(aje("TBS-AJE-06", "TBS", "NZ IFRS 16: remeasure lease for CPI rent review 1 October 2025 (unchanged discount rate)",
                 [("ROU", at["lease_remeasure_tb"]), ("LEASE_LIAB", -at["lease_remeasure_tb"])], "Correction",
                 "Rent review letter", "Rent increased $13,500 to $14,040 per month."))
    A.append(aje("TBS-AJE-07", "TBS", "NZ IFRS 16: interest on lease liability and depreciation of right-of-use asset",
                 [("LEASE_INT", ft["LEASE_INT"]), ("ROU_DEP", ft["ROU_DEP"]), ("LEASE_LIAB", -ft["LEASE_INT"]),
                  ("ROU_AD", -ft["ROU_DEP"])], "Correction", "Lease schedule", ""))
    A.append(aje("TBS-AJE-08", "TBS", "Expected credit loss allowance per provision matrix",
                 [("ECL_EXP", ft["ECL_EXP"]), ("ECL_PROV", -ft["ECL_EXP"])], "Correction", "Aged debtors (corrected)", ""))
    # ---------------- RJA (AUD)
    A.append(aje("RJA-AJE-01", "RJA", "Revalue NZD 96,600 payable to Ridgeway Joinery Ltd at closing rate 1.1120 (AUD 86,870.50)",
                 [("AP", 947.68), ("FX_GAIN", -947.68)], "Correction", "IC reconciliation; FX rates",
                 "NZD creditor held at transaction rates (AUD 87,818.18) - creates translated IC mismatch of NZD 1,054."))
    A.append(aje("RJA-AJE-02", "RJA", "Expected credit loss allowance per provision matrix",
                 [("ECL_EXP", fa["ECL_EXP"]), ("ECL_PROV", -fa["ECL_EXP"])], "Correction", "Aged debtors", ""))
    # ---------------- tax (all)
    for e, f, a in (("TPH", fk, ak), ("RJL", fr, ar), ("TBS", ft, at), ("RJA", fa, aa)):
        lines = [("TAX_CUR", a["tax_cur"]), ("TAX_PAY", -a["tax_cur"])]
        if a.get("tax_def"):
            lines += [("TAX_DEF", a["tax_def"]), ("DT", -a["tax_def"])]
        A.append(aje(f"{e}-AJE-TAX", e, "Income tax expense for the year - current and deferred (see tax workpaper)", lines, "Tax",
                     "Tax and deferred tax workpapers", "Client has not provided for tax."))
    for x in A:
        assert abs(sum(v for _, v in x["lines"])) < 0.01, (x["ref"], sum(v for _, v in x["lines"]))
    return A


AJES = build_ajes()


def unadjusted(e):
    tb = deepcopy(FINAL[e][FY])
    for x in AJES:
        if x["entity"] != e:
            continue
        for k, v in x["lines"]:
            tb[k] = round(tb.get(k, 0) - v, 2)
    return OrderedDict((k, v) for k, v in tb.items() if abs(v) > 0.004)


def client_py(e):
    """PY (FY2025) balances as shown in client's ledger. TBS ledger is missing PY deferred tax AJE."""
    tb = deepcopy(FINAL[e][FY - 1])
    if e == "TBS":
        tb["DT"] = tb["DT"] - 4770
        tb["TAX_DEF"] = tb.get("TAX_DEF", 0) + 4770
    return OrderedDict((k, v) for k, v in tb.items() if abs(v) > 0.004)


UNADJ = {e: unadjusted(e) for e in ("TPH", "RJL", "TBS", "RJA")}
CLIENT_PY = {e: client_py(e) for e in ("TPH", "RJL", "TBS", "RJA")}

if __name__ == "__main__":
    for e in UNADJ:
        print(e, "unadj sum", round(sum(UNADJ[e].values()), 2), "py sum", round(sum(CLIENT_PY[e].values()), 2))
        print({k: v for k, v in UNADJ[e].items()})
    for x in AJES:
        print(x["ref"], x["lines"])
