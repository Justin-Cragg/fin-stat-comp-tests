"""Runs are numbered versions that never change once written. Change reports explain every
figure that moved between two runs, down to the document version or journal that caused it."""
from __future__ import annotations

import csv
import hashlib
import json
import shutil

from .store import Engagement, num, slug, today


def next_run_name(eng: Engagement, label: str) -> str:
    """Build the folder name for the next run.

    Args:
        eng: The engagement.
        label: Short description of the run, such as ``"late journals"``.

    Returns:
        str: A name such as ``"v4_late_journals_2026-11-27"``. The label falls
        back to ``"run"`` if it has no usable characters.
    """
    n = len(eng.runs()) + 1
    return f"v{n}_{slug(label).lower() or 'run'}_{today()}"


def snapshot(eng: Engagement, run_dir: str) -> None:
    """Freeze the current records into a new run folder in ``03_versions``.

    Copies every record table, the profile and the prior-year figures, then
    writes ``manifest.json`` with a SHA-256 of each file so later edits to the
    frozen copy can be detected.

    Args:
        eng: The engagement.
        run_dir: Name of the new run folder, from ``next_run_name``.

    Raises:
        SystemExit: If the run folder already exists. Versions are never overwritten.
    """
    d = eng.path("03_versions", run_dir)
    if d.exists():
        raise SystemExit(f"{run_dir} already exists. Versions are never overwritten.")
    d.mkdir(parents=True)
    for p in eng.path("02_records").glob("*.csv"):
        shutil.copy2(p, d / p.name)
    shutil.copy2(eng.profile_path, d / "profile.json")
    py = eng.path("00_prior_year", "py_figures.csv")
    if py.exists():
        shutil.copy2(py, d / "py_figures.csv")
    manifest = {p.name: _sha(p) for p in sorted(d.iterdir()) if p.is_file()}
    with open(d / "manifest.json", "w", encoding="utf-8") as f:
        json.dump({"run": run_dir, "files": manifest}, f, indent=1)


def _sha(p) -> str:
    """Hash a file's contents.

    Args:
        p: Path of the file.

    Returns:
        str: The SHA-256 hex digest.
    """
    return hashlib.sha256(p.read_bytes()).hexdigest()


def verify_versions(eng: Engagement) -> dict:
    """Check every frozen run against the fingerprints written when it was saved.

    Args:
        eng: The engagement.

    Returns:
        dict: Run folder name mapped to ``"ok"``, a note that the run has no
        manifest, or a message naming the files that changed, went missing or
        were added since the run was saved.
    """
    out = {}
    for run in eng.runs():
        d = eng.path("03_versions", run)
        m = d / "manifest.json"
        if not m.exists():
            out[run] = "no manifest (saved before version fingerprints were added)"
            continue
        files = json.loads(m.read_text(encoding="utf-8"))["files"]
        bad = [n for n, h in files.items() if not (d / n).exists() or _sha(d / n) != h]
        extra = [p.name for p in d.iterdir() if p.is_file() and p.name not in files and p.name != "manifest.json"]
        out[run] = "ok" if not bad and not extra else f"CHANGED since it was saved: {', '.join(bad + extra)}"
    return out


def leaf_key(child_id: str, tb_idx: dict, sl_idx: dict) -> tuple[str, str]:
    """Give a traced source line a key that stays the same across runs.

    Line IDs change between runs, so a TB line is keyed by entity and account
    and a schedule line by entity, schedule type and row key.

    Args:
        child_id: Link child ID, such as ``"TB:..."``, ``"SL:..."`` or ``"JL:..."``.
        tb_idx: TB lines keyed by line ID.
        sl_idx: Schedule lines keyed by line ID.

    Returns:
        tuple[str, str]: The stable key, and a readable label naming the source
        document and version. Unknown IDs are returned as both key and label.
    """
    if child_id.startswith("TB:"):
        l = tb_idx.get(child_id)
        if l:
            return f"TB|{l['entity']}|{l['account']}", f"{l['entity']} {l['account']} {l['account_name']} ({l['doc_id']} {l['version']})"
    if child_id.startswith("SL:"):
        l = sl_idx.get(child_id)
        if l:
            return (f"SL|{l['entity']}|{l['schedule_type']}|{l['row_key']}",
                    f"{l['description']} · {l['category']} ({l['doc_id']} {l['version']}, {l['src_ref']})")
    if child_id.startswith("JL:"):
        return child_id, f"Journal {child_id.split(':')[1]}"
    return child_id, child_id


def expand(fid: str, kids: dict, tb_idx, sl_idx, sign=1.0, seen=None) -> dict[str, tuple[float, str]]:
    """Break a figure down into the source lines it is built from.

    Follows the links from the figure down through sub-figures to TB, journal
    and schedule lines, applying signs on the way. Cash flow figures are not
    expanded through their sub-figures. Cycles are skipped.

    Args:
        fid: Figure ID to expand.
        kids: Links for one run, grouped by parent figure ID.
        tb_idx: TB lines keyed by line ID.
        sl_idx: Schedule lines keyed by line ID.
        sign: Multiplier carried down from the parent (1.0 or -1.0).
        seen: Figure IDs already on the path, used to stop cycles.

    Returns:
        dict[str, tuple[float, str]]: Stable source key mapped to the signed
        amount it contributes and its readable label.
    """
    seen = seen or set()
    if fid in seen:
        return {}
    seen = seen | {fid}
    out: dict[str, tuple[float, str]] = {}
    for l in kids.get(fid, []):
        k = l["child_kind"]
        a = num(l["amount"])
        if k in ("tb", "journal", "schedule"):
            key, label = leaf_key(l["child_id"], tb_idx, sl_idx)
            prev = out.get(key, (0.0, label))
            out[key] = (prev[0] + sign * a, label)
        elif k in ("figure", "figure_neg") and not fid.startswith("cf."):
            s = -1.0 if k == "figure_neg" else 1.0
            for key, (v, label) in expand(l["child_id"], kids, tb_idx, sl_idx, sign * s, seen).items():
                prev = out.get(key, (0.0, label))
                out[key] = (prev[0] + v, label)
    return out


def change_report(eng: Engagement, old_run: str, new_run: str) -> dict:
    """Explain every figure that moved between two runs.

    For each figure whose current-year amount moved by 50 cents or more, the
    report lists the source lines whose contributions changed. It also lists
    prior-year comparatives that changed, and the documents and journals that
    are new or changed status between the two runs. Writes JSON, CSV and
    Markdown versions to ``04_outputs``.

    Args:
        eng: The engagement.
        old_run: Earlier run folder name.
        new_run: Later run folder name.

    Returns:
        dict: The report, with keys ``from``, ``to``, ``moved``, ``py_moved``,
        ``documents`` and ``journals``.
    """
    figs = eng.read("figures")
    links = eng.read("links")
    old = {f["figure_id"]: f for f in figs if f["run"] == old_run}
    new = {f["figure_id"]: f for f in figs if f["run"] == new_run}
    tb_idx = {l["line_id"]: l for l in eng.read("tb_lines")}
    sl_idx = {l["line_id"]: l for l in eng.read("schedule_lines")}

    def kids_for(run):
        """Group one run's links by parent figure.

        Args:
            run: Run folder name.

        Returns:
            dict[str, list]: Parent figure ID mapped to its link rows.
        """
        k: dict[str, list] = {}
        for l in links:
            if l["run"] == run:
                k.setdefault(l["figure_id"], []).append(l)
        return k
    ko, kn = kids_for(old_run), kids_for(new_run)
    # lines shown only when another figure has a balance (equity attributable to owners, when there's an NCI)
    hidden = set()
    try:
        import json as _json
        with open(eng.path("05_template", "structure.json"), encoding="utf-8") as fh:
            for st in _json.load(fh)["statements"]:
                for l in st["lines"]:
                    dep = l.get("only_if")
                    for d in ([dep] if isinstance(dep, str) else dep or []):
                        if all(abs(num(r.get(d, {}).get(p, 0))) < 0.5 for r in (old, new) for p in ("cy", "py")):
                            hidden.add(l["id"])
    except (OSError, KeyError, ValueError):
        pass
    moved = []
    for fid in sorted((set(old) | set(new)) - hidden):
        a = num(old.get(fid, {}).get("cy", 0))
        b = num(new.get(fid, {}).get("cy", 0))
        if abs(b - a) < 0.5:
            continue
        lo, ln = expand(fid, ko, tb_idx, sl_idx), expand(fid, kn, tb_idx, sl_idx)
        causes = []
        for key in sorted(set(lo) | set(ln)):
            x, y = lo.get(key, (0.0, ""))[0], ln.get(key, (0.0, ""))[0]
            if abs(y - x) >= 0.5:
                label = (ln.get(key) or lo.get(key))[1]
                causes.append({"source": label, "old": round(x, 2), "new": round(y, 2), "change": round(y - x, 2)})
        f = new.get(fid) or old.get(fid)
        moved.append({"figure_id": fid, "label": f["label"], "statement": f["statement"], "old": a, "new": b,
                      "change": round(b - a, 2), "causes": causes})
    py_moved = []
    for fid in sorted(set(old) | set(new)):
        a, b = num(old.get(fid, {}).get("py", 0)), num(new.get(fid, {}).get("py", 0))
        if abs(b - a) >= 0.5:
            f = new.get(fid) or old.get(fid)
            py_moved.append({"figure_id": fid, "label": f["label"], "old": a, "new": b, "change": round(b - a, 2)})
    # what arrived between the runs
    docs_old = _records_at(eng, old_run, "documents")
    docs_new = _records_at(eng, new_run, "documents")
    k_old = {(d["doc_id"], d["version"]): d["status"] for d in docs_old}
    new_docs = [d for d in docs_new if (d["doc_id"], d["version"]) not in k_old or k_old[(d["doc_id"], d["version"])] != d["status"]]
    j_old = {j["journal_id"]: j["status"] for j in _records_at(eng, old_run, "adjustments")}
    new_j = [j for j in _records_at(eng, new_run, "adjustments") if j_old.get(j["journal_id"]) != j["status"]]
    rep = {"from": old_run, "to": new_run, "moved": moved, "py_moved": py_moved,
           "documents": [{"doc_id": d["doc_id"], "version": d["version"], "family": d["family"], "status": d["status"],
                          "reason": d["reason"]} for d in new_docs],
           "journals": [{"journal_id": j["journal_id"], "type": j["journal_type"], "reason": j["reason"], "status": j["status"],
                         "total": j["total"]} for j in new_j]}
    out = eng.path("04_outputs", f"change_report_{old_run.split('_')[0]}_to_{new_run.split('_')[0]}")
    with open(out.with_suffix(".json"), "w", encoding="utf-8") as fh:
        json.dump(rep, fh, indent=1)
    with open(out.with_suffix(".csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["figure", "label", "old", "new", "change", "caused by", "cause change"])
        for m in moved:
            if not m["causes"]:
                w.writerow([m["figure_id"], m["label"], m["old"], m["new"], m["change"], "", ""])
            for c in m["causes"]:
                w.writerow([m["figure_id"], m["label"], m["old"], m["new"], m["change"], c["source"], c["change"]])
    with open(out.with_suffix(".md"), "w", encoding="utf-8") as fh:
        fh.write(f"# What changed from {old_run} to {new_run}\n\n")
        if rep["documents"]:
            fh.write("## New or changed documents\n\n" + "".join(
                f"- {d['doc_id']} {d['version']} {d['family']}: {d['status']}{' (' + d['reason'] + ')' if d['reason'] else ''}\n"
                for d in rep["documents"]) + "\n")
        if rep["journals"]:
            fh.write("## New or changed journals\n\n" + "".join(
                f"- {j['journal_id']} ({j['type']}, {j['status']}): {j['reason']}\n" for j in rep["journals"]) + "\n")
        fh.write("## Figures that moved\n\n| Figure | Before | After | Change | Caused by |\n|---|---:|---:|---:|---|\n")
        for m in moved:
            cause = "; ".join(f"{c['source']} {c['change']:+,.0f}" for c in m["causes"]) or "derived"
            fh.write(f"| {m['label']} ({m['figure_id']}) | {m['old']:,.0f} | {m['new']:,.0f} | {m['change']:+,.0f} | {cause} |\n")
        if not moved:
            fh.write("No figures moved.\n")
        if py_moved:
            fh.write("\n## Prior year comparatives that changed\n\nLast year's figures are meant to be fixed. "
                     "Check why these changed (00_prior_year/history holds the replaced file).\n\n"
                     "| Figure | Before | After | Change |\n|---|---:|---:|---:|\n" + "".join(
                         f"| {m['label']} ({m['figure_id']}) | {m['old']:,.0f} | {m['new']:,.0f} | {m['change']:+,.0f} |\n" for m in py_moved))
    return rep


def _records_at(eng: Engagement, run: str, table: str) -> list[dict]:
    """Read a record table as it was frozen in a run.

    Args:
        eng: The engagement.
        run: Run folder name.
        table: Table name.

    Returns:
        list[dict]: The rows, or an empty list if that run has no such table.
    """
    p = eng.path("03_versions", run, f"{table}.csv")
    if not p.exists():
        return []
    with open(p, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def section_extras(eng: Engagement, notes: list[dict]) -> dict[str, str]:
    """Collect the wording behind each statement and note.

    Used with ``section_fingerprints`` so that a sign-off is cleared when the
    words change, not only when the numbers change.

    Args:
        eng: The engagement.
        notes: Disclosure rows for the notes in this run.

    Returns:
        dict[str, str]: Section key (``pl``, ``bs``, ``eq``, ``cf`` or
        ``note.<id>``) mapped to its wording. Statements share the template
        structure file; notes use their title and narrative file.
    """
    tpl = eng.path("05_template")
    out = {}
    try:
        st = (tpl / "structure.json").read_text(encoding="utf-8")
    except OSError:
        st = ""
    for sec in ("pl", "bs", "eq", "cf"):
        out[sec] = st
    for n in notes:
        p = tpl / "notes" / (n.get("narrative") or "")
        txt = p.read_text(encoding="utf-8") if n.get("narrative") and p.is_file() else ""
        out[f"note.{n['note_id']}"] = n.get("title", "") + "|" + txt
    return out


def section_fingerprints(figures: list[dict], extras: dict[str, str] | None = None) -> dict[str, str]:
    """Fingerprint each statement and note, so a sign-off clears if anything in it changes.

    Args:
        figures: Figure rows for one run.
        extras: Optional wording per section, from ``section_extras``.

    Returns:
        dict[str, str]: Section key mapped to a 12-character hash of its figure
        IDs, labels, rounded amounts and wording.
    """
    groups: dict[str, list] = {}
    for f in figures:
        groups.setdefault(f["statement"], []).append(
            f"{f['figure_id']}={f['label']}={round(float(f['cy']))}/{round(float(f['py']))}")
    extras = extras or {}
    return {k: hashlib.sha1(("|".join(sorted(v)) + "#" + extras.get(k, "")).encode()).hexdigest()[:12]
            for k, v in groups.items()}
