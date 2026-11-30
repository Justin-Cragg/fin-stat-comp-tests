"""Tests for the 0.4.0 review page: one page at the engagement root, panels narrowed to the selected figure or
note, note references that tie through to the note (and the PPE movement table that lets depreciation tie),
comparison with any earlier version including wording and notes, and review points raised on the page.
Run: python3 -m unittest discover -s tests"""
import csv
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
sys.path.insert(0, str(ROOT / "hooks"))

from compkit import textdiff                                  # noqa: E402
from compkit.render import note_tie_checks                     # noqa: E402
from compkit.review import infer_refs, payload                 # noqa: E402
from compkit.store import Engagement                           # noqa: E402
from compkit.versions import verify_versions                   # noqa: E402

from test_redteam import comp                                  # noqa: E402


def rows(path, run_prefix=None):
    with open(path, newline="", encoding="utf-8") as f:
        r = list(csv.DictReader(f))
    return [x for x in r if not run_prefix or x["run"].startswith(run_prefix)]


class Demo(unittest.TestCase):
    """The synthetic Kōwhai demo, run once; mutating tests work on a copy."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        subprocess.run([shutil.which("bash") or "bash", str(ROOT / "examples/synthetic/run_demo.sh"), cls.tmp.name],
                       check=True, capture_output=True, text=True)
        cls.E = Path(cls.tmp.name) / "Kowhai Joinery Group FY2026"
        cls.data, cls.doc = payload(Engagement(cls.E))

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def copy(self):
        d = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, d, True)
        return Path(shutil.copytree(self.E, d / self.E.name))

    # ---- one page at the root
    def test_one_review_page_at_the_root(self):
        page = (self.E / "review.html").read_text(encoding="utf-8")
        self.assertIn("const DATA=", page)
        for ph in ("__DATA__", "__JS__", "__CSS__", "__DOC__"):
            self.assertNotIn(ph, page)
        self.assertTrue(page.startswith("<!doctype html>"))
        for v in ("v1", "v2", "v3", "v4"):
            self.assertFalse((self.E / "04_outputs" / v / "review.html").exists())
            self.assertTrue((self.E / "04_outputs" / v / "statements.html").exists())
        for r in Engagement(self.E).runs():
            self.assertTrue((self.E / "03_versions" / r / "doc.html").exists())
        self.assertEqual(set(verify_versions(Engagement(self.E)).values()), {"ok"})
        self.assertIsNone(self.data["start"])     # opens on the whole engagement

    def test_every_block_is_marked_for_the_page(self):
        self.assertIn('data-block="note-ppe:title:0"', self.doc)
        self.assertIn('data-block="st-pl:row:pl.depreciation"', self.doc)

    # ---- panels narrowed to the selection
    def test_depreciation_scope(self):
        s = self.data["scope"]["fig:pl.depreciation"]
        ids = {self.data["checks"][i]["check_id"] for i in s["checks"]}
        self.assertIn("ref.pl.depreciation.ties", ids)
        self.assertIn("note.ppe.ties", ids)
        self.assertFalse(any(i.startswith(("recon.cash", "recon.trade-receivables", "tb.balances")) for i in ids))
        self.assertLess(len(ids), len(self.data["checks"]) / 3)
        tbs = {d for d, v in self.data["docs"].items() if v["doc_type"] == "tb" and v["current"]}
        self.assertTrue({"D001", "D006"} <= set(s["docs"]), s["docs"])      # the two TBs depreciation comes from
        self.assertIn("ppe", s["notes"])
        self.assertIn("note.ppe.mv.depreciation", s["figs"])
        self.assertNotIn("pl.np", s["figs"])                                 # not the totals above it
        self.assertTrue(tbs)

    def test_journal_scope_reaches_proposed_and_posted_journals(self):
        s = self.data["scope"]["note:ppe"]
        self.assertIn("AJE-01", s["journals"])     # PY depreciation adjustment posted to accumulated depreciation
        cash = self.data["scope"]["fig:bs.cash"]
        self.assertNotIn("AJE-01", cash["journals"])

    def test_totals_scope_contains_their_parts(self):
        s = self.data["scope"]["fig:bs.na"]
        self.assertIn("bs.ppe", s["figs"])
        self.assertIn("ppe", s["notes"])

    # ---- note references tie through
    def test_depreciation_ties_to_the_ppe_movement(self):
        ties = {t["kind"]: t for t in self.data["ties"]["ppe"]}
        self.assertEqual(ties["group"]["target"], "note.ppe.total")
        self.assertEqual(round(ties["group"]["cy"]), round(ties["group"]["target_cy"]))
        self.assertEqual(ties["line"]["lines"], ["pl.depreciation"])
        self.assertEqual(ties["line"]["target"], "note.ppe.mv.depreciation")
        self.assertEqual(ties["line"]["check"]["status"], "pass")
        self.assertEqual(self.data["line_note"]["pl.depreciation"], "ppe")
        self.assertIn("note_tie", {l["child_kind"] for l in self.data["links"]["pl.depreciation"]})

    def test_movement_table(self):
        f = {k: v["cy"] for k, v in self.data["figures"].items() if k.startswith("note.ppe.mv.")}
        self.assertAlmostEqual(f["note.ppe.mv.opening"] + f["note.ppe.mv.additions"] + f["note.ppe.mv.depreciation"],
                               f["note.ppe.mv.closing"], 2)
        self.assertAlmostEqual(f["note.ppe.mv.closing"], self.data["figures"]["note.ppe.total"]["cy"], 2)
        self.assertAlmostEqual(f["note.ppe.mv.depreciation"], self.data["figures"]["pl.depreciation"]["cy"], 2)
        c = next(c for c in self.data["checks"] if c["check_id"] == "note.ppe.movement.additions")
        self.assertEqual(c["status"], "pending")          # the register gives closing NBV only, so additions are derived
        self.assertIn("derived", c["detail"])
        self.assertIn('<table class="movement">', self.doc)

    # ---- compare with any earlier version
    def test_compare_with_every_earlier_version(self):
        self.assertEqual(set(self.data["compare"]), {"v1", "v2", "v3"})
        self.assertEqual(self.data["base"], "v3")
        c3 = self.data["compare"]["v3"]
        self.assertTrue(c3["text_available"])
        self.assertTrue(c3["moved"])
        self.assertEqual(c3["text"], [])        # figures moved, wording didn't: no wording changes reported
        self.assertIn("pl.depreciation", c3["base_cy"])
        md = (self.E / "04_outputs/change_report_v3_to_v4.md").read_text(encoding="utf-8")
        self.assertIn("## Wording and notes", md)

    def test_wording_change_is_reported(self):
        E = self.copy()
        p = E / "05_template/notes/ppe.html"
        p.write_text(p.read_text(encoding="utf-8").replace("</p>", " Depreciation is on the diminishing value basis.</p>", 1),
                     encoding="utf-8")
        comp("run", E, "--label", "wording")
        d, _ = payload(Engagement(E))
        t = [x for x in d["compare"]["v4"]["text"] if x["sec"] == "note-ppe"]
        self.assertEqual(len(t), 1, t)
        self.assertEqual(t[0]["kind"], "changed")
        self.assertIn("diminishing value basis", " ".join(x[1] for x in t[0]["diff"] if x[0] == "+"))
        self.assertEqual(d["compare"]["v4"]["moved"], [])
        md = (E / "04_outputs/change_report_v4_to_v5.md").read_text(encoding="utf-8")
        self.assertIn("diminishing value", md)

    def test_versions_without_saved_statements(self):
        E = self.copy()
        e = Engagement(E)
        first = e.runs()[0]
        (E / "03_versions" / first / "doc.html").unlink()        # an older version: falls back to its statements.html
        d, _ = payload(e)
        self.assertTrue(d["compare"]["v1"]["text_available"])
        (E / "04_outputs/v1/statements.html").unlink()
        d, _ = payload(e)
        self.assertFalse(d["compare"]["v1"]["text_available"])
        self.assertTrue(d["compare"]["v1"]["moved"])              # figures still compare

    # ---- review points
    def export(self, E, points=(), replies=(), clears=(), reviewer="Sam Reviewer"):
        f = E.parent / "points.json"
        f.write_text(json.dumps({"format": "fs-review-points", "version": 1, "engagement": "Kōwhai Joinery Group",
                                 "reviewer": reviewer, "points": list(points), "replies": list(replies),
                                 "clears": list(clears)}), encoding="utf-8")
        return f

    def test_review_points_round_trip(self):
        E = self.copy()
        f = self.export(E, points=[
            {"page_id": "p1", "anchor_kind": "fig", "anchor_id": "pl.depreciation", "anchor_label": "Depreciation",
             "period": "cy", "anchor_value": -195000, "text": "Why did depreciation go up?", "raised_by": "Sam Reviewer"},
            {"page_id": "p2", "anchor_kind": "block", "anchor_id": "note-ppe:p:0", "text": "Policy wording?"},
            {"page_id": "p3", "anchor_kind": "general", "anchor_id": "", "text": "Directors' resolution?"}])
        res = comp("points", E, "import", "--file", f)[1]["result"]
        self.assertEqual(res["added"], ["RP001", "RP002", "RP003"])
        self.assertEqual(comp("points", E, "import", "--file", f)[1]["result"]["skipped"], 3)   # same file twice
        pts = {p["point_id"]: p for p in rows(E / "02_records/review_points.csv")}
        self.assertEqual(pts["RP001"]["section"], "pl")
        self.assertEqual(pts["RP002"]["section"], "note.ppe")
        self.assertEqual(pts["RP003"]["section"], "")
        # an agent answers, but can't clear; sign-off waits for the reviewer
        comp("points", E, "respond", "--id", "RP001", "--text", "Plant additions in the year.", "--ref", "D003",
             who="agent:review-points")
        self.assertNotEqual(comp("points", E, "clear", "--id", "RP001", who="agent:review-points", ok=False)[0], 0)
        code, _, err = comp("signoff", E, "pl", who="Sam Reviewer", ok=False)
        self.assertNotEqual(code, 0)
        self.assertIn("RP001", err)
        # the reviewer replies on the page: the answered point opens again
        f2 = self.export(E, replies=[{"page_id": "r1", "point": "RP001", "text": "Which additions?"}])
        comp("points", E, "import", "--file", f2)
        self.assertEqual({p["point_id"]: p["status"] for p in rows(E / "02_records/review_points.csv")}["RP001"], "open")
        f3 = self.export(E, clears=[{"point_id": "RP001"}])
        comp("points", E, "import", "--file", f3)
        comp("signoff", E, "pl", who="Sam Reviewer")
        # the page shows the register, and a new run carries the open points as a check
        d, _ = payload(Engagement(E))
        self.assertEqual(len(d["points"]), 3)
        self.assertEqual([r["point_id"] for r in d["replies"]], ["RP001", "RP001"])
        comp("run", E, "--label", "points")
        c = next(c for c in rows(E / "02_records/checks.csv", "v5") if c["check_id"] == "review.points")
        self.assertEqual(c["status"], "pending")
        self.assertIn("RP002", c["detail"])
        self.assertNotIn("RP001", c["detail"])

    def test_points_need_a_named_reviewer(self):
        E = self.copy()
        f = self.export(E, points=[{"page_id": "x", "anchor_kind": "general", "text": "?"}], reviewer="")
        code, _, err = comp("points", E, "import", "--file", f, ok=False)
        self.assertNotEqual(code, 0)
        self.assertIn("named person", err)
        bad = E.parent / "bad.json"
        bad.write_text("{}", encoding="utf-8")
        self.assertNotEqual(comp("points", E, "import", "--file", bad, ok=False)[0], 0)

    def test_review_command_rebuilds_the_page(self):
        E = self.copy()
        (E / "review.html").unlink()
        out = comp("review", E)[1]
        self.assertTrue(Path(out["review_page"]).exists())


class Pure(unittest.TestCase):
    """Parts that need no engagement."""

    def test_note_tie_checks(self):
        lines = [{"id": "pl.depreciation", "note": "ppe", "cf_asset": "bs.ppe", "statement": "pl"},
                 {"id": "bs.ppe", "note": "ppe", "statement": "bs"}]
        notes = [{"note_id": "ppe", "statement_line": "bs.ppe", "title": "PPE"}]
        vis = lambda f: True

        def run(figs, doc=""):
            links = []
            return note_tie_checks("v1", doc, lines, figs, links, notes, {"ppe": 5}, vis), links
        base = {"pl.depreciation": {"cy": -90.0, "label": "Depreciation"}, "bs.ppe": {"cy": 1000.0, "label": "PPE"}}
        out, links = run({**base, "note.ppe.mv.depreciation": {"cy": -100.0, "label": "Depreciation"}})
        self.assertEqual([c["status"] for c in out], ["fail"])        # only the line outside the note's group
        self.assertEqual(links[0]["child_kind"], "note_tie")
        out, _ = run({**base, "note.ppe.mv.depreciation": {"cy": -90.0, "label": "Depreciation"}})
        self.assertEqual(out[0]["status"], "pass")
        out, _ = run(base)
        self.assertEqual(out[0]["status"], "pending")
        doc = '<div class="note" id="note-ppe" data-note="ppe"><p>Depreciation of <span class="fig" data-fig="pl.depreciation">$90</span></p></div></section>'
        self.assertEqual(run(base, doc)[0][0]["status"], "pass")

    def test_cut_and_compare(self):
        a = ('<article class="fs"><section class="page statement" id="st-pl"><h2>Statement</h2><table><tbody>'
             '<tr><td>Revenue</td><td class="noteref" data-note-ref="2">2</td><td class="n" data-fig="pl.revenue" data-period="cy">10</td></tr>'
             '</tbody></table></section><section class="page notes" id="notes"><h2>Notes</h2>'
             '<div class="note" id="note-revenue" data-note="revenue"><h3>2. Revenue</h3><p>Revenue is <span class="fig" data-fig="pl.revenue" data-period="cy">$10</span> from sales.</p></div>'
             '</section></article>')
        b = (a.replace("$10", "$12").replace(">10<", ">12<")
             .replace('<div class="note" id="note-revenue"', '<div class="note" id="note-cash" data-note="cash"><h3>2. Cash</h3><p>Cash at bank.</p></div><div class="note" id="note-revenue"')
             .replace("<h3>2. Revenue", "<h3>3. Revenue").replace('data-note-ref="2">2', 'data-note-ref="3">3')
             .replace(" from sales.", " from sales of joinery."))
        ca, cb = textdiff.cut(a), textdiff.cut(b)
        self.assertEqual([n["nid"] for n in cb["notes"]], ["cash", "revenue"])
        blk = next(x for x in ca["blocks"] if x["sec"] == "note-revenue" and x["kind"] == "p")
        self.assertEqual(blk["text"], "Revenue is {fig:pl.revenue} from sales.")
        self.assertIn('data-block="note-revenue:p:0"', ca["html"])
        r = textdiff.compare(ca, cb)
        self.assertEqual([n["nid"] for n in r["structure"]["notes_added"]], ["cash"])
        self.assertEqual(r["structure"]["notes_renumbered"][0]["new"], "3")
        self.assertEqual(r["structure"]["note_refs_changed"][0]["fig"], "pl.revenue")
        kinds = {(x["sec"], x["kind"]) for x in r["text"]}
        self.assertEqual(kinds, {("note-cash", "section_added"), ("note-revenue", "changed")})
        ch = next(x for x in r["text"] if x["kind"] == "changed")
        self.assertEqual("".join(x[1] for x in ch["diff"] if x[0] == "+").strip(), "of joinery")
        self.assertFalse(textdiff.compare(None, cb)["available"])

    def test_infer_refs(self):
        self.assertIn("note:ppe", infer_refs({"check_id": "recon.ppe.KJL", "figure_id": "bs.ppe"}))
        self.assertIn("fig:bs.ppe", infer_refs({"check_id": "recon.ppe.KJL", "figure_id": "bs.ppe"}))
        self.assertIn("note:ppe", infer_refs({"check_id": "py.note.ppe", "figure_id": ""}))
        self.assertIn("fig:pl.depreciation", infer_refs({"check_id": "ref.pl.depreciation.ties"}))
        self.assertIn("journal:AJE-02", infer_refs({"check_id": "journal.balances.AJE-02"}))
        self.assertEqual(infer_refs({"check_id": "recon.unused.debtors_atb"}), [])
        self.assertIn("note:contingencies", infer_refs({"check_id": "note.contingencies.evidence", "figure_id": "note.contingencies"}))

    def test_hook_asks_for_point_decisions(self):
        from approval_guard import decide
        self.assertEqual(decide("Bash", {"command": 'python3 engine/comp.py --who "Sam R" points E clear --id RP1'})[0], "ask")
        self.assertEqual(decide("Bash", {"command": "python3 engine/comp.py points E import --file f.json"})[0], "ask")
        self.assertIsNone(decide("Bash", {"command": 'python3 engine/comp.py points E respond --id RP1 --text "clear it"'}))
        self.assertEqual(decide("Bash", {"command": "echo x >> E/02_records/review_points.csv"})[0], "ask")


if __name__ == "__main__":
    unittest.main()
