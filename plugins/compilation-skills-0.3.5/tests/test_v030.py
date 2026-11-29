"""Tests for the 0.3.0 changes: withdraw and amend, statement-line journal lines, recalculated roll-forward,
presentation suggestions, figure placeholders, pro forma TB, tax workpaper, evidence for narrative notes,
the narrower redirect rule in the hook, and TB headings with export decorations.
Run: python3 -m unittest discover -s tests"""
import csv
import json
import subprocess
import sys
import unittest

import test_redteam as _rt
from test_redteam import ATB, ROOT, comp, tb_file, write

HOOK = ROOT / "hooks" / "approval_guard.py"


def asks(cmd):
    """Tell whether the approval hook asks the person about a Bash command."""
    r = subprocess.run([sys.executable, str(HOOK)], input=json.dumps({"tool_name": "Bash", "tool_input": {"command": cmd}}),
                       capture_output=True, text=True)
    return '"ask"' in r.stdout


class V030(unittest.TestCase):
    """0.3.0 engine changes. Borrows the red-team helpers without re-running its tests."""

    setUp, tearDown, eng, checks, journal = (_rt.RedTeam.setUp, _rt.RedTeam.tearDown, _rt.RedTeam.eng,
                                              _rt.RedTeam.checks, _rt.RedTeam.journal)

    def figs(self, E, run):
        with open(E / "02_records/figures.csv", newline="", encoding="utf-8") as f:
            return {r["figure_id"]: float(r["cy"]) for r in csv.DictReader(f) if r["run"].startswith(run)}

    def register(self, E):
        return {j["journal_id"]: j for j in comp("journal", E, "list")[1]}

    # ---- withdraw and amend
    def test_raiser_can_amend_and_withdraw_before_approval(self):
        E = self.eng()
        self.journal(E, "ACO:6100:500", "ACO:2000:-500", who="agent:adjustments-register")
        comp("journal", E, "amend", "--id", "AJE-01", "--line", "ACO:6100:650", "--line", "ACO:2000:-650",
             who="agent:py-roll")   # any agent counts as the same raiser
        j = self.register(E)["AJE-01"]
        self.assertEqual(float(j["total"]), 650)
        self.assertEqual([float(l["amount"]) for l in j["lines"]], [650, -650])
        # someone else can't amend or withdraw
        self.assertNotEqual(comp("journal", E, "withdraw", "--id", "AJE-01", "--reason", "x", who="Pat Other", ok=False)[0], 0)
        comp("journal", E, "withdraw", "--id", "AJE-01", "--reason", "replaced", who="agent:x")
        self.assertEqual(self.register(E)["AJE-01"]["status"], "withdrawn")
        self.assertNotEqual(comp("journal", E, "approve", "--id", "AJE-01", who="Sam Reviewer", ok=False)[0], 0)
        comp("run", E)
        self.assertNotIn("journal.pending", self.checks(E, "v1"))

    def test_approved_journal_cannot_be_amended_or_withdrawn(self):
        E = self.eng()
        self.journal(E, "ACO:6100:500", "ACO:2000:-500")
        comp("journal", E, "approve", "--id", "AJE-01", who="Sam Reviewer")
        self.assertNotEqual(comp("journal", E, "amend", "--id", "AJE-01", "--line", "ACO:6100:1", "--line", "ACO:2000:-1",
                                 ok=False)[0], 0)
        self.assertNotEqual(comp("journal", E, "withdraw", "--id", "AJE-01", "--reason", "x", ok=False)[0], 0)

    # ---- statement-line lines
    def test_presentation_line_can_name_a_statement_line(self):
        E = self.eng()
        self.journal(E, "ACO:bs.ar:1000:Customer credit balances", "ACO:bs.ap:-1000:Customer credit balances",
                     jtype="presentation")
        comp("journal", E, "approve", "--id", "PJ-01", who="Sam Reviewer")
        comp("run", E)
        f = self.figs(E, "v1")
        self.assertEqual((f["bs.ar"], f["bs.ap"]), (121_000, 41_000))
        c = self.checks(E, "v1")
        self.assertEqual((c["bs.balances"]["status"], c["tb.mapped"]["status"]), ("pass", "pass"))
        # a correcting journal goes to the client, so it can't name a statement line; unknown lines are refused
        self.assertNotEqual(self.journal(E, "ACO:bs.ar:5", "ACO:2000:-5", ok=False)[0], 0)
        self.assertNotEqual(self.journal(E, "ACO:bs.nope:5", "ACO:bs.ap:-5", jtype="presentation", ok=False)[0], 0)
        self.assertNotEqual(self.journal(E, "ACO:bs.ta:5", "ACO:bs.ap:-5", jtype="presentation", ok=False)[0], 0)

    # ---- roll-forward
    def test_rollforward_recalculates_or_drafts(self):
        E = self.eng()
        py = write(self.t / "pyj.csv", ["journal_ref", "reason", "entity", "account", "amount", "note_category", "rule"], [
            ["PJ1", "Debtors shown as payables", "ACO", "1100", "-90000", "", "full_balance:1100"],
            ["PJ1", "Debtors shown as payables", "ACO", "bs.ap", "90000", "", ""],
            ["PJ2", "Something unknown", "ACO", "2000", "300", "", ""],
            ["PJ2", "Something unknown", "ACO", "bs.ar", "-300", "", ""]])
        res = comp("journal", E, "rollforward", "--file", py, who="agent:py-roll")[1]
        reg = self.register(E)
        self.assertEqual([float(l["amount"]) for l in reg["PJ-01"]["lines"]], [-120_000, 120_000])  # this year's balance
        self.assertEqual(reg["PJ-01"]["status"], "proposed")
        self.assertEqual(reg["PJ-02"]["status"], "draft")
        self.assertIn("draft", res[1]["rolled"])
        self.assertNotEqual(comp("journal", E, "approve", "--id", "PJ-02", who="Sam Reviewer", ok=False)[0], 0)
        comp("journal", E, "amend", "--id", "PJ-02", "--line", "ACO:2000:400", "--line", "ACO:bs.ar:-400", who="agent:py-roll")
        self.assertEqual(self.register(E)["PJ-02"]["status"], "proposed")

    # ---- presentation suggestions
    def test_presentation_suggest_from_atb_and_tb(self):
        E = self.eng(tb=False)
        accts = [("1000", "ANZ cheque account", 50_000), ("1010", "BNZ overdraft account", -5_000),
                 ("1100", "Trade debtors", 120_000), ("2000", "Trade creditors", -35_000), ("3000", "Share capital", -10_000),
                 ("3100", "Retained earnings", -70_000), ("4000", "Sales", -500_000), ("5000", "Cost of sales", 300_000),
                 ("6100", "Wages and salaries", 150_000)]
        comp("intake", E, tb_file(self.t / "tb.csv", accts), "--family", "Aco TB", "--type", "tb", "--entity", "ACO")
        comp("map-set", E, "1010", "bs.cash")
        comp("intake", E, write(self.t / "atb.csv", ATB, [["Kauri Ltd", 121_200, 0, 0, 0], ["Rimu Ltd", -1_200, 0, 0, 0]]),
             "--family", "Debtors ATB", "--type", "schedule", "--schedule-type", "debtors_atb", "--entity", "ACO")
        got = {s["code"]: s for s in comp("presentation-suggest", E)[1]["suggestions"]}
        self.assertEqual(got["ar_credits"]["amount"], 1_200)
        self.assertEqual(got["bank_overdrawn"]["amount"], 5_000)
        comp("presentation-suggest", E, "--propose", who="agent:py-roll")
        again = comp("presentation-suggest", E, "--propose", who="agent:py-roll")[1]["suggestions"]
        self.assertEqual({s["action"] for s in again}, {"unchanged"})
        for jid in ("PJ-01", "PJ-02"):
            comp("journal", E, "approve", "--id", jid, who="Sam Reviewer")
        comp("run", E)
        f = self.figs(E, "v1")
        # since 0.3.4 an overdraft has its own line (bs.overdraft), netted into cash in the cash flow
        self.assertEqual((f["bs.cash"], f["bs.overdraft"], f["bs.ar"], f["bs.ap"]), (50_000, 5_000, 121_200, 36_200))
        self.assertEqual(self.checks(E, "v1")["bs.balances"]["status"], "pass")

    # ---- figure placeholders and typed numbers
    def test_figure_placeholders_and_typed_numbers(self):
        E = self.eng()
        (E / "05_template/notes/revenue.html").write_text(
            "<p>Revenue of {fig:pl.revenue} was earned. Last year {fig:pl.revenue:py}. Cost {fig:pl.cos:signed}.</p>"
            "<p>Wages were $150,000.</p><p>{fig:pl.nothing}</p>", encoding="utf-8")
        comp("run", E)
        doc = next((E / "04_outputs").glob("v1*/statements.html")).read_text(encoding="utf-8")
        self.assertIn('data-fig="pl.revenue" data-period="cy">$500,000</span>', doc)
        self.assertIn(">nil</span>", doc)
        self.assertIn(">($300,000)</span>", doc)
        c = self.checks(E, "v1")
        self.assertEqual(c["proof.typed_numbers"]["status"], "fail")
        self.assertIn("$150,000", c["proof.typed_numbers"]["detail"])
        self.assertNotIn("$500,000", c["proof.typed_numbers"]["detail"])
        self.assertIn("missing figure pl.nothing", c["proof.placeholders"]["detail"])

    # ---- pro forma
    def test_pro_forma_tb_and_run_save_nothing(self):
        E = self.eng()
        self.journal(E, "ACO:6100:500", "ACO:2000:-500")
        plain = comp("tb", E)[1]["statement_lines"]
        pro = comp("tb", E, "--include-proposed")[1]["statement_lines"]
        self.assertEqual(pro["pl.employee"] - plain["pl.employee"], -500)
        r = comp("run", E, "--pro-forma")[1]
        self.assertEqual(r["statement_lines"]["bs.ap"], 40_500)
        self.assertFalse((E / "03_versions").exists() and any((E / "03_versions").iterdir()))

    # ---- tax workpaper
    def test_tax_workpaper_journal_and_check(self):
        E = self.eng()
        comp("map-set", E, "9000", "pl.tax"); comp("map-set", E, "2200", "bs.tax")
        for kind, item, amt in (("rate", "", "0.28"), ("expense_account", "9000", ""), ("payable_account", "2200", ""),
                                ("addback", "Entertainment 50%", "1000"), ("provisional", "Provisional tax paid", "5000")):
            comp("tax", E, "set", "--entity", "ACO", "--kind", kind, "--item", item, "--amount", amt)
        res = comp("tax", E, "compute", "--propose", who="agent:tax")[1]["entities"]["ACO"]
        self.assertEqual((res["pbt"], res["taxable"], res["current_tax"], res["terminal_tax"]), (50_000, 51_000, 14_280, 9_280))
        self.assertTrue(res["action"].startswith("raised AJE-01"))
        comp("journal", E, "approve", "--id", "AJE-01", who="Sam Reviewer")
        comp("run", E)
        self.assertEqual(self.checks(E, "v1")["tax.workpaper.ACO"]["status"], "pass")
        # another adjustment changes profit: the check fails until the tax journal is topped up
        self.journal(E, "ACO:6100:10000", "ACO:2000:-10000")
        comp("journal", E, "approve", "--id", "AJE-02", who="Sam Reviewer")
        comp("run", E)
        self.assertEqual(self.checks(E, "v2")["tax.workpaper.ACO"]["status"], "fail")
        res = comp("tax", E, "compute", "--propose", who="agent:tax")[1]["entities"]["ACO"]
        self.assertEqual(res["journal"], -2_800)
        comp("journal", E, "approve", "--id", "AJE-03", who="Sam Reviewer")
        comp("run", E)
        self.assertEqual(self.checks(E, "v3")["tax.workpaper.ACO"]["status"], "pass")
        self.assertTrue((E / "04_outputs/tax_workpaper.md").exists())

    # ---- 0.3.1: the run points the agent at the year-end steps it skipped
    def test_run_flags_missing_tax_workpaper_and_suggestions(self):
        E = self.eng()
        comp("map-set", E, "1000", "bs.cash")
        r = comp("run", E)[1]
        self.assertTrue(any("tax workpaper" in n for n in r["next_steps"]))
        self.assertTrue(any("year-end-adjustments" in n for n in r["next_steps"]))
        self.assertEqual(self.checks(E, "v1")["tax.workpaper"]["status"], "pending")

    # ---- evidence for narrative notes
    def test_doc_link_supports_a_narrative_note(self):
        E = self.eng()
        comp("run", E)
        self.assertEqual(self.checks(E, "v1")["note.contingent-liabilities.evidence"]["status"], "pending")
        ev = self.t / "email.txt"
        ev.write_text("No guarantees, claims or disputes at balance date. No capital commitments.")
        comp("intake", E, ev, "--family", "Directors nil confirmation", "--type", "evidence")
        comp("doc-link", E, "D002", "v1", "--schedule-type", "contingencies_confirmation|commitments_schedule")
        comp("run", E)
        c = self.checks(E, "v2")
        self.assertEqual(c["note.contingent-liabilities.evidence"]["status"], "pass")
        self.assertEqual(c["note.commitments.evidence"]["status"], "pass")
        self.assertNotEqual(comp("doc-link", E, "D001", "v1", "--schedule-type", "contingencies_confirmation", ok=False)[0], 0)

    # ---- TB headings from accounting exports
    def test_tb_headings_with_export_decorations(self):
        E = self.eng(tb=False)
        p = write(self.t / "xero.csv", ["Account Code", "Name (090)", "Debit - 31 Mar 2026", "Credit - 31 Mar 2026"],
                  [[c, n, b if b > 0 else "", -b if b < 0 else ""] for c, n, b in [("1000", "Bank", 100), ("4000", "Sales", -100)]])
        r = comp("intake", E, p, "--family", "Aco TB", "--type", "tb", "--entity", "ACO")[1]
        self.assertEqual((r["lines"], r["tb_total"]), (2, 0))
        p2 = write(self.t / "aud.csv", ["Code", "Account", "Balance AUD (Dr +/Cr -)"], [["1000", "Bank", "50"], ["4000", "Sales", "-50"]])
        r = comp("intake", E, p2, "--family", "Aco TB 2", "--type", "tb", "--entity", "ACO")[1]
        self.assertEqual(r["lines"], 2)


class HookV030(unittest.TestCase):
    """The approval hook after the 0.3.0 changes."""

    F = '"/x/Aco FY2026"'
    C = 'python3 "/p/engine/comp.py"'

    def test_raiser_steps_are_not_reviewer_decisions(self):
        self.assertFalse(asks(f'{self.C} --who agent:x journal {self.F} withdraw --id PJ-01 --reason "not needed, reject later"'))
        self.assertFalse(asks(f'{self.C} --who agent:x journal {self.F} amend --id PJ-01 --line A:bs.ar:5 --line A:bs.ap:-5'))
        self.assertTrue(asks(f'{self.C} --who "Sam" journal {self.F} reject --id PJ-01 --reason x'))

    def test_redirect_judged_by_destination(self):
        self.assertFalse(asks(f'cat {self.F}/02_records/tb_lines.csv | grep 1100 > {self.F}/04_outputs/workpapers/ar.csv'))
        self.assertFalse(asks(f'cd {self.F}/04_outputs/workpapers && cat > adjustments.csv <<EOF\na,b\nEOF'))
        self.assertFalse(asks(f'cp {self.F}/02_records/figures.csv /tmp/figures.csv'))
        self.assertTrue(asks(f'cd {self.F}/02_records && echo x >> adjustments.csv'))
        self.assertTrue(asks(f'echo x > {self.F}/02_records/notes.csv'))
        self.assertTrue(asks(f'cat new.csv > {self.F}/00_prior_year/py_figures.csv'))
        self.assertTrue(asks(f'cp /tmp/x.csv {self.F}/02_records/adjustments.csv'))


if __name__ == "__main__":
    unittest.main()
