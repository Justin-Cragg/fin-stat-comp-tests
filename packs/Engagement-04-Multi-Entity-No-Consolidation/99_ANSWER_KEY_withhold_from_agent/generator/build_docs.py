import os, json, shutil
from email.message import EmailMessage
from email.utils import format_datetime, make_msgid
from datetime import datetime, timezone, timedelta
from docx import Document
from docx.shared import Pt
from xl import *
from fs import *
from meta import *
from build_xlsx import P, E, Y, FULL, SECNAME, py_final_tb
from render_fs import FS

NZST = timezone(timedelta(hours=12))

# ====================================================== engagement letters
LETTERS = {
 "WJL": dict(to="The Director, Whitcombe Joinery Limited", sign=["Mark Whitcombe, Director"], fee=8500,
             returns="IR4 company income tax return, imputation return (IR8), and dividend RWT reconciliation"),
 "WFT": dict(to="The Trustees, Whitcombe Family Trust", sign=["Mark Whitcombe, Trustee","Helen Whitcombe, Trustee","Grant Ferris for Tasman Independent Trustees Limited, Trustee"], fee=4600,
             returns="IR6 trust income tax return including beneficiary distribution schedule and the trust disclosure requirements (settlements, distributions, settlors, beneficiaries)"),
 "WPL": dict(to="The Directors, Whitcombe Property Limited", sign=["Mark Whitcombe, Director","Helen Whitcombe, Director"], fee=2800,
             returns="IR7 look-through company return with owner allocation schedules (IR7L) for each owner"),
 "WHP": dict(to="The Partners, M & H Whitcombe Partnership", sign=["Mark Whitcombe, Partner","Helen Whitcombe, Partner"], fee=1200,
             returns="IR7 partnership return with partner allocation schedules (IR7P), including residential rental ring-fencing workings"),
}
def letter(k):
    e = ENT[k]; L = LETTERS[k]
    d = Document(); st = d.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(10.5)
    d.add_heading(FIRM["name"], level=1); d.add_paragraph(FIRM["addr"] + " | " + FIRM["partner_email"])
    d.add_paragraph("3 April 2026"); d.add_paragraph(L["to"] + "\n" + e["addr"])
    d.add_paragraph(f"Dear {'Trustees' if k=='WFT' else ('Mark and Helen' if k!='WJL' else 'Mark')},")
    d.add_heading(f"Engagement letter - {e['name']} - year ended 31 March 2026", level=2)
    secs = [
     ("Purpose", "This letter confirms the terms on which we will act for you. It replaces our letter dated 2 April 2025 and continues until amended or terminated in writing."),
     ("Scope of services", f"1. Compile special purpose financial statements for {e['name']} for the year ended 31 March 2026 in accordance with Service Engagement Standard SRS-2 Compilation Engagements issued by the External Reporting Board / NZICA.\n"
       f"2. Prepare and file the {L['returns']}.\n3. Prepare year-end adjusting journals for posting by your bookkeeper (Petley Bookkeeping Services).\n"
       "4. Reconcile balances and transactions with the other Whitcombe family entities for which we act (Whitcombe Joinery Limited, Whitcombe Family Trust, Whitcombe Property Limited and M & H Whitcombe Partnership). Each entity will have its own financial statements; no consolidated or combined financial statements will be prepared."),
     ("Financial reporting framework", f"The financial statements will be prepared on a special purpose basis: {e['framework']}. They will not be general purpose financial statements and will not comply with NZ IFRS or PBE Standards (for example, NZ IFRS 16 Leases and NZ IFRS 2 Share-based Payment will not be applied). They are intended for taxation purposes and for {'the trustees and beneficiaries' if k=='WFT' else ('the partners' if k=='WHP' else 'the owners / shareholder')}, and our compilation report will say so."),
     ("Your responsibilities", "You are responsible for the reliability, accuracy and completeness of the accounting records and for providing all information relevant to the engagement on a timely basis, including information about related parties, commitments, contingencies, legal claims and events after balance date. You are responsible for the financial statements and for approving them."),
     ("Our responsibilities and limitations", "A compilation engagement is not an audit or review and we will not express any assurance. We will not verify the information you give us, but if we become aware that information is incorrect, incomplete or unsatisfactory we will bring it to your attention and request further information. We are not responsible for detecting fraud or error."),
     ("Timetable", "Information requested by 15 May 2026. Draft financial statements by 31 July 2026" + (" (Kahu Bank covenant reporting requires Whitcombe Joinery Limited's statements by 31 July 2026)." if k=='WJL' else ".") + " Returns filed under our extension of time by 31 March 2027."),
     ("Fees", f"Our estimated fee is ${L['fee']:,} plus GST, based on the information being complete and reconciled. Additional work (for example correcting records, responding to Inland Revenue enquiries, or legal claim matters) will be charged at standard hourly rates."),
     ("Other", "Our standard terms of business (enclosed) apply, including privacy, document retention (7 years), professional indemnity, and the NZICA Code of Ethics. Our liability is limited as set out in those terms."),
    ]
    for h, t in secs:
        d.add_heading(h, level=3)
        for para in t.split("\n"): d.add_paragraph(para)
    d.add_paragraph("Please sign and return a copy of this letter to confirm your agreement.")
    d.add_paragraph(f"Yours faithfully\n\n{FIRM['partner']}\nPartner, {FIRM['name']}")
    d.add_heading("Acknowledgement", level=3)
    d.add_paragraph(f"I/we acknowledge and agree to the terms of this letter on behalf of {e['name']}.")
    for s in L["sign"]: d.add_paragraph(f"\n______________________________   Date: ____________\n{s}")
    d.save(P("00_Engagement_Admin", f"Engagement_Letter_FY2026_{k}_{e['name'].replace(' ','_').replace('&','and')}.docx"))

# ====================================================== emails
EMAILS = []
def mail(fname, frm, to, subj, dt, body, cc=None, reply_to_idx=None, attach=None):
    m = EmailMessage()
    m["From"] = f"{frm['name']} <{frm['email']}>"; m["To"] = ", ".join(f"{t['name']} <{t['email']}>" for t in to)
    if cc: m["Cc"] = ", ".join(f"{t['name']} <{t['email']}>" for t in cc)
    m["Subject"] = subj; m["Date"] = format_datetime(dt); mid = make_msgid(domain="whitcombe-scenario.example"); m["Message-ID"] = mid
    if reply_to_idx is not None:
        parent = EMAILS[reply_to_idx]; m["In-Reply-To"] = parent["Message-ID"]
        m["References"] = (parent.get("References","") + " " + parent["Message-ID"]).strip()
    if attach: body += "\n\nAttachments: " + "; ".join(attach)
    m.set_content(body, cte="7bit")
    EMAILS.append(m)
    with open(P("06_Correspondence", fname), "wb") as f: f.write(bytes(m))
    return len(EMAILS)-1

def d(y,mo,da,h=9,mi=0): return datetime(y,mo,da,h,mi,tzinfo=NZST)
PRIYA = dict(name=FIRM["manager"], email=FIRM["manager_email"]); BEN = dict(name=FIRM["senior"], email=FIRM["senior_email"])
RANGI = dict(name=FIRM["partner"], email=FIRM["partner_email"]); SHARON = BOOKKEEPER

def emails():
    wjt = E["WJL"]
    i0 = mail("01_2026-04-03_Priya_to_Whitcombes_FY2026_engagement_and_info_request.eml", PRIYA, [MARK, HELEN],
        "Whitcombe group - FY2026 year end: engagement letters and information request", d(2026,4,3,10,12),
f"""Hi Mark and Helen,

Hope the Easter break treated you well. It's that time again - attached are our engagement letters for the four entities for the year ended 31 March 2026:

 - Whitcombe Joinery Limited
 - Whitcombe Family Trust (needs all three trustees to sign, including Grant at Tasman Independent Trustees)
 - Whitcombe Property Limited (LTC)
 - M & H Whitcombe Partnership

Each entity gets its own set of financial statements - as in previous years there's no consolidation - but we do need every balance between the entities to agree before we sign any of them off.

Could Sharon please send us by 15 May:
 1. Trial balances for all four Xero files at 31 March 2026
 2. March 2026 bank statements for every account (incl. the USD account and the trust's Harbour Brokerage statement)
 3. Debtors and creditors listings for the Joinery
 4. Stocktake sheets (raw materials and WIP) and the leave liability report
 5. Fixed asset additions/disposals (the new beam saw and the Navara sale)
 6. Loan statements (Kahu Finance, both Kahu mortgages) and the term deposit RWT certificate
 7. Dividend resolution and any trustee resolutions/deeds signed during the year
 8. Anything unusual - legal letters, new contracts, leases, staff share arrangements etc.

Also a reminder that the Joinery's accounts are needed for Kahu Bank by 31 July.

Kind regards
Priya Natarajan | Client Manager | {FIRM['name']}
""", cc=[SHARON], attach=[f"Engagement_Letter_FY2026_{k}.docx" for k in ("WJL","WFT","WPL","WHP")])
    i1 = mail("02_2026-04-06_Helen_reply_signed_letters_rental_queries.eml", HELEN, [PRIYA],
        "RE: Whitcombe group - FY2026 year end: engagement letters and information request", d(2026,4,6,19,47),
"""Hi Priya,

Signed letters attached for the Joinery, Property and the rental. The trust one has gone to Grant.

A couple of things on the rental (Totara St):
 - We had to put a heat pump in for the Healthy Homes rules in October ($4,800) and in November we redid the kitchen ($14,500) because the old one was literally falling apart. Sharon has put both through repairs which I assume is right since we were just replacing what was there?
 - Mark and I have agreed that from this year he'll take 60% of the rental and me 40%, because I'm earning more now with the part-time admin work and it makes more sense tax-wise. Sharon has a copy of the paperwork. Can you do the accounts on that basis?

Thanks!
Helen
""", reply_to_idx=i0, attach=["WJL letter signed.pdf","WPL letter signed.pdf","WHP letter signed.pdf"])
    i2 = mail("03_2026-04-09_Grant_Ferris_trust_letter_and_distribution_plan.eml", TIT, [PRIYA],
        "Whitcombe Family Trust - engagement letter and FY2026 distributions", d(2026,4,9,11,5),
"""Dear Priya,

Please find the trust engagement letter attached, signed by all three trustees.

At our trustees' meeting the family indicated they'd like the FY2026 distributions to be along the lines of: Helen $30,000, Sophie $20,000 (Sophie's uni costs have been advanced through the year so this would largely clear her account) and $5,000 for Ava - she's 14 now and Mark and Helen would like to start building up some savings for her. The rest to be retained. Could you confirm there are no issues with that before we draft the resolution? We'd plan to sign in late June once the accounts are close.

Also for your file: Mark and Helen signed a deed forgiving $40,000 of the settlor loan on 15 March - Olivia Brandt prepared it. I'm not sure the bookkeeper has it.

Regards
Grant Ferris
Tasman Independent Trustees Limited
""", attach=["WFT engagement letter - signed.pdf"])
    i3 = mail("04_2026-04-14_Mark_Ridgeview_claim_options_forklift.eml", MARK, [PRIYA], "Couple of things for the Joinery accounts", d(2026,4,14,6,52),
"""Morning Priya,

Few things before I forget:

1. Ridgeview. You'll remember the Ridgeview Terraces job. Their lawyer has sent a letter claiming $28k for the kitchens (delamination). Olivia at Brandt Moana has looked at it and reckons it was their plumber flooding the units, not us. Letter and her advice attached. Should we put the full $28k in the accounts as a provision to be safe? I figure if it's an expense it saves us some tax as well.

2. Tama. We gave Tama (production manager) options over 5,000 shares in October to keep him - he can buy at $3 a share from 2028. The valuer said shares are worth $6.40. Do we have to put something through the accounts for that?

3. Forklift. We're renting a new electric forklift from Nelson Forklift Hire since July - $1,150 a month for 3 years. Sharon read that leases now have to go on the balance sheet as an asset and a loan? Do we have to do that?

4. The new beam saw arrived in December and the old Navara ute was sold in September for $14k + GST.

5. JoinCAD - we bought the full licence in August ($24k) - it's software so I assume it's just an expense.

Cheers
Mark
""", attach=["Coleridge Haig letter 16 Feb 2026.pdf","Brandt Moana opinion 9 April 2026.pdf","Share option deed - Tama.pdf","NFH rental agreement.pdf"])
    i4 = mail("05_2026-05-12_Sharon_year_end_pack_all_entities.eml", SHARON, [PRIYA], "Whitcombe year end pack - all 4 entities", d(2026,5,12,16,30),
f"""Hi Priya,

Year-end pack for the Whitcombes attached - all four TBs plus the backup. All bank accounts are reconciled in Xero.

Joinery
 - Stocktake summary total $196,400 (raw materials $114,300 + WIP $82,100). Sheets attached.
 - FAR updated - I've put the new saw in for the full year and depreciation done on everything.
 - Navara proceeds went to sundry income. JoinCAD went to computer expenses.
 - Kowhai Homes went into liquidation - still in debtors, haven't written it off.
 - The Brunnwald invoice is in at the invoice-date rate.
 - Dividend: posted $72k to dividends paid, $55k paid from bank, $12k to trust current account, $5k RWT payable.

Trust
 - Bank statement attached (WFT_KahuBank_Statement_Mar2026.csv).
 - Harbour Brokerage converted - workings attached.
 - Dividend income $55,000 (per bank).

Property & rental - nothing unusual. Intercompany summary attached - all agreed!

Helen's 60/40 paperwork for the rental is attached too.

I've also put in the payroll summary for the year, the March power bill (it turned up after I'd closed March off) and the invoice for the estimator's new laptop.

Thanks
Sharon
{BOOKKEEPER['firm']}
""", attach=["WJL_Invoice_Network_Tasman_Power_Mar2026.pdf", "WJL_Invoice_Laptop_Richmond_Computer_Centre.pdf", "WJL_Payroll_Summary_FY2026.xlsx", "WJL_TB_FY2026_Unadjusted.xlsx","WFT_TB_FY2026_Unadjusted.xlsx","WPL_TB_FY2026_Unadjusted.xlsx","WHP_TB_FY2026_Unadjusted.xlsx",
             "WJL_Stocktake_31Mar2026.xlsx","WJL_Fixed_Asset_Register_FY2026_from_client.xlsx","WJL_Aged_Receivables_31Mar2026.xlsx","WJL_Aged_Payables_31Mar2026.xlsx",
             "WJL_Payroll_Leave_Liability_31Mar2026.xlsx","WJL_Insurance_Schedule_31Mar2026.xlsx","WFT_KahuBank_Statement_Mar2026.csv",
             "WFT_Harbour_Brokerage_NZD_Conversion_by_bookkeeper.xlsx","Bookkeeper_Intercompany_Summary_31Mar2026.xlsx","WHP_DRAFT_Variation_60-40_unsigned.pdf",
             "(plus bank, loan statements and invoices for each entity)"])
    i5 = mail("06_2026-05-13_Sharon_proposed_journal_March_rent.eml", SHARON, [PRIYA], "Quarry Rd March rent - journal to fix?", d(2026,5,13,9,14),
"""Hi Priya,

When I was doing the intercompany I noticed Property has the March rent invoice (INV-0312, $9,200) as a debtor but Joinery doesn't have the bill - Mark says it never landed in the Joinery inbox, it was paid on 3 April.

To make them match I was going to post this in Whitcombe Property Ltd:

   Dr 4000 Rent received            8,000.00
   Dr 2100 GST payable              1,200.00
       Cr 1100 Accounts receivable - WJL   9,200.00
   (reverse March rent - not recorded by tenant)

Then both sides are nil. OK to post?

Sharon
""", cc=[MARK])
    i6 = mail("07_2026-05-14_Ben_to_Sharon_trust_bank_statement_wrong_period.eml", BEN, [SHARON], "Whitcombe Family Trust - bank statement query", d(2026,5,14,14,2),
"""Hi Sharon,

Thanks for the pack. The trust bank statement file (WFT_KahuBank_Statement_Mar2026.csv) is for March 2025 - the period line says 01/03/2025 - 31/03/2025 and the closing balance is $18,400, which is last year's figure. Could you please send the March 2026 statement?

Thanks
Ben Ashby | Senior Accountant | Kahikatea & Rowe
""", cc=[PRIYA])
    i7 = mail("08_2026-05-15_Sharon_corrected_trust_bank_statement.eml", SHARON, [BEN], "RE: Whitcombe Family Trust - bank statement query", d(2026,5,15,8,41),
"""Sorry Ben - wrong download! Correct one attached (WFT_KahuBank_Statement_Mar2026_CORRECTED.csv). You'll see the $55k dividend from the Joinery on 30 March.

Sharon
""", reply_to_idx=i6, cc=[PRIYA], attach=["WFT_KahuBank_Statement_Mar2026_CORRECTED.csv"])
    i8 = mail("09_2026-05-20_Helen_60-40_variation.eml", HELEN, [PRIYA], "RE: Totara St split", d(2026,5,20,20,15),
"""Hi Priya, here's the variation I typed up for the 60/40. We haven't got round to signing it yet - we'll do it when we next see you - but please use 60/40 for this year's accounts as that's what we agreed back in April last year.

Helen
""", reply_to_idx=i1, attach=["WHP_DRAFT_Variation_60-40_unsigned.pdf"])
    i9 = mail("10_2026-06-02_Mark_trust_dividend_query.eml", MARK, [PRIYA], "Trust dividend", d(2026,6,2,7,30),
"""Priya - Sharon tells me she's put the trust's dividend income in as $55k because that's what went into the trust's bank account. The other $12k is still sitting in the Joinery. That's right isn't it? Easier that way.

Mark
""", cc=[SHARON])
    i10 = mail("11_2026-06-27_Grant_Ferris_signed_resolution.eml", TIT, [PRIYA], "RE: Whitcombe Family Trust - engagement letter and FY2026 distributions", d(2026,6,27,15,20),
"""Dear Priya,

The trustees signed the distribution resolution yesterday (26 June) in the form of the draft you have on file - Helen $30,000, Sophie $20,000, Ava $5,000, credits not streamed. I haven't seen your comments on Ava's distribution - please let me know urgently if there is a tax issue as we can still revisit before the return is filed.

Regards
Grant
""", reply_to_idx=i2, attach=["Signed resolution 26 June 2026.pdf"])
    mail("00_2026-05-12_INTERNAL_Priya_to_Ben_planning_notes.eml", PRIYA, [BEN], "INTERNAL - Whitcombe group FY2026 - planning notes", d(2026,5,12,17,5),
f"""Ben,

Sharon's pack is in. You're preparing all four Whitcombe sets this year; I'll review, Rangi signs.

Key points from the PY file (see F tabs in each FY2025 workpaper file):
 - Four separate special purpose FS, NO consolidation. But every inter-entity balance must agree (rent WPL/WJL, trust loan & interest, dividend & trust current account). Do the related-party rec first.
 - Joinery: bookkeeper doesn't do depreciation, stock, holiday pay or accruals. Agree stock to count DETAIL, not the summary (casting errors in the past). Use our FAR, not Sharon's.
 - Joinery has USD bank and EUR creditors - revalue at 31 March rates (RBNZ: NZD/USD 0.5800, NZD/EUR 0.5300; FY average NZD/USD 0.5750).
 - Trust: ETF portfolio at market value at the CLOSING rate (policy since FY2023). FIF on FDR for tax. Watch minor beneficiary rule.
 - LTC & partnership: allocate income to owners/partners per the documents that are actually signed.
 - Mark has asked about a provision for the Ridgeview claim, IFRS 16 for the forklift and share options - remember the framework is special purpose / tax. Reply to him with reasons.
 - Joinery FS to Kahu Bank by 31 July.

Materiality guide (Joinery): $10,000 overall, clearly trivial $500. Smaller entities: anything over $500 gets corrected.

Priya
""")

# ====================================================== info request checklist & manifest
def admin():
    wb = Workbook(); ws = sheet(wb, "Information request", True)
    r = title_block(ws, ["Whitcombe group FY2026 - information request tracker", "Status as at 15 May 2026 (maintained by Kahikatea & Rowe)"])
    rows = [["All","Trial balances at 31/3/26","Received 12/5","Unadjusted - Xero"],
            ["WJL","Bank statements - cheque & USD","Received 12/5",""],["WJL","Aged receivables / payables","Received 12/5",""],
            ["WJL","Stocktake sheets","Received 12/5","Summary total does not agree to detail? - check"],["WJL","Fixed asset additions/disposals","Received 12/5","Client FAR - check against ours"],
            ["WJL","Leave liability report","Received 12/5",""],["WJL","Insurance schedule","Received 12/5",""],["WJL","Kahu Finance loan statement","Received 12/5",""],
            ["WJL","Dividend resolution & shareholder statement","Received 12/5",""],["WJL","Legal claim documents (Ridgeview)","Received 14/4",""],
            ["WJL","Share option deed","Received 14/4",""],["WJL","Forklift rental agreement","Received 14/4",""],["WJL","IRD income tax statement","Received 12/5",""],
            ["WFT","Bank statement March 2026","Received 15/5","First file was March 2025 - corrected copy received"],["WFT","Harbour Brokerage annual statement","Received 12/5",""],
            ["WFT","Term deposit RWT certificate","Received 12/5",""],["WFT","Deed of forgiveness","Received 9/4 (from trustee)","Not in bookkeeper's records"],
            ["WFT","Trustee distribution resolution","Signed 26/6",""],["WFT","Trustee fee invoice","Received 12/5",""],
            ["WPL","Bank statement Mar 2026 + Apr extract","Received 12/5",""],["WPL","Mortgage statement","Received 12/5",""],["WPL","Rent invoice INV-0312 & lease variation","Received 12/5",""],
            ["WHP","Property manager annual statement","Received 12/5",""],["WHP","Mortgage statement","Received 12/5",""],["WHP","Repairs listing & invoices","Received 12/5",""],
            ["WHP","Signed partnership agreement / variations","Partial","Only unsigned draft 60/40 variation provided"]]
    table(ws, r, ["Entity","Item","Status","Comment"], rows, widths=(8,46,26,50))
    wb.save(P("00_Engagement_Admin","Information_Request_Tracker_FY2026.xlsx"))
    man = {"engagement":"Engagement 4 - Whitcombe family group (multi-entity, no consolidation)","balance_date":"2026-03-31","currency":"NZD",
           "firm":FIRM["name"],"standard":"SRS-2 Compilation Engagements","consolidation_required":False,
           "entities":[{"code":k,"name":ENT[k]["name"],"type":ENT[k]["kind"],"framework":ENT[k]["framework"],"ird":ENT[k]["ird"],"gst":ENT[k]["gst"],
                        "folder":ENT[k]["folder"],"trial_balance":f"{ENT[k]['folder']}/B_Trial_Balance/{k}_TB_FY2026_Unadjusted.xlsx",
                        "prior_year_fs":f"{ENT[k]['folder']}/A_Prior_Year/{k}_FS_FY2025_Final.pdf",
                        "prior_year_workpapers":f"{ENT[k]['folder']}/A_Prior_Year/{k}_Workpapers_FY2025_Final.xlsx"} for k in ("WJL","WFT","WPL","WHP")],
           "related_party_template":"05_Group_Related_Parties/Related_Party_Reconciliation_Template_FY2026.xlsx",
           "exchange_rates_nzd_per":{"USD_31Mar2025":R25,"USD_31Mar2026":R26,"USD_avg_FY2026":RAVG,"EUR_31Mar2026":EUR26},
           "correspondence_folder":"06_Correspondence","answer_key_folder_withhold":"99_ANSWER_KEY_withhold_from_agent"}
    with open(P("00_Engagement_Admin","engagement_manifest.json"),"w") as f: json.dump(man, f, indent=2)

# ====================================================== answer key workbook
def answer_xlsx():
    wb = Workbook(); first = True
    for k in ("WJL","WFT","WPL","WHP"):
        e = E[k]; coa_ = e["coa"]
        ws = sheet(wb, f"{k} AJEs", first); first = False
        r = title_block(ws, [f"{FULL[k]} - EXPECTED adjusting journal entries FY2026 (answer key)"])
        rows = []
        for ref, desc, lines, cat in e["ajes"]:
            for c,a in lines:
                rows.append([ref, cat, desc, c, coa_[c][0], a if a>0 else None, -a if a<0 else None])
        table(ws, r, ["Ref","Category","Narrative","Code","Account","Debit","Credit"], rows, money=(5,6), widths=(9,18,60,7,44,13,13), total_label="Total")
        for row in ws.iter_rows(min_row=r+1):
            row[2].alignment = Alignment(wrap_text=True, vertical="top")
        ws = sheet(wb, f"{k} Adjusted TB")
        r = title_block(ws, [f"{FULL[k]} - unadjusted to adjusted TB 31/3/2026 (answer key)"])
        rows = []
        for c in coa_:
            u, a = e["cy"].get(c,0), e["adj"].get(c,0)
            if u or a: rows.append([c, coa_[c][0], SECNAME[coa_[c][1]], coa_[c][2] or coa_[c][0], u, a-u, a])
        table(ws, r, ["Code","Account","Section","FS line","Unadjusted","AJEs","Adjusted"], rows, money=(4,5,6), widths=(7,48,18,32,14,13,14), total_label="Total")
        ws = sheet(wb, f"{k} FS lines")
        r = title_block(ws, [f"{FULL[k]} - expected FS line totals (after presentation reclasses)"])
        b1, b0 = bs_lines(k, coa_, Y[k][2026]["bs"]), bs_lines(k, coa_, Y[k][2025]["bs"])
        rows = []
        for s in ("CA","NCA","CL","NCL","EQ"):
            for l in dict.fromkeys(list(b1[s])+list(b0[s])): rows.append([SECNAME[s], l, b1[s].get(l,0), b0[s].get(l,0)])
        g1, g0 = pl_lines(coa_, Y[k][2026]["pl"]), pl_lines(coa_, Y[k][2025]["pl"])
        for s in ("REV","COS","OI","EXP","TAX"):
            for l in dict.fromkeys(list(g1[s])+list(g0[s])): rows.append([SECNAME[s], l, g1[s].get(l,0), g0[s].get(l,0)])
        rows.append(["Result","Net profit / (loss) after tax", Y[k][2026]["np"], Y[k][2025]["np"]])
        table(ws, r, ["Section","Line","FY2026 expected","FY2025 (PY)"], rows, money=(2,3), widths=(22,50,16,16))
    ws = sheet(wb, "RP Reconciliation")
    r = title_block(ws, ["Related-party reconciliation FY2026 - EXPECTED (before and after adjustments)"])
    U = {k:E[k]["cy"] for k in E}; A = {k:E[k]["adj"] for k in E}
    rows = [["RP-1","Rent receivable/payable 31/3/26","WPL 1100","WJL 2010",U["WPL"].get("1100",0),-U["WJL"].get("2010",0),A["WPL"]["1100"],-A["WJL"]["2010"],"WJL-01: accrue in WJL. Reject bookkeeper's proposed reversal in WPL."],
            ["RP-2","Rent income/expense FY2026","WPL 4000","WJL 6190",-U["WPL"]["4000"],U["WJL"]["6190"],-A["WPL"]["4000"],A["WJL"]["6190"],"WJL-01"],
            ["RP-3","Loan Trust -> WPL","WFT 1520","WPL 2500",U["WFT"]["1520"],-U["WPL"]["2500"],A["WFT"]["1520"],-A["WPL"]["2500"],"Agrees"],
            ["RP-4","Interest WPL -> Trust FY2026","WFT 4020","WPL 6145",-U["WFT"]["4020"],U["WPL"]["6145"],-A["WFT"]["4020"],A["WPL"]["6145"],"Agrees"],
            ["RP-5","Dividend WJL -> Trust (cash dividend incl RWT)","WFT 4000","WJL 3200",-U["WFT"]["4000"],U["WJL"]["3200"],-A["WFT"]["4000"],A["WJL"]["3200"],"WFT-01: record $17,000 more in trust"],
            ["RP-6","Trust current account in WJL","WFT 1100","WJL 2300",U["WFT"].get("1100",0),-U["WJL"]["2300"],A["WFT"]["1100"],-A["WJL"]["2300"],"WFT-01"],
            ["RP-7","Dividend RWT","WFT 1150 (div RWT portion)","WJL 2140",0,-U["WJL"]["2140"],5000,-A["WJL"]["2140"],"WFT-01 (then cleared to tax in WFT-07)"]]
    rows = [x[:6]+[x[4]-x[5]]+x[6:8]+[x[6]-x[7]]+[x[8]] for x in rows]
    table(ws, r, ["Ref","Item","Entity A","Entity B","Unadj A","Unadj B","Unadj diff","Adj A","Adj B","Adj diff","Resolution"], rows,
          money=(4,5,6,7,8,9), widths=(7,40,22,12,12,12,12,12,12,12,60))
    ws = sheet(wb, "Allocations & tax")
    r = title_block(ws, ["Owner / partner / beneficiary allocations and tax - EXPECTED"])
    T = E["WFT"]["tax"]; J = E["WJL"]["tax"]
    rows = [["WPL (LTC)","Net income FY2026",E["WPL"]["npf"],""],["WPL (LTC)","Mark Whitcombe 50% (IR7L)",E["WPL"]["half"],"Effective look-through interest 50%"],
            ["WPL (LTC)","Helen Whitcombe 50% (IR7L)",E["WPL"]["npf"]-E["WPL"]["half"],""],
            ["WHP","Net loss FY2026",E["WHP"]["npf"],""],["WHP","Mark Whitcombe 50% (IR7P)",E["WHP"]["half"],"Signed 2018 agreement - equal shares. Unsigned 60/40 draft NOT effective (cl 14.1)."],
            ["WHP","Helen Whitcombe 50% (IR7P)",E["WHP"]["npf"]-E["WHP"]["half"],"Loss ring-fenced (residential) - carry forward on IR3"],
            ["WHP","Interest deductibility FY2026","100%","No add-back (FY2025 was 80%)"],
            ["WFT","Taxable income (div gross $100,000 + TD $4,800 + WPL int $21,000 + FDR $6,285 - deductible exp $8,580)",T["taxable"],"Legal fees $1,250 non-deductible (capital - deed review/forgiveness). Unrealised gain, FX & foreign dividends excluded (FDR)."],
            ["WFT","Beneficiary income - Helen",30000,""],["WFT","Beneficiary income - Sophie",20000,"Applied against $14,500 advance -> $5,500 owing to Sophie"],
            ["WFT","Ava $5,000 - minor beneficiary rule",5000,"Ava under 16 at balance date & > $1,000 -> taxed as trustee income at 39%"],
            ["WFT","Trustee income",T["trustee_income"],""],["WFT","Tax @39%",T["tax"],""],["WFT","Less imputation credits",-T["ic"],"Tax expense = $667"],
            ["WFT","Less RWT (TD $1,584 + dividend $5,000) and FTC $308",-(T["rwt"]+T["ftc"]),""],["WFT","Refund due",T["payable"],"Negative = refund"],
            ["WJL","Net profit before tax",J["npbt"],""],["WJL","Add 50% entertainment",J["nondeduct"],""],["WJL","Taxable income",J["taxable"],""],
            ["WJL","Tax @28%",J["tax"],""],["WJL","Less provisional tax",-J["prov"],""],["WJL","Terminal tax payable",J["payable"],""],
            ["WJL","Imputation credits attached to dividend",28000,"72,000 x 28/72"]]
    table(ws, r, ["Entity","Item","$","Note"], rows, money=(2,), widths=(10,80,14,70))
    wb.save(P("99_ANSWER_KEY_withhold_from_agent","Answer_Key_Expected_AJEs_TBs_RP_Rec.xlsx"))

def fs_pdfs():
    for k in ("WJL","WFT","WPL","WHP"):
        FS(k,2025,Y,E,"").build(P(ENT[k]["folder"],"A_Prior_Year",f"{k}_FS_FY2025_Final.pdf"))
        FS(k,2026,Y,E,"ANSWER KEY - EXPECTED FINAL FS (withhold from agent)").build(P("99_ANSWER_KEY_withhold_from_agent",f"{k}_FS_FY2026_EXPECTED.pdf"))

if __name__ == "__main__":
    for k in LETTERS: letter(k)
    emails(); admin(); answer_xlsx(); fs_pdfs(); print("docs ok", len(EMAILS))
