"""Read expected journals and adjusted trial balances out of the answer-key workbooks.

The five answer keys use different layouts, so the reader finds the header row (one with
'Debit' and 'Credit', or the configured code/final columns) and maps columns by name.
This runs only in the grader (and the mock oracle), never inside the agent's session.
"""
from __future__ import annotations

import re
from pathlib import Path

import openpyxl


def norm_code(v) -> str:
    if v is None:
        return ""
    if isinstance(v, float) and v.is_integer():
        v = int(v)
    s = str(v).strip()
    return re.sub(r"\.0$", "", s)


def loose_code(v) -> str:
    """Digits/letters only, leading zeros dropped: '1-1100' -> '11100', '090' -> '90'."""
    s = re.sub(r"[^0-9A-Za-z]", "", norm_code(v)).upper()
    return s.lstrip("0") or s


def _num(v) -> float:
    if v is None or v == "":
        return 0.0
    if isinstance(v, (int, float)):
        return float(v)
    s = str(v).replace(",", "").replace("$", "").strip()
    neg = s.startswith("(") and s.endswith(")")
    s = s.strip("()")
    try:
        return -float(s) if neg else float(s)
    except ValueError:
        return 0.0


def _rows(path: Path, sheet: str) -> list[list]:
    wb = openpyxl.load_workbook(path, data_only=True, read_only=True)
    ws = wb[sheet]
    return [list(r) for r in ws.iter_rows(values_only=True)]


def _header(rows: list[list], must: list[str]) -> tuple[int, dict[str, int]]:
    for i, r in enumerate(rows[:30]):
        labels = [str(c).strip() if c is not None else "" for c in r]
        low = [l.lower() for l in labels]
        if all(any(m.lower() == l for l in low) for m in must):
            return i, {l: j for j, l in enumerate(labels) if l}
    raise ValueError(f"no header row with {must}")


def _col(hdr: dict[str, int], *names: str) -> int | None:
    low = {k.lower(): v for k, v in hdr.items()}
    for n in names:
        if n.lower() in low:
            return low[n.lower()]
    return None


def expected_journals(path: Path, sheet: str, kind: str = "adjusting", entity: str | None = None,
                      amount_only: bool = False) -> list[dict]:
    rows = _rows(path, sheet)
    h, hdr = _header(rows, ["Debit", "Credit"])
    c_ref = _col(hdr, "Ref")
    c_ent = _col(hdr, "Entity")
    c_desc = _col(hdr, "Description", "Narration", "Narrative", "Reclassification")
    c_code = _col(hdr, "Account code", "Code")
    c_acct = _col(hdr, "Account")
    c_name = _col(hdr, "Account name", "Account description", "FS line")
    c_grp = _col(hdr, "Group account")
    c_dr, c_cr = _col(hdr, "Debit"), _col(hdr, "Credit")
    if c_code is None and c_name is not None and c_acct is not None:
        c_code = c_acct              # E01 layout: 'Account' is the code, 'Account name' the name
    elif c_code is None and c_grp is not None:
        c_code = c_grp
    elif c_name is None:
        c_name = c_acct              # E05 layout: 'Account' holds names only
    journals: dict[str, dict] = {}
    order: list[str] = []
    ref = None
    for r in rows[h + 1:]:
        get = lambda c: r[c] if c is not None and c < len(r) else None
        if get(c_ref):
            ref = str(get(c_ref)).strip()
        dr, cr = _num(get(c_dr)), _num(get(c_cr))
        if not ref or (dr == 0 and cr == 0) or str(ref).lower().startswith("total"):
            continue
        j = journals.get(ref)
        if not j:
            j = journals[ref] = {"ref": ref, "kind": kind, "entity": entity or (str(get(c_ent)).strip() if get(c_ent) else None),
                                 "description": "", "lines": [], "amount_only": amount_only}
            order.append(ref)
        if get(c_desc) and not j["description"]:
            j["description"] = str(get(c_desc)).strip()
        code = norm_code(get(c_code)) if (c_code is not None and not amount_only) else ""
        j["lines"].append({"account": code, "name": str(get(c_name) or "").strip(), "amount": round(dr - cr, 2)})
    out = []
    for ref in order:
        j = journals[ref]
        j["total"] = round(sum(l["amount"] for l in j["lines"] if l["amount"] > 0), 2)
        if not any(l["account"] for l in j["lines"]):
            j["amount_only"] = True
        out.append(j)
    return out


def expected_adjusted_tb(path: Path, sheet: str, code_col: str, final_col: str, entity: str | None = None) -> dict[str, float]:
    rows = _rows(path, sheet)
    h, hdr = _header(rows, [code_col, final_col])
    cc, fc = _col(hdr, code_col), _col(hdr, final_col)
    unadj = _col(hdr, "Unadjusted", "Unadjusted (client)", "Unadjusted (Xero)")
    adj = _col(hdr, "Adjustments", "Adjusting journals", "AJEs")
    out: dict[str, float] = {}
    for r in rows[h + 1:]:
        code = norm_code(r[cc] if cc < len(r) else None)
        if not code or code.lower().startswith("total"):
            continue
        v = r[fc] if fc < len(r) else None
        if v is None and unadj is not None:     # FINAL column is a formula with no cached value
            v = _num(r[unadj]) + (_num(r[adj]) if adj is not None else 0.0)
        out[code] = round(_num(v), 2)
    return out


def load_grading_keys(manifest: dict, answer_dir: Path) -> dict:
    g = manifest.get("grading", {})
    journals, tbs, errors = [], [], []
    for spec in g.get("journals", []) or []:
        try:
            journals += expected_journals(answer_dir / spec["file"], spec["sheet"], spec.get("kind", "adjusting"),
                                          spec.get("entity"), spec.get("amount_only", False))
        except Exception as e:  # noqa: BLE001
            errors.append(f"journals {spec}: {e}")
    for spec in g.get("adjusted_tb", []) or []:
        try:
            tbs.append({"entity": spec.get("entity"),
                        "balances": expected_adjusted_tb(answer_dir / spec["file"], spec["sheet"],
                                                         spec["code_col"], spec["final_col"])})
        except Exception as e:  # noqa: BLE001
            errors.append(f"adjusted_tb {spec}: {e}")
    return {"journals": journals, "adjusted_tb": tbs, "errors": errors}
