"""Document intake: register, version, store the original untouched, extract lines, diff versions."""
from __future__ import annotations

import csv
import re
import shutil
from pathlib import Path

from .store import Engagement, num, sha256, slug, today

TB_ALIASES = {
    "code": ["account code", "code", "account no", "account no.", "acc no", "account number", "acct", "gl code", "*code"],
    "name": ["account name", "name", "description", "account description", "account"],
    "debit": ["debit", "dr", "debits", "ytd debit", "debit balance"],
    "credit": ["credit", "cr", "credits", "ytd credit", "credit balance"],
    "balance": ["balance", "closing balance", "net", "amount", "ytd", "net movement", "closing"],
    "src_ref": ["src_ref", "source ref", "page"],
}


def _decode(raw: bytes) -> tuple[str, str]:
    """Decode a text export, detecting the encoding.

    Excel on Windows writes cp1252 "CSV" files and UTF-16 "Unicode text"
    files, so those are tried as well as UTF-8.

    Args:
        raw: The file's bytes.

    Returns:
        tuple[str, str]: The decoded text and the encoding used (``"utf-16"``,
        ``"utf-8"`` or ``"cp1252"``).
    """
    if raw.startswith(b"\xff\xfe") or raw.startswith(b"\xfe\xff"):
        return raw.decode("utf-16"), "utf-16"
    try:
        return raw.decode("utf-8-sig"), "utf-8"
    except UnicodeDecodeError:
        return raw.decode("cp1252", errors="replace"), "cp1252"


def read_table(path: Path, sheet: str | None = None, warnings: list | None = None) -> tuple[list[list[str]], str]:
    """Read a CSV, text or Excel file into rows of string cells.

    The delimiter of text files is detected. For Excel, the first visible
    sheet is read unless ``sheet`` is given. Anything that could make the
    numbers read differently from what a person sees in Excel (hidden sheets,
    rows or columns, formulas with no saved value, unusual encodings or
    separators) is added to ``warnings``.

    Args:
        path: The file to read.
        sheet: Excel sheet name to read. Defaults to the first visible sheet.
        warnings: List that warnings are appended to. A new list is used if None.

    Returns:
        tuple[list[list[str]], str]: The rows, and the sheet name used (blank
        for text files).

    Raises:
        SystemExit: For any other file type, such as a PDF. Extract the table
            to a CSV and pass it as ``extracted`` instead.
        KeyError: If the named sheet doesn't exist.
    """
    warnings = warnings if warnings is not None else []
    suf = path.suffix.lower()
    if suf in (".csv", ".txt", ".tsv"):
        text, enc = _decode(path.read_bytes())
        if enc != "utf-8":
            warnings.append(f"{path.name} is {enc} encoded, not UTF-8. Read it as {enc}; check names with accents or macrons.")
        sample = text[:4096]
        delim = ","
        try:
            delim = csv.Sniffer().sniff(sample, delimiters=",;\t|").delimiter
        except csv.Error:
            pass
        if delim != ",":
            warnings.append(f"{path.name} uses {'tab' if delim == chr(9) else repr(delim)} as the separator.")
        return [[c.strip() for c in r] for r in csv.reader(text.splitlines(), delimiter=delim)], ""
    if suf in (".xlsx", ".xlsm"):
        import openpyxl
        wb = openpyxl.load_workbook(path, data_only=True)
        if sheet:
            ws = wb[sheet]
        else:
            visible = [w for w in wb.worksheets if w.sheet_state == "visible"]
            ws = visible[0] if visible else wb.worksheets[0]
            if len(wb.worksheets) > 1:
                warnings.append(f"{path.name} has {len(wb.worksheets)} sheets ({', '.join(w.title + ('' if w.sheet_state == 'visible' else ' (hidden)') for w in wb.worksheets)}). "
                                f"Read '{ws.title}'. Pass --sheet if that's wrong.")
        if ws.sheet_state != "visible":
            warnings.append(f"Sheet '{ws.title}' is hidden in the client's workbook.")
        rows, hidden = [], []
        for i, r in enumerate(ws.iter_rows(values_only=True), start=1):
            cells = ["" if c is None else str(c).strip() for c in r]
            rows.append(cells)
            if any(cells) and ws.row_dimensions[i].hidden:
                hidden.append(i)
        if hidden:
            warnings.append(f"Sheet '{ws.title}' has hidden rows with data ({', '.join(map(str, hidden[:20]))}"
                            f"{'...' if len(hidden) > 20 else ''}). They were read. Check with the client whether they belong.")
        hidden_cols = [k for k, d in ws.column_dimensions.items() if d.hidden]
        if hidden_cols:
            warnings.append(f"Sheet '{ws.title}' has hidden columns ({', '.join(hidden_cols)}).")
        # formulas the file never saved a value for read as blank: count them
        wf = openpyxl.load_workbook(path, data_only=False)[ws.title]
        blank_formulas = 0
        for rf, rv in zip(wf.iter_rows(), ws.iter_rows()):
            for cf, cv in zip(rf, rv):
                if isinstance(cf.value, str) and cf.value.startswith("=") and cv.value is None:
                    blank_formulas += 1
        if blank_formulas:
            warnings.append(f"{blank_formulas} formula cells in '{ws.title}' have no saved value, so they read as blank. "
                            "Open the file in Excel, save it, and log it again (or ask the client for a values-only export).")
        return rows, ws.title
    raise SystemExit(
        f"Can't read {path.name} directly. For PDFs or scans, extract the table to a CSV first "
        "and pass it with --extracted (the original is still stored as the source)."
    )


def _head(c: str) -> str:
    """Normalise a column heading so common export decorations don't stop it matching.

    Drops a bracketed part (``"Name (090)"``, ``"Balance AUD (Dr +/Cr -)"``), a
    dated or numbered suffix after a dash (``"Debit - 31 Mar 2026"``), a currency
    code and a trailing ``$``.

    Args:
        c: The heading as it appears in the file.

    Returns:
        str: The heading in lower case without those decorations.
    """
    t = (c or "").lower().strip()
    t = re.sub(r"\([^)]*\)", " ", t)
    t = re.sub(r"\s[-–]\s.*\d.*$", " ", t)
    t = re.sub(r"\b(aud|nzd|usd|gbp|eur|fjd)\b|\$", " ", t)
    return " ".join(t.split())


def _find_header(rows: list[list[str]], wanted: list[list[str]]) -> int:
    """Find the header row in the first 40 rows.

    Args:
        rows: The table rows.
        wanted: One list of accepted heading names per expected column.

    Returns:
        int: Index of the row matching the most expected columns.

    Raises:
        SystemExit: If no row matches any expected heading.
    """
    best, best_i = 0, -1
    for i, r in enumerate(rows[:40]):
        low = [c.lower() for c in r] + [_head(c) for c in r]
        score = sum(1 for opts in wanted if any(o in low for o in opts))
        if score > best:
            best, best_i = score, i
    if best_i < 0:
        raise SystemExit("Couldn't find a header row. Check the file has column headings.")
    return best_i


def _col(header: list[str], opts: list[str], exclude: set[int] = frozenset()) -> int | None:
    """Find the column whose heading matches one of the accepted names.

    Names are tried in order, so earlier names take priority.

    Args:
        header: The header row.
        opts: Accepted heading names, in lower case.
        exclude: Column indexes to skip.

    Returns:
        int | None: The column index, or None if no heading matches.
    """
    low = [c.lower() for c in header]
    for o in opts:
        for i, c in enumerate(low):
            if c == o and i not in exclude:
                return i
    tidy = [_head(c) for c in header]   # then headings with export decorations ("Debit - 31 Mar 2026")
    for o in opts:
        for i, c in enumerate(tidy):
            if c == o and i not in exclude:
                return i
    return None


def _code_like_account_col(rows: list[list[str]], hi: int) -> int | None:
    """Find an "Account" column that holds codes when another column holds the names.

    Exports such as MYOB AU head the code column "Account" and the name column
    "Account Name". "Account" is also a name alias, so without this the codes
    are read as names and lost.

    Args:
        rows: The table rows.
        hi: Index of the header row.

    Returns:
        int | None: The code column, or None if there isn't one.
    """
    h = rows[hi]
    tidy = [_head(c) for c in h]
    names = [i for i, c in enumerate(tidy) if c in ("account name", "name", "description", "account description")]
    if not names:
        return None
    for i, c in enumerate(tidy):
        if c not in ("account", "account #", "acc", "acct #", "a/c", "no", "no.", "#") or i in names:
            continue
        vals = [r[i].strip() for r in rows[hi + 1:hi + 60] if i < len(r) and r[i].strip()]
        if vals and sum(1 for v in vals if len(v) <= 15 and any(ch.isdigit() for ch in v)) >= 0.6 * len(vals):
            return i
    return None


_CURRENCIES = ("AUD", "NZD", "USD", "GBP", "EUR", "FJD", "CAD", "SGD", "HKD", "JPY", "CNY", "WST", "TOP")


def _tb_currency(rows: list[list[str]]) -> str | None:
    """Spot the currency a TB is in from its title rows and headings.

    Args:
        rows: The table rows.

    Returns:
        str | None: A three-letter currency code if exactly one appears in the
        first 12 rows, otherwise None.
    """
    seen = set()
    for r in rows[:12]:
        for c in r:
            for code in _CURRENCIES:
                if re.search(rf"\b{code}\b", c or ""):
                    seen.add(code)
    return seen.pop() if len(seen) == 1 else None


def parse_tb(rows: list[list[str]], sheet: str, warnings: list | None = None) -> list[dict]:
    """Turn a client TB table into TB lines.

    Works with Debit/Credit columns or a single Balance column, with codes and
    names in separate columns or as ``"code - name"``. Client total rows and
    blank section headings are skipped. A line with an amount but no code gets
    a code made from its name. The client's own total row is compared with the
    lines read, and any disagreement, a missing code or a duplicate amount
    column is added to ``warnings``.

    Args:
        rows: The table rows, from ``read_table``.
        sheet: Sheet name, used in the source reference.
        warnings: List that warnings are appended to. A new list is used if None.

    Returns:
        list[dict]: Lines with ``account``, ``account_name``, ``balance``
        (debit positive) and ``src_ref``.

    Raises:
        SystemExit: If no header row is found, or there is neither a
            Debit/Credit pair nor a Balance column.
        ValueError: If an amount can't be parsed.
    """
    warnings = warnings if warnings is not None else []
    hi = _find_header(rows, [TB_ALIASES["code"], TB_ALIASES["name"], TB_ALIASES["debit"], TB_ALIASES["balance"]])
    h = rows[hi]
    c_code = _col(h, TB_ALIASES["code"])
    if c_code is None:
        c_code = _code_like_account_col(rows, hi)
    c_name = _col(h, TB_ALIASES["name"], exclude={c_code} if c_code is not None else set())
    c_dr, c_cr = _col(h, TB_ALIASES["debit"]), _col(h, TB_ALIASES["credit"])
    c_bal = _col(h, TB_ALIASES["balance"])
    c_ref = _col(h, TB_ALIASES["src_ref"])
    if c_dr is None and c_bal is None:
        raise SystemExit("TB needs either Debit/Credit columns or a Balance column.")
    low = [c.lower() for c in h]
    for kind, opts in (("debit", TB_ALIASES["debit"]), ("credit", TB_ALIASES["credit"]), ("balance", TB_ALIASES["balance"])):
        hits = [h[i] for i, c in enumerate(low) if c in opts]
        if len(hits) > 1:
            used = h[_col(h, opts)]
            warnings.append(f"The TB has more than one {kind} column ({', '.join(hits)}). Read '{used}'. "
                            "If that's a period column rather than the closing balance, rename the columns in an extracted copy.")
    out, client_totals = [], []
    for i, r in enumerate(rows[hi + 1:], start=hi + 2):
        if not any(r):
            continue
        get = lambda c: r[c] if c is not None and c < len(r) else ""
        code, name = get(c_code), get(c_name)
        if not code and " - " in name:
            code, name = name.split(" - ", 1)
        if not code and not name:
            if any(get(c) for c in (c_dr, c_cr, c_bal) if c is not None):
                client_totals.append((i, get(c_dr), get(c_cr), get(c_bal)))
            continue
        # a row is a total only if it has no account code: an account can be called "Total Mobility subsidy"
        if code.strip().lower().startswith("total") or (not code and name.lower().startswith("total")):
            client_totals.append((i, get(c_dr), get(c_cr), get(c_bal)))
            continue
        if c_dr is not None:
            bal = num(get(c_dr)) - num(get(c_cr))
        else:
            bal = num(get(c_bal))
        if not code:
            if abs(bal) < 0.005:
                continue  # section heading such as "Revenue" with no amount
            code = slug(name).upper()
            warnings.append(f"Row {i} '{name}' has no account code; used '{code}'.")
        ref = get(c_ref) or (f"Sheet {sheet}, row {i}" if sheet else f"Row {i}")
        out.append({"account": code.strip(), "account_name": name.strip(), "balance": round(bal, 2), "src_ref": ref})
    if client_totals and c_dr is not None:
        i, dr, cr, _ = client_totals[-1]
        try:
            tdr, tcr = num(dr), num(cr)
            sdr = sum(l["balance"] for l in out if l["balance"] > 0)
            scr = -sum(l["balance"] for l in out if l["balance"] < 0)
            if (tdr or tcr) and (abs(tdr - sdr) > 1 or abs(tcr - scr) > 1):
                warnings.append(f"The client's total row (row {i}: debits {tdr:,.2f}, credits {tcr:,.2f}) doesn't agree to the "
                                f"lines read (debits {sdr:,.2f}, credits {scr:,.2f}). Rows may be missing, hidden or duplicated.")
        except ValueError:
            pass
    return out


_TOTAL = re.compile(r"^\s*(grand\s+|sub-?\s*)?totals?\b", re.I)


def parse_schedule(rows: list[list[str]], sheet: str, spec: dict, warnings: list | None = None) -> list[dict]:
    """Turn a client schedule into schedule lines.

    ``long`` layouts have one row per item with a category and an amount
    column. ``wide`` layouts have one amount column per category, and each
    non-zero cell becomes a line. The client's own total and subtotal rows are
    checked against the rows read and skipped; a "total" that doesn't agree is
    skipped with a warning.

    Args:
        rows: The table rows, from ``read_table``.
        sheet: Sheet name, used in the source reference.
        spec: The disclosure catalogue row for this schedule type (``layout``,
            ``desc_col``, ``category_col``, ``amount_col``, ``category_cols``).
            Column names can list alternatives separated by ``|``.
        warnings: List that warnings are appended to. A new list is used if None.

    Returns:
        list[dict]: Lines with ``description``, ``category``, ``amount`` and ``src_ref``.

    Raises:
        SystemExit: If expected columns are missing or no header row is found.
        ValueError: If an amount can't be parsed.
    """
    warnings = warnings if warnings is not None else []
    layout = (spec.get("layout") or "long").strip()
    desc_opts = [s.strip().lower() for s in (spec.get("desc_col") or "description").split("|")]
    if layout == "wide":
        cats = [s.strip() for s in spec["category_cols"].split("|") if s.strip()]
        hi = _find_header(rows, [desc_opts] + [[c.lower()] for c in cats])
        h = rows[hi]
        c_desc = _col(h, desc_opts)
        cat_idx = [(c, _col(h, [c.lower()])) for c in cats]
        missing = [c for c, i in cat_idx if i is None]
        if missing:
            raise SystemExit(f"Schedule is missing expected columns: {', '.join(missing)}")
    else:
        cat_opts = [s.strip().lower() for s in (spec.get("category_col") or "category").split("|")]
        amt_opts = [s.strip().lower() for s in (spec.get("amount_col") or "amount").split("|")]
        hi = _find_header(rows, [desc_opts, cat_opts, amt_opts])
        h = rows[hi]
        c_desc, c_cat, c_amt = _col(h, desc_opts), _col(h, cat_opts), _col(h, amt_opts)
        if c_amt is None or c_cat is None:
            raise SystemExit(f"Schedule needs a category column ({spec.get('category_col')}) and an amount column ({spec.get('amount_col')}).")
    c_ref = _col(h, TB_ALIASES["src_ref"])
    out = []
    since: dict[str, float] = {}     # running sums since the last total row, per category (wide) or overall
    grand: dict[str, float] = {}     # running sums of every row read

    def amounts(r, get):
        """Read the amounts on one schedule row.

        Args:
            r: The row.
            get: Function returning the cell at a column index, or blank.

        Returns:
            dict: Category mapped to amount for wide layouts, or ``{"": amount}``
            for long layouts.
        """
        if layout == "wide":
            return {cat: num(get(ci)) for cat, ci in cat_idx}
        return {"": num(get(c_amt))}

    for i, r in enumerate(rows[hi + 1:], start=hi + 2):
        if not any(r):
            continue
        get = lambda c: r[c] if c is not None and c < len(r) else ""
        desc = get(c_desc)
        vals = amounts(r, get)
        blank_label = not desc.strip() and (layout == "wide" or not get(c_cat).strip())
        if _TOTAL.match(desc) or blank_label:
            if not any(abs(v) > 0.005 for v in vals.values()):
                continue
            # the client's own total (or subtotal) row: confirm it agrees to the rows read, then skip it
            if any(all(abs(vals[k] - run.get(k, 0.0)) <= 1 for k in vals) for run in (since, grand)):
                since = {}
                continue
            what = f"'{desc}'" if desc.strip() else "with amounts but no description"
            warnings.append(f"Row {i} {what} looks like a total but doesn't agree to the rows above it "
                            f"({sum(vals.values()):,.2f} vs {sum(since.values()):,.2f}). It was skipped. "
                            "Either rows are missing, hidden or duplicated, or it's a real line (e.g. a customer called 'Total ...'): check the client's file.")
            continue
        ref = get(c_ref) or (f"Sheet {sheet}, row {i}" if sheet else f"Row {i}")
        if layout == "wide":
            for cat, ci in cat_idx:
                a = vals[cat]
                if a:
                    out.append({"description": desc, "category": cat, "amount": round(a, 2), "src_ref": ref})
        else:
            a = vals[""]
            if a or get(c_cat):
                out.append({"description": desc, "category": get(c_cat), "amount": round(a, 2), "src_ref": ref})
        for k, v in vals.items():
            since[k] = since.get(k, 0.0) + v
            grand[k] = grand.get(k, 0.0) + v
    return out


def catalogue(eng: Engagement) -> list[dict]:
    """Return the engagement's disclosure catalogue.

    Args:
        eng: The engagement.

    Returns:
        list[dict]: The rows of ``disclosures.csv``.
    """
    return eng.read("disclosures")


def schedule_spec(eng: Engagement, schedule_type: str) -> dict:
    """Find the catalogue row that describes a schedule type.

    Args:
        eng: The engagement.
        schedule_type: Schedule type, such as ``"fixed_assets"``.

    Returns:
        dict: The first catalogue row with that schedule type.

    Raises:
        SystemExit: If no catalogue note uses that schedule type.
    """
    for row in catalogue(eng):
        if row["schedule_type"] == schedule_type:
            return row
    raise SystemExit(
        f"No note in the disclosure catalogue uses schedule type '{schedule_type}'. "
        "Add a row to 02_records/disclosures.csv (or run `comp.py note add`) first."
    )


def current_docs(eng: Engagement) -> list[dict]:
    """List the documents currently in use.

    Args:
        eng: The engagement.

    Returns:
        list[dict]: Document rows with status ``current``.
    """
    return [d for d in eng.read("documents") if d["status"] == "current"]


def intake(eng: Engagement, file: str, family: str, doc_type: str, entity: str = "",
           schedule_type: str = "", period_end: str = "", extracted: str | None = None,
           sheet: str | None = None, who: str = "intake", received: str | None = None) -> dict:
    """Log a received document, store the original untouched and extract its lines.

    The file is checked first (known entity, valid type, not a duplicate, and
    a new version keeps the same type, entity and schedule type as its family),
    then its lines are extracted, so a file that can't be read leaves nothing
    behind. The original is copied to ``01_received`` and is never
    overwritten. A new version of an existing family supersedes the old one,
    and the two versions are diffed.

    Args:
        eng: The engagement.
        file: Path of the received file.
        family: Name that groups versions of the same document, such as
            ``"Kowhai Ltd TB"``. Matched ignoring case, spacing and macrons.
        doc_type: One of ``tb``, ``schedule``, ``journal``, ``evidence`` or ``py``.
        entity: Entity code, or ``GROUP`` for a consolidated TB. Required for
            TBs and schedules.
        schedule_type: Catalogue schedule type. Required for schedules.
        period_end: Period end of the document. Defaults to the balance date.
        extracted: CSV extracted from a PDF or scan, read in place of ``file``.
        sheet: Excel sheet to read.
        who: Who logged it. Defaults to ``"intake"``.
        received: Date received. Defaults to today.

    Returns:
        dict: ``document`` (the new documents row), ``lines`` (count),
        ``warnings``, and for TBs ``tb_total``; ``diff`` if it replaced an
        earlier version.

    Raises:
        SystemExit: If the file is missing, a check fails, the file can't be
            read, or the stored copy already exists.
    """
    src = Path(file)
    if not src.exists():
        raise SystemExit(f"File not found: {file}")
    prof = eng.profile()
    codes = {e["code"] for e in prof["entities"]}
    if entity and entity not in codes and entity != "GROUP":
        raise SystemExit(f"Unknown entity '{entity}'. Known: {', '.join(sorted(codes))} or GROUP for a consolidated TB.")
    if doc_type not in ("tb", "schedule", "journal", "evidence", "py"):
        raise SystemExit("doc_type must be one of tb, schedule, journal, evidence, py")
    if doc_type == "schedule" and not schedule_type:
        raise SystemExit("A schedule needs --schedule-type (see the disclosure catalogue).")
    if doc_type in ("tb", "schedule") and not entity:
        raise SystemExit(f"A {doc_type} needs --entity ({', '.join(sorted(codes))}, or GROUP for a consolidated TB). "
                         "Without it the lines belong to no entity and are left out of the statements.")
    period_end = period_end or prof["balance_date"]
    warnings = []
    if period_end != prof["balance_date"] and doc_type in ("tb", "schedule"):
        warnings.append(f"Period end {period_end} is not the balance date {prof['balance_date']}.")

    docs = eng.read("documents")
    digest = sha256(src)
    for d in docs:
        if d["sha256"] == digest:
            raise SystemExit(f"Duplicate: this file is already logged as {d['doc_id']} {d['version']} ({d['family']}).")
    fam = [d for d in docs if _fam_key(d["family"]) == _fam_key(family)]
    if fam:
        f0 = fam[-1]
        clash = [k for k in ("doc_type", "entity", "schedule_type") if (f0[k] or "") != ({"doc_type": doc_type, "entity": entity,
                                                                                            "schedule_type": schedule_type}[k] or "")]
        if clash:
            raise SystemExit(f"Family '{f0['family']}' is {f0['doc_id']} ({', '.join(f'{k} {f0[k] or chr(39)*2}' for k in clash)}). "
                             "A new version must have the same type, entity and schedule type. Use a different family name.")
        doc_id = f0["doc_id"]
        version = f"v{max(int(d['version'][1:]) for d in fam) + 1}"
    else:
        n = max([int(d["doc_id"][1:]) for d in docs] or [0]) + 1
        doc_id, version = f"D{n:03d}", "v1"
        if doc_type in ("tb", "schedule"):
            same = [d for d in docs if d["status"] == "current" and d["doc_type"] == doc_type and d["entity"] == entity
                    and (d["schedule_type"] or "") == (schedule_type or "")]
            for d in same:
                warnings.append(f"{d['doc_id']} {d['version']} ('{d['family']}') is already a current {schedule_type or doc_type} for {entity}. "
                                f"If this file replaces it, log it with --family \"{d['family']}\" instead, or both will be used.")

    # Extract lines first, so a file that can't be read leaves nothing behind
    lines_added, prev = [], None
    if doc_type in ("tb", "schedule"):
        rows, sh = read_table(Path(extracted) if extracted else src, sheet, warnings)
        if doc_type == "tb":
            parsed = parse_tb(rows, sh, warnings)
            cur = _tb_currency(rows)
            pres = prof.get("presentation_currency", "NZD")
            ent_cur = next((e.get("currency") for e in prof["entities"] if e["code"] == entity), None) or pres
            if cur and cur != ent_cur:
                warnings.append(f"This TB looks to be in {cur}, but {entity} is set up in {ent_cur}. If {entity} reports in {cur}, "
                                f"run `entity-set --entity {entity} --currency {cur}` and `fx set` with the closing, average and "
                                "historical rates before the next run (consolidation skill, 'Foreign subsidiaries'). "
                                f"Until then its {cur} amounts would be added to the {pres} figures as if they were {pres}.")
            for i, p in enumerate(parsed, 1):
                lines_added.append({"line_id": f"TB:{doc_id}:{version}:{i}", "doc_id": doc_id, "version": version,
                                    "entity": entity, **p})
        else:
            spec = schedule_spec(eng, schedule_type)
            parsed = parse_schedule(rows, sh, spec, warnings)
            for i, p in enumerate(parsed, 1):
                key = slug(p["description"]).lower() + "|" + p["category"]
                lines_added.append({"line_id": f"SL:{doc_id}:{version}:{i}", "doc_id": doc_id, "version": version,
                                    "entity": entity, "schedule_type": schedule_type, "row_key": key, **p})

    received = received or today()
    dest_name = f"{doc_id}_{slug(family)}_{version}_{received}{src.suffix.lower()}"
    dest = eng.path("01_received", dest_name)
    if dest.exists():
        raise SystemExit(f"{dest_name} already exists in 01_received. Originals are never overwritten.")
    shutil.copy2(src, dest)
    if extracted:
        ex = Path(extracted)
        shutil.copy2(ex, eng.path("01_received", f"{doc_id}_{slug(family)}_{version}_{received}.extracted{ex.suffix.lower()}"))
    if doc_type == "tb":
        eng.write("tb_lines", eng.read("tb_lines") + lines_added)
    elif doc_type == "schedule":
        eng.write("schedule_lines", eng.read("schedule_lines") + lines_added)

    if fam:
        prev = max(fam, key=lambda d: int(d["version"][1:]))
    for d in docs:
        if d["doc_id"] == doc_id and d["status"] == "current":
            d["status"], d["reason"] = "superseded", (d["reason"] + "; " if d["reason"] else "") + f"replaced by {version}"
    rec = {"doc_id": doc_id, "version": version, "family": family, "doc_type": doc_type, "entity": entity,
           "schedule_type": schedule_type, "period_end": period_end, "received": received,
           "file": f"01_received/{dest_name}", "sha256": digest, "status": "current", "reason": "", "logged_by": who}
    docs.append(rec)
    eng.write("documents", docs)
    eng.log(who, "intake", f"{doc_id} {version} {family} ({len(lines_added)} lines)")

    result = {"document": rec, "lines": len(lines_added), "warnings": warnings}
    if doc_type == "tb":
        total = round(sum(l["balance"] for l in lines_added), 2)
        result["tb_total"] = total
        if abs(total) > 0.005:
            result["warnings"].append(f"TB does not balance: debits minus credits = {total:,.2f}")
    if prev:
        result["diff"] = diff_versions(eng, doc_id, prev["version"], version)
        _write_diff(eng, doc_id, prev["version"], version, result["diff"])
        if doc_type == "tb":
            result["warnings"] += journals_now_in_tb(eng, entity, result["diff"])
    return result


def _fam_key(name: str) -> str:
    """Normalise a family name so names match ignoring case, spacing and macrons.

    For example ``"Kōwhai"`` matches ``"Kowhai"``.

    Args:
        name: The family name.

    Returns:
        str: The folded name.
    """
    import unicodedata
    folded = "".join(c for c in unicodedata.normalize("NFD", name) if unicodedata.category(c) != "Mn")
    return " ".join(folded.split()).casefold()


def journals_now_in_tb(eng: Engagement, entity: str, diff: dict) -> list[str]:
    """Warn when a revised TB already contains a journal from the register.

    If a new TB version moves an entity's accounts by exactly the amounts in a
    client late or correcting journal, the client has probably posted it, and
    applying the journal as well would count it twice.

    Args:
        eng: The engagement.
        entity: Entity code of the TB.
        diff: The version diff, from ``diff_versions``.

    Returns:
        list[str]: One warning per matching journal.
    """
    changes: dict[str, float] = {}
    for l in diff["changed"]:
        changes[l["key"]] = l["change"]
    for l in diff["added"]:
        changes[l["key"]] = l["amount"]
    out = []
    adj = {j["journal_id"]: j for j in eng.read("adjustments") if j["status"] in ("approved", "reported", "proposed", "awaiting second approval")}
    by_j: dict[str, list] = {}
    for l in eng.read("adjustment_lines"):
        if l["journal_id"] in adj and adj[l["journal_id"]]["journal_type"] in ("client_late", "correcting"):
            by_j.setdefault(l["journal_id"], []).append(l)
    for jid, ls in by_j.items():
        mine = [l for l in ls if l["entity"] == entity]
        if mine and all(abs(changes.get(l["account"], 0.0) - num(l["amount"])) < 0.01 for l in mine):
            out.append(f"This TB version moves {', '.join(l['account'] for l in mine)} by exactly the amounts in {jid} "
                       f"({adj[jid]['status']}). The client has probably posted it. Reject {jid} or the run will count it twice.")
    return out


def set_status(eng: Engagement, doc_id: str, version: str, status: str, reason: str, who: str) -> dict:
    """Set a document version's status by hand.

    Rejecting or superseding the current version brings back the latest
    earlier superseded version as current. Making a version current
    supersedes any other current version of the same document.

    Args:
        eng: The engagement.
        doc_id: Document ID, such as ``"D004"``.
        version: Version, such as ``"v2"``.
        status: ``current``, ``superseded`` or ``rejected``.
        reason: Why, recorded on the document and in the log.
        who: Who made the change.

    Returns:
        dict: The updated document row.

    Raises:
        SystemExit: If the document version doesn't exist.
    """
    docs = eng.read("documents")
    target = [d for d in docs if d["doc_id"] == doc_id and d["version"] == version]
    if not target:
        raise SystemExit(f"No document {doc_id} {version}")
    t = target[0]
    t["status"], t["reason"] = status, reason
    if status in ("rejected", "superseded"):
        # restore the latest earlier accepted version as current, if no other current
        fam = [d for d in docs if d["doc_id"] == doc_id]
        if not any(d["status"] == "current" for d in fam):
            earlier = [d for d in fam if d["status"] == "superseded" and d["version"] != version]
            if earlier:
                e = max(earlier, key=lambda d: int(d["version"][1:]))
                e["status"] = "current"
                e["reason"] = (e["reason"] + "; " if e["reason"] else "") + f"current again after {version} {status}"
    elif status == "current":
        for d in docs:
            if d["doc_id"] == doc_id and d is not t and d["status"] == "current":
                d["status"] = "superseded"
    eng.write("documents", docs)
    eng.log(who, f"document {status}", f"{doc_id} {version}: {reason}")
    return t


def _lines_for(eng: Engagement, doc_id: str, version: str) -> list[dict]:
    """Get one document version's lines in a form that can be diffed.

    TB lines are keyed by account. Schedule lines are summed by row key.

    Args:
        eng: The engagement.
        doc_id: Document ID.
        version: Version.

    Returns:
        list[dict]: Items with ``key``, ``label`` and ``amount``.
    """
    tb = [l for l in eng.read("tb_lines") if l["doc_id"] == doc_id and l["version"] == version]
    if tb:
        return [{"key": f"{l['account']}", "label": f"{l['account']} {l['account_name']}", "amount": num(l["balance"])} for l in tb]
    sl = [l for l in eng.read("schedule_lines") if l["doc_id"] == doc_id and l["version"] == version]
    agg: dict[str, dict] = {}
    for l in sl:
        k = l["row_key"]
        a = agg.setdefault(k, {"key": k, "label": f"{l['description']} · {l['category']}", "amount": 0.0})
        a["amount"] += num(l["amount"])
    return list(agg.values())


def diff_versions(eng: Engagement, doc_id: str, v_old: str, v_new: str) -> dict:
    """Compare two versions of a document line by line.

    Args:
        eng: The engagement.
        doc_id: Document ID.
        v_old: Earlier version.
        v_new: Later version.

    Returns:
        dict: ``doc_id``, ``from``, ``to``, ``total_old``, ``total_new``, and
        lists of ``added``, ``removed`` and ``changed`` items.
    """
    old = {l["key"]: l for l in _lines_for(eng, doc_id, v_old)}
    new = {l["key"]: l for l in _lines_for(eng, doc_id, v_new)}
    added = [new[k] for k in new if k not in old]
    removed = [old[k] for k in old if k not in new]
    changed = [{"key": k, "label": new[k]["label"], "old": old[k]["amount"], "new": new[k]["amount"],
                "change": round(new[k]["amount"] - old[k]["amount"], 2)}
               for k in new if k in old and abs(new[k]["amount"] - old[k]["amount"]) > 0.005]
    return {
        "doc_id": doc_id, "from": v_old, "to": v_new,
        "total_old": round(sum(l["amount"] for l in old.values()), 2),
        "total_new": round(sum(l["amount"] for l in new.values()), 2),
        "added": added, "removed": removed, "changed": changed,
    }


def _write_diff(eng: Engagement, doc_id: str, a: str, b: str, d: dict) -> None:
    """Write a version diff to ``04_outputs/version_diffs`` as a CSV.

    Args:
        eng: The engagement.
        doc_id: Document ID.
        a: Earlier version.
        b: Later version.
        d: The diff, from ``diff_versions``.
    """
    out = eng.path("04_outputs", "version_diffs")
    out.mkdir(parents=True, exist_ok=True)
    p = out / f"{doc_id}_{a}_to_{b}.csv"
    with open(p, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["change", "item", "old", "new", "difference"])
        for l in d["added"]:
            w.writerow(["added", l["label"], "", l["amount"], l["amount"]])
        for l in d["removed"]:
            w.writerow(["removed", l["label"], l["amount"], "", -l["amount"]])
        for l in d["changed"]:
            w.writerow(["changed", l["label"], l["old"], l["new"], l["change"]])
        w.writerow(["total", "", d["total_old"], d["total_new"], round(d["total_new"] - d["total_old"], 2)])
