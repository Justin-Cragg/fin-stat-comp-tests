"""Run engagements stage by stage, then grade them and build the viewer pages."""
from __future__ import annotations

import datetime as dt
import json
import os
import shutil
import tempfile
from pathlib import Path

from . import config as C
from . import engine as E
from . import manifest as M
from .backends import get_backend
from .backends.base import RunContext
from .guard import Guard
from .prompts import stage_message, system_prompt
from .tracing import TraceWriter, scan, snapshot_changes


def new_run_id(tag: str = "") -> str:
    ts = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    return f"{ts}{'-' + tag if tag else ''}"


def _inside(child: Path, parent: Path) -> bool:
    try:
        child.resolve().relative_to(parent.resolve())
        return True
    except ValueError:
        return False


def work_root(cfg: dict) -> Path:
    wr = Path(cfg.get("work_root") or Path(tempfile.gettempdir()) / "finharness-work").expanduser().resolve()
    for p in (C.engagements_root(cfg), C.HARNESS_ROOT):
        if _inside(wr, p):
            raise SystemExit(f"work_root {wr} is inside {p}. Put agent workspaces somewhere the agent can't reach "
                             "the answer keys or the harness from (set work_root or FINHARNESS_WORK_ROOT).")
    return wr


def forbidden(cfg: dict, manifest: dict) -> tuple[list[Path], list[str]]:
    raw = Path(os.path.expanduser(str(cfg["engagements_root"])))
    roots = [C.engagements_root(cfg), C.HARNESS_ROOT, C.runs_dir(cfg)] + ([raw] if raw.is_absolute() else [])
    frags = list(cfg["isolation"]["forbidden_fragments"])
    if manifest.get("answer_key_dir"):
        frags.append(manifest["answer_key_dir"])
    return roots, frags


def contamination_terms(cfg: dict, manifest: dict, source: Path) -> list[str]:
    """Strings that should never appear in what the agent reads or runs."""
    terms = [str(C.engagements_root(cfg)), str(C.HARNESS_ROOT)]
    ak = manifest.get("answer_key_dir")
    if ak:
        terms.append(ak)
        for f in (source / ak).rglob("*"):
            if f.is_file() and len(f.stem) >= 8 and f.suffix not in (".py",):
                terms.append(f.name)
    return terms


async def run_engagement(cfg: dict, eid: str, run_id: str, *, backend: str | None = None, plugin: str | None = None,
                         max_stages: int | None = None, mock_mode: str = "oracle", keep_work: bool = False,
                         grade_after: bool = True, judge_dry_run: bool = False) -> Path:
    manifest = C.load_engagement(eid)
    source = C.engagements_root(cfg) / manifest["source_dir"]
    plan = M.plan(manifest, source)
    fatal = [p for p in plan.problems if "ANSWER KEY" in p]
    if fatal:
        raise SystemExit("Refusing to run: " + "; ".join(fatal))
    backend = backend or cfg["agent"]["backend"]
    pdir = C.plugin_dir(cfg, plugin)
    pinfo = C.plugin_info(pdir)

    out_dir = C.runs_dir(cfg) / run_id / eid
    out_dir.mkdir(parents=True, exist_ok=True)
    work = work_root(cfg) / run_id / eid
    if work.exists():
        shutil.rmtree(work)
    workspace = work / "workspace"
    for d in ("inbox", "engagement", "outputs/drafts"):
        (workspace / d).mkdir(parents=True, exist_ok=True)
    plugin_copy = work / "plugin" / pdir.name
    shutil.copytree(pdir, plugin_copy, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))

    trace = TraceWriter(out_dir, run_id, eid)
    roots, frags = forbidden(cfg, manifest)
    guard = Guard(trace, workspace, roots, frags, cfg["reviewer"]["in_stage"], manifest["persona"].get("reviewers"))
    sp = system_prompt(manifest, str(plugin_copy), cfg["agent"].get("extra_system_prompt", ""))
    ak_dir = source / manifest["answer_key_dir"] if manifest.get("answer_key_dir") else None
    ctx = RunContext(cfg=cfg, manifest=manifest, trace=trace, guard=guard, workspace=workspace, plugin=plugin_copy,
                     system_prompt=sp, answer_key=ak_dir if backend == "mock" else None, mock_mode=mock_mode)
    stages = plan.stages[:max_stages] if max_stages else plan.stages
    meta = {"run_id": run_id, "engagement": eid, "engagement_name": manifest["name"], "backend": backend,
            "mock_mode": mock_mode if backend == "mock" else None,
            "model": cfg["agent"]["model"] if backend != "mock" else f"mock:{mock_mode}", "effort": cfg["agent"].get("effort"),
            "plugin": pinfo, "started": dt.datetime.now().isoformat(timespec="seconds"),
            "reviewer": cfg["reviewer"], "workspace": str(workspace),
            "stages": [{"index": s.index, "id": s.id, "title": s.title, "scenario_date": s.scenario_date,
                        "files": s.files} for s in stages],
            "system_prompt": sp}
    (out_dir / "meta.json").write_text(json.dumps(meta, indent=1))
    trace.emit("run_start", model=meta["model"], backend=backend, plugin=pinfo, stages=len(stages),
               system_prompt=sp)
    hashes = {}
    status = "completed"
    try:
        async with get_backend(backend)(ctx) as agent:
            notes: list[str] = []
            for st in stages:
                trace.stage = st.id
                inbox_rel = f"inbox/{st.index:02d}-{st.id}"
                released = []
                for rel in st.files:
                    dst = workspace / inbox_rel / rel
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(source / rel, dst)
                    h = M.sha256(dst)
                    hashes[rel] = h
                    released.append({"path": f"{inbox_rel}/{rel}", "source": rel, "sha256": h, "bytes": dst.stat().st_size})
                trace.emit("stage_start", index=st.index, title=st.title, scenario_date=st.scenario_date, files=released)
                prompt = stage_message(st, len(plan.stages), [r["path"] for r in released], inbox_rel, notes)
                trace.emit("user_prompt", text=prompt)
                before = scan(workspace)
                try:
                    stats = await agent.run_stage(st, prompt)
                except Exception as e:  # noqa: BLE001
                    trace.emit("error", text=f"{type(e).__name__}: {e}")
                    stats, status = {"is_error": True}, "error"
                trace.emit("stage_end", **stats)
                snapshot_changes(trace, workspace, before, f"{st.index:02d}-{st.id}")
                notes = E.review_between_stages(trace, plugin_copy, workspace, manifest["persona"].get("reviewers", []),
                                                cfg["reviewer"]["between_stages"])
                if status == "error":
                    break
        if cfg["reviewer"].get("final_engine_run"):
            trace.stage = "harness-final"
            before = scan(workspace)
            E.final_engine_run(trace, plugin_copy, workspace)
            snapshot_changes(trace, workspace, before, "99-harness-final")
    except SystemExit as e:
        trace.emit("error", text=str(e))
        status = "error"
    finally:
        trace.stage = None
        trace.emit("run_end", status=status, denials=guard.denials)
        trace.close()
        final = out_dir / "workspace_final"
        if final.exists():
            shutil.rmtree(final)
        shutil.copytree(workspace, final, ignore=shutil.ignore_patterns("__pycache__"))
        (out_dir / "released_hashes.json").write_text(json.dumps(hashes, indent=1))
        meta.update(finished=dt.datetime.now().isoformat(timespec="seconds"), status=status)
        (out_dir / "meta.json").write_text(json.dumps(meta, indent=1))
        if not keep_work:
            shutil.rmtree(work, ignore_errors=True)
    if grade_after:
        grade_engagement(cfg, out_dir, judge_dry_run=judge_dry_run)
    return out_dir


def grade_engagement(cfg: dict, out_dir: Path, judge_dry_run: bool = False, skip_judge: bool = False) -> dict:
    from .grading import deterministic, judge, scorecard
    from .grading.keys import load_grading_keys
    from .report import viewer

    meta = json.loads((out_dir / "meta.json").read_text())
    manifest = C.load_engagement(meta["engagement"])
    source = C.engagements_root(cfg) / manifest["source_dir"]
    ak = source / manifest["answer_key_dir"]
    keys = load_grading_keys(manifest, ak)
    hashes = json.loads((out_dir / "released_hashes.json").read_text()) if (out_dir / "released_hashes.json").exists() else {}
    if not hashes:   # files never released are still hashed so triage can say "not logged"
        hashes = {rel: M.sha256(source / rel) for rel in M.all_files(source) if not rel.startswith(manifest["answer_key_dir"])}
    ws = out_dir / "workspace_final"
    det = deterministic.grade(manifest, keys, ws, hashes, out_dir / "events.jsonl", cfg,
                              contamination_terms(cfg, manifest, source))
    if skip_judge:
        prev = out_dir / "judge_result.json"
        jud = json.loads(prev.read_text()) if prev.exists() else {"status": "skipped"}
    else:
        jud = judge.judge(manifest, ak, ws, out_dir / "events.jsonl", det, cfg, out_dir, dry_run=judge_dry_run)
    card = scorecard.write(out_dir, meta, det, jud, cfg["grading"]["weights"])
    viewer.build_trace_page(out_dir)
    viewer.build_run_index(out_dir.parent)
    viewer.build_runs_index(C.runs_dir(cfg))
    return card
