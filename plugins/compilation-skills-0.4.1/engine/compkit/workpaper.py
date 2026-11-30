"""The Excel workpaper every run writes: trial balances, journals, translation, eliminations, lead schedules and
checks in one workbook, with the totals and tie-outs as live formulas.

The workbook is output only. It is rebuilt from the run's own figures and the engagement's records each time,
and its sheets are protected (no password) so it isn't mistaken for a place to make changes: changes go
through the engine, and the next run writes a new workbook. Every formula cell has a matching engine figure
beside it, so a reviewer can see in Excel that the lead schedules, the consolidation and the statements tie.
"""
from __future__ import annotations

from collections import defaultdict
from pathlib import Path

from .store import Engagement, num

PENDING = ("draft", "proposed", "awaiting second approval")
MONEY = '#,##0.00;(#,##0.00);"-"'
RATE = "0.000000"


def _col(n: int) -> str:
    """Spreadsheet column letters for a 1-based column number.

    Args:
        n: Column number, 1 for A.

    Returns:
        str: The letters, such as ``"A"`` or ``"AB"``.
    """
    s = ""
    while n:
        n, r = divmod(n - 1, 26)
        s = chr(65 + r) + s
    return s


def _accounts(eng: Engagement, leaves: list[dict]) -> list[dict]:
    """Group the run's adjusted TB leaves into one row per entity and account.

    Args:
        eng: The engagement.
        leaves: The build's leaves (client TB lines, approved journal lines and translation leaves), already
            translated into the presentation currency.

    Returns:
        list[dict]: Rows with the client TB and approved journals in the entity's own currency, the rate, the
        translated balance, eliminations, proposed journals not in the figures, and the statement and note
        lines, sorted by entity and account.
    """
    rows: dict[tuple, dict] = {}

    def row(ent, acct, name, line, note):
        r = rows.setdefault((ent, acct), {"entity": ent, "account": acct, "name": name, "line": line, "note": note,
                                          "tb": 0.0, "journals": 0.0, "translated": 0.0, "elim": 0.0, "proposed": 0.0,
                                          "rates": set(), "fx": False, "fctr": 0.0})
        r["name"] = r["name"] or name
        r["line"] = r["line"] or line
        r["note"] = r["note"] or note
        return r

    for l in leaves:
        r = row(l["entity"], l["account"], l.get("name", ""), l.get("statement_line", ""), l.get("note_line", ""))
        if l["kind"] == "fx":
            r["fctr"] += l["amount"]
            continue
        if l["kind"] == "journal" and l.get("jtype") == "elimination":
            r["elim"] += l["amount"]
            continue
        local = l.get("local_amount", l["amount"])
        r["tb" if l["kind"] == "tb" else "journals"] += local
        r["translated"] += l["amount"]
        if "fx_rate" in l:
            r["fx"] = True
            r["rates"].add(l["fx_rate"])
    adj = {j["journal_id"]: j for j in eng.read("adjustments")}
    for l in eng.read("adjustment_lines"):
        j = adj.get(l["journal_id"])
        if j and j["status"] in PENDING:
            row(l["entity"], l["account"], "", "", "")["proposed"] += num(l["amount"])
    out = sorted(rows.values(), key=lambda r: (r["entity"], r["account"]))
    for r in out:
        for k in ("tb", "journals", "translated", "elim", "proposed", "fctr"):
            r[k] = round(r[k], 2)
    return out


def write_workpaper(eng: Engagement, run: str, result: dict, checks: list[dict], path: Path) -> Path:
    """Write the run's workbook.

    Sheets: Cover (what it is, the checks that tie, as formulas), TB (one row per entity and account: client
    TB, approved journals, adjusted, rate, translated, eliminations, final, and proposed journals not in the
    figures), Journals (every journal line with its status and approvers, and a balance per journal),
    Consolidation (each entity's translated balance by statement line, eliminations and the group, when there
    is more than one entity), Lead (each profit or loss and balance sheet line worked out from the TB sheet,
    totals as formulas, against the engine's figure) and Checks (every check in the run).

    Args:
        eng: The engagement.
        run: Run tag.
        result: The build result (``figures``, ``leaves``).
        checks: All the run's checks, as saved.
        path: Where to write the workbook.

    Returns:
        Path: The file written.
    """
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import quote_sheetname

    from .build import statement_lines, structure

    prof = eng.profile()
    pres = prof.get("presentation_currency", "NZD")
    bold, head_fill = Font(bold=True), PatternFill("solid", fgColor="E7F1FB")
    calc_fill = PatternFill("solid", fgColor="F0EFEC")
    wb = Workbook()

    def header(ws, cols, widths):
        ws.append(cols)
        for i, w in enumerate(widths, 1):
            ws.column_dimensions[_col(i)].width = w
            c = ws.cell(row=1, column=i)
            c.font, c.fill = bold, head_fill
            c.alignment = Alignment(wrap_text=True, vertical="top")
        ws.freeze_panes = "A2"

    def money(ws, row, cols):
        for c in cols:
            ws.cell(row=row, column=c).number_format = MONEY

    # ---- TB
    accts = _accounts(eng, result["leaves"])
    tb = wb.active
    tb.title = "TB"
    header(tb, ["Entity", "Account", "Name", "Statement line", "Note line", "Client TB (own currency)",
                "Approved journals (own currency)", "Adjusted (own currency)", f"Rate ({pres} per unit)",
                f"Translated ({pres})", f"Eliminations ({pres})", f"Final ({pres})",
                "Proposed journals, not in the figures (own currency)"],
           [8, 12, 34, 20, 18, 16, 16, 16, 12, 16, 16, 16, 18])
    for i, r in enumerate(accts, start=2):
        rate = next(iter(r["rates"])) if len(r["rates"]) == 1 else None
        if not r["fx"] and not r["fctr"]:
            tr = f"=H{i}"
            rate_cell = ""
        elif r["fctr"] and not (r["tb"] or r["journals"]):
            tr, rate_cell = r["fctr"], "translation difference"
        elif rate is not None and abs(round((r["tb"] + r["journals"]) * rate, 2) - r["translated"]) < 0.01:
            tr, rate_cell = f"=ROUND(H{i}*I{i},2)", rate
        else:
            tr, rate_cell = r["translated"], "fixed amount"
        tb.append([r["entity"], r["account"], r["name"], r["line"], r["note"], r["tb"], r["journals"], f"=F{i}+G{i}",
                   rate_cell, tr, r["elim"], f"=J{i}+K{i}", r["proposed"] or None])
        money(tb, i, (6, 7, 8, 10, 11, 12, 13))
        if isinstance(rate_cell, float):
            tb.cell(row=i, column=9).number_format = RATE
        for c in (8, 10, 12):
            tb.cell(row=i, column=c).fill = calc_fill
    last = max(len(accts) + 1, 2)
    tot = last + 1
    tb.append(["Total", "", "", "", "", f"=SUM(F2:F{last})", f"=SUM(G2:G{last})", f"=SUM(H2:H{last})", "",
               f"=SUM(J2:J{last})", f"=SUM(K2:K{last})", f"=SUM(L2:L{last})", f"=SUM(M2:M{last})"])
    money(tb, tot, (6, 7, 8, 10, 11, 12, 13))
    for c in range(1, 14):
        tb.cell(row=tot, column=c).font = bold
    T = quote_sheetname("TB")
    rng = lambda c: f"{T}!${c}$2:${c}${last}"        # noqa: E731

    # ---- Journals
    js = wb.create_sheet("Journals")
    header(js, ["Journal", "Type", "Status", "In the figures", "Raised by", "Approved by", "Second approver",
                "Reason", "Evidence", "Entity", "Account", "Amount (own currency)"],
           [10, 13, 18, 9, 18, 16, 16, 44, 22, 8, 14, 16])
    adj = eng.read("adjustments")
    lines = defaultdict(list)
    for l in eng.read("adjustment_lines"):
        lines[l["journal_id"]].append(l)
    n = 2
    for j in adj:
        for l in lines[j["journal_id"]]:
            js.append([j["journal_id"], j["journal_type"], j["status"],
                       "yes" if j["status"] in ("approved", "reported") else "no", j["raised_by"], j["approved_by"],
                       j.get("second_approver", ""), j["reason"], j["evidence"], l["entity"], l["account"],
                       num(l["amount"])])
            money(js, n, (12,))
            n += 1
    jlast = max(n - 1, 2)
    js.append([])
    js.append(["Journal", "Balances (sum of lines)"])
    for c in (1, 2):
        js.cell(row=n + 1, column=c).font = bold
    jbal = []
    for k, j in enumerate(adj):
        r = n + 2 + k
        js.append([j["journal_id"], f"=ROUND(SUMIFS($L$2:$L${jlast},$A$2:$A${jlast},A{r}),2)"])
        money(js, r, (2,))
        jbal.append(f"Journals!B{r}")

    # ---- Lead schedules
    st = structure(eng)
    figs = {f["figure_id"]: f for f in result["figures"]}
    sl = [l for l in statement_lines(st) if l["statement"] in ("pl", "bs") and l["id"] in figs]
    lead = wb.create_sheet("Lead")
    header(lead, ["Statement", "Line", "Label", "Worked out from the TB sheet", "Engine figure (statements)",
                  "Difference", "Prior year", "How it is worked out"], [9, 20, 40, 18, 18, 12, 16, 50])
    pos = {l["id"]: i for i, l in enumerate(sl, start=2)}
    for i, l in enumerate(sl, start=2):
        f = figs[l["id"]]
        if "total" in l:
            parts = [(-1 if ref.startswith("-") else 1, ref.lstrip("-")) for ref in l["total"]]
            refs = [f"{'-' if s < 0 else '+'}D{pos[r]}" for s, r in parts if r in pos]
            formula = "=" + ("".join(refs).lstrip("+") or "0")
            how = "Total of " + ", ".join(r for _, r in parts)
        elif l.get("movement_of"):
            formula, how = f["cy"], f"Movement in {l['movement_of']} for the year (engine figure)"
        else:
            sgn = l.get("sign", 1)
            formula = f"={'-' if sgn < 0 else ''}SUMIFS({rng('L')},{rng('D')},B{i})"
            how = ("Final TB balances mapped to this line" + (", sign reversed" if sgn < 0 else ""))
            for ref in l.get("add", []):
                rid = ref.lstrip("-")
                if rid in pos:
                    formula += f"{'-' if ref.startswith('-') else '+'}D{pos[rid]}"
                    how += f"; {'less' if ref.startswith('-') else 'plus'} {rid}"
        lead.append([l["statement"], l["id"], l["label"], formula, f["cy"], f"=ROUND(D{i}-E{i},2)",
                     f["py"] if f.get("has_py") else None, how])
        money(lead, i, (4, 5, 6, 7))
        lead.cell(row=i, column=4).fill = calc_fill
        if "total" in l:
            for c in (2, 3, 4, 5):
                lead.cell(row=i, column=c).font = bold
    llast = max(len(sl) + 1, 2)

    # ---- Consolidation
    ents = sorted({r["entity"] for r in accts})
    if len(ents) > 1:
        cs = wb.create_sheet("Consolidation", 2)
        cols = ["Line", "Label"] + [f"{e} ({pres})" for e in ents] + ["Eliminations", "Group", "Lead schedule",
                                                                       "Difference"]
        header(cs, cols, [20, 36] + [16] * len(ents) + [16, 16, 16, 12])
        for i, l in enumerate([l for l in sl if "total" not in l and not l.get("movement_of")], start=2):
            sgn = "-" if l.get("sign", 1) < 0 else ""
            row = [l["id"], l["label"]]
            for e in ents:
                row.append(f"={sgn}SUMIFS({rng('J')},{rng('D')},$A{i},{rng('A')},\"{e}\")")
            row.append(f"={sgn}SUMIFS({rng('K')},{rng('D')},$A{i})")
            g = 3 + len(ents)
            row.append(f"=SUM({_col(3)}{i}:{_col(g)}{i})")
            adds = "".join(f"{'-' if r.startswith('-') else '+'}Lead!D{pos[r.lstrip('-')]}" for r in l.get("add", [])
                           if r.lstrip("-") in pos)
            row.append(f"=Lead!D{pos[l['id']]}" + ("-(" + adds.lstrip("+") + ")" if adds else ""))
            row.append(f"=ROUND({_col(g + 1)}{i}-{_col(g + 2)}{i},2)")
            cs.append(row)
            money(cs, i, range(3, g + 4))

    # ---- Checks
    ck = wb.create_sheet("Checks")
    header(ck, ["Check", "Area", "Description", "Status", "Detail"], [34, 16, 50, 11, 80])
    for c in checks:
        ck.append([c["check_id"], c["area"], c["description"], c["status"], c["detail"]])
    clast = max(len(checks) + 1, 2)

    # ---- Cover (first)
    cv = wb.create_sheet("Cover", 0)
    cv.column_dimensions["A"].width = 62
    cv.column_dimensions["B"].width = 22
    cv.column_dimensions["C"].width = 60
    tag = run.split("_")[0]
    info = [
        [f"{prof['client']}: compilation workpaper"],
        [f"Balance date {prof['balance_date']} · version {tag} ({run})"],
        ["Output only. The engine rebuilds this workbook on every run from the engagement's records. "
         "The sheets are protected so it isn't used as a place to make changes: make changes through Claude "
         "(a journal, a revised TB, a wording change), and the next run writes a new workbook."],
        ["Grey cells are formulas. Proposed journals appear in their own TB column and are not in the figures."],
        [],
        ["Ties (formulas)", "Result", "What it checks"],
    ]
    for r in info:
        cv.append(r)
    cv["A1"].font = Font(bold=True, size=14)
    for c in ("A6", "B6", "C6"):
        cv[c].font, cv[c].fill = bold, head_fill
    for r in (3, 4):
        cv.cell(row=r, column=1).alignment = Alignment(wrap_text=True)
        cv.merge_cells(start_row=r, start_column=1, end_row=r, end_column=3)
        cv.row_dimensions[r].height = 44 if r == 3 else 18
    ok = lambda cond: f'=IF({cond},"ties","CHECK")'     # noqa: E731
    ties = [
        ("Final TB nets to nil", ok(f"ABS({T}!L{tot})<0.005"), "Every entity's translated TB, journals and eliminations"),
    ]
    for e in ents:
        ties.append((f"{e} client TB nets to nil", ok(f"ABS(SUMIFS({rng('F')},{rng('A')},\"{e}\"))<0.005"),
                     "In the entity's own currency, before journals"))
    ties += [
        ("Every journal balances", ok(" AND(" + ",".join(f"ABS({c})<0.005" for c in jbal) + ")") if jbal else '="ties"',
         "Sum of each journal's lines on the Journals sheet"),
        ("Every account is mapped to a statement line", ok(f"ABS(SUMIFS({rng('L')},{rng('D')},\"\"))<0.005"),
         "Final balance on TB rows with no statement line"),
        ("Lead schedules agree to the statements",
         ok(f"SUMPRODUCT(--(ABS(Lead!F2:F{llast})>0.5))=0"), "Each line worked out from the TB sheet against the engine's figure"),
    ]
    na, te = st.get("balance_check", ["bs.na", "bs.te"])
    if na in pos and te in pos:
        ties.append(("Balance sheet balances", ok(f"ABS(Lead!D{pos[na]}-Lead!D{pos[te]})<0.5"),
                     f"{na} against {te}, both worked out from the TB sheet"))
    if len(ents) > 1:
        ties.append(("Consolidation agrees to the lead schedules",
                     ok("SUMPRODUCT(--(ABS(Consolidation!" + f"{_col(len(ents) + 6)}2:{_col(len(ents) + 6)}{llast})>0.5))=0"),
                     "Entities plus eliminations against each lead schedule line"))
    for r in ties:
        cv.append(list(r))
    k = 7 + len(ties)
    cv.append([])
    cv.append(["Engine checks in this run", "Count"])
    cv.cell(row=k + 1, column=1).font = bold
    for i, s in enumerate(("pass", "fail", "pending", "explained")):
        cv.append([s, f'=COUNTIF(Checks!D2:D{clast},"{s}")'])
        cv.cell(row=k + 2 + i, column=2).alignment = Alignment(horizontal="right")

    for ws in wb.worksheets:
        ws.protection.sheet = True
        ws.protection.formatColumns = False      # people can still widen columns to read
        ws.protection.autoFilter = False
        ws.protection.sort = False
    path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(path)
    return path
