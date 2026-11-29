"""Tests for the 0.3.2 changes: "Account" code columns, foreign currency TBs and translation,
non-controlling interests, and the next-step guidance in status.
Run: python3 -m unittest discover -s tests"""
import csv
import unittest

import test_redteam as _rt
from test_redteam import comp, write


def tb(path, rows, header=("Account Code", "Account Name", "Debit", "Credit")):
    """Write a Debit/Credit TB CSV."""
    return write(path, list(header), [[c, n, b if b > 0 else "", -b if b < 0 else ""] for c, n, b in rows])


class V032(unittest.TestCase):
    setUp, tearDown, checks = _rt.RedTeam.setUp, _rt.RedTeam.tearDown, _rt.RedTeam.checks

    def figs(self, E, run):
        with open(E / "02_records/figures.csv", newline="", encoding="utf-8") as f:
            return {r["figure_id"]: float(r["cy"]) for r in csv.DictReader(f) if r["run"].startswith(run)}

    def test_account_column_with_codes_is_read_as_the_code(self):
        E = self.t / "X"
        comp("init", E, "--client", "X", "--balance-date", "2026-03-31", "--entities", "RJA=RJA Pty Ltd")
        f = write(self.t / "rja.csv", ["Account", "Account Name", "Balance AUD (Dr +/Cr -)", "Prior Year 31/03/2025 AUD"],
                  [["11100", "Westpoint Bank", "1000", "900"], ["31000", "Issued Capital", "-1000", "-900"]])
        res = comp("intake", E, f, "--family", "RJA TB", "--type", "tb", "--entity", "RJA")[1]
        with open(E / "02_records/tb_lines.csv", newline="", encoding="utf-8") as fh:
            lines = list(csv.DictReader(fh))
        self.assertEqual([l["account"] for l in lines], ["11100", "31000"])
        self.assertEqual([l["account_name"] for l in lines], ["Westpoint Bank", "Issued Capital"])
        self.assertFalse(any("no account code" in w for w in res["warnings"]))
        # the AUD headings are spotted
        self.assertTrue(any("looks to be in AUD" in w for w in res["warnings"]))
        self.assertIn("next", res)

    def group(self):
        E = self.t / "Grp FY2026"
        comp("init", E, "--client", "Grp Ltd", "--balance-date", "2026-03-31", "--materiality", 1_000_000,
             "--entities", "PAR=Parent Ltd;AUS=Aus Pty Ltd;SUB=Sub Ltd", "--parent", "PAR")
        comp("entity-set", E, "--entity", "AUS", "--currency", "AUD")
        comp("entity-set", E, "--entity", "SUB", "--ownership", 75)
        comp("py-load", E, write(self.t / "py.csv", ["figure_id", "label", "amount", "source"],
                                 [["bs.cash", "", 7380, ""], ["bs.share_capital", "", 6600, ""], ["bs.re", "", 430, ""],
                                  ["bs.nci", "", 350, ""], ["bs.fctr", "", 0, ""], ["eq.re.opening", "", 430, ""]]))
        comp("intake", E, tb(self.t / "par.csv", [("1000", "Bank", 5000), ("3000", "Share capital", -5000)]),
             "--family", "PAR TB", "--type", "tb", "--entity", "PAR")
        comp("intake", E, tb(self.t / "aus.csv", [("1000", "Bank", 1000), ("3000", "Share capital", -500),
                                                  ("3100", "Retained earnings", -300), ("4000", "Sales", -1000),
                                                  ("5000", "Expenses", 800)]),
             "--family", "AUS TB", "--type", "tb", "--entity", "AUS")
        comp("intake", E, tb(self.t / "sub.csv", [("1000", "Bank", 2000), ("3000", "Share capital", -1000),
                                                  ("3100", "Retained earnings", -400), ("4000", "Sales", -3000),
                                                  ("5000", "Expenses", 2400)]),
             "--family", "SUB TB", "--type", "tb", "--entity", "SUB")
        for a, sl, role in [("1000", "bs.cash", ""), ("3000", "bs.share_capital", ""), ("3100", "bs.re", "re_opening"),
                            ("4000", "pl.revenue", ""), ("5000", "pl.other_exp", "")]:
            comp("map-set", E, a, sl, *(["--cf-role", role] if role else []))
        return E

    def test_translation_nci_and_cash_flow(self):
        E = self.group()
        # no rates yet: pending check, and status points to consolidation
        pf = comp("run", E, "--pro-forma")[1]
        self.assertEqual(comp("status", E)[1]["next"]["skill"], "consolidation")
        comp("fx", E, "set", "--entity", "AUS", "--closing", 1.10, "--average", 1.05,
             "--historical", "3000=1.2", "--amount", "3100=-380", "--source", "RBNZ rates")
        # rates given the other way round are turned round
        rows = comp("fx", E, "set", "--entity", "AUS", "--closing", 0.9090909, "--inverse")[1]["rates"]
        self.assertAlmostEqual(float(next(r["rate"] for r in rows if r["rate_type"] == "closing")), 1.1, places=5)
        nci = comp("nci", E)[1]["SUB"]
        self.assertEqual((nci["profit"], nci["nci_profit"]), (600, 150))
        r = comp("nci", E, "--propose", who="agent:consolidation")[1]["SUB"]
        self.assertTrue(r["action"].startswith("raised EJ-"))
        comp("journal", E, "add", "--type", "elimination", "--reason", "Opening NCI: 25% of SUB equity at 1 April 2025",
             "--evidence", "FY2025 consolidation workpapers", "--line", "SUB:3100:350", "--line", "SUB:bs.nci:-350",
             who="agent:consolidation")
        for j in ("EJ-01", "EJ-02"):
            comp("journal", E, "approve", "--id", j, who="Sam Reviewer")
        comp("run", E)
        c, f = self.checks(E, "v1"), self.figs(E, "v1")
        self.assertEqual(c["bs.balances"]["status"], "pass", c["bs.balances"]["detail"])
        self.assertEqual(c["eq.re.ties"]["status"], "pass", c["eq.re.ties"]["detail"])
        self.assertEqual(c["fx.rates.AUS"]["status"], "pass", c["fx.rates.AUS"]["detail"])
        self.assertEqual(c["fx.historical.AUS"]["status"], "pass", c["fx.historical.AUS"]["detail"])
        self.assertEqual(c["consol.nci_profit.SUB"]["status"], "pass", c["consol.nci_profit.SUB"]["detail"])
        self.assertEqual(c["consol.nci.SUB"]["status"], "pass", c["consol.nci.SUB"]["detail"])
        self.assertEqual(c["cf.ties"]["status"], "pass", c["cf.ties"]["detail"])
        self.assertEqual(f["bs.fctr"], -90)
        self.assertEqual(f["bs.nci"], 500)
        self.assertEqual(f["pl.np"], 810)
        self.assertEqual(f["pl.np_nci"], 150)
        self.assertEqual(f["pl.np_owners"], 660)
        self.assertEqual(f["bs.cash"], 8100)
        html = (E / "04_outputs/v1/statements.html").read_text(encoding="utf-8")
        self.assertIn("Non-controlling interests", html)
        self.assertIn("Foreign currency translation reserve", html)

    def test_equity_without_historical_rate_is_flagged(self):
        E = self.group()
        comp("fx", E, "set", "--entity", "AUS", "--closing", 1.10, "--average", 1.05)
        res = comp("run", E, "--pro-forma")[1]
        self.assertTrue(any("historical rates" in x for x in res["failing"]))

    def test_tax_stays_in_local_currency(self):
        E = self.group()
        comp("fx", E, "set", "--entity", "AUS", "--closing", 1.10, "--average", 1.05,
             "--historical", "3000=1.2", "--amount", "3100=-380")
        comp("tax", E, "set", "--entity", "AUS", "--kind", "rate", "--amount", 0.25)
        w = comp("tax", E, "compute")[1]
        aus = w["entities"]["AUS"]
        self.assertEqual(aus["pbt"], 200)   # AUD 1,000 - 800, not the NZD 210

    def test_single_entity_statements_unchanged(self):
        E = self.t / "Solo"
        comp("init", E, "--client", "Solo", "--balance-date", "2026-03-31", "--entities", "S=Solo Ltd")
        comp("intake", E, tb(self.t / "s.csv", [("1000", "Bank", 100), ("3000", "Share capital", -100)]),
             "--family", "S TB", "--type", "tb", "--entity", "S")
        comp("map-set", E, "1000", "bs.cash"); comp("map-set", E, "3000", "bs.share_capital")
        comp("run", E)
        html = (E / "04_outputs/v1/statements.html").read_text(encoding="utf-8")
        self.assertNotIn("attributable", html)
        self.assertNotIn("Non-controlling", html)


if __name__ == "__main__":
    unittest.main()
