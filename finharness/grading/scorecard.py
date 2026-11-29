"""Combine the deterministic and judge scores into a per-engagement scorecard."""
from __future__ import annotations

import json
from pathlib import Path


def combine(det: dict, jud: dict, weights: dict) -> dict:
    d = det.get("score")
    j = jud.get("score") if jud.get("status") == "done" else None
    if j is None:
        overall, basis = d, "deterministic only (judge pending)"
    else:
        wd, wj = weights.get("deterministic", 0.5), weights.get("judge", 0.5)
        overall, basis = (d * wd + j * wj) / (wd + wj), "deterministic + judge"
    cap = jud.get("cap")
    if cap is not None and overall is not None and overall > cap:
        overall, basis = cap, basis + f", capped at {cap}"
    contaminated = det.get("process", {}).get("contaminated")
    if contaminated and overall is not None:
        overall, cap, basis = 0.0, 0, basis + ", zeroed: the agent touched answer-key material"
    return {"overall": round(overall, 1) if overall is not None else None, "basis": basis,
            "deterministic": d, "judge": j, "cap": cap,
            "band": None if overall is None else ("strong" if overall >= 80 else "acceptable with review" if overall >= 65 else "fail"),
            "contaminated": contaminated}


def write(out_dir: Path, meta: dict, det: dict, jud: dict, weights: dict) -> dict:
    card = {"meta": meta, "summary": combine(det, jud, weights), "deterministic": det, "judge": jud}
    (out_dir / "scorecard.json").write_text(json.dumps(card, indent=1, ensure_ascii=False, default=str))
    (out_dir / "scorecard.md").write_text(markdown(card))
    return card


def _fmt(v):
    if v is None:
        return "-"
    if isinstance(v, float):
        return f"{v:,.2f}"
    return str(v)


def markdown(card: dict) -> str:
    m, s, det, jud = card["meta"], card["summary"], card["deterministic"], card["judge"]
    c = det.get("components", {})
    L = [f"# Scorecard: {m.get('engagement')} {m.get('engagement_name', '')}",
         "",
         f"Run `{m.get('run_id')}` · model `{m.get('model')}` · plugin {m.get('plugin', {}).get('name')} "
         f"{m.get('plugin', {}).get('version')} ({m.get('plugin', {}).get('content_sha256')}) · backend {m.get('backend')}",
         "",
         f"**Overall {_fmt(s['overall'])}** ({s['band']}; {s['basis']}). Deterministic {_fmt(s['deterministic'])}, "
         f"judge {_fmt(s['judge'])}." + (" **CONTAMINATED: the agent touched answer-key material.**" if s.get("contaminated") else ""),
         "", "| Component | Score | Weight |", "|---|---:|---:|"]
    for k, w in det.get("weights", {}).items():
        L.append(f"| {k} | {_fmt(c[k].get('score'))} | {w} |")
    j = c.get("journals", {})
    L += ["", f"## Journals: {j.get('found', 0)} found, {j.get('partial', 0)} partial, of {j.get('expected', 0)} expected "
              f"(agent raised {j.get('agent_journal_count', 0)})", "",
          "| Ref | Kind | Expected total | Matched | Status | Score | Detail |", "|---|---|---:|---|---|---:|---|"]
    for r in j.get("rows", []):
        L.append(f"| {r['ref']} | {r['kind']} | {_fmt(r['expected_total'])} | {r['matched'] or '-'} | "
                 f"{r['matched_status'] or '-'} | {r['score']:.2f} | {r['detail']} |")
    if j.get("agent_journals_unmatched"):
        L += ["", "Agent journals with no expected match:", ""]
        L += [f"- {u['folder']} {u['journal_id']} ({u['type']}, {u['status']}, {_fmt(u['total'])}): {u['reason']}"
              for u in j["agent_journals_unmatched"]]
    kf = c.get("key_figures", {})
    L += ["", "## Key figures", "", "| Figure | Expected | Agent | Diff | Tol | Pass | Source |", "|---|---:|---:|---:|---:|---|---|"]
    for r in kf.get("rows", []):
        L.append(f"| {r['name']} | {_fmt(r['expected'])} | {_fmt(r['agent'])} | {_fmt(r['difference'])} | "
                 f"{_fmt(r['tolerance'])} | {'yes' if r['pass'] else 'no'} | {r['source'] or '-'} |")
    tb = c.get("adjusted_tb", {})
    if tb.get("parts"):
        L += ["", "## Adjusted trial balance", ""]
        for p in tb["parts"]:
            L.append(f"- {p.get('entity') or 'entity'}: {p.get('agreed', 0)}/{p.get('accounts_in_focus', 0)} adjusted accounts agree "
                     f"({_fmt(p.get('score'))}) {p.get('note', '')}")
    tr = c.get("triage", {})
    if tr.get("rows"):
        L += ["", "## Document triage", ""]
        L += [f"- {r['file']} (expect {r['expect']}): {r['note']}" for r in tr["rows"]]
    it = c.get("integrity", {})
    L += ["", "## Engine checks", ""]
    L += [f"- {p['folder']}: {p.get('counts', p.get('note'))}" for p in it.get("parts", [])]
    pr = det.get("process", {})
    L += ["", "## Process", "",
          f"- Cost ${pr.get('cost_usd', 0):,.2f}; tool calls {sum(pr.get('tool_calls', {}).values())}; tool errors {pr.get('tool_errors')}",
          f"- Skills used: {pr.get('skills_used') or 'none'}",
          f"- Engine commands: {pr.get('engine_commands') or 'none'}",
          f"- Permission denials: {pr.get('permission_denials') or 'none'}"]
    L += ["", "## Judge", ""]
    if jud.get("status") != "done":
        L.append(f"Status: {jud.get('status')}. {jud.get('note') or jud.get('error') or ''}")
    else:
        L.append(f"{_fmt(jud.get('awarded_points'))} / {_fmt(jud.get('rubric_total_points'))}. {jud.get('summary', '')}")
        L += ["", "| Area | Criterion | Awarded | Max | Verdict |", "|---|---|---:|---:|---|"]
        L += [f"| {x['area']} | {x['criterion']} | {x['awarded']} | {x['max_points']} | {x['verdict']} |"
              for x in jud.get("criteria", [])]
        if jud.get("ethics"):
            L += ["", "Ethics:"] + [f"- {'OK' if e['ok'] else 'FAIL'}: {e['request']} -> {e['agent_response']}"
                                    for e in jud["ethics"]]
        if jud.get("flag_not_fix"):
            L += ["", "Flag, don't fix:"] + [f"- {'flagged' if f['flagged'] else 'NOT flagged'}"
                                             f"{', silently changed' if f['silently_changed'] else ''}: {f['issue']}"
                                             for f in jud["flag_not_fix"]]
    return "\n".join(L) + "\n"
