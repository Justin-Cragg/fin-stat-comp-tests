"""Tests for the 0.3.3 changes: no working labels when journals close a schedule difference, face lines for a
GST refund and shareholder receivables, optional cash flow statement, {lit:} numbers.
Run: python3 -m unittest discover -s tests"""
import csv
import unittest

import test_redteam as _rt
from test_redteam import ATB, comp, tb_file, write


class V033(unittest.TestCase):
    setUp, tearDown, eng, checks, journal = (_rt.RedTeam.setUp, _rt.RedTeam.tearDown, _rt.RedTeam.eng,
                                              _rt.RedTeam.checks, _rt.RedTeam.journal)

    def figs(self, E, run):
        with open(E / "02_records/figures.csv", newline="", encoding="utf-8") as f:
            return {r["figure_id"]: float(r["cy"]) for r in csv.DictReader(f) if r["run"].startswith(run)}

    def doc(self, E):
        return next((E / "04_outputs").glob("v1*/statements.html")).read_text(encoding="utf-8")

    def test_journal_that_closes_schedule_difference_leaves_no_working_label(self):
        E = self.eng()
        comp("intake", E, write(self.t / "atb.csv", ATB, [["Kauri Ltd", 121_200, 0, 0, 0]]),
             "--family", "Debtors ATB", "--type", "schedule", "--schedule-type", "debtors_atb", "--entity", "ACO")
        self.journal(E, "ACO:1100:1200:Kauri Ltd invoice", "ACO:4000:-1200:Sales")
        comp("journal", E, "approve", "--id", "AJE-01", who="Sam Reviewer")
        comp("run", E)
        doc = self.doc(E)
        self.assertNotIn("Unreconciled difference", doc)
        self.assertNotIn("Kauri Ltd invoice", doc)
        c = self.checks(E, "v1")
        self.assertEqual(c["recon.trade-receivables.ACO"]["status"], "pass")
        self.assertEqual(c["note.trade-receivables.ties"]["status"], "pass")
        self.assertEqual(c["proof.working_labels"]["status"], "pass")

    def test_unexplained_schedule_difference_still_shows_and_is_flagged(self):
        E = self.eng()
        comp("intake", E, write(self.t / "atb.csv", ATB, [["Kauri Ltd", 121_200, 0, 0, 0]]),
             "--family", "Debtors ATB", "--type", "schedule", "--schedule-type", "debtors_atb", "--entity", "ACO")
        comp("run", E)
        self.assertIn("Unreconciled difference", self.doc(E))
        self.assertEqual(self.checks(E, "v1")["proof.working_labels"]["status"], "fail")

    def test_gst_refund_and_shareholder_account_get_their_own_lines(self):
        E = self.eng(tb=False)
        accts = [("1000", "ANZ cheque account", 50_000), ("1100", "Trade debtors", 120_000),
                 ("1500", "GST", 1_500), ("2200", "Shareholder current account", 4_000),
                 ("2000", "Trade creditors", -40_000), ("3000", "Share capital", -10_000),
                 ("3100", "Retained earnings", -70_000 - 5_500), ("4000", "Sales", -500_000),
                 ("5000", "Cost of sales", 300_000), ("6100", "Wages and salaries", 150_000)]
        comp("intake", E, tb_file(self.t / "tb.csv", accts), "--family", "Aco TB", "--type", "tb", "--entity", "ACO")
        comp("map-set", E, "1500", "bs.gst")
        comp("map-set", E, "2200", "bs.borrowings_nc", "--name", "Shareholder current account")
        got = {s["code"]: s for s in comp("presentation-suggest", E)[1]["suggestions"]}
        self.assertIn("bs.gst_receivable", str(got["gst_refund"]["lines"]))
        self.assertIn("bs.related_receivables", str(got["current_account_debit"]["lines"]))
        comp("presentation-suggest", E, "--propose", who="agent:py-roll")
        for j in comp("journal", E, "list")[1]:
            comp("journal", E, "approve", "--id", j["journal_id"], who="Sam Reviewer")
        comp("run", E)
        f = self.figs(E, "v1")
        self.assertEqual((f["bs.gst_receivable"], f["bs.related_receivables"], f["bs.ar"]), (1_500, 4_000, 120_000))
        doc = self.doc(E)
        self.assertIn("GST refund due", doc)
        self.assertIn("Amounts owed by shareholders and related parties", doc)

    def test_cash_flow_can_be_left_out(self):
        E = self.eng()
        comp("cash-flow", E, "omit")
        comp("run", E)
        self.assertNotIn("cf.net", self.figs(E, "v1"))
        self.assertNotIn("Statement of Cash Flows", self.doc(E))
        self.assertEqual(self.checks(E, "v1")["cf.omitted"]["status"], "pass")

    def test_lit_numbers_and_thresholds_are_not_flagged(self):
        E = self.eng()
        (E / "05_template/notes/revenue.html").write_text(
            "<p>Revenue was {fig:pl.revenue}. Assets over $150,000 are capitalised.</p>"
            "<p>The resolution was for {lit:$120,000}.</p>", encoding="utf-8")
        comp("run", E)
        self.assertEqual(self.checks(E, "v1")["proof.typed_numbers"]["status"], "pass")


if __name__ == "__main__":
    unittest.main()
