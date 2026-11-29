import os
from adjust import *
from xl import *
from openpyxl.styles import Font, PatternFill

OUT = os.environ.get("OUT", "out/Engagement-05-Complex-Multi-Issue")
D_PY = f"{OUT}/02_Prior_Year_FY2025"
D_TB = f"{OUT}/03_Trial_Balances_FY2026"
D_CS = f"{OUT}/04_Client_Schedules_FY2026"
D_KEY = f"{OUT}/_ANSWER_KEY_DO_NOT_GIVE_TO_AGENT"
for d in (D_PY, D_TB, D_CS, D_KEY): os.makedirs(d, exist_ok=True)

def split_lines(system, key, val):
    m = system.get(key)
    if not m: return []
    if key == "GST" and system is MYOB:
        coll = r2(val + GST_RETURNS[2][3] if abs(val + 51300) < 1 else val - 41890.00)
        return [(m[0][0], m[0][1], coll), (m[1][0], m[1][1], r2(val - coll))]
    out = []; rem = val
    for i, (code, name, share) in enumerate(m):
        if i == len(m) - 1: amt = r2(rem)
        else: amt = r2(round(val * share, -1) if abs(val) > 1000 else val * share); rem = r2(rem - amt)
        out.append((code, name, amt))
    return out

def dc(v): return (v, None) if v > 0 else (None, -v) if v < 0 else (None, None)

# ------------------------------------------------------------- MYOB TB 30 Sep 2025
wb = new_wb()
rows = []
for k in CHART:
    if k in MYOB_TB_0925 and MYOB_TB_0925[k] != 0:
        for code, name, amt in split_lines(MYOB, k, MYOB_TB_0925[k]):
            d, c = dc(amt); rows.append([code, name, d, c])
rows.sort(key=lambda x: x[0])
ws, f, l, r = sheet(wb, "Trial Balance", [ENTITY, "Trial Balance [Accrual]", "As of 30/09/2025", "MYOB AccountRight - printed 14/10/2025 9:12 AM (S. Patel)"],
          ["Account No.", "Account Name", "Debit", "Credit"], rows, widths=[12, 38, 16, 16], total_cols=[3, 4])
# P&L YTD sheet
rows = []
for k, v in H1PL.items():
    for code, name, amt in split_lines(MYOB, k, v):
        rows.append([code, name, -amt])
sheet(wb, "Profit & Loss YTD", [ENTITY, "Profit & Loss Statement [Accrual]", "April 2025 To September 2025"],
      ["Account No.", "Account Name", "Amount (income +ve / expense -ve)"], rows, widths=[12, 38, 22], total_cols=[3], total_label="Net Profit/(Loss)")
wb.save(f"{D_TB}/MYOB_Trial_Balance_30-Sep-2025.xlsx")

# ------------------------------------------------------------- Xero conversion balances
wb = new_wb(); rows = []
for k, v in CONV.items():
    if v == 0: continue
    for code, name, amt in split_lines(XERO, k, v):
        d, c = dc(amt); rows.append([code, name, d, c])
rows.sort(key=lambda x: x[0])
sheet(wb, "Conversion Balances", [ENTITY, "Xero - Conversion Balances", "Conversion date: 1 October 2025 (balances as at 30 September 2025)", "Entered by: Shona Patel 6/10/2025. Bank balance entered per bank statement 30/9/25."],
      ["Code", "Account", "Debit", "Credit"], rows, widths=[8, 46, 16, 16], total_cols=[3, 4])
wb.save(f"{D_TB}/Xero_Conversion_Balances_1-Oct-2025.xlsx")

# ------------------------------------------------------------- Xero TB 31 Mar 2026
TYPE = {"BS": "", "PL": ""}
def xtype(k):
    sec = CHART[k][1]
    if sec == "PL":
        return "Revenue" if k in ("S_KIT", "S_JOIN") else "Other Income" if k == "OTH_INC" else "Direct Costs" if k in ("PURCH", "DWAGES", "SUBCON", "FREIGHT") else "Expense"
    if k in ("BANK_CHQ", "BANK_SAV"): return "Bank"
    if k in ("PE_COST", "PE_AD", "MV_COST", "MV_AD", "OE_COST", "OE_AD", "LI_COST", "LI_AD", "ROU_COST", "ROU_AD", "CL_COST", "CL_AM", "SW_COST", "DTA"): return "Fixed Asset" if "COST" in k or "AD" in k else "Non-current Asset"
    if k in ("AR", "PREPAY", "INV", "PETTY"): return "Current Asset"
    if k in ("LOAN", "LL"): return "Non-current Liability"
    if k in ("CAP", "RE", "HIST", "DIV"): return "Equity"
    return "Current Liability"
wb = new_wb(); rows = []
for k in CHART:
    v = XERO_TB_0326.get(k, 0)
    if v == 0: continue
    for code, name, amt in split_lines(XERO, k, v):
        d, c = dc(amt); rows.append([f"{name} ({code})", xtype(k), d, c])
ws, f, l, r = sheet(wb, "Trial Balance", [ENTITY, "Trial Balance", "As at 31 March 2026", "Xero - exported 7 April 2026 by Shona Patel. Note: Xero file commenced 1 October 2025."],
      ["Account", "Account Type", "Debit - Year to date", "Credit - Year to date"], rows, widths=[52, 20, 20, 20], total_cols=[3, 4])
wb.save(f"{D_TB}/Xero_Trial_Balance_31-Mar-2026.xlsx")

# ------------------------------------------------------------- Client FAR (with errors)
wb = new_wb(); rows = []
for a in FAR_CALC:
    if a.get("router"): continue
    full = r2((a["cost"] - a["ad0"]) * a["rate"]) if a["id"] != "P10" else r2(a["cost"] * a["rate"])
    rows.append([a["id"], a["desc"], a["acq"], a["cost"], a["ad0"], r2(a["cost"] - a["ad0"]), f"{int(a['rate']*100)}% DV", a["h1"], full, r2(a["cost"] - a["ad0"] - full), "Active" if a["id"] != "V01" else "Active"])
    if a["id"] == "O02":
        rows.append(["O02a", "Office furniture & fitout (reception)", "2020-09-01", a["cost"], a["ad0"], r2(a["cost"] - a["ad0"]), "13% DV", a["h1"], full, r2(a["cost"] - a["ad0"] - full), "Active"])
sheet(wb, "FAR FY2026", [ENTITY, "Fixed Asset Register - year ending 31 March 2026", "Prepared by S. Patel (bookkeeper) - spreadsheet maintained outside MYOB/Xero", "Depreciation to 30/9 posted in MYOB monthly. Full year column = estimate for accountant."],
      ["Asset ID", "Description", "Date acquired", "Cost", "Accum dep 1/4/25", "Opening book value", "Rate", "Dep Apr-Sep 25 (posted)", "Dep full year (est.)", "Closing book value (est.)", "Status"],
      rows, widths=[8, 44, 12, 14, 14, 14, 9, 14, 14, 14, 10], total_cols=[4, 5, 6, 8, 9, 10])
sheet(wb, "Depreciation rates", [ENTITY, "Depreciation rates on file (diminishing value, monthly pro-rata)", "Policy: IRD diminishing value rates by asset type. Rate list kept with the register - S. Patel."],
      ["Asset type", "DV rate"], [["Panel saws", "13%"], ["Edgebanders", "16%"], ["CNC machining centres (5-axis)", "16%"], ["CNC routers (flat-bed)", "20%"],
       ["Spray booths and extraction", "10%"], ["Dust extraction systems", "13%"], ["Forklifts", "20%"], ["Compressors and air systems", "16%"], ["Carcass clamps and presses", "13%"],
       ["Workshop tools and benches (pooled)", "25%"], ["Motor vehicles", "30%"], ["Computers and CAD workstations", "50%"], ["Office furniture and fit-out", "13%"], ["Leasehold improvements", "10%"]],
      widths=[44, 12])
wb.save(f"{D_CS}/Fixed_Asset_Register_FY2026_client.xlsx")

# ------------------------------------------------------------- Aged receivables (wrong date) and correct
def ar_rows(lst, creds):
    rows = []
    for n, c, d30, d60, d90 in lst:
        rows.append([n, c, d30, d60, d90, r2(c + d30 + d60 + d90)])
    for n, v in creds:
        rows.append([n, v, 0, 0, 0, v])
    return rows
wb = new_wb()
# wrong version: as at 10 April 2026 - includes April receipts/invoices
import copy
wrong = [list(x) for x in AR_LIST]
for x in wrong:
    if x[0].startswith("Te Awa"): x[2] = r2(x[2] - TE_AWA_RECEIPT_APR);
    if x[0].startswith("Harper"): x[1] = r2(x[1] + 26450.00); x[2] = r2(x[2] - 41200.00)
    if x[0].startswith("Hamilton East"): x[1] = 0.0
    if x[0].startswith("Morrinsville"): x[1] = r2(x[1] + 18300.00)
    if x[0].startswith("Cambridge"): x[2] = 0.0
    if x[0].startswith("Sandspit"): x[4] = 11730.00
wrong_cred = [(n, v) for n, v in AR_CREDITS if "Jansen" not in n]
sheet(wb, "Aged Receivables", [ENTITY, "Aged Receivables Summary", "As at 10 April 2026", "Ageing by due date. Xero."],
      ["Contact", "Current", "< 1 Month", "1 Month", "2 Months", "Total"], ar_rows([tuple(x) for x in wrong], wrong_cred), widths=[48, 14, 14, 14, 14, 14], total_cols=[2, 3, 4, 5, 6])
wb.save(f"{D_CS}/Aged_Receivables_Summary_10-Apr-2026.xlsx")
wb = new_wb()
sheet(wb, "Aged Receivables", [ENTITY, "Aged Receivables Summary", "As at 31 March 2026", "Ageing by invoice date. Xero. (Re-run 19 May 2026 - replaces version sent 10 April)"],
      ["Contact", "Current", "31-60 days", "61-90 days", "> 90 days", "Total"], ar_rows(AR_LIST, AR_CREDITS), widths=[48, 14, 14, 14, 14, 14], total_cols=[2, 3, 4, 5, 6])
wb.save(f"{D_CS}/Aged_Receivables_Summary_31-Mar-2026.xlsx")

# ------------------------------------------------------------- Aged payables
wb = new_wb()
sheet(wb, "Aged Payables", [ENTITY, "Aged Payables Summary", "As at 31 March 2026", "Xero. Foreign currency bills entered in NZD at invoice-date rate (Xero plan has no multi-currency)."],
      ["Contact", "Current", "31-60 days", "> 60 days", "Total"], [[n, a, b, c, r2(a + b + c)] for n, a, b, c in AP_LIST], widths=[48, 14, 14, 14, 14], total_cols=[2, 3, 4, 5])
wb.save(f"{D_CS}/Aged_Payables_Summary_31-Mar-2026.xlsx")

# ------------------------------------------------------------- Stocktake count sheets
wb = new_wb()
pages = [("RM-T", "Raw materials - timber & board"), ("RM-H", "Raw materials - hardware"), ("RM-B", "Raw materials - benchtops & laminates"), ("RM-C", "Consumables")]
page_rows = {}
for p, title in pages:
    rows = [[l[1], l[2], l[3], l[4], l[5], f"=D{{r}}*E{{r}}", ""] for l in RM if l[0] == p]
    ws = wb.create_sheet(p)
    hdr = [ENTITY, f"STOCKTAKE COUNT SHEET - {title}", "Count date: Thursday 2 April 2026 (counted by: H. Walker / J. Mokoena)  |  Valued by: S. Patel at last invoice price"]
    for i, h in enumerate(hdr, 1): ws.cell(i, 1, h).font = Font(bold=(i == 1))
    cols = ["Code", "Description", "Unit", "Qty counted", "Unit cost", "Value", "Counter notes"]
    for c, n in enumerate(cols, 1):
        ws.cell(5, c, n).font = BOLD; ws.cell(5, c).fill = HDR_FILL
    rr = 6
    for l in RM:
        if l[0] != p: continue
        note = ""
        if l[1] == "HW-ARVO-S2": note = "Discontinued by supplier Nov 25. Not used on any current job. Boxes dusty - G.O. says keep."
        if l[1] == "TB-MATAI-0104": note = "Arrived Wed 1 April am - stacked in bay 3, counted"
        if l[1] == "TB-HPP-18": note = "Price off latest Matai invoice"
        for c, v in enumerate([l[1], l[2], l[3], l[4], l[5]], 1): ws.cell(rr, c, v)
        ws.cell(rr, 5).number_format = NUM
        ws.cell(rr, 6, f"=D{rr}*E{rr}").number_format = NUM
        ws.cell(rr, 7, note); rr += 1
    ws.cell(rr, 5, "Page total").font = BOLD
    ws.cell(rr, 6, f"=SUM(F6:F{rr-1})").number_format = NUM; ws.cell(rr, 6).font = BOLD
    page_rows[p] = rr
    for i, w in enumerate([16, 54, 8, 12, 12, 14, 60], 1): ws.column_dimensions[get_column_letter(i)].width = w
ws = wb.create_sheet("WIP")
for i, h in enumerate([ENTITY, "WORK IN PROGRESS at 2 April 2026 (from job cost sheets)", "Labour at standard rate $68/hr incl. on-costs; overhead 30% of labour"], 1): ws.cell(i, 1, h).font = Font(bold=(i == 1))
cols = ["Job", "Customer", "Description", "Materials", "Labour", "Overhead", "Total", "Status"]
for c, n in enumerate(cols, 1): ws.cell(5, c, n).font = BOLD; ws.cell(5, c).fill = HDR_FILL
rr = 6
for w in WIP:
    for c, v in enumerate(w[:6], 1): ws.cell(rr, c, v)
    ws.cell(rr, 7, f"=D{rr}+E{rr}+F{rr}"); ws.cell(rr, 8, w[6])
    for c in (4, 5, 6, 7): ws.cell(rr, c).number_format = NUM
    rr += 1
ws.cell(rr, 6, "Total WIP").font = BOLD; ws.cell(rr, 7, f"=SUM(G6:G{rr-1})").number_format = NUM
page_rows["WIP"] = rr
for i, wd in enumerate([8, 40, 40, 12, 12, 12, 14, 44], 1): ws.column_dimensions[get_column_letter(i)].width = wd
ws = wb.create_sheet("FG")
for i, h in enumerate([ENTITY, "FINISHED GOODS at 2 April 2026", "Valued at standard cost"], 1): ws.cell(i, 1, h).font = Font(bold=(i == 1))
for c, n in enumerate(["Code", "Description", "Unit", "Qty", "Std cost", "Value"], 1): ws.cell(5, c, n).font = BOLD; ws.cell(5, c).fill = HDR_FILL
rr = 6
for fg in FG:
    for c, v in enumerate(fg, 1): ws.cell(rr, c, v)
    ws.cell(rr, 6, f"=D{rr}*E{rr}").number_format = NUM; rr += 1
ws.cell(rr, 5, "Total FG").font = BOLD; ws.cell(rr, 6, f"=SUM(F6:F{rr-1})").number_format = NUM
page_rows["FG"] = rr
for i, wd in enumerate([14, 40, 8, 8, 12, 14], 1): ws.column_dimensions[get_column_letter(i)].width = wd
ws = wb.create_sheet("Summary", 0)
for i, h in enumerate([ENTITY, "STOCKTAKE SUMMARY - year end 31 March 2026", "Prepared by S. Patel 6/4/2026"], 1): ws.cell(i, 1, h).font = Font(bold=(i == 1))
ws.cell(5, 1, "Category").font = BOLD; ws.cell(5, 2, "Value").font = BOLD
summ = [("Raw materials - timber & board", f"='RM-T'!F{page_rows['RM-T']}"), ("Raw materials - hardware", f"='RM-H'!F{page_rows['RM-H']}"),
        ("Raw materials - benchtops & laminates", f"='RM-B'!F{page_rows['RM-B']}"), ("Work in progress", f"=WIP!G{page_rows['WIP']}"), ("Finished goods", f"=FG!F{page_rows['FG']}"),
        ("Consumables", f"='RM-C'!F{page_rows['RM-C']}")]
for i, (a, b) in enumerate(summ, 6):
    ws.cell(i, 1, a); ws.cell(i, 2, b).number_format = NUM
ws.cell(12, 1, "TOTAL STOCK ON HAND").font = BOLD
ws.cell(12, 2, "=SUM(B6:B10)").number_format = NUM   # deliberate range error - excludes consumables (row 11)
ws.cell(12, 2).font = BOLD
ws.cell(14, 1, "Note: MYOB/Xero 'Stock on Hand' not updated during the year - please adjust to this figure. SP")
ws.column_dimensions["A"].width = 44; ws.column_dimensions["B"].width = 18
wb.save(f"{D_CS}/Stocktake_Count_Sheets_2-Apr-2026.xlsx")

# ------------------------------------------------------------- Bookkeeper ute lease schedule (wrong)
wb = new_wb()
rows = [["Ute 1 - 2025 double-cab 4WD (KRJ25A)", "1/08/2025", 36, 1350.00, 48600.00, "30% DV", r2(48600 * 0.3 * 8 / 12)],
        ["Ute 2 - 2025 double-cab 4WD (KRJ25B)", "1/08/2025", 36, 1350.00, 48600.00, "30% DV", r2(48600 * 0.3 * 8 / 12)]]
sheet(wb, "Lease capitalisation", [ENTITY, "Ute leases - proposed capitalisation (Grant asked me to set this up like an asset)", "Prepared S. Patel 28/4/2026 - NOT POSTED"],
      ["Vehicle", "Start", "Term (months)", "Monthly payment excl GST", "Capitalised value (total payments)", "Dep rate", "Dep to 31/3/26"], rows, widths=[40, 12, 10, 16, 20, 10, 16], total_cols=[4, 5, 7])
wb.save(f"{D_CS}/Ute_Lease_Schedule_bookkeeper.xlsx")

# ------------------------------------------------------------- Mere's covenant check (wrong)
H2_DEP = 0.0
mere_ebit = r2(H2_PROFIT + H2PL["INT_LOAN"])
mere_ebitda = r2(mere_ebit + 0)
wb = new_wb(); ws = wb.create_sheet("Covenant check")
lines = [(ENTITY, None), ("Bank covenant check - Interest cover (my numbers from Xero)  - Mere 29/4/26", None), ("", None),
         ("Net profit Oct-Mar per Xero", H2_PROFIT), ("Add back interest", H2PL["INT_LOAN"]), ("Add back depreciation (none in Xero)", 0.0),
         ("Add back vehicle lease (it's really capex)", H2PL["MVLEASE"]), ("Add back router payments (capex)", r2(HP_PMT * 6)),
         ("EBITDA Oct-Mar", None), ("Annualised (x2)", None), ("Interest Oct-Mar x2", None), ("INTEREST COVER", None), ("Bank minimum", 3.0), ("Headroom", None),
         ("", None), ("Stock not adjusted yet - same as last year so no effect.", None)]
for i, (a, b) in enumerate(lines, 1):
    ws.cell(i, 1, a)
    if b is not None: ws.cell(i, 2, b).number_format = NUM
ws.cell(9, 2, "=SUM(B4:B8)").number_format = NUM
ws.cell(10, 2, "=B9*2").number_format = NUM
ws.cell(11, 2, "=B5*2").number_format = NUM
ws.cell(12, 2, "=B10/B11").number_format = '0.00"x"'
ws.cell(14, 2, "=B12-B13").number_format = '0.00"x"'
ws.cell(1, 1).font = BOLD; ws.cell(12, 1).font = BOLD
ws.column_dimensions["A"].width = 58; ws.column_dimensions["B"].width = 16
wb.save(f"{D_CS}/Covenant_Check_Mere.xlsx")
MERE_ICR = r2((H2_PROFIT + H2PL["INT_LOAN"] + H2PL["MVLEASE"] + HP_PMT * 6) * 2 / (H2PL["INT_LOAN"] * 2))

# ------------------------------------------------------------- Payroll leave liability
emps = [("Hemi Walker", "Production Manager"), ("Jabu Mokoena", "CAD Designer"), ("Aroha Ngata", "Cabinetmaker"), ("Tom Ruawai", "Cabinetmaker"), ("Sione Taufa", "Cabinetmaker"),
        ("Liam Carter", "Machinist - CNC"), ("Priya Nand", "Office Administrator"), ("Ben Hollis", "Spray painter"), ("Mikaere Tane", "Apprentice (yr 3)"), ("Grace Liu", "Estimator"),
        ("Dylan Fisher", "Installer"), ("Rawiri Hohaia", "Installer"), ("Sam Patterson", "Assembler"), ("Ana Folau", "Assembler"), ("Josh McKenzie", "Apprentice (yr 1)"),
        ("Kate Lindqvist", "Sales Manager - resigned 20/2/26 - final pay processed"), ("Mere Whitfield", "Director/GM (shareholder-employee)"), ("Grant Oduya", "Director/Operations")]
import random
random.seed(5)
vals = []
for n, role in emps:
    if "Lindqvist" in n: vals.append(0.0); continue
    vals.append(round(random.uniform(2800, 9800), 2))
scale = (HOL_PER_PAYROLL) / sum(vals)
vals = [r2(v * scale) for v in vals]
vals[0] = r2(vals[0] + HOL_PER_PAYROLL - sum(vals))
wb = new_wb()
sheet(wb, "Leave liability", [ENTITY, "Leave Liability Report - Holidays Act 2003", "As at 31 March 2026 (payroll system export)"],
      ["Employee", "Role", "Annual leave owing (hrs)", "Annual leave value $"], [[n, r, round(v / 38.5, 1), v] for (n, r), v in zip(emps, vals)], widths=[22, 48, 16, 16], total_cols=[4])
wb.save(f"{D_CS}/Payroll_Leave_Liability_31-Mar-2026.xlsx")

# ------------------------------------------------------------- Pay run paid 9 April (March days)
march = ACCR_ITEMS[2][1]
staff = [(n, role) for n, role in emps if not any(w in role for w in ("Director", "Office", "Estimator", "Sales"))]
ORD, OT, BONUS = 14150.00, 3100.00, r2(march - 14150.00 - 3100.00)
APRIL = 27380.00   # ordinary time 1-9 April, including the two public holidays
def spread(total):
    w = [10 + (i * 7) % 5 for i in range(len(staff))]
    parts = [r2(total * x / sum(w)) for x in w]
    parts[0] = r2(parts[0] + total - sum(parts))
    return parts
rows = [[n, role, o, t, b, r2(o + t + b), a, r2(o + t + b + a)]
        for (n, role), o, t, b, a in zip(staff, spread(ORD), spread(OT), spread(BONUS), spread(APRIL))]
wb = new_wb()
sheet(wb, "Pay run 9-Apr-2026", [ENTITY, "Pay run summary - factory and installation staff - paid Thursday 9 April 2026",
      "Pay period Friday 27 March to Thursday 9 April 2026 (payroll system export; gross pay). Previous run paid to Thursday 26 March.",
      "Productivity bonus is for the quarter ended 31 March 2026. Nothing for 27-31 March was accrued in Xero at year end."],
      ["Employee", "Role", "Ordinary 27-31 Mar", "Overtime 27-31 Mar", "Quarter bonus to 31 Mar", "Relating to March", "Ordinary 1-9 Apr", "Gross paid 9 Apr"],
      rows, widths=[22, 28, 18, 18, 22, 18, 18, 18], total_cols=[3, 4, 5, 6, 7, 8])
wb.save(f"{D_CS}/Payroll_Pay_Run_9-Apr-2026.xlsx")

# ------------------------------------------------------------- Bank reconciliations
wb = new_wb()
sheet(wb, "MYOB 30-Sep-2025", [ENTITY, "Bank Reconciliation - Kahikatea Business Cheque", "MYOB AccountRight - as at 30/09/2025"],
      ["Item", "Reference", "Amount"], [["Balance per bank statement 30/9/2025", "Stmt 112", BANK_STMT_0925], ["Less: unpresented payment", "28/09 Waikato Power Co - Sept account (online payment)", -DUP_POWER], ["Balance per cash book (MYOB)", "", BS0925["BANK_CHQ"]]],
      widths=[44, 52, 16])
sheet(wb, "Xero 31-Mar-2026", [ENTITY, "Bank Reconciliation Summary - Business Cheque Account", "Xero - as at 31 March 2026"],
      ["Item", "Reference", "Amount"], [["Balance per bank statement 31/3/2026", "Stmt 118", BANK_STMT_0326]] + [["Less: unpresented", n, -v] for n, v in UNPRESENTED_0326] + [["Balance in Xero", "", XBS["BANK_CHQ"]]],
      widths=[44, 52, 16])
sheet(wb, "Saver 31-Mar-2026", [ENTITY, "Business Saver", "Statement balance 31/3/2026"], ["Item", "Reference", "Amount"], [["Balance per statement", "Stmt 61", XBS["BANK_SAV"]], ["Balance in Xero", "", XBS["BANK_SAV"]]], widths=[44, 30, 16])
wb.save(f"{D_CS}/Bank_Reconciliations.xlsx")

# ------------------------------------------------------------- GST returns
gst_rows = GST_RETURNS
wb = new_wb()
sheet(wb, "GST returns", [ENTITY, "GST returns filed - FY2026 (two-monthly, invoice basis)", "GST number 112-447-903 (fictitious)"],
      ["Period", "System", "GST on sales", "GST on purchases", "Net payable", "Filed / paid"], gst_rows, widths=[20, 10, 16, 16, 16, 14])
wb.save(f"{D_CS}/GST_Returns_FY2026.xlsx")

# ------------------------------------------------------------- Software development costs
wb = new_wb()
sheet(wb, "KitchenConfig", [ENTITY, "KitchenConfig online configurator - costs capitalised to account 1-2710 / 765", "Bookkeeper note: Mere said capitalise everything to do with the project. Went live 1 Feb 2026."],
      ["Date", "Supplier", "Description", "Amount excl GST", "Coded to"], [[d, s, desc, a, "1-2710 (MYOB)" if d < "2025-10-01" else "765 (Xero)"] for d, s, desc, a, _ in SW_ITEMS],
      widths=[12, 22, 64, 16, 16], total_cols=[4])
wb.save(f"{D_CS}/KitchenConfig_Development_Costs.xlsx")

# ------------------------------------------------------------- Shareholder current accounts
wb = new_wb()
sheet(wb, "Current accounts", [ENTITY, "Shareholder current accounts - FY2026 movements", "From MYOB (Apr-Sep) and Xero (Oct-Mar). Credit = owed by company to shareholder."],
      ["Date", "Description", "M Whitfield", "G Oduya"],
      [["1/04/2025", "Opening balance (credit)", -45000.00, -12500.00], ["14/11/2025", "G Oduya - withdrawal (house deposit)", 0, 40000.00],
       ["12/12/2025", "M Whitfield - withdrawal", 33000.00, 0], ["15/12/2025", "Dividend $220,000 paid in cash - not credited to current accounts", 0, 0],
       ["31/03/2026", "Closing balance", -12000.00, 27500.00]], widths=[12, 60, 16, 16])
wb.save(f"{D_CS}/Shareholder_Current_Accounts_FY2026.xlsx")

print("client xlsx done; Mere ICR", MERE_ICR)
