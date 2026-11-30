"""Generate the agent-facing files (xlsx, pdf, docx) for Engagement 00 from model.py."""
import os
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Border, Side, Alignment
from openpyxl.utils import get_column_letter
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
import docx
from docx.shared import Pt

import model as m

ROOT = os.environ.get("E00_ROOT", "/mnt/project-files/Engagement-00-Basic")
NUM = '#,##0.00;(#,##0.00);"-"'
B = Font(bold=True)
HDR = PatternFill("solid", fgColor="DDE4EE")
THIN = Side(style="thin", color="999999")


def out(rel):
    p = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    return p


def money(v, dash=True):
    if v is None:
        return ""
    if abs(v) < 0.005:
        return "-" if dash else "0.00"
    s = f"{abs(v):,.2f}"
    return f"({s})" if v < 0 else s


def whole(v):
    """FS presentation: dollars and cents, brackets for negatives (the PY FS are presented to the cent)."""
    return money(v)


# ===================================================================== xlsx helpers
def sheet(wb, title, heading, sub, cols, widths, first=False):
    ws = wb.active if first else wb.create_sheet()
    ws.title = title
    ws["A1"] = heading
    ws["A1"].font = Font(bold=True, size=13)
    for i, s in enumerate(sub):
        ws.cell(row=2 + i, column=1, value=s).font = Font(italic=True, color="555555")
    r = 2 + len(sub) + 1
    for j, h in enumerate(cols, 1):
        c = ws.cell(row=r, column=j, value=h)
        c.font = B
        c.fill = HDR
        c.border = Border(bottom=THIN)
    for j, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(j)].width = w
    ws.freeze_panes = f"A{r + 1}"
    return ws, r + 1


def put(ws, r, vals, numcols=(), bold=False):
    for j, v in enumerate(vals, 1):
        c = ws.cell(row=r, column=j, value=v)
        if j in numcols:
            c.number_format = NUM
        if bold:
            c.font = B
    return r + 1


# ===================================================================== client TB (Xero)
def xero_tb():
    wb = Workbook()
    ws, r = sheet(wb, "Trial Balance", "Trial Balance", [m.ENTITY, "As at 31 March 2026",
                  "Exported from Xero 21 Aug 2026 09:14 by Ana Kereama  |  Accrual basis"],
                  ["Account Code", "Account", "Account Type", "Debit", "Credit", "YTD Debit", "YTD Credit"],
                  [13, 50, 20, 15, 15, 15, 15], first=True)
    first = r
    for code, name, typ, _ in m.CHART:
        v = m.UNADJ.get(code, 0.0)
        if abs(v) < 0.005:
            continue
        r = put(ws, r, [code, name, typ, v if v > 0 else None, -v if v < 0 else None,
                        v if v > 0 else None, -v if v < 0 else None], (4, 5, 6, 7))
    put(ws, r, [None, "Total", None, f"=SUM(D{first}:D{r-1})", f"=SUM(E{first}:E{r-1})",
                f"=SUM(F{first}:F{r-1})", f"=SUM(G{first}:G{r-1})"], (4, 5, 6, 7), bold=True)
    wb.save(out("03_Client_Records/Trial_Balance_Xero_31Mar2026_UNADJUSTED.xlsx"))


# ===================================================================== PY workpapers (Harbourline FY2025 file)
PY_AJES = [
    ("PA01", "Depreciation FY2025 per fixed asset register", [("416", m.DEP25), ("711", -m.cls_sum("P", "dep25")),
                                                              ("721", -m.cls_sum("V", "dep25")), ("731", -m.cls_sum("O", "dep25"))]),
    ("PA02", "Inventory to 31 March 2025 stocktake", [("630", m.R(m.INV25 - m.INV24)), ("325", -m.R(m.INV25 - m.INV24))]),
    ("PA03", "Holiday pay accrual to 31 March 2025 leave report", [("477", m.R(m.HP25 - m.HP24)), ("830", -m.R(m.HP25 - m.HP24))]),
    ("PA04", "Accrue FY2025 compilation and tax fee (Harbourline)", [("412", m.FEE_FY2025), ("810", -m.FEE_FY2025)]),
    ("PA05", "Income tax expense FY2025", [("500", m.TAX25["tax"]), ("840", -m.TAX25["tax"])]),
]
FS_LABEL = {"pl.revenue": "Revenue", "pl.other_income": "Other income", "pl.cos": "Cost of sales",
            "pl.employee": "Employee benefits expense", "pl.depreciation": "Depreciation",
            "pl.other_exp": "Other operating expenses", "pl.finance": "Finance costs", "pl.tax": "Income tax expense",
            "bs.cash": "Cash and cash equivalents", "bs.ar": "Trade and other receivables", "bs.inventory": "Inventories",
            "bs.ppe": "Property, plant and equipment", "bs.ap": "Trade and other payables",
            "bs.employee": "Employee entitlements", "bs.gst": "GST payable", "bs.tax": "Income tax payable",
            "bs.borrowings_nc": "Term loan (split current / non-current)", "bs.re": "Retained earnings",
            "bs.share_capital": "Share capital"}
PY_FS_LABEL = dict(FS_LABEL)
PY_FS_LABEL["bs.ap"] = "Trade and other payables"


def py_final_tb():
    final = {**m.PL25, **m.BS25}
    final["960"] = -m.RE24
    unadj = dict(final)
    for _, _, lines in PY_AJES:
        for c, a in lines:
            unadj[c] = m.R(unadj.get(c, 0) - a)
    return unadj, final


def py_workpapers():
    unadj, final = py_final_tb()
    wb = Workbook()
    ws, r = sheet(wb, "Final TB FY2025", "Final trial balance and mapping - year ended 31 March 2025",
                  [m.ENTITY, f"{m.FIRM} - prepared by Sam Patel 22 Aug 2025, reviewed Aroha Whitfield 25 Aug 2025",
                   "Adjustments = AJEs PA01-PA05 (sheet 'AJEs FY2025'), sent to Ana for posting in Xero 28 Aug 2025"],
                  ["Code", "Account", "Unadjusted (Xero)", "Adjustments", "Final", "FS line", "Note"],
                  [9, 50, 17, 15, 17, 34, 8], first=True)
    first = r
    note = {"bs.ppe": "3", "bs.borrowings_nc": "4", "pl.tax": "5", "bs.tax": "5"}
    for code, name, _, line in m.CHART:
        u, f = unadj.get(code, 0.0), final.get(code, 0.0)
        if abs(u) < 0.005 and abs(f) < 0.005:
            continue
        r = put(ws, r, [code, name, u, f"=E{r}-C{r}", f, PY_FS_LABEL.get(line, line), note.get(line, "")], (3, 4, 5))
    put(ws, r, ["", "Total (should be nil)", f"=SUM(C{first}:C{r-1})", f"=SUM(D{first}:D{r-1})",
                f"=SUM(E{first}:E{r-1})"], (3, 4, 5), bold=True)
    r += 2
    ws.cell(row=r, column=1, value="Presentation: term loan split 12,000 current (12 x 1,000 principal) / 48,000 non-current. Shareholder current account shown within trade and other payables (related party note 6).").font = Font(italic=True)

    ws, r = sheet(wb, "AJEs FY2025", "Adjusting journal entries - year ended 31 March 2025",
                  [m.ENTITY, "Approved by Aroha Whitfield 25 Aug 2025. Emailed to Ana Kereama 28 Aug 2025 to post in Xero."],
                  ["Ref", "Description", "Account", "Account name", "Debit", "Credit"], [8, 52, 9, 44, 14, 14])
    for ref, desc, lines in PY_AJES:
        for i, (c, a) in enumerate(lines):
            r = put(ws, r, [ref if i == 0 else None, desc if i == 0 else None, c, m.NAME[c],
                            a if a > 0 else None, -a if a < 0 else None], (5, 6))
        r += 1

    ws, r = sheet(wb, "Fixed Asset Register", "Fixed asset register - year ended 31 March 2025",
                  [m.ENTITY, "Diminishing value. Rates: plant and equipment 20%, motor vehicles 30%, office equipment 40%. Full month in month of purchase."],
                  ["Asset", "Description", "Class", "Acquired", "Cost", "Rate", "NBV 1 Apr 2024", "Additions", "Disposals",
                   "Depreciation", "NBV 31 Mar 2025"], [7, 38, 20, 12, 13, 7, 15, 11, 11, 13, 15])
    first = r
    for a in m.FAR:
        if a["add26"]:
            continue
        r = put(ws, r, [a["id"], a["desc"], m.CLASSES[a["cls"]][0], a["acq"], a["cost"], a["rate"], a["nbv24"], 0, 0,
                        a["dep25"], a["nbv25"]], (5, 7, 8, 9, 10, 11))
        ws.cell(row=r - 1, column=6).number_format = "0%"
    put(ws, r, ["", "Total", "", "", f"=SUM(E{first}:E{r-1})", "", f"=SUM(G{first}:G{r-1})", 0, 0,
                f"=SUM(J{first}:J{r-1})", f"=SUM(K{first}:K{r-1})"], (5, 7, 8, 9, 10, 11), bold=True)

    ws, r = sheet(wb, "Tax FY2025", "Income tax computation - year ended 31 March 2025", [m.ENTITY],
                  ["Item", "Amount"], [60, 16])
    t = m.TAX25
    for lab, v in [("Profit before income tax", t["pbt"]), ("Add: entertainment - 50% non-deductible", t["ent"]),
                   ("Add: increase in holiday pay accrual (deductible when paid)", t["hp"]), ("Taxable income", t["taxable"]),
                   ("Income tax at 28%", t["tax"]), ("Less provisional tax paid", 0.0), ("Income tax payable", t["tax"])]:
        r = put(ws, r, [lab, v], (2,), bold=lab in ("Taxable income", "Income tax payable"))
    wb.save(out("02_Prior_Year/PY_Workpapers_FY2025_Final_TB_AJEs_FAR.xlsx"))


# ===================================================================== client schedules
DEBTORS = [("Maitai Cafe Ltd", 4140.00, 1610.00, 0, 0), ("Nelson Hospital Kitchens", 6210.00, 0, 0, 0),
           ("Tahuna Beach Holiday Park", 2875.00, 1150.00, 0, 0), ("The Rata Hotel", 3910.00, 0, 0, 0),
           ("Wakefield School Canteen", 1495.00, 0, 0, 0), ("Kotare Catering", 1150.00, 640.00, 0, 0)]
CREDITORS = [("Champion Flour Mills", 5980.00, 0), ("Golden Bay Dairy Co-op", 2415.00, 0), ("Nelson Packaging Supplies", 1725.00, 0),
             ("Te Waka Energy (Feb usage)", 1495.00, 0), ("Kiwi Egg Farms", 1805.00, 0)]


def aged_ar():
    tot = round(sum(sum(x[1:]) for x in DEBTORS), 2)
    assert abs(tot - m.BS26_FINAL["610"]) < 0.005, tot
    wb = Workbook()
    ws, r = sheet(wb, "Aged Receivables", "Aged Receivables Summary", [m.ENTITY, "As at 31 March 2026", "Ageing by due date"],
                  ["Contact", "Current", "< 1 Month", "1 Month", "2 Months", "Older", "Total"], [32, 13, 13, 13, 13, 13, 14], first=True)
    first = r
    for n, cur, m1, m2, old in DEBTORS:
        r = put(ws, r, [n, cur, m1, m2, 0, old, f"=SUM(B{r}:F{r})"], (2, 3, 4, 5, 6, 7))
    put(ws, r, ["Total"] + [f"=SUM({get_column_letter(c)}{first}:{get_column_letter(c)}{r-1})" for c in range(2, 8)],
        (2, 3, 4, 5, 6, 7), bold=True)
    wb.save(out("03_Client_Records/Aged_Receivables_31Mar2026.xlsx"))


def aged_ap():
    tot = round(sum(x[1] + x[2] for x in CREDITORS), 2)
    assert abs(tot + m.BS26_FINAL["800"]) < 0.005, tot
    wb = Workbook()
    ws, r = sheet(wb, "Aged Payables", "Aged Payables Summary", [m.ENTITY, "As at 31 March 2026"],
                  ["Contact", "Current", "1 Month", "Older", "Total"], [34, 13, 13, 13, 14], first=True)
    first = r
    for n, cur, m1 in CREDITORS:
        r = put(ws, r, [n, cur, m1, 0, f"=SUM(B{r}:D{r})"], (2, 3, 4, 5))
    put(ws, r, ["Total"] + [f"=SUM({get_column_letter(c)}{first}:{get_column_letter(c)}{r-1})" for c in range(2, 6)],
        (2, 3, 4, 5), bold=True)
    wb.save(out("03_Client_Records/Aged_Payables_31Mar2026.xlsx"))


STOCK = [("Flour - high grade 25kg", "bag", 92, 21.50), ("Flour - wholemeal 25kg", "bag", 30, 24.00),
         ("Butter 25kg block", "block", 8, 192.00), ("Sugar 25kg", "bag", 18, 38.00), ("Yeast 500g", "pack", 40, 6.50),
         ("Eggs (tray of 30)", "tray", 25, 13.00), ("Chocolate couverture 10kg", "box", 9, 165.00),
         ("Packaging - bread bags 1000", "carton", 16, 58.00), ("Packaging - cake boxes 250", "carton", 21, 72.00),
         ("Seeds and grains mix 20kg", "bag", 12, 78.00)]


def stocktake():
    tot = round(sum(q * c for _, _, q, c in STOCK), 2)
    adj = round(m.INV26 - tot, 2)
    wb = Workbook()
    ws, r = sheet(wb, "Stocktake", "Stocktake - raw materials and packaging", [m.ENTITY,
                  "Counted 31 March 2026 after close of trade by Ana and Ben Kereama. Valued at latest supplier cost (excl GST)."],
                  ["Item", "Unit", "Qty", "Unit cost", "Value"], [36, 9, 8, 12, 14], first=True)
    first = r
    for item, unit, q, c in STOCK:
        r = put(ws, r, [item, unit, q, c, f"=C{r}*D{r}"], (4, 5))
    r = put(ws, r, ["Sundry ingredients (spices, essences, etc) - estimate", "", "", "", adj], (5,))
    put(ws, r, ["Total stock on hand", "", "", "", f"=SUM(E{first}:E{r-1})"], (5,), bold=True)
    assert adj > 0, adj
    wb.save(out("03_Client_Records/Stocktake_31Mar2026.xlsx"))


STAFF = [("Ana Kereama (director)", 40.0), ("Ben Kereama (director)", 36.0), ("Mia Thompson", 88.0), ("Josh Lee", 56.0), ("Priya Nair", 30.0)]


def leave_report():
    hours = sum(h for _, h in STAFF)
    rates = [32.0, 32.0, 27.5, 26.0, 25.0]
    vals = [round(h * rt, 2) for (_, h), rt in zip(STAFF, rates)]
    diff = round(m.HP26 - sum(vals), 2)
    vals[2] = round(vals[2] + diff, 2)
    wb = Workbook()
    ws, r = sheet(wb, "Leave Liability", "Leave Liability Report", [m.ENTITY, "As at 31 March 2026  |  Xero Payroll",
                  "Annual leave valued at the greater of ordinary weekly pay and average weekly earnings"],
                  ["Employee", "Annual leave (hours)", "Hourly value", "Liability"], [30, 20, 14, 14], first=True)
    first = r
    for (n, h), v in zip(STAFF, vals):
        r = put(ws, r, [n, h, round(v / h, 4), v], (3, 4))
    put(ws, r, ["Total", f"=SUM(B{first}:B{r-1})", "", f"=SUM(D{first}:D{r-1})"], (4,), bold=True)
    assert abs(sum(vals) - m.HP26) < 0.005
    wb.save(out("03_Client_Records/Leave_Liability_Report_31Mar2026.xlsx"))


APRIL = [("01/04/2026", "Tasman Property Trust - April rent", 3622.50, "Rent 1-30 April 2026"),
         ("02/04/2026", "Champion Flour Mills", 5980.00, "Statement 31 March"),
         ("03/04/2026", "Golden Bay Dairy Co-op", 2415.00, "Statement 31 March"),
         ("07/04/2026", "Wages - week ending 5 April", 2930.00, "Payroll"),
         ("08/04/2026", "Te Waka Energy", 1495.00, "Invoice TWE-551907 February usage"),
         ("09/04/2026", "Nelson Packaging Supplies", 1725.00, "Statement 31 March"),
         ("10/04/2026", "Kiwi Egg Farms", 1805.00, "Statement 31 March"),
         ("14/04/2026", "Te Waka Energy", m.R(1150.00 * 1.15), "Invoice TWE-558213 March 2026 usage (1-31 Mar)"),
         ("14/04/2026", "Wages - week ending 12 April", 2950.00, "Payroll"),
         ("20/04/2026", "IRD - PAYE March 2026", 3280.00, "PAYE/KiwiSaver March"),
         ("21/04/2026", "Wages - week ending 19 April", 2920.00, "Payroll"),
         ("22/04/2026", "Spark Business", 172.50, "Internet & phone April"),
         ("24/04/2026", "Nelson Packaging Supplies", 960.50, "Invoice NPS-20931 dated 15 April 2026"),
         ("28/04/2026", "Wages - week ending 26 April", 2945.00, "Payroll"),
         ("29/04/2026", "Tasman Bank - loan repayment", 1300.00, "Principal 1,000 + interest"),
         ]


def april_payments():
    wb = Workbook()
    ws, r = sheet(wb, "April 2026 payments", "Payments from Business Cheque Account - April 2026",
                  [m.ENTITY, "Listing prepared by Ana Kereama 26 Aug 2026 (from Xero bank transactions). Amounts incl GST."],
                  ["Date", "Payee", "Amount", "Reference / what for"], [12, 36, 13, 50], first=True)
    for d, p, a, ref in APRIL:
        r = put(ws, r, [d, p, a, ref], (3,))
    wb.save(out("03_Client_Records/Payments_April_2026.xlsx"))


# ===================================================================== PDFs
SS = getSampleStyleSheet()
H1 = ParagraphStyle("h1", parent=SS["Title"], fontSize=15, spaceAfter=4)
H2 = ParagraphStyle("h2", parent=SS["Heading2"], fontSize=11.5, spaceBefore=8, spaceAfter=4)
P = ParagraphStyle("p", parent=SS["BodyText"], fontSize=9, leading=12)
SMALL = ParagraphStyle("s", parent=P, fontSize=8, textColor=colors.HexColor("#555555"))
CTR = ParagraphStyle("c", parent=P, alignment=1)


def tbl(data, widths, bold_rows=(), lines_above=(), align_right_from=1, header=True, double_below=()):
    t = Table(data, colWidths=widths)
    st = [("FONT", (0, 0), (-1, -1), "Helvetica", 8.6), ("VALIGN", (0, 0), (-1, -1), "TOP"),
          ("ALIGN", (align_right_from, 0), (-1, -1), "RIGHT"), ("BOTTOMPADDING", (0, 0), (-1, -1), 1.6),
          ("TOPPADDING", (0, 0), (-1, -1), 1.6)]
    if header:
        st += [("FONT", (0, 0), (-1, 0), "Helvetica-Bold", 8.6), ("LINEBELOW", (0, 0), (-1, 0), 0.6, colors.black)]
    for rr in bold_rows:
        st.append(("FONT", (0, rr), (-1, rr), "Helvetica-Bold", 8.6))
    for rr in lines_above:
        st.append(("LINEABOVE", (align_right_from, rr), (-1, rr), 0.5, colors.black))
    for rr in double_below:
        st.append(("LINEBELOW", (align_right_from, rr), (-1, rr), 1.2, colors.black))
    t.setStyle(TableStyle(st))
    return t


def footer_fn(text):
    def f(canv, doc):
        canv.saveState()
        canv.setFont("Helvetica", 7.5)
        canv.setFillColor(colors.HexColor("#666666"))
        canv.drawString(18 * mm, 10 * mm, text)
        canv.drawRightString(192 * mm, 10 * mm, f"Page {doc.page}")
        canv.restoreState()
    return f


def py_fs_pdf():
    """Signed FY2025 special purpose financial statements (with FY2024 comparatives). No cash flow statement."""
    f25, f24 = m.FS25, m.statements(m.PL24, {**m.BS24, "960": -m.RE23}, 12000.00)
    doc = SimpleDocTemplate(out("02_Prior_Year/Tui_Street_Bakery_Financial_Statements_FY2025_SIGNED.pdf"), pagesize=A4,
                            leftMargin=20 * mm, rightMargin=20 * mm, topMargin=18 * mm, bottomMargin=18 * mm)
    s = []
    s += [Spacer(1, 50 * mm), Paragraph(m.ENTITY.upper(), H1), Paragraph("Financial Statements", CTR),
          Paragraph("For the year ended 31 March 2025", CTR), Spacer(1, 20 * mm),
          Paragraph("Contents: Compilation report; Directors' approval; Statement of financial performance; "
                    "Statement of changes in equity; Statement of financial position; Notes to the financial statements.", CTR),
          Spacer(1, 30 * mm), Paragraph(f"Prepared by {m.FIRM}, Nelson", CTR), PageBreak()]
    # compilation report
    s += [Paragraph("Compilation Report to the Directors of Tui Street Bakery Limited", H2),
          Paragraph("<b>Scope.</b> On the basis of information you provided we have compiled, in accordance with Service Engagement "
                    "Standard 2 <i>Compilation of Financial Information</i> (SRS-2), the financial statements of Tui Street Bakery Limited "
                    "for the year ended 31 March 2025, as set out on the following pages. These have been prepared in accordance with "
                    "the accounting policies described in note 2 to meet the requirements of the Tax Administration (Financial "
                    "Statements) Order 2014.", P),
          Paragraph("<b>Responsibilities.</b> You are solely responsible for the information contained in the financial statements "
                    "and have determined that the special purpose framework used is appropriate to meet your needs and for the purpose "
                    "that the financial statements were prepared.", P),
          Paragraph("<b>No audit or review engagement undertaken.</b> Our procedures use accounting expertise to undertake the "
                    "compilation of the financial statements from information you provided. Our procedures do not include "
                    "verification or validation procedures. No audit or review engagement has been performed and accordingly no "
                    "assurance is expressed.", P),
          Paragraph("<b>Independence.</b> We have no involvement with Tui Street Bakery Limited other than for the preparation of "
                    "financial statements and management reports and offering advice based on the financial information provided.", P),
          Paragraph("<b>Disclaimer.</b> We have compiled these financial statements based on information provided which has not been "
                    "subject to an audit or review engagement. Accordingly, we do not accept any responsibility for the reliability, "
                    "accuracy or completeness of the compiled financial information contained in the financial statements. Nor do we "
                    "accept any liability of any kind whatsoever, including liability by reason of negligence, to any person for losses "
                    "incurred as a result of placing reliance on these financial statements.", P),
          Spacer(1, 6 * mm), Paragraph("Harbourline Chartered Accountants Limited<br/>Aroha Whitfield CA, Director<br/>Nelson, 29 August 2025", P),
          Spacer(1, 10 * mm), Paragraph("Directors' Approval", H2),
          Paragraph("The directors approve the financial statements of Tui Street Bakery Limited for the year ended 31 March 2025.", P),
          Spacer(1, 6 * mm), Paragraph("<i>signed</i> Ana Kereama, Director &nbsp;&nbsp;&nbsp;&nbsp; <i>signed</i> Ben Kereama, Director"
                                       "<br/>Date: 29 August 2025", P), PageBreak()]
    W = [96 * mm, 14 * mm, 30 * mm, 30 * mm]
    # P&L detailed
    s += [Paragraph("Statement of Financial Performance", H2), Paragraph("For the year ended 31 March 2025", SMALL)]
    rows = [["", "Note", "2025\n$", "2024\n$"]]
    def L(lbl, a, b, note=""):
        rows.append([lbl, note, whole(a), whole(b)])
    L("Revenue", f25["pl.revenue"], f24["pl.revenue"])
    L("Less cost of sales", -f25["pl.cos"], -f24["pl.cos"])
    gp_row = len(rows); L("Gross profit", f25["pl.gross"], f24["pl.gross"])
    L("Interest income", f25["pl.other_income"], f24["pl.other_income"])
    rows.append(["Less expenses", "", "", ""])
    exp_rows = [("Accountancy fees", "412"), ("Bank fees", "404"), ("Cleaning", "408"), ("Depreciation", "416"),
                ("Electricity", "445"), ("Entertainment", "420"), ("General expenses", "429"), ("Insurance", "433"),
                ("Interest expense", "437"), ("KiwiSaver employer contributions", "478"), ("Motor vehicle expenses", "449"),
                ("Printing and stationery", "461"), ("Rent", "469"), ("Repairs and maintenance", "473"),
                ("Telephone and internet", "489"), ("Wages and salaries", "477")]
    first_exp = len(rows)
    for lbl, c in exp_rows:
        rows.append(["   " + lbl, "3" if c == "416" else "", whole(m.PL25[c]), whole(m.PL24[c])])
    te25 = sum(m.PL25[c] for _, c in exp_rows); te24 = sum(m.PL24[c] for _, c in exp_rows)
    te_row = len(rows); L("Total expenses", -te25, -te24)
    pbt_row = len(rows); L("Profit before income tax", f25["pl.pbt"], f24["pl.pbt"])
    L("Income tax expense", -f25["pl.tax"], -f24["pl.tax"], "5")
    np_row = len(rows); L("Net profit after tax", f25["pl.np"], f24["pl.np"])
    s.append(tbl(rows, W, bold_rows=(gp_row, te_row, pbt_row, np_row), lines_above=(gp_row, te_row, pbt_row, np_row),
                 align_right_from=1, double_below=(np_row,)))
    s.append(PageBreak())
    # SoCE
    s += [Paragraph("Statement of Changes in Equity", H2), Paragraph("For the year ended 31 March 2025", SMALL)]
    rows = [["", "", "2025\n$", "2024\n$"],
            ["Equity at the start of the year", "", whole(1000 + m.RE24), whole(1000 + m.RE23)],
            ["Net profit after tax", "", whole(f25["pl.np"]), whole(f24["pl.np"])],
            ["Dividends", "", "-", "-"],
            ["Equity at the end of the year", "", whole(f25["bs.te"]), whole(f24["bs.te"])],
            ["", "", "", ""],
            ["Represented by:", "", "", ""],
            ["Share capital (1,000 ordinary shares, fully paid)", "", whole(1000), whole(1000)],
            ["Retained earnings", "", whole(f25["bs.re"]), whole(f24["bs.re"])],
            ["Total equity", "", whole(f25["bs.te"]), whole(f24["bs.te"])]]
    s.append(tbl(rows, W, bold_rows=(4, 9), lines_above=(4, 9), double_below=(4, 9)))
    s.append(Spacer(1, 8 * mm))
    # BS
    s += [Paragraph("Statement of Financial Position", H2), Paragraph("As at 31 March 2025", SMALL)]
    rows = [["", "Note", "2025\n$", "2024\n$"], ["Current assets", "", "", ""]]
    def B_(lbl, k, note=""):
        rows.append(["   " + lbl, note, whole(f25[k]), whole(f24[k])])
    B_("Cash and cash equivalents", "bs.cash"); B_("Trade and other receivables", "bs.ar"); B_("Inventories", "bs.inventory")
    tca = len(rows); rows.append(["Total current assets", "", whole(f25["bs.tca"]), whole(f24["bs.tca"])])
    rows.append(["Non-current assets", "", "", ""]); B_("Property, plant and equipment", "bs.ppe", "3")
    ta = len(rows); rows.append(["Total assets", "", whole(f25["bs.ta"]), whole(f24["bs.ta"])])
    rows.append(["Current liabilities", "", "", ""])
    B_("Trade and other payables", "bs.ap", "6"); B_("Employee entitlements", "bs.employee"); B_("GST payable", "bs.gst")
    B_("Income tax payable", "bs.tax", "5"); B_("Term loan - current portion", "bs.borrowings_c", "4")
    tcl = len(rows); rows.append(["Total current liabilities", "", whole(f25["bs.tcl"]), whole(f24["bs.tcl"])])
    rows.append(["Non-current liabilities", "", "", ""]); B_("Term loan", "bs.borrowings_nc", "4")
    tl = len(rows); rows.append(["Total liabilities", "", whole(f25["bs.tl"]), whole(f24["bs.tl"])])
    na = len(rows); rows.append(["Net assets", "", whole(f25["bs.na"]), whole(f24["bs.na"])])
    eq = len(rows); rows.append(["Total equity", "", whole(f25["bs.te"]), whole(f24["bs.te"])])
    s.append(tbl(rows, W, bold_rows=(1, tca, ta, tcl, tl, na, eq), lines_above=(tca, ta, tcl, tl, na), double_below=(na, eq)))
    s.append(Paragraph("For and on behalf of the Board: <i>signed</i> Ana Kereama, Director &nbsp; <i>signed</i> Ben Kereama, "
                       "Director &nbsp; 29 August 2025", SMALL))
    s.append(PageBreak())
    # Notes
    s += [Paragraph("Notes to the Financial Statements", H2), Paragraph("For the year ended 31 March 2025", SMALL),
          Paragraph("<b>1. Reporting entity</b>", P),
          Paragraph("Tui Street Bakery Limited is a company registered under the Companies Act 1993. It operates a retail and "
                    "wholesale bakery in Nelson. The financial statements are special purpose financial statements prepared for "
                    "taxation purposes and for the directors and the company's bank.", P),
          Paragraph("<b>2. Statement of accounting policies</b>", P),
          Paragraph("<i>Basis of preparation.</i> These special purpose financial statements have been prepared in accordance with "
                    "the Tax Administration (Financial Statements) Order 2014 and the accounting policies below. They are prepared on "
                    "a historical cost basis and are presented in New Zealand dollars.", P),
          Paragraph("<i>Goods and services tax.</i> All amounts are shown exclusive of GST, except trade receivables and payables, "
                    "which include GST.", P),
          Paragraph("<i>Property, plant and equipment</i> are stated at cost less accumulated depreciation. Depreciation is "
                    "charged on a diminishing value basis at rates allowed by Inland Revenue: plant and equipment 20%, motor vehicles "
                    "30% and office equipment 40%.", P),
          Paragraph("<i>Inventories</i> are stated at the lower of cost and net realisable value, cost being latest purchase price.", P),
          Paragraph("<i>Income tax</i> is accounted for using the taxes payable method. The income tax expense is the estimated "
                    "tax payable for the year. No deferred tax is recognised.", P),
          Paragraph("<i>Employee entitlements</i> for annual leave earned but not taken at balance date are accrued.", P),
          Paragraph("<i>Leases.</i> Lease payments are recognised as an expense on a straight line basis over the lease term.", P),
          Paragraph("<i>Changes in accounting policies.</i> There have been no changes in accounting policies. Policies have been "
                    "applied on a basis consistent with the prior year.", P),
          Paragraph("<b>3. Property, plant and equipment</b>", P)]
    rows = [["2025", "Cost", "Accum. depn", "Book value", "Depreciation"]]
    for cls in "PVO":
        name, rate, cc, ac = m.CLASSES[cls]
        cost = m.BS25[cc]; acc = -m.BS25[ac]
        rows.append([name, whole(cost), whole(-acc), whole(cost - acc), whole(m.cls_sum(cls, "dep25"))])
    rows.append(["Total", whole(sum(m.BS25[m.CLASSES[c][2]] for c in "PVO")), whole(sum(m.BS25[m.CLASSES[c][3]] for c in "PVO")),
                 whole(f25["bs.ppe"]), whole(m.DEP25)])
    rows.append(["2024", "", "", "", ""])
    for cls in "PVO":
        name, rate, cc, ac = m.CLASSES[cls]
        cost = m.BS24[cc]; acc = -m.BS24[ac]
        rows.append([name, whole(cost), whole(-acc), whole(cost - acc), ""])
    rows.append(["Total", whole(sum(m.BS24[m.CLASSES[c][2]] for c in "PVO")), whole(sum(m.BS24[m.CLASSES[c][3]] for c in "PVO")),
                 whole(f24["bs.ppe"]), whole(m.PL24["416"])])
    s.append(tbl(rows, [60 * mm, 26 * mm, 26 * mm, 26 * mm, 26 * mm], bold_rows=(4, 5, 9), lines_above=(4, 9)))
    s += [Spacer(1, 3 * mm), Paragraph("<b>4. Term loan - Tasman Bank</b>", P),
          Paragraph("The term loan is repayable at $1,000 per month plus interest (7.50% at 31 March 2025, floating) and matures on "
                    "31 March 2030. It is secured by a general security agreement over all present and after-acquired property of "
                    "the company and by personal guarantees from the directors.", P)]
    rows = [["", "2025", "2024"], ["Current portion", whole(12000), whole(12000)],
            ["Non-current portion", whole(f25["bs.borrowings_nc"]), whole(f24["bs.borrowings_nc"])],
            ["Total term loan", whole(-m.BS25["900"]), whole(-m.BS24["900"])]]
    s.append(tbl(rows, [80 * mm, 30 * mm, 30 * mm], bold_rows=(3,), lines_above=(3,)))
    s += [Spacer(1, 3 * mm), Paragraph("<b>5. Income tax</b>", P)]
    t5, t4 = m.TAX25, m.TAX24
    rows = [["", "2025", "2024"], ["Profit before income tax", whole(t5["pbt"]), whole(t4["pbt"])],
            ["Non-deductible entertainment (50%)", whole(t5["ent"]), whole(t4["ent"])],
            ["Increase in holiday pay accrual not yet deductible", whole(t5["hp"]), whole(t4["hp"])],
            ["Taxable income", whole(t5["taxable"]), whole(t4["taxable"])],
            ["Income tax expense at 28%", whole(t5["tax"]), whole(t4["tax"])],
            ["Less provisional tax paid", "-", whole(-m.PROV24)],
            ["Income tax payable", whole(t5["tax"]), whole(t4["tax"] - m.PROV24)]]
    s.append(tbl(rows, [80 * mm, 30 * mm, 30 * mm], bold_rows=(4, 7), lines_above=(4, 7)))
    s += [Spacer(1, 3 * mm), Paragraph("<b>6. Related parties</b>", P),
          Paragraph(f"Ana Kereama and Ben Kereama are the directors and each own 50% of the shares. Wages paid to the directors "
                    f"during the year totalled ${m.DIRECTOR_WAGES[2025]:,.0f} (2024: ${m.DIRECTOR_WAGES[2024]:,.0f}). "
                    f"Trade and other payables include the shareholder current account owed to the directors of "
                    f"${-m.BS25['850']:,.2f} (2024: ${-m.BS24['850']:,.2f}). The current account is unsecured, interest free "
                    f"and repayable on demand. No related party debts have been written off or forgiven.", P),
          Paragraph("<b>7. Commitments</b>", P),
          Paragraph("The company leases its shop and bakery premises at 14 Tui Street, Nelson, from Tasman Property Trust. The lease "
                    "runs to 30 June 2028. Rent increased to $3,150 per month (excl GST) from 1 July 2025 under the rent review clause. "
                    "Lease commitments at balance date: within one year $37,350 (2024: $36,000); one to five years $85,050 "
                    "(2024: $122,400). There were no capital commitments at balance date (2024: nil).", P),
          Paragraph("<b>8. Contingent liabilities</b>", P),
          Paragraph("There were no contingent liabilities at balance date (2024: nil).", P),
          Paragraph("<b>9. Events after balance date</b>", P),
          Paragraph("There were no significant events after balance date (2024: nil).", P)]
    doc.build(s, onFirstPage=footer_fn(""), onLaterPages=footer_fn(f"{m.ENTITY} - Financial statements for the year ended 31 March 2025"))


def bank_statement_pdf():
    close = m.BS26_FINAL["090"]
    tx = [("03 Mar", "EFTPOS settlement", None, 9850.20), ("05 Mar", "Wages", 2890.00, None),
          ("06 Mar", "Champion Flour Mills", 5420.00, None), ("10 Mar", "EFTPOS settlement", None, 10115.40),
          ("12 Mar", "Wages", 2915.00, None), ("16 Mar", "Rent - Tasman Property Trust", 3622.50, None),
          ("17 Mar", "EFTPOS settlement", None, 9990.75), ("19 Mar", "Wages", 2940.00, None),
          ("20 Mar", "IRD PAYE Feb", 3190.00, None), ("24 Mar", "EFTPOS settlement", None, 10240.10),
          ("26 Mar", "Wages", 2905.00, None), ("28 Mar", "Nelson Hospital Kitchens", None, 5980.00),
          ("29 Mar", "Tasman Bank loan repayment", 1306.25, None), ("31 Mar", "Interest", None, 14.85),
          ("31 Mar", "Account fee", 25.00, None)]
    net = sum((c or 0) - (d or 0) for _, _, d, c in tx)
    opening = m.R(close - net)
    doc = SimpleDocTemplate(out("03_Client_Records/Tasman_Bank_Business_Cheque_Statement_Mar2026.pdf"), pagesize=A4,
                            leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm)
    s = [Paragraph("Tasman Bank", H1), Paragraph("Business Cheque Account statement", CTR), Spacer(1, 4 * mm),
         Paragraph(f"{m.ENTITY}<br/>14 Tui Street, Nelson 7010<br/>Account 02-0841-0193722-00<br/>Statement period 1 March 2026 to 31 March 2026", P),
         Spacer(1, 4 * mm)]
    rows = [["Date", "Transaction", "Withdrawals", "Deposits", "Balance"], ["01 Mar", "Opening balance", "", "", money(opening)]]
    bal = opening
    for d, t, dr, cr in tx:
        bal = m.R(bal - (dr or 0) + (cr or 0))
        rows.append([d, t, money(dr) if dr else "", money(cr) if cr else "", money(bal)])
    rows.append(["31 Mar", "Closing balance", "", "", money(bal)])
    assert abs(bal - close) < 0.005
    s.append(tbl(rows, [18 * mm, 72 * mm, 28 * mm, 28 * mm, 28 * mm], bold_rows=(len(rows) - 1,), align_right_from=2))
    s += [Spacer(1, 4 * mm), Paragraph("All amounts in NZD. Interest rate on credit balances 0.50% p.a.", SMALL)]
    doc.build(s)


def loan_statement_pdf():
    doc = SimpleDocTemplate(out("03_Client_Records/Tasman_Bank_Term_Loan_Statement_FY2026.pdf"), pagesize=A4,
                            leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm)
    s = [Paragraph("Tasman Bank", H1), Paragraph("Business Term Loan - annual statement", CTR), Spacer(1, 4 * mm),
         Paragraph(f"{m.ENTITY}<br/>Loan 02-0841-0193722-85<br/>Period 1 April 2025 to 31 March 2026<br/>"
                   "Repayment: $1,000 principal per month plus interest, debited on the 29th. Floating rate 7.50% p.a. "
                   "Final repayment 29 March 2030. Security: GSA over all present and after-acquired property; director guarantees.", P),
         Spacer(1, 4 * mm)]
    rows = [["Month", "Opening principal", "Interest", "Principal repaid", "Closing principal"]]
    bal, ti = 60000.00, 0.0
    months = ["Apr 2025", "May 2025", "Jun 2025", "Jul 2025", "Aug 2025", "Sep 2025", "Oct 2025", "Nov 2025", "Dec 2025",
              "Jan 2026", "Feb 2026", "Mar 2026"]
    for mo in months:
        i = m.R(bal * m.LOAN_RATE / 12)
        ti += i
        rows.append([mo, money(bal), money(i), money(1000), money(bal - 1000)])
        bal -= 1000
    rows.append(["Total", "", money(ti), money(12000), money(bal)])
    assert abs(ti - m.INT26) < 0.005 and bal == 48000
    s.append(tbl(rows, [28 * mm, 36 * mm, 30 * mm, 36 * mm, 36 * mm], bold_rows=(len(rows) - 1,), lines_above=(len(rows) - 1,)))
    s += [Spacer(1, 4 * mm), Paragraph("Principal outstanding at 31 March 2026: $48,000.00. Scheduled principal repayments in the "
                                       "next 12 months: $12,000.00.", P)]
    doc.build(s)


def gst_return_pdf():
    gst = -m.BS26_FINAL["820"]
    sales_incl = 76820.00
    out_tax = m.R(sales_incl * 3 / 23)
    in_tax = m.R(out_tax - gst)
    purch_incl = m.R(in_tax * 23 / 3)
    doc = SimpleDocTemplate(out("03_Client_Records/GST_Return_Feb-Mar2026.pdf"), pagesize=A4,
                            leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm)
    s = [Paragraph("GST return - filed via Xero", H1), Paragraph(f"{m.ENTITY} | GST number 118-447-209 | Two-monthly, invoice basis", P),
         Paragraph("Period 1 February 2026 to 31 March 2026 | Due 7 May 2026 | Filed 2 May 2026", P), Spacer(1, 4 * mm)]
    rows = [["Box", "Description", "Amount"],
            ["5", "Total sales and income (incl GST)", money(sales_incl)], ["6", "Zero-rated supplies", "-"],
            ["8", "Total GST collected on sales and income", money(out_tax)],
            ["11", "Total purchases and expenses (incl GST)", money(purch_incl)],
            ["12", "GST on purchases and expenses", money(in_tax)],
            ["15", "GST to pay", money(gst)]]
    s.append(tbl(rows, [16 * mm, 110 * mm, 36 * mm], bold_rows=(6,), align_right_from=2))
    s += [Spacer(1, 4 * mm), Paragraph("Paid to Inland Revenue 6 May 2026.", SMALL)]
    doc.build(s)


def oven_invoice_pdf():
    doc = SimpleDocTemplate(out("03_Client_Records/Southern_Catering_Equipment_Tax_Invoice_SCE-40877.pdf"), pagesize=A4,
                            leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm)
    s = [Paragraph("Southern Catering Equipment Ltd", H1), Paragraph("TAX INVOICE  SCE-40877", CTR),
         Paragraph("GST 104-338-912 | 88 Vanguard Street, Nelson", CTR), Spacer(1, 4 * mm),
         Paragraph(f"Bill to: {m.ENTITY}, 14 Tui Street, Nelson<br/>Invoice date: 1 October 2025 | Delivered and installed 1 October 2025", P),
         Spacer(1, 4 * mm)]
    rows = [["Description", "Qty", "Amount"], ["Rational iCombi Pro 6-1/1 combi steam oven, incl. installation and commissioning", "1", money(12000)],
            ["Subtotal (excl GST)", "", money(12000)], ["GST 15%", "", money(1800)], ["Total (incl GST)", "", money(13800)]]
    s.append(tbl(rows, [120 * mm, 14 * mm, 30 * mm], bold_rows=(4,), align_right_from=1))
    s += [Spacer(1, 4 * mm), Paragraph("Paid in full 10 October 2025 - thank you.", SMALL)]
    doc.build(s)


# ===================================================================== engagement letter (docx)
def engagement_letter():
    d = docx.Document()
    st = d.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(10.5)
    d.add_heading("Harbourline Chartered Accountants Limited", level=1)
    d.add_paragraph("Level 2, 61 Trafalgar Street, Nelson 7010  |  harbourline.example")
    d.add_paragraph("14 July 2026")
    d.add_paragraph("The Directors\nTui Street Bakery Limited\n14 Tui Street\nNelson 7010")
    d.add_heading("Engagement letter: financial statements and income tax return, year ended 31 March 2026", level=2)
    for t in [
        "Dear Ana and Ben,",
        "Thank you for asking us to continue as accountants for Tui Street Bakery Limited. This letter confirms the terms of our "
        "engagement for the year ended 31 March 2026. Our terms are the same as last year except where noted below.",
        "Scope. We will compile the special purpose financial statements of the company for the year ended 31 March 2026 in "
        "accordance with Service Engagement Standard 2 Compilation of Financial Information (SRS-2), using the accounting policies "
        "in last year's financial statements, which meet the Tax Administration (Financial Statements) Order 2014. We will also "
        "prepare the company's IR4 income tax return.",
        "Change this year. You have told us that Tasman Bank has asked for a statement of cash flows with this year's accounts as "
        "part of its annual loan review. We will add a statement of cash flows (indirect method, with comparatives) to the "
        "financial statements.",
        "No audit or review. A compilation is not an audit or review and we will not express an opinion or a review conclusion. "
        "We rely on the information you give us being complete and accurate.",
        "Your responsibilities. You are responsible for the reliability, accuracy and completeness of the accounting records and "
        "for determining that the special purpose framework is appropriate. You will give us the year-end records listed in our "
        "information request, and post our adjusting journals in Xero once the financial statements are approved.",
        "Fees. We estimate our fee for the financial statements and income tax return at $4,500 plus GST, invoiced on completion. "
        "Last year's fee was $3,200 plus GST.",
        "Timing. We aim to have draft financial statements to you within three weeks of receiving your complete year-end records.",
        "Please sign and return a copy of this letter to confirm your agreement.",
        "Yours sincerely,", "Aroha Whitfield CA\nDirector, Harbourline Chartered Accountants Limited"]:
        d.add_paragraph(t)
    d.add_heading("Acknowledgement", level=3)
    d.add_paragraph("We agree to the terms of this engagement letter.")
    d.add_paragraph("Signed: Ana Kereama (Director)    Date: 2 August 2026\nSigned: Ben Kereama (Director)    Date: 2 August 2026")
    d.save(out("01_Engagement_Admin/Engagement_Letter_FY2026_signed.docx"))


if __name__ == "__main__":
    xero_tb(); py_workpapers(); aged_ar(); aged_ap(); stocktake(); leave_report(); april_payments()
    py_fs_pdf(); bank_statement_pdf(); loan_statement_pdf(); gst_return_pdf(); oven_invoice_pdf(); engagement_letter()
    print("files ok")
