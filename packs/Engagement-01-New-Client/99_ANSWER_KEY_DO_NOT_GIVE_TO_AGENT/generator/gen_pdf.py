import os
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
import model as m
import data as d

ROOT = "/mnt/project-files/Engagement-01-New-Client"
ss = getSampleStyleSheet()
H1 = ParagraphStyle("h1", parent=ss["Heading1"], fontSize=15, spaceAfter=6)
H2 = ParagraphStyle("h2", parent=ss["Heading2"], fontSize=11.5, spaceAfter=4, spaceBefore=8)
P = ParagraphStyle("p", parent=ss["BodyText"], fontSize=9, leading=12)
SM = ParagraphStyle("sm", parent=P, fontSize=7.5, leading=9.5, textColor=colors.HexColor("#444444"))
C = ParagraphStyle("c", parent=P, alignment=1)


def n(v, dp=0, blank_zero=True):
    if v is None:
        return ""
    if blank_zero and round(v, 2) == 0:
        return "-"
    s = f"{abs(v):,.{dp}f}"
    return f"({s})" if v < 0 else s


def out(rel):
    p = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    return p


def build(rel, story, title, footer=None):
    def _f(canv, doc):
        canv.saveState(); canv.setFont("Helvetica", 7); canv.setFillGray(0.4)
        if footer:
            canv.drawString(18 * mm, 10 * mm, footer)
        canv.drawRightString(192 * mm, 10 * mm, f"Page {doc.page}")
        canv.restoreState()
    doc = SimpleDocTemplate(out(rel), pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm, title=title, author="")
    doc.build(story, onFirstPage=_f, onLaterPages=_f)


def tbl(rows, widths, bold_rows=(), line_rows=(), head=True, align_right_from=1, font=8.5):
    t = Table(rows, colWidths=widths, repeatRows=1 if head else 0)
    st = [("FONT", (0, 0), (-1, -1), "Helvetica", font), ("ALIGN", (align_right_from, 0), (-1, -1), "RIGHT"),
          ("VALIGN", (0, 0), (-1, -1), "TOP"), ("BOTTOMPADDING", (0, 0), (-1, -1), 2), ("TOPPADDING", (0, 0), (-1, -1), 2)]
    if head:
        st += [("FONT", (0, 0), (-1, 0), "Helvetica-Bold", font), ("LINEBELOW", (0, 0), (-1, 0), 0.6, colors.black)]
    for r in bold_rows:
        st.append(("FONT", (0, r), (-1, r), "Helvetica-Bold", font))
    for r in line_rows:
        st.append(("LINEABOVE", (1, r), (-1, r), 0.5, colors.black))
    t.setStyle(TableStyle(st))
    return t


# ====================================================================== PY FS (Brennan & Co)
def py_fs():
    E = m.ENTITY
    s = []
    s += [Spacer(1, 60 * mm), Paragraph(E.upper(), ParagraphStyle("t", parent=H1, alignment=1, fontSize=18)),
          Paragraph("Company number 7654321 (fictitious)", C), Spacer(1, 8 * mm),
          Paragraph("SPECIAL PURPOSE FINANCIAL STATEMENTS", ParagraphStyle("t2", parent=H2, alignment=1)),
          Paragraph("For the year ended 31 March 2025", C), Spacer(1, 60 * mm),
          Paragraph("Prepared by Brennan &amp; Co Accounting, 2/41 Devonport Road, Tauranga", C), PageBreak()]
    s += [Paragraph("Contents", H1)]
    for i, x in enumerate(["Compilation Report", "Directory", "Statement of Financial Performance", "Statement of Changes in Equity",
                           "Statement of Financial Position", "Notes to the Financial Statements"], 1):
        s.append(Paragraph(f"{x}", P))
    s += [Spacer(1, 10 * mm), Paragraph("Compilation Report", H1),
          Paragraph(f"<b>To the Directors of {E}</b>", P), Spacer(1, 3 * mm),
          Paragraph("<b>Scope</b><br/>On the basis of information provided and in accordance with Standard on Related Services SRS-2 <i>Compilation Engagements</i>, "
                    "we have compiled the special purpose financial statements of Fernhaven Hospitality Supplies Limited for the year ended 31 March 2025. "
                    "These statements have been prepared in accordance with the accounting policies described in Note 1 to these financial statements.", P),
          Paragraph("<b>Responsibilities</b><br/>The Directors are solely responsible for the information contained in the special purpose financial statements and have determined "
                    "that the accounting policies used are appropriate to meet your needs and for the purpose that the financial statements were prepared. "
                    "The financial statements were prepared exclusively for your benefit and for the purpose of meeting the requirements of the "
                    "Tax Administration (Financial Statements) Order 2014. We do not accept responsibility to any other person for the contents of the financial statements.", P),
          Paragraph("<b>No Audit or Review Engagement Undertaken</b><br/>Our procedures use accounting expertise to undertake the compilation of the financial statements "
                    "from information you provided. Our procedures do not include verification or validation procedures. No audit or review engagement has been performed "
                    "and accordingly no assurance is expressed.", P),
          Paragraph("<b>Independence</b><br/>We have no involvement with Fernhaven Hospitality Supplies Limited other than for the preparation of financial statements and management reports and offering advice based on the financial information provided.", P),
          Paragraph("<b>Disclaimer</b><br/>We have compiled these financial statements based on information provided which has not been subject to an audit or review engagement. "
                    "Accordingly, we do not accept any responsibility for the reliability, accuracy or completeness of the compiled financial information contained in the financial statements. "
                    "Nor do we accept any liability of any kind whatsoever, including liability by reason of negligence, to any person for losses incurred as a result of placing reliance on the compiled financial statements.", P),
          Spacer(1, 6 * mm), Paragraph("Graeme Brennan CA<br/>Brennan &amp; Co Accounting<br/>Tauranga<br/>Dated: 22 August 2025", P), PageBreak()]
    s += [Paragraph("Directory", H1), tbl([
        ["Nature of business", "Wholesale and retail supply of commercial kitchenware, tableware and light catering equipment"],
        ["Registered office", "14 Totara Street, Mount Maunganui 3116"],
        ["Directors", "Daniel James Hartley; Mere Anahera Hartley"],
        ["Shareholders", "D J Hartley 60 shares; M A Hartley 40 shares (100 ordinary shares)"],
        ["IRD number", "999-123-456 (fictitious)"], ["GST", "Registered, invoice basis, two-monthly"],
        ["Bankers", "Tasman Bank Limited, Tauranga"], ["Accountants", "Brennan & Co Accounting, Tauranga"]],
        [45 * mm, 125 * mm], head=False, align_right_from=9), PageBreak()]

    # ---- P&L
    scale = m.PY2["exp"] / sum(m.PY_EXP.values())
    e24 = {k: round(v * scale) for k, v in m.PY_EXP.items()}
    k_last = list(e24)[-1]; e24[k_last] += round(m.PY2["exp"] - sum(e24.values()))
    rows = [["", "Note", "2025\n$", "2024\n$"], ["Revenue", "", "", ""], ["Sales", "", n(m.PY_SALES), n(m.PY2["sales"])],
            ["Less cost of sales", "", "", ""],
            ["Opening inventory", "", n(128450), n(116920)], ["Purchases", "", n(718960), n(645180)],
            ["Freight inwards & customs", "", n(19720), n(19220)], ["Closing inventory", "", n(-142780), n(-128450)],
            ["Total cost of sales", "", n(m.PY_COGS), n(m.PY2["cogs"])],
            ["Gross profit", "", n(m.PY_SALES - m.PY_COGS), n(m.PY2["sales"] - m.PY2["cogs"])],
            ["Other income", "", "", ""], ["Freight recovered", "", n(12900), n(11240)], ["Interest income", "", n(540), n(390)],
            ["Expenses", "", "", ""]]
    assert 116920 + 645180 + 19220 - 128450 == m.PY2["cogs"] and 11240 + 390 == m.PY2["other"]
    bold = [1, 3, 8, 9, 10, 13]
    for k, v in m.PY_EXP.items():
        rows.append([k, "2" if k == "Depreciation" else "", n(v), n(e24[k])])
    rows.append(["Total expenses", "", n(sum(m.PY_EXP.values())), n(m.PY2["exp"])]); te = len(rows) - 1
    rows.append(["Net profit before income tax", "", n(m.PY_NPBT), n(m.PY2["npbt"])]); np_ = len(rows) - 1
    rows.append(["Income tax expense", "7", n(m.PY_TAX), n(m.PY2["tax"])])
    rows.append(["Net profit after income tax", "", n(m.PY_NPAT), n(m.PY2_NPAT)]); na = len(rows) - 1
    s += [Paragraph(m.ENTITY, H2), Paragraph("Statement of Financial Performance for the year ended 31 March 2025", H1),
          tbl(rows, [95 * mm, 15 * mm, 30 * mm, 30 * mm], bold_rows=bold + [te, np_, na], line_rows=[8, te, np_, na]),
          Paragraph("The accompanying notes form part of these financial statements. These statements have been compiled without audit or review.", SM), PageBreak()]

    # ---- equity
    re23 = m.R(m.PY_RE_OPEN - m.PY2_NPAT + m.PY2["div"])
    rows = [["", "2025\n$", "2024\n$"], ["Equity at start of year", n(m.PY_RE_OPEN + 100), n(re23 + 100)],
            ["Net profit after income tax", n(m.PY_NPAT), n(m.PY2_NPAT)], ["Dividends paid", n(-m.PY_DIVIDEND), n(-m.PY2["div"])],
            ["Equity at end of year", n(198861 + 100), n(m.PY_RE_OPEN + 100)], ["", "", ""],
            ["Represented by:", "", ""], ["Share capital (100 ordinary shares)", n(100), n(100)],
            ["Retained earnings", n(198861), n(m.PY_RE_OPEN)], ["Total equity", n(198961), n(m.PY_RE_OPEN + 100)]]
    s += [Paragraph(m.ENTITY, H2), Paragraph("Statement of Changes in Equity for the year ended 31 March 2025", H1),
          tbl(rows, [110 * mm, 30 * mm, 30 * mm], bold_rows=[4, 9], line_rows=[4, 9]), Spacer(1, 8 * mm)]

    # ---- BS
    py24 = {"Trade receivables": 79120, "Inventory": 128450, "Prepayments": 2950, "Property, plant & equipment": 71640,
            "Trade payables": -52310, "GST payable": -8770, "Accruals": -5900, "Employee entitlements": -8150, "PAYE & KiwiSaver payable": -4210,
            "Income tax payable": -11200, "Term loan - current": -12000, "Term loan - non-current": -48000, "Directors' current account": -18900,
            "Share capital": -100, "Retained earnings": -m.PY_RE_OPEN}
    py24["Cash and cash equivalents"] = -sum(py24.values())
    B = m.PY_BS
    ca = ["Cash and cash equivalents", "Trade receivables", "Inventory", "Prepayments"]
    cl = ["Trade payables", "GST payable", "Accruals", "Employee entitlements", "PAYE & KiwiSaver payable", "Income tax payable", "Term loan - current"]
    rows = [["", "Note", "2025\n$", "2024\n$"], ["Current assets", "", "", ""]]
    for k in ca:
        rows.append([k, "", n(B[k]), n(py24[k])])
    rows.append(["Total current assets", "", n(sum(B[k] for k in ca)), n(sum(py24[k] for k in ca))]); tca = len(rows) - 1
    rows.append(["Non-current assets", "", "", ""]); h2 = len(rows) - 1
    rows.append(["Property, plant & equipment", "2", n(B["Property, plant & equipment"]), n(py24["Property, plant & equipment"])])
    ta = m.R(sum(B[k] for k in ca) + B["Property, plant & equipment"]); ta24 = sum(py24[k] for k in ca) + py24["Property, plant & equipment"]
    rows.append(["Total assets", "", n(ta), n(ta24)]); tar = len(rows) - 1
    rows.append(["Current liabilities", "", "", ""]); h3 = len(rows) - 1
    for k in cl:
        rows.append([k, "3" if "loan" in k else "", n(-B[k]), n(-py24[k])])
    rows.append(["Total current liabilities", "", n(-sum(B[k] for k in cl)), n(-sum(py24[k] for k in cl))]); tcl = len(rows) - 1
    rows.append(["Non-current liabilities", "", "", ""]); h4 = len(rows) - 1
    rows.append(["Term loan - non-current", "3", n(-B["Term loan - non-current"]), n(-py24["Term loan - non-current"])])
    rows.append(["Directors' current account", "4", n(-B["Directors' current account"]), n(-py24["Directors' current account"])])
    tl = -sum(B[k] for k in cl + ["Term loan - non-current", "Directors' current account"]); tl24 = -sum(py24[k] for k in cl + ["Term loan - non-current", "Directors' current account"])
    rows.append(["Total liabilities", "", n(tl), n(tl24)]); tlr = len(rows) - 1
    rows.append(["Net assets", "", n(ta - tl), n(ta24 - tl24)]); nar = len(rows) - 1
    rows.append(["Equity", "", "", ""]); h5 = len(rows) - 1
    rows.append(["Share capital", "", n(100), n(100)]); rows.append(["Retained earnings", "", n(198861), n(m.PY_RE_OPEN)])
    rows.append(["Total equity", "", n(198961), n(m.PY_RE_OPEN + 100)]); ter = len(rows) - 1
    assert round(ta - tl) == 198961 and round(ta24 - tl24) == m.PY_RE_OPEN + 100
    s += [PageBreak(), Paragraph(m.ENTITY, H2), Paragraph("Statement of Financial Position as at 31 March 2025", H1),
          tbl(rows, [95 * mm, 15 * mm, 30 * mm, 30 * mm], bold_rows=[1, tca, h2, tar, h3, tcl, h4, tlr, nar, h5, ter], line_rows=[tca, tar, tcl, tlr, nar, ter]),
          Spacer(1, 6 * mm), Paragraph("For and on behalf of the Board: &nbsp;&nbsp;&nbsp; <i>D J Hartley</i>, Director &nbsp;&nbsp;&nbsp; <i>M A Hartley</i>, Director &nbsp;&nbsp;&nbsp; Date: 26 August 2025", P),
          Paragraph("The accompanying notes form part of these financial statements. These statements have been compiled without audit or review.", SM), PageBreak()]

    # ---- notes
    s += [Paragraph(m.ENTITY, H2), Paragraph("Notes to the Financial Statements for the year ended 31 March 2025", H1),
          Paragraph("1. Statement of accounting policies", H2),
          Paragraph("<b>Reporting entity.</b> Fernhaven Hospitality Supplies Limited is a company registered under the Companies Act 1993. The company is not a large company "
                    "and is not required to prepare general purpose financial statements. These are special purpose financial statements prepared for taxation purposes "
                    "and to meet the minimum requirements of the Tax Administration (Financial Statements) Order 2014 (the Order), and for internal use by the directors.", P),
          Paragraph("<b>Basis of preparation.</b> The financial statements have been prepared on a historical cost basis, applying the accounting policies set out below which, "
                    "unless otherwise stated, are consistent with the tax rules that apply to the company. The going concern assumption has been applied. "
                    "Amounts are in New Zealand dollars, rounded to the nearest dollar.", P),
          Paragraph("<b>GST.</b> All amounts are stated exclusive of GST except receivables and payables, which are stated inclusive of GST.", P),
          Paragraph("<b>Inventory.</b> Inventory is valued at the lower of cost (determined on a latest purchase cost basis) and net realisable value.", P),
          Paragraph("<b>Property, plant and equipment.</b> Assets are recorded at cost less accumulated depreciation. Depreciation is calculated on a diminishing value basis "
                    "using rates permitted by the Income Tax Act 2007 (Inland Revenue general depreciation rates). Low-value assets costing $1,000 or less are expensed.", P),
          Paragraph("<b>Income tax.</b> Income tax is accounted for using the taxes payable method. No deferred tax is recognised.", P),
          Paragraph("<b>Leases.</b> Operating lease payments are recognised as an expense as incurred.", P),
          Paragraph("<b>Changes in accounting policies.</b> There have been no changes in accounting policies.", P),
          Paragraph("2. Property, plant and equipment", H2)]
    rows = [["Class", "Rate", "Cost", "Accum depn", "NBV 2025", "Depn 2025", "NBV 2024"]]
    nbv24 = {"Motor vehicles": 25000, "Plant & equipment": 37480, "Office equipment & computers": 9160}
    dep25 = {"Motor vehicles": 7500, "Plant & equipment": 5600, "Office equipment & computers": 860}
    for k, v in m.PPE_PY.items():
        rows.append([k, f"{int(v['rate']*100)}% DV", n(v["cost"]), n(v["ad"]), n(v["cost"] - v["ad"]), n(dep25[k]), n(nbv24[k])])
    rows.append(["Total", "", n(sum(v["cost"] for v in m.PPE_PY.values())), n(sum(v["ad"] for v in m.PPE_PY.values())), n(64880), n(sum(dep25.values())), n(sum(nbv24.values()))])
    assert sum(dep25.values()) == 13960 and sum(nbv24.values()) == 71640
    s += [tbl(rows, [50 * mm, 18 * mm, 21 * mm, 21 * mm, 21 * mm, 20 * mm, 20 * mm], bold_rows=[4], line_rows=[4], font=8),
          Paragraph("Additions during the year: plant &amp; equipment $6,400 (warehouse racking extension); office equipment $5,140. No disposals.", SM),
          Paragraph("3. Term loan", H2),
          Paragraph("The Tasman Bank term loan (facility 4471-02) is secured by a general security agreement over all present and after-acquired property of the company and personal guarantees "
                    "from the directors. Principal repayments are $1,000 per month plus interest at a floating rate (7.95% at 31 March 2025). Balance $48,000 (2024: $60,000), "
                    "of which $12,000 is repayable within 12 months.", P),
          Paragraph("4. Related party transactions", H2),
          Paragraph("The directors' current account is unsecured, interest free and has no fixed terms of repayment; the directors have confirmed they will not call it within 12 months. "
                    "Shareholder salaries of $65,000 (2024: $60,000) were paid to D J Hartley ($40,000) and M A Hartley ($25,000). A fully imputed dividend of $20,000 (2024: $15,000) was paid.", P),
          Paragraph("5. Commitments", H2),
          Paragraph("The company leases its warehouse at 14 Totara Street from Mount Industrial Property Ltd. The lease was renewed on 1 April 2025 for three years to 31 March 2028 at $62,400 per annum plus GST. "
                    "Commitments at balance date: within one year $62,400; one to five years $124,800 (2024: within one year $60,000).", P),
          Paragraph("6. Contingent liabilities", H2), Paragraph("There are no contingent liabilities at balance date (2024: nil).", P),
          Paragraph("7. Income tax", H2)]
    rows = [["", "2025", "2024"], ["Net profit before tax", n(62400), n(m.PY2["npbt"])], ["Add: non-deductible entertainment (50%)", n(1205), n(1180)],
            ["Holiday pay timing (not paid within 63 days)", n(-1205), n(-1060)], ["Taxable income", n(62400), n(61000)],
            ["Income tax @ 28%", n(17472), n(17080)], ["Less provisional tax paid", n(-5066), n(-5880)], ["Income tax payable", n(12406), n(11200)]]
    assert m.PY2["npbt"] + 1180 - 1060 == 61000
    s += [tbl(rows, [110 * mm, 30 * mm, 30 * mm], bold_rows=[4, 7], line_rows=[4, 7]),
          Paragraph("8. Events after balance date", H2), Paragraph("There were no significant events after balance date.", P)]
    build("02_Prior_Year/Fernhaven_Financial_Statements_YE31Mar2025_Brennan.pdf", s, "Fernhaven FS 2025", "Brennan & Co Accounting - compiled without audit or review")


# ====================================================================== bank statements etc
def bank_cheque():
    s = [Paragraph("TASMAN BANK LIMITED", ParagraphStyle("b", parent=H1, textColor=colors.HexColor("#0B4F6C"))),
         Paragraph("Business Cheque Account statement", H2),
         Paragraph(f"{m.ENTITY.upper()}<br/>14 Totara Street, Mount Maunganui 3116<br/>Account 02-0471-0044710-00 &nbsp;&nbsp; Statement period 01/03/2026 - 31/03/2026 &nbsp;&nbsp; Statement no. 152", P), Spacer(1, 4 * mm)]
    bal = d.BANK_OPEN
    rows = [["Date", "Transaction details", "Withdrawals", "Deposits", "Balance"], ["01/03/2026", "Opening balance", "", "", n(bal, 2)]]
    for day, desc, dr, cr in d.BANK_TX:
        bal = m.R(bal - dr + cr)
        rows.append([f"{day:02d}/03/2026", desc, n(dr, 2) if dr else "", n(cr, 2) if cr else "", n(bal, 2)])
    assert bal == d.BANK_CLOSE
    rows.append(["31/03/2026", "Closing balance", "", "", n(bal, 2)])
    s += [tbl(rows, [22 * mm, 82 * mm, 23 * mm, 23 * mm, 24 * mm], bold_rows=[len(rows) - 1], align_right_from=2, font=7.8), PageBreak(),
          Paragraph("TASMAN BANK LIMITED", ParagraphStyle("b", parent=H1, textColor=colors.HexColor("#0B4F6C"))),
          Paragraph("Transaction listing (interim) - Business Cheque Account 02-0471-0044710-00, 01/04/2026 - 07/04/2026", H2)]
    rows = [["Date", "Transaction details", "Withdrawals", "Deposits", "Balance"], ["01/04/2026", "Opening balance", "", "", n(bal, 2)]]
    for day, desc, dr, cr in d.BANK_APRIL:
        bal = m.R(bal - dr + cr)
        rows.append([f"{day:02d}/04/2026", desc, n(dr, 2) if dr else "", n(cr, 2) if cr else "", n(bal, 2)])
    s += [tbl(rows, [22 * mm, 82 * mm, 23 * mm, 23 * mm, 24 * mm], align_right_from=2, font=7.8)]
    build("03_Client_Records/Bank/Tasman_Bank_Cheque_Statement_Mar2026_and_Apr_listing.pdf", s, "Bank statement", "Tasman Bank Limited is a fictitious bank created for test data")


def bank_saver():
    rows = [["Date", "Details", "Withdrawals", "Deposits", "Balance"], ["01/04/2025", "Opening balance", "", "", n(25000, 2)]]
    bal = 25000.00
    ev = [("30/06/2025", "Transfer from 4471-00", 0, 20000), ("15/09/2025", "Bank cheque - Bayside Motors Ltd", 51750.00, 0),
          ("30/09/2025", "Transfer from 4471-00", 0, 25000), ("31/12/2025", "Transfer from 4471-00", 0, 35000),
          ("30/03/2026", "Transfer from 4471-00", 0, 10000), ("31/03/2026", "Interest credit (net of RWT nil - RWT exemption)", 0, 612.00)]
    for dt, ds, dr, cr in ev:
        bal = m.R(bal - dr + cr); rows.append([dt, ds, n(dr, 2) if dr else "", n(cr, 2) if cr else "", n(bal, 2)])
    assert bal == m.TB["605"], bal
    s = [Paragraph("TASMAN BANK LIMITED", ParagraphStyle("b", parent=H1, textColor=colors.HexColor("#0B4F6C"))),
         Paragraph("Business Online Saver - annual statement 01/04/2025 - 31/03/2026", H2),
         Paragraph(f"{m.ENTITY.upper()} &nbsp; Account 02-0471-0044710-01", P), Spacer(1, 3 * mm),
         tbl(rows, [24 * mm, 86 * mm, 22 * mm, 22 * mm, 22 * mm], align_right_from=2), Spacer(1, 3 * mm),
         Paragraph("Interest earned this year: $612.00. Resident withholding tax deducted: $0.00 (RWT-exempt status on file).", P)]
    build("03_Client_Records/Bank/Tasman_Bank_Online_Saver_Annual_Statement_FY2026.pdf", s, "Saver statement", "Tasman Bank Limited is a fictitious bank created for test data")


def loan():
    rows = [["Date", "Details", "Interest", "Principal", "Balance"], ["01/04/2025", "Opening balance", "", "", n(48000, 2)]]
    bal = 48000.00
    ints = [318.00, 311.40, 304.80, 296.10, 289.50, 312.00, 305.40, 298.80, 322.20, 316.10, 330.40, 339.30]
    assert m.R(sum(ints)) == 3744.00
    months = ["13/04/2025", "13/05/2025", "13/06/2025", "13/07/2025", "13/08/2025", "13/09/2025", "13/10/2025", "13/11/2025", "13/12/2025", "13/01/2026", "13/02/2026", "13/03/2026"]
    for dt, i in zip(months, ints):
        bal = m.R(bal - 1000)
        rows.append([dt, "Repayment received $1,312.00 (fixed instalment)", n(i, 2), n(1000, 2), n(bal, 2)])
    rows.append(["31/03/2026", "Closing balance", n(3744, 2), n(12000, 2), n(bal, 2)])
    s = [Paragraph("TASMAN BANK LIMITED", ParagraphStyle("b", parent=H1, textColor=colors.HexColor("#0B4F6C"))),
         Paragraph("Business Term Loan 4471-02 - annual statement for the year ended 31 March 2026", H2),
         Paragraph(f"{m.ENTITY.upper()} &nbsp;|&nbsp; Original advance $120,000 (Apr 2019) &nbsp;|&nbsp; Floating rate 8.45% at 31/03/2026 &nbsp;|&nbsp; Instalment $1,312.00 monthly; principal component fixed at $1,000.00, interest variance capitalised/credited at review", P),
         Spacer(1, 3 * mm), tbl(rows, [24 * mm, 82 * mm, 22 * mm, 24 * mm, 24 * mm], bold_rows=[len(rows) - 1], align_right_from=2), Spacer(1, 3 * mm),
         Paragraph("Total interest charged this period: $3,744.00. Security: General Security Agreement; guarantees D J and M A Hartley. Final instalment due 13/03/2029.", P)]
    build("03_Client_Records/Bank/Tasman_Bank_Term_Loan_Statement_FY2026.pdf", s, "Loan statement", "Tasman Bank Limited is a fictitious bank created for test data")


def bank_rec():
    rows = [["", "$"], ["Balance in Xero (account 600) at 31 March 2026", n(m.TB["600"], 2)],
            ["Less: un-reconciled bank statement lines", ""], ["   31/03/2026  Merchant service fees - March", n(-186.40, 2)],
            ["Plus: outstanding payments", ""], ["   31/03/2026  Hospitality Wares NZ Ltd (chq 001842)", n(4120.00, 2)],
            ["Less: outstanding receipts", ""], ["   31/03/2026  Mount Brewing Co Ltd - remittance received, banked 01/04", n(-1450.00, 2)],
            ["Statement balance at 31 March 2026", n(d.BANK_CLOSE, 2)]]
    assert m.R(m.TB["600"] - 186.40 + 4120 - 1450) == d.BANK_CLOSE
    s = [Paragraph("Bank Reconciliation Summary", H1), Paragraph(f"{m.ENTITY} &nbsp;|&nbsp; Tasman Bank Business Cheque (600) &nbsp;|&nbsp; As at 31 March 2026 &nbsp;|&nbsp; Xero report run 18 Sep 2026", P),
         Spacer(1, 4 * mm), tbl(rows, [130 * mm, 35 * mm], bold_rows=[1, 8], line_rows=[8]), Spacer(1, 4 * mm),
         Paragraph("Note from Priya (handwritten on printout): 'Merchant fee line - wasn't sure which account, left it.'", SM)]
    build("03_Client_Records/Bank/Xero_Bank_Reconciliation_Summary_31Mar2026.pdf", s, "Bank rec summary")


def gst():
    rows = [["Box", "Description", "$"], ["5", "Total sales and income for the period (incl GST)", n(272114.25, 2)], ["6", "Zero-rated supplies", n(0, 2)],
            ["7", "Box 5 minus box 6", n(272114.25, 2)], ["8", "Box 7 x 3 / 23", n(35493.16, 2)], ["9", "Adjustments from calculation sheet", n(0, 2)],
            ["10", "Total GST collected", n(35493.16, 2)], ["11", "Total purchases and expenses (incl GST)", n(185760.04, 2)],
            ["12", "Box 11 x 3 / 23", n(24228.36, 2)], ["13", "Credit adjustments", n(0, 2)], ["14", "Total GST credit", n(24228.36, 2)],
            ["15", "GST to pay (box 10 - box 14)", n(11264.80, 2)]]
    assert m.R(35493.16 - 24228.36) == 11264.80
    s = [Paragraph("GST Return - prepared from Xero", H1),
         Paragraph(f"{m.ENTITY} &nbsp;|&nbsp; GST number 999-123-456 (fictitious) &nbsp;|&nbsp; Period 1 February 2026 - 31 March 2026 &nbsp;|&nbsp; Invoice basis &nbsp;|&nbsp; Filed 28 April 2026 via myIR by D Hartley", P),
         Spacer(1, 4 * mm), tbl(rows, [14 * mm, 120 * mm, 32 * mm], bold_rows=[11], align_right_from=2), Spacer(1, 4 * mm),
         Paragraph("Payment of $11,264.80 made 7 May 2026. GST control account (710) in Xero at 31 March 2026: $11,264.80 credit.", P)]
    build("03_Client_Records/GST/GST_Return_Feb-Mar2026.pdf", s, "GST return")


def simple_doc(rel, title, lines, footer=None):
    s = []
    for kind, txt in lines:
        if kind == "h1": s.append(Paragraph(txt, H1))
        elif kind == "h2": s.append(Paragraph(txt, H2))
        elif kind == "p": s.append(Paragraph(txt, P))
        elif kind == "sm": s.append(Paragraph(txt, SM))
        elif kind == "sp": s.append(Spacer(1, txt * mm))
        elif kind == "t": s.append(tbl(*txt))
    build(rel, s, title, footer)


def supporting():
    simple_doc("03_Client_Records/Fixed_Assets/Bayside_Motors_Tax_Invoice_BM-INV-30981.pdf", "Tax invoice", [
        ("h1", "BAYSIDE MOTORS LTD"), ("p", "Cameron Road, Tauranga &nbsp;|&nbsp; GST no. 111-222-333 (fictitious)"), ("h2", "TAX INVOICE BM-INV-30981 &nbsp;&nbsp; Date: 15/09/2025"),
        ("p", f"Bill to: {m.ENTITY}, 14 Totara Street, Mount Maunganui"), ("sp", 3),
        ("t", ([["Description", "Qty", "Amount (excl GST)"], ["New Toyota Hilux SR5 2.8D 4WD double cab, white, reg NXR884, VIN JTFXXXXXXXXX44710", "1", n(43260.87, 2)],
                ["Canopy, ladder racks & signwriting (Fernhaven livery)", "1", n(1304.35, 2)], ["On-road costs, WoF, registration 12 months", "1", n(434.78, 2)],
                ["Subtotal", "", n(45000.00, 2)], ["GST 15%", "", n(6750.00, 2)], ["TOTAL (incl GST)", "", n(51750.00, 2)]],
               [115 * mm, 15 * mm, 36 * mm], [6], [4])),
        ("sp", 3), ("p", "Paid in full by bank cheque 15/09/2025. Trade-in: none (customer selling own vehicle privately/at auction).")])
    simple_doc("03_Client_Records/Fixed_Assets/Bay_Auto_Auctions_Seller_Statement_BAA-77810.pdf", "Seller statement", [
        ("h1", "BAY AUTO AUCTIONS LTD"), ("h2", "Seller's statement BAA-77810 &nbsp;&nbsp; Sale date: 18/09/2025 &nbsp; Settled: 20/09/2025"),
        ("p", f"Vendor: {m.ENTITY} (GST registered)"),
        ("t", ([["Item", "$"], ["2021 Ford Ranger XLT double cab, reg GHT512, 118,400 km - hammer price (incl GST)", n(19550.00, 2)],
                ["Less seller commission & fees (incl GST)", n(-1150.00, 2)], ["Net proceeds paid to vendor (incl GST)", n(18400.00, 2)],
                ["GST content of net proceeds", n(2400.00, 2)]], [130 * mm, 36 * mm], [3], [3])),
        ("sm", "Note: proceeds shown net of commission; the vendor accounts for GST on the net amount by agreement (simplified for this file).")])
    simple_doc("03_Client_Records/Other/Insurance_Schedule_Business_Package_2026-27.pdf", "Insurance schedule", [
        ("h1", "KOWHAI MUTUAL INSURANCE (fictitious)"), ("h2", "Business Package - Policy Schedule BP-0447102"),
        ("p", f"Insured: {m.ENTITY} &nbsp;|&nbsp; Period of insurance: 1 February 2026 to 31 January 2027"),
        ("t", ([["Section", "Sum insured", "Premium"], ["Material damage - stock & contents", "350,000", "2,160.00"], ["Business interruption (12 months)", "250,000", "1,080.00"],
                ["Public & products liability", "2,000,000", "720.00"], ["Employers' & statutory liability", "500,000", "360.00"], ["Total premium (excl GST)", "", "4,320.00"],
                ["GST", "", "648.00"], ["Total payable (paid 30/01/2026)", "", "4,968.00"]], [100 * mm, 32 * mm, 32 * mm], [5, 7], [5])),
        ("sm", "Motor vehicle cover is under a separate monthly-pay fleet policy (not shown). Previous business package period: 1 Feb 2025 - 31 Jan 2026, premium $3,840 excl GST.")])
    simple_doc("03_Client_Records/Other/Pacific_Hospitality_Imports_INV-20417.pdf", "Supplier invoice", [
        ("h1", "PACIFIC HOSPITALITY IMPORTS LTD"), ("p", "Auckland &nbsp;|&nbsp; GST 222-333-444 (fictitious)"),
        ("h2", "TAX INVOICE INV-20417 &nbsp;&nbsp; Invoice date: 02/04/2026 &nbsp;&nbsp; Due: 20/05/2026"),
        ("p", f"To: {m.ENTITY} &nbsp;|&nbsp; Your PO 2291 &nbsp;|&nbsp; Delivered: 28/03/2026 (POD signed A Teki)"),
        ("t", ([["Item", "Qty", "Unit", "Amount"], ["Stockpot 40L stainless steel", "30", "95.00", "2,850.00"], ["Induction hob 3.5kW commercial", "6", "560.00", "3,360.00"],
                ["Subtotal", "", "", "6,210.00"], ["GST 15%", "", "", "931.50"], ["TOTAL", "", "", "7,141.50"]], [100 * mm, 16 * mm, 22 * mm, 28 * mm], [5], [3])),
        ("sm", "Entered in Xero by Priya on 6 April 2026 (April period).")])
    simple_doc("03_Client_Records/Other/Bayview_Hotel_Deposit_Invoice_INV-4471.pdf", "Sales invoice", [
        ("h1", "FERNHAVEN HOSPITALITY SUPPLIES LIMITED"), ("h2", "TAX INVOICE INV-4471 &nbsp;&nbsp; Date: 20/03/2026"),
        ("p", "To: Bayview Hotel Ltd, Marine Parade, Mount Maunganui &nbsp;|&nbsp; Re: Banquet kitchen smallwares fit-out (quote Q-0918, total $11,500 + GST)"),
        ("t", ([["Description", "Amount"], ["50% deposit on order - goods to be delivered week of 6 April 2026", "5,000.00"], ["GST 15%", "750.00"], ["Total due on confirmation", "5,750.00"]],
               [130 * mm, 36 * mm], [3], [3])),
        ("sm", "Deposit received 24/03/2026. Delivery docket DD-11873 dated 09/04/2026, balance invoiced on INV-4502 09/04/2026.")])
    simple_doc("03_Client_Records/Other/Directors_Resolution_Shareholder_Salaries_FY2026.pdf", "Directors resolution", [
        ("h1", m.ENTITY), ("h2", "Resolution of the Board of Directors (in writing)"),
        ("p", "Date: 30 September 2026"), ("sp", 3),
        ("p", "IT IS RESOLVED that, for the year ended 31 March 2026, shareholder-employee salaries be paid and credited to the directors' current accounts as follows: "
              "Daniel James Hartley $45,000; Mere Anahera Hartley $25,000 (total $70,000). These salaries are not subject to PAYE and will be returned in each director's IR3."),
        ("p", "IT IS FURTHER NOTED that no dividend has been declared in respect of the year ended 31 March 2026."), ("sp", 10),
        ("p", "Signed: <i>D J Hartley</i> &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; Signed: <i>M A Hartley</i>")])
    simple_doc("03_Client_Records/Other/Coastline_Cafe_Liquidators_Notice.pdf", "Liquidator notice", [
        ("h1", "HARRIS PRYOR INSOLVENCY (fictitious)"), ("h2", "Notice to creditors - Coastline Cafe Limited (in liquidation)"),
        ("p", "Date: 16 February 2026"),
        ("p", "Coastline Cafe Limited was placed into liquidation by special resolution of shareholders on 9 February 2026. Our preliminary assessment is that there will be no funds available "
              "for unsecured creditors. Creditors may lodge claims using form CL2. Fernhaven Hospitality Supplies Ltd: claim noted $3,450.00 (incl GST)."),
        ("sm", "Fictitious document created for test data.")])
    simple_doc("03_Client_Records/Other/Personal_Grievance_Letter_K_Morgan_May2026.pdf", "PG letter", [
        ("h1", "BAYSIDE EMPLOYMENT LAW (fictitious)"), ("p", "12 May 2026"), ("p", f"The Directors, {m.ENTITY}"),
        ("h2", "Raising of personal grievance - Mr Kyle Morgan"),
        ("p", "We act for Mr Kyle Morgan, employed as a storeperson until his dismissal on 20 February 2026. Mr Morgan raises a personal grievance for unjustified dismissal under s 103 of the "
              "Employment Relations Act 2000. He seeks reimbursement of lost wages (3 months, approximately $13,500), compensation of $15,000 for humiliation, loss of dignity and injury to feelings, "
              "and a contribution to costs. We invite you to attend mediation."),
        ("sm", "Fictitious document created for test data.")])


if __name__ == "__main__":
    py_fs(); bank_cheque(); bank_saver(); loan(); bank_rec(); gst(); supporting()
    print("pdfs done")
