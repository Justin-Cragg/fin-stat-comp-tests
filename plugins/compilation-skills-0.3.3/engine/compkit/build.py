"""Build one run: adjusted TB -> statement lines -> totals -> notes -> equity -> cash flow,
recording every figure and every link from a figure to what it is made of."""
from __future__ import annotations

import csv
import json
from collections import defaultdict

from . import journals as J
from .intake import current_docs, diff_versions, journals_now_in_tb
from .store import Engagement, num, slug

TOL = 1.0  # dollars

# Checks that prove the statements are arithmetically whole. No explanation can turn these into "explained".
HARD_CHECKS = ("bs.balances", "eq.re.ties", "tb.balances.", "tb.missing.", "tb.conflict", "tb.mapped", "journal.balances.",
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

    def check(cid, area, desc, ok, detail="", fid="", status=None):
        """Record a check result.

        Args:
            cid: Check ID.
            area: Review page area, such as ``"Trial balance"``.
            desc: Description of what is checked.
            ok: Whether the check passed.
            detail: Amounts or other detail shown to the reviewer.
            fid: Figure ID the check relates to, if any.
            status: Status to use instead of pass or fail, such as ``"pending"``.
        """
        checks.append({"run": run, "check_id": cid, "area": area, "description": desc,
                       "status": status or ("pass" if ok else "fail"), "detail": detail, "figure_id": fid})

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
              "; ".join(f"{p['journal_id']} ({p['status']})" for p in pend), status="pending")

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
          ("Same lines: " + "; ".join(dups)) if dups else "")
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
    fig("eq.re.div", "Dividends", "equity", -divs, "eq", pyv=py.get("eq.re.div"))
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

    # ---- comparatives present
    def shown(l):
        dep = l.get("only_if")   # a line shown only when another figure has a balance
        return not dep or abs(figures.get(dep, {}).get("cy", 0) or 0) >= 0.5 or abs(py.get(dep, 0.0)) >= 0.5
    missing_py = [l["id"] for l in lines if l["id"] not in py and (figures[l["id"]]["cy"] or 0) != 0 and shown(l)
                  and not l.get("py_optional")]
    if py:
        check("py.comparatives", "Prior year", "Every statement line with a balance has a comparative",
              not missing_py, ", ".join(missing_py))
    else:
        check("py.comparatives", "Prior year", "Prior year comparatives loaded", False,
              "No PY figures yet. Run the engagement-setup skill on last year's statements.", status="pending")

    # ---- income tax agrees to the tax workpaper
    from .tax import tax_checks
    tax_checks(eng, leaves, check, bool(J.pending(eng)) and not include_proposed)
    from .consol import nci_checks
    nci_checks(eng, leaves, check, pending=bool(live) or bool(issues))

    # ---- notes
    notes = build_notes(eng, run, figures, per_line, by_id, py, fig, link, check, recons)

    # ---- cash flow
    build_cash_flow(st, lines, figures, leaves, py, fig, link, check, eng.profile())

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
    for n in notes:
        nid, sl, stype = n["note_id"], n.get("statement_line", ""), n.get("schedule_type", "")
        if not sl:
            # narrative-only note (e.g. contingent liabilities): evidence from documents
            ev = [d for d in docs if stype in (d["schedule_type"] or "").split("|")] if stype else []
            check(f"note.{nid}.evidence", "Notes", f"{n['title']}: supporting document held",
                  bool(ev) or not stype, "" if ev else f"No current document of type {stype}", f"note.{nid}",
                  status=None if ev or not stype else "pending")
            continue
        sls = [x for x in sl.split("|") if x in by_id]
        if not sls:
            check(f"note.{nid}.line", "Notes", f"{n['title']}: statement line exists", False,
                  f"Catalogue points at '{sl}', which is not in the template", "")
            continue
        sl = sls[0]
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
                      sl, status=status if status in ("explained", "pending") else None)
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
                      False, f"No current {stype} yet; note built from TB accounts", sl, status="pending")
            for l in covered:
                if l["kind"] == "tb":
                    fid = cat_fig(l["name"])
                    cats[fid]["cy"] += sgn_of(l) * l["amount"]
                    link(fid, l["id"], "tb", sgn_of(l) * l["amount"])
        # journals on covered accounts
        for l in covered:
            if l["kind"] == "journal" and l["journal"] in closed_js.get(l["entity"], ()):
                link(f"recon.{nid}.{l['entity']}", l["id"], "journal", sgn_of(l) * l["amount"])
            elif l["kind"] == "journal":
                fid = cat_fig(l.get("note_category") or l.get("name") or "Other")   # the account's own name, never a working label
                cats[fid]["cy"] += sgn_of(l) * l["amount"]
                link(fid, l["id"], "journal", sgn_of(l) * l["amount"])
        # direct note lines from mapping
        for l in direct:
            fid = cat_fig(l["note_line"])
            cats[fid]["cy"] += sgn_of(l) * l["amount"]
            link(fid, l["id"], l["kind"], sgn_of(l) * l["amount"])
        # PY-only categories keep their row so comparatives show
        for k in py:
            if k.startswith(f"note.{nid}.") and k != f"note.{nid}.total" and k not in cats:
                cats[k] = {"label": k.split(".", 2)[2].replace("_", " ").capitalize(), "cy": 0.0}
                order.append(k)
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
            py_note = sum(v for k, v in py.items() if k.startswith(f"note.{nid}.") and k != f"note.{nid}.total")
        if py and (abs(py_stmt) >= TOL or abs(py_note) >= TOL):
            missing = not any(k.startswith(f"note.{nid}.") for k in py)
            check(f"py.note.{nid}", "Prior year", f"{n['title']}: note comparatives agree to the statement",
                  abs(py_note - py_stmt) < TOL,
                  ("No prior year lines loaded for this note, so its comparative column would print as nil"
                   if missing else f"PY note {py_note:,.2f}, PY statement {py_stmt:,.2f}"),
                  sl, status="pending" if missing else None)
        d = total - stmt_total
        check(f"note.{nid}.ties", "Notes", f"{n['title']}: note total = statement line" + ("s" if len(sls) > 1 else ""),
              abs(d) < TOL, f"Note {total:,.2f}, statement {stmt_total:,.2f}", sl)
    return notes


def _lc(label: str) -> str:
    """Lower-case a label for use mid-sentence, keeping acronyms like GST.

    Args:
        label: The label.

    Returns:
        str: The label with every word lower-cased except all-capital words.
    """
    return " ".join(w if (len(w) > 1 and w.isupper()) else w.lower() for w in label.split())


def _closing_journals(diff: float, nets: dict) -> set:
    """Find the fewest journals whose net effect on a note's accounts closes a reconciling difference.

    Args:
        diff: Client TB less schedule, for one entity.
        nets: Net effect of each approved non-presentation journal on the note's accounts, by journal ID.

    Returns:
        set: Journal IDs whose nets add to ``-diff`` (within tolerance), or an empty set.
    """
    from itertools import combinations
    ids = [j for j, v in nets.items() if abs(v) > TOL][:12]
    for size in range(1, min(len(ids), 4) + 1):
        for combo in combinations(ids, size):
            if abs(diff + sum(nets[j] for j in combo)) <= TOL:
                return set(combo)
    return set()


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


def build_cash_flow(st, lines, figures, leaves, py, fig, link, check, prof=None):
    """Build the cash flow statement by the indirect method.

    Starts from profit for the year, adds back non-cash items, then turns each
    balance sheet movement into an operating, investing or financing line.
    Needs prior-year balance sheet figures; without them a pending check is
    recorded and nothing is built. Ends with a check that the net change in
    cash equals the movement in bank.

    Args:
        st: The template structure.
        lines: Statement lines from ``statement_lines``.
        figures: Figures built so far, keyed by figure ID.
        leaves: Adjusted TB leaves.
        py: Prior-year amounts keyed by figure ID.
        fig: The figure recorder from ``build``.
        link: The link recorder from ``build``.
        check: The check recorder from ``build``.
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
    np_id = st.get("net_profit", "pl.np")
    sections = {"operating": [], "investing": [], "financing": []}

    def add(sec, fid, label, amount, kids):
        """Add one cash flow line to a section.

        Args:
            sec: ``"operating"``, ``"investing"`` or ``"financing"``.
            fid: Figure ID for the line.
            label: Line label.
            amount: Cash effect.
            kids: ``(figure_id, amount)`` pairs the line is made of.
        """
        fig(fid, label, "cash_flow", amount, "cf", parent=f"cf.{sec}")
        for k, a in kids:
            link(fid, k, "figure", a)
        sections[sec].append(fid)

    add("operating", "cf.op.np", "Profit for the year", figures[np_id]["cy"], [(np_id, figures[np_id]["cy"])])
    addbacks = defaultdict(float)
    for l in lines:
        if l.get("cf") == "noncash" and l["statement"] == "pl":
            v = -figures[l["id"]]["cy"]
            addbacks[l.get("cf_asset", "")] += v
            add("operating", f"cf.op.{l['id']}", f"Add back: {_lc(l['label'])}", v, [(l["id"], v)])
    for l in bs:
        kind = l.get("cf")
        if kind in (None, "cash", "re"):
            continue
        m = mv(l["id"])
        effect = -m if l.get("sign", 1) > 0 else m
        if kind == "operating":
            if abs(effect) > 0.005:
                word = "Decrease" if m < 0 else "Increase"
                add("operating", f"cf.op.{l['id']}", f"{word} in {_lc(l['label'])}", effect, [(l["id"], effect)])
        elif kind == "investing":
            v = effect - addbacks.get(l["id"], 0.0)
            if abs(v) > 0.005:
                add("investing", f"cf.inv.{l['id']}", l.get("cf_label", f"Net investment in {_lc(l['label'])}"), v, [(l["id"], v)])
        elif kind == "financing":
            if abs(effect) > 0.005:
                add("financing", f"cf.fin.{l['id']}", l.get("cf_label", f"Movement in {_lc(l['label'])}"), effect, [(l["id"], effect)])
        elif kind == "fx":
            if abs(effect) > 0.005:
                add("operating", f"cf.op.{l['id']}", "Effect of foreign currency translation", effect, [(l["id"], effect)])
        elif kind == "nci":
            share = figures.get("pl.np_nci", {}).get("cy", 0.0)   # already in profit for the year
            v = effect - share
            if abs(v) > 0.005:
                add("financing", f"cf.fin.{l['id']}", l.get("cf_label", "Dividends paid to non-controlling interests"), v,
                    [(l["id"], effect), ("pl.np_nci", -share)])
    div = figures.get("eq.re.div", {}).get("cy", 0.0)
    if abs(div) > 0.005:
        add("financing", "cf.fin.dividends", "Dividends paid", div, [("eq.re.div", div)])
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
    cash_mv = sum(mv(l["id"]) for l in cash_lines)
    fig("cf.opening", "Cash at beginning of year", "cash_flow", sum(py.get(l["id"], 0) for l in cash_lines), "cf")
    fig("cf.closing", "Cash at end of year", "cash_flow_total", sum(figures[l["id"]]["cy"] for l in cash_lines), "cf")
    for l in cash_lines:
        link("cf.closing", l["id"], "figure", figures[l["id"]]["cy"])
    if not any(k.startswith("cf.") for k in py):
        check("py.cf", "Prior year", "Cash flow comparatives loaded", False,
              "No prior year cash flow figures, so the comparative column would print as nil. "
              "Load them from last year's statement of cash flows (ids as shown on the review page).", "cf.net",
              status="pending")
    check("cf.ties", "Cash flow", "Net change in cash = movement in bank", abs(net - cash_mv) < TOL,
          f"Cash flow {net:,.2f}, bank movement {cash_mv:,.2f}, unexplained {net - cash_mv:,.2f}", "cf.net")
