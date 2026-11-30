"""Engagement folder layout, CSV record tables and the activity log.

Every table is a plain CSV so the team can open it in Excel. The engine is the
only writer of 02_records; people change things through the skills, which log
what they did.
"""
from __future__ import annotations

import csv
import datetime as _dt
import hashlib
import json
import os
import shutil
from pathlib import Path

PLUGIN_ROOT = Path(__file__).resolve().parents[2]

FOLDERS = [
    "00_prior_year",
    "01_received",
    "02_records",
    "03_versions",
    "04_outputs",
    "05_template",
]

# Every record table and its columns. Order matters: it is the column order in Excel.
SCHEMAS: dict[str, list[str]] = {
    "documents": [
        "doc_id", "version", "family", "doc_type", "entity", "schedule_type",
        "period_end", "received", "file", "sha256", "status", "reason", "logged_by",
    ],
    "tb_lines": [
        "line_id", "doc_id", "version", "entity", "account", "account_name",
        "balance", "src_ref",
    ],
    "schedule_lines": [
        "line_id", "doc_id", "version", "entity", "schedule_type", "row_key",
        "description", "category", "amount", "src_ref",
    ],
    "mapping": ["entity", "account", "account_name", "statement_line", "note_line", "cf_role"],
    "adjustments": [
        "journal_id", "journal_type", "entity", "reason", "evidence", "status",
        "raised_by", "raised_on", "approved_by", "approved_on", "second_approver",
        "reported_to_client", "total", "lines_hash",
    ],
    "adjustment_lines": ["journal_id", "line_no", "entity", "account", "amount", "note_category"],
    "reconciliations": [
        "run", "recon_id", "note_id", "entity", "schedule_type", "doc_ref",
        "tb_balance", "schedule_total", "difference", "status", "explanation",
    ],
    "figures": ["run", "figure_id", "label", "kind", "cy", "py", "statement", "parent"],
    "links": ["run", "figure_id", "child_id", "child_kind", "amount"],
    # refs: what else the check is about, pipe-separated typed references (fig:<id>, note:<id>, journal:<id>,
    # doc:<id>, acct:<entity>:<account>), so the review page can show a figure's or note's own checks
    "checks": ["run", "check_id", "area", "description", "status", "detail", "figure_id", "refs"],
    "requests": [
        "request_id", "item", "entity", "schedule_type", "reason", "status",
        "requested_on", "last_chased", "doc_id",
    ],
    "explanations": ["check_id", "explanation", "by", "on", "run", "detail"],
    "signoffs": ["section", "by", "on", "run", "fingerprint"],
    "disclosures": [
        "note_id", "title", "statement_line", "schedule_type", "layout", "desc_col",
        "category_col", "amount_col", "category_cols", "include_rule", "request_item",
        "narrative", "checks", "movement_cols",
    ],
    "tax_workpaper": ["entity", "kind", "item", "amount"],
    "fx_rates": ["entity", "rate_type", "account", "rate", "amount", "source", "set_by", "set_on"],
    # reviewer's points raised on the review page (exported from the page, then `points import`)
    "review_points": [
        "point_id", "raised_by", "raised_on", "run", "anchor_kind", "anchor_id", "period", "anchor_value",
        "anchor_label", "section", "text", "status", "cleared_by", "cleared_on", "action_ref", "page_id",
    ],
    "review_point_replies": ["point_id", "seq", "by", "on", "text", "page_id"],
}

LOG_COLUMNS = ["when", "who", "action", "detail"]


def today() -> str:
    """Return today's date as an ISO string.

    Returns:
        str: The local date in ``YYYY-MM-DD`` form.
    """
    return _dt.date.today().isoformat()


def now() -> str:
    """Return the current local time as an ISO string, to the second.

    Returns:
        str: The timestamp in ``YYYY-MM-DDTHH:MM:SS`` form, used in the log and records.
    """
    import os
    fixed = os.environ.get("COMP_NOW")   # lets a test or a replayed engagement date entries on the engagement's own timeline
    if fixed:
        return fixed
    return _dt.datetime.now().replace(microsecond=0).isoformat()


class Engagement:
    """One engagement folder: its profile, record tables, activity log and runs.

    The engine is the only writer of ``02_records``. Skills read and change the
    records through this class so that every change goes through the same CSV
    writer and can be logged.

    Attributes:
        root (Path): Absolute path of the engagement folder.
    """

    def __init__(self, root: str | os.PathLike):
        """Point at an engagement folder. Nothing is read or created yet.

        Args:
            root: Path of the engagement folder. It is resolved to an absolute path.
        """
        self.root = Path(root).resolve()

    # ---------- paths ----------
    def path(self, *parts) -> Path:
        """Build a path inside the engagement folder.

        Args:
            *parts: Path segments relative to the engagement root.

        Returns:
            Path: The joined absolute path. It may not exist yet.
        """
        return self.root.joinpath(*parts)

    def table_path(self, name: str) -> Path:
        """Return the CSV file path of a record table.

        Args:
            name: Table name, a key of ``SCHEMAS`` such as ``"tb_lines"``.

        Returns:
            Path: ``02_records/<name>.csv`` inside the engagement.
        """
        return self.path("02_records", f"{name}.csv")

    @property
    def profile_path(self) -> Path:
        """Path of the engagement's ``profile.json``.

        Returns:
            Path: ``<root>/profile.json``.
        """
        return self.path("profile.json")

    def exists(self) -> bool:
        """Tell whether this folder has already been set up as an engagement.

        Returns:
            bool: True if ``profile.json`` exists.
        """
        return self.profile_path.exists()

    # ---------- profile ----------
    def profile(self) -> dict:
        """Load the engagement profile.

        Returns:
            dict: Client, balance date, framework, entities, materiality and other settings.

        Raises:
            FileNotFoundError: If the engagement has not been set up.
        """
        with open(self.profile_path, encoding="utf-8") as f:
            return json.load(f)

    def save_profile(self, data: dict) -> None:
        """Write the engagement profile to ``profile.json``, replacing what was there.

        Args:
            data: The full profile dictionary to save.
        """
        with open(self.profile_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    # ---------- tables ----------
    def read(self, name: str) -> list[dict]:
        """Read every row of a record table.

        Args:
            name: Table name, a key of ``SCHEMAS``.

        Returns:
            list[dict]: One dict per row, keyed by column name, with all values as
            strings. An empty list if the table file does not exist yet.
        """
        p = self.table_path(name)
        if not p.exists():
            return []
        with open(p, newline="", encoding="utf-8-sig") as f:
            return list(csv.DictReader(f))

    def write(self, name: str, rows: list[dict]) -> None:
        """Overwrite a record table with the given rows.

        Columns are always written in the ``SCHEMAS`` order and unknown keys are
        dropped. The file is written to a temporary file and then swapped in, so a
        crash part way through cannot leave a half-written table.

        Args:
            name: Table name, a key of ``SCHEMAS``.
            rows: Rows to write. Missing columns are written as blanks and floats
                are formatted by ``_fmt``.

        Raises:
            KeyError: If ``name`` is not a known table.
        """
        cols = SCHEMAS[name]
        p = self.table_path(name)
        tmp = p.with_suffix(".tmp")
        with open(tmp, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
            w.writeheader()
            for r in rows:
                w.writerow({c: _fmt(r.get(c, "")) for c in cols})
        os.replace(tmp, p)

    def append(self, name: str, rows: list[dict]) -> None:
        """Add rows to the end of a record table, keeping the existing rows.

        Args:
            name: Table name, a key of ``SCHEMAS``.
            rows: New rows to add.
        """
        existing = self.read(name)
        self.write(name, existing + rows)

    def replace_run(self, name: str, run: str, rows: list[dict]) -> None:
        """Replace one run's rows in a run-keyed table and keep every other run's rows.

        Args:
            name: Table name of a table with a ``run`` column, such as ``"figures"``.
            run: The run tag whose rows are replaced, such as ``"v3"``.
            rows: The new rows for that run.
        """
        kept = [r for r in self.read(name) if r.get("run") != run]
        self.write(name, kept + rows)

    # ---------- log ----------
    def log(self, who: str, action: str, detail: str = "") -> None:
        """Append one line to the engagement's ``log.csv``.

        The header is written the first time the log is created.

        Args:
            who: The person or tool that did the action.
            action: Short action name, such as ``"intake"`` or ``"approve"``.
            detail: Free text with the specifics. Defaults to blank.
        """
        p = self.path("log.csv")
        new = not p.exists()
        with open(p, "a", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            if new:
                w.writerow(LOG_COLUMNS)
            w.writerow([now(), who, action, detail])

    # ---------- runs ----------
    def runs(self) -> list[str]:
        """List the frozen run folders in ``03_versions``.

        Returns:
            list[str]: Folder names that start with ``v``, sorted by run number
            (so ``v10`` comes after ``v9``). Empty if there are no runs.
        """
        d = self.path("03_versions")
        if not d.exists():
            return []
        out = [p.name for p in d.iterdir() if p.is_dir() and p.name.startswith("v")]
        return sorted(out, key=lambda n: int(n.split("_")[0][1:]))

    def latest_run(self) -> str | None:
        """Return the most recent run folder name.

        Returns:
            str | None: The highest-numbered run folder, or None if there are no runs.
        """
        r = self.runs()
        return r[-1] if r else None

    def run_tag(self, run_dir_name: str) -> str:
        """Reduce a run folder name to its tag.

        Args:
            run_dir_name: A folder name such as ``"v3_2026-11-27T10-00-00"``.

        Returns:
            str: The part before the first underscore, such as ``"v3"``.
        """
        return run_dir_name.split("_")[0]


def _fmt(v):
    """Format a value for writing to CSV.

    Whole-number floats are written without decimals and other floats to two
    decimal places. Anything else is returned unchanged.

    Args:
        v: The value to format.

    Returns:
        The formatted string for floats, otherwise ``v`` itself.
    """
    if isinstance(v, float):
        if abs(v - round(v)) < 1e-9:
            return str(int(round(v)))
        return f"{v:.2f}"
    return v


def num(v) -> float:
    """Parse a money string the way clients write them.

    Accepts forms such as ``1,234.50``, ``(1,234.50)``, ``-1234``, ``1234-`` and
    ``$1,234 Cr``, plus unicode minus signs and non-breaking spaces from PDFs and
    web exports. Blanks, ``-``, ``nil`` and NaN read as zero. It refuses anything
    ambiguous (European decimals like ``1.234,50``, misplaced commas, infinity)
    rather than guessing, because a silent misread is worse than a stop.

    Args:
        v: A string, int, float or None.

    Returns:
        float: The amount, negative for credits and bracketed or minus-signed values.

    Raises:
        ValueError: If the value is not a clear number.
    """
    import math
    import re
    if v is None:
        return 0.0
    if isinstance(v, (int, float)):
        if isinstance(v, float) and not math.isfinite(v):
            if math.isnan(v):
                return 0.0
            raise ValueError(f"Not a number: {v!r}")
        return float(v)
    s = str(v).strip()
    # unicode minus signs and dashes, non-breaking and thin spaces from PDFs and web exports
    for ch in ("\u2212", "\u2013", "\u2014", "\u2012"):
        s = s.replace(ch, "-")
    for ch in ("\u00a0", "\u2009", "\u202f", "\u2007"):
        s = s.replace(ch, " ")
    s = s.strip()
    if s in ("", "-", "nil", "Nil", "NIL") or s.lower() == "nan":
        return 0.0
    neg = False
    if s.startswith("(") and s.endswith(")"):
        neg, s = True, s[1:-1].strip()
    up = s.upper()
    if up.endswith("CR"):
        neg, s = (not neg), s[:-2]
    elif up.endswith("DR"):
        s = s[:-2]
    s = s.replace("$", "").replace(" ", "").strip()
    if s.endswith("-") and len(s) > 1:      # trailing minus, e.g. 1,234.50- from some ledgers
        neg, s = (not neg), s[:-1]
    if s.startswith("-"):
        neg, s = (not neg), s[1:]
    if "," in s and not re.fullmatch(r"\d{1,3}(,\d{3})+(\.\d+)?", s):
        raise ValueError(f"Not a number: {v!r} (commas aren't in thousands positions; check for a European decimal comma)")
    s = s.replace(",", "")
    if not re.fullmatch(r"(\d+\.?\d*|\.\d+)([eE][-+]?\d+)?", s):
        raise ValueError(f"Not a number: {v!r}")
    val = float(s)
    if not math.isfinite(val):
        raise ValueError(f"Not a number: {v!r}")
    return -val if neg else val


def norm_name(name: str) -> str:
    """Normalise a person's name so names compare ignoring case and spacing.

    Args:
        name: The name as typed. None is treated as blank.

    Returns:
        str: The name case-folded with runs of whitespace collapsed to one space.
    """
    return " ".join((name or "").split()).casefold()


NOT_A_PERSON = {"", "preparer", "reviewer", "unknown", "ai", "assistant", "bot", "system", "user", "agent"}


def is_person(name: str) -> bool:
    """Tell whether a ``--who`` value looks like a named person.

    It rejects placeholders such as ``preparer`` and names that look like an
    agent or bot. This is a guard against mistakes, not authentication: anyone
    running the command can type a name.

    Args:
        name: The ``--who`` value.

    Returns:
        bool: True if the name looks like a real person.
    """
    n = norm_name(name)
    return not (n in NOT_A_PERSON or n.startswith("agent") or "claude" in n or n.startswith("ai ")
                or n.endswith(" bot") or n.endswith(" agent"))


def sha256(path: Path) -> str:
    """Compute the SHA-256 hash of a file, reading it in chunks.

    Args:
        path: The file to hash.

    Returns:
        str: The hex digest.
    """
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def slug(s: str) -> str:
    """Turn text into a safe identifier for file and record names.

    Args:
        s: Any text.

    Returns:
        str: Letters and digits kept, everything else replaced by single
        underscores, trimmed of leading and trailing underscores and cut to 60
        characters.
    """
    out = "".join(ch if ch.isalnum() else "_" for ch in s)
    while "__" in out:
        out = out.replace("__", "_")
    return out.strip("_")[:60]


def init_engagement(root: str, client: str, balance_date: str, framework: str,
                    entities: list[tuple[str, str]], parent: str | None,
                    materiality: float, template: str | None = None,
                    who: str = "setup") -> Engagement:
    """Create a new engagement folder with its profile, empty tables and template.

    Creates the standard folders, writes ``profile.json``, creates every record
    table with its header, copies the firm disclosure catalogue and the chosen
    statement template into the engagement, and starts an empty prior-year
    figures file.

    Args:
        root: Folder to create the engagement in.
        client: Client name as it appears on the statements.
        balance_date: Balance date in ``YYYY-MM-DD`` form.
        framework: Reporting framework, such as ``"special-purpose"``.
        entities: ``(code, name)`` pairs, one per entity in the group.
        parent: Code of the parent entity. Defaults to the first entity.
        materiality: Amount above which a journal needs a second approver.
        template: Template folder name. Defaults to the framework, and falls
            back to ``special-purpose`` if that template does not exist.
        who: Who to record in the log. Defaults to ``"setup"``.

    Returns:
        Engagement: The new engagement.

    Raises:
        SystemExit: If an engagement already exists in ``root``.
        ValueError: If ``balance_date`` is not a valid ISO date.
    """
    eng = Engagement(root)
    eng.root.mkdir(parents=True, exist_ok=True)
    for d in FOLDERS:
        eng.path(d).mkdir(exist_ok=True)
    if eng.exists():
        raise SystemExit(f"An engagement already exists at {eng.root}")
    bd = _dt.date.fromisoformat(balance_date)
    profile = {
        "client": client,
        "balance_date": balance_date,
        "prior_balance_date": bd.replace(year=bd.year - 1).isoformat(),
        "year": bd.year,
        "framework": framework,
        "entities": [{"code": c, "name": n} for c, n in entities],
        "parent": parent or (entities[0][0] if entities else None),
        "consolidated": len(entities) > 1,
        "tb_supplied_as": "entity",
        "materiality": materiality,
        "template": template or framework,
        "rounding": 1,
        "created": now(),
    }
    eng.save_profile(profile)
    for name in SCHEMAS:
        if name != "disclosures" and not eng.table_path(name).exists():
            eng.write(name, [])
    # Engagement copy of the firm catalogue, mapping starter and template.
    shutil.copy(PLUGIN_ROOT / "catalogue" / "disclosures.csv", eng.table_path("disclosures"))
    tpl_src = PLUGIN_ROOT / "templates" / (template or framework)
    if not tpl_src.exists():
        tpl_src = PLUGIN_ROOT / "templates" / "special-purpose"
    shutil.copytree(tpl_src, eng.path("05_template"), dirs_exist_ok=True)
    py = eng.path("00_prior_year", "py_figures.csv")
    if not py.exists():
        with open(py, "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerow(["figure_id", "label", "amount", "source"])
    eng.log(who, "init", f"{client} {balance_date} {framework}")
    return eng
