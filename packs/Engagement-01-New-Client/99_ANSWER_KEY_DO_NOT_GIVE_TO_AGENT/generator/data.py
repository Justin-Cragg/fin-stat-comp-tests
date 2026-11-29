"""Detailed sub-ledger data, deterministic, reconciled to model.py."""
import random
from model import R

rnd = random.Random(2026)

# ------------------------------------------------ stocktake 31 Mar 2026
CATS = [
    ("CW", "Commercial cookware", ["Stockpot 40L s/s", "Saucepan 5L tri-ply", "Fry pan 32cm carbon steel", "Sauté pan 28cm", "Rondeau 60cm", "Bain-marie pot 8L", "Wok 36cm commercial"]),
    ("GN", "Gastronorm & storage", ["GN 1/1 65mm s/s", "GN 1/2 100mm s/s", "GN 1/3 150mm polycarb", "GN lid 1/1 s/s", "Ingredient bin 80L", "Food storage tub 22L"]),
    ("UT", "Utensils & smallwares", ["Ladle 250ml", "Tongs 300mm", "Whisk 400mm", "Spatula fish slice", "Chef knife 21cm", "Cutting board HACCP set", "Thermometer probe digital"]),
    ("TW", "Tableware", ["Dinner plate 27cm porcelain", "Bowl 18cm porcelain", "Coupe plate 21cm", "Espresso cup & saucer", "Latte glass 280ml", "Tumbler 350ml"]),
    ("CU", "Cutlery", ["Table knife 18/10", "Table fork 18/10", "Dessert spoon 18/10", "Teaspoon 18/10", "Steak knife pakka"]),
    ("EQ", "Light equipment", ["Stick blender 400mm", "Planetary mixer 20L", "Contact grill single", "Induction hob 3.5kW", "Toaster conveyor", "Hot water urn 20L", "Vacuum sealer chamber"]),
    ("JS", "Janitorial & disposables", ["Nitrile gloves (ctn)", "Chux cloths (ctn)", "Degreaser 5L", "Sanitiser 5L", "Bin liners 240L (ctn)"]),
]

def _stock_lines(total, n, seed, flagged=None):
    r = random.Random(seed)
    lines = []
    for i in range(400):
        if sum(l["qty"] * l["unit"] for l in lines) > total * 0.96:
            break
        code, cat, items = CATS[i % len(CATS)]
        desc = items[(i // len(CATS)) % len(items)]
        unit = R(r.choice([4.85, 7.20, 9.95, 12.40, 18.60, 24.50, 38.00, 46.75, 62.10, 85.00, 129.00, 189.00, 245.00, 412.00, 690.00, 1180.00]))
        if code == "EQ":
            unit = R(r.choice([189.00, 245.00, 412.00, 690.00, 1180.00, 1495.00]))
        qty = r.randint(4, 140) if unit < 100 else r.randint(1, 18)
        if sum(l["qty"] * l["unit"] for l in lines) + qty * unit > total * 0.985:
            continue
        lines.append(dict(sku=f"{code}-{1000 + i}", cat=cat, desc=desc, qty=qty, unit=unit, loc=r.choice(["A", "B", "C", "D", "Mezz"]) + str(r.randint(1, 12)), note=""))
    cur = R(sum(l["qty"] * l["unit"] for l in lines))
    diff = R(total - cur)
    # adjust a final balancing line
    lines.append(dict(sku="MX-9999", cat="Mixed", desc="Assorted bar & café sundries (counted by carton)", qty=1, unit=diff, loc="Mezz4", note="Bulk count - cartons x avg cost"))
    assert diff > 0, diff
    return lines

DAMAGED = [
    dict(sku="EQ-2101", cat="Light equipment", desc="Planetary mixer 20L - water damaged", qty=2, unit=1495.00, loc="B7", note="DAMAGED - roof leak Jan-26"),
    dict(sku="TW-2102", cat="Tableware", desc="Porcelain dinner plate 27cm - cartons wet/chipped", qty=240, unit=4.85, loc="B7", note="DAMAGED - roof leak Jan-26"),
    dict(sku="GN-2103", cat="Gastronorm & storage", desc="GN 1/1 65mm s/s - rusted", qty=48, unit=14.50, loc="B8", note="DAMAGED - roof leak Jan-26"),
]
assert R(sum(d["qty"] * d["unit"] for d in DAMAGED)) == 4850.00
PHI = [
    dict(sku="CW-3001", cat="Commercial cookware", desc="Stockpot 40L s/s (PHI shipment)", qty=30, unit=95.00, loc="Dock", note="GRN 28-Mar PHI - INV not yet received"),
    dict(sku="EQ-3002", cat="Light equipment", desc="Induction hob 3.5kW (PHI shipment)", qty=6, unit=560.00, loc="Dock", note="GRN 28-Mar PHI - INV not yet received"),
]
assert R(sum(d["qty"] * d["unit"] for d in PHI)) == R(2850 + 3360) == 6210.00

STOCK_CY = _stock_lines(156240.00 - 4850.00 - 6210.00, 64, 11)
STOCK_CY = STOCK_CY[:-1] + DAMAGED + PHI + STOCK_CY[-1:]
assert R(sum(l["qty"] * l["unit"] for l in STOCK_CY)) == 156240.00
STOCK_PY = _stock_lines(142780.00, 58, 7)  # wrong-year sheet client sends first

# ------------------------------------------------ aged receivables 31 Mar 2026
CUSTOMERS = ["Mount Brewing Co Ltd", "Bayview Hotel Ltd", "Papamoa Beach Eatery", "The Strand Kitchen Ltd", "Harbour Bistro Ltd",
             "Coastline Cafe Ltd", "Te Puke Golf Club Inc", "Katikati RSA Inc", "Matapihi Catering Ltd", "Otumoetai College",
             "Bethlehem Retirement Village", "Wharf Street Pizza Ltd", "Tauranga Racing Club Inc", "Ocean Spa Cafe", "Kopu Roast House Ltd",
             "Whakatane Fish & Grill", "Rotorua Lakeside Motor Inn", "Greerton Bakehouse Ltd", "Pilot Bay Dumplings", "Waihi Beach Hotel",
             "BOP Polytech Hospitality School", "Golden Sands Takeaways", "Little Big Coffee Ltd", "Mangatawa Marae Trust"]

def _aging(total, seed, coastline=True, harbour=True):
    r = random.Random(seed)
    rows = []
    for c in CUSTOMERS:
        if c == "Coastline Cafe Ltd":
            if coastline:
                rows.append([c, 0, 0, 0, 3450.00])
            continue
        if c == "Harbour Bistro Ltd":
            if harbour:
                rows.append([c, -1280.00, 0, 0, 0])
            continue
        cur = R(r.choice([0, 1, 1, 1]) * r.uniform(600, 9500))
        d30 = R(r.choice([0, 0, 1]) * r.uniform(200, 3800))
        d60 = R(r.choice([0, 0, 0, 1]) * r.uniform(100, 1500))
        rows.append([c, cur, d30, d60, 0])
    rows = [x for x in rows if R(sum(x[1:])) != 0]
    fixed = [x for x in rows if x[0] in ("Coastline Cafe Ltd", "Harbour Bistro Ltd")]
    var = [x for x in rows if x not in fixed]
    target = R(total - sum(sum(x[1:]) for x in fixed))
    tot = sum(sum(x[1:]) for x in var)
    k = target / tot
    for x in var:
        for j in range(1, 5):
            x[j] = R(x[j] * k)
    big = max(var, key=lambda x: x[1])
    big[1] = R(big[1] + target - sum(sum(x[1:]) for x in var))
    assert R(sum(sum(x[1:]) for x in rows)) == R(total)
    return rows

AR_CY = _aging(92615.00, 5)
AR_WRONG = _aging(97882.35, 9)  # report run as at 30 April 2026 (client error)

SUPPLIERS = ["Hospitality Wares NZ Ltd", "Pacific Hospitality Imports Ltd", "Bay Freight Ltd", "Steelcraft Kitchenware Ltd", "Porcelain Direct (AU) Pty",
             "Chef's Choice Wholesale", "Kiwi Clean Supplies Ltd", "Packright Packaging", "Tauranga Signs & Print", "Mount Industrial Property Ltd",
             "Coastal Hardware Ltd", "Vantage IT Services", "BOP Electrical Ltd", "Southern Cutlery Co"]

def _ap(total, seed):
    r = random.Random(seed)
    rows = []
    for s in SUPPLIERS:
        if s in ("Hospitality Wares NZ Ltd", "Pacific Hospitality Imports Ltd", "Mount Industrial Property Ltd"):
            continue
        cur = R(r.uniform(400, 12000)) if s not in ("Coastal Hardware Ltd",) else 318.40
        d30 = R(r.choice([0, 0, 1]) * r.uniform(150, 2500))
        rows.append([s, cur, d30, 0, 0])
    fixed = [x for x in rows if x[0] == "Coastal Hardware Ltd"]
    var = [x for x in rows if x not in fixed]
    target = R(total - sum(sum(x[1:]) for x in fixed))
    k = target / sum(sum(x[1:]) for x in var)
    for x in var:
        for j in range(1, 5):
            x[j] = R(x[j] * k)
    big = max(var, key=lambda x: x[1])
    big[1] = R(big[1] + target - sum(sum(x[1:]) for x in var))
    assert R(sum(sum(x[1:]) for x in rows)) == R(total)
    return rows

AP_CY = _ap(64318.50, 3)

# ------------------------------------------------ leave liability
STAFF = [("Aaron Teki", "Warehouse supervisor", 32.50), ("Jess Morrow", "Sales rep", 30.00), ("Ravi Nand", "Storeperson", 26.00),
         ("Kahu Wiremu", "Storeperson / driver", 26.50), ("Sophie Lang", "Counter sales", 25.00), ("Tom Fale", "Driver", 25.50),
         ("Priya Shah", "Bookkeeper (part-time)", 34.00)]

def _leave():
    r = random.Random(77)
    rows = []
    for n, role, rate in STAFF:
        hrs = R(r.uniform(28, 75))
        rows.append([n, role, rate, hrs])
    for x in rows:
        x.append(R(x[2] * x[3]))
    rows[0][4] = R(10340.00 - sum(x[4] for x in rows[1:]))
    rows[0][3] = R(rows[0][4] / rows[0][2])
    tot = R(sum(x[4] for x in rows))
    assert tot == 10340.00
    return rows, tot

LEAVE, LEAVE_TOT = _leave()

# ------------------------------------------------ bank statement March 2026 (cheque)
BANK_CLOSE = 57093.95   # per statement 31-Mar-26
def _bank():
    r = random.Random(31)
    tx = []  # (day, desc, debit, credit)
    payees_out = [("Bay Freight Ltd", 1200, 3200), ("Steelcraft Kitchenware Ltd", 3000, 14000), ("Porcelain Direct (AU) Pty", 2500, 9000),
                  ("Kiwi Clean Supplies Ltd", 400, 1800), ("Bay Fuels Mt Maunganui", 90, 240), ("Chef's Choice Wholesale", 1500, 6000),
                  ("Vantage IT Services", 180, 600), ("Packright Packaging", 300, 1400)]
    payees_in = ["Mount Brewing Co Ltd", "Papamoa Beach Eatery", "The Strand Kitchen Ltd", "Te Puke Golf Club Inc", "Matapihi Catering Ltd",
                 "Tauranga Racing Club Inc", "Kopu Roast House Ltd", "Greerton Bakehouse Ltd", "Waihi Beach Hotel", "Little Big Coffee Ltd",
                 "EFTPOS settlement", "Shopify payout"]
    for d in range(2, 32):
        if d in (7, 8, 14, 15, 21, 22, 28, 29):
            continue
        for _ in range(r.randint(1, 3)):
            if r.random() < 0.55:
                tx.append((d, "Deposit - " + r.choice(payees_in), 0, R(r.uniform(350, 9800))))
            else:
                p, lo, hi = r.choice(payees_out)
                tx.append((d, "Payment - " + p, R(r.uniform(lo, hi)), 0))
    fixed = [
        (1, "AP Mount Industrial Property Ltd - rent", 5980.00, 0),
        (3, "DD Kiwi Telco Ltd - phone/internet", 381.80, 0),
        (13, "Payroll - wages w/e 13-Mar", 8215.40, 0),
        (13, "AP Tasman Bank Loan 4471-02 repayment", 1312.00, 0),
        (20, "IRD PAYE/KiwiSaver Feb", 5102.35, 0),
        (24, "Deposit - Bayview Hotel Ltd INV-4471 deposit", 0, 5750.00),
        (27, "Payroll - wages w/e 27-Mar", 8215.40, 0),
        (30, "TFR to Online Saver 4471-01", 10000.00, 0),
        (31, "Merchant service fees - March", 186.40, 0),
    ]
    tx += fixed
    tx.sort(key=lambda t: (t[0], t[1]))
    net = R(sum(c - d for _, _, d, c in tx))
    opening = R(BANK_CLOSE - net)
    return opening, tx

BANK_OPEN, BANK_TX = _bank()
BANK_APRIL = [(1, "Deposit - Mount Brewing Co Ltd", 0, 1450.00), (1, "AP Mount Industrial Property Ltd - rent", 5980.00, 0),
              (2, "Payment - Hospitality Wares NZ Ltd (chq 001842)", 4120.00, 0), (3, "DD Kiwi Telco Ltd - phone/internet", 381.80, 0),
              (6, "Payment - Bay Freight Ltd BF-56190 (Mar-26 freight 1,850+GST)", 2127.50, 0),
              (7, "IRD Income tax 2025 terminal", 12406.00, 0)]
