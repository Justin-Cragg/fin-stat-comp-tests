#!/usr/bin/env python3
"""Make a synthetic two-company engagement (Kōwhai Joinery Group, FY2026) for testing.
All names and numbers are made up. Writes client files into the folder given (default ./client_files)."""
import csv
import json
import random
import sys
from pathlib import Path

import openpyxl

OUT = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).parent / "client_files")
OUT.mkdir(parents=True, exist_ok=True)
random.seed(7)

PY_RE_KJL_SIGNED = 1_687_670   # signed FY2025 retained earnings, KJL (after last year's AJE)
PY_RE_KJI = 154_900
PY_AJE_NOT_POSTED = 4_200      # last year's extra depreciation the client never posted


def write_xlsx(path, header, rows, sheet="Sheet1", title_rows=()):
    """Write a simple one-sheet Excel workbook.

    Args:
        path: File to write.
        header: Column headings.
        rows: Data rows.
        sheet: Sheet name. Defaults to ``"Sheet1"``.
        title_rows: Rows written above the header, as clients often do.
    """
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = sheet
    for t in title_rows:
        ws.append(t)
    ws.append(header)
    for r in rows:
        ws.append(r)
    wb.save(path)


def tb_rows(accts):
    """Turn signed balances into TB rows with Debit and Credit columns.

    Args:
        accts: ``(code, name, balance)`` tuples, debit positive.

    Returns:
        list[list]: ``[code, name, debit, credit]`` rows, with None in the
        unused column.
    """
    rows = []
    for code, name, bal in accts:
        rows.append([code, name, bal if bal > 0 else None, -bal if bal < 0 else None])
    return rows


# ---------------- Kōwhai Joinery Ltd (KJL) ----------------
kjl = [
    ("1000", "ANZ cheque account", 152_880),
    ("1100", "Trade debtors", 1_052_300),
    ("1105", "Provision for doubtful debts", -30_000),
    ("1150", "Intercompany receivable - KJI", 26_000),
    ("1200", "Inventory - timber and hardware", 288_000),
    ("1300", "Prepayments", 18_000),
    ("1500", "Plant and machinery at cost", 1_940_000),
    ("1510", "Accumulated depreciation - plant", -808_400),
    ("2000", "Trade creditors", -201_410),
    ("2100", "Accruals", -58_200),
    ("2200", "GST payable", -34_500),
    ("2300", "Income tax payable", -48_000),
    ("2500", "ANZ term loan", -400_000),
    ("3000", "Share capital", -100_000),
    ("3100", "Retained earnings", -(PY_RE_KJL_SIGNED + PY_AJE_NOT_POSTED)),
    ("3200", "Dividends paid", 120_000),
    ("4000", "Sales", -2_968_400),
    ("5000", "Cost of sales - materials", 1_402_000),
    ("6100", "Wages and salaries", 690_000),
    ("6200", "Depreciation - plant", 174_000),
    ("6300", "Subcontractors", 98_000),
    ("6400", "Rent", 84_000),
    ("6800", "Interest expense", 27_600),
    ("6900", "Income tax expense", 118_000),
]
plug = -sum(b for _, _, b in kjl)
kjl.insert(-2, ("6500", "Other operating expenses", plug))
assert plug > 0, plug
write_xlsx(OUT / "KJL_TB_31Mar2026_v2.xlsx", ["Code", "Account", "Debit", "Credit"], tb_rows(kjl), "TB",
           [["Kōwhai Joinery Ltd"], ["Trial Balance as at 31 March 2026"], []])
# v1: a mis-keyed debit, out of balance by 1,240
kjl_v1 = [(c, n, b + (1_240 if c == "6400" else 0)) for c, n, b in kjl]
write_xlsx(OUT / "KJL_TB_31Mar2026_v1.xlsx", ["Code", "Account", "Debit", "Credit"], tb_rows(kjl_v1), "TB",
           [["Kōwhai Joinery Ltd"], ["Trial Balance as at 31 March 2026"], []])

# ---------------- Kōwhai Installations Ltd (KJI) ----------------
kji = [
    ("1000", "ASB business account", 31_440),
    ("1100", "Trade debtors", 196_150),
    ("1500", "Motor vehicles at cost", 210_300),
    ("1510", "Accumulated depreciation - vehicles", -69_300),
    ("2000", "Trade creditors", -39_000),
    ("2150", "Intercompany payable - KJL", -26_000),
    ("2200", "GST payable", -6_000),
    ("3000", "Share capital", -10_000),
    ("3100", "Retained earnings", -PY_RE_KJI),
    ("4000", "Installation income", -470_500),
    ("6100", "Wages and salaries", 248_000),
    ("6200", "Depreciation - vehicles", 21_000),
]
plug = -sum(b for _, _, b in kji)
kji.append(("6500", "Other operating expenses", plug))
assert plug > 0, plug
with open(OUT / "KJI_TB_31Mar2026.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["Account Code", "Account Name", "Debit", "Credit"])
    for r in tb_rows(kji):
        w.writerow(["" if v is None else v for v in r])


# ---------------- Debtors ATBs ----------------
def split(total, n):
    """Split a total into random parts in multiples of $50.

    Args:
        total: The amount to split.
        n: Number of parts.

    Returns:
        list[int]: ``n`` parts that add up to ``total`` exactly (the last
        part takes any remainder).
    """
    cuts = sorted(random.sample(range(1, total // 50), n - 1))
    parts = [b - a for a, b in zip([0] + cuts, cuts + [total // 50])]
    parts = [p * 50 for p in parts]
    parts[-1] += total - sum(parts)
    return parts


buckets = ["Current", "31-60 days", "61-90 days", "Over 90 days"]
named = [("Harbour Homes Ltd", [284_000, 120_000, 0, 0]), ("Tui Builders Ltd", [196_500, 0, 40_000, 0]),
         ("Rimu Developments Ltd (in liquidation)", [0, 0, 0, 30_000])]
targets = [649_400, 238_600, 92_400, 71_900]
others = [t - sum(r[1][i] for r in named) for i, t in enumerate(targets)]
n_other = 40
cols = [split(others[i], n_other) if others[i] else [0] * n_other for i in range(4)]
rows = [[nm] + v + [sum(v)] for nm, v in named]
for k in range(n_other):
    v = [cols[i][k] for i in range(4)]
    rows.append([f"Customer {k + 1:02d}"] + v + [sum(v)])
write_xlsx(OUT / "KJL_Debtors_ATB_31Mar2026.xlsx", ["Customer"] + buckets + ["Total"], rows, "Aged")
rows_v1 = [r[:] for r in rows]
rows_v1[5][1] -= 8_400   # v1 run on 28 March: one invoice missing
rows_v1[5][5] -= 8_400
write_xlsx(OUT / "KJL_Debtors_ATB_28Mar2026.xlsx", ["Customer"] + buckets + ["Total"], rows_v1, "Aged")
kji_t = [163_000, 24_200, 6_250, 2_700]
cols = [split(kji_t[i], 18) for i in range(4)]
rows = []
for k in range(18):
    v = [cols[i][k] for i in range(4)]
    rows.append([f"KJI customer {k + 1:02d}"] + v + [sum(v)])
write_xlsx(OUT / "KJI_Debtors_ATB_31Mar2026.xlsx", ["Customer"] + buckets + ["Total"], rows, "Aged")

# ---------------- Creditors ATBs ----------------
named = [("Kauri Timber Supplies Ltd", [88_300, 0, 0, 0]), ("Hardware Direct Ltd", [47_110, 0, 0, 0])]
cols = [split(55_000, 30), split(11_000, 30)]
rows = [[nm] + v + [sum(v)] for nm, v in named]
for k in range(30):
    v = [cols[0][k], cols[1][k], 0, 0]
    rows.append([f"Supplier {k + 1:02d}"] + v + [sum(v)])
write_xlsx(OUT / "KJL_Creditors_ATB_31Mar2026.xlsx", ["Supplier"] + buckets + ["Total"], rows, "Aged")
cols = [split(39_000, 9)]
write_xlsx(OUT / "KJI_Creditors_ATB_31Mar2026.xlsx", ["Supplier"] + buckets + ["Total"],
           [[f"KJI supplier {k + 1}", cols[0][k], 0, 0, 0, cols[0][k]] for k in range(9)], "Aged")

# ---------------- Fixed asset register (both entities, one file per entity) ----------------
plant = [("CNC router (2019)", "Plant and machinery", 486_000), ("Edge bander (2021)", "Plant and machinery", 312_400),
         ("Spray booth (2024)", "Plant and machinery", 45_000)]
rest = 1_940_000 - 808_400 - sum(p[2] for p in plant)
for i, a in enumerate(split(rest, 12)):
    plant.append((f"Workshop plant item {i + 1}", "Plant and machinery", a))
write_xlsx(OUT / "KJL_Fixed_Asset_Register_v2.xlsx", ["Asset", "Class", "NBV"], [list(p) for p in plant], "Register")
write_xlsx(OUT / "KJL_Fixed_Asset_Register_v1.xlsx", ["Asset", "Class", "NBV"],
           [list(p) for p in plant if not p[0].startswith("Spray booth")], "Register")
write_xlsx(OUT / "KJI_Fixed_Asset_Register.xlsx", ["Asset", "Class", "NBV"],
           [["Hino truck (2022)", "Motor vehicles", 98_500], ["Ute 1", "Motor vehicles", 18_000],
            ["Ute 2", "Motor vehicles", 14_000], ["Ute 3", "Motor vehicles", 10_500]], "Register")

# ---------------- Bank, loan, evidence ----------------
with open(OUT / "Bank_balances_KJL.csv", "w", newline="") as f:
    csv.writer(f).writerows([["Account", "Type", "Balance"], ["ANZ cheque 06-0101-0123456-00", "Bank", 152_880]])
with open(OUT / "Bank_balances_KJI.csv", "w", newline="") as f:
    csv.writer(f).writerows([["Account", "Type", "Balance"], ["ASB business 12-3011-0654321-00", "Bank", 31_440]])
with open(OUT / "ANZ_loan_confirmation.csv", "w", newline="") as f:
    csv.writer(f).writerows([["Lender", "Category", "Balance"], ["ANZ term loan, secured over plant, 6.9%, expires 2029", "Secured bank loan", 400_000]])
(OUT / "Contingencies_nil_confirmation.txt").write_text(
    "Email from the directors, 20 August 2026: we confirm there were no guarantees, claims or disputes at 31 March 2026.\n")
(OUT / "Late_journal_email.txt").write_text(
    "Email from client, 14 October 2026: sorry, we forgot to accrue the year-end staff bonus of $24,000 "
    "(paid 30 April 2026). Journal: Dr 6100 Wages 24,000 / Cr 2100 Accruals 24,000.\n")
(OUT / "Insurance_invoice.txt").write_text(
    "Vero insurance invoice 1 April 2026 to 30 June 2026 cover, $12,600, paid 25 March 2026 and expensed to 6500.\n")

# ---------------- Prior year figures (from the signed FY2025 statements) ----------------
st = json.load(open(Path(__file__).resolve().parents[2] / "templates" / "special-purpose" / "structure.json"))
py = {
    "pl.revenue": 3_105_000, "pl.cos": -1_380_000, "pl.employee": -880_000, "pl.depreciation": -186_000,
    "pl.other_exp": -165_000 - 82_000 - 90_000 - 60_000, "pl.finance": -31_000, "pl.tax": -125_000,
    "bs.cash": 128_600, "bs.ar": 1_104_900, "bs.inventory": 251_000, "bs.prepayments": 16_500,
    "bs.ppe": 1_205_700, "bs.ap": 268_300, "bs.tax": 41_000, "bs.gst": 37_200, "bs.borrowings_nc": 460_000,
    "bs.share_capital": 110_000,
}
py["bs.re"] = PY_RE_KJL_SIGNED + PY_RE_KJI
lines = {l["id"]: l for s in st["statements"] for l in s["lines"] if "id" in l}


def val(i):
    """Work out a prior-year statement line, adding up totals from their parts.

    Args:
        i: Statement line ID.

    Returns:
        The prior-year amount: the sum of its parts for a total line,
        otherwise the loaded figure (zero if none).
    """
    l = lines[i]
    if "total" in l:
        t = 0
        for r in l["total"]:
            t += -val(r[1:]) if r.startswith("-") else val(r)
        return t
    return py.get(i, 0)


# PY balance check: assets - liabilities must equal share capital + RE
na = val("bs.na")
te = py["bs.share_capital"] + py["bs.re"]
py["bs.cash"] += te - na      # make the synthetic PY balance sheet balance through cash
assert val("bs.na") == te
out = []
for i, l in lines.items():
    v = val(i)
    if v or i in py:
        out.append([i, l["label"], v, "FY2025 signed statements"])
np_py = val("pl.np")
out += [["eq.re.opening", "Retained earnings at 1 April 2024", py["bs.re"] - np_py + 100_000, "FY2025 signed statements"],
        ["eq.re.div", "Dividends", -100_000, "FY2025 signed statements"],
        ["note.trade-receivables.current", "Current", 702_300, "FY2025 note 3"],
        ["note.trade-receivables.31_60_days", "31-60 days", 251_800, "FY2025 note 3"],
        ["note.trade-receivables.61_90_days", "61-90 days", 98_100, "FY2025 note 3"],
        ["note.trade-receivables.over_90_days", "Over 90 days", 77_700, "FY2025 note 3"],
        ["note.trade-receivables.less_provision_for_doubtful_debts", "Less provision", -25_000, "FY2025 note 3"],
        ["note.trade-receivables.total", "Total", 1_104_900, "FY2025 note 3"]]
with open(OUT / "py_figures.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["figure_id", "label", "amount", "source"])
    w.writerows(out)
print(f"Wrote synthetic client files to {OUT}")
