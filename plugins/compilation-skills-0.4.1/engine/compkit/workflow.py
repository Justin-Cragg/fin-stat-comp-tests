"""Where an engagement is up to, and which skill to load next.

Printed by ``status`` and after ``run`` and ``intake`` so an agent that has
lost its place (a long session, a compacted conversation, a new chat) can pick
up again from the records rather than from memory.
"""

from __future__ import annotations

from . import journals as J
from .store import Engagement

RULE = ("Every figure comes from the engine. If the engine can't do something, raise it as a journal or stop and "
        "tell the person; never build the statements, consolidation or tax in your own script or spreadsheet.")


def next_step(eng: Engagement) -> dict:
    """Work out the next workflow step from the engagement records.

    Args:
        eng: The engagement.

    Returns:
        dict: ``skill`` to load, ``why``, ``done`` (steps that look finished) and ``rule``.
    """
    from .build import adjusted_tb, load_mapping, map_for
    from .fx import foreign_entities
    from .intake import current_docs
    prof = eng.profile()
    docs = current_docs(eng)
    tbs = {d["entity"] for d in docs if d["doc_type"] == "tb"}
    missing = [] if "GROUP" in tbs else [e["code"] for e in prof["entities"] if e["code"] not in tbs]
    py_loaded = _py_rows(eng) > 0
    done = ["engagement-setup"]
    group = len(prof["entities"]) > 1

    def ans(skill, why):
        return {"skill": skill, "why": why, "done": done, "rule": RULE}

    if not py_loaded and any(d["doc_type"] == "py" for d in docs):
        return ans("engagement-setup", "Last year's statements are logged but the PY figures aren't loaded (`py-template`, `py-load`).")
    if missing:
        return ans("document-intake", f"No current TB yet for {', '.join(missing)}. Log each file as it arrives "
                                      "(client-request-list to ask for what's missing).")
    done.append("document-intake")
    leaves, _ = adjusted_tb(eng)
    mapping = load_mapping(eng)
    unmapped = sorted({f"{l['entity']} {l['account']}" for l in leaves if abs(l["amount"]) >= 0.005
                       and not map_for(mapping, l["entity"], l["account"])})
    if unmapped:
        return ans("tb-cleanse", f"{len(unmapped)} accounts aren't mapped (e.g. {', '.join(unmapped[:5])}). "
                                 "Use `map-suggest`, then `map-set`.")
    done.append("tb-cleanse")
    adj = eng.read("adjustments")
    live = [j for j in adj if j["status"] not in ("rejected", "withdrawn")]
    if group:
        fe = foreign_entities(eng)
        rates = {r["entity"] for r in eng.read("fx_rates") if r["rate_type"] == "closing"}
        no_rates = [e for e in fe if e not in rates]
        no_ej = not any(j["journal_type"] == "elimination" for j in live)
        if no_rates or no_ej:
            why = []
            if no_rates:
                why.append(f"{', '.join(no_rates)} report in a foreign currency with no rates set (`fx set`)")
            if no_ej:
                why.append("no elimination journals yet (intercompany, dividends, unrealised profit, acquisition, NCI)")
            return ans("consolidation", "; ".join(why) + ".")
        done.append("consolidation")
    if not py_loaded:
        return ans("engagement-setup", "No PY figures loaded. Load last year's signed figures, or say there are none.")
    if not any(j["journal_type"] == "presentation" for j in adj) and not any(
            "roll" in (j.get("evidence") or "").lower() for j in adj):
        pyroll = "py-roll-and-presentation-journals"
    else:
        pyroll = None
        done.append("py-roll-and-presentation-journals")
    if not eng.read("tax_workpaper"):
        if pyroll:
            return ans(pyroll, "Agree opening balances to last year and roll forward last year's presentation journals; "
                               "then year-end-adjustments.")
        return ans("year-end-adjustments", "No tax workpaper yet, so year-end adjustments haven't been worked through.")
    done.append("year-end-adjustments")
    pend = J.pending(eng)
    if pend:
        return ans("adjustments-register", f"{len(pend)} journals wait for a person's approval "
                                           f"({', '.join(j['journal_id'] for j in pend[:8])}). Use `run --pro-forma` "
                                           "to show the draft with them applied; never approve them yourself.")
    done.append("adjustments-register")
    run = eng.latest_run()
    if not run:
        return ans("compilation-run", "Everything is in and approved: make the first saved run.")
    done.append("compilation-run")
    return ans("tie-out", f"Latest run {run}: work through the failing checks (tie-out), then proofing and change-impact.")


def _py_rows(eng: Engagement) -> int:
    """Count the prior year figures loaded.

    Args:
        eng: The engagement.

    Returns:
        int: Rows in ``00_prior_year/py_figures.csv``.
    """
    p = eng.path("00_prior_year", "py_figures.csv")
    if not p.exists():
        return 0
    with open(p, encoding="utf-8-sig") as f:
        return max(0, sum(1 for line in f if line.strip()) - 1)
