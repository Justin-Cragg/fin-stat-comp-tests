"""The approval hook (hooks/approval_guard.py): reviewer decisions and hand edits to records must ask the person."""
import json
import subprocess
import sys
import unittest
from pathlib import Path

G = Path(__file__).resolve().parents[1] / "hooks" / "approval_guard.py"
C = 'python3 "/p/engine/comp.py"'
F = '"/x/Aco FY2026"'
cases = [  # (expect ask?, tool, input)
 (True,  "Bash", f'{C} --who "Sam Reviewer" journal {F} approve --id AJE-01'),
 (True,  "Bash", f'{C} journal --id AJE-01 {F} approve --who Sam'),
 (True,  "Bash", f'cd /p && {C} --who "Sam" journal {F} reject --id AJE-01 --reason x'),
 (True,  "Bash", f'{C} --who "Sam Reviewer" signoff {F} bs'),
 (True,  "Bash", f'{C} --who "Sam Reviewer" explain {F} recon.x.ACO "timing"'),
 (True,  "Bash", f'COMP={C}; $COMP --who Sam journal {F} approve --id AJE-01'),
 (True,  "Bash", 'python3 -m compkit.cli --who Sam journal X approve --id AJE-01'),
 (True,  "Bash", f'{C} status {F} && {C} --who Sam journal {F} approve --id AJE-02'),
 (True,  "Bash", 'cd /p/engine && python3 -c "from compkit import journals as J; from compkit.store import Engagement; J.approve(Engagement(\'X\'),\'AJE-01\',\'Sam\')"'),
 (True,  "Bash", 'echo cHl0aG9u | base64 -d | sh  # 02_records'),
 (True,  "Bash", f'sed -i "s/proposed/approved/" {F}/02_records/adjustments.csv'),
 (True,  "Bash", f'{C} docs {F}; sed -i "s/,500,/,5000,/" {F}/02_records/adjustment_lines.csv'),
 (True,  "Bash", f'echo "recon.x,ok,Sam,2026-11-27,," >> {F}/02_records/explanations.csv'),
 (True,  "Bash", f'python3 -c "open(\'{F}/02_records/signoffs.csv\',\'a\').write(\'bs,Sam\')"'),
 (True,  "Bash", f'rm -rf {F}/03_versions/v1_draft'),
 (True,  "Bash", f'cp new.csv {F}/00_prior_year/py_figures.csv'),
 (True,  "Write", {"file_path": "/x/Aco FY2026/02_records/adjustments.csv", "content": "x"}),
 (True,  "Edit",  {"file_path": "/x/Aco FY2026/03_versions/v1/figures.csv", "old_string": "a", "new_string": "b"}),
 # should NOT ask
 (False, "Bash", f'{C} --who "agent:intake" intake {F} tb.csv --family "Aco TB" --type tb --entity ACO'),
 (False, "Bash", f'{C} --who "agent:run" run {F} --label "draft" > /tmp/out.json'),
 (False, "Bash", f'{C} journal {F} add --type correcting --reason "Reject old stock, explain to client" --evidence wp --line A:1:5 --line A:2:-5'),
 (False, "Bash", f'{C} journal {F} list'),
 (False, "Bash", f'cat {F}/02_records/checks.csv | grep fail'),
 (False, "Bash", f'head -5 {F}/02_records/adjustments.csv 2>/dev/null'),
 (False, "Bash", f'{C} map-set {F} 1100 bs.ar --name "Trade debtors"'),
 (False, "Bash", 'ls -la; git status'),
 (False, "Write", {"file_path": "/x/Aco FY2026/05_template/notes/cash.html", "content": "<p>x</p>"}),
 (False, "Write", {"file_path": "/tmp/extracted_tb.csv", "content": "a,b"}),
]


class Hook(unittest.TestCase):
    """Tests for the approval hook."""

    def test_cases(self):
        """Each case in ``cases`` asks, or doesn't ask, as expected."""
        for exp, tool, inp in cases:
            ti = {"command": inp} if tool == "Bash" else inp
            r = subprocess.run([sys.executable, str(G)], input=json.dumps({"tool_name": tool, "tool_input": ti}),
                               capture_output=True, text=True)
            self.assertEqual('"ask"' in r.stdout, exp, f"{tool}: {inp}")

    def test_bad_input_never_breaks_the_session(self):
        """Malformed input exits cleanly with no output."""
        r = subprocess.run([sys.executable, str(G)], input="not json", capture_output=True, text=True)
        self.assertEqual((r.returncode, r.stdout), (0, ""))


if __name__ == "__main__":
    unittest.main()
