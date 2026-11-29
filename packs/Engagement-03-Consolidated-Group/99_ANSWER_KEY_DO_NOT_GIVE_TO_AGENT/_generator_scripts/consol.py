"""Consolidation engine - Totara Point Holdings group. Uses FINAL entity TBs from model.py."""
from collections import OrderedDict
from model import FINAL, AUX, FX, ACC, PL_KEYS, ENTITIES, SC, TBS_COST, SBP_ANNUAL, NZ_TAX, AU_TAX, R

YEARS = (2024, 2025, 2026)
NCI_PCT = 0.25
# TBS acquisition 1 April 2022
ACQ = dict(date="1 April 2022", consideration=TBS_COST, sc=100000, re=400000, cust_rel=200000, cr_life=5)
ACQ["dtl"] = R(ACQ["cust_rel"] * NZ_TAX)
ACQ["net_assets_fv"] = ACQ["sc"] + ACQ["re"] + ACQ["cust_rel"] - ACQ["dtl"]
ACQ["nci"] = R(ACQ["net_assets_fv"] * NCI_PCT)
ACQ["goodwill"] = ACQ["consideration"] + ACQ["nci"] - ACQ["net_assets_fv"]
CR_AMORT = ACQ["cust_rel"] // ACQ["cr_life"]


def cr_aa(fy):  # accumulated amortisation at 31 March fy
    return CR_AMORT * min(ACQ["cr_life"], fy - 2022)

# Intercompany inventory (NZD invoice value) held at 31 March and RJL margin on sales (20% of selling price)
MARGIN = 0.20
IC_INV = {"TBS": {2024: 120000, 2025: 150000, 2026: 180000 + 46000}, "RJA": {2024: 60000, 2025: 90000, 2026: 120000}}
URP = {b: {fy: R(v * MARGIN) for fy, v in d.items()} for b, d in IC_INV.items()}
URP_RATE = {"TBS": NZ_TAX, "RJA": AU_TAX}

RATE = {2024: ("avg2024", "close2024"), 2025: ("avg2025", "close2025"), 2026: ("avg2026", "close2026")}

CONSOL_ACC = OrderedDict([
    ("GOODWILL", ("Goodwill", "BS", "Intangible assets")),
    ("CUST_REL", ("Customer relationships (acquired)", "BS", "Intangible assets")),
    ("CUST_REL_AA", ("Customer relationships - accumulated amortisation", "BS", "Intangible assets")),
    ("AMORT_CR", ("Amortisation - customer relationships", "PL", "Depreciation and amortisation")),
    ("NCI", ("Non-controlling interest", "BS", "Non-controlling interest")),
    ("NCI_PL", ("Profit attributable to non-controlling interest", "NCI", "NCI share")),
    ("FCTR", ("Foreign currency translation reserve", "BS", "Foreign currency translation reserve")),
])
ALL_ACC = OrderedDict(list(ACC.items()) + list(CONSOL_ACC.items()))
PL_ALL = PL_KEYS + ["AMORT_CR"]


# --------------------------------------------------------------- translation
def translate_rja():
    out = {}
    re_tr_open = None
    fctr_prev = 0
    for fy in YEARS:
        tb = FINAL["RJA"][fy]
        avg, close = (FX[RATE[fy][0]], FX[RATE[fy][1]])
        tr = OrderedDict()
        rows = []
        for k, v in tb.items():
            if k == "SC":
                rate = FX["hist_capital"]; basis = "Historical"
            elif k == "RE":
                continue
            elif k in PL_KEYS:
                rate = avg; basis = "Average"
            elif k == "DIVIDENDS":
                rate = avg; basis = "Average"
            else:
                rate = close; basis = "Closing"
            tr[k] = round(v * rate, 2)
            rows.append((k, v, basis, rate, tr[k]))
        if fy == 2024:
            # RJA incorporated 1 July 2023; RE at 31/3/24 entirely FY24 profit at FY24 average rate
            re_close_tr = round(38000.00 * FX["avg2024"], 2)
            tr["RE"] = -re_close_tr
            rows.append(("RE", tb["RE"], "Historical (FY24 profit at FY24 average)", FX["avg2024"], tr["RE"]))
        else:
            tr["RE"] = -re_tr_open
            rows.append(("RE", tb["RE"], "Brought forward translated", None, tr["RE"]))
            npat_tr = -sum(tr[k] for k in PL_KEYS if k in tr)
            re_close_tr = round(re_tr_open + npat_tr - tr.get("DIVIDENDS", 0), 2)
        tr["FCTR"] = round(-sum(tr.values()), 2)
        rows.append(("FCTR", 0, "Balancing - translation difference", None, tr["FCTR"]))
        out[fy] = dict(tb=tr, rows=rows, re_close_tr=re_close_tr, fctr=-tr["FCTR"], oci=(-tr["FCTR"]) - fctr_prev)
        fctr_prev = -tr["FCTR"]
        re_tr_open = re_close_tr
    return out


TR = translate_rja()


def entity_nzd(e, fy):
    return TR[fy]["tb"] if e == "RJA" else FINAL[e][fy]


# --------------------------------------------------------------- eliminations
def J(ref, desc, lines, cat):
    return dict(ref=ref, desc=desc, lines=[(e, k, round(a, 2)) for e, k, a in lines if round(a, 2) != 0], cat=cat)


def eliminations(fy):
    js = []
    tbs = FINAL["TBS"]; aux_t = AUX["TBS"]
    full = fy > 2024  # P&L year available
    # 1 Investments - RJL (incorporated by TPH; no pre-acquisition reserves)
    js.append(J("E01", "Eliminate investment in Ridgeway Joinery Ltd against share capital", [
        ("RJL", "SC", SC["RJL"]), ("TPH", "INVEST_RJL", -SC["RJL"])], "Investment"))
    sbp_cum = SBP_ANNUAL * (fy - 2024)
    if sbp_cum:
        js.append(J("E02", "Eliminate parent's investment from share options granted to RJL employee against RJL capital contribution",
                    [("RJL", "CAP_CONTRIB", sbp_cum), ("TPH", "INVEST_RJL", -sbp_cum)], "Investment"))
    rja_sc = round(SC["RJA"] * FX["hist_capital"], 2)
    js.append(J("E03", "Eliminate investment in Ridgeway Joinery Australia Pty Ltd against share capital (historical rate)", [
        ("RJA", "SC", rja_sc), ("TPH", "INVEST_RJA", -rja_sc)], "Investment"))
    js.append(J("E04", "Acquisition of 75% of Tasman Build Supplies Ltd at 1 April 2022 - goodwill, customer relationships, NCI", [
        ("TBS", "SC", ACQ["sc"]), ("TBS", "RE", ACQ["re"]), (None, "CUST_REL", ACQ["cust_rel"]),
        (None, "GOODWILL", ACQ["goodwill"]), (None, "DT", -ACQ["dtl"]), ("TPH", "INVEST_TBS", -ACQ["consideration"]),
        (None, "NCI", -ACQ["nci"])], "Acquisition"))
    # 2 Customer relationship amortisation
    aa_open = cr_aa(fy - 1) if full else cr_aa(fy)
    if full:
        aa_open_net = aa_open * (1 - NZ_TAX)
        js.append(J("E05", "Prior-period amortisation of customer relationships (net of deferred tax) to opening retained earnings",
                    [(None, "RE", aa_open_net), (None, "DT", aa_open * NZ_TAX), (None, "CUST_REL_AA", -aa_open)], "Acquisition"))
        cy = cr_aa(fy) - cr_aa(fy - 1)
        js.append(J("E06", "Current-year amortisation of customer relationships and deferred tax unwind",
                    [(None, "AMORT_CR", cy), (None, "CUST_REL_AA", -cy), (None, "DT", cy * NZ_TAX), (None, "TAX_DEF", -cy * NZ_TAX)],
                    "Acquisition"))
    else:
        js.append(J("E05", "Accumulated amortisation of customer relationships (net of deferred tax) to retained earnings",
                    [(None, "RE", aa_open * (1 - NZ_TAX)), (None, "DT", aa_open * NZ_TAX), (None, "CUST_REL_AA", -aa_open)],
                    "Acquisition"))
    # 3 NCI
    re_open_tbs = -tbs[fy]["RE"]
    cr_net_open = aa_open * (1 - NZ_TAX)
    nci_open_post = R(NCI_PCT * (re_open_tbs - ACQ["re"] - cr_net_open))
    js.append(J("E07", "NCI share of Tasman Build Supplies post-acquisition reserves to start of year", [
        (None, "RE", nci_open_post), (None, "NCI", -nci_open_post)], "NCI"))
    nci_pl = 0
    if full:
        cr_net_cy = (cr_aa(fy) - cr_aa(fy - 1)) * (1 - NZ_TAX)
        nci_pl = R(NCI_PCT * (aux_t[fy]["npat"] - cr_net_cy))
        js.append(J("E08", "NCI share of Tasman Build Supplies profit for the year (after customer relationship amortisation)",
                    [(None, "NCI_PL", nci_pl), (None, "NCI", -nci_pl)], "NCI"))
        div = FINAL["TBS"][fy]["DIVIDENDS"]
        js.append(J("E09", "Eliminate Tasman Build Supplies dividend: 75% received by TPH, 25% paid to NCI", [
            ("TPH", "DIV_INC_TBS", div * 0.75), (None, "NCI", div * NCI_PCT), ("TBS", "DIVIDENDS", -div)], "Dividends"))
        divr = FINAL["RJL"][fy]["DIVIDENDS"]
        js.append(J("E10", "Eliminate Ridgeway Joinery dividend to TPH", [
            ("TPH", "DIV_INC_RJL", divr), ("RJL", "DIVIDENDS", -divr)], "Dividends"))
    # 4 Intercompany trading
    if full:
        p = {2025: dict(tbs=1105000, rja=520000, mgmt=(114000, 90000, 42000), rent=174000, int=30000),
             2026: dict(tbs=1240000, rja=640000, mgmt=(120000, 96000, 48000), rent=180000, int=30000)}[fy]
        js.append(J("E11", "Eliminate RJL sales to TBS", [("RJL", "SALES_IC_TBS", p["tbs"]), ("TBS", "COS", -p["tbs"])], "Trading"))
        js.append(J("E12", "Eliminate RJL sales to RJA (NZD invoice value)", [("RJL", "SALES_IC_RJA", p["rja"]), ("RJA", "COS", -p["rja"])], "Trading"))
        m = p["mgmt"]
        js.append(J("E13", "Eliminate TPH management fees", [("TPH", "MGMT_INC", sum(m)), ("RJL", "MGMT_EXP", -m[0]),
                                                           ("TBS", "MGMT_EXP", -m[1]), ("RJA", "MGMT_EXP", -m[2])], "Trading"))
        js.append(J("E14", "Eliminate TPH rent charged to RJL (factory)", [("TPH", "RENT_INC", p["rent"]), ("RJL", "RENT_EXP_IC", -p["rent"])], "Trading"))
        js.append(J("E15", "Eliminate interest on TPH loan to TBS", [("TPH", "INT_INC_IC", p["int"]), ("TBS", "INT_EXP_IC", -p["int"])], "Trading"))
        # URP
        o_t, o_a = URP["TBS"][fy - 1], URP["RJA"][fy - 1]
        dt_open = o_t * NZ_TAX + o_a * AU_TAX
        js.append(J("E16", "Opening unrealised profit in inventory realised in year (TBS and RJA stock from RJL)", [
            (None, "RE", o_t + o_a - dt_open), (None, "TAX_DEF", dt_open), ("RJL", "COS", -(o_t + o_a))], "URP"))
    c_t, c_a = URP["TBS"][fy], URP["RJA"][fy]
    dt_close = c_t * NZ_TAX + c_a * AU_TAX
    if full:
        js.append(J("E17", "Closing unrealised profit in inventory (20% margin) and deferred tax at buyer's rate", [
            ("RJL", "COS", c_t + c_a), ("TBS", "INV", -c_t), ("RJA", "INV", -c_a), (None, "DT", dt_close), (None, "TAX_DEF", -dt_close)], "URP"))
    else:
        js.append(J("E17", "Unrealised profit in inventory at 31 March 2024 (net of deferred tax) to retained earnings", [
            (None, "RE", c_t + c_a - dt_close), ("TBS", "INV", -c_t), ("RJA", "INV", -c_a), (None, "DT", dt_close)], "URP"))
    # 5 Intercompany balances
    bal = {2024: dict(krh_rjl=26450, krh_tbs=10550, krh_rja=3500, rjl_tbs=121000, rjl_rja=52000, div=0),
           2025: dict(krh_rjl=27600, krh_tbs=11125, krh_rja=3500, rjl_tbs=138000, rjl_rja=74500, div=0),
           2026: dict(krh_rjl=28750, krh_tbs=11700, krh_rja=4000, rjl_tbs=212750, rjl_rja=96600, div=250000)}[fy]
    js.append(J("E18", "Eliminate TPH current accounts with subsidiaries", [
        ("RJL", "CA_TPH", bal["krh_rjl"]), ("TPH", "CA_RJL", -bal["krh_rjl"]),
        ("TBS", "CA_TPH", bal["krh_tbs"]), ("TPH", "CA_TBS", -bal["krh_tbs"]),
        ("RJA", "CA_TPH", bal["krh_rja"]), ("TPH", "CA_RJA", -bal["krh_rja"])], "Balances"))
    js.append(J("E19", "Eliminate RJL trade receivables from TBS and RJA (in AR/AP control accounts)", [
        ("TBS", "AP", bal["rjl_tbs"]), ("RJA", "AP", bal["rjl_rja"]), ("RJL", "AR", -(bal["rjl_tbs"] + bal["rjl_rja"]))], "Balances"))
    js.append(J("E20", "Eliminate TPH loan to TBS", [("TBS", "LOAN_TPH", 500000), ("TPH", "LOAN_TBS", -500000)], "Balances"))
    if bal["div"]:
        js.append(J("E21", "Eliminate RJL dividend payable / TPH dividend receivable", [
            ("RJL", "DIV_PAY_TPH", bal["div"]), ("TPH", "DIV_REC_RJL", -bal["div"])], "Balances"))
    for j in js:
        assert abs(sum(a for _, _, a in j["lines"])) < 0.02, (fy, j["ref"], sum(a for _, _, a in j["lines"]))
    return js, dict(nci_pl=nci_pl, nci_open_post=nci_open_post)


# --------------------------------------------------------------- worksheet
def worksheet(fy):
    js, info = eliminations(fy)
    keys = list(ALL_ACC.keys())
    cols = {e: entity_nzd(e, fy) for e in ENTITIES}
    elim = OrderedDict((k, 0.0) for k in keys)
    for j in js:
        for e, k, a in j["lines"]:
            elim[k] += a
    rows = []
    for k in keys:
        vals = [cols[e].get(k, 0) for e in ENTITIES]
        tot = sum(vals)
        if all(abs(v) < 0.005 for v in vals) and abs(elim[k]) < 0.005:
            continue
        rows.append(dict(key=k, desc=ALL_ACC[k][0], st=ALL_ACC[k][1], line=ALL_ACC[k][2], vals=vals, total=round(tot, 2),
                         elim=round(elim[k], 2), consol=round(tot + elim[k], 2)))
    cons = {r["key"]: r["consol"] for r in rows}
    assert abs(sum(cons.values())) < 1, sum(cons.values())
    return rows, js, cons, info


WS = {fy: worksheet(fy) for fy in YEARS}


def consolidated_summary(fy):
    rows, js, c, info = WS[fy]
    g = lambda k: c.get(k, 0)
    s = {}
    if fy > 2024:
        npat = -sum(g(k) for k in PL_ALL)
        s["npat"] = npat
        s["nci_pl"] = g("NCI_PL")
        s["owners_pl"] = npat - g("NCI_PL")
        s["oci_fctr"] = TR[fy]["oci"]
    s["re_open_elim"] = -g("RE")
    s["dividends"] = g("DIVIDENDS")
    if fy > 2024:
        s["re_close"] = -g("RE") + s["owners_pl"] - g("DIVIDENDS")
    else:
        s["re_close"] = -g("RE")
    s["nci"] = -g("NCI")
    s["fctr"] = -g("FCTR")
    s["sbp"] = -g("SBP_RES")
    s["sc"] = -g("SC")
    s["equity"] = s["sc"] + s["re_close"] + s["fctr"] + s["sbp"] + s["nci"]
    return s


if __name__ == "__main__":
    print("ACQ", ACQ)
    print("URP", URP)
    for fy in YEARS:
        s = consolidated_summary(fy)
        print(fy, {k: round(v, 2) for k, v in s.items()})
        print("  RJA FCTR", TR[fy]["fctr"], "oci", TR[fy]["oci"])
    # tie: RE close fy-1 == RE open (after opening elims) fy
    for fy in (2025, 2026):
        a = consolidated_summary(fy - 1)["re_close"]; b = consolidated_summary(fy)["re_open_elim"]
        print("RE tie", fy, round(a, 2), round(b, 2), round(a - b, 2))
        a = consolidated_summary(fy - 1)["nci"]; s = consolidated_summary(fy)
        print("NCI roll", fy, round(a, 2), "+", s["nci_pl"], "- div", FINAL["TBS"][fy]["DIVIDENDS"] * 0.25, "=", round(s["nci"], 2))
