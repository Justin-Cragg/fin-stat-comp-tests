"""Review points: questions and errors a reviewer raises on the review page.

The review page is a plain file, so it can't write to the records. The reviewer raises points on figures,
notes, wording, checks, journals and documents in the page, approves or rejects journals there, then exports
it all to one file; ``points import`` loads that file into ``review_points`` and ``review_point_replies`` and
applies the journal decisions through the same rules as ``journal approve`` and ``journal reject``. The preparer (or the agent) answers
each point with ``points respond``; only a named person can clear a point, and a statement or note can't
be signed off while a point on it is still open.
"""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

from .store import Engagement, is_person, now, today

KINDS = ("fig", "note", "block", "check", "journal", "doc", "tb", "sl", "general")
LIVE = ("open", "responded")
FORMAT = "fs-review-points"


def _next_id(rows: list[dict]) -> int:
    """The next point number.

    Args:
        rows: Existing review point rows.

    Returns:
        int: One more than the highest ``RP<n>`` in use.
    """
    nums = [int(m.group(1)) for r in rows if (m := re.fullmatch(r"RP(\d+)", r.get("point_id", "")))]
    return max(nums, default=0) + 1


def section_of(eng: Engagement, kind: str, anchor: str, run: str | None = None) -> str:
    """The sign-off section a point belongs to.

    Args:
        eng: The engagement.
        kind: The anchor kind (``fig``, ``note``, ``block``, ``check`` ...).
        anchor: The anchor id: a figure id, note id, block id, check id, journal id or document id.
        run: The run to look figures and checks up in. Defaults to the latest run.

    Returns:
        str: ``pl``, ``bs``, ``eq``, ``cf`` or ``note.<id>``, or blank for a point on the engagement as a
        whole (a journal, a document, a general question).
    """
    run = run or eng.latest_run()
    if kind == "note":
        return f"note.{anchor}"
    if kind == "block":
        sec = anchor.split(":")[0]
        if sec.startswith("note-"):
            return f"note.{sec[5:]}"
        if sec.startswith("st-"):
            return sec[3:]
        return ""
    if kind == "check":
        c = next((c for c in eng.read("checks") if c["run"] == run and c["check_id"] == anchor), None)
        if not c:
            return ""
        refs = (c.get("refs") or "").split("|")
        note = next((r[5:] for r in refs if r.startswith("note:")), "")
        if note:
            return f"note.{note}"
        anchor, kind = c.get("figure_id") or "", "fig"
        if not anchor:
            return ""
    if kind == "fig":
        f = next((f for f in eng.read("figures") if f["run"] == run and f["figure_id"] == anchor), None)
        return f["statement"] if f else ""
    return ""


def import_file(eng: Engagement, path: str, who: str) -> dict:
    """Load a review points file exported from the review page.

    New points get the next ``RP`` numbers; a point or reply already imported (same page id) is skipped,
    so importing the same file twice changes nothing. Replies can answer a point already in the register
    (by ``RP`` number) or one raised in the same file. A reply from the reviewer on a point that was
    answered opens it again. Clears in the file are applied as the reviewer's own.
    Journal approvals and rejections in the file (``journals``) are applied as the reviewer's own, through
    the usual journal rules; see ``_journal_decisions``.

    Args:
        eng: The engagement.
        path: The exported JSON file.
        who: Who ran the import (logged).

    Returns:
        dict: ``added`` (new point ids), ``replies``, ``cleared``, ``approved`` and ``rejected`` (journals),
        ``skipped`` (already imported) and ``problems``.

    Raises:
        SystemExit: If the file isn't a review points export, or a point is raised by no named person.
    """
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as ex:
        raise SystemExit(f"Can't read {path}: {ex}")
    if not isinstance(data, dict) or data.get("format") != FORMAT:
        raise SystemExit(f"{path} isn't a review points file exported from the review page.")
    prof = eng.profile()
    if data.get("engagement") and data["engagement"] != prof["client"]:
        raise SystemExit(f"This file is for {data['engagement']}, not {prof['client']}.")
    pts = eng.read("review_points")
    reps = eng.read("review_point_replies")
    seen_p = {p["page_id"]: p["point_id"] for p in pts if p.get("page_id")}
    seen_r = {r["page_id"] for r in reps if r.get("page_id")}
    run = eng.latest_run() or ""
    added, replies, cleared, skipped, problems = [], [], [], 0, []
    n = _next_id(pts)
    for p in data.get("points") or []:
        pid = str(p.get("page_id") or "")
        if pid and pid in seen_p:
            skipped += 1
            continue
        by = str(p.get("raised_by") or data.get("reviewer") or "")
        if not is_person(by):
            raise SystemExit(f"Point '{str(p.get('text'))[:60]}' has no reviewer's name ('{by}'). Points must be raised "
                             "by a named person: set your name on the review page and export again.")
        text = str(p.get("text") or "").strip()
        kind = str(p.get("anchor_kind") or "general")
        if not text:
            problems.append(f"Skipped a point with no text (on {kind} {p.get('anchor_id', '')})")
            continue
        if kind not in KINDS:
            problems.append(f"Unknown anchor kind '{kind}', recorded as general")
            kind = "general"
        anchor = str(p.get("anchor_id") or "")
        row = {"point_id": f"RP{n:03d}", "raised_by": by, "raised_on": str(p.get("raised_on") or today()),
               "run": str(p.get("run") or run), "anchor_kind": kind, "anchor_id": anchor,
               "period": str(p.get("period") or ""), "anchor_value": p.get("anchor_value", ""),
               "anchor_label": str(p.get("anchor_label") or "")[:200],
               "section": section_of(eng, kind, anchor) or str(p.get("section") or ""),
               "text": text, "status": "open", "cleared_by": "", "cleared_on": "", "action_ref": "", "page_id": pid}
        pts.append(row)
        if pid:
            seen_p[pid] = row["point_id"]
        added.append(row["point_id"])
        n += 1
    by_id = {p["point_id"]: p for p in pts}
    for r in data.get("replies") or []:
        rid = str(r.get("page_id") or "")
        if rid and rid in seen_r:
            skipped += 1
            continue
        target = str(r.get("point") or "")
        target = seen_p.get(target, target)
        p = by_id.get(target)
        text = str(r.get("text") or "").strip()
        by = str(r.get("by") or data.get("reviewer") or "")
        if not p or not text:
            problems.append(f"Skipped a reply to unknown point '{target}'" if not p else "Skipped an empty reply")
            continue
        if not is_person(by):
            raise SystemExit(f"A reply on {target} has no reviewer's name ('{by}').")
        seq = 1 + max([int(x["seq"]) for x in reps if x["point_id"] == target and str(x["seq"]).isdigit()], default=0)
        reps.append({"point_id": target, "seq": seq, "by": by, "on": str(r.get("on") or today()), "text": text,
                     "page_id": rid})
        if rid:
            seen_r.add(rid)
        if p["status"] == "responded":
            p["status"] = "open"     # the reviewer isn't satisfied yet
        replies.append(target)
    for c in data.get("clears") or []:
        target = seen_p.get(str(c.get("point_id") or ""), str(c.get("point_id") or ""))
        p = by_id.get(target)
        by = str(c.get("by") or data.get("reviewer") or "")
        if not p:
            problems.append(f"Can't clear unknown point '{target}'")
            continue
        if p["status"] in ("cleared", "withdrawn"):
            skipped += 1
            continue
        if not is_person(by):
            raise SystemExit(f"Clearing {target} needs the reviewer's name ('{by}').")
        p.update({"status": "cleared", "cleared_by": by, "cleared_on": str(c.get("on") or today())})
        cleared.append(target)
    eng.write("review_points", pts)
    eng.write("review_point_replies", reps)
    approved, rejected = _journal_decisions(eng, data, problems)
    digest = hashlib.sha256(Path(path).read_bytes()).hexdigest()[:16]
    eng.log(who, "points import", f"{Path(path).name} (sha256 {digest}): {len(added)} new, {len(replies)} replies, "
            f"{len(cleared)} cleared, {len(approved)} journal approvals, {len(rejected)} rejections")
    return {"added": added, "replies": replies, "cleared": cleared, "approved": approved, "rejected": rejected,
            "skipped": skipped, "problems": problems}


def _journal_decisions(eng: Engagement, data: dict, problems: list[str]) -> tuple[list[str], list[str]]:
    """Apply the journal approvals and rejections a reviewer made on the review page.

    Each decision goes through the same rules as ``journal approve`` and ``journal reject``: a named person, not
    the person who raised it, a different second approver above materiality, no draft journals. A decision is
    refused when the journal's lines have changed since the page the reviewer decided on was built (the page
    records a hash of the lines), so an approval can't carry over to lines the reviewer never saw. A refused
    decision is listed in ``problems`` and the rest still apply. A decision already applied is skipped, so
    importing the same file twice changes nothing.

    Args:
        eng: The engagement.
        data: The parsed export file.
        problems: List to add refused decisions to.

    Returns:
        tuple[list[str], list[str]]: Journals approved (with their new status) and journals rejected.
    """
    from . import journals as J
    approved, rejected = [], []
    for d in data.get("journals") or []:
        jid = str(d.get("journal_id") or "")
        kind = str(d.get("decision") or "")
        by = str(d.get("by") or data.get("reviewer") or "")
        row = next((r for r in eng.read("adjustments") if r["journal_id"] == jid), None)
        if not row:
            problems.append(f"{jid or '(no id)'}: no such journal")
            continue
        if kind not in ("approve", "reject"):
            problems.append(f"{jid}: unknown decision '{kind}'")
            continue
        if not is_person(by):
            raise SystemExit(f"The decision on {jid} has no reviewer's name ('{by}'). Journals are approved by a named "
                             "person: set your name on the review page and export again.")
        st = row["status"]
        if kind == "approve" and (st in ("approved", "reported") or (st == "awaiting second approval"
                                                                      and J.norm_name(row["approved_by"]) == J.norm_name(by))):
            continue    # already applied
        if kind == "reject" and st == "rejected":
            continue
        if d.get("lines_hash") != J.lines_hash(eng, jid):
            problems.append(f"{jid}: its lines changed after {by} decided on the review page, so the "
                            f"{'approval' if kind == 'approve' else 'rejection'} wasn't applied. Rebuild the page "
                            "and decide again.")
            continue
        try:
            if kind == "approve":
                r = J.approve(eng, jid, by)
                approved.append(f"{jid} {r['status']}")
            else:
                J.reject(eng, jid, by, str(d.get("reason") or ""))
                rejected.append(jid)
        except SystemExit as ex:
            problems.append(f"{jid}: {ex}")
    return approved, rejected


def _get(rows: list[dict], pid: str) -> dict:
    """Find a point.

    Args:
        rows: Review point rows.
        pid: Point id, such as ``RP003``.

    Returns:
        dict: The row.

    Raises:
        SystemExit: If there is no such point.
    """
    p = next((r for r in rows if r["point_id"].upper() == pid.upper()), None)
    if not p:
        raise SystemExit(f"No review point {pid}. Points: {', '.join(r['point_id'] for r in rows) or 'none yet'}")
    return p


def respond(eng: Engagement, pid: str, text: str, who: str, ref: str = "") -> dict:
    """Answer a review point.

    Args:
        eng: The engagement.
        pid: Point id.
        text: The answer: what was done or why nothing needs doing.
        who: Who answered (a person or ``agent:<skill>``).
        ref: What resolves it, if anything: a journal, document or run (``AJE-03``, ``D017``, ``v6``).

    Returns:
        dict: The updated point.

    Raises:
        SystemExit: If the point doesn't exist, is closed, or the answer is blank.
    """
    pts = eng.read("review_points")
    p = _get(pts, pid)
    if p["status"] in ("cleared", "withdrawn"):
        raise SystemExit(f"{p['point_id']} is {p['status']}. The reviewer raises a new point if something more is needed.")
    if not text.strip():
        raise SystemExit("The answer is blank.")
    reps = eng.read("review_point_replies")
    seq = 1 + max([int(x["seq"]) for x in reps if x["point_id"] == p["point_id"] and str(x["seq"]).isdigit()], default=0)
    reps.append({"point_id": p["point_id"], "seq": seq, "by": who, "on": now(), "text": text.strip(), "page_id": ""})
    p["status"] = "responded"
    if ref:
        p["action_ref"] = "|".join(x for x in dict.fromkeys((p.get("action_ref") or "").split("|") + [ref]) if x)
    eng.write("review_point_replies", reps)
    eng.write("review_points", pts)
    eng.log(who, "points respond", f"{p['point_id']}{' ' + ref if ref else ''}: {text[:120]}")
    return p


def close(eng: Engagement, pid: str, who: str, status: str) -> dict:
    """Clear or withdraw a review point. Only a named person can.

    Args:
        eng: The engagement.
        pid: Point id.
        who: The reviewer's own name.
        status: ``cleared`` or ``withdrawn``.

    Returns:
        dict: The updated point.

    Raises:
        SystemExit: If ``who`` isn't a named person, or the point doesn't exist or is already closed.
    """
    if not is_person(who):
        raise SystemExit("Only the reviewer can clear or withdraw a review point: --who must be their own name, "
                         "and only when they have said so.")
    pts = eng.read("review_points")
    p = _get(pts, pid)
    if p["status"] not in LIVE:
        raise SystemExit(f"{p['point_id']} is already {p['status']}.")
    p.update({"status": status, "cleared_by": who, "cleared_on": today()})
    eng.write("review_points", pts)
    eng.log(who, f"points {status[:-2] if status.endswith('ed') else status}", p["point_id"])
    return p


def live(eng: Engagement, section: str | None = None) -> list[dict]:
    """Points still open or answered but not cleared.

    Args:
        eng: The engagement.
        section: Only points in this sign-off section, if given.

    Returns:
        list[dict]: The point rows.
    """
    return [p for p in eng.read("review_points") if p["status"] in LIVE and (section is None or p["section"] == section)]


def points_check(eng: Engagement, run: str) -> dict | None:
    """The run's check on review points, once any have been raised.

    Args:
        eng: The engagement.
        run: Run tag.

    Returns:
        dict | None: A pending check listing the points not yet cleared (pass when all are), or None
        when no point has been raised.
    """
    rows = eng.read("review_points")
    if not rows:
        return None
    lv = [p for p in rows if p["status"] in LIVE]
    refs = []
    for p in lv:
        if p["anchor_kind"] == "fig":
            refs.append(f"fig:{p['anchor_id']}")
        elif p["anchor_kind"] in ("journal", "doc", "note"):
            refs.append(f"{p['anchor_kind']}:{p['anchor_id']}")
        if p["section"].startswith("note."):
            refs.append(f"note:{p['section'][5:]}")
    return {"run": run, "check_id": "review.points", "area": "Review", "description": "Every review point is cleared",
            "status": "pending" if lv else "pass",
            "detail": "; ".join(f"{p['point_id']} ({p['status']}) {p['anchor_label'] or p['anchor_id'] or 'general'}: "
                                f"{p['text'][:80]}" for p in lv),
            "figure_id": "", "refs": "|".join(dict.fromkeys(refs))}
