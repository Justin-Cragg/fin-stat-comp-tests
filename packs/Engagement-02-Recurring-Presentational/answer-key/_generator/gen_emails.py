import os, sys
from email.message import EmailMessage
from email.utils import format_datetime, make_msgid
from datetime import datetime, timezone, timedelta

OUT = sys.argv[1]
E = os.path.join(OUT, "client-pack", "04-Correspondence"); os.makedirs(E, exist_ok=True)
NZ = timezone(timedelta(hours=13))  # NZDT
P = {"sarah": "Sarah Whitfield <sarah.whitfield@pohutukawa-partners.example>",
     "james": "James Liu <james.liu@pohutukawa-partners.example>",
     "aroha": "Aroha Tane <aroha@ridgeline-survey.example>",
     "mark": "Mark Fitzgerald <mark@ridgeline-survey.example>",
     "lisa": "Lisa Brennan <accounts@ridgeline-survey.example>",
     "bryce": "Bryce Moana <bryce@brycemoana-law.example>"}
SIG = {"james": "\n\nNgā mihi,\nJames Liu CA | Manager\nPohutukawa Partners Chartered Accountants\n07 571 0004",
       "sarah": "\n\nKind regards,\nSarah Whitfield CA | Partner\nPohutukawa Partners",
       "aroha": "\n\nAroha Tane | Director, Licensed Cadastral Surveyor\nRidgeline Surveying & Planning",
       "mark": "\n\nMark\nRidgeline Surveying & Planning | Planning Director\nSent from my iPhone",
       "lisa": "\n\nLisa Brennan | Office & Accounts Manager\nRidgeline Surveying & Planning Ltd",
       "bryce": "\n\nBryce Moana | Principal\nBryce Moana Law"}
ids = {}
QUEUE = []
n = [0]
def mail(key, frm, to, subj, when, body, cc=(), reply_to=None, attachments=()):
    m = EmailMessage()
    m["From"] = P[frm]; m["To"] = ", ".join(P[t] for t in to)
    if cc: m["Cc"] = ", ".join(P[c] for c in cc)
    m["Subject"] = subj; m["Date"] = format_datetime(when)
    mid = make_msgid(domain=P[frm].split("@")[1].rstrip(">")); m["Message-ID"] = mid; ids[key] = mid
    if reply_to:
        m["In-Reply-To"] = ids[reply_to]; m["References"] = ids[reply_to]
    text = body.strip() + SIG[frm]
    if attachments:
        text += "\n\nAttachments:\n" + "\n".join(f"  - {a}" for a in attachments)
        m["X-Attachment-Names"] = "; ".join(attachments)
    m.set_content(text, cte="8bit")
    QUEUE.append((when, key, bytes(m)))

D = lambda mo, d, h, mi=0: datetime(2026, mo, d, h, mi, tzinfo=NZ)

mail("engagement", "james", ["aroha", "mark"], "Ridgeline - FY2026 annual accounts: engagement letter & information request", D(10, 5, 9, 12), """
Kia ora Aroha and Mark,

It's that time again. Attached is our updated engagement letter for the year ended 31 March 2026 - please sign and return.

To get started, could Lisa please send us the following as at 31 March 2026:
 1. Trial balance exported from Xero (accrual basis)
 2. Aged receivables and aged payables reports
 3. Bank reconciliation for all accounts, plus the March statements and early April statements
 4. Harbour Bank loan statement for the year
 5. Fixed asset purchases and sales during the year (with invoices / sale agreement)
 6. Payroll leave liability report at 31 March and the March PAYE summary
 7. GST return for Feb-Mar 2026
 8. WIP / unbilled time report at 31 March, with any jobs you don't expect to bill
 9. Payments made in April and May 2026 (so we can pick up accruals)
 10. Anything unusual: legal matters, insurance claims, disputes, new loans, dividends, etc.

Just a reminder that the trust loan postponement expires in June this year, so let us know where that is at.
""", cc=["sarah"], attachments=["Engagement-Letter-FY2026.docx"])

mail("engagement_re", "aroha", ["james"], "RE: Ridgeline - FY2026 annual accounts: engagement letter & information request", D(10, 7, 16, 40), """
Hi James

Signed letter attached. Lisa will pull everything together for you - she's been doing the books since Raewyn left in June last year so be gentle :) She's still finding her feet with Xero journals.

Re the trust loan - talking to Bryce about it, will let you know.

Busy year, we're flat out. Bought a new ute and a drone in March so cash was a bit tight at year end.
""", cc=["mark"], reply_to="engagement", attachments=["Engagement-Letter-FY2026-signed.docx"])

mail("yearend_pack", "lisa", ["james"], "Year end info - Ridgeline", D(10, 14, 15, 5), """
Hi James,

Please find attached the year end info. A few notes:

- TB attached from Xero. I think Raewyn's year end journals from last year were all put through before she left, I didn't change anything in the Accrued Expenses account.
- Loan repayments - I coded these to loan interest each month as I wasn't sure how to split them. Raewyn's notes didn't say. Statement attached.
- The old Hilux was sold in October, the money is in a suspense account (2070) as I didn't know where it should go.
- New Ranger and drone bought in March - see the fixed asset spreadsheet.
- Bank rec - all reconciled except a tiny difference, I think it's rounding. Bayview Developments said they paid on the 31st so I receipted it then, it's showing as an outstanding deposit.
- Interest on the Coastal saver - I just coded it to interest as well (it went into the saver account).
- Holiday pay report attached.
- GST return Feb-Mar was a refund because of the ute and drone.

Let me know if you need anything else!
""", attachments=["CY-Trial-Balance-31Mar2026.xlsx", "AR-Aged-Receivables-31Mar2026.xlsx", "AP-Aged-Payables-31Mar2026.xlsx",
                  "Client-Bank-Reconciliation-31Mar2026.xlsx", "Bank-Statements-Mar-Apr2026.xlsx", "Loan-Statement-HarbourBank-FY2026.xlsx",
                  "Client-Fixed-Asset-Movements-FY2026.xlsx", "Payroll-Holiday-Pay-Liability-30Apr2026.xlsx", "GST-Return-FebMar2026.xlsx",
                  "WIP-Job-Report-31Mar2026.xlsx", "GL-Detail-6030-Computer-Expenses.xlsx", "Subsequent-Payments-AprMay2026.xlsx"])

mail("pack_q1", "james", ["lisa"], "RE: Year end info - Ridgeline", D(10, 16, 10, 30), """
Thanks Lisa, that's a great start.

Two quick ones:
1. The leave liability report looks like it was run at 30 April 2026 rather than 31 March. Can you please re-run it as at 31 March?
2. Your fixed asset spreadsheet shows the Ranger at $69,000 - can you confirm how that was coded in Xero?
""", reply_to="yearend_pack")

mail("pack_a1", "lisa", ["james"], "RE: Year end info - Ridgeline", D(10, 19, 11, 15), """
Oops sorry! Holiday pay report re-run at 31 March attached.

Ranger - the invoice from Fitzroy Ford was $69,000 total. In Xero I put $60,000 to Motor Vehicles and the $9,000 GST went to GST. The spreadsheet shows the invoice total, sorry for the confusion. $5k deposit paid 20 March, the rest ($64k) was paid on 20 April.

Also I bought a new laptop for Mei in November ($3,200 + GST) and a new screen for reception in September ($890 + GST). Both went to computer expenses - is that right or should they be assets?
""", reply_to="pack_q1", attachments=["Payroll-Holiday-Pay-Liability-31Mar2026.xlsx"])

mail("debtors", "aroha", ["james"], "Kaimai Homes & a couple of WIP things", D(10, 20, 19, 48), """
Hi James

Bad news on Kaimai Homes - they went into liquidation in May. Liquidators' report attached, looks like we'll get nothing. They owe us $11,385. Can we write it off?

Also on the WIP report - the Te Puna feasibility job for the Hollis family (J25-147, $4,800) won't be billed. They pulled the plug in early March when the council said no to the lot sizes, and we agreed not to charge them for the work done. I forgot to write it off in the system.

Papamoa Lifestyle Village paid us a $2,875 retainer in March for stage 3 planning before we'd invoiced anything - I think Lisa put it against their account. And the Jensens paid one invoice twice ($575), we'll refund them.
""", attachments=["Liquidators-First-Report-KaimaiHomes.pdf"])

mail("trust_loan", "bryce", ["aroha"], "Tane Family Trust - deed of variation (Ridgeline loan)", D(10, 12, 14, 20), """
Kia ora Aroha

As discussed, attached is the executed deed of variation extending the postponement of the trust's $80,000 advance to Ridgeline until 30 June 2028. As you know the original deed expired on 30 June 2026, so technically the loan has been on demand since then, but the trustees have confirmed they had no intention of calling it.

I've copied James for his file.
""", cc=["james"], attachments=["Deed-of-Postponement-Extension-Oct2026.pdf", "Deed-of-Postponement-TaneFamilyTrust-2023.pdf"])

mail("claim", "aroha", ["sarah", "james"], "FW: Coastline Developments - letter of claim", D(10, 23, 8, 5), """
Sarah, James

Forwarding this letter we got from Coastline's lawyers this week. We're confident it wasn't our error - the builder used the neighbour's fence as a string line - but they're claiming $85k. I've notified our PI insurer (claim 26-PI-0912), excess is $5k.

Does this need to go in the accounts? It's for work done in November last year.
""", attachments=["Letter-of-Claim-CoastlineDevelopments-Oct2026.pdf", "Insurance-Renewal-Schedule-2026-27.pdf"])

mail("mark_q", "mark", ["james"], "couple of questions for the accounts", D(10, 24, 21, 33), """
Hi James

Two things:

1. My current account is in the red because of the house reno drawings. Can you just net it against Aroha's in the balance sheet? It's all the company's money anyway and I'd rather the bank didn't see a loan to me when they do the overdraft review.

2. Our bank manager mentioned leases now have to go on the balance sheet under the new rules. Do we need to put the office lease on? It runs to 2028.

Cheers
""", attachments=[])

mail("lisa_misc", "lisa", ["james"], "Misc year end bits", D(11, 2, 13, 10), """
Hi James

- Coastal Savings sent the annual interest certificate: gross interest $3,150, RWT $882, net $2,268. (We don't have an RWT exemption certificate.)
- The AP report shows Trimble with a credit balance of $1,840 - that's a credit note we haven't used yet. Placemakers is a double payment ($612.50), I've asked for a refund.
- IRD charged some use of money interest ($412) and a late filing penalty ($250) - I set up a new account for the interest. The penalty went to Penalties & Fines with Mark's speeding tickets.
- Software subscriptions: I set up a new account (6035) for Trimble, 12d, Xero, Microsoft etc - Raewyn used to put these in computer expenses.
- Kahu Geospatial drone work - I set up a new subcontractor account (5110) for that.

Thanks!
""", attachments=["Coastal-Savings-Interest-Certificate-FY2026.pdf"])

mail("internal_review", "sarah", ["james"], "Ridgeline FY26 - planning notes", D(10, 29, 7, 45), """
James

Before you get too far into Ridgeline:
- Check the opening balances in Xero agree to the signed FY25 accounts and review last year's points forward.
- New bookkeeper this year, so expect coding issues - review the GL, not just the TB.
- Keep the AJE schedule (for Lisa to post) separate from our presentation reclasses.
- Mark and Aroha have both emailed me questions. Please draft replies for me to review - I want to give them consistent answers.
- Flag anything that needs a tax view (current accounts, dividends, FBT) on the review notes rather than just processing it.
""")

mail("dividend", "aroha", ["james"], "Dividend for FY26", D(11, 18, 14, 50), """
Hi James

Mark and I have decided to pay a dividend of $72,000 fully imputed - we have plenty of imputation credits. I've done up the resolution and dated it 31 March 2026 like we talked about with Mark, so his current account isn't overdrawn in the accounts and the bank doesn't ask questions at the overdraft review. Signed copy attached.

Can you put it through in the FY26 accounts please? Split 60/40 into our current accounts.

Thanks
""", cc=["mark"], attachments=["Directors-Resolution-Dividend-dated-31Mar2026.pdf"])
for i, (w, k, data) in enumerate(sorted(QUEUE), 1):
    open(os.path.join(E, f"{i:02d}_{w:%Y-%m-%d}_{k}.eml"), "wb").write(data)
print("emails ok")
