"""NZ IFRS RDR disclosure checklist: for a Tier 2 set, look in the rendered statements for each
disclosure the balances call for. It finds wording, not quality: the preparer still reads the notes."""
from __future__ import annotations

import csv
import re

from .proof import plain_text
from .store import PLUGIN_ROOT


def applies_to(framework: str) -> bool:
    """Whether the checklist runs for this reporting framework."""
    return bool(re.search(r"\brdr\b|tier[\s-]?2\b|nz ifrs(?! for)", framework or "", re.I))


def checklist(run: str, doc_html: str, prof: dict, figs: dict) -> tuple[list[dict], str]:
    """Check the statements against the RDR checklist.

    Args:
        run: Run tag the check rows belong to.
        doc_html: The rendered statements HTML.
        prof: The engagement profile (uses ``framework``).
        figs: Figures keyed by figure ID, with ``cy`` and ``py``.

    Returns:
        tuple[list[dict], str]: One check per item that applies (``pending`` when nothing was found,
        so a reviewer can explain why it doesn't apply) and the checklist as Markdown. Both are empty
        for other frameworks.
    """
    if not applies_to(prof.get("framework", "")):
        return [], ""
    # the compilation report names the framework and responsibilities: it is not a disclosure
    body = doc_html.split("Compilation Report")[0]
    text = plain_text(body)
    with open(PLUGIN_ROOT / "catalogue" / "rdr_checklist.csv", newline="", encoding="utf-8-sig") as f:
        items = list(csv.DictReader(f))
    checks, md = [], ["# NZ IFRS RDR disclosure checklist\n", "| Item | Found | If not |", "|---|---|---|"]
    for i in items:
        when = [x for x in (i["when"] or "").split("|") if x]
        if when and not any(abs(figs.get(x, {}).get(p, 0) or 0) >= 1 for x in when for p in ("cy", "py")):
            continue
        found = bool(re.search(i["find"], text, re.I))
        checks.append({"run": run, "check_id": f"disclosure.rdr.{i['id']}", "area": "Disclosure",
                       "description": f"RDR disclosure: {i['requirement']}", "status": "pass" if found else "pending",
                       "detail": "" if found else f"Not found in the statements. {i['fix']}, or have a reviewer explain "
                                                  "why it doesn't apply", "figure_id": ""})
        md.append(f"| {i['requirement']} | {'yes' if found else 'NO'} | {'' if found else i['fix']} |")
    return checks, "\n".join(md) + "\n"
