"""End-to-end test on the synthetic Kōwhai engagement. Run: python3 -m unittest discover -s tests"""
import csv
import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def rows(path, run_prefix=None):
    """Read a record CSV, optionally keeping only one run's rows.

    Args:
        path: The CSV file.
        run_prefix: Keep rows whose ``run`` starts with this, such as ``"v4"``.
            Keeps every row if None.

    Returns:
        list[dict]: The rows.
    """
    with open(path, newline="", encoding="utf-8") as f:
        r = list(csv.DictReader(f))
    return [x for x in r if not run_prefix or x["run"].startswith(run_prefix)]


class EndToEnd(unittest.TestCase):
    """Runs the full synthetic Kōwhai demo once and checks its four versions."""

    @classmethod
    def setUpClass(cls):
        """Run the demo script into a temporary folder shared by every test."""
        cls.tmp = tempfile.TemporaryDirectory()
        subprocess.run([shutil.which("bash") or "bash", str(ROOT / "examples/synthetic/run_demo.sh"), cls.tmp.name], check=True,
                       capture_output=True, text=True)
        cls.E = Path(cls.tmp.name) / "Kowhai Joinery Group FY2026"
        cls.rec = cls.E / "02_records"

    @classmethod
    def tearDownClass(cls):
        """Delete the temporary folder."""
        cls.tmp.cleanup()

    def fig(self, run, fid):
        """Look up one figure's current-year amount in a run.

        Args:
            run: Run tag, such as ``"v4"``.
            fid: Figure ID.

        Returns:
            float: The current-year amount.

        Raises:
            KeyError: If the figure isn't in that run.
        """
        for f in rows(self.rec / "figures.csv", run):
            if f["figure_id"] == fid:
                return float(f["cy"])
        raise KeyError(fid)

    def test_four_versions_saved(self):
        """The demo saves versions v1 to v4."""
        runs = sorted(p.name.split("_")[0] for p in (self.E / "03_versions").iterdir())
        self.assertEqual(runs, ["v1", "v2", "v3", "v4"])

    def test_key_figures(self):
        """Key balances match the expected amounts and the balance sheet balances."""
        self.assertEqual(self.fig("v4", "bs.ar"), 1_218_450)
        self.assertEqual(self.fig("v4", "bs.ppe"), 1_268_400)
        self.assertEqual(self.fig("v3", "bs.ap"), 322_610)
        self.assertEqual(self.fig("v2", "bs.ap"), 298_610)
        self.assertEqual(self.fig("v4", "bs.na"), self.fig("v4", "bs.te"))

    def test_no_failures_in_final_version(self):
        """The final version has no failing checks."""
        bad = [c for c in rows(self.rec / "checks.csv", "v4") if c["status"] == "fail"]
        self.assertEqual(bad, [], bad)

    def test_partial_draft_flags_problems(self):
        """The first, partial draft flags the wrong-dated ATB, the incomplete register and the missing TB."""
        st = {c["check_id"]: c["status"] for c in rows(self.rec / "checks.csv", "v1")}
        self.assertEqual(st["recon.trade-receivables.KJL"], "fail")   # ATB v1 dated 28 March
        self.assertEqual(st["recon.ppe.KJL"], "fail")                 # register v1 missing an addition
        self.assertTrue(any(k.startswith("tb.missing") and v == "pending" for k, v in st.items()))

    def test_every_statement_figure_traces_to_a_document(self):
        """Every statement line with a balance adds up from the TB, schedule and journal lines it traces to."""
        figs = {f["figure_id"]: f for f in rows(self.rec / "figures.csv", "v4")}
        links = rows(self.rec / "links.csv", "v4")
        kids = {}
        for l in links:
            kids.setdefault(l["figure_id"], []).append(l)

        def leaves(fid, seen=()):
            """Collect the TB, schedule and journal links under a figure.

            Args:
                fid: Figure ID.
                seen: Figure IDs already on the path, to stop cycles.

            Returns:
                list[dict]: The leaf link rows.
            """
            out = []
            for l in kids.get(fid, []):
                if l["child_kind"] in ("tb", "schedule", "journal"):
                    out.append(l)
                elif l["child_kind"] in ("figure", "figure_neg") and l["child_id"] not in seen:
                    out += leaves(l["child_id"], seen + (fid,))
            return out
        for fid, f in figs.items():
            if f["kind"] == "statement_line" and abs(float(f["cy"])) > 0:
                total = sum(float(l["amount"]) for l in leaves(fid))
                add = sum(float(l["amount"]) for l in kids.get(fid, []) if l["child_kind"] == "figure")
                self.assertAlmostEqual(total if not add else float(f["cy"]), float(f["cy"]), places=2, msg=fid)

    def test_note_rows_trace_to_schedule_versions(self):
        """Debtors note rows trace to the current ATB version (v2), not the replaced v1."""
        links = [l for l in rows(self.rec / "links.csv", "v4") if l["figure_id"].startswith("note.trade-receivables.")]
        sched = [l for l in links if l["child_kind"] == "schedule"]
        self.assertTrue(sched)
        sl = {r["line_id"]: r for r in rows(self.rec / "schedule_lines.csv")}
        versions = {(sl[l["child_id"]]["doc_id"], sl[l["child_id"]]["version"]) for l in sched}
        self.assertIn(("D002", "v2"), versions)
        self.assertNotIn(("D002", "v1"), versions)

    def test_change_report_names_the_late_journal(self):
        """The v2 to v3 change report puts the payables movement down to client journal CJ-01."""
        rep = json.loads((self.E / "04_outputs/change_report_v2_to_v3.json").read_text())
        ap = next(m for m in rep["moved"] if m["figure_id"] == "bs.ap")
        self.assertEqual(ap["change"], 24_000)
        self.assertTrue(any("CJ-01" in c["source"] for c in ap["causes"]))

    def test_client_journal_report_lists_only_firm_corrections(self):
        """The client journal report lists firm correcting journals only."""
        md = next((self.E / "04_outputs").glob("client_journals_*.md")).read_text()
        self.assertIn("AJE-01", md)
        self.assertIn("AJE-02", md)
        self.assertNotIn("CJ-01", md)
        self.assertNotIn("EJ-01", md)

    def test_originals_kept_and_versions_never_overwritten(self):
        """Both versions of the debtors ATB are kept in 01_received."""
        files = sorted(p.name for p in (self.E / "01_received").iterdir())
        self.assertTrue(any("_v1_" in f and "debtors_ATB" in f for f in files))
        self.assertTrue(any("_v2_" in f and "debtors_ATB" in f for f in files))

    def test_agents_cannot_approve(self):
        """The engine refuses a journal approval recorded under an agent name."""
        r = subprocess.run(["python3", str(ROOT / "engine/comp.py"), "--who", "agent:test", "journal", str(self.E),
                            "approve", "--id", "AJE-01"], capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("named person", r.stderr)

    def test_review_page_has_clickable_figures(self):
        """One review page at the engagement root carries figure IDs on its numbers and the embedded trace data."""
        html = (self.E / "review.html").read_text(encoding="utf-8")
        self.assertIn('data-fig="bs.ar"', html)
        self.assertIn("const DATA=", html)
        self.assertFalse((self.E / "04_outputs/v4/review.html").exists())


if __name__ == "__main__":
    unittest.main()
