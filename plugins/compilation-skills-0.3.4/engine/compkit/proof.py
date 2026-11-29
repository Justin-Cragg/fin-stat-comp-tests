"""Proofing: the checks a script can do reliably. The proofing skill then has the agent read
proof_text.txt for grammar and house style, using the firm word list and style guide."""
from __future__ import annotations

import html
import re
import unicodedata

from .store import PLUGIN_ROOT


def round_disp(v, rounding=1):
    """Display rounding, as in the statements (half away from zero)."""
    from .render import round_disp as _r
    return _r(v, rounding)

US_TO_NZ = {
    "organization": "organisation", "organizations": "organisations", "recognize": "recognise",
    "recognized": "recognised", "recognizes": "recognises", "amortization": "amortisation",
    "amortized": "amortised", "capitalized": "capitalised", "capitalize": "capitalise",
    "labor": "labour", "favorable": "favourable", "unfavorable": "unfavourable", "center": "centre",
    "analyze": "analyse", "analyzed": "analysed", "utilize": "utilise", "utilized": "utilised",
    "judgment": "judgement", "program": "programme", "license": "licence (noun)", "realized": "realised",
    "realize": "realise", "characterized": "characterised", "finalize": "finalise", "finalized": "finalised",
}


def plain_text(doc_html: str) -> str:
    """Turn rendered statement HTML into plain text for proofing.

    Table cells become ``|``-separated text and block elements end a line.

    Args:
        doc_html: The rendered statements HTML.

    Returns:
        str: The text with tags removed, entities unescaped and runs of spaces collapsed.
    """
    t = re.sub(r"<(td|th)[^>]*>", " | ", doc_html)
    t = re.sub(r"</(p|tr|h1|h2|h3|section|div)>", "\n", t)
    t = re.sub(r"<[^>]+>", "", t)
    t = html.unescape(t)
    return re.sub(r"[ \t]+", " ", t)


def _fold(s: str) -> str:
    """Strip accents and lower-case text, so names compare ignoring macrons and case.

    Args:
        s: Any text.

    Returns:
        str: The folded text.
    """
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn").lower()


def firm_words() -> set[str]:
    """Load the firm word list from the plugin catalogue.

    Returns:
        set[str]: Lower-cased words, skipping blank lines and ``#`` comments.
        Empty if the word list file doesn't exist.
    """
    p = PLUGIN_ROOT / "catalogue" / "wordlist.txt"
    if not p.exists():
        return set()
    return {w.strip().lower() for w in p.read_text(encoding="utf-8").splitlines() if w.strip() and not w.startswith("#")}


def proof(run: str, doc_html: str, prof: dict, figs: dict) -> tuple[list[dict], str]:
    """Run the scripted proofing checks over the rendered statements.

    Checks NZ English spelling, repeated words, unfinished template
    placeholders, prior-year dates left over from last year, consistent client
    name spelling, engine working labels left in the statements, and notes whose
    wording says "nil" or "no" while their table has a total. Grammar and house
    style are left to the proofing skill, which reads the returned text.

    Args:
        run: Run tag the check rows belong to.
        doc_html: The rendered statements HTML.
        prof: The engagement profile (uses ``year``, ``client`` and ``entities``).
        figs: Figures for the run keyed by figure ID, each with a numeric ``cy``.

    Returns:
        tuple[list[dict], str]: Check rows for the checks table, and the
        narrative text (tables left out) for the agent's proofing pass.
    """
    text = plain_text(doc_html)
    narrative = "\n".join(l for l in text.splitlines() if "|" not in l)
    checks = []

    def add(cid, desc, issues, status_if=None):
        """Record one proofing check.

        Args:
            cid: Check ID, such as ``"proof.nz_spelling"``.
            desc: Description shown on the review page.
            issues: Problems found. The check passes when this is empty, and the
                first 30 are kept as the detail.
            status_if: Status to use when there are issues. Defaults to ``"fail"``.
        """
        checks.append({"run": run, "check_id": cid, "area": "Proofing", "description": desc,
                       "status": (status_if or "fail") if issues else "pass", "detail": "; ".join(issues[:30]),
                       "figure_id": ""})

    words = re.findall(r"[A-Za-zĀ-ž']+", narrative)
    us = sorted({f"'{w}' should be '{US_TO_NZ[w.lower()]}'" for w in words if w.lower() in US_TO_NZ})
    add("proof.nz_spelling", "NZ English spelling", us)

    rep = sorted({m.group(0) for m in re.finditer(r"\b(\w+)[ \t]+\1\b", narrative, flags=re.I)})
    add("proof.repeated", "No repeated words", [f"'{r}'" for r in rep])

    ph = sorted(set(re.findall(r"\[[^\]]{3,120}\]", narrative)))
    add("proof.placeholders", "No unfinished template wording left in", ph, status_if="pending")

    py_year, cy_year = str(prof["year"] - 1), str(prof["year"])
    left = []
    for sent in re.split(r"(?<=[.!?])\s+|\n", narrative):
        if py_year in sent and not re.search(r"compar|prior|previous|last year|\b" + cy_year + r"\b", sent, re.I):
            left.append(sent.strip()[:120])
    add("proof.rollforward", f"No {py_year} dates left over from last year", left)

    client = prof["client"]
    variants = set()
    for m in re.finditer(r"\b[\wĀ-ž]+(?:\s+[\wĀ-ž]+){0,4}\s+(?:Limited|Ltd|Group)\b", narrative):
        cand = m.group(0)
        tail = " ".join(cand.split()[-len(client.split()):])
        if _fold(tail) == _fold(client) and tail != client:
            variants.add(tail)
    names = [e["name"] for e in prof["entities"]] + [client]
    add("proof.names", "Entity names spelt consistently", [f"'{v}' (expected '{client}')" for v in sorted(variants)])

    # working labels the engine uses inside notes must never reach the client
    labels = sorted({m.group(0) for m in re.finditer(
        r"Unreconciled difference \([^)]*\)|\(TB, schedule pending\)|>Adjustments<", doc_html)})
    add("proof.working_labels", "No working labels left in the statements (unreconciled differences, pending schedules, "
        "journals without a note category)", [l.strip("<>") for l in labels])

    contradictions = []
    for nid, para in re.findall(r'data-note="([^"]+)"><h3>.*?</h3>(.*?)</div>', doc_html, flags=re.S):
        t = plain_text(para.split("<table")[0])
        tot = figs.get(f"note.{nid}.total", {}).get("cy", 0)
        if re.search(r"\b(no|nil)\b", t, re.I) and abs(tot) >= 1:
            contradictions.append(f"Note '{nid}' says none or nil, but its table totals {tot:,.0f}")
    add("proof.words_vs_numbers", "Wording agrees with the numbers", contradictions)

    # numbers typed into wording go stale when a journal moves the figure: use {fig:<id>} instead
    rnd = int(prof.get("rounding") or 1)
    values: dict[int, list[str]] = {}
    for fid, f in figs.items():
        for period in ("cy", "py"):
            v = f.get(period)
            if isinstance(v, (int, float)) and abs(v) >= 100:
                values.setdefault(abs(round_disp(v, rnd)), []).append(fid if period == "cy" else f"{fid}:py")
    untraced = plain_text(re.sub(r'<span class="fig"[^>]*>.*?</span>', "", doc_html, flags=re.S))
    typed = []
    for line in (l for l in untraced.splitlines() if "|" not in l):
        for m in re.finditer(r"\$\s?\(?\d[\d,]*(?:\.\d+)?|\b\d{1,3}(?:,\d{3})+(?:\.\d+)?\b", line):
            try:
                n = abs(round(float(re.sub(r"[^\d.]", "", m.group(0)))))
            except ValueError:
                continue
            before = line[max(0, m.start() - 45):m.start()]
            if re.search(r"threshold|limit|exceed|more than|over|under|above|below|minimum|maximum|at least|up to", before, re.I):
                continue   # a policy threshold, not a figure
            if n in values:
                ids = values[n][:3]
                typed.append(f"'{m.group(0).strip()}' is typed but matches {', '.join(ids)}: write {{fig:{ids[0]}}}")
    add("proof.typed_numbers", "Numbers in the wording come from the figures, not typed", sorted(set(typed)))
    out = ("# Text for the proofing pass. Firm word list and style guide are in the plugin catalogue folder.\n"
           f"# Entities: {', '.join(names)}\n\n" + narrative)
    return checks, out
