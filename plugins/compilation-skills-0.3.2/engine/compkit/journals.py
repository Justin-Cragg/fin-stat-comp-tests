"""Adjustments register: client late journals, presentation, elimination and firm correcting journals.

Lifecycle: draft -> proposed -> (awaiting second approval) -> approved -> reported (correcting only).
A draft (a rolled-forward journal whose amounts aren't known yet) needs ``amend`` before it can be approved.
The person who raised a journal may ``amend`` or ``withdraw`` it while nobody has approved it.
Rejected and withdrawn journals stay in the register. Agents may propose but never approve.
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


STATEMENT_LINE = re.compile(r"(pl|bs)\.[a-z0-9_]+")
# journal types whose lines may name a statement line instead of an account (they never go to the client)
STATEMENT_LINE_TYPES = ("presentation", "elimination")


def statement_line_ids(eng: Engagement) -> set[str]:
    """List the statement lines (not totals) a journal line can name directly.

    Args:
        eng: The engagement.

    Returns:
        set[str]: Statement line IDs from the engagement template, such as ``bs.borrowings_c``.
    """
    from .build import statement_lines, structure
    return {l["id"] for l in statement_lines(structure(eng)) if "total" not in l}


def _validate(eng: Engagement, jtype: str, reason: str, lines: list[tuple[str, str, float, str]],
              evidence: str, draft: bool = False) -> None:
    """Check a journal before it is saved (used by ``add`` and ``amend``).

    Raises:
        SystemExit: If a check fails. See ``add``.
    """
    if jtype not in TYPES:
        raise SystemExit(f"Journal type must be one of {', '.join(TYPES)}")
    if not reason.strip():
        raise SystemExit("Every journal needs a reason.")
    if len(lines) < 2:
        raise SystemExit("A journal needs at least two lines.")
    total = round(sum(l[2] for l in lines), 2)
    if abs(total) > 0.005:
        raise SystemExit(f"Journal does not balance: lines sum to {total:,.2f}")
    if not draft and all(abs(l[2]) < 0.005 for l in lines):
        raise SystemExit("Every line is nil. Give this year's amounts.")
    if jtype != "presentation" and not evidence:
        raise SystemExit("Give --evidence: a document ID (e.g. D008), a working paper, or a short description.")
    ents = {e["code"] for e in eng.profile()["entities"]} | {"GROUP"}
    for e, *_ in lines:
        if e not in ents:
            raise SystemExit(f"Unknown entity '{e}' in journal line")
    named = [acct for _, acct, *_ in lines if STATEMENT_LINE.fullmatch(acct)]
    if named:
        if jtype not in STATEMENT_LINE_TYPES:
            raise SystemExit(f"Only presentation and elimination journals can name a statement line ({', '.join(named)}). "
                             "A correcting or client late journal goes to the client, so it must use their account codes.")
        valid = statement_line_ids(eng)
        bad = [x for x in named if x not in valid]
        if bad:
            raise SystemExit(f"Unknown statement line {', '.join(bad)} (totals can't take a line). Valid: {', '.join(sorted(valid))}")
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


def _write_lines(eng: Engagement, jid: str, lines: list[tuple[str, str, float, str]]) -> None:
    """Replace a journal's lines in ``adjustment_lines``.

    Args:
        eng: The engagement.
        jid: Journal ID.
        lines: ``(entity, account, amount, note_category)`` tuples.
    """
    jl = [l for l in eng.read("adjustment_lines") if l["journal_id"] != jid]
    for i, (e, acct, amt, cat) in enumerate(lines, 1):
        jl.append({"journal_id": jid, "line_no": i, "entity": e, "account": acct, "amount": round(amt, 2),
                   "note_category": cat})
    eng.write("adjustment_lines", jl)


def add(eng: Engagement, jtype: str, reason: str, lines: list[tuple[str, str, float, str]],
        evidence: str = "", raised_by: str = "", entity: str = "", draft: bool = False) -> dict:
    """Propose a new journal and add it to the register with status ``proposed``.

    The journal is checked before it is saved: it must have a reason and
    balance overall, every non-elimination journal must balance within each
    entity, and every journal except a presentation journal needs evidence. If
    the evidence is a document ID it must be a logged document that was not
    rejected. Presentation and elimination journal lines may name a statement
    line (such as ``bs.borrowings_c``) instead of an account. Agents may call
    this, but only a named person can approve.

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
        draft: Save it as a ``draft`` with nil amounts allowed (a rolled-forward
            journal whose amounts need working out). A draft can't be approved
            until it is amended.

    Returns:
        dict: The new adjustments register row.

    Raises:
        SystemExit: If any of the checks above fail, or an entity is unknown.
    """
    _validate(eng, jtype, reason, lines, evidence, draft)
    rows = eng.read("adjustments")
    jid = _next_id(rows, jtype)
    size = round(sum(l[2] for l in lines if l[2] > 0), 2)
    rec = {"journal_id": jid, "journal_type": jtype, "entity": entity or lines[0][0], "reason": reason,
           "evidence": evidence, "status": "draft" if draft else "proposed", "raised_by": raised_by or "unknown",
           "raised_on": today(), "approved_by": "", "approved_on": "", "second_approver": "",
           "reported_to_client": "", "total": size}
    eng.write("adjustments", rows + [rec])
    _write_lines(eng, jid, lines)
    eng.log(raised_by or "unknown", "journal drafted" if draft else "journal proposed", f"{jid} {reason} ({size:,.2f})")
    return rec


def same_raiser(by: str, raised_by: str) -> bool:
    """Tell whether ``by`` is the one who raised a journal.

    Names compare ignoring case and spacing. Any two agent names (``agent:...``)
    count as the same raiser, since a skill hands over to another skill in the
    same session.

    Args:
        by: The ``--who`` value of the person or agent acting now.
        raised_by: The journal's ``raised_by``.

    Returns:
        bool: True if they are the same raiser.
    """
    a, b = norm_name(by), norm_name(raised_by)
    return a == b or (a.startswith("agent") and b.startswith("agent"))


def amend(eng: Engagement, jid: str, by: str, lines: list[tuple[str, str, float, str]] | None = None,
          reason: str | None = None, evidence: str | None = None) -> dict:
    """Change a journal nobody has approved yet: its lines, reason or evidence.

    Only the raiser can amend, and only while the journal is ``draft`` or
    ``proposed``. An amended draft becomes ``proposed``. Everything ``add``
    checks is checked again.

    Args:
        eng: The engagement.
        jid: Journal ID.
        by: Who is amending it. Must be the raiser.
        lines: New lines, replacing all the old ones. None keeps them.
        reason: New reason. None keeps it.
        evidence: New evidence. None keeps it.

    Returns:
        dict: The updated register row.

    Raises:
        SystemExit: If the journal isn't draft or proposed, ``by`` didn't raise
            it, nothing changes, or the amended journal fails a check.
    """
    rows = eng.read("adjustments")
    r = _get(rows, jid)
    if r["status"] not in ("draft", "proposed"):
        raise SystemExit(f"{jid} is {r['status']}, so it can't be amended. "
                         + ("Raise a new journal for the difference." if r["status"] in ("approved", "reported")
                            else "Ask the approver to reject it, then raise a new one." if r["status"] == "awaiting second approval"
                            else "Raise a new journal."))
    if not same_raiser(by, r["raised_by"]):
        raise SystemExit(f"Only the person who raised {jid} ({r['raised_by']}) can amend it. Anyone else rejects it instead.")
    if lines is None and reason is None and evidence is None:
        raise SystemExit("Nothing to amend: give --line (all the new lines), --reason or --evidence.")
    old = [(l["entity"], l["account"], num(l["amount"]), l["note_category"])
           for l in eng.read("adjustment_lines") if l["journal_id"] == jid]
    new_lines = lines if lines is not None else old
    new_reason = reason if reason is not None else r["reason"]
    new_ev = evidence if evidence is not None else r["evidence"]
    _validate(eng, r["journal_type"], new_reason, new_lines, new_ev)
    r["reason"], r["evidence"] = new_reason, new_ev
    r["total"] = round(sum(l[2] for l in new_lines if l[2] > 0), 2)
    was = r["status"]
    r["status"] = "proposed"
    eng.write("adjustments", rows)
    if lines is not None:
        _write_lines(eng, jid, new_lines)
    eng.log(by, "journal amended", f"{jid} ({was} -> proposed) total {r['total']:,.2f}")
    return r


def withdraw(eng: Engagement, jid: str, by: str, why: str) -> dict:
    """Withdraw a journal its raiser no longer wants, before anyone has approved it.

    It stays in the register, marked ``withdrawn`` with the reason. This is the
    raiser's own step, so it isn't a reviewer decision (unlike ``reject``).

    Args:
        eng: The engagement.
        jid: Journal ID.
        by: Who is withdrawing it. Must be the raiser.
        why: Reason, such as "replaced by AJE-07" or "not needed this year".

    Returns:
        dict: The updated register row.

    Raises:
        SystemExit: If the journal isn't draft or proposed, ``by`` didn't raise
            it, or no reason is given.
    """
    rows = eng.read("adjustments")
    r = _get(rows, jid)
    if r["status"] not in ("draft", "proposed"):
        raise SystemExit(f"{jid} is {r['status']}, so it can't be withdrawn. "
                         + ("Raise a reversing journal instead." if r["status"] in ("approved", "reported")
                            else "Only a reviewer can reject it now." if r["status"] == "awaiting second approval" else ""))
    if not same_raiser(by, r["raised_by"]):
        raise SystemExit(f"Only the person who raised {jid} ({r['raised_by']}) can withdraw it. Anyone else rejects it instead.")
    if not (why or "").strip():
        raise SystemExit("Give --reason for withdrawing it.")
    r["status"] = "withdrawn"
    r["reason"] = f"{r['reason']} [withdrawn by {by}: {why}]"
    eng.write("adjustments", rows)
    eng.log(by, "journal withdrawn", f"{jid}: {why}")
    return r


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
    if r["status"] in ("rejected", "withdrawn"):
        raise SystemExit(f"{jid} was {r['status']}. Raise a new journal instead.")
    if r["status"] == "draft":
        raise SystemExit(f"{jid} is a draft without this year's amounts. The raiser amends it first.")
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
    if r["status"] in ("rejected", "withdrawn"):
        raise SystemExit(f"{jid} is already {r['status']}.")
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


def approved(eng: Engagement, include_proposed: bool = False) -> tuple[list[dict], list[dict]]:
    """Return the journals that are applied to the adjusted TB at a run.

    Tampered journals are left out, so an edited journal stops affecting the
    figures until it is raised and approved again.

    Args:
        eng: The engagement.
        include_proposed: Also include journals still proposed or awaiting
            second approval (a pro forma view; never used for a saved run).

    Returns:
        tuple[list[dict], list[dict]]: The approved or reported journal rows,
        and their journal lines.
    """
    bad = set(tampered(eng))
    ok = ("approved", "reported") + (("proposed", "awaiting second approval") if include_proposed else ())
    js = [r for r in eng.read("adjustments") if r["status"] in ok and r["journal_id"] not in bad]
    ids = {r["journal_id"] for r in js}
    lines = [l for l in eng.read("adjustment_lines") if l["journal_id"] in ids]
    return js, lines


def pending(eng: Engagement) -> list[dict]:
    """List journals still waiting for a decision.

    Args:
        eng: The engagement.

    Returns:
        list[dict]: Rows with status ``draft``, ``proposed`` or ``awaiting second approval``.
    """
    return [r for r in eng.read("adjustments") if r["status"] in ("draft", "proposed", "awaiting second approval")]


def rollforward(eng: Engagement, py_file: str, raised_by: str) -> list[dict]:
    """Bring last year's presentation journals into this year, at this year's amounts where possible.

    Lines are grouped by ``journal_ref``. The optional ``rule`` column (first
    non-blank value in the group) says how to work out this year's amount:

    - ``full_balance:ACCOUNT``: the journal moves the whole balance of that
      account. This year's TB balance replaces last year's, and the other lines
      scale in proportion. Nothing is raised if the account is nil this year.
    - ``suggest:CODE``: use the presentation suggestion with that code (see
      ``presentation-suggest``), for example ``suggest:ar_credits``.
    - ``py_amount``: the same amount every year. Proposed at last year's amount.
    - blank: the rule isn't known. Saved as a ``draft`` with nil amounts and
      last year's amounts in the reason, for the raiser to ``amend``.

    Args:
        eng: The engagement.
        py_file: CSV with columns ``journal_ref``, ``reason``, ``entity``,
            ``account``, ``amount`` and optionally ``note_category`` and ``rule``.
        raised_by: Who is rolling them forward.

    Returns:
        list[dict]: One row per PY journal: the new register row (with
        ``rolled`` saying how its amount was set), or a row with
        ``journal_id`` blank and ``rolled`` saying why nothing was raised.

    Raises:
        SystemExit: If a rule is unknown, or a rolled-forward journal fails the
            checks in ``add``.
        ValueError: If an amount can't be parsed.
    """
    from .suggest import CODES, suggest
    groups: dict[str, dict] = {}
    with open(py_file, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            g = groups.setdefault(r["journal_ref"], {"reason": r["reason"], "lines": [], "rule": ""})
            g["lines"].append((r["entity"], r["account"], num(r["amount"]), r.get("note_category", "") or ""))
            g["rule"] = g["rule"] or (r.get("rule") or "").strip()
    tb: dict[tuple[str, str], float] = {}
    if any(g["rule"].startswith("full_balance:") for g in groups.values()):
        from .build import adjusted_tb
        for l in adjusted_tb(eng)[0]:
            if l["kind"] == "tb":
                tb[(l["entity"], l["account"])] = tb.get((l["entity"], l["account"]), 0.0) + l["amount"]
    out = []
    for ref, g in groups.items():
        rule, lines = g["rule"], g["lines"]
        py_desc = "; ".join(f"{e}:{a}:{amt:,.2f}" for e, a, amt, _ in lines)
        base = f"Rolled forward from PY {ref}: {g['reason']}"
        if rule.startswith("full_balance:"):
            acct = rule.split(":", 1)[1].strip()
            hit = [l for l in lines if l[1] == acct]
            if not hit or abs(hit[0][2]) < 0.005:
                raise SystemExit(f"PY {ref}: rule {rule} names an account that isn't one of its lines (or is nil last year).")
            cy = tb.get((hit[0][0], acct), 0.0)
            if abs(cy) < 0.005:
                out.append({"journal_id": "", "py_ref": ref, "rolled": f"not needed: {acct} is nil this year"})
                continue
            factor = -cy / hit[0][2]
            new = [(e, a, round(amt * factor, 2), c) for e, a, amt, c in lines]
            new[-1] = (*new[-1][:2], round(new[-1][2] - sum(x[2] for x in new), 2), new[-1][3])  # rounding to last line
            rec = add(eng, "presentation", f"{base} (this year's {acct} balance {cy:,.2f}; PY {py_desc})", new,
                      evidence=f"PY journal {ref}", raised_by=raised_by)
            out.append({**rec, "rolled": f"recalculated from this year's {acct} balance"})
        elif rule.startswith("suggest:"):
            code = rule.split(":", 1)[1].strip()
            if code not in CODES:
                raise SystemExit(f"PY {ref}: unknown suggestion code {code}. Codes: {', '.join(CODES)}")
            ents = {e for e, *_ in lines}
            sug = [s for s in suggest(eng, code) if s["entity"] in ents]
            if not sug:
                out.append({"journal_id": "", "py_ref": ref, "rolled": f"not needed: no {code} this year"})
                continue
            for sg in sug:
                rec = add(eng, "presentation", f"{base} ({sg['reason']}; PY {py_desc})", sg["lines"],
                          evidence=f"presentation-suggest:{code}", raised_by=raised_by, entity=sg["entity"])
                out.append({**rec, "rolled": f"recalculated: {sg['basis']}"})
        elif rule == "py_amount":
            rec = add(eng, "presentation", f"{base} (same amount as last year)", lines,
                      evidence=f"PY journal {ref}", raised_by=raised_by)
            out.append({**rec, "rolled": "last year's amount (rule py_amount)"})
        elif rule:
            raise SystemExit(f"PY {ref}: unknown rule '{rule}'. Use full_balance:<account>, suggest:<code>, py_amount or leave blank.")
        else:
            rec = add(eng, "presentation", f"{base} (DRAFT: work out this year's amounts and amend; PY {py_desc})",
                      [(e, a, 0.0, c) for e, a, _, c in lines], evidence=f"PY journal {ref}", raised_by=raised_by,
                      draft=True)
            out.append({**rec, "rolled": "draft with nil amounts: amend with this year's amounts, or withdraw"})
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
