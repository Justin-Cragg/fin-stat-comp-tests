"""Tests for the 0.3.5 changes: non-refundable tax credits and the credit transfer, client-facing note labels,
equity wording by type of entity, the lease calculator, the RDR disclosure checklist, proofing that no longer
flags correct wording, reconciliations closed by many journals, and schedules no note uses.
Run: python3 -m unittest discover -s tests"""
import datetime as dt
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))

from compkit import leases, proof                      # noqa: E402
from compkit.build import _closing_journals, client_label, entity_type   # noqa: E402
from compkit.disclosure import checklist               # noqa: E402

import test_redteam as _rt                             # noqa: E402
from test_redteam import comp, write                   # noqa: E402
from test_v032 import tb                               # noqa: E402

BD = dt.date(2026, 3, 31)


class Pure(unittest.TestCase):
    def year(self, n, rate, start, ru=True, **kw):
        return leases.year_figures(leases.schedule(n, rate, start, **kw), BD, start, n, ru)

    def test_lease_with_rent_review(self):
        f = self.year(108, 0.065, dt.date(2022, 4, 1), payment=13000, advance=True,
                      changes=[(dt.date(2025, 10, 1), 13700)])
        self.assertAlmostEqual(f["opening_liability"], 777541.43, 1)
        self.assertAlmostEqual(f["interest"], 47673.65, 1)
        self.assertAlmostEqual(f["remeasurement"], 38966.52, 1)
        self.assertAlmostEqual(f["closing_liability"], 703981.60, 1)
        self.assertAlmostEqual(f["current"] + f["non_current"], f["closing_liability"], 1)
        self.assertEqual(f["payments"], 160200)

    def test_new_lease_in_advance(self):
        f = self.year(36, 0.085, dt.date(2025, 8, 1), payment=2700, advance=True)
        self.assertAlmostEqual(f["initial_liability"], 86136.75, 1)
        self.assertEqual(f["additions"], f["initial_liability"])
        self.assertAlmostEqual(f["interest"], 4303.82, 1)
        self.assertAlmostEqual(f["closing_liability"], 68840.57, 1)
        self.assertAlmostEqual(f["rou_depreciation"], 19141.50, 1)
        self.assertEqual((f["maturity_within_1_year"], f["maturity_1_to_5_years"]), (32400, 43200))

    def test_hire_purchase_in_arrears(self):
        f = self.year(48, 0.0995, dt.date(2025, 2, 1), ru=False, payment=4712.98, principal=186000)
        self.assertAlmostEqual(f["opening_liability"], 184345, delta=1)
        self.assertAlmostEqual(f["interest"], 16059.65, delta=1)
        self.assertAlmostEqual(f["current"], 44714.4, delta=1)
        self.assertNotIn("rou_depreciation", f)

    def test_many_journals_close_a_reconciliation(self):
        nets = {f"J{i}": float(100 * (i + 1)) for i in range(8)}
        self.assertEqual(_closing_journals(-3600, nets), set(nets))
        self.assertEqual(_closing_journals(-3500, nets), set(nets) - {"J0"})
        self.assertEqual(_closing_journals(-3550, nets), set())

    def test_labels(self):
        self.assertEqual(client_label("Customer deposits reclassified to contract liabilities"), "Customer deposits")
        self.assertEqual(client_label("bs.borrowings_c", "Borrowings"), "Borrowings")
        self.assertEqual(client_label("Reclassified on covenant breach", "Borrowings"), "Borrowings")
        self.assertEqual(client_label("Current portion"), "Current portion")

    def test_entity_type_from_name(self):
        for name, kind in (("Whitcombe Family Trust", "trust"), ("M & H Whitcombe Partnership", "partnership"),
                           ("Trust Joinery Limited", "company")):
            self.assertEqual(entity_type({"entities": [{"code": "A", "name": name}], "parent": "A"}), kind)

    def test_event_dates_are_not_last_year_left_over(self):
        prof = {"year": 2026, "prior_balance_date": "2025-03-31"}
        for ok in ("A CNC router financed over 48 months from February 2025.",
                   "Two utes have been leased since 1 August 2025.",
                   "The effect on the year ended 31 March 2025 of correcting the error was:"):
            self.assertEqual(proof.stale_period(ok, prof), [], ok)
        for bad in ("For the year ended 31 March 2025.", "Borrowings at 31 March 2025 were secured.",
                    "Sales fell during 2025."):
            self.assertTrue(proof.stale_period(bad, prof), bad)

    def test_nil_wording(self):
        self.assertFalse(proof.says_nil("100,000 ordinary shares, fully paid, without par value. No par value.", "Share capital"))
        self.assertFalse(proof.says_nil("There were no write-downs in the year.", "Inventories"))
        self.assertTrue(proof.says_nil("There are no borrowings at balance date.", "Borrowings"))
        self.assertTrue(proof.says_nil("Nil.", "Borrowings"))

    def test_rdr_checklist(self):
        html = "<h3>Going concern</h3><p>Prepared under NZ IFRS RDR.</p>"
        checks, md = checklist("v1", html, {"framework": "NZ IFRS RDR (Tier 2 for-profit)"}, {"bs.cash": {"cy": 10, "py": 0}})
        by = {c["check_id"].split(".")[-1]: c["status"] for c in checks}
        self.assertEqual((by["compliance"], by["judgements"], by["fin-categories"]), ("pass", "pending", "pending"))
        self.assertNotIn("lease-maturity", by)
        self.assertIn("Critical judgements", md)
        self.assertEqual(checklist("v1", html, {"framework": "special-purpose"}, {}), ([], ""))


class Engine(unittest.TestCase):
    setUp, tearDown, checks, eng = _rt.RedTeam.setUp, _rt.RedTeam.tearDown, _rt.RedTeam.checks, _rt.RedTeam.eng

    def trust(self):
        E = self.t / "Trust FY2026"
        comp("init", E, "--client", "Kea Family Trust", "--balance-date", "2026-03-31", "--entities", "T=Kea Family Trust",
             "--materiality", 1_000_000)
        accts = [("1000", "Bank", 80_000), ("1150", "RWT and tax credits", 6_892), ("3000", "Trust capital", -13_387),
                 ("3200", "Beneficiary distributions", 50_000), ("4000", "Dividends received", -123_505)]
        comp("intake", E, tb(self.t / "tb.csv", accts), "--family", "TB", "--type", "tb", "--entity", "T",
             "--period-end", "2026-03-31")
        for code, line, extra in (("1000", "bs.cash", ()), ("1150", "bs.ar", ()), ("3000", "bs.re", ()),
                                  ("3200", "bs.re", ("--cf-role", "dividends")), ("4000", "pl.other_income", ()),
                                  ("9000", "pl.tax", ()), ("2200", "bs.tax", ())):
            comp("map-set", E, code, line, "--entity", "T", *extra)
        return E

    def test_imputation_credits_and_trust_wording(self):
        E = self.trust()
        for kind, item, amount in (("rate", "", "0.39"), ("expense_account", "9000", None),
                                   ("payable_account", "2200", None), ("credit_account", "1150", None),
                                   ("deduction", "Beneficiary income", "50000"), ("imputation", "Imputation credits", "28000"),
                                   ("rwt", "RWT and foreign tax credits", "6892")):
            args = ["tax", E, "set", "--entity", "T", "--kind", kind]
            if item:
                args += ["--item", item]
            if amount:
                args += ["--amount", amount]
            comp(*args)
        res = comp("tax", E, "compute", "--propose", who="agent:year-end-adjustments")[1]["entities"]["T"]
        self.assertAlmostEqual(res["current_tax"], 666.95, 2)
        self.assertAlmostEqual(res["terminal_tax"], 666.95 - 6892, 2)
        journals = [j for j in comp("journal", E, "list")[1] if j["status"] == "proposed"]
        self.assertEqual(sorted(round(float(j["total"]), 2) for j in journals), [666.95, 6892.0])
        again = comp("tax", E, "compute", "--propose", who="agent:year-end-adjustments")[1]["entities"]["T"]
        self.assertIn("none", again["credit_action"])
        comp("run", E, "--pro-forma")
        comp("run", E)
        html = (E / "04_outputs/v1/statements.html").read_text(encoding="utf-8")
        self.assertIn("Distributions to beneficiaries", html)
        self.assertNotIn(">Dividends<", html)

    def test_unused_schedule_fails(self):
        E = self.trust()
        reg = write(self.t / "far.csv", ["asset", "class", "nbv"], [["Van", "Vehicles", 100]])
        comp("intake", E, reg, "--family", "FAR", "--type", "schedule", "--schedule-type", "fixed_asset_register",
             "--entity", "T", "--period-end", "2026-03-31")
        comp("note-add", E, "ppe", "--title", "Property, plant and equipment", "--statement-line", "bs.ppe")
        comp("run", E)
        self.assertEqual(self.checks(E, "v1")["recon.unused.fixed_asset_register"]["status"], "fail")

    def test_lease_command(self):
        E = self.trust()
        res = comp("lease", E, "--name", "Utes", "--payment", 2700, "--payments", 36, "--rate", 0.085,
                   "--start", "2025-08-01", "--timing", "advance")[1]
        self.assertAlmostEqual(res["closing_liability"], 68840.57, 1)
        self.assertTrue((E / "04_outputs/leases/utes.csv").exists())


if __name__ == "__main__":
    unittest.main()
