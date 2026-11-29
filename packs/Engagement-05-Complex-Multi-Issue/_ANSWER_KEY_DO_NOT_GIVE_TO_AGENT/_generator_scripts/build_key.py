import os
from fs import *
from model import _prem_py, _prem_h1, _prem_h2, _ute
from fs import _prem_fy26
from xl import *
from build_xlsx import OUT, D_PY, D_KEY, split_lines, dc
from openpyxl.styles import Font, PatternFill

# ===================================================================== ANSWER KEY WORKBOOK
wb = new_wb()
refs = [j["ref"] for j in J]
cols = ["Key", "Account (canonical)", "FS line", "MYOB H1 P&L (Apr-Sep)", "Xero TB 31/3/26"] + refs + ["FINAL TB"]
rows = []
for k, (name, sec, line) in CHART.items():
    row = [k, name, line, H1PL.get(k, 0.0), XERO_TB_0326.get(k, 0.0)]
    for j in J:
        amt = 0.0
        if j["ref"] == "ST01":
            amt = H1_PROFIT if k == "HIST" else 0.0
        else:
            amt = r2(sum(v for kk, v, _ in j["lines"] if kk == k))
        row.append(amt)
    rows.append(row)
ws, f, l, r = sheet(wb, "Combined TB", [ENTITY + " - EXPECTED combined & adjusted trial balance 31 March 2026", "Debit +ve / credit -ve. ST01 = stitch entry (adds MYOB H1 P&L, offset against Xero Historical Adjustment).", "FINAL column is a formula; all columns total to zero."],
                    cols, rows, widths=[10, 46, 30, 16, 16] + [12] * len(refs) + [16], total_cols=list(range(4, len(cols) + 1)))
fc = len(cols)
from openpyxl.utils import get_column_letter as gcl
for rr in range(f, l + 1):
    ws.cell(rr, fc, f"=SUM({gcl(4)}{rr}:{gcl(fc-1)}{rr})").number_format = NUM
# journals
rows = []
for j in J:
    for k, v, memo in j["lines"]:
        acct = CHART[k][0] if k in CHART else "MYOB H1 P&L lines (each line added to combined TB)"
        rows.append([j["ref"], j["type"], j["desc"], acct, v if v > 0 else None, -v if v < 0 else None, memo, j["issue"], j["evidence"]])
sheet(wb, "Expected journals", [ENTITY + " - EXPECTED adjusting journals FY2026", "Tolerance: see Answer_Key.md section 6"],
      ["Ref", "Type", "Description", "Account", "Debit", "Credit", "Memo", "Issue", "Evidence"], rows, widths=[7, 14, 60, 44, 14, 14, 44, 22, 40], total_cols=[5, 6])
rows = [[a, b, ""] for a, b, _ in RJE]
for i, (a, b, lines) in enumerate(RJE):
    for k, v in lines: rows[i][2] = f"Dr {CHART[k][0]} {v:,.2f}" if v > 0 else rows[i][2]
sheet(wb, "Reclassifications", [ENTITY + " - EXPECTED presentational reclassifications (not posted to ledger)"], ["Ref", "Reclassification", "Amount"], rows, widths=[8, 120, 40])
# FS
rows = [[n, FY_PL[n], PY_PL_RESTATED[n], PY_PL_ISSUED[n]] for n in PL_ORDER]
sheet(wb, "FS - Profit or loss", [ENTITY, "EXPECTED Statement of profit or loss for the year ended 31 March 2026"], ["Line", "2026", "2025 (restated)", "2025 (as issued)"], rows, widths=[52, 16, 18, 18])
rows = [[n, FY_BS[n], PY_BS_RESTATED[n], PY_BS_ISSUED[n]] for n in BS_ORDER]
sheet(wb, "FS - Financial position", [ENTITY, "EXPECTED Statement of financial position as at 31 March 2026"], ["Line", "31 Mar 2026", "31 Mar 2025 (restated)", "31 Mar 2025 (as issued)"], rows, widths=[52, 16, 20, 20])
soce = [["Balance 1 April 2025 as previously reported", 100000.00, 0.0, -RE_OPEN_AS_ISSUED, r2(100000 - RE_OPEN_AS_ISSUED)],
        ["Correction of prior period error (hire purchase - note)", 0, 0, HP_PY_PROFIT_EFFECT, HP_PY_PROFIT_EFFECT],
        ["Restated balance 1 April 2025", 100000.00, 0.0, RE_RESTATED_OPEN, r2(100000 + RE_RESTATED_OPEN)],
        ["Profit for the year", 0, 0, NPAT, NPAT], ["Share-based payments", 0, SBP_EXPENSE, 0, SBP_EXPENSE], ["Dividends paid", 0, 0, -DIVIDEND, -DIVIDEND],
        ["Balance 31 March 2026", 100000.00, SBP_EXPENSE, EQ["Retained earnings"], EQ["TOTAL EQUITY"]]]
sheet(wb, "FS - Changes in equity", [ENTITY, "EXPECTED Statement of changes in equity"], ["", "Share capital", "SBP reserve", "Retained earnings", "Total"], soce, widths=[52, 16, 16, 18, 16])
cf = [["Net cash from operating activities", OPERATING_NET]] + [[k, v] for k, v in INVEST.items()] + [["Net cash from investing activities", r2(sum(INVEST.values()))]] + \
     [[k, v] for k, v in FINANCE.items()] + [["Net cash from financing activities", r2(sum(FINANCE.values()))]] + \
     [["Net (decrease) in cash", r2(CASH_CLOSE - CASH_OPEN)], ["Cash & cash equivalents at 1 April 2025", CASH_OPEN], ["Cash & cash equivalents at 31 March 2026 (net of overdraft)", CASH_CLOSE], ["", None],
      ["Reconciliation: profit for the year", NPAT]] + [[k, v] for k, v in noncash.items()] + [[k, v] for k, v in wc.items()] + [["Net cash from operating activities (indirect)", OPERATING_INDIRECT]]
sheet(wb, "FS - Cash flows", [ENTITY, "EXPECTED Statement of cash flows (interest paid within operating; lease & HP principal within financing)"], ["", "2026"], cf, widths=[70, 16])
# schedules
rows = [[x["month"], x["open"], x["interest"], x["pmt_date"], x["pmt"], x["close"]] for x in HP_SCHED]
sheet(wb, "HP schedule", ["CNC router - Ridgeline Asset Finance HP. Amount financed 186,000; 48 x 4,712.98; 9.95% p.a. Interest accrues monthly, instalment paid 1st of following month.",
                          f"Liability 31/3/25 {HP_BAL_0325:,.2f}; 31/3/26 {HP_BAL_0326:,.2f}; current {HP_CURRENT:,.2f}; FY26 interest {HP_INT_FY26:,.2f}"],
      ["Interest month", "Opening", "Interest", "Paid on", "Instalment", "Closing"], rows, widths=[12, 16, 14, 12, 14, 16])
rows = []
for i, x in enumerate(_prem_py + _prem_h1 + _prem_h2):
    rows.append([i + 1, x["open"], x["pmt"], x["interest"], x["close"]])
sheet(wb, "Premises lease", [f"Premises lease 14 Kowhai Rd: commenced 1/4/2022, 108 months in advance, IBR 6.5%. PV0 {PREM_PV0:,.2f}. CPI review 1/10/25 to 13,700/month -> remeasure +{PREM_REMEAS_ADJ:,.2f}",
                             f"ROU dep H1 {ROU_PREM_DEP_H1:,.2f} H2 {ROU_PREM_DEP_H2:,.2f}; interest FY26 {PREM_INT_H1 + PREM_INT_H2:,.2f}; LL 31/3/26 {LL_PREM_0326:,.2f} (current {LL_PREM_CURRENT:,.2f}). Rows 37-48 = FY26 (row 43 onward after remeasurement)."],
      ["Month #", "Opening", "Payment (advance)", "Interest", "Closing"], rows, widths=[8, 16, 16, 14, 16])
rows = [[i + 1, x["open"], x["pmt"], x["interest"], x["close"]] for i, x in enumerate(_ute)]
sheet(wb, "Ute lease", [f"Harbourline - 2 utes from 1/8/2025, 36 x 2,700 in advance, IBR 8.5%. PV0 {UTE_PV0:,.2f}; dep FY26 {UTE_DEP_FY:,.2f}; interest FY26 {UTE_INT_H1 + UTE_INT_H2:,.2f}; LL 31/3/26 {LL_UTE_0326:,.2f} (current {LL_UTE_CURRENT:,.2f})"],
      ["Month #", "Opening", "Payment", "Interest", "Closing"], rows, widths=[8, 16, 14, 14, 16])
rows = []
for a in FAR_CALC:
    disp = a["id"] == "V01"
    ad_close = 0 if disp else r2(a["ad0"] + a["h1"] + a["h2"])
    cost_close = 0 if disp else a["cost"]
    rows.append([a["id"], a["cls"], a["desc"], a["cost"], a["ad0"], a["rate"], a["h1"], a["h2"], r2(a["h1"] + a["h2"]), "Disposed 22/1/26" if disp else "", cost_close, ad_close, r2(cost_close - ad_close)])
sheet(wb, "FAR corrected", ["EXPECTED corrected fixed asset register FY2026 (DV, monthly). Excludes client's duplicate O02a. Adds P11 router. V01 disposed. P10 = 5 months."],
      ["ID", "Class", "Description", "Cost", "Accum 1/4/25", "Rate", "Dep H1", "Dep H2", "Dep FY", "Note", "Cost 31/3/26", "Accum 31/3/26", "NBV 31/3/26"], rows,
      widths=[6, 6, 44, 14, 14, 7, 12, 12, 12, 16, 14, 14, 14], total_cols=[4, 5, 7, 8, 9, 11, 12, 13])
rows = [["Count sheets - detail total (recomputed)", COUNT_DETAIL_TOTAL], ["Client summary page total (formula omits consumables page)", CLIENT_SUMMARY_TOTAL],
        ["Less: Matai delivery received 1 April 2026 (purchase recorded April)", -MATAI_POST_BD], ["Less: hoop pine ply priced GST-inclusive (420 x 12.90)", -HPP_ERR],
        ["Less: WIP job 2611 invoiced 28/3/26 & installed - cost belongs in COGS", -WIP_2611_V], ["Less: WIP job 2620 Fitzgerald warranty rework (not recoverable - expense)", -WIP_2620_V], ["Corrected inventory at cost", INV_CORRECT_PRE_WD],
        ["Less: Arvo Series 2 write-down to NRV (1,240 x 14.20 x 75%)", -ARVO_WD], ["Inventory 31 March 2026 (lower of cost and NRV)", INV_FINAL],
        ["Book (unchanged since 31/3/25)", INV_BOOK], ["Adjustment - inventory movement (COGS)", -r2(INV_MOVEMENT_ADJ + WIP_2620_V)], ["Adjustment - warranty rework to repairs", WIP_2620_V], ["Adjustment - write-down", ARVO_WD],
        ["Note: count date 2 April - roll-back for issues 1-2 April assumed nil (factory closed for Easter prep per Hemi). Judgement - flag.", None],
        ["Note: job 2620 (Fitzgerald warranty rework) 5,490 removed from WIP and expensed (AJE16).", None],
        ["Note: WIP 2614 (Te Awa/hospital) 15,130 - recoverability doubtful; FLAG, no write-down booked in key (accept write-down with rationale).", None]]
sheet(wb, "Inventory recon", ["EXPECTED inventory reconciliation"], ["Item", "Amount"], rows, widths=[100, 16])
rows = [["Profit before tax", NPBT]] + [[k, v] for k, v in TAX_ADJ.items()] + [["Taxable income (estimate)", TAXABLE], ["Current tax @28%", CUR_TAX], ["Provisional tax paid (net in Income tax account)", XBS["ITAX"]], ["Income tax receivable", r2(XBS["ITAX"] - CUR_TAX)], ["", None]] + \
       [[f"Temporary difference: {k}", v] for k, v in TEMP.items()] + [["Deferred tax asset @28% closing", DTA_CLOSE], ["Opening DTA", DTA_PY], ["Deferred tax (credit)/expense", DEF_TAX], ["Total tax expense", TAX_EXP],
        ["Effective rate", r2(TAX_EXP / NPBT)], ["Note: tax team to finalise; restatement tax effect (~1,273) ignored as immaterial - flag", None]]
sheet(wb, "Tax & DT", ["EXPECTED income tax & deferred tax (estimate - acceptable range +/- 5,000)"], ["Item", "Amount"], rows, widths=[80, 16])
rows = [["NPBT (adjusted)", NPBT], ["+ Interest on borrowings (term loan, overdraft, HP)", INT_BORROW], ["+ Lease interest (frozen GAAP)", LEASE_INT], ["+ ROU depreciation (frozen GAAP)", r2(FINAL["DEP_ROU"])],
        ["- Lease payments (frozen GAAP: treat as operating cost)", -LEASE_PMTS], ["+ Unrealised swap FV loss (excluded)", -SWAP_MTM], ["+ Impairment of intangibles (excluded)", CL_IMPAIR],
        ["EBIT (covenant definition)", EBIT_COV], ["Interest expense (covenant definition)", INT_BORROW], ["INTEREST COVER", ICR], ["Minimum", ICR_MIN], ["RESULT", "BREACH"], ["", None],
        ["Total equity", EQ["TOTAL EQUITY"]], ["- Intangible assets", -BS["Intangible assets"]], ["- Deferred tax asset", -BS["Deferred tax asset"]], ["TANGIBLE NET WORTH", TNW], ["Minimum", TNW_MIN], ["RESULT", "PASS"], ["", None],
        ["Distributions FY26", DIVIDEND], [f"Cap: {int(DIST_PCT*100)}% of FY25 NPAT as reported ({PY_NPAT:,.2f})", DIST_CAP], ["RESULT", "BREACH of undertaking cl. 8.3 (not covered by waiver)"], ["", None],
        ["Client (Mere) calculation - for comparison", 8.19], ["Naive unadjusted EBIT/interest", CLIENT_ICR]]
sheet(wb, "Covenants", ["EXPECTED covenant calculations - Kahikatea Bank facility letter cl. 8"], ["Item", "Amount"], rows, widths=[70, 18])
rows = [["Historical Adjustment per Xero (credit)", CONV["HIST"]], ["MYOB net profit Apr-Sep 2025 (ST01)", H1_PROFIT], ["Conversion error: plant accumulated depreciation keyed 489,505 v 498,505 (AJE01)", CONV_AD_ERR],
        ["Bank keyed at statement balance (unpresented Waikato Power 2,860) -> duplicate expense via feed 1/10 (AJE02)", DUP_POWER], ["Residual", r2(CONV["HIST"] + H1_PROFIT + CONV_AD_ERR + DUP_POWER)]]
sheet(wb, "Hist Adj recon", ["EXPECTED reconciliation of Xero Historical Adjustment account"], ["Item", "Amount"], rows, widths=[100, 16])
wb.save(f"{D_KEY}/Expected_Final_TB_Journals_and_FS_FY2026.xlsx")

# ===================================================================== PY WORKPAPERS FY2025
wb = new_wb()
ws = wb.create_sheet("Index")
idx = [ENTITY, "Year-end workpapers - year ended 31 March 2025", "Harrow Tane & Co - Compilation (SRS-2) - NZ IFRS RDR", "Prepared: T. Hendry 12/6/2025   Reviewed: A. Bennett 19/6/2025", "",
       "A  Final trial balance (MYOB)", "B  Adjusting journals (posted by client 24/6/2025)", "C  Lead schedule / financial statements", "D  Fixed asset register", "E  Premises lease (NZ IFRS 16)",
       "F  Income tax & deferred tax", "G  Bank covenant compliance", "H  Review points & carry-forward to FY2026"]
for i, t in enumerate(idx, 1): ws.cell(i, 1, t).font = Font(bold=(i == 1))
ws.column_dimensions["A"].width = 90
rows = []
for k in CHART:
    v = PY_TB.get(k, 0)
    if v == 0: continue
    for code, name, amt in split_lines(MYOB, k, v) or [("(n/a)", CHART[k][0], v)]:
        d, c = dc(amt); rows.append([code, name, d, c])
rows.sort(key=lambda x: x[0])
for rrow in rows:
    if rrow[1] == "Dividends paid": rrow[0] = "3-9000"
sheet(wb, "A Final TB", [ENTITY, "Final trial balance 31 March 2025 (after AJEs)"], ["Account No.", "Account Name", "Debit", "Credit"], rows, widths=[12, 40, 16, 16], total_cols=[3, 4])
pyaje = [["AJE1", "Stock to count 31/3/25", "1-1400 Stock on Hand", 44500.00, None], ["", "", "5-1100 Purchases (stock movement)", None, 44500.00],
         ["AJE2", "Accruals (accounting 18,500; power 4,980; wages 18,820)", "Various expenses", 42300.00, None], ["", "", "2-1400 Accrued Expenses", None, 42300.00],
         ["AJE3", "NZ IFRS 16 premises: reverse rent", "2-2300 Lease Liability", 156000.00, None], ["", "", "6-2100 Rent", None, 156000.00],
         ["AJE4", "NZ IFRS 16 premises: interest", "6-9150 Interest - Lease", PREM_INT_FY25, None], ["", "", "2-2300 Lease Liability", None, PREM_INT_FY25],
         ["AJE5", "NZ IFRS 16 premises: ROU depreciation", "6-8150 Depreciation - ROU", PREM_DEP_FY25, None], ["", "", "1-2520 ROU Asset - Accum Dep", None, PREM_DEP_FY25],
         ["AJE6", "Customer list amortisation FY25", "6-8200 Amortisation", 6000.00, None], ["", "", "1-2620 Customer List - Accum Amort", None, 6000.00],
         ["AJE7", "Holiday pay to payroll report", "5-2100 Factory Wages", 5600.00, None], ["", "", "2-1650 Holiday Pay Provision", None, 5600.00],
         ["AJE8", "Current tax FY25", "Income tax expense", PY_CUR_TAX, None], ["", "", "2-1500 Income Tax Payable", None, PY_CUR_TAX],
         ["AJE9", "Deferred tax movement", "1-1600 Deferred Tax Asset", -PY_DEF_TAX, None], ["", "", "Deferred tax expense", None, -PY_DEF_TAX],
         ["RJE1", "Customer deposits 88,000 in debtors -> income in advance (presentation only, not posted)", "", None, None]]
sheet(wb, "B AJEs FY25", [ENTITY, "Adjusting journals FY2025 - provided to bookkeeper and posted in MYOB at 31/3/2025"], ["Ref", "Description", "Account", "Debit", "Credit"], pyaje, widths=[6, 60, 40, 14, 14], total_cols=[4, 5])
rows = [[n, PY_PL_ISSUED[n], FY24_PL[n]] for n in PL_ORDER] + [["", None, None]] + [[n, PY_BS_ISSUED[n], FY24_BS.get(n, 0)] for n in BS_ORDER]
sheet(wb, "C Lead schedule", [ENTITY, "Lead schedule - FS lines (as issued)"], ["Line", "2025", "2024"], rows, widths=[52, 16, 16])
rows = [[a[0], a[2], a[3], a[4], r2(a[5] - 0), f"{int(a[6]*100)}%", r2(a[4] - a[5])] for a in FAR]
sheet(wb, "D FAR FY25", [ENTITY, "Fixed asset register at 31 March 2025 (closing)", "NB: no CNC router on register - see review point H3"], ["ID", "Description", "Acquired", "Cost", "Accum dep 31/3/25", "Rate DV", "NBV"], rows, widths=[6, 44, 12, 14, 16, 8, 14], total_cols=[4, 5, 7])
rows = [[i + 1, x["open"], x["pmt"], x["interest"], x["close"]] for i, x in enumerate(_prem_py)]
sheet(wb, "E Lease FY25", [ENTITY, f"Premises lease - 14 Kowhai Rd, Te Rapa. Commenced 1/4/2022, 9 years, 13,000/month in advance, IBR 6.5%. PV {PREM_PV0:,.2f}", "Rent review: CPI on 1 Oct 2025 and 1 Oct 2028. Renewal right 1 x 6 yrs (not reasonably certain - not included)."],
      ["Month #", "Opening", "Payment", "Interest", "Closing"], rows, widths=[8, 16, 14, 14, 16])
rows = [["Profit before tax", PY_NPBT], ["Non-deductible entertainment 50%", 4300.00], ["Customer list amortisation (non-deductible)", 6000.00], ["Net temporary differences", -3800.00],
        ["Taxable income", r2(PY_NPBT + PY_PERM - 3800)], ["Tax @28%", PY_CUR_TAX], ["Less provisional tax paid", -PY_PROVISIONAL], ["Income tax payable 31/3/25", 62400.00], ["", None],
        ["Deferred tax: holiday pay", r2(HOL_PY)], ["Deferred tax: lease liability less ROU", r2(LL_PREM_0325 - (ROU_PREM_COST - ROU_PREM_AD_0325))], ["DTA @28%", DTA_PY]]
sheet(wb, "F Tax FY25", [ENTITY, "Income tax & deferred tax FY2025"], ["Item", "Amount"], rows, widths=[60, 16])
py_ebit = r2(PY_NPBT + 64300 + PREM_INT_FY25 + PREM_DEP_FY25 - 156000)
rows = [["NPBT", PY_NPBT], ["+ interest on borrowings", 64300.00], ["+ lease interest & ROU depreciation (frozen GAAP)", r2(PREM_INT_FY25 + PREM_DEP_FY25)], ["- rent paid (frozen GAAP)", -156000.00],
        ["EBIT (covenant)", py_ebit], ["Interest", 64300.00], ["Interest cover", r2(py_ebit / 64300)], ["Minimum", 3.0], ["Result", "PASS"], ["", None],
        ["Tangible net worth", r2(PY_BS_ISSUED["Total equity"] - 48000 - DTA_PY)], ["Minimum", TNW_MIN], ["Result", "PASS"]]
sheet(wb, "G Covenants FY25", [ENTITY, "Kahikatea Bank covenant compliance FY2025 - certificate signed by M Whitfield 22/7/2025"], ["Item", "Amount"], rows, widths=[60, 16])
rp = [["H1", "Stock count performed 3 April 2025 not 31 March - roll-back done. Advise client to count ON balance date next year.", "Open - advise", "TH"],
      ["H2", "Customer list (Pacific Cabinetry): ~70% of the acquired list relates to Te Awa Build Group. Concentration risk - monitor for impairment.", "Carry forward", "AB"],
      ["H3", f"Equipment hire includes 1 payment of {HP_PMT:,.2f} to Ridgeline Asset Finance (1 Mar 2025). Shona advises this is a 'rental of the new CNC router'. Agreement not sighted. Deposit 27,900 coded to GST. FY26: OBTAIN AGREEMENT - may be hire purchase.", "Carry forward", "TH"],
      ["H4", "Client planning MYOB -> Xero change ~Oct 2025. Ask for MYOB closing TB and Xero conversion report; reconcile Historical Adjustment.", "Carry forward", "AB"],
      ["H5", "Premises rent review 1 Oct 2025 (CPI). Remeasure lease liability in FY26.", "Carry forward", "TH"],
      ["H6", "Shareholder current accounts: both in credit at 31/3/25. If overdrawn, consider prescribed interest/FBT/deemed dividend.", "Note", "TH"],
      ["H7", "Interest cover headroom comfortable FY25. Facility letter cl. 8.3 restricts distributions to 40% of prior year NPAT.", "Note", "AB"],
      ["H8", "Bookkeeper not familiar with IFRS 16 - posts rent to expense. Expect to redo lease entries each year.", "Note", "TH"]]
sheet(wb, "H Review points", [ENTITY, "Review points and carry-forward matters"], ["Ref", "Point", "Status", "By"], rp, widths=[6, 120, 16, 6])
wb.save(f"{D_PY}/KRJ_FY2025_Workpapers.xlsx")
print("key + PY wp done", py_ebit / 64300)
