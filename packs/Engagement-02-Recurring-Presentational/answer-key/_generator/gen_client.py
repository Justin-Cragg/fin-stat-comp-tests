import os, sys
from datetime import date
from model import *
from xl import Book, dc

OUT = sys.argv[1]
CD = os.path.join(OUT, "client-pack", "03-Current-Year-Client-Data")
os.makedirs(CD, exist_ok=True)
CO = "Ridgeline Surveying & Planning Limited"

# ------------------------------------------------ CY trial balance (Xero export style)
b = Book()
rows, td, tc = [], 0, 0
for code, v in CY_TB.items():
    if abs(v) < 0.005 and code not in ("3200",):
        continue
    d, c = dc(v)
    td += d or 0; tc += c or 0
    rows.append([code, COA[code][0], COA[code][1], d, c])
b.sheet("Trial Balance", [f"Trial Balance", CO, "As at 31 March 2026", "Accrual basis. Exported from Xero 14 Oct 2026 by L. Brennan"],
        ["Account Code", "Account", "Account Type", "Debit", "Credit"], rows, [12, 44, 20, 16, 16],
        totals=["", "Total", "", round(td, 2), round(tc, 2)],
        notes=["Note: Retained Earnings shown is the balance brought forward at 1 April 2025. Current year earnings are the net of revenue and expense accounts above."])
b.save(os.path.join(CD, "CY-Trial-Balance-31Mar2026.xlsx"))
assert abs(td - tc) < 0.01

# ------------------------------------------------ AR aged listing
AR = [  # name, current, 1 month, 2 months, 3+ months
    ("Bayline Civil Ltd", 38640.00, 12075.00, 0, 0),
    ("Omokoroa Heights Ltd Partnership", 29325.00, 0, 0, 0),
    ("Coastline Developments Ltd", 21562.50, 9487.50, 0, 0),
    ("Western Bay Homes Ltd", 18113.00, 6210.00, 0, 0),
    ("Tauriko Business Estate Ltd", 16675.00, 0, 4140.00, 0),
    ("Katikati Orchards Trust", 4312.50, 2300.00, 0, 0),
    ("Mount Maunganui Marine Ltd", 11500.00, 0, 0, 0),
    ("Te Puke Kiwifruit Packers Ltd", 8970.00, 3450.00, 0, 0),
    ("Welcome Bay Medical Centre Ltd", 3220.00, 0, 0, 0),
    ("Pyes Pa Lifestyle Ltd", 9545.00, 0, 0, 1725.00),
    ("Hunt, D & S", 2357.50, 0, 0, 0),
    ("Matua Property Group Ltd", 21390.00, 4600.00, 0, 0),
    ("Kaimai Homes Ltd", 0, 0, 3910.00, 7475.00),
    ("Papamoa Lifestyle Village Ltd", -2875.00, 0, 0, 0),
    ("Jensen, R & K", -575.00, 0, 0, 0),
]
_tot = round(sum(sum(x[1:]) for x in AR), 2)
_gap = round(CY_TB["1100"] - _tot, 2)
AR[0] = (AR[0][0], round(AR[0][1] + _gap, 2), *AR[0][2:])
rows = [[n, c, m1, m2, m3, round(c + m1 + m2 + m3, 2)] for n, c, m1, m2, m3 in AR]
cols = list(zip(*[r[1:] for r in rows]))
b = Book()
b.sheet("Aged Receivables", ["Aged Receivables Summary", CO, "As at 31 March 2026 (ageing by invoice date)"],
        ["Contact", "Current", "< 1 Month", "1 Month", "2 Months", "Total"],
        [[r[0], r[1], r[2], r[3], r[4], r[5]] for r in rows], [36, 14, 14, 14, 14, 14],
        totals=["Total"] + [round(sum(c), 2) for c in cols])
b.save(os.path.join(CD, "AR-Aged-Receivables-31Mar2026.xlsx"))
assert abs(sum(r[5] for r in rows) - CY_TB["1100"]) < 0.01

# ------------------------------------------------ AP aged listing
AP = [
    ("BOP Set-out Services Ltd", 14375.00, 0, 0),
    ("Kahu Geospatial Ltd", 9890.00, 0, 0),
    ("12d Solutions Pty Ltd", 2760.00, 0, 0),
    ("Trimble NZ Ltd", -1840.00, 0, 0),
    ("Placemakers Tauranga", -612.50, 0, 0),
    ("Survey Supplies NZ Ltd", 4186.30, 1218.50, 0),
    ("Land Information NZ (fees)", 3105.00, 0, 0),
    ("Tauranga City Council (consent fees)", 6440.00, 0, 0),
    ("Western Bay of Plenty District Council", 2875.00, 0, 0),
    ("Harbourside Property Holdings Ltd (rent)", 0, 0, 0),
    ("Bay Fuel Cards Ltd", 3421.80, 0, 0),
    ("Tauranga Toyota", 1240.65, 0, 0),
    ("Fitzroy Ford Tauranga", 64000.00, 0, 0),
    ("Officemax NZ", 612.40, 0, 0),
    ("Spark Business", 0, 0, 0),
    ("Mt Cleaning Co", 598.00, 0, 0),
]
_tot = round(sum(sum(x[1:]) for x in AP), 2)
_gap = round(-CY_TB["2000"] - _tot, 2)
AP[0] = (AP[0][0], round(AP[0][1] + _gap, 2), *AP[0][2:])
rows = [[n, c, m1, m2, round(c + m1 + m2, 2)] for n, c, m1, m2 in AP if (c or m1 or m2)]
cols = list(zip(*[r[1:] for r in rows]))
b = Book()
b.sheet("Aged Payables", ["Aged Payables Summary", CO, "As at 31 March 2026"],
        ["Contact", "Current", "1 Month", "2 Months", "Total"], rows, [40, 14, 14, 14, 14],
        totals=["Total"] + [round(sum(c), 2) for c in cols])
b.save(os.path.join(CD, "AP-Aged-Payables-31Mar2026.xlsx"))
assert abs(sum(r[4] for r in rows) + CY_TB["2000"]) < 0.01

# ------------------------------------------------ Bank statements
STMT_CLOSE = -9961.70
UNPRESENTED = [(date(2026, 3, 31), "Batch payment - suppliers (14 items)", -12418.15), (date(2026, 3, 31), "Spark Business - DD prepay", -1850.00)]
assert round(sum(x[2] for x in UNPRESENTED), 2) == -14268.15
assert round(STMT_CLOSE + sum(x[2] for x in UNPRESENTED), 2) == round(CY_ADJ["1000"], 2)
mar = [
    (date(2026, 3, 2), "Payroll - fortnight ending 1 Mar", -39212.40),
    (date(2026, 3, 2), "Harbourside Property Holdings - March rent", -9200.00),
    (date(2026, 3, 3), "Bayline Civil Ltd - INV 10466", 18630.00),
    (date(2026, 3, 4), "Matua Property Group - INV 10459", 12420.00),
    (date(2026, 3, 5), "Coastline Developments - INV 10470", 9487.50),
    (date(2026, 3, 6), "Survey Supplies NZ - Feb statement", -4880.20),
    (date(2026, 3, 9), "Omokoroa Heights LP - INV 10471", 26450.00),
    (date(2026, 3, 10), "Bay Fuel Cards - Feb", -2984.11),
    (date(2026, 3, 11), "Transfer to Coastal Savings 0274", -20000.00),
    (date(2026, 3, 12), "Aerial Tech NZ - DJI Matrice 350 RTK kit", -23000.00),
    (date(2026, 3, 13), "Te Puke Kiwifruit Packers - INV 10452", 6900.00),
    (date(2026, 3, 15), "Harbour Bank Loan 01-0455-0098231-01 repayment", -3100.00),
    (date(2026, 3, 15), "Tane Family Trust - loan interest March", -400.00),
    (date(2026, 3, 16), "Payroll - fortnight ending 15 Mar", -39588.75),
    (date(2026, 3, 17), "Western Bay Homes - INV 10474", 14260.00),
    (date(2026, 3, 18), "IRD - PAYE February", -30118.00),
    (date(2026, 3, 19), "Tauriko Business Estate - INV 10461", 10350.00),
    (date(2026, 3, 20), "Fitzroy Ford Tauranga - deposit Ranger RGL001", -5000.00),
    (date(2026, 3, 23), "M Fitzgerald - drawings", -6000.00),
    (date(2026, 3, 23), "A Tane - drawings", -4000.00),
    (date(2026, 3, 24), "Mount Maunganui Marine - INV 10468", 8625.00),
    (date(2026, 3, 25), "Kahu Geospatial - INV 2277", -5175.00),
    (date(2026, 3, 26), "Pyes Pa Lifestyle - INV 10455", 5520.00),
    (date(2026, 3, 27), "Katikati Orchards Trust - INV 10463", 3450.00),
    (date(2026, 3, 30), "Payroll - fortnight ending 29 Mar", -39410.62),
    (date(2026, 3, 31), "Account maintenance fee", -38.00),
    (date(2026, 3, 31), "Merchant services fee - March", -49.50),
]
mar_open = round(STMT_CLOSE - sum(x[2] for x in mar), 2)
def stmt_rows(opening, txns):
    out, bal = [], opening
    for d, desc, amt in txns:
        bal = round(bal + amt, 2)
        out.append([d, desc, -amt if amt < 0 else None, amt if amt > 0 else None, bal])
    return out, bal
b = Book()
r1, close1 = stmt_rows(mar_open, mar)
assert round(close1, 2) == STMT_CLOSE
b.sheet("Cheque Mar-2026", ["Harbour Bank - Business Cheque 01-0455-0098231-00", CO,
                            "Statement 1 March 2026 to 31 March 2026  |  Overdraft limit: $50,000.00", f"Opening balance: {mar_open:,.2f}"],
        ["Date", "Particulars", "Withdrawals", "Deposits", "Balance"], r1, [12, 52, 14, 14, 14],
        notes=["Negative balance = overdrawn."])
apr = [
    (date(2026, 4, 1), "Batch payment - suppliers (14 items)", -12418.15),
    (date(2026, 4, 1), "Harbourside Property Holdings - April rent", -9200.00),
    (date(2026, 4, 1), "Bayline Civil Ltd - INV 10478", 24150.00),
    (date(2026, 4, 2), "Spark Business - DD prepay", -1850.00),
    (date(2026, 4, 2), "Omokoroa Heights LP - INV 10482", 29325.00),
    (date(2026, 4, 7), "IRD - income tax 2025 terminal", -18764.00),
    (date(2026, 4, 8), "Matua Property Group - INV 10480", 21390.00),
    (date(2026, 4, 9), "Bayview Developments Ltd - INV 10511 remittance 09/04", 5500.00),
    (date(2026, 4, 13), "Payroll - fortnight ending 12 Apr", -39830.20),
    (date(2026, 4, 14), "Western Bay Homes - INV 10486", 18113.00),
    (date(2026, 4, 15), "Harbour Bank Loan 01-0455-0098231-01 repayment", -3100.00),
]
r2_, _ = stmt_rows(STMT_CLOSE, apr)
b.sheet("Cheque Apr-2026 (1-15)", ["Harbour Bank - Business Cheque 01-0455-0098231-00", CO,
                                   "Statement 1 April 2026 to 15 April 2026 (interim)", f"Opening balance: {STMT_CLOSE:,.2f}"],
        ["Date", "Particulars", "Withdrawals", "Deposits", "Balance"], r2_, [12, 52, 14, 14, 14])
visa = [(date(2026, 3, 3), "Xero subscription", -147.00), (date(2026, 3, 6), "Air NZ - Wellington LINZ meeting", -612.40),
        (date(2026, 3, 11), "Adobe", -89.99), (date(2026, 3, 14), "Mount Brewing Co - client lunch", -284.50),
        (date(2026, 3, 18), "Bunnings Tauranga", -342.86), (date(2026, 3, 20), "Payment received - thank you", 3412.65),
        (date(2026, 3, 24), "Microsoft 365", -496.80), (date(2026, 3, 27), "Z Energy Bethlehem", -168.40),
        (date(2026, 3, 30), "Trimble Business Center maintenance", -2044.45)]
v_open = round(-4186.40 - sum(x[2] for x in visa), 2)
r3, vc = stmt_rows(v_open, visa)
assert round(vc, 2) == -4186.40
b.sheet("Visa Mar-2026", ["Harbour Bank - Business Visa xxxx-xxxx-xxxx-4471", CO, "Statement period 1 March 2026 to 31 March 2026",
                          f"Opening balance owing: {-v_open:,.2f}"],
        ["Date", "Transaction", "Debits", "Credits", "Balance"], r3, [12, 52, 14, 14, 14],
        notes=["Closing balance owing $4,186.40. Payment due 25 April 2026. Negative balance = amount owing."])
sav = [(date(2025, 4, 1), "Opening balance", 0.0), (date(2025, 8, 29), "Transfer from 01-0455-0098231-00", 40000.00),
       (date(2025, 9, 2), "Transfer to 01-0455-0098231-00", -40000.00),
       (date(2026, 3, 11), "Transfer from 01-0455-0098231-00", 20000.00),
       (date(2026, 3, 13), "Transfer from 01-0455-0098231-00", 40000.00),
       (date(2026, 3, 31), "Interest credited (gross 3,150.00 less RWT 882.00)", SAVER_NET_INT)]
r4, sc = stmt_rows(185000.00, sav[1:])
b.sheet("Coastal Saver FY", ["Coastal Savings Bank - Business Saver 0274-118832", CO, "Statement 1 April 2025 to 31 March 2026",
                             "Opening balance: 185,000.00"], ["Date", "Particulars", "Withdrawals", "Deposits", "Balance"], r4,
        [12, 52, 14, 14, 14],
        notes=["Interest is credited annually on 31 March. RWT deducted at 28% (company rate). No RWT exemption held.",
               "Interest certificate: Gross interest 3,150.00 | RWT deducted 882.00 | Net interest 2,268.00"])
assert round(sc, 2) == round(CY_TB["1020"], 2)
b.save(os.path.join(CD, "Bank-Statements-Mar-Apr2026.xlsx"))

# ------------------------------------------------ Client bank rec (contains errors)
b = Book()
rows = [["Balance in Xero at 31/03/2026", CY_TB["1000"]], ["", None],
        ["Plus: Outstanding payments", None]] + [[f"   {d:%d/%m/%Y}  {desc}", -a] for d, desc, a in UNPRESENTED] + [
        ["", None], ["Less: Outstanding receipts", None], ["   31/03/2026  Bayview Developments Ltd - INV 10511 (deposited 31/3)", -BAYVIEW],
        ["", None], ["Statement balance per reconciliation", round(CY_TB["1000"] + 14268.15 - BAYVIEW, 2)],
        ["Statement balance per bank", STMT_CLOSE],
        ["Unreconciled difference", round(CY_TB["1000"] + 14268.15 - BAYVIEW - STMT_CLOSE, 2)]]
b.sheet("Bank Rec", ["Bank Reconciliation Summary", CO, "Harbour Bank - Business Cheque  |  As at 31 March 2026",
                     "Prepared by: Lisa Brennan 10/04/2026"], ["", "NZ$"], rows, [64, 16],
        notes=["Comment (LB): small difference is rounding - happy for it to go to sundry. All reconciled otherwise."])
b.save(os.path.join(CD, "Client-Bank-Reconciliation-31Mar2026.xlsx"))

# ------------------------------------------------ Loan statement
b = Book()
rows = [[x["date"], "Scheduled repayment", 3100.00, x["interest"], x["principal"], x["closing"]] for x in LOAN_CY]
b.sheet("Loan Statement", ["Harbour Bank - Business Term Loan 01-0455-0098231-01", CO,
                           "Annual statement 1 April 2025 to 31 March 2026",
                           f"Opening principal 1/4/2025: {LOAN_PY_CLOSE:,.2f}  |  Fixed rate 7.25% p.a. to 15/08/2027  |  Repayment $3,100.00 monthly (P&I) on 15th  |  Final maturity 15/08/2029"],
        ["Date", "Transaction", "Repayment", "Interest", "Principal", "Closing principal"], rows, [12, 26, 14, 14, 14, 18],
        totals=["", "Total", 37200.00, LOAN_CY_INTEREST, LOAN_CY_PRINCIPAL, LOAN_CY_CLOSE],
        notes=["Interest calculated monthly on opening principal at 7.25%/12. Secured by GSA over all present and after-acquired property.",
               "Covenant: overdraft facility $50,000 reviewed annually (next review 30/09/2026)."])
b.save(os.path.join(CD, "Loan-Statement-HarbourBank-FY2026.xlsx"))

# ------------------------------------------------ Payroll reports (wrong date + correct)
STAFF = ["Hemi Walker", "Priya Nair", "Tom Sinclair", "Ana Fifita", "Jack McKenzie", "Mei Chen", "Liam O'Connor",
         "Sophie Hart", "Rawiri Ngata", "Lisa Brennan", "Ben Taylor", "Grace Wu"]
W = [7.1, 9.8, 4.2, 11.6, 6.3, 8.9, 3.4, 10.2, 5.5, 2.4, 9.1, 21.5]
def hp_rows(total):
    s = sum(W); rows = []; acc = 0
    for i, (n, w) in enumerate(zip(STAFF, W)):
        amt = round(total * w / s, 2) if i < len(STAFF) - 1 else round(total - acc, 2)
        acc = round(acc + amt, 2)
        rate = 34.5 + (i * 3.75) % 22
        rows.append([n, round(amt / (rate * 8), 2), round(rate, 2), amt])
    return rows
for label, total, fname in [("30 April 2026", HOLIDAY_WRONG_APR, "Payroll-Holiday-Pay-Liability-30Apr2026.xlsx"),
                            ("31 March 2026", HOLIDAY_CY, "Payroll-Holiday-Pay-Liability-31Mar2026.xlsx")]:
    b = Book()
    rs = hp_rows(total)
    b.sheet("Holiday Pay Liability", ["Leave Liability Report", CO, f"As at {label}", "Source: payroll system (annual leave + alternative holidays owing)"],
            ["Employee", "Days owing", "Average daily rate / 8", "Liability $"], rs, [26, 12, 20, 16],
            totals=["Total", None, None, round(sum(r[3] for r in rs), 2)])
    if "31Mar" in fname:
        b.sheet("PAYE March 2026", ["Employment Information Summary - March 2026 (paid 20 April 2026)", CO],
                ["Component", "Amount"], [["PAYE", 22480.00], ["KiwiSaver employee + employer", 6240.00], ["ESCT", 1318.00], ["Student loan deductions", 1168.00]],
                [36, 16], totals=["Total payable to IRD", 31206.00])
    b.save(os.path.join(CD, fname))

# ------------------------------------------------ GST return
b = Book()
sales_incl, gst_out = 324875.00, round(324875.00 * 3 / 23, 2)
gst_in = round(gst_out + 6318.40, 2)
purch_incl = round(gst_in * 23 / 3, 2)
b.sheet("GST101A Feb-Mar", ["GST Return (GST101A) - period 1 Feb 2026 to 31 Mar 2026", CO, "GST number 118-552-907  |  Invoice basis  |  Two-monthly",
                            "Filed 28/04/2026"], ["Box", "Description", "Amount"],
        [[5, "Total sales and income (incl GST)", sales_incl], [6, "Zero-rated supplies", 0.0], [8, "GST collected on sales", gst_out],
         [9, "Adjustments", 0.0], [10, "Total GST collected", gst_out], [11, "Total purchases and expenses (incl GST)", purch_incl],
         [12, "GST on purchases", gst_in], [13, "Credit adjustments", 0.0], [14, "Total GST credit", gst_in],
         [15, "GST refund due", 6318.40]], [8, 48, 16],
        notes=["Includes GST on Ford Ranger ($9,000.00) and DJI Matrice drone kit ($3,000.00) purchased March 2026.", "Refund received 12/05/2026."])
b.save(os.path.join(CD, "GST-Return-FebMar2026.xlsx"))

# ------------------------------------------------ WIP / job report
JOBS = [("J25-118", "Omokoroa Heights - Stage 2 subdivision scheme plan", "", 9200.00),
        ("J25-131", "Tauriko Business Estate - lot 14 set-out", "", 6850.00),
        ("J25-140", "Matua Property Group - resource consent (land use)", "", 12400.00),
        ("J25-142", "Western Bay Homes - as-built survey x6", "", 7300.00),
        ("J25-147", "Te Puna - Hollis subdivision feasibility", "", WIP_TE_PUNA),
        ("J25-150", "Bayline Civil - topographic survey SH2", "", 15600.00),
        ("J25-152", "Mt Maunganui Marine - hardstand survey", "", 3450.00),
        ("J25-155", "Katikati Orchards Trust - boundary adjustment", "", 5100.00),
        ("J25-158", "Pyes Pa Lifestyle - stage 4 engineering plans", "", 8950.00)]
_jt = sum(j[3] for j in JOBS)
JOBS.append(("J26-003", "Papamoa Lifestyle Village - stage 3 planning (pre-retainer)", "", round(WIP_CY_REPORT - _jt, 2)))
rows = [[j, d, round(v / 165, 1), v] for j, d, _, v in JOBS]
b = Book()
b.sheet("Unbilled WIP", ["Unbilled Work in Progress by Job", CO, "As at 31 March 2026 (time at charge-out rates, after write-downs)", "Source: WorkflowMax-style practice system"],
        ["Job", "Description", "Hours", "Unbilled value $ (excl GST)"], rows, [10, 56, 10, 22],
        totals=["", "Total", None, round(sum(r[3] for r in rows), 2)])
b.save(os.path.join(CD, "WIP-Job-Report-31Mar2026.xlsx"))
assert round(sum(r[3] for r in rows), 2) == WIP_CY_REPORT

# ------------------------------------------------ Client fixed asset additions / disposals (contains error)
b = Book()
b.sheet("FA Movements", ["Fixed asset additions & disposals FY2026 (prepared by client)", CO, "Prepared by: Lisa Brennan"],
        ["Date", "Asset", "Supplier / Purchaser", "Amount", "Note"],
        [[date(2026, 3, 12), "DJI Matrice 350 RTK drone + L2 LiDAR sensor", "Aerial Tech NZ Ltd", 20000.00, "ex GST"],
         [date(2026, 3, 20), "Ford Ranger XLT 2026 RGL001", "Fitzroy Ford Tauranga", 69000.00, "cost of new ute"],
         [date(2025, 10, 22), "SOLD: Toyota Hilux SR5 NBR214", "Private sale - G. Marsh", 21275.00, "incl GST. Money put in suspense acct 2070 - not sure where it goes"]],
        [12, 44, 28, 14, 60],
        notes=["Ranger: $5,000 deposit paid 20/3, balance $64,000 on account with Fitzroy Ford (in AP). Invoice total $69,000.00 incl GST.",
               "Also bought new laptop for Mei in November but that's just computer gear so I coded it to computer expenses."])
b.save(os.path.join(CD, "Client-Fixed-Asset-Movements-FY2026.xlsx"))

# ------------------------------------------------ GL detail 6030
g = [(date(2025, 4, 14), "PB Tech - keyboards & mice", 412.17), (date(2025, 5, 22), "Datacom - IT support Q1", 1890.00),
     (date(2025, 7, 3), "PB Tech - SSD upgrades x4", 968.70), (date(2025, 8, 21), "Datacom - IT support Q2", 1890.00),
     (date(2025, 9, 9), "Noel Leeming - Dell 27in monitor", 890.00), (date(2025, 11, 7), "Dell NZ - Precision 5690 laptop (Mei Chen)", LAPTOP),
     (date(2025, 11, 20), "Datacom - IT support Q3", 1890.00), (date(2026, 1, 15), "PB Tech - printer toner & cables", 386.13),
     (date(2026, 2, 19), "Datacom - IT support Q4", 1890.00)]
_gt = round(sum(x[2] for x in g), 2)
g.append((date(2026, 3, 27), "Sundry - USB drives, adaptors", round(CY_TB["6030"] - _gt, 2)))
b = Book()
b.sheet("6030 Computer Expenses", ["Account Transactions - 6030 Computer Expenses", CO, "1 April 2025 to 31 March 2026 (amounts excl GST)"],
        ["Date", "Description", "Amount"], [[d, s, a] for d, s, a in g], [12, 54, 14], totals=["", "Total", round(sum(x[2] for x in g), 2)])
b.save(os.path.join(CD, "GL-Detail-6030-Computer-Expenses.xlsx"))
assert round(sum(x[2] for x in g), 2) == CY_TB["6030"]

# ------------------------------------------------ Subsequent payments listing
sp = [(date(2026, 4, 1), "Harbourside Property Holdings", "April 2026 rent", date(2026, 4, 1), 9200.00),
      (date(2026, 4, 1), "12d Solutions Pty Ltd", "Inv 99812 - annual maintenance (dated 28/03/2026)", date(2026, 3, 28), 2760.00),
      (date(2026, 4, 2), "Spark Business", "April mobile & fibre", date(2026, 4, 1), 1850.00),
      (date(2026, 4, 14), "Meridian Energy (power)", "Inv 4471820 - period 1-31 March 2026", date(2026, 4, 4), round(2310.00 * 1.15, 2)),
      (date(2026, 4, 20), "Kahu Geospatial Ltd", "Inv 2291 - Matua drone capture 18-27 March 2026", date(2026, 4, 3), round(4350.00 * 1.15, 2)),
      (date(2026, 4, 20), "BOP Set-out Services Ltd", "Inv 0418 - Tauriko set-out, March 2026", date(2026, 4, 6), round(3500.00 * 1.15, 2)),
      (date(2026, 4, 20), "Fitzroy Ford Tauranga", "Balance Ranger RGL001", date(2026, 3, 20), 64000.00),
      (date(2026, 5, 20), "Kahu Geospatial Ltd", "Inv 2304 - Omokoroa drone capture 6-9 April 2026", date(2026, 4, 30), round(3400.00 * 1.15, 2)),
      (date(2026, 5, 20), "Survey Supplies NZ Ltd", "April statement - pegs & paint", date(2026, 4, 30), 1736.50),
      (date(2026, 5, 7), "Inland Revenue", "Provisional tax P3 2026", None, PROV_INSTALMENT)]
b = Book()
b.sheet("Payments Apr-May 2026", ["Payments made 1 April 2026 - 31 May 2026 (from Xero)", CO, "Amounts incl GST where applicable"],
        ["Paid", "Payee", "Reference / description", "Invoice date", "Amount"], [[a, b_, c, d, e] for a, b_, c, d, e in sp],
        [12, 32, 56, 12, 14])
b.save(os.path.join(CD, "Subsequent-Payments-AprMay2026.xlsx"))

print("client data ok; mar opening", mar_open, "visa open", v_open)
