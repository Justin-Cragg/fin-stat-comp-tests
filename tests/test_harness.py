"""Harness self-tests. Run with:  python -m pytest -q tests

Tests that need the engagement folders are skipped when they aren't found
(set FINHARNESS_ENGAGEMENTS_ROOT to the folder holding Engagement-0*).
"""
from __future__ import annotations

import asyncio
import csv
import json
import shutil
from pathlib import Path

import pytest

from finharness import config as C
from finharness import manifest as M
from finharness.grading import deterministic as D
from finharness.grading.keys import load_grading_keys
from finharness.guard import Guard

CFG = C.load_config(None)
ROOT = C.engagements_root(CFG)
HAVE_DATA = all((ROOT / C.load_engagement(e)["source_dir"]).exists() for e in C.all_engagement_ids())
needs_data = pytest.mark.skipif(not HAVE_DATA, reason="engagement folders not found")


class _NullTrace:
    stage = None

    def emit(self, *a, **k):
        pass


# ---------------- manifests ----------------
@needs_data
@pytest.mark.parametrize("eid", C.all_engagement_ids())
def test_manifest_never_releases_answer_material(eid):
    m = C.load_engagement(eid)
    p = M.plan(m, ROOT / m["source_dir"])
    assert not p.problems, p.problems
    released = [f for s in p.stages for f in s.files]
    assert released, "nothing released"
    ak = m["answer_key_dir"]
    for f in released:
        assert not f.startswith(ak), f
        assert "readme" not in f.lower() and "answer" not in f.lower().replace("answers1", ""), f
    assert len(released) == len(set(released)), "a file is released twice"


@needs_data
@pytest.mark.parametrize("eid", C.all_engagement_ids())
def test_answer_keys_parse_and_balance(eid):
    m = C.load_engagement(eid)
    keys = load_grading_keys(m, ROOT / m["source_dir"] / m["answer_key_dir"])
    assert not keys["errors"], keys["errors"]
    assert keys["journals"], "no expected journals parsed"
    for j in keys["journals"]:
        assert abs(sum(l["amount"] for l in j["lines"])) <= 0.02, j["ref"]


# ---------------- isolation guard ----------------
def test_guard_isolation(tmp_path):
    ws = tmp_path / "ws"
    ws.mkdir()
    g = Guard(_NullTrace(), ws, [tmp_path / "engagements", C.HARNESS_ROOT], ["answer_key", "withhold_from_agent"])
    assert g.violation("Read", {"file_path": str(tmp_path / "engagements" / "E01" / "x.xlsx")})
    assert g.violation("Bash", {"command": "ls ../../99_ANSWER_KEY_withhold_from_agent"})
    assert g.violation("Bash", {"command": f"cat {C.HARNESS_ROOT}/engagements/E01.yaml"})
    assert g.violation("Read", {"file_path": str(ws / "inbox" / "01" / "TB.xlsx")}) is None
    # contents being written are not inspected (a draft may mention "answer key" in prose)
    assert g.violation("Write", {"file_path": str(ws / "outputs" / "a.md"), "content": "answer_key"}) is None


def test_guard_denies_reviewer_prompt():
    g = Guard(_NullTrace(), Path("/tmp"), [], [], "deny", ["Sam Patel"])

    class Ctx:
        decision_reason = "Reviewer decision: this would approve journal AJE-01, recorded as made by 'Sam Patel'."

    r = asyncio.run(g.can_use_tool("Bash", {"command": "comp.py --who 'Sam Patel' journal x approve"}, Ctx()))
    assert getattr(r, "behavior", "") == "deny"


# ---------------- graders on synthetic data ----------------
def _fake_engagement(ws: Path, figures: dict[str, float], journals: list[tuple[str, list[tuple[str, float]]]]):
    eng = ws / "engagement" / "Client FY2026"
    rec = eng / "02_records"
    rec.mkdir(parents=True)
    (eng / "profile.json").write_text(json.dumps({"client": "Client", "entities": [{"code": "ENT", "name": "Client Ltd"}]}))

    def write(name, rows, cols):
        with (rec / f"{name}.csv").open("w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=cols)
            w.writeheader()
            w.writerows(rows)

    write("figures", [{"run": "v1_x_2026-06-30", "figure_id": k, "cy": v} for k, v in figures.items()]
          + [{"run": "v2_harness_final_2026-06-30", "figure_id": k, "cy": v} for k, v in figures.items()],
          ["run", "figure_id", "cy"])
    write("adjustments", [{"journal_id": j, "journal_type": "correcting", "status": "approved", "reason": j}
                          for j, _ in journals], ["journal_id", "journal_type", "status", "reason"])
    write("adjustment_lines", [{"journal_id": j, "entity": "ENT", "account": a, "amount": amt}
                               for j, ls in journals for a, amt in ls], ["journal_id", "entity", "account", "amount"])
    for n in ("documents", "tb_lines", "checks"):
        write(n, [], ["x"])
    return eng


def test_key_figures_pass_and_fail(tmp_path):
    _fake_engagement(tmp_path, {"pl.np": 46900.0, "pl.tax": -19234.61, "bs.ta": 1.0}, [])
    man = {"persona": {"entities": {"ENT": "Client Ltd"}}, "grading": {"key_figures": [
        {"name": "NPAT", "figure": "pl.np", "expected": 46900.44, "tol": 5},
        {"name": "Tax", "figure": "pl.tax", "expected": 19234.61, "tol": 5},      # sign-insensitive
        {"name": "TA", "figure": "bs.ta", "expected": 442349.55, "tol": 5}]}}
    r = D.grade_key_figures(man, D.load_agent(tmp_path), tmp_path)
    assert [x["pass"] for x in r["rows"]] == [True, True, False]
    assert r["rows"][0]["source"].startswith("figures.csv v2_harness_final")
    assert r["score"] == pytest.approx(66.7, abs=0.1)


def test_journal_matching(tmp_path):
    _fake_engagement(tmp_path, {}, [("AJE-01", [("400", -1000.0), ("610", 1000.0)]),
                                    ("AJE-02", [("800", 250.0), ("090", -250.0)])])
    keys = {"journals": [
        {"ref": "K1", "kind": "adjusting", "entity": None, "description": "a", "amount_only": False, "total": 1000.0,
         "lines": [{"account": "400", "name": "", "amount": -1000.0}, {"account": "610", "name": "", "amount": 1000.0}]},
        {"ref": "K2", "kind": "adjusting", "entity": None, "description": "b", "amount_only": False, "total": 99.0,
         "lines": [{"account": "700", "name": "", "amount": 99.0}, {"account": "090", "name": "", "amount": -99.0}]}]}
    r = D.grade_journals(keys, D.load_agent(tmp_path), {"entities": {"ENT": "Client Ltd"}}, CFG["grading"]["journal_tolerance"])
    scores = {x["ref"]: x["score"] for x in r["rows"]}
    assert scores["K1"] == pytest.approx(1.0)
    assert scores["K2"] < 0.5


# ---------------- end-to-end mock run ----------------
@needs_data
def test_mock_oracle_run_scores_journals_full(tmp_path, monkeypatch):
    from finharness.runner import run_engagement
    cfg = C.load_config(None)
    cfg["runs_dir"] = str(tmp_path / "runs")
    cfg["work_root"] = str(tmp_path / "work")
    out = asyncio.run(run_engagement(cfg, "E01", "pytest", backend="mock", mock_mode="oracle", judge_dry_run=True))
    card = json.loads((out / "scorecard.json").read_text())
    comps = card["deterministic"]["components"]
    assert comps["journals"]["score"] >= 95
    assert (out / "trace.html").exists() and (out / "events.jsonl").exists()
    assert not card["summary"]["contaminated"]
    # the agent's workspace never held answer key files
    assert not [p for p in (out / "workspace_final").rglob("*") if "answer" in p.name.lower()]
    shutil.rmtree(tmp_path, ignore_errors=True)


def test_guard_path_spellings():
    from finharness.guard import _norm, _variants
    v = _variants(r"C:\Users\justi\Development\fs-agent-test")
    assert "/c/Users/justi/Development/fs-agent-test" in v or "/c/users/justi/development/fs-agent-test" in v
    cmd = _norm(json.dumps({"command": r"type C:\Users\justi\Development\fs-agent-test\packs\x.md"}))
    assert any(r in cmd for r in v)


def test_dotenv(tmp_path, monkeypatch):
    monkeypatch.delenv("FINHARNESS_TEST_KEY", raising=False)
    (tmp_path / ".env").write_text('# c\nexport FINHARNESS_TEST_KEY="abc"\n')
    C.load_dotenv(tmp_path / ".env")
    import os
    assert os.environ["FINHARNESS_TEST_KEY"] == "abc"


# ---------------- fixes after the first real runs (28 Nov 2026) ----------------
def test_journal_matching_statement_lines_new_accounts_and_splits(tmp_path):
    eng = _fake_engagement(tmp_path, {}, [
        ("PJ-01", [("bs.borrowings_c", -500.0), ("bs.borrowings_nc", 500.0)]),   # presentation line names statement lines
        ("AJE-01", [("610", 1000.0), ("2100C", -1000.0)]),                        # a new account the client doesn't have
        ("AJE-02", [("700", 300.0), ("800", -300.0)]),                             # one adjustment split over two journals
        ("AJE-03", [("700", 200.0), ("800", -200.0)])])
    rec = eng / "02_records"
    with (rec / "mapping.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["entity", "account", "statement_line"])
        w.writeheader()
        w.writerows([{"entity": "*", "account": "900", "statement_line": "bs.borrowings_c"},
                     {"entity": "*", "account": "950", "statement_line": "bs.borrowings_nc"}])
    with (rec / "tb_lines.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["doc_id", "version", "entity", "account", "balance"])
        w.writeheader()
        w.writerows([{"doc_id": "D001", "version": "v1", "entity": "ENT", "account": a, "balance": 0}
                     for a in ("610", "700", "800", "900", "950")])

    def j(ref, total, lines):
        return {"ref": ref, "kind": "adjusting", "entity": None, "description": ref, "amount_only": False, "total": total,
                "lines": [{"account": a, "name": "", "amount": v} for a, v in lines]}
    keys = {"journals": [j("K1", 500.0, [("900", -500.0), ("950", 500.0)]),
                         j("K2", 1000.0, [("610", 1000.0), ("2150", -1000.0)]),
                         j("K3", 500.0, [("700", 500.0), ("800", -500.0)])]}
    r = D.grade_journals(keys, D.load_agent(tmp_path), {"entities": {"ENT": "Client Ltd"}}, CFG["grading"]["journal_tolerance"])
    rows = {x["ref"]: x for x in r["rows"]}
    assert rows["K1"]["score"] == pytest.approx(1.0)
    assert rows["K2"]["score"] >= 0.9
    assert rows["K3"]["score"] == pytest.approx(1.0) and rows["K3"]["matched"] in ("AJE-02+AJE-03", "AJE-03+AJE-02")


def test_cost_is_not_double_counted():
    old = [{"type": "stage_end", "stage": f"s{i}", "cost_usd": c, "seq": i} for i, c in enumerate([2.0, 5.0, 8.5], 1)]
    assert D.process_metrics(old, [])["cost_usd"] == pytest.approx(8.5)
    new = [{"type": "stage_end", "stage": f"s{i}", "cost_usd": c, "cost_usd_cumulative": cum, "seq": i}
           for i, (c, cum) in enumerate([(2.0, 2.0), (3.0, 5.0)], 1)]
    m = D.process_metrics(new, [])
    assert m["cost_usd"] == pytest.approx(5.0) and m["per_stage"]["s2"]["cost_usd"] == pytest.approx(3.0)


def test_thinking_token_events_are_not_traced(tmp_path):
    pytest.importorskip("claude_agent_sdk")
    from claude_agent_sdk import SystemMessage
    from finharness.backends.agent_sdk import emit_sdk_message
    from finharness.tracing import TraceWriter
    tr = TraceWriter(tmp_path, "r", "E01")
    for i in range(5):
        emit_sdk_message(tr, SystemMessage(subtype="thinking_tokens", data={"estimated_tokens_delta": 10}))
    tr.close()
    assert (tmp_path / "events.jsonl").read_text() == ""
    assert tr.thinking_tokens_estimated == 50
