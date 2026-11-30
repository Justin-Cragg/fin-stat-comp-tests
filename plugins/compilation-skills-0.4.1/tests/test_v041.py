"""Tests for 0.4.1: approving and rejecting journals on the review page (exported with the review points and
loaded by `points import`), the hook's guard on decision files and its Python fallback, the Excel workpaper
written by every run, and the Word export of the statements.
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

from compkit.journals import lines_hash                        # noqa: E402
from compkit.review import payload                             # noqa: E402
from compkit.store import Engagement                           # noqa: E402

import test_redteam as _rt                                     # noqa: E402
import test_v032 as _v032                                      # noqa: E402
from test_redteam import comp                                  # noqa: E402


def rows(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def status(E):
    return {r["journal_id"]: r for r in rows(E / "02_records/adjustments.csv")}


class Demo(unittest.TestCase):
    """The synthetic Kōwhai demo, run once; mutating tests work on a copy."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        subprocess.run([shutil.which("bash") or "bash", str(ROOT / "examples/synthetic/run_demo.sh"), cls.tmp.name],
                       check=True, capture_output=True, text=True)
        cls.E = Path(cls.tmp.name) / "Kowhai Joinery Group FY2026"

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def copy(self):
        d = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, d, True)
        return Path(shutil.copytree(self.E, d / self.E.name))

    def raise_two(self, E):
        """Two proposed journals: one small, one above materiality (50,000)."""
        comp("journal", E, "add", "--type", "correcting", "--reason", "Accrue audit of stock count", "--evidence", "wp",
             "--line", "KJL:6100:1500", "--line", "KJL:2100:-1500", who="agent:year-end-adjustments")
        comp("journal", E, "add", "--type", "correcting", "--reason", "Reclassify large creditor", "--evidence", "wp",
             "--line", "KJL:6100:60000", "--line", "KJL:2100:-60000", who="agent:year-end-adjustments")
        js = [r for r in rows(E / "02_records/adjustments.csv") if r["status"] == "proposed"]
        return [j["journal_id"] for j in js]

    def export(self, E, decisions, reviewer="Sam Reviewer", name="review.json"):
        f = E.parent / name
        f.write_text(json.dumps({"format": "fs-review-points", "version": 2, "engagement": "Kōwhai Joinery Group",
                                 "reviewer": reviewer, "points": [], "replies": [], "clears": [],
                                 "journals": decisions}), encoding="utf-8")
        return f

    def dec(self, E, jid, kind="approve", by="Sam Reviewer", reason=""):
        return {"page_id": f"{jid}-{kind}-{by}", "journal_id": jid, "decision": kind, "reason": reason, "by": by,
                "lines_hash": lines_hash(Engagement(E), jid), "on": "2026-11-30"}

    # ---- journal decisions from the review page
    def test_page_carries_what_the_reviewer_needs_to_decide(self):
        E = self.copy()
        small, big = self.raise_two(E)
        comp("review", E)
        data, _ = payload(Engagement(E))
        self.assertEqual(data["journals"][small]["page_hash"], lines_hash(Engagement(E), small))
        self.assertEqual(data["journals"][big]["status"], "proposed")
        page = (E / "review.html").read_text(encoding="utf-8")
        self.assertIn("data-approve", page)       # the buttons are in the page script
        self.assertIn("journals:local.decisions", page)

    def test_approve_and_reject_from_the_file(self):
        E = self.copy()
        small, big = self.raise_two(E)
        f = self.export(E, [self.dec(E, small), self.dec(E, big, "reject", reason="Not a creditor, query client")])
        res = comp("points", E, "import", "--file", f)[1]["result"]
        self.assertEqual(res["approved"], [f"{small} approved"])
        self.assertEqual(res["rejected"], [big])
        self.assertEqual(res["problems"], [])
        st = status(E)
        self.assertEqual((st[small]["status"], st[small]["approved_by"]), ("approved", "Sam Reviewer"))
        self.assertEqual(st[big]["status"], "rejected")
        self.assertIn("Not a creditor", st[big]["reason"])
        log = (E / "log.csv").read_text(encoding="utf-8")
        self.assertIn("sha256", log)
        self.assertIn("1 journal approvals, 1 rejections", log)
        # importing the same file again changes nothing
        res = comp("points", E, "import", "--file", f)[1]["result"]
        self.assertEqual((res["approved"], res["rejected"], res["problems"]), ([], [], []))

    def test_above_materiality_needs_two_people(self):
        E = self.copy()
        _, big = self.raise_two(E)
        comp("points", E, "import", "--file", self.export(E, [self.dec(E, big)]))
        self.assertEqual(status(E)[big]["status"], "awaiting second approval")
        res = comp("points", E, "import", "--file", self.export(E, [self.dec(E, big, by="sam reviewer")], name="again.json"))
        self.assertEqual(status(E)[big]["status"], "awaiting second approval")     # same person: skipped
        self.assertEqual(res[1]["result"]["approved"], [])
        comp("points", E, "import", "--file", self.export(E, [self.dec(E, big, by="Pat Partner")], reviewer="Pat Partner",
                                                          name="second.json"))
        st = status(E)[big]
        self.assertEqual((st["status"], st["second_approver"]), ("approved", "Pat Partner"))

    def test_changed_lines_are_not_approved(self):
        E = self.copy()
        small, _ = self.raise_two(E)
        d = self.dec(E, small)
        comp("journal", E, "amend", "--id", small, "--line", "KJL:6100:15000", "--line", "KJL:2100:-15000",
             who="agent:year-end-adjustments")
        res = comp("points", E, "import", "--file", self.export(E, [d]))[1]["result"]
        self.assertEqual(res["approved"], [])
        self.assertIn("lines changed", res["problems"][0])
        self.assertEqual(status(E)[small]["status"], "proposed")

    def test_engine_rules_still_apply(self):
        E = self.copy()
        comp("journal", E, "add", "--type", "correcting", "--reason", "Sam's own journal", "--evidence", "wp",
             "--line", "KJL:6100:100", "--line", "KJL:2100:-100", who="Sam Reviewer")
        jid = [r for r in rows(E / "02_records/adjustments.csv") if r["status"] == "proposed"][0]["journal_id"]
        res = comp("points", E, "import", "--file", self.export(E, [self.dec(E, jid)]))[1]["result"]
        self.assertIn("raised a journal can't approve", res["problems"][0])
        # an agent name or no name is refused outright
        code, _, err = comp("points", E, "import", "--file", self.export(E, [self.dec(E, jid, by="agent:review")],
                                                                         reviewer="", name="agent.json"), ok=False)
        self.assertNotEqual(code, 0)
        self.assertIn("named", err)
        self.assertEqual(status(E)[jid]["status"], "proposed")

    def test_old_points_files_still_load(self):
        E = self.copy()
        f = E.parent / "v1.json"
        f.write_text(json.dumps({"format": "fs-review-points", "version": 1, "engagement": "Kōwhai Joinery Group",
                                 "reviewer": "Sam Reviewer",
                                 "points": [{"page_id": "p1", "anchor_kind": "general", "text": "Check the lease"}]}),
                     encoding="utf-8")
        res = comp("points", E, "import", "--file", f)[1]["result"]
        self.assertEqual((len(res["added"]), res["approved"]), (1, []))

    # ---- workpaper
    def test_every_run_writes_the_workpaper(self):
        for v in ("v1", "v2", "v3", "v4"):
            self.assertTrue((self.E / "04_outputs" / v / f"workpaper_{v}.xlsx").exists())
        self.assertTrue((self.E / "workpaper.xlsx").exists())
        from openpyxl import load_workbook
        wb = load_workbook(self.E / "workpaper.xlsx")
        self.assertEqual(wb.sheetnames, ["Cover", "TB", "Journals", "Consolidation", "Lead", "Checks"])
        self.assertTrue(all(ws.protection.sheet for ws in wb.worksheets))
        self.assertTrue(str(wb["Lead"]["D2"].value).startswith("=-SUMIFS("))      # live formulas, not values
        self.assertIn("v4", wb["Cover"]["A2"].value)

    def test_workpaper_ties_when_recalculated(self):
        ties = recalc(self.E / "workpaper.xlsx", self)
        self.assertTrue(ties)
        self.assertEqual({v for _, v in ties}, {"ties"}, ties)

    # ---- Word export
    def test_word_export_holds_the_version(self):
        E = self.copy()
        res = comp("export", E, "--docx")[1]
        self.assertTrue(res["file"].endswith("Kōwhai_Joinery_Group_financial_statements_v4.docx"))
        self.assertGreater(res["numbers_checked"], 150)
        from docx import Document
        from compkit.export import html_text, numbers
        d = Document(res["file"])
        self.assertIn("version v4", d.sections[0].footer.paragraphs[0].text)
        self.assertIn(res["source_sha256"], d.core_properties.comments)
        text = "\n".join(p.text for p in d.paragraphs)
        self.assertIn("Statement of Financial Position", text)
        cells = [c.text for t in d.tables for r in t.rows for c in r.cells]
        self.assertIn("3,412,900", cells)
        doc = (E / "03_versions" / Engagement(E).runs()[-1] / "doc.html").read_text(encoding="utf-8")
        self.assertEqual(len(numbers(html_text(doc))), res["numbers_checked"])
        # an earlier version, and a version that doesn't exist
        self.assertIn("v2", comp("export", E, "--docx", "--version", "v2")[1]["file"])
        self.assertNotEqual(comp("export", E, "--docx", "--version", "v9", ok=False)[0], 0)

    def test_word_export_uses_the_firm_template(self):
        E = self.copy()
        from docx import Document
        from docx.shared import Cm
        t = Document()
        t.sections[0].left_margin = Cm(3.3)
        t.add_paragraph("placeholder body")
        t.save(E / "05_template/word_template.docx")
        res = comp("export", E, "--docx")[1]
        self.assertTrue(res["template"])
        d = Document(res["file"])
        self.assertAlmostEqual(d.sections[0].left_margin.cm, 3.3, places=1)
        self.assertNotIn("placeholder body", "\n".join(p.text for p in d.paragraphs))


def recalc(path, case):
    """Recalculate a workbook in LibreOffice and return the Cover sheet's ties as (name, result)."""
    soffice = shutil.which("soffice") or shutil.which("libreoffice")
    if not soffice:
        case.skipTest("LibreOffice is not installed, so the formulas can't be recalculated here")
    from openpyxl import load_workbook
    out = Path(tempfile.mkdtemp())
    case.addCleanup(shutil.rmtree, out, True)
    subprocess.run([soffice, "--headless", f"-env:UserInstallation=file://{out}/profile", "--convert-to",
                    "xlsx:Calc MS Excel 2007 XML", "--outdir", str(out), str(path)], check=True, capture_output=True,
                   timeout=180)
    ws = load_workbook(out / path.name, data_only=True)["Cover"]
    rows = list(ws.iter_rows(values_only=True))
    start = next(i for i, r in enumerate(rows) if r[0] == "Ties (formulas)")
    return [(r[0], r[1]) for r in rows[start + 1:] if r[0] and r[1] in ("ties", "CHECK")]


class Group(unittest.TestCase):
    """A group with a foreign subsidiary and a partly owned subsidiary (from the 0.3.2 tests)."""
    setUp, tearDown = _rt.RedTeam.setUp, _rt.RedTeam.tearDown
    group = _v032.V032.group

    def test_translated_group_workpaper_ties(self):
        E = self.group()
        comp("fx", E, "set", "--entity", "AUS", "--closing", 1.10, "--average", 1.05,
             "--historical", "3000=1.2", "--amount", "3100=-380", "--source", "RBNZ rates")
        comp("nci", E, "--propose", who="agent:consolidation")
        comp("journal", E, "add", "--type", "elimination", "--reason", "Opening NCI", "--evidence", "FY2025 workpapers",
             "--line", "SUB:3100:350", "--line", "SUB:bs.nci:-350", who="agent:consolidation")
        for j in ("EJ-01", "EJ-02"):
            comp("journal", E, "approve", "--id", j, who="Sam Reviewer")
        comp("journal", E, "add", "--type", "correcting", "--reason", "Waiting", "--evidence", "wp",
             "--line", "PAR:1000:10", "--line", "PAR:3000:-10", who="agent:yea")
        res = comp("run", E)[1]
        self.assertTrue(Path(res["workpaper"]).exists())
        self.assertTrue(any("wait for a reviewer" in s for s in res["next_steps"]))
        from openpyxl import load_workbook
        tb = {(r[0], r[1]): r for r in load_workbook(E / "workpaper.xlsx")["TB"].iter_rows(min_row=2, values_only=True)}
        self.assertEqual(tb[("AUS", "3100")][8], "fixed amount")
        self.assertEqual(tb[("AUS", "4000")][8], 1.05)
        self.assertEqual(tb[("AUS", "FCTR")][8], "translation difference")
        self.assertEqual(tb[("PAR", "1000")][12], 10)                 # proposed, shown apart
        ties = recalc(E / "workpaper.xlsx", self)
        self.assertEqual({v for _, v in ties}, {"ties"}, ties)
        self.assertIn("Consolidation agrees to the lead schedules", dict(ties))


class Hook(unittest.TestCase):
    """The guard runs through guard.sh, which finds Python, and asks before an agent writes a review export."""

    def run_hook(self, event, env=None):
        import os
        cmd = json.loads((ROOT / "hooks/hooks.json").read_text())["hooks"]["PreToolUse"][0]["hooks"][0]["command"]
        e = {**os.environ, "CLAUDE_PLUGIN_ROOT": str(ROOT), **(env or {})}
        r = subprocess.run(["bash", "-c", cmd], input=json.dumps(event), capture_output=True, text=True, env=e)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout

    def test_guard_runs_through_the_wrapper(self):
        self.assertIn('"ask"', self.run_hook({"tool_name": "Bash", "tool_input": {
            "command": 'python3 engine/comp.py --who Sam journal X approve --id AJE-01'}}))
        self.assertEqual(self.run_hook({"tool_name": "Bash", "tool_input": {"command": "ls"}}), "")

    def test_without_python_it_asks_for_engine_steps_only(self):
        bindir = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, bindir, True)
        for t in ("cat", "dirname", "grep"):
            (bindir / t).symlink_to(shutil.which(t))
        env = {"PATH": str(bindir)}
        bash = shutil.which("bash")
        cmd = json.loads((ROOT / "hooks/hooks.json").read_text())["hooks"]["PreToolUse"][0]["hooks"][0]["command"]
        def run(ev):
            r = subprocess.run([bash, "-c", cmd.replace("bash ", bash + " ", 1)], input=json.dumps(ev), capture_output=True, text=True,
                               env={**env, "CLAUDE_PLUGIN_ROOT": str(ROOT)})
            return r.stdout
        self.assertIn("could not find Python", run({"tool_name": "Bash", "tool_input": {
            "command": 'python3 engine/comp.py --who Sam journal X approve --id AJE-01'}}))
        self.assertEqual(run({"tool_name": "Bash", "tool_input": {"command": "ls"}}), "")

    def test_agent_writing_a_review_export_is_asked(self):
        from approval_guard import decide
        body = json.dumps({"format": "fs-review-points", "journals": [{"journal_id": "AJE-01", "decision": "approve"}]})
        self.assertEqual(decide("Write", {"file_path": "/tmp/review.json", "content": body})[0], "ask")
        self.assertEqual(decide("Bash", {"command": f"echo '{body}' > /tmp/review.json"})[0], "ask")
        self.assertEqual(decide("Bash", {"command": 'python3 engine/comp.py --who Sam points E import --file r.json'})[0],
                         "ask")
        self.assertIsNone(decide("Write", {"file_path": "/tmp/notes.md", "content": "approve AJE-01"}))


if __name__ == "__main__":
    unittest.main()
