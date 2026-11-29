"""Engagement correspondence as .eml files (with real attachments). All people, domains and firms are fictitious (.example domains)."""
import os, mimetypes
from email.message import EmailMessage
from email.utils import format_datetime, make_msgid
from datetime import datetime, timezone, timedelta

BASE = os.environ["E3OUT"]
OUT = os.path.join(BASE, "03_Correspondence")
NZDT = timezone(timedelta(hours=13))
P = {
    "kate": "Kate Lindqvist <kate.lindqvist@harbourline.example>",
    "tom": "Tom Fairweather <tom.fairweather@harbourline.example>",
    "priya": "Priya Ramanathan <priya.ramanathan@totarapoint.example>",
    "daniel": "Daniel Hollister <daniel.hollister@totarapoint.example>",
    "sharon": "Sharon McAllister <accounts@ridgewayjoinery.example>",
    "liam": "Liam Porter <liam.porter@tasmanbuild.example>",
    "jenny": "Jenny Nguyen <jenny@rocklea-bookkeeping.example>",
    "ben": "Ben Corrigan <ben.corrigan@aoteabank.example>",
}
SIG = {
    "kate": "Kate Lindqvist CA | Manager\nHarbourline Chartered Accountants Limited\nLevel 3, 55 Victoria Street, Hamilton",
    "tom": "Tom Fairweather CA | Director\nHarbourline Chartered Accountants Limited",
    "priya": "Priya Ramanathan | Group CFO\nTotara Point Holdings Limited",
    "daniel": "Daniel Hollister\nChair, Totara Point Holdings Limited",
    "sharon": "Sharon McAllister | Accounts\nRidgeway Joinery Limited",
    "liam": "Liam Porter | Store Accountant\nTasman Build Supplies Limited",
    "jenny": "Jenny Nguyen | Principal\nRocklea Bookkeeping & Tax (Brisbane)",
    "ben": "Ben Corrigan | Relationship Manager, Business Banking\nAotea Commercial Bank",
}
CS = "02_Client_Submissions"
SD = "04_Supporting_Documents"

THREADS = []
_ids = {}


def mail(num, thread, when, frm, to, cc, subject, body, attach=(), reply_to=None):
    THREADS.append(dict(num=num, thread=thread, when=when, frm=frm, to=to, cc=cc, subject=subject, body=body, attach=attach, reply_to=reply_to))


def T(y, mo, d, h, mi):
    return datetime(y, mo, d, h, mi, tzinfo=NZDT)


# ---------------------------------------------------------------- content
mail("01", "PBC", T(2026, 10, 8, 9, 12), "kate", ["priya"], ["tom"], "Totara Point group - FY2026 year-end information request",
     """Hi Priya,

Thanks for returning the signed engagement letter. As discussed, the bank has given us until 15 December, so we are aiming for a draft set of consolidated accounts for the board on 27 November.

Could you please send the following for ALL FOUR entities at 31 March 2026 (including RJ Australia - please make sure Jenny runs it for the group year 1 April 2025 to 31 March 2026, not the Australian tax year):

1. Trial balances at 31 March 2026 with 31 March 2025 comparatives
2. Fixed asset registers (with additions/disposals and invoices for anything over $10k)
3. Aged receivables and aged payables at 31 March 2026 (run as at 31 March - not as at today's date)
4. Intercompany schedule - balances and transactions, RECONCILED between entities please
5. Listings of stock on hand at TBS and RJA that was bought from Ridgeway Joinery (for the stock profit elimination)
6. TBS stocktake results and any obsolete stock
7. Bank confirmations / statements for all accounts, loan statements, the swap valuation from Aotea, and the facility renewal letter
8. Harbour Street Securities portfolio valuation at 31 March 2026
9. Dividend resolutions for any dividends declared or paid during the year (all entities)
10. Share options - confirm Matiu is still employed and nothing has been exercised or forfeited
11. TBS store lease - any rent review notices received during the year
12. Legal letters / correspondence on any claims or disputes
13. ERP project invoices (RJL) and confirmation of go-live date
14. Directors' goodwill impairment assessment for the TBS business
15. Exchange rates used by the group (AUD and EUR)
16. Anything significant since 31 March 2026 (refinancing, claims, new contracts)

A few points carried forward from last year: the TBS store rent review was due on 1 October 2025, the Aotea loan was due to expire on 30 June 2026, and last year's TBS deferred tax journal (AJE 9) - Liam was going to post it. Please check our FY2025 journals have all been posted in each ledger so the opening balances agree to the signed FY2025 accounts.

Due date for the above: Friday 23 October please.

Thanks
{sig}""", attach=[])

mail("02", "PBC", T(2026, 10, 14, 16, 48), "priya", ["kate"], ["sharon", "liam"], "RE: Totara Point group - FY2026 year-end information request",
     """Hi Kate,

First batch attached - TBs for all four companies and my intercompany schedule. Sharon and Liam will send their FARs/ATBs directly (cc'd).

A few notes:
- RJA TB is from Jenny in Brisbane - she said it's the draft so may change a little.
- Intercompany: there are a couple of differences I haven't got to the bottom of. RJL vs TBS is out by about $53k and Holdings vs TBS by $2.5k - Sharon and Liam are checking. The RJA one is just FX and pretty small, so I assume we can ignore it?
- Share options - nothing has changed with Matiu's options so I assume there is nothing to do this year? Last year's entry should cover it.
- The swap and share portfolio - I haven't touched these, just left them as per last year.
- Bank has confirmed 15 December is fine for the accounts and the covenant certificate.

Let me know if you need anything else.

Priya

{sig}""", attach=[f"{CS}/Trial_Balances/TPH_Trial_Balance_31Mar2026.xlsx", f"{CS}/Trial_Balances/RJL_Trial_Balance_31Mar2026.xlsx",
                  f"{CS}/Trial_Balances/TBS_Trial_Balance_31Mar2026.xlsx", f"{CS}/Trial_Balances/RJA_Trial_Balance_31Mar2026_v1.xlsx",
                  f"{CS}/Group_Intercompany_Schedule_31Mar2026_CFO.xlsx"], reply_to="01")

mail("03", "PBC", T(2026, 10, 15, 11, 5), "kate", ["priya"], [], "RE: Totara Point group - FY2026 year-end information request",
     """Hi Priya,

Thanks - a couple of quick ones from a first look:

1. The RJA trial balance header says 1/07/2025 to 31/03/2026 and it is marked as a draft without the March bank rec. Can you ask Jenny for a TB for the full group year (1 April 2025 to 31 March 2026) once March is reconciled?
2. Options - I don't think that's right, the expense is spread over the three-year vesting period so there will be another year's entry. We'll prepare it, but please confirm Matiu is still employed.
3. Swap and share portfolio - we need the 31 March 2026 valuations (items 7 and 8 on the list), as both are carried at fair value.
4. Intercompany - I'd rather not ignore the RJA difference until we know what it is. I'll wait for Sharon and Liam.

Cheers
{sig}""", reply_to="02")

mail("04", "RJA TB", T(2026, 10, 16, 8, 30), "priya", ["jenny"], ["kate"], "FW: RJA trial balance - group year to 31 March please",
     """Hi Jenny,

See Kate's note below - could you please rerun the RJA trial balance for 1 April 2025 to 31 March 2026 once March is reconciled? Sorry, I know you work on the June year for the ATO.

Thanks, Priya

{sig}

-----Original Message-----
From: Kate Lindqvist
Sent: Thursday, 15 October 2026 11:05 am
1. The RJA trial balance header says 1/07/2025 to 31/03/2026 and it is marked as a draft without the March bank rec...""", reply_to="03")

mail("05", "RJA TB", T(2026, 10, 20, 14, 2), "jenny", ["priya", "kate"], [], "RE: FW: RJA trial balance - group year to 31 March please",
     """Hi Priya, Kate,

Apologies - I ran the last one off the Australian year. v2 attached for 1 April 2025 to 31 March 2026. March bank rec is now done - the $4,320 deposit on 31 March was Logan Cabinets paying their account, so debtors are lower and the bank is higher than in the draft.

Also attached: aged debtors, aged creditors and the asset register (all AUD).

On the NZ supplier (Ridgeway Joinery, invoiced in NZD) - I leave those at the rate on the day the bill was entered. We don't revalue foreign creditors at month end for the Australian accounts, hope that's ok.

No dividends from RJA this year. Income tax: we work it out at 25% for the June year so nothing has been booked for March.

Kind regards
Jenny

{sig}""", attach=[f"{CS}/Trial_Balances/RJA_Trial_Balance_31Mar2026_v2.xlsx", f"{CS}/Aged_Receivables_and_Payables/RJA_Aged_Receivables_31Mar2026_AUD.xlsx",
                  f"{CS}/Aged_Receivables_and_Payables/RJA_Aged_Payables_31Mar2026_AUD.xlsx", f"{CS}/Fixed_Asset_Registers/RJA_Fixed_Asset_Register_FY2026_AUD.xlsx",
                  f"{CS}/Inventory/RJA_Stock_Sourced_from_RJL_31Mar2026.xlsx", f"{SD}/Bank/RJA_Westpoint_Bank_Statement_Mar2026.pdf"], reply_to="04")

mail("06", "RJL", T(2026, 10, 17, 10, 41), "sharon", ["kate"], ["priya"], "RJL year end info",
     """Hi Kate

Attached is the RJL stuff - asset register, aged debtors and creditors.

Things you asked about last year:
- Depreciation: I only ran it to the end of February because the new system went live and I was waiting to hear about the software. So March is not in.
- ERP (JoinerySuite): I put the whole $148k to Software as Priya said it's all part of the project. Invoices attached.
- The new CNC router (Fresa R5) went through Repairs & Maintenance - Matiu said it was replacing the old router so I treated it as a repair. I've put it on the asset register though so it's on there.
- INV-10482 to TBS ($52,900) - we invoiced on 30 March and it went on the Kowhai Freight truck that afternoon, so it's definitely a March sale. Dispatch docket attached.
- Coastline Builders went into liquidation in March, they owe us $23k. I haven't written it off yet.
- The German supplier (Holzmark, spare parts) is in EUR - it's in creditors at the invoice rate.
- Debtors has a couple of credits (credit note and an overpayment) which I'll sort out in the new year.

Margins on TBS and RJA sales haven't changed - still cost plus 25%.

Sharon

{sig}""", attach=[f"{CS}/Fixed_Asset_Registers/RJL_Fixed_Asset_Register_FY2026.xlsx", f"{CS}/Aged_Receivables_and_Payables/RJL_Aged_Receivables_31Mar2026.xlsx",
                  f"{CS}/Aged_Receivables_and_Payables/RJL_Aged_Payables_31Mar2026.xlsx", f"{SD}/Fixed_Assets/JoinerySuite_ERP_Project_Invoice_Summary.pdf",
                  f"{SD}/Fixed_Assets/Fresa_Machinery_Invoice_FR-2291_CNC_Router.pdf", f"{SD}/Intercompany/RJL_Dispatch_Docket_and_TBS_Goods_Receipt_INV-10482.pdf",
                  f"{SD}/Debtors/Coastline_Builders_Liquidators_First_Report.pdf"])

mail("07", "TBS", T(2026, 10, 19, 15, 20), "liam", ["kate"], ["priya"], "TBS - info for year end",
     """Hi Kate,

TBS info attached - aged debtors and creditors, FAR, stocktake memo, rent review letter and the list of stock we bought from RJL.

- The $52,900 from RJL arrived on 2 April and I entered the bill then, so it's in April for us.
- Interest - I only had 11 interest charges from Holdings this year, I don't think Priya sent March.
- Rent - I've put the rent through Rent & Outgoings like normal, assume you'll do the lease adjustment again. The rent went up from October (letter attached).
- Last year's journals - I posted all of them except I think the deferred tax one, I wasn't sure which account it went to. Sorry!
- Stocktake - there's $18k of obsolete/damaged stock that needs writing off, I haven't done a journal yet.

Cheers
Liam

{sig}""", attach=[f"{CS}/Aged_Receivables_and_Payables/TBS_Aged_Receivables_31Mar2026.xlsx", f"{CS}/Aged_Receivables_and_Payables/TBS_Aged_Payables_31Mar2026.xlsx",
                  f"{CS}/Fixed_Asset_Registers/TBS_Fixed_Asset_Register_FY2026.xlsx", f"{SD}/Inventory/TBS_Stocktake_Memo_31Mar2026.pdf",
                  f"{SD}/Leases/TBS_Lease_Rent_Review_Notice_Oct2025.pdf", f"{CS}/Inventory/TBS_Stock_Purchased_from_RJL_31Mar2026.xlsx"])

mail("08", "PBC", T(2026, 10, 22, 17, 55), "priya", ["kate"], ["daniel"], "Totara Point - remaining year end documents",
     """Hi Kate,

Rest of the documents attached: bank confirmation, swap valuation, facility renewal, broker valuation, dividend resolutions, share option summary, the Kereru Legal letter on the Frankton cladding claim, the TPH/TBS loan summary, the goodwill paper and the Holdings asset register / creditors.

Matiu is still with us and nothing has happened with his options.

Two questions from Daniel:
1. The cladding claim - should we put in a provision for the full $180k to be conservative? Daniel would rather the bank sees we've dealt with it.
2. The Aotea loan was renewed in April for another 3 years, so it can go in non-current liabilities, can't it? We don't want the current ratio to look bad.

Thanks
Priya

{sig}""", attach=[f"{SD}/Bank/Aotea_Bank_Confirmation_31Mar2026.pdf", f"{SD}/Bank/Aotea_Bank_Swap_Valuation_31Mar2026.pdf",
                  f"{SD}/Bank/Aotea_Bank_Facility_Renewal_Letter_15Apr2026.pdf", f"{SD}/Investments/Harbour_Street_Securities_Portfolio_Valuation_31Mar2026.pdf",
                  f"{SD}/Resolutions/RJL_Directors_Resolution_Dividend_31Mar2026.pdf", f"{SD}/Resolutions/TBS_Directors_Resolution_Dividend_20Mar2026.pdf",
                  f"{SD}/Share_Options/TPH_Share_Option_Deed_Summary_Kerehoma.pdf", f"{SD}/Legal/Kereru_Legal_Letter_Cladding_Claim_TBS.pdf",
                  f"{SD}/Intercompany/TPH_TBS_Loan_Agreement_Summary.pdf", f"{SD}/Impairment/Directors_Goodwill_Impairment_Assessment_TBS_CGU_FY2026.pdf",
                  f"{CS}/Fixed_Asset_Registers/TPH_Fixed_Asset_Register_FY2026.xlsx", f"{CS}/Aged_Receivables_and_Payables/TPH_Aged_Payables_31Mar2026.xlsx"])

mail("09", "Bank", T(2026, 10, 23, 9, 15), "ben", ["priya"], ["kate"], "Totara Point - FY2026 annual review and covenant certificate",
     """Morning Priya (cc Kate),

Just a reminder that we need the FY2026 consolidated accounts and the directors' covenant compliance certificate by 15 December. As per the renewal letter, both covenants are tested on the consolidated accounts excluding the effect of NZ IFRS 16:

- Tangible equity ratio: (total equity incl. minority interests - goodwill and other intangibles) / (total assets - goodwill and other intangibles) >= 40%
- Interest cover: EBITDA (after deducting lease payments) / interest on borrowings (excluding lease interest) >= 3.0x

Please show the workings on the certificate. Our credit team will also want a note on the Frankton Builders claim given the size.

Regards
Ben

{sig}""")

mail("10", "Internal", T(2026, 11, 2, 8, 5), "tom", ["kate"], [], "Totara Point - planning notes (internal)",
     """Kate,

Quick notes before you start the consolidation:

- Use last year's file for the structure and the points forward list - most of them are live this year (lease review, options, loan expiry, TBS AJE 9, RJA FX).
- Don't let the client's IC schedule drive the eliminations - reconcile from the entity ledgers, and check every IC relationship is on it.
- Bank wants covenants on a pre-IFRS 16 basis - do a separate calc.
- Priya will push on the loan classification and the claim. Both are classic - deal with them properly and document the reasoning.
- Fee estimate was based on reconciled IC balances. Keep a note of time spent chasing.

Tom

{sig}""")

mail("11", "Questions", T(2026, 11, 5, 13, 37), "priya", ["kate"], [], "Couple of consolidation questions",
     """Hi Kate,

Daniel asked me a couple of things I couldn't answer:

1. Do we really need to do the stock profit adjustment? It's all within the group and the stock will be sold eventually anyway. Could we just eliminate the intercompany sales and leave it?
2. For the Tane Trust's share (the 25% of TBS) - is it just 25% of TBS's profit as per TBS's own accounts?
3. Holdings never booked the RJL dividend because the cash hasn't come across yet (it'll be paid in June). Is that ok?

Thanks
Priya

{sig}""")

mail("12", "Board", T(2026, 11, 9, 19, 2), "daniel", ["kate"], ["priya"], "Group accounts timing and Tane Trust request",
     """Hi Kate

Can you confirm we're still on track for a draft by 27 November for the board?

Also, Rangi Tane (Tane Family Trust) has asked for a copy of the full group accounts and the workpapers for TBS. I'm fine with them getting the final accounts but not the workpapers. Are you able to send the accounts to him directly once signed?

Daniel

{sig}""")

mail("13", "RJL", T(2026, 11, 10, 9, 20), "sharon", ["kate"], [], "RE: RJL year end info - router",
     """Hi Kate

Re the router - Matiu says the old router was actually scrapped back in 2019 and wasn't on the register, so the Fresa is a new machine, not a replacement part. Sorry for the confusion. Do you want me to journal it or will you?

Sharon

{sig}""", reply_to="06")


def build():
    os.makedirs(OUT, exist_ok=True)
    index = []
    rank = {x["num"]: f"{i + 1:02d}" for i, x in enumerate(sorted(THREADS, key=lambda t: t["when"]))}
    for x in THREADS:
        msg = EmailMessage()
        mid = make_msgid(domain=P[x["frm"]].split("@")[1].rstrip(">"))
        _ids[x["num"]] = mid
        msg["Message-ID"] = mid
        if x["reply_to"]:
            msg["In-Reply-To"] = _ids[x["reply_to"]]
            msg["References"] = _ids[x["reply_to"]]
        msg["From"] = P[x["frm"]]
        msg["To"] = ", ".join(P[t] for t in x["to"])
        if x["cc"]:
            msg["Cc"] = ", ".join(P[c] for c in x["cc"])
        msg["Date"] = format_datetime(x["when"])
        msg["Subject"] = x["subject"]
        msg["X-Scenario"] = "Fictitious test data - Engagement 03"
        body = x["body"].replace("{sig}", SIG[x["frm"]])
        msg.set_content(body)
        for a in x["attach"]:
            p = os.path.join(BASE, a)
            ctype, _ = mimetypes.guess_type(p)
            maintype, subtype = (ctype or "application/octet-stream").split("/")
            with open(p, "rb") as f:
                msg.add_attachment(f.read(), maintype=maintype, subtype=subtype, filename=os.path.basename(p))
        safe = x["subject"].replace("RE: ", "RE_").replace("FW: ", "FW_")
        safe = "".join(ch if ch.isalnum() or ch in "-_ " else "" for ch in safe).strip().replace(" ", "_")[:70]
        fname = f"{rank[x['num']]}_{x['when'].strftime('%Y-%m-%d')}_{safe}.eml"
        with open(os.path.join(OUT, fname), "wb") as f:
            f.write(bytes(msg))
        index.append((rank[x["num"]], x["when"].strftime("%a %d %b %Y %H:%M"), P[x["frm"]].split(" <")[0], ", ".join(P[t].split(" <")[0] for t in x["to"]),
                      x["subject"], ", ".join(os.path.basename(a) for a in x["attach"]) or "-", fname))
    index.sort()
    with open(os.path.join(OUT, "00_Email_Index.md"), "w") as f:
        f.write("# Correspondence index - Totara Point group FY2026\n\nAll people, firms and email domains are fictitious (`.example` domains). Times are NZDT. "
                "Each `.eml` opens in any mail client and carries its attachments.\n\n")
        f.write("| # | Date | From | To | Subject | Attachments | File |\n|---|---|---|---|---|---|---|\n")
        for r in index:
            f.write("| " + " | ".join(r[:-1]) + f" | `{r[-1]}` |\n")


if __name__ == "__main__":
    build()
