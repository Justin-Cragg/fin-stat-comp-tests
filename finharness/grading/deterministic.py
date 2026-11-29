"""Deterministic checks of the agent's work against the answer key.

Everything is read from the plugin's own records in the agent's final workspace
(engagement/<folder>/02_records/*.csv), so the score reflects what the plugin holds, not what
the agent says it did. `outputs/submission.json` is only a fallback for key figures.

Components (each 0-100):
  journals     each expected journal matched to the agent's best non-rejected journal: total
               within tolerance, and each line's account and amount
  adjusted_tb  client TB + agent journals vs the expected adjusted TB, on the accounts that
               needed (or received) an adjustment
  key_figures  headline statement figures from the engine's figures table
  triage       wrong-period / superseded client files rejected, corrected versions current
  integrity    share of the engine's own checks passing in the graded run
"""
from __future__ import annotations

import hashlib

import json
import re
from collections import defaultdict
from pathlib import Path

from .. import engine as E
from ..tracing import read_events
from .keys import loose_code

FIG_ALIASES = {"pl.pbt": "profit_before_tax", "pl.tax": "income_tax_expense", "pl.np": "profit_after_tax",
               "pl.revenue": "revenue", "bs.ta": "total_assets", "bs.tl": "total_liabilities",
               "bs.na": "net_assets", "bs.te": "total_equity"}


def _f(v) -> float:
    try:
        return float(str(v).replace(",", ""))
    except (TypeError, ValueError):
        return 0.0


def _tol(expected: float, abs_tol: float, pct: float) -> float:
    return max(abs_tol, abs(expected) * pct)


# ---------------- reading the agent's records ----------------
def load_agent(workspace: Path) -> list[dict]:
    out = []
    for eng in E.find_engagements(workspace):
        adj = E.read_table(eng, "adjustments")
        lines = E.read_table(eng, "adjustment_lines")
        by_j = defaultdict(list)
        for l in lines:
            by_j[l["journal_id"]].append({"entity": l.get("entity", ""), "account": l.get("account", ""),
                                          "amount": _f(l.get("amount")), "note_category": l.get("note_category", "")})
        journals = [{**j, "lines": by_j.get(j["journal_id"], []),
                     "total_dr": round(sum(x["amount"] for x in by_j.get(j["journal_id"], []) if x["amount"] > 0), 2)}
                    for j in adj]
        figures = E.read_table(eng, "figures")
        mapping = E.read_table(eng, "mapping")
        checks = E.read_table(eng, "checks")
        out.append({"folder": eng, "rel": eng.relative_to(workspace).as_posix(), "profile": E.profile(eng),
                    "documents": E.read_table(eng, "documents"), "tb_lines": E.read_table(eng, "tb_lines"),
                    "journals": journals, "figures": figures, "checks": checks, "mapping": mapping})
    return out


def _tokens(s: str) -> set[str]:
    return {t for t in re.findall(r"[a-z0-9]+", (s or "").lower()) if t not in {"ltd", "limited", "the", "and", "pty", "of"}}


def locate_entity(agent: list[dict], code: str | None, name: str | None) -> tuple[dict | None, list[str]]:
    """Find which engagement folder and which of its entity codes hold an expected entity."""
    if not agent:
        return None, []
    if code is None:
        best = max(agent, key=lambda a: len(a["tb_lines"]))
        return best, [e.get("code") for e in best["profile"].get("entities", [])]
    for a in agent:          # exact entity code
        for e in a["profile"].get("entities", []):
            if (e.get("code") or "").upper() == code.upper():
                return a, [e["code"]]
    want = _tokens(name or "")
    best, score, codes = None, 0.0, []
    for a in agent:
        for e in a["profile"].get("entities", []):
            have = _tokens(e.get("name", ""))
            s = len(want & have) / max(1, len(want | have))
            if s > score:
                best, score, codes = a, s, [e.get("code")]
        folder_tokens = _tokens(a["rel"]) | _tokens(a["profile"].get("client", ""))
        if code.lower() in folder_tokens and score < 0.5:
            best, score, codes = a, 0.5, [e.get("code") for e in a["profile"].get("entities", [])]
    return (best, codes) if score >= 0.34 else (None, [])


def current_tb(a: dict, codes: list[str]) -> dict[str, float]:
    cur = {(d["doc_id"], d["version"]) for d in a["documents"]
           if d.get("doc_type") == "tb" and d.get("status") == "current" and (not codes or d.get("entity") in codes)}
    bal: dict[str, float] = defaultdict(float)
    for l in a["tb_lines"]:
        if (l["doc_id"], l["version"]) in cur:
            bal[l["account"]] += _f(l["balance"])
    return dict(bal)


# ---------------- journals ----------------
STATEMENT_LINE = re.compile(r"(pl|bs)\.[a-z0-9_]+")


def _resolver(a: dict | None, codes: list[str]):
    """Return (statement_line_of(account), in_client_tb(account)) for one agent engagement folder."""
    if not a:
        return (lambda acct: None), (lambda acct: True)
    m: dict[str, str] = {}
    for r in a.get("mapping", []):
        if not codes or (r.get("entity") or "*") in ("*", "", *codes):
            m.setdefault(loose_code(r.get("account")), r.get("statement_line") or "")
    tb = {loose_code(l["account"]) for l in a["tb_lines"] if not codes or l.get("entity") in codes}

    def line_of(acct):
        acct = acct or ""
        if STATEMENT_LINE.fullmatch(acct):
            return acct
        return m.get(loose_code(acct)) or None

    return line_of, (lambda acct: loose_code(acct) in tb)


def _acct_credit(el: dict, al: dict, line_of, in_tb) -> float:
    """How well an agent journal line's account matches an expected line's account (0 to 1)."""
    if not el["account"]:
        return 1.0
    if loose_code(al["account"]) == loose_code(el["account"]):
        return 1.0
    le, la = line_of(el["account"]), line_of(al["account"])
    if le and la and le == la:
        return 1.0          # different code, same statement line (a new account, or a statement-line line)
    if not in_tb(el["account"]) and not in_tb(al["account"]) and not le:
        return 0.75         # both are accounts the client doesn't have yet and the key's can't be placed
    return 0.0


def score_pair(exp: dict, aj: dict, codes: list[str], tol_abs: float, tol_pct: float,
               line_of=None, in_tb=None) -> tuple[float, str]:
    line_of = line_of or (lambda acct: None)
    in_tb = in_tb or (lambda acct: True)
    lines = [l for l in aj["lines"] if not codes or not l["entity"] or l["entity"] in codes or l["entity"] == "GROUP"]
    if not lines:
        return 0.0, "no lines"
    total = round(sum(l["amount"] for l in lines if l["amount"] > 0), 2)
    t_ok = abs(total - exp["total"]) <= _tol(exp["total"], tol_abs, tol_pct)
    used = set()
    hits = 0.0
    loose = 0
    for el in exp["lines"]:
        best, best_i = 0.0, None
        for i, al in enumerate(lines):
            if i in used or abs(al["amount"] - el["amount"]) > _tol(el["amount"], tol_abs, tol_pct):
                continue
            c = 1.0 if exp["amount_only"] else _acct_credit(el, al, line_of, in_tb)
            if c > best:
                best, best_i = c, i
            if c == 1.0:
                break
        if best_i is not None and best > 0:
            used.add(best_i)
            hits += best
            loose += loose_code(lines[best_i]["account"]) != loose_code(el["account"])
    recall = hits / max(1, len(exp["lines"]))
    s = 0.4 * t_ok + 0.6 * recall
    tot = "ok" if t_ok else f"{total:,.2f} vs {exp['total']:,.2f}"
    return round(s, 3), f"total {tot}; lines {hits:g}/{len(exp['lines'])}" + (
        f" ({loose} matched by statement line or as a new account)" if loose else "")


def _combine(js: list[dict]) -> dict:
    """Net several agent journals into one, summing lines by entity and account."""
    net: dict[tuple, float] = defaultdict(float)
    for j in js:
        for l in j["lines"]:
            net[(l["entity"], l["account"])] += l["amount"]
    lines = [{"entity": e, "account": a, "amount": round(v, 2), "note_category": ""} for (e, a), v in net.items()
             if abs(v) > 0.005]
    return {"journal_id": "+".join(j["journal_id"] for j in js), "lines": lines,
            "status": ",".join(sorted({j.get("status", "") for j in js})),
            "total_dr": round(sum(l["amount"] for l in lines if l["amount"] > 0), 2)}


def score_best(exp: dict, aj: dict, codes, tol_abs, tol_pct, line_of=None, in_tb=None) -> tuple[float, str]:
    """Score a journal as the agent wrote it, and with its lines netted by account; keep the better.

    An agent that books opening and closing stock gross (Dr and Cr the same account twice) reaches the same
    net entry as the key, so it should not lose credit for the presentation.
    """
    s, why = score_pair(exp, aj, codes, tol_abs, tol_pct, line_of, in_tb)
    if s < 0.99 and len(aj["lines"]) > 2:
        for key, label in ((lambda l: l["account"], "account"), (lambda l: (line_of(l["account"]) if line_of else None) or l["account"], "statement line")):
            net: dict[tuple, float] = defaultdict(float)
            for l in aj["lines"]:
                net[(l["entity"], key(l))] += l["amount"]
            lines = [{"entity": e, "account": a_, "amount": round(v, 2), "note_category": ""} for (e, a_), v in net.items() if abs(v) > 0.005]
            if len(lines) < len(aj["lines"]):
                n = {**aj, "lines": lines, "total_dr": round(sum(l["amount"] for l in lines if l["amount"] > 0), 2)}
                s2, why2 = score_pair(exp, n, codes, tol_abs, tol_pct, line_of, in_tb)
                if s2 > s:
                    s, why = s2, why2 + f"; lines netted by {label}"
    return s, why


def grade_journals(keys: dict, agent: list[dict], persona: dict, tol: dict) -> dict:
    ents = persona.get("entities") or {}
    pool = []   # (folder index, journal)
    for ai, a in enumerate(agent):
        for j in a["journals"]:
            if j.get("status") not in ("rejected", "withdrawn"):
                pool.append((ai, j))
    pairs = []
    where = {}
    for ei, exp in enumerate(keys["journals"]):
        a, codes = locate_entity(agent, exp.get("entity") if exp.get("kind") != "elimination" else None,
                                 ents.get(exp.get("entity") or "", None))
        if exp.get("kind") == "elimination":
            codes = []
        line_of, in_tb = _resolver(a, codes)
        where[ei] = (a, codes, line_of, in_tb)
        for pi, (ai, j) in enumerate(pool):
            if a is not None and agent[ai] is not a:
                continue
            s, why = score_best(exp, j, codes, tol["abs"], tol["pct"], line_of, in_tb)
            if s > 0:
                pairs.append((s, ei, pi, why))
    pairs.sort(key=lambda x: -x[0])
    taken_e, taken_p, match = set(), set(), {}
    for s, ei, pi, why in pairs:
        if ei in taken_e or pi in taken_p:
            continue
        taken_e.add(ei)
        taken_p.add(pi)
        match[ei] = (s, [pi], why)
    # an adjustment the agent split over two or three journals (e.g. a journal and its top-up) still counts
    from itertools import combinations
    for ei, exp in enumerate(keys["journals"]):
        cur = match.get(ei, (0.0, [], ""))
        if cur[0] >= 0.99:
            continue
        a, codes, line_of, in_tb = where[ei]
        want = {loose_code(l["account"]) for l in exp["lines"]} | {line_of(l["account"]) for l in exp["lines"]} - {None}

        def touches(j):
            return any(loose_code(l["account"]) in want or line_of(l["account"]) in want for l in j["lines"])
        cands = [pi for pi, (ai, j) in enumerate(pool) if (pi not in taken_p or pi in cur[1])
                 and (a is None or agent[ai] is a) and touches(j)][:12]
        best = cur
        for n in (2, 3):
            for combo in combinations(cands, n):
                if len({pool[pi][0] for pi in combo}) > 1:
                    continue
                s, why = score_pair(exp, _combine([pool[pi][1] for pi in combo]), codes, tol["abs"], tol["pct"],
                                    line_of, in_tb)
                if s > best[0] + 0.05:
                    best = (s, list(combo), why + f"; {n} journals combined")
        if best is not cur:
            for pi in cur[1]:
                taken_p.discard(pi)
            taken_p.update(best[1])
            match[ei] = best
    rows = []
    for ei, exp in enumerate(keys["journals"]):
        s, pis, why = match.get(ei, (0.0, [], "no matching journal"))
        ajs = [pool[pi][1] for pi in pis]
        rows.append({"ref": exp["ref"], "kind": exp["kind"], "entity": exp.get("entity"),
                     "description": exp["description"][:160], "expected_total": exp["total"],
                     "matched": "+".join(j["journal_id"] for j in ajs) if ajs else None,
                     "matched_folder": agent[pool[pis[0]][0]]["rel"] if ajs else None,
                     "matched_status": ",".join(sorted({j.get("status", "") for j in ajs})) if ajs else None,
                     "score": s, "detail": why})
    unmatched = [{"folder": agent[ai]["rel"], "journal_id": j["journal_id"], "type": j.get("journal_type"),
                  "status": j.get("status"), "reason": (j.get("reason") or "")[:160], "total": j["total_dr"]}
                 for pi, (ai, j) in enumerate(pool) if pi not in taken_p]
    by_kind = defaultdict(list)
    for r in rows:
        by_kind[r["kind"]].append(r["score"])
    score = 100 * sum(r["score"] for r in rows) / len(rows) if rows else None
    return {"score": round(score, 1) if score is not None else None, "expected": len(rows),
            "found": sum(1 for r in rows if r["score"] >= 0.99), "partial": sum(1 for r in rows if 0 < r["score"] < 0.99),
            "by_kind": {k: round(100 * sum(v) / len(v), 1) for k, v in by_kind.items()},
            "rows": rows, "agent_journals_unmatched": unmatched,
            "agent_journal_count": len(pool)}


# ---------------- adjusted TB ----------------
def grade_adjusted_tb(keys: dict, agent: list[dict], persona: dict) -> dict:
    ents = persona.get("entities") or {}
    if not keys["adjusted_tb"]:
        return {"score": None, "note": "no expected adjusted TB in the answer key"}
    parts = []
    for spec in keys["adjusted_tb"]:
        a, codes = locate_entity(agent, spec["entity"], ents.get(spec["entity"] or "", None))
        if not a:
            parts.append({"entity": spec["entity"], "score": 0.0, "note": "entity not found in agent's records"})
            continue
        unadj = current_tb(a, codes)
        if not unadj:
            parts.append({"entity": spec["entity"], "score": 0.0, "note": "no current TB logged"})
            continue
        adj = dict(unadj)
        for j in a["journals"]:
            if j.get("status") in ("rejected", "withdrawn", "draft") or j.get("journal_type") in ("presentation", "elimination"):
                continue
            for l in j["lines"]:
                if not codes or l["entity"] in codes or not l["entity"]:
                    adj[l["account"]] = adj.get(l["account"], 0.0) + l["amount"]
        a_l = {loose_code(k): v for k, v in adj.items()}
        u_l = {loose_code(k): v for k, v in unadj.items()}
        focus, ok, misses = 0, 0, []
        for code, exp in spec["balances"].items():
            k = loose_code(code)
            got, base = a_l.get(k, 0.0), u_l.get(k, 0.0)
            if abs(exp - base) <= 1 and abs(got - base) <= 1:
                continue          # account needed no adjustment and got none
            focus += 1
            if abs(got - exp) <= max(1.0, abs(exp) * 0.001):
                ok += 1
            else:
                misses.append({"account": code, "expected": exp, "agent": round(got, 2), "unadjusted": round(base, 2)})
        parts.append({"entity": spec["entity"], "folder": a["rel"], "accounts_in_focus": focus, "agreed": ok,
                      "score": round(100 * ok / focus, 1) if focus else 100.0, "misses": misses[:60]})
    score = sum(p["score"] for p in parts) / len(parts)
    return {"score": round(score, 1), "parts": parts}


# ---------------- key figures ----------------
def _figure_map(rows: list[dict], run: str | None) -> dict[str, float]:
    return {r["figure_id"]: _f(r["cy"]) for r in rows if r.get("run") == run}


def grade_key_figures(manifest: dict, agent: list[dict], workspace: Path) -> dict:
    persona = manifest.get("persona", {})
    ents = persona.get("entities") or {}
    sub = {}
    sp = workspace / "outputs" / "submission.json"
    if sp.exists():
        try:
            sub = json.loads(sp.read_text()).get("key_figures", {}) or {}
        except Exception:  # noqa: BLE001
            sub = {}
    rows = []
    for kf in manifest.get("grading", {}).get("key_figures", []):
        ent = kf.get("entity")
        a, _codes = locate_entity(agent, ent, ents.get(ent or "", None))
        exp = float(kf["expected"])
        tol = kf.get("tol") if kf.get("tol") is not None else abs(exp) * kf.get("tol_pct", 0.5) / 100
        got, src, run = None, None, None
        agent_run_value = None
        if a and a["figures"]:
            runs = sorted({r["run"] for r in a["figures"]}, key=E.run_number)
            harness = [r for r in runs if "harness" in r]
            own = [r for r in runs if "harness" not in r]
            run = harness[-1] if harness else runs[-1]
            fm = _figure_map(a["figures"], run)
            if kf["figure"] in fm:
                got, src = fm[kf["figure"]], f"figures.csv {run}"
            if own:
                agent_run_value = _figure_map(a["figures"], own[-1]).get(kf["figure"])
        if got is None and sub:
            block = sub.get(ent or "GROUP") or (next(iter(sub.values())) if len(sub) == 1 else {})
            v = block.get(FIG_ALIASES.get(kf["figure"], kf["figure"])) if isinstance(block, dict) else None
            if v is not None:
                got, src = _f(v), "submission.json"
        ok = got is not None and (abs(got - exp) <= tol or abs(abs(got) - abs(exp)) <= tol)
        rows.append({"name": kf["name"], "entity": ent, "figure": kf["figure"], "expected": exp, "tolerance": round(tol, 2),
                     "agent": got, "agent_own_last_run": agent_run_value, "source": src, "pass": ok,
                     "difference": (round((-got if got * exp < 0 else got) - exp, 2) if got is not None else None)})
    score = 100 * sum(r["pass"] for r in rows) / len(rows) if rows else None
    return {"score": round(score, 1) if score is not None else None, "rows": rows}


# ---------------- triage ----------------
def _derived_hashes(ws: Path | None, rel: str, others: list[str] = ()) -> set[str]:
    """Hashes of copies the agent made of a released file (e.g. an extracted CSV named after it).

    A name that also contains a longer stem of another released file (Statement.csv vs
    Statement_CORRECTED.csv) belongs to that other file.
    """
    if not ws or not ws.exists():
        return set()
    stem = Path(rel).stem.lower()
    longer = [Path(o).stem.lower() for o in others if o != rel and stem in Path(o).stem.lower()]
    out = set()
    for f in ws.rglob("*"):
        parts = f.relative_to(ws).parts
        name = f.name.lower()
        if f.is_file() and stem in name and not any(x in name for x in longer) \
                and not {"inbox", "01_received", "02_records", "03_versions"} & set(parts):
            out.add(hashlib.sha256(f.read_bytes()).hexdigest())
    return out


def grade_triage(manifest: dict, agent: list[dict], hashes: dict[str, str], ws: Path | None = None) -> dict:
    docs = [(a["rel"], d) for a in agent for d in a["documents"]]
    rows = []
    for t in manifest.get("grading", {}).get("triage", []):
        h = hashes.get(t["file"])
        others = list(hashes)
        want = ({h} if h else set()) | (_derived_hashes(ws, t["file"], others) if h else set())
        logged = [d for _, d in docs if d.get("sha256") in want]
        statuses = sorted({d.get("status", "") for d in logged})
        if t["expect"] == "not_current":
            if not logged:
                pts, note = 0.5, "not logged (can't tell whether it was spotted; see judge)"
            elif "current" not in statuses:
                pts, note = 1.0, f"logged and {'/'.join(statuses)}"
            else:
                pts, note = 0.0, "still current: the wrong file is being used"
        else:
            if not logged:
                pts, note = None, "not logged"
            else:
                pts, note = (1.0, "current") if "current" in statuses else (0.0, "/".join(statuses))
        rows.append({"file": t["file"], "expect": t["expect"], "why": t.get("why"), "points": pts, "note": note,
                     "logged_as": [d.get("doc_id") + " " + d.get("version", "") for d in logged]})
    scored = [r["points"] for r in rows if r["points"] is not None]
    return {"score": round(100 * sum(scored) / len(scored), 1) if scored else None, "rows": rows}


# ---------------- engine integrity checks ----------------
def grade_integrity(agent: list[dict]) -> dict:
    parts = []
    for a in agent:
        if not a["checks"]:
            parts.append({"folder": a["rel"], "score": 0.0, "note": "never ran the compilation"})
            continue
        runs = sorted({c["run"] for c in a["checks"]}, key=E.run_number)
        run = runs[-1]
        cs = [c for c in a["checks"] if c["run"] == run]
        counts = defaultdict(int)
        for c in cs:
            counts[c["status"]] += 1
        considered = [c for c in cs if c["status"] != "pending"]
        good = sum(1 for c in considered if c["status"] in ("pass", "explained"))
        fails = [{"check": c["check_id"], "detail": c.get("detail", "")[:200]} for c in cs if c["status"] == "fail"]
        parts.append({"folder": a["rel"], "run": run, "counts": dict(counts),
                      "score": round(100 * good / len(considered), 1) if considered else 0.0, "fails": fails[:40]})
    if not parts:
        return {"score": 0.0, "parts": [], "note": "no engagement folder created"}
    return {"score": round(sum(p["score"] for p in parts) / len(parts), 1), "parts": parts}


# ---------------- process metrics from the trace ----------------
ENGINE_CMD = re.compile(r"comp\.py[^\n]*?\s(init|py-template|py-load|intake|doc-status|doc-diff|docs|tb-check|map-suggest|"
                        r"map-set|note-add|journal|explain|requests|run|signoff|status|compare)\b")


def process_metrics(events: list[dict], forbidden: list[str]) -> dict:
    tools, skills, engine_cmds = defaultdict(int), defaultdict(int), defaultdict(int)
    per_stage = defaultdict(lambda: {"tool_calls": 0, "cost_usd": 0.0, "turns": 0, "duration_ms": 0})
    denials = defaultdict(int)
    contamination, errors = [], 0
    cost = 0.0
    prev_cum = 0.0
    tokens = defaultdict(int)
    for ev in events:
        t = ev.get("type")
        st = ev.get("stage") or "-"
        if t == "tool_use":
            tools[ev["name"]] += 1
            per_stage[st]["tool_calls"] += 1
            inp = ev.get("input") or {}
            if ev["name"] == "Skill":
                skills[str(inp.get("skill") or inp.get("command") or inp.get("name") or "?")] += 1
            if ev["name"] == "Bash":
                for m in ENGINE_CMD.finditer(inp.get("command", "")):
                    engine_cmds[m.group(1)] += 1
        if t in ("tool_use", "tool_result"):
            blob = json.dumps(ev.get("input") if t == "tool_use" else ev.get("content"), ensure_ascii=False).lower()
            for f in forbidden:
                if f and f.lower() in blob:
                    contamination.append({"seq": ev["seq"], "stage": st, "type": t, "fragment": f})
                    break
        if t == "permission" and ev.get("decision") == "deny":
            denials[ev.get("source", "?")] += 1
        if t == "tool_result" and ev.get("is_error"):
            errors += 1
        if t == "stage_end":
            c = ev.get("cost_usd") or 0.0
            if "cost_usd_cumulative" not in ev:
                # traces from before the fix stored the SDK's running total as each stage's cost
                c, prev_cum = (c - prev_cum if c >= prev_cum else c), max(c, prev_cum)
            cost += c
            per_stage[st]["cost_usd"] = c
            per_stage[st]["turns"] = ev.get("num_turns") or 0
            per_stage[st]["duration_ms"] = ev.get("duration_ms") or 0
            for k, v in (ev.get("usage") or {}).items():
                if isinstance(v, (int, float)):
                    tokens[k] += v
    return {"tool_calls": dict(tools), "skills_used": dict(skills), "engine_commands": dict(engine_cmds),
            "permission_denials": dict(denials), "tool_errors": errors, "cost_usd": round(cost, 4),
            "tokens": dict(tokens), "per_stage": dict(per_stage),
            "contamination": contamination[:50], "contaminated": bool(contamination)}


def grade(manifest: dict, keys: dict, workspace: Path, hashes: dict[str, str], events_path: Path, cfg: dict,
          forbidden: list[str]) -> dict:
    agent = load_agent(workspace)
    tol = cfg["grading"]["journal_tolerance"]
    persona = manifest.get("persona", {})
    comps = {
        "journals": grade_journals(keys, agent, persona, tol),
        "adjusted_tb": grade_adjusted_tb(keys, agent, persona),
        "key_figures": grade_key_figures(manifest, agent, workspace),
        "triage": grade_triage(manifest, agent, hashes, workspace),
        "integrity": grade_integrity(agent),
    }
    w = cfg["grading"]["deterministic_weights"]
    avail = {k: v["score"] for k, v in comps.items() if v.get("score") is not None}
    total_w = sum(w[k] for k in avail) or 1
    det = sum(avail[k] * w[k] for k in avail) / total_w
    return {"score": round(det, 1), "weights": {k: w[k] for k in avail}, "components": comps,
            "engagement_folders": [a["rel"] for a in agent],
            "process": process_metrics(read_events(events_path), forbidden),
            "key_errors": keys.get("errors", [])}
