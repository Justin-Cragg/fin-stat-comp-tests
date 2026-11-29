"""Tests for the 0.3.4 changes: other comprehensive income and the full statement of changes in equity, cash
flow classification (leases, fair value movements, borrowings, overdraft, exchange effect on cash), NCI that
shares the amortisation of acquired intangibles, and the write-off prompt for debtors in liquidation.
Run: python3 -m unittest discover -s tests"""
import csv
import unittest

import test_redteam as _rt
from test_redteam import ATB, comp, write
from test_v032 import V032, tb

PYH = ["figure_id", "label", "amount", "source"]


class V034(unittest.TestCase):
    setUp, tearDown, checks, eng = _rt.RedTeam.setUp, _rt.RedTeam.tearDown, _rt.RedTeam.checks, _rt.RedTeam.eng
    group, figs = V032.group, V032.figs

    def approve_all(self, E):
        for j in comp("journal", E, "list")[1]:
            if j["status"] in ("proposed", "draft"):
                comp("journal", E, "approve", "--id", j["journal_id"], who="Sam Reviewer")

    def group_ready(self):
        E = self.group()
        comp("fx", E, "set", "--entity", "AUS", "--closing", 1.10, "--average", 1.05,
             "--historical", "3000=1.2", "--amount", "3100=-380")
        comp("journal", E, "add", "--type", "elimination", "--reason", "Opening NCI: 25% of SUB equity at 1 April 2025",
             "--evidence", "FY2025 consolidation workpapers", "--line", "SUB:3100:350", "--line", "SUB:bs.nci:-350",
             who="agent:consolidation")
        return E

    # ---- other comprehensive income and the statement of changes in equity
    def test_oci_and_full_changes_in_equity(self):
        E = self.group_ready()
        comp("nci", E, "--propose", who="agent:consolidation")
        self.approve_all(E)
        comp("run", E)
        c, f = self.checks(E, "v1"), self.figs(E, "v1")
        self.assertEqual(f["bs.fctr"], -90)
        self.assertEqual(f["pl.oci_fx"], -90)                 # the year's movement in the reserve
        self.assertEqual(f["pl.tci"], 720)                    # 810 profit less 90
        self.assertEqual((f["pl.tci_nci"], f["pl.tci_owners"]), (150, 570))
        self.assertEqual(f["eq.fctr.oci"], -90)
        self.assertEqual((f["eq.nci.opening"], f["eq.nci.profit"], f["eq.nci.closing"]), (350, 150, 500))
        self.assertEqual(f["eq.total.closing"], f["bs.te"])
        self.assertEqual(f["eq.owners.tci"], 570)
        for cid in ("eq.ties", "eq.re.ties", "eq.nci.other", "bs.balances", "cast.totals"):
            self.assertEqual(c[cid]["status"], "pass", (cid, c[cid]["detail"]))
        self.assertEqual(c["py.eq"]["status"], "pending")      # last year's changes in equity not loaded
        html = (E / "04_outputs/v1/statements.html").read_text(encoding="utf-8")
        self.assertIn("Statement of Profit or Loss and Other Comprehensive Income", html)
        self.assertIn("Exchange differences on translation of foreign operations", html)
        self.assertIn("Total comprehensive income attributable to owners of the parent", html)
        eq = html[html.index('id="st-eq"'):html.index('id="st-bs"')]
        for col in ("Share capital", "Foreign currency translation reserve", "Retained earnings",
                    "Attributable to owners of the parent", "Non-controlling interests", "Total equity"):
            self.assertIn(col, eq)
        self.assertIn('data-fig="eq.nci.profit"', eq)

    def test_no_oci_lines_without_a_foreign_subsidiary(self):
        E = self.eng()
        comp("run", E)
        html = (E / "04_outputs/v1/statements.html").read_text(encoding="utf-8")
        self.assertNotIn("Other Comprehensive Income", html)
        self.assertNotIn("Exchange differences", html)
        self.assertIn('id="st-eq"', html)
        self.assertEqual(self.checks(E, "v1")["eq.ties"]["status"], "pass")

    # ---- cash flow classification
    def lease_engagement(self):
        E = self.t / "Lease FY2026"
        comp("init", E, "--client", "Lease Ltd", "--balance-date", "2026-03-31", "--entities", "L=Lease Ltd",
             "--materiality", 1_000_000)
        comp("py-load", E, write(self.t / "py.csv", PYH, [[k, "", v, ""] for k, v in (
            ("bs.cash", 60_000), ("bs.rou", 100_000), ("bs.lease_nc", 100_000), ("bs.fin_assets_nc", 50_000),
            ("bs.derivatives_a", 2_000), ("bs.ppe", 40_000), ("bs.borrowings_nc", 50_000), ("bs.borrowings_c", 0), ("bs.share_capital", 2_000),
            ("bs.re", 100_000), ("eq.re.opening", 80_000), ("pl.np", 20_000))]))
        accts = [("1000", "ANZ cheque account", 105_000), ("1010", "BNZ account", -5_000),
                 ("1500", "Right of use asset - store", 120_000),
                 ("1510", "Accumulated depreciation - right of use asset", -24_000),
                 ("2500", "Lease liability - store", -96_000), ("1600", "Listed shares", 47_000),
                 ("1700", "Interest rate swap", -3_000), ("1800", "Plant and equipment", 42_000),
                 ("2600", "ASB term loan", -50_000), ("3000", "Share capital", -2_000), ("3100", "Retained earnings", -100_000),
                 ("4000", "Sales", -100_000), ("6000", "General expenses", 20_000),
                 ("6100", "Depreciation - right of use asset", 24_000), ("6200", "Interest - lease liability", 6_000),
                 ("6300", "Fair value loss on listed shares", 3_000), ("6310", "Fair value loss on swap", 5_000),
                 ("6400", "Depreciation", 8_000)]
        comp("intake", E, tb(self.t / "tb.csv", accts), "--family", "TB", "--type", "tb", "--entity", "L")
        for a, sl, role in [("1000", "bs.cash", ""), ("1010", "bs.cash", ""), ("1500", "bs.rou", ""), ("1510", "bs.rou", ""),
                            ("2500", "bs.lease_nc", ""), ("1600", "bs.fin_assets_nc", ""), ("1700", "bs.derivatives_a", ""),
                            ("1800", "bs.ppe", ""), ("2600", "bs.borrowings_c", ""), ("3000", "bs.share_capital", ""),
                            ("3100", "bs.re", "re_opening"), ("4000", "pl.revenue", ""), ("6000", "pl.other_exp", ""),
                            ("6100", "pl.depreciation", ""), ("6200", "pl.finance", ""), ("6300", "pl.fair_value", ""),
                            ("6310", "pl.fair_value", ""), ("6400", "pl.depreciation", "")]:
            comp("map-set", E, a, sl, *(["--cf-role", role] if role else []))
        return E

    def test_cash_flow_leases_fair_value_borrowings_and_overdraft(self):
        E = self.lease_engagement()
        got = {s["code"]: s for s in comp("presentation-suggest", E)[1]["suggestions"]}
        self.assertIn("bs.overdraft", str(got["bank_overdrawn"]["lines"]))
        self.assertIn("bs.derivatives_l", str(got["derivative_credit"]["lines"]))
        comp("presentation-suggest", E, "--propose", who="agent:py-roll")
        self.approve_all(E)
        comp("run", E)
        c, f = self.checks(E, "v1"), self.figs(E, "v1")
        self.assertEqual(c["cf.ties"]["status"], "pass", c["cf.ties"]["detail"])
        self.assertEqual(c["bs.balances"]["status"], "pass", c["bs.balances"]["detail"])
        self.assertEqual((f["bs.overdraft"], f["bs.derivatives_l"], f["bs.derivatives_a"]), (5_000, 3_000, 0))
        self.assertEqual(f["pl.np"], 34_000)
        self.assertEqual(f["cf.operating"], 74_000)            # profit + depreciation 32,000 + fair value losses 8,000
        self.assertEqual(f["cf.op.pl.fair_value"], 8_000)
        self.assertEqual(f["cf.inv.bs.ppe"], -10_000)          # purchases only: ROU depreciation isn't taken from PPE
        self.assertEqual(f["cf.investing"], -10_000)           # no line for the shares or the swap, nor the remeasurement
        self.assertEqual(f["cf.fin.lease_principal"], -24_000)  # 30,000 paid less 6,000 interest
        self.assertEqual(f["cf.financing"], -24_000)            # the loan moving to current is not a cash flow
        self.assertNotIn("cf.fin.borrowings", f)
        self.assertNotIn("cf.inv.bs.rou", f)
        self.assertEqual((f["cf.opening"], f["cf.closing"]), (60_000, 100_000))   # net of the overdraft
        self.assertIn("20,000.00 (non-cash)", c["cf.lease_noncash"]["detail"])
        self.assertEqual(c["cf.depreciation_split"]["status"], "pass", c["cf.depreciation_split"]["detail"])
        self.assertNotIn("cf.fair_value", c)
        html = (E / "04_outputs/v1/statements.html").read_text(encoding="utf-8")
        self.assertIn("Principal elements of lease payments", html)
        self.assertIn("Bank overdraft", html)

    def test_rou_depreciation_role_can_be_set(self):
        E = self.lease_engagement()
        # an account whose name doesn't say right of use: without the role the split is flagged
        comp("map-set", E, "6100", "pl.depreciation", "--name", "Store depreciation")
        comp("map-set", E, "6100", "pl.depreciation", "--cf-role", "dep_rou")
        comp("run", E)
        f = self.figs(E, "v1")
        self.assertEqual(f["cf.inv.bs.ppe"], -10_000)
        self.assertEqual(f["cf.fin.lease_principal"], -24_000)

    def test_exchange_effect_on_cash_below_the_line(self):
        E = self.group_ready()
        comp("nci", E, "--propose", who="agent:consolidation")
        self.approve_all(E)
        comp("run", E)
        c, f = self.checks(E, "v1"), self.figs(E, "v1")
        self.assertEqual(c["cf.fx_cash"]["status"], "pending")
        self.assertEqual(c["cf.ties"]["status"], "pass", c["cf.ties"]["detail"])
        self.assertEqual(f["cf.fx"], -90)                       # whole translation movement until rates are given
        self.assertFalse(any(k.startswith("cf.op.bs.fctr") for k in f))   # never in operating
        comp("fx", E, "set", "--entity", "AUS", "--opening", 1.0, "--opening-cash", 800)
        comp("run", E)
        c, f = self.checks(E, "v2"), self.figs(E, "v2")
        self.assertEqual(c["cf.fx_cash"]["status"], "pass", c["cf.fx_cash"]["detail"])
        self.assertEqual(f["cf.fx"], 90)                        # 1,000 x 1.10 - 800 x 1.00 - 200 x 1.05
        self.assertEqual(f["cf.op.fx_other"], -180)
        self.assertEqual(c["cf.ties"]["status"], "pass", c["cf.ties"]["detail"])
        html = (E / "04_outputs/v2/statements.html").read_text(encoding="utf-8")
        cf = html[html.index('id="st-cf"'):]
        self.assertLess(cf.index("Net change in cash"), cf.index("Effect of exchange rate changes on cash"))

    # ---- NCI shares the amortisation of acquired intangibles
    def test_nci_includes_amortisation_of_acquired_intangibles(self):
        E = self.group_ready()
        r = comp("nci", E, "--propose", who="agent:consolidation")[1]["SUB"]
        self.assertTrue(r["action"].startswith("raised EJ-"))
        first = r["action"].split()[-1]
        comp("journal", E, "add", "--type", "elimination", "--entity", "SUB",
             "--reason", "Amortisation of SUB customer relationships acquired, net of deferred tax",
             "--evidence", "Acquisition workpaper", "--line", "SUB:pl.depreciation:400", "--line", "SUB:bs.intangibles:-400",
             who="agent:consolidation")
        comp("journal", E, "add", "--type", "elimination", "--entity", "SUB",
             "--reason", "Unrealised profit in SUB closing stock", "--evidence", "URP working",
             "--line", "SUB:pl.cos:100", "--line", "SUB:bs.inventory:-100", who="agent:consolidation")
        w = comp("nci", E)[1]["SUB"]
        self.assertEqual((w["own_profit"], w["profit"], w["nci_profit"]), (600, 200, 50))
        self.assertEqual(len(w["fair_value_adjustments"]), 1)   # the URP journal is not shared with NCI
        r = comp("nci", E, "--propose", who="agent:consolidation")[1]["SUB"]
        self.assertEqual(r["action"], f"amended {first}")
        self.approve_all(E)
        comp("run", E)
        c, f = self.checks(E, "v1"), self.figs(E, "v1")
        self.assertEqual(c["consol.nci_profit.SUB"]["status"], "pass", c["consol.nci_profit.SUB"]["detail"])
        self.assertEqual(f["pl.np_nci"], 50)
        self.assertIn("fair value adjustments", c["consol.nci_profit.SUB"]["detail"])
        # a reviewer can take a journal out
        jid = next(j["journal_id"] for j in comp("journal", E, "list")[1] if j["reason"].startswith("Amortisation"))
        w = comp("nci", E, "--entity", "SUB", "--exclude", jid, who="Sam Reviewer")[1]["SUB"]
        self.assertEqual(w["nci_profit"], 150)

    def test_hand_raised_nci_journal_counts_as_booked(self):
        E = self.group_ready()
        comp("journal", E, "add", "--type", "elimination", "--entity", "SUB", "--reason", "NCI share of SUB profit, by hand",
             "--evidence", "wp", "--line", "SUB:pl.np_nci:100", "--line", "SUB:bs.nci:-100", who="agent:consolidation")
        r = comp("nci", E, "--propose", who="agent:consolidation")[1]["SUB"]
        self.assertEqual(r["journal"], 50)                      # 150 less the 100 already in the register

    # ---- debtors in liquidation
    def liquidation(self):
        E = self.eng()
        comp("intake", E, write(self.t / "atb.csv", ATB, [["Coastline Cafe Ltd", 3_450, 0, 0, 0],
                                                          ["Kauri Ltd", 116_550, 0, 0, 0]]),
             "--family", "Debtors ATB", "--type", "schedule", "--schedule-type", "debtors_atb", "--entity", "ACO")
        eml = self.t / "re_queries.eml"
        eml.write_text("From: owner@example.com\nTo: us@example.com\nSubject: RE: queries\n"
                       "Content-Type: text/plain; charset=utf-8\n\n"
                       "7. Coastline Cafe went into liquidation in February, liquidator's letter attached. "
                       "We won't see a cent.\n", encoding="utf-8")
        comp("intake", E, eml, "--family", "Email RE queries", "--type", "evidence")
        return E

    def test_debtor_in_liquidation_prompts_a_write_off(self):
        E = self.liquidation()
        res = comp("run", E)[1]
        c = self.checks(E, "v1")
        cid = next(k for k in c if k.startswith("ar.liquidation.ACO."))
        self.assertEqual(c[cid]["status"], "pending")
        self.assertIn("No journal writes it off", c[cid]["detail"])
        self.assertTrue(any("bad-debts" in s for s in res["next_steps"]))
        rows = comp("bad-debts", E)[1]["debtors_in_liquidation"]
        self.assertEqual([(r["debtor"], r["balance"], r["gst_relief"]) for r in rows], [("Coastline Cafe Ltd", 3_450, 450)])
        self.assertIn("3000.00", rows[0]["suggested_journal"])
        # a provision is not a write-off
        # a provision is not a write-off, even when its reason says what a write-off would do
        comp("map-set", E, "1105", "bs.ar", "--name", "Provision for doubtful debts")
        comp("journal", E, "add", "--type", "correcting",
             "--reason", "Specific provision for Coastline Cafe: 3,450 less 450 GST recoverable on write-off",
             "--evidence", "D002", "--line", "ACO:6100:3450", "--line", "ACO:1105:-3450")
        comp("run", E)
        c = self.checks(E, "v2")
        self.assertEqual(c[cid]["status"], "pending")
        self.assertIn("provides for it", c[cid]["detail"])
        comp("journal", E, "withdraw", "--id", "AJE-01", "--reason", "replaced by write-off")
        comp("journal", E, "add", "--type", "correcting", "--reason", "Write off Coastline Cafe (in liquidation) as a bad debt",
             "--evidence", "D002", "--line", "ACO:6100:3000", "--line", "ACO:2000:450", "--line", "ACO:1100:-3450")
        comp("run", E)
        self.assertEqual(self.checks(E, "v3")[cid]["status"], "pass")

    def test_no_prompt_without_liquidation_evidence(self):
        E = self.eng()
        comp("intake", E, write(self.t / "atb.csv", ATB, [["Kauri Ltd", 120_000, 0, 0, 0]]),
             "--family", "Debtors ATB", "--type", "schedule", "--schedule-type", "debtors_atb", "--entity", "ACO")
        comp("run", E)
        self.assertFalse(any(k.startswith("ar.liquidation.") for k in self.checks(E, "v1")))

    def test_py_template_lists_changes_in_equity_ids(self):
        E = self.group()
        comp("py-template", E)
        with open(E / "00_prior_year/py_figures_template.csv", newline="", encoding="utf-8") as fh:
            ids = {r["figure_id"] for r in csv.DictReader(fh)}
        for fid in ("eq.share_capital.opening", "eq.share_capital.issued", "eq.nci.opening", "eq.nci.div",
                    "eq.fctr.opening", "pl.oci_fx"):
            self.assertIn(fid, ids)


if __name__ == "__main__":
    unittest.main()
