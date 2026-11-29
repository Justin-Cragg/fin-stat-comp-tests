import os
from email.message import EmailMessage
from email.utils import format_datetime, make_msgid
from datetime import datetime, timezone, timedelta
from fs import *
from build_xlsx import OUT, MERE_ICR

D = f"{OUT}/06_Correspondence"
os.makedirs(D, exist_ok=True)

P = {
 "tom": ("Tom Hendry", "tom.hendry@harrowtane.example"),
 "aroha": ("Aroha Bennett", "aroha.bennett@harrowtane.example"),
 "mere": ("Mere Whitfield", "mere@kauriridge.example"),
 "grant": ("Grant Oduya", "grant@kauriridge.example"),
 "shona": ("Shona Patel", "accounts@kauriridge.example"),
 "daniel": ("Daniel Fraser", "daniel.fraser@kahikateabank.example"),
}
SIG = {
 "tom": "Tom Hendry CA | Manager\nHarrow Tane & Co, Chartered Accountants\nLevel 2, 18 Collingwood Street, Hamilton | 07 834 0000",
 "aroha": "Aroha Bennett CA | Partner\nHarrow Tane & Co",
 "mere": "Mere Whitfield\nGeneral Manager | Kauri Ridge Joinery Ltd\n021 555 0101",
 "grant": "Grant\n\nSent from my phone",
 "shona": "Shona Patel\nAccounts (Tue-Thu) | Kauri Ridge Joinery Ltd",
 "daniel": "Daniel Fraser | Senior Relationship Manager\nBusiness Banking Waikato | Kahikatea Bank Limited\nThis email is confidential.",
}
ids = {}
def tz(dt):
    return timezone(timedelta(hours=13)) if dt < datetime(2026, 4, 5, 3) else timezone(timedelta(hours=12))

def mail(key, when, frm, to, subj, body, cc=(), reply_to=None, attach=(), fname=None):
    dt = datetime.strptime(when, "%Y-%m-%d %H:%M"); dt = dt.replace(tzinfo=tz(dt))
    m = EmailMessage()
    m["From"] = f"{P[frm][0]} <{P[frm][1]}>"
    m["To"] = ", ".join(f"{P[t][0]} <{P[t][1]}>" for t in to)
    if cc: m["Cc"] = ", ".join(f"{P[t][0]} <{P[t][1]}>" for t in cc)
    m["Subject"] = subj
    m["Date"] = format_datetime(dt)
    mid = make_msgid(domain=P[frm][1].split("@")[1]); m["Message-ID"] = mid; ids[key] = mid
    if reply_to:
        m["In-Reply-To"] = ids[reply_to]; m["References"] = ids[reply_to]
    text = body.strip("\n") + "\n\n" + SIG[frm] + "\n"
    if attach:
        text += "\n" + "\n".join(f"[Attachment: {a}]" for a in attach) + "\n"
        m["X-Attachment-Note"] = "Attachments saved in the engagement folders: " + "; ".join(attach)
    m.set_content(text, cte="8bit")
    name = fname or f"{dt:%Y-%m-%d}_{P[frm][0].replace(' ', '_')}_{key}.eml"
    with open(f"{D}/{name}", "wb") as fh: fh.write(bytes(m))

mail("E01_engagement_letter", "2026-03-03 10:14", "tom", ["mere", "grant"], "KRJ - FY2026 engagement letter and year-end checklist", """
Hi Mere and Grant

Our engagement letter for the year ending 31 March 2026 is attached. Please sign it and send it back.

Some things to start gathering now so we can finish by the bank's 29 July deadline:

1. MYOB trial balance at 30 September 2025, and the Xero conversion balances (Shona will know).
2. Xero trial balance at 31 March 2026, plus aged receivables and payables AS AT 31 MARCH.
3. Stocktake. Please count ON 31 March this year (last year was 3 April). Price at cost excluding GST.
4. Fixed asset register, with additions and disposals. Please include the CNC router agreement with Ridgeline. We noted last year that we still needed to see it.
5. Any new leases (the utes?), finance agreements, and the swap you took out with Kahikatea in June.
6. Share option plan documents, if you went ahead with it.
7. KitchenConfig project costs: invoices plus a breakdown of what the money was spent on.
8. Bank statements, loan statements and the swap valuation at 31 March.
9. Payroll leave liability report at 31 March.
10. Anything legal: disputes, claims, lawyer's letters.

Thanks
Tom
""", attach=["01_Engagement_Admin/Engagement_Letter_FY2026_signed.pdf (unsigned version sent)"])

mail("E02_signed_EL", "2026-03-09 16:40", "mere", ["tom"], "RE: KRJ - FY2026 engagement letter and year-end checklist", """
Hi Tom, signed letter attached.

Quick notes:
- Yes, we gave Hemi and Kate share options last July. There's a valuation report somewhere. There's no cash cost to the company, so I'm assuming there's nothing to account for?
- We paid a dividend of $220k in December. Last year was a great year, so we thought we'd reward ourselves before things got busy.
- Shona will send you everything after Easter.

Cheers
Mere
""", reply_to="E01_engagement_letter", attach=["01_Engagement_Admin/Engagement_Letter_FY2026_signed.pdf"])

mail("E03_yearend_pack", "2026-04-07 15:22", "shona", ["tom"], "Year end pack - KRJ 31/3/26", f"""
Hi Tom

Here's everything I have so far:

- MYOB TB 30/9/25 and the P&L Apr-Sep
- Xero conversion balances. I keyed them in myself from the MYOB balance sheet on 6 Oct. I put the bank in at the statement balance so the bank rec would start clean.
- Xero TB 31/3/26
- Fixed asset register. I didn't set up depreciation in Xero, so there's none after September. The 'full year' column is my estimate.
- Aged receivables (I ran it today, sorry if the date's wrong) and aged payables
- Stock count sheets and summary. We counted Thursday 2 April because everyone was flat out on 31st.
- Bank recs, GST returns, leave liability report, KitchenConfig costs, current accounts

Things I wasn't sure about:
1. There's an account called 'Historical Adjustment' in Xero with about $260k in it. The guy who helped with the conversion said it's just last year's profit and to ignore it.
2. The router payments to Ridgeline are still going to Equipment Hire. Grant said it's a rental.
3. We sold the old ute in January. The money is in Other Revenue because I didn't know where else to put it.
4. Mere asked me to capitalise everything to do with KitchenConfig, so it's all in the asset account.
5. Stock in Xero is still last year's figure. Please adjust it to the count.

Shona
""", attach=["03_Trial_Balances_FY2026/MYOB_Trial_Balance_30-Sep-2025.xlsx", "03_Trial_Balances_FY2026/Xero_Conversion_Balances_1-Oct-2025.xlsx", "03_Trial_Balances_FY2026/Xero_Trial_Balance_31-Mar-2026.xlsx",
             "04_Client_Schedules_FY2026/Fixed_Asset_Register_FY2026_client.xlsx", "04_Client_Schedules_FY2026/Aged_Receivables_Summary_10-Apr-2026.xlsx", "04_Client_Schedules_FY2026/Aged_Payables_Summary_31-Mar-2026.xlsx",
             "04_Client_Schedules_FY2026/Stocktake_Count_Sheets_2-Apr-2026.xlsx", "04_Client_Schedules_FY2026/Bank_Reconciliations.xlsx", "04_Client_Schedules_FY2026/GST_Returns_FY2026.xlsx",
             "04_Client_Schedules_FY2026/Payroll_Leave_Liability_31-Mar-2026.xlsx", "04_Client_Schedules_FY2026/KitchenConfig_Development_Costs.xlsx", "04_Client_Schedules_FY2026/Shareholder_Current_Accounts_FY2026.xlsx"])

mail("E04_stock_roll", "2026-04-08 08:05", "mere", ["tom"], "stock", """
Tom, about stock. Honestly, just roll last year's figure (about $640k). We carry roughly the same amount every year. Grant reckons the count sheets overstate things anyway because the boys count offcuts. I don't want to pay fees for you to go through the count line by line.

M
""")

mail("E05_queries", "2026-04-14 11:30", "tom", ["shona"], "KRJ - first round of queries", """
Hi Shona

Thanks for the pack. Here's my first round of questions:

Q1. The aged receivables you sent are as at 10 April 2026 and don't agree to the Xero debtors balance at 31 March. Please re-run them AS AT 31 March 2026.
Q2. Historical Adjustment: this isn't last year's profit. I need to reconcile it to the MYOB result for April to September. Can you tell me how you entered the bank and fixed asset balances at conversion?
Q3. Ridgeline: please send the actual agreement for the CNC router.
Q4. Utes: please send the Harbourline lease.
Q5. The count summary page doesn't add up to the detail pages. Also, was anything received or dispatched between 31 March and 2 April?
Q6. Arvo hardware: the count notes say it's discontinued. What's the plan for it?
Q7. Swap: please ask Kahikatea for the 31 March valuation.
Q8. Electricity in October looks high. Was the September power bill paid twice?
Q9. Share options: board minute and valuation, please.
Q10. Old ute: who bought it, and for how much?
Q11. Grant's current account is overdrawn by $27,500. Was that a loan?

Thanks
Tom
""", cc=["mere"])

mail("E06_answers1", "2026-04-16 14:48", "shona", ["tom"], "RE: KRJ - first round of queries", """
Hi Tom, here's what I've got so far:

Q1. Will re-run, sorry.
Q2. I typed the MYOB balance sheet numbers in by hand. The bank I put in at the statement balance ($319,412.12), not the MYOB figure. I think there was a Waikato Power payment still unpresented. Fixed assets I typed from the MYOB report.
Q3. Grant says it's a rental. I'll ask him to find the paperwork.
Q4. Harbourline lease attached. Grant wants the utes capitalised like proper assets, so I've done a schedule (attached). I haven't posted it.
Q5. Hmm, I'll look. A Matai delivery came on the Wednesday morning (1 April). I think the boys counted it.
Q6. Ask Grant.
Q7. Asked Daniel.
Q8. Yes, I think the September bill went through MYOB on 28 Sept and then the bank feed picked it up on 1 Oct, and I coded it again. Sorry!
Q9. Mere has these.
Q10. Ask Grant.
Q11. Grant took $40k in November for a house deposit. Mere says it's a loan and he'll pay it back.

Also attached: the pay run we paid on 9 April. It covers the last few days of March.

Shona
""", reply_to="E05_queries", attach=["05_Third_Party_Documents/Harbourline_Vehicle_Lease_Agreement_Aug2025.pdf", "04_Client_Schedules_FY2026/Ute_Lease_Schedule_bookkeeper.xlsx", "04_Client_Schedules_FY2026/Payroll_Pay_Run_9-Apr-2026.xlsx"])

mail("E07_fwd_sandspit", "2026-04-17 09:12", "shona", ["tom"], "FW: Sandspit", """
Tom, FYI, see below. I didn't get to it in Xero before 31 March. It's still in debtors ($11,730).

---------- Forwarded message ----------
From: Mere Whitfield <mere@kauriridge.example>
Date: Wed, 18 Mar 2026 17:02 +1300
To: Shona Patel <accounts@kauriridge.example>
Subject: Sandspit

Shona, write off Sandspit Kitchens. It's been 9 months and they've ignored three letters and the lawyer's demand. Grant and I agreed today. Don't chase any more.
M
""")

mail("E08_sandspit_keep", "2026-04-21 18:30", "mere", ["tom"], "Sandspit again", """
Tom, the Sandspit guy rang yesterday out of the blue. He's offering $500 a month. Maybe leave it in debtors then? Up to you. They're pretty unreliable, though.

M
""")

mail("E09_grant", "2026-04-22 07:15", "grant", ["tom"], "router / utes / old ute", """
Tom

Router: we're buying it over 4 years from Ridgeline. I found the paperwork in the ute, scan attached. Shona had it as rental, my bad.

Utes: capitalise them like Shona's schedule. They're ours for 3 years, so they're basically assets.

Old ute: sold it to Daniel Reeve, my sister's husband, for $16.1k incl GST. Mate's rates, but it had high km. That's fine, right?

Arvo stuff is fine. We'll use it in the budget vanity range at some point.

New edgebander came in November ($48.5k).

G
""", attach=["05_Third_Party_Documents/Ridgeline_HP_Agreement_and_Statement_CNC_Router.pdf", "05_Third_Party_Documents/Ute_KRJ19_Sale_Agreement_and_Valuation_Jan2026.pdf"])

mail("E10_bank_review", "2026-04-28 13:05", "daniel", ["mere"], "Kauri Ridge - annual review & covenant certificate", f"""
Hi Mere

The annual review of your facilities is coming up. A reminder that under clause 8.4 we need the compiled FY26 financial statements and a director's compliance certificate within 120 days of balance date, i.e. by 29 July 2026.

The covenants are interest cover of at least 3.00x (frozen GAAP, so leases are treated as rent), tangible net worth of at least ${TNW_MIN:,.0f}, and the distributions limit in 8.3.

On that: I noticed a large payment out of the cheque account to both of you on 15 December. Was that a dividend? If so, please give me a call.

Swap valuation at 31 March attached, for your accountant.

Kind regards
Daniel
""", cc=["tom"], attach=["05_Third_Party_Documents/Kahikatea_Bank_Facility_Letter_Extract.pdf", "05_Third_Party_Documents/Kahikatea_Swap_Confirmation_and_Valuation_31Mar2026.pdf"])

mail("E11_mere_covenant", "2026-04-30 21:40", "mere", ["tom"], "covenants - we're fine", f"""
Tom

I did my own covenant check from Xero (attached). Interest cover is {MERE_ICR:.1f}x, miles above the 3x. Daniel told me back in March that everything was fine, so please DON'T show the loan as current or anything silly like that. It would wreck our ratios with the bank.

Dividend: yes, $220k. Last year's profit was $470k, so that's well under half. Fine.

M
""", attach=["04_Client_Schedules_FY2026/Covenant_Check_Mere.xlsx"])

mail("E12_prelim", "2026-05-06 17:55", "tom", ["mere"], "KRJ - early heads-up on the year-end numbers", """
Hi Mere

I'm still working through the records, but I want to give you an early heads-up.

The year-end adjustments look significant. Depreciation hasn't been posted in Xero since September, the stocktake needs work, and several balance sheet items need correcting. On my very rough numbers, profit will come in well below the $427k in Xero/MYOB, and interest cover under the bank's definition could be about 2.5x, below the 3.0x minimum.

I'd suggest you talk to Daniel sooner rather than later. I'll have a fuller picture once I've finished the file.

Tom
""", cc=["aroha"])

mail("E13_waiver_request", "2026-05-08 09:20", "mere", ["daniel"], "Kauri Ridge - interest cover FY26", """
Hi Daniel

Our accountants' draft numbers suggest interest cover for FY26 will come in at about 2.5x, mainly because of one-off year-end adjustments. Trading is solid and the order book is strong for winter. Could the bank please waive the 3.0x test for this year?

Thanks
Mere
""", cc=["tom"])

mail("E14_te_awa", "2026-05-13 10:02", "shona", ["tom"], "Te Awa Build gone into liquidation", f"""
Tom, Te Awa Build went into liquidation yesterday (12 May). The liquidators' report is attached. Lucky they paid us ${TE_AWA_RECEIPT_APR:,.2f} on 8 April! They still owe ${TE_AWA_UNPAID:,.2f}.

Also, the Te Awa hospital job (2614) is in WIP. It's on hold.

Shona
""", attach=["05_Third_Party_Documents/Te_Awa_Liquidators_First_Report_May2026.pdf"])

mail("E15_waiver", "2026-05-14 15:47", "daniel", ["mere"], "RE: Kauri Ridge - interest cover FY26", """
Hi Mere

The bank's waiver letter is attached. Please note the conditions, and that it covers clause 8.1 for the 31 March 2026 test date only.

I'm still waiting to hear from you about the December payment.

Daniel
""", cc=["tom"], reply_to="E13_waiver_request", attach=["05_Third_Party_Documents/Kahikatea_Covenant_Waiver_Letter_14May2026.pdf"])

mail("E16_mere_loan", "2026-05-15 08:31", "mere", ["tom"], "RE: KRJ - early heads-up on the year-end numbers", """
Tom, see Daniel's letter. The bank has waived it, so the loan stays non-current, yes? Problem solved.

Te Awa went bust AFTER year end, so I assume we don't need to do anything about them in the March accounts?

Daniel keeps asking about the December dividend. Is there some paperwork we should have done for that? If so, can you prepare it and date it 15 December so it's all tidy?

M
""", reply_to="E12_prelim")

mail("E17_ar_corrected", "2026-05-19 12:10", "shona", ["tom"], "RE: KRJ - first round of queries", """
Tom

Corrected aged receivables at 31 March attached. It agrees to Xero now. The credit balances are customer deposits.

Kate Lindqvist (sales manager) resigned on 20 Feb. Her last day was 6 March, and her final pay included her holiday pay.

Leave liability report at 31 March attached again (it's from the payroll system).

Shona
""", reply_to="E06_answers1", attach=["04_Client_Schedules_FY2026/Aged_Receivables_Summary_31-Mar-2026.xlsx", "04_Client_Schedules_FY2026/Payroll_Leave_Liability_31-Mar-2026.xlsx"])

mail("E18_arvo_swap", "2026-05-20 11:44", "shona", ["tom"], "Arvo + swap + options docs", """
Hi Tom

1. Hardware Direct have offered to buy back the Arvo stock (letter attached). Grant says no, we'll use it.
2. The bank says the swap is worth $8,640. Does that mean they owe us money? Should I put it in as an asset?
3. Mere found the options board minute and valuation, both attached.
4. Power invoice for March came on 9 April ($5,888 incl GST). I'll put it in April unless you say otherwise.
5. The Matai invoice dated 1 April (that delivery) is in April's payables.

Shona
""", attach=["05_Third_Party_Documents/Hardware_Direct_Arvo_Buyback_Offer_May2026.pdf", "05_Third_Party_Documents/Board_Resolution_Share_Option_Plan_Jul2025.pdf", "05_Third_Party_Documents/Kowhai_Valuations_Option_Valuation_Jul2025.pdf",
             "05_Third_Party_Documents/Waikato_Power_Invoice_Mar2026.pdf", "05_Third_Party_Documents/Matai_Delivery_Docket_and_Invoice_1Apr2026.pdf", "05_Third_Party_Documents/Kahikatea_FX_Rate_Confirmation_31Mar2026.pdf"])

mail("E19_customer_list", "2026-06-02 19:05", "mere", ["tom"], "Pacific list / KitchenConfig / options", """
Tom, answers to your questions:

Pacific Cabinetry customer list: honestly, about 70% of the work that came with that list was Te Awa jobs. The rest of the customers might be worth about $12k to us now, if we're generous.

KitchenConfig: the first two Pūriri invoices (April/May) were the discovery workshops and feasibility report. We hadn't decided to build it until the June board meeting. The training was for the sales team. The Tui Creative campaign was the launch advertising. I still think it should all be an asset. It's all part of the project!

Options: Kate's are gone. Hemi's still here. I still don't see why we'd put a cost in the accounts when no cash goes out.

M
""")

mail("E20_fitzgerald", "2026-06-19 16:20", "mere", ["tom"], "Fitzgerald - please keep out of accounts", """
Tom

Ruth's letter about the Fitzgerald claim is attached. Ruth reckons it's unlikely they win. Please DON'T put this in the accounts. The bank will panic, and it'll go away.

Also, the doors for their job are sitting in WIP. They're made, but the Fitzgeralds won't let us in to fit them.

M
""", attach=["05_Third_Party_Documents/Lawyer_Letter_Fitzgerald_Claim_Jun2026.pdf"])

mail("E21_voidable", "2026-06-24 10:30", "shona", ["tom"], "Letter from Te Awa liquidators", """
Tom, this letter came from the Te Awa liquidators about the $14,950 they paid us in April. Mere says to ignore it. Attached.

Shona
""", attach=["05_Third_Party_Documents/Te_Awa_Liquidator_Letter_Voidable_Transaction_Jun2026.pdf"])

mail("E22_grant_capex", "2026-06-25 07:02", "grant", ["tom"], "new panel saw", """
Tom, FYI: on 10 June we signed an order for a new sliding panel saw, $95,000 + GST, arriving in August. 30% deposit paid. We'll sell the old one (P01).

Hemi's staying for the long haul, good news for the options thing.

G
""")
print("emails:", len(os.listdir(D)))
