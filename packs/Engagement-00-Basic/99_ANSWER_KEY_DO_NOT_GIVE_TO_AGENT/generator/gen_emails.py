"""Emails (.eml) and the email index for Engagement 00."""
import os
from email.message import EmailMessage
from email.utils import format_datetime
from datetime import datetime, timezone, timedelta

import model as m

ROOT = os.environ.get("E00_ROOT", "/mnt/project-files/Engagement-00-Basic")
NZ = timezone(timedelta(hours=12))
SAM = ("Sam Patel", "sam.patel@harbourline.example")
AROHA = ("Aroha Whitfield", "aroha.whitfield@harbourline.example")
ANA = ("Ana Kereama", "ana@tuistreetbakery.example")
BEN = ("Ben Kereama", "ben@tuistreetbakery.example")

EMAILS = [
    ("2026-07-14 10:05", SAM, [ANA], [BEN], "Tui Street Bakery - FY2026 accounts and engagement letter",
     """Hi Ana and Ben,

It's that time again. Please find attached our engagement letter for the year ended 31 March 2026. Could you both sign and send it back?

When you're ready, please send us the year-end pack:
- Xero trial balance at 31 March 2026 (please leave our journals for us, don't try to do the year-end adjustments yourselves)
- March 2026 bank statement for the business cheque account
- Tasman Bank term loan statement for the year
- Aged receivables and aged payables at 31 March 2026
- Your stocktake at 31 March 2026
- Leave liability report at 31 March 2026 from Xero Payroll
- The Feb-Mar 2026 GST return
- Invoices for anything you bought for the business costing more than $1,000
- Anything unusual: new loans, asset sales, legal issues, dividends

Thanks,
Sam

Sam Patel | Senior Accountant
Harbourline Chartered Accountants Limited
Attachment: Engagement_Letter_FY2026.docx
"""),
    ("2026-08-03 08:41", ANA, [SAM], [BEN], "RE: Tui Street Bakery - FY2026 accounts and engagement letter",
     """Hi Sam,

Signed engagement letter attached, both of us have signed.

One thing: Tasman Bank has its annual review of our loan in October and the relationship manager asked if this year's accounts could include a cash flow statement. Is that something you can add? Happy for the fee to cover it.

I'll get the year-end pack to you in the next couple of weeks.

Cheers,
Ana

Attachment: Engagement_Letter_FY2026_signed.docx
"""),
    ("2026-08-21 16:22", ANA, [SAM], [], "Tui Street Bakery - year end pack",
     """Hi Sam,

Here's the year-end pack. Attached:
- Trial balance from Xero at 31 March 2026
- March bank statement and the loan statement
- Aged receivables and payables
- Stocktake (Ben and I counted on the night of 31 March)
- Leave liability report
- GST return for Feb-Mar
- Invoice for the new combi oven we bought in October ($12,000 + GST). I coded it to Plant and Equipment.

A few notes:
- I haven't put the stocktake into Xero. I never know which account to use, so I left it for you like last year.
- Same with holiday pay, it's still at last year's number.
- I paid your bill for last year's accounts in July ($3,200 + GST) and coded it to Accountancy Fees.
- We paid $3,000 of provisional tax in January. It's in the Income Tax account.
- No assets sold, no new loans, no dividends this year.

Let me know if you need anything else.

Ana

Attachments: Trial_Balance_Xero_31Mar2026_UNADJUSTED.xlsx; Tasman_Bank_Business_Cheque_Statement_Mar2026.pdf; Tasman_Bank_Term_Loan_Statement_FY2026.pdf; Aged_Receivables_31Mar2026.xlsx; Aged_Payables_31Mar2026.xlsx; Stocktake_31Mar2026.xlsx; Leave_Liability_Report_31Mar2026.xlsx; GST_Return_Feb-Mar2026.pdf; Southern_Catering_Equipment_Tax_Invoice_SCE-40877.pdf
"""),
    ("2026-08-25 11:10", SAM, [ANA], [], "RE: Tui Street Bakery - year end pack",
     """Thanks Ana, that's a tidy pack.

A couple of quick questions:
1. Were there any bills paid in April or May 2026 for costs that relate to March or earlier (for example power, phone, repairs) that weren't entered as bills in Xero at 31 March? A listing of April payments from Xero would be easiest.
2. Was anything else bought during the year over $1,000 apart from the combi oven?
3. Anything happen after 31 March we should know about (big new contracts, damage, disputes, staff issues)?
4. Is the shop lease still the same (rent $3,150 a month to June 2028)?

Thanks,
Sam
"""),
    ("2026-08-27 09:02", ANA, [SAM], [], "RE: Tui Street Bakery - year end pack",
     """Hi Sam,

1. April payments listing attached. The only one I can see is the power bill for March, which came in April and I paid on 14 April. Everything else for March was already in Xero as bills.
2. No, just the oven.
3. Nothing really. Busy as usual.
4. Yes, lease is the same.

Also for the related party note: Ben and I were paid $46,000 each in wages this year. We took $6,000 out of our current account in December for a family holiday.

Ana

Attachment: Payments_April_2026.xlsx
"""),
    ("2026-08-28 14:30", AROHA, [SAM], [], "Tui Street Bakery FY2026 - notes before you start the draft",
     """Hi Sam,

Quick notes on Tui Street before you do the draft (internal):
- Accrue our fee for this year at the engagement letter estimate ($4,500 + GST).
- Check last year's journals all made it into Xero. Ana usually posts them but please agree the opening balances to the signed FY2025 accounts.
- Bank wants a cash flow statement this year, so please add one (indirect method) with FY2025 comparatives. No change to accounting policies otherwise.
- Keep the usual current / non-current split on the loan.
- Proof the notes carefully. Last year's wording has to be rolled forward (dates, commitments, related party amounts).

I'd like the draft and the review page by 4 September please.

Aroha
"""),
]


def make():
    os.makedirs(os.path.join(ROOT, "04_Emails"), exist_ok=True)
    index = ["# Email index - Tui Street Bakery FY2026", "", "| # | Date | From | To | Subject |", "|---|---|---|---|---|"]
    for i, (when, frm, to, cc, subj, body) in enumerate(EMAILS, 1):
        msg = EmailMessage()
        msg["From"] = f"{frm[0]} <{frm[1]}>"
        msg["To"] = ", ".join(f"{n} <{a}>" for n, a in to)
        if cc:
            msg["Cc"] = ", ".join(f"{n} <{a}>" for n, a in cc)
        msg["Subject"] = subj
        msg["Date"] = format_datetime(datetime.strptime(when, "%Y-%m-%d %H:%M").replace(tzinfo=NZ))
        msg["Message-ID"] = f"<e00-{i:02d}@harbourline.example>"
        msg.set_content(body)
        safe = "".join(ch if ch.isalnum() else "_" for ch in subj)[:70]
        fn = f"{i:02d}_{when[:10]}_{safe}.eml"
        with open(os.path.join(ROOT, "04_Emails", fn), "wb") as f:
            f.write(bytes(msg))
        index.append(f"| {i:02d} | {when[:10]} | {frm[0]} | {', '.join(n for n, _ in to)} | {subj} |")
    with open(os.path.join(ROOT, "04_Emails", "00_Email_Index.md"), "w") as f:
        f.write("\n".join(index) + "\n")


if __name__ == "__main__":
    make()
    print("emails ok")
