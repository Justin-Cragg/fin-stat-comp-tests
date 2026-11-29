"""Presentation suggestions: reclassifications most compilations need at year end, worked out from this
year's TB and the debtor and creditor ATBs, so they are proposed at this year's amounts rather than rolled
forward at last year's.

Each suggestion is a presentation journal whose lines name statement lines directly (for example
``bs.ar`` and ``bs.ap``), so it moves the amount between statement lines without touching the client's
accounts, and never goes on the client journal report.
"""
from __future__ import annotations

from collections import defaultdict

from .store import Engagement, num

# code -> what it moves
CODES = {
    "ar_credits": "Customer credit balances in the debtors ledger, shown as payables",
    "ap_debits": "Supplier debit balances in the creditors ledger, shown as receivables",
    "bank_overdrawn": "Overdrawn bank accounts, shown as borrowings",
    "gst_refund": "A GST refund due (debit GST balance), shown on its own line as GST refund due",
    "tax_refund": "An income tax refund due (debit tax balance), shown as a receivable",
    "current_account_debit": "Shareholder or related party current accounts in debit, shown on their own line as amounts owed by shareholders and related parties",
    "derivative_credit": "Derivatives in a liability position (credit balance), shown as derivative liabilities",
}
EVIDENCE = "presentation-suggest:{code}"
LIABILITY_LINES = ("bs.ap", "bs.borrowings_c", "bs.borrowings_nc")


def _balances(eng: Engagement) -> list[dict]:
    """This year's balances before presentation journals: client TB plus approved non-presentation journals.

    Args:
        eng: The engagement.

    Returns:
        list[dict]: Adjusted TB leaves with ``statement_line`` set where the account is mapped.
    """
    from .build import adjusted_tb, load_mapping, map_for
    leaves, _ = adjusted_tb(eng)
    mapping = load_mapping(eng)
    out = []
    for l in leaves:
        if l["kind"] == "journal" and l["jtype"] == "presentation":
            continue
        m = map_for(mapping, l["entity"], l["account"])
        out.append({**l, "statement_line": (m or {}).get("statement_line", "") or (
            l["account"] if l["kind"] == "journal" and l["account"].startswith(("bs.", "pl.")) else "")})
    return out


def _atb_rows(eng: Engagement, schedule_type: str) -> dict[str, dict[str, float]]:
    """Net each counterparty's balance in the current ATBs of one type.

    Args:
        eng: The engagement.
        schedule_type: ``debtors_atb`` or ``creditors_atb``.

    Returns:
        dict[str, dict[str, float]]: Entity mapped to counterparty mapped to net balance
        (as the schedule shows it: positive is owed by the customer, or owed to the supplier).
    """
    from .intake import current_docs
    keys = {(d["doc_id"], d["version"]): d["entity"] for d in current_docs(eng)
            if d["doc_type"] == "schedule" and d["schedule_type"] == schedule_type}
    out: dict[str, dict[str, float]] = defaultdict(lambda: defaultdict(float))
    for s in eng.read("schedule_lines"):
        ent = keys.get((s["doc_id"], s["version"]))
        if ent:
            out[ent][s["description"].strip()] += num(s["amount"])
    return out


def suggest(eng: Engagement, only: str | None = None) -> list[dict]:
    """Work out this year's presentation reclassifications.

    Args:
        eng: The engagement.
        only: Limit to one code from ``CODES``.

    Returns:
        list[dict]: One suggestion per code and entity: ``code``, ``entity``,
        ``amount``, ``reason``, ``basis`` (what it was worked out from),
        ``lines`` as ``(entity, statement_line, amount, note_category)``, and
        ``existing`` (journals already raised for it, with their status and total).
    """
    from .journals import statement_line_ids
    valid = statement_line_ids(eng)
    bal = _balances(eng)
    out = []

    def add(code, ent, amount, debit_line, credit_line, dr_cat, cr_cat, basis):
        if only and code != only or amount < 0.005 or debit_line not in valid or credit_line not in valid:
            return
        amount = round(amount, 2)
        out.append({"code": code, "entity": ent, "amount": amount, "reason": f"{CODES[code]} ({ent})",
                    "basis": basis, "lines": [(ent, debit_line, amount, dr_cat), (ent, credit_line, -amount, cr_cat)]})

    # ATB credit and debit balances
    for ent, rows in sorted(_atb_rows(eng, "debtors_atb").items()):
        cr = {k: -v for k, v in rows.items() if v < -0.005}
        add("ar_credits", ent, sum(cr.values()), "bs.ar", "bs.ap", "Customer credit balances reclassified to payables",
            "Customer credit balances", "Debtors ATB: " + ", ".join(f"{k} {v:,.2f} Cr" for k, v in sorted(cr.items())))
    for ent, rows in sorted(_atb_rows(eng, "creditors_atb").items()):
        dr = {k: -v for k, v in rows.items() if v < -0.005}
        add("ap_debits", ent, sum(dr.values()), "bs.ar", "bs.ap", "Supplier debit balances",
            "Supplier debit balances reclassified to receivables",
            "Creditors ATB: " + ", ".join(f"{k} {v:,.2f} Dr" for k, v in sorted(dr.items())))

    # TB-based: per account, or net per statement line
    by_acct: dict[tuple, dict] = {}
    for l in bal:
        k = (l["entity"], l["account"])
        a = by_acct.setdefault(k, {"entity": l["entity"], "account": l["account"], "name": l["name"],
                                   "line": l["statement_line"], "amount": 0.0})
        a["amount"] += l["amount"]
    ents = sorted({a["entity"] for a in by_acct.values()})
    for ent in ents:
        accts = [a for a in by_acct.values() if a["entity"] == ent]
        od = [a for a in accts if a["line"] == "bs.cash" and a["amount"] < -0.005]
        add("bank_overdrawn", ent, -sum(a["amount"] for a in od), "bs.cash",
            "bs.overdraft" if "bs.overdraft" in valid else "bs.borrowings_c",
            "Overdrawn accounts reclassified to borrowings", "Bank overdraft",
            "TB: " + ", ".join(f"{a['account']} {a['name']} {a['amount']:,.2f}" for a in od))
        for code, line, dr_cat, cr_cat in (("gst_refund", "bs.gst", "GST refund due", "GST refund reclassified to receivables"),
                                           ("tax_refund", "bs.tax", "Income tax refund due", "Tax refund reclassified to receivables")):
            net = sum(a["amount"] for a in accts if a["line"] == line)
            add(code, ent, net, "bs.gst_receivable" if code == "gst_refund" else "bs.ar", line, dr_cat, cr_cat,
                f"TB: net {line} balance {net:,.2f} Dr")
        der = sum(a["amount"] for a in accts if a["line"] == "bs.derivatives_a")
        add("derivative_credit", ent, -der, "bs.derivatives_a", "bs.derivatives_l", "Derivatives in a liability position",
            "Derivative liabilities", f"TB: net bs.derivatives_a balance {der:,.2f}")
        for line in LIABILITY_LINES:
            ca = [a for a in accts if a["line"] == line and a["amount"] > 0.005 and "current account" in a["name"].lower()]
            add("current_account_debit", ent, sum(a["amount"] for a in ca), "bs.related_receivables", line,
                "Amounts owed by related parties", "Current accounts in debit reclassified to receivables",
                "TB: " + ", ".join(f"{a['account']} {a['name']} {a['amount']:,.2f} Dr" for a in ca))

    # journals already raised for each suggestion
    js = {r["journal_id"]: r for r in eng.read("adjustments")}
    for s in out:
        ev = EVIDENCE.format(code=s["code"])
        s["existing"] = [{"journal_id": j["journal_id"], "status": j["status"], "total": num(j["total"])}
                         for j in js.values() if j["evidence"] == ev and j["entity"] == s["entity"]
                         and j["status"] not in ("rejected", "withdrawn")]
    return out


def propose(eng: Engagement, who: str, only: str | None = None) -> list[dict]:
    """Raise each suggestion as a proposed presentation journal, unless one is already raised.

    A suggestion already raised at the same amount is left alone. One raised at a
    different amount is amended if it isn't approved yet and ``who`` raised it;
    otherwise the difference is reported for the person to decide.

    Args:
        eng: The engagement.
        who: Who is raising them.
        only: Limit to one code.

    Returns:
        list[dict]: Each suggestion with ``action`` (raised, amended, unchanged
        or ``review``) and ``journal_id``.
    """
    from . import journals as J
    res = []
    for s in suggest(eng, only):
        live = s["existing"]
        if not live:
            r = J.add(eng, "presentation", s["reason"], s["lines"], evidence=EVIDENCE.format(code=s["code"]),
                      raised_by=who, entity=s["entity"])
            res.append({**s, "action": "raised", "journal_id": r["journal_id"]})
            continue
        j = live[-1]
        if abs(j["total"] - s["amount"]) < 0.005:
            res.append({**s, "action": "unchanged", "journal_id": j["journal_id"]})
        elif j["status"] in ("draft", "proposed") and J.same_raiser(who, next(
                r["raised_by"] for r in eng.read("adjustments") if r["journal_id"] == j["journal_id"])):
            J.amend(eng, j["journal_id"], who, lines=s["lines"])
            res.append({**s, "action": "amended", "journal_id": j["journal_id"]})
        else:
            res.append({**s, "action": "review", "journal_id": j["journal_id"],
                        "note": f"{j['journal_id']} is {j['status']} at {j['total']:,.2f}; this year's amount is {s['amount']:,.2f}. "
                                "Raise a journal for the difference, or ask a reviewer."})
    return res
