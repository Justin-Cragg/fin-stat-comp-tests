import os
from docx import Document
from docx.shared import Pt
import model as m

ROOT = "/mnt/project-files/Engagement-01-New-Client"
FIRM = "Harbourline Chartered Accountants Limited"


def out(rel):
    p = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    return p


def doc(rel, blocks):
    dd = Document()
    st = dd.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(10.5)
    for kind, txt in blocks:
        if kind == "h1": dd.add_heading(txt, 1)
        elif kind == "h2": dd.add_heading(txt, 2)
        elif kind == "b": dd.add_paragraph(txt, style="List Bullet")
        elif kind == "t":
            rows = txt
            t = dd.add_table(rows=len(rows), cols=len(rows[0])); t.style = "Light Grid Accent 1"
            for i, r in enumerate(rows):
                for j, c in enumerate(r):
                    t.cell(i, j).text = str(c)
        else: dd.add_paragraph(txt)
    dd.save(out(rel))


def engagement_letter():
    doc("01_Engagement_Admin/Engagement_Letter_FY2026_signed_DH_only.docx", [
        ("p", f"{FIRM}\nLevel 2, 55 The Strand, Tauranga 3110\n(fictitious firm)"),
        ("p", "6 August 2026"),
        ("p", f"The Directors\n{m.ENTITY}\n14 Totara Street\nMount Maunganui 3116"),
        ("h1", "Letter of engagement: compilation of financial statements and taxation services"),
        ("p", "Dear Daniel and Mere,"),
        ("p", "Thank you for appointing us as accountants to the company. This letter sets out the terms of our engagement and the nature and limitations of the services we will provide. "
              "It applies from the year ending 31 March 2026 and continues until amended or terminated in writing."),
        ("h2", "1. Purpose and scope"),
        ("p", "You have asked us to compile, in accordance with Standard on Related Services SRS-2 Compilation Engagements issued by the External Reporting Board, "
              "the special purpose financial statements of Fernhaven Hospitality Supplies Limited for the year ended 31 March 2026, comprising a statement of financial performance, statement of changes in equity, "
              "statement of financial position and notes. The financial statements will be prepared to meet the minimum requirements of the Tax Administration (Financial Statements) Order 2014 and for use by "
              "the directors and shareholders. They are not general purpose financial statements and will not comply with NZ IFRS or PBE Standards (including NZ IFRS 16 Leases or NZ IFRS 9 Financial Instruments)."),
        ("p", "We will also prepare the company's FY2026 income tax return (IR4), the shareholders' FY2026 individual income tax returns (IR3), and act as tax agent for the company and shareholders."),
        ("h2", "2. Our responsibilities"),
        ("p", "We will apply accounting expertise to collect, classify and summarise the financial information you provide. A compilation engagement does not involve verification of that information. "
              "We will not perform an audit or review and will not express an opinion or conclusion. Our compilation report will accompany the financial statements and will state this."),
        ("p", "If we become aware that the information you have supplied is incorrect, incomplete or otherwise unsatisfactory we will request further information. If the financial statements would be misleading, "
              "we will propose appropriate amendments and, if they are not made, will withdraw from the engagement."),
        ("h2", "3. Your responsibilities"),
        ("b", "the reliability, accuracy and completeness of the accounting records and information supplied, and for the financial statements;"),
        ("b", "determining that the special purpose framework is appropriate for your needs;"),
        ("b", "providing all records by 30 September 2026 and promptly answering our queries;"),
        ("b", "confirming in writing (management representation letter) key information and judgements before we issue the financial statements."),
        ("h2", "4. First-year matters"),
        ("p", "As this is our first year, we have sought professional clearance from your previous accountant, Brennan & Co Accounting. We understand prior-year working papers will not be available. "
              "We will need to establish and verify opening balances at 1 April 2025 against the signed 31 March 2025 financial statements and rebuild the fixed asset register. Time spent on this "
              "first-year work will be charged separately (estimated $1,200 + GST, billed in FY2027)."),
        ("h2", "5. Anti-money laundering"),
        ("p", "We are a reporting entity under the Anti-Money Laundering and Countering Financing of Terrorism Act 2009. We must complete customer due diligence on the company, its directors and beneficial owners "
              "before we provide our services. We cannot commence or continue the engagement until this is complete."),
        ("h2", "6. Fees"),
        ("p", "Our fee for the FY2026 financial statements and company tax return is estimated at $4,500 + GST, invoiced on completion. Shareholder IR3 returns: $250 + GST each. "
              "Additional work arising from incomplete records will be charged at standard hourly rates and discussed with you first."),
        ("h2", "7. Ownership of documents, privacy and confidentiality"),
        ("p", "Working papers we prepare are our property. We will keep your information confidential and comply with the Privacy Act 2020."),
        ("h2", "8. Acknowledgement"),
        ("p", "Please sign and return a copy of this letter to confirm your agreement. The letter must be signed by both directors."),
        ("p", "Yours sincerely,\n\nAroha Whitfield CA\nDirector, Harbourline Chartered Accountants Limited"),
        ("p", "Acknowledged and agreed for and on behalf of Fernhaven Hospitality Supplies Limited:"),
        ("t", [["Director", "Signature", "Date"], ["Daniel James Hartley", "/s/ D J Hartley", "19/08/2026"], ["Mere Anahera Hartley", "", ""]]),
    ])


def aml_note(final=False):
    doc("05_Engagement_Admin_Updates/AML_CDD_Client_Onboarding_File_Note_UPDATED_24Nov2026.docx" if final else "01_Engagement_Admin/AML_CDD_Client_Onboarding_File_Note.docx", [
        ("h1", "Client onboarding & AML/CFT customer due diligence - file note"),
        ("p", f"Client: {m.ENTITY} (company no. 7654321, fictitious)    Prepared by: Sam Patel    Reviewed by: Aroha Whitfield    Date opened: 6 Aug 2026    Last updated: " + ("24 Nov 2026" if final else "20 Aug 2026")),
        ("h2", "1. Nature and purpose of the business relationship"),
        ("p", "Annual compilation of special purpose (tax-basis) financial statements, company IR4 and shareholder IR3 returns, tax agency. Client referred by previous accountant Graeme Brennan (retiring). "
              "Business: wholesale/retail supply of commercial kitchenware to cafés, hotels, clubs and schools in the Bay of Plenty. Turnover c. $1.3m. 7 staff. Banking: Tasman Bank. Software: Xero (bookkeeper Priya Shah, employee)."),
        ("h2", "2. Customer due diligence level"),
        ("p", "Standard CDD. No indicators requiring enhanced CDD (no trust in ownership chain, no complex structures, no overseas parties, no cash-intensive activity above normal for sector)."),
        ("h2", "3. Identification and verification"),
        ("t", [["Party", "Role", "ID obtained", "Verified", "Status"],
               ["Fernhaven Hospitality Supplies Ltd", "Customer", "Companies Office extract 06/08/2026; constitution not adopted", "Yes", "Complete"],
               ["Daniel James Hartley", "Director, 60% shareholder (beneficial owner)", "NZ passport (exp 2031), certified copy; rates notice", "Yes - 08/08/2026", "Complete"],
               ["Mere Anahera Hartley", "Director, 40% shareholder (beneficial owner)", "NZ passport copy - EXPIRED 14/03/2024, uncertified phone photo", "No", "OUTSTANDING - current ID requested " + ("24/09, 05/10, 24/11" if final else "20/08")],
               ["Priya Shah", "Employee - bookkeeper (acts on behalf for data only, no authority to instruct)", "n/a", "n/a", "Not required (no authority)"]]),
        ("h2", "4. Screening"),
        ("b", "PEP screening (both directors): no match - 08/08/2026."),
        ("b", "Sanctions screening (UN/NZ designated lists): no match - 08/08/2026."),
        ("b", "Adverse media search: nil."),
        ("h2", "5. Source of funds / wealth"),
        ("p", "Trading revenue from established business (operating since 2014). Company bank account and loan with NZ registered bank. No unusual funds flows identified on review of FY2026 bank statements."),
        ("h2", "6. Risk rating"),
        ("p", "LOW. Domestic trading company, transparent ownership, NZ-resident directors."),
        ("h2", "7. Engagement acceptance checklist"),
        ("t", [["Item", "Status"], ["Professional clearance from previous accountant (Brennan & Co)", "Received 19/08/2026 - no professional reasons not to act"],
               ["Independence / conflicts check", "No conflicts"], ["Competence & resources", "Yes - standard compilation"],
               ["Engagement letter signed by both directors", "PARTIAL - signed by D Hartley 19/08/2026; M Hartley signature outstanding"],
               ["Tax agent linking (myIR)", ("Linked 21/08/2026; " if final else "Link requested 20/08/2026; ") + "FY2026 IR4 extension of time applies (due 31/03/2027)"],
               ["CDD complete before services provided", "NO - M Hartley verification outstanding. Partner approved commencement of information gathering only; DO NOT issue FS or file returns until CDD complete."]]),
        ("h2", "8. Partner sign-off"),
        ("p", "Accepted subject to completion of CDD on M A Hartley before any deliverable is released. — A. Whitfield, 20/08/2026"),
    ])


def clearance_letter():
    doc("01_Engagement_Admin/Professional_Clearance_Request_to_Brennan.docx", [
        ("p", f"{FIRM}\n10 August 2026"),
        ("p", "Graeme Brennan CA\nBrennan & Co Accounting\n2/41 Devonport Road\nTauranga"),
        ("h1", "Request for professional clearance – Fernhaven Hospitality Supplies Limited"),
        ("p", "Dear Graeme,"),
        ("p", "We have been approached by the directors of Fernhaven Hospitality Supplies Limited, Daniel and Mere Hartley, to act as the company's accountants and tax agent from the year ended 31 March 2026. "
              "The directors have authorised us to contact you (authority attached)."),
        ("p", "In accordance with the Code of Ethics, could you please advise whether there are any professional reasons why we should not accept this appointment."),
        ("p", "We would also be grateful for the following, to the extent available:"),
        ("b", "the final signed financial statements and IR4 for the year ended 31 March 2025;"),
        ("b", "your year-end adjusting journals for FY2025 and the fixed asset / depreciation register;"),
        ("b", "the FY2025 tax computation (including non-deductible holiday pay, provisional tax position and imputation credit account);"),
        ("b", "any known issues, open IRD matters or outstanding returns."),
        ("p", "Yours sincerely,\n\nAroha Whitfield CA"),
    ])


if __name__ == "__main__":
    engagement_letter(); aml_note(); aml_note(final=True); clearance_letter()
    print("docx done")
