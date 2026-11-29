"""Fixed asset registers and lease model for Engagement 3 (Totara Point group).
All entities and figures are fictitious."""
from datetime import date

FY_END = {2024: date(2024, 3, 31), 2025: date(2025, 3, 31), 2026: date(2026, 3, 31)}


def mi(d):  # month index
    return d.year * 12 + (d.month - 1)


def fy_of(d):
    return d.year + 1 if d.month >= 4 else d.year


# Asset: id, description, category, acquired, cost, book life (yrs), tax DV rate, disposed (date or None), proceeds
ASSETS = {
    "TPH": [
        ("TPH-001", "Land - 18 Rimu Industrial Way, Te Rapa", "LAND", date(2012, 6, 1), 900000, None, 0.0, None, 0),
        ("TPH-002", "Factory building - 18 Rimu Industrial Way", "BLDG", date(2012, 6, 1), 750000, 50, "BLDG", None, 0),
        ("TPH-003", "Office furniture - group office", "PLANT", date(2019, 7, 1), 18500, 8, 0.16, None, 0),
        ("TPH-004", "Laptop - Group CFO", "PLANT", date(2025, 8, 1), 3200, 3, 0.50, None, 0),
        ("TPH-005", "Boardroom AV system", "PLANT", date(2022, 11, 1), 9600, 5, 0.30, None, 0),
    ],
    "RJL": [
        ("RJL-001", "Panel saw - Holzmark PS-3200", "PLANT", date(2016, 7, 1), 245000, 12, 0.16, None, 0),
        ("RJL-002", "Edgebander - Kantenmeister K9", "PLANT", date(2018, 3, 1), 168000, 10, 0.16, None, 0),
        ("RJL-003", "Spray booth", "PLANT", date(2017, 9, 1), 92000, 15, 0.10, None, 0),
        ("RJL-004", "Dust extraction system", "PLANT", date(2016, 7, 1), 64000, 15, 0.10, None, 0),
        ("RJL-005", "Forklift 2.5t LPG", "PLANT", date(2020, 11, 1), 48500, 8, 0.16, None, 0),
        ("RJL-006", "Air compressor 15kW", "PLANT", date(2019, 5, 1), 21800, 10, 0.16, None, 0),
        ("RJL-007", "Hand tools pool", "PLANT", date(2021, 6, 1), 15200, 5, 0.25, None, 0),
        ("RJL-008", "Light truck 4.5t - JKR482", "VEH", date(2021, 4, 1), 86000, 8, 0.30, None, 0),
        ("RJL-009", "Ute - LMT221", "VEH", date(2023, 2, 1), 54000, 6, 0.30, None, 0),
        ("RJL-010", "Ute - FGH913 (old)", "VEH", date(2017, 6, 1), 38000, 6, 0.30, date(2025, 8, 15), 9500),
        ("RJL-011", "CNC router - Fresa R5 nesting", "PLANT", date(2026, 2, 1), 86000, 10, 0.16, None, 0),
        ("RJL-012", "ERP software - JoinerySuite (capitalisable costs)", "SOFT", date(2026, 1, 1), 117000, 5, 0.50, None, 0),
    ],
    "TBS": [
        ("TBS-001", "Store fitout - Te Rapa store", "FITOUT", date(2022, 4, 1), 310000, 9, 0.10, None, 0),
        ("TBS-002", "Pallet racking", "PLANT", date(2016, 9, 1), 95000, 15, 0.10, None, 0),
        ("TBS-003", "Forklift x2 (yard)", "PLANT", date(2019, 8, 1), 72000, 8, 0.16, None, 0),
        ("TBS-004", "POS and IT hardware", "PLANT", date(2024, 9, 1), 28000, 4, 0.40, None, 0),
        ("TBS-005", "Delivery truck - TBS77", "VEH", date(2023, 10, 1), 118000, 8, 0.30, None, 0),
        ("TBS-006", "Showroom displays", "PLANT", date(2025, 6, 1), 24500, 5, 0.20, None, 0),
    ],
    "RJA": [  # AUD; book = tax assumed (no deferred tax recognised for RJA - immaterial)
        ("RJA-001", "Warehouse racking and fitout - Brisbane", "PLANT", date(2023, 8, 1), 18000, 5, None, None, 0),
        ("RJA-002", "Delivery van - Toyota HiAce", "VEH", date(2023, 9, 1), 46000, 6, None, None, 0),
        ("RJA-003", "Computers and phones", "PLANT", date(2023, 8, 1), 7500, 3, None, None, 0),
        ("RJA-004", "Showroom display stands", "PLANT", date(2025, 11, 1), 9800, 5, None, None, 0),
    ],
}


def bldg_tax_rate(fy):
    # NZ: commercial building tax depreciation 0% except 2% DV for 2020-21 to 2023-24 income years
    return 0.02 if 2021 <= fy <= 2024 else 0.0


def book_schedule(a, upto_fy):
    """returns dict fy -> (dep in year, accumulated dep at year end, cost at year end, nbv)"""
    aid, desc, cat, acq, cost, life, rate, disp, proceeds = a
    out = {}
    if cat == "LAND":
        for fy in range(2024, upto_fy + 1):
            here = acq <= FY_END[fy] and (disp is None or disp > FY_END[fy])
            out[fy] = dict(dep=0, ad=0, cost=cost if here else 0)
        return out
    monthly = cost / (life * 12)
    total_months = life * 12
    start = mi(acq)
    end_month = mi(disp) - 1 if disp else 10**9  # no dep in month of disposal
    def months_dep_through(m):  # months of depreciation from start through month index m inclusive
        last = min(m, end_month, start + total_months - 1)
        return max(0, last - start + 1)
    for fy in range(2024, upto_fy + 1):
        m_end = mi(FY_END[fy])
        m_prev = mi(FY_END[fy - 1]) if fy - 1 in FY_END else mi(date(fy - 1, 3, 31))
        dep = round(monthly * (months_dep_through(m_end) - months_dep_through(m_prev)), 2)
        ad = round(monthly * months_dep_through(m_end), 2)
        exists = acq <= FY_END[fy] and (disp is None or disp > FY_END[fy])
        out[fy] = dict(dep=dep, ad=ad if exists else 0, cost=cost if exists else 0,
                       disposed_in_year=(disp is not None and fy_of(disp) == fy),
                       ad_at_disposal=ad if (disp is not None and fy_of(disp) == fy) else 0)
    return out


def tax_schedule(a, upto_fy):
    aid, desc, cat, acq, cost, life, rate, disp, proceeds = a
    out = {}
    if cat == "LAND" or rate is None:
        return None
    wdv = cost
    fy0 = fy_of(acq)
    for fy in range(fy0, upto_fy + 1):
        if disp is not None and fy_of(disp) == fy:
            out[fy] = dict(dep=0, wdv=0, wdv_at_disposal=round(wdv, 2))
            wdv = 0
            continue
        if disp is not None and fy > fy_of(disp):
            out[fy] = dict(dep=0, wdv=0)
            continue
        r = bldg_tax_rate(fy) if rate == "BLDG" else rate
        if rate == "BLDG" and fy < 2021:
            r = 0.0
        months = 12
        if fy == fy0:
            months = mi(date(fy, 3, 31)) - mi(acq) + 1
        dep = round(wdv * r * months / 12, 2)
        wdv = round(wdv - dep, 2)
        out[fy] = dict(dep=dep, wdv=wdv)
    return out


def register(entity, fy):
    rows = []
    for a in ASSETS[entity]:
        aid, desc, cat, acq, cost, life, rate, disp, proceeds = a
        if acq > FY_END[fy]:
            continue
        if disp is not None and fy_of(disp) < fy:
            continue
        b = book_schedule(a, fy)
        t = tax_schedule(a, fy)
        bp = b.get(fy - 1, None) if fy - 1 >= 2024 else None
        if fy - 1 < 2024 or bp is None:
            bp = book_schedule(a, 2024)[2024] if fy > 2024 else None
        opening_cost = 0 if acq > FY_END.get(fy - 1, date(fy - 1, 3, 31)) else cost
        opening_ad = 0
        if fy > 2024 and acq <= FY_END[fy - 1]:
            opening_ad = book_schedule(a, fy - 1)[fy - 1]["ad"]
        elif fy == 2024:
            # opening for FY24 (31/3/2023)
            monthly = (cost / (life * 12)) if life else 0
            months = max(0, min(mi(date(2023, 3, 31)), mi(acq) + (life or 0) * 12 - 1) - mi(acq) + 1) if life else 0
            opening_ad = round(monthly * months, 2) if acq <= date(2023, 3, 31) else 0
        additions = cost if (acq > FY_END.get(fy - 1, date(fy - 1, 3, 31))) else 0
        disposed = disp is not None and fy_of(disp) == fy
        dep = b[fy]["dep"]
        closing_cost = 0 if disposed else cost
        closing_ad = 0 if disposed else b[fy]["ad"]
        ad_disposed = round(opening_ad + dep, 2) if disposed else 0
        nbv_disposed = round(cost - ad_disposed, 2) if disposed else 0
        gain = round(proceeds - nbv_disposed, 2) if disposed else 0
        tax_open = None; tax_dep = None; tax_close = None; tax_recovery = None
        if t is not None:
            prev = t.get(fy - 1)
            tax_open = prev["wdv"] if prev else (0 if acq > date(fy - 1, 3, 31) else None)
            if tax_open is None:
                tax_open = 0
            tax_dep = t[fy]["dep"]
            tax_close = t[fy]["wdv"]
            if disposed:
                tax_recovery = round(proceeds - t[fy]["wdv_at_disposal"], 2)
        rows.append(dict(id=aid, desc=desc, cat=cat, acq=acq, life=life, rate=rate, opening_cost=0 if additions else cost,
                         additions=additions, disposal_cost=cost if disposed else 0, closing_cost=closing_cost,
                         opening_ad=opening_ad if not additions else 0, dep=dep, ad_disposed=ad_disposed,
                         closing_ad=closing_ad, nbv=round(closing_cost - closing_ad, 2), disposed=disposed,
                         disp_date=disp if disposed else None, proceeds=proceeds if disposed else 0, gain=gain,
                         tax_open=tax_open, tax_dep=tax_dep, tax_close=tax_close, tax_recovery=tax_recovery))
    return rows


def far_totals(entity, fy):
    rows = register(entity, fy)
    cats = {}
    for r in rows:
        c = cats.setdefault(r["cat"], dict(cost=0, ad=0, dep=0, additions=0, disp_cost=0, ad_disp=0, proceeds=0, gain=0,
                                           tax_close=0, tax_dep=0, tax_recovery=0))
        c["cost"] += r["closing_cost"]; c["ad"] += r["closing_ad"]; c["dep"] += r["dep"]
        c["additions"] += r["additions"]; c["disp_cost"] += r["disposal_cost"]; c["ad_disp"] += r["ad_disposed"]
        c["proceeds"] += r["proceeds"]; c["gain"] += r["gain"]
        c["tax_close"] += (r["tax_close"] or 0); c["tax_dep"] += (r["tax_dep"] or 0); c["tax_recovery"] += (r["tax_recovery"] or 0)
    for c in cats.values():
        for k in c:
            c[k] = round(c[k], 2)
    return cats


# ---------------- IFRS 16 lease: TBS store lease ----------------
LEASE = dict(commence=date(2022, 4, 1), months=108, rent1=13500.0, rent2=14040.0, review=date(2025, 10, 1), rate=0.065,
             landlord="Pukete Property Holdings Limited", premises="Unit 2, 40 Te Rapa Road, Hamilton")


def pv_advance(p, n, r):
    return p * (1 - (1 + r) ** (-n)) / r * (1 + r)


def lease_model(no_review=False):
    r = LEASE["rate"] / 12
    n = LEASE["months"]
    start = mi(LEASE["commence"])
    rev = mi(LEASE["review"])
    L = pv_advance(LEASE["rent1"], n, r)
    rou_cost = L
    rou_initial = L
    monthly_dep = rou_initial / n
    rou_ad = 0.0
    bal = L
    months = []
    remeasure = None
    for k in range(n):
        m = start + k
        if m == rev and not no_review:
            remaining = n - k
            new_L = pv_advance(LEASE["rent2"], remaining, r)
            adj = new_L - bal
            remeasure = dict(month=m, old=bal, new=new_L, adj=adj, remaining=remaining)
            bal = new_L
            rou_cost += adj
            nbv = rou_cost - rou_ad
            monthly_dep = nbv / remaining
        pay = LEASE["rent1"] if (m < rev or no_review) else LEASE["rent2"]
        bal -= pay
        interest = bal * r
        bal += interest
        rou_ad += monthly_dep
        months.append(dict(m=m, pay=pay, interest=interest, bal=bal, dep=monthly_dep, rou_cost=rou_cost, rou_ad=rou_ad))
    return months, remeasure, rou_initial


def lease_year(fy):
    months, remeasure, rou0 = lease_model()
    rev = mi(LEASE["review"])
    m_end = mi(FY_END[fy]); m_start = m_end - 11
    yr = [x for x in months if m_start <= x["m"] <= m_end]
    close = [x for x in months if x["m"] == m_end][0]
    known = months if m_end >= rev else lease_model(no_review=True)[0]
    nxt = [x for x in known if m_end < x["m"] <= m_end + 12]
    # current portion = reduction in liability over the next 12 months
    bal_12 = nxt[-1]["bal"] if nxt else 0
    current = close["bal"] - bal_12
    rem = remeasure if remeasure and m_start <= remeasure["month"] <= m_end else None
    return dict(payments=round(sum(x["pay"] for x in yr), 2), interest=round(sum(x["interest"] for x in yr), 2),
                dep=round(sum(x["dep"] for x in yr), 2), liability=round(close["bal"], 2),
                current=round(current, 2), noncurrent=round(close["bal"] - current, 2),
                rou_cost=round(close["rou_cost"], 2), rou_ad=round(close["rou_ad"], 2),
                rou_nbv=round(close["rou_cost"] - close["rou_ad"], 2),
                remeasure=round(rem["adj"], 2) if rem else 0.0, rou_initial=round(rou0, 2))


if __name__ == "__main__":
    for e in ASSETS:
        for fy in (2024, 2025, 2026):
            print(e, fy, far_totals(e, fy))
    for fy in (2024, 2025, 2026):
        print("lease", fy, lease_year(fy))
