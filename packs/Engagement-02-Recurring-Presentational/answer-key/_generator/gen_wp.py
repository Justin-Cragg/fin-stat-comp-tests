import os, sys
from datetime import date
from model import *
from xl import Book, dc

OUT = sys.argv[1]
CO = "Ridgeline Surveying & Planning Limited"

def tb_sheet(b, title, unadj, ajes, final, mapping, ye):
    rows = []
    adj = {}
    for a in ajes:
        for c, v in a[2] if isinstance(a, tuple) else a["lines"]:
            adj[c] = round(adj.get(c, 0) + v, 2)
    for code in COA:
        u, f = unadj.get(code, 0.0), final.get(code, 0.0)
        if abs(u) < 0.005 and abs(f) < 0.005 and abs(adj.get(code, 0)) < 0.005:
            continue
        rows.append([code, COA[code][0], u, adj.get(code, 0.0) or None, f, mapping(code)])
    b.sheet("Final TB", [title, CO, f"Year ended {ye}", "Sign convention: Debit +, Credit ( )"],
            ["Code", "Account", "Unadjusted (client)", "Adjusting journals", "Final TB", "FS line (mapping)"], rows,
            [8, 42, 18, 18, 18, 40],
            totals=["", "Check (must be nil)", round(sum(r[2] for r in rows), 2), round(sum((r[3] or 0) for r in rows), 2), round(sum(r[4] for r in rows), 2), ""])

def aje_sheet(b, name, ajes, ye, posted_note):
    rows = []
    for a in ajes:
        ref, desc, lines = (a if isinstance(a, tuple) else (a["ref"], a["desc"], a["lines"]))
        first = True
        for c, v in lines:
            d, cr = dc(v)
            rows.append([ref if first else "", desc if first else "", c, COA[c][0], d, cr])
            first = False
        if not isinstance(a, tuple):
            rows.append(["", "  Evidence: " + a["evidence"] + ("  |  Trap: " + a["trap"] if a["trap"] else ""), "", "", None, None])
        rows.append(["", "", "", "", None, None])
    td = round(sum(r[4] or 0 for r in rows), 2); tc = round(sum(r[5] or 0 for r in rows), 2)
    b.sheet(name, ["Adjusting Journal Entries (accounting adjustments)", CO, f"Year ended {ye}", posted_note],
            ["Ref", "Narration", "Code", "Account", "Debit", "Credit"], rows, [10, 70, 8, 40, 14, 14], totals=["", "Total", "", "", td, tc])

def rc_sheet(b, name, rcs, ye):
    rows = []
    for x in rcs:
        first = True
        for l, v in x["lines"]:
            d, c = dc(v)
            rows.append([x["ref"] if first else "", x["desc"] if first else "", l, d, c])
            first = False
        if x.get("basis"):
            rows.append(["", "  Basis: " + x["basis"], "", None, None])
        rows.append(["", "", "", None, None])
    td = round(sum(r[3] or 0 for r in rows), 2); tc = round(sum(r[4] or 0 for r in rows), 2)
    b.sheet(name, ["Presentational Reclassifications (NOT posted to client ledger)", CO, f"Year ended {ye}",
                   "These move amounts between financial statement lines only. They do not change profit or ledger balances and are not sent to the client for posting."],
            ["Ref", "Description", "FS line", "Debit", "Credit"], rows, [10, 80, 36, 14, 14], totals=["", "Total", "", td, tc])

def lead_sheet(b, tb_fs, fs, cmp_fs, ye, cmp_label):
    rows = []
    for l in FS_LINES_PL + FS_LINES_BS:
        if abs(tb_fs[l]) < 0.005 and abs(fs[l]) < 0.005 and abs(cmp_fs.get(l, 0)) < 0.005:
            continue
        rows.append([l, tb_fs[l], round(fs[l] - tb_fs[l], 2) or None, fs[l], cmp_fs.get(l, 0.0)])
    b.sheet("Lead Schedule", ["Lead schedule: TB to financial statements", CO, f"Year ended {ye}", "Debit +, Credit ( )"],
            ["FS line", "Per final TB (mapped)", "Presentational reclasses", "Per financial statements", cmp_label], rows, [40, 20, 20, 22, 18],
            totals=["Check", round(sum(r[1] for r in rows), 2), round(sum((r[2] or 0) for r in rows), 2), round(sum(r[3] for r in rows), 2), round(sum(r[4] for r in rows), 2)])

def fa_sheet(b, rows, ye, start_label):
    out = []
    for cls in FA_CLASSES:
        rs = [r for r in rows if r["cls"] == cls]
        for r in rs:
            out.append([r["id"], r["desc"], r["acq"], r["cost"], f"{r['rate']*100:.1f}% DV", r["open"] or None, r["add"] or None,
                        r["disp_bv"] or None, r["proceeds"] or None, r["gain"] or None, r["months"], r["dep"], r["close"],
                        round(r["cost"] - r["close"], 2) if not r["disposed"] else None])
        out.append({"bold": True, "v": [cls, "subtotal", None, round(sum(r["cost"] for r in rs if not r["disposed"]), 2), "",
                                         round(sum(r["open"] for r in rs), 2), round(sum(r["add"] for r in rs), 2) or None,
                                         round(sum(r["disp_bv"] for r in rs), 2) or None, round(sum(r["proceeds"] for r in rs), 2) or None,
                                         round(sum(r["gain"] for r in rs), 2) or None, None, round(sum(r["dep"] for r in rs), 2),
                                         round(sum(r["close"] for r in rs), 2), round(sum(r["cost"] - r["close"] for r in rs if not r["disposed"]), 2)]})
    tot = [round(sum(r["cost"] for r in rows if not r["disposed"]), 2), "", round(sum(r["open"] for r in rows), 2),
           round(sum(r["add"] for r in rows), 2), round(sum(r["disp_bv"] for r in rows), 2), round(sum(r["proceeds"] for r in rows), 2),
           round(sum(r["gain"] for r in rows), 2), None, round(sum(r["dep"] for r in rows), 2), round(sum(r["close"] for r in rows), 2),
           round(sum(r["cost"] - r["close"] for r in rows if not r["disposed"]), 2)]
    b.sheet("Fixed Asset Register", ["Fixed asset register & depreciation schedule (tax rates, diminishing value)", CO, f"Year ended {ye}",
                                     "Depreciation: each whole or part month owned; none in month of disposal. Low-value asset threshold $1,000."],
            ["ID", "Asset", "Acquired", "Cost", "Rate", f"Opening book value {start_label}", "Additions", "Disposals (book value)",
             "Sale proceeds (excl GST)", "Depn recovered / (loss)", "Months", "Depreciation", "Closing book value", "Accumulated depn"],
            out, [8, 40, 11, 13, 10, 15, 12, 13, 13, 13, 8, 13, 14, 14], totals=["", "TOTAL", None] + tot)

def loan_sheet(b, sched, nxt, opening, ye):
    rows = [[x["date"], 3100.00, x["interest"], x["principal"], x["closing"]] for x in sched]
    cur = round(sum(x["principal"] for x in nxt), 2)
    b.sheet("Term Loan", ["Harbour Bank term loan 01-0455-0098231-01", CO, f"Year ended {ye}", f"Opening principal {opening:,.2f} | 7.25% fixed | $3,100/month P&I"],
            ["Date", "Repayment", "Interest", "Principal", "Closing"], rows, [12, 14, 14, 14, 14],
            totals=["Total", 37200.00, round(sum(x["interest"] for x in sched), 2), round(sum(x["principal"] for x in sched), 2), sched[-1]["closing"]],
            notes=[f"Current portion (principal falling due in next 12 months, {nxt[0]['date']:%b %Y} - {nxt[-1]['date']:%b %Y}): {cur:,.2f}",
                   f"Non-current portion: {round(sched[-1]['closing'] - cur, 2):,.2f}"] +
                  [f"   {x['date']:%d/%m/%Y}  interest {x['interest']:,.2f}  principal {x['principal']:,.2f}  closing {x['closing']:,.2f}" for x in nxt])

def tax_sheet(b, npbt, nde_items, tax, prov, rwt, prior_terminal, ye, extra_notes=()):
    rows = [["Net profit before tax per financial statements", npbt], ["Add: non-deductible expenditure", None]]
    for d, v in nde_items:
        rows.append(["   " + d, v])
    taxable = round(npbt + sum(v for _, v in nde_items), 2)
    rows += [["Taxable income", taxable], ["Tax at 28%", round(taxable * 0.28, 2)], ["", None],
             ["Income tax account reconciliation", None],
             ["   Opening balance owing (prior year terminal tax)", -prior_terminal],
             ["   Income tax paid during year (see note)", prov], ["   RWT deducted on interest", rwt], ["   Tax expense for the year", -tax],
             ["   Closing balance (receivable + / payable ( ))", round(-prior_terminal + prov + rwt - tax, 2)]]
    b.sheet("Tax Computation", ["Income tax computation", CO, f"Year ended {ye}"], ["", "NZ$"], rows, [60, 16], notes=list(extra_notes))

def mapping_sheet(b, codes, new=set()):
    rows = [[c, COA[c][0], COA[c][1], COA[c][2] or "(clearing - must be nil)", "NEW in FY2026" if c in new else ""] for c in codes]
    b.sheet("FS Mapping", ["Chart of accounts to financial statement line mapping", CO], ["Code", "Account", "Xero type", "FS line", "Note"],
            rows, [8, 42, 20, 40, 16],
            notes=["Mapping is by account, but balance sheet items must be checked for sign at each balance date (e.g. bank, GST, income tax, shareholder current accounts).",
                   "Sign-driven reclassifications are processed on the Presentational Reclass tab, not by changing the mapping."])

# =====================================================================  PY WORKPAPER FILE
b = Book()
b.sheet("Index", ["FY2025 Financial Statements Workpapers", CO, "Year ended 31 March 2025", "Pohutukawa Partners Chartered Accountants"],
        ["Item", "Detail"],
        [["Engagement type", "Compilation engagement - SRS-2 (Compilation Engagements)"],
         ["Framework", "Special Purpose Financial Reporting Framework for use by For-profit Entities (SPFR for FPEs) - CA ANZ"],
         ["Prepared by", "James Liu, Manager - 02/09/2025"], ["Reviewed by", "Sarah Whitfield CA, Partner - 09/09/2025"],
         ["FS signed by directors", "15/09/2025"], ["IR4 filed", "18/09/2025"], ["", ""],
         ["Tabs", "Points Forward | Final TB | AJEs | Presentational Reclasses | Lead Schedule | FS Mapping | Fixed Asset Register | Term Loan | Accruals | Tax Computation | Shareholder Accounts"]],
        [26, 120])
b.sheet("Points Forward", ["Points carried forward to FY2026", CO], ["#", "Point", "Raised by"],
        [[1, "Confirm the client has posted ALL final journals PY-AJE01 to PY-AJE07 in Xero before starting FY2026 (Raewyn left in June 2025 - new bookkeeper starting).", "SW"],
         [2, "Tane Family Trust loan: deed of postponement expires 30 June 2026. Reassess current / non-current classification at 31/3/2026.", "SW"],
         [3, "Coastal Savings: company has no RWT exemption - interest is credited net. Ensure gross interest and RWT credit are recorded.", "JL"],
         [4, "Shareholder current accounts: M Fitzgerald drawings are running high. If overdrawn at balance date, present as an asset and consider prescribed-interest / FBT implications.", "SW"],
         [5, "Fleet: Hilux NBR214 likely to be replaced FY2026 - watch for disposal proceeds and depreciation recovered.", "JL"],
         [6, "PI insurance renews 1 February each year - prepayment required (10/12).", "JL"],
         [7, "Office lease (Harbourside Property Holdings) - expires 30 June 2028, one right of renewal of 3 years. Operating lease: disclose commitments only (no IFRS 16 under SPFR).", "JL"]],
        [6, 130, 10])
mapper = lambda c: COA[c][2] if c not in NEW_CY_ACCOUNTS else "(not used FY2025)"
tb_sheet(b, "Final trial balance", PY_UNADJ, PY_AJES, PY_FINAL, mapper, "31 March 2025")
aje_sheet(b, "AJEs", PY_AJES, "31 March 2025", "Sent to client 15/09/2025 for posting in Xero dated 31/03/2025.")
rc_sheet(b, "Presentational Reclasses", PY_RECLASSES, "31 March 2025")
lead_sheet(b, fs_from_tb(PY_FINAL), PY_FS, {**PPY_PL, **PPY_BS, "Retained earnings": -PPY_RE_OPEN, "Dividends": PPY_DIV}, "31 March 2025", "Comparative FY2024")
mapping_sheet(b, [c for c in COA if c not in NEW_CY_ACCOUNTS])
fa_sheet(b, FA_PY, "31 March 2025", "1/4/2024")
loan_sheet(b, LOAN_PY, LOAN_CY, LOAN_PPY_CLOSE, "31 March 2025")
b.sheet("Accruals", ["Accrued expenses at 31 March 2025", CO], ["Item", "Account", "Amount", "Journal"],
        [["Pohutukawa Partners - FY25 accounts & tax", "6000", 8500.00, "PY-AJE02"], ["Power - March 2025", "6210", 2150.00, "PY-AJE02"],
         ["BOP Set-out Services - March 2025 work", "5000", 10450.00, "PY-AJE02"],
         ["Legal - Wairere boundary dispute advice (invoice 11/04/2025)", "6005", 4600.00, "PY-AJE05"]],
        [56, 10, 14, 12], totals=["Total accrued expenses (TB 2010)", "", 25700.00, ""])
tax_sheet(b, PY_NPBT, [("Entertainment - 50% non-deductible", round(PY_PL["6040"] * 0.5, 2)), ("Penalties & fines", PY_PL["6140"])],
          PY_TAX, round(PY_PROV_PAID + 15120.00, 2), 0.0, 15120.00, "31 March 2025",
          [f"Paid during year: FY2024 terminal tax $15,120.00 (7/4/2024) and FY2025 provisional tax ${PY_PROV_PAID:,.2f}.",
           f"Residual income tax FY2025 {PY_TAX:,.2f}: FY2026 provisional tax (standard method) = RIT x 105% / 3 = {PROV_INSTALMENT:,.2f} per instalment."])
b.sheet("Shareholder Accounts", ["Shareholder current accounts", CO, "Year ended 31 March 2025"], ["", "A Tane (60%)", "M Fitzgerald (40%)"],
        [["Closing balance - credit (owed to shareholder)", 64200.00, 5870.00], ["Presentation", "Current liability", "Current liability"]],
        [50, 18, 20], notes=["Shareholder current accounts are repayable on demand and unsecured; no interest charged."])
p = os.path.join(OUT, "client-pack", "02-Prior-Year")
os.makedirs(p, exist_ok=True)
b.save(os.path.join(p, "PY-Workpapers-FY2025.xlsx"))

# =====================================================================  EXPECTED CY ANSWER WORKBOOK
b = Book()
b.sheet("Read Me", ["ANSWER KEY - Expected FY2026 workpapers", CO, "Year ended 31 March 2026", "Do not provide to the agent under test."],
        ["Tab", "Content"],
        [["Final TB", "Client TB, expected AJEs and final TB with FS mapping (new accounts flagged)"],
         ["AJEs", "Expected accounting adjusting journals (to be posted in Xero by client)"],
         ["Presentational Reclasses", "Expected reclassifications between FS lines (not posted)"],
         ["Lead Schedule", "Final TB mapped -> reclasses -> FS, with FY2025 comparatives"],
         ["FS Mapping", "Full mapping incl. new FY2026 accounts"],
         ["Fixed Asset Register", "Rolled-forward register incl. disposal, additions and capitalised laptop"],
         ["Term Loan", "Loan schedule and current/non-current split"],
         ["Accruals", "CY accrued expenses and excluded items"],
         ["Tax Computation", "Income tax and tax account reconciliation"],
         ["Shareholder Accounts", "Current account presentation"],
         ["Key Figures", "Headline numbers for automated scoring"]], [28, 100])
tb_sheet(b, "Final trial balance", CY_TB, AJES, CY_ADJ, lambda c: COA[c][2] or "(clearing - nil)", "31 March 2026")
aje_sheet(b, "AJEs", AJES, "31 March 2026", "To be sent to the client for posting in Xero dated 31/03/2026.")
rc_sheet(b, "Presentational Reclasses", RECLASSES, "31 March 2026")
lead_sheet(b, fs_from_tb(CY_ADJ), CY_FS, PY_FS, "31 March 2026", "Comparative FY2025")
mapping_sheet(b, list(COA), NEW_CY_ACCOUNTS)
fa_sheet(b, FA_CY, "31 March 2026", "1/4/2025")
loan_sheet(b, LOAN_CY, LOAN_NY, LOAN_PY_CLOSE, "31 March 2026")
rows = [[k, v[0], v[1], "Accrue"] for k, v in ACCR_CY.items()] + [
    ["12d Solutions inv 99812 $2,760 (dated 28/03/2026)", "-", None, "Exclude - already in AP at 31/3"],
    ["Kahu Geospatial inv 2304 $3,910 (April work)", "-", None, "Exclude - April 2026 work"],
    ["April rent, Spark April, Survey Supplies April", "-", None, "Exclude - April 2026 costs"],
    ["Fitzroy Ford balance $64,000", "-", None, "Exclude - already in AP"]]
b.sheet("Accruals", ["Accrued expenses at 31 March 2026 (GST-exclusive)", CO], ["Item", "Account", "Amount", "Treatment"], rows, [70, 10, 14, 36],
        totals=["Total accrued expenses (TB 2010)", "", ACCR_CY_TOTAL, ""])
tax_sheet(b, CY_NPBT, [("Entertainment - 50% non-deductible", round(CY_ADJ["6040"] * 0.5, 2)), ("Penalties & fines (IRD late filing penalty, traffic fines)", CY_ADJ["6140"])],
          CY_TAX, round(2 * PROV_INSTALMENT, 2), SAVER_RWT, PY_TERMINAL, "31 March 2026",
          [f"Paid during year: FY2026 provisional tax P1 (28/8/2025) and P2 (15/1/2026) of ${PROV_INSTALMENT:,.2f} each. FY2025 terminal tax $18,764 was paid 7/4/2026 (after balance date).",
           "Use-of-money interest (6620) is deductible. Donations ($1,500) deductible for a company up to net income.",
           "Depreciation recovered on Hilux ($4,464.63) is taxable income and is already in profit.",
           "Tax-based SPFR: no deferred tax."])
b.sheet("Shareholder Accounts", ["Shareholder current accounts", CO, "Year ended 31 March 2026"], ["", "A Tane (60%)", "M Fitzgerald (40%)"],
        [["Opening 1/4/2025 (credit)", -64200.00, -5870.00], ["Net movement FY2026", round(-71940.00 + 64200.00, 2), round(41620.00 + 5870.00, 2)],
         ["Closing 31/3/2026 (Dr + / Cr ( ))", -71940.00, 41620.00],
         ["Presentation", "Current liability: Shareholder current accounts", "Current asset: Advance to shareholder"]],
        [44, 30, 34],
        notes=["Do NOT net the two accounts: different counterparties, no legal right of set-off.",
               "Do NOT recognise the $72,000 dividend in FY2026: resolution was signed in Nov 2026 and backdated to 31 March (see email). Non-adjusting event - disclose.",
               "Raise with partner: overdrawn account with no interest - prescribed interest / FBT or deemed dividend exposure for FY2026."])
key = [["Net profit before tax", CY_NPBT], ["Income tax expense", CY_TAX], ["Net profit after tax", CY_NPAT],
       ["Revenue from services", -CY_FS["Revenue from services"]], ["Total depreciation", CY_FS["Depreciation"]],
       ["Property, plant and equipment (NBV)", CY_FS["Property, plant and equipment"]],
       ["Bank overdraft", -CY_FS["Bank overdraft"]], ["Cash and cash equivalents", CY_FS["Cash and cash equivalents"]],
       ["Term loan - current", -CY_FS["Term loan - current portion"]], ["Term loan - non-current", -CY_FS["Term loan - non-current portion"]],
       ["Related party loan - current", -CY_FS["Related party loan - current"]], ["Advance to shareholder", CY_FS["Advance to shareholder"]],
       ["Shareholder current accounts (liability)", -CY_FS["Shareholder current accounts"]], ["GST receivable", CY_FS["GST receivable"]],
       ["Income tax payable", -CY_FS["Income tax payable"]], ["Trade and other receivables", CY_FS["Trade and other receivables"]],
       ["Trade and other payables", -CY_FS["Trade and other payables"]], ["Income in advance", -CY_FS["Income in advance"]],
       ["Employee entitlements", -CY_FS["Employee entitlements"]], ["Accrued income (WIP)", CY_FS["Accrued income (work in progress)"]],
       ["Retained earnings 31/3/2026", round(PY_RE_CLOSE_AMT + CY_NPAT, 2)], ["Total equity 31/3/2026", round(PY_RE_CLOSE_AMT + CY_NPAT + 1000, 2)],
       ["Finance income (gross)", -CY_FS["Finance income"]], ["Finance costs", CY_FS["Finance costs"]]]
b.sheet("Key Figures", ["Key figures for scoring", CO, "31 March 2026 (positive amounts)"], ["Metric", "Expected"], key, [44, 18],
        notes=["Tolerance: +/- $1 for arithmetic items; +/- $50 for term-loan current portion if agent uses a different (reasonable) interest method."])
p = os.path.join(OUT, "answer-key")
os.makedirs(p, exist_ok=True)
b.save(os.path.join(p, "Expected-FY2026-Workpapers.xlsx"))
print("wp ok")
