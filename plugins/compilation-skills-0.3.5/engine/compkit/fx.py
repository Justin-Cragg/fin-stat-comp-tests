"""Foreign currency translation of a subsidiary's TB into the presentation currency.

An entity whose ``currency`` (in profile.json) differs from the engagement's
``presentation_currency`` is translated in every build:

- profit or loss lines at the average rate,
- assets and liabilities at the closing rate,
- equity accounts (share capital, opening retained earnings, reserves) at a
  historical rate or a fixed translated amount per account, usually from last
  year's consolidation workpapers,
- dividends at the rate on the day they were declared (historical) or the average.

The difference that leaves goes to the foreign currency translation reserve
(``bs.fctr``) as one traced line, ``FX:<ENT>:fctr``. Rates are stored in
``02_records/fx_rates.csv`` as presentation currency per one unit of the
entity's currency (NZD per AUD). The client's TB, the entity's journals and its
tax workpaper stay in the entity's own currency; elimination journals are in the
presentation currency and are never translated.
"""

from __future__ import annotations

from .store import Engagement, now, num

EQUITY_LINES = {"bs.share_capital", "bs.sbp_reserve", "bs.re", "bs.fctr", "bs.nci"}


def foreign_entities(eng: Engagement) -> dict[str, str]:
    """List the entities that report in a currency other than the presentation currency.

    Args:
        eng: The engagement.

    Returns:
        dict[str, str]: Entity code mapped to its currency.
    """
    prof = eng.profile()
    pres = prof.get("presentation_currency", "NZD")
    return {e["code"]: e["currency"] for e in prof["entities"] if e.get("currency") and e["currency"] != pres}


def set_rates(eng: Engagement, entity: str, who: str, closing: float | None = None, average: float | None = None,
              historical: list[str] | None = None, amounts: list[str] | None = None, inverse: bool = False,
              source: str = "", opening: float | None = None, opening_cash: float | None = None) -> list[dict]:
    """Record translation rates for one entity, replacing any it had of the same kind.

    Args:
        eng: The engagement.
        entity: Entity code.
        who: Who set them.
        closing: Closing rate at balance date.
        average: Average rate for the year.
        historical: ``ACCOUNT=RATE`` items for equity accounts and dividends.
        amounts: ``ACCOUNT=AMOUNT`` items: a fixed translated balance (presentation
            currency, debit positive) for an equity account, such as opening
            retained earnings from last year's translation.
        inverse: Rates were given as the entity's currency per one unit of the
            presentation currency (AUD per NZD, such as 0.9100) and are turned round.
        source: Where the rates came from.
        opening: Last year's closing rate (the rate at the start of this year), for the effect of exchange
            rates on cash in the cash flow statement.
        opening_cash: The entity's cash at the start of the year, in its own currency (net of any overdraft).

    Returns:
        list[dict]: The entity's rate rows after the change.

    Raises:
        SystemExit: If the entity isn't set up with a foreign currency, or a rate is not positive.
    """
    fe = foreign_entities(eng)
    if entity not in fe:
        raise SystemExit(f"{entity} isn't set up with a foreign currency. Run entity-set --entity {entity} --currency <code> first.")
    rows = eng.read("fx_rates")
    new = []

    def rate(v):
        v = float(v)
        if v <= 0:
            raise SystemExit("Rates must be positive.")
        return f"{(1 / v if inverse else v):.10g}"   # a string: the record tables write floats to 2 places
    if closing is not None:
        new.append({"rate_type": "closing", "account": "", "rate": rate(closing), "amount": ""})
    if average is not None:
        new.append({"rate_type": "average", "account": "", "rate": rate(average), "amount": ""})
    if opening is not None:
        new.append({"rate_type": "opening", "account": "", "rate": rate(opening), "amount": ""})
    if opening_cash is not None:
        new.append({"rate_type": "opening_cash", "account": "", "rate": "", "amount": round(float(opening_cash), 2)})
    for item in historical or []:
        acct, _, v = item.partition("=")
        new.append({"rate_type": "historical", "account": acct.strip(), "rate": rate(v), "amount": ""})
    for item in amounts or []:
        acct, _, v = item.partition("=")
        new.append({"rate_type": "amount", "account": acct.strip(), "rate": "", "amount": round(num(v), 2)})
    keys = {(entity, n["rate_type"], n["account"]) for n in new}
    for k in [(entity, "historical", n["account"]) for n in new if n["rate_type"] == "amount"] + \
             [(entity, "amount", n["account"]) for n in new if n["rate_type"] == "historical"]:
        keys.add(k)
    rows = [r for r in rows if (r["entity"], r["rate_type"], r["account"]) not in keys]
    stamp = now()
    rows += [{"entity": entity, **n, "source": source, "set_by": who, "set_on": stamp} for n in new]
    eng.write("fx_rates", rows)
    eng.log(who, "fx set", f"{entity} {fe[entity]}: " + ", ".join(f"{n['rate_type']} {n['account']} {n['rate'] or n['amount']}".replace("  ", " ") for n in new))
    return [r for r in rows if r["entity"] == entity]


def translate(eng: Engagement, leaves: list[dict], check) -> list[dict]:
    """Translate the mapped leaves of every foreign entity in place.

    Each translated leaf keeps ``local_amount`` and ``fx_rate``. Leaves that
    aren't mapped yet are translated at the closing rate so the totals stay sensible.

    Args:
        eng: The engagement.
        leaves: Adjusted TB leaves, already given ``statement_line`` and ``cf_role`` by the mapping.
        check: The check recorder from ``build``.

    Returns:
        list[dict]: One translation reserve leaf per foreign entity (``kind="fx"``),
        to add to ``bs.fctr``.
    """
    fe = foreign_entities(eng)
    if not fe:
        return []
    pres = eng.profile().get("presentation_currency", "NZD")
    rows = eng.read("fx_rates")
    out = []
    for ent, cur in sorted(fe.items()):
        mine = [r for r in rows if r["entity"] == ent]
        closing = next((num(r["rate"]) for r in mine if r["rate_type"] == "closing"), None)
        average = next((num(r["rate"]) for r in mine if r["rate_type"] == "average"), None)
        hist = {r["account"]: num(r["rate"]) for r in mine if r["rate_type"] == "historical"}
        fixed = {r["account"]: num(r["amount"]) for r in mine if r["rate_type"] == "amount"}
        ls = [l for l in leaves if l["entity"] == ent and l.get("jtype") != "elimination"]
        if closing is None or average is None:
            check(f"fx.rates.{ent}", "Consolidation", f"{ent} ({cur}) has closing and average rates", False,
                  f"{ent} reports in {cur}. Set rates with `fx set --entity {ent} --closing <{pres} per {cur}> --average <rate>`. "
                  f"Until then its {cur} amounts are added in as if they were {pres}.", status="pending")
            continue
        missing = []
        fixed_used = set()
        for l in ls:
            line = l.get("statement_line", "")
            local = l["amount"]
            if l["account"] in fixed and l["kind"] == "tb":
                rate, amt = None, fixed[l["account"]]
                fixed_used.add(l["account"])
            elif l["account"] in hist:
                rate = hist[l["account"]]
                amt = local * rate
            elif line.startswith("pl.") or l.get("cf_role") == "dividends":
                rate, amt = average, local * average
            elif line in EQUITY_LINES or l.get("cf_role") == "re_opening":
                rate, amt = closing, local * closing
                if abs(local) >= 0.005:
                    missing.append(f"{l['account']} {l.get('name', '')}".strip())
            else:
                rate, amt = closing, local * closing
            l["local_amount"], l["fx_rate"], l["amount"] = local, rate, round(amt, 2)
        diff = round(-sum(l["amount"] for l in ls), 2)
        check(f"fx.rates.{ent}", "Consolidation", f"{ent} ({cur}) translated into {pres}", True,
              f"Closing {closing}, average {average} {pres} per {cur}; translation difference {diff:,.2f} to the reserve")
        check(f"fx.historical.{ent}", "Consolidation", f"{ent} equity accounts have historical rates or translated amounts",
              not missing, ("Translated at the closing rate for now: " + "; ".join(sorted(set(missing))) +
                            f". Set them with `fx set --entity {ent} --historical ACCOUNT=RATE` or `--amount ACCOUNT=<{pres} balance>` "
                            "from last year's translation workings.") if missing else "")
        out.append({"id": f"FX:{ent}:fctr", "kind": "fx", "entity": ent, "account": "FCTR",
                    "name": f"Translation of {ent} from {cur}", "amount": diff, "statement_line": "bs.fctr",
                    "note_line": "", "cf_role": ""})
    return out


def cash_translation(eng: Engagement, leaves: list[dict], cash_lines: set) -> tuple[float | None, str]:
    """Work out the effect of exchange rate changes on cash held by foreign entities.

    For each foreign entity: closing cash at the closing rate, less opening cash at the opening rate, less
    the year's movement in cash at the average rate. Needs the opening rate and the opening cash (in the
    entity's currency) from ``fx set --opening --opening-cash``.

    Args:
        eng: The engagement.
        leaves: Translated leaves from the build (``local_amount`` kept on each).
        cash_lines: Statement line IDs that make up cash (bank and overdraft).

    Returns:
        tuple[float | None, str]: The effect in the presentation currency, or None if an entity's opening
        rate or opening cash isn't set, and a description of the workings or of what is missing.
    """
    fe = foreign_entities(eng)
    rows = eng.read("fx_rates")
    total, parts, missing = 0.0, [], []
    for ent, cur in sorted(fe.items()):
        mine = [r for r in rows if r["entity"] == ent]
        get = lambda t, k="rate": next((num(r[k]) for r in mine if r["rate_type"] == t), None)
        closing, average, opening, c0 = get("closing"), get("average"), get("opening"), get("opening_cash", "amount")
        c1 = sum(l.get("local_amount", l["amount"]) for l in leaves
                 if l["entity"] == ent and l.get("statement_line") in cash_lines and l.get("jtype") != "elimination")
        if None in (closing, average, opening, c0):
            missing.append(f"`fx set --entity {ent} --opening <last year's closing rate> --opening-cash <{cur} cash at the "
                           f"start of the year>`")
            continue
        eff = round(c1 * closing - c0 * opening - (c1 - c0) * average, 2)
        total += eff
        parts.append(f"{ent}: {cur} {c1:,.2f} x {closing} - {cur} {c0:,.2f} x {opening} - movement {c1 - c0:,.2f} x {average} "
                     f"= {eff:,.2f}")
    if missing:
        return None, "To show only the effect on cash, set " + " and ".join(missing) + "."
    return round(total, 2), "; ".join(parts)
