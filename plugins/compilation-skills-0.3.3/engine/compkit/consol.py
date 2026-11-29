"""Group helpers: entity settings and the non-controlling interest share of a subsidiary.

The NCI share of a partly owned subsidiary's profit is an elimination journal
from ``pl.np_nci`` (profit attributable to NCI, shown below profit for the year)
to ``bs.nci``. The opening NCI and the acquisition entry (investment against the
subsidiary's equity at acquisition, goodwill, NCI at acquisition) roll forward
from last year's consolidation journals; the consolidation skill covers them.
"""

from __future__ import annotations

from . import journals as J
from .fx import EQUITY_LINES
from .store import Engagement

REASON = "NCI share of profit"


def set_entity(eng: Engagement, entity: str | None, who: str, currency: str | None = None,
               ownership: float | None = None, presentation_currency: str | None = None) -> dict:
    """Change an entity's currency or the group's ownership of it, or the presentation currency.

    Args:
        eng: The engagement.
        entity: Entity code (not needed when only the presentation currency changes).
        who: Who made the change.
        currency: The entity's own (functional) currency, such as ``"AUD"``.
        ownership: The group's share of the entity, 0 to 1 (0.75 for 75%).
        presentation_currency: The currency the group statements are presented in.

    Returns:
        dict: The profile after the change.

    Raises:
        SystemExit: If the entity is unknown or the ownership is outside 0 to 1.
    """
    prof = eng.profile()
    if presentation_currency:
        prof["presentation_currency"] = presentation_currency.upper()
    if entity:
        e = next((x for x in prof["entities"] if x["code"] == entity), None)
        if not e:
            raise SystemExit(f"Unknown entity {entity}. Entities: {', '.join(x['code'] for x in prof['entities'])}")
        if currency:
            e["currency"] = currency.upper()
        if ownership is not None:
            if ownership > 1:
                ownership = ownership / 100
            if not 0 < ownership <= 1:
                raise SystemExit("Ownership is a share between 0 and 1 (or a percentage up to 100).")
            e["ownership"] = round(ownership, 6)
    eng.save_profile(prof)
    eng.log(who, "entity set", f"{entity or ''} currency={currency or ''} ownership={ownership or ''} "
                               f"presentation={presentation_currency or ''}".strip())
    return prof


def partly_owned(eng: Engagement) -> dict[str, float]:
    """List subsidiaries the group owns less than all of.

    Args:
        eng: The engagement.

    Returns:
        dict[str, float]: Entity code mapped to the group's share.
    """
    prof = eng.profile()
    return {e["code"]: float(e["ownership"]) for e in prof["entities"]
            if e.get("ownership") not in (None, "") and float(e["ownership"]) < 1 and e["code"] != prof.get("parent")}


def nci_workings(leaves: list[dict], entity: str, share: float) -> dict:
    """Work out a subsidiary's profit, net assets and the NCI share of each.

    Uses the subsidiary's translated TB and its own journals; elimination
    journals are group entries and are left out, except the NCI journals,
    which give the NCI already booked.

    Args:
        leaves: Mapped (and translated) adjusted TB leaves from a build.
        entity: Subsidiary code.
        share: The group's share (0.75), so NCI is ``1 - share``.

    Returns:
        dict: ``profit``, ``net_assets``, ``nci_pct``, ``nci_profit``, ``nci_net_assets``,
        ``nci_profit_booked`` and ``nci_booked``.
    """
    own = [l for l in leaves if l["entity"] == entity and l.get("jtype") != "elimination" and l.get("kind") != "fx"]
    profit = -sum(l["amount"] for l in own if l.get("statement_line", "").startswith("pl."))
    na = sum(l["amount"] for l in own if l.get("statement_line", "").startswith("bs.")
             and l["statement_line"] not in EQUITY_LINES and l.get("cf_role") not in ("re_opening", "dividends"))
    pct = round(1 - share, 6)
    booked_p = sum(l["amount"] for l in leaves if l["entity"] == entity and l.get("statement_line") == "pl.np_nci")
    booked = -sum(l["amount"] for l in leaves if l["entity"] == entity and l.get("statement_line") == "bs.nci")
    return {"profit": round(profit, 2), "net_assets": round(na, 2), "nci_pct": pct,
            "nci_profit": round(profit * pct, 2), "nci_net_assets": round(na * pct, 2),
            "nci_profit_booked": round(booked_p, 2), "nci_booked": round(booked, 2)}


def propose(eng: Engagement, who: str, leaves: list[dict], entity: str | None = None) -> dict[str, dict]:
    """Raise or amend the NCI share of profit journal for each partly owned subsidiary.

    Args:
        eng: The engagement.
        who: Who is raising it.
        leaves: Leaves from a pro forma build (proposed journals included).
        entity: Only this subsidiary. Defaults to all partly owned ones.

    Returns:
        dict[str, dict]: Entity mapped to its workings plus ``action``.
    """
    out = {}
    regs = eng.read("adjustments")
    for ent, share in sorted(partly_owned(eng).items()):
        if entity and ent != entity:
            continue
        w = nci_workings(leaves, ent, share)
        mine = [r for r in regs if r["entity"] == ent and r["journal_type"] == "elimination"
                and r["reason"].startswith(REASON) and r["status"] not in ("rejected", "withdrawn")]
        open_ = [r for r in mine if r["status"] in ("draft", "proposed")]
        done = sum(float(l["amount"]) for l in eng.read("adjustment_lines")
                   if l["journal_id"] in {r["journal_id"] for r in mine if r not in open_} and l["account"] == "pl.np_nci")
        need = round(w["nci_profit"] - done, 2)
        reason = f"{REASON}: {w['nci_pct']:.2%} of {ent} profit {w['profit']:,.2f} = {w['nci_profit']:,.2f}"
        lines = [(ent, "pl.np_nci", need, ""), (ent, "bs.nci", -need, "")]
        if open_ and J.same_raiser(who, open_[-1]["raised_by"]):
            jid = open_[-1]["journal_id"]
            if abs(need) < 0.005:
                J.withdraw(eng, jid, who, "NCI share already booked")
                w["action"] = f"withdrew {jid}"
            else:
                J.amend(eng, jid, who, lines=lines, reason=reason)
                w["action"] = f"amended {jid}"
        elif open_:
            w["action"] = f"{open_[-1]['journal_id']} was raised by {open_[-1]['raised_by']}; ask them to amend it"
        elif abs(need) < 0.005:
            w["action"] = "none: NCI share already booked"
        else:
            r = J.add(eng, "elimination", reason, lines, evidence=f"{ent} adjusted TB, NCI {w['nci_pct']:.2%}",
                      raised_by=who, entity=ent)
            w["action"] = f"raised {r['journal_id']}"
        w["journal"] = need
        out[ent] = w
    return out


def nci_checks(eng: Engagement, leaves: list[dict], check, pending: bool = False) -> None:
    """Check each partly owned subsidiary's NCI share of profit and of net assets.

    The share of profit must agree. The share of net assets is a softer check:
    goodwill under the full method or fair value adjustments at acquisition
    explain a difference, so a reviewer can explain it.

    Args:
        eng: The engagement.
        leaves: Mapped, translated leaves from the build.
        check: The check recorder from ``build``.
        pending: Show a failure as pending (accounts still unmapped or a TB missing).
    """
    for ent, share in sorted(partly_owned(eng).items()):
        w = nci_workings(leaves, ent, share)
        d = round(w["nci_profit_booked"] - w["nci_profit"], 2)
        check(f"consol.nci_profit.{ent}", "Consolidation", f"NCI share of {ent} profit is booked", abs(d) < 1,
              f"{w['nci_pct']:.2%} of {ent} profit {w['profit']:,.2f} = {w['nci_profit']:,.2f}; booked {w['nci_profit_booked']:,.2f}"
              + (". Run `nci --propose`." if abs(d) >= 1 else ""), status="pending" if pending and abs(d) >= 1 else None)
        d2 = round(w["nci_booked"] - w["nci_net_assets"], 2)
        check(f"consol.nci.{ent}", "Consolidation", f"NCI in equity = NCI share of {ent} net assets", abs(d2) < 1,
              f"{w['nci_pct']:.2%} of {ent} net assets {w['net_assets']:,.2f} = {w['nci_net_assets']:,.2f}; NCI in equity "
              f"{w['nci_booked']:,.2f}; difference {d2:,.2f}"
              + (". Book the opening NCI (rolled forward from last year) and the share of profit; a difference left is "
                 "goodwill or fair value adjustments attributed to NCI, which a reviewer explains." if abs(d2) >= 1 else ""),
              status="pending" if pending and abs(d2) >= 1 else None)
