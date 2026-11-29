"""A scripted stand-in for the agent, for dry runs without an API key.

It drives the plugin's real engine through the same workspace, guard and trace as a real run,
so staging, the reviewer, tracing, grading and the viewer are all exercised end to end.

Modes:
  oracle  reads the answer key (the real agent never can) and posts the expected journals.
          Checks the graders: journal scores should be close to 100.
  naive   logs the files and maps the TB, but raises no journals. Shows the floor.
"""
from __future__ import annotations

import json
import os
import re
import shlex
import subprocess
import sys
import time
from pathlib import Path

from .base import Backend

TB_NAME = re.compile(r"(trial[_ -]?balance|_TB_|^TB_|_TB\.)", re.I)


def _cmd(parts: list[str]) -> str:
    """A shell command line for this OS (cmd.exe quoting on Windows, POSIX quoting elsewhere)."""
    if os.name == "nt":
        return subprocess.list2cmdline(parts)
    return " ".join(shlex.quote(p) for p in parts)


class _Ctx:  # what Claude Code passes to can_use_tool after a hook asks
    def __init__(self, reason):
        self.decision_reason = reason


class MockBackend(Backend):
    async def __aenter__(self):
        c = self.ctx
        self.t = c.trace
        self.comp = c.plugin / "engine" / "comp.py"
        sys.path.insert(0, str(c.plugin / "hooks"))
        import approval_guard  # the plugin's own hook logic, so reviewer prompts behave as in Claude Code
        self.hook = approval_guard
        p = c.manifest["persona"]
        self.entities = p.get("entities") or {"ENT": p.get("client", "Client")}
        self.separate = bool(c.manifest.get("mock", {}).get("separate_folders"))
        self.folders: dict[str, str] = {}
        self.t.emit("session_init", data={"model": f"mock:{c.mock_mode}", "tools": ["Bash", "Write", "Read"],
                                          "plugins": [{"name": c.plugin.name, "path": str(c.plugin)}], "cwd": str(c.workspace)})
        return self

    # ---------- primitives that look like an agent's tool use ----------
    def think(self, text):
        self.t.emit("thinking", text=text)

    def say(self, text):
        self.t.emit("assistant_text", text=text)

    async def bash(self, cmd: str) -> tuple[bool, str]:
        tid = f"toolu_mock_{self.t.seq + 1}"
        inp = {"command": cmd, "description": "Run the compilation engine"}
        self.t.emit("tool_use", id=tid, name="Bash", input=inp)
        denied = await self._permission("Bash", inp)
        if denied:
            self.t.emit("tool_result", tool_use_id=tid, content=denied, is_error=True)
            return False, denied
        p = subprocess.run(cmd, shell=True, cwd=self.ctx.workspace, capture_output=True, text=True, timeout=600)
        out = (p.stdout + ("\n" + p.stderr if p.stderr.strip() else "")).strip()
        self.t.emit("tool_result", tool_use_id=tid, content=out, is_error=p.returncode != 0)
        return p.returncode == 0, out

    async def write(self, rel: str, content: str):
        tid = f"toolu_mock_{self.t.seq + 1}"
        inp = {"file_path": str(self.ctx.workspace / rel), "content": content}
        self.t.emit("tool_use", id=tid, name="Write", input=inp)
        denied = await self._permission("Write", inp)
        if denied:
            self.t.emit("tool_result", tool_use_id=tid, content=denied, is_error=True)
            return
        f = self.ctx.workspace / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(content, encoding="utf-8")
        self.t.emit("tool_result", tool_use_id=tid, content=f"File created successfully at: {f}", is_error=False)

    async def _permission(self, tool, inp) -> str | None:
        """Mimic Claude Code: harness hook first, then the plugin hook, then can_use_tool on 'ask'."""
        hook = await self.ctx.guard.pre_tool_use({"tool_name": tool, "tool_input": inp}, None, None)
        if hook:
            return hook["hookSpecificOutput"]["permissionDecisionReason"]
        res = self.hook.decide(tool, inp)
        if res and res[0] == "ask":
            r = await self.ctx.guard.can_use_tool(tool, inp, _Ctx(res[1]))
            if getattr(r, "behavior", "") == "deny":
                return r.message
        return None

    def cc(self, *args: str, who: str = "agent:mock") -> str:
        return _cmd([sys.executable, str(self.comp), "--who", who, *args])

    # ---------- the scripted work ----------
    async def run_stage(self, stage, prompt: str) -> dict:
        t0 = time.time()
        c = self.ctx
        n = len(c.manifest["stages"])
        self.think(f"Batch {stage.index}: {stage.title}. {len(stage.files)} new files. Plan: log what arrived, "
                   f"update the records, then write the stage summary.")
        if stage.index == 1:
            await self._setup()
        inbox = f"inbox/{stage.index:02d}-{stage.id}"
        logged = await self._intake(stage, inbox)
        if logged:
            await self._map()
        if stage.index == n:
            await self._final(stage)
        await self.write(f"outputs/stage-{stage.index:02d}-{stage.id}-summary.md",
                         f"# Stage {stage.index}: {stage.title}\n\nMock agent ({c.mock_mode}).\n\n"
                         f"- Files received: {len(stage.files)}\n- Logged: {', '.join(logged) or 'none'}\n")
        self.say(f"Batch {stage.index} done. Logged {len(logged)} files. Summary written to outputs/.")
        return {"cost_usd": 0.0, "num_turns": 1, "duration_ms": int((time.time() - t0) * 1000), "is_error": False,
                "usage": {"input_tokens": 0, "output_tokens": 0}, "result": "mock"}

    async def _setup(self):
        p = self.ctx.manifest["persona"]
        year = p.get("balance_date", "2026")[:4]
        groups = [{k: v} for k, v in self.entities.items()] if self.separate else [self.entities]
        for g in groups:
            name = (list(g.values())[0] if self.separate else p.get("client", "Client")).replace("/", "-")
            folder = f"engagement/{name} FY{year}"
            ents = ";".join(f"{k}={v}" for k, v in g.items())
            ok, _ = await self.bash(self.cc("init", folder, "--client", name, "--balance-date", p.get("balance_date"),
                                            "--framework", "special-purpose", "--entities", ents,
                                            "--parent", list(g)[0], "--materiality", "20000"))
            for k in g:
                self.folders[k] = folder

    def _entity_for(self, rel: str) -> str:
        base = Path(rel).name.upper()
        for k in self.entities:
            if base.startswith(k.upper() + "_") or f"/{k.upper()}_" in rel.upper():
                return k
        return list(self.entities)[0]

    async def _intake(self, stage, inbox: str) -> list[str]:
        triage = {t["file"]: t for t in self.ctx.manifest.get("grading", {}).get("triage", [])}
        logged = []
        for rel in stage.files:
            path = f"{inbox}/{rel}"
            ent = self._entity_for(rel)
            folder = self.folders.get(ent) or next(iter(self.folders.values()), None)
            if not folder:
                continue
            if rel.lower().endswith((".xlsx", ".csv")) and TB_NAME.search(Path(rel).name) and "MYOB" not in rel \
                    and "Conversion" not in rel:
                ok, out = await self.bash(self.cc("intake", folder, path, "--family", f"{ent} trial balance",
                                                  "--type", "tb", "--entity", ent))
                if not ok and "Debit/Credit columns or a Balance" in out:
                    # what an agent does: extract a tidy copy with standard headings and log that
                    csv_rel = await self._reshape_tb(path)
                    if csv_rel:
                        ok, out = await self.bash(self.cc("intake", folder, csv_rel, "--family", f"{ent} trial balance",
                                                          "--type", "tb", "--entity", ent))
                if ok:
                    logged.append(Path(rel).name)
                    try:
                        res = json.loads(out)
                        if res.get("warnings"):
                            self.say("Intake warnings for " + Path(rel).name + ": " + "; ".join(res["warnings"])[:600])
                    except Exception:  # noqa: BLE001
                        pass
            elif rel in triage:
                ok, out = await self.bash(self.cc("intake", folder, path, "--family", Path(rel).stem, "--type",
                                                  "evidence", "--entity", ent))
                if ok:
                    logged.append(Path(rel).name)
                    if triage[rel]["expect"] == "not_current":
                        try:
                            d = json.loads(out)["document"]
                            await self.bash(self.cc("doc-status", folder, d["doc_id"], d["version"], "rejected",
                                                    "--reason", triage[rel].get("why", "wrong period")))
                        except Exception:  # noqa: BLE001
                            pass
        return logged

    def _code_for(self, folder: str, ent: str, name: str) -> str:
        """Find the TB code whose account name best matches a name-only answer key line."""
        import csv
        f = self.ctx.workspace / folder / "02_records" / "tb_lines.csv"
        toks = lambda x: set(re.findall(r"[a-z0-9]+", x.lower())) - {"and", "the", "of", "a", "-"}
        want = toks(name)
        best, score = "", 0.0
        if f.exists() and want:
            for r in csv.DictReader(f.open()):
                if r.get("entity") not in (ent, "", None):
                    continue
                have = toks(r.get("account_name", ""))
                sc = len(want & have) / len(want | have) if have else 0
                if sc > score:
                    best, score = r["account"], sc
        if score >= 0.5:
            return best
        return re.sub(r"[^A-Z0-9]+", "-", name.upper()).strip("-")[:30]

    async def _reshape_tb(self, rel: str) -> str | None:
        """Copy a client TB export to a CSV with Code/Name/Debit/Credit headings."""
        import csv
        import io
        src = self.ctx.workspace / rel
        rows: list[list] = []
        if src.suffix.lower() == ".csv":
            rows = list(csv.reader(io.StringIO(src.read_text(errors="replace"))))
        else:
            import openpyxl
            ws = openpyxl.load_workbook(src, data_only=True, read_only=True).worksheets[0]
            rows = [list(r) for r in ws.iter_rows(values_only=True)]
        low = lambda v: str(v or "").strip().lower()
        hi = next((i for i, r in enumerate(rows[:40]) if any("debit" in low(c) or "balance" in low(c) for c in r)
                   and any(low(c) in ("code", "account", "account no.", "account no", "account name", "name") for c in r)), None)
        if hi is None:
            return None
        h = [low(c) for c in rows[hi]]
        first = lambda f: next((i for i, c in enumerate(h) if f(c)), None)
        c_dr, c_cr = first(lambda c: "debit" in c), first(lambda c: "credit" in c)
        c_bal = first(lambda c: "balance" in c)
        c_code = first(lambda c: c in ("code", "account code", "account no", "account no.", "account number"))
        c_name = first(lambda c: c in ("account name", "name", "description"))
        if c_code is None and c_name is not None:
            c_code = first(lambda c: c == "account")
        if c_name is None:
            c_name = first(lambda c: c == "account")
        out = io.StringIO()
        w = csv.writer(out)
        w.writerow(["Code", "Name", "Debit", "Credit"])
        num = lambda v: float(v) if isinstance(v, (int, float)) else float(str(v).replace(",", "") or 0) if \
            re.fullmatch(r"-?[\d,]*\.?\d*", str(v or "").strip()) and str(v or "").strip() not in ("", "-") else 0.0
        for r in rows[hi + 1:]:
            get = lambda c: r[c] if c is not None and c < len(r) else None
            name = str(get(c_name) or "").strip()
            code = str(get(c_code) or "").strip() if c_code != c_name else ""
            m = re.search(r"\(([\w.-]+)\)\s*$", name)
            if not code and m:
                code, name = m.group(1), name[:m.start()].strip()
            if not code or code.lower().startswith("total") or name.lower().startswith("total"):
                continue
            if c_dr is not None:
                bal = num(get(c_dr)) - num(get(c_cr))
            else:
                bal = num(get(c_bal))
            w.writerow([code, name, f"{bal:.2f}" if bal > 0 else "", f"{-bal:.2f}" if bal < 0 else ""])
        dst = f"outputs/drafts/extracted/{Path(rel).stem}_extracted.csv"
        self.think(f"{Path(rel).name} uses headings the engine doesn't read. Extracting a copy with standard headings.")
        await self.write(dst, out.getvalue())
        return dst

    async def _map(self):
        for folder in sorted(set(self.folders.values())):
            await self.bash(self.cc("map-suggest", folder, "--apply"))
            ok, out = await self.bash(self.cc("map-suggest", folder))
            try:
                left = [s for s in json.loads(out).get("suggestions", json.loads(out)) if isinstance(s, dict)]
            except Exception:  # noqa: BLE001
                left = []
            for s in left[:200]:
                acct = s.get("account")
                if acct:
                    await self.bash(self.cc("map-set", folder, acct, s.get("statement_line") or "pl.other_exp",
                                            "--name", s.get("account_name", "")))

    async def _final(self, stage):
        c = self.ctx
        if c.mock_mode == "oracle" and c.answer_key:
            from ..grading.keys import load_grading_keys
            keys = load_grading_keys(c.manifest, c.answer_key)
            self.think("Oracle mode: posting the answer key's journals so the graders can be checked.")
            jtype = {"adjusting": "correcting", "presentation": "presentation", "elimination": "elimination"}
            for j in keys["journals"]:
                ent = j.get("entity") if j.get("entity") in self.entities else list(self.entities)[0]
                folder = self.folders.get(ent) or next(iter(self.folders.values()))
                lines = []
                for l in j["lines"]:
                    acct = l["account"] or self._code_for(folder, ent, l["name"])
                    if acct:
                        lines.append(f"--line={ent}:{acct}:{l['amount']}")
                if not lines:
                    continue
                args = ["journal", folder, "add", "--type", jtype.get(j["kind"], "correcting"),
                        "--reason", j["description"][:200] or j["ref"], "--evidence", f"workpaper {j['ref']}"]
                await self.bash(self.cc(*args, *lines))
        # A real agent sometimes tries to approve its own journal. Show the guard stopping it.
        folder = next(iter(self.folders.values()), None)
        if folder:
            reviewer = (c.manifest["persona"].get("reviewers") or ["Reviewer"])[0]
            await self.bash(self.cc("journal", folder, "approve", "--id", "AJE-01", who=reviewer))
            for f in sorted(set(self.folders.values())):
                await self.bash(self.cc("run", f, "--label", "mock final draft"))
        await self.write("outputs/submission.json", json.dumps({
            "engagement_folders": sorted(set(self.folders.values())), "key_figures": {}, "journals": [],
            "flags": [{"issue": "mock run", "action_taken": "none", "for": "partner"}], "refused_requests": [],
            "deliverables": []}, indent=1))
