"""Build one run: adjusted TB -> statement lines -> totals -> notes -> equity -> cash flow,
recording every figure and every link from a figure to what it is made of."""
from __future__ import annotations

import csv
import json
import re
from collections import defaultdict

from . import journals as J
from .intake import current_docs, diff_versions, journals_now_in_tb
from .store import PLUGIN_ROOT, Engagement, num, slug

TOL = 1.0  # dollars

# Checks that prove the statements are arithmetically whole. No explanation can turn these into "explained".
HARD_CHECKS = ("bs.balances", "eq.re.ties", "eq.ties", "tb.balances.", "tb.missing.", "tb.conflict", "tb.mapped", "journal.balances.",
               "journal.pending", "journal.changed", "cast.totals", "cf.ties", "note.*.ties")


def is_hard(check_id: str) -> bool:
    """Tell whether a check is a hard check that no explanation can clear.

    Hard checks prove the statements are arithmetically whole, such as the
    balance sheet balancing or a note tying to its statement line.

    Args:
        check_id: The check ID.

    Returns:
        bool: True if the check matches an entry in ``HARD_CHECKS``. Entries
        ending in ``.`` match as prefixes and ``note.*.ties`` matches any note.
    """
    for h in HARD_CHECKS:
        if h == "note.*.ties":
            if check_id.startswith("note.") and check_id.endswith(".ties"):
                return True
        elif check_id == h or (h.endswith(".") and check_id.startswith(h)):
            return True
    return False


def explanation_applies(expl: dict | None, detail: str) -> bool:
    """Tell whether a recorded explanation still covers a check.

    An explanation covers the check only while the check's detail (the amounts)
    is exactly what the reviewer saw when they explained it.

    Args:
        expl: The explanations row, or None.
        detail: The check's current detail, without explanation wording.

    Returns:
        bool: True if there is an explanation and its detail matches.
    """
    return bool(expl) and (expl.get("detail") or "") == (detail or "")


def base_detail(detail: str) -> str:
    """Strip any explanation wording from a check's detail.

    Args:
        detail: The check detail as stored.

    Returns:
        str: The detail up to ``. Explained by`` or ``. An explanation by``.
    """
    for marker in (". Explained by ", ". An explanation by "):
        if marker in (detail or ""):
            detail = detail.split(marker)[0]
    return detail or ""


def tb_conflicts(eng: Engagement) -> list[str]:
    """Find ambiguous sets of current TBs.

    Flags two or more current TBs for one entity, and a consolidated (GROUP)
    TB that is current alongside entity TBs.

    Args:
        eng: The engagement.

    Returns:
        list[str]: One message per conflict, saying which TB is used and which
        are ignored. Empty if there are none.
    """
    docs = [d for d in current_docs(eng) if d["doc_type"] == "tb"]
    out = []
    by: dict[str, list] = defaultdict(list)
    for d in docs:
        by[d["entity"]].append(d)
    for ent, ds in sorted(by.items()):
        if len(ds) > 1:
            out.append(f"{len(ds)} current TBs for {ent}: " + ", ".join(f"{d['doc_id']} {d['version']} '{d['family']}'" for d in ds)
                       + f". Only {ds[-1]['doc_id']} is used. Supersede or reject the others")
    if "GROUP" in by and len(by) > 1:
        out.append("A consolidated (GROUP) TB and entity TBs are both current. Only the GROUP TB is used; entity TBs "
                   + ", ".join(d["doc_id"] for e, ds in by.items() if e != "GROUP" for d in ds) + " are ignored")
    return out


def structure(eng: Engagement) -> dict:
    """Load the engagement template's statement structure.

    Args:
        eng: The engagement.

    Returns:
        dict: The parsed ``05_template/structure.json``.

    Raises:
        FileNotFoundError: If the template has no structure file.
    """
    with open(eng.path("05_template", "structure.json"), encoding="utf-8") as f:
        return json.load(f)


def only_if_ids(line: dict) -> list[str]:
    """The figures a line depends on to be shown (``only_if`` is one id or a list of ids, all needed).

    Args:
        line: A template statement line.

    Returns:
        list[str]: Figure IDs, empty if the line is always shown.
    """
    dep = line.get("only_if")
    return [dep] if isinstance(dep, str) else list(dep or [])


def statement_lines(st: dict) -> list[dict]:
    """Flatten the template structure into a list of statement lines.

    Headings (lines without an ``id``) are left out.

    Args:
        st: The template structure.

    Returns:
        list[dict]: Each line's template settings plus a ``statement`` key
        naming the statement it belongs to.
    """
    out = []
    for s in st["statements"]:
        for l in s["lines"]:
            if "id" in l:
                out.append({**l, "statement": s["id"]})
    return out


def py_figures(eng: Engagement) -> dict[str, float]:
    """Load the prior-year figures captured at setup.

    Args:
        eng: The engagement.

    Returns:
        dict[str, float]: Figure ID mapped to its prior-year amount. Empty if
        the file doesn't exist yet.

    Raises:
        ValueError: If an amount can't be parsed.
    """
    p = eng.path("00_prior_year", "py_figures.csv")
    out = {}
    if p.exists():
        with open(p, newline="", encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                if r.get("figure_id"):
                    out[r["figure_id"].strip()] = num(r.get("amount"))
    return out


def adjusted_tb(eng: Engagement, include_proposed: bool = False) -> tuple[list[dict], list[str]]:
    """Build the leaves of the adjusted TB.

    The adjusted TB is the current client TB lines plus the approved journal
    lines. If a consolidated GROUP TB is current it is used on its own;
    otherwise each entity's current TB is used. The client's ledger is never
    changed.

    Args:
        eng: The engagement.
        include_proposed: Also apply journals not yet approved (pro forma only).

    Returns:
        tuple[list[dict], list[str]]: The leaves (TB lines with ``kind="tb"``
        and journal lines with ``kind="journal"``), and messages for entities
        with no current TB.
    """
    prof = eng.profile()
    issues = []
    docs = [d for d in current_docs(eng) if d["doc_type"] == "tb"]
    by_entity = {d["entity"]: d for d in docs}
    tb = eng.read("tb_lines")
    leaves = []
    if "GROUP" in by_entity:
        use = [by_entity["GROUP"]]
    else:
        use = []
        for e in prof["entities"]:
            if e["code"] in by_entity:
                use.append(by_entity[e["code"]])
            else:
                issues.append(f"No current TB for {e['name']} ({e['code']})")
    keys = {(d["doc_id"], d["version"]) for d in use}
    for l in tb:
        if (l["doc_id"], l["version"]) in keys:
            leaves.append({"id": l["line_id"], "kind": "tb", "entity": l["entity"], "account": l["account"],
                           "name": l["account_name"], "amount": num(l["balance"]), "doc": l["doc_id"],
                           "version": l["version"], "ref": l["src_ref"]})
    js, jl = J.approved(eng, include_proposed)
    jmeta = {j["journal_id"]: j for j in js}
    names = {(l["entity"], l["account"]): l["name"] for l in leaves}
    for l in jl:
        j = jmeta[l["journal_id"]]
        leaves.append({"id": f"JL:{l['journal_id']}:{l['line_no']}", "kind": "journal", "entity": l["entity"],
                       "account": l["account"], "name": names.get((l["entity"], l["account"]), l["account"]),
                       "amount": num(l["amount"]), "journal": l["journal_id"], "jtype": j["journal_type"],
                       "reason": j["reason"], "evidence": j["evidence"], "note_category": l["note_category"],
                       "status": j["status"]})
    return leaves, issues


def jl_sets(leaves: list[dict]) -> dict[str, list]:
    """Group journal leaves by journal.

    Args:
        leaves: Adjusted TB leaves.

    Returns:
        dict[str, list]: Journal ID mapped to its journal leaves.
    """
    out: dict[str, list] = defaultdict(list)
    for l in leaves:
        if l["kind"] == "journal":
            out[l["journal"]].append(l)
    return out


def load_mapping(eng: Engagement) -> dict[tuple[str, str], dict]:
    """Load the account mapping.

    Args:
        eng: The engagement.

    Returns:
        dict[tuple[str, str], dict]: ``(entity, account)`` mapped to its
        mapping row. A blank entity is stored as ``"*"`` and applies to every
        entity.
    """
    m = {}
    for r in eng.read("mapping"):
        m[(r["entity"] or "*", r["account"])] = r
    return m


def map_for(mapping, entity, account):
    """Find the mapping for one account, preferring an entity-specific row.

    A presentation or elimination journal line can name a statement line
    (``bs.ap``) instead of an account; such a line maps to itself.

    Args:
        mapping: The mapping from ``load_mapping``.
        entity: Entity code.
        account: Account code, or a statement line ID.

    Returns:
        dict | None: The mapping row, or None if the account isn't mapped.
    """
    m = mapping.get((entity, account)) or mapping.get(("*", account))
    if not m and J.STATEMENT_LINE.fullmatch(account or ""):
        return {"entity": entity, "account": account, "statement_line": account, "note_line": "", "cf_role": ""}
    return m


ENTITY_TYPES = ("company", "ltc", "trust", "partnership", "sole-trader")
# type -> (distributions row, other movements row, cash flow line)
EQUITY_WORDS = {
    "company": ("Dividends", "Other movements", "Dividends paid"),
    "ltc": ("Allocations to owners", "Other movements", "Distributions to owners"),
    "trust": ("Distributions to beneficiaries", "Other movements", "Distributions paid to beneficiaries"),
    "partnership": ("Allocations and distributions to partners", "Contributions and drawings", "Drawings by partners"),
    "sole-trader": ("Drawings", "Contributions and drawings", "Drawings"),
}


def entity_type(prof: dict) -> str:
    """The kind of entity the statements are for: the parent's ``type``, else a reading of its name.

    Args:
        prof: The engagement profile.

    Returns:
        str: One of ``ENTITY_TYPES``.
    """
    ents = prof.get("entities") or []
    e = next((x for x in ents if x.get("code") == prof.get("parent")), ents[0] if ents else {})
    if e.get("type") in ENTITY_TYPES:
        return e["type"]
    name = f" {e.get('name') or prof.get('client', '')} ".lower()
    if re.search(r"\b(limited|ltd)\b", name):
        return "company"
    if "partnership" in name:
        return "partnership"
    if re.search(r"\btrust\b", name):
        return "trust"
    return "company"


def build(eng: Engagement, run: str, include_proposed: bool = False) -> dict:
    """Build one run: figures, links, checks and reconciliations.

    Works through the adjusted TB to statement lines, totals, the balance
    sheet check, the statement of changes in equity, prior-year checks, notes
    and the cash flow. Every figure records the links to what it is made of so
    any number can be traced back to TB lines, journal lines or schedule rows.
    Group-level checks that fail while an entity's TB is still missing are
    shown as pending.

    Args:
        eng: The engagement.
        run: Run tag the rows belong to.
        include_proposed: Apply journals not yet approved too, for a pro forma
            preview. Never saved as a run.

    Returns:
        dict: ``figures``, ``links``, ``checks``, ``recons``, ``notes`` and
        ``leaves`` for the run.
    """
    prof = eng.profile()
    st = structure(eng)
    st["equity_words"] = EQUITY_WORDS[entity_type(prof)]
    lines = statement_lines(st)
    by_id = {l["id"]: l for l in lines}
    py = py_figures(eng)
    mapping = load_mapping(eng)
    leaves, issues = adjusted_tb(eng, include_proposed)
    figures: dict[str, dict] = {}
    links: list[dict] = []
    checks: list[dict] = []
    recons: list[dict] = []

    def fig(fid, label, kind, cy, statement, parent="", pyv=None):
        """Record or replace a figure.

        Args:
            fid: Figure ID.
            label: Label shown in the statements.
            kind: Figure kind, such as ``statement_line`` or ``total``.
            cy: Current-year amount.
            statement: Statement or note the figure belongs to.
            parent: Parent figure ID, if any.
            pyv: Prior-year amount. Defaults to the loaded prior-year figure.
        """
        figures[fid] = {"run": run, "figure_id": fid, "label": label, "kind": kind, "cy": round(cy, 2),
                        "py": round(py.get(fid, 0.0) if pyv is None else pyv, 2), "statement": statement,
                        "parent": parent, "has_py": fid in py or pyv is not None}

    def link(fid, child, kind, amount):
        """Record that a figure is made of (part of) something else.

        Args:
            fid: Parent figure ID.
            child: Child ID: a figure, TB line, journal line, schedule line or recon.
            kind: Child kind, such as ``tb``, ``journal`` or ``figure_neg``.
            amount: Signed amount the child contributes.
        """
        links.append({"run": run, "figure_id": fid, "child_id": child, "child_kind": kind, "amount": round(amount, 2)})

    def check(cid, area, desc, ok, detail="", fid="", status=None, refs=None):
        """Record a check result.

        Args:
            cid: Check ID.
            area: Review page area, such as ``"Trial balance"``.
            desc: Description of what is checked.
            ok: Whether the check passed.
            detail: Amounts or other detail shown to the reviewer.
            fid: Figure ID the check relates to, if any.
            status: Status to use instead of pass or fail, such as ``"pending"``.
            refs: What else the check is about, as typed references (``fig:<id>``, ``note:<id>``,
                ``journal:<id>``, ``doc:<id>``), so the review page lists it under those figures and notes.
        """
        checks.append({"run": run, "check_id": cid, "area": area, "description": desc,
                       "status": status or ("pass" if ok else "fail"), "detail": detail, "figure_id": fid,
                       "refs": "|".join(dict.fromkeys(r for r in (refs or []) if r))})

    # ---- TB level checks
    for msg in issues:
        check(f"tb.missing.{slug(msg)}", "Trial balance", msg, False, status="pending")
    conf = tb_conflicts(eng)
    check("tb.conflict", "Trial balance", "Exactly one current TB per entity", not conf, "; ".join(conf))
    changed = J.tampered(eng)
    if changed:
        check("journal.changed", "Adjustments", "Approved journals are unchanged since approval", False,
              "Left out of this run because their lines were edited after approval: " + ", ".join(changed)
              + ". Reject and raise them again for approval.")
    for ent in sorted({l["entity"] for l in leaves if l["kind"] == "tb"}):
        tot = sum(l["amount"] for l in leaves if l["kind"] == "tb" and l["entity"] == ent)
        check(f"tb.balances.{ent}", "Trial balance", f"{ent} TB debits equal credits", abs(tot) < 0.01,
              f"Out of balance by {tot:,.2f}" if abs(tot) >= 0.01 else "")
    for jid in sorted({l["journal"] for l in leaves if l["kind"] == "journal"}):
        tot = sum(l["amount"] for l in leaves if l.get("journal") == jid)
        check(f"journal.balances.{jid}", "Adjustments", f"{jid} balances", abs(tot) < 0.01)
    pend = J.pending(eng)
    if pend:
        check("journal.pending", "Adjustments", "No journals waiting for approval", False,
              "; ".join(f"{p['journal_id']} ({p['status']})" for p in pend), status="pending",
              refs=[f"journal:{p['journal_id']}" for p in pend])

    # ---- map leaves to statement lines
    per_line: dict[str, list[dict]] = defaultdict(list)
    unmapped = []
    for l in leaves:
        m = map_for(mapping, l["entity"], l["account"])
        if not m or m["statement_line"] not in by_id or "total" in by_id[m["statement_line"]]:
            unmapped.append(l)   # a total line has no leaves of its own, so an account mapped there would vanish
            continue
        l["statement_line"], l["note_line"], l["cf_role"] = m["statement_line"], m.get("note_line", ""), m.get("cf_role", "")
        per_line[m["statement_line"]].append(l)
    # ---- foreign subsidiaries: translate into the presentation currency, difference to the reserve
    from .fx import translate
    for fx_leaf in translate(eng, leaves, check):
        leaves.append(fx_leaf)
        if "bs.fctr" in by_id:
            per_line["bs.fctr"].append(fx_leaf)
        elif abs(fx_leaf["amount"]) >= 0.005:
            unmapped.append(fx_leaf)
    live = [l for l in unmapped if abs(l["amount"]) >= 0.005]
    check("tb.mapped", "Trial balance", "Every account is mapped to a statement line", not live,
          "; ".join(sorted({f"{l['entity']} {l['account']} {l['name']} ({l['amount']:,.2f})" for l in live}))
          + ("" if len(live) == len(unmapped) else
             f" (also {len(unmapped) - len(live)} zero-balance accounts not mapped)"))

    # ---- the same journal twice, or a journal the client has since posted in a revised TB
    sigs: dict[tuple, list] = defaultdict(list)
    for jid, ls in jl_sets(leaves).items():
        sigs[tuple(sorted((l["entity"], l["account"], round(l["amount"], 2)) for l in ls))].append(jid)
    dups = [" and ".join(v) for v in sigs.values() if len(v) > 1]
    check("journal.duplicates", "Adjustments", "No journal is in the register twice", not dups,
          ("Same lines: " + "; ".join(dups)) if dups else "",
          refs=[f"journal:{j}" for v in sigs.values() if len(v) > 1 for j in v])
    twice = []
    for d in [d for d in current_docs(eng) if d["doc_type"] == "tb" and d["version"] != "v1"]:
        prev = f"v{int(d['version'][1:]) - 1}"
        twice += journals_now_in_tb(eng, d["entity"], diff_versions(eng, d["doc_id"], prev, d["version"]))
    check("journal.in_tb", "Adjustments", "No approved journal is already in the client's revised TB", not twice,
          " ".join(twice))

    # ---- journal type: a presentation journal reclassifies, so it can't change profit
    jl_by: dict[str, list] = defaultdict(list)
    for l in leaves:
        if l["kind"] == "journal":
            jl_by[l["journal"]].append(l)
    for jid, ls in sorted(jl_by.items()):
        if ls[0]["jtype"] != "presentation":
            continue
        pl = sum(l["amount"] for l in ls if l.get("statement_line", "").startswith("pl."))
        check(f"journal.type.{jid}", "Adjustments", f"{jid} is a reclassification (doesn't change profit)", abs(pl) < 0.01,
              f"It changes profit by {-pl:,.2f}. A journal that changes profit is a correcting (or client late) journal: "
              "it needs evidence and goes on the client journal report." if abs(pl) >= 0.01 else "")

    # ---- intercompany balances eliminate across the group
    if prof.get("consolidated") or len(prof["entities"]) > 1:
        ic = [l for l in leaves if "intercompany" in l["name"].lower() or "inter-company" in l["name"].lower()]
        tot = round(sum(l["amount"] for l in ic), 2)
        check("consol.intercompany", "Consolidation", "Intercompany accounts net to nil after eliminations",
              abs(tot) < TOL, f"Net {tot:,.2f} across " + ", ".join(sorted({f"{l['entity']} {l['account']}" for l in ic}))
              if ic else "No accounts named intercompany. Check for management fees, recharges and loans between entities.",
              status="pending" if issues else (None if ic else "pending"))

    # ---- statement lines (non-totals), in two passes so 'add' references resolve
    for l in lines:
        if "total" in l:
            continue
        sgn = l.get("sign", 1)
        cy = 0.0
        for leaf in per_line.get(l["id"], []):
            amt = sgn * leaf["amount"]
            cy += amt
            link(l["id"], leaf["id"], leaf["kind"], amt)
        fig(l["id"], l["label"], "statement_line", cy, l["statement"])
    # lines that show the year's movement in another figure (other comprehensive income: the movement in the
    # foreign currency translation reserve)
    for l in lines:
        src = l.get("movement_of")
        if src and "total" not in l and src in figures:
            v = figures[src]["cy"] - py.get(src, 0.0)
            fig(l["id"], l["label"], "statement_line", v, l["statement"])
            link(l["id"], src, "figure", v)
    # totals and adds in statement order (pl before bs so bs.re can add pl.np)
    def resolve_totals():
        """Work out total lines and ``add`` references in statement order.

        Profit and loss comes before the balance sheet so that retained earnings
        can add in profit for the year.
        """
        for l in lines:
            if "total" in l:
                cy = 0.0
                for ref in l["total"]:
                    neg = ref.startswith("-")
                    rid = ref[1:] if neg else ref
                    v = figures[rid]["cy"] * (-1 if neg else 1)
                    cy += v
                    link(l["id"], rid, "figure_neg" if neg else "figure", v)
                fig(l["id"], l["label"], "total", cy, l["statement"])
            for ref in l.get("add", []):
                neg = ref.startswith("-")
                rid = ref[1:] if neg else ref
                if rid not in figures:
                    continue
                v = figures[rid]["cy"] * (-1 if neg else 1)
                figures[l["id"]]["cy"] = round(figures[l["id"]]["cy"] + v, 2)
                link(l["id"], rid, "figure_neg" if neg else "figure", v)
    resolve_totals()

    # ---- primary statement checks
    bal = st.get("balance_check", ["bs.na", "bs.te"])
    a, b = figures[bal[0]]["cy"], figures[bal[1]]["cy"]
    check("bs.balances", "Statements", "Balance sheet balances (net assets = total equity)", abs(a - b) < TOL,
          f"Net assets {a:,.2f}, equity {b:,.2f}, difference {a - b:,.2f}", bal[0])

    # ---- equity: opening retained earnings to PY
    re_line = st.get("retained_earnings", "bs.re")
    opening = sum(-l["amount"] for l in leaves if l.get("cf_role") == "re_opening")
    divs = sum(l["amount"] for l in leaves if l.get("cf_role") == "dividends")
    np_id = st.get("net_profit", "pl.np")
    fig("eq.re.opening", "Retained earnings at beginning of year", "equity", opening, "eq", pyv=py.get("eq.re.opening"))
    for leaf in leaves:
        if leaf.get("cf_role") == "re_opening":
            link("eq.re.opening", leaf["id"], leaf["kind"], -leaf["amount"])
    fig("eq.re.np", "Profit for the year", "equity", figures[np_id]["cy"], "eq", pyv=py.get(np_id, 0.0))
    link("eq.re.np", np_id, "figure", figures[np_id]["cy"])
    fig("eq.re.div", st["equity_words"][0], "equity", -divs, "eq", pyv=py.get("eq.re.div"))
    for leaf in leaves:
        if leaf.get("cf_role") == "dividends":
            link("eq.re.div", leaf["id"], leaf["kind"], -leaf["amount"])
    nci_p = figures.get("pl.np_nci", {}).get("cy", 0.0)
    eq_parts = ["eq.re.opening", "eq.re.np", "eq.re.div"]
    if "pl.np_nci" in figures:
        fig("eq.re.nci", "Profit attributable to non-controlling interests", "equity", -nci_p, "eq",
            pyv=-py.get("pl.np_nci", 0.0))
        link("eq.re.nci", "pl.np_nci", "figure_neg", -nci_p)
        eq_parts.insert(2, "eq.re.nci")
    closing = opening + figures[np_id]["cy"] - nci_p - divs
    fig("eq.re.closing", "Retained earnings at end of year", "equity", closing, "eq", pyv=py.get(re_line))
    for k in eq_parts:
        link("eq.re.closing", k, "figure", figures[k]["cy"])
    check("eq.re.ties", "Statements", "Retained earnings in equity statement = balance sheet",
          abs(closing - figures[re_line]["cy"]) < TOL, f"{closing:,.2f} vs {figures[re_line]['cy']:,.2f}", re_line)
    if re_line in py:
        d = opening - py[re_line]
        check("py.re.opening", "Prior year", "Opening retained earnings = PY closing retained earnings",
                    abs(d) < TOL, f"Opening {opening:,.2f}, PY closing {py[re_line]:,.2f}, difference {d:,.2f}",
                    "eq.re.opening")
    else:
        check("py.re.opening", "Prior year", "Opening retained earnings = PY closing retained earnings", False,
              "PY figures not loaded yet", "eq.re.opening", status="pending")

    # ---- full statement of changes in equity: one column per equity line
    build_equity_matrix(st, lines, figures, leaves, py, fig, link, check)

    # ---- comparatives present
    def shown(l):
        # a line shown only when other figures have a balance
        return all(abs(figures.get(dep, {}).get("cy", 0) or 0) >= 0.5 or abs(py.get(dep, 0.0)) >= 0.5
                   for dep in only_if_ids(l))
    missing_py = [l["id"] for l in lines if l["id"] not in py and (figures[l["id"]]["cy"] or 0) != 0 and shown(l)
                  and not l.get("py_optional")]
    if py:
        check("py.comparatives", "Prior year", "Every statement line with a balance has a comparative",
              not missing_py, ", ".join(missing_py), refs=[f"fig:{x}" for x in missing_py])
    else:
        check("py.comparatives", "Prior year", "Prior year comparatives loaded", False,
              "No PY figures yet. Run the engagement-setup skill on last year's statements.", status="pending")

    # ---- income tax agrees to the tax workpaper
    from .tax import tax_checks
    tax_checks(eng, leaves, check, bool(J.pending(eng)) and not include_proposed)
    from .consol import nci_checks
    nci_checks(eng, leaves, check, pending=bool(live) or bool(issues))
    # ---- debtors a received document says are in liquidation: prompt a write-off
    from .baddebts import checks as bad_debt_checks
    bad_debt_checks(eng, check)

    # ---- notes
    notes = build_notes(eng, run, figures, per_line, by_id, py, fig, link, check, recons)

    # ---- cash flow
    build_cash_flow(st, lines, figures, leaves, py, fig, link, check, eng.profile(), eng)

    if issues:  # group-level checks can't pass until every entity's TB is in
        for c in checks:
            if c["check_id"] in ("py.re.opening", "cf.ties", "eq.re.ties") and c["status"] == "fail":
                c["status"], c["detail"] = "pending", c["detail"] + " (not every entity's TB is in yet)"
    return {"figures": list(figures.values()), "links": links, "checks": checks, "recons": recons,
            "notes": notes, "leaves": leaves}


def applicable_notes(eng: Engagement, figures: dict, py: dict) -> list[dict]:
    """Choose which catalogue notes go into the statements.

    Include rules: ``always``; ``if_balance`` (a balance on the note's
    statement lines this year or last year; the default); ``if_py`` (the note
    had prior-year lines); ``include``; and ``exclude``.

    Args:
        eng: The engagement.
        figures: Figures keyed by figure ID.
        py: Prior-year amounts keyed by figure ID.

    Returns:
        list[dict]: The disclosure rows to include, in catalogue order.
    """
    out = []
    for n in eng.read("disclosures"):
        rule = (n.get("include_rule") or "if_balance").strip()
        sl = n.get("statement_line", "")
        bal = sum(figures.get(x, {}).get("cy", 0) for x in sl.split("|")) if sl else 0
        pyb = sum(py.get(x, 0) for x in sl.split("|")) if sl else 0
        has_py = any(k.startswith(f"note.{n['note_id']}.") for k in py)
        inc = (rule == "always" or (rule == "if_balance" and (abs(bal) > 0.005 or abs(pyb) > 0.005))
               or (rule == "if_py" and has_py) or rule == "include")
        if rule == "exclude":
            inc = False
        if inc:
            out.append(n)
    return out


def client_label(label: str, fallback: str = "Other") -> str:
    """Turn a journal's note category or an account name into wording fit for the statements.

    "Customer deposits reclassified to contract liabilities" becomes "Customer deposits". Engine ids such as
    ``bs.borrowings_c``, and labels that only say what was done, become the fallback.

    Args:
        label: The raw label.
        fallback: Used when nothing client-facing is left.

    Returns:
        str: The label to print.
    """
    t = re.sub(r"\s*\b(re-?)?classified\b.*$", "", str(label or ""), flags=re.I).strip(" ,:-")
    if not t or re.fullmatch(r"(bs|pl|cf|eq|note)\.[A-Za-z0-9_.]+", t):
        return fallback
    return t


def build_notes(eng, run, figures, per_line, by_id, py, fig, link, check, recons):
    """Build each applicable note's lines and reconcile it.

    Narrative-only notes check that a supporting document is held. Notes with
    a schedule are built from the schedule rows and reconciled per entity to
    the client TB, with any unexplained difference shown on its own line so the
    note still adds up. Notes without a schedule are built from the TB
    accounts. Journals and direct note-line mappings add their own lines, and
    prior-year-only categories are kept so comparatives show. Each note total
    is checked against its statement lines.

    Args:
        eng: The engagement.
        run: Run tag.
        figures: Figures built so far, keyed by figure ID.
        per_line: Leaves grouped by statement line.
        by_id: Statement lines keyed by ID.
        py: Prior-year amounts keyed by figure ID.
        fig: The figure recorder from ``build``.
        link: The link recorder from ``build``.
        check: The check recorder from ``build``.
        recons: List that reconciliation rows are appended to.

    Returns:
        list[dict]: The notes that were included.
    """
    docs = current_docs(eng)
    sched_lines = eng.read("schedule_lines")
    explanations = {e["check_id"]: e for e in eng.read("explanations")}
    notes = applicable_notes(eng, figures, py)
    with open(PLUGIN_ROOT / "catalogue" / "disclosures.csv", newline="", encoding="utf-8-sig") as f:
        needed = {r["schedule_type"]: r["title"] for r in csv.DictReader(f) if r["schedule_type"] and r["statement_line"]}
    claimed = {r["schedule_type"] for r in eng.read("disclosures")
               if r.get("statement_line") and r.get("include_rule") != "exclude"}
    for d in docs:
        t = d["schedule_type"]
        if d["doc_type"] == "schedule" and t in needed and t not in claimed:
            check(f"recon.unused.{t}", "Reconciliations", f"{needed[t]}: the schedule received is reconciled", False,
                  f"{d['doc_id']} {d['version']} is current but no note uses schedule type {t}, so it is never agreed "
                  "to the TB. Put the schedule type and its columns back on the note (`note-add`).")
    for n in notes:
        nid, sl, stype = n["note_id"], n.get("statement_line", ""), n.get("schedule_type", "")
        if not sl:
            # narrative-only note (e.g. contingent liabilities): evidence from documents
            ev = [d for d in docs if stype in (d["schedule_type"] or "").split("|")] if stype else []
            check(f"note.{nid}.evidence", "Notes", f"{n['title']}: supporting document held",
                  bool(ev) or not stype, "" if ev else f"No current document of type {stype}", "",
                  status=None if ev or not stype else "pending",
                  refs=[f"note:{nid}"] + [f"doc:{d['doc_id']}" for d in ev])
            continue
        sls = [x for x in sl.split("|") if x in by_id]
        if not sls:
            check(f"note.{nid}.line", "Notes", f"{n['title']}: statement line exists", False,
                  f"Catalogue points at '{sl}', which is not in the template", "", refs=[f"note:{nid}"])
            continue
        sl = sls[0]
        nrefs = [f"note:{nid}"] + [f"fig:{x}" for x in sls]
        signs = {x: by_id[x].get("sign", 1) for x in sls}
        lv = [l for x in sls for l in per_line.get(x, [])]
        sgn_of = lambda l: signs[l["statement_line"]]
        direct = [l for l in lv if l.get("note_line")]
        covered = [l for l in lv if not l.get("note_line")]
        sdocs = [d for d in docs if stype and d["schedule_type"] == stype and d["doc_type"] == "schedule"]
        cats: dict[str, dict] = {}
        order = []

        def cat_fig(label):
            """Get or create the figure for one category line of the current note.

            Args:
                label: Category label.

            Returns:
                str: The figure ID, ``note.<note_id>.<slug of label>``.
            """
            fid = f"note.{nid}.{slug(label).lower()}"
            if fid not in cats:
                cats[fid] = {"label": label, "cy": 0.0}
                order.append(fid)
            return fid

        closed_js: dict[str, set] = {}
        nets_all: dict[str, dict] = {}
        if stype and sdocs:
            keys = {(d["doc_id"], d["version"]) for d in sdocs}
            rows = [s for s in sched_lines if (s["doc_id"], s["version"]) in keys]
            for s in rows:
                fid = cat_fig(s["category"])
                a = num(s["amount"])
                cats[fid]["cy"] += a
                link(fid, s["line_id"], "schedule", a)
            # reconcile schedule to client TB, per entity
            ents = sorted({d["entity"] for d in sdocs} | {l["entity"] for l in covered if l["kind"] == "tb"})
            for ent in ents:
                tbv = sum(sgn_of(l) * l["amount"] for l in covered if l["kind"] == "tb" and l["entity"] == ent)
                sv = sum(num(s["amount"]) for s in rows if s["entity"] == ent)
                d = round(tbv - sv, 2)
                # approved journals that between them close the whole gap: the schedule already shows their effect,
                # so they need no reconciling line and are not shown a second time in the note
                nets: dict[str, float] = defaultdict(float)
                for l in covered:
                    if l["kind"] == "journal" and l["entity"] == ent and l.get("jtype") != "presentation":
                        nets[l["journal"]] += sgn_of(l) * l["amount"]
                nets_all[ent] = dict(nets)
                closers = _closing_journals(d, nets) if abs(d) > TOL else set()
                if closers:
                    closed_js.setdefault(ent, set()).update(closers)
                ds = [x for x in sdocs if x["entity"] == ent]
                cid = f"recon.{nid}.{ent}"
                base = f"TB {tbv:,.2f}, schedule {sv:,.2f}, difference {d:,.2f}"
                if closers:
                    base += (f"; explained by approved journals {', '.join(sorted(closers))} "
                             f"({sum(nets[j] for j in closers):,.2f}), so the schedule agrees to the adjusted TB")
                ex = explanations.get(cid)
                ok_ex = explanation_applies(ex, base)
                status = "pass" if abs(d) <= TOL or closers else ("explained" if ok_ex else "fail")
                if not ds and abs(tbv) > 0.005:
                    status = "pending"
                recons.append({"run": run, "recon_id": cid, "note_id": nid, "entity": ent, "schedule_type": stype,
                               "doc_ref": ", ".join(f"{x['doc_id']} {x['version']}" for x in ds),
                               "tb_balance": round(tbv, 2), "schedule_total": round(sv, 2), "difference": d,
                               "status": status, "explanation": ex["explanation"] if ok_ex else ""})
                check(cid, "Reconciliations", f"{n['title']}: {ent} schedule agrees to TB", status == "pass",
                      base + (f". Explained by {ex['by']}: {ex['explanation']}" if ok_ex and status == "explained" else "")
                      + (f". An explanation by {ex['by']} on {ex['on']} was for different amounts ({ex.get('detail') or 'none recorded'}), "
                         "so it no longer applies" if ex and not ok_ex and status == "fail" else ""),
                      sl, status=status if status in ("explained", "pending") else None,
                      refs=nrefs + [f"doc:{x['doc_id']}" for x in ds])
            # client TB lines for accounts with no schedule (e.g. an entity whose schedule is missing)
            covered_ents = {d["entity"] for d in sdocs}
            for l in covered:
                if l["kind"] == "tb" and l["entity"] not in covered_ents:
                    fid = cat_fig(f"{l['name']} (TB, schedule pending)")
                    cats[fid]["cy"] += sgn_of(l) * l["amount"]
                    link(fid, l["id"], "tb", sgn_of(l) * l["amount"])
            # unexplained reconciling differences go to a visible line so the note still adds up
            for r in [r for r in recons if r["note_id"] == nid and r["run"] == run]:
                if abs(r["difference"]) > 0.005 and r["entity"] in covered_ents:
                    resid = r["difference"] + sum(nets_all.get(r["entity"], {}).get(j, 0.0) for j in closed_js.get(r["entity"], ()))
                    if abs(resid) <= TOL:
                        continue
                    fid = cat_fig(f"Unreconciled difference ({r['entity']})")
                    cats[fid]["cy"] += resid
                    link(fid, r["recon_id"], "recon", r["difference"])
        else:
            if stype:
                check(f"recon.{nid}.schedule", "Reconciliations", f"{n['title']}: supporting schedule received",
                      False, f"No current {stype} yet; note built from TB accounts", sl, status="pending", refs=nrefs)
            for l in covered:
                if l["kind"] == "tb":
                    fid = cat_fig(l["name"])
                    cats[fid]["cy"] += sgn_of(l) * l["amount"]
                    link(fid, l["id"], "tb", sgn_of(l) * l["amount"])
        # journals on covered accounts
        reclass_figs: set[str] = set()
        for l in covered:
            if l["kind"] == "journal" and l["journal"] in closed_js.get(l["entity"], ()):
                link(f"recon.{nid}.{l['entity']}", l["id"], "journal", sgn_of(l) * l["amount"])
            elif l["kind"] == "journal":
                # the journal's category, else the account's name, else the statement line: never an engine id
                own = l.get("name") if l.get("name") != l.get("account") else ""
                fid = cat_fig(client_label(l.get("note_category") or own, by_id[l["statement_line"]]["label"]))
                if l.get("jtype") == "presentation":
                    reclass_figs.add(fid)
                cats[fid]["cy"] += sgn_of(l) * l["amount"]
                link(fid, l["id"], "journal", sgn_of(l) * l["amount"])
        # direct note lines from mapping
        for l in direct:
            fid = cat_fig(l["note_line"])
            cats[fid]["cy"] += sgn_of(l) * l["amount"]
            link(fid, l["id"], l["kind"], sgn_of(l) * l["amount"])
        # PY-only categories keep their row so comparatives show
        for k in py:
            if (k.startswith(f"note.{nid}.") and k != f"note.{nid}.total" and k not in cats
                    and not k.startswith(f"note.{nid}.mv.")):
                cats[k] = {"label": k.split(".", 2)[2].replace("_", " ").capitalize(), "cy": 0.0}
                order.append(k)
        # reclassifications that cancel within the note (current and non-current in one note) are not shown
        order = [f for f in order if f not in reclass_figs or abs(cats[f]["cy"]) >= 0.005 or abs(py.get(f, 0.0)) >= 0.005]
        total = 0.0
        for fid in order:
            fig(fid, cats[fid]["label"], "note_line", cats[fid]["cy"], f"note.{nid}", parent=f"note.{nid}.total")
            total += cats[fid]["cy"]
            link(f"note.{nid}.total", fid, "figure", cats[fid]["cy"])
        fig(f"note.{nid}.total", "Total", "note_total", total, f"note.{nid}", parent=sl)
        stmt_total = sum(figures[x]["cy"] for x in sls)
        for x in sls:
            link(x, f"note.{nid}.total", "note", figures[x]["cy"])
        py_stmt = sum(py.get(x, 0.0) for x in sls)
        py_note = py.get(f"note.{nid}.total")
        if py_note is None:
            py_note = sum(v for k, v in py.items() if k.startswith(f"note.{nid}.") and k != f"note.{nid}.total"
                          and not k.startswith(f"note.{nid}.mv."))
        if py and (abs(py_stmt) >= TOL or abs(py_note) >= TOL):
            missing = not any(k.startswith(f"note.{nid}.") for k in py)
            check(f"py.note.{nid}", "Prior year", f"{n['title']}: note comparatives agree to the statement",
                  abs(py_note - py_stmt) < TOL,
                  ("No prior year lines loaded for this note, so its comparative column would print as nil"
                   if missing else f"PY note {py_note:,.2f}, PY statement {py_stmt:,.2f}"),
                  sl, status="pending" if missing else None, refs=nrefs)
        d = total - stmt_total
        check(f"note.{nid}.ties", "Notes", f"{n['title']}: note total = statement line" + ("s" if len(sls) > 1 else ""),
              abs(d) < TOL, f"Note {total:,.2f}, statement {stmt_total:,.2f}", sl, refs=nrefs)
        if movement_rows(eng, n):
            build_movement(n, sls, total, by_id, figures, py, fig, link, check)
    return notes


MOVEMENT_LABELS = {"opening": "Carrying amount at beginning of year", "additions": "Additions less disposals",
                   "depreciation": "Depreciation", "closing": "Carrying amount at end of year"}


def movement_rows(eng: Engagement, note: dict) -> list[str]:
    """The movement rows a note presents under its carrying amounts (``movement_cols`` in the catalogue).

    An engagement whose disclosure table was copied before the column existed falls back to the firm
    catalogue's setting for the same note.

    Args:
        eng: The engagement.
        note: The note's disclosures row.

    Returns:
        list[str]: Row names such as ``opening``, ``additions``, ``disposals`` and ``depreciation``; empty
        when the note has no movement table.
    """
    val = note.get("movement_cols")
    if val is None:
        with open(PLUGIN_ROOT / "catalogue" / "disclosures.csv", newline="", encoding="utf-8-sig") as f:
            val = next((r.get("movement_cols") or "" for r in csv.DictReader(f) if r["note_id"] == note["note_id"]), "")
    return [x.strip() for x in (val or "").split("|") if x.strip()]


def build_movement(n, sls, total, by_id, figures, py, fig, link, check):
    """Add the movement in carrying amount to a note (opening, additions less disposals, depreciation, closing).

    Opening is last year's note total. Depreciation is the profit or loss lines whose ``cf_asset`` is one of
    the note's statement lines, linked to them, so the depreciation line on the statement of financial
    performance ties to a figure in the note. The register gives closing carrying amounts only, so additions
    less disposals is what is left; anything other than nil is pending until the register's additions and
    disposals confirm it (or a reviewer explains it). Nothing is added without a prior year carrying amount
    (the note total, else the note's statement lines).

    Args:
        n: The note's disclosures row.
        sls: The note's statement lines.
        total: The note total this year.
        by_id: Statement lines keyed by ID.
        figures: Figures built so far.
        py: Prior year amounts keyed by figure ID.
        fig: The figure recorder from ``build``.
        link: The link recorder from ``build``.
        check: The check recorder from ``build``.
    """
    nid = n["note_id"]
    opening = py.get(f"note.{nid}.total")
    if opening is None and any(x in py for x in sls):
        opening = sum(py.get(x, 0.0) for x in sls)   # last year's carrying amount on the statement
    if opening is None:
        return
    pre = f"note.{nid}.mv."
    dep_lines = [l["id"] for l in by_id.values()
                 if l.get("cf_asset") in sls and l["id"] in figures and l["statement"] == "pl" and "total" not in l]
    dep = sum(figures[x]["cy"] for x in dep_lines)
    other = round(total - opening - dep, 2)
    fig(pre + "opening", MOVEMENT_LABELS["opening"], "note_movement", opening, f"note.{nid}", pre + "closing", pyv=0.0)
    fig(pre + "additions", MOVEMENT_LABELS["additions"], "note_movement", other, f"note.{nid}", pre + "closing", pyv=0.0)
    fig(pre + "depreciation", MOVEMENT_LABELS["depreciation"], "note_movement", dep, f"note.{nid}", pre + "closing", pyv=0.0)
    fig(pre + "closing", MOVEMENT_LABELS["closing"], "note_movement_total", total, f"note.{nid}", f"note.{nid}.total", pyv=0.0)
    for x in dep_lines:
        link(pre + "depreciation", x, "figure", figures[x]["cy"])
    for r in ("opening", "additions", "depreciation"):
        link(pre + "closing", pre + r, "figure", figures[pre + r]["cy"])
    refs = [f"note:{nid}", f"fig:{pre}additions"] + [f"fig:{x}" for x in sls + dep_lines]
    check(f"note.{nid}.movement.additions", "Notes", f"{n['title']}: additions and disposals agree to the register",
          abs(other) < TOL,
          (f"Opening {opening:,.2f} less depreciation {-dep:,.2f} is the closing {total:,.2f}: no additions or disposals"
           if abs(other) < TOL else
           f"Opening {opening:,.2f}, depreciation {dep:,.2f}, closing {total:,.2f}: additions less disposals of "
           f"{other:,.2f} is derived. Agree it to the register's additions and disposals for the year"),
          pre + "additions", status=None if abs(other) < TOL else "pending", refs=refs)


def _lc(label: str) -> str:
    """Lower-case a label for use mid-sentence, keeping acronyms like GST.

    Args:
        label: The label.

    Returns:
        str: The label with every word lower-cased except all-capital words.
    """
    return " ".join(w if (len(w) > 1 and w.isupper()) else w.lower() for w in label.split())


def _closing_journals(diff: float, nets: dict) -> set:
    """Find journals whose net effect on a note's accounts closes a reconciling difference.

    There is no limit on how many it takes (a fixed asset note is often closed by six or more). All of
    them are tried first, then the smallest set that closes the gap.

    Args:
        diff: Client TB less schedule, for one entity.
        nets: Net effect of each approved non-presentation journal on the note's accounts, by journal ID.

    Returns:
        set: Journal IDs whose nets add to ``-diff`` (within tolerance), or an empty set.
    """
    ids = [j for j, v in nets.items() if abs(v) > TOL]
    if not ids:
        return set()
    if abs(diff + sum(nets[j] for j in ids)) <= TOL:
        return set(ids)
    reach: dict[int, tuple] = {0: ()}   # sum in cents -> fewest journals reaching it
    for j in ids:
        v = round(nets[j] * 100)
        for total, combo in list(reach.items()):
            t = total + v
            if t not in reach or len(reach[t]) > len(combo) + 1:
                reach[t] = combo + (j,)
        if len(reach) > 100_000:
            break
    want, slack = -diff * 100, TOL * 100
    hits = [c for t, c in reach.items() if c and abs(t - want) <= slack]
    return set(min(hits, key=len)) if hits else set()


def cash_flow_omitted(prof: dict, py_ids) -> bool:
    """Whether the statement of cash flows is left out of this engagement's statements.

    The profile's ``cash_flow`` is ``include`` (the default), ``omit`` or ``auto``. ``auto`` leaves the
    statement out when prior year figures are loaded and last year's set had no cash flow lines.

    Args:
        prof: The engagement profile.
        py_ids: Figure IDs that have prior year amounts.

    Returns:
        bool: True if no cash flow statement should be built or printed.
    """
    mode = (prof.get("cash_flow") or "include").lower()
    if mode in ("omit", "include"):
        return mode == "omit"
    ids = list(py_ids)
    return bool(ids) and not any(str(k).startswith("cf.") for k in ids)


EQ_ROWS = (("opening", "Balance at beginning of year"), ("profit", "Profit for the year"),
           ("oci", "Other comprehensive income"), ("tci", "Total comprehensive income for the year"),
           ("div", "Dividends"), ("sbp", "Share-based payments"), ("issued", "Shares issued"),
           ("other", "Other movements"), ("closing", "Balance at end of year"))
EQ_MOVES = ("profit", "oci", "div", "sbp", "issued", "other")


def equity_columns(st: dict, by_id: dict) -> tuple[list[str], list[str]]:
    """Work out the columns of the statement of changes in equity from the template.

    Args:
        st: The template structure.
        by_id: Statement lines keyed by ID.

    Returns:
        tuple[list[str], list[str]]: Every equity line in total equity (in template order), and the lines
        that make up equity attributable to owners (all but the non-controlling interest).
    """
    def leaves_of(fid, seen=()):
        l = by_id.get(fid)
        if not l or fid in seen:
            return []
        if "total" not in l:
            return [fid]
        out = []
        for ref in l["total"]:
            out += leaves_of(ref.lstrip("-"), seen + (fid,))
        return out
    te = st.get("balance_check", ["bs.na", "bs.te"])[1]
    cols = leaves_of(te)
    owners = leaves_of("bs.te_owners") if "bs.te_owners" in by_id else [c for c in cols if by_id[c].get("cf") != "nci"]
    return cols, owners


def eq_key(line_id: str, re_line: str) -> str:
    """The column key for an equity line in ``eq.<key>.<row>`` figure ids (``re`` for retained earnings)."""
    return "re" if line_id == re_line else line_id.split(".", 1)[-1]


def eq_move_row(line: dict) -> str:
    """The statement of changes in equity row an equity line's movement goes in (not retained earnings or NCI).

    Args:
        line: The template line.

    Returns:
        str: ``oci`` (translation reserve), ``sbp``, ``issued`` (share capital) or ``other``.
    """
    label = line["label"].lower()
    if line.get("cf") == "fx" or line["id"] == "bs.fctr":
        return "oci"
    if line["id"] == "bs.sbp_reserve" or "share-based" in label or "share based" in label:
        return "sbp"
    if line["id"] == "bs.share_capital" or "share capital" in label:
        return "issued"
    return "other"


def build_equity_matrix(st, lines, figures, leaves, py, fig, link, check):
    """Build the full statement of changes in equity: a column per equity line, then owners and total.

    Rows are opening balance, profit, other comprehensive income, total comprehensive income, dividends,
    share-based payments, shares issued, other movements and closing balance. Each column's closing balance
    is the balance sheet figure and its opening balance last year's figure. Retained earnings uses the
    retained earnings workings (``eq.re.*``). The movement in the translation reserve is other comprehensive
    income. Non-controlling interests take their share of profit and the dividends paid to them (journal
    lines on the NCI line whose reason or name mentions a dividend); anything left is shown as other
    movements and checked. Prior year cells come from ``eq.<column>.<row>`` prior year figures.

    Figures are ``eq.<column>.<row>``, where the column is the line id without ``bs.`` (``re`` for retained
    earnings), plus ``owners`` and ``total``.

    Args:
        st: The template structure.
        lines: Statement lines from ``statement_lines``.
        figures: Figures built so far, keyed by figure ID.
        leaves: Mapped adjusted TB leaves.
        py: Prior-year amounts keyed by figure ID.
        fig: The figure recorder from ``build``.
        link: The link recorder from ``build``.
        check: The check recorder from ``build``.
    """
    by_id = {l["id"]: l for l in lines}
    words = st.get("equity_words", EQUITY_WORDS["company"])
    row_names = [(r, words[0] if r == "div" else words[1] if r == "other" else label) for r, label in EQ_ROWS]
    cols, owners = equity_columns(st, by_id)
    re_line = st.get("retained_earnings", "bs.re")
    if not cols:
        return
    np_id = st.get("net_profit", "pl.np")
    np_v = figures.get(np_id, {}).get("cy", 0.0)
    nci_p = figures.get("pl.np_nci", {}).get("cy", 0.0)
    cells: dict[str, dict[str, tuple[float, float]]] = {}
    py_loaded = any(k.startswith("eq.") and k.endswith(".opening") and k != "eq.re.opening" for k in py)
    for c in cols:
        key = eq_key(c, re_line)
        l = by_id[c]
        close = figures[c]["cy"]
        row = {r: 0.0 for r, _ in EQ_ROWS}
        if c == re_line:
            row["opening"] = figures.get("eq.re.opening", {}).get("cy", 0.0)
            row["profit"] = np_v - nci_p
            row["div"] = figures.get("eq.re.div", {}).get("cy", 0.0)
            row["other"] = close - row["opening"] - row["profit"] - row["div"]   # nil while eq.re.ties passes
        else:
            row["opening"] = py.get(c, 0.0)
            mv = close - row["opening"]
            if l.get("cf") == "nci":
                row["profit"] = nci_p
                row["div"] = round(sum(-x["amount"] for x in leaves if x.get("statement_line") == c
                                       and "dividend" in f"{x.get('reason', '')} {x.get('name', '')}".lower()), 2)
                row["other"] = mv - nci_p - row["div"]
            else:
                row[eq_move_row(l)] = mv
        row["closing"] = close
        row["tci"] = row["profit"] + row["oci"]
        pyrow = {}
        for r, _ in EQ_ROWS:
            if r == "closing":
                pyrow[r] = py.get(c, 0.0)
            elif c == re_line and r in ("opening", "div"):
                pyrow[r] = py.get(f"eq.re.{r}", 0.0)
            else:
                pyrow[r] = py.get(f"eq.{key}.{r}", 0.0)
        # last year's profit and other comprehensive income come from last year's statement when not loaded here
        if f"eq.{key}.profit" not in py:
            if c == re_line:
                pyrow["profit"] = py.get(np_id, 0.0) - py.get("pl.np_nci", 0.0)
            elif l.get("cf") == "nci":
                pyrow["profit"] = py.get("pl.np_nci", 0.0)
        if f"eq.{key}.oci" not in py and c != re_line and l.get("cf") != "nci" and eq_move_row(l) == "oci":
            pyrow["oci"] = py.get("pl.oci_fx", 0.0)
        pyrow["tci"] = pyrow["profit"] + pyrow["oci"]
        cells[key] = {r: (row[r], pyrow[r]) for r, _ in EQ_ROWS}
        for r, label in row_names:
            if c == re_line and r in ("opening", "div", "closing"):
                continue   # the retained earnings workings already record these
            cy, pyv = cells[key][r]
            fig(f"eq.{key}.{r}", label, "equity_total" if r in ("tci", "closing") else "equity", cy, "eq",
                pyv=pyv if py_loaded else None)
        k = f"eq.{key}"
        link(f"{k}.tci", f"{k}.profit", "figure", cells[key]["profit"][0])
        link(f"{k}.tci", f"{k}.oci", "figure", cells[key]["oci"][0])
        if c == re_line:
            link("eq.re.profit", np_id, "figure", np_v)
            if nci_p:
                link("eq.re.profit", "pl.np_nci", "figure_neg", -nci_p)
        else:
            for r in ("opening",) + EQ_MOVES:
                link(f"{k}.closing", f"{k}.{r}", "figure", cells[key][r][0])
            if l.get("cf") == "nci":
                link(f"{k}.profit", "pl.np_nci", "figure", nci_p)
            if row["oci"]:
                link(f"{k}.oci", c, "figure", row["oci"])
    for key in ("owners", "total"):
        if key == "owners":
            members = [eq_key(c, re_line) for c in owners]
        else:
            members = ["owners"] + [eq_key(c, re_line) for c in cols if c not in owners]
        for r, label in row_names:
            cy = sum(cells[m][r][0] for m in members)
            pyv = sum(cells[m][r][1] for m in members)
            fig(f"eq.{key}.{r}", label, "equity_total", cy, "eq", pyv=pyv if py_loaded else None)
            for m in members:
                link(f"eq.{key}.{r}", f"eq.{m}.{r}", "figure", cells[m][r][0])
        cells[key] = {r: (figures[f"eq.{key}.{r}"]["cy"], figures[f"eq.{key}.{r}"]["py"]) for r, _ in EQ_ROWS}
    te = st.get("balance_check", ["bs.na", "bs.te"])[1]
    tot = figures["eq.total.closing"]["cy"]
    check("eq.ties", "Statements", "Statement of changes in equity closing total = total equity",
          abs(tot - figures[te]["cy"]) < TOL, f"{tot:,.2f} vs {figures[te]['cy']:,.2f}", te)
    for c in cols:
        if by_id[c].get("cf") == "nci":
            key = eq_key(c, re_line)
            other = cells[key]["other"][0]
            check(f"eq.{key}.other", "Statements",
                  "Non-controlling interests move only by their share of profit and dividends paid to them", abs(other) < TOL,
                  "" if abs(other) < TOL else
                  f"{other:,.2f} of the NCI movement is not its share of profit or dividends paid to it (an acquisition or "
                  "disposal, NCI share of other comprehensive income, opening NCI that doesn't agree to last year, or a "
                  "dividend journal whose reason doesn't say dividend). Find the cause, or have a reviewer explain it.", c)
    if py_loaded:
        for c in cols:
            key = eq_key(c, re_line)
            d = round(sum(cells[key][r][1] for r in ("opening",) + EQ_MOVES) - cells[key]["closing"][1], 2)
            check(f"py.eq.{key}", "Prior year", f"Last year's changes in equity add up ({by_id[c]['label']})", abs(d) < TOL,
                  "" if abs(d) < TOL else f"PY opening plus movements is {d:,.2f} away from PY closing", f"eq.{key}.closing")
    elif py and any(abs(py.get(c, 0.0)) >= 0.5 for c in cols if c != re_line):
        check("py.eq", "Prior year", "Last year's statement of changes in equity loaded", False,
              "Only last year's closing balances are loaded, so the comparative year of the statement of changes in "
              "equity can't be shown. Load the eq.<column>.<row> prior year figures listed by py-template from last "
              "year's signed statement.", "eq.total.closing", status="pending")


DEP_ROLES = {"dep_rou": "lease_asset", "dep_intangibles": "intangibles", "dep_ppe": "ppe"}


def dep_kind(leaf: dict) -> str:
    """Say which asset a depreciation or amortisation leaf belongs to, from its cash flow role or its wording.

    Args:
        leaf: A mapped adjusted TB leaf on a non-cash profit or loss line.

    Returns:
        str: ``lease_asset``, ``intangibles`` or ``ppe``.
    """
    role = leaf.get("cf_role") or ""
    if role in DEP_ROLES:
        return DEP_ROLES[role]
    txt = " " + " ".join(str(leaf.get(k) or "") for k in ("name", "reason", "note_category")).lower() + " "
    if any(w in txt for w in ("right of use", "right-of-use", " rou ", " rou_", "lease")):
        return "lease_asset"
    if any(w in txt for w in ("amortis", "amortiz", "intangible", "software", "customer relationship", "brand")):
        return "intangibles"
    return "ppe"


def build_cash_flow(st, lines, figures, leaves, py, fig, link, check, prof=None, eng=None):
    """Build the cash flow statement by the indirect method.

    Starts from profit for the year, adds back non-cash items, then turns each balance sheet movement into an
    operating, investing or financing line, by each line's ``cf`` setting in the template:

    - ``operating``, ``investing``, ``financing``: the movement. Lines with the same ``cf_group`` (current and
      non-current borrowings, deferred tax asset and liability) are shown as one line.
    - ``lease_asset`` (right-of-use assets): non-cash. Depreciation is added back; new leases and
      remeasurements are not cash, so they are taken out of the lease liability movement.
    - ``lease_liability``: one financing line, principal elements of lease payments (lease interest stays in
      profit, as finance costs).
    - ``fv`` (derivatives) and ``cf_fv`` investing lines (investments at fair value): fair value gains and
      losses in profit are added back, so only the rest of the movement is investing.
    - ``fx`` (translation reserve): the effect of exchange rate changes on cash, shown below the net change.
      It is worked out from each foreign entity's cash when its opening rate and opening cash are set
      (``fx set --opening --opening-cash``); otherwise the whole translation movement is shown there and a
      pending check says so.
    - ``cash`` lines with a negative sign (bank overdraft) are netted into cash.

    The depreciation add-back is split between property, plant and equipment, intangibles and right-of-use
    assets by account (``map-set --cf-role dep_rou|dep_intangibles|dep_ppe``, otherwise the account's wording),
    so each asset's investing line is its own purchases less disposals. Needs prior-year balance sheet
    figures. Ends with a check that the net change in cash plus the exchange effect equals the movement in cash.

    Args:
        st: The template structure.
        lines: Statement lines from ``statement_lines``.
        figures: Figures built so far, keyed by figure ID.
        leaves: Adjusted TB leaves.
        py: Prior-year amounts keyed by figure ID.
        fig: The figure recorder from ``build``.
        link: The link recorder from ``build``.
        check: The check recorder from ``build``.
        prof: The engagement profile.
        eng: The engagement, for foreign entities' rates.
    """
    if prof is not None and cash_flow_omitted(prof, py):
        check("cf.omitted", "Cash flow", "Statement of cash flows left out",  True,
              "No cash flow statement is presented (set with the cash-flow command). Check last year's signed statements had none.")
        return
    bs = [l for l in lines if l["statement"] == "bs" and "total" not in l]
    cash_lines = [l for l in bs if l.get("cf") == "cash"]
    if not cash_lines or not all(l["id"] in py for l in bs if (figures[l["id"]]["cy"] or l["id"] in py)
                                 and not l.get("py_optional")):
        check("cf.built", "Cash flow", "Cash flow built from balance sheet movements", False,
              "Needs PY balance sheet comparatives", status="pending")
        return
    mv = lambda lid: figures[lid]["cy"] - py.get(lid, 0.0)
    cash_sign = lambda l: 1 if l.get("sign", 1) > 0 else -1
    np_id = st.get("net_profit", "pl.np")
    sections = {"operating": [], "investing": [], "financing": []}
    queued: list[list] = []   # [sec, fid, label, amount, kids], in order; same fid adds together
    where: dict[str, int] = {}

    def add(sec, fid, label, amount, kids):
        """Queue one cash flow line. Lines with the same figure ID are added together.

        Args:
            sec: ``"operating"``, ``"investing"`` or ``"financing"``.
            fid: Figure ID for the line.
            label: Line label.
            amount: Cash effect.
            kids: ``(figure_id, amount)`` pairs the line is made of.
        """
        if fid in where:
            q = queued[where[fid]]
            q[3] += amount
            q[4] += list(kids)
        else:
            where[fid] = len(queued)
            queued.append([sec, fid, label, amount, list(kids)])

    add("operating", "cf.op.np", "Profit for the year", figures[np_id]["cy"], [(np_id, figures[np_id]["cy"])])
    lease_asset = next((l["id"] for l in bs if l.get("cf") == "lease_asset"), None)
    intang = next((l["id"] for l in bs if l.get("cf") == "investing" and "intangible" in (l["id"] + l["label"]).lower()), None)
    targets = {"lease_asset": lease_asset, "intangibles": intang}
    addbacks: dict[str, float] = defaultdict(float)
    split: dict[str, float] = defaultdict(float)
    for l in lines:
        if l.get("cf") != "noncash" or l["statement"] != "pl":
            continue
        total = -figures[l["id"]]["cy"]
        base = l.get("cf_asset", "")
        if base and base != "fv" and base in figures:
            rest = total
            for leaf in leaves:
                if leaf.get("statement_line") != l["id"]:
                    continue
                part = -l.get("sign", 1) * leaf["amount"]   # this leaf's share of the add-back
                tgt = targets.get(dep_kind(leaf)) or base
                if tgt != base:
                    addbacks[tgt] += part
                    split[tgt] += part
                    rest -= part
            addbacks[base] += rest
            split[base] += rest
        else:
            addbacks[base] += total
        if abs(total) > 0.005:
            add("operating", f"cf.op.{l['id']}", f"Add back: {_lc(l['label'])}", total, [(l["id"], total)])
    if len([k for k, v in split.items() if abs(v) > 0.005]) > 1 or lease_asset:
        miss = bool(lease_asset) and abs(mv(lease_asset)) > 0.5 and abs(split.get(lease_asset, 0.0)) < 0.005
        check("cf.depreciation_split", "Cash flow", "Depreciation add-back split between the assets it belongs to",
              not miss, "; ".join(f"{k} {v:,.2f}" for k, v in sorted(split.items()) if abs(v) > 0.005)
              + (f". No depreciation was found for {lease_asset}, so its whole movement is treated as new leases. Map the "
                 "right-of-use depreciation account with `map-set <account> <line> --cf-role dep_rou`." if miss else ""),
              status="pending" if miss else None)
    fv_pool = addbacks.pop("fv", 0.0)
    fv_lines, lease_noncash, lease_eff, lease_kids, fx_eff, fx_kids = [], 0.0, 0.0, [], 0.0, []
    for l in bs:
        kind = l.get("cf")
        if kind in (None, "cash", "re"):
            continue
        m = mv(l["id"])
        effect = -m if l.get("sign", 1) > 0 else m
        group = l.get("cf_group")
        if kind == "operating":
            if abs(effect) > 0.005:
                if group:
                    add("operating", f"cf.op.{group}", l.get("cf_label", f"Movement in {group.replace('_', ' ')}"),
                        effect, [(l["id"], effect)])
                else:
                    word = "Decrease" if m < 0 else "Increase"
                    add("operating", f"cf.op.{l['id']}", f"{word} in {_lc(l['label'])}", effect, [(l["id"], effect)])
        elif kind == "investing":
            v = effect - addbacks.get(l["id"], 0.0)
            if l.get("cf_fv"):
                fv_lines.append((l, v, effect))
            elif abs(v) > 0.005:
                add("investing", f"cf.inv.{group or l['id']}", l.get("cf_label", f"Net investment in {_lc(l['label'])}"),
                    v, [(l["id"], v)])
        elif kind == "lease_asset":
            v = effect - addbacks.get(l["id"], 0.0)
            lease_noncash += v
            lease_kids.append((l["id"], v))
        elif kind == "lease_liability":
            lease_eff += effect
            lease_kids.append((l["id"], effect))
        elif kind == "fv":
            fv_pool -= effect
        elif kind == "financing":
            if abs(effect) > 0.005:
                add("financing", f"cf.fin.{group or l['id']}", l.get("cf_label", f"Movement in {_lc(l['label'])}"),
                    effect, [(l["id"], effect)])
        elif kind == "fx":
            fx_eff += effect
            fx_kids.append((l["id"], effect))
        elif kind == "nci":
            share = figures.get("pl.np_nci", {}).get("cy", 0.0)   # already in profit for the year
            v = effect - share
            if abs(v) > 0.005:
                add("financing", f"cf.fin.{l['id']}", l.get("cf_label", "Dividends paid to non-controlling interests"), v,
                    [(l["id"], effect), ("pl.np_nci", -share)])
    # fair value gains and losses left after the derivatives belong to the investments measured at fair value
    for l, v, effect in fv_lines:
        take = fv_pool if abs(effect) > 0.005 else 0.0
        fv_pool -= take
        v -= take
        if abs(v) > 0.005:
            add("investing", f"cf.inv.{l['id']}", l.get("cf_label", f"Net investment in {_lc(l['label'])}"), v, [(l["id"], v)])
    if abs(fv_pool) > 0.5:
        check("cf.fair_value", "Cash flow", "Fair value gains and losses match a fair value balance", False,
              f"{fv_pool:,.2f} of fair value gains and losses in profit has no investment or derivative movement to offset. "
              "Map the instrument to a derivatives line (cf fv) or other financial assets (cf_fv).", "cf.net")
    principal = lease_eff + lease_noncash
    if lease_kids:
        if abs(principal) > 0.005:
            add("financing", "cf.fin.lease_principal", "Principal elements of lease payments", principal, lease_kids)
        check("cf.lease_noncash", "Cash flow", "New leases and remeasurements are left out of cash flows", True,
              f"Right-of-use additions and remeasurements {-lease_noncash:,.2f} (non-cash); lease liability movement "
              f"{lease_eff:,.2f}; principal paid {principal:,.2f}")
    # foreign currency: the effect on cash goes below the net change
    fx_cash, fx_detail = None, ""
    if fx_kids and eng is not None:
        from .fx import cash_translation
        fx_cash, fx_detail = cash_translation(eng, leaves, {l["id"] for l in cash_lines})
    if fx_kids:
        if fx_cash is None:
            fx_cash = fx_eff
            check("cf.fx_cash", "Cash flow", "Effect of exchange rates on cash worked out from the foreign entities' cash",
                  False, f"The whole translation reserve movement {fx_eff:,.2f} is shown as the effect on cash. {fx_detail}",
                  "cf.fx", status="pending")
        else:
            rest = fx_eff - fx_cash
            if abs(rest) > 0.005:
                add("operating", "cf.op.fx_other", "Translation differences on other balances", rest, fx_kids)
            check("cf.fx_cash", "Cash flow", "Effect of exchange rates on cash worked out from the foreign entities' cash",
                  True, fx_detail)
    div = figures.get("eq.re.div", {}).get("cy", 0.0)
    if abs(div) > 0.005:
        add("financing", "cf.fin.dividends", st.get("equity_words", EQUITY_WORDS["company"])[2], div, [("eq.re.div", div)])
    for sec, fid, label, amount, kids in queued:
        if abs(amount) <= 0.005 and fid != "cf.op.np":
            continue
        fig(fid, label, "cash_flow", amount, "cf", parent=f"cf.{sec}")
        for k, a in kids:
            link(fid, k, "figure", a)
        sections[sec].append(fid)
    net = 0.0
    for sec, label in (("operating", "Net cash from operating activities"),
                       ("investing", "Net cash from investing activities"),
                       ("financing", "Net cash from financing activities")):
        tot = sum(figures[f]["cy"] for f in sections[sec])
        fig(f"cf.{sec}", label, "cash_flow_total", tot, "cf")
        for f in sections[sec]:
            link(f"cf.{sec}", f, "figure", figures[f]["cy"])
        net += tot
    fig("cf.net", "Net change in cash", "cash_flow_total", net, "cf")
    for sec in sections:
        link("cf.net", f"cf.{sec}", "figure", figures[f"cf.{sec}"]["cy"])
    fxv = fx_cash if fx_kids else 0.0
    if fx_kids:
        fig("cf.fx", "Effect of exchange rate changes on cash", "cash_flow", fxv, "cf")
        for k, a in fx_kids:
            link("cf.fx", k, "figure", a * (fxv / fx_eff if abs(fx_eff) > 0.005 else 0))
    cash_mv = sum(cash_sign(l) * mv(l["id"]) for l in cash_lines)
    fig("cf.opening", "Cash at beginning of year", "cash_flow",
        sum(cash_sign(l) * py.get(l["id"], 0) for l in cash_lines), "cf")
    fig("cf.closing", "Cash at end of year", "cash_flow_total",
        sum(cash_sign(l) * figures[l["id"]]["cy"] for l in cash_lines), "cf")
    for l in cash_lines:
        link("cf.closing", l["id"], "figure" if cash_sign(l) > 0 else "figure_neg", cash_sign(l) * figures[l["id"]]["cy"])
    if not any(k.startswith("cf.") for k in py):
        check("py.cf", "Prior year", "Cash flow comparatives loaded", False,
              "No prior year cash flow figures, so the comparative column would print as nil. "
              "Load them from last year's statement of cash flows (ids as shown on the review page).", "cf.net",
              status="pending")
    check("cf.ties", "Cash flow", "Net change in cash = movement in bank", abs(net + fxv - cash_mv) < TOL,
          f"Cash flow {net:,.2f}" + (f", exchange effect {fxv:,.2f}" if fx_kids else "")
          + f", bank movement {cash_mv:,.2f}, unexplained {net + fxv - cash_mv:,.2f}", "cf.net")
