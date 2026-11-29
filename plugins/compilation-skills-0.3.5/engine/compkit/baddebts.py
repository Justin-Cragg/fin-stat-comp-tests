"""Debtors in liquidation, receivership or bankruptcy: find them and prompt a write-off.

A debtor named in the debtors ATB that a received document says is in liquidation (or receivership,
bankruptcy, administration, or has ceased trading) is normally written off by balance date, not provided
for. In New Zealand a bad debt is deductible only once it is written off, and GST bad debt relief (3/23 of a
GST-inclusive balance, for a GST-registered client on the invoice basis) is claimed when it is written off.
A provision or expected credit loss allowance gets neither. Keep a specific allowance only where a recovery
is still expected (a liquidator's dividend), and say so.

The check passes once a journal that isn't rejected or withdrawn writes the debtor off (its reason names
the debtor and says write off, written off or bad debt). A journal that only provides for it leaves the
check pending with that said.
"""
from __future__ import annotations

import email
import re
from email import policy
from pathlib import Path

from .store import Engagement, num, slug

EVENTS = re.compile(r"liquidat|receivership|receivers? (?:were |have been )?appointed|bankrupt|insolven|wound up|"
                    r"winding up|voluntary administration|in administration|ceased trading|struck off", re.I)
GENERIC = {"ltd", "limited", "the", "nz", "co", "company", "pty", "inc", "group", "and", "&", "of", "trust",
           "trustee", "trustees", "holdings", "services", "llc", "plc"}
TEXT_TYPES = {".eml", ".txt", ".md", ".csv", ".html", ".htm", ".json"}
WINDOW = 200   # characters either side of the event word, within one paragraph or list item
GST_FRACTION = 3 / 23


def _eml_text(raw: bytes) -> str:
    """The text of an email: subject, attachment names and every text part."""
    msg = email.message_from_bytes(raw, policy=policy.default)
    parts = [str(msg.get("subject", ""))]
    for part in msg.walk():
        fn = part.get_filename()
        if fn:
            parts.append(fn)
        if part.get_content_type() in ("text/plain", "text/html") and not fn:
            try:
                parts.append(part.get_content())
            except (LookupError, ValueError):
                pass
    for h in ("X-Attachments", "X-Attachment-Names", "X-Attachment-Note"):
        if msg.get(h):
            parts.append(str(msg.get(h)))
    return "\n".join(parts)


def _doc_text(eng: Engagement, d: dict) -> str:
    """Searchable text for one logged document: its family and file name, plus the contents of text files
    and any extracted copy."""
    parts = [d.get("family", ""), Path(d.get("file", "")).name.replace("_", " ")]
    for p in [eng.root / d["file"]] + sorted((eng.root / "01_received").glob(Path(d["file"]).stem + ".extracted*")):
        if not p.exists() or p.suffix.lower() not in TEXT_TYPES:
            continue
        raw = p.read_bytes()
        if p.suffix.lower() == ".eml":
            parts.append(_eml_text(raw))
        else:
            parts.append(raw.decode("utf-8", errors="replace"))
    return "\n".join(parts)


def _tokens(name: str) -> list[str]:
    """The words of a counterparty name that identify it (first two that aren't generic)."""
    words = [w for w in re.findall(r"[a-z0-9']+", name.lower()) if w not in GENERIC and len(w) > 1]
    return words[:2]


def _chunks(text: str) -> list[str]:
    """Split text into paragraphs and list items, so a debtor named in one item isn't tied to another's news."""
    out = []
    for para in re.split(r"\n\s*\n", text):
        out += [c for c in re.split(r"\n(?=\s*(?:[-*•]|\d+[.)])\s)", para) if c.strip()]
    return out


def _named_near_event(text: str, toks: list[str]) -> str | None:
    """A short quote where every token appears near an event word in the same paragraph or item, else None."""
    for chunk in _chunks(text):
        low = chunk.lower()
        for m in EVENTS.finditer(low):
            win = low[max(0, m.start() - WINDOW):m.end() + WINDOW]
            if all(re.search(rf"\b{re.escape(t)}", win) for t in toks):
                a, b = max(0, m.start() - 90), min(len(chunk), m.end() + 90)
                return re.sub(r"\s+", " ", chunk[a:b]).strip()
    return None


PROVISION = re.compile(r"provision|allowance|doubtful|impair|expected credit|\becl\b", re.I)


def _writes_off(reg: dict, lines: list[dict], names: dict) -> bool:
    """Whether a journal writes a debt off rather than providing for it.

    It writes off when it credits a receivables account that isn't a provision or allowance account. When
    the lines don't say (statement-line ids or unnamed accounts), the reason decides: it must say write off,
    written off or bad debt, and not provision or allowance.

    Args:
        reg: The journal's register row.
        lines: Its lines.
        names: ``(entity, account)`` (or ``("*", account)``) mapped to the account's name.

    Returns:
        bool: True for a write-off.
    """
    credits = [l for l in lines if num(l["amount"]) < 0]
    named = []
    for l in credits:
        nm = names.get((l["entity"], l["account"])) or names.get(("*", l["account"])) or ""
        txt = f"{nm} {l.get('note_category', '')}".strip()
        if nm and re.search(r"debtor|receivable", nm, re.I):
            named.append(not PROVISION.search(txt))
        elif PROVISION.search(txt):
            named.append(False)
    if named:
        return any(named)
    reason = reg["reason"]
    return bool(re.search(r"write[- ]?off|written off|bad debt", reason, re.I)) and not PROVISION.search(reason)


def find(eng: Engagement) -> list[dict]:
    """Find debtors in the current debtors ATBs that a received document says are in liquidation or similar.

    Args:
        eng: The engagement.

    Returns:
        list[dict]: One row per debtor: ``entity``, ``debtor``, ``balance`` (as the ATB shows it),
        ``gst_relief`` (3/23 of the balance), ``evidence`` (document id and a short quote), ``journals``
        (journals naming the debtor, with ``writes_off``) and ``status`` (``written_off``,
        ``provided_only`` or ``open``).
    """
    from .intake import current_docs
    from .suggest import _atb_rows
    debtors = {(ent, name): bal for ent, rows in _atb_rows(eng, "debtors_atb").items()
               for name, bal in rows.items() if bal > 0.5}
    if not debtors:
        return []
    # correspondence and evidence only: a TB or schedule lists many names side by side (the ATB row itself is
    # checked below)
    texts = [(d["doc_id"], _doc_text(eng, d)) for d in current_docs(eng) if d["doc_type"] not in ("tb", "schedule")]
    regs = [r for r in eng.read("adjustments") if r["status"] not in ("rejected", "withdrawn")
            and r["journal_type"] != "presentation"]
    lines_by: dict[str, list] = {}
    for l in eng.read("adjustment_lines"):
        lines_by.setdefault(l["journal_id"], []).append(l)
    names = {(m["entity"] or "*", m["account"]): m.get("account_name", "") for m in eng.read("mapping")}
    names.update({(t["entity"], t["account"]): t["account_name"] for t in eng.read("tb_lines")})
    out = []
    for (ent, name), bal in sorted(debtors.items()):
        toks = _tokens(name)
        if not toks:
            continue
        ev = ("debtors ATB", name) if EVENTS.search(name) else None   # the ATB line may say "(in liquidation)"
        for doc_id, txt in texts:
            if ev:
                break
            q = _named_near_event(txt, toks)
            if q:
                ev = (doc_id, q)
        if not ev:
            continue
        js = []
        for r in regs:
            reason = r["reason"].lower()
            if all(re.search(rf"\b{re.escape(t)}", reason) for t in toks):
                js.append({"journal_id": r["journal_id"], "status": r["status"],
                           "writes_off": _writes_off(r, lines_by.get(r["journal_id"], []), names)})
        status = "written_off" if any(j["writes_off"] for j in js) else ("provided_only" if js else "open")
        out.append({"entity": ent, "debtor": name, "balance": round(bal, 2), "gst_relief": round(bal * GST_FRACTION, 2),
                    "evidence": {"doc_id": ev[0], "quote": ev[1][:260]}, "journals": js, "status": status})
    return out


def checks(eng: Engagement, check) -> list[dict]:
    """Record one check per debtor found by ``find``.

    Args:
        eng: The engagement.
        check: The check recorder from ``build``.

    Returns:
        list[dict]: The rows from ``find``.
    """
    rows = find(eng)
    for r in rows:
        cid = f"ar.liquidation.{r['entity']}.{slug(r['debtor']).lower()}"
        base = (f"{r['debtor']} ({r['entity']}) owes {r['balance']:,.2f} and {r['evidence']['doc_id']} says: "
                f"\"{r['evidence']['quote']}\"")
        advice = (f" Write it off at balance date (GST-registered on the invoice basis: claim bad debt relief of "
                  f"{r['gst_relief']:,.2f}, 3/23 of the balance, so the expense is {r['balance'] - r['gst_relief']:,.2f}). "
                  "A provision gets no tax deduction or GST relief; keep a specific allowance only if a recovery is "
                  "still expected, and record why (`bad-debts` shows the workings).")
        if r["status"] == "written_off":
            check(cid, "Year-end adjustments", f"Debtor in liquidation written off: {r['debtor']}", True,
                  base + ". Written off by " + ", ".join(j["journal_id"] for j in r["journals"] if j["writes_off"]))
        elif r["status"] == "provided_only":
            check(cid, "Year-end adjustments", f"Debtor in liquidation written off: {r['debtor']}", False,
                  base + ". " + ", ".join(j["journal_id"] for j in r["journals"]) + " provides for it but doesn't write it off."
                  + advice, status="pending")
        else:
            check(cid, "Year-end adjustments", f"Debtor in liquidation written off: {r['debtor']}", False,
                  base + ". No journal writes it off." + advice, status="pending")
    return rows
