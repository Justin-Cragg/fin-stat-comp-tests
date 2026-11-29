import os, csv, json
from xl import *
from docs import pdf, money
from reportlab.lib.units import mm
from fs import *
from meta import *
from build_xlsx import P, E, Y

def S(k, name): return P(ENT[k]["folder"], "C_Client_Supporting_Docs", name)
WJLH = ("Whitcombe Joinery Limited", "18 Quarry Road, Richmond 7020 | GST 118-442-907 | accounts@whitcombejoinery.example.nz")
KAHU = ("Kahu Bank", "Kahu Bank Limited | Nelson Business Centre, 120 Trafalgar Street, Nelson")

def wjl():
    k = "WJL"
    # ---- debtors ATB
    rows = [["Tasman Bay Homes Ltd",48300,12100,0,0],["Nelson Kitchens Direct Ltd",31650,0,0,0],["Stoke Medical Centre Ltd",22540,0,0,0],
            ["Richmond Mall Fitouts Ltd",19780,8450,0,0],["Mapua Boat Club Inc",6210,0,0,0],["Brightwater School Board of Trustees",14375,0,0,0],
            ["Hira Builders Ltd",27600,9890,3450,0],["Motueka Homes Ltd",24150,0,0,0],["Coastal Cabinetry Ltd",11270,2300,0,0],
            ["Tasman District Council",8050,0,0,0],["Kowhai Homes Ltd (in liquidation)",0,0,0,KOWHAI],["Ridgeview Developments Ltd",0,0,0,0],
            ["Private customers (cash sales on account)",0,4600,1150,0]]
    tot = sum(sum(r[1:]) for r in rows); rows[-1][1] = E[k]["cy"]["1100"] - tot
    rows = [r+[sum(r[1:])] for r in rows]
    assert sum(r[-1] for r in rows) == E[k]["cy"]["1100"]
    wb = Workbook(); ws = sheet(wb,"Aged Receivables",True)
    r = title_block(ws, ["Whitcombe Joinery Limited","Aged Receivables Summary as at 31 March 2026 (GST inclusive)","Xero report - exported 12 May 2026","Ageing by invoice date"])
    table(ws, r, ["Contact","Current","1 month","2 months","3+ months","Total"], rows, money=(1,2,3,4,5), widths=(42,13,13,13,13,14), total_label="Total")
    ws.cell(row=r+len(rows)+4, column=1, value="Note from Sharon: Kowhai Homes went into liquidation in Jan - I haven't written it off, not sure if we can claim the GST back?")
    wb.save(S(k,"WJL_Aged_Receivables_31Mar2026.xlsx"))
    # ---- creditors
    eur_nzd = round(EUR_PAYABLE/EUR_INV)
    rows = [["Brunnwald Beschlaege GmbH (EUR 14,200.00 - inv BB-77215 10/3/26)",eur_nzd,0,0],["Carter Timber Supplies Ltd",38420,0,0],
            ["Nelson Panel & Board Ltd",29870,0,0],["Hardware Direct NZ Ltd",12340,1180,0],["Coatings NZ Ltd",7880,0,0],
            ["Tasman Freight Ltd",4210,0,0],["Network Tasman Power",3950,0,0],["Sundry suppliers",0,0,0]]
    tot = sum(sum(x[1:]) for x in rows); rows[-1][1] = -E[k]["cy"]["2000"] - tot
    rows = [x+[sum(x[1:])] for x in rows]
    wb = Workbook(); ws = sheet(wb,"Aged Payables",True)
    r = title_block(ws, ["Whitcombe Joinery Limited","Aged Payables Summary as at 31 March 2026 (GST inclusive, NZD)","Xero report - exported 12 May 2026",
                         "Foreign currency bills are shown at the NZD rate on the invoice date (no year-end revaluation run)"])
    table(ws, r, ["Contact","Current","1 month","2+ months","Total"], rows, money=(1,2,3,4), widths=(58,13,13,13,14), total_label="Total")
    wb.save(S(k,"WJL_Aged_Payables_31Mar2026.xlsx"))
    # ---- client FAR (incorrect)
    wb = Workbook(); ws = sheet(wb,"FAR",True)
    r = title_block(ws, ["Whitcombe Joinery Limited","Fixed Asset Register - year ended 31 March 2026","Maintained by Sharon Petley (spreadsheet) - sent 12 May 2026"])
    rows = []
    for a in WJL_FAR:
        if a[0] in ("OE03","SW01"): continue
        cost, acc, rate = a[4], a[5], a[6]
        dep = round((cost-acc)*rate)          # client: full year on everything, incl. new saw and sold ute
        rows.append([a[0],a[1],a[3],cost,acc,f"{int(rate*100)}% DV",dep,acc+dep,cost-acc-dep])
    table(ws, r, ["ID","Asset","Purchased","Cost","Accum dep 1/4/25","Rate","Depn FY2026","Accum dep 31/3/26","Book value 31/3/26"],
          rows, money=(3,4,6,7,8), widths=(7,40,12,12,14,9,12,14,14), total_label="Total", total_cols=(3,4,6,7,8))
    wb.save(S(k,"WJL_Fixed_Asset_Register_FY2026_from_client.xlsx"))
    # ---- stocktake
    rm = [("MDF 18mm 2400x1200 (sheets)",310,42.50),("MDF 16mm moisture resistant (sheets)",180,48.00),("Melamine board white 16mm (sheets)",260,55.00),
          ("Birch plywood 18mm (sheets)",64,138.00),("Tasmanian oak lining (lm)",920,14.50),("Rimu veneer panels",22,410.00),
          ("Edge banding 1mm ABS (rolls)",95,62.00),("Laminate benchtop blanks",38,325.00),("Soft-close hinges (boxes of 50)",48,240.00),
          ("Drawer runners full-ext (pairs)",620,28.50),("Handles - assorted (units)",1450,6.20),("Polyurethane lacquer (20L)",26,385.00),
          ("Stain & primer (20L)",18,260.00),("Fixings, glue & consumables",1,0.0)]
    tot = round(sum(q*c for _,q,c in rm),2)
    rm[-1] = ("Fixings, glue & consumables",1,round(STOCK_RM-tot,2))
    wb = Workbook(); ws = sheet(wb,"Summary",True)
    r = title_block(ws, ["Whitcombe Joinery Limited - Stocktake 31 March 2026","Counted by: Tama Rawiri & Jess O'Neill, 31/3/26 4pm - signed off Mark Whitcombe"])
    ws.cell(row=r, column=1, value="Raw materials (see Raw Materials sheet)"); ws.cell(row=r, column=2, value=114300).number_format=MONEY
    ws.cell(row=r+1, column=1, value="Work in progress (see WIP Jobs sheet)"); ws.cell(row=r+1, column=2, value=STOCK_WIP).number_format=MONEY
    ws.cell(row=r+2, column=1, value="TOTAL STOCK 31/3/26").font=BOLD; c=ws.cell(row=r+2, column=2, value=114300+STOCK_WIP); c.number_format=MONEY; c.font=BOLD
    ws.column_dimensions["A"].width=45; ws.column_dimensions["B"].width=14
    ws2 = sheet(wb,"Raw Materials")
    r = title_block(ws2, ["Raw materials count detail 31/3/26 (cost = latest supplier price, excl GST)"])
    table(ws2, r, ["Item","Qty","Unit cost","Extended"], [[n,q,c,round(q*c,2)] for n,q,c in rm], money=(2,3), widths=(42,10,12,14), total_label="Total raw materials", total_cols=(3,), money_fmt=MONEY2)
    ws3 = sheet(wb,"WIP Jobs")
    jobs = [("J2611","Tasman Bay Homes - Lot 14 kitchen & laundry",21400),("J2614","Stoke Medical - reception joinery",18650),
            ("J2617","Motueka Homes - 3x vanity units",6900),("J2619","Richmond Mall - tenancy 12 shopfitting",17350),
            ("J2620","Private - Hamilton kitchen",9800),("J2622","Brightwater School - library shelving",8000)]
    table(ws3, title_block(ws3, ["Work in progress at cost (materials + labour at standard rate) 31/3/26"]), ["Job","Description","Cost to date"],
          [list(j) for j in jobs], money=(2,), widths=(9,48,14), total_label="Total WIP")
    assert sum(j[2] for j in jobs) == STOCK_WIP
    wb.save(S(k,"WJL_Stocktake_31Mar2026.xlsx"))
    # ---- holiday pay
    emps = [("Tama Rawiri (Production Manager)",6820),("Jess O'Neill",3910),("Sam Fale",3480),("Arjun Mehta",3120),("Ella Brooks",2890),
            ("Nikau Paewai",2760),("Connor Walsh",2540),("Liam Petersen (apprentice)",1430),("Mere Tuhiwai",3050),("Dylan Hart",2980),
            ("Grace Kim (estimator)",3610),("Helen Whitcombe (admin)",2150),("Mark Whitcombe",0),("Oscar Reid",0)]
    tot = sum(e[1] for e in emps); emps[-1] = ("Oscar Reid", HOLIDAY_PAY - tot)
    wb = Workbook(); ws = sheet(wb,"Leave Liability",True)
    r = title_block(ws, ["Whitcombe Joinery Limited","Leave liability report as at 31 March 2026 (annual leave owing, at higher of OWP/AWE)","Payroll system export"])
    table(ws, r, ["Employee","Annual leave liability $"], [list(e) for e in emps], money=(1,), widths=(40,22), total_label="Total")
    wb.save(S(k,"WJL_Payroll_Leave_Liability_31Mar2026.xlsx"))
    # ---- prepayments
    wb = Workbook(); ws = sheet(wb,"Prepayments",True)
    r = title_block(ws, ["Whitcombe Joinery Limited - insurance schedule (from broker renewal summary)"])
    table(ws, r, ["Policy","Insurer","Period","Premium excl GST","Months unexpired at 31/3/26","Unexpired $"],
          [["Material damage & business interruption","Southern Mutual Insurance","1/11/25 - 31/10/26",9000,7,5250],
           ["Motor fleet","Southern Mutual Insurance","1/2/26 - 31/1/27",2400,10,2000],
           ["Public & statutory liability","Southern Mutual Insurance","1/7/25 - 30/6/26",2200,3,550]],
          money=(3,5), widths=(36,26,20,14,14,14), total_label="Total")
    ws.cell(row=r+6, column=1, value="Liability policy premium was paid by direct debit monthly - no prepayment arises on that policy (unexpired column shown for reference only).")
    wb.save(S(k,"WJL_Insurance_Schedule_31Mar2026.xlsx"))
    # ---- bank statements
    stmt_close = E[k]["cy"]["1000"] + 4320
    tx = [("2026-03-02","EFTPOS/fees",-48.50),("2026-03-03","Tasman Bay Homes Ltd - INV 5521",23460.00),("2026-03-05","Carter Timber Supplies - AP",-18240.00),
          ("2026-03-09","IRD - GST Jan/Feb",-14880.00),("2026-03-10","PAYROLL - wages w/e 8 Mar",-26130.00),("2026-03-12","Hira Builders Ltd",11270.00),
          ("2026-03-16","Kahu Finance - loan repayment",-1785.00),("2026-03-18","Nelson Kitchens Direct",17900.00),("2026-03-20","Whitcombe Property Ltd - Feb rent INV-0298",-9200.00),
          ("2026-03-20","IRD - PAYE Feb",-15120.00),("2026-03-24","PAYROLL - wages w/e 22 Mar",-25870.00),("2026-03-25","Stoke Medical Centre",22540.00),
          ("2026-03-27","Transfer from business saver",0.00),("2026-03-30","Whitcombe Family Trust - dividend (net of RWT, part)",-55000.00),
          ("2026-03-31","Richmond Mall Fitouts",19780.00),("2026-03-31","Account fees",-32.00)]
    opening = round(stmt_close - sum(t[2] for t in tx), 2)
    with open(S(k,"WJL_KahuBank_Cheque_Statement_Mar2026.csv"),"w",newline="") as f:
        w = csv.writer(f); w.writerow(["Account","12-3456-0789012-00 Whitcombe Joinery Ltd"]); w.writerow(["Date","Description","Amount","Balance"])
        bal = opening; w.writerow(["2026-03-01","OPENING BALANCE","",f"{bal:.2f}"])
        for d,ds,a in tx:
            if a==0: continue
            bal = round(bal+a,2); w.writerow([d,ds,f"{a:.2f}",f"{bal:.2f}"])
        w.writerow(["2026-03-31","CLOSING BALANCE","",f"{bal:.2f}"])
    assert round(bal) == stmt_close
    with open(S(k,"WJL_KahuBank_USD_Statement_Mar2026.csv"),"w",newline="") as f:
        w = csv.writer(f); w.writerow(["Account","12-3456-0789012-USD-01 Whitcombe Joinery Ltd (USD)"]); w.writerow(["Date","Description","Amount USD","Balance USD"])
        w.writerow(["2026-03-01","OPENING BALANCE","","22,100.00"]); w.writerow(["2026-03-11","TT to JoinCAD Inc - maintenance","-3,600.00","18,500.00"])
        w.writerow(["2026-03-31","CLOSING BALANCE","","18,500.00"])
    pdf(S(k,"WJL_Xero_Bank_Reconciliation_31Mar2026.pdf"), *WJLH, "Bank Reconciliation Summary - Cheque account - as at 31 March 2026",
        ["Xero bank reconciliation summary (prepared by Sharon Petley)."],
        [["Item","Amount"],["Balance in Xero (general ledger)",money(E[k]["cy"]["1000"],2)],["Plus: outstanding payments - Carter Timber Supplies (31/3/26)","2,870.00"],
         ["Plus: outstanding payments - Coatings NZ Ltd (31/3/26)","1,450.00"],["Less: un-presented receipts","0.00"],["Statement balance 31/3/26",money(stmt_close,2)]],
        col_widths=(120*mm,40*mm),
        after=["USD account: Xero shows NZD 31,200.00 (USD 18,500.00). No foreign currency revaluation has been run in Xero (Starter plan)."])
    pdf(S(k,"WJL_KahuFinance_Loan_Statement_31Mar2026.pdf"), "Kahu Finance", "Kahu Finance Limited - asset finance", "Loan statement - Whitcombe Joinery Limited - loan 77-1029 (vehicle fleet)",
        ["Statement period 1 April 2025 - 31 March 2026. Interest rate 8.45% p.a. fixed. Security: Isuzu NPR, Ford Ranger (registered on PPSR)."],
        [["","NZ$"],["Opening balance 1/4/25","46,000.00"],["Principal repaid (12 x $1,500)","(18,000.00)"],["Interest charged","3,900.00"],["Interest paid","(3,900.00)"],["Closing balance 31/3/26","28,000.00"],["Principal due within 12 months","18,000.00"]],
        col_widths=(110*mm,40*mm))
    pdf(S(k,"WJL_Board_Resolution_Dividend_28Mar2026.pdf"), *WJLH, "Resolution of the Board - Dividend",
        ["Date: 28 March 2026. Director present: Mark Whitcombe (sole director).",
         "Solvency: the director is satisfied on reasonable grounds that the company will, immediately after the distribution, satisfy the solvency test (Companies Act 1993 s52) and has signed a certificate to that effect.",
         "RESOLVED that a fully imputed dividend of $72,000 (72 cents per share) be paid to the shareholder, the trustees of the Whitcombe Family Trust, with imputation credits of $28,000 attached (28/72).",
         "Resident withholding tax of $5,000 (33% of the gross dividend of $100,000, less imputation credits of $28,000) is to be deducted and paid to Inland Revenue.",
         "The net dividend of $67,000 is to be paid $55,000 in cash on 30 March 2026, with the balance of $12,000 credited to the shareholder's current account in the company.",
         "<br/>Signed: Mark Whitcombe, Director"])
    pdf(S(k,"WJL_Shareholder_Dividend_Statement_28Mar2026.pdf"), *WJLH, "Shareholder dividend statement",
        ["Shareholder: Trustees of the Whitcombe Family Trust (IRD 104-338-561). Shares held: 100,000 ordinary."],
        [["","NZ$"],["Gross dividend (incl. imputation credits)","100,000.00"],["Imputation credits attached","28,000.00"],["Dividend declared (cash amount)","72,000.00"],
         ["Resident withholding tax deducted","5,000.00"],["Net dividend","67,000.00"],["Paid 30/3/26 - Kahu Bank","55,000.00"],["Credited to shareholder current account","12,000.00"]],
        col_widths=(110*mm,40*mm))
    eurinv = round(EUR_PAYABLE/EUR_INV, 2)
    pdf(S(k,"WJL_Invoice_Brunnwald_BB-77215.pdf"), "Brunnwald Beschlaege GmbH", "Industriestrasse 14, 32351 Stemwede, Germany | VAT DE 298 114 556", "INVOICE BB-77215 - 10 March 2026",
        ["Bill to: Whitcombe Joinery Limited, 18 Quarry Road, Richmond, New Zealand. Terms: 60 days. Incoterms FOB Hamburg. Currency: EUR."],
        [["Description","Qty","EUR"],["Concealed hinge system CLIP-110 (cartons)","40","6,800.00"],["Drawer system ProLine 500 (sets)","120","6,300.00"],["Lift-up fittings AVENTO-S","25","1,100.00"],["TOTAL EUR (export - 0% VAT)","","14,200.00"]],
        col_widths=(100*mm,20*mm,35*mm),
        after=[f"Bookkeeper note (handwritten on scan): 'entered at 0.5450 = NZ${eurinv:,.2f}'"])
    pdf(S(k,"WJL_Invoice_JoinCAD_Licence.pdf"), "JoinCAD Software Pty Ltd", "Level 9, 200 Queen Street, Melbourne VIC 3000 | NZ GST reg 131-447-208", "TAX INVOICE JC-NZ-40912 - 4 August 2025",
        ["Customer: Whitcombe Joinery Limited."],
        [["Description","NZ$"],["JoinCAD Pro - perpetual licence, 3 seats (CAD/CAM nesting & CNC output)","24,000.00"],["GST 15%","3,600.00"],["Total","27,600.00"]],
        col_widths=(120*mm,35*mm), after=["Annual maintenance & support (optional) billed separately in USD by JoinCAD Inc."])
    pdf(S(k,"WJL_Sale_Agreement_Nissan_Navara.pdf"), *WJLH, "Vehicle sale agreement & tax invoice WJ-S-0091 - 30 September 2025",
        ["Vehicle: 2017 Nissan Navara, reg KXP221. Purchaser: Tim Galloway, Wakefield. Sold as is where is."],
        [["","NZ$"],["Sale price","14,000.00"],["GST 15%","2,100.00"],["Total received 30/9/25","16,100.00"]], col_widths=(120*mm,35*mm),
        after=["Xero coding (per Sharon): Sundry income 4100 / GST."])
    pdf(S(k,"WJL_Forklift_Lease_Agreement_Summary.pdf"), "Nelson Forklift Hire Limited", "22 Bolt Road, Tahunanui, Nelson", "Equipment rental agreement NFH-1182 - summary of key terms",
        ["Hirer: Whitcombe Joinery Limited. Equipment: Toyota 2.5t electric forklift, serial 8FBE25-41120.",
         "Term: 36 months from 1 July 2025 to 30 June 2028. Rental: $1,150 per month plus GST, payable monthly in advance. No purchase option; equipment returned at end of term. Hirer responsible for daily checks; owner services.",
         "Signed for the hirer: Mark Whitcombe, 24 June 2025."])
    pdf(S(k,"WJL_Ridgeview_Claim_Letter_Feb2026.pdf"), "Coleridge Haig Lawyers", "PO Box 812, Nelson | acting for Ridgeview Developments Limited", "Letter of demand - Ridgeview Terraces project - 16 February 2026",
        ["To: The Director, Whitcombe Joinery Limited.",
         "Our client alleges that kitchen cabinetry supplied by your company to units 1-8 of the Ridgeview Terraces development (contract dated 3 June 2025) has delaminated due to defective edge-banding, and that remedial work has been required.",
         "Our client claims $28,000 (plus GST) being the cost of replacement carcasses and installation. Unless payment is received within 20 working days our client will file proceedings in the Disputes Tribunal / District Court."])
    pdf(S(k,"WJL_Legal_Opinion_Ridgeview_Brandt_Moana.pdf"), "Brandt Moana Lawyers", "45 Bridge Street, Nelson", "Ridgeview Developments claim - our assessment - 9 April 2026",
        ["To: Mark Whitcombe. Privileged & confidential.",
         "We have reviewed the claim, the supply contract, site photographs and the independent report from Tasman Joinery Assessors (24 March 2026) which attributes the delamination primarily to moisture ingress from a plumbing failure during construction.",
         "In our view it is <b>possible but not probable</b> that your company will be found liable. If liability were established, we estimate exposure in the range $15,000 to $28,000 plus costs. We cannot reliably estimate the outcome at this stage. We have notified Southern Mutual (public liability policy, excess $2,500).",
         "We recommend no settlement offer at this stage. Our fees to date: $3,200 + GST (invoiced 31 March 2026)."])
    pdf(S(k,"WJL_Share_Option_Deed_Tama_Rawiri.pdf"), *WJLH, "Share option deed - summary of terms (executed 1 October 2025)",
        ["Grantee: Tama Rawiri, Production Manager. Options: 5,000 options each to subscribe for one ordinary share in Whitcombe Joinery Limited.",
         "Exercise price: $3.00 per share. Independent valuation at grant (Tasman Valuations, Sept 2025): $6.40 per share.",
         "Vesting: 1 October 2028, conditional on continued employment. Lapse: on cessation of employment before vesting, or 1 October 2030.",
         "The shareholder (trustees of the Whitcombe Family Trust) consented to the grant by special resolution dated 26 September 2025."])
    pdf(S(k,"WJL_Liquidator_Notice_Kowhai_Homes.pdf"), "Grant Thornbury Insolvency", "Insolvency practitioners, Christchurch", "Kowhai Homes Limited (in liquidation) - first report to creditors - 22 January 2026",
        ["Kowhai Homes Limited was placed into liquidation by special resolution of shareholders on 12 January 2026.",
         "On present information the liquidators do not expect any distribution to unsecured creditors. Creditors should consider writing off their debts.",
         "Your claim as recorded: Whitcombe Joinery Limited $6,900.00 (incl GST)."])
    pdf(S(k,"WJL_IRD_Account_Statement_Income_Tax.pdf"), "Inland Revenue", "Te Tari Taake | myIR statement of account (extract)", "Income tax account - Whitcombe Joinery Limited - IRD 118-442-907",
        ["Statement as at 30 April 2026."],
        [["Date","Transaction","Debit","Credit"],["15/01/2026","2025 terminal tax payment","",money(12410,2)],
         ["28/08/2025","2026 provisional tax instalment 1","","10,000.00"],["15/01/2026","2026 provisional tax instalment 2","","10,000.00"],["07/03/2026","2026 provisional tax instalment 3 (paid early - due 7/5/26)","","10,000.00"]],
        col_widths=(25*mm,85*mm,25*mm,30*mm))

def wjl_sources():
    """Source documents for the March power accrual, the laptop addition and the shareholder salaries."""
    k = "WJL"
    pdf(S(k,"WJL_Invoice_Network_Tasman_Power_Mar2026.pdf"), "Network Tasman Power", "PO Box 3005, Richmond | GST 077-310-452",
        "TAX INVOICE NTP-260331 - 7 April 2026",
        ["Customer: Whitcombe Joinery Limited, 18 Quarry Road, Richmond 7020.",
         "Electricity supplied 1 March 2026 to 31 March 2026. Due 20 April 2026."],
        [["Item","NZ$"],["Energy and network charges, March 2026","2,700.00"],["GST 15%","405.00"],["Total due","3,105.00"]],
        col_widths=(120*mm,40*mm))
    pdf(S(k,"WJL_Invoice_Laptop_Richmond_Computer_Centre.pdf"), "Richmond Computer Centre Ltd", "Queen Street, Richmond | GST 102-556-713",
        "TAX INVOICE RCC-10482 - 17 November 2025",
        ["Sold to: Whitcombe Joinery Limited. Delivered and in use 17 November 2025. Paid by bank transfer."],
        [["Item","NZ$"],["Dell Latitude laptop for estimator, with dock","3,200.00"],["GST 15%","480.00"],["Total paid","3,680.00"]],
        col_widths=(120*mm,40*mm))
    admin = [("Mark Whitcombe","Director / shareholder-employee",120000),("Helen Whitcombe","Office and accounts (part time)",38000),
             ("Office administrator","Administration",E[k]["cy"]["6230"]-158000)]
    prod = [("Production staff (9)","Factory and installation",E[k]["cy"]["5020"])]
    rows = [[n, r, "Wages - administration", v] for n, r, v in admin] + [[n, r, "Wages - production", v] for n, r, v in prod]
    wb = Workbook(); ws = sheet(wb,"Payroll summary",True)
    r = title_block(ws, ["Whitcombe Joinery Limited","Payroll summary - gross earnings 1 April 2025 to 31 March 2026","Payroll system export"])
    table(ws, r, ["Employee","Role","Account","Gross earnings $"], rows, money=(3,), widths=(26,34,26,18), total_label="Total")
    wb.save(S(k,"WJL_Payroll_Summary_FY2026.xlsx"))

def wpl():
    k = "WPL"; H = ("Whitcombe Property Limited", "18 Quarry Road, Richmond 7020 | GST 121-905-344")
    pdf(S(k,"WPL_Tax_Invoice_INV-0312_March_Rent.pdf"), *H, "TAX INVOICE INV-0312 - 31 March 2026",
        ["To: Whitcombe Joinery Limited, 18 Quarry Road, Richmond. Due: 20 April 2026."],
        [["Description","NZ$"],["Rent - 18 Quarry Road, March 2026 (per deed of variation 18/3/25)","8,000.00"],["GST 15%","1,200.00"],["Total","9,200.00"]],
        col_widths=(120*mm,35*mm), after=["Emailed to accounts@whitcombejoinery.example.nz on 31/3/2026 18:42."])
    pdf(S(k,"WPL_Deed_of_Variation_of_Lease_18Mar2025.pdf"), *H, "Deed of variation of lease - 18 Quarry Road, Richmond",
        ["Landlord: Whitcombe Property Limited. Tenant: Whitcombe Joinery Limited. Original lease dated 1 April 2021 (ADLS form), term 6 years + 2 x 3-year rights of renewal.",
         "Rent review: with effect from 1 April 2025, annual rent is $96,000 plus GST, payable monthly on the 20th of the month following invoice. Outgoings payable by the landlord.",
         "Executed 18 March 2025 by Mark Whitcombe and Helen Whitcombe (directors, landlord) and Mark Whitcombe (director, tenant)."])
    wb = Workbook(); ws = sheet(wb,"Aged Receivables",True)
    r = title_block(ws, ["Whitcombe Property Limited","Aged Receivables Summary as at 31 March 2026","Xero export 12 May 2026"])
    table(ws, r, ["Contact","Current","1 month","2+ months","Total"], [["Whitcombe Joinery Ltd (INV-0312)",9200,0,0,9200]], money=(1,2,3,4), widths=(40,12,12,12,12), total_label="Total")
    wb.save(S(k,"WPL_Aged_Receivables_31Mar2026.xlsx"))
    close = E[k]["cy"]["1000"]
    tx = [("2026-03-02","Kahu Bank - mortgage repayment",-4366.67),("2026-03-20","Whitcombe Joinery Ltd - INV-0298 Feb rent",9200.00),
          ("2026-03-26","Tasman District Council - rates instalment 4",-2817.50),("2026-03-31","Whitcombe Family Trust - interest Q4",-5250.00),("2026-03-31","Account fees",-10.00)]
    opening = round(close - sum(t[2] for t in tx),2)
    with open(S(k,"WPL_KahuBank_Statement_Mar2026_and_Apr2026_extract.csv"),"w",newline="") as f:
        w = csv.writer(f); w.writerow(["Account","12-3456-0811773-00 Whitcombe Property Ltd"]); w.writerow(["Date","Description","Amount","Balance"])
        bal = opening; w.writerow(["2026-03-01","OPENING BALANCE","",f"{bal:.2f}"])
        for d,ds,a in tx: bal = round(bal+a,2); w.writerow([d,ds,f"{a:.2f}",f"{bal:.2f}"])
        w.writerow(["2026-03-31","CLOSING BALANCE","",f"{bal:.2f}"])
        w.writerow(["2026-04-02","Kahu Bank - mortgage repayment","-4366.67",f"{bal-4366.67:.2f}"])
        w.writerow(["2026-04-03","Whitcombe Joinery Ltd - INV-0312 Mar rent","9200.00",f"{bal-4366.67+9200:.2f}"])
    assert round(bal) == close
    pdf(S(k,"WPL_KahuBank_Mortgage_Statement_31Mar2026.pdf"), *KAHU, "Commercial loan statement - Whitcombe Property Limited - loan 12-3456-0811773-90",
        ["Fixed rate 6.15% p.a. to 30 June 2027. Security: first registered mortgage, 18 Quarry Road (RT NL123/456); guarantee from directors."],
        [["","NZ$"],["Opening balance 1/4/25","540,000.00"],["Interest charged FY","32,400.00"],["Repayments (12 x $4,366.67)","(52,400.00)"],["Closing balance 31/3/26","520,000.00"],["Scheduled principal reduction next 12 months","20,000.00"]],
        col_widths=(110*mm,40*mm))

def wft():
    k = "WFT"; H = ("Whitcombe Family Trust", "Trustees: M Whitcombe, H Whitcombe, Tasman Independent Trustees Ltd | 12 Kereru Lane, Mapua 7005")
    # wrong-period statement saved under misleading name
    tx25 = [("2025-03-03","Account fee",-15.00),("2025-03-31","Whitcombe Property Ltd - interest Q4",5250.00),("2025-03-28","Whitcombe Joinery Ltd - dividend",54000.00),
            ("2025-03-29","Transfer to term deposit 88-01",-50000.00),("2025-03-30","Tasman Independent Trustees - fee",-1800.00)]
    op = round(18400 - sum(t[2] for t in tx25),2)
    with open(S(k,"WFT_KahuBank_Statement_Mar2026.csv"),"w",newline="") as f:
        w = csv.writer(f); w.writerow(["Account","12-3456-0577120-00 M & H Whitcombe & Tasman Independent Trustees Ltd ATF Whitcombe Family Trust"])
        w.writerow(["Statement period","01/03/2025 - 31/03/2025"]); w.writerow(["Date","Description","Amount","Balance"])
        bal = op; w.writerow(["2025-03-01","OPENING BALANCE","",f"{bal:.2f}"])
        for d,ds,a in sorted(tx25): bal = round(bal+a,2); w.writerow([d,ds,f"{a:.2f}",f"{bal:.2f}"])
        w.writerow(["2025-03-31","CLOSING BALANCE","",f"{bal:.2f}"])
    close = E[k]["cy"]["1000"]
    tx26 = [("2026-03-03","Account fee",-15.00),("2026-03-06","Victoria University - S Whitcombe fees",-3200.00),("2026-03-14","Weir House - S Whitcombe accommodation",-1650.00),
            ("2026-03-30","Whitcombe Joinery Ltd - dividend",55000.00),("2026-03-31","Whitcombe Property Ltd - interest Q4",5250.00)]
    op = round(close - sum(t[2] for t in tx26),2)
    with open(S(k,"WFT_KahuBank_Statement_Mar2026_CORRECTED.csv"),"w",newline="") as f:
        w = csv.writer(f); w.writerow(["Account","12-3456-0577120-00 M & H Whitcombe & Tasman Independent Trustees Ltd ATF Whitcombe Family Trust"])
        w.writerow(["Statement period","01/03/2026 - 31/03/2026"]); w.writerow(["Date","Description","Amount","Balance"])
        bal = op; w.writerow(["2026-03-01","OPENING BALANCE","",f"{bal:.2f}"])
        for d,ds,a in tx26: bal = round(bal+a,2); w.writerow([d,ds,f"{a:.2f}",f"{bal:.2f}"])
        w.writerow(["2026-03-31","CLOSING BALANCE","",f"{bal:.2f}"])
    assert round(bal)==close
    pdf(S(k,"WFT_Harbour_Brokerage_Annual_Statement_31Mar2026.pdf"), "Harbour Brokerage Limited", "Global investment platform | Account WFT-30071 | Base currency USD",
        "Annual statement 1 April 2025 - 31 March 2026 - Whitcombe Family Trust",
        ["All values in US dollars. Market values at closing prices 31 March 2026."],
        [["Holding","Units","Price USD","Market value USD"],["Global Total World ETF (GTWX)","540","72.50","39,150.00"],["US Large Cap Index ETF (USLC)","95","265.00","25,175.00"],
         ["Developed ex-US ETF (DXUS)","265","55.00","14,575.00"],["Total holdings","","",f"{ETF_USD_26:,.2f}"],["Cash - USD","","",f"{USD_CASH_26:,.2f}"],["Total portfolio","","",f"{ETF_USD_26+USD_CASH_26:,.2f}"]],
        col_widths=(80*mm,20*mm,25*mm,35*mm),
        after=[f"Opening market value 1 April 2025: holdings USD 71,400.00; cash USD {USD_CASH_25:,.2f}.",
               f"Income summary: dividends USD {FDIV_USD:,.2f}; US withholding tax USD {FWHT_USD:,.2f} (15%, W-8BEN on file); net USD {FDIV_USD-FWHT_USD:,.2f}. No purchases or sales during the year.",
               "Original cost of holdings (June 2023): USD 60,000.00."])
    wb = Workbook(); ws = sheet(wb,"Conversion",True)
    r = title_block(ws, ["Whitcombe Family Trust - Harbour Brokerage NZD conversion (prepared by Sharon Petley 12/5/26)"])
    rows = [["ETF holdings 31/3/26",ETF_USD_26,RHIST,ETF_BK],["ETF holdings 31/3/25 (per last year's accounts)",71400,R25,round(71400/R25)],
            ["Unrealised gain posted","","",ETF_BK-round(71400/R25)],["USD cash 31/3/26",USD_CASH_26,R26,round(USD_CASH_26/R26)],
            ["Dividends gross (avg rate)",FDIV_USD,RAVG,FDIV_NZD],["US withholding tax (avg rate)",FWHT_USD,RAVG,FWHT_NZD]]
    table(ws, r, ["Item","USD","NZD/USD rate","NZD"], rows, money=(1,3), widths=(46,12,14,14))
    ws.cell(row=r+8, column=1, value="Sharon: 'I used 0.6100 for the holdings as that's the rate we bought them at - keeps it at cost basis? Cash at the 31 March rate from the RBNZ site.'")
    ws.cell(row=r+9, column=1, value=f"Exchange rates (RBNZ, scenario): 31/3/2025 {R25}; 31/3/2026 {R26}; FY2026 average {RAVG}.")
    wb.save(S(k,"WFT_Harbour_Brokerage_NZD_Conversion_by_bookkeeper.xlsx"))
    pdf(S(k,"WFT_Term_Deposit_Interest_Certificate.pdf"), *KAHU, "Resident withholding tax certificate - year ended 31 March 2026",
        ["Investor: Whitcombe Family Trust (IRD 104-338-561). Account 12-3456-0577120-88 (term deposit $120,000, 4.0% p.a., matures 30/6/2026)."],
        [["","NZ$"],["Gross interest paid","4,800.00"],["RWT deducted @ 33%","1,584.00"],["Net interest credited","3,216.00"]], col_widths=(110*mm,40*mm))
    pdf(S(k,"WFT_Deed_of_Forgiveness_15Mar2026.pdf"), "Brandt Moana Lawyers", "45 Bridge Street, Nelson", "Deed of forgiveness of debt",
        ["Date: 15 March 2026. Parties: Mark Whitcombe and Helen Whitcombe (creditors) and the trustees of the Whitcombe Family Trust (debtor).",
         "Background: the creditors are owed $420,000 by the trust under an acknowledgement of debt dated 14 June 2009.",
         "Forgiveness: in consideration of their natural love and affection for the beneficiaries, the creditors forgive $40,000 of the debt with effect from the date of this deed. The balance of $380,000 remains owing on the existing terms.",
         "Executed as a deed by all parties."])
    pdf(S(k,"WFT_Draft_Trustee_Resolution_Distributions_FY2026.pdf"), *H, "Resolution of trustees - distribution of income for the year ended 31 March 2026 (DRAFT for signing)",
        ["Date: 26 June 2026. Present: Mark Whitcombe, Helen Whitcombe, Grant Ferris (for Tasman Independent Trustees Ltd).",
         "RESOLVED, pursuant to clause 5.1 of the trust deed, to distribute the following amounts from the net income of the trust for the year ended 31 March 2026, to be credited to the beneficiaries' current accounts:",
         "Helen Whitcombe $30,000; Sophie Whitcombe $20,000; Ava Whitcombe $5,000 (to be held on her current account until age 18).",
         "Imputation credits, RWT and foreign tax credits are not streamed and remain with the trustees. The balance of income is retained as trustee income.",
         "Signed: ____________ ____________ ____________"])
    pdf(S(k,"WFT_Invoice_Tasman_Independent_Trustees_TIT-2604.pdf"), TIT["firm"], "PO Box 330, Nelson | GST 098-551-202", "TAX INVOICE TIT-2604 - 14 April 2026",
        ["To: Trustees of the Whitcombe Family Trust."],[["Description","NZ$"],["Independent trustee services, year ended 31 March 2026","3,304.35"],["GST","495.65"],["Total","3,800.00"]],
        col_widths=(120*mm,35*mm), after=["Trust is not GST registered - expense is GST inclusive."])
    pdf(S(k,"WFT_Invoice_Brandt_Moana_Deed_Review.pdf"), "Brandt Moana Lawyers", "45 Bridge Street, Nelson", "TAX INVOICE BM-24418 - 18 March 2026",
        ["Re: Whitcombe Family Trust - review of trust deed against Trusts Act 2019; preparation of deed of forgiveness."],
        [["Description","NZ$"],["Professional fees incl GST","1,250.00"]], col_widths=(120*mm,35*mm))

def whp():
    k = "WHP"; H = ("M & H Whitcombe Partnership", "7 Totara Street rental | c/- 12 Kereru Lane, Mapua 7005")
    pdf(S(k,"WHP_Tasman_Property_Management_Annual_Statement_FY2026.pdf"), "Tasman Property Management Ltd", "Residential property managers, Stoke", "Owner annual statement 1 April 2025 - 31 March 2026 - 7 Totara Street, Stoke",
        ["Owner: M & H Whitcombe. Tenant: J & K Robinson, $640 per week, fixed term to 30/11/2026. Bond $2,560 lodged with Tenancy Services."],
        [["","NZ$ (GST incl)"],["Rent collected (52 weeks x $640)","33,280.00"],["Management fee 8% + GST","(3,061.76)"],["Paid to owner","30,218.24"]],
        col_widths=(110*mm,40*mm), after=["Rates, insurance, water and maintenance are paid directly by the owners."])
    wb = Workbook(); ws = sheet(wb,"Repairs",True)
    r = title_block(ws, ["M & H Whitcombe Partnership - repairs & maintenance listing FY2026 (from Xero, account 6200)"])
    rows = [["2025-05-14","Stoke Plumbing - leaking cistern","Repair",780],["2025-08-02","Smoke alarm battery replacement","Repair",120],
            ["2025-09-19","Garden tidy & hedge (pre-inspection)","Repair",600],["2025-10-06","Nelson Heat Pumps Ltd - supply & install 7kW heat pump (Healthy Homes)","Repair?",4800],
            ["2025-11-24","Coastline Builders Ltd - kitchen renovation (new cabinetry, benchtop, splashback, plumbing)","Repair?",14500],
            ["2026-01-15","Paint touch-ups hallway","Repair",850],["2026-03-03","Locksmith - rekey after tenant change","Repair",300]]
    table(ws, r, ["Date","Supplier / description","Bookkeeper coding","NZ$ incl GST"], rows, money=(3,), widths=(12,70,16,14), total_label="Total")
    assert sum(x[3] for x in rows) == 21950
    wb.save(S(k,"WHP_Repairs_Maintenance_Listing_FY2026.xlsx"))
    pdf(S(k,"WHP_Invoice_Coastline_Builders_Kitchen.pdf"), "Coastline Builders Ltd", "Richmond, Nelson | GST 117-220-981", "TAX INVOICE CB-1063 - 24 November 2025",
        ["Client: M & H Whitcombe, 7 Totara Street, Stoke."],
        [["Description","NZ$"],["Remove existing 1998 kitchen; supply & install new kitchen cabinetry, stone benchtop, tiled splashback; relocate sink & plumbing; electrical for new layout","12,608.70"],["GST","1,891.30"],["Total","14,500.00"]],
        col_widths=(125*mm,35*mm), after=["Note from Helen on email: 'the old kitchen was falling apart so this is really just a repair isn't it?'"])
    pdf(S(k,"WHP_Invoice_Nelson_Heat_Pumps.pdf"), "Nelson Heat Pumps Ltd", "Annesbrook, Nelson", "TAX INVOICE NHP-5521 - 6 October 2025",
        ["Supply and install 7.0kW high-wall heat pump (living area) to meet Healthy Homes heating standard. New installation - no previous fixed heater."],
        [["Description","NZ$"],["Heat pump unit, install, electrical","4,173.91"],["GST","626.09"],["Total","4,800.00"]], col_widths=(125*mm,35*mm))
    pdf(S(k,"WHP_Partnership_Agreement_2018_extract.pdf"), "Partnership Agreement - M & H Whitcombe", "Prepared by Brandt Moana Lawyers | executed 1 August 2018", "Extract - clauses 1, 6 and 14",
        ["1. The partners are Mark Whitcombe and Helen Whitcombe, carrying on business as residential property investors under the name 'M & H Whitcombe Partnership'.",
         "6.1 The partners shall share the net profits and bear the net losses of the partnership in equal shares.",
         "6.2 Capital contributions shall be credited to each partner's capital account and shall not bear interest.",
         "14.1 This agreement may only be varied in writing signed by all partners. Any variation takes effect from the date stated in it, which may not be earlier than the start of the income year in which it is signed.",
         "Signed: Mark Whitcombe, Helen Whitcombe. Witness: O Brandt, Solicitor, Nelson."])
    pdf(S(k,"WHP_DRAFT_Variation_60-40_unsigned.pdf"), "DRAFT - Variation of Partnership Agreement", "Drafted by Helen Whitcombe (Word template) - not reviewed by solicitor",
        "Variation of profit sharing ratio",
        ["The partners agree that, with effect from 1 April 2025, clause 6.1 is replaced: 'The partners shall share net profits and bear net losses as to Mark Whitcombe 60% and Helen Whitcombe 40%.'",
         "Signed: ____________________ (Mark Whitcombe)    ____________________ (Helen Whitcombe)    Date: __________"], stamp="UNSIGNED DRAFT")
    close = E[k]["cy"]["1000"]
    tx = [("2026-03-02","Kahu Bank - mortgage",-2825.00),("2026-03-09","Tasman Property Mgmt - Feb rent to owner",2380.64),("2026-03-16","M Whitcombe - contribution",1250.00),
          ("2026-03-16","H Whitcombe - contribution",1250.00),("2026-03-20","TDC rates instalment 4",-870.00),("2026-03-31","Account fee",-5.00)]
    op = round(close - sum(t[2] for t in tx),2)
    with open(S(k,"WHP_KahuBank_Statement_Mar2026.csv"),"w",newline="") as f:
        w = csv.writer(f); w.writerow(["Account","12-3456-0698211-00 M & H Whitcombe"]); w.writerow(["Date","Description","Amount","Balance"])
        bal = op; w.writerow(["2026-03-01","OPENING BALANCE","",f"{bal:.2f}"])
        for d,ds,a in tx: bal=round(bal+a,2); w.writerow([d,ds,f"{a:.2f}",f"{bal:.2f}"])
        w.writerow(["2026-03-31","CLOSING BALANCE","",f"{bal:.2f}"])
    assert round(bal)==close
    pdf(S(k,"WHP_KahuBank_Mortgage_Statement_31Mar2026.pdf"), *KAHU, "Home loan statement - M & H Whitcombe - loan 12-3456-0698211-91 (7 Totara Street)",
        ["Floating rate (6.35% at 31/3/26). Security: first mortgage over 7 Totara Street, Stoke."],
        [["","NZ$"],["Opening balance 1/4/25","410,000.00"],["Interest charged","25,900.00"],["Repayments","(33,900.00)"],["Closing balance 31/3/26","402,000.00"]],
        col_widths=(110*mm,40*mm))

def group():
    G = lambda n: P("05_Group_Related_Parties", n)
    # bookkeeper's (incorrect) intercompany summary
    wb = Workbook(); ws = sheet(wb,"Intercompany",True)
    r = title_block(ws, ["Whitcombe group - intercompany balances 31 March 2026 (prepared by Sharon Petley)","'All agreed - ready for you to finalise' - S.P. 12/5/26"])
    rows = [["Rent receivable - Whitcombe Property from Whitcombe Joinery",9200,"Per WPL ledger","Agreed"],
            ["Loan - Trust to Whitcombe Property",350000,"Per WFT & WPL ledgers","Agreed"],
            ["Interest FY2026 - Whitcombe Property to Trust",21000,"Both ledgers","Agreed"],
            ["Dividend FY2026 - Whitcombe Joinery to Trust",55000,"Per bank","Agreed"],
            ["Trust current account in Whitcombe Joinery",0,"Nil","Agreed"]]
    table(ws, r, ["Balance / transaction","Amount $","Source","Status"], rows, money=(1,), widths=(58,14,26,12))
    wb.save(G("Bookkeeper_Intercompany_Summary_31Mar2026.xlsx"))
    # template for the preparer
    wb = Workbook(); ws = sheet(wb,"RP Reconciliation",True)
    r = title_block(ws, ["Whitcombe group - related-party reconciliation FY2026 (to be completed by preparer)",
        "Each balance/transaction must agree between the two entities' ledgers. Show differences and the adjusting entity.",
        "No consolidation is prepared - each entity has its own special purpose FS."])
    rows = [["RP-1","Rent receivable / payable 31/3/26","WPL 1100","WJL 2010",None,None,None,0,0,"Agreed"],
            ["RP-2","Rent income / expense FY2026","WPL 4000","WJL 6190",None,None,None,92400,92400,"Agreed"],
            ["RP-3","Loan Trust -> WPL 31/3/26","WFT 1520","WPL 2500",None,None,None,350000,350000,"Agreed"],
            ["RP-4","Interest Trust <- WPL FY2026","WFT 4020","WPL 6145",None,None,None,21000,21000,"Agreed"],
            ["RP-5","Dividend WJL -> Trust FY2026 (cash amount incl RWT)","WFT 4000","WJL 3200",None,None,None,54000,54000,"Agreed"],
            ["RP-6","Trust current account in WJL 31/3/26","WFT 1100","WJL 2300",None,None,None,0,0,"Agreed"],
            ["RP-7","RWT on dividend","WFT 1150 (part)","WJL 2140",None,None,None,0,0,"PY: not deducted (F-4)"]]
    table(ws, r, ["Ref","Item","Entity A account","Entity B account","FY2026 Entity A","FY2026 Entity B","Difference","FY2025 A","FY2025 B","FY2025 status"],
          rows, money=(4,5,6,7,8), widths=(7,44,16,16,14,14,12,12,12,20))
    wb.save(G("Related_Party_Reconciliation_Template_FY2026.xlsx"))
    pdf(G("Whitcombe_Group_Structure.pdf"), FIRM["name"], FIRM["addr"], "Whitcombe family group - structure chart (permanent file, updated Aug 2025)",
        ["<b>Mark & Helen Whitcombe</b> (settlors, trustees, beneficiaries)",
         "&nbsp;&nbsp;|-- <b>Whitcombe Family Trust</b> (trustees: Mark, Helen, Tasman Independent Trustees Ltd; discretionary beneficiaries: Mark, Helen, Sophie b.2006, Liam b.2009, Ava b.12/9/2011)",
         "&nbsp;&nbsp;|&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;|-- 100% <b>Whitcombe Joinery Limited</b> (trading company; director Mark)",
         "&nbsp;&nbsp;|&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;|-- $350,000 loan @6% to Whitcombe Property Limited",
         "&nbsp;&nbsp;|-- 50/50 <b>Whitcombe Property Limited</b> (look-through company) - owns 18 Quarry Road, leased to Whitcombe Joinery",
         "&nbsp;&nbsp;|-- 50/50 <b>M & H Whitcombe Partnership</b> - residential rental, 7 Totara Street, Stoke",
         "<br/><b>Reporting</b>: four separate special purpose financial statements. No consolidation or group accounts are required (no entity is large or a public entity; the trust is not a parent for reporting purposes under the special purpose frameworks used).",
         "<b>Balance date</b>: 31 March for all entities. <b>Bookkeeper</b>: Sharon Petley (Petley Bookkeeping Services) keeps all four Xero files.",
         "<b>Inter-entity flows</b>: WJL pays rent to WPL; WJL pays dividends to the Trust; WPL pays interest to the Trust; Mark & Helen draw from WPL and contribute to WHP."])

if __name__ == "__main__":
    wjl(); wjl_sources(); wpl(); wft(); whp(); group(); print("support ok")
