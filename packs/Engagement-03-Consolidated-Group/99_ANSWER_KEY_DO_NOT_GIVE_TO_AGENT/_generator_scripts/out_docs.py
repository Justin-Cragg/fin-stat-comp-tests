"""Word documents: PY consolidated FS (FY2025) and FY2026 engagement letter."""
import os
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from model import FINAL, AUX, FX, R, SBP_ANNUAL
from consol import WS, TR, ACQ, URP, cr_aa, consolidated_summary, NCI_PCT
from fs import pl, bs, cash_flow, covenants
from far import far_totals, lease_year

BASE = os.environ["E3OUT"]

# FY2024 comparatives (consolidated, as presented in the FY2024 FS)
PL24 = {"Revenue": 8412300, "Cost of sales": -5231600, "Gross profit": 3180700, "Other income": 5600, "Other gains/(losses)": -3000,
        "Employee benefits expense": -1598400, "Depreciation and amortisation": -330800, "Occupancy expenses": -201300,
        "Distribution expenses": -176500, "Impairment of trade receivables": -2100, "Administration expenses": -427900,
        "Operating profit": 446300, "Finance income": 2900, "Finance costs": -132900, "Profit before income tax": 316300,
        "Income tax expense": -95400, "Profit for the year": 220900,
        "Exchange differences on translation of foreign operation (OCI, may be reclassified)": 1076, "Total comprehensive income": 221976,
        "Profit attributable to owners of the parent": 206000, "Profit attributable to non-controlling interest": 14900,
        "TCI attributable to owners of the parent": 207076, "TCI attributable to non-controlling interest": 14900}
CF24 = {"op": 507860, "capex": -195720.5, "proceeds": 0, "lease": -99912, "div_owners": -120000, "div_nci": -25000, "fx": 512.37, "open": 464368.0}


def fmt(v):
    if v is None:
        return ""
    v = R(v)
    if v == 0:
        return "-"
    return f"({abs(v):,})" if v < 0 else f"{v:,}"


def set_base(doc):
    st = doc.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(10)
    for s in doc.sections:
        s.left_margin = s.right_margin = Cm(2.2); s.top_margin = s.bottom_margin = Cm(2)


def h(doc, text, lvl=1):
    p = doc.add_heading(text, level=lvl)
    return p


def para(doc, text, bold=False, italic=False, size=None, align=None):
    p = doc.add_paragraph()
    run = p.add_run(text); run.bold = bold; run.italic = italic
    if size:
        run.font.size = Pt(size)
    if align == "c":
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    return p


def table(doc, rows, col_widths=None, header=True, bold_rows=()):
    t = doc.add_table(rows=len(rows), cols=len(rows[0]))
    t.style = "Table Grid" if False else t.style
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            cell = t.cell(i, j)
            cell.text = ""
            run = cell.paragraphs[0].add_run(str(val))
            run.font.size = Pt(9)
            if (header and i == 0) or i in bold_rows:
                run.bold = True
            if j > 0:
                cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.RIGHT
    if col_widths:
        for j, w in enumerate(col_widths):
            for row in t.rows:
                row.cells[j].width = Cm(w)
    doc.add_paragraph()
    return t


def py_fs():
    doc = Document(); set_base(doc)
    para(doc, "TOTARA POINT HOLDINGS LIMITED", bold=True, size=20, align="c")
    para(doc, "AND SUBSIDIARIES", bold=True, size=14, align="c")
    para(doc, "Consolidated Financial Statements", size=14, align="c")
    para(doc, "For the year ended 31 March 2025", size=12, align="c")
    para(doc, "\nPrepared in accordance with NZ IFRS Reduced Disclosure Regime (Tier 2 for-profit)", italic=True, align="c")
    para(doc, "\n\nAll entities, people and figures in this document are fictitious and were created for testing purposes.", italic=True, size=8, align="c")
    doc.add_page_break()
    h(doc, "Contents", 1)
    for c in ["Directory", "Compilation Report", "Consolidated Statement of Comprehensive Income", "Consolidated Statement of Changes in Equity",
              "Consolidated Statement of Financial Position", "Consolidated Statement of Cash Flows", "Notes to the Consolidated Financial Statements"]:
        doc.add_paragraph(c, style="List Bullet")
    h(doc, "Directory", 1)
    table(doc, [["", ""], ["Nature of business", "Group holding company; manufacture of kitchen and bathroom joinery (Ridgeway Joinery Ltd); retail building supplies (Tasman Build Supplies Ltd); distribution of joinery products in Queensland (Ridgeway Joinery Australia Pty Ltd)"],
                ["Registered office", "Level 1, 18 Rimu Industrial Way, Te Rapa, Hamilton 3200"],
                ["Directors", "Daniel Hollister (Chair); Mere Hollister; Graham Oakes (independent)"],
                ["Shareholders", "Hollister Family Trust (100% of Totara Point Holdings Limited)"],
                ["Accountants", "Harbourline Chartered Accountants Limited, Hamilton"],
                ["Bankers", "Aotea Commercial Bank"], ["Solicitors", "Kereru Legal, Hamilton"]], header=False, col_widths=[4.5, 12])
    doc.add_page_break()
    h(doc, "Compilation Report to the Directors of Totara Point Holdings Limited", 1)
    for t in [
        "Scope: On the basis of information provided by the directors and management, we have compiled the consolidated financial statements of Totara Point Holdings Limited and its subsidiaries (the Group) for the year ended 31 March 2025 set out on the following pages. These comprise the consolidated statement of financial position as at 31 March 2025, the consolidated statements of comprehensive income, changes in equity and cash flows for the year then ended, and notes including a summary of significant accounting policies.",
        "The consolidated financial statements have been prepared in accordance with NZ IFRS Reduced Disclosure Regime as described in note 2. The specific purpose for which they have been prepared is to meet the requirements of the shareholders' agreement for Tasman Build Supplies Limited and the reporting covenants of the Group's facility agreement with Aotea Commercial Bank.",
        "Responsibilities: The directors are solely responsible for the information contained in the consolidated financial statements and have determined that the NZ IFRS RDR framework used is appropriate to meet their needs and for the purpose that the financial statements were prepared.",
        "The consolidated financial statements were prepared exclusively for your benefit, for the purpose described above. We do not accept responsibility to any other person for the contents of the financial statements.",
        "No Audit or Review Engagement Undertaken: Our procedures use accounting expertise to undertake the compilation of the consolidated financial statements from information provided by you. Our procedures do not include verification or validation procedures. No audit or review engagement has been performed and accordingly no assurance is expressed.",
        "Independence: We have no involvement with the Group other than for the preparation of financial statements and management reports and offering advice based on the financial information provided, and the preparation of income tax returns.",
        "Disclaimer: We have compiled these consolidated financial statements based on information provided which has not been subject to an audit or review engagement. Accordingly, we do not accept any responsibility for the reliability, accuracy or completeness of the compiled financial information contained in the financial statements. Nor do we accept any liability of any kind whatsoever, including liability by reason of negligence, to any person for losses incurred as a result of placing reliance on these financial statements.",
        "This compilation engagement was performed in accordance with SRS-2 Compilation Engagements."]:
        para(doc, t)
    para(doc, "\nHarbourline Chartered Accountants Limited\nT. Fairweather CA, Director\nHamilton\n8 August 2025", bold=False)
    doc.add_page_break()
    # ---- SoCI
    p1 = pl(2025)
    h(doc, "Consolidated Statement of Comprehensive Income for the year ended 31 March 2025", 1)
    order = ["Revenue", "Cost of sales", "Gross profit", "Other income", "Other gains/(losses)", "Employee benefits expense", "Depreciation and amortisation",
             "Occupancy expenses", "Distribution expenses", "Impairment of trade receivables", "Administration expenses", "Operating profit", "Finance income",
             "Finance costs", "Profit before income tax", "Income tax expense", "Profit for the year",
             "Exchange differences on translation of foreign operation (OCI, may be reclassified)", "Total comprehensive income",
             "Profit attributable to owners of the parent", "Profit attributable to non-controlling interest",
             "TCI attributable to owners of the parent", "TCI attributable to non-controlling interest"]
    notes = {"Revenue": "5", "Income tax expense": "7", "Finance costs": "6", "Employee benefits expense": "6"}
    rows = [["NZD", "Note", "2025", "2024"]] + [[k.replace(" (OCI, may be reclassified)", " - items that may be reclassified to profit or loss"), notes.get(k, ""), fmt(p1[k]), fmt(PL24[k])] for k in order]
    table(doc, rows, [9.5, 1.2, 3, 3], bold_rows=(3, 12, 15, 17, 19))
    # ---- SoCE
    doc.add_page_break()
    h(doc, "Consolidated Statement of Changes in Equity for the year ended 31 March 2025", 1)
    s24 = consolidated_summary(2024); s25 = consolidated_summary(2025)
    re23 = s24["re_close"] - PL24["Profit attributable to owners of the parent"] + 120000
    nci23 = s24["nci"] - 14900 + 25000
    hdr = ["NZD", "Share capital", "SBP reserve", "FCTR", "Retained earnings", "Owners total", "NCI", "Total equity"]
    def line(lbl, sc, sbp, fctr, re, nci):
        own = sc + sbp + fctr + re
        return [lbl, fmt(sc), fmt(sbp), fmt(fctr), fmt(re), fmt(own), fmt(nci), fmt(own + nci)]
    rows = [hdr,
            line("Balance at 1 April 2023", 1000000, 0, 0, re23, nci23),
            line("Profit for the year", 0, 0, 0, 206000, 14900),
            line("Other comprehensive income", 0, 0, 1076, 0, 0),
            line("Dividends", 0, 0, 0, -120000, -25000),
            line("Balance at 31 March 2024", 1000000, 0, s24["fctr"], s24["re_close"], s24["nci"]),
            line("Profit for the year", 0, 0, 0, p1["Profit attributable to owners of the parent"], p1["Profit attributable to non-controlling interest"]),
            line("Other comprehensive income", 0, 0, TR[2025]["oci"], 0, 0),
            line("Share-based payments (note 17)", 0, SBP_ANNUAL, 0, 0, 0),
            line("Dividends (note 17)", 0, 0, 0, -150000, -30000),
            line("Balance at 31 March 2025", 1000000, s25["sbp"], s25["fctr"], s25["re_close"], s25["nci"])]
    table(doc, rows, [5, 2, 1.8, 1.6, 2.4, 2.4, 1.8, 2.4], bold_rows=(1, 5, 10))
    # ---- SoFP
    doc.add_page_break()
    h(doc, "Consolidated Statement of Financial Position as at 31 March 2025", 1)
    b1, b0 = bs(2025), bs(2024)
    order = ["Cash and cash equivalents", "Trade and other receivables", "Inventories", "Income tax refundable", "Total current assets",
             "Property, plant and equipment", "Right-of-use assets", "Goodwill", "Other intangible assets", "Listed equity investments (FVTPL)",
             "Derivative financial instruments (asset)", "Deferred tax asset", "Total non-current assets", "Total assets",
             "Bank overdraft", "Trade and other payables", "Employee entitlements", "Income tax payable", "Borrowings - current",
             "Lease liabilities - current", "Total current liabilities", "Borrowings - non-current", "Lease liabilities - non-current",
             "Derivative financial instruments (liability)", "Deferred tax liability", "Total non-current liabilities", "Total liabilities", "Net assets",
             "Share capital", "Share-based payment reserve", "Foreign currency translation reserve", "Retained earnings",
             "Equity attributable to owners of the parent", "Non-controlling interest", "Total equity"]
    notes = {"Cash and cash equivalents": "8", "Trade and other receivables": "9", "Inventories": "10", "Property, plant and equipment": "11",
             "Goodwill": "12", "Other intangible assets": "12", "Right-of-use assets": "13", "Lease liabilities - current": "13",
             "Lease liabilities - non-current": "13", "Borrowings - non-current": "15", "Derivative financial instruments (asset)": "15",
             "Deferred tax asset": "7", "Trade and other payables": "16", "Non-controlling interest": "18", "Share-based payment reserve": "17"}
    rows = [["NZD", "Note", "2025", "2024"]] + [[k, notes.get(k, ""), fmt(b1[k]), fmt(b0[k])] for k in order]
    idx = [i + 1 for i, k in enumerate(order) if k.startswith("Total") or k in ("Net assets", "Equity attributable to owners of the parent")]
    table(doc, rows, [9.5, 1.2, 3, 3], bold_rows=tuple(idx))
    para(doc, "For and on behalf of the Board, who authorised these financial statements for issue on 8 August 2025.\n\nDaniel Hollister, Director            Graham Oakes, Director")
    # ---- Cash flow
    doc.add_page_break()
    h(doc, "Consolidated Statement of Cash Flows for the year ended 31 March 2025", 1)
    cf, rec, _ = cash_flow(2025)
    net24 = CF24["op"] + CF24["capex"] + CF24["proceeds"] + CF24["lease"] + CF24["div_owners"] + CF24["div_nci"]
    rows = [["NZD", "2025", "2024"],
            ["Net cash from operating activities (note 23)", fmt(cf["Net cash from operating activities"]), fmt(CF24["op"])],
            ["Purchase of property, plant and equipment", fmt(cf["Purchase of property, plant and equipment"]), fmt(CF24["capex"])],
            ["Proceeds from disposal of property, plant and equipment", fmt(cf["Proceeds from disposal of PPE"]), fmt(0)],
            ["Net cash from investing activities", fmt(cf["Net cash from investing activities"]), fmt(CF24["capex"])],
            ["Principal elements of lease payments", fmt(cf["Principal elements of lease payments"]), fmt(CF24["lease"])],
            ["Dividends paid to owners of the parent", fmt(cf["Dividends paid to owners of the parent"]), fmt(CF24["div_owners"])],
            ["Dividends paid to non-controlling interest", fmt(cf["Dividends paid to non-controlling interest"]), fmt(CF24["div_nci"])],
            ["Net cash from financing activities", fmt(cf["Net cash from financing activities"]), fmt(CF24["lease"] + CF24["div_owners"] + CF24["div_nci"])],
            ["Net increase in cash and cash equivalents", fmt(cf["Net increase/(decrease) in cash"]), fmt(net24)],
            ["Cash and cash equivalents at 1 April", fmt(cf["Cash and cash equivalents at beginning of year (net of overdraft)"]), fmt(CF24["open"])],
            ["Effect of exchange rate changes", fmt(cf["Effect of exchange rate changes on cash"]), fmt(CF24["fx"])],
            ["Cash and cash equivalents at 31 March (net of overdraft)", fmt(cf["Cash and cash equivalents at end of year (net of overdraft)"]), fmt(CF24["open"] + net24 + CF24["fx"])]]
    table(doc, rows, [10, 3, 3], bold_rows=(1, 4, 8, 12))
    para(doc, f"Operating cash flows include income tax paid of {fmt(-cf['  of which income tax paid'])} and interest paid (including lease interest) of {fmt(-cf['  of which interest paid (incl. lease interest)'])}.", italic=True)
    # ---- Notes
    doc.add_page_break()
    h(doc, "Notes to the Consolidated Financial Statements", 1)
    N = [
        ("1. Reporting entity", "Totara Point Holdings Limited (the Company) is a limited liability company incorporated and domiciled in New Zealand and registered under the Companies Act 1993. The consolidated financial statements comprise the Company and its subsidiaries (together, the Group). The Group is a for-profit entity."),
        ("2. Basis of preparation", "The consolidated financial statements are general purpose financial statements prepared in accordance with New Zealand Generally Accepted Accounting Practice (NZ GAAP). They comply with New Zealand equivalents to International Financial Reporting Standards Reduced Disclosure Regime (NZ IFRS RDR) and other applicable Financial Reporting Standards as appropriate for Tier 2 for-profit entities. The Group is eligible to report under Tier 2 as it does not have public accountability and is not a large for-profit public sector entity. The Group is not required by legislation to prepare general purpose financial statements; they are prepared to meet the requirements of the Tasman Build Supplies Limited shareholders' agreement and the Aotea Commercial Bank facility agreement. The financial statements are presented in New Zealand dollars (NZD), the Company's functional currency, rounded to the nearest dollar. They have been prepared on a historical cost basis except for listed equity investments and derivative financial instruments, which are measured at fair value."),
        ("3. Significant accounting policies", None),
        ("3.1 Basis of consolidation", "Subsidiaries are entities controlled by the Group. Intragroup balances and transactions, and unrealised gains arising from intragroup transactions, are eliminated. Unrealised profit in inventory is eliminated with deferred tax recognised at the buyer's tax rate. Non-controlling interests (NCI) are measured at their proportionate share of the acquiree's identifiable net assets at the acquisition date."),
        ("3.2 Business combinations and goodwill", "Business combinations are accounted for using the acquisition method. Acquisition-related costs are expensed. Goodwill is measured as the consideration transferred plus NCI less the fair value of identifiable net assets. Goodwill is not amortised and is tested for impairment annually."),
        ("3.3 Foreign currency", "Transactions in foreign currencies are translated at spot rates; monetary items are retranslated at the closing rate with differences in profit or loss. The assets and liabilities of Ridgeway Joinery Australia Pty Ltd (functional currency AUD) are translated at the closing rate, income and expenses at the average rate for the year (which approximates transaction-date rates), and equity at historical rates. Resulting exchange differences are recognised in other comprehensive income and accumulated in the foreign currency translation reserve (FCTR)."),
        ("3.4 Revenue", "Revenue from the sale of joinery and building supplies is recognised at a point in time when control passes to the customer, generally on delivery (joinery) or at the point of sale (trade counter). Revenue is measured excluding GST and net of rebates and returns."),
        ("3.5 Inventories", "Inventories are measured at the lower of cost (weighted average) and net realisable value."),
        ("3.6 Property, plant and equipment", "PPE is measured at cost less accumulated depreciation and impairment. Depreciation is straight line: buildings 50 years; plant and equipment 3-15 years; motor vehicles 6-8 years; leasehold improvements over the shorter of useful life and lease term. Land is not depreciated."),
        ("3.7 Intangible assets", "Software is capitalised where it meets the recognition criteria of NZ IAS 38; training and data conversion costs are expensed. Software is amortised over 5 years from when available for use. Customer relationships acquired in a business combination are amortised over 5 years."),
        ("3.8 Leases", "The Group recognises a right-of-use asset and lease liability at lease commencement. The liability is measured at the present value of lease payments discounted at the incremental borrowing rate and remeasured for index-based rent changes using an unchanged discount rate. Short-term and low-value leases are expensed. The factory lease between the Company and Ridgeway Joinery Limited is eliminated on consolidation."),
        ("3.9 Financial instruments", "Trade receivables, cash and intercompany loans are measured at amortised cost. Expected credit losses on trade receivables are measured using the simplified approach (lifetime ECL) via a provision matrix. Listed equity investments are measured at fair value through profit or loss. The interest rate swap is a derivative not designated as a hedge and is measured at fair value through profit or loss. Trade payables and borrowings are measured at amortised cost."),
        ("3.10 Employee benefits and share-based payments", "Liabilities for annual leave are recognised for services rendered up to reporting date. Equity-settled share options granted by the Company to employees of a subsidiary are measured at grant-date fair value and expensed over the vesting period with a corresponding increase in equity."),
        ("3.11 Income tax", "Income tax comprises current and deferred tax. Deferred tax is recognised on temporary differences using the balance sheet liability method at tax rates enacted at reporting date (NZ 28%, Australia 25%). New Zealand group entities are separate taxpayers and deferred tax assets and liabilities are not offset between entities."),
        ("3.12 GST", "The financial statements are prepared on a GST-exclusive basis except receivables and payables which include GST."),
        ("4. Critical judgements and estimates", "Key judgements: classification of the factory arrangement as a periodic tenancy within the group; lease term for the Te Rapa store (renewal option not reasonably certain); goodwill impairment of the Tasman Build Supplies cash-generating unit; expected credit losses; and the fair value of the interest rate swap (bank valuation)."),
    ]
    for t, body in N:
        h(doc, t, 2)
        if body:
            para(doc, body)
    # Note 5 revenue
    h(doc, "5. Revenue", 2)
    rev = lambda fy: {"RJL": -FINAL["RJL"][fy]["SALES"], "TBS": -FINAL["TBS"][fy]["SALES"], "RJA": -TR[fy]["tb"]["SALES"]}
    r25 = rev(2025)
    table(doc, [["NZD", "2025", "2024"], ["Joinery manufacturing (NZ)", fmt(r25["RJL"]), fmt(3352000)], ["Building supplies retail", fmt(r25["TBS"]), fmt(4198000)],
                ["Joinery distribution (Australia)", fmt(r25["RJA"]), fmt(862300)], ["Total revenue", fmt(sum(r25.values())), fmt(8412300)]], [9, 3, 3], bold_rows=(4,))
    h(doc, "6. Expenses", 2)
    g = lambda k: WS[2025][2].get(k, 0)
    table(doc, [["NZD", "2025"], ["Wages and salaries", fmt(g("WAGES"))], ["Share-based payment expense", fmt(g("SBP_EXP"))],
                ["Depreciation - PPE", fmt(g("DEP"))], ["Amortisation - customer relationships", fmt(g("AMORT_CR"))], ["Depreciation - right-of-use asset", fmt(g("ROU_DEP"))],
                ["Interest - bank borrowings", fmt(g("INT_EXP"))], ["Interest - lease liabilities", fmt(g("LEASE_INT"))],
                ["Directors' fees", fmt(g("DIR_FEES"))], ["Accounting fees - Harbourline (compilation and tax)", fmt(g("ACCT"))]], [9, 3])
    h(doc, "7. Income tax", 2)
    p = pl(2025)
    table(doc, [["NZD", "2025"], ["Current tax", fmt(p["_tax_current"])], ["Deferred tax", fmt(p["_tax_deferred"])], ["Income tax expense", fmt(-p["Income tax expense"])],
                ["Profit before tax", fmt(p["Profit before income tax"])], ["Tax at 28%", fmt(p["Profit before income tax"] * 0.28)],
                ["Effect of non-deductible / non-assessable items, Australian rate and consolidation adjustments", fmt(-p["Income tax expense"] - p["Profit before income tax"] * 0.28)],
                ["Net deferred tax asset at 31 March", fmt(bs(2025)["Deferred tax asset"] - bs(2025)["Deferred tax liability"])]], [11, 3])
    h(doc, "8-10. Cash, receivables and inventories", 2)
    table(doc, [["NZD", "2025", "2024"], ["Cash at bank", fmt(b1["Cash and cash equivalents"]), fmt(b0["Cash and cash equivalents"])],
                ["Bank overdraft (Tasman Build Supplies)", fmt(-b1["Bank overdraft"]), fmt(-b0["Bank overdraft"])],
                ["Trade receivables", fmt(b1["Trade receivables (gross)"]), fmt(b0["Trade receivables (gross)"])],
                ["Allowance for expected credit losses", fmt(b1["Allowance for expected credit losses"]), fmt(b0["Allowance for expected credit losses"])],
                ["Prepayments", fmt(b1["Prepayments"]), fmt(b0["Prepayments"])], ["Inventories (net of unrealised intragroup profit)", fmt(b1["Inventories"]), fmt(b0["Inventories"])]], [9, 3, 3])
    h(doc, "11. Property, plant and equipment", 2)
    c = WS[2025][2]; c0 = WS[2024][2]
    rows = [["NZD", "Land", "Buildings", "Plant & equipment", "Motor vehicles", "Leasehold impr.", "Total"]]
    def cls(cc, k1, k2=None):
        return cc.get(k1, 0) + (cc.get(k2, 0) if k2 else 0)
    keys = [("LAND", None), ("BLDG", "BLDG_AD"), ("PLANT", "PLANT_AD"), ("VEH", "VEH_AD"), ("FITOUT", "FITOUT_AD")]
    rows.append(["Cost 31 March 2025"] + [fmt(c.get(k, 0)) for k, _ in keys] + [fmt(sum(c.get(k, 0) for k, _ in keys))])
    rows.append(["Accumulated depreciation"] + [fmt(c.get(a, 0) if a else 0) for _, a in keys] + [fmt(sum(c.get(a, 0) for _, a in keys if a))])
    rows.append(["Carrying amount 31 March 2025"] + [fmt(cls(c, k, a)) for k, a in keys] + [fmt(b1["Property, plant and equipment"])])
    rows.append(["Carrying amount 31 March 2024"] + [fmt(cls(c0, k, a)) for k, a in keys] + [fmt(b0["Property, plant and equipment"])])
    table(doc, rows, [5, 2, 2.2, 2.4, 2.2, 2.2, 2.2], bold_rows=(3,))
    para(doc, f"Depreciation for the year {fmt(c.get('DEP', 0))}. Additions {fmt(28000)} (POS hardware, Tasman Build Supplies). Land and buildings at 18 Rimu Industrial Way are subject to a registered first mortgage in favour of Aotea Commercial Bank.")
    h(doc, "12. Goodwill and intangible assets", 2)
    table(doc, [["NZD", "2025", "2024"], ["Goodwill - Tasman Build Supplies CGU", fmt(ACQ["goodwill"]), fmt(ACQ["goodwill"])],
                ["Customer relationships - cost", fmt(ACQ["cust_rel"]), fmt(ACQ["cust_rel"])], ["Customer relationships - accumulated amortisation", fmt(-cr_aa(2025)), fmt(-cr_aa(2024))],
                ["Carrying amount - other intangible assets", fmt(b1["Other intangible assets"]), fmt(b0["Other intangible assets"])]], [9, 3, 3])
    para(doc, "Goodwill arose on the acquisition of 75% of Tasman Build Supplies Limited on 1 April 2022 for cash consideration of $1,050,000. The recoverable amount of the CGU was determined on a value-in-use basis; no impairment was identified.")
    h(doc, "13. Leases", 2)
    ly = lease_year(2025); ly0 = lease_year(2024)
    table(doc, [["NZD", "2025", "2024"], ["Right-of-use asset - Te Rapa store", fmt(ly["rou_nbv"]), fmt(ly0["rou_nbv"])],
                ["Lease liability - current", fmt(ly["current"]), fmt(ly0["current"])], ["Lease liability - non-current", fmt(ly["noncurrent"]), fmt(ly0["noncurrent"])],
                ["Interest on lease liability", fmt(ly["interest"]), ""], ["Depreciation of right-of-use asset", fmt(ly["dep"]), ""], ["Total cash outflow for leases", fmt(ly["payments"]), ""]], [9, 3, 3])
    para(doc, "The Te Rapa store lease commenced 1 April 2022 for 9 years with one 6-year right of renewal (not included in the lease term). Rent is reviewed to CPI on 1 October 2025 and 2028. Ridgeway Joinery Australia Pty Ltd occupies warehouse space on a monthly basis (short-term lease, expensed).")
    h(doc, "14. Financial instruments", 2)
    table(doc, [["NZD", "2025"], ["Financial assets at amortised cost (cash, trade receivables)", fmt(b1["Cash and cash equivalents"] + b1["Trade receivables (gross)"] + b1["Allowance for expected credit losses"])],
                ["Financial assets at FVTPL - listed equities", fmt(b1["Listed equity investments (FVTPL)"])], ["Financial assets at FVTPL - interest rate swap", fmt(b1["Derivative financial instruments (asset)"])],
                ["Financial liabilities at amortised cost (overdraft, payables excl. GST, borrowings, leases)", fmt(b1["Bank overdraft"] + b1["Trade and other payables"] + WS[2025][2].get("GST", 0) + 900000 + ly["liability"])]], [11, 3])
    h(doc, "15. Borrowings and derivatives", 2)
    para(doc, "Aotea Commercial Bank commercial loan $900,000 (2024: $900,000), interest-only, floating rate, secured by first mortgage over 18 Rimu Industrial Way and a general security agreement over all Group assets, with cross-guarantees from Ridgeway Joinery Limited. The facility expires on 30 June 2026. Covenants: tangible equity ratio not less than 40%; interest cover (EBITDA excluding the effect of NZ IFRS 16 / interest) not less than 3.0 times. The Group complied with all covenants. The Company has an interest rate swap (notional $600,000, pay fixed 4.85%, receive BKBM, maturing 30 June 2028) measured at fair value: asset $2,600 (2024: $9,800).")
    h(doc, "16-18. Payables, equity and non-controlling interest", 2)
    para(doc, "Share capital comprises 1,000,000 fully paid ordinary shares. Dividends of $150,000 ($0.15 per share) were paid in the year (2024: $120,000). Share options: on 1 April 2024 the Company granted 50,000 options to the general manager of Ridgeway Joinery Limited, exercisable at $4.00, vesting on 31 March 2027 subject to continued employment. Grant date fair value $2.40 per option. Expense recognised $40,000 (2024: nil). No options were forfeited, exercised or expired.")
    para(doc, f"NCI represents the 25% interest in Tasman Build Supplies Limited held by the M & R Tane Family Trust. NCI share of profit {fmt(p['Profit attributable to non-controlling interest'])}; dividends paid to NCI $30,000; NCI at 31 March 2025 {fmt(b1['Non-controlling interest'])}.")
    h(doc, "19. Subsidiaries", 2)
    table(doc, [["Subsidiary", "Country", "Principal activity", "Ownership 2025", "Ownership 2024", "Balance date"],
                ["Ridgeway Joinery Limited", "New Zealand", "Joinery manufacture", "100%", "100%", "31 March"],
                ["Tasman Build Supplies Limited", "New Zealand", "Building supplies retail", "75%", "75%", "31 March"],
                ["Ridgeway Joinery Australia Pty Ltd", "Australia", "Joinery distribution", "100%", "100%", "30 June (31 March reporting pack)"]], [4.5, 2.2, 3.5, 2, 2, 3])
    h(doc, "20. Related parties", 2)
    para(doc, "Directors' fees of $60,000 were paid to Graham Oakes and Mere Hollister. Key management personnel compensation (directors, Group CFO and subsidiary general managers) totalled $612,000. Transactions between the Company and its subsidiaries are eliminated on consolidation. Daniel Hollister is a trustee of the Hollister Family Trust.")
    h(doc, "21. Contingencies and commitments", 2)
    para(doc, "Ridgeway Joinery Limited and the Company have provided cross-guarantees to Aotea Commercial Bank. There were no other contingent liabilities at 31 March 2025 (2024: nil). Capital commitments: Ridgeway Joinery Limited had committed to an ERP system implementation estimated at $150,000 (2024: nil).")
    h(doc, "22. Events after the reporting date", 2)
    para(doc, "There were no significant events after the reporting date.")
    h(doc, "23. Reconciliation of profit to net cash from operating activities", 2)
    rows = [["NZD", "2025"]] + [[k, fmt(v)] for k, v in rec.items()]
    table(doc, rows, [11, 3], bold_rows=(len(rows) - 1,))
    d = os.path.join(BASE, "01_Prior_Year_FY2025"); os.makedirs(d, exist_ok=True)
    doc.save(os.path.join(d, "Totara_Point_Group_Consolidated_FS_FY2025_SIGNED.docx"))


def engagement_letter():
    doc = Document(); set_base(doc)
    para(doc, "HARBOURLINE CHARTERED ACCOUNTANTS LIMITED", bold=True, size=14)
    para(doc, "Level 3, 55 Victoria Street, Hamilton 3204  |  harbourline-ca.example  |  07 000 0000", size=8)
    para(doc, "\n2 September 2026\n\nThe Directors\nTotara Point Holdings Limited\nLevel 1, 18 Rimu Industrial Way\nTe Rapa, Hamilton 3200\n\nAttention: Daniel Hollister (Chair) and Priya Ramanathan (Group CFO)")
    para(doc, "Engagement letter - compilation of consolidated and entity financial statements for the year ended 31 March 2026", bold=True)
    secs = [
        ("Purpose", "This letter confirms our understanding of the terms and objectives of our engagement and replaces our letter dated 12 June 2024. It has been updated because the Group's facility agreement with Aotea Commercial Bank was renewed in April 2026 with new reporting requirements, and because of the group's Australian subsidiary."),
        ("Scope of services", "You have requested that we: (a) compile the consolidated general purpose financial statements of Totara Point Holdings Limited and its subsidiaries for the year ended 31 March 2026 in accordance with NZ IFRS Reduced Disclosure Regime (Tier 2 for-profit); (b) compile special purpose financial statements for each of Totara Point Holdings Limited, Ridgeway Joinery Limited and Tasman Build Supplies Limited to meet the requirements of the Tax Administration (Financial Statements - Minimum Requirements) Order 2014; (c) prepare the group consolidation reporting pack translation of Ridgeway Joinery Australia Pty Ltd (Australian statutory reporting is performed by Rocklea Bookkeeping & Tax and is excluded); (d) prepare the 2026 income tax returns for the three New Zealand companies; and (e) prepare a covenant compliance certificate calculation for the directors to sign and submit to Aotea Commercial Bank."),
        ("Purpose and intended users", "The consolidated financial statements are prepared for the directors, the shareholders of the Company, the minority shareholder of Tasman Build Supplies Limited (the M & R Tane Family Trust) under clause 14 of the shareholders' agreement, and Aotea Commercial Bank under the facility agreement. The bank requires the consolidated financial statements and compliance certificate by 15 December 2026 (extended from 31 July 2026)."),
        ("Applicable standard", "Our engagement will be conducted in accordance with SRS-2 Compilation Engagements issued by Chartered Accountants Australia and New Zealand. We will apply our expertise in accounting and financial reporting to assist you in the preparation and presentation of the financial information. We will comply with relevant ethical requirements, including the Code of Ethics."),
        ("No audit or review", "A compilation engagement is not an assurance engagement. We are not required to verify the accuracy or completeness of the information you provide. Accordingly we will not express an audit opinion or a review conclusion. Our engagement cannot be relied upon to disclose fraud, error or non-compliance with laws and regulations."),
        ("Responsibilities of the directors", "You are responsible for: the reliability, accuracy and completeness of the accounting records; the selection of NZ IFRS RDR as the financial reporting framework; providing us with all relevant information, including each entity's trial balance, fixed asset register, aged receivables and payables, intercompany schedules, loan and lease agreements, share option documentation, bank and broker confirmations, legal correspondence and minutes, in a timely manner; and for the final financial statements. Information must be provided for all entities at the group reporting date of 31 March 2026 (including Ridgeway Joinery Australia Pty Ltd, whose statutory year ends 30 June)."),
        ("Our responsibilities", "We will compile the financial statements from the information you provide, propose adjusting journal entries where we become aware that the information is incomplete, inaccurate or otherwise unsatisfactory, and bring to your attention any matters that indicate the financial statements may be misleading. If you do not agree to make such amendments we may withdraw from the engagement."),
        ("Group matters", "Consolidation adjustments will be prepared by us, including elimination of intercompany balances and transactions, unrealised profit in inventory, non-controlling interest, foreign currency translation of the Australian subsidiary, and goodwill and customer relationships arising on the acquisition of Tasman Build Supplies Limited. Intercompany balances must be reconciled by management before submission. Differences that are not resolved will be raised with you and may delay completion."),
        ("Timetable", "Information request (PBC list) issued 8 October 2026; client information due 23 October 2026; draft consolidated financial statements 27 November 2026; directors' review and approval 7 December 2026; bank submission by 15 December 2026."),
        ("Fees", "Our fee estimate is $38,500 plus GST (2025: $31,000), based on information being complete and intercompany balances reconciled when submitted. Additional work caused by incomplete or superseded information will be charged at standard hourly rates."),
        ("Ownership of documents and confidentiality", "Working papers remain our property. We will not disclose information to the bank or the minority shareholder except the final signed financial statements and compliance certificate, unless you instruct us to."),
        ("Agreement", "Please sign and return a copy of this letter to confirm your agreement."),
    ]
    for t, b in secs:
        para(doc, t, bold=True)
        para(doc, b)
    para(doc, "\nYours faithfully\n\nT. Fairweather CA\nDirector, Harbourline Chartered Accountants Limited\n\nEngagement manager: Kate Lindqvist CA")
    para(doc, "\nAcknowledged and agreed on behalf of Totara Point Holdings Limited and its subsidiaries:\n\nSigned: D. Hollister      Name: Daniel Hollister, Director      Date: 9 September 2026")
    para(doc, "\nAll entities, people and figures in this document are fictitious.", italic=True, size=8)
    d = os.path.join(BASE, "00_Engagement_Admin"); os.makedirs(d, exist_ok=True)
    doc.save(os.path.join(d, "Engagement_Letter_FY2026_Totara_Point_Group_SIGNED.docx"))


if __name__ == "__main__":
    py_fs()
    engagement_letter()
