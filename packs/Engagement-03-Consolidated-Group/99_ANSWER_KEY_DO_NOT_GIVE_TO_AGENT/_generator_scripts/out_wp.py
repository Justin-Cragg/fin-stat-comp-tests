"""Workpapers: PY (FY2025) consolidation workpapers and FY2026 answer key workbook."""
import os
from xl import *
from openpyxl.styles import Font
from model import FINAL, AUX, FX, ACC, ENTITIES, BS_IN, R, NZ_TAX, AU_TAX, SBP_ANNUAL
from consol import WS, TR, ACQ, URP, IC_INV, ALL_ACC, consolidated_summary, cr_aa, CR_AMORT, NCI_PCT
from fs import pl, bs, cash_flow, covenants
from far import lease_model, lease_year, LEASE, mi
from ajes import AJES, UNADJ, CLIENT_PY
from coa import COA, ENTITY

BASE = os.environ["E3OUT"]
NAMES = {e: ENTITY[e]["name"] for e in ENTITIES}


def sheet_worksheet(wb, fy, name):
    rows, js, cons, info = WS[fy]
    ws = wb.create_sheet(name)
    r = title(ws, [f"Totara Point Holdings Limited and subsidiaries - consolidation worksheet", f"As at / year ended 31 March {fy} (NZD)",
                   "Dr positive / Cr negative. RJA translated (assets & liabilities closing rate, P&L average, equity historical)."])
    r = header(ws, r, ["Group account", "Description", "Statement", "FS line", "TPH", "RJL", "TBS", "RJA (NZD)", "Combined", "Eliminations",
                       "Consolidated"], [16, 46, 9, 30, 15, 15, 15, 15, 15, 15, 15])
    first = r
    for x in rows:
        r = put(ws, r, [x["key"], x["desc"], x["st"], x["line"]] + x["vals"] + [x["total"], x["elim"], x["consol"]], cents=True)
    total_row(ws, r, 2, "Check (should be nil)", first, r - 1, list(range(5, 12)), cents=True)
    ws.freeze_panes = "E5"
    return ws


def sheet_elims(wb, fy, name):
    rows, js, cons, info = WS[fy]
    ws = wb.create_sheet(name)
    r = title(ws, [f"Consolidation journals - {fy}", "Dr positive / Cr negative", "Entity column shows the column the journal relates to (blank = consolidation-only account)"])
    r = header(ws, r, ["Ref", "Category", "Description", "Entity", "Group account", "Account description", "Debit", "Credit"], [7, 12, 70, 8, 16, 44, 15, 15])
    for j in js:
        for i, (e, k, a) in enumerate(j["lines"]):
            r = put(ws, r, [j["ref"], j["cat"], j["desc"] if i == 0 else "", e or "Consol", k, ALL_ACC[k][0], a if a > 0 else None, -a if a < 0 else None], cents=True)
        r += 1
    return ws


def sheet_translation(wb, fy, name):
    ws = wb.create_sheet(name)
    t = TR[fy]
    r = title(ws, [f"Ridgeway Joinery Australia Pty Ltd - translation to NZD - {fy}", "NZ IAS 21: functional currency AUD; presentation currency NZD",
                   f"Rates: closing {FX[('close' + str(fy))]}, average {FX[('avg' + str(fy))]}, share capital historical {FX['hist_capital']}"])
    r = header(ws, r, ["Account", "Description", "AUD (Dr+/Cr-)", "Basis", "Rate", "NZD"], [14, 44, 16, 34, 9, 16])
    first = r
    for k, aud, basis, rate, nzd in t["rows"]:
        r = put(ws, r, [k, ALL_ACC[k][0], aud, basis, rate, nzd], cents=True, fmts=[None, None, NUM2, None, '0.0000', NUM2])
    total_row(ws, r, 2, "Check", first, r - 1, [3, 6], cents=True)
    r += 2
    r = put(ws, r, ["", "Translated retained earnings c/f", None, None, None, t["re_close_tr"]], cents=True)
    r = put(ws, r, ["", "FCTR closing (credit = gain)", None, None, None, t["fctr"]], cents=True)
    r = put(ws, r, ["", "Exchange difference for year (OCI)", None, None, None, t["oci"]], cents=True)
    return ws


def sheet_acq(wb, fy):
    ws = wb.create_sheet("Acquisition & NCI")
    r = title(ws, ["Acquisition of Tasman Build Supplies Ltd (75%) - 1 April 2022", "NZ IFRS 3 - NCI measured at proportionate share of identifiable net assets"])
    for lab, v in [("Consideration paid (cash)", ACQ["consideration"]), ("Share capital", ACQ["sc"]), ("Retained earnings at acquisition", ACQ["re"]),
                   ("Customer relationships identified (5-year life)", ACQ["cust_rel"]), ("Deferred tax on customer relationships (28%)", -ACQ["dtl"]),
                   ("Identifiable net assets at fair value", ACQ["net_assets_fv"]), ("NCI 25% of identifiable net assets", ACQ["nci"]),
                   ("Goodwill = consideration + NCI - net assets", ACQ["goodwill"])]:
        r = put(ws, r, [lab, v])
    r += 1
    r = header(ws, r, ["Customer relationships", "Cost", "Accum amortisation", "Carrying amount", "DTL (28%)"], [56, 14, 18, 16, 14])
    for y in range(2023, fy + 1):
        aa = cr_aa(y)
        r = put(ws, r, [f"31 March {y}", ACQ["cust_rel"], aa, ACQ["cust_rel"] - aa, R((ACQ["cust_rel"] - aa) * NZ_TAX)])
    r += 1
    r = header(ws, r, ["NCI roll-forward", "Amount"], [56, 14])
    s0 = consolidated_summary(fy - 1); s1 = consolidated_summary(fy)
    r = put(ws, r, ["NCI at start of year", s0["nci"]])
    r = put(ws, r, ["Share of profit (25% x TBS NPAT after customer relationship amortisation net of tax)", s1["nci_pl"]])
    r = put(ws, r, ["Dividends paid to NCI (25%)", -FINAL["TBS"][fy]["DIVIDENDS"] * NCI_PCT])
    r = put(ws, r, ["NCI at end of year", s1["nci"]], bold=True)
    r = put(ws, r, ["Check: 25% x (TBS equity + CR carrying amount - DTL)",
                    round(NCI_PCT * (-(FINAL["TBS"][fy]["SC"]) + AUX["TBS"][fy]["re_close"] + (ACQ["cust_rel"] - cr_aa(fy)) * (1 - NZ_TAX)))])
    r += 1
    r = put(ws, r, ["TBS NPAT for year (adjusted)", AUX["TBS"][fy]["npat"]])
    r = put(ws, r, ["Goodwill impairment test: no impairment (VIU headroom per directors' assessment)", None])
    return ws


def sheet_urp(wb, fy):
    ws = wb.create_sheet("URP")
    r = title(ws, ["Unrealised profit in intragroup inventory", "RJL sells at cost + 25% (20% margin on selling price). Seller RJL is 100% owned - no NCI share.",
                   "Deferred tax at buyer's tax rate (NZ IAS 12): TBS 28%, RJA 25% (Australia)."])
    r = header(ws, r, ["Buyer", "Year end", "Inventory ex RJL (NZD invoice value)", "URP 20%", "Tax rate", "Deferred tax asset"], [10, 12, 22, 14, 10, 16])
    for b in ("TBS", "RJA"):
        for y in (fy - 1, fy):
            r = put(ws, r, [b, f"31/3/{y}", IC_INV[b][y], URP[b][y], NZ_TAX if b == "TBS" else AU_TAX,
                            R(URP[b][y] * (NZ_TAX if b == "TBS" else AU_TAX))], fmts=[None, None, NUM, NUM, '0%', NUM])
    if fy == 2026:
        r += 1
        ws.cell(row=r, column=1, value="Note: TBS inventory ex RJL at 31/3/26 includes goods in transit $46,000 (INV-10482) recorded via TBS-AJE-02.").font = Font(italic=True)
    return ws


def dt_components(e, fy):
    t = FINAL[e][fy]; a = AUX[e][fy]
    comps = [("Property, plant & equipment and software (excl. land)", a["ca_ppe"], a["tax_wdv"])]
    if "ECL_PROV" in t:
        comps.append(("Allowance for expected credit losses", t["ECL_PROV"], 0))
    comps.append(("Employee entitlements", t["EMP_ENT"], 0))
    if e == "TBS":
        comps.append(("Right-of-use asset", t["ROU"] + t["ROU_AD"], 0))
        comps.append(("Lease liability", t["LEASE_LIAB"], 0))
    if e == "TPH":
        comps.append(("Interest rate swap", t["SWAP"], 0))
    return comps


def sheet_tax(wb, fy):
    ws = wb.create_sheet("Tax & Deferred Tax")
    r = title(ws, [f"Income tax and deferred tax - year ended 31 March {fy}", "NZ entities 28% (not a tax consolidated group; no offset of DT between entities). RJA: Australia 25%, no deferred tax recognised (immaterial).",
                   "Temporary difference sign: positive = taxable (DTL), negative = deductible (DTA)."])
    for e in ENTITIES:
        a = AUX[e][fy]
        r = put(ws, r, [NAMES[e] + (" (AUD)" if e == "RJA" else "")], bold=True)
        r = put(ws, r, ["Profit before tax", a["pbt"]], cents=(e == "RJA"))
        r = put(ws, r, ["Permanent differences (50%/100% entertainment, exempt/imputed dividends, share FV, share options)", a["perm"]], cents=(e == "RJA"))
        if e != "RJA":
            r = put(ws, r, ["Less movement in net taxable temporary differences", -a["dN"]])
            r = put(ws, r, ["Taxable income", a["taxable"]])
        r = put(ws, r, ["Current tax", a["tax_cur"]], cents=(e == "RJA"))
        r = put(ws, r, ["Deferred tax", a["tax_def"]], cents=(e == "RJA"))
        r = put(ws, r, ["Total tax expense", a["tax_cur"] + a["tax_def"]], bold=True, cents=(e == "RJA"))
        r = put(ws, r, ["Tax payable: opening / terminal paid / provisional paid / closing", a["terminal"], -a["terminal"], -a["prov"],
                        -FINAL[e][fy]["TAX_PAY"]], cents=(e == "RJA"))
        if e != "RJA":
            r = header(ws, r, ["Temporary differences", "Carrying amount", "Tax base", "Temp diff", "DT @28%"])
            for lab, ca, tb in dt_components(e, fy):
                if lab.startswith("Property"):
                    td = ca - tb
                else:
                    td = ca  # liabilities/contra stored as negative carrying amounts, tax base nil
                r = put(ws, r, [lab, ca, tb, td, td * NZ_TAX], cents=True)
            r = put(ws, r, ["Net deferred tax liability/(asset)", None, None, a["N"], a["dt"]], bold=True, cents=True)
        r += 1
    r = put(ws, r, ["Consolidation deferred tax"], bold=True)
    r = put(ws, r, ["DTL on customer relationships (28% x carrying amount)", R((ACQ["cust_rel"] - cr_aa(fy)) * NZ_TAX)])
    r = put(ws, r, ["DTA on URP - TBS (28%)", R(URP["TBS"][fy] * NZ_TAX)])
    r = put(ws, r, ["DTA on URP - RJA (25%)", R(URP["RJA"][fy] * AU_TAX)])
    return ws


def sheet_lease(wb, fy, with_review):
    ws = wb.create_sheet("Lease - NZ IFRS 16")
    months, rem, rou0 = lease_model(no_review=not with_review)
    r = title(ws, ["Tasman Build Supplies - Te Rapa store lease (NZ IFRS 16)",
                   f"Landlord {LEASE['landlord']}; {LEASE['premises']}; commenced 1 April 2022, 9 years; rent ${LEASE['rent1']:,.0f}/month + GST in advance; IBR 6.5%",
                   "CPI rent review 1 October 2025 to $14,040/month - remeasured with unchanged discount rate (NZ IFRS 16.42(b))" if with_review else
                   "Renewal right (6 years) not reasonably certain. Next rent review 1 October 2025 (CPI)."])
    r = header(ws, r, ["Month", "Payment", "Interest", "Closing liability", "ROU depreciation", "ROU cost", "ROU accum depn"], [10, 13, 13, 16, 16, 16, 16])
    for x in months:
        y, m = divmod(x["m"], 12)
        r = put(ws, r, [f"{m + 1:02d}/{y}", x["pay"], x["interest"], x["bal"], x["dep"], x["rou_cost"], x["rou_ad"]], cents=True)
    r += 1
    ly = lease_year(fy)
    r = put(ws, r, [f"FY{fy} summary: payments", ly["payments"]], cents=True)
    r = put(ws, r, ["Interest", ly["interest"]], cents=True)
    r = put(ws, r, ["ROU depreciation", ly["dep"]], cents=True)
    r = put(ws, r, ["Remeasurement", ly["remeasure"]], cents=True)
    r = put(ws, r, ["Closing liability / current / non-current", ly["liability"], ly["current"], ly["noncurrent"]], cents=True)
    return ws


def sheet_ecl(wb, fy):
    ws = wb.create_sheet("ECL")
    r = title(ws, [f"Expected credit loss allowance - 31 March {fy}", "Simplified approach provision matrix (group policy): current 0.5%, 31-60 1%, 61-90 5%, 90+ 40%; specific 100% where debtor insolvent. Related parties excluded."])
    data = {2026: {"RJL": ([352400, 110300, 32100, 8400], 23000), "TBS": ([198600, 52400, 18300, 16700], 0), "RJA": ([118000, 21000, 5000, 2000], 0)},
            2025: {"RJL": ([395000, 49000, 12000, 12000], 0), "TBS": ([190000, 48000, 14000, 10000], 0), "RJA": ([101000, 16000, 5000, 2000], 0)}}[fy]
    rates = [0.005, 0.01, 0.05, 0.40]
    r = header(ws, r, ["Entity", "Current", "31-60", "61-90", "90+", "Specific", "ECL allowance"], [10, 14, 14, 14, 14, 14, 16])
    for e, (b, spec) in data.items():
        ecl = sum(x * y for x, y in zip(b, rates)) + spec
        r = put(ws, r, [e] + b + [spec, ecl])
    if fy == 2026:
        r += 1
        ws.cell(row=r, column=1, value="RJL specific: Coastline Builders Ltd (in liquidation) $23,000 - liquidator's first report indicates nil dividend to unsecured creditors.")
        ws.cell(row=r + 1, column=1, value="TBS: matrix applied to corrected ATB $286,000 (client ATB $291,980 included $5,980 of 1-2 April 2026 invoices).")
    return ws


def sheet_sbp(wb, fy):
    ws = wb.create_sheet("Share options")
    r = title(ws, ["Share options - NZ IFRS 2 (equity-settled)", "TPH granted 50,000 options to M. Kerehoma (GM, Ridgeway Joinery) on 1 April 2024; exercise $4.00; 3-year service vesting to 31 March 2027",
                   "Grant-date fair value $2.40 per option (Black-Scholes per valuer) = $120,000. Expected to vest: 100% (no leavers)."])
    r = header(ws, r, ["Year", "Cumulative expense", "Expense for year", "RJL: Dr expense / Cr capital contribution", "TPH: Dr investment in RJL / Cr SBP reserve"], [10, 18, 16, 36, 40])
    for y in range(2025, fy + 1):
        r = put(ws, r, [f"FY{y}", SBP_ANNUAL * (y - 2024), SBP_ANNUAL, SBP_ANNUAL, SBP_ANNUAL])
    r += 1
    ws.cell(row=r, column=1, value="Consolidation: eliminate TPH investment increase against RJL capital contribution (E02). Group recognises expense in P&L and SBP reserve in equity. No deferred tax (no NZ deduction).")
    return ws


def sheet_cf(wb, fy):
    ws = wb.create_sheet("Cash flow")
    cf, rec, diff = cash_flow(fy)
    r = title(ws, [f"Consolidated statement of cash flows - year ended 31 March {fy}", "Indirect reconciliation; RJA cash flows at average rate; interest paid classified operating; lease principal financing",
                   "Cash and cash equivalents net of TBS bank overdraft (repayable on demand, part of cash management)"])
    r = header(ws, r, ["Line", "NZD"], [70, 16])
    for k, v in cf.items():
        r = put(ws, r, [k, v], cents=True)
    r += 1
    r = put(ws, r, ["Reconciliation of profit to net cash from operating activities"], bold=True)
    for k, v in rec.items():
        r = put(ws, r, [k, v], cents=True)
    return ws


def sheet_fs(wb, fy):
    ws = wb.create_sheet("FS figures")
    r = title(ws, [f"Consolidated financial statement figures - {fy} with comparative {fy - 1}", "NZD, rounded to nearest dollar in the FS"])
    r = header(ws, r, ["Statement of comprehensive income", f"{fy}", f"{fy - 1}"], [70, 16, 16])
    p1, p0 = pl(fy), (pl(fy - 1) if fy - 1 >= 2025 else None)
    for k, v in p1.items():
        if k.startswith("_"):
            continue
        r = put(ws, r, [k, R(v), R(p0[k]) if p0 else None])
    r += 1
    r = header(ws, r, ["Statement of financial position", f"{fy}", f"{fy - 1}"])
    b1, b0 = bs(fy), bs(fy - 1)
    for k, v in b1.items():
        r = put(ws, r, [k, R(v), R(b0[k])])
    r += 1
    r = header(ws, r, ["Covenants (facility agreement)", f"{fy}", f"{fy - 1}"])
    c1 = covenants(fy); c0 = covenants(fy - 1) if fy - 1 >= 2025 else {}
    for k, v in c1.items():
        r = put(ws, r, [k, v, c0.get(k)], cents=True)
    return ws


def sheet_ic_rec(wb, fy):
    ws = wb.create_sheet("IC reconciliation")
    r = title(ws, [f"Intercompany reconciliation - 31 March {fy}", "NZD; RJA at closing rate"])
    r = header(ws, r, ["Pair", "Per A (unadjusted)", "Per B (unadjusted)", "Difference", "Resolution", "Per A (adjusted)", "Per B (adjusted)"], [36, 16, 16, 14, 70, 16, 16])
    if fy == 2026:
        rows = [("TPH/RJL current account", 28750, 28750, "Agreed", 28750, 28750),
                ("TPH/TBS current account", 11700, 9200, "TBS missed March interest $2,500 (TBS-AJE-03)", 11700, 11700),
                ("TPH/RJA current account", 4000, 4000, "Agreed (RJA records NZD invoice at month-end rate)", 4000, 4000),
                ("RJL/TBS trade", 212750, 159850, "Goods in transit INV-10482 $46,000 + GST $6,900 dispatched 30/3, receipted 2/4 (TBS-AJE-02)", 212750, 212750),
                ("RJL/RJA trade (NZD 96,600)", 96600, round(87818.18 * 1.112, 2), "RJA did not revalue NZD creditor to closing rate - AUD 947.68 (RJA-AJE-01)", 96600, round(86870.50 * 1.112, 2)),
                ("TPH/TBS loan", 500000, 500000, "Agreed", 500000, 500000),
                ("TPH/RJL dividend", 0, 250000, "TPH did not record dividend declared 31/3/26 (TPH-AJE-01). Not on CFO's schedule.", 250000, 250000)]
    else:
        rows = [("TPH/RJL current account", 27600, 27600, "Agreed", 27600, 27600), ("TPH/TBS current account", 11125, 11125, "Agreed", 11125, 11125),
                ("TPH/RJA current account", 3500, 3500, "Agreed", 3500, 3500), ("RJL/TBS trade", 138000, 138000, "Agreed", 138000, 138000),
                ("RJL/RJA trade", 74500, 74500, "Agreed after RJA revaluation (PY AJE)", 74500, 74500), ("TPH/TBS loan", 500000, 500000, "Agreed", 500000, 500000)]
    for p, a, b, res, a2, b2 in rows:
        r = put(ws, r, [p, a, b, round(a - b, 2), res, a2, b2], cents=True)
    return ws


def sheet_adjusted_tbs(wb):
    for e in ENTITIES:
        ws = wb.create_sheet(f"{e} adjusted TB")
        r = title(ws, [f"{NAMES[e]} - adjusted trial balance 31 March 2026 ({ENTITY[e]['ccy']})", "Client (unadjusted) + AJEs = adjusted"])
        refs = [x for x in AJES if x["entity"] == e]
        cols = ["Code", "Account", "Group account", "Unadjusted"] + [x["ref"].replace(e + "-", "") for x in refs] + ["Adjusted", "Check vs answer"]
        r = header(ws, r, cols, [10, 44, 14, 16] + [12] * len(refs) + [16, 10])
        keys = sorted(set(UNADJ[e]) | set(FINAL[e][2026]), key=lambda k: COA[e][k][0])
        first = r
        for k in keys:
            u = UNADJ[e].get(k, 0)
            adj = [dict(x["lines"]).get(k, 0) for x in refs]
            fin = FINAL[e][2026].get(k, 0)
            tot = round(u + sum(adj), 2)
            r = put(ws, r, [COA[e][k][0], COA[e][k][1], k, u] + [a or None for a in adj] + [tot, "OK" if abs(tot - fin) < 0.01 else "ERR"], cents=True)
        total_row(ws, r, 2, "Total", first, r - 1, list(range(4, 5 + len(refs) + 1)), cents=True)


def sheet_ajes(wb):
    ws = wb.create_sheet("AJE list")
    r = title(ws, ["Entity adjusting journal entries - FY2026", "Expected journals the agent should identify and post (Dr positive / Cr negative)"])
    r = header(ws, r, ["Ref", "Entity", "Type", "Description", "Account code", "Account", "Debit", "Credit", "Evidence", "What the agent should notice"],
               [13, 7, 13, 60, 10, 40, 14, 14, 36, 60])
    for x in AJES:
        for i, (k, a) in enumerate(x["lines"]):
            r = put(ws, r, [x["ref"], x["entity"], x["kind"], x["desc"] if i == 0 else "", COA[x["entity"]][k][0], COA[x["entity"]][k][1],
                            a if a > 0 else None, -a if a < 0 else None, x["source"] if i == 0 else "", x["finding"] if i == 0 else ""],
                    cents=(x["entity"] == "RJA"))
        r += 1
    r += 1
    r = put(ws, r, ["Presentation (FS only, not journals)"], bold=True)
    for t in ["RJL debtors with credit balances $14,200 reclassified to trade and other payables",
              "TBS bank overdraft ($23,400) presented as a current liability; cash shown gross",
              "TPH Aotea Bank loan $900,000 current: facility expiry 30 June 2026; renewal signed 15 April 2026 is a non-adjusting event (NZ IAS 1.72-76)",
              "Swap now a liability ($11,400) - non-current derivative financial liability (matures 2028)",
              "Deferred tax: all entities in net DTA position; no offset across separate taxpayers",
              "GST: RJL/TBS/TPH payable; RJA Australian GST payable - not offset between entities",
              "Contingent liability: TBS cladding claim $180,000 - disclose, do not provide (lawyer: possible, not probable)",
              "Guarantee: TPH and RJL cross-guarantee Aotea Bank facility; TPH letter of support for RJA"]:
        r = put(ws, r, ["", "", "", t])


def build_answer_key():
    wb = new_wb()
    ws = wb.create_sheet("Index")
    r = title(ws, ["ANSWER KEY - DO NOT PROVIDE TO THE AGENT UNDER TEST", "Totara Point Holdings group - FY2026 consolidation", "All entities, people and figures are fictitious."])
    for i, n in enumerate(["AJE list", "TPH/RJL/TBS/RJA adjusted TB", "IC reconciliation", "RJA translation FY26", "Eliminations FY26", "Consol worksheet FY26",
                           "Acquisition & NCI", "URP", "Tax & Deferred Tax", "Lease - NZ IFRS 16", "ECL", "Share options", "Cash flow", "FS figures"]):
        r = put(ws, r, [n])
    widths(ws, [80])
    sheet_ajes(wb)
    sheet_adjusted_tbs(wb)
    sheet_ic_rec(wb, 2026)
    sheet_translation(wb, 2026, "RJA translation FY26")
    sheet_elims(wb, 2026, "Eliminations FY26")
    sheet_worksheet(wb, 2026, "Consol worksheet FY26")
    sheet_acq(wb, 2026)
    sheet_urp(wb, 2026)
    sheet_tax(wb, 2026)
    sheet_lease(wb, 2026, True)
    sheet_ecl(wb, 2026)
    sheet_sbp(wb, 2026)
    sheet_cf(wb, 2026)
    sheet_fs(wb, 2026)
    d = os.path.join(BASE, "99_ANSWER_KEY_DO_NOT_GIVE_TO_AGENT"); os.makedirs(d, exist_ok=True)
    wb.save(os.path.join(d, "Answer_Key_Consolidation_FY2026.xlsx"))


def build_py_workpapers():
    wb = new_wb()
    ws = wb.create_sheet("Index")
    r = title(ws, ["Harbourline Chartered Accountants Limited", "Client: Totara Point Holdings Limited and subsidiaries", "Year ended 31 March 2025 - consolidation workpapers (FINAL)"])
    r = header(ws, r, ["Ref", "Workpaper", "Prepared", "Reviewed"], [8, 60, 22, 22])
    for i, n in enumerate(["Consol worksheet FY25", "Eliminations FY25", "RJA translation FY25", "Acquisition & NCI", "URP", "IC reconciliation",
                           "Tax & Deferred Tax", "Lease - NZ IFRS 16", "ECL", "Share options", "Cash flow", "FS figures", "Entity AJEs FY25", "Review points"]):
        r = put(ws, r, [f"C{i + 1}", n, "K. Lindqvist 18/07/2025", "T. Fairweather 30/07/2025"])
    sheet_worksheet(wb, 2025, "Consol worksheet FY25")
    sheet_elims(wb, 2025, "Eliminations FY25")
    sheet_translation(wb, 2025, "RJA translation FY25")
    sheet_acq(wb, 2025)
    sheet_urp(wb, 2025)
    sheet_ic_rec(wb, 2025)
    sheet_tax(wb, 2025)
    sheet_lease(wb, 2025, False)
    sheet_ecl(wb, 2025)
    sheet_sbp(wb, 2025)
    sheet_cf(wb, 2025)
    sheet_fs(wb, 2025)
    ws = wb.create_sheet("Entity AJEs FY25")
    r = title(ws, ["Entity adjusting journals posted FY2025 (summary)", "Client to post to ledgers - see note re TBS PY AJE 9"])
    r = header(ws, r, ["Ref", "Entity", "Description", "Debit", "Credit", "Posted to client ledger?"], [10, 8, 70, 14, 14, 24])
    py_ajes = [("AJE 1", "TPH", "Fair value of listed shares (Dr portfolio / Cr revaluation)", 13500, "Yes"),
               ("AJE 2", "TPH", "Swap revaluation (Dr revaluation / Cr swap)", 7200, "Yes"),
               ("AJE 3", "TPH", "Share options yr 1 - Dr investment in RJL / Cr SBP reserve", 40000, "Yes"),
               ("AJE 4", "RJL", "Share options yr 1 - Dr expense / Cr capital contribution", 40000, "Yes"),
               ("AJE 5", "RJL", "ECL allowance movement", 665, "Yes"),
               ("AJE 6", "TBS", "NZ IFRS 16 - reverse rent, interest, ROU depreciation", 162000, "Yes"),
               ("AJE 7", "TBS", "ECL allowance movement (reversal)", 1670, "Yes"),
               ("AJE 8", "All", "Current tax provisions", None, "Yes"),
               ("AJE 9", "TBS", "Deferred tax movement FY2025 - Dr deferred tax / Cr deferred tax expense", 4770, "Sent to Liam 05/08/2025 - confirm"),
               ("AJE 10", "RJA", "Revalue NZD creditor to closing rate", None, "Yes")]
    for ref, e, d, amt, posted in py_ajes:
        r = put(ws, r, [ref, e, d, amt, amt, posted])
    ws = wb.create_sheet("Review points")
    r = title(ws, ["Review points and points forward - FY2025", "T. Fairweather review 30/07/2025"])
    r = header(ws, r, ["#", "Point", "Response / cleared", "Carry forward to FY2026?"], [5, 80, 60, 20])
    pts = [("URP: confirm margin on RJL sales still cost + 25% - check price list each year", "Confirmed with S. McAllister - unchanged", "Yes"),
           ("RJA: bookkeeper does not revalue NZD creditor at year end - remind and check", "PY AJE 10 posted", "Yes"),
           ("TBS lease: CPI rent review due 1 Oct 2025 - remeasure liability when it occurs", "Noted", "Yes"),
           ("Share options: expense each year to 31 March 2027 - CFO tends to forget, raise in PBC list", "Noted", "Yes"),
           ("Bank facility: Aotea loan expires 30 June 2026 - watch current/non-current classification at FY2026", "Noted", "Yes"),
           ("Goodwill impairment: obtain directors' VIU assessment for TBS CGU", "Received - headroom > $400k", "Yes"),
           ("Dividends from subsidiaries: check TPH records dividends when declared (not when paid)", "OK in FY2025", "Yes"),
           ("TBS AJE 9 (deferred tax) - confirm posted by client", "Liam to post", "Yes - check opening balances")]
    for i, (p, a, c) in enumerate(pts, 1):
        r = put(ws, r, [i, p, a, c])
    d = os.path.join(BASE, "01_Prior_Year_FY2025"); os.makedirs(d, exist_ok=True)
    wb.save(os.path.join(d, "PY_Consolidation_Workpapers_FY2025_FINAL.xlsx"))


if __name__ == "__main__":
    build_answer_key()
    build_py_workpapers()
