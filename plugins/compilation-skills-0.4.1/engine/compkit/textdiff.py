"""Wording and layout changes between two versions of the statements.

The rendered statements are cut into blocks (headings, paragraphs, list items and the label of each table
row), each with an id made from where it sits: the section (``st-pl``, ``note-ppe``, ``cover``) and its
place in it. Numbers inside wording become ``{fig:<id>}`` tokens, so a figure moving is not reported as a
wording change: figure movements have their own report. The same cut works on any version's
``statements.html``, including versions saved before this module existed, so every version can be compared.
"""
from __future__ import annotations

import difflib
import html
import re
from html.parser import HTMLParser

BLOCK_TAGS = ("h1", "h2", "h3", "h4", "p", "li", "tr")


class _Cutter(HTMLParser):
    """Walks the statements HTML and records its blocks, notes, statement lines and where each block starts."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.blocks: list[dict] = []
        self.sections: dict[str, str] = {}      # section key -> title
        self.notes: list[dict] = []
        self.lines: list[dict] = []
        self.starts: list[tuple[tuple[int, int], str, int]] = []   # (pos, tag, block index)
        self.sec = None
        self.sec_n = 0
        self.note = None
        self.note_div = 0
        self.cur = None            # open block
        self.cur_depth = 0
        self.fig_span = 0
        self.cell = None           # open table cell in a row block
        self.counts: dict[str, int] = {}

    # ---- context
    def _key(self):
        return self.note or self.sec or "doc"

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        cls = (a.get("class") or "").split()
        if tag == "section":
            self.sec_n += 1
            self.sec = a.get("id") or ("cover" if "cover" in cls else f"page{self.sec_n}")
            self.note = None
            return
        if tag == "div" and "note" in cls and a.get("data-note"):
            self.note = f"note-{a['data-note']}"
            self.note_div = 1
            return
        if tag == "div" and self.note:
            self.note_div += 1
        if self.cur is not None:
            if tag == self.cur["tag"]:
                self.cur_depth += 1
            if tag == "span" and "fig" in cls and a.get("data-fig"):
                self.fig_span = 1
                self._text("{fig:" + a["data-fig"] + "}")
                return
            if tag == "span" and self.fig_span:
                self.fig_span += 1
            if self.cur["tag"] == "tr" and tag in ("td", "th"):
                self.cell = {"cls": cls, "fig": a.get("data-fig"), "text": [], "th": tag == "th"}
                self.cur["cells"].append(self.cell)
            if tag == "br":
                self._text(" ")
            return
        if tag in BLOCK_TAGS:
            self.cur = {"tag": tag, "text": [], "cells": [], "sec": self._key()}
            self.cur_depth = 1
            self.starts.append((self.getpos(), tag, len(self.blocks)))
            self.blocks.append(self.cur)

    def handle_endtag(self, tag):
        if tag == "section":
            self.sec, self.note = None, None
            return
        if tag == "div" and self.note:
            self.note_div -= 1
            if self.note_div <= 0:
                self.note = None
            return
        if self.cur is None:
            return
        if tag == "span" and self.fig_span:
            self.fig_span -= 1
            return
        if tag in ("td", "th"):
            self.cell = None
        if tag == self.cur["tag"]:
            self.cur_depth -= 1
            if self.cur_depth <= 0:
                self._close()

    def handle_data(self, data):
        if self.cur is not None and not self.fig_span:
            self._text(data)

    def _text(self, t):
        if self.cell is not None:
            self.cell["text"].append(t)
        else:
            self.cur["text"].append(t)

    def _close(self):
        b, self.cur, self.cell, self.fig_span = self.cur, None, None, 0
        sec = b["sec"]
        if b["tag"] == "tr":
            cells = b["cells"]
            fig = next((c["fig"] for c in cells if c["fig"]), None)
            ref = next((norm("".join(c["text"])) for c in cells if "noteref" in c["cls"]), "")
            words_ = [norm("".join(c["text"])) for c in cells if not c["fig"] and "noteref" not in c["cls"]]
            # a row with numbers is its label; a row of words (the directory) is all its cells
            label = (words_[0] if words_ else "") if fig else " | ".join(w for w in words_ if w)
            if cells and all(c["th"] for c in cells):
                label = ""   # a column header row is layout, not wording
            b["text"], b["kind"], b["fig"] = label, "row", fig
            if fig and sec.startswith("st-") and label:
                self.lines.append({"fig": fig, "label": label, "note_ref": ref, "sec": sec})
        else:
            t = norm("".join(b["text"]))
            b["kind"] = "title" if b["tag"] in ("h1", "h2", "h3", "h4") else b["tag"]
            if b["tag"] == "h3" and sec.startswith("note-"):
                m = re.match(r"^(\d+)\.\s*(.*)$", t)
                no, title = (m.group(1), m.group(2)) if m else ("", t)
                self.notes.append({"nid": sec[5:], "no": no, "title": title})
                t = title
            if b["kind"] == "title" and sec not in self.sections:
                self.sections[sec] = t
            b["text"] = t
        if not b["text"]:
            b["skip"] = True


def norm(t: str) -> str:
    """Collapse whitespace.

    Args:
        t: Text.

    Returns:
        str: The text on one line with single spaces.
    """
    return " ".join((t or "").split())


def cut(doc_html: str) -> dict:
    """Cut the statements into blocks, and find the notes and statement lines.

    Args:
        doc_html: The rendered statements (the ``<article class="fs">`` or a whole ``statements.html``).

    Returns:
        dict: ``blocks`` (each ``id``, ``sec``, ``kind``, ``text`` and, for table rows, ``fig``), ``sections``
        (section key to title), ``notes`` (``nid``, ``no``, ``title`` in order), ``lines`` (statement rows:
        ``fig``, ``label``, ``note_ref``) and ``html``: the same HTML with ``data-block="<id>"`` on each
        block's opening tag, for the review page.
    """
    p = _Cutter()
    p.feed(doc_html or "")
    p.close()
    seen: dict[str, int] = {}
    ids = []
    for b in p.blocks:
        base = f"{b['sec']}:{b['kind']}" + (f":{b['fig']}" if b.get("fig") else "")
        n = seen.get(base, 0)
        seen[base] = n + 1
        b["id"] = base if (b.get("fig") and n == 0) else f"{base}:{n}"
        ids.append(b["id"])
    # mark each block's opening tag
    out = doc_html or ""
    starts = [0] + [m.end() for m in re.finditer("\n", out)]   # HTMLParser counts lines by \n only
    for (ln, col), tag, i in sorted(p.starts, key=lambda x: x[0], reverse=True):
        if p.blocks[i].get("skip"):
            continue
        at = starts[ln - 1] + col + 1 + len(tag)
        out = out[:at] + f' data-block="{html.escape(p.blocks[i]["id"])}"' + out[at:]
    blocks = [{"id": b["id"], "sec": b["sec"], "kind": b["kind"], "text": b["text"],
               **({"fig": b["fig"]} if b.get("fig") else {})} for b in p.blocks if not b.get("skip")]
    for s in {b["sec"] for b in blocks}:
        p.sections.setdefault(s, s)
    return {"blocks": blocks, "sections": p.sections, "notes": p.notes, "lines": p.lines, "html": out}


def article(page_html: str) -> str:
    """Take the statements article out of a saved ``statements.html``.

    Args:
        page_html: The file's text.

    Returns:
        str: The ``<article ...>...</article>``, or the whole text if there is none.
    """
    m = re.search(r"<article\b.*</article>", page_html or "", re.S)
    return m.group(0) if m else (page_html or "")


def words(t: str) -> list[str]:
    """Split wording into words, spaces and punctuation, keeping figure tokens whole.

    Args:
        t: Block text.

    Returns:
        list[str]: The tokens; joined back together they give the text exactly.
    """
    return re.findall(r"\{fig:[^}]+\}|\w+|\s+|[^\w\s]", t or "")


def word_diff(a: str, b: str) -> list[list[str]]:
    """Word-by-word difference between two texts.

    Args:
        a: Old text.
        b: New text.

    Returns:
        list[list[str]]: ``["=", text]``, ``["-", removed]`` and ``["+", added]`` runs in order.
    """
    wa, wb = words(a), words(b)
    out = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, wa, wb, autojunk=False).get_opcodes():
        if op == "equal":
            out.append(["=", "".join(wa[i1:i2])])
        else:
            if i2 > i1:
                out.append(["-", "".join(wa[i1:i2])])
            if j2 > j1:
                out.append(["+", "".join(wb[j1:j2])])
    return out


def compare(old: dict | None, new: dict) -> dict:
    """Compare two cuts of the statements.

    Blocks are matched in order within each section, so a paragraph inserted in a note shows as one added
    paragraph, not every later one as changed. A section only in one version is reported once, as added
    or removed, instead of block by block.

    Args:
        old: The earlier version's ``cut``, or None when its statements aren't available.
        new: The later version's ``cut``.

    Returns:
        dict: ``available`` (False when ``old`` is None), ``text`` (changes: ``kind`` changed, added,
        removed, section_added or section_removed, with ``sec``, ``sec_title``, ``id`` (the block in the
        later version, if any), ``old``, ``new``, ``diff`` and ``fig``), and ``structure``: notes added,
        removed and renumbered, and statement lines added, removed or with a changed note reference.
    """
    if old is None:
        return {"available": False, "text": [], "structure": {}}
    text = []
    by_old: dict[str, list] = {}
    by_new: dict[str, list] = {}
    for b in old["blocks"]:
        by_old.setdefault(b["sec"], []).append(b)
    for b in new["blocks"]:
        by_new.setdefault(b["sec"], []).append(b)
    order = list(by_new) + [s for s in by_old if s not in by_new]
    for sec in order:
        ob, nb = by_old.get(sec, []), by_new.get(sec, [])
        title = new["sections"].get(sec) or old["sections"].get(sec) or sec
        if not ob:
            text.append({"kind": "section_added", "sec": sec, "sec_title": title, "id": nb[0]["id"] if nb else None,
                         "new": title, "blocks": len(nb)})
            continue
        if not nb:
            text.append({"kind": "section_removed", "sec": sec, "sec_title": title, "id": None, "old": title,
                         "blocks": len(ob)})
            continue
        sm = difflib.SequenceMatcher(None, [b["text"] for b in ob], [b["text"] for b in nb], autojunk=False)
        for op, i1, i2, j1, j2 in sm.get_opcodes():
            if op == "equal":
                continue
            olds, news = ob[i1:i2], nb[j1:j2]
            for k in range(max(len(olds), len(news))):
                o = olds[k] if k < len(olds) else None
                n = news[k] if k < len(news) else None
                rec = {"sec": sec, "sec_title": title, "id": n["id"] if n else None,
                       "old": o["text"] if o else "", "new": n["text"] if n else "",
                       "fig": (n or o).get("fig")}
                if o and n:
                    rec["kind"] = "changed"
                    rec["diff"] = word_diff(o["text"], n["text"])
                else:
                    rec["kind"] = "added" if n else "removed"
                text.append(rec)
    # structure: notes and statement lines
    on = {n["nid"]: n for n in old["notes"]}
    nn = {n["nid"]: n for n in new["notes"]}
    ol = {l["fig"]: l for l in old["lines"]}
    nl = {l["fig"]: l for l in new["lines"]}
    structure = {
        "notes_added": [nn[k] for k in nn if k not in on],
        "notes_removed": [on[k] for k in on if k not in nn],
        "notes_renumbered": [{"nid": k, "title": nn[k]["title"], "old": on[k]["no"], "new": nn[k]["no"]}
                             for k in nn if k in on and on[k]["no"] != nn[k]["no"]],
        "lines_added": [nl[k] for k in nl if k not in ol],
        "lines_removed": [ol[k] for k in ol if k not in nl],
        "note_refs_changed": [{"fig": k, "label": nl[k]["label"], "old": ol[k]["note_ref"], "new": nl[k]["note_ref"]}
                              for k in nl if k in ol and ol[k]["note_ref"] != nl[k]["note_ref"]],
    }
    return {"available": True, "text": text, "structure": structure}


def summary_md(cmp: dict) -> str:
    """Write a text comparison as Markdown for the change report.

    Args:
        cmp: The result of ``compare``.

    Returns:
        str: Markdown sections, or blank when nothing changed.
    """
    if not cmp.get("available"):
        return "\n## Wording and notes\n\nThe earlier version's statements aren't saved, so wording can't be compared.\n"
    out = []
    s = cmp["structure"]
    for key, head, fmt in (
            ("notes_added", "Notes added", lambda x: f"Note {x['no']} {x['title']}"),
            ("notes_removed", "Notes removed", lambda x: f"Note {x['no']} {x['title']}"),
            ("notes_renumbered", "Notes renumbered", lambda x: f"{x['title']}: note {x['old']} is now note {x['new']}"),
            ("lines_added", "Statement lines added", lambda x: f"{x['label']} ({x['fig']})"),
            ("lines_removed", "Statement lines removed", lambda x: f"{x['label']} ({x['fig']})"),
            ("note_refs_changed", "Note references changed",
             lambda x: f"{x['label']}: note {x['old'] or 'none'} to {x['new'] or 'none'}")):
        if s.get(key):
            out.append(f"### {head}\n\n" + "".join(f"- {fmt(x)}\n" for x in s[key]))
    for t in cmp["text"]:
        where = t["sec_title"]
        if t["kind"] == "section_added":
            out.append(f"- **{where}**: new section ({t['blocks']} blocks)\n")
        elif t["kind"] == "section_removed":
            out.append(f"- **{where}**: section removed\n")
        elif t["kind"] == "changed":
            d = "".join(f"~~{x[1]}~~" if x[0] == "-" else f"**{x[1]}**" if x[0] == "+" else x[1] for x in t["diff"])
            out.append(f"- **{where}**, changed: {d}\n")
        else:
            out.append(f"- **{where}**, {t['kind']}: {t['new'] or t['old']}\n")
    if not out:
        return "\n## Wording and notes\n\nNo wording, notes or statement lines changed.\n"
    return "\n## Wording and notes\n\n" + "".join(x if x.endswith("\n") else x + "\n" for x in out)
