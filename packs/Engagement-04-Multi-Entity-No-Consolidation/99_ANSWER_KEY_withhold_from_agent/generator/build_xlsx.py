import os, random
from xl import *
from fs import *
from meta import *

ROOT = os.environ.get("E4OUT", "dist")
def P(*a):
    p = os.path.join(ROOT, *a); os.makedirs(os.path.dirname(p), exist_ok=True); return p

E = build(); Y = years(E)
SECNAME = {"CA":"Current asset","NCA":"Non-current asset","CL":"Current liability","NCL":"Non-current liability","EQ":"Equity",
           "DIST":"Equity - distribution","REV":"Revenue","COS":"Cost of sales","OI":"Other income","EXP":"Expense","TAX":"Income tax","ALLOC":"Equity - allocation"}

# ---------------- PY AJEs (FY2025) - already reflected in PY final balances
PY_AJES = {
 "WJL":[("PY-01","Depreciation FY2025 per FAR",[("6080",WJL_PY_PL["6080"]),("1510",-wjl_py_dep_by_class()["P&M"]),("1530",-wjl_py_dep_by_class()["MV"]),("1550",-wjl_py_dep_by_class()["OE"])]),
        ("PY-02","Closing stock per count 31/3/25",[("1200",4800),("1210",2600),("5010",-7400)]),
        ("PY-03","Holiday pay accrual to payroll report",[("6230",2100),("2120",-2100)]),
        ("PY-04","Accrue FY2025 accounting fee",[("6000",9500),("2130",-9500)]),
        ("PY-05","Income tax FY2025 (28%)",[("9000",E["WJL"]["tax"]["py_tax"]),("2200",-E["WJL"]["tax"]["py_tax"])])],
 "WPL":[("PY-01","Depreciation fit-out 10% DV",[("6080",4622),("1530",-4622)]),
        ("PY-02","Accrue FY2025 accounting fee",[("6000",2500),("2130",-2500)]),
        ("PY-03","Allocate FY2025 profit to owners 50/50",[("3900",Y["WPL"][2025]["np"]),("3300",-Y["WPL"][2025]["np"]//2),("3310",-(Y["WPL"][2025]["np"]-Y["WPL"][2025]["np"]//2))])],
 "WFT":[("PY-01","Revalue ETF portfolio to market USD71,400 @0.5680",[("1500",8900),("4040",-8900)]),
        ("PY-02","Accrue trustee fee",[("6240",3500),("2130",-3500)]),
        ("PY-03","Beneficiary distributions per resolution 27/6/25 (Sophie's $20,000 applied against advances made to her during the year)",[("3200",52000),("2300",-32000),("1200",-20000)]),
        ("PY-04","Trustee income tax FY2025",[("9000",4820),("2200",-4820)])],
 "WHP":[("PY-01","Depreciation chattels FY2025",[("6080",2825),("1530",-2825)]),
        ("PY-02","Allocate FY2025 loss to partners 50/50",[("3900",Y["WHP"][2025]["np"]),("3300",-round(Y["WHP"][2025]["np"]/2)),("3310",-(Y["WHP"][2025]["np"]-round(Y["WHP"][2025]["np"]/2)))])],
}
# PY-03 trust: Sophie's 20,000 was paid directly in PY (cash); Helen's 32,000 credited.

def py_final_tb(k):
    """pre-closing final TB FY2025"""
    e = E[k]; y = Y[k][2025]; tb = dict(y["bs"]); tb.update(y["pl"])
    if k in ("WJL","WFT"):
        tb["3100"] = y["eq_open"]["3100"]; tb["3200"] = y["dist"]
    else:
        tb["3900"] = y["np"]
    assert sum(tb.values()) == 0, (k, sum(tb.values()))
    return tb

def tb_rows(coa_, *cols):
    codes = [c for c in coa_ if any(col.get(c,0) for col in cols)]
    return codes

FULL = {"WJL":"Whitcombe Joinery Limited","WFT":"Whitcombe Family Trust","WPL":"Whitcombe Property Limited (LTC)","WHP":"M & H Whitcombe Partnership"}

# ===================================================== Unadjusted TB (bookkeeper export)
def write_unadj_tb(k):
    e = E[k]; coa_ = e["coa"]; cy = e["cy"]; py = py_final_tb(k)
    wb = Workbook(); ws = sheet(wb, "Trial Balance", True)
    r = title_block(ws, [FULL[k], "Trial Balance as at 31 March 2026 (year-to-date 1 Apr 2025 - 31 Mar 2026)",
        f"Exported from Xero by {BOOKKEEPER['name']} ({BOOKKEEPER['firm']}) on 12 May 2026 - UNADJUSTED, before accountant's year-end journals",
        "Prior year column = final balances per Kahikatea & Rowe FY2025 workpapers (pre-closing)"])
    codes = [c for c in coa_ if cy.get(c,0) or py.get(c,0)]
    rows = []
    for c in codes:
        v = cy.get(c,0)
        rows.append([c, coa_[c][0], SECNAME[coa_[c][1]], v if v>0 else None, -v if v<0 else None, v, py.get(c,0)])
    table(ws, r, ["Code","Account","Account type","Debit","Credit","Net (Dr+/Cr-)","PY final 31/3/2025 (Dr+/Cr-)"],
          rows, money=(3,4,5,6), widths=(8,52,20,15,15,16,20), total_label="Total")
    wb.save(P(ENT[k]["folder"],"B_Trial_Balance",f"{k}_TB_FY2026_Unadjusted.xlsx"))

# ===================================================== PY workpapers
FAR25 = {}
def write_py_wp(k):
    e = E[k]; coa_ = e["coa"]; y25 = Y[k][2025]; y24 = Y[k][2024]
    final = py_final_tb(k)
    unadj = dict(final)
    for _, _, lines in PY_AJES[k]:
        assert sum(a for _,a in lines)==0, (k,lines)
        for c,a in lines: unadj[c] = unadj.get(c,0) - a
    wb = Workbook()
    ws = sheet(wb, "Index", True)
    r = title_block(ws, [f"{FULL[k]} - Compilation workpapers FY2025 (year ended 31 March 2025)",
        f"{FIRM['name']} | Prepared: {FIRM['senior']} 14/08/2025 | Reviewed: {FIRM['manager']} 19/08/2025 | Partner: {FIRM['partner']} 22/08/2025",
        f"Framework: {ENT[k]['framework']} | SRS-2 compilation engagement"])
    idx = [["A","Final TB & FS mapping"],["B","Adjusting journal entries FY2025"],["C","Lead schedules (FY2025 v FY2024)"]]
    if k in ("WJL","WPL","WHP"): idx.append(["D","Fixed asset register FY2025"])
    idx += [["E","Tax / allocation workings"],["F","Review notes & carry-forward points for FY2026"]]
    table(ws, r, ["Ref","Workpaper"], idx, widths=(8,60))
    # A
    ws = sheet(wb, "A Final TB & mapping")
    r = title_block(ws, [f"{FULL[k]} - Final trial balance 31 March 2025 with FS mapping", "Dr + / Cr -. Mapping codes are used to generate the financial statements."])
    rows = []
    for c in [c for c in coa_ if final.get(c,0) or unadj.get(c,0) or c in E[k]["cy"]]:
        rows.append([c, coa_[c][0], SECNAME[coa_[c][1]], coa_[c][2] or coa_[c][0], unadj.get(c,0), final.get(c,0)-unadj.get(c,0), final.get(c,0)])
    table(ws, r, ["Code","Account","FS section","FS line","Unadjusted","AJEs","Final"], rows, money=(4,5,6), widths=(8,50,20,34,14,14,14), total_label="Total")
    # B
    ws = sheet(wb, "B AJEs FY2025")
    r = title_block(ws, [f"{FULL[k]} - Adjusting journal entries FY2025 (posted to Xero by bookkeeper 25/08/2025)"])
    rows = []
    for ref, desc, lines in PY_AJES[k]:
        for c,a in lines:
            if a == 0: continue
            rows.append([ref, desc, c, coa_.get(c,("?",))[0], a if a>0 else None, -a if a<0 else None])
    table(ws, r, ["Ref","Narrative","Code","Account","Debit","Credit"], rows, money=(4,5), widths=(8,46,8,44,14,14), total_label="Total")
    # C lead schedules
    ws = sheet(wb, "C Lead schedules")
    r = title_block(ws, [f"{FULL[k]} - Lead schedules by FS line", "Balance sheet lines: 31/3/2025 v 31/3/2024; P&L lines: FY2025 v FY2024"])
    b25, b24 = bs_lines(k, coa_, y25["bs"]), bs_lines(k, coa_, y24["bs"])
    rows = []
    for s in ("CA","NCA","CL","NCL","EQ"):
        for l in dict.fromkeys(list(b25[s])+list(b24[s])):
            a, b = b25[s].get(l,0), b24[s].get(l,0)
            rows.append([SECNAME[s], l, a, b, a-b, (a-b)/b if b else None])
    g25, g24 = pl_lines(coa_, y25["pl"]), pl_lines(coa_, y24["pl"])
    for s in ("REV","COS","OI","EXP","TAX"):
        for l in dict.fromkeys(list(g25[s])+list(g24[s])):
            a, b = g25[s].get(l,0), g24[s].get(l,0)
            rows.append([SECNAME[s], l, a, b, a-b, (a-b)/b if b else None])
    end = table(ws, r, ["Section","FS line","FY2025","FY2024","Movement","%"], rows, money=(2,3,4), widths=(20,50,14,14,14,9))
    for rr in range(r+1, end): ws.cell(row=rr, column=6).number_format = "0.0%"
    # D FAR
    if k == "WJL":
        ws = sheet(wb, "D FAR FY2025")
        r = title_block(ws, [f"{FULL[k]} - Fixed asset register FY2025 (IRD DV rates)", "Closing NBV agrees to final TB. Use as opening register for FY2026."])
        rows = []
        for a in WJL_FAR:
            if not py_asset(a): continue
            cost, acc31 = a[4], a[5]
            rate = a[6]; open_nbv = round((cost-acc31)/(1-rate)) if rate < 1 else 0
            dep = open_nbv - (cost-acc31)
            rows.append([a[0], a[1], a[2], a[3], cost, round(cost-open_nbv), dep, acc31, cost-acc31, rate])
        end = table(ws, r, ["ID","Description","Class","Acquired","Cost","Accum dep 1/4/24","Depreciation FY2025","Accum dep 31/3/25","NBV 31/3/25","DV rate"],
                    rows, money=(4,5,6,7,8), widths=(7,36,7,12,12,14,14,14,12,8), total_label="Total", total_cols=(4,5,6,7,8))
        for rr in range(r+1,end): ws.cell(row=rr, column=10).number_format="0%"
    if k == "WPL":
        ws = sheet(wb, "D FAR FY2025")
        r = title_block(ws, [f"{FULL[k]} - Fixed asset register FY2025"])
        rows = [["L01","Land - 18 Quarry Road","2016-11-30",480000,0,0,0,480000,"n/a"],
                ["B01","Building - 18 Quarry Road (0% from 2024-25)","2016-11-30",910000,0,0,0,910000,"0%"],
                ["F01","Building fit-out (office, mezzanine, lighting)","2017-04-01",64000,22400-4622,4622,22400,41600,"10% DV"]]
        table(ws, r, ["ID","Description","Acquired","Cost","Accum 1/4/24","Dep FY2025","Accum 31/3/25","NBV 31/3/25","Rate"], rows, money=(3,4,5,6,7), widths=(6,44,12,12,12,12,12,12,10), total_label="Total", total_cols=(3,4,5,6,7))
    if k == "WHP":
        ws = sheet(wb, "D FAR FY2025")
        r = title_block(ws, [f"{FULL[k]} - Fixed asset register FY2025"])
        rows = [["P01","Land & buildings - 7 Totara Street","2018-08-01",685000,0,0,0,685000,"n/a (0%)"]]
        for cid, d, acq, cost, acc, rate, _ in WHP_CHATTELS[:3]:
            open_nbv = round((cost-acc)/(1-rate)); dep = open_nbv-(cost-acc)
            rows.append([cid, d, acq, cost, cost-open_nbv, dep, acc, cost-acc, f"{int(rate*100)}% DV"])
        table(ws, r, ["ID","Description","Acquired","Cost","Accum 1/4/24","Dep FY2025","Accum 31/3/25","NBV 31/3/25","Rate"], rows, money=(3,4,5,6,7), widths=(6,40,12,12,12,12,12,12,10), total_label="Total", total_cols=(3,4,5,6,7))
    # E tax / allocation
    ws = sheet(wb, "E Tax & allocations")
    if k == "WJL":
        t = E["WJL"]["tax"]
        r = title_block(ws, [f"{FULL[k]} - Income tax computation FY2025"])
        rows = [["Net profit before tax", t["py_np_pre"]],["Add: 50% entertainment", round(WJL_PY_PL["6090"]*0.5)],
                ["Taxable income", t["py_np_pre"]+round(WJL_PY_PL["6090"]*0.5)],["Tax @ 28%", t["py_tax"]],["Less provisional tax paid", -t["py_prov"]],
                ["Terminal tax payable (due 7 April 2026 - agent extension)", t["py_tax"]-t["py_prov"]],["",None],
                ["Dividend paid 28/3/2025 (cash)", 54000],["Imputation credits attached (28/72)", 21000],["RWT deducted", 0],
                ["Review point F-4: RWT of $3,750 (33% x $75,000 gross less $21,000 IC) should have been deducted - trust has no RWT exemption.",None]]
        table(ws, r, ["Item","$"], rows, money=(1,), widths=(70,14))
    elif k == "WFT":
        r = title_block(ws, [f"{FULL[k]} - Trustee income & beneficiary distributions FY2025"])
        rows = [["Accounting net profit after tax", Y["WFT"][2025]["np"]],["Distribution - Helen Whitcombe (credited to current account, unpaid at 31/3/25)", 32000],
                ["Distribution - Sophie Whitcombe (applied against advances made to Sophie during FY2025)", 20000],["Retained as trustee income", Y["WFT"][2025]["np"]-52000],
                ["",None],["Trustee income tax (net of IC & RWT) per IR6", 4820],["Resolution date", "27 June 2025 (within the extension of time for FY2025)"]]
        table(ws, r, ["Item","$"], rows, money=(1,), widths=(80,30))
    else:
        np_ = Y[k][2025]["np"]
        r = title_block(ws, [f"{FULL[k]} - Allocation of net {'profit' if np_>=0 else 'loss'} FY2025"])
        basis = "Effective look-through interest (shares held throughout year)" if k=="WPL" else "Partnership agreement 1/8/2018 clause 6.1 - equal shares"
        rows = [["Net profit / (loss) FY2025", np_, ""],["Mark Whitcombe 50%", np_//2 if k=="WPL" else round(np_/2), basis],
                ["Helen Whitcombe 50%", np_-(np_//2 if k=="WPL" else round(np_/2)), basis]]
        if k == "WHP":
            rows.append(["Interest deductibility FY2025 (80% of $28,700)", round(28700*0.8), "Tax adj: add back 20% = $5,740"])
            rows.append(["Residential loss ring-fenced (each partner)", None, "Carried forward on partners' IR3"])
        table(ws, r, ["Item","$","Basis / note"], rows, money=(1,), widths=(50,14,60))
    # F review notes
    ws = sheet(wb, "F Review notes & CF")
    r = title_block(ws, [f"{FULL[k]} - Review notes and carry-forward points for FY2026"])
    notes = {
     "WJL":[["F-1","Rent review: Quarry Road rent increases to $8,000/month + GST from 1 April 2025 (deed of variation signed 18/3/25). Check full 12 months recorded in FY2026 and agrees to Whitcombe Property Ltd rental income.","Open - FY2026"],
            ["F-2","CNC beam saw ordered 21/3/25 ($86,000 + GST) - expect FY2026 addition; check delivery date for part-year depreciation.","Open - FY2026"],
            ["F-3","Bookkeeper does not post depreciation, stock or holiday pay - all year-end journals by us.","Standing"],
            ["F-4","Dividend RWT: FY2025 dividend paid without RWT deduction. Raised with Mark; remediation via voluntary disclosure handled by tax team. Ensure FY2026 dividend has 5% RWT deducted (33% less 28% imputation).","Closed for FY2025 - monitor"],
            ["F-5","Nissan Navara to be sold FY2026 - remember no depreciation in year of disposal; depreciation recovered.","Open - FY2026"],
            ["F-6","Stocktake: client summary sheets have contained casting errors in prior years - always agree to count detail.","Standing"],
            ["F-7","Related-party balances (WPL rent, Trust current account) must agree to the other entities' ledgers before finalising any of the four sets.","Standing"]],
     "WPL":[["F-1","Rent increases to $8,000/month + GST from 1 April 2025 (FY2026 rent $96,000).","Open - FY2026"],
            ["F-2","Buildings 0% depreciation from 2024-25 (Budget 2024). Fit-out continues at 10% DV.","Standing"],
            ["F-3","LTC - no tax in entity; allocate income 50/50 to owners and provide owner allocation to IR3 preparer.","Standing"],
            ["F-4","Mortgage fixed at 6.15% to 30/6/2027; repayments $20,000 p.a. from FY2026 (was $30,000 FY2025).","Open - FY2026"],
            ["F-5","Trust loan $350,000 @ 6% - confirm with trust ledger each year.","Standing"]],
     "WFT":[["F-1","Ava Whitcombe (b. 12/9/2011) is a minor beneficiary - any distribution over $1,000 is taxed as trustee income at 39% (minor beneficiary rule). Advise trustees before resolutions.","Standing"],
            ["F-2","Harbour Brokerage ETF portfolio is a FIF > $50k; trust not eligible for de minimis - use FDR (5% of opening market value). Accounting: market value at CLOSING rate.","Standing"],
            ["F-3","Dividends from WJL: record gross cash dividend incl. RWT and any unpaid portion; IC memo for tax.","Standing"],
            ["F-4","Distribution resolutions must be made within the extension-of-time period (i.e. before the trust return due date).","Standing"],
            ["F-5","Settlors considering forgiveness of settlor loan in FY2026 - obtain signed deed.","Open - FY2026"],
            ["F-6","Trust Act 2019 - trustees reminded of record-keeping & beneficiary notification duties.","Standing"]],
     "WHP":[["F-1","Partnership agreement 1/8/2018: equal shares. Any change requires written variation signed by both partners.","Standing"],
            ["F-2","Interest deductibility: 80% FY2025, 100% from 1/4/2025.","Open - FY2026"],
            ["F-3","Losses ring-fenced (residential). Track c/f on partners' IR3s.","Standing"],
            ["F-4","Property manager statements are GST-inclusive; partnership not GST registered.","Standing"],
            ["F-5","Helen mentioned a kitchen upgrade planned late 2025 - likely capital (not repairs).","Open - FY2026"]],
    }[k]
    table(ws, r, ["Ref","Point","Status"], notes, widths=(7,110,24))
    for row in ws.iter_rows(min_row=r+1):
        for c in row: c.alignment = Alignment(wrap_text=True, vertical="top")
    wb.save(P(ENT[k]["folder"],"A_Prior_Year",f"{k}_Workpapers_FY2025_Final.xlsx"))

if __name__ == "__main__":
    for k in ("WJL","WFT","WPL","WHP"):
        write_unadj_tb(k); write_py_wp(k)
    print("done")
