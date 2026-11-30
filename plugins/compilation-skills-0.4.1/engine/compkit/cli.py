"""Command line for the compilation engine. Every skill calls this; people never need to."""
from __future__ import annotations

import argparse
import csv
import html as _html
import json
import re
import shutil
import sys
from pathlib import Path

from . import journals as J
from . import requests_ as R
from .build import (adjusted_tb, base_detail, build, explanation_applies, is_hard, load_mapping, map_for, py_figures,
                    statement_lines, structure, tb_conflicts)
from .intake import current_docs, diff_versions, intake, set_status
from .proof import proof
from .render import render
from .review import build_root_page
from .store import PLUGIN_ROOT, Engagement, init_engagement, is_person, num, now, slug, today
from .workflow import next_step
from .versions import change_report, next_run_name, section_extras, section_fingerprints, snapshot, verify_versions



def out(obj):
    """Print a result as indented JSON, the output every skill reads.

    Args:
        obj: Any JSON-serialisable value. Other values are printed with ``str``.
    """
    print(json.dumps(obj, indent=1, ensure_ascii=False, default=str))


def eng_of(a) -> Engagement:
    """Open the engagement named on the command line.

    Args:
        a: Parsed command-line arguments with an ``engagement`` folder.

    Returns:
        Engagement: The engagement.

    Raises:
        SystemExit: If the folder hasn't been set up with ``init``.
    """
    e = Engagement(a.engagement)
    if not e.exists():
        raise SystemExit(f"No engagement at {e.root}. Run `init` first.")
    return e


# ---------------- commands ----------------
def cmd_init(a):
    """``init``: create an engagement folder and print its profile.

    Args:
        a: Parsed arguments: ``--client``, ``--balance-date``, ``--framework``,
            ``--entities`` (``CODE=Name;CODE2=Name 2``), ``--parent``,
            ``--materiality``, ``--template`` and ``--tb-supplied-as``.

    Raises:
        SystemExit: If an engagement already exists there.
        ValueError: If an ``--entities`` item has no ``=``.
    """
    ents = []
    for item in a.entities.split(";"):
        code, name = item.split("=", 1)
        ents.append((code.strip(), name.strip()))
    e = init_engagement(a.engagement, a.client, a.balance_date, a.framework, ents, a.parent, a.materiality,
                        a.template, a.who)
    if a.tb_supplied_as:
        p = e.profile(); p["tb_supplied_as"] = a.tb_supplied_as; e.save_profile(p)
    out({"created": str(e.root), "profile": e.profile()})


def cmd_cash_flow(a):
    """``cash-flow``: say whether the statement of cash flows is presented.

    Args:
        a: Parsed arguments: ``mode`` (``include``, ``omit`` or ``auto``).
    """
    e = eng_of(a)
    p = e.profile()
    p["cash_flow"] = a.mode
    e.save_profile(p)
    out({"cash_flow": a.mode, "note": "auto leaves the statement out when last year's set had no cash flow; "
         "run again to rebuild the draft."})


def cmd_py_template(a):
    """``py-template``: write the list of figure IDs last year's numbers are entered against.

    Writes ``00_prior_year/py_figures_template.csv`` with one row per statement
    line, the equity lines, and a guide row for each catalogue note.

    Args:
        a: Parsed command-line arguments.
    """
    e = eng_of(a)
    st = structure(e)
    rows = [(l["id"], l["label"] + (" (groups with a non-controlling interest only; otherwise leave out)"
                                     if l.get("only_if") or l["id"] in ("bs.nci", "pl.np_nci") else ""))
            for l in statement_lines(st)]
    rows += [("eq.re.opening", "Retained earnings at beginning of PY"), ("eq.re.div", "PY dividends (negative)")]
    from .build import equity_columns, eq_key, eq_move_row
    by_id = {l["id"]: l for l in statement_lines(st)}
    cols, _ = equity_columns(st, by_id)
    re_line = st.get("retained_earnings", "bs.re")
    for c in cols:
        if c == re_line:
            continue
        k, lab = eq_key(c, re_line), by_id[c]["label"]
        rows.append((f"eq.{k}.opening", f"{lab} at beginning of PY (statement of changes in equity)"))
        if by_id[c].get("cf") == "nci":
            moves = [("div", "PY dividends to non-controlling interests (negative)"), ("other", "PY other NCI movements")]
        elif eq_move_row(by_id[c]) == "oci":
            moves = []   # last year's other comprehensive income (pl.oci_fx) is used
        else:
            moves = [(eq_move_row(by_id[c]), f"PY movement in {lab.lower()}")]
        for r, what in moves:
            rows.append((f"eq.{k}.{r}", what))
    rows += [("cf.op.np", "PY cash flow lines: use the ids shown in this year's review page")]
    p = e.path("00_prior_year", "py_figures_template.csv")
    with open(p, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["figure_id", "label", "amount", "source"])
        for fid, label in rows:
            w.writerow([fid, label, "", ""])
        for d in e.read("disclosures"):
            w.writerow([f"note.{d['note_id']}.<line>", f"Note '{d['title']}' lines: one row per line, id = note.{d['note_id']}.<line label in lower case with _>", "", ""])
    out({"template": str(p), "lines": len(rows)})


def cmd_py_load(a):
    """``py-load``: load last year's figures from a filled-in template.

    Any existing figures file is kept in ``00_prior_year/history`` before it is
    replaced. Prints the count loaded and a warning if prior-year net assets
    don't equal prior-year equity.

    Args:
        a: Parsed arguments with the ``file`` to load.

    Raises:
        SystemExit: If a row has no ``figure_id``.
        ValueError: If an amount can't be parsed.
    """
    e = eng_of(a)
    src = Path(a.file)
    rows = list(csv.DictReader(open(src, newline="", encoding="utf-8-sig")))
    bad = [r for r in rows if not r.get("figure_id")]
    if bad:
        raise SystemExit("Every row needs a figure_id")
    for r in rows:
        num(r.get("amount"))
    cur = e.path("00_prior_year", "py_figures.csv")
    hist = e.path("00_prior_year", "history")
    hist.mkdir(exist_ok=True)
    if cur.exists() and cur.stat().st_size and len(cur.read_text(encoding="utf-8-sig").splitlines()) > 1:
        shutil.copy2(cur, hist / f"py_figures_replaced_{now().replace(':', '')}.csv")
    shutil.copy2(src, cur)
    e.log(a.who, "py figures loaded", f"{len(rows)} figures from {src.name}")
    py = py_figures(e)
    issues = []
    if "bs.na" in py and "bs.te" in py and abs(py["bs.na"] - py["bs.te"]) > 1:
        issues.append(f"PY net assets {py['bs.na']:,.0f} do not equal PY equity {py['bs.te']:,.0f}")
    out({"loaded": len(rows), "issues": issues})


def cmd_intake(a):
    """``intake``: log a received document, then re-match the request list.

    Args:
        a: Parsed arguments: ``file``, ``--family``, ``--type``, ``--entity``,
            ``--schedule-type``, ``--period-end``, ``--extracted``, ``--sheet``
            and ``--received``. See ``intake.intake``.
    """
    e = eng_of(a)
    res = intake(e, a.file, a.family, a.type, a.entity or "", a.schedule_type or "", a.period_end or "",
                 a.extracted, a.sheet, a.who, a.received)
    R.match_received(e)
    try:
        res["next"] = next_step(e)
    except Exception:  # a half-set-up engagement shouldn't stop the intake result printing
        pass
    out(res)


def cmd_doc_status(a):
    """``doc-status``: accept, reject or supersede a document version.

    Args:
        a: Parsed arguments: ``doc_id``, ``version``, ``status`` and ``--reason``.
    """
    e = eng_of(a)
    out(set_status(e, a.doc_id, a.version, a.status, a.reason, a.who))


def cmd_doc_diff(a):
    """``doc-diff``: print the differences between two versions of a document.

    Args:
        a: Parsed arguments: ``doc_id``, ``old`` and ``new`` versions.
    """
    out(diff_versions(eng_of(a), a.doc_id, a.old, a.new))


def cmd_docs(a):
    """``docs``: list every document version and its status.

    Args:
        a: Parsed command-line arguments.
    """
    e = eng_of(a)
    out([{k: d[k] for k in ("doc_id", "version", "family", "doc_type", "entity", "schedule_type", "status", "reason", "file")}
         for d in e.read("documents")])


def cmd_tb_check(a):
    """``tb-check``: check the TBs before drafting.

    Reports missing and conflicting TBs, out-of-balance TBs, TBs not dated at
    the balance date, unmapped accounts, opening retained earnings against
    last year's closing, and intercompany accounts that don't net to nil. The
    queries are also written to ``04_outputs/tb_queries.md`` for the client.

    Args:
        a: Parsed command-line arguments.
    """
    e = eng_of(a)
    leaves, issues = adjusted_tb(e)
    mapping = load_mapping(e)
    py = py_figures(e)
    res = {"missing": issues, "conflicts": tb_conflicts(e), "entities": {}, "unmapped": [], "queries": []}
    for d in [d for d in current_docs(e) if d["doc_type"] == "tb"]:
        ls = [l for l in leaves if l["kind"] == "tb" and l["doc"] == d["doc_id"]]
        tot = round(sum(l["amount"] for l in ls), 2)
        res["entities"][d["entity"]] = {"doc": f"{d['doc_id']} {d['version']}", "lines": len(ls), "out_of_balance": tot}
        if abs(tot) >= 0.01:
            res["queries"].append(f"{d['entity']} TB ({d['doc_id']} {d['version']}) does not balance: difference {tot:,.2f}. Please send a corrected TB.")
        if d["period_end"] != e.profile()["balance_date"]:
            res["queries"].append(f"{d['entity']} TB is dated {d['period_end']}, not the balance date.")
    for l in leaves:
        if l["kind"] == "tb" and not map_for(mapping, l["entity"], l["account"]):
            res["unmapped"].append({"entity": l["entity"], "account": l["account"], "name": l["name"], "balance": l["amount"]})
    opening = sum(-l["amount"] for l in leaves if l["kind"] == "tb" and (map_for(mapping, l["entity"], l["account"]) or {}).get("cf_role") == "re_opening")
    if "bs.re" in py and issues:
        res["queries"].append("Opening retained earnings not compared to PY yet: " + "; ".join(issues))
    elif "bs.re" in py:
        d = round(opening - py["bs.re"], 2)
        res["opening_retained_earnings"] = {"tb": opening, "py_closing": py["bs.re"], "difference": d}
        if abs(d) >= 1:
            res["queries"].append(f"Opening retained earnings {opening:,.2f} differ from last year's closing {py['bs.re']:,.2f} by {d:,.2f}. "
                                  "Either PY adjustments weren't posted, or a presentation journal needs rolling forward.")
    # intercompany: accounts named intercompany should net to nil across the group
    ic = [l for l in leaves if "intercompany" in l["name"].lower() or "inter-company" in l["name"].lower()]
    if ic and not issues:
        tot = round(sum(l["amount"] for l in ic), 2)
        res["intercompany_net"] = tot
        if abs(tot) >= 1:
            res["queries"].append(f"Intercompany accounts do not net to nil after eliminations (net {tot:,.2f}).")
    p = e.path("04_outputs", "tb_queries.md")
    p.write_text("# Trial balance queries\n\n" + "".join(f"- {q}\n" for q in res["queries"]) +
                 ("" if res["queries"] else "No queries.\n"), encoding="utf-8")
    out(res)


def cmd_map_suggest(a):
    """``map-suggest``: suggest statement lines for unmapped accounts.

    Matches account names against the firm's keyword rules, longest keyword
    first, and flags matches that look wrong (for example an expense-sounding
    name suggested for the balance sheet).

    Args:
        a: Parsed arguments. ``--apply`` saves the suggestions that aren't
            flagged for review; ``--per-entity`` maps per entity instead of for
            all entities.
    """
    e = eng_of(a)
    rules = list(csv.DictReader(open(PLUGIN_ROOT / "catalogue" / "mapping_rules.csv", encoding="utf-8")))
    rules.sort(key=lambda r: -len(r["keyword"]))
    mapping = load_mapping(e)
    leaves, _ = adjusted_tb(e)
    sugg, seen = [], set()
    for l in leaves:
        if l["kind"] != "tb" or map_for(mapping, l["entity"], l["account"]) or (l["entity"], l["account"]) in seen:
            continue
        seen.add((l["entity"], l["account"]))
        nm = l["name"].lower()
        hit = next((r for r in rules if r["keyword"] in nm), None)
        why = _contradiction(nm, hit["statement_line"]) if hit else ""
        sugg.append({"entity": l["entity"] if a.per_entity else "*", "account": l["account"], "account_name": l["name"],
                     "statement_line": hit["statement_line"] if hit else "", "note_line": hit["note_line"] if hit else "",
                     "cf_role": hit["cf_role"] if hit else "",
                     "matched": (hit["keyword"] if hit else "NO MATCH") + (f" (REVIEW: {why})" if why else ""),
                     "review": bool(why)})
    if a.apply:
        rows = e.read("mapping")
        keys = {(r["entity"], r["account"]) for r in rows}
        applied = 0
        for s in sugg:
            if s["statement_line"] and not s["review"] and (s["entity"], s["account"]) not in keys:
                rows.append(s); keys.add((s["entity"], s["account"])); applied += 1
        e.write("mapping", rows)
        e.log(a.who, "mapping suggestions applied", f"{applied} accounts; {sum(1 for s in sugg if s['review'])} left for review")
    out(sugg)


PL_WORDS = ("fee", "fees", "hire", "subscription", "interest", "insurance", "expense", "income", "received", "revenue",
            "sales", "loss on", "gain on", "commission", "repairs", "written off", "write-off", "write off", " rent",
            "depreciation", "amortisation", "amortization", "wages", "salaries", "purchases")
BS_WORDS = ("payable", "receivable", "accrued", "accrual", "provision", "loan", "accumulated", "prepaid", "prepayment",
            "reserve", "capital", "current account", "deposit", "advance", "at cost", "liability", "asset")


def _contradiction(name: str, line: str) -> str:
    """Explain why a keyword mapping suggestion looks doubtful.

    Args:
        name: Account name in lower case.
        line: Suggested statement line ID.

    Returns:
        str: The reason, such as a profit-and-loss-sounding name mapped to the
        balance sheet, or blank if nothing looks wrong.
    """
    n = f" {name} "
    has_pl = any(w in n for w in PL_WORDS)
    has_bs = any(w in n for w in BS_WORDS)
    if line.startswith("bs.") and has_pl and not has_bs and not any(k in n for k in ("bank", "gst", "cash")) \
            or line.startswith("bs.") and has_pl and line in ("bs.cash",):
        return "the name sounds like income or an expense, but the suggestion is a balance sheet line"
    if line.startswith("pl.") and has_bs:
        return "the name sounds like a balance sheet account, but the suggestion is a profit or loss line"
    if line in ("bs.borrowings_c", "bs.borrowings_nc", "bs.ap", "bs.lease_c", "bs.lease_nc") and any(
            w in n for w in ("loan to", "advance to", "receivable", "owed by")):
        return "the name sounds like an asset, but the suggestion is a liability"
    if line == "bs.re" and any(w in n for w in ("received", "income")):
        return "dividends received are income, not a distribution"
    return ""


def cmd_map_set(a):
    """``map-set``: map one account to a statement line, replacing any earlier mapping.

    Args:
        a: Parsed arguments: ``account``, ``statement_line``, ``--entity``
            (blank for all entities), ``--name``, ``--note-line`` and ``--cf-role``.

    Raises:
        SystemExit: If the statement line doesn't exist or is a total.
    """
    e = eng_of(a)
    valid = {l["id"] for l in statement_lines(structure(e)) if "total" not in l}
    if a.statement_line not in valid:
        raise SystemExit(f"Unknown statement line {a.statement_line} (accounts can't map to a total). "
                         f"Valid: {', '.join(sorted(valid))}")
    rows = [r for r in e.read("mapping") if not (r["entity"] == (a.entity or "*") and r["account"] == a.account)]
    rows.append({"entity": a.entity or "*", "account": a.account, "account_name": a.name or "",
                 "statement_line": a.statement_line, "note_line": a.note_line or "", "cf_role": a.cf_role or ""})
    e.write("mapping", rows)
    e.log(a.who, "mapping set", f"{a.entity or '*'} {a.account} -> {a.statement_line} {a.note_line or ''}")
    out(rows[-1])


def cmd_note_add(a):
    """``note-add``: add or replace a note in the engagement's disclosure catalogue.

    Also creates a placeholder narrative file for the note in the engagement
    template if it doesn't have one.

    Args:
        a: Parsed arguments: ``note_id``, ``--title``, ``--statement-line``,
            ``--schedule-type``, the schedule column options, ``--include-rule``,
            ``--request-item``, ``--narrative`` and ``--checks``.

    Raises:
        SystemExit: If the note ID isn't lower-case letters, digits and hyphens.
    """
    e = eng_of(a)
    import html as _html
    import re as _re
    if not _re.fullmatch(r"[a-z0-9][a-z0-9-]{0,59}", a.note_id):
        raise SystemExit("A note id is lower case letters, digits and hyphens, e.g. biological-assets.")
    rows = e.read("disclosures")
    old = next((r for r in rows if r["note_id"] == a.note_id), {})
    if old:
        rows = [r for r in rows if r["note_id"] != a.note_id]
    from .build import movement_rows
    mv = a.movement_cols if a.movement_cols is not None else ("|".join(movement_rows(e, old)) if old else "")
    rec = {"note_id": a.note_id, "title": a.title, "statement_line": a.statement_line or "", "schedule_type": a.schedule_type or "",
           "layout": a.layout or ("long" if a.schedule_type else ""), "desc_col": a.desc_col or "description",
           "category_col": a.category_col or "category", "amount_col": a.amount_col or "amount",
           "category_cols": a.category_cols or "", "include_rule": a.include_rule, "request_item": a.request_item or "",
           "narrative": f"{a.note_id}.html", "checks": a.checks or "", "movement_cols": mv}
    rows.append(rec)
    e.write("disclosures", rows)
    p = e.path("05_template", "notes", f"{a.note_id}.html")
    if not p.exists():
        p.write_text(f"<p>{_html.escape(a.narrative) if a.narrative else '[Preparer to write the wording for this note.]'}</p>\n",
                     encoding="utf-8")
    e.log(a.who, "note added", f"{a.note_id} {a.title}")
    out(rec)


def cmd_journal(a):
    """``journal``: work with the adjustments register.

    Actions: ``add`` (lines given as ``ENTITY:ACCOUNT:AMOUNT[:NOTE CATEGORY]``,
    debit positive; ACCOUNT may be a statement line such as ``bs.ap`` in a
    presentation or elimination journal), ``amend`` and ``withdraw`` (the
    raiser, before approval), ``approve``, ``reject``, ``rollforward``,
    ``report`` (``--dry-run`` leaves journals unmarked) and ``list``.

    Args:
        a: Parsed arguments: ``action`` plus the options that action needs.

    Raises:
        SystemExit: If a line is badly formed or the journal step is refused.
    """
    e = eng_of(a)

    def parse_lines():
        lines = []
        for s in a.line or []:
            parts = s.split(":")
            if len(parts) < 3:
                raise SystemExit("Lines are ENTITY:ACCOUNT:AMOUNT[:NOTE CATEGORY], debit positive")
            lines.append((parts[0], parts[1], num(parts[2]), ":".join(parts[3:])))
        return lines

    if a.action in ("approve", "reject", "amend", "withdraw") and not a.id:
        raise SystemExit(f"journal {a.action} needs --id")
    if a.action == "add":
        out(J.add(e, a.type, a.reason, parse_lines(), a.evidence or "", a.who, a.entity or ""))
    elif a.action == "amend":
        out(J.amend(e, a.id, a.who, parse_lines() if a.line else None, a.reason, a.evidence))
    elif a.action == "withdraw":
        out(J.withdraw(e, a.id, a.who, a.reason or ""))
    elif a.action == "approve":
        out(J.approve(e, a.id, a.who))
    elif a.action == "reject":
        out(J.reject(e, a.id, a.who, a.reason or ""))
    elif a.action == "rollforward":
        out(J.rollforward(e, a.file, a.who))
    elif a.action == "report":
        out({"report": str(J.client_report(e, mark=not a.dry_run))})
    elif a.action == "list":
        al = e.read("adjustment_lines")
        out([{**j, "lines": [l for l in al if l["journal_id"] == j["journal_id"]]} for j in e.read("adjustments")])


def cmd_presentation_suggest(a):
    """``presentation-suggest``: work out this year's presentation reclassifications.

    Credit balances in the debtors ATB, debit balances in the creditors ATB,
    overdrawn bank accounts, a debit GST or income tax balance, and current
    accounts in debit. ``--propose`` raises each one as a presentation journal
    (or amends one already raised at a different amount).

    Args:
        a: Parsed arguments: ``--code`` and ``--propose``.
    """
    from . import suggest as S
    e = eng_of(a)
    if a.propose:
        res = S.propose(e, a.who, a.code)
    else:
        res = S.suggest(e, a.code)
    for r in res:
        r["lines"] = [f"{x[0]}:{x[1]}:{x[2]:.2f}:{x[3]}" for x in r["lines"]]
    out({"suggestions": res, "codes": S.CODES if not res else None})


def _pro_forma_lines(e, include_proposed):
    """Adjusted TB by account and by statement line, for ``tb``."""
    leaves, issues = adjusted_tb(e, include_proposed)
    mapping = load_mapping(e)
    accts: dict = {}
    for l in leaves:
        m = map_for(mapping, l["entity"], l["account"]) or {}
        k = (l["entity"], l["account"])
        r = accts.setdefault(k, {"entity": l["entity"], "account": l["account"], "name": l["name"],
                                 "statement_line": m.get("statement_line", ""), "tb": 0.0, "approved": 0.0, "proposed": 0.0})
        if l["kind"] == "tb":
            r["tb"] += l["amount"]
        elif l.get("status") in ("approved", "reported"):
            r["approved"] += l["amount"]
        else:
            r["proposed"] += l["amount"]
    rows = []
    for r in accts.values():
        r["adjusted"] = round(r["tb"] + r["approved"] + r["proposed"], 2)
        for k in ("tb", "approved", "proposed"):
            r[k] = round(r[k], 2)
        rows.append(r)
    return rows, issues


def cmd_tb(a):
    """``tb``: print the adjusted TB (client TB plus approved journals), optionally pro forma.

    With ``--include-proposed`` the journals still waiting for approval are
    applied too, and the key figures (profit before tax, tax, profit, net
    assets, equity) are worked out without saving a run. Use it instead of
    writing your own adjusted TB script.

    Args:
        a: Parsed arguments: ``--include-proposed``, ``--entity``, ``--csv``.
    """
    e = eng_of(a)
    rows, issues = _pro_forma_lines(e, a.include_proposed)
    if a.entity:
        rows = [r for r in rows if r["entity"] == a.entity]
    res = build(e, "pro-forma", include_proposed=a.include_proposed)
    st = {l["id"] for l in statement_lines(structure(e))}
    key = {f["figure_id"]: f["cy"] for f in res["figures"] if f["figure_id"] in st}
    if a.csv:
        with open(a.csv, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]) if rows else ["entity"])
            w.writeheader(); w.writerows(rows)
    out({"basis": "client TB + approved + proposed journals (pro forma, not saved)" if a.include_proposed
         else "client TB + approved journals", "missing_tbs": issues,
         "unmapped": [r for r in rows if not r["statement_line"] and abs(r["adjusted"]) >= 0.005],
         "statement_lines": key, "accounts": rows if not a.csv else f"written to {a.csv}"})


def cmd_tax(a):
    """``tax``: keep the income tax workpaper and its journal.

    Actions: ``set`` (add or replace a row: ``--entity``, ``--kind``,
    ``--item``, ``--amount``), ``show`` (the workings, not saved), and
    ``compute`` (write ``04_outputs/tax_workpaper.md``; with ``--propose`` also
    raise or amend the tax journal so tax expense agrees to the workpaper).

    Args:
        a: Parsed arguments.
    """
    from . import tax as T
    e = eng_of(a)
    if a.action == "set":
        out(T.set_item(e, a.entity or "", a.kind or "", a.item or "", a.amount, a.who))
        return
    if not e.read("tax_workpaper"):
        raise SystemExit("No tax workpaper yet. Start with `tax set --entity <E> --kind rate --amount 0.28`, "
                         "then expense_account and payable_account (as --item), then add-backs and deductions.")
    res = T.propose(e, a.who) if a.action == "compute" and a.propose else T.compute(e)
    md = T.workpaper_md(e, res) if a.action == "compute" else None
    out({"workpaper": md, "entities": res})


def cmd_lease(a):
    """``lease``: calculate a lease or hire purchase schedule and this year's figures.

    Writes ``04_outputs/leases/<name>.csv`` and ``.md``. It raises no journals.

    Args:
        a: Parsed arguments.
    """
    import datetime as _dt
    from . import leases as L
    e = eng_of(a)
    bd = _dt.date.fromisoformat(e.profile()["balance_date"])
    start = _dt.date.fromisoformat(a.start)
    changes = []
    for c in a.remeasure or []:
        when, _, amount = c.partition("=")
        changes.append((_dt.date.fromisoformat(when), float(amount.replace(",", ""))))
    s = L.schedule(a.payments, a.rate, start, a.payment, a.frequency, a.timing == "advance", a.principal, changes)
    f = L.year_figures(s, bd, start, a.payments, right_of_use=a.type != "hire-purchase")
    inputs = {"type": a.type, "payment": round(s["payment"], 2), "number of payments": a.payments,
              "frequency": a.frequency, "timing": f"in {a.timing}", "annual rate": a.rate, "start": a.start,
              "amount financed": a.principal, "remeasurements": ", ".join(a.remeasure or [])}
    md = L.write(e, a.name, inputs, s, f)
    e.log(a.who, "lease schedule", f"{a.name}: liability {f['closing_liability']:,.2f} at balance date")
    out({"name": a.name, "year_ended": bd.isoformat(), **f, "schedule": md[:-3] + ".csv", "summary": md,
         "next": "Agree the payment, term, rate and start to the agreement, and the opening liability to last year, "
                 "then raise the journals."})


def cmd_doc_link(a):
    """``doc-link``: say which note a logged document supports (its schedule type).

    For evidence that supports a narrative-only note (contingencies,
    commitments): the note's check passes once a current document carries that
    note's schedule type. A document can support several (``a|b``).

    Args:
        a: Parsed arguments: ``doc_id``, ``version`` and ``--schedule-type``.

    Raises:
        SystemExit: If the document isn't evidence or a journal, or doesn't exist.
    """
    e = eng_of(a)
    docs = e.read("documents")
    hit = [d for d in docs if d["doc_id"] == a.doc_id and d["version"] == a.version]
    if not hit:
        raise SystemExit(f"No document {a.doc_id} {a.version}")
    d = hit[0]
    if d["doc_type"] not in ("evidence", "journal"):
        raise SystemExit(f"{a.doc_id} is a {d['doc_type']}; only evidence and journal documents can be linked to a note. "
                         "Log schedules with intake --type schedule --schedule-type.")
    known = {r["schedule_type"] for r in e.read("disclosures") if r["schedule_type"]}
    types = [t for t in (d["schedule_type"] or "").split("|") if t]
    for t in [t.strip() for t in a.schedule_type.split("|") if t.strip()]:
        if t not in known:
            raise SystemExit(f"No note in the engagement catalogue uses schedule type '{t}'. Known: {', '.join(sorted(known))}")
        if t not in types:
            types.append(t)
    d["schedule_type"] = "|".join(types)
    e.write("documents", docs)
    e.log(a.who, "doc linked", f"{a.doc_id} {a.version} supports {d['schedule_type']}")
    out(d)


def cmd_explain(a):
    """``explain``: record a reviewer's explanation for a failing or pending check.

    The explanation is tied to the check's amounts in the latest run and stops
    applying if they change. Hard checks can't be explained away.

    Args:
        a: Parsed arguments: ``check_id`` and ``text``. ``--who`` must be the
            reviewer's own name.

    Raises:
        SystemExit: If ``--who`` isn't a named person, the check is a hard
            check, isn't in the latest run, or already passes.
    """
    e = eng_of(a)
    if not is_person(a.who):
        raise SystemExit("Explanations are a reviewer's words: pass --who with the reviewer's own name, "
                         "and only use what they said.")
    if is_hard(a.check_id):
        raise SystemExit(f"{a.check_id} proves the statements add up, so it can't be explained away. Fix the cause "
                         "(a mapping, a document version or a journal) and run again.")
    run = e.latest_run()
    cur = [c for c in e.read("checks") if c["run"] == run and c["check_id"] == a.check_id] if run else []
    if not cur:
        raise SystemExit(f"No check {a.check_id} in the latest run ({run or 'none yet'}). Run first, so the explanation is "
                         "tied to the amounts the reviewer saw.")
    c = cur[0]
    if c["status"] == "pass":
        raise SystemExit(f"{a.check_id} passes in {run}. Nothing to explain.")
    rows = [r for r in e.read("explanations") if r["check_id"] != a.check_id]
    rows.append({"check_id": a.check_id, "explanation": a.text, "by": a.who, "on": today(), "run": run,
                 "detail": base_detail(c["detail"])})
    e.write("explanations", rows)
    e.log(a.who, "explanation", f"{a.check_id}: {a.text} (for: {base_detail(c['detail'])})")
    out({**rows[-1], "note": "Applies only while the check's amounts stay exactly as above. If they change, it needs explaining again."})


def cmd_requests(a):
    """``requests``: build, list or update the client information request list.

    Args:
        a: Parsed arguments: ``action`` (``build``, ``outstanding`` or
            ``mark``), and ``--id`` and ``--status`` for ``mark``.
    """
    e = eng_of(a)
    if a.action == "build":
        R.build_requests(e, a.who); out(R.match_received(e))
    elif a.action == "outstanding":
        out(R.outstanding(e))
    elif a.action == "mark":
        R.mark(e, a.id, a.status, a.who); out(e.read("requests"))


def cmd_run(a):
    """``run``: build the statements, run every check and save a new version.

    Builds the figures, renders the statements, runs the proofing checks,
    applies reviewers' explanations that still match, saves the run's records,
    clears sign-offs on sections that changed, freezes the version (with its
    rendered statements), writes the change report from the previous run,
    writes ``statements.html`` and ``proof_text.txt`` to ``04_outputs/<run tag>``,
    and rebuilds the one review page, ``review.html`` at the engagement root.

    Args:
        a: Parsed arguments: ``--label`` for the run name and ``--start`` for
            the figure the review page opens on (it opens on the whole
            engagement if not given).
    """
    e = eng_of(a)
    if a.pro_forma:
        res = build(e, "pro-forma", include_proposed=True)
        st = {l["id"] for l in statement_lines(structure(e))}
        summ = {}
        for c in res["checks"]:
            summ[c["status"]] = summ.get(c["status"], 0) + 1
        out({"pro_forma": "approved and proposed journals applied; nothing saved, no version made",
             "journals_included": [f"{j['journal_id']} {j['status']}" for j in J.pending(e) if j["status"] != "draft"],
             "statement_lines": {f["figure_id"]: f["cy"] for f in res["figures"] if f["figure_id"] in st},
             "checks": summ,
             "failing": [f"{c['area']}: {c['description']} ({c['detail']})" for c in res["checks"] if c["status"] == "fail"]})
        return
    prev = e.latest_run()
    run = next_run_name(e, a.label)
    res = build(e, run)
    doc, rchecks = render(e, run, res)
    figs = {f["figure_id"]: f for f in res["figures"]}
    pchecks, text = proof(run, doc, e.profile(), figs)
    from .disclosure import checklist
    dchecks, dmd = checklist(run, doc, e.profile(), figs)
    checks = res["checks"] + rchecks + pchecks + dchecks
    from .points import points_check
    pc = points_check(e, run)
    if pc:
        checks.append(pc)
    expl = {x["check_id"]: x for x in e.read("explanations")}
    for c in checks:
        x = expl.get(c["check_id"])
        if not x or c["status"] not in ("fail", "pending") or is_hard(c["check_id"]) or c["check_id"].startswith("recon."):
            continue  # reconciliations are explained inside the build, against their own amounts
        if explanation_applies(x, base_detail(c["detail"])):
            c["status"] = "explained"
            c["detail"] = (c["detail"] + ". " if c["detail"] else "") + f"Explained by {x['by']}: {x['explanation']}"
        else:
            c["detail"] = (c["detail"] + ". " if c["detail"] else "") + (
                f"An explanation by {x['by']} on {x['on']} was for different amounts "
                f"({x.get('detail') or 'none recorded'}), so it no longer applies")
    e.replace_run("figures", run, res["figures"])
    e.replace_run("links", run, res["links"])
    e.replace_run("checks", run, checks)
    e.replace_run("reconciliations", run, res["recons"])
    # sign-offs carry over only where nothing in the section changed
    fps = section_fingerprints(res["figures"], section_extras(e, res["notes"]))
    so = e.read("signoffs")
    cleared = []
    for s in so:
        if s["section"] in fps and s["fingerprint"] and s["fingerprint"] != fps[s["section"]]:
            cleared.append(s["section"]); s["fingerprint"] = ""
    e.write("signoffs", so)
    snapshot(e, run, doc)
    changes = change_report(e, prev, run) if prev else None
    od = e.path("04_outputs", run.split("_")[0])
    od.mkdir(parents=True, exist_ok=True)
    css = e.path("05_template", "style.css").read_text(encoding="utf-8")
    (od / "statements.html").write_text(
        f"<!doctype html><meta charset='utf-8'><title>{_html.escape(e.profile()['client'])} financial statements</title>"
        f"<style>body{{max-width:820px;margin:40px auto;padding:0 16px;background:#fff}}{css}</style>{doc}", encoding="utf-8")
    (od / "proof_text.txt").write_text(text, encoding="utf-8")
    if dmd:
        (od / "rdr_checklist.md").write_text(dmd, encoding="utf-8")
    from .workpaper import write_workpaper
    wp = write_workpaper(e, run, res, checks, od / f"workpaper_{run.split('_')[0]}.xlsx")
    import shutil as _sh
    _sh.copy2(wp, e.path("workpaper.xlsx"))
    page = build_root_page(e, a.start)
    e.log(a.who, "run", f"{run}: {len(res['figures'])} figures, {len(checks)} checks")
    summ = {}
    for c in checks:
        summ[c["status"]] = summ.get(c["status"], 0) + 1
    nxt = []
    if not e.read("tax_workpaper"):
        nxt.append("No tax workpaper: load the year-end-adjustments skill and use `tax compute --propose` (never hand-compute tax).")
    if not any(j["evidence"].startswith("presentation-suggest:") for j in e.read("adjustments")):
        from . import suggest as S
        if S.suggest(e):
            nxt.append("presentation-suggest finds reclasses not raised yet: run `presentation-suggest`, then `--propose`.")
    if any(c["check_id"].startswith("tax.workpaper.") and c["status"] in ("fail", "pending") for c in checks):
        nxt.append("Tax expense doesn't agree to the workpaper: run `tax compute --propose` again, then get the journal approved.")
    liq = [c for c in checks if c["check_id"].startswith("ar.liquidation.") and c["status"] == "pending"]
    if liq:
        nxt.append(f"{len(liq)} debtor(s) in liquidation not written off: run `bad-debts` and raise the write-off "
                   "journal (with GST bad debt relief) or record why a recovery is expected.")
    waiting = [j["journal_id"] for j in J.pending(e) if j["status"] != "draft"]
    if waiting:
        nxt.append(f"{len(waiting)} journal(s) wait for a reviewer ({', '.join(waiting)}): the reviewer approves or rejects "
                   "them on the review page's Journals tab and exports the review (load it with `points import`), "
                   "or tells you in their own words. Tell the person both ways.")
    drafts = [j["journal_id"] for j in J.pending(e) if j["status"] == "draft"]
    if drafts:
        nxt.append(f"Draft journals need this year's amounts: amend or withdraw {', '.join(drafts)}.")
    if not prev:
        nxt.append("First run: if you haven't yet, work through the year-end-adjustments skill checklist before the full draft.")
    out({"run": run, "checks": summ, "next_steps": nxt, "next_skill": next_step(e),
         "failing": [f"{c['area']}: {c['description']} ({c['detail']})" for c in checks if c["status"] == "fail"],
         "pending": [f"{c['area']}: {c['description']} ({c['detail']})" for c in checks if c["status"] == "pending"],
         "moved": len(changes["moved"]) if changes else 0, "signoffs_cleared": cleared,
         "review_page": str(page), "statements": str(od / "statements.html"),
         "workpaper": str(e.path("workpaper.xlsx")),
         "change_report": str(e.path("04_outputs", f"change_report_{prev.split('_')[0]}_to_{run.split('_')[0]}.md")) if prev else None})


def cmd_signoff(a):
    """``signoff``: sign off a statement or note at the latest run.

    The sign-off stores a fingerprint of the section, so it clears if any
    number or wording in that section changes in a later run.

    Args:
        a: Parsed arguments: ``section`` (such as ``bs`` or ``note.ppe``).
            ``--who`` must be the reviewer's own name.

    Raises:
        SystemExit: If there are no runs, ``--who`` isn't a named person, or
            the section doesn't exist.
    """
    e = eng_of(a)
    run = e.latest_run()
    if not run:
        raise SystemExit("Nothing to sign off yet.")
    if not is_person(a.who):
        raise SystemExit("Sign-off must be by a named person, and only when they have said they've reviewed it.")
    figs = [f for f in e.read("figures") if f["run"] == run]
    notes = [n for n in e.read("disclosures") if any(f["statement"] == f"note.{n['note_id']}" for f in figs)]
    fps = section_fingerprints(figs, section_extras(e, notes))
    if a.section not in fps:
        raise SystemExit(f"Unknown section {a.section}. Sections: {', '.join(sorted(fps))}")
    from .points import live
    open_pts = live(e, a.section)
    if open_pts:
        raise SystemExit(f"{a.section} has review points that aren't cleared: "
                         + "; ".join(f"{p['point_id']} ({p['status']}) {p['text'][:70].rstrip('.')}" for p in open_pts)
                         + ". Answer them (`points respond`) and have the reviewer clear them first.")
    rows = [s for s in e.read("signoffs") if s["section"] != a.section]
    rows.append({"section": a.section, "by": a.who, "on": today(), "run": run, "fingerprint": fps[a.section]})
    e.write("signoffs", rows)
    e.log(a.who, "signoff", f"{a.section} at {run}")
    out(rows[-1])


def cmd_entity_set(a):
    """``entity-set``: set an entity's currency or ownership, or the presentation currency.

    Args:
        a: Parsed arguments: ``--entity``, ``--currency``, ``--ownership`` and
            ``--presentation-currency``.
    """
    from .consol import set_entity
    prof = set_entity(eng_of(a), a.entity, a.who, a.currency, a.ownership, a.presentation_currency, a.type)
    out({"presentation_currency": prof.get("presentation_currency", "NZD"), "entities": prof["entities"]})


def cmd_fx(a):
    """``fx``: record or list translation rates for a foreign subsidiary.

    Args:
        a: Parsed arguments: ``action`` (set or list), ``--entity``, ``--closing``,
            ``--average``, ``--historical ACCOUNT=RATE`` (repeatable), ``--amount
            ACCOUNT=AMOUNT`` (repeatable), ``--inverse`` and ``--source``.
    """
    from .fx import foreign_entities, set_rates
    e = eng_of(a)
    if a.action == "list":
        out({"foreign_entities": foreign_entities(e), "rates": e.read("fx_rates"),
             "convention": f"{e.profile().get('presentation_currency', 'NZD')} per one unit of the entity's currency"})
        return
    if not a.entity:
        raise SystemExit("fx set needs --entity.")
    rows = set_rates(e, a.entity, a.who, a.closing, a.average, a.historical, a.amount, a.inverse, a.source or "",
                     a.opening, a.opening_cash)
    out({"entity": a.entity, "rates": rows,
         "convention": f"{e.profile().get('presentation_currency', 'NZD')} per one unit of {foreign_entities(e)[a.entity]}",
         "next": "Run `run --pro-forma`: the fx.* checks show the translation and any equity account still at the closing rate."})


def cmd_nci(a):
    """``nci``: show (or with ``--propose`` raise) the NCI share of each partly owned subsidiary's profit.

    Args:
        a: Parsed arguments: ``--entity`` and ``--propose``.
    """
    from .consol import adjustment_lists, nci_workings, partly_owned, propose, set_adjustments
    e = eng_of(a)
    if not partly_owned(e):
        raise SystemExit("No partly owned subsidiaries. Set ownership with `entity-set --entity <code> --ownership 0.75`.")
    if a.include or a.exclude:
        if not a.entity:
            raise SystemExit("--include and --exclude need --entity.")
        set_adjustments(e, a.entity, a.who, a.include or [], a.exclude or [])
    res = build(e, "pro-forma", include_proposed=True)
    if a.propose:
        out(propose(e, a.who, res["leaves"], a.entity))
    else:
        out({ent: nci_workings(res["leaves"], ent, sh, *adjustment_lists(e, ent))
             for ent, sh in partly_owned(e).items() if not a.entity or ent == a.entity})


def cmd_bad_debts(a):
    """``bad-debts``: list debtors that a received document says are in liquidation, with the write-off workings.

    Args:
        a: Parsed command-line arguments.
    """
    from .baddebts import find
    rows = find(eng_of(a))
    for r in rows:
        r["suggested_journal"] = (
            f"journal add --type correcting --entity {r['entity']} --reason \"Write off {r['debtor']} (in liquidation) as a "
            f"bad debt, with GST bad debt relief\" --line {r['entity']}:<bad debts expense>:{r['balance'] - r['gst_relief']:.2f} "
            f"--line {r['entity']}:<GST account>:{r['gst_relief']:.2f} --line {r['entity']}:<trade debtors>:{-r['balance']:.2f} "
            "--evidence <liquidator's notice doc id>  (not GST-registered, or payments basis: no GST line; reverse any "
            "provision already made for it)")
    out({"debtors_in_liquidation": rows,
         "rule": "Write off by balance date: a provision gets no tax deduction and no GST bad debt relief. Keep a specific "
                 "allowance only if a recovery is still expected, and record why."})


def cmd_status(a):
    """``status``: print where the engagement is up to.

    Covers documents, missing TBs, outstanding requests, journals waiting for
    approval, the latest run's check counts, sign-offs and whether they still
    hold, and whether the frozen versions are unchanged.

    Args:
        a: Parsed command-line arguments.
    """
    e = eng_of(a)
    prof = e.profile()
    docs = current_docs(e)
    tbs = {d["entity"] for d in docs if d["doc_type"] == "tb"}
    missing_tb = [x["code"] for x in prof["entities"] if x["code"] not in tbs] if "GROUP" not in tbs else []
    run = e.latest_run()
    chk = [c for c in e.read("checks") if c["run"] == run] if run else []
    summ = {}
    for c in chk:
        summ[c["status"]] = summ.get(c["status"], 0) + 1
    out({"client": prof["client"], "balance_date": prof["balance_date"], "current_documents": len(docs),
         "missing_tbs": missing_tb, "ready_to_draft": not missing_tb,
         "outstanding_requests": [r["item"] + (f" ({r['entity']})" if r["entity"] else "") for r in R.outstanding(e)],
         "journals_waiting": [f"{j['journal_id']} {j['status']}" for j in J.pending(e)],
         "latest_run": run, "latest_checks": summ, "runs": e.runs(),
         "tb_conflicts": tb_conflicts(e),
         "signoffs": [{"section": s["section"], "by": s["by"], "on": s["on"], "run": s["run"],
                       "still_valid": bool(s["fingerprint"])} for s in e.read("signoffs")],
         "version_integrity": verify_versions(e),
         "next": next_step(e)})


def cmd_review(a):
    """``review``: rebuild the review page (``review.html`` at the engagement root) without a new version.

    Use after review points are loaded or answered, or when journals or documents change status, so the
    page shows the register as it is now. The statements and checks are still the latest run's.

    Args:
        a: Parsed arguments: ``--start`` for the figure the page opens on.
    """
    e = eng_of(a)
    page = build_root_page(e, a.start)
    out({"review_page": str(page), "run": e.latest_run(),
         "open_points": len([p for p in e.read("review_points") if p["status"] in ("open", "responded")])})


def cmd_points(a):
    """``points``: the reviewer's review points (import from the review page, list, answer, clear).

    Args:
        a: Parsed arguments: ``action`` and its options (``--file``, ``--id``, ``--text``, ``--ref``,
            ``--open``, ``--section``).

    Raises:
        SystemExit: If a required option is missing.
    """
    from . import points as P
    e = eng_of(a)
    if a.action == "list":
        rows = e.read("review_points")
        reps = e.read("review_point_replies")
        if a.open:
            rows = [r for r in rows if r["status"] in P.LIVE]
        if a.section:
            rows = [r for r in rows if r["section"] == a.section]
        out([{**r, "replies": [x for x in reps if x["point_id"] == r["point_id"]]} for r in rows])
        return
    if a.action == "import":
        if not a.file:
            raise SystemExit("points import needs --file (the file exported from the review page).")
        res = P.import_file(e, a.file, a.who)
    else:
        if not a.id:
            raise SystemExit(f"points {a.action} needs --id (such as RP001).")
        if a.action == "respond":
            if not a.text:
                raise SystemExit("points respond needs --text: what was done, or why nothing needs doing.")
            res = P.respond(e, a.id, a.text, a.who, a.ref or "")
        else:
            res = P.close(e, a.id, a.who, "cleared" if a.action == "clear" else "withdrawn")
    page = build_root_page(e) if e.latest_run() else None
    out({"result": res, "review_page": str(page) if page else None,
         "open_points": [f"{p['point_id']} ({p['status']})" for p in P.live(e)]})


def cmd_export(a):
    """``export``: write a saved version's statements as a Word document.

    The file is made by code from the version's frozen statements and read back to check it holds the same
    numbers. Wording changes are made in the engagement (template or note wording) and a new run, never in
    the Word file.

    Args:
        a: Parsed arguments: ``--docx`` and ``--version`` (``v4``; the latest run if not given).

    Raises:
        SystemExit: If there are no runs, or the version isn't found.
    """
    from .export import to_docx
    e = eng_of(a)
    runs = e.runs()
    if not runs:
        raise SystemExit("No runs yet. Run the compilation first.")
    run = runs[-1]
    if a.version:
        run = next((r for r in runs if r == a.version or r.split("_")[0] == a.version), None)
        if not run:
            raise SystemExit(f"No version {a.version}. Versions: {', '.join(r.split('_')[0] for r in runs)}")
    tag = run.split("_")[0]
    name = re.sub(r"\W+", "_", e.profile()["client"]).strip("_")
    res = to_docx(e, run, e.path("04_outputs", tag, f"{name}_financial_statements_{tag}.docx"), a.who)
    res["note"] = ("Made from the saved version, numbers checked. Make wording changes in the engagement and run "
                   "again, then export the new version; edits made only in Word aren't in the records.")
    out(res)


def cmd_compare(a):
    """``compare``: print the change report between two runs.

    Args:
        a: Parsed arguments: ``old`` and ``new`` run folder names.
    """
    out(change_report(eng_of(a), a.old, a.new))


def main(argv=None):
    """Parse the command line and run the chosen command.

    Args:
        argv: Arguments to parse. Defaults to ``sys.argv[1:]``.
    """
    p = argparse.ArgumentParser(prog="comp", description="Financial statement compilation engine")
    p.add_argument("--who", default="preparer", help="Name of the person (or 'agent:<skill>') doing this")
    sub = p.add_subparsers(dest="cmd", required=True)

    def sp(name, fn, help_):
        """Add a sub-command that takes the engagement folder as its first argument.

        Args:
            name: Command name.
            fn: Function that runs the command.
            help_: Help text.

        Returns:
            argparse.ArgumentParser: The sub-command's parser, for adding options.
        """
        s = sub.add_parser(name, help=help_)
        s.add_argument("engagement", help="Engagement folder")
        s.set_defaults(fn=fn)
        return s

    s = sp("init", cmd_init, "Create an engagement folder")
    s.add_argument("--client", required=True); s.add_argument("--balance-date", required=True)
    s.add_argument("--framework", default="special-purpose")
    s.add_argument("--entities", required=True, help='CODE=Name;CODE2=Name 2')
    s.add_argument("--parent"); s.add_argument("--materiality", type=float, default=0)
    s.add_argument("--template"); s.add_argument("--tb-supplied-as", choices=["entity", "group"])
    s = sp("cash-flow", cmd_cash_flow, "Include or omit the statement of cash flows")
    s.add_argument("mode", choices=["include", "omit", "auto"])
    sp("py-template", cmd_py_template, "Write the PY figures template to fill from last year's statements")
    s = sp("py-load", cmd_py_load, "Load PY figures"); s.add_argument("file")
    s = sp("intake", cmd_intake, "Log a document received")
    s.add_argument("file"); s.add_argument("--family", required=True)
    s.add_argument("--type", required=True, choices=["tb", "schedule", "journal", "evidence", "py"])
    s.add_argument("--entity"); s.add_argument("--schedule-type"); s.add_argument("--period-end")
    s.add_argument("--extracted", help="CSV extracted from a PDF or scan"); s.add_argument("--sheet"); s.add_argument("--received")
    s = sp("doc-status", cmd_doc_status, "Accept, reject or supersede a document version")
    s.add_argument("doc_id"); s.add_argument("version"); s.add_argument("status", choices=["current", "rejected", "superseded"])
    s.add_argument("--reason", required=True)
    s = sp("doc-link", cmd_doc_link, "Say which note an evidence document supports")
    s.add_argument("doc_id"); s.add_argument("version"); s.add_argument("--schedule-type", required=True)
    s = sp("doc-diff", cmd_doc_diff, "Compare two versions of a document"); s.add_argument("doc_id"); s.add_argument("old"); s.add_argument("new")
    sp("docs", cmd_docs, "List documents and versions")
    sp("tb-check", cmd_tb_check, "Check TBs: balance, mapping, opening RE, intercompany")
    s = sp("map-suggest", cmd_map_suggest, "Suggest mappings for unmapped accounts")
    s.add_argument("--apply", action="store_true"); s.add_argument("--per-entity", action="store_true")
    s = sp("map-set", cmd_map_set, "Map an account")
    s.add_argument("account"); s.add_argument("statement_line"); s.add_argument("--entity"); s.add_argument("--name")
    s.add_argument("--note-line")
    s.add_argument("--cf-role", choices=["", "re_opening", "dividends", "dep_rou", "dep_intangibles", "dep_ppe"],
                   help="re_opening, dividends; or which asset a depreciation account belongs to (cash flow)")
    s = sp("note-add", cmd_note_add, "Add a note (and its schedule type) to the disclosure catalogue")
    s.add_argument("note_id"); s.add_argument("--title", required=True); s.add_argument("--statement-line")
    s.add_argument("--schedule-type"); s.add_argument("--layout", choices=["long", "wide"]); s.add_argument("--desc-col")
    s.add_argument("--category-col"); s.add_argument("--amount-col"); s.add_argument("--category-cols")
    s.add_argument("--include-rule", default="if_balance", choices=["always", "if_balance", "if_py", "include", "exclude"])
    s.add_argument("--request-item"); s.add_argument("--narrative"); s.add_argument("--checks")
    s.add_argument("--movement-cols", help="Movement rows under the note's table, e.g. opening|additions|disposals|depreciation "
                                           "(kept from the existing note if not given; blank for none)")
    s = sp("journal", cmd_journal, "Adjustments register")
    s.add_argument("action", choices=["add", "amend", "withdraw", "approve", "reject", "rollforward", "report", "list"])
    s.add_argument("--id"); s.add_argument("--type", choices=list(J.TYPES)); s.add_argument("--reason")
    s.add_argument("--line", action="append"); s.add_argument("--evidence"); s.add_argument("--entity")
    s.add_argument("--file"); s.add_argument("--dry-run", action="store_true")
    s = sp("presentation-suggest", cmd_presentation_suggest, "Work out this year's presentation reclassifications")
    s.add_argument("--code"); s.add_argument("--propose", action="store_true")
    s = sp("tb", cmd_tb, "Adjusted TB, optionally pro forma with proposed journals")
    s.add_argument("--include-proposed", action="store_true"); s.add_argument("--entity"); s.add_argument("--csv")
    s = sp("tax", cmd_tax, "Income tax workpaper and journal")
    s.add_argument("action", choices=["set", "show", "compute"]); s.add_argument("--entity")
    s.add_argument("--kind"); s.add_argument("--item"); s.add_argument("--amount"); s.add_argument("--propose", action="store_true")
    s = sp("lease", cmd_lease, "Lease or hire purchase calculator")
    s.add_argument("--name", required=True); s.add_argument("--type", choices=["lease", "hire-purchase"], default="lease")
    s.add_argument("--payment", type=float); s.add_argument("--principal", type=float, help="Amount financed")
    s.add_argument("--payments", type=int, required=True, help="Number of payments over the whole term")
    s.add_argument("--rate", type=float, required=True, help="Annual rate as a fraction, e.g. 0.065")
    s.add_argument("--start", required=True, help="Commencement date YYYY-MM-DD")
    s.add_argument("--frequency", choices=["monthly", "quarterly", "annual"], default="monthly")
    s.add_argument("--timing", choices=["advance", "arrears"], required=True)
    s.add_argument("--remeasure", action="append", help="YYYY-MM-DD=NEW PAYMENT (rent review at the same rate)")
    s = sp("explain", cmd_explain, "Record an explanation for a check or reconciling difference")
    s.add_argument("check_id"); s.add_argument("text")
    s = sp("requests", cmd_requests, "Client information requests")
    s.add_argument("action", choices=["build", "outstanding", "mark"]); s.add_argument("--id")
    s.add_argument("--status", choices=["outstanding", "received", "not needed", "chased"])
    s = sp("run", cmd_run, "Build statements, run every check, save a new version and the review page")
    s.add_argument("--label", default="draft"); s.add_argument("--start", help="Figure the review page opens on")
    s.add_argument("--pro-forma", action="store_true", help="Preview with proposed journals; saves nothing")
    s = sp("signoff", cmd_signoff, "Sign off a statement or note"); s.add_argument("section")
    s = sp("review", cmd_review, "Rebuild the review page at the engagement root (no new version)")
    s.add_argument("--start", help="Figure the review page opens on")
    s = sp("export", cmd_export, "Write a saved version's statements as a Word document")
    s.add_argument("--docx", action="store_true", help="Word document (the only format for now)")
    s.add_argument("--version", help="Version to export, such as v4 (default: the latest run)")
    s = sp("points", cmd_points, "Review points: import from the review page, list, respond, clear, withdraw")
    s.add_argument("action", choices=["import", "list", "respond", "clear", "withdraw"])
    s.add_argument("--file", help="The file exported from the review page (import)")
    s.add_argument("--id", help="Point id, such as RP001"); s.add_argument("--text", help="The answer (respond)")
    s.add_argument("--ref", help="What resolves it: a journal, document or run (respond)")
    s.add_argument("--open", action="store_true", help="Only points not cleared (list)")
    s.add_argument("--section", help="Only points in this section, such as bs or note.ppe (list)")
    sp("status", cmd_status, "Where the engagement is up to, and the next skill to load")
    s = sp("entity-set", cmd_entity_set, "Set an entity's currency or the group's ownership of it")
    s.add_argument("--entity"); s.add_argument("--currency"); s.add_argument("--ownership", type=float)
    s.add_argument("--presentation-currency")
    s.add_argument("--type", choices=["company", "ltc", "trust", "partnership", "sole-trader"])
    s = sp("fx", cmd_fx, "Translation rates for a foreign subsidiary")
    s.add_argument("action", choices=["set", "list"]); s.add_argument("--entity")
    s.add_argument("--closing", type=float); s.add_argument("--average", type=float)
    s.add_argument("--historical", action="append", help="ACCOUNT=RATE for an equity account or dividend")
    s.add_argument("--amount", action="append", help="ACCOUNT=AMOUNT: fixed translated balance, debit positive")
    s.add_argument("--inverse", action="store_true", help="Rates are entity currency per one presentation currency unit")
    s.add_argument("--opening", type=float, help="Last year's closing rate, for the effect of exchange rates on cash")
    s.add_argument("--opening-cash", type=float, help="The entity's cash at the start of the year, in its own currency")
    s.add_argument("--source")
    s = sp("nci", cmd_nci, "Non-controlling interest share of partly owned subsidiaries")
    s.add_argument("--entity"); s.add_argument("--propose", action="store_true")
    s.add_argument("--include", action="append", help="Journal ID to count as a fair value adjustment shared with NCI")
    s.add_argument("--exclude", action="append", help="Journal ID never to count as a fair value adjustment")
    sp("bad-debts", cmd_bad_debts, "Debtors in liquidation and the write-off journal for each")
    s = sp("compare", cmd_compare, "Change report between two runs"); s.add_argument("old"); s.add_argument("new")
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
