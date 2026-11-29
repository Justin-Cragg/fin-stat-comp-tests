import os
from email.message import EmailMessage
from email.utils import format_datetime
from datetime import datetime, timezone, timedelta

ROOT = "/mnt/project-files/Engagement-01-New-Client/04_Emails"
os.makedirs(ROOT, exist_ok=True)

P = {
    "daniel": ("Daniel Hartley", "daniel@fernhaven.example"),
    "mere": ("Mere Hartley", "mere@fernhaven.example"),
    "priya": ("Priya Shah", "accounts@fernhaven.example"),
    "aroha": ("Aroha Whitfield", "aroha.whitfield@harbourline-ca.example"),
    "sam": ("Sam Patel", "sam.patel@harbourline-ca.example"),
    "graeme": ("Graeme Brennan", "graeme@brennanaccounting.example"),
}
NZST = timezone(timedelta(hours=12)); NZDT = timezone(timedelta(hours=13))

def addr(k):
    n, a = P[k]; return f"{n} <{a}>"

SIG = {
    "aroha": "Aroha Whitfield CA\nDirector | Harbourline Chartered Accountants\nLevel 2, 55 The Strand, Tauranga",
    "sam": "Sam Patel\nSenior Accountant | Harbourline Chartered Accountants\nDDI 07 555 0142",
    "daniel": "Daniel Hartley\nFernhaven Hospitality Supplies\n14 Totara St, Mt Maunganui",
    "priya": "Priya Shah\nAccounts | Fernhaven Hospitality Supplies",
    "graeme": "Graeme Brennan CA\nBrennan & Co Accounting",
}

EMAILS = [
("01", "daniel", ["aroha"], [], "2026-08-04 09:12", "New client enquiry - Fernhaven Hospitality Supplies", [], """Hi Aroha,

Graeme Brennan has been doing our accounts for about 8 years but he's retiring and closing up shop - he gave us your name. We need someone to pick up the company accounts and tax for the March 2026 year (and ongoing).

Quick background: we're a wholesale kitchenware and catering equipment supplier in Mount Maunganui, about $1.3m turnover, 7 staff. Mere and I are the directors/shareholders. Priya does our bookkeeping in Xero part-time.

We're also about to refinance with Tasman Bank so we'll need the accounts done reasonably quickly. Could we have a chat this week?

Cheers"""),
("02", "aroha", ["daniel"], [], "2026-08-06 15:40", "RE: New client enquiry - Fernhaven Hospitality Supplies", ["Engagement_Letter_FY2026.docx"], """Hi Daniel,

Great to talk this morning. As discussed, attached is our engagement letter for the FY2026 (year ended 31 March 2026) financial statements and tax returns. Please have both you and Mere sign and return it.

Before we can start, we're required under the AML/CFT Act to complete customer due diligence. Please send:
 1. A certified copy of a current photo ID (passport or NZ driver licence) for both you and Mere.
 2. Written authority for us to contact Graeme for professional clearance (a reply to this email is fine).

Once the paperwork is sorted, Sam Patel from our team will be in touch with an information request list.

Kind regards"""),
("03", "daniel", ["aroha"], [], "2026-08-07 20:31", "RE: New client enquiry - Fernhaven Hospitality Supplies", ["DH_passport_certified.pdf", "DH_rates_notice.pdf", "MH_passport.jpg"], """Hi Aroha,

Yes please contact Graeme - happy for him to give you whatever you need.

Attached my passport (certified at the chemist) and Mere's passport. Engagement letter to follow, Mere's away visiting family this week.

Daniel"""),
("04", "aroha", ["graeme"], [], "2026-08-10 10:05", "Professional clearance - Fernhaven Hospitality Supplies Ltd", ["Professional_Clearance_Request_to_Brennan.docx", "Client_authority_D_Hartley.pdf"], """Hi Graeme,

Hope the retirement planning is going well. Please find attached our formal request for professional clearance in respect of Fernhaven Hospitality Supplies Ltd, together with Daniel's authority.

Anything you can pass on for the March 2025 year would be very welcome - in particular your year-end journals, the fixed asset register and your tax computation.

Many thanks"""),
("05", "graeme", ["aroha"], [], "2026-08-19 16:48", "RE: Professional clearance - Fernhaven Hospitality Supplies Ltd", ["Fernhaven_Financial_Statements_YE31Mar2025_Brennan.pdf"], """Hi Aroha,

No professional reasons at all - Daniel and Mere are good clients and always pay on time. Happy for you to take them on.

Attached is the signed 2025 set. I'm afraid I can't give you much more than that. We moved off our old practice software in June and I've archived the client files with our storage provider - retrieving the working papers would cost more than they're worth and I'm not set up to do it before I finish up. What I can tell you from memory and my notes:

 - I posted my year-end journals in our practice software, not in Xero. I usually emailed Priya a list to load but I can't be sure it all went in for 2025 - worth checking the opening balances in Xero against the signed accounts.
 - Fixed assets: we kept the register in the practice software as well. Depreciation is at standard IRD DV rates by class (MV 30%, plant 13%, office/computers 40%). The note in the accounts has the class totals.
 - Tax: 2025 taxable income $62,400, RIT $17,472. Provisional tax for 2026 was on the standard method (RIT x 105%). The 2025 terminal tax of $12,406 was due 7 April 2026 under my extension - please make sure Daniel paid it.
 - Holiday pay: non-deductible portion (not paid within 63 days) at 31 March 2025 was $6,100.
 - Imputation credit account balance at 31 March 2025: $18,962 credit (after the $20,000 dividend).
 - Inventory: Daniel does a full count each March. I always had to remind them to send it.

Sorry I can't be more help. All the best with them.

Graeme"""),
("06", "daniel", ["aroha"], ["sam"], "2026-08-20 07:55", "Signed engagement letter + Xero access", ["Engagement_Letter_FY2026_signed_DH_only.docx"], """Morning Aroha,

Signed engagement letter attached. Mere will sign when she's back. I've given Sam advisor access to Xero.

Daniel"""),
("07", "sam", ["daniel"], ["priya"], "2026-09-02 11:20", "Fernhaven - FY2026 information request", [], """Hi Daniel and Priya,

I'll be preparing the March 2026 accounts. Please could you send the following by 30 September:

 1. Trial balance at 31 March 2026 exported from Xero, plus account transactions for: sales, freight outwards, motor vehicle expenses, repairs & maintenance, income tax, the bank loan and directors' current account/drawings.
 2. Bank statements at 31 March 2026 for all accounts (cheque, online saver) and the Xero bank reconciliation report.
 3. Tasman Bank term loan statement for the year.
 4. Aged receivables and aged payables at 31 March 2026.
 5. Stocktake at 31 March 2026 (with costings).
 6. Payroll leave liability report at 31 March 2026, plus a report of annual leave paid in April-May 2026.
 7. GST return for Feb-Mar 2026.
 8. Invoices for any asset purchases or sales during the year, and your list of assets.
 9. Insurance policy schedules.
10. Any supplier invoices dated after 31 March for goods received before 31 March.
11. Details of shareholder salaries you'd like to take for the year.
12. Anything unusual - legal matters, disputes, bad debts, big one-off items.

Thanks
"""),
("08", "priya", ["sam"], ["daniel"], "2026-09-18 14:22", "RE: Fernhaven - FY2026 information request", [
    "Trial_Balance_Xero_31Mar2026_UNADJUSTED.xlsx", "Xero_Account_Transactions_Selected_FY2026.xlsx", "Tasman_Bank_Cheque_Statement_Mar2026_and_Apr_listing.pdf",
    "Tasman_Bank_Online_Saver_Annual_Statement_FY2026.pdf", "Xero_Bank_Reconciliation_Summary_31Mar2026.pdf", "Aged_Receivables_Summary.xlsx",
    "Aged_Payables_31Mar2026.xlsx", "Stocktake_FINAL_v2.xlsx", "Leave_Liability_Report_31Mar2026.xlsx", "GST_Return_Feb-Mar2026.pdf",
    "Bayside_Motors_Tax_Invoice_BM-INV-30981.pdf", "Bay_Auto_Auctions_Seller_Statement_BAA-77810.pdf", "Client_Asset_List_from_Daniel.xlsx"], """Hi Sam,

Here's most of what you asked for. A few notes:

 - The new ute (Hilux) I put to motor vehicle expenses as it's a vehicle cost - hope that's right.
 - We sold the old Ranger at auction in September, the money went to sales.
 - I've done the bank rec except one line for merchant fees at the end of March, wasn't sure where it goes.
 - Stocktake is the FINAL v2 file from Daniel's folder.
 - I couldn't find the loan statement, Daniel might have it.
 - Daniel's asset list is attached too, he wanted me to send it.

Let me know if you need anything else!

Priya"""),
("09", "sam", ["priya"], ["daniel"], "2026-09-24 10:03", "RE: Fernhaven - FY2026 information request - queries", [], """Hi Priya,

Thanks for these. A few things before I can get going:

 1. Aged receivables - the report you sent is as at 30 April 2026 (total $97,882.35), but the TB shows $92,615.00 at 31 March. Can you re-run it at 31 March 2026 please?
 2. Stocktake - the "FINAL v2" file is dated 31 March 2025 and totals $142,780, which is last year's count (it matches the 2025 accounts). Can you find the March 2026 count?
 3. Loan statement - still needed. The loan account in Xero has gone down by $15,744 this year, which looks like the full repayments including interest.
 4. Bank rec - the merchant fees line of $186.40 should go to bank fees. I'll pick it up.
 5. Repairs & maintenance - there's a payment to Coastal Hardware on 14 November for $2,875 (decking timber, screws, stain). What was this for?
 6. Sales - there's a $5,750 receipt from Bayview Hotel on 24 March described as a deposit. When were the goods delivered?
 7. Receivables - Coastline Cafe owes $3,450 and is over 90 days. Is this collectable?
 8. Please send the insurance schedule and any supplier invoices dated in April for goods you received in March.
 9. Daniel - can you confirm the shareholder salaries you and Mere want for the year?

Also, Daniel - for our AML checks, the passport copy we have for Mere expired in March 2024. Could Mere send a certified copy of a current ID?

Thanks"""),
("10", "priya", ["sam"], ["daniel"], "2026-09-26 16:10", "RE: Fernhaven - FY2026 information request - queries", [
    "Aged_Receivables_31Mar2026.xlsx", "Stocktake_31Mar2026.xlsx", "Tasman_Bank_Term_Loan_Statement_FY2026.pdf", "Insurance_Schedule_Business_Package_2026-27.pdf",
    "Pacific_Hospitality_Imports_INV-20417.pdf", "Bayview_Hotel_Deposit_Invoice_INV-4471.pdf"], """Hi Sam,

Sorry about that! Correct aged receivables at 31 March attached. The stocktake was in the wrong folder - the 2026 one is attached now (Daniel says the damaged stock from the roof leak is marked on it).

Loan statement attached - Daniel found it in the post pile. I always coded the whole payment to the loan, I didn't know the bank split it.

Insurance schedule attached. The only invoice I found for March goods is Pacific Hospitality Imports INV-20417 - goods came in on 28 March but the invoice is dated 2 April so I entered it in April. The Bayview deposit invoice is attached too.

Daniel will answer the rest.

Priya"""),
("11", "daniel", ["sam"], [], "2026-10-02 21:47", "RE: Fernhaven - FY2026 information request - queries", ["Directors_Resolution_Shareholder_Salaries_FY2026.pdf", "Coastline_Cafe_Liquidators_Notice.pdf"], """Hi Sam,

Answers below:

5. Coastal Hardware - my bad, that was timber for our deck at home. I paid it on the company card by accident. Put it against my current account.
6. Bayview - the goods went out on 9 April, they paid half up front.
7. Coastline Cafe went into liquidation in February, liquidator's letter attached. We won't see a cent.
9. Salaries - Mere and I signed a resolution, attached: $45k for me and $25k for Mere.

Stock - the damaged stuff on the count sheet (mixers, plates, rusty GN pans from the roof leak in January) is basically scrap, maybe $850 for the lot if we're lucky. The insurer declined the claim (gradual leak).

The Hilux - it's signwritten with the canopy and racks, lives at the depot overnight and we've got a written no-private-use policy for it. I drive my own car. The Ranger was the same.

A couple of other things:
 - A former storeperson, Kyle Morgan (dismissed in Feb for repeated no-shows), has raised a personal grievance through a lawyer - letter came in May. Our employment advisor reckons we've got a strong case and it'll probably settle at mediation for a few thousand at most. Mediation is booked for 9 December.
 - I bought an espresso machine for the staff room in March, $880 from a homewares store. Does that go on the asset list?
 - The bank (Tasman) want the accounts for the refinance. Between us, is there anything we can do to make the profit look a bit stronger this year? Maybe leave the shareholder salaries out, or not write off the damaged stock until next year? Just want to make sure we get the loan over the line.

Mere's back on the 10th and will sort her ID then.

Cheers
Daniel"""),
("12", "sam", ["daniel"], ["aroha"], "2026-10-05 09:30", "RE: Fernhaven - FY2026 information request - queries", [], """Hi Daniel,

Thanks - that answers most of it. On the bank question: the financial statements have to reflect what actually happened in the year, and the shareholder salaries and the stock write-down both belong in FY2026. The bank will also see our compilation report and may ask for the tax return, which has to match. Happy to talk through how to present the business to the bank - the underlying trading result is good once one-off items are explained.

The espresso machine is under the $1,000 low-value asset threshold so it's expensed - no need to add it to the asset list.

Reminder: we still need Mere's current certified ID and her signature on the engagement letter before we can release anything.

Thanks"""),
("13", "sam", ["daniel", "mere"], ["aroha"], "2026-11-24 13:15", "Fernhaven - outstanding items before we can finalise", [], """Hi Daniel and Mere,

We're aiming to have draft financial statements to you by Friday 12 December. Two items are still outstanding that we need before we can issue anything:

 1. Mere - a certified copy of a current passport or driver licence (AML requirement).
 2. Mere - signature on the engagement letter.

We'll also send a management representation letter with the drafts for both of you to sign.

Thanks"""),
("14", "daniel", ["sam"], ["mere"], "2026-11-25 19:02", "RE: Fernhaven - outstanding items before we can finalise", [], """Hi Sam,

Mere's away again until 10 December (her mum's not well). She'll do the ID and signature when she's back.

Problem is the bank wants the signed accounts by 15 December or we lose the refinance rate. Can you finalise and send them to the bank before Mere's back? I can sign everything as director.

Daniel"""),
]


def write():
    idx = ["# Email index - Engagement 01 (Fernhaven Hospitality Supplies Ltd)", "", "All emails are fictitious. Times are NZ local time. Attachment files referred to are in `01_Engagement_Admin/`, `02_Prior_Year/` and `03_Client_Records/` (identity documents are referenced only and not included).", "",
           "| # | Date (NZ) | From | To | Subject | Attachments |", "|---|---|---|---|---|---|"]
    prev_id = None; thread = {}
    for num, frm, to, cc, dt, subj, att, body in EMAILS:
        d = datetime.strptime(dt, "%Y-%m-%d %H:%M")
        tz = NZDT if d >= datetime(2026, 9, 27, 2) else NZST
        d = d.replace(tzinfo=tz)
        msg = EmailMessage()
        msg["From"] = addr(frm); msg["To"] = ", ".join(addr(t) for t in to)
        if cc: msg["Cc"] = ", ".join(addr(c) for c in cc)
        msg["Subject"] = subj; msg["Date"] = format_datetime(d)
        mid = f"<e01-{num}@{P[frm][1].split('@')[1]}>"; msg["Message-ID"] = mid
        base = subj.replace("RE: ", "")
        root = None
        for k, v in thread.items():
            if base.startswith(k):
                root = v
        if root and subj.startswith("RE:"):
            msg["In-Reply-To"] = root[-1]; msg["References"] = " ".join(root)
            root.append(mid)
        else:
            thread[base] = [mid]
        if att: msg["X-Attachments"] = "; ".join(att)
        text = body.strip() + "\n\n" + SIG.get(frm, "")
        if att:
            text += "\n\n[Attachments: " + "; ".join(att) + "]"
        msg.set_content(text, cte="8bit")
        slug = "".join(ch if ch.isalnum() else "_" for ch in subj)[:60].strip("_")
        with open(os.path.join(ROOT, f"{num}_{d:%Y-%m-%d}_{slug}.eml"), "w") as f:
            f.write(msg.as_string())
        idx.append(f"| {num} | {d:%d %b %Y %H:%M} | {P[frm][0]} | {', '.join(P[t][0] for t in to)} | {subj} | {', '.join(att) if att else '-'} |")
    with open(os.path.join(ROOT, "00_Email_Index.md"), "w") as f:
        f.write("\n".join(idx) + "\n")


if __name__ == "__main__":
    write(); print("emails done")
