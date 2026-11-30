"""Word export of a saved version's financial statements.

The Word file is made by code from the version's frozen statements (``03_versions/<run>/doc.html``), which the
engine rendered from the run's figures. No model retypes anything, so every number in the Word file is the
number in the statements. After writing, the export reads the Word file back and checks that it holds exactly
the same numbers, in the same order, as the version it came from, and refuses to leave a file that doesn't.

The firm's own Word template can be used for the styles, headers and page set-up: put it at
``05_template/word_template.docx`` (its body is replaced; its styles, margins and headers are kept).
"""
from __future__ import annotations

import hashlib
import re
from html.parser import HTMLParser
from pathlib import Path

from .store import Engagement, now

NUM = re.compile(r"\(?-?\d[\d,]*(?:\.\d+)?\)?")


class _Tree(HTMLParser):
    """Read the statements HTML into a small tree of ``{"tag", "attrs", "kids"}`` nodes and strings."""

    VOID = {"br"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = {"tag": "root", "attrs": {}, "kids": []}
        self.stack = [self.root]

    def handle_starttag(self, tag, attrs):
        n = {"tag": tag, "attrs": dict(attrs), "kids": []}
        self.stack[-1]["kids"].append(n)
        if tag not in self.VOID:
            self.stack.append(n)

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, 0, -1):
            if self.stack[i]["tag"] == tag:
                del self.stack[i:]
                return

    def handle_data(self, data):
        self.stack[-1]["kids"].append(data)


def _cls(n) -> set:
    return set((n["attrs"].get("class") or "").split())


def _text(n) -> str:
    """The text of a node, with ``<br>`` as a line break and runs of spaces closed up."""
    if isinstance(n, str):
        return n
    if n["tag"] == "br":
        return "\n"
    return "".join(_text(k) for k in n["kids"])


def _clean(s: str) -> str:
    return re.sub(r"[ \t\r\f\v]*\n[ \t\r\f\v]*", "\n", re.sub(r"[ \t\r\f\v]+", " ", s)).strip()


def numbers(text: str) -> list[str]:
    """The numbers in a text, in order, as printed (``1,234``, ``(1,234)``, ``2026``).

    Args:
        text: Plain text.

    Returns:
        list[str]: Each number with its brackets.
    """
    return [m.group(0) for m in NUM.finditer(text)]


def html_text(doc_html: str) -> str:
    """The statements' visible text, paragraph by paragraph, as the export lays it out.

    Args:
        doc_html: The version's statements HTML.

    Returns:
        str: The text, one block or table cell per line.
    """
    t = _Tree()
    t.feed(doc_html)
    out: list[str] = []

    def walk(n):
        if isinstance(n, str):
            return
        if n["tag"] in ("h1", "h2", "h3", "h4", "p", "td", "th"):
            out.append(_clean(_text(n)))
            return
        for k in n["kids"]:
            walk(k)
    walk(t.root)
    return "\n".join(x for x in out if x)


def _border(cell, **edges):
    """Set borders on a Word table cell, such as ``top="single"`` or ``bottom="double"``."""
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    tc_pr = cell._tc.get_or_add_tcPr()
    b = tc_pr.find(qn("w:tcBorders"))
    if b is None:
        b = OxmlElement("w:tcBorders")
        tc_pr.append(b)
    for edge, val in edges.items():
        e = OxmlElement(f"w:{edge}")
        e.set(qn("w:val"), val)
        e.set(qn("w:sz"), "6" if val == "single" else "4")
        e.set(qn("w:color"), "1B1F24")
        b.append(e)


def _page_field(par):
    """Add a PAGE field to a paragraph."""
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    run = par.add_run()
    for kind, text in (("begin", None), (None, "PAGE"), ("end", None)):
        if kind:
            el = OxmlElement("w:fldChar")
            el.set(qn("w:fldCharType"), kind)
        else:
            el = OxmlElement("w:instrText")
            el.set(qn("xml:space"), "preserve")
            el.text = text
        run._r.append(el)


def to_docx(eng: Engagement, run: str, out: Path, who: str = "engine") -> dict:
    """Write one saved version's statements as a Word document and check it against the version.

    Args:
        eng: The engagement.
        run: The run (version) to export.
        out: Where to write the ``.docx``.
        who: Who asked for it (logged).

    Returns:
        dict: ``file``, ``run``, ``numbers`` (how many were checked), ``source_sha256`` (of the version's
        statements) and ``template`` (the firm template used, if any).

    Raises:
        SystemExit: If the version has no saved statements, or the Word file doesn't hold the same numbers as
            the version (the file is then removed).
    """
    from docx import Document
    from docx.enum.table import WD_TABLE_ALIGNMENT
    from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
    from docx.shared import Cm, Pt, RGBColor

    src = eng.path("03_versions", run, "doc.html")
    if not src.exists():
        raise SystemExit(f"Version {run} has no saved statements (03_versions/{run}/doc.html). Run the compilation "
                         "again to save a version with its statements.")
    doc_html = src.read_text(encoding="utf-8")
    sha = hashlib.sha256(doc_html.encode("utf-8")).hexdigest()
    prof = eng.profile()
    tpl = eng.path("05_template", "word_template.docx")
    d = Document(str(tpl)) if tpl.exists() else Document()
    if tpl.exists():
        body = d.element.body
        for el in list(body):
            if not el.tag.endswith("}sectPr"):
                body.remove(el)
    else:
        sec0 = d.sections[0]
        sec0.page_width, sec0.page_height = Cm(21), Cm(29.7)          # A4
        sec0.left_margin = sec0.right_margin = Cm(2.2)
        st = d.styles["Normal"]
        st.font.name, st.font.size = "Georgia", Pt(10)
        for name, size in (("Title", 24), ("Heading 1", 15), ("Heading 2", 11.5)):
            s = d.styles[name]
            s.font.name, s.font.size, s.font.color.rgb = "Georgia", Pt(size), RGBColor(0x1B, 0x1F, 0x24)
    muted = RGBColor(0x5D, 0x66, 0x70)
    tag = run.split("_")[0]
    sec = d.sections[0]
    foot = sec.footer.paragraphs[0] if sec.footer.paragraphs else sec.footer.add_paragraph()
    foot.text = f"{prof['client']} · financial statements · version {tag} · page "
    _page_field(foot)
    for r in foot.runs:
        r.font.size = Pt(8)
    cp = d.core_properties
    cp.title = f"{prof['client']} financial statements"
    cp.subject = f"Version {tag} ({run})"
    cp.comments = f"Exported by the compilation engine from 03_versions/{run}/doc.html (sha256 {sha})"
    cp.keywords = f"compilation;{run}"

    tree = _Tree()
    tree.feed(doc_html)
    state = {"first_page": True}

    def runs(par, n, bold=False, italic=False):
        """Add a node's text to a paragraph as runs, keeping bold and italic."""
        if isinstance(n, str):
            t = re.sub(r"\s+", " ", n)
            if t:
                r = par.add_run(t)
                r.bold, r.italic = bold or None, italic or None
            return
        if n["tag"] == "br":
            par.add_run().add_break()
            return
        b = bold or n["tag"] in ("strong", "b")
        i = italic or n["tag"] in ("em", "i")
        for k in n["kids"]:
            runs(par, k, b, i)

    def strip(par):
        if par.runs:
            par.runs[0].text = par.runs[0].text.lstrip()
            par.runs[-1].text = par.runs[-1].text.rstrip()

    def table(n):
        trs = []

        def find(x):
            if isinstance(x, str):
                return
            if x["tag"] == "tr":
                trs.append(x)
                return
            for k in x["kids"]:
                find(k)
        find(n)
        if not trs:
            return
        cells = [[k for k in tr["kids"] if not isinstance(k, str) and k["tag"] in ("td", "th")] for tr in trs]
        ncol = max(sum(int(c["attrs"].get("colspan") or 1) for c in row) for row in cells)
        t = d.add_table(rows=0, cols=ncol)
        t.alignment = WD_TABLE_ALIGNMENT.LEFT
        t.autofit = False
        small = ncol > 4
        usable = (d.sections[0].page_width - d.sections[0].left_margin - d.sections[0].right_margin) / 914400 * 2.54
        heads = cells[0]
        if ncol >= 3 and any("noteh" in _cls(c) for c in heads):
            first = usable - 1.4 - 2.9 * (ncol - 2)
            widths = [max(first, 4.0), 1.4] + [2.9] * (ncol - 2)
        elif ncol == 2:
            widths = [usable * 0.35, usable * 0.65]
        else:
            first = max(usable * 0.3, usable - 2.4 * (ncol - 1)) if ncol > 1 else usable
            widths = [first] + [(usable - first) / (ncol - 1)] * (ncol - 1) if ncol > 1 else [usable]
        for i, w in enumerate(widths):
            t.columns[i].width = Cm(w)
        for tr, row in zip(trs, cells):
            wr = t.add_row().cells
            ci = 0
            tr_cls = _cls(tr)
            for c in row:
                span = int(c["attrs"].get("colspan") or 1)
                cell = wr[ci]
                if span > 1:
                    cell = cell.merge(wr[ci + span - 1])
                else:
                    cell.width = Cm(widths[ci])
                p = cell.paragraphs[0]
                runs(p, c, bold=c["tag"] == "th" or bool(tr_cls & {"total", "h"}))
                strip(p)
                cc = _cls(c)
                if cc & {"n"}:
                    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
                elif cc & {"noteh", "noteref"}:
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                for r in p.runs:
                    r.font.size = Pt(8 if small else 9.5)
                    if cc & {"noteh", "noteref"}:
                        r.font.color.rgb = muted
                if c["tag"] == "th":
                    _border(cell, bottom="single")
                elif "total" in tr_cls and "n" in cc:
                    _border(cell, top="single", bottom="double")
                ci += span
        d.add_paragraph()

    def block(n):
        if isinstance(n, str):
            return
        tag, cls = n["tag"], _cls(n)
        if tag == "section":
            if not state["first_page"]:
                d.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
            state["first_page"] = False
        if tag == "h1":
            p = d.add_paragraph(style="Title")
            runs(p, n)
            strip(p)
            return
        if tag in ("h2", "h3", "h4"):
            p = d.add_heading(level=1 if tag == "h2" else 2)
            runs(p, n)
            strip(p)
            return
        if tag == "p":
            p = d.add_paragraph()
            runs(p, n)
            strip(p)
            if cls & {"sub", "cover-sub"}:
                for r in p.runs:
                    r.font.color.rgb = muted
            return
        if tag == "table":
            table(n)
            return
        for k in n["kids"]:
            block(k)

    block(tree.root)
    out.parent.mkdir(parents=True, exist_ok=True)
    d.save(str(out))

    # read the file back: it must hold the version's numbers, in order
    back = Document(str(out))
    parts = []
    for el in back.element.body.iterchildren():
        if el.tag.endswith("}p"):
            parts.append("".join(t.text or "" for t in el.iter() if t.tag.endswith("}t")))
        elif el.tag.endswith("}tbl"):
            for tc in el.iter():
                if tc.tag.endswith("}tc"):
                    parts.append("".join(t.text or "" for t in tc.iter() if t.tag.endswith("}t")))
    got, want = numbers("\n".join(parts)), numbers(html_text(doc_html))
    if got != want:
        i = next((k for k, (a, b) in enumerate(zip(got, want)) if a != b), min(len(got), len(want)))
        out.unlink()
        raise SystemExit(f"The Word file didn't hold the same numbers as version {tag} (first difference at number "
                         f"{i + 1}: {want[i] if i < len(want) else 'none'} expected, "
                         f"{got[i] if i < len(got) else 'none'} written), so it wasn't kept.")
    eng.log(who, "export docx", f"{run} -> {out.name}: {len(want)} numbers checked, sha256 {sha[:16]}")
    return {"file": str(out), "run": run, "numbers_checked": len(want), "source_sha256": sha,
            "template": str(tpl) if tpl.exists() else None, "exported_on": now()}
