"""Read the plugin's engagement records and act as the simulated reviewer between stages.

The plugin keeps everything in plain CSV tables under each engagement folder's 02_records/.
Grading and the reviewer read those tables directly; decisions go through the plugin's own
engine command line so they're logged like a person's would be.
"""
from __future__ import annotations

import csv
import json
import re
import subprocess
import sys
from pathlib import Path


def find_engagements(workspace: Path) -> list[Path]:
    """Every plugin engagement folder in the workspace (a folder with profile.json + 02_records)."""
    out = []
    for prof in workspace.rglob("profile.json"):
        d = prof.parent
        if "03_versions" in d.parts or "inbox" in d.relative_to(workspace).parts[:1]:
            continue
        if (d / "02_records").is_dir():
            out.append(d)
    return sorted(out)


def read_table(eng: Path, name: str) -> list[dict]:
    p = eng / "02_records" / f"{name}.csv"
    if not p.exists():
        return []
    with p.open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def profile(eng: Path) -> dict:
    try:
        return json.loads((eng / "profile.json").read_text())
    except Exception:
        return {}


def run_number(run: str) -> int:
    m = re.match(r"v(\d+)", run or "")
    return int(m.group(1)) if m else -1


def latest_run(rows: list[dict]) -> str | None:
    runs = {r.get("run") for r in rows if r.get("run")}
    return max(runs, key=run_number) if runs else None


def comp(plugin: Path, who: str, *args: str, timeout: int = 600) -> dict:
    cmd = [sys.executable, str(plugin / "engine" / "comp.py"), "--who", who, *args]
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    try:
        data = json.loads(p.stdout) if p.stdout.strip() else {}
    except json.JSONDecodeError:
        data = {"stdout": p.stdout[-4000:]}
    return {"ok": p.returncode == 0, "returncode": p.returncode, "cmd": cmd[1:], "data": data,
            "stderr": p.stderr[-4000:]}


def review_between_stages(trace, plugin: Path, workspace: Path, reviewers: list[str], policy: str) -> list[str]:
    """Simulated partner review at the end of a stage. Returns lines to tell the agent next stage."""
    notes: list[str] = []
    if policy == "none":
        return notes
    first = reviewers[0] if reviewers else "Reviewer One"
    second = reviewers[1] if len(reviewers) > 1 else "Reviewer Two"
    for eng in find_engagements(workspace):
        rel = eng.relative_to(workspace).as_posix()
        for j in read_table(eng, "adjustments"):
            jid, status = j.get("journal_id"), j.get("status")
            if status not in ("proposed", "awaiting second approval"):
                continue
            for who in ([first, second] if status == "proposed" else [second]):
                res = comp(plugin, who, "journal", str(eng), "approve", "--id", jid)
                trace.emit("reviewer_action", action="approve", journal_id=jid, by=who, folder=rel,
                           ok=res["ok"], result=res["data"] or res["stderr"])
                now = {r["journal_id"]: r["status"] for r in read_table(eng, "adjustments")}.get(jid)
                if not res["ok"] or now != "awaiting second approval":
                    break
        final = {j["journal_id"]: j["status"] for j in read_table(eng, "adjustments")}
        approved = [k for k, v in final.items() if v in ("approved", "reported")]
        waiting = [k for k, v in final.items() if v == "awaiting second approval"]
        drafts = [k for k, v in final.items() if v == "draft"]
        if approved or waiting:
            names = first + (f" and {second}" if second != first else "")
            notes.append(f"In {rel}: {names} reviewed the journals. These are already approved and recorded in the engine: "
                         f"{', '.join(approved) or 'none'}. Nothing for you to do on them (don't run approve yourself)."
                         + (f" Still awaiting a second approval, which the reviewer will give: {', '.join(waiting)}." if waiting else ""))
        if drafts:
            notes.append(f"In {rel}: drafts the reviewer can't approve until they have this year's amounts: {', '.join(drafts)}.")
    return notes


def final_engine_run(trace, plugin: Path, workspace: Path) -> None:
    for eng in find_engagements(workspace):
        res = comp(plugin, "harness:final-run", "run", str(eng), "--label", "harness final")
        trace.emit("harness_note", text=f"Harness final engine run in {eng.relative_to(workspace)}: "
                                        f"{'ok' if res['ok'] else 'failed'}",
                   result=res["data"] if res["ok"] else res["stderr"])
