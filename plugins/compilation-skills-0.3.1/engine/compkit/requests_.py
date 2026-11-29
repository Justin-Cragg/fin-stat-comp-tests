"""Client information requests: built from the prior year and the disclosure catalogue,
matched against what has arrived, and turned into a chase list."""
from __future__ import annotations

from .build import py_figures
from .store import Engagement, today

STANDARD = [
    ("tb", "Trial balance at balance date (and the prior year closing TB if not already held)", ""),
    ("bank", "Bank statements for every account showing the balance at balance date", "bank_balances"),
    ("gst", "GST returns for the year and the GST reconciliation at balance date", ""),
    ("payroll", "Payroll summary for the year and employee entitlements at balance date", ""),
    ("minutes", "Directors' resolutions and minutes for the year, including dividends declared", ""),
    ("changes", "Any significant changes to the business this year (new entities, loans, leases, disposals, disputes)", ""),
]


def build_requests(eng: Engagement, who: str) -> list[dict]:
    """Build or extend the client information request list.

    Adds the standard requests (a TB and bank statements for each entity, plus
    GST, payroll, minutes and business changes), then one request for each
    catalogue disclosure that had a balance or note last year, is required every
    year, or is asked by default because the prior year isn't loaded. Existing
    requests are kept and not duplicated.

    Args:
        eng: The engagement.
        who: Who built the list, for the log.

    Returns:
        list[dict]: All request rows after the update.
    """
    prof = eng.profile()
    py = py_figures(eng)
    existing = {(r["item"], r["entity"]): r for r in eng.read("requests")}
    rows = list(existing.values())
    n = len(rows)

    def add(item, entity, stype, reason):
        """Add one request unless the same item for the same entity is already listed.

        Args:
            item: What is being asked for.
            entity: Entity code, or blank for a group-wide request.
            stype: Schedule type the request is answered by, or blank.
            reason: Why it is being asked.
        """
        nonlocal n
        if (item, entity) in existing:
            return
        n += 1
        r = {"request_id": f"R{n:03d}", "item": item, "entity": entity, "schedule_type": stype, "reason": reason,
             "status": "outstanding", "requested_on": today(), "last_chased": "", "doc_id": ""}
        rows.append(r)
        existing[(item, entity)] = r

    for e in prof["entities"]:
        for key, item, stype in STANDARD:
            if key == "tb":
                add(item, e["code"], "", "Needed for every entity")
            elif key == "bank":
                add(item, e["code"], stype, "Supports cash")
    for key, item, stype in STANDARD[2:]:
        add(item, "", stype, "Standard compilation request")
    for d in eng.read("disclosures"):
        if not d.get("request_item"):
            continue
        sls = [x for x in (d.get("statement_line") or "").split("|") if x]
        py_bal = sum(abs(py.get(x, 0)) for x in sls)
        rule = d.get("include_rule") or "if_balance"
        has_py_note = any(k.startswith(f"note.{d['note_id']}.") for k in py)
        if rule == "always" or py_bal > 0 or has_py_note or not py:
            why = ("Last year's statements had a balance or note for this" if (py_bal or has_py_note)
                   else "Required every year" if rule == "always" else "Prior year not loaded yet, so asked by default")
            ents = [e["code"] for e in prof["entities"]] if d.get("schedule_type") and sls else [""]
            for ent in ents:
                add(d["request_item"], ent, d.get("schedule_type", ""), why)
    eng.write("requests", rows)
    eng.log(who, "requests built", f"{len(rows)} items")
    return rows


def match_received(eng: Engagement) -> list[dict]:
    """Mark requests as received when a matching document has been logged.

    A request with a schedule type is matched by schedule type and entity; a TB
    request is matched by a TB document for that entity or the group. A request
    whose document was later rejected is reopened. Saves the updated list.

    Args:
        eng: The engagement.

    Returns:
        list[dict]: All request rows after matching.
    """
    rows = eng.read("requests")
    docs = [d for d in eng.read("documents") if d["status"] in ("current", "superseded")]
    for r in rows:
        if r["status"] == "not needed":
            continue
        hit = None
        for d in docs:
            if r["schedule_type"] and d["schedule_type"] == r["schedule_type"] and (not r["entity"] or d["entity"] == r["entity"]):
                hit = d
            elif not r["schedule_type"] and r["item"].startswith("Trial balance") and d["doc_type"] == "tb" and d["entity"] in (r["entity"], "GROUP"):
                hit = d
        if hit:
            r["status"], r["doc_id"] = "received", hit["doc_id"]
        elif r["status"] == "received" and r["doc_id"]:
            # the document that answered this was rejected: the request is open again
            r["status"], r["doc_id"] = "outstanding", ""
    eng.write("requests", rows)
    return rows


def outstanding(eng: Engagement) -> list[dict]:
    """List requests the client still owes, after matching what has arrived.

    Args:
        eng: The engagement.

    Returns:
        list[dict]: Request rows with status ``outstanding``.
    """
    return [r for r in match_received(eng) if r["status"] == "outstanding"]


def mark(eng: Engagement, request_id: str, status: str, who: str) -> None:
    """Set a request's status by hand.

    ``chased`` keeps the request outstanding and records today as the last chase
    date. Any other status is stored as given.

    Args:
        eng: The engagement.
        request_id: Request ID, such as ``"R004"``.
        status: New status, such as ``"not needed"`` or ``"chased"``.
        who: Who changed it, for the log.
    """
    rows = eng.read("requests")
    for r in rows:
        if r["request_id"] == request_id:
            r["status"] = status
            if status == "chased":
                r["status"], r["last_chased"] = "outstanding", today()
    eng.write("requests", rows)
    eng.log(who, "request updated", f"{request_id} {status}")
