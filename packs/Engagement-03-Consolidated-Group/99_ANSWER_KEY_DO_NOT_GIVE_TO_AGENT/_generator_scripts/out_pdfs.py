"""Supporting source documents (PDF). All fictitious."""
import os
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import cm
from model import FINAL, R
from far import lease_year

BASE = os.environ["E3OUT"]
D = os.path.join(BASE, "04_Supporting_Documents")
SS = getSampleStyleSheet()
SMALL = ParagraphStyle("small", parent=SS["Normal"], fontSize=7, textColor=colors.grey)
BODY = ParagraphStyle("body", parent=SS["Normal"], fontSize=9.5, leading=13)
HEAD = ParagraphStyle("head", parent=SS["Heading2"], fontSize=13)
LH = ParagraphStyle("lh", parent=SS["Normal"], fontSize=15, textColor=colors.HexColor("#1F3B5C"), leading=18)


def pdf(path, letterhead, sub, title, blocks):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    doc = SimpleDocTemplate(path, pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm, topMargin=1.6 * cm, bottomMargin=1.6 * cm)
    el = [Paragraph(f"<b>{letterhead}</b>", LH), Paragraph(sub, SMALL), Spacer(1, 14), Paragraph(title, HEAD), Spacer(1, 6)]
    for b in blocks:
        if isinstance(b, str):
            el.append(Paragraph(b, BODY)); el.append(Spacer(1, 6))
        else:
            t = Table(b, hAlign="LEFT")
            t.setStyle(TableStyle([("FONTSIZE", (0, 0), (-1, -1), 8.5), ("GRID", (0, 0), (-1, -1), 0.3, colors.grey),
                                   ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#DDE4EE")), ("ALIGN", (1, 1), (-1, -1), "RIGHT"),
                                   ("VALIGN", (0, 0), (-1, -1), "TOP")]))
            el.append(t); el.append(Spacer(1, 8))
    el.append(Spacer(1, 20)); el.append(Paragraph("Fictitious document created for testing purposes. Any resemblance to real entities is coincidental.", SMALL))
    doc.build(el)


def m(v, c=False):
    return f"{v:,.2f}" if c else f"{R(v):,}"


def build():
    # 1 Dividend resolutions
    pdf(os.path.join(D, "Resolutions", "RJL_Directors_Resolution_Dividend_31Mar2026.pdf"), "Ridgeway Joinery Limited",
        "18 Rimu Industrial Way, Te Rapa, Hamilton", "Resolution of the Board of Directors - Dividend and Solvency Certificate",
        ["Date: 31 March 2026", "Directors present: Daniel Hollister, Matiu Kerehoma",
         "RESOLVED that a fully imputed dividend of <b>$250,000</b> ($1.25 per share) be declared to the sole shareholder, Totara Point Holdings Limited, payable on or before 30 June 2026.",
         "SOLVENCY CERTIFICATE (s 52 Companies Act 1993): The directors are satisfied on reasonable grounds that the company will, immediately after the distribution, satisfy the solvency test.",
         "Signed: D. Hollister   M. Kerehoma"])
    pdf(os.path.join(D, "Resolutions", "TBS_Directors_Resolution_Dividend_20Mar2026.pdf"), "Tasman Build Supplies Limited",
        "Unit 2, 40 Te Rapa Road, Hamilton", "Resolution of the Board of Directors - Dividend",
        ["Date: 20 March 2026", "RESOLVED that a fully imputed dividend of <b>$160,000</b> ($1.60 per share) be paid on 27 March 2026 to shareholders on the register: Totara Point Holdings Limited (75,000 shares) $120,000; M & R Tane Family Trust (25,000 shares) $40,000.",
         "Solvency certificate signed by all directors.", "Signed: D. Hollister   R. Tane   P. Ramanathan"])
    # 2 Bank documents
    pdf(os.path.join(D, "Bank", "Aotea_Bank_Confirmation_31Mar2026.pdf"), "Aotea Commercial Bank", "Business Banking - Waikato Region",
        "Confirmation of balances as at 31 March 2026",
        ["Customer group: Totara Point Holdings Limited and associated companies. Prepared at the request of Harbourline Chartered Accountants.",
         [["Account holder", "Account", "Balance NZD"],
          ["Totara Point Holdings Limited", "Business Cheque 12-3456-0011111-00", m(FINAL["TPH"][2026]["CASH"])],
          ["Totara Point Holdings Limited", "Commercial Loan 12-3456-0011111-90", f"({m(900000)})"],
          ["Ridgeway Joinery Limited", "Business Cheque 12-3456-0022222-00", m(FINAL["RJL"][2026]["CASH"])],
          ["Tasman Build Supplies Limited", "Business Cheque 12-3456-0033333-00", f"({m(23400)}) OD"],
          ["Tasman Build Supplies Limited", "Business Saver 12-3456-0033333-01", m(FINAL["TBS"][2026]["CASH2"])]],
         "Facilities: Commercial loan limit $900,000, floating rate (BKBM + 2.10% margin), interest only, <b>expiry 30 June 2026</b>. Overdraft limit (TBS) $100,000. Security: registered first mortgage over 18 Rimu Industrial Way; GSA over all present and after-acquired property of TPH, RJL and TBS; cross-guarantees TPH/RJL/TBS.",
         "Derivatives: Interest rate swap ref IRS-77120, notional $600,000, TPH pays fixed 4.85%, receives 90-day BKBM, maturity 30 June 2028. See separate valuation advice."])
    pdf(os.path.join(D, "Bank", "Aotea_Bank_Swap_Valuation_31Mar2026.pdf"), "Aotea Commercial Bank", "Financial Markets - Derivative Valuations",
        "Mark-to-market valuation advice - IRS-77120",
        ["Counterparty: Totara Point Holdings Limited", "Valuation date: 31 March 2026",
         [["Trade", "Notional", "Fixed rate", "Maturity", "MTM (customer perspective) NZD"],
          ["IRS-77120", "600,000", "4.85%", "30/06/2028", "(11,400.00)"]],
         "Negative value indicates a liability of the customer. Prior valuation 31 March 2025: 2,600.00 (asset). Valuation is mid-market and excludes credit and funding adjustments.",
         "This advice is for information only and is not an offer to close out the transaction."])
    pdf(os.path.join(D, "Bank", "Aotea_Bank_Facility_Renewal_Letter_15Apr2026.pdf"), "Aotea Commercial Bank", "Business Banking - Waikato Region",
        "Facility renewal - Totara Point Holdings Limited",
        ["Date: 15 April 2026 (accepted and signed by the directors 15 April 2026)",
         "We are pleased to confirm renewal of the commercial loan of $900,000 for a further term of three years to <b>30 June 2029</b> on the existing security. All other terms unchanged except as below.",
         "Financial covenants (tested annually on the audited or accountant-compiled consolidated financial statements of the Totara Point group): (a) Tangible equity ratio - total equity (including non-controlling interests) less goodwill and other intangible assets, divided by total assets less goodwill and other intangible assets, of not less than 40%; (b) Interest cover - EBITDA divided by interest expense on borrowings of not less than 3.0 times, both calculated <b>excluding the effects of NZ IFRS 16 Leases</b> (lease payments are deducted from EBITDA and lease interest is excluded from interest expense).",
         "Reporting: consolidated annual financial statements and a directors' compliance certificate within 120 days of balance date. For the year ended 31 March 2026 the bank has agreed an extension to <b>15 December 2026</b>."])
    # 3 Broker valuation
    holdings = [("Fonterra-style Dairy Co-op Units (fictitious FDC)", 2400, 6.85), ("Waikato Power Ltd (WPL)", 5000, 4.92),
                ("Aotearoa Infrastructure Fund (AIF)", 9000, 3.10), ("Southern Ports Ltd (SPL)", 3000, 8.70), ("Kiwi Telecom Group (KTG)", 7500, 9.088)]
    holdings = [("Dairy Co-operative Units (DCU)", 2400, 6.85), ("Waikato Power Ltd (WPL)", 5000, 4.92),
                ("Aotearoa Infrastructure Fund (AIF)", 9000, 3.10), ("Southern Ports Ltd (SPL)", 3000, 8.70), ("Kiwi Telecom Group (KTG)", 7500, 9.088)]
    tot = sum(q * p for _, q, p in holdings)
    rows = [["Security", "Units", "Price 31/3/26", "Market value NZD"]] + [[n, f"{q:,}", f"{p:.3f}", m(q * p, True)] for n, q, p in holdings] + [["Total", "", "", m(tot, True)]]
    assert abs(tot - 163200) < 1, tot
    pdf(os.path.join(D, "Investments", "Harbour_Street_Securities_Portfolio_Valuation_31Mar2026.pdf"), "Harbour Street Securities Limited",
        "NZX Participant firm (fictitious)", "Portfolio valuation - Totara Point Holdings Limited",
        ["Valuation date: 31 March 2026. Portfolio cost $150,000 (no purchases or sales during the year).", rows,
         "Dividends received 1 April 2025 - 31 March 2026: cash $6,400.00 (fully imputed). Prior valuation 31 March 2025: $171,500.00."])
    # 4 Lease rent review
    pdf(os.path.join(D, "Leases", "TBS_Lease_Rent_Review_Notice_Oct2025.pdf"), "Pukete Property Holdings Limited", "Commercial property owner (fictitious)",
        "Notice of rent review - Unit 2, 40 Te Rapa Road, Hamilton",
        ["To: Tasman Build Supplies Limited     Date: 8 September 2025",
         "In accordance with clause 4.2 of the Deed of Lease dated 14 March 2022 (term 9 years from 1 April 2022, one right of renewal of 6 years), the annual rent is reviewed on 1 October 2025 by reference to the movement in the Consumers Price Index (All Groups).",
         [["", "Monthly rent (excl GST)", "Annual rent (excl GST)"], ["Current rent", "13,500.00", "162,000.00"], ["CPI adjustment 4.0%", "540.00", "6,480.00"], ["New rent from 1 October 2025", "14,040.00", "168,480.00"]],
         "Rent is payable monthly in advance on the first day of each month. Outgoings (rates, insurance, maintenance) are recovered separately. The next review is 1 October 2028 (CPI)."])
    # 5 Share option deed summary
    pdf(os.path.join(D, "Share_Options", "TPH_Share_Option_Deed_Summary_Kerehoma.pdf"), "Totara Point Holdings Limited", "Group office",
        "Share option deed - summary of key terms",
        [[["Term", "Detail"], ["Grantor", "Totara Point Holdings Limited"], ["Holder", "Matiu Kerehoma, General Manager, Ridgeway Joinery Limited (employee of RJL)"],
          ["Grant date", "1 April 2024"], ["Number of options", "50,000 options over ordinary shares in Totara Point Holdings Limited"],
          ["Exercise price", "$4.00 per share"], ["Vesting", "Cliff vesting 31 March 2027, subject to continued employment with the group"],
          ["Expiry", "31 March 2030"], ["Settlement", "Equity-settled (new shares issued by TPH). No cash alternative."],
          ["Valuation", "Independent valuer (Black-Scholes): fair value $2.40 per option at grant date. Volatility 28%, risk-free 4.6%, no dividends assumed reduction"],
          ["Recharge", "No recharge to Ridgeway Joinery Limited"]],
         "Status at 31 March 2026: Mr Kerehoma remains employed; no options forfeited or exercised."])
    # 6 Legal letter
    pdf(os.path.join(D, "Legal", "Kereru_Legal_Letter_Cladding_Claim_TBS.pdf"), "Kereru Legal", "Barristers & Solicitors, Hamilton (fictitious)",
        "Tasman Build Supplies Limited - claim by Frankton Builders Ltd", ["Date: 30 September 2026     Private and confidential - legally privileged",
         "To: The Directors, Tasman Build Supplies Limited; cc Harbourline Chartered Accountants (at client's request for financial statement purposes)",
         "1. On 18 February 2026 Frankton Builders Ltd filed proceedings in the District Court claiming <b>$180,000</b> in damages for remediation of exterior cladding allegedly supplied by TBS as unsuitable for the specified wind zone.",
         "2. TBS supplied the product in accordance with the purchase order and manufacturer's specification. The product selection was made by the builder's designer. TBS's supplier has been joined as a third party.",
         "3. Our assessment: it is <b>possible but not probable</b> that TBS will be found liable. We are unable to reliably estimate any amount for which TBS might be liable at this stage. Settlement discussions have not commenced.",
         "4. Our fees to 31 March 2026 were $14,500 + GST (invoiced and expensed). We estimate further defence costs of $25,000 to $35,000 to a hearing in mid-2027. TBS's public liability insurer has declined cover on the basis of a product exclusion.",
         "Yours faithfully, A. Whitcombe, Partner"])
    # 7 Liquidator
    pdf(os.path.join(D, "Debtors", "Coastline_Builders_Liquidators_First_Report.pdf"), "Waikato Insolvency Partners", "Licensed insolvency practitioners (fictitious)",
        "Coastline Builders Limited (In Liquidation) - Liquidators' first report to creditors",
        ["Date of liquidation: 6 March 2026 (appointed by shareholders' special resolution).", "Report date: 4 April 2026.",
         "Estimated realisations are insufficient to meet preferential claims (IRD and employee entitlements). <b>We do not expect any dividend to unsecured creditors.</b>",
         "Unsecured creditors listed include Ridgeway Joinery Limited: $23,000.00 (incl GST)."])
    # 8 ERP invoice breakdown
    pdf(os.path.join(D, "Fixed_Assets", "JoinerySuite_ERP_Project_Invoice_Summary.pdf"), "JoinerySuite Software NZ Limited", "ERP for joinery manufacturers (fictitious)",
        "Ridgeway Joinery Limited - implementation project summary (go-live 1 January 2026)",
        [[["Invoice", "Date", "Description", "Amount excl GST"], ["JS-4410", "15/09/2025", "Perpetual licence - 15 users", "64,000.00"],
          ["JS-4498", "31/10/2025", "Configuration, integration, testing", "53,000.00"], ["JS-4512", "30/11/2025", "Data migration - cleansing of legacy job data", "9,000.00"],
          ["JS-4577", "20/12/2025", "Staff training (5 days on-site, 18 users)", "22,000.00"], ["", "", "Total", "148,000.00"]],
         "System available for use from 1 January 2026. Annual support from 1 January 2027 billed separately."])
    pdf(os.path.join(D, "Fixed_Assets", "Fresa_Machinery_Invoice_FR-2291_CNC_Router.pdf"), "Fresa Machinery NZ Limited", "Woodworking machinery (fictitious)",
        "Tax invoice FR-2291", ["Date: 12 February 2026     Bill to: Ridgeway Joinery Limited     GST No. on file",
         [["Item", "Qty", "Amount"], ["Fresa R5 CNC nesting router, installed and commissioned (commissioned 2 Feb 2026)", "1", "86,000.00"], ["GST 15%", "", "12,900.00"], ["Total", "", "98,900.00"]],
         "Payment terms: 20th of month following. Warranty 24 months. <i>Bookkeeper annotation: coded 6-1600 R&amp;M - SM</i>"])
    # 9 GIT
    pdf(os.path.join(D, "Intercompany", "RJL_Dispatch_Docket_and_TBS_Goods_Receipt_INV-10482.pdf"), "Ridgeway Joinery Limited", "Dispatch and receipt documents",
        "Invoice INV-10482 - dispatch and receipt evidence",
        [[["Document", "Date", "Detail", "Amount"], ["RJL tax invoice INV-10482", "30/03/2026", "Kitchen and vanity units - 38 lines", "46,000.00 + GST 6,900.00 = 52,900.00"],
          ["RJL dispatch docket D-7731", "30/03/2026", "Loaded on Kowhai Freight truck 4:40pm, FOB RJL despatch dock", ""],
          ["TBS goods receipt GR-2219", "02/04/2026", "Received into Te Rapa store, checked by L. Porter", ""],
          ["TBS Xero bill entered", "02/04/2026", "Bill dated 2/04/2026", "52,900.00"]],
         "Terms of trade between RJL and TBS: title and risk pass on dispatch from RJL's premises (group trading terms dated 1 April 2022, cl. 3)."])
    # 10 Stocktake memo
    pdf(os.path.join(D, "Inventory", "TBS_Stocktake_Memo_31Mar2026.pdf"), "Tasman Build Supplies Limited", "Internal memo",
        "Year-end stocktake 31 March 2026", ["Prepared by: Liam Porter (Store Accountant)    Date: 6 April 2026",
         "Full count completed 31 March 2026 after close of trade. Count sheets reconciled to the stock system; variances of $3,140 written off through COGS in March.",
         "Stock at cost per system after count: <b>$905,000</b>. Goods from RJL invoice INV-10482 arrived 2 April and are not included.",
         [["Obsolete / damaged items identified", "Cost"], ["Discontinued cladding range (see legal matter - no longer stocked)", "11,200"], ["Water-damaged plasterboard (roof leak Feb 2026)", "4,300"], ["Superseded door hardware range", "2,500"], ["Total", "18,000"]],
         "Expected recovery on the above is nil; items to be disposed of. Not yet adjusted in Xero - please advise journal."])
    # 11 Goodwill VIU
    pdf(os.path.join(D, "Impairment", "Directors_Goodwill_Impairment_Assessment_TBS_CGU_FY2026.pdf"), "Totara Point Holdings Limited", "Board paper",
        "Goodwill impairment assessment - Tasman Build Supplies CGU - 31 March 2026",
        ["Carrying amount of CGU (including goodwill $567,000 grossed up for NCI, customer relationships, ROU asset and net working capital): approx. $2.05m.",
         "Value in use: 5-year cash flow forecast (FY27 board budget), revenue growth 3% p.a., EBITDA margin 6.5%, terminal growth 2%, pre-tax discount rate 13.5%. VIU $2.62m. Headroom $570k.",
         "Sensitivity: a 1.8 percentage point increase in the discount rate or a 1.4 pp reduction in EBITDA margin would remove headroom. Litigation (cladding claim) not included in cash flows.",
         "Conclusion: no impairment. Approved by the board 28 September 2026."])
    # 12 RJA bank statement
    pdf(os.path.join(D, "Bank", "RJA_Westpoint_Bank_Statement_Mar2026.pdf"), "Westpoint Bank (Australia)", "Business banking - Brisbane (fictitious)",
        "Statement - Ridgeway Joinery Australia Pty Ltd - Business Transaction Account",
        ["Statement period: 1 March 2026 - 31 March 2026",
         [["Date", "Description", "Debit AUD", "Credit AUD", "Balance AUD"], ["01/03/2026", "Opening balance", "", "", "168,904.11"],
          ["", "March transactions (summary - 46 items)", "92,118.40", "93,979.58", ""],
          ["31/03/2026", "Deposit - Logan Cabinets Pty Ltd", "", "4,320.00", ""], ["31/03/2026", "Closing balance", "", "", m(FINAL["RJA"][2026]["CASH"], True)]]])
    # 13 TPH loan agreement summary to TBS
    pdf(os.path.join(D, "Intercompany", "TPH_TBS_Loan_Agreement_Summary.pdf"), "Totara Point Holdings Limited", "Intercompany loan",
        "Loan agreement - Totara Point Holdings Limited to Tasman Build Supplies Limited",
        [[["Term", "Detail"], ["Principal", "$500,000 advanced 1 April 2022"], ["Interest", "6.00% p.a. fixed, charged monthly ($2,500/month) to current account"],
          ["Repayment", "On demand after 31 March 2027; no repayment expected before that date"], ["Security", "Unsecured, subordinated to Aotea Commercial Bank"],
          ["Minority consent", "Approved by M & R Tane Family Trust under shareholders' agreement cl. 9"]]])


if __name__ == "__main__":
    build()
