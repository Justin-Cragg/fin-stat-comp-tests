"""finharness: test the FinStack compilation plugin against the five simulated engagements.

  python -m finharness doctor                 check the setup
  python -m finharness validate               check stage manifests and answer-key parsing
  python -m finharness plan E01               show what is released at each stage
  python -m finharness run E01 [E02 ...|all]  run engagements (add --backend mock for a dry run)
  python -m finharness grade runs/<run>/E01   re-grade a finished engagement
  python -m finharness view [runs/<run>]      rebuild the HTML pages
  python -m finharness compare <runA> <runB>  print a comparison table
  python -m finharness serve                  serve runs/ at http://localhost:8765
  python -m finharness export-pack <dir>      copy the agent-safe part of each pack (for a container run)
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import sys
from pathlib import Path

from . import config as C
from . import manifest as M


def _ids(args: list[str]) -> list[str]:
    if not args or args == ["all"]:
        return C.all_engagement_ids()
    return [a.upper() for a in args]


def cmd_doctor(a, cfg):
    ok = True
    print(f"Harness root      {C.HARNESS_ROOT}")
    print(f"Engagements root  {C.engagements_root(cfg)}")
    for e in C.all_engagement_ids():
        m = C.load_engagement(e)
        src = C.engagements_root(cfg) / m["source_dir"]
        ak = src / m["answer_key_dir"]
        print(f"  {e} {'ok' if src.exists() else 'MISSING'} {src.name}  answer key {'ok' if ak.exists() else 'MISSING'}")
        ok &= src.exists() and (ak.exists() or bool(os.environ.get("FINHARNESS_MANIFESTS_DIR")))
    pdir = C.plugin_dir(cfg)
    pi = C.plugin_info(pdir) if pdir.exists() else None
    print(f"Plugin            {pdir} {'ok ' + pi['name'] + ' ' + pi['version'] if pi else 'MISSING'}")
    for mod in ("claude_agent_sdk", "anthropic", "openpyxl", "yaml"):
        try:
            __import__(mod)
            print(f"python: {mod:18s} ok")
        except ImportError:
            print(f"python: {mod:18s} MISSING (pip install -r requirements.txt)")
            ok &= mod not in ("claude_agent_sdk", "openpyxl", "yaml")
    key = bool(os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("ANTHROPIC_AUTH_TOKEN"))
    print(f"API key           {'set' if key else 'not set (only --backend mock and --judge-dry-run will work)'}")
    from .runner import work_root
    try:
        print(f"Agent workspaces  {work_root(cfg)}")
    except SystemExit as e:
        print(f"Agent workspaces  PROBLEM: {e}")
        ok = False
    print("OK" if ok else "Problems found")
    return 0 if ok else 1


def cmd_validate(a, cfg):
    from .grading.keys import load_grading_keys

    bad = 0
    for e in _ids(a.engagements):
        m = C.load_engagement(e)
        src = C.engagements_root(cfg) / m["source_dir"]
        p = M.plan(m, src)
        keys = load_grading_keys(m, src / m["answer_key_dir"])
        unbalanced = [j["ref"] for j in keys["journals"] if abs(sum(l["amount"] for l in j["lines"])) > 0.02]
        print(f"{e}: {len(p.stages)} stages, files per stage {[len(s.files) for s in p.stages]}, withheld {len(p.withheld)}, "
              f"unreleased {len(p.unreleased)}; expected journals {len(keys['journals'])}, adjusted TBs "
              f"{len(keys['adjusted_tb'])}, key figures {len(m.get('grading', {}).get('key_figures', []))}")
        for x in p.problems + keys["errors"] + [f"unbalanced expected journal {r}" for r in unbalanced]:
            print("   PROBLEM:", x)
            bad += 1
        for f in p.unreleased:
            print("   never released:", f)
        leaked = [f for s in p.stages for f in s.files if any(w in f.lower() for w in ("answer_key", "answer-key", "answer key", "readme", "withhold"))]
        for f in leaked:
            print("   WARNING released file looks like answer material:", f)
            bad += 1
    print("OK" if not bad else f"{bad} problem(s)")
    return 1 if bad else 0


def cmd_plan(a, cfg):
    for e in _ids(a.engagements):
        m = C.load_engagement(e)
        p = M.plan(m, C.engagements_root(cfg) / m["source_dir"])
        print(f"\n=== {e} {m['name']}")
        for s in p.stages:
            print(f"\n[{s.index}] {s.id} - {s.title} ({s.scenario_date}), {len(s.files)} files")
            for f in s.files:
                print("    +", f)
        print(f"\nWithheld ({len(p.withheld)}): " + ", ".join(p.withheld[:8]) + (" ..." if len(p.withheld) > 8 else ""))


def cmd_run(a, cfg):
    from .runner import new_run_id, run_engagement

    if a.model:
        cfg["agent"]["model"] = a.model
    if a.effort:
        cfg["agent"]["effort"] = a.effort
    if a.reviewer:
        cfg["reviewer"]["between_stages"] = a.reviewer
    if a.interactive:
        cfg["reviewer"]["in_stage"] = "interactive"
    backend = a.backend or cfg["agent"]["backend"]
    if backend == "agent_sdk" and not (os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("ANTHROPIC_AUTH_TOKEN")
                                       or os.environ.get("CLAUDE_CODE_USE_BEDROCK") or os.environ.get("CLAUDE_CODE_USE_VERTEX")
                                       or os.environ.get("CLAUDE_CODE_USE_FOUNDRY")):
        print("No ANTHROPIC_API_KEY set. Use --backend mock for a dry run, or export the key.", file=sys.stderr)
        return 2
    run_id = a.run_id or new_run_id(a.tag or (f"mock-{a.mock_mode}" if backend == "mock" else ""))
    for e in _ids(a.engagements):
        print(f"[{run_id}] {e} ...", flush=True)
        out = asyncio.run(run_engagement(cfg, e, run_id, backend=backend, plugin=a.plugin, max_stages=a.stages,
                                         mock_mode=a.mock_mode, keep_work=a.keep_work, grade_after=not a.no_grade,
                                         judge_dry_run=a.judge_dry_run))
        card = json.loads((out / "scorecard.json").read_text()) if (out / "scorecard.json").exists() else {}
        s = card.get("summary", {})
        print(f"    overall {s.get('overall')} (det {s.get('deterministic')}, judge {s.get('judge')})  ->  {out / 'trace.html'}")
    print(f"\nAll runs: {C.runs_dir(cfg) / 'index.html'}")
    return 0


def cmd_grade(a, cfg):
    from .runner import grade_engagement
    for d in a.dirs:
        d = Path(d)
        targets = [d] if (d / "meta.json").exists() else [x for x in sorted(d.iterdir()) if (x / "meta.json").exists()]
        for t in targets:
            card = grade_engagement(cfg, t.resolve(), judge_dry_run=a.judge_dry_run, skip_judge=a.skip_judge)
            print(f"{t}: {card['summary']}")
    return 0


def cmd_view(a, cfg):
    from .report import viewer
    runs = C.runs_dir(cfg)
    dirs = [Path(x) for x in a.dirs] if a.dirs else [d for d in runs.iterdir() if d.is_dir()] if runs.exists() else []
    for d in dirs:
        for e in sorted(d.iterdir()):
            if (e / "meta.json").exists():
                viewer.build_trace_page(e)
        viewer.build_run_index(d)
    print(viewer.build_runs_index(runs))
    return 0


def cmd_compare(a, cfg):
    runs = C.runs_dir(cfg)
    rows = {}
    for r in a.runs:
        p = Path(r) if Path(r).exists() else runs / r
        rows[p.name] = {x["engagement"]: x for x in json.loads((p / "run_summary.json").read_text())}
    names = list(rows)
    engs = sorted({e for v in rows.values() for e in v})
    print("| Engagement | Measure | " + " | ".join(names) + " |")
    print("|---|---|" + "---:|" * len(names))
    for e in engs:
        for k in ("overall", "deterministic", "judge", "journals", "adjusted_tb", "key_figures", "triage", "integrity", "cost"):
            vals = []
            for n in names:
                x = rows[n].get(e)
                v = None if not x else (x["c"].get(k) if k in x["c"] else x.get(k))
                vals.append("-" if v is None else f"{v:.1f}" if isinstance(v, float) else str(v))
            print(f"| {e} | {k} | " + " | ".join(vals) + " |")
    return 0


def cmd_export_pack(a, cfg):
    """Copy only what can ever be released, plus manifests without their grading sections.

    The result can be mounted into a container that runs the agent, so the answer keys and the
    rubric never exist on the machine the agent runs on. Grade afterwards on the host.
    """
    import shutil

    import yaml
    out = Path(a.out).expanduser().resolve()
    root = C.engagements_root(cfg)
    if C.HARNESS_ROOT in out.parents or root in out.parents or out == root:
        print(f"Choose a folder outside {root} and the harness.", file=sys.stderr)
        return 2
    (out / "manifests").mkdir(parents=True, exist_ok=True)
    for e in _ids(a.engagements):
        m = C.load_engagement(e)
        p = M.plan(m, root / m["source_dir"])
        files = [f for s in p.stages for f in s.files]
        for f in files:
            dst = out / "packs" / m["source_dir"] / f
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(root / m["source_dir"] / f, dst)
        safe = {k: v for k, v in m.items() if k not in ("grading", "mock", "_manifest_path")}
        (out / "manifests" / f"{e}.yaml").write_text(yaml.safe_dump(safe, sort_keys=False, allow_unicode=True))
        print(f"{e}: {len(files)} files")
    print(f"Wrote {out}. In the container set FINHARNESS_ENGAGEMENTS_ROOT={out}/packs and "
          f"FINHARNESS_MANIFESTS_DIR={out}/manifests, and run with --no-grade.")
    return 0


def cmd_serve(a, cfg):
    import functools
    import http.server
    runs = C.runs_dir(cfg)
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(runs))
    print(f"Serving {runs} at http://localhost:{a.port}/index.html")
    http.server.ThreadingHTTPServer(("127.0.0.1", a.port), h).serve_forever()


def main(argv=None):
    ap = argparse.ArgumentParser(prog="finharness", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", help="extra YAML merged over config/default.yaml")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("doctor")
    s = sub.add_parser("validate"); s.add_argument("engagements", nargs="*")
    s = sub.add_parser("plan"); s.add_argument("engagements", nargs="*")
    s = sub.add_parser("run")
    s.add_argument("engagements", nargs="*", help="E01 .. E05, or all")
    s.add_argument("--backend", choices=["agent_sdk", "mock", "managed_agents"])
    s.add_argument("--mock-mode", choices=["oracle", "naive"], default="oracle")
    s.add_argument("--model"); s.add_argument("--effort", choices=["low", "medium", "high", "xhigh", "max"])
    s.add_argument("--plugin", help="plugin folder to test (default from config)")
    s.add_argument("--stages", type=int, help="only run the first N stages")
    s.add_argument("--reviewer", choices=["approve_all", "none"], help="simulated reviewer between stages")
    s.add_argument("--interactive", action="store_true", help="answer in-stage reviewer prompts yourself")
    s.add_argument("--tag", help="label added to the run id, e.g. plugin-0.3")
    s.add_argument("--run-id", help="add engagements to an existing run id")
    s.add_argument("--keep-work", action="store_true", help="keep the agent's temp workspace after the run")
    s.add_argument("--no-grade", action="store_true"); s.add_argument("--judge-dry-run", action="store_true")
    s = sub.add_parser("grade"); s.add_argument("dirs", nargs="+")
    s.add_argument("--judge-dry-run", action="store_true"); s.add_argument("--skip-judge", action="store_true")
    s = sub.add_parser("view"); s.add_argument("dirs", nargs="*")
    s = sub.add_parser("compare"); s.add_argument("runs", nargs="+")
    s = sub.add_parser("serve"); s.add_argument("--port", type=int, default=8765)
    s = sub.add_parser("export-pack"); s.add_argument("out"); s.add_argument("engagements", nargs="*")
    a = ap.parse_args(argv)
    cfg = C.load_config(a.config)
    return {"doctor": cmd_doctor, "validate": cmd_validate, "plan": cmd_plan, "run": cmd_run, "grade": cmd_grade,
            "view": cmd_view, "compare": cmd_compare, "serve": cmd_serve,
            "export-pack": cmd_export_pack}[a.cmd](a, cfg) or 0


if __name__ == "__main__":
    sys.exit(main())
