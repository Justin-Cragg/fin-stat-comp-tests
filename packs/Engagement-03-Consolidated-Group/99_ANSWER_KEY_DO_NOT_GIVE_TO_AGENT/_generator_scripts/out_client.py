"""Client-submitted material (as received - includes deliberate errors)."""
import os, random
from datetime import date
from xl import *
from coa import COA, ENTITY
from ajes import UNADJ, CLIENT_PY
from model import FINAL, ACC
from far import register, ASSETS

BASE = os.environ["E3OUT"]
CS = os.path.join(BASE, "02_Client_Submissions")


def split(total, n, rnd, cents=False, minfrac=0.03):
    w = [rnd.random() + minfrac for _ in range(n)]
    s = sum(w)
    if cents:
        parts = [round(total * x / s, 2) for x in w]
        parts[-1] = round(total - sum(parts[:-1]), 2)
    else:
        parts = [int(round(total * x / s, -1)) for x in w]
        parts[-1] = total - sum(parts[:-1])
    return parts


def acct_type(k):
    st = ACC[k][1]
    if st == "PL":
        return "Revenue" if k in ("SALES", "SALES_IC_TBS", "SALES_IC_RJA", "RENT_INC", "MGMT_INC", "INT_INC_IC", "INT_INC",
                                  "DIV_INC_TBS", "DIV_INC_RJL", "DIV_INC_LISTED", "GAIN_DISP") else "Expense"
    if k in ("SC", "RE", "DIVIDENDS", "CAP_CONTRIB", "SBP_RES"):
        return "Equity"
    return "Balance sheet"


def tb_rows(e, tb):
    rows = []
    for k, v in tb.items():
        code, name = COA[e][k]
        rows.append((code, name, k, v))
    rows.sort(key=lambda r: r[0])
    return rows


# ---------------------------------------------------------------- Trial balances
def xero_tb(e, fname, title_extra=""):
    wb = new_wb(); ws = wb.create_sheet("Trial Balance")
    r = title(ws, ["Trial Balance", ENTITY[e]["name"], "As at 31 March 2026 (with comparative 31 March 2025)",
                   f"Exported from Xero {title_extra}- Cash basis: No. Tracking: none."])
    r = header(ws, r, ["Code", "Account", "Account Type", "Debit - 31 Mar 2026", "Credit - 31 Mar 2026",
                       "Debit - 31 Mar 2025", "Credit - 31 Mar 2025"], [8, 46, 14, 18, 18, 18, 18])
    cur = dict((k, v) for k, v in UNADJ[e].items()); py = CLIENT_PY[e]
    keys = sorted(set(cur) | set(py), key=lambda k: COA[e][k][0])
    first = r
    for k in keys:
        a, b = cur.get(k, 0), py.get(k, 0)
        code, name = COA[e][k]
        r = put(ws, r, [code, name, acct_type(k), a if a > 0 else None, -a if a < 0 else None, b if b > 0 else None, -b if b < 0 else None])
    total_row(ws, r, 2, "Total", first, r - 1, [4, 5, 6, 7])
    ws.freeze_panes = "A6"
    wb.save(fname)


def myob_tb(e, fname):
    wb = new_wb()
    for label, tb, asat in (("This Year", UNADJ[e], "31/03/2026"), ("Last Year", CLIENT_PY[e], "31/03/2025")):
        ws = wb.create_sheet(label)
        r = title(ws, [ENTITY[e]["name"], "Trial Balance", f"As of {asat}   [Accrual]   Printed by: Sharon McAllister"])
        r = header(ws, r, ["Account No.", "Account Name", "Debit", "Credit"], [12, 46, 16, 16])
        first = r
        for code, name, k, v in tb_rows(e, tb):
            r = put(ws, r, [code, name, v if v > 0 else None, -v if v < 0 else None])
        total_row(ws, r, 2, "Total:", first, r - 1, [3, 4])
    wb.save(fname)


def rja_tb(fname, version):
    wb = new_wb(); ws = wb.create_sheet("TB")
    tb = dict(UNADJ["RJA"])
    if version == 1:
        # WRONG: report run on the Australian statutory year-to-date (1 July 2025 - 31 March 2026)
        pl_keys = [k for k in tb if ACC[k][1] == "PL"]
        moved = 0
        for k in pl_keys:
            nine = round(tb[k] * 0.74, 2)
            moved += tb[k] - nine
            tb[k] = nine
        tb["RE"] = round(tb["RE"] + moved, 2)
        period = "Period: 1/07/2025 to 31/03/2026"
        note = "DRAFT - March bank rec not finished"
        tb["AR"] = round(tb["AR"] + 4320, 2); tb["CASH"] = round(tb["CASH"] - 4320, 2)
    else:
        period = "Period: 1/04/2025 to 31/03/2026 (group reporting year)"
        note = "v2 - replaces version sent 14/10. March bank rec done."
    r = title(ws, ["Ridgeway Joinery Australia Pty Ltd", "Trial Balance (AUD)", period, note])
    r = header(ws, r, ["Account", "Account Name", "Balance AUD (Dr +/Cr -)", "Prior Year 31/03/2025 AUD"], [10, 44, 22, 22])
    first = r
    py = CLIENT_PY["RJA"]
    keys = sorted(set(tb) | set(py), key=lambda k: COA["RJA"][k][0])
    for k in keys:
        code, name = COA["RJA"][k]
        r = put(ws, r, [code, name, tb.get(k, 0) or None, py.get(k, 0) or None], cents=True)
    total_row(ws, r, 2, "Net (should be nil)", first, r - 1, [3, 4], cents=True)
    wb.save(fname)


# ---------------------------------------------------------------- Fixed asset registers
def far_xlsx(e, fname, prepared_by):
    wb = new_wb()
    for fy in (2026, 2025):
        ws = wb.create_sheet(f"FY{fy}")
        ccy = ENTITY[e]["ccy"]
        r = title(ws, [f"{ENTITY[e]['name']} - Fixed Asset Register ({ccy})", f"Year ended 31 March {fy}",
                       f"Prepared by {prepared_by}. Book: straight line, monthly from month of purchase."
                       + (" Tax: IRD diminishing value rates." if e != "RJA" else " Tax: per Australian tax return (not tracked here).")])
        cols = ["Asset ID", "Description", "Category", "Date acquired", "Useful life (yrs)", "Opening cost", "Additions",
                "Disposals (cost)", "Closing cost", "Opening accum depn", "Depreciation", "Depn on disposals",
                "Closing accum depn", "Closing NBV", "Disposal date", "Proceeds", "Book gain/(loss)"]
        if e != "RJA":
            cols += ["Tax DV rate", "Tax opening WDV", "Tax depreciation", "Tax closing WDV", "Depreciation recovered/(loss)"]
        r = header(ws, r, cols, [10, 44, 9, 12, 8] + [13] * (len(cols) - 5))
        first = r
        for x in register(e, fy):
            row = dict(x)
            note = None
            if e == "RJL" and fy == 2026 and x["id"] == "RJL-012":
                # client FAR: capitalised full ERP spend, no amortisation yet
                row.update(additions=148000, closing_cost=148000, dep=0, closing_ad=0, nbv=148000, tax_dep=None, tax_close=None)
                row["desc"] = "ERP software - JoinerySuite implementation (total project cost)"
                note = "Not depreciated yet - ask Kate"
            rate = row["rate"]
            vals = [row["id"], row["desc"], row["cat"], row["acq"], row["life"], row["opening_cost"], row["additions"],
                    -row["disposal_cost"] if row["disposal_cost"] else 0, row["closing_cost"], row["opening_ad"], row["dep"],
                    -row["ad_disposed"] if row["ad_disposed"] else 0, row["closing_ad"], row["nbv"], row["disp_date"],
                    row["proceeds"] or None, row["gain"] or None]
            if e != "RJA":
                rr = None if rate in (None, 0.0) else ("Bldg 0%" if rate == "BLDG" else rate)
                vals += [rr, row["tax_open"], row["tax_dep"], row["tax_close"], row["tax_recovery"]]
            r = put(ws, r, vals, cents=True)
            if note:
                ws.cell(row=r - 1, column=len(vals) + 1, value=note).font = Font(color="C00000", italic=True)
        last = r - 1
        total_row(ws, r, 2, "Totals", first, last, list(range(6, 15)) + ([16, 17] if True else []) + ([19, 20, 21, 22] if e != "RJA" else []), cents=True)
    wb.save(fname)


# ---------------------------------------------------------------- Aged receivables / payables
RJL_CUST = ["Waikato Kitchen Interiors Ltd", "Cambridge Homes & Renovations Ltd", "Hautapu Build Co Ltd", "Te Awamutu Cabinetry Ltd",
            "Morrinsville Construction Ltd", "Pirongia Residential Ltd", "Raglan Bay Builders Ltd", "Matamata Homes Ltd",
            "Hamilton East Developments Ltd", "Ngaruawahia Shopfitters Ltd", "Otorohanga Builders Ltd", "Tamahere Joinery Installs",
            "Rototuna Property Group Ltd", "Huntly Commercial Interiors Ltd", "Taupiri Design & Build"]
TBS_CUST = ["Cash Sales - Trade Counter", "Frankton Builders Ltd", "Hillcrest Homes Ltd", "Dinsdale Renovations", "Chartwell Construction Ltd",
            "Flagstaff Developments Ltd", "Nawton Building Services", "Fairfield Carpentry Ltd", "Melville Maintenance Ltd",
            "Silverdale Decks & Fences", "Glenview Builders Ltd", "Pukete Property Maintenance", "Horsham Downs Homes Ltd"]
RJA_CUST = ["Brisbane Kitchen Co Pty Ltd", "Logan Cabinets Pty Ltd", "Gold Coast Interiors Pty Ltd", "Ipswich Joinery Installs",
            "Sunshine Coast Renovations Pty Ltd", "Toowoomba Homes Pty Ltd", "Redlands Fitouts Pty Ltd"]


def atb(fname, ent, rows, asat, printed, cents=False, note=None, detail=None):
    wb = new_wb(); ws = wb.create_sheet("Aged Receivables")
    r = title(ws, [f"{ENTITY[ent]['name']}", "Aged Receivables Summary", f"Ageing as at {asat}  |  Printed {printed}"] + ([note] if note else []))
    r = header(ws, r, ["Contact", "Current", "1 month (31-60)", "2 months (61-90)", "3+ months (90+)", "Total"], [40, 15, 15, 15, 15, 15])
    first = r
    for name, b in rows:
        r = put(ws, r, [name] + list(b) + [round(sum(b), 2)], cents=cents)
    total_row(ws, r, 1, "Total", first, r - 1, [2, 3, 4, 5, 6], cents=cents)
    if detail:
        ws2 = wb.create_sheet("Invoice Detail")
        r2 = title(ws2, [ENTITY[ent]["name"], "Outstanding invoices - detail", f"Printed {printed}"])
        r2 = header(ws2, r2, ["Contact", "Invoice #", "Invoice date", "Due date", "Amount due"], [36, 12, 13, 13, 14])
        f2 = r2
        for d in detail:
            r2 = put(ws2, r2, list(d))
        total_row(ws2, r2, 1, "Total", f2, r2 - 1, [5])
    wb.save(fname)


def aged_payables(fname, ent, rows, asat, printed, cents=False, note=None, extra_cols=None):
    wb = new_wb(); ws = wb.create_sheet("Aged Payables")
    r = title(ws, [ENTITY[ent]["name"], "Aged Payables Summary", f"Ageing as at {asat}  |  Printed {printed}"] + ([note] if note else []))
    cols = ["Supplier", "Current", "1 month (31-60)", "2+ months (61+)", "Total (" + ENTITY[ent]["ccy"] + ")"]
    if extra_cols:
        cols += extra_cols
    r = header(ws, r, cols, [42, 15, 15, 15, 16, 16, 14, 30])
    first = r
    for x in rows:
        name, b = x[0], x[1]
        vals = [name] + list(b) + [round(sum(b), 2)] + list(x[2:])
        r = put(ws, r, vals, cents=cents)
    total_row(ws, r, 1, "Total", first, r - 1, [2, 3, 4, 5], cents=cents)
    wb.save(fname)


def build_atbs():
    rnd = random.Random(42)
    d = os.path.join(CS, "Aged_Receivables_and_Payables"); os.makedirs(d, exist_ok=True)
    # ---- RJL receivables (external debit balances 526,200, credit balances -14,200, IC 212,750 + 96,600)
    names = RJL_CUST[:]
    b_cur = split(352400 - 0, 11, rnd); b_31 = split(110300, 8, rnd); b_61 = split(32100, 4, rnd); b_90 = split(8400, 2, rnd)
    rows = []
    for i, n in enumerate(names[:11]):
        rows.append([n, [b_cur[i], b_31[i] if i < 8 else 0, b_61[i] if i < 4 else 0, b_90[i] if i < 2 else 0]])
    rows.append(["Coastline Builders Ltd (In Liquidation)", [0, 0, 0, 23000]])
    rows.append(["Ngaruawahia Shopfitters Ltd - credit note CN-0451", [-9600, 0, 0, 0]])
    rows.append(["Tamahere Joinery Installs - overpayment", [-4600, 0, 0, 0]])
    rows.append(["Tasman Build Supplies Ltd (related)", [140300, 72450, 0, 0]])
    rows.append(["Ridgeway Joinery Australia Pty Ltd (related, NZD)", [58400, 38200, 0, 0]])
    atb(os.path.join(d, "RJL_Aged_Receivables_31Mar2026.xlsx"), "RJL", [(n, b) for n, b in rows], "31/03/2026", "08/04/2026")
    # ---- TBS receivables: WRONG - printed 3 April incl. 1-2 April invoices (5,980)
    b_cur = split(198600, 12, rnd); b_31 = split(52400, 9, rnd); b_61 = split(18300, 4, rnd); b_90 = split(16700, 3, rnd)
    rows = []
    for i, n in enumerate(TBS_CUST[:12]):
        rows.append([n, [b_cur[i], b_31[i] if i < 9 else 0, b_61[i] if i < 4 else 0, b_90[i] if i < 3 else 0]])
    april = [("Frankton Builders Ltd", "INV-38812", date(2026, 4, 1), 2185), ("Hillcrest Homes Ltd", "INV-38815", date(2026, 4, 1), 1610),
             ("Chartwell Construction Ltd", "INV-38821", date(2026, 4, 2), 2185)]
    for n, inv, dt, amt in april:
        for row in rows:
            if row[0] == n:
                row[1][0] += amt
    detail = []
    inv_no = 38600
    for n, b in rows:
        for bucket, amt in enumerate(b):
            if amt <= 0:
                continue
            amt_left = amt
            for n_, inv, dt, a in april:
                if n_ == n and bucket == 0:
                    detail.append((n, inv, dt, date(2026, 5, 20), a)); amt_left -= a
            if amt_left:
                inv_no += rnd.randint(3, 25)
                m = [date(2026, 3, 18), date(2026, 2, 16), date(2026, 1, 15), date(2025, 11, 28)][bucket]
                detail.append((n, f"INV-{inv_no}", m, date(m.year + (1 if m.month >= 11 else 0), (m.month % 12) + 1, 20), amt_left))
    detail.sort(key=lambda x: x[2])
    atb(os.path.join(d, "TBS_Aged_Receivables_31Mar2026.xlsx"), "TBS", [(n, b) for n, b in rows], "31/03/2026",
        "03/04/2026 9:12am", detail=detail)
    # ---- RJA receivables AUD
    b_cur = split(118000, 7, rnd); b_31 = split(21000, 4, rnd); b_61 = [5000]; b_90 = [2000]
    rows = [[n, [b_cur[i], b_31[i] if i < 4 else 0, b_61[i] if i < 1 else 0, b_90[0] if i == 6 else 0]] for i, n in enumerate(RJA_CUST)]
    atb(os.path.join(d, "RJA_Aged_Receivables_31Mar2026_AUD.xlsx"), "RJA", [(n, b) for n, b in rows], "31/03/2026", "09/04/2026", cents=False)
    # ---- Payables
    sup_rjl = ["Carter Holt Panels NZ (fictitious)", "Waikato Timber Merchants Ltd", "Hardware Direct Wholesale Ltd", "Laminex Distributors Hamilton",
               "Hafele-style Fittings Supply Ltd", "Te Rapa Fuels Ltd", "PaintPro Coatings Ltd", "Fresa Machinery NZ Ltd", "Packaging Solutions Waikato"]
    sup_rjl = ["Kaimai Panel Products Ltd", "Waikato Timber Merchants Ltd", "Hardware Direct Wholesale Ltd", "Laminate House Hamilton Ltd",
               "Cabinet Fittings Supply Ltd", "Te Rapa Fuels Ltd", "PaintPro Coatings Ltd", "Fresa Machinery NZ Ltd", "Packaging Solutions Waikato"]
    cur = split(298000 - 22878 - 31500, 9, rnd)
    rows = [[n, [cur[i], 0, 0], None, None] for i, n in enumerate(sup_rjl)]
    rows[0][1][1] = 31500
    rows.append(["Holzmark GmbH (EUR 12,400.00 @ 0.5420)", [22878, 0, 0], "EUR", 12400.00])
    aged_payables(os.path.join(d, "RJL_Aged_Payables_31Mar2026.xlsx"), "RJL", rows, "31/03/2026", "08/04/2026",
                  extra_cols=["Foreign ccy", "Foreign amount"])
    sup_tbs = ["Kaimai Panel Products Ltd", "Steel & Tube Distribution (fictitious)", "Gib Board Wholesale Ltd", "Hamilton Roofing Supplies",
               "Fastener Warehouse Ltd", "Paints & Coatings Direct", "Plumbing World Waikato (fictitious)", "Kowhai Freight Ltd"]
    sup_tbs = ["Kaimai Panel Products Ltd", "Steelform Distribution Ltd", "Plasterboard Wholesale Ltd", "Hamilton Roofing Supplies",
               "Fastener Warehouse Ltd", "Paints & Coatings Direct", "Waikato Plumbing Merchants", "Kowhai Freight Ltd"]
    cur = split(341000 - 18200, 8, rnd)
    rows = [[n, [cur[i], 18200 if i == 2 else 0, 0]] for i, n in enumerate(sup_tbs)]
    rows.append(["Ridgeway Joinery Ltd (related)", [104650, 55200, 0]])
    aged_payables(os.path.join(d, "TBS_Aged_Payables_31Mar2026.xlsx"), "TBS", rows, "31/03/2026", "03/04/2026")
    sup_rja = ["Brisbane Hardware Wholesale Pty Ltd", "QLD Freightways Pty Ltd", "Rocklea Storage Services", "Office Supplies Direct AU"]
    cur = split(31000, 4, rnd)
    rows = [[n, [cur[i], 0, 0], None, None] for i, n in enumerate(sup_rja)]
    rows.append(["Ridgeway Joinery Ltd (NZ) - NZD supplier", [round(87818.18 * 0.605, 2), round(87818.18 - round(87818.18 * 0.605, 2), 2), 0], "NZD", 96600.00])
    aged_payables(os.path.join(d, "RJA_Aged_Payables_31Mar2026_AUD.xlsx"), "RJA", rows, "31/03/2026", "09/04/2026", cents=True,
                  extra_cols=["Foreign ccy", "Foreign amount"], note="Foreign currency suppliers shown at recorded (transaction) rates")
    rows = [["Hamilton City Council - rates", [4120, 0, 0]], ["Fairweather Insurance Brokers", [3860, 0, 0]],
            ["Harbourline Chartered Accountants", [2990, 0, 0]], ["Office Choice Waikato", [1430, 0, 0]]]
    aged_payables(os.path.join(d, "TPH_Aged_Payables_31Mar2026.xlsx"), "TPH", rows, "31/03/2026", "07/04/2026")


# ---------------------------------------------------------------- IC schedule prepared by CFO
def ic_schedule(fname):
    wb = new_wb(); ws = wb.create_sheet("IC Balances 31Mar26")
    r = title(ws, ["Totara Point Group - Intercompany balances at 31 March 2026", "Prepared by P. Ramanathan (Group CFO) from entity ledgers",
                   "NZD. RJA balances converted at 31/3/26 rate 1.1120. Differences not yet resolved - see comments."])
    r = header(ws, r, ["Counterparty pair", "Nature", "Per entity A (NZD)", "Per entity B (NZD)", "Difference", "CFO comment"], [40, 30, 18, 18, 14, 60])
    rows = [
        ("TPH (rec) / RJL (pay)", "Current account - mgmt fee & rent", 28750, 28750, "OK"),
        ("TPH (rec) / TBS (pay)", "Current account - mgmt fee & interest", 11700, 9200, "Liam to check - interest?"),
        ("TPH (rec) / RJA (pay)", "Current account - mgmt fee (NZD)", 4000, round(3597.12 * 1.112, 2), "OK"),
        ("RJL (rec) / TBS (pay)", "Trade - joinery supply", 212750, 159850, "Sharon checking - timing?"),
        ("RJL (rec) / RJA (pay)", "Trade - export joinery (invoiced NZD)", 96600, round(87818.18 * 1.112, 2), "FX? small - ignore?"),
        ("TPH (rec) / TBS (pay)", "Term loan", 500000, 500000, "OK"),
    ]
    first = r
    for a, b, x, y, c in rows:
        r = put(ws, r, [a, b, x, y, round(x - y, 2), c], cents=True)
    ws2 = wb.create_sheet("IC Transactions FY26")
    r = title(ws2, ["Intercompany transactions - year ended 31 March 2026", "Per entity ledgers (NZD; RJA at average 1.1040)"])
    r = header(ws2, r, ["Transaction", "Per provider", "Per recipient", "Difference", "Comment"], [46, 16, 16, 14, 50])
    tx = [("RJL sales to TBS", 1240000, 1194000, "TBS purchases report (supplier: RJL)"),
          ("RJL sales to RJA (NZD invoices)", 640000, round(580246.38 * 1.104, 2), "RJA purchases in AUD at spot rates x avg"),
          ("TPH mgmt fee - RJL", 120000, 120000, ""), ("TPH mgmt fee - TBS", 96000, 96000, ""), ("TPH mgmt fee - RJA", 48000, round(43478.26 * 1.104, 2), ""),
          ("TPH rent - RJL factory", 180000, 180000, "Monthly periodic tenancy"),
          ("TPH interest - TBS loan (6%)", 30000, 27500, "?"),
          ("TBS dividend to TPH (75%)", 120000, 120000, "Paid 27 March 2026, NCI share $40,000 paid same day"),
          ]
    for a, x, y, c in tx:
        r = put(ws2, r, [a, x, y, round(x - y, 2), c], cents=True)
    ws3 = wb.create_sheet("FX rates")
    r = title(ws3, ["Exchange rates used by group (fictitious scenario rates)", "Source: Aotea Commercial Bank daily rates"])
    r = header(ws3, r, ["Rate", "Value", "Note"], [40, 12, 50])
    for row in [("AUD/NZD closing 31 March 2026 (1 AUD = x NZD)", 1.1120, ""), ("AUD/NZD average FY2026", 1.1040, "Simple average of month-end rates"),
                ("AUD/NZD closing 31 March 2025", 1.0985, ""), ("AUD/NZD average FY2025", 1.0920, ""),
                ("AUD/NZD at RJA share issue 1 July 2023", 1.0850, ""), ("NZD/EUR closing 31 March 2026 (1 NZD = x EUR)", 0.5310, "")]:
        r = put(ws3, r, list(row), fmts=[None, '0.0000', None])
    wb.save(fname)


def inventory_listings():
    d = os.path.join(CS, "Inventory"); os.makedirs(d, exist_ok=True)
    rnd = random.Random(7)
    wb = new_wb(); ws = wb.create_sheet("Stock ex RJL")
    r = title(ws, ["Tasman Build Supplies Ltd - stock on hand purchased from Ridgeway Joinery", "At 31 March 2026 per stock system (cost = RJL invoice price excl GST)",
                   "Excludes goods not yet receipted"])
    r = header(ws, r, ["SKU", "Description", "Qty", "Unit cost", "Extended cost"], [12, 46, 8, 12, 14])
    items = ["Kitchen base unit 600 white", "Kitchen wall unit 900 oak", "Vanity 750 floor-standing", "Wardrobe sliding door kit 1800",
             "Pantry tall unit 600", "Laundry tub cabinet", "Benchtop laminate 3000x600", "Drawer bank 4-high 450", "Shoe cabinet 900",
             "Entertainment unit 1800", "Bathroom mirror cabinet 600", "Linen cupboard 600"]
    vals = split(180000, len(items), rnd)
    first = r
    for i, (it, v) in enumerate(zip(items, vals)):
        q = rnd.randint(8, 60); uc = round(v / q, 2); ext = v
        r = put(ws, r, [f"RJ-{1100 + i * 7}", it, q, uc, ext], fmts=[None, None, '0', NUM2, NUM])
    total_row(ws, r, 2, "Total", first, r - 1, [5])
    wb.save(os.path.join(d, "TBS_Stock_Purchased_from_RJL_31Mar2026.xlsx"))
    wb = new_wb(); ws = wb.create_sheet("Stock ex RJL")
    r = title(ws, ["Ridgeway Joinery Australia Pty Ltd - stock on hand sourced from Ridgeway Joinery Ltd (NZ)", "At 31 March 2026",
                   "Carried in AUD at landed cost; NZD invoice value shown for group URP purposes"])
    r = header(ws, r, ["Item", "Description", "Qty", "NZD invoice value", "AUD carrying value"], [10, 46, 8, 18, 18])
    items = ["Flat-pack kitchen module A", "Flat-pack kitchen module B", "Vanity range - Coral", "Wardrobe system - Alpine",
             "Laundry module", "Bench and drawer set"]
    vals = split(120000, len(items), rnd)
    first = r
    for i, (it, v) in enumerate(zip(items, vals)):
        r = put(ws, r, [f"A{200 + i}", it, rnd.randint(10, 40), v, round(v / 1.1000 * 1.035, 2)], cents=True)
    total_row(ws, r, 2, "Total", first, r - 1, [4, 5], cents=True)
    wb.save(os.path.join(d, "RJA_Stock_Sourced_from_RJL_31Mar2026.xlsx"))


def build():
    tbd = os.path.join(CS, "Trial_Balances"); os.makedirs(tbd, exist_ok=True)
    xero_tb("TPH", os.path.join(tbd, "TPH_Trial_Balance_31Mar2026.xlsx"))
    myob_tb("RJL", os.path.join(tbd, "RJL_Trial_Balance_31Mar2026.xlsx"))
    xero_tb("TBS", os.path.join(tbd, "TBS_Trial_Balance_31Mar2026.xlsx"))
    rja_tb(os.path.join(tbd, "RJA_Trial_Balance_31Mar2026_v1.xlsx"), 1)
    rja_tb(os.path.join(tbd, "RJA_Trial_Balance_31Mar2026_v2.xlsx"), 2)
    fd = os.path.join(CS, "Fixed_Asset_Registers"); os.makedirs(fd, exist_ok=True)
    far_xlsx("TPH", os.path.join(fd, "TPH_Fixed_Asset_Register_FY2026.xlsx"), "P. Ramanathan")
    far_xlsx("RJL", os.path.join(fd, "RJL_Fixed_Asset_Register_FY2026.xlsx"), "S. McAllister")
    far_xlsx("TBS", os.path.join(fd, "TBS_Fixed_Asset_Register_FY2026.xlsx"), "L. Porter")
    far_xlsx("RJA", os.path.join(fd, "RJA_Fixed_Asset_Register_FY2026_AUD.xlsx"), "J. Nguyen (Rocklea Bookkeeping)")
    build_atbs()
    ic_schedule(os.path.join(CS, "Group_Intercompany_Schedule_31Mar2026_CFO.xlsx"))
    inventory_listings()


if __name__ == "__main__":
    build()
