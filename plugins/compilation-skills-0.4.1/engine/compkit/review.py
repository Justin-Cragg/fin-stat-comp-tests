"""The review page: one page at the engagement root showing the latest statements as they will print.

Every number opens its trace. Choosing a figure or a note reference narrows the checks, changes, journals,
documents and review points to that figure or note. The reviewer can compare with any earlier version
(figures, wording, notes and checks), and raise review points that are exported to a file and loaded with
``points import``.

The page is built from the records and each version's frozen statements, so it can be rebuilt at any time
(``review``) and works for versions saved before this page existed.
"""
from __future__ import annotations

import html
import json
import re
from pathlib import Path

from .store import Engagement, num
from .journals import lines_hash

ASSETS = Path(__file__).resolve().parent / "review_page"
LINEAGE_KINDS = ("figure", "figure_neg", "note", "note_tie")


def infer_refs(c: dict) -> list[str]:
    """Typed references for a check: its own ``refs`` plus what its id and figure say.

    Older runs (and checks written without refs) are covered by the check id patterns: ``note.<id>.*``,
    ``recon.<id>.<entity>``, ``py.note.<id>``, ``ref.<line>.ties`` and journal ids in journal checks.

    Args:
        c: A check row.

    Returns:
        list[str]: References such as ``fig:bs.ppe``, ``note:ppe``, ``journal:AJE-01`` and ``doc:D016``.
    """
    out = [r for r in (c.get("refs") or "").split("|") if r]
    cid = c.get("check_id", "")
    if c.get("figure_id"):
        f = c["figure_id"]
        out.append(f"note:{f[5:]}" if f.startswith("note.") and f.count(".") == 1 else f"fig:{f}")
    m = re.match(r"^(?:note|py\.note|recon)\.([a-z0-9-]+)\.", cid + ".")
    if m and m.group(1) not in ("unused", "schedule"):
        out.append(f"note:{m.group(1)}")
    m = re.match(r"^ref\.(.+)\.ties$", cid)
    if m:
        out.append(f"fig:{m.group(1)}")
    if cid.startswith("journal."):
        out += [f"journal:{j}" for j in re.findall(r"\b[A-Z]{2,4}-\d+\b", cid + " " + (c.get("detail") or ""))]
    return list(dict.fromkeys(out))


def _rows(eng: Engagement, table: str, run: str) -> list[dict]:
    """One run's rows of a run-keyed table.

    Args:
        eng: The engagement.
        table: Table name.
        run: Run folder name.

    Returns:
        list[dict]: The rows.
    """
    return [r for r in eng.read(table) if r.get("run") == run]


def scope_index(figures: dict, links: dict, checks: list[dict], journals: dict, jl: dict, tb: dict, sl: dict,
                recons: dict, notes: dict, line_note: dict, journal_figs: dict, docs: dict) -> dict:
    """For every figure and note, what the review page shows when it is selected.

    A figure's lineage is the figure and everything it is made of, followed down its links (sub-figures,
    its note and note figures, and tie links), but not the totals above it: selecting a total shows what is
    in it, selecting a line doesn't show everything in the total. A note's lineage is its own figures and
    the statement lines that refer to it.

    Args:
        figures: Figures keyed by id.
        links: Links grouped by parent figure.
        checks: The run's checks, each with ``refs`` as a list.
        journals: Journals keyed by id.
        jl: Journal lines keyed by link child id.
        tb: TB lines keyed by line id.
        sl: Schedule lines keyed by line id.
        recons: Reconciliations keyed by id.
        notes: Notes keyed by note id (``figs``, ``lines``, ``schedule_type``).
        line_note: Statement line id mapped to the note it refers to.
        journal_figs: Journal id mapped to the statement and note lines its lines map to.
        docs: Documents keyed by doc id.

    Returns:
        dict: ``"fig:<id>"`` and ``"note:<id>"`` mapped to ``figs`` (lineage figure ids), ``notes``,
        ``checks`` (indices into ``checks``), ``journals`` and ``docs``.
    """
    def walk(start: list[str]):
        figs, leaves, seen = [], [], set()
        stack = list(start)
        while stack:
            fid = stack.pop()
            if fid in seen:
                continue
            seen.add(fid)
            if fid in figures:
                figs.append(fid)
            for l in links.get(fid, []):
                if l["child_kind"] in LINEAGE_KINDS:
                    stack.append(l["child_id"])
                else:
                    leaves.append(l)
        return figs, leaves

    stype_docs: dict[str, list] = {}
    for d, v in docs.items():
        for t in (v.get("schedule_type") or "").split("|"):
            if t:
                stype_docs.setdefault(t, []).append(d)

    def build(figs, leaves, extra_notes=()):
        fset = set(figs)
        nts = list(dict.fromkeys([*extra_notes, *[line_note[f] for f in figs if f in line_note],
                                  *[figures[f]["statement"][5:] for f in figs if figures[f]["statement"].startswith("note.")]]))
        nts = [n for n in nts if n in notes]
        js, ds = [], []
        for l in leaves:
            k, cid = l["child_kind"], l["child_id"]
            if k == "journal" and cid in jl:
                js.append(jl[cid]["journal_id"])
            elif k == "tb" and cid in tb:
                ds.append(tb[cid]["doc_id"])
            elif k == "schedule" and cid in sl:
                ds.append(sl[cid]["doc_id"])
            elif k == "recon" and cid in recons:
                ds += re.findall(r"\bD\d+\b", recons[cid].get("doc_ref") or "")
        js += [j for j, fs in journal_figs.items() if fset & set(fs)]
        js = [j for j in dict.fromkeys(js) if j in journals]
        for j in js:
            ev = journals[j].get("evidence") or ""
            if ev in docs:
                ds.append(ev)
        for r in recons.values():
            if r.get("note_id") in nts:
                ds += re.findall(r"\bD\d+\b", r.get("doc_ref") or "")
        for n in nts:
            ds += stype_docs.get(notes[n].get("schedule_type") or "", [])
        ds = [d for d in dict.fromkeys(ds) if d in docs]
        want = {f"fig:{f}" for f in figs} | {f"note:{n}" for n in nts} | {f"journal:{j}" for j in js} | {f"doc:{d}" for d in ds}
        cs = [i for i, c in enumerate(checks) if want & set(c["refs"])]
        return {"figs": figs, "notes": nts, "checks": cs, "journals": js, "docs": ds}

    out = {}
    for fid in figures:
        out[f"fig:{fid}"] = build(*walk([fid]))
    for nid, n in notes.items():
        refs_ = [l for l, x in line_note.items() if x == nid]
        figs, leaves = walk(list(n["figs"]) + list(n["lines"]) + refs_)
        out[f"note:{nid}"] = build(figs, leaves, [nid])
    return out


def note_ties(notes: dict, figures: dict, links: dict, line_note: dict, checks: list[dict]) -> dict:
    """How each note's references tie: the statement lines that refer to it against the note's figures.

    The note's own group of statement lines ties, together, to the note total. Any other line that refers
    to the note ties to the note figure it is linked to (``note_tie``), or is shown as not tying.

    Args:
        notes: Notes keyed by note id.
        figures: Figures keyed by id.
        links: Links grouped by parent figure.
        line_note: Statement line id mapped to the note it refers to.
        checks: The run's checks.

    Returns:
        dict: Note id mapped to a list of ties, each with ``lines``, ``cy`` and ``py`` (the lines' total),
        ``target`` (a note figure id or blank), ``target_cy``, ``target_py``, ``check`` (its id, status
        and detail).
    """
    by_id = {c["check_id"]: c for c in checks}
    out: dict[str, list] = {}
    for nid, n in notes.items():
        ties = []
        group = [l for l in n["lines"] if l in figures]
        total = f"note.{nid}.total"
        if group and total in figures:
            c = by_id.get(f"note.{nid}.ties") or {}
            ties.append({"kind": "group", "lines": group, "cy": sum(figures[l]["cy"] for l in group),
                         "py": sum(figures[l]["py"] for l in group), "target": total,
                         "target_cy": figures[total]["cy"], "target_py": figures[total]["py"],
                         "check": {k: c.get(k, "") for k in ("check_id", "status", "detail")}})
        for l, x in line_note.items():
            if x != nid or l in group or l not in figures:
                continue
            t = next((k["child_id"] for k in links.get(l, []) if k["child_kind"] == "note_tie"), "")
            c = by_id.get(f"ref.{l}.ties") or {}
            ties.append({"kind": "line", "lines": [l], "cy": figures[l]["cy"], "py": figures[l]["py"], "target": t,
                         "target_cy": figures[t]["cy"] if t in figures else None,
                         "target_py": figures[t]["py"] if t in figures else None,
                         "check": {k: c.get(k, "") for k in ("check_id", "status", "detail")}})
        out[nid] = ties
    return out


def payload(eng: Engagement, start: str | None = None) -> tuple[dict, str]:
    """Everything the review page needs, for the latest run.

    Args:
        eng: The engagement.
        start: Figure to open on, if any. Otherwise the page opens on the whole engagement.

    Returns:
        tuple[dict, str]: The page data, and the statements HTML with ``data-block`` on each block.

    Raises:
        SystemExit: If there are no runs yet, or the latest run's statements aren't saved.
    """
    from .build import load_mapping, map_for
    from .textdiff import cut
    from .versions import compare_versions, run_doc
    runs = eng.runs()
    if not runs:
        raise SystemExit("No runs yet: `run` builds the statements and the review page.")
    run = runs[-1]
    doc = run_doc(eng, run)
    if doc is None:
        raise SystemExit(f"The statements for {run} aren't saved, so the review page can't be built. Run again.")
    tables = {"figures": eng.read("figures"), "links": eng.read("links"), "checks": eng.read("checks")}
    cuts = {run: cut(doc)}
    cur = cuts[run]
    figs = {}
    for f in tables["figures"]:
        if f["run"] == run:
            figs[f["figure_id"]] = {"label": f["label"], "kind": f["kind"], "cy": num(f["cy"]), "py": num(f["py"]),
                                    "statement": f["statement"], "parent": f.get("parent", "")}
    py_ids = set()
    pyp = eng.path("00_prior_year", "py_figures.csv")
    if pyp.exists():
        import csv
        with open(pyp, newline="", encoding="utf-8-sig") as fh:
            py_ids = {r["figure_id"] for r in csv.DictReader(fh)}
    for k, v in figs.items():
        v["has_py"] = k in py_ids
    links: dict[str, list] = {}
    used = set()
    for l in tables["links"]:
        if l["run"] == run:
            links.setdefault(l["figure_id"], []).append(
                {"child_id": l["child_id"], "child_kind": l["child_kind"], "amount": num(l["amount"])})
            used.add(l["child_id"])
    tb_all = eng.read("tb_lines")
    tb = {l["line_id"]: {**l, "balance": num(l["balance"])} for l in tb_all if l["line_id"] in used}
    sl = {l["line_id"]: {**l, "amount": num(l["amount"])} for l in eng.read("schedule_lines") if l["line_id"] in used}
    docs_rows = eng.read("documents")
    status = {(d["doc_id"], d["version"]): d["status"] for d in docs_rows}
    hist: dict[str, list] = {}
    for l in tb_all:
        hist.setdefault(f"{l['entity']}|{l['account']}", []).append(
            {"doc_id": l["doc_id"], "version": l["version"], "balance": num(l["balance"]),
             "status": status.get((l["doc_id"], l["version"]), "")})
    hist = {k: v for k, v in hist.items() if len(v) > 1}
    names = {(l["entity"], l["account"]): l["account_name"] for l in tb_all}
    mapping = load_mapping(eng)
    for (ent, acct), m in mapping.items():
        names.setdefault((ent, acct), m.get("account_name", ""))
    adj = eng.read("adjustments")
    al = eng.read("adjustment_lines")
    journals, journal_figs, jl = {}, {}, {}
    for j in adj:
        ls = [l for l in al if l["journal_id"] == j["journal_id"]]
        journals[j["journal_id"]] = {**j, "total": num(j["total"]), "page_hash": lines_hash(eng, j["journal_id"]),
                                     "lines": [{"entity": l["entity"], "account": l["account"], "amount": num(l["amount"]),
                                                "name": names.get((l["entity"], l["account"]), "")} for l in ls]}
        hit = []
        for l in ls:
            m = map_for(mapping, l["entity"], l["account"]) or {}
            hit += [m.get("statement_line", "")]
            if m.get("note_line"):
                hit += [f for f in figs if f.endswith("." + re.sub(r"[^a-z0-9]+", "_", m["note_line"].lower()).strip("_"))]
        journal_figs[j["journal_id"]] = [h for h in dict.fromkeys(hit) if h in figs]
        for l in ls:
            jid = f"JL:{j['journal_id']}:{l['line_no']}"
            if jid in used:
                jl[jid] = {"journal_id": j["journal_id"], "entity": l["entity"],
                           "account": f"{l['account']} {names.get((l['entity'], l['account']), '')}".strip(),
                           "type": j["journal_type"], "reason": j["reason"]}
    for cid in used:   # journal lines from a run whose journal has since been edited
        if cid.startswith("JL:") and cid not in jl:
            jid = cid.split(":")[1]
            jl[cid] = {"journal_id": jid, "entity": "", "account": cid, "type": journals.get(jid, {}).get("journal_type", ""),
                       "reason": journals.get(jid, {}).get("reason", "")}
    docs = {}
    for d in docs_rows:
        fam = docs.setdefault(d["doc_id"], {"family": d["family"], "versions": [], "current": d["version"],
                                            "schedule_type": d.get("schedule_type", ""), "doc_type": d.get("doc_type", "")})
        fam["versions"].append({k: d.get(k, "") for k in ("version", "status", "received", "reason", "file")})
        if d["status"] == "current":
            fam["current"] = d["version"]
    recons = {r["recon_id"]: {**r, **{k: num(r[k]) for k in ("tb_balance", "schedule_total", "difference")}}
              for r in _rows(eng, "reconciliations", run)}
    checks = [{**c, "refs": infer_refs(c)} for c in tables["checks"] if c["run"] == run]
    # notes as printed: number and title from the statements, lines and schedule from the catalogue
    disc = {n["note_id"]: n for n in eng.read("disclosures")}
    notes = {}
    for n in cur["notes"]:
        nid = n["nid"]
        d = disc.get(nid, {})
        notes[nid] = {"no": n["no"], "title": n["title"],
                      "lines": [x for x in (d.get("statement_line") or "").split("|") if x],
                      "schedule_type": d.get("schedule_type", ""),
                      "figs": [f for f, v in figs.items() if v["statement"] == f"note.{nid}"]}
    by_no = {n["no"]: n["nid"] for n in cur["notes"] if n["no"]}
    line_note = {l["fig"]: by_no[l["note_ref"]] for l in cur["lines"] if l["note_ref"] in by_no}
    scope = scope_index(figs, links, checks, journals, jl, tb, sl, recons, notes, line_note, journal_figs, docs)
    ties = note_ties(notes, figs, links, line_note, checks)
    # every earlier version, to compare with
    versions = []
    for r in runs:
        parts = r.split("_")
        versions.append({"run": r, "tag": parts[0], "label": " ".join(parts[1:-1]).replace("_", " "), "date": parts[-1]})
    compare = {}
    for r in runs[:-1]:
        c = compare_versions(eng, r, run, cuts, tables)
        compare[r.split("_")[0]] = c
    prof = eng.profile()
    pts = eng.read("review_points")
    reps = eng.read("review_point_replies")
    data = {
        "key": f"{prof['client']}|{prof['balance_date']}", "client": prof["client"], "run": run, "tag": run.split("_")[0],
        "versions": versions, "base": runs[-2].split("_")[0] if len(runs) > 1 else None,
        "figures": figs, "links": links, "tb": tb, "sl": sl, "jl": jl, "journals": journals, "docs": docs,
        "recons": recons, "checks": checks, "compare": compare, "tb_history": hist,
        "notes": notes, "note_by_no": by_no, "line_note": line_note, "ties": ties, "scope": scope,
        "sections": cur["sections"],
        "points": pts, "replies": reps, "signoffs": eng.read("signoffs"),
        "py_source": "00_prior_year/py_figures.csv (from last year's signed statements)",
        "start": start if start and start in figs else None,
    }
    return data, cur["html"]


def build_root_page(eng: Engagement, start: str | None = None) -> Path:
    """Write ``review.html`` at the engagement root for the latest run.

    Args:
        eng: The engagement.
        start: Figure to open on, if any.

    Returns:
        Path: The page written.
    """
    data, doc = payload(eng, start)
    prof = eng.profile()
    run = data["run"]
    css_fs = eng.path("05_template", "style.css").read_text(encoding="utf-8")
    meta = (f"Balance date {prof['balance_date']} · {prof['framework']} · version {data['tag']} "
            f"({run}) · {len(prof['entities'])} entit{'y' if len(prof['entities']) == 1 else 'ies'}")
    page = (ASSETS / "page.html").read_text(encoding="utf-8")
    page = (page.replace("__TITLE__", html.escape(f"{prof['client']} FY{prof['year']} Review"))
            .replace("__CLIENT__", html.escape(prof["client"])).replace("__META__", html.escape(meta))
            .replace("__CSS__", (ASSETS / "review.css").read_text(encoding="utf-8"))
            .replace("__FS_CSS__", css_fs).replace("__DOC__", doc)
            .replace("__JS__", (ASSETS / "review.js").read_text(encoding="utf-8"))
            .replace("__DATA__", json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")))   # no markup in the script
    out = eng.path("review.html")
    out.write_text(page, encoding="utf-8")
    return out
