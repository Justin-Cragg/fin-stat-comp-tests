"""Regression tests from the red-team review (27 November 2026). Each test is an attack or a messy client
file that used to get through. Run: python3 -m unittest discover -s tests"""
import csv
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import openpyxl

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
from compkit.render import money  # noqa: E402
from compkit.store import num  # noqa: E402

TB = [("1000", "ANZ cheque account", 50_000), ("1100", "Trade debtors", 120_000), ("2000", "Trade creditors", -40_000),
      ("3000", "Share capital", -10_000), ("3100", "Retained earnings", -70_000), ("4000", "Sales", -500_000),
      ("5000", "Cost of sales", 300_000), ("6100", "Wages and salaries", 150_000)]
MAP = [("1000", "bs.cash", ""), ("1100", "bs.ar", ""), ("2000", "bs.ap", ""), ("3000", "bs.share_capital", ""),
       ("3100", "bs.re", "re_opening"), ("4000", "pl.revenue", ""), ("5000", "pl.cos", ""), ("6100", "pl.employee", "")]
ATB = ["Customer", "Current", "31-60 days", "61-90 days", "Over 90 days"]


def comp(*args, who="Alex Preparer", ok=True):
    """Run the engine command line in a subprocess.

    Args:
        *args: Command and arguments, converted to strings.
        who: The ``--who`` name. Defaults to ``"Alex Preparer"``.
        ok: If True, raise when the command fails.

    Returns:
        tuple: The exit code, the parsed JSON output (None on failure or no
        output), and stderr.

    Raises:
        AssertionError: If ``ok`` is True and the command fails.
    """
    r = subprocess.run([sys.executable, str(ROOT / "engine/comp.py"), "--who", who, *map(str, args)],
                       capture_output=True, text=True)
    if ok and r.returncode:
        raise AssertionError(r.stderr[-600:])
    return r.returncode, (json.loads(r.stdout) if r.returncode == 0 and r.stdout.strip() else None), r.stderr


def write(path, header, rows, **kw):
    """Write a CSV file.

    Args:
        path: File to write.
        header: Column headings.
        rows: Data rows.
        **kw: ``encoding`` (default UTF-8) and any ``csv.writer`` options,
            such as ``delimiter``.

    Returns:
        Path: ``path``, so calls can be nested.
    """
    with open(path, "w", newline="", encoding=kw.pop("encoding", "utf-8")) as f:
        w = csv.writer(f, **kw)
        w.writerow(header)
        w.writerows(rows)
    return path


def tb_file(path, accts=TB, **kw):
    """Write a TB CSV with Debit and Credit columns.

    Args:
        path: File to write.
        accts: ``(code, name, balance)`` tuples, debit positive. Defaults to ``TB``.
        **kw: Passed to ``write``.

    Returns:
        Path: ``path``.
    """
    return write(path, ["Account Code", "Account Name", "Debit", "Credit"],
                 [[c, n, b if b > 0 else "", -b if b < 0 else ""] for c, n, b in accts], **kw)


class RedTeam(unittest.TestCase):
    """Each test is an attack or a messy client file that used to get through."""

    def setUp(self):
        """Create a temporary folder for the test."""
        self._tmp = tempfile.TemporaryDirectory()
        self.t = Path(self._tmp.name)

    def tearDown(self):
        """Delete the test's temporary folder."""
        self._tmp.cleanup()

    def eng(self, materiality=50_000, entities="ACO=Aco Ltd", tb=True):
        """Set up a small engagement with PY retained earnings, a TB and its mapping.

        Args:
            materiality: Materiality for second approval. Defaults to 50,000.
            entities: ``--entities`` value. Defaults to one company, ACO.
            tb: If True, log the standard TB for ACO.

        Returns:
            Path: The engagement folder.
        """
        E = self.t / "Aco FY2026"
        comp("init", E, "--client", "Aco Ltd", "--balance-date", "2026-03-31", "--entities", entities,
             "--materiality", materiality)
        comp("py-load", E, write(self.t / "py.csv", ["figure_id", "label", "amount", "source"], [["bs.re", "", 70_000, ""]]))
        if tb:
            comp("intake", E, tb_file(self.t / "tb.csv"), "--family", "Aco TB", "--type", "tb", "--entity", "ACO")
        for a, sl, role in MAP:
            comp("map-set", E, a, sl, *(["--cf-role", role] if role else []))
        return E

    def checks(self, E, run):
        """Read one run's checks.

        Args:
            E: The engagement folder.
            run: Run tag prefix, such as ``"v1"``.

        Returns:
            dict: Check ID mapped to its check row.
        """
        with open(E / "02_records/checks.csv", newline="", encoding="utf-8") as f:
            return {c["check_id"]: c for c in csv.DictReader(f) if c["run"].startswith(run)}

    def journal(self, E, *lines, jtype="correcting", who="Alex Preparer", evidence="wp", ok=True):
        """Propose a journal through the command line.

        Args:
            E: The engagement folder.
            *lines: Lines as ``ENTITY:ACCOUNT:AMOUNT``.
            jtype: Journal type. Defaults to ``"correcting"``.
            who: Who raises it.
            evidence: Evidence reference. Defaults to ``"wp"``.
            ok: If True, raise when the command fails.

        Returns:
            tuple: The result of ``comp``.
        """
        args = ["journal", E, "add", "--type", jtype, "--reason", "x", "--evidence", evidence]
        for l in lines:
            args += ["--line", l]
        return comp(*args, who=who, ok=ok)

    # ---- explanations
    def test_explanation_lapses_when_amounts_change(self):
        """An explanation stops applying when the reconciliation amounts change."""
        E = self.eng()
        comp("intake", E, write(self.t / "a1.csv", ATB, [["A", 119_500]]), "--family", "ATB", "--type", "schedule",
             "--schedule-type", "debtors_atb", "--entity", "ACO")
        comp("run", E)
        comp("explain", E, "recon.trade-receivables.ACO", "timing", who="Sam Reviewer")
        comp("run", E)
        self.assertEqual(self.checks(E, "v2")["recon.trade-receivables.ACO"]["status"], "explained")
        comp("intake", E, write(self.t / "a2.csv", ATB, [["A", 70_000]]), "--family", "ATB", "--type", "schedule",
             "--schedule-type", "debtors_atb", "--entity", "ACO")
        comp("run", E)
        self.assertEqual(self.checks(E, "v3")["recon.trade-receivables.ACO"]["status"], "fail")

    def test_integrity_checks_cannot_be_explained(self):
        """Hard checks such as the balance sheet balancing can't be explained away."""
        E = self.eng()
        comp("run", E)
        for cid in ("bs.balances", "tb.mapped", "cast.totals"):
            rc, _, err = comp("explain", E, cid, "fine", who="Sam Reviewer", ok=False)
            self.assertNotEqual(rc, 0, cid)

    def test_agent_cannot_explain_or_sign_off(self):
        """Agent and placeholder names can't record explanations or sign-offs."""
        E = self.eng()
        comp("run", E)
        self.assertNotEqual(comp("explain", E, "py.comparatives", "x", who="agent:tie-out", ok=False)[0], 0)
        self.assertNotEqual(comp("signoff", E, "bs", who="Claude", ok=False)[0], 0)
        self.assertNotEqual(comp("signoff", E, "bs", who="preparer", ok=False)[0], 0)

    # ---- journals
    def test_raiser_cannot_be_second_approver(self):
        """The raiser can't give the second approval, nor can the first approver under a respaced name."""
        E = self.eng(materiality=1000)
        self.journal(E, "ACO:6100:5000", "ACO:2000:-5000")
        comp("journal", E, "approve", "--id", "AJE-01", who="Sam Reviewer")
        self.assertNotEqual(comp("journal", E, "approve", "--id", "AJE-01", who="Alex Preparer", ok=False)[0], 0)
        self.assertNotEqual(comp("journal", E, "approve", "--id", "AJE-01", who="sam  REVIEWER", ok=False)[0], 0)

    def test_raiser_cannot_approve_with_different_case(self):
        """The raiser can't approve by typing their name in a different case."""
        E = self.eng()
        self.journal(E, "ACO:6100:500", "ACO:2000:-500")
        self.assertNotEqual(comp("journal", E, "approve", "--id", "AJE-01", who="alex preparer", ok=False)[0], 0)

    def test_agent_cannot_reject_approved_and_reported_is_final(self):
        """An agent can't reject an approved journal, and a reported journal can't be rejected."""
        E = self.eng()
        self.journal(E, "ACO:6100:500", "ACO:2000:-500")
        comp("journal", E, "approve", "--id", "AJE-01", who="Sam Reviewer")
        self.assertNotEqual(comp("journal", E, "reject", "--id", "AJE-01", "--reason", "x", who="agent:x", ok=False)[0], 0)
        comp("journal", E, "report")
        self.assertNotEqual(comp("journal", E, "reject", "--id", "AJE-01", "--reason", "x", who="Sam Reviewer", ok=False)[0], 0)

    def test_edited_approved_journal_is_left_out(self):
        """A journal edited after approval is left out of the run and flagged."""
        E = self.eng()
        self.journal(E, "ACO:6100:500", "ACO:2000:-500")
        comp("journal", E, "approve", "--id", "AJE-01", who="Sam Reviewer")
        p = E / "02_records/adjustment_lines.csv"
        p.write_text(p.read_text().replace(",500,", ",50000,").replace(",-500,", ",-50000,"))
        comp("run", E)
        self.assertEqual(self.checks(E, "v1")["journal.changed"]["status"], "fail")

    def test_presentation_journal_that_changes_profit_fails(self):
        """A presentation journal that changes profit fails its type check."""
        E = self.eng()
        self.journal(E, "ACO:6100:-20000", "ACO:1100:20000", jtype="presentation")
        comp("journal", E, "approve", "--id", "PJ-01", who="Sam Reviewer")
        comp("run", E)
        self.assertEqual(self.checks(E, "v1")["journal.type.PJ-01"]["status"], "fail")

    def test_journal_entities_balance_and_evidence_exists(self):
        """Only elimination journals cross entities, and document evidence must be logged."""
        E = self.eng(entities="ACO=Aco Ltd;BCO=Bco Ltd")
        self.assertNotEqual(self.journal(E, "ACO:6100:500", "BCO:2000:-500", ok=False)[0], 0)
        self.assertNotEqual(self.journal(E, "ACO:6100:500", "ACO:2000:-500", evidence="D999", ok=False)[0], 0)
        self.assertEqual(self.journal(E, "ACO:6100:500", "BCO:2000:-500", jtype="elimination")[0], 0)

    def test_revised_tb_with_posted_late_journal_is_flagged(self):
        """A revised TB that already includes an approved late journal is flagged at intake and in the run."""
        E = self.eng()
        self.journal(E, "ACO:6100:24000", "ACO:2000:-24000", jtype="client_late")
        comp("journal", E, "approve", "--id", "CJ-01", who="Sam Reviewer")
        tb2 = [(c, n, b + {"6100": 24000, "2000": -24000}.get(c, 0)) for c, n, b in TB]
        _, res, _ = comp("intake", E, tb_file(self.t / "tb2.csv", tb2), "--family", "Aco TB", "--type", "tb", "--entity", "ACO")
        self.assertTrue(any("CJ-01" in w for w in res["warnings"]))
        comp("run", E)
        self.assertEqual(self.checks(E, "v1")["journal.in_tb"]["status"], "fail")

    def test_duplicate_journals_flagged(self):
        """Two journals with the same lines are flagged as duplicates."""
        E = self.eng()
        for jid in ("CJ-01", "CJ-02"):
            self.journal(E, "ACO:6100:24000", "ACO:2000:-24000", jtype="client_late")
            comp("journal", E, "approve", "--id", jid, who="Sam Reviewer")
        comp("run", E)
        self.assertEqual(self.checks(E, "v1")["journal.duplicates"]["status"], "fail")

    # ---- documents and TB sets
    def test_two_current_tbs_for_one_entity_fail(self):
        """Two current TBs for one entity warn at intake and fail the run."""
        E = self.eng()
        tb2 = [(c, n, b + {"4000": -1000, "1000": 1000}.get(c, 0)) for c, n, b in TB]
        _, res, _ = comp("intake", E, tb_file(self.t / "tb2.csv", tb2), "--family", "Aco TB revised", "--type", "tb",
                         "--entity", "ACO")
        self.assertTrue(any("already a current" in w for w in res["warnings"]))
        comp("run", E)
        self.assertEqual(self.checks(E, "v1")["tb.conflict"]["status"], "fail")

    def test_tb_needs_entity_and_family_keeps_its_type(self):
        """A TB needs an entity, and a family can't switch from TB to schedule."""
        E = self.eng(tb=False)
        self.assertNotEqual(comp("intake", E, tb_file(self.t / "tb.csv"), "--family", "X", "--type", "tb", ok=False)[0], 0)
        comp("intake", E, tb_file(self.t / "tb.csv"), "--family", "Aco TB", "--type", "tb", "--entity", "ACO")
        atb = write(self.t / "a.csv", ATB, [["A", 120_000]])
        self.assertNotEqual(comp("intake", E, atb, "--family", "Aco TB", "--type", "schedule", "--schedule-type",
                                 "debtors_atb", "--entity", "ACO", ok=False)[0], 0)

    def test_request_reopens_when_its_document_is_rejected(self):
        """A request is outstanding again after the document that answered it is rejected."""
        E = self.eng(tb=False)
        comp("requests", E, "build")
        comp("intake", E, tb_file(self.t / "tb.csv"), "--family", "Aco TB", "--type", "tb", "--entity", "ACO")
        comp("doc-status", E, "D001", "v1", "rejected", "--reason", "bad")
        _, outst, _ = comp("requests", E, "outstanding")
        self.assertTrue(any(r["item"].startswith("Trial balance") for r in outst))

    def test_saved_version_tampering_detected(self):
        """Editing a frozen version shows up in the status version check."""
        E = self.eng()
        comp("run", E)
        v = next((E / "03_versions").iterdir())
        (v / "figures.csv").write_text((v / "figures.csv").read_text().replace("50000", "55000"))
        _, st, _ = comp("status", E)
        self.assertIn("CHANGED", next(iter(st["version_integrity"].values())))

    def test_py_change_in_change_report(self):
        """Changed prior-year figures appear in the change report and the old file is kept."""
        E = self.eng()
        comp("run", E)
        comp("py-load", E, write(self.t / "py2.csv", ["figure_id", "label", "amount", "source"],
                                 [["bs.re", "", 70_000, ""], ["bs.ar", "", 99_999, ""]]))
        comp("run", E)
        rep = json.loads((E / "04_outputs/change_report_v1_to_v2.json").read_text())
        self.assertTrue(any(m["figure_id"] == "bs.ar" for m in rep["py_moved"]))
        self.assertTrue(any((E / "00_prior_year/history").iterdir()))

    def test_signoff_clears_when_wording_changes(self):
        """A note sign-off clears when the note's wording changes."""
        E = self.eng()
        comp("run", E)
        comp("signoff", E, "note.trade-receivables", who="Sam Reviewer")
        (E / "05_template/notes/trade-receivables.html").write_text("<p>Changed wording.</p>")
        _, res, _ = comp("run", E)
        self.assertIn("note.trade-receivables", res["signoffs_cleared"])

    # ---- mapping and notes
    def test_cannot_map_to_a_total_line(self):
        """An account can't be mapped to a total line."""
        E = self.eng()
        self.assertNotEqual(comp("map-set", E, "1100", "bs.ta", ok=False)[0], 0)

    def test_map_suggest_holds_contradictory_names(self):
        """Mapping suggestions with contradictory names are held for review, not applied."""
        E = self.eng(tb=False)
        extra = [("6200", "Bank fees", 1_200), ("6210", "Equipment hire", 3_000), ("2110", "Wages payable", -4_200)]
        comp("intake", E, tb_file(self.t / "tb.csv", TB + extra), "--family", "Aco TB", "--type", "tb", "--entity", "ACO")
        _, sugg, _ = comp("map-suggest", E, "--apply")
        held = {s["account"] for s in sugg if s["review"]}
        self.assertEqual(held, {"6200", "6210", "2110"})
        with open(E / "02_records/mapping.csv", encoding="utf-8") as f:
            self.assertFalse(held & {r["account"] for r in csv.DictReader(f)})

    def test_working_labels_fail_proofing(self):
        """Engine working labels left in the statements fail proofing."""
        E = self.eng()
        comp("intake", E, write(self.t / "a.csv", ATB, [["A", 119_000]]), "--family", "ATB", "--type", "schedule",
             "--schedule-type", "debtors_atb", "--entity", "ACO")
        comp("run", E)
        comp("explain", E, "recon.trade-receivables.ACO", "timing", who="Sam Reviewer")
        comp("run", E)
        self.assertEqual(self.checks(E, "v2")["proof.working_labels"]["status"], "fail")

    def test_note_comparatives_missing_is_flagged(self):
        """A note with a prior-year balance but no prior-year lines is flagged as pending."""
        E = self.eng()
        comp("py-load", E, write(self.t / "py3.csv", ["figure_id", "label", "amount", "source"],
                                 [["bs.re", "", 70_000, ""], ["bs.ar", "", 100_000, ""]]))
        comp("run", E)
        self.assertEqual(self.checks(E, "v1")["py.note.trade-receivables"]["status"], "pending")

    def test_note_id_cannot_escape_the_folder(self):
        """A note ID can't contain a path that escapes the template folder."""
        E = self.eng()
        self.assertNotEqual(comp("note-add", E, "../../evil", "--title", "x", ok=False)[0], 0)

    # ---- messy files
    def test_schedule_total_rows(self):
        """Client total rows that agree are skipped, and ones that don't agree are warned about."""
        E = self.eng()
        _, res, _ = comp("intake", E, write(self.t / "a.csv", ATB, [["A", 100_000], ["B", 20_000], ["", 120_000]]),
                         "--family", "ATB", "--type", "schedule", "--schedule-type", "debtors_atb", "--entity", "ACO")
        self.assertEqual(res["lines"], 2)
        _, res, _ = comp("intake", E, write(self.t / "b.csv", ATB, [["A", 100_000], ["Total", 120_000]]),
                         "--family", "ATB", "--type", "schedule", "--schedule-type", "debtors_atb", "--entity", "ACO")
        self.assertTrue(any("doesn't agree" in w for w in res["warnings"]))

    def test_tb_account_called_total_is_kept(self):
        """An account whose name starts with Total is kept when it has a code."""
        E = self.eng(tb=False)
        accts = TB[:-1] + [("6100", "Wages and salaries", 149_000), ("6150", "Total Mobility subsidy", 1_000)]
        _, res, _ = comp("intake", E, tb_file(self.t / "tb.csv", accts), "--family", "Aco TB", "--type", "tb", "--entity", "ACO")
        self.assertEqual(res["lines"], 9)
        self.assertEqual(res["tb_total"], 0)

    def test_cp1252_and_semicolon_csv(self):
        """A cp1252, semicolon-separated CSV is read with a warning."""
        E = self.eng(tb=False)
        accts = [(c, n + (" – NZ" if c == "1100" else ""), b) for c, n, b in TB]
        _, res, _ = comp("intake", E, tb_file(self.t / "tb.csv", accts, encoding="cp1252", delimiter=";"),
                         "--family", "Aco TB", "--type", "tb", "--entity", "ACO")
        self.assertEqual(res["lines"], 8)
        self.assertTrue(any("cp1252" in w for w in res["warnings"]))

    def test_excel_hidden_sheet_hidden_rows_and_uncached_formulas(self):
        """Hidden sheets, hidden rows and formulas with no saved value are warned about."""
        E = self.eng(tb=False)
        wb = openpyxl.Workbook()
        old = wb.active
        old.title, old.sheet_state = "Old", "hidden"
        old.append(["Account Code", "Account Name", "Debit", "Credit"])
        ws = wb.create_sheet("TB")
        ws.append(["Account Code", "Account Name", "Debit", "Credit"])
        for c, n, b in TB:
            ws.append([c, n, f"={b}" if b > 0 else None, -b if b < 0 else None])
        ws.row_dimensions[3].hidden = True
        wb.active = 1
        wb.save(self.t / "tb.xlsx")
        _, res, _ = comp("intake", E, self.t / "tb.xlsx", "--family", "Aco TB", "--type", "tb", "--entity", "ACO")
        w = " ".join(res["warnings"])
        self.assertIn("Read 'TB'", w)
        self.assertIn("hidden rows", w)
        self.assertIn("no saved value", w)

    def test_number_parsing(self):
        """Client number formats parse correctly and ambiguous ones are refused."""
        self.assertEqual(num("1,234.50-"), -1234.5)
        self.assertEqual(num("−40,000"), -40000)
        self.assertEqual(num("1 234"), 1234)
        self.assertEqual(num("NaN"), 0)
        self.assertEqual(num("1.1368683772161603e-13"), 1.1368683772161603e-13)
        for bad in ("1.234,50", "12,5", "inf", "#REF!"):
            with self.assertRaises(ValueError):
                num(bad)

    def test_rounding_half_away_from_zero(self):
        """Displayed amounts round half away from zero."""
        self.assertEqual(money(2.5), "3")
        self.assertEqual(money(-2.5), "(3)")
        self.assertEqual(money(1234.5), "1,235")

    def test_review_page_escapes_client_name(self):
        """HTML in the client name is escaped on the review page and statements."""
        E = self.t / "X FY2026"
        comp("init", E, "--client", "Evil <img src=x onerror=alert(1)> Ltd", "--balance-date", "2026-03-31",
             "--entities", "ACO=Aco Ltd")
        comp("run", E)
        self.assertNotIn("<img src=x", (E / "review.html").read_text(encoding="utf-8"))
        self.assertNotIn("<img src=x", (E / "04_outputs/v1/statements.html").read_text())


if __name__ == "__main__":
    unittest.main()
