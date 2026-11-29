import os, sys
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import mm
from model import *

OUT = sys.argv[1]
CO = "Ridgeline Surveying & Planning Limited"
ss = getSampleStyleSheet()
H1 = ParagraphStyle("h1", parent=ss["Heading1"], fontSize=15, spaceAfter=6)
H2 = ParagraphStyle("h2", parent=ss["Heading2"], fontSize=11.5, spaceBefore=8, spaceAfter=4)
P = ParagraphStyle("p", parent=ss["BodyText"], fontSize=9, leading=12)
SM = ParagraphStyle("sm", parent=P, fontSize=8, leading=10, textColor=colors.grey)

def f(v, neg_paren=True):
    if v is None or abs(v) < 0.005:
        return "-"
    v = round(v)
    return f"({abs(v):,.0f})" if v < 0 else f"{v:,.0f}"

def table(rows, col_w=(95 * mm, 18 * mm, 30 * mm, 30 * mm), bold_rows=(), line_rows=(), hdr=True):
    t = Table(rows, colWidths=col_w)
    st = [("FONT", (0, 0), (-1, -1), "Helvetica", 8.8), ("ALIGN", (2, 0), (-1, -1), "RIGHT"),
          ("ALIGN", (1, 0), (1, -1), "CENTER"), ("BOTTOMPADDING", (0, 0), (-1, -1), 2), ("TOPPADDING", (0, 0), (-1, -1), 2)]
    if hdr:
        st += [("FONT", (0, 0), (-1, 0), "Helvetica-Bold", 8.8), ("LINEBELOW", (0, 0), (-1, 0), 0.5, colors.black)]
    for r in bold_rows:
        st.append(("FONT", (0, r), (-1, r), "Helvetica-Bold", 8.8))
    for r in line_rows:
        st.append(("LINEABOVE", (2, r), (-1, r), 0.5, colors.black))
    t.setStyle(TableStyle(st))
    return t

def build_fs(path, cy_label, py_label, cur, cmp, ctx, draft_banner=None):
    """cur/cmp: FS-line dicts (debit +). ctx: dict with notes info."""
    doc = SimpleDocTemplate(path, pagesize=A4, leftMargin=20 * mm, rightMargin=20 * mm, topMargin=18 * mm, bottomMargin=18 * mm,
                            title=f"{CO} - Financial Statements {cy_label}")
    s = []
    def banner():
        if draft_banner:
            s.append(Paragraph(f"<font color='#B00020'><b>{draft_banner}</b></font>", P))
    banner()
    s += [Spacer(1, 60 * mm), Paragraph(CO, ParagraphStyle("t", parent=H1, fontSize=22, alignment=1)),
          Paragraph(f"Special Purpose Financial Statements", ParagraphStyle("t2", parent=H1, fontSize=14, alignment=1)),
          Paragraph(f"For the year ended {ctx['ye']}", ParagraphStyle("t3", parent=P, fontSize=11, alignment=1)),
          Spacer(1, 80 * mm), Paragraph("Compiled by Pohutukawa Partners Chartered Accountants, Tauranga", ParagraphStyle("t4", parent=SM, alignment=1)),
          PageBreak()]
    banner()
    s += [Paragraph("Contents", H1)]
    for i, c in enumerate(["Compilation report", "Directory", "Directors' approval", "Statement of financial performance",
                           "Statement of changes in equity", "Statement of financial position", "Notes to the financial statements"], 1):
        s.append(Paragraph(f"{i}. {c}", P))
    s += [Spacer(1, 8 * mm), Paragraph("Compilation report to the Directors of " + CO, H2),
          Paragraph("<b>Scope.</b> On the basis of information you provided, we have compiled, in accordance with Service Engagement Standard SRS-2 "
                    "<i>Compilation Engagements</i>, the financial statements of " + CO + f" for the year ended {ctx['ye']}. These statements have been "
                    "prepared in accordance with the accounting policies described in note 2, using the Special Purpose Financial Reporting Framework "
                    "for use by For-profit Entities (SPFR for FPEs) published by Chartered Accountants Australia and New Zealand.", P),
          Paragraph("<b>Responsibilities.</b> The directors are solely responsible for the information contained in the financial statements, "
                    "the reliability, accuracy and completeness of that information, and for determining that the basis of preparation is "
                    "appropriate to meet your needs and for the purpose that the financial statements were prepared.", P),
          Paragraph("The financial statements were prepared exclusively for your benefit and for the purpose of meeting the company's income tax "
                    "obligations. We do not accept responsibility to any other person for the contents of the financial statements.", P),
          Paragraph("<b>No audit or review engagement undertaken.</b> Our procedures use accounting expertise to undertake the compilation of the "
                    "financial statements from information you provided. Our procedures do not include verification or validation procedures. "
                    "No audit or review engagement has been performed and accordingly no assurance is expressed.", P),
          Paragraph("<b>Independence.</b> We have no involvement with " + CO + " other than for the preparation of financial statements and "
                    "management reports and offering advice based on the financial information provided, and the preparation of the income tax return.", P),
          Paragraph("<b>Disclaimer.</b> We have compiled these financial statements based on information provided which has not been subject to an "
                    "audit or review engagement. Accordingly, we do not accept any responsibility for the reliability, accuracy or completeness "
                    "of the compiled financial information contained in the financial statements, nor do we accept any liability of any kind "
                    "whatsoever, including liability by reason of negligence, to any person for losses incurred as a result of placing reliance on "
                    "these financial statements.", P),
          Spacer(1, 4 * mm), Paragraph(f"Pohutukawa Partners Chartered Accountants<br/>Sarah Whitfield CA, Partner<br/>Tauranga<br/>{ctx['report_date']}", P),
          PageBreak()]
    banner()
    s += [Paragraph("Directory", H1),
          table([["Nature of business", "", "Land surveying, engineering & resource planning", ""],
                 ["Registered office", "", "Level 2, 88 Cameron Road, Tauranga 3110", ""],
                 ["Company number / NZBN", "", "6612034 / 9429048812270", ""],
                 ["IRD number", "", "118-552-907", ""],
                 ["Directors", "", "Aroha Mere Tane; Mark James Fitzgerald", ""],
                 ["Shareholders", "", "A M Tane 600 shares; M J Fitzgerald 400 shares", ""],
                 ["Bankers", "", "Harbour Bank; Coastal Savings Bank", ""],
                 ["Accountants", "", "Pohutukawa Partners Chartered Accountants", ""],
                 ["Solicitors", "", "Bryce Moana Law, Tauranga", ""]],
                col_w=(55 * mm, 5 * mm, 110 * mm, 1 * mm), hdr=False),
          Spacer(1, 8 * mm), Paragraph("Directors' approval", H1),
          Paragraph(f"The directors are pleased to present the special purpose financial statements of {CO} for the year ended {ctx['ye']}. "
                    "The directors approve these financial statements for issue.", P),
          Spacer(1, 10 * mm),
          Paragraph(f"__________________________ Director &nbsp;&nbsp;&nbsp;&nbsp; __________________________ Director<br/>Date: {ctx['sign_date']}", P),
          PageBreak()]
    banner()
    # --- P&L
    rev = -cur["Revenue from services"]; revc = -cmp["Revenue from services"]
    dpc, dpcc = cur["Direct project costs"], cmp["Direct project costs"]
    gp, gpc = rev - dpc, revc - dpcc
    oi, oic = -cur["Other income"], -cmp["Other income"]
    fi, fic = -cur["Finance income"], -cmp["Finance income"]
    exp_lines = ["Employee benefits expense", "Occupancy costs", "Motor vehicle expenses", "Depreciation", "Administration and general expenses", "Finance costs"]
    te = sum(cur[l] for l in exp_lines); tec = sum(cmp[l] for l in exp_lines)
    npbt = gp + oi + fi - te; npbtc = gpc + oic + fic - tec
    tax, taxc = cur["Income tax expense"], cmp["Income tax expense"]
    rows = [["", "Note", cy_label, py_label], ["Revenue from services", "", f(rev), f(revc)], ["Less direct project costs", "", f(dpc), f(dpcc)],
            ["Gross profit", "", f(gp), f(gpc)], ["Other income", "", f(oi), f(oic)], ["Finance income", "", f(fi), f(fic)],
            ["Total income", "", f(gp + oi + fi), f(gpc + oic + fic)], ["Expenses", "", "", ""]]
    for l in exp_lines:
        rows.append(["   " + l, "3" if l == "Depreciation" else "", f(cur[l]), f(cmp[l])])
    rows += [["Total expenses", "", f(te), f(tec)], ["Net profit before income tax", "", f(npbt), f(npbtc)],
             ["Income tax expense", "6", f(tax), f(taxc)], ["Net profit after income tax", "", f(npbt - tax), f(npbtc - taxc)]]
    s += [Paragraph("Statement of financial performance", H1), Paragraph(f"For the year ended {ctx['ye']}", P), Spacer(1, 3 * mm),
          table(rows, bold_rows=(3, 6, len(rows) - 5, len(rows) - 3, len(rows) - 1), line_rows=(3, 6, len(rows) - 5, len(rows) - 4, len(rows) - 1)),
          Spacer(1, 3 * mm), Paragraph("The accompanying notes form part of these financial statements. This statement should be read in conjunction with the compilation report.", SM)]
    s += [Spacer(1, 8 * mm), Paragraph("Statement of changes in equity", H1), Paragraph(f"For the year ended {ctx['ye']}", P), Spacer(1, 3 * mm)]
    eq = ctx["equity"]
    rows = [["", "", cy_label, py_label], ["Equity at start of year", "", f(eq["open"]), f(eq["open_c"])],
            ["Net profit after income tax", "", f(npbt - tax), f(npbtc - taxc)], ["Dividends", "", f(-eq["div"]), f(-eq["div_c"])],
            ["Equity at end of year", "", f(eq["open"] + npbt - tax - eq["div"]), f(eq["open_c"] + npbtc - taxc - eq["div_c"])], ["", "", "", ""],
            ["Represented by:", "", "", ""], ["   Share capital (1,000 ordinary shares, fully paid)", "", f(1000), f(1000)],
            ["   Retained earnings", "", f(eq["open"] + npbt - tax - eq["div"] - 1000), f(eq["open_c"] + npbtc - taxc - eq["div_c"] - 1000)]]
    s += [table(rows, bold_rows=(4,), line_rows=(4,)), PageBreak()]
    banner()
    # --- BS
    def pos(l, d=cur): return d.get(l, 0.0)
    ca = ["Cash and cash equivalents", "Trade and other receivables", "Accrued income (work in progress)", "Prepayments", "GST receivable",
          "Income tax receivable", "Advance to shareholder"]
    cl = ["Bank overdraft", "Trade and other payables", "Income in advance", "Employee entitlements", "GST payable", "Income tax payable",
          "Shareholder current accounts", "Term loan - current portion", "Related party loan - current"]
    ncl = ["Term loan - non-current portion", "Related party loan - non-current"]
    notes_map = {"Advance to shareholder": "5", "Property, plant and equipment": "3", "Shareholder current accounts": "5",
                 "Term loan - current portion": "4", "Term loan - non-current portion": "4", "Related party loan - current": "5",
                 "Related party loan - non-current": "5"}
    rows = [["", "Note", ctx["bs_cy"], ctx["bs_py"]], ["Current assets", "", "", ""]]
    bold, lines = [1], []
    for l in ca:
        if abs(cur[l]) > 0.005 or abs(cmp[l]) > 0.005:
            rows.append(["   " + l, notes_map.get(l, ""), f(cur[l]), f(cmp[l])])
    tca, tcac = sum(cur[l] for l in ca), sum(cmp[l] for l in ca)
    rows.append(["Total current assets", "", f(tca), f(tcac)]); bold.append(len(rows) - 1); lines.append(len(rows) - 1)
    rows.append(["Non-current assets", "", "", ""]); bold.append(len(rows) - 1)
    rows.append(["   Property, plant and equipment", "3", f(cur["Property, plant and equipment"]), f(cmp["Property, plant and equipment"])])
    ta, tac = tca + cur["Property, plant and equipment"], tcac + cmp["Property, plant and equipment"]
    rows.append(["Total assets", "", f(ta), f(tac)]); bold.append(len(rows) - 1); lines.append(len(rows) - 1)
    rows.append(["Current liabilities", "", "", ""]); bold.append(len(rows) - 1)
    for l in cl:
        if abs(cur[l]) > 0.005 or abs(cmp[l]) > 0.005:
            rows.append(["   " + l, notes_map.get(l, ""), f(-cur[l]), f(-cmp[l])])
    tcl, tclc = -sum(cur[l] for l in cl), -sum(cmp[l] for l in cl)
    rows.append(["Total current liabilities", "", f(tcl), f(tclc)]); bold.append(len(rows) - 1); lines.append(len(rows) - 1)
    rows.append(["Non-current liabilities", "", "", ""]); bold.append(len(rows) - 1)
    for l in ncl:
        if abs(cur[l]) > 0.005 or abs(cmp[l]) > 0.005:
            rows.append(["   " + l, notes_map.get(l, ""), f(-cur[l]), f(-cmp[l])])
    tncl, tnclc = -sum(cur[l] for l in ncl), -sum(cmp[l] for l in ncl)
    rows.append(["Total non-current liabilities", "", f(tncl), f(tnclc)]); bold.append(len(rows) - 1); lines.append(len(rows) - 1)
    rows.append(["Total liabilities", "", f(tcl + tncl), f(tclc + tnclc)]); bold.append(len(rows) - 1)
    rows.append(["Net assets", "", f(ta - tcl - tncl), f(tac - tclc - tnclc)]); bold.append(len(rows) - 1); lines.append(len(rows) - 1)
    rows.append(["Equity", "", f(eq["open"] + npbt - tax - eq["div"]), f(eq["open_c"] + npbtc - taxc - eq["div_c"])]); bold.append(len(rows) - 1)
    assert abs((ta - tcl - tncl) - (eq["open"] + npbt - tax - eq["div"])) < 0.02, (ta - tcl - tncl, eq["open"] + npbt - tax - eq["div"])
    assert abs((tac - tclc - tnclc) - (eq["open_c"] + npbtc - taxc - eq["div_c"])) < 0.02
    s += [Paragraph("Statement of financial position", H1), Paragraph(f"As at {ctx['ye']}", P), Spacer(1, 3 * mm),
          table(rows, bold_rows=bold, line_rows=lines), Spacer(1, 3 * mm),
          Paragraph("The accompanying notes form part of these financial statements. This statement should be read in conjunction with the compilation report.", SM),
          PageBreak()]
    banner()
    # --- Notes
    s.append(Paragraph("Notes to the financial statements", H1))
    for title, body in ctx["notes"]:
        s.append(Paragraph(title, H2))
        for item in body:
            if isinstance(item, list):
                s.append(table(item, bold_rows=(), line_rows=(len(item) - 1,)))
            else:
                s.append(Paragraph(item, P))
    doc.build(s)
    return dict(npbt=npbt, tax=tax, ta=ta, tcl=tcl, tncl=tncl)

def ppe_table(cls_t, cy, py_total_nbv, cy_label, py_label):
    rows = [["Class", "", "Cost", "Accum depn / NBV"]]
    for c, t in cls_t.items():
        rows.append([c, "", f(t["cost"]), f(t["nbv"])])
    rows.append(["Total (NBV)", "", f(sum(t["cost"] for t in cls_t.values())), f(sum(t["nbv"] for t in cls_t.values()))])
    return rows

def common_policies(ye):
    return [("1. Reporting entity and statutory base",
             [f"{CO} is a limited liability company registered under the Companies Act 1993. The company is not required to prepare "
              "general purpose financial statements under the Financial Reporting Act 2013 as it is not a large or publicly accountable entity. "
              "These special purpose financial statements have been prepared for the directors and for taxation purposes, in accordance with "
              "the Special Purpose Financial Reporting Framework for use by For-profit Entities (SPFR for FPEs) and the Tax Administration "
              "(Financial Statements) Order 2014."]),
            ("2. Accounting policies",
             ["<b>Basis of preparation.</b> The financial statements are prepared on a historical cost basis using tax-based accounting policies. "
              "They are presented in New Zealand dollars, rounded to the nearest dollar, and all amounts are exclusive of GST except receivables and payables.",
              "<b>Revenue.</b> Fees are recognised as services are performed. Unbilled work at balance date is recognised as accrued income at "
              "charge-out rates, less provisions for amounts not expected to be billed.",
              "<b>Receivables.</b> Stated at expected realisable value. Bad debts are written off in the year they are identified.",
              "<b>Property, plant and equipment.</b> Stated at cost less accumulated depreciation. Depreciation is charged at Inland Revenue "
              "diminishing value rates. Assets costing $1,000 or less are expensed.",
              "<b>Leases.</b> Operating lease payments are expensed as incurred. Lease commitments are disclosed (note 7).",
              "<b>Income tax.</b> Income tax is accounted for using the taxes payable method. No deferred tax is recognised.",
              "<b>Employee entitlements.</b> Holiday pay owing at balance date is recognised as a liability.",
              "<b>Classification.</b> Liabilities are classified as current where they are due, or may be called, within twelve months of balance date. "
              "Bank accounts in overdraft and debit balances in shareholder current accounts are presented gross.",
              "<b>Changes in accounting policies.</b> There have been no changes in accounting policies. Policies have been applied consistently."])]

# ==================================================== PY FS (FY2025 vs FY2024)
py_eq = dict(open=PY_RE_OPEN_AMT + 1000, open_c=PPY_RE_OPEN + 1000, div=PY_DIV, div_c=PPY_DIV)
ppy = OrderedDict((l, 0.0) for l in FS_LINES_PL + FS_LINES_BS)
ppy.update(PPY_PL); ppy.update(PPY_BS)
py_notes = common_policies("31 March 2025") + [
    ("3. Property, plant and equipment",
     [[["Class", "", "Cost", "Book value"]] + [[c, "", f(t["cost"]), f(t["nbv"])] for c, t in FA_PY_T.items()] +
      [["Total", "", f(sum(t["cost"] for t in FA_PY_T.values())), f(sum(t["nbv"] for t in FA_PY_T.values()))]],
      f"Additions during the year: Mitsubishi Outlander PHEV $54,500. Depreciation for the year ${PY_PL['6500']:,.0f}. Comparative book value 2024: ${PPY_BS['Property, plant and equipment']:,.0f}."]),
    ("4. Term loan",
     [f"The Harbour Bank term loan is repayable at $3,100 per month (principal and interest) at a fixed rate of 7.25% to 15 August 2027, maturing "
      f"15 August 2029. It is secured by a general security agreement over all present and after-acquired property of the company. "
      f"Current portion ${LOAN_PY_CURRENT:,.0f} (2024: ${LOAN_PPY_CURRENT:,.0f}); non-current ${LOAN_PY_CLOSE - LOAN_PY_CURRENT:,.0f} "
      f"(2024: ${LOAN_PPY_CLOSE - LOAN_PPY_CURRENT:,.0f})."]),
    ("5. Related parties",
     ["Shareholder current accounts are unsecured, interest free and repayable on demand. At balance date the company owed A M Tane $64,200 "
      "(2024: $47,980) and M J Fitzgerald $5,870 (2024: $4,330).",
      "The company has a loan of $80,000 (2024: $80,000) from the Tane Family Trust, of which A M Tane is a trustee and beneficiary. Interest is "
      "charged at 6% per annum ($4,800; 2024: $4,800). Under a deed of postponement dated 1 July 2023 the trust has agreed not to call for "
      "repayment before 30 June 2026; the loan is therefore classified as non-current.",
      "Directors' remuneration is paid through payroll as employee salaries."]),
    ("6. Income tax",
     [[["", "", "2025", ""], ["Net profit before tax", "", f(PY_NPBT), ""], ["Non-deductible expenditure", "", f(PY_NDE), ""],
       ["Taxable income", "", f(PY_TAXABLE), ""], ["Income tax at 28%", "", f(PY_TAX), ""], ["Less provisional tax paid", "", f(-PY_PROV_PAID), ""],
       ["Income tax payable", "", f(PY_TERMINAL), ""]]]),
    ("7. Operating lease commitments",
     ["Office premises at 88 Cameron Road are leased from Harbourside Property Holdings Ltd at $96,000 per annum until 30 June 2028, with one "
      "right of renewal of three years. Commitments: within one year $96,000 (2024: $92,000); one to five years $216,000 (2024: $312,000)."]),
    ("8. Contingent liabilities and capital commitments", ["There are no contingent liabilities or capital commitments at balance date (2024: nil)."]),
    ("9. Events after balance date", ["There have been no significant events after balance date."]),
]
p = os.path.join(OUT, "client-pack", "02-Prior-Year")
os.makedirs(p, exist_ok=True)
build_fs(os.path.join(p, "PY-Financial-Statements-FY2025-SIGNED.pdf"), "2025 $", "2024 $", PY_FS, ppy,
         dict(ye="31 March 2025", report_date="15 September 2025", sign_date="15 September 2025 (signed A M Tane, M J Fitzgerald)",
              bs_cy="2025 $", bs_py="2024 $", equity=py_eq, notes=py_notes))

# ==================================================== Expected CY FS (FY2026 vs FY2025)
cy_eq = dict(open=PY_RE_CLOSE_AMT + 1000, open_c=PY_RE_OPEN_AMT + 1000, div=0.0, div_c=PY_DIV)
dep_add = sum(t["add"] for t in FA_CY_T.values())
cy_notes = common_policies("31 March 2026") + [
    ("3. Property, plant and equipment",
     [[["Class", "", "Cost", "Book value"]] + [[c, "", f(t["cost"]), f(t["nbv"])] for c, t in FA_CY_T.items()] +
      [["Total", "", f(sum(t["cost"] for t in FA_CY_T.values())), f(sum(t["nbv"] for t in FA_CY_T.values()))]],
      f"Additions: Ford Ranger $60,000, DJI drone kit $20,000, laptop $3,200 (total ${dep_add:,.0f}). Disposal: Toyota Hilux NBR214, "
      f"book value ${hilux['disp_bv']:,.0f}, proceeds $18,500, depreciation recovered ${hilux['gain']:,.0f}. Depreciation for the year "
      f"${CY_FS['Depreciation']:,.0f}. Comparative book value 2025: ${PY_FS['Property, plant and equipment']:,.0f}."]),
    ("4. Term loan",
     [f"The Harbour Bank term loan is repayable at $3,100 per month (principal and interest) at a fixed rate of 7.25% to 15 August 2027, maturing "
      f"15 August 2029, secured by a general security agreement over all present and after-acquired property. The bank also provides a $50,000 "
      f"overdraft facility, which was drawn by ${-CY_FS['Bank overdraft']:,.0f} at balance date. Current portion ${LOAN_CY_CURRENT:,.0f} "
      f"(2025: ${LOAN_PY_CURRENT:,.0f}); non-current ${LOAN_CY_CLOSE - LOAN_CY_CURRENT:,.0f} (2025: ${LOAN_PY_CLOSE - LOAN_PY_CURRENT:,.0f})."]),
    ("5. Related parties",
     ["Shareholder current accounts are unsecured, interest free and repayable on demand. At balance date the company owed A M Tane $71,940 "
      "(2025: $64,200). M J Fitzgerald owed the company $41,620 (2025: the company owed M J Fitzgerald $5,870); this is presented as an advance to "
      "shareholder within current assets.",
      "The company has a loan of $80,000 (2025: $80,000) from the Tane Family Trust, of which A M Tane is a trustee and beneficiary. Interest is "
      "charged at 6% per annum ($4,800; 2025: $4,800). The deed of postponement expires on 30 June 2026 and at balance date the company did not "
      "have the right to defer repayment for more than twelve months; the loan is therefore classified as current (2025: non-current). "
      "Refer note 9."]),
    ("6. Income tax",
     [[["", "", "2026", "2025"], ["Net profit before tax", "", f(CY_NPBT), f(PY_NPBT)], ["Non-deductible expenditure", "", f(CY_NDE), f(PY_NDE)],
       ["Taxable income", "", f(CY_TAXABLE), f(PY_TAXABLE)], ["Income tax at 28%", "", f(CY_TAX), f(PY_TAX)],
       ["Prior year tax owing at start of year", "", f(PY_TERMINAL), "-"], ["Less provisional tax paid", "", f(-2 * PROV_INSTALMENT), f(-PY_PROV_PAID)],
       ["Less RWT deducted", "", f(-SAVER_RWT), "-"], ["Income tax payable", "", f(-CY_FS['Income tax payable']), f(PY_TERMINAL)]]]),
    ("7. Operating lease commitments",
     ["Office premises at 88 Cameron Road are leased from Harbourside Property Holdings Ltd at $96,000 per annum until 30 June 2028, with one "
      "right of renewal of three years. Commitments: within one year $96,000 (2025: $96,000); one to five years $120,000 (2025: $216,000)."]),
    ("8. Contingent liabilities and capital commitments",
     ["In October 2026 Coastline Developments Ltd, through its solicitors, made a claim against the company for $85,000 alleging a boundary set-out "
      "error on its Omokoroa Road development (work performed November 2025). The company denies liability and the claim has been notified to its "
      "professional indemnity insurer; the policy excess is $5,000. The directors consider it is not probable that an outflow will arise and no "
      "provision has been made (2025: nil).", "There are no capital commitments at balance date (2025: nil)."]),
    ("9. Events after balance date",
     ["On 12 October 2026 the Tane Family Trust executed a new deed of postponement agreeing not to call for repayment of its loan before 30 June 2028.",
      "On 18 November 2026 the directors resolved to pay a fully imputed dividend of $72,000 ($43,200 to A M Tane and $28,800 to M J Fitzgerald), "
      "to be credited to shareholder current accounts. The dividend has not been recognised in these financial statements.",
      "Kaimai Homes Ltd was placed into liquidation on 14 May 2026. The debt of $11,385 (incl GST) has been written off at balance date."]),
]
p = os.path.join(OUT, "answer-key")
build_fs(os.path.join(p, "Expected-Financial-Statements-FY2026.pdf"), "2026 $", "2025 $", CY_FS, PY_FS,
         dict(ye="31 March 2026", report_date="[date of approval]", sign_date="[to be signed]", bs_cy="2026 $", bs_py="2025 $",
              equity=cy_eq, notes=cy_notes), draft_banner="ANSWER KEY - EXPECTED DRAFT. Not for the agent under test.")
print("fs ok")
