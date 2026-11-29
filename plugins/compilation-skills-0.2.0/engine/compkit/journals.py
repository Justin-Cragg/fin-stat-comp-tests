"""Adjustments register: client late journals, presentation, elimination and firm correcting journals.

Lifecycle: proposed -> (awaiting second approval) -> approved -> reported (correcting only).
Rejected journals stay in the register. Agents may propose but never approve.
Approved journals are applied to the adjusted TB at every run; the client's ledger is never changed.
"""
from __future__ import annotations

import csv
import hashlib
import re
from pathlib import Path

from .store import Engagement, is_person, norm_name, num, today

TYPES = ("client_late", "presentation", "elimination", "correcting")
PREFIX = {"client_late": "CJ", "presentation": "PJ", "elimination": "EJ", "correcting": "AJE"}


def _next_id(rows: list[dict], jtype: str) -> str:
    """Work out the next journal number for a journal type.

    Args:
        rows: The existing adjustments register rows.
        jtype: Journal type, a key of ``PREFIX``.

    Returns:
        str: The next ID for that type, such as ``"AJE-03"``.
    """
    p = PREFIX[jtype]
    n = [int(r["journal_id"].split("-")[1]) for r in rows if r["journal_id"].startswith(p + "-")]
    return f"{p}-{(max(n) if n else 0) + 1:02d}"


def add(eng: Engagement, jtype: str, reason: str, lines: list[tuple[str, str, float, str]],
        evidence: str = "", raised_by: str = "", entity: str = "") -> dict:
    """Propose a new journal and add it to the register with status ``proposed``.

    The journal is checked before it is saved: it must have a reason and
    balance overall, every non-elimination journal must balance within each
    entity, and every journal except a presentation journal needs evidence. If
    the evidence is a document ID it must be a logged document that was not
    rejected. Agents may call this, but only a named person can approve.

    Args:
        eng: The engagement.
        jtype: One of ``TYPES``: client_late, presentation, elimination or correcting.
        reason: Why the journal is needed. Shown to reviewers and the client.
        lines: ``(entity, account, amount, note_category)`` tuples. Debits are
            positive and credits negative.
        evidence: Document ID (optionally with version, such as ``"D008 v2"``),
            working paper reference or short description.
        raised_by: Who raised it. Recorded as ``"unknown"`` if blank.
        entity: Entity the journal belongs to. Defaults to the first line's entity.

    Returns:
        dict: The new adjustments register row.

    Raises:
        SystemExit: If any of the checks above fail, or an entity is unknown.
    """
    if jtype not in TYPES:
        raise SystemExit(f"Journal type must be one of {', '.join(TYPES)}")
    if not reason.strip():
        raise SystemExit("Every journal needs a reason.")
    if not lines:
        raise SystemExit("A journal needs at least two lines.")
    total = round(sum(l[2] for l in lines), 2)
    if abs(total) > 0.005:
        raise SystemExit(f"Journal does not balance: lines sum to {total:,.2f}")
    if jtype != "presentation" and not evidence:
        raise SystemExit("Give --evidence: a document ID (e.g. D008), a working paper, or a short description.")
    ents = {e["code"] for e in eng.profile()["entities"]} | {"GROUP"}
    for e, *_ in lines:
        if e not in ents:
            raise SystemExit(f"Unknown entity '{e}' in journal line")
    if jtype != "elimination":
        per: dict[str, float] = {}
        for e, _, amt, _ in lines:
            per[e] = per.get(e, 0.0) + amt
        off = {e: round(v, 2) for e, v in per.items() if abs(v) > 0.005}
        if off:
            raise SystemExit("Each entity's lines must balance (only elimination journals cross entities): "
                             + ", ".join(f"{e} {v:,.2f}" for e, v in off.items())
                             + ". Use intercompany accounts, or GROUP lines for a group-only adjustment.")
    m = re.fullmatch(r"(D\d{3,})(?:\s+(v\d+))?", evidence.strip())
    if m:
        docs = [d for d in eng.read("documents") if d["doc_id"] == m.group(1) and (not m.group(2) or d["version"] == m.group(2))]
        if not docs:
            raise SystemExit(f"Evidence {evidence} isn't a logged document. Log it with document intake first.")
        if all(d["status"] == "rejected" for d in docs):
            raise SystemExit(f"Evidence {evidence} was rejected at intake. Use the document that replaced it.")
    rows = eng.read("adjustments")
    jid = _next_id(rows, jtype)
    size = round(sum(l[2] for l in lines if l[2] > 0), 2)
    rec = {"journal_id": jid, "journal_type": jtype, "entity": entity or lines[0][0], "reason": reason,
           "evidence": evidence, "status": "proposed", "raised_by": raised_by or "unknown",
           "raised_on": today(), "approved_by": "", "approved_on": "", "second_approver": "",
           "reported_to_client": "", "total": size}
    eng.write("adjustments", rows + [rec])
    jl = eng.read("adjustment_lines")
    for i, (e, acct, amt, cat) in enumerate(lines, 1):
        jl.append({"journal_id": jid, "line_no": i, "entity": e, "account": acct, "amount": round(amt, 2),
                   "note_category": cat})
    eng.write("adjustment_lines", jl)
    eng.log(raised_by or "unknown", "journal proposed", f"{jid} {reason} ({size:,.2f})")
    return rec


def lines_hash(eng: Engagement, jid: str) -> str:
    """Fingerprint a journal's lines.

    The hash is stored at approval so a later edit to the lines can't ride on
    the earlier approval.

    Args:
        eng: The engagement.
        jid: Journal ID.

    Returns:
        str: The first 16 hex characters of a SHA-256 over the sorted lines.
    """
    ls = sorted((l["line_no"], l["entity"], l["account"], f"{num(l['amount']):.2f}", l["note_category"])
                for l in eng.read("adjustment_lines") if l["journal_id"] == jid)
    return hashlib.sha256(repr(ls).encode()).hexdigest()[:16]


def approve(eng: Engagement, jid: str, by: str) -> dict:
    """Record one approval of a journal.

    A journal at or below materiality is approved by one person. Above
    materiality it first moves to ``awaiting second approval`` and needs a
    different second person. The person who raised the journal can't approve it,
    and the lines must not have changed between the two approvals.

    Args:
        eng: The engagement.
        jid: Journal ID.
        by: The approver's own name. Must pass ``is_person``.

    Returns:
        dict: The updated register row.

    Raises:
        SystemExit: If the approver isn't a named person, raised the journal,
            is the first approver again, or the journal is already approved,
            rejected, changed since first approval, or doesn't exist.
    """
    if not is_person(by):
        raise SystemExit("Journals must be approved by a named person, not an agent or a placeholder name. "
                         "Pass --who with the approver's own name, and only when they have said they approve.")
    rows = eng.read("adjustments")
    r = _get(rows, jid)
    if r["status"] in ("approved", "reported"):
        raise SystemExit(f"{jid} is already approved.")
    if r["status"] == "rejected":
        raise SystemExit(f"{jid} was rejected. Raise a new journal instead.")
    me = norm_name(by)
    if me == norm_name(r["raised_by"]):
        raise SystemExit("The person who raised a journal can't approve it.")
    mat = float(eng.profile().get("materiality") or 0)
    needs_two = mat and num(r["total"]) > mat
    h = lines_hash(eng, jid)
    if r["status"] == "awaiting second approval":
        if me == norm_name(r["approved_by"]):
            raise SystemExit("The second approver must be a different person.")
        if r.get("lines_hash") and r["lines_hash"] != h:
            raise SystemExit(f"{jid}'s lines changed after the first approval. Reject it and raise it again.")
        r["second_approver"], r["status"] = by, "approved"
    else:
        r["approved_by"], r["approved_on"] = by, today()
        r["status"] = "awaiting second approval" if needs_two else "approved"
        r["lines_hash"] = h
    eng.write("adjustments", rows)
    eng.log(by, "journal approval", f"{jid} -> {r['status']}")
    return r


def reject(eng: Engagement, jid: str, by: str, why: str) -> dict:
    """Reject a journal. It stays in the register, marked rejected with the reason.

    Args:
        eng: The engagement.
        jid: Journal ID.
        by: Who is rejecting it. Must be a named person if the journal was
            already approved or awaiting second approval.
        why: Reason for the rejection.

    Returns:
        dict: The updated register row.

    Raises:
        SystemExit: If the journal has been reported to the client, no reason is
            given, a non-person tries to reject an approved journal, or the
            journal doesn't exist.
    """
    rows = eng.read("adjustments")
    r = _get(rows, jid)
    if r["status"] == "reported":
        raise SystemExit(f"{jid} has been reported to the client. Raise a reversing journal instead of rejecting it.")
    if r["status"] in ("approved", "awaiting second approval") and not is_person(by):
        raise SystemExit(f"{jid} is {r['status']}. Only a named person can reject it.")
    if not why.strip():
        raise SystemExit("Give --reason for the rejection.")
    r["status"] = "rejected"
    r["reason"] = f"{r['reason']} [rejected by {by}: {why}]"
    eng.write("adjustments", rows)
    eng.log(by, "journal rejected", f"{jid}: {why}")
    return r


def _get(rows, jid):
    """Find a journal's row in the register.

    Args:
        rows: Adjustments register rows.
        jid: Journal ID.

    Returns:
        dict: The matching row (the same object, so edits change ``rows``).

    Raises:
        SystemExit: If there is no such journal.
    """
    for r in rows:
        if r["journal_id"] == jid:
            return r
    raise SystemExit(f"No journal {jid}")


def tampered(eng: Engagement) -> list[str]:
    """List approved journals whose lines no longer match what was approved.

    Args:
        eng: The engagement.

    Returns:
        list[str]: IDs of approved or reported journals whose stored
        ``lines_hash`` differs from the hash of their current lines.
    """
    return [r["journal_id"] for r in eng.read("adjustments") if r["status"] in ("approved", "reported")
            and r.get("lines_hash", "") != lines_hash(eng, r["journal_id"])]


def approved(eng: Engagement) -> tuple[list[dict], list[dict]]:
    """Return the journals that are applied to the adjusted TB at a run.

    Tampered journals are left out, so an edited journal stops affecting the
    figures until it is raised and approved again.

    Args:
        eng: The engagement.

    Returns:
        tuple[list[dict], list[dict]]: The approved or reported journal rows,
        and their journal lines.
    """
    bad = set(tampered(eng))
    js = [r for r in eng.read("adjustments") if r["status"] in ("approved", "reported") and r["journal_id"] not in bad]
    ids = {r["journal_id"] for r in js}
    lines = [l for l in eng.read("adjustment_lines") if l["journal_id"] in ids]
    return js, lines


def pending(eng: Engagement) -> list[dict]:
    """List journals still waiting for a decision.

    Args:
        eng: The engagement.

    Returns:
        list[dict]: Rows with status ``proposed`` or ``awaiting second approval``.
    """
    return [r for r in eng.read("adjustments") if r["status"] in ("proposed", "awaiting second approval")]


def rollforward(eng: Engagement, py_file: str, raised_by: str) -> list[dict]:
    """Re-propose last year's presentation journals for this year.

    Lines are grouped by ``journal_ref`` and each group becomes one proposed
    presentation journal. The reason says the amounts must be checked for this
    year.

    Args:
        eng: The engagement.
        py_file: CSV with columns ``journal_ref``, ``reason``, ``entity``,
            ``account``, ``amount`` and optionally ``note_category``.
        raised_by: Who is rolling them forward.

    Returns:
        list[dict]: The new register rows.

    Raises:
        SystemExit: If any rolled-forward journal fails the checks in ``add``.
        ValueError: If an amount can't be parsed.
    """
    groups: dict[str, dict] = {}
    with open(py_file, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            g = groups.setdefault(r["journal_ref"], {"reason": r["reason"], "lines": []})
            g["lines"].append((r["entity"], r["account"], num(r["amount"]), r.get("note_category", "")))
    out = []
    for ref, g in groups.items():
        out.append(add(eng, "presentation", f"Rolled forward from PY {ref}: {g['reason']} (check amounts for this year)",
                       g["lines"], evidence=f"PY journal {ref}", raised_by=raised_by))
    return out


def client_report(eng: Engagement, mark: bool = True) -> Path:
    """Write the list of firm correcting journals for the client to post.

    Writes a CSV (debit and credit columns) and a Markdown version suitable for
    an email to ``04_outputs``. Covers approved and already reported correcting
    journals.

    Args:
        eng: The engagement.
        mark: If True, mark newly listed journals as reported to the client today.

    Returns:
        Path: The Markdown file.
    """
    prof = eng.profile()
    rows = eng.read("adjustments")
    lines = eng.read("adjustment_lines")
    names = {}
    for t in eng.read("tb_lines"):
        names[(t["entity"], t["account"])] = t["account_name"]
    todo = [r for r in rows if r["journal_type"] == "correcting" and r["status"] in ("approved", "reported")]
    out = eng.path("04_outputs", f"client_journals_{today()}.csv")
    md = out.with_suffix(".md")
    ent = {e["code"]: e["name"] for e in prof["entities"]}
    with open(out, "w", newline="", encoding="utf-8") as f, open(md, "w", encoding="utf-8") as m:
        w = csv.writer(f)
        w.writerow(["journal", "entity", "account", "account name", "debit", "credit", "reason"])
        m.write(f"# Journals for {prof['client']} to post\n\nFinancial year ended {prof['balance_date']}. "
                "Please post these journals in your accounting system so that next year's opening balances agree "
                "to the financial statements.\n\n")
        for r in todo:
            m.write(f"## {r['journal_id']}: {r['reason']}\n\n| Entity | Account | Debit | Credit |\n|---|---|---:|---:|\n")
            for l in [l for l in lines if l["journal_id"] == r["journal_id"]]:
                a = num(l["amount"])
                nm = names.get((l["entity"], l["account"]), "")
                w.writerow([r["journal_id"], ent.get(l["entity"], l["entity"]), l["account"], nm,
                            f"{a:.2f}" if a > 0 else "", f"{-a:.2f}" if a < 0 else "", r["reason"]])
                m.write(f"| {ent.get(l['entity'], l['entity'])} | {l['account']} {nm} | "
                        f"{a:,.2f} | |\n" if a > 0 else f"| {ent.get(l['entity'], l['entity'])} | {l['account']} {nm} | | {-a:,.2f} |\n")
            m.write("\n")
        if not todo:
            m.write("No adjustments to post.\n")
    if mark:
        for r in todo:
            if not r["reported_to_client"]:
                r["reported_to_client"] = today()
                r["status"] = "reported"
        eng.write("adjustments", rows)
    eng.log("journals", "client journal report", f"{len(todo)} journals -> {out.name}")
    return md
