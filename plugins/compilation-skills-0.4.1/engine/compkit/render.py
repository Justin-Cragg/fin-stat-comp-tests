"""Render the statements document from the engagement template. No number is typed: each cell
carries data-fig with the figure id, and the displayed value is the rounded figure.
Casting is then re-checked on the displayed, rounded numbers."""
from __future__ import annotations

import datetime as _dt
import html
import re

from .build import EQ_ROWS, applicable_notes, equity_columns, eq_key, only_if_ids, statement_lines, structure

MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September",
          "October", "November", "December"]


def long_date(iso: str) -> str:
    """Write an ISO date the way it appears in the statements.

    Args:
        iso: A date in ``YYYY-MM-DD`` form.

    Returns:
        str: The date as ``"31 March 2026"``.

    Raises:
        ValueError: If ``iso`` is not a valid date.
    """
    d = _dt.date.fromisoformat(iso)
    return f"{d.day} {MONTHS[d.month - 1]} {d.year}"


def money(v: float, rounding: int = 1) -> str:
    """Format an amount for display in a statement.

    Args:
        v: The amount.
        rounding: Display rounding unit, such as 1 or 1000. Defaults to 1.

    Returns:
        str: ``"-"`` for zero, thousands-separated digits for positives, and
        brackets for negatives, such as ``"(1,234)"``.
    """
    r = round_disp(v, rounding)
    if r == 0:
        return "-"
    s = f"{abs(r):,.0f}"
    return f"({s})" if r < 0 else s


def round_disp(v: float, rounding: int = 1) -> int:
    """Round an amount for display, half away from zero.

    This is the accounting convention (2.5 to 3 and -2.5 to -3). Python's
    ``round()`` rounds half to even, which would differ.

    Args:
        v: The amount.
        rounding: Display rounding unit. Defaults to 1.

    Returns:
        int: The rounded amount, a multiple of ``rounding``.
    """
    from decimal import ROUND_HALF_UP, Decimal
    d = Decimal(repr(float(v))) / Decimal(rounding)
    return int(d.quantize(Decimal(1), rounding=ROUND_HALF_UP)) * rounding


def context(prof: dict) -> dict:
    """Build the placeholder values used to fill template text.

    Args:
        prof: The engagement profile.

    Returns:
        dict: Values for ``{client}``, ``{balance_date_long}``,
        ``{prior_balance_date_long}``, ``{year}``, ``{prior_year}``,
        ``{framework}`` and ``{entities}``.
    """
    return {
        "client": prof["client"],
        "balance_date_long": long_date(prof["balance_date"]),
        "prior_balance_date_long": long_date(prof["prior_balance_date"]),
        "year": str(prof["year"]),
        "prior_year": str(prof["year"] - 1),
        "framework": prof["framework"],
        "entities": ", ".join(e["name"] for e in prof["entities"]),
    }


def fill(text: str, ctx: dict) -> str:
    """Replace ``{name}`` placeholders in template text, HTML-escaping each value.

    Args:
        text: Template text.
        ctx: Placeholder values, from ``context``.

    Returns:
        str: The filled text. Unknown placeholders are left as they are so
        the proofing check can find them.
    """
    return re.sub(r"\{(\w+)\}", lambda m: html.escape(ctx.get(m.group(1), m.group(0))), text)


LIT_PH = re.compile(r"\{lit:([^{}]+)\}")   # a number deliberately typed (a threshold, a resolution amount): proofing skips it
FIG_PH = re.compile(r"\{fig:([a-z0-9_.\-]+)((?::(?:cy|py|signed))*)\}")


def prose_money(v: float, rounding: int = 1, signed: bool = False) -> str:
    """Format an amount for a sentence, in house style ("$24,000").

    Args:
        v: The amount.
        rounding: Display rounding unit.
        signed: Show a negative amount in brackets, "($24,000)". By default the
            sign is dropped, because a sentence says "income tax expense of $19,235".

    Returns:
        str: The amount, or ``"nil"`` when it rounds to zero.
    """
    r = round_disp(v, rounding)
    if r == 0:
        return "nil"
    s = f"${abs(r):,.0f}"
    return f"({s})" if signed and r < 0 else s


def fill_figs(text: str, figs: dict, rounding: int = 1) -> str:
    """Replace figure placeholders in note or block wording with the run's numbers.

    ``{fig:pl.pbt}`` is this year's figure, ``{fig:pl.pbt:py}`` last year's, and
    ``:signed`` keeps brackets for a negative. ``{lit:45,000}`` prints the text as it is and tells
    proofing the number is deliberately typed. Each number is wrapped in a span
    carrying ``data-fig``, so it traces like a table cell and proofing knows it
    wasn't typed. An unknown figure becomes ``[missing figure <id>]``, which
    proofing flags.

    Args:
        text: Template text.
        figs: The run's figures keyed by figure ID.
        rounding: Display rounding unit.

    Returns:
        str: The text with every figure placeholder filled.
    """
    def sub(m):
        fid, opts = m.group(1), m.group(2).split(":")
        period = "py" if "py" in opts else "cy"
        f = figs.get(fid)
        if not f:
            return f"[missing figure {fid}]"
        return (f'<span class="fig" data-fig="{fid}" data-period="{period}">'
                f'{prose_money(f[period], rounding, "signed" in opts)}</span>')
    text = LIT_PH.sub(lambda m: f'<span class="fig" data-lit="1">{m.group(1)}</span>', text)
    return FIG_PH.sub(sub, text)


def render(eng, run: str, result: dict) -> tuple[str, list[dict]]:
    """Render the full statements document for one run and check it.

    Builds the cover, directory, primary statements, statement of changes in
    equity, cash flow statement, notes and compilation report from the
    engagement template. Lines and notes with nothing in either year are
    hidden. Every number cell carries ``data-fig`` with its figure ID and shows
    the rounded figure, so no number is typed. Casting and reference checks
    are then run on the displayed numbers.

    Args:
        eng: The engagement.
        run: Run tag, written onto the document.
        result: Build result with ``figures`` (each with ``cy``, ``py`` and
            ``has_py``) and ``links``.

    Returns:
        tuple[str, list[dict]]: The document HTML, and check rows for casting
        and references.
    """
    prof = eng.profile()
    st = structure(eng)
    ctx = context(prof)
    rnd = int(prof.get("rounding") or 1)
    figs = {f["figure_id"]: f for f in result["figures"]}
    links = result["links"]
    lines = statement_lines(st)
    checks = []
    notes = applicable_notes(eng, figs, {k: v["py"] for k, v in figs.items() if v.get("has_py")})
    note_no = {n["note_id"]: i for i, n in enumerate(notes, 2)}  # note 1 = accounting policies

    def cell(fid, period):
        """Render one number cell.

        Args:
            fid: Figure ID.
            period: ``"cy"`` or ``"py"``.

        Returns:
            str: A ``<td>`` with the figure ID and period as data attributes. A
            missing figure shows as zero.
        """
        f = figs.get(fid)
        v = 0 if not f else (f["cy"] if period == "cy" else f["py"])
        return f'<td class="n" data-fig="{fid}" data-period="{period}">{money(v, rnd)}</td>'

    def visible(fid):
        """Tell whether a figure has anything to show in either year.

        Args:
            fid: Figure ID.

        Returns:
            bool: True if the figure exists and either year is at least 0.5 either
            side of zero. Falsy if the figure doesn't exist.
        """
        f = figs.get(fid)
        return f and (abs(f["cy"]) >= 0.5 or abs(f["py"]) >= 0.5)

    parts = [f'<article class="fs" data-run="{run}">']
    tpl = eng.path("05_template")

    def block(name):
        """Load and fill one template block.

        Args:
            name: Block file name without ``.html``, such as ``"cover"``.

        Returns:
            str: The filled block HTML, or blank if the template has no such block.
        """
        p = tpl / "blocks" / f"{name}.html"
        return fill(fill_figs(p.read_text(encoding="utf-8"), figs, rnd), ctx) if p.exists() else ""

    parts.append(f'<section class="page cover">{block("cover")}</section>')
    if (tpl / "blocks" / "directory.html").exists():
        parts.append(f'<section class="page">{block("directory")}</section>')

    head = (f'<thead><tr><th></th><th class="noteh">Note</th><th class="n">{ctx["year"]}<br>$</th>'
            f'<th class="n">{ctx["prior_year"]}<br>$</th></tr></thead>')

    for s in st["statements"]:
        rows = []
        pending_headings = []
        for l in s["lines"]:
            if "heading" in l:
                pending_headings.append(l["heading"])
                continue
            if not visible(l["id"]) or not all(visible(d) for d in only_if_ids(l)):
                continue
            for h in pending_headings:
                rows.append(f'<tr class="h"><td colspan="4">{html.escape(h)}</td></tr>')
            pending_headings = []
            nref = ""
            nid = l.get("note")
            if nid and nid in note_no:
                nref = str(note_no[nid])
            cls = "total" if "total" in l else ""
            rows.append(f'<tr class="{cls}"><td>{html.escape(l["label"])}</td><td class="noteref" data-note-ref="{nref}">{nref}</td>'
                        f'{cell(l["id"], "cy")}{cell(l["id"], "py")}</tr>')
        title = s.get("title_with_oci") if s.get("title_with_oci") and visible("pl.oci") else s["title"]
        parts.append(f'<section class="page statement" id="st-{s["id"]}"><h2>{html.escape(title)}</h2>'
                     f'<p class="sub">{fill(s.get("subtitle", ""), ctx)}</p><table>{head}<tbody>{"".join(rows)}</tbody></table></section>')
        if s["id"] == "pl":
            parts.append(render_equity(figs, cell, head, ctx, st, lines, rnd))

    from .build import cash_flow_omitted
    if cash_flow_omitted(prof, [k for k, v in figs.items() if v.get("has_py")]) and not any(k.startswith("cf.") for k in figs):
        pass   # last year had no cash flow statement, so none is presented
    elif any(k.startswith("cf.") for k in figs):
        parts.append(render_cf(figs, cell, head, ctx))
    else:
        parts.append('<section class="page statement" id="st-cf"><h2>Statement of Cash Flows</h2>'
                     '<p class="pending">Pending: needs prior year balance sheet figures.</p></section>')

    parts.append(f'<section class="page notes" id="notes"><h2>Notes to the financial statements</h2>'
                 f'<p class="sub">For the year ended {ctx["balance_date_long"]}</p>'
                 f'<div class="note" id="note-policies"><h3>1. Statement of accounting policies</h3>{block("policies")}</div>')
    for n in notes:
        no = note_no[n["note_id"]]
        narrative = ""
        if n.get("narrative"):
            p = tpl / "notes" / n["narrative"]
            if p.exists():
                narrative = fill(fill_figs(p.read_text(encoding="utf-8"), figs, rnd), ctx)
        rows = []
        nfigs = [f for f in result["figures"] if f["statement"] == f"note.{n['note_id']}" and f["kind"] == "note_line"]
        for f in nfigs:
            if not visible(f["figure_id"]):
                continue
            rows.append(f'<tr><td>{html.escape(f["label"])}</td><td></td>{cell(f["figure_id"], "cy")}{cell(f["figure_id"], "py")}</tr>')
        table = ""
        if rows:
            tid = f"note.{n['note_id']}.total"
            table = (f'<table>{head.replace(">Note<", "><")}<tbody>{"".join(rows)}'
                     f'<tr class="total"><td>Total</td><td></td>{cell(tid, "cy")}{cell(tid, "py")}</tr></tbody></table>')
            table += movement_table(n["note_id"], figs, cell, ctx)
        parts.append(f'<div class="note" id="note-{n["note_id"]}" data-note="{n["note_id"]}"><h3>{no}. {html.escape(n["title"])}</h3>'
                     f'{narrative}{table}</div>')
    parts.append("</section>")
    if (tpl / "blocks" / "compilation_report.html").exists():
        parts.append(f'<section class="page">{block("compilation_report")}</section>')
    parts.append("</article>")
    doc = "\n".join(parts)

    checks += note_tie_checks(run, doc, lines, figs, links, notes, note_no, visible)
    checks += casting_checks(run, figs, links, rnd)
    checks += reference_checks(run, doc, note_no, notes)
    referenced = {l.get("note") for l in lines if l.get("note") and visible(l["id"])}
    unref = [n["title"] for n in notes if n.get("statement_line") and n["note_id"] not in referenced]
    checks.append({"run": run, "check_id": "ref.note_referenced", "area": "References",
                   "description": "Every note with numbers is referenced from its statement line",
                   "status": "fail" if unref else "pass", "detail": ", ".join(unref), "figure_id": ""})
    return doc, checks


def movement_table(nid, figs, cell, ctx):
    """Render a note's movement in carrying amount (opening, additions less disposals, depreciation, closing).

    Shown for the current year only, and only when the build made the movement (``note.<id>.mv.*``).
    Additions less disposals is left out when it is nil.

    Args:
        nid: Note ID.
        figs: Figures keyed by figure ID.
        cell: The number-cell renderer from ``render``.
        ctx: Placeholder values, from ``context``.

    Returns:
        str: The table HTML, or blank.
    """
    pre = f"note.{nid}.mv."
    if pre + "closing" not in figs:
        return ""
    rows = []
    for r in ("opening", "additions", "depreciation", "closing"):
        f = figs.get(pre + r)
        if not f or (r == "additions" and abs(f["cy"]) < 0.5):
            continue
        rows.append(f'<tr class="{"total" if r == "closing" else ""}"><td>{html.escape(f["label"])}</td>{cell(pre + r, "cy")}</tr>')
    return (f'<table class="movement"><thead><tr><th>Movement in carrying amount</th><th class="n">{ctx["year"]}<br>$</th>'
            f'</tr></thead><tbody>{"".join(rows)}</tbody></table>')


def note_tie_checks(run, doc, lines, figs, links, notes, note_no, visible):
    """Check that every note reference on a statement line points at a note that shows that amount.

    A line in the note's own group of statement lines ties through the note total (``note.<id>.ties``). Any
    other line needs a figure in the note: the line's ``note_fig`` in the template (``-`` in front to flip
    the sign), else, for a depreciation line whose ``cf_asset`` is in the note's group, the note's
    depreciation movement, else the line's own figure used in the note's wording. A line that ties is linked
    to the note figure (``note_tie``) so the review page can show the tie.

    Args:
        run: Run tag for the check rows.
        doc: The rendered document HTML.
        lines: Statement lines from ``statement_lines``.
        figs: Figures keyed by figure ID.
        links: The run's link rows; tie links are added to it.
        notes: The notes included in the document.
        note_no: Note ID mapped to its displayed note number.
        visible: Tells whether a figure is shown.

    Returns:
        list[dict]: One ``ref.<line>.ties`` check per line that references a note outside its group.
    """
    out = []
    by_note = {n["note_id"]: n for n in notes}
    for l in lines:
        nid = l.get("note")
        if not nid or nid not in note_no or not visible(l["id"]) or "total" in l:
            continue
        n = by_note[nid]
        group = [x for x in (n.get("statement_line") or "").split("|") if x]
        if l["id"] in group:
            continue
        f = figs[l["id"]]
        cid = f"ref.{l['id']}.ties"
        refs = f"fig:{l['id']}|note:{nid}"
        desc = f"{f['label']}: agrees to note {note_no[nid]} ({n['title']})"
        target = l.get("note_fig") or ""
        sign = 1
        if target.startswith("-"):
            sign, target = -1, target[1:]
        if not target and l.get("cf_asset") in group and f"note.{nid}.mv.depreciation" in figs:
            target = f"note.{nid}.mv.depreciation"
        m = re.search(rf'<div class="note" id="note-{re.escape(nid)}".*?(?=<div class="note" |</section>)', doc, re.S)
        in_words = bool(m) and f'data-fig="{l["id"]}"' in m.group(0)
        if target and target in figs:
            t = sign * figs[target]["cy"]
            d = round(f["cy"] - t, 2)
            links.append({"run": run, "figure_id": l["id"], "child_id": target, "child_kind": "note_tie", "amount": round(t, 2)})
            out.append({"run": run, "check_id": cid, "area": "References", "description": desc,
                        "status": "pass" if abs(d) < 1 else "fail",
                        "detail": f"Statement {f['cy']:,.2f}, note ({figs[target]['label']}) {t:,.2f}"
                                  + (f", difference {d:,.2f}" if abs(d) >= 1 else ""),
                        "figure_id": l["id"], "refs": refs + f"|fig:{target}"})
        elif in_words:
            out.append({"run": run, "check_id": cid, "area": "References", "description": desc, "status": "pass",
                        "detail": f"{f['cy']:,.2f} is quoted in the note's wording", "figure_id": l["id"], "refs": refs})
        else:
            out.append({"run": run, "check_id": cid, "area": "References", "description": desc, "status": "pending",
                        "detail": (f"The line refers to note {note_no[nid]} but nothing in the note shows {f['cy']:,.2f}"
                                   + (f" (the template's note_fig {target} isn't in this run)" if target else "")
                                   + ". Show the amount in the note, set note_fig on the line, or take the reference off"),
                        "figure_id": l["id"], "refs": refs})
    return out


def render_equity(figs, cell, head, ctx, st=None, lines=None, rnd=1):
    """Render the statement of changes in equity.

    With the full workings (``eq.total.*``) it is a table with a column per equity line that has a balance
    (owners' total and non-controlling interests when there is an NCI) and the movements as rows; the prior
    year is shown above the current year when last year's statement was loaded. Without them it falls back
    to the retained earnings statement. Rows nil in every column are left out.

    Args:
        figs: Figures keyed by figure ID.
        cell: The number-cell renderer from ``render``.
        head: The table header HTML.
        ctx: Placeholder values, from ``context``.
        st: The template structure.
        lines: Statement lines from ``statement_lines``.
        rnd: Display rounding unit.

    Returns:
        str: The statement section HTML.
    """
    sub = f'<p class="sub">For the year ended {ctx["balance_date_long"]}</p>'
    if st is None or "eq.total.closing" not in figs:
        rows = []
        for fid in ("eq.re.opening", "eq.re.np", "eq.re.nci", "eq.re.div", "eq.re.closing"):
            f = figs.get(fid)
            if not f or (fid in ("eq.re.div", "eq.re.nci") and abs(f["cy"]) < 0.5 and abs(f["py"]) < 0.5):
                continue
            cls = "total" if fid.endswith("closing") else ""
            rows.append(f'<tr class="{cls}"><td>{html.escape(f["label"])}</td><td></td>{cell(fid, "cy")}{cell(fid, "py")}</tr>')
        return (f'<section class="page statement" id="st-eq"><h2>Statement of Changes in Equity</h2>'
                f'{sub}<table>{head}<tbody>{"".join(rows)}</tbody></table></section>')
    by_id = {l["id"]: l for l in lines}
    cols, owners = equity_columns(st, by_id)
    re_line = st.get("retained_earnings", "bs.re")
    keys = [(eq_key(c, re_line), by_id[c]["label"]) for c in cols]
    re_ids = {"opening": "eq.re.opening", "div": "eq.re.div", "closing": "eq.re.closing"}

    def fid_of(key, r):
        return re_ids[r] if key == "re" and r in re_ids else f"eq.{key}.{r}"

    def val(key, r, period):
        f = figs.get(fid_of(key, r))
        return f[period] if f else 0.0
    py_block = any(figs.get(f"eq.{k}.opening", {}).get("has_py") for k, _ in keys if k != "re")
    periods = (["py"] if py_block else []) + ["cy"]
    show = [(k, lab) for k, lab in keys
            if any(abs(val(k, r, p)) >= 0.5 for r, _ in EQ_ROWS for p in periods)]
    has_nci = any(by_id[c].get("cf") == "nci" for c in cols if eq_key(c, re_line) in {k for k, _ in show})
    shown_cols = [(k, lab) for k, lab in show if k in {eq_key(c, re_line) for c in owners}]
    if has_nci:
        shown_cols.append(("owners", "Attributable to owners of the parent"))
        shown_cols += [(k, lab) for k, lab in show if k not in {eq_key(c, re_line) for c in owners}]
    shown_cols.append(("total", "Total equity"))
    hdr = "".join(f'<th class="n">{html.escape(lab)}<br>$</th>' for _, lab in shown_cols)
    body = []
    for p in periods:
        yr = ctx["prior_year"] if p == "py" else ctx["year"]
        body.append(f'<tr class="h"><td colspan="{len(shown_cols) + 1}">{html.escape(str(yr))}</td></tr>')
        for r, label in EQ_ROWS:
            if r not in ("opening", "closing") and all(abs(val(k, r, p)) < 0.5 for k, _ in shown_cols):
                continue
            cls = "total" if r in ("tci", "closing") else ""
            if r in ("div", "other"):   # wording by type of entity, set in the build
                label = figs.get(f"eq.total.{r}", {}).get("label", label)
            tds = "".join(cell(fid_of(k, r), p) for k, _ in shown_cols)
            body.append(f'<tr class="{cls}"><td>{html.escape(label)}</td>{tds}</tr>')
    return (f'<section class="page statement" id="st-eq"><h2>Statement of Changes in Equity</h2>{sub}'
            f'<table class="eq"><thead><tr><th></th>{hdr}</tr></thead><tbody>{"".join(body)}</tbody></table></section>')


def render_cf(figs, cell, head, ctx):
    """Render the cash flow statement.

    Shows operating, investing and financing sections with their lines and
    totals, then net movement, opening and closing cash.

    Args:
        figs: Figures keyed by figure ID. Must include the ``cf.*`` totals.
        cell: The number-cell renderer from ``render``.
        head: The table header HTML.
        ctx: Placeholder values, from ``context``.

    Returns:
        str: The statement section HTML.

    Raises:
        KeyError: If a required cash flow total is missing.
    """
    rows = []
    for sec, title in (("operating", "Cash flows from operating activities"),
                       ("investing", "Cash flows from investing activities"),
                       ("financing", "Cash flows from financing activities")):
        rows.append(f'<tr class="h"><td colspan="4">{title}</td></tr>')
        for f in [f for f in figs.values() if f["parent"] == f"cf.{sec}"]:
            rows.append(f'<tr><td>{html.escape(f["label"])}</td><td></td>{cell(f["figure_id"], "cy")}{cell(f["figure_id"], "py")}</tr>')
        t = figs[f"cf.{sec}"]
        rows.append(f'<tr class="total"><td>{html.escape(t["label"])}</td><td></td>{cell(t["figure_id"], "cy")}{cell(t["figure_id"], "py")}</tr>')
    for fid in ("cf.net", "cf.opening", "cf.fx", "cf.closing"):
        if fid not in figs:
            continue
        rows.append(f'<tr class="{"total" if fid not in ("cf.opening", "cf.fx") else ""}"><td>{html.escape(figs[fid]["label"])}</td><td></td>{cell(fid, "cy")}{cell(fid, "py")}</tr>')
    return (f'<section class="page statement" id="st-cf"><h2>Statement of Cash Flows</h2>'
            f'<p class="sub">For the year ended {ctx["balance_date_long"]}</p><table>{head}<tbody>{"".join(rows)}</tbody></table></section>')


def casting_checks(run, figs, links, rnd):
    """Re-add every total from its displayed, rounded parts.

    Differences of up to two rounding units are reported as explained rounding
    differences; anything larger fails.

    Args:
        run: Run tag for the check rows.
        figs: Figures keyed by figure ID.
        links: Link rows for the run.
        rnd: Display rounding unit.

    Returns:
        list[dict]: Two check rows, ``cast.totals`` and ``cast.rounding``.
    """
    out = []
    kids: dict[str, list] = {}
    for l in links:
        if l["child_kind"] in ("figure", "figure_neg") and l["child_id"] in figs:
            kids.setdefault(l["figure_id"], []).append(l)
    issues, rounding, bad = [], [], []
    for fid, ls in kids.items():
        f = figs[fid]
        if f["kind"] not in ("total", "note_total", "cash_flow_total", "equity_total", "note_movement_total"):
            continue
        for period in ("cy", "py"):
            if period == "py" and not f.get("has_py"):
                continue
            shown = round_disp(f[period], rnd)
            parts = 0
            for l in ls:
                c = figs[l["child_id"]]
                sign = -1 if l["child_kind"] == "figure_neg" else 1
                parts += sign * round_disp(c[period], rnd)
            d = shown - parts
            if d == 0:
                continue
            (rounding if abs(d) <= 2 * rnd else issues).append(f"{f['label']} ({period.upper()}): shown {shown:,}, parts add to {parts:,}")
            bad.append(f"fig:{fid}")
    out.append({"run": run, "check_id": "cast.totals", "area": "Casting", "description": "Every total adds up from the numbers as displayed",
                "status": "fail" if issues else "pass", "detail": "; ".join(issues), "figure_id": "",
                "refs": "|".join(dict.fromkeys(bad))})
    out.append({"run": run, "check_id": "cast.rounding", "area": "Casting", "description": "No rounding differences in displayed totals",
                "status": "explained" if rounding else "pass",
                "detail": ("Rounding differences of up to $2, within firm rounding rule: " + "; ".join(rounding)) if rounding else "",
                "figure_id": ""})
    return out


def reference_checks(run, doc, note_no, notes):
    """Check note numbering and ``see note`` references in the document.

    Args:
        run: Run tag for the check rows.
        doc: The rendered document HTML.
        note_no: Note ID mapped to its displayed note number.
        notes: The notes included in the document.

    Returns:
        list[dict]: Two check rows, ``ref.note_order`` and ``ref.see_note``.
    """
    nums = sorted(note_no.values())
    seq_ok = nums == list(range(2, 2 + len(nums)))
    refs = re.findall(r"[Ss]ee note (\d+)", doc)
    bad = [r for r in refs if int(r) not in note_no.values() and int(r) != 1]
    return [
        {"run": run, "check_id": "ref.note_order", "area": "References", "description": "Notes are numbered in order",
         "status": "pass" if seq_ok else "fail", "detail": "", "figure_id": ""},
        {"run": run, "check_id": "ref.see_note", "area": "References", "description": "Every 'see note' reference points to a note that exists",
         "status": "fail" if bad else "pass", "detail": ", ".join(f"note {b}" for b in bad), "figure_id": ""},
    ]
