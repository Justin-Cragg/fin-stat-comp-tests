"""Income tax workpaper: profit before tax, add-backs and deductions, losses, rate, terminal tax.

The workpaper lives in ``02_records/tax_workpaper.csv`` (one row per entity and item). Its tax journal is
worked out from this year's figures each time ``tax compute`` runs, so it never goes stale after another
adjustment changes profit, and every run checks that income tax expense agrees to the workpaper.

Kinds of row:

| kind | item | amount |
|---|---|---|
| rate | (blank) | tax rate, e.g. 0.28 |
| expense_account | account code for current tax expense | (blank) |
| payable_account | account code for income tax payable | (blank) |
| addback | description (e.g. "Entertainment 50%") | amount added to taxable income |
| deduction | description (e.g. "Dividends received, imputed") | amount taken off taxable income |
| losses_bf | description | tax losses brought forward available to use |
| prior_year | description | under (+) or over (-) provision for last year, in tax expense |
| deferred | description | deferred tax expense (+) or credit (-), journaled separately |
| imputation | description | imputation and other NON-REFUNDABLE credits: reduce the tax expense, never below nil |
| rwt | description | RWT and other refundable tax credits for the year |
| provisional | description | provisional tax paid for the year |
| credit_account | account code holding RWT and credits | (blank): ``compute --propose`` moves them to the payable account |
"""
from __future__ import annotations

from collections import defaultdict

from .store import Engagement, num

KINDS = ("rate", "expense_account", "payable_account", "addback", "deduction", "losses_bf", "prior_year",
         "deferred", "imputation", "rwt", "provisional", "credit_account")
ACCOUNT_KINDS = ("expense_account", "payable_account", "credit_account")
CREDIT_REASON = "Tax credits transferred to the income tax account"
DEFAULT_RATE = 0.28
REASON = "Income tax per tax workpaper"
EVIDENCE = "Tax workpaper (comp.py tax compute)"


def set_item(eng: Engagement, entity: str, kind: str, item: str, amount: str | float, who: str) -> list[dict]:
    """Add or replace one workpaper row (entity + kind + item is the key; rate and accounts have one row each).

    Args:
        eng: The engagement.
        entity: Entity code.
        kind: One of ``KINDS``.
        item: Description, or the account code for ``expense_account`` and ``payable_account``.
        amount: Amount (or rate). Blank for the account kinds.
        who: Who changed it.

    Returns:
        list[dict]: The entity's workpaper rows after the change.

    Raises:
        SystemExit: If the entity or kind is unknown, or an amount is missing.
    """
    if entity not in {e["code"] for e in eng.profile()["entities"]}:
        raise SystemExit(f"Unknown entity '{entity}'")
    if kind not in KINDS:
        raise SystemExit(f"Kind must be one of {', '.join(KINDS)}")
    if kind in ACCOUNT_KINDS:
        if not item:
            raise SystemExit(f"Give the account code for {kind} as --item.")
        amount = ""
    else:
        if amount in ("", None):
            raise SystemExit(f"Give --amount for {kind}.")
        amount = num(amount)
        if kind == "rate" and not 0 < amount < 1:
            raise SystemExit("The rate is a fraction, e.g. 0.28.")
        if kind == "rate":
            amount = f"{amount:.6g}"   # kept as text: the record tables write floats to 2 places (0.275 would become 0.28)
    single = kind == "rate" or kind in ACCOUNT_KINDS
    rows = [r for r in eng.read("tax_workpaper")
            if not (r["entity"] == entity and r["kind"] == kind and (single or r["item"] == item))]
    rows.append({"entity": entity, "kind": kind, "item": item or "", "amount": amount})
    eng.write("tax_workpaper", rows)
    eng.log(who, "tax workpaper", f"{entity} {kind} {item} {amount}")
    return [r for r in rows if r["entity"] == entity]


def _tax_line(eng: Engagement) -> str:
    """The statement line for income tax expense (the line whose note is income-tax, else ``pl.tax``)."""
    from .build import statement_lines, structure
    for l in statement_lines(structure(eng)):
        if l.get("note") == "income-tax":
            return l["id"]
    return "pl.tax"


def _local(l: dict) -> float:
    """A leaf's amount in its entity's own currency (before any translation).

    Args:
        l: An adjusted TB leaf.

    Returns:
        float: The amount.
    """
    return l.get("local_amount", l["amount"])


def compute(eng: Engagement, leaves: list[dict] | None = None, include_proposed: bool = True) -> dict[str, dict]:
    """Work out each entity's tax from the workpaper and this year's figures.

    Args:
        eng: The engagement.
        leaves: Adjusted TB leaves to use. Defaults to the adjusted TB with
            proposed journals included (so the tax reflects adjustments on the way).
        include_proposed: Used when ``leaves`` is None.

    Returns:
        dict[str, dict]: Entity mapped to its workings: ``pbt``, ``addbacks``,
        ``deductions``, ``losses_used``, ``taxable``, ``rate``, ``current_tax``,
        ``prior_year``, ``deferred``, ``expected_expense``, ``tax_expense_now``
        (all tax expense in the leaves), ``on_expense_account`` (current tax
        account only, excluding unapproved workpaper journals), ``credits``
        (RWT and provisional), ``terminal_tax``, accounts, and ``items``.
    """
    from .build import adjusted_tb, load_mapping, map_for
    rows = eng.read("tax_workpaper")
    if not rows:
        return {}
    if leaves is None:
        leaves, _ = adjusted_tb(eng, include_proposed)
    mapping = load_mapping(eng)
    tax_line = _tax_line(eng)
    wp: dict[str, list[dict]] = defaultdict(list)
    for r in rows:
        wp[r["entity"]].append(r)
    out = {}
    for ent, items in sorted(wp.items()):
        def tot(kind):
            return round(sum(num(r["amount"]) for r in items if r["kind"] == kind), 2)

        def one(kind):
            return next((r["item"] for r in items if r["kind"] == kind), "")
        rate = next((num(r["amount"]) for r in items if r["kind"] == "rate"), DEFAULT_RATE)
        # the entity's own figures in its own currency: group eliminations (URP, NCI share) are left out
        pl = [l for l in leaves if l["entity"] == ent and l.get("jtype") != "elimination"
              and (map_for(mapping, ent, l["account"]) or {}).get("statement_line", "").startswith("pl.")
              and (map_for(mapping, ent, l["account"]) or {}).get("statement_line") != "pl.np_nci"]
        tax_leaves = [l for l in pl if map_for(mapping, ent, l["account"])["statement_line"] == tax_line]
        pbt = round(-sum(_local(l) for l in pl if l not in tax_leaves), 2)
        add, ded, lbf = tot("addback"), tot("deduction"), tot("losses_bf")
        before_losses = round(pbt + add - ded, 2)
        used = round(min(lbf, max(before_losses, 0.0)), 2)
        taxable = round(before_losses - used, 2)
        gross = round(max(taxable, 0.0) * rate, 2)
        non_ref = tot("imputation")
        used_credit = round(min(max(non_ref, 0.0), gross), 2)
        cur = round(gross - used_credit, 2)
        exp_acct = one("expense_account")
        on_exp = round(sum(_local(l) for l in tax_leaves if l["account"] == exp_acct and not (
            l["kind"] == "journal" and l.get("status") not in ("approved", "reported") and l.get("reason", "").startswith(REASON))), 2)
        credits = round(tot("rwt") + tot("provisional"), 2)
        out[ent] = {"pbt": pbt, "addbacks": add, "deductions": ded, "losses_bf": lbf, "losses_used": used,
                    "losses_cf": round(lbf - used + (-taxable if taxable < 0 else 0.0), 2), "taxable": taxable,
                    "rate": rate, "gross_tax": gross, "imputation": non_ref, "imputation_used": used_credit,
                    "imputation_unused": round(non_ref - used_credit, 2), "credit_account": one("credit_account"),
                    "rwt": tot("rwt"), "current_tax": cur, "prior_year": tot("prior_year"), "deferred": tot("deferred"),
                    "expected_expense": round(cur + tot("prior_year") + tot("deferred"), 2),
                    "tax_expense_now": round(sum(_local(l) for l in tax_leaves), 2),
                    "on_expense_account": on_exp, "credits": credits,
                    "terminal_tax": round(cur + tot("prior_year") - credits, 2),
                    "expense_account": exp_acct, "payable_account": one("payable_account"),
                    "items": [{k: r[k] for k in ("kind", "item", "amount")} for r in items]}
    return out


def tax_checks(eng: Engagement, leaves: list[dict], check, journals_pending: bool) -> None:
    """Check, at every run, that income tax expense agrees to the workpaper.

    Args:
        eng: The engagement.
        leaves: The run's adjusted TB leaves (approved journals only).
        check: The check recorder from ``build``.
        journals_pending: True if journals are waiting, so a difference may
            just be a tax journal not approved yet (shown as pending).
    """
    if not eng.read("tax_workpaper"):
        from .build import load_mapping, map_for
        mapping, line = load_mapping(eng), _tax_line(eng)
        ents = sorted({l["entity"] for l in leaves if (map_for(mapping, l["entity"], l["account"]) or {}).get("statement_line") == line
                       and abs(l["amount"]) >= 0.005})
        has_pl = any((map_for(mapping, l["entity"], l["account"]) or {}).get("statement_line", "").startswith("pl.") for l in leaves)
        if has_pl:
            check("tax.workpaper", "Income tax", "Income tax is worked out in the tax workpaper", False,
                  ("Tax expense is in the figures for " + ", ".join(ents) + " but " if ents else "")
                  + "there is no tax workpaper yet. Use the year-end-adjustments skill: `tax set` the rate, accounts and "
                  "add-backs, then `tax compute --propose`. Don't work tax out by hand.", line, status="pending")
        return
    for ent, w in compute(eng, leaves).items():
        d = round(w["tax_expense_now"] - w["expected_expense"], 2)
        ok = abs(d) < 1.0
        check(f"tax.workpaper.{ent}", "Income tax", f"{ent} income tax expense agrees to the tax workpaper", ok,
              f"Tax expense {w['tax_expense_now']:,.2f}, workpaper {w['expected_expense']:,.2f} "
              f"(profit before tax {w['pbt']:,.2f}, taxable {w['taxable']:,.2f} at {w['rate']:.0%}), difference {d:,.2f}"
              + ("" if ok else ". Run `tax compute --propose` to update the tax journal, then get it approved"),
              _tax_line(eng), status="pending" if not ok and journals_pending else None)


def propose(eng: Engagement, who: str) -> dict[str, dict]:
    """Raise or update each entity's current tax journal so tax expense agrees to the workpaper.

    A tax journal not yet approved (raised by ``who``) is amended to the new
    amount. If the earlier ones are approved, a new journal is raised for the
    difference. Nothing is raised when the expense already agrees.

    Args:
        eng: The engagement.
        who: Who is raising it.

    Returns:
        dict[str, dict]: Entity mapped to its workings plus ``journal`` (the
        amount needed) and ``action`` (raised, amended, none or a message).

    Raises:
        SystemExit: If an entity's expense or payable account isn't set.
    """
    from . import journals as J
    res = compute(eng)
    regs = eng.read("adjustments")
    for ent, w in res.items():
        if not (w["expense_account"] and w["payable_account"]):
            raise SystemExit(f"Set {ent}'s accounts first: `tax set --entity {ent} --kind expense_account --item <code>` "
                             "and the same for payable_account.")
        need = round(w["current_tax"] + w["prior_year"] - w["on_expense_account"], 2)
        w["journal"] = need
        open_ = [r for r in regs if r["entity"] == ent and r["journal_type"] == "correcting"
                 and r["reason"].startswith(REASON) and r["status"] in ("draft", "proposed")]
        lines = [(ent, w["expense_account"], need, "Current tax"), (ent, w["payable_account"], -need, "")]
        credit = (f" = {w['gross_tax']:,.2f} less non-refundable credits {w['imputation_used']:,.2f}"
                  if w["imputation_used"] else "")
        reason = (f"{REASON}: taxable income {w['taxable']:,.2f} at {w['rate']:.0%}{credit} = {w['current_tax']:,.2f}"
                  + (f", prior year {w['prior_year']:,.2f}" if w["prior_year"] else ""))
        if open_ and J.same_raiser(who, open_[-1]["raised_by"]):
            jid = open_[-1]["journal_id"]
            cur = sum(num(l["amount"]) for l in eng.read("adjustment_lines")
                      if l["journal_id"] == jid and l["account"] == w["expense_account"])
            need_total = need   # on_expense_account leaves the open journal out, so this is its full amount
            if abs(need_total) < 0.005:
                J.withdraw(eng, jid, who, "tax expense already agrees to the workpaper")
                w["action"] = f"withdrew {jid}"
            elif abs(need_total - cur) < 0.005:
                w["action"] = f"{jid} already right"
            else:
                J.amend(eng, jid, who, lines=[(ent, w["expense_account"], need_total, "Current tax"),
                                              (ent, w["payable_account"], -need_total, "")], reason=reason)
                w["action"] = f"amended {jid}"
        elif open_:
            w["action"] = f"{open_[-1]['journal_id']} was raised by {open_[-1]['raised_by']}; ask them to amend it"
        elif abs(need) < 0.005:
            w["action"] = "none: tax expense already agrees"
        else:
            r = J.add(eng, "correcting", reason, lines, evidence=EVIDENCE, raised_by=who, entity=ent)
            w["action"] = f"raised {r['journal_id']}"
        if w["credit_account"] and w["credit_account"] != w["payable_account"]:
            w["credit_action"] = _transfer_credits(eng, ent, w, who)
    return res


def _transfer_credits(eng: Engagement, ent: str, w: dict, who: str) -> str:
    """Move RWT and other refundable credits from their holding account to the income tax payable account.

    The amount is the workpaper's ``rwt`` rows, limited to what is in the holding account, less any
    transfer already raised.

    Args:
        eng: The engagement.
        ent: Entity code.
        w: The entity's workings from ``compute``.
        who: Who is raising it.

    Returns:
        str: What was done.
    """
    from . import journals as J
    from .build import adjusted_tb
    leaves, _ = adjusted_tb(eng, True)

    def ours(l):
        return l["kind"] == "journal" and l.get("reason", "").startswith(CREDIT_REASON)
    acct = [l for l in leaves if l["entity"] == ent and l["account"] == w["credit_account"]]
    held = round(sum(_local(l) for l in acct if not ours(l)), 2)
    moved = round(-sum(_local(l) for l in acct if ours(l)), 2)
    need = round(min(w["rwt"], max(held, 0.0)) - moved, 2)
    if abs(need) < 0.005:
        return "none: credits already transferred, or none held"
    r = J.add(eng, "correcting", f"{CREDIT_REASON}: {need:,.2f}",
              [(ent, w["payable_account"], need, ""), (ent, w["credit_account"], -need, "")],
              evidence=EVIDENCE, raised_by=who, entity=ent)
    return f"raised {r['journal_id']}"


def workpaper_md(eng: Engagement, res: dict[str, dict]) -> str:
    """Write the tax workpaper as Markdown for the file.

    Args:
        eng: The engagement.
        res: Result of ``compute`` or ``propose``.

    Returns:
        str: Path of ``04_outputs/tax_workpaper.md``.
    """
    p = eng.path("04_outputs", "tax_workpaper.md")
    out = [f"# Income tax workpaper: {eng.profile()['client']}\n"]
    for ent, w in res.items():
        out.append(f"## {ent}\n\n| | $ |\n|---|---:|\n| Profit before income tax | {w['pbt']:,.2f} |")
        for i in w["items"]:
            if i["kind"] in ("addback", "deduction"):
                sign = 1 if i["kind"] == "addback" else -1
                out.append(f"| {'Add' if sign > 0 else 'Less'}: {i['item']} | {sign * num(i['amount']):,.2f} |")
        if w["losses_used"]:
            out.append(f"| Less: tax losses used | {-w['losses_used']:,.2f} |")
        out.append(f"| **Taxable income** | **{w['taxable']:,.2f}** |")
        out.append(f"| Tax at {w['rate']:.0%} | {w['gross_tax']:,.2f} |")
        if w["imputation_used"]:
            out.append(f"| Less: non-refundable credits (imputation) | {-w['imputation_used']:,.2f} |")
        if w["prior_year"]:
            out.append(f"| Prior year under/(over) provision | {w['prior_year']:,.2f} |")
        if w["deferred"]:
            out.append(f"| Deferred tax | {w['deferred']:,.2f} |")
        out.append(f"| **Income tax expense** | **{w['expected_expense']:,.2f}** |")
        out.append(f"| Less: RWT and provisional tax paid | {-w['credits']:,.2f} |")
        out.append(f"| **Terminal tax payable / (refund)** | **{w['terminal_tax']:,.2f}** |\n")
        if w.get("imputation_unused"):
            out.append(f"Non-refundable credits not used: {w['imputation_unused']:,.2f} (a trust carries them "
                       "forward; a company converts them to a loss: tax team to confirm)\n")
        if "credit_action" in w:
            out.append(f"Tax credit transfer journal: {w['credit_action']}\n")
        if w.get("losses_cf"):
            out.append(f"Tax losses carried forward: {w['losses_cf']:,.2f}\n")
        if "action" in w:
            out.append(f"Tax journal: {w['action']}\n")
    p.write_text("\n".join(out) + "\n", encoding="utf-8")
    return str(p)
