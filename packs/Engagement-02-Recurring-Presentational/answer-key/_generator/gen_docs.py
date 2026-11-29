import os, sys
from docx import Document
from docx.shared import Pt
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.lib import colors
from model import *

OUT = sys.argv[1]
CO = "Ridgeline Surveying & Planning Limited"

# ------------------------------------------------ Engagement letter (docx)
d = Document()
st = d.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(10.5)
def para(t, bold=False):
    p = d.add_paragraph(); r = p.add_run(t); r.bold = bold; return p
para("Pohutukawa Partners Chartered Accountants", True)
para("Level 4, 35 Devonport Road, Tauranga 3110  |  07 571 0000  |  hello@pohutukawa-partners.example")
para("5 October 2026")
para("The Directors\nRidgeline Surveying & Planning Limited\nLevel 2, 88 Cameron Road\nTauranga 3110")
para("Attention: Aroha Tane and Mark Fitzgerald")
para("Engagement letter: compilation of financial statements and income tax return for the year ended 31 March 2026", True)
for h, body in [
    ("1. Purpose", "This letter confirms our understanding of the terms and objectives of our engagement and the nature and limitations of the services we will provide. It replaces our letter dated 12 May 2025."),
    ("2. Scope of services", "We will compile, in accordance with Service Engagement Standard SRS-2 Compilation Engagements issued by the New Zealand Auditing and Assurance Standards Board, special purpose financial statements of Ridgeline Surveying & Planning Limited for the year ended 31 March 2026 from information you provide. The financial statements will be prepared using the Special Purpose Financial Reporting Framework for use by For-profit Entities (SPFR for FPEs) issued by Chartered Accountants Australia and New Zealand, applying tax-based accounting policies, and will meet the minimum requirements of the Tax Administration (Financial Statements) Order 2014. We will also prepare the company's IR4 income tax return and imputation return. The financial statements are intended for the directors and Inland Revenue."),
    ("3. Our responsibilities", "We will apply our expertise in accounting and financial reporting to compile the financial statements. We will comply with relevant ethical requirements, including the Code of Ethics for Assurance Practitioners. A compilation is not an assurance engagement: we are not required to verify the accuracy or completeness of the information you provide, and we will not express an audit opinion or a review conclusion. If we become aware that information supplied is incorrect, incomplete or otherwise unsatisfactory, we will ask you to provide additional or corrected information. If you do not do so, we may withdraw from the engagement."),
    ("4. Your responsibilities", "You are responsible for: the reliability, accuracy and completeness of the accounting records; providing us with all information relevant to the financial statements in a timely manner, including information about events after balance date; determining that the special purpose framework is acceptable; approving the financial statements; and ensuring that documents such as directors' resolutions accurately record the date on which decisions were made. Resolutions and other records must not be backdated."),
    ("5. Adjustments and presentation", "We will provide you with a schedule of adjusting journal entries to be posted in your Xero file at 31 March 2026 so that your ledger agrees with the financial statements. Presentation reclassifications (for example, splitting loans between current and non-current, or presenting an overdrawn bank account as a liability) are made in our workpapers only and do not need to be posted."),
    ("6. Report", "Our compilation report will be attached to the financial statements. It will state that the statements were compiled in accordance with SRS-2, that no audit or review has been performed, and that the statements were prepared for the specified purpose. The report may not be appropriate for any other purpose."),
    ("7. Fees", "Our fee for the financial statements and income tax returns for the year ended 31 March 2026 is estimated at $9,200 plus GST, based on the information being complete and reconciled when provided. Additional work (for example, correcting bookkeeping errors, reconstructing the bank reconciliation, or advising on the Coastline Developments matter) will be charged at our standard hourly rates."),
    ("8. Timetable", "We request the year-end information pack by 31 October 2026. The income tax return is due on 31 March 2027 under our extension of time."),
    ("9. Other matters", "Our standard terms of business (attached) apply. Please sign and return a copy of this letter to confirm your agreement."),
]:
    para(h, True); para(body)
para("Yours faithfully\n\nSarah Whitfield CA\nPartner, Pohutukawa Partners Chartered Accountants")
para("Acknowledged on behalf of Ridgeline Surveying & Planning Limited:\n\nSigned: A M Tane (Director)    Date: 7 October 2026\nSigned: M J Fitzgerald (Director)    Date: 7 October 2026")
p = os.path.join(OUT, "client-pack", "01-Engagement"); os.makedirs(p, exist_ok=True)
d.save(os.path.join(p, "Engagement-Letter-FY2026-signed.docx"))

# ------------------------------------------------ Letters / documents (PDF)
ss = getSampleStyleSheet()
P = ParagraphStyle("p", parent=ss["BodyText"], fontSize=9.5, leading=13)
H = ParagraphStyle("h", parent=ss["Heading2"], fontSize=12)
def pdf(path, blocks):
    doc = SimpleDocTemplate(path, pagesize=A4, leftMargin=22 * mm, rightMargin=22 * mm, topMargin=20 * mm, bottomMargin=20 * mm)
    s = []
    for b in blocks:
        if isinstance(b, list):
            t = Table(b, colWidths=[85 * mm, 75 * mm]); t.setStyle(TableStyle([("FONT", (0, 0), (-1, -1), "Helvetica", 9), ("GRID", (0, 0), (-1, -1), 0.3, colors.grey)]))
            s.append(t)
        elif b.startswith("#"):
            s.append(Paragraph(b[1:], H))
        else:
            s.append(Paragraph(b, P))
        s.append(Spacer(1, 2.5 * mm))
    doc.build(s)

L = os.path.join(OUT, "client-pack", "05-Supporting-Documents"); os.makedirs(L, exist_ok=True)
pdf(os.path.join(L, "Insurance-Renewal-Schedule-2026-27.pdf"), [
    "#Business Package & Professional Indemnity - Renewal Schedule",
    "Insured: Ridgeline Surveying & Planning Limited  |  Broker: Bay Insurance Brokers Ltd  |  Policy BPK-448120",
    [["Period of insurance", "1 February 2026 to 31 January 2027"], ["Professional indemnity (limit $2,000,000)", "$9,450.00"],
     ["Material damage & business interruption", "$3,980.00"], ["Public liability ($2,000,000)", "$1,420.00"], ["Statutory liability", "$750.00"],
     ["Total premium (excl GST)", "$15,600.00"], ["GST", "$2,340.00"], ["Total payable", "$17,940.00"], ["PI excess (each and every claim)", "$5,000.00"],
     ["Paid", "Direct debit 3 February 2026"]],
    "Motor vehicle insurance is held under a separate fleet policy (monthly direct debit)."])
pdf(os.path.join(L, "Deed-of-Postponement-TaneFamilyTrust-2023.pdf"), [
    "#Deed of Postponement", "Dated 1 July 2023", "Parties: Aroha Mere Tane and Bryce Moana Trustee Services Limited as trustees of the TANE FAMILY TRUST (Lender) and RIDGELINE SURVEYING & PLANNING LIMITED (Borrower).",
    "1. The Lender has advanced $80,000 to the Borrower, bearing interest at 6% per annum payable monthly.",
    "2. The Lender agrees that it will not demand repayment of any part of the principal before <b>30 June 2026</b> (the Postponement Date), and postpones its rights to those of Harbour Bank under its general security agreement until that date.",
    "3. After the Postponement Date the advance is repayable on demand.", "4. Any extension must be in writing signed by both parties.",
    "Signed by the trustees and by the Borrower's directors."])
pdf(os.path.join(L, "Deed-of-Postponement-Extension-Oct2026.pdf"), [
    "#Deed of Variation - Postponement", "Dated 12 October 2026",
    "The parties to the Deed of Postponement dated 1 July 2023 agree that clause 2 is varied by replacing \"30 June 2026\" with \"30 June 2028\". The advance has been repayable on demand since 1 July 2026 and the Lender has not demanded repayment.",
    "Signed: A M Tane (trustee); Bryce Moana Trustee Services Limited (trustee); A M Tane & M J Fitzgerald (directors of the Borrower)."])
pdf(os.path.join(L, "Liquidators-First-Report-KaimaiHomes.pdf"), [
    "#Kaimai Homes Limited (In Liquidation) - Liquidators' First Report", "Date of appointment: 14 May 2026 (by special resolution of shareholders)",
    "Liquidators: R. Patel and K. O'Brien, Insolvency Partners Bay of Plenty",
    "Estimated unsecured creditors: $1,240,000. Secured creditor (bank) is expected to suffer a shortfall. Based on current information the liquidators do not anticipate any distribution to unsecured creditors.",
    "Creditor record: Ridgeline Surveying & Planning Limited - claim $11,385.00 (invoices 10391 dated 14/11/2025 and 10417 dated 19/01/2026)."])
pdf(os.path.join(L, "Letter-of-Claim-CoastlineDevelopments-Oct2026.pdf"), [
    "#Sharp & Kelly Lawyers - Without Prejudice Save as to Costs", "21 October 2026", "To: The Directors, Ridgeline Surveying & Planning Limited",
    "We act for Coastline Developments Ltd in relation to its residential development at 412 Omokoroa Road. Your company set out the boundary pegs for lots 3 to 9 in November 2025. A subsequent survey has found the retaining wall along the western boundary was constructed 0.6m inside the neighbouring title, in reliance on your set-out.",
    "Our client's costs of removing and rebuilding the wall and associated delays are estimated at <b>$85,000</b>. We invite your proposals for settlement within 20 working days, failing which proceedings may be issued.",
    "Note on file (A Tane, 23/10/2026): We checked our field data - our pegs were correct, the builder's string line was off a neighbour's fence. Notified PI insurer 22/10/2026 (claim 26-PI-0912). Excess $5k."])
pdf(os.path.join(L, "Directors-Resolution-Dividend-dated-31Mar2026.pdf"), [
    "#Ridgeline Surveying & Planning Limited - Resolution of the Board of Directors", "Date: 31 March 2026",
    "Dividend: The Board resolves, pursuant to section 107 of the Companies Act 1993 and having been satisfied on reasonable grounds that the company will immediately after the distribution satisfy the solvency test, to pay a fully imputed dividend of <b>$72,000</b> ($72.00 per share) to shareholders on the register at 31 March 2026, to be credited to shareholder current accounts.",
    "Solvency certificate: The directors who voted in favour certify that, in their opinion, the company will immediately after the distribution satisfy the solvency test.",
    "Signed: A M Tane  ____________     M J Fitzgerald ____________",
    "<font size=7 color='grey'>Document properties: created 18/11/2026 14:02 by Aroha Tane; template 'Board resolution - generic.docx'</font>"])
pdf(os.path.join(L, "Hilux-Sale-Agreement-Oct2025.pdf"), [
    "#Vehicle Sale Agreement", "Date: 22 October 2025", "Vendor: Ridgeline Surveying & Planning Limited (GST 118-552-907)  |  Purchaser: Graham Marsh, Te Puna",
    "Vehicle: 2021 Toyota Hilux SR5, registration NBR214, odometer 148,220 km", "Price: $21,275.00 including GST ($18,500.00 + GST $2,775.00)",
    "Paid by bank transfer 22 October 2025. Tax invoice 10402 issued."])
pdf(os.path.join(L, "Office-Lease-Summary.pdf"), [
    "#Deed of Lease - Summary of Key Terms", "Landlord: Harbourside Property Holdings Ltd  |  Tenant: Ridgeline Surveying & Planning Limited",
    "Premises: Level 2, 88 Cameron Road, Tauranga", [["Commencement", "1 July 2022"], ["Term", "6 years (expiry 30 June 2028)"],
    ["Right of renewal", "One further term of 3 years"], ["Rent from 1 July 2024", "$96,000 + GST per annum, payable monthly in advance"],
    ["Rent reviews", "Market review on renewal only"], ["Make good", "Tenant to remove fit-out at expiry if required by landlord"]]])
print("docs ok")
pdf(os.path.join(L, "Coastal-Savings-Interest-Certificate-FY2026.pdf"), [
    "#Coastal Savings Bank - Annual Interest Certificate", "Year ended 31 March 2026",
    "Account holder: Ridgeline Surveying & Planning Limited  |  Account 0274-118832 Business Saver  |  IRD 118-552-907",
    [["Gross interest paid", "$3,150.00"], ["Resident withholding tax deducted (28%)", "$882.00"], ["Net interest credited", "$2,268.00"],
     ["RWT exemption on file", "No"]]])
print("cert ok")
