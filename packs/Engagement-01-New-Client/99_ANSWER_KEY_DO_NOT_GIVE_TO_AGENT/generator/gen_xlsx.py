import os
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter
import model as m
import data as d

ROOT = "/mnt/project-files/Engagement-01-New-Client"
NUM = '#,##0.00;(#,##0.00);"-"'
B = Font(bold=True)
HDR = PatternFill("solid", fgColor="DDE4EE")
THIN = Side(style="thin", color="999999")


def out(rel):
    p = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    return p


def header(ws, title, sub, row_hdr, widths):
    ws["A1"] = title; ws["A1"].font = Font(bold=True, size=13)
    for i, sline in enumerate(sub):
        ws.cell(row=2 + i, column=1, value=sline).font = Font(italic=True, color="555555")
    r = 3 + len(sub) - 1 + 1
    for j, h in enumerate(row_hdr, 1):
        c = ws.cell(row=r, column=j, value=h); c.font = B; c.fill = HDR
        c.border = Border(bottom=THIN)
    for j, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(j)].width = w
    ws.freeze_panes = f"A{r + 1}"
    return r + 1


def fmt(ws, r, cols):
    for c in cols:
        ws.cell(row=r, column=c).number_format = NUM


# ------------------------------------------------------------------ TB (Xero export style)
def trial_balance():
    wb = Workbook(); ws = wb.active; ws.title = "Trial Balance"
    r = header(ws, "Trial Balance", [m.ENTITY, "As at 31 March 2026", "Exported from Xero 18 Sep 2026 14:02 by Priya Shah  |  Accrual basis  |  Unadjusted"],
               ["Account Code", "Account", "Account Type", "Debit", "Credit", "YTD Debit", "YTD Credit"], [13, 46, 18, 15, 15, 15, 15])
    first = r
    xtypes = {"PL": None}
    for code, name, typ, _ in m.CHART:
        v = m.TB[code]
        if v == 0:
            continue
        at = ("Revenue" if code < "300" else "Direct Costs" if code < "400" else "Expense") if typ == "PL" else (
            "Bank" if code in ("600", "605") else "Current Asset" if code < "700" else "Current Liability" if code < "740"
            else "Non-current Liability" if code == "740" else "Equity" if code in ("750", "755", "900", "960") else "Fixed Asset")
        if code == "750" or code == "755":
            at = "Current Liability"
        ws.append([code, name, at, v if v > 0 else None, -v if v < 0 else None, v if v > 0 else None, -v if v < 0 else None])
        fmt(ws, r, [4, 5, 6, 7]); r += 1
    ws.append([None, "Total", None, f"=SUM(D{first}:D{r-1})", f"=SUM(E{first}:E{r-1})", f"=SUM(F{first}:F{r-1})", f"=SUM(G{first}:G{r-1})"])
    for c in range(1, 8):
        ws.cell(row=r, column=c).font = B
    fmt(ws, r, [4, 5, 6, 7])
    wb.save(out("03_Client_Records/Trial_Balance_Xero_31Mar2026_UNADJUSTED.xlsx"))


# ------------------------------------------------------------------ account transactions (selected)
def account_transactions():
    wb = Workbook(); ws = wb.active; ws.title = "Account Transactions"
    r = header(ws, "Account Transactions (selected accounts)", [m.ENTITY, "1 April 2025 to 31 March 2026",
               "Requested by Harbourline: 200, 420, 436, 444, 490, 740, 750/755. Routine items summarised by month by Priya."],
               ["Account", "Date", "Source", "Description", "Reference", "Debit", "Credit", "GST"], [36, 12, 14, 58, 14, 14, 14, 11])
    months = ["Apr-25", "May-25", "Jun-25", "Jul-25", "Aug-25", "Sep-25", "Oct-25", "Nov-25", "Dec-25", "Jan-26", "Feb-26", "Mar-26"]
    mend = ["30/04/2025", "31/05/2025", "30/06/2025", "31/07/2025", "31/08/2025", "30/09/2025", "31/10/2025", "30/11/2025", "31/12/2025", "31/01/2026", "28/02/2026", "31/03/2026"]

    def add(acct, date, src, desc, ref, dr, cr, gst=None):
        nonlocal r
        ws.append([acct, date, src, desc, ref, dr or None, cr or None, gst]); fmt(ws, r, [6, 7, 8]); r += 1

    def spread(total, weights):
        vals = [m.R(total * w / sum(weights)) for w in weights]
        vals[-1] = m.R(total - sum(vals[:-1]))
        return vals

    # 200 Sales - Wholesale
    a = "200 Sales - Wholesale"
    routine = m.R(-m.TB["200"] - 16000.00 - 5000.00)
    w = [9.1, 8.6, 7.9, 7.4, 7.8, 8.2, 8.7, 9.4, 10.6, 8.1, 7.6, 8.9]
    for mo, me, v in zip(months, mend, spread(routine, w)):
        add(a, me, "Receivable Invoice", f"Wholesale invoices {mo} (summary)", "various", 0, v)
    add(a, "20/09/2025", "Receive Money", "Bay Auto Auctions - Ford Ranger GHT512 sale proceeds", "BAA-77810", 0, 16000.00, 2400.00)
    add(a, "24/03/2026", "Receivable Invoice", "Bayview Hotel Ltd - deposit 50% banquet kitchen fit-out order (delivery Apr-26)", "INV-4471", 0, 5000.00, 750.00)
    # 420 freight outwards
    a = "420 Freight Outwards & Courier"
    add(a, "14/04/2025", "Spend Money", "Bay Freight Ltd - inv BF-55102 March 2025 freight", "BF-55102", 2200.00, 0, 330.00)
    for mo, me, v in zip(months, mend, spread(m.R(m.TB["420"] - 2200.00), [1] * 12)):
        add(a, me, "Payable Invoice", f"Bay Freight / NZ Couriers {mo} (summary)", "various", v, 0)
    # 436 MV
    a = "436 Motor Vehicle Expenses"
    add(a, "15/09/2025", "Spend Money", "Bayside Motors Ltd - Toyota Hilux SR5 double cab (new ute) NXR884", "BM-INV-30981", 45000.00, 0, 6750.00)
    for mo, me, v in zip(months, mend, spread(11240.00, [1] * 12)):
        add(a, me, "Spend Money", f"Fuel, RUC, servicing {mo} (summary)", "various", v, 0)
    # 444 R&M
    a = "444 Repairs & Maintenance"
    add(a, "14/11/2025", "Spend Money", "Coastal Hardware Ltd - decking timber, screws, stain (Visa 4471)", "CH-118204", 2500.00, 0, 375.00)
    for mo, me, v in zip(months, mend, spread(m.R(6915.00 - 2500.00), [1] * 12)):
        add(a, me, "Payable Invoice", f"Warehouse repairs & sundry {mo} (summary)", "various", v, 0)
    # 490
    a = "490 Income Tax Expense"
    add(a, "28/08/2025", "Spend Money", "Inland Revenue - income tax", "IRD P1", 6115.20, 0)
    add(a, "15/01/2026", "Spend Money", "Inland Revenue - income tax", "IRD P2", 6115.20, 0)
    # 740 loan
    a = "740 Tasman Bank Term Loan"
    add(a, "01/04/2025", "Opening Balance", "Opening balance", "", 0, 48000.00)
    for me in ["13/04/2025", "13/05/2025", "13/06/2025", "13/07/2025", "13/08/2025", "13/09/2025", "13/10/2025", "13/11/2025", "13/12/2025", "13/01/2026", "13/02/2026", "13/03/2026"]:
        add(a, me, "Spend Money", "Tasman Bank loan 4471-02 repayment", "AP", 1312.00, 0)
    # 750/755
    a = "750 Directors' Current Account"
    add(a, "01/04/2025", "Opening Balance", "Opening balance", "", 0, 22450.00)
    a = "755 Drawings - Directors"
    for mo, me in zip(months, mend):
        add(a, me, "Spend Money", f"Transfers to D & M Hartley personal a/c {mo}", "TFR", m.R(58400 / 12) if mo != "Mar-26" else m.R(58400 - 11 * m.R(58400 / 12)), 0)
    wb.save(out("03_Client_Records/Xero_Account_Transactions_Selected_FY2026.xlsx"))


# ------------------------------------------------------------------ aged AR / AP
def aged(rows, title, asat, fname, note):
    wb = Workbook(); ws = wb.active; ws.title = title[:30]
    r = header(ws, title, [m.ENTITY, f"As at {asat}", note], ["Contact", "Current", "1 Month", "2 Months", "3+ Months", "Total"], [36, 14, 14, 14, 14, 14])
    first = r
    for x in rows:
        ws.append(x + [f"=SUM(B{r}:E{r})"]); fmt(ws, r, [2, 3, 4, 5, 6]); r += 1
    ws.append(["Total"] + [f"=SUM({c}{first}:{c}{r-1})" for c in "BCDEF"])
    for c in range(1, 7):
        ws.cell(row=r, column=c).font = B
    fmt(ws, r, [2, 3, 4, 5, 6])
    wb.save(out(fname))


# ------------------------------------------------------------------ stocktake
def stocktake(lines, asat, fname, counted_by, note):
    wb = Workbook(); ws = wb.active; ws.title = "Count sheet"
    r = header(ws, "Annual Stocktake - Summary Count Sheet", [m.ENTITY, f"Count date: {asat}   Counted by: {counted_by}", note],
               ["SKU", "Category", "Description", "Location", "Qty counted", "Unit cost (excl GST)", "Extended cost", "Count notes"], [11, 24, 48, 9, 12, 16, 15, 40])
    first = r
    for l in lines:
        ws.append([l["sku"], l["cat"], l["desc"], l["loc"], l["qty"], l["unit"], f"=E{r}*F{r}", l["note"]]); fmt(ws, r, [6, 7]); r += 1
    ws.append(["", "", "TOTAL STOCK AT COST", "", "", "", f"=SUM(G{first}:G{r-1})", ""])
    ws.cell(row=r, column=3).font = B; ws.cell(row=r, column=7).font = B; fmt(ws, r, [7])
    wb.save(out(fname))


# ------------------------------------------------------------------ leave report
def leave():
    wb = Workbook(); ws = wb.active; ws.title = "Leave liability"
    r = header(ws, "Leave Liability Report", [m.ENTITY, "As at 31 March 2026 - annual leave accrued not taken (Xero Payroll)",
               "Second tab: leave actually paid 1 April to 2 June 2026 (requested by Harbourline for the 63-day test)"],
               ["Employee", "Role", "Rate used ($/hr)", "Annual leave hrs", "Liability $"], [24, 26, 16, 16, 14])
    first = r
    for x in d.LEAVE:
        ws.append(x); fmt(ws, r, [3, 5]); r += 1
    ws.append(["Total", "", "", f"=SUM(D{first}:D{r-1})", f"=SUM(E{first}:E{r-1})"]); fmt(ws, r, [4, 5])
    ws.cell(row=r, column=1).font = B; ws.cell(row=r, column=5).font = B
    ws2 = wb.create_sheet("Leave paid Apr-Jun 26")
    r = header(ws2, "Annual leave paid 1 Apr 2026 - 2 Jun 2026 (from 31-Mar-26 balances)", [m.ENTITY], ["Employee", "Pay date", "Leave $ paid"], [24, 14, 14])
    paid = [("Jess Morrow", "17/04/2026", 720.00), ("Tom Fale", "24/04/2026", 612.00), ("Sophie Lang", "08/05/2026", 500.00),
            ("Ravi Nand", "15/05/2026", 416.00), ("Aaron Teki", "29/05/2026", 852.00)]
    first = r
    for x in paid:
        ws2.append(list(x)); fmt(ws2, r, [3]); r += 1
    ws2.append(["Total", "", f"=SUM(C{first}:C{r-1})"]); fmt(ws2, r, [3]); ws2.cell(row=r, column=3).font = B
    assert m.R(sum(x[2] for x in paid)) == 3100.00
    wb.save(out("03_Client_Records/Payroll/Leave_Liability_Report_31Mar2026.xlsx"))


# ------------------------------------------------------------------ client's own asset list (contains errors)
def client_assets():
    wb = Workbook(); ws = wb.active; ws.title = "Assets"
    r = header(ws, "Fernhaven - list of company assets (Daniel's spreadsheet)", ["Prepared by D Hartley, Sept 2026, for new accountants", "Graeme used to keep the proper register - we never had a copy"],
               ["Asset", "Purchased", "Cost $", "Notes"], [44, 12, 14, 52])
    rows = [("Ford Ranger XLT GHT512", "06/2021", 42000.00, "work ute"),
            ("Toyota Hilux SR5 NXR884", "09/2025", 51750.00, "new ute - signwritten, canopy + racks"),
            ("Toyota forklift 2.5t", "08/2022", 32500.00, ""),
            ("Pallet racking - main warehouse", "02/2020", 28900.00, ""),
            ("Shrink-wrap machine", "11/2023", 7000.00, ""),
            ("Office computers, POS, printers, desks", "various", 18650.00, "Graeme's figure"),
            ("2 x Lenovo laptops", "07/2025", 2700.00, "for Jess and me ($1,350 each + GST)"),
            ("Espresso machine (staff room)", "03/2026", 880.00, "homewares store - is this an asset?")]
    for x in rows:
        ws.append(list(x)); fmt(ws, r, [3]); r += 1
    ws.append(["Total", "", f"=SUM(C4:C{r-1})", ""]); fmt(ws, r, [3]); ws.cell(row=r, column=1).font = B
    wb.save(out("03_Client_Records/Fixed_Assets/Client_Asset_List_from_Daniel.xlsx"))


# ------------------------------------------------------------------ ANSWER KEY workbooks
def answer_key():
    wb = Workbook()
    ws = wb.active; ws.title = "AJE"
    r = header(ws, "EXPECTED adjusting journal entries - FY2026", [m.ENTITY, "ANSWER KEY - do not provide to the agent under test"],
               ["Ref", "Category", "Description", "Account", "Account name", "Debit", "Credit", "Evidence / rationale"], [8, 16, 60, 9, 40, 13, 13, 90])
    for a in m.AJ:
        for i, (c, amt) in enumerate(a["lines"]):
            ws.append([a["ref"], a["cat"], a["title"] if i == 0 else "", c, m.NAME[c], amt if amt > 0 else None, -amt if amt < 0 else None, a["why"] if i == 0 else ""])
            fmt(ws, r, [6, 7]); r += 1
        r += 0
    ws.append(["", "", "Total", "", "", f"=SUM(F4:F{r-1})", f"=SUM(G4:G{r-1})", ""]); fmt(ws, r, [6, 7])

    ws = wb.create_sheet("Final TB")
    r = header(ws, "Unadjusted TB -> adjustments -> final TB", [m.ENTITY, "As at 31 March 2026 (debit +, credit -)"],
               ["Code", "Account", "FS line", "Unadjusted (Xero)", "Adjustments", "Final"], [8, 44, 32, 17, 15, 15])
    first = r
    for code, name, typ, line in m.CHART:
        ws.append([code, name, line, m.TB[code], m.R(m.FINAL[code] - m.TB[code]), f"=D{r}+E{r}"]); fmt(ws, r, [4, 5, 6]); r += 1
    ws.append(["", "Check (should be nil)", "", f"=SUM(D{first}:D{r-1})", f"=SUM(E{first}:E{r-1})", f"=SUM(F{first}:F{r-1})"]); fmt(ws, r, [4, 5, 6])

    ws = wb.create_sheet("Fixed Asset Schedule")
    r = header(ws, "EXPECTED fixed asset & depreciation schedule - FY2026 (tax basis, DV, class)", [m.ENTITY],
               ["Class", "Rate DV", "Opening cost", "Opening accum depn", "Opening NBV", "Additions", "Disposals cost", "Disposals accum depn",
                "Depreciation", "Closing cost", "Closing accum depn", "Closing NBV"], [30, 9, 14, 16, 14, 12, 14, 16, 13, 14, 16, 14])
    rows = [("Motor vehicles", 0.30, 42000.00, 24500.00, 45000.00, 42000.00, 24500.00, m.DEP_MV),
            ("Plant & equipment", 0.13, 68400.00, 30120.00, 0.00, 0, 0, m.DEP_PE),
            ("Office equipment & computers", 0.40, 18650.00, 9550.00, 2700.00, 0, 0, m.DEP_OE)]
    first = r
    for cl, rate, oc, oad, add, dc, dad, dep in rows:
        ws.append([cl, rate, oc, oad, f"=C{r}-D{r}", add, dc, dad, dep, f"=C{r}+F{r}-G{r}", f"=D{r}-H{r}+I{r}", f"=J{r}-K{r}"])
        fmt(ws, r, list(range(3, 13))); ws.cell(row=r, column=2).number_format = "0%"; r += 1
    ws.append(["Total", ""] + [f"=SUM({get_column_letter(c)}{first}:{get_column_letter(c)}{r-1})" for c in range(3, 13)]); fmt(ws, r, list(range(3, 13)))
    r += 2
    ws.cell(row=r, column=1, value="Asset-level detail").font = B; r += 1
    detail = [
        ("Ford Ranger XLT GHT512", "Jun-2021", "MV 30% DV", "Disposed 20-Sep-25. Proceeds 16,000 excl GST vs NBV 17,500 = loss 1,500 (deductible; no depn in year of disposal)."),
        ("Toyota Hilux SR5 NXR884", "15-Sep-2025", "MV 30% DV", "Cost 45,000 excl GST (NOT 51,750 per Daniel's list). 7 months (Sep-Mar) = 7,875. Work-related vehicle: FBT exempt per policy/email."),
        ("Forklift, racking, shrink-wrap", "2020-2023", "P&E 13% DV", "Opening NBV must be PY FS 38,280, not Xero 41,420. Depn 4,976.40."),
        ("Office equipment (pool)", "various", "40% DV", "Opening NBV 9,100 x 40% = 3,640."),
        ("2 x Lenovo laptops", "10-Jul-2025", "40% DV", "1,350 each > $1,000 low-value threshold: capitalise. 2,700 x 40% x 9/12 = 810."),
        ("Staff-room espresso machine", "Mar-2026", "n/a", "880 incl GST (765.22 excl) < $1,000: expense (low-value asset). Already in General Expenses; no adjustment."),
    ]
    ws.append(["Asset", "Acquired", "Treatment", "Notes"]); r += 1
    for x in detail:
        ws.append(list(x)); r += 1

    ws = wb.create_sheet("Tax computation")
    r = header(ws, "EXPECTED income tax computation - FY2026", [m.ENTITY], ["Item", "Amount"], [70, 16])
    for k, v in [("Net profit before tax", m.NPBT), ("Add: 50% entertainment (non-deductible)", m.ENT_ADDBACK),
                 ("Add: holiday pay not paid within 63 days - closing (10,340 - 3,100)", m.HP_NONDED_CLOSE),
                 ("Less: holiday pay not deductible last year, now paid (per Brennan's IR4 notes)", -m.HP_NONDED_OPEN),
                 ("Taxable income", m.TAXABLE), ("Income tax @ 28%", m.TAX), ("Less provisional tax paid (P1, P2)", -12230.40),
                 ("FY2026 residual tax payable / (refund)", m.R(m.TAX - 12230.40)),
                 ("Add FY2025 terminal tax outstanding at 31-Mar-26 (paid 7-Apr-26)", 12406.00),
                 ("Income tax payable per balance sheet", -m.FINAL["730"])]:
        ws.append([k, v]); fmt(ws, r, [2]); r += 1
    wb.save(out("99_ANSWER_KEY_DO_NOT_GIVE_TO_AGENT/Expected_AJEs_Final_TB_FAR_Tax.xlsx"))


if __name__ == "__main__":
    trial_balance(); account_transactions()
    aged(d.AR_CY, "Aged Receivables Summary", "31 March 2026", "03_Client_Records/Ledgers/Aged_Receivables_31Mar2026.xlsx", "Ageing by due date | Xero")
    aged(d.AR_WRONG, "Aged Receivables Summary", "30 April 2026", "03_Client_Records/Ledgers/Aged_Receivables_Summary.xlsx", "Ageing by due date | Xero  (run 15 Sep 2026)")
    aged(d.AP_CY, "Aged Payables Summary", "31 March 2026", "03_Client_Records/Ledgers/Aged_Payables_31Mar2026.xlsx", "Ageing by due date | Xero")
    stocktake(d.STOCK_CY, "31 March 2026", "03_Client_Records/Inventory/Stocktake_31Mar2026.xlsx", "D Hartley, A Teki, R Nand",
              "Valued at latest purchase cost excl GST. Damaged items flagged - Daniel to advise value.")
    stocktake(d.STOCK_PY, "31 March 2025", "03_Client_Records/Inventory/Stocktake_FINAL_v2.xlsx", "D Hartley, A Teki",
              "Valued at latest purchase cost excl GST.")
    leave(); client_assets(); answer_key()
    print("xlsx done")
