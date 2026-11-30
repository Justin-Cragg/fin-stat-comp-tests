"""Lease and hire purchase calculator: present value, the monthly schedule, this year's interest and
payments, a remeasurement, the current / non-current split, the maturity analysis and right-of-use
depreciation. It only calculates; journals are still raised through the adjustments register."""
from __future__ import annotations

import calendar
import csv
import datetime as _dt

from .store import Engagement, slug

STEP = {"monthly": 1, "quarterly": 3, "annual": 12}


def add_months(d: _dt.date, n: int) -> _dt.date:
    """The date ``n`` months after ``d``, keeping the day where the month has it."""
    y, m = divmod(d.month - 1 + n, 12)
    y, m = d.year + y, m + 1
    return _dt.date(y, m, min(d.day, calendar.monthrange(y, m)[1]))


def present_value(payment: float, rate: float, n: int, advance: bool) -> float:
    """Present value of ``n`` equal payments at a periodic ``rate``."""
    if n <= 0:
        return 0.0
    if not rate:
        return payment * n
    pv = payment * (1 - (1 + rate) ** -n) / rate
    return pv * (1 + rate) if advance else pv


def schedule(payments: int, rate: float, start: _dt.date, payment: float | None = None, frequency: str = "monthly",
             advance: bool = False, principal: float | None = None,
             changes: list[tuple[_dt.date, float]] | None = None) -> dict:
    """Build the whole-of-term schedule.

    Args:
        payments: Number of payments over the whole term.
        rate: Annual interest rate as a fraction (0.065 for 6.5%).
        start: Commencement date.
        payment: Amount of each payment. Worked out from ``principal`` if not given.
        frequency: ``monthly``, ``quarterly`` or ``annual``.
        advance: True if each payment falls at the start of its period, else at the end.
        principal: Amount financed (hire purchase). Defaults to the present value of the payments.
        changes: ``(date, new payment)`` remeasurements, at the unchanged rate.

    Returns:
        dict: ``initial`` (liability at commencement), ``payment`` and ``rows``, one per period with
        ``date`` (payment date), ``start`` (period start), ``opening``, ``remeasurement``, ``interest``,
        ``payment`` and ``closing`` (after the period's interest and payment). The balance on a date counts
        interest for every period started by then (so it includes interest accrued to a month end) and
        payments made by then.

    Raises:
        SystemExit: If neither a payment nor a principal is given.
    """
    step = STEP[frequency]
    r = rate * step / 12
    if payment is None:
        if principal is None:
            raise SystemExit("Give --payment, or --principal to work the payment out.")
        payment = principal / present_value(1.0, r, payments, advance)
    initial = principal if principal is not None else present_value(payment, r, payments, advance)
    todo = sorted(changes or [])
    bal, amount, rows = initial, payment, []
    for i in range(payments):
        begin = add_months(start, i * step)
        paid_on = begin if advance else add_months(start, (i + 1) * step)
        opening, remeasured = bal, 0.0
        while todo and todo[0][0] <= begin:
            _, new = todo.pop(0)
            left = payments - i
            remeasured += present_value(new, r, left, advance) - bal
            bal, amount = present_value(new, r, left, advance), new
        if advance:
            bal -= amount
            interest = bal * r
            bal += interest
        else:
            interest = bal * r
            bal += interest - amount
        rows.append({"date": paid_on, "start": begin, "opening": opening, "remeasurement": remeasured,
                     "interest": interest, "payment": amount, "closing": bal})
    return {"initial": initial, "payment": payment, "rows": rows, "rate": r, "step": step, "advance": advance}


def year_figures(s: dict, balance_date: _dt.date, start: _dt.date, payments: int, right_of_use: bool = True,
                 rou_cost: float | None = None) -> dict:
    """This year's figures from a schedule.

    Args:
        s: Result of ``schedule``.
        balance_date: Balance date.
        start: Commencement date.
        payments: Number of payments over the term.
        right_of_use: Also work out straight-line depreciation of the right-of-use asset over the term.
        rou_cost: Right-of-use cost at commencement if it differs from the initial liability.

    Returns:
        dict: Opening and closing liability, additions, remeasurement, interest, payments, current and
        non-current split, maturity of undiscounted payments, and the right-of-use asset figures.
    """
    year_start = add_months(balance_date + _dt.timedelta(days=1), -12)
    rows = s["rows"]

    def balance(on):
        """Liability at the end of day ``on``: interest accrued to then, less payments made by then."""
        if on < start:
            return 0.0
        return (s["initial"] + sum(x["remeasurement"] + x["interest"] for x in rows if x["start"] <= on)
                - sum(x["payment"] for x in rows if x["date"] <= on))

    def paid(frm, to):
        return sum(x["payment"] for x in rows if frm < x["date"] <= to)
    day_before = year_start - _dt.timedelta(days=1)
    in_year = [x for x in rows if year_start <= x["start"] <= balance_date]
    upto = [x for x in rows if x["start"] <= balance_date]
    closing = max(balance(balance_date), 0.0)
    next_year = add_months(balance_date, 12)
    current = max(closing - max(balance(next_year), 0.0), 0.0)
    out = {
        "initial_liability": s["initial"], "payment": in_year[-1]["payment"] if in_year else s["payment"],
        "opening_liability": balance(day_before),
        "additions": s["initial"] if year_start <= start <= balance_date else 0.0,
        "remeasurement": sum(x["remeasurement"] for x in in_year),
        "interest": sum(x["interest"] for x in in_year),
        "payments": paid(day_before, balance_date),
        "closing_liability": closing, "current": current, "non_current": closing - current,
        "maturity_within_1_year": paid(balance_date, next_year),
        "maturity_1_to_5_years": paid(next_year, add_months(balance_date, 60)),
        "maturity_over_5_years": paid(add_months(balance_date, 60), _dt.date.max),
    }
    if right_of_use:
        term = payments * s["step"]
        end = add_months(start, term)

        def months(d):
            """Whole months of the term used by the end of day ``d``."""
            n = (d + _dt.timedelta(days=1) - start).days
            if n <= 0:
                return 0
            m = (d.year - start.year) * 12 + d.month - start.month + 1
            return min(max(m, 0), term)
        cost0 = rou_cost if rou_cost is not None else s["initial"]
        # straight line; a remeasurement is added to the asset and spread over the months then left
        pieces = [(cost0, start)] + [(x["remeasurement"], x["start"]) for x in upto if x["remeasurement"]]

        def depreciation(to):
            total = 0.0
            for amount, frm in pieces:
                used_before = months(frm - _dt.timedelta(days=1))
                left = term - used_before
                if left > 0:
                    total += amount * max(months(to) - used_before, 0) / left
            return total
        last = min(balance_date, end - _dt.timedelta(days=1))
        acc = depreciation(last)
        prior = depreciation(year_start - _dt.timedelta(days=1)) if start < year_start else 0.0
        cost = sum(a for a, _ in pieces)
        out.update({"rou_cost": cost, "rou_depreciation": acc - prior, "rou_accumulated_depreciation": acc,
                    "rou_carrying": cost - acc})
    return {k: round(v, 2) for k, v in out.items()}


def write(eng: Engagement, name: str, inputs: dict, s: dict, figures: dict) -> str:
    """Save the schedule (CSV) and this year's figures (Markdown) under ``04_outputs/leases``.

    Returns:
        str: Path of the Markdown file.
    """
    d = eng.path("04_outputs", "leases")
    d.mkdir(parents=True, exist_ok=True)
    with open(d / f"{slug(name)}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        cols = ("date", "opening", "remeasurement", "interest", "payment", "closing")
        w.writerow(cols)
        for r in s["rows"]:
            w.writerow([r["date"].isoformat()] + [f"{r[c]:.2f}" for c in cols[1:]])
    md = [f"# {name}\n", "Inputs: " + ", ".join(f"{k} {v}" for k, v in inputs.items() if v not in (None, "", [])), "",
          "| Figure | $ |", "|---|---:|"]
    md += [f"| {k.replace('_', ' ').capitalize()} | {v:,.2f} |" for k, v in figures.items()]
    p = d / f"{slug(name)}.md"
    p.write_text("\n".join(md) + "\n", encoding="utf-8")
    return str(p)
