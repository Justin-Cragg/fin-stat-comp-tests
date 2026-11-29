"""Supporting listings, expected journals, final TB, FS, covenants, tax."""
from model import *
import random

# ================================================================ INVENTORY COUNT (2 April 2026)
# (sheet, code, description, unit, qty, unit_cost_used_on_sheet, true_unit_cost, flag)
RM = [
 ("RM-T", "TB-RIM-18", "Rimu veneer MDF 18mm 2400x1200", "sheet", 104, 142.50),
 ("RM-T", "TB-HPP-18", "Hoop pine ply 18mm 2400x1200", "sheet", 420, 98.90),   # GST-inclusive error; true 86.00
 ("RM-T", "TB-MDF-16", "MR MDF 16mm white melamine", "sheet", 694, 61.20),
 ("RM-T", "TB-MDF-18", "MR MDF 18mm raw", "sheet", 341, 54.80),
 ("RM-T", "TB-PB-16", "Particleboard 16mm melamine (Polar White)", "sheet", 493, 44.60),
 ("RM-T", "TB-OAK-VN", "American oak veneer board 18mm", "sheet", 53, 236.00),
 ("RM-T", "TB-TAW-25", "Tawa solid timber 25x150 (lm)", "lm", 817, 18.40),
 ("RM-T", "TB-PINE-90", "Radiata pine clears 90x45 (lm)", "lm", 1231, 7.95),
 ("RM-T", "TB-EDG-1", "ABS edging 1mm assorted (roll 100m)", "roll", 175, 68.00),
 ("RM-T", "TB-MATAI-0104", "Matai Timber delivery 1/4/26 - Rimu MDF & ply (docket MT-55821)", "lot", 1, 8050.00),  # received after BD
 ("RM-H", "HW-HNG-110", "Soft-close hinge 110deg (box 50)", "box", 94, 142.00),
 ("RM-H", "HW-RUN-500", "Full-extension drawer runner 500mm (pair)", "pair", 1198, 31.50),
 ("RM-H", "HW-RUN-450", "Full-extension drawer runner 450mm (pair)", "pair", 772, 28.90),
 ("RM-H", "HW-HDL-SS", "Stainless bar handle 160mm", "each", 2183, 6.85),
 ("RM-H", "HW-BW-LIFT", "Lift-up stay mechanism (EUR supplier)", "each", 235, 84.00),
 ("RM-H", "HW-ARVO-S2", "Arvo Soft-Close Series 2 drawer system (DISCONTINUED)", "each", 1240, 14.20),
 ("RM-H", "HW-LEG-150", "Adjustable cabinet leg 150mm", "each", 3470, 1.95),
 ("RM-H", "HW-SCRW", "Screws, dowels & cams (assorted, est.)", "lot", 1, 5260.00),
 ("RM-B", "BT-LAM-3600", "Laminate benchtop blanks 3600mm", "each", 41, 286.00),
 ("RM-B", "BT-STONE-REM", "Engineered stone offcuts (usable)", "slab", 5, 1150.00),
 ("RM-B", "BT-LAMSH", "HPL laminate sheets 3600x1500", "sheet", 118, 118.00),
 ("RM-C", "CN-LACQ-20", "Lacquer 2K satin 20L", "drum", 26, 412.00),
 ("RM-C", "CN-GLUE-PVA", "PVA glue 20L", "drum", 21, 96.00),
 ("RM-C", "CN-ABR", "Abrasives & consumables (est.)", "lot", 1, 2710.00),
]
TRUE_COST = {"TB-HPP-18": 86.00}
MATAI_POST_BD = 8050.00
ARVO_NRV_PCT = 0.25

WIP = [  # job, customer, description, materials, labour, overhead, status
 ("2598", "Jansen residence, Cambridge", "Full kitchen + scullery", 21400, 16800, 5040, "Assembly - install wk of 13 Apr"),
 ("2603", "Te Rapa Medical Centre", "Reception joinery & staff kitchen", 18650, 12100, 3630, "Spray finishing"),
 ("2607", "Harper & Lowe Builders - Lot 14 Rototuna", "Kitchen, laundry, vanities", 15900, 9300, 2790, "Machining complete"),
 ("2611", "Hamilton East residence (Patel)", "Kitchen - INVOICED 28/3, installed 27/3", 22700, 12230, 3670, "Complete"),
 ("2614", "Waikato Hospital (via Te Awa Build Group)", "Nurses station joinery", 9800, 4100, 1230, "On hold - main contractor in liquidation"),
 ("2615", "Morrinsville Hotel refurb", "Bar back & vanity units x 14", 26200, 14800, 4440, "Assembly"),
 ("2618", "Ngāruawāhia Kindergarten", "Lockers & storage", 7400, 3900, 1170, "Machining"),
 ("2620", "Fitzgerald remedial works", "Replacement doors (warranty dispute)", 3150, 1800, 540, "Replacement doors made, awaiting install - disputed"),
 ("2622", "Various small jobs", "Repairs & small joinery (6 jobs)", 5850, 4200, 1260, "Various"),
]
WIP_INVOICED_JOB = "2611"

FG = [
 ("FG-VAN-600", "Vanity unit 600 (stock range)", "each", 21, 412.00),
 ("FG-VAN-900", "Vanity unit 900 (stock range)", "each", 15, 565.00),
 ("FG-LAU-1200", "Laundry cabinet 1200 (stock range)", "each", 8, 780.00),
 ("FG-PAN-STD", "Pantry unit standard", "each", 6, 1240.00),
 ("FG-WARD-INS", "Wardrobe insert kits", "each", 26, 318.00),
 ("FG-DOOR-SHK", "Shaker doors - pre-finished (assorted)", "each", 213, 46.00),
]

def rm_value(line, corrected=False):
    sheet, code, desc, unit, qty, uc = line
    if corrected and code in TRUE_COST: uc = TRUE_COST[code]
    return r2(qty * uc)

RM_SHEET_TOTAL = r2(sum(rm_value(l) for l in RM))
WIP_SHEET_TOTAL = r2(sum(w[3] + w[4] + w[5] for w in WIP))
FG_SHEET_TOTAL = r2(sum(f[3] * f[4] for f in FG))
COUNT_DETAIL_TOTAL = r2(RM_SHEET_TOTAL + WIP_SHEET_TOTAL + FG_SHEET_TOTAL)
# client summary page error: summary excludes the 'RM-C' consumables page (formula range error)
RM_C_TOTAL = r2(sum(rm_value(l) for l in RM if l[0] == "RM-C"))
CLIENT_SUMMARY_TOTAL = r2(COUNT_DETAIL_TOTAL - RM_C_TOTAL)
HPP_ERR = r2(420 * (98.90 - 86.00))
WIP_2611 = [w for w in WIP if w[0] == WIP_INVOICED_JOB][0]
WIP_2611_V = r2(WIP_2611[3] + WIP_2611[4] + WIP_2611[5])
ARVO_COST = r2(1240 * 14.20)
ARVO_WD = r2(ARVO_COST * (1 - ARVO_NRV_PCT))
WIP_2620 = [w for w in WIP if w[0] == "2620"][0]
WIP_2620_V = r2(WIP_2620[3] + WIP_2620[4] + WIP_2620[5])
INV_CORRECT_PRE_WD = r2(COUNT_DETAIL_TOTAL - MATAI_POST_BD - HPP_ERR - WIP_2611_V - WIP_2620_V)
INV_FINAL = r2(INV_CORRECT_PRE_WD - ARVO_WD)
INV_MOVEMENT_ADJ = r2(INV_CORRECT_PRE_WD - INV_BOOK)

# ================================================================ AGED RECEIVABLES 31 Mar 2026 (Xero)
# name, current, 30, 60, 90+
AR_LIST = [
 ("Harper & Lowe Builders Ltd", 73400.00, 41200.00, 0, 0),
 ("Te Awa Build Group Limited", 0, 21400.00, 46450.00, 0),
 ("Morrinsville Hotel Ltd", 38900.00, 0, 0, 0),
 ("Te Rapa Medical Centre Ltd", 22600.00, 18400.00, 0, 0),
 ("Cambridge Kitchen Studio Ltd", 61340.00, 28800.00, 9150.00, 0),
 ("Rototuna Homes Ltd", 45800.00, 12650.00, 0, 0),
 ("Sandspit Kitchens & Bath Ltd", 0, 0, 0, 11730.00),
 ("Hamilton East residence (Patel)", 52900.00, 0, 0, 0),
 ("Waipā Construction Ltd", 39760.00, 22100.00, 0, 0),
 ("Ngāruawāhia Kindergarten Trust", 9850.00, 0, 0, 0),
 ("Lakeside Developments (Taupō) Ltd", 47200.00, 31600.00, 14100.00, 0),
 ("Fitzgerald, S & M", 0, 0, 0, 4980.00),
 ("Huntly Builders Co-op", 28400.00, 6150.00, 0, 0),
 ("Matamata Joinery Supplies Ltd", 18750.00, 0, 0, 0),
 ("Kirikiriroa Property Group", 36620.00, 0, 0, 0),
 ("Cash sales / sundry customers", 11870.00, 2140.00, 860.00, 0),
]
AR_DEBITS = r2(sum(sum(x[1:]) for x in AR_LIST))
AR_CREDITS = [  # customer deposits received in advance (credit balances)
 ("Jansen, P & R - deposit job 2598", -28600.00),
 ("Morrinsville Hotel Ltd - deposit job 2615", -31500.00),
 ("Okafor, D - deposit (job 2627 starts May)", -14200.00),
 ("Brennan, L - deposit (job 2631)", -12900.00),
 ("Ngāruawāhia Kindergarten Trust - 50% deposit job 2618", -9200.00),
]
AR_CRED_TOTAL = r2(sum(x[1] for x in AR_CREDITS))
assert abs(AR_CRED_TOTAL + CUST_DEPOSITS) < 0.01, AR_CRED_TOTAL
AR_NET = r2(AR_DEBITS + AR_CRED_TOTAL)
AR_DIFF = r2(XBS["AR"] - AR_NET)

# ================================================================ AGED PAYABLES 31 Mar 2026
AP_LIST = [
 ("Matai Timber Supplies Ltd", 68420.00, 21300.00, 0),
 ("Beschlag Werk GmbH (EUR 28,400.00)", EUR_NZD_BOOKED, 0, 0),
 ("Laminex-style Panels NZ Ltd", 0, 0, 0),
 ("Waikato Benchtops Ltd", 31640.00, 8800.00, 0),
 ("Coastline Freight Ltd", 6820.00, 0, 0),
 ("Pūriri Digital Ltd", 9200.00, 0, 0),
 ("Hardware Direct NZ Ltd", 24315.00, 6950.00, 0),
 ("Kahikatea Bank (card fees)", 0, 0, 0),
 ("Tui Creative Agency", 0, 11270.00, 0),
 ("Installer contractors (various)", 22950.00, 0, 0),
 ("Waikato Power Co", 0, 0, 0),
 ("Abrasives & Coatings Ltd", 7340.00, 2125.00, 0),
 ("Sundry suppliers", 0, 0, 0),
]
AP_LIST = [x for x in AP_LIST if sum(x[1:]) != 0]
_ap_tot = r2(sum(sum(x[1:]) for x in AP_LIST))
_ap_gap = r2(-XBS["AP"] - _ap_tot)
AP_LIST.append(("Sundry suppliers (31 accounts)", r2(_ap_gap * 0.8), r2(_ap_gap - r2(_ap_gap * 0.8)), 0))
AP_TOTAL = r2(sum(sum(x[1:]) for x in AP_LIST))
assert abs(AP_TOTAL + XBS["AP"]) < 0.01

# ================================================================ PRIOR YEAR (FY2025) P&L as issued
LEASE_PY_INT = None
_p = lease_schedule_in_advance(PREM_PV0, [PREM_START_PMT] * 36, r_p)
PREM_INT_FY25 = r2(sum(x["interest"] for x in _p[24:36]))
PREM_DEP_FY25 = r2(PREM_PV0 / PREM_N * 12)
PY_PL = OD([
 ("S_KIT", -5080000.00), ("S_JOIN", -820000.00), ("OTH_INC", -4100.00),
 ("PURCH", 2690000.00), ("STOCK_MOV", -44500.00), ("DWAGES", 1180000.00), ("SUBCON", 214000.00), ("FREIGHT", 63200.00),
 ("AWAGES", 386000.00), ("ACC", 14900.00), ("ELEC", 58400.00),
 ("PHIRE", r2(HP_INSTAL_PY + 6800.00)), ("MVEXP", 92000.00), ("INSUR", 44200.00), ("REPAIRS", 37600.00), ("ADVERT", 28900.00),
 ("ACCTG", 18500.00), ("LEGAL", 4200.00), ("BANKFEE", 6300.00), ("OFFICE", 47300.00), ("PHONE", 12400.00), ("ENT", 8600.00),
 ("BADDEBT", 3150.00),
 ("DEP", 131260.00), ("DEP_ROU", PREM_DEP_FY25), ("AMORT", 6000.00),
 ("INT_LOAN", 64300.00), ("INT_LEASE", PREM_INT_FY25),
])
PY_NPBT = -r2(sum(PY_PL.values()))
PY_PERM = r2(8600 * 0.5 + 6000)  # ent 50% + customer list amortisation
PY_CUR_TAX = r2((PY_NPBT + PY_PERM - 3800.00) * TAX)  # -3,800 net temp diff movement (holiday pay/leases) approx
PY_DEF_TAX = r2(-3800.00 * TAX * -1 * -1)  # deferred tax credit where temp diffs increased
PY_DEF_TAX = r2(-(3800.00) * TAX) * -1
PY_DEF_TAX = r2(3800.00 * TAX) * -1  # credit
PY_TAX = r2(PY_CUR_TAX + PY_DEF_TAX)
PY_PL["TAX_CUR"] = PY_CUR_TAX
PY_PL["TAX_DEF"] = PY_DEF_TAX
PY_NPAT = r2(PY_NPBT - PY_TAX)
PY_PROVISIONAL = r2(PY_CUR_TAX - 62400.00)
PY_DIVIDEND = 150000.00

# ================================================================ EXPECTED JOURNALS FY2026
J = []   # dict(ref, type, date, desc, lines=[(key, amt, memo)], issue, posted_to_ledger(bool))
def jn(ref, typ, desc, lines, issue, evidence):
    tot = r2(sum(l[1] for l in lines))
    assert abs(tot) < 0.015, (ref, tot)
    J.append(dict(ref=ref, type=typ, desc=desc, lines=lines, issue=issue, evidence=evidence))

jn("ST01", "Stitch", "Combine MYOB Apr-Sep 2025 P&L with Xero TB: bring H1 profit in against Xero 'Historical Adjustment'",
   [("HIST", H1_PROFIT, "H1 net profit per MYOB 30/9/25 (offsets MYOB H1 P&L lines added to combined TB)"), ("__H1PL__", -H1_PROFIT, "MYOB H1 P&L lines (net) - add each line")],
   "System change", "MYOB TB 30 Sep 2025; Xero conversion balances")

jn("AJE01", "AJE", "Correct Xero conversion keying error - plant accumulated depreciation (transposition 498,505 keyed as 489,505)",
   [("HIST", CONV_AD_ERR, ""), ("PE_AD", -CONV_AD_ERR, "")], "System change", "MYOB TB 30/9/25 vs Xero conversion balances; FAR")
jn("AJE02", "AJE", "Reverse duplicated Sept power payment (recorded in MYOB 28/9 and again from Xero bank feed 1/10)",
   [("HIST", DUP_POWER, "Opening bank keyed at statement balance"), ("ELEC", -DUP_POWER_EXCL, ""), ("GST", -DUP_POWER_GST, "GST double-claimed in Oct-Nov GST return - correct in next return")],
   "System change / GST", "MYOB bank rec 30/9/25; Xero bank feed 1/10/25")
jn("AJE03", "AJE (prior period)", "Prior-period error: capitalise CNC router acquired on hire purchase 1 Feb 2025 (restate opening balances at 1 April 2025)",
   [("PE_COST", HP_COST, "CNC router cost (excl GST)"), ("PE_AD", -HP_DEP_PY, "Feb-Mar 2025 depreciation 20% DV"),
    ("HP", -HP_BAL_0325, "HP liability incl. accrued interest 31/3/25"), ("RE", -HP_PY_PROFIT_EFFECT, "Net effect on FY2025 profit (restated)")],
   "Prior-period error", "Ridgeline HP agreement & statement; PY workpapers review point")
jn("AJE04", "AJE", "Hire purchase FY2026: reclassify instalments from plant hire and recognise interest",
   [("HP", HP_INSTAL_FY26, "12 instalments x 4,712.98"), ("PHIRE", -HP_INSTAL_FY26, ""),
    ("INT_HP", HP_INT_FY26, "Interest Apr 25 - Mar 26 per Ridgeline schedule"), ("HP", -HP_INT_FY26, "")],
   "Hire purchase", "Ridgeline statement 31/3/26")
DEP_H2_PE_TOTAL = r2(DEP_H2_EXCL_ROUTER["PE"] + HP_DEP_FY26)
jn("AJE05", "AJE", "Depreciation Oct 2025 - Mar 2026 (not processed in Xero) plus CNC router full year",
   [("DEP", r2(DEP_H2_PE_TOTAL + DEP_H2_EXCL_ROUTER["MV"] + DEP_H2_EXCL_ROUTER["OE"] + DEP_H2_EXCL_ROUTER["LI"]), ""),
    ("PE_AD", -DEP_H2_PE_TOTAL, f"Plant H2 {DEP_H2_EXCL_ROUTER['PE']:,.2f} + router {HP_DEP_FY26:,.2f}"),
    ("MV_AD", -DEP_H2_EXCL_ROUTER["MV"], "Incl. V01 Oct-Dec"), ("OE_AD", -DEP_H2_EXCL_ROUTER["OE"], ""), ("LI_AD", -DEP_H2_EXCL_ROUTER["LI"], "")],
   "Fixed assets", "Fixed asset register (corrected)")
V01_AD = r2(V01["ad0"] + V01["h1"] + V01["h2"])
jn("AJE06", "AJE", "Disposal of 2019 ute KRJ19 (22 Jan 2026) - proceeds incorrectly coded to Other Revenue",
   [("OTH_INC", V01_PROCEEDS, "Reverse proceeds from revenue"), ("MV_AD", V01_AD, "Accumulated depreciation to disposal"),
    ("GAIN_DISP", r2(-V01_GAIN), "Loss on disposal"), ("MV_COST", -42000.00, "Remove cost")],
   "Fixed assets / related party", "Sale agreement & Grant email (buyer is his brother-in-law)")
jn("AJE07", "AJE", "NZ IFRS 16 - premises lease: reverse rent, interest, depreciation, CPI rent review remeasurement 1 Oct 2025",
   [("RENT", -160200.00, "Rent paid Apr-Mar"), ("LL", 160200.00, "Lease payments"),
    ("INT_LEASE", r2(PREM_INT_H1 + PREM_INT_H2), "Interest 6.5%"), ("LL", -r2(PREM_INT_H1 + PREM_INT_H2), ""),
    ("ROU_COST", r2(PREM_REMEAS_ADJ), "Remeasurement - CPI review 13,000 -> 13,700/month"), ("LL", -r2(PREM_REMEAS_ADJ), ""),
    ("DEP_ROU", r2(ROU_PREM_DEP_H1 + ROU_PREM_DEP_H2), ""), ("ROU_AD", -r2(ROU_PREM_DEP_H1 + ROU_PREM_DEP_H2), "")],
   "Leases (IFRS 16)", "Lease, rent review letter, PY lease schedule")
jn("AJE08", "AJE", "NZ IFRS 16 - two utes leased from Harbourline Fleet Leasing from 1 Aug 2025 (36 months, IBR 8.5%)",
   [("ROU_COST", r2(UTE_PV0), "Initial ROU = PV of 36 payments in advance"), ("LL", -r2(UTE_PV0), ""),
    ("MVLEASE", -21600.00, "Reverse 8 payments"), ("LL", 21600.00, ""),
    ("INT_LEASE", r2(UTE_INT_H1 + UTE_INT_H2), ""), ("LL", -r2(UTE_INT_H1 + UTE_INT_H2), ""),
    ("DEP_ROU", r2(UTE_DEP_FY), "8/36 months"), ("ROU_AD", -r2(UTE_DEP_FY), "")],
   "Leases (IFRS 16)", "Harbourline lease agreement; bookkeeper's (incorrect) schedule")
jn("AJE09", "AJE", "Customer list (Pacific Cabinetry): H2 amortisation and impairment to recoverable amount 12,000",
   [("AMORT", CL_AM_H2, "Oct-Mar amortisation"), ("CL_AM", -CL_AM_H2, ""),
    ("IMPAIR", CL_IMPAIR, "Te Awa Build was principal customer in list"), ("CL_AM", -CL_IMPAIR, "")],
   "Intangibles", "Mere email 2 June; customer list analysis")
jn("AJE10", "AJE", "KitchenConfig software: expense research, training and marketing costs; amortise from go-live 1 Feb 2026 (5 yrs SL)",
   [("RANDD", SW_EXPENSE_RESEARCH, "Research phase (pre-feasibility)"), ("TRAIN", SW_EXPENSE_TRAIN, "Training - NZ IAS 38.67"), ("ADVERT", SW_EXPENSE_MKT, "Launch marketing"),
    ("SW_COST", -r2(SW_EXPENSE_RESEARCH + SW_EXPENSE_TRAIN + SW_EXPENSE_MKT), ""),
    ("AMORT", SW_AMORT, "107,500 / 5 x 2/12"), ("SW_AM", -SW_AMORT, "")],
   "Intangibles", "Software development cost listing; Pūriri invoices")
jn("AJE11", "AJE", "Share-based payment - equity-settled options granted 1 July 2025 (NZ IFRS 2); K Lindqvist options forfeited",
   [("SBP", SBP_EXPENSE, "12,000 x $3.40 x 9/36"), ("SBP_RES", -SBP_EXPENSE, "")], "Share-based payments", "Board resolution; Kowhai Valuations report")
jn("AJE12", "AJE", "Interest rate swap at fair value through profit or loss (no hedge documentation)",
   [("FV_SWAP", -SWAP_MTM, "MTM per Kahikatea Bank 31/3/26"), ("SWAP", SWAP_MTM, "")], "Financial instruments", "Kahikatea swap valuation statement")
jn("AJE13", "AJE", "Retranslate EUR creditor Beschlag Werk GmbH at 31 March 2026 (0.5210)",
   [("FX", FX_LOSS, "EUR 28,400 / 0.5210 less booked"), ("AP", -FX_LOSS, "")], "Foreign currency", "Aged payables; bank FX rate 31/3/26")
jn("AJE14", "AJE", "Write off Sandspit Kitchens & Bath debt (directors' decision 18 March 2026)",
   [("BADDEBT", SANDSPIT_EXCL, ""), ("GST", SANDSPIT_GST, "GST bad debt adjustment - claim in next GST return"), ("AR", -SANDSPIT, "")],
   "Receivables", "Mere email 18/3/26 (forwarded); ATB")
jn("AJE15", "AJE", "Expected credit loss - Te Awa Build Group (liquidation 12 May 2026 - adjusting event)",
   [("ECL", ECL_TE_AWA, "52,900 unpaid after 8 Apr receipt, excl GST"), ("ALLOW", -ECL_TE_AWA, "")],
   "Subsequent events / receivables", "Liquidator's first report; receipt 8/4/26")
jn("AJE16", "AJE", "Inventory: adjust to corrected stocktake; write down Arvo Series 2 hardware to NRV",
   [("STOCK_MOV", -r2(INV_MOVEMENT_ADJ + WIP_2620_V), "Book 642,500 -> corrected count"), ("INV", INV_MOVEMENT_ADJ, ""),
    ("REPAIRS", WIP_2620_V, "Job 2620 Fitzgerald warranty rework - not a saleable asset, expense"),
    ("STOCK_WD", ARVO_WD, "Arvo 1,240 units to 25% buy-back"), ("INV", -ARVO_WD, "")],
   "Inventory", "Count sheets 2/4/26; Matai docket; supplier buy-back letter")
jn("AJE17", "AJE", "Year-end accruals",
   [(k, v, d) for d, v, k in ACCR_ITEMS] + [("ACCR", -r2(sum(x[1] for x in ACCR_ITEMS)), "")], "Cut-off", "Invoices dated April 2026; payroll")
HOL_ADJ = r2(HOL_PER_PAYROLL - HOL_PY)
jn("AJE18", "AJE", "Holiday pay accrual to payroll report", [("DWAGES", HOL_ADJ, ""), ("HOL", -HOL_ADJ, "")], "Employee entitlements", "Payroll holiday pay report 31/3/26")

# ---------------- combined TB before tax
def blank():
    return OD((k, 0.0) for k in CHART)
COMB = blank()
for k, v in XERO_TB_0326.items(): COMB[k] = r2(COMB[k] + v)
for k, v in H1PL.items(): COMB[k] = r2(COMB[k] + v)
UNADJ = OD(COMB)  # combined incl H1 lines, before ST01 (does not balance by H1 profit)
COMB["HIST"] = r2(COMB["HIST"] + H1_PROFIT)
COMBINED_UNADJ = OD(COMB)
assert abs(sum(COMBINED_UNADJ.values())) < 0.02
ADJ = OD(COMBINED_UNADJ)
for j in J:
    if j["ref"] == "ST01": continue
    for k, v, _ in j["lines"]:
        ADJ[k] = r2(ADJ[k] + v)
assert abs(sum(ADJ.values())) < 0.05, sum(ADJ.values())
assert abs(ADJ["HIST"]) < 0.01, ADJ["HIST"]

PL_KEYS = [k for k in CHART if CHART[k][1] == "PL"]
NPBT = -r2(sum(ADJ[k] for k in PL_KEYS))
UNADJ_NPBT = r2(H1_PROFIT + H2_PROFIT)

# ---------------- tax
ENT_TOTAL = r2(ADJ["ENT"])
LEASE_PMTS = r2(160200.00 + 21600.00)
ROU_NBV = r2(ADJ["ROU_COST"] + ADJ["ROU_AD"])
LL_TOTAL = -ADJ["LL"]
TAX_ADJ = OD([
 ("Non-deductible entertainment (50%)", r2(ENT_TOTAL * 0.5)),
 ("Share-based payment expense (not deductible)", SBP_EXPENSE),
 ("Customer list amortisation & impairment (not depreciable for tax)", r2(CL_AM_H1 + CL_AM_H2 + CL_IMPAIR)),
 ("Increase in ECL allowance (deductible on write-off)", ECL_TE_AWA),
 ("Increase in holiday pay accrual", HOL_ADJ),
 ("Swap fair value loss (unrealised - see flag)", -SWAP_MTM),
 ("Add back ROU depreciation & lease interest", r2(ADJ["DEP_ROU"] + ADJ["INT_LEASE"])),
 ("Deduct lease payments made", -LEASE_PMTS),
])
TAXABLE = r2(NPBT + sum(TAX_ADJ.values()))
CUR_TAX = r2(TAXABLE * TAX)
# deferred tax closing
TEMP = OD([
 ("Holiday pay accrual", HOL_PER_PAYROLL),
 ("ECL allowance", ECL_TE_AWA),
 ("Lease liabilities less ROU assets", r2(LL_TOTAL - ROU_NBV)),
 ("Interest rate swap liability", -SWAP_MTM),
])
DTA_CLOSE = r2(sum(TEMP.values()) * TAX)
DEF_TAX = r2(DTA_PY - DTA_CLOSE)   # +ve expense
jn("AJE19", "AJE", "Current income tax FY2026 (estimate - tax team to finalise)", [("TAX_CUR", CUR_TAX, ""), ("ITAX", -CUR_TAX, "")], "Tax", "Tax computation")
jn("AJE20", "AJE", "Deferred tax movement FY2026", [("TAX_DEF", DEF_TAX, ""), ("DTA", -DEF_TAX, "")], "Tax", "Deferred tax schedule")
for j in J[-2:]:
    for k, v, _ in j["lines"]: ADJ[k] = r2(ADJ[k] + v)
FINAL = ADJ
NPAT = -r2(sum(FINAL[k] for k in PL_KEYS))
TAX_EXP = r2(CUR_TAX + DEF_TAX)

# ---------------- reclassifications (presentation only)
LOAN_CURRENT_SCHEDULED = 120000.00
RJE = [
 ("RJE01", "Customer deposits (credit balances in receivables) presented as contract liabilities", [("AR", CUST_DEPOSITS), ("INC_ADV", -CUST_DEPOSITS)]),
 ("RJE02", "Business cheque account overdrawn - present as bank overdraft within current liabilities (not netted against saver)", []),
 ("RJE03", "Term loan: covenant breached at 31 March 2026, waiver dated 14 May 2026 (after balance date) - entire loan classified as current (NZ IAS 1.74)", []),
 ("RJE04", f"Hire purchase: current {HP_CURRENT:,.2f} / non-current {r2(HP_BAL_0326 - HP_CURRENT):,.2f}", []),
 ("RJE05", f"Lease liabilities: current {r2(LL_PREM_CURRENT + LL_UTE_CURRENT):,.2f} / non-current {r2(LL_TOTAL - LL_PREM_CURRENT - LL_UTE_CURRENT):,.2f}", []),
 ("RJE06", "G Oduya shareholder current account overdrawn (27,500 Dr) - present as current asset 'Loan to shareholder' (related party), not netted against M Whitfield's credit balance", []),
 ("RJE07", "Income tax: provisional tax paid exceeds current tax - present as income tax receivable" , []),
 ("RJE08", "ECL allowance presented net within trade receivables", []),
]
for k, v in RJE[0][2]: pass

# ---------------- final FS lines
def bal(*keys, src=None):
    src = src or FINAL
    return r2(sum(src[k] for k in keys))

FS = OD()
FS["Revenue"] = -bal("S_KIT", "S_JOIN")
FS["Cost of sales"] = bal("PURCH", "STOCK_MOV", "STOCK_WD", "DWAGES", "SUBCON", "FREIGHT")
FS["Gross profit"] = r2(FS["Revenue"] - FS["Cost of sales"])
FS["Other income"] = -bal("OTH_INC")
FS["Loss on disposal of PPE"] = bal("GAIN_DISP")
FS["Employee benefits expense (admin & sales)"] = bal("AWAGES", "SBP", "ACC", "TRAIN")
FS["Occupancy expenses"] = bal("RENT", "ELEC")
FS["Depreciation and amortisation"] = bal("DEP", "DEP_ROU", "AMORT")
FS["Impairment of intangible assets"] = bal("IMPAIR")
FS["Impairment of trade receivables"] = bal("BADDEBT", "ECL")
FS["Other operating expenses"] = bal("PHIRE", "MVLEASE", "MVEXP", "INSUR", "REPAIRS", "ADVERT", "ACCTG", "LEGAL", "BANKFEE", "OFFICE", "PHONE", "ENT", "RANDD", "FX")
FS["Finance costs"] = bal("INT_LOAN", "INT_HP", "INT_LEASE", "FV_SWAP")
FS["Profit before income tax"] = r2(FS["Gross profit"] + FS["Other income"] - FS["Loss on disposal of PPE"] - FS["Employee benefits expense (admin & sales)"] - FS["Occupancy expenses"] - FS["Depreciation and amortisation"] - FS["Impairment of intangible assets"] - FS["Impairment of trade receivables"] - FS["Other operating expenses"] - FS["Finance costs"])
assert abs(FS["Profit before income tax"] - NPBT) < 0.05, (FS["Profit before income tax"], NPBT)
FS["Income tax expense"] = TAX_EXP
FS["Profit for the year"] = r2(NPBT - TAX_EXP)

# Balance sheet
cash_pos = bal("BANK_SAV", "PETTY") + max(FINAL["BANK_CHQ"], 0)
overdraft = -min(FINAL["BANK_CHQ"], 0)
BS = OD()
BS["Cash and cash equivalents"] = r2(cash_pos)
BS["Trade receivables (net of ECL allowance)"] = r2(FINAL["AR"] + CUST_DEPOSITS + FINAL["ALLOW"])
BS["Prepayments"] = FINAL["PREPAY"]
BS["Loan to shareholder"] = max(FINAL["SCA_GO"], 0)
BS["Inventories"] = FINAL["INV"]
BS["Income tax receivable"] = max(FINAL["ITAX"], 0)
BS["Total current assets"] = r2(sum(BS.values()))
BS["Property, plant and equipment"] = bal("PE_COST", "PE_AD", "MV_COST", "MV_AD", "OE_COST", "OE_AD", "LI_COST", "LI_AD")
BS["Right-of-use assets"] = bal("ROU_COST", "ROU_AD")
BS["Intangible assets"] = bal("CL_COST", "CL_AM", "SW_COST", "SW_AM")
BS["Deferred tax asset"] = FINAL["DTA"]
BS["Total non-current assets"] = r2(BS["Property, plant and equipment"] + BS["Right-of-use assets"] + BS["Intangible assets"] + BS["Deferred tax asset"])
BS["TOTAL ASSETS"] = r2(BS["Total current assets"] + BS["Total non-current assets"])
L = OD()
L["Bank overdraft"] = r2(overdraft)
L["Trade and other payables"] = -bal("AP", "ACCR", "CC")
L["GST payable"] = -FINAL["GST"]
L["Employee entitlements"] = -bal("PAYE", "HOL")
L["Contract liabilities (customer deposits)"] = CUST_DEPOSITS
L["Shareholder current account - M Whitfield"] = -min(FINAL["SCA_MW"], 0)
L["Borrowings - term loan (current: covenant breach)"] = -FINAL["LOAN"]
L["Borrowings - hire purchase (current)"] = HP_CURRENT
L["Lease liabilities (current)"] = r2(LL_PREM_CURRENT + LL_UTE_CURRENT)
L["Income tax payable"] = -min(FINAL["ITAX"], 0)
L["Total current liabilities"] = r2(sum(L.values()))
L["Borrowings - hire purchase (non-current)"] = r2(HP_BAL_0326 - HP_CURRENT)
L["Lease liabilities (non-current)"] = r2(LL_TOTAL - LL_PREM_CURRENT - LL_UTE_CURRENT)
L["Derivative financial instruments"] = -FINAL["SWAP"]
L["Total non-current liabilities"] = r2(L["Borrowings - hire purchase (non-current)"] + L["Lease liabilities (non-current)"] + L["Derivative financial instruments"])
L["TOTAL LIABILITIES"] = r2(L["Total current liabilities"] + L["Total non-current liabilities"])
EQ = OD()
EQ["Share capital"] = -FINAL["CAP"]
EQ["Share-based payment reserve"] = -FINAL["SBP_RES"]
RE_RESTATED_OPEN = r2(-(RE_OPEN_AS_ISSUED) + HP_PY_PROFIT_EFFECT)
EQ["Retained earnings"] = r2(RE_RESTATED_OPEN + FS["Profit for the year"] - DIVIDEND)
EQ["TOTAL EQUITY"] = r2(EQ["Share capital"] + EQ["Share-based payment reserve"] + EQ["Retained earnings"])
NET_ASSETS = r2(BS["TOTAL ASSETS"] - L["TOTAL LIABILITIES"])
assert abs(NET_ASSETS - EQ["TOTAL EQUITY"]) < 0.1, (NET_ASSETS, EQ["TOTAL EQUITY"])

# ---------------- covenants
INT_BORROW = bal("INT_LOAN", "INT_HP")
EBIT_GAAP = r2(NPBT + bal("INT_LOAN", "INT_HP", "INT_LEASE", "FV_SWAP"))
EBIT_COV = r2(NPBT + INT_BORROW + bal("INT_LEASE") + bal("DEP_ROU") - LEASE_PMTS + (-SWAP_MTM) + CL_IMPAIR)
ICR = r2(EBIT_COV / INT_BORROW)
TNW = r2(EQ["TOTAL EQUITY"] - BS["Intangible assets"] - BS["Deferred tax asset"])
UNADJ_INT = r2(H1PL["INT_LOAN"] + H2PL["INT_LOAN"])
CLIENT_ICR = r2((UNADJ_NPBT + UNADJ_INT) / UNADJ_INT)
TNW_MIN = 750000.00
ICR_MIN = 3.00
DIST_PCT = 0.40
DIST_CAP = r2(PY_NPAT * DIST_PCT)

if __name__ == "__main__":
    print("count detail", COUNT_DETAIL_TOTAL, "client summary", CLIENT_SUMMARY_TOTAL, "corrected pre wd", INV_CORRECT_PRE_WD, "final", INV_FINAL, "mov", INV_MOVEMENT_ADJ, "arvo wd", ARVO_WD, "hpp", HPP_ERR, "wip2611", WIP_2611_V)
    print("AR debits", AR_DEBITS, "net", AR_NET, "GL", XBS["AR"], "diff", AR_DIFF)
    print("PY NPBT", PY_NPBT, "tax", PY_TAX, "NPAT", PY_NPAT, "provisional", PY_PROVISIONAL)
    print("UNADJ NPBT", UNADJ_NPBT, "NPBT", NPBT, "tax cur", CUR_TAX, "def", DEF_TAX, "NPAT", NPAT, "DTA close", DTA_CLOSE, "taxable", TAXABLE)
    print("ITAX final", FINAL["ITAX"], "bank", FINAL["BANK_CHQ"])
    for k, v in FS.items(): print(f"  {k:50s}{v:15,.2f}")
    for d in (BS, L, EQ):
        for k, v in d.items(): print(f"  {k:50s}{v:15,.2f}")
    print("EBIT cov", EBIT_COV, "int", INT_BORROW, "ICR", ICR, "client ICR", CLIENT_ICR, "TNW", TNW, "dist cap", DIST_CAP)
