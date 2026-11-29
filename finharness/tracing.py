"""Trace capture: every message, reasoning summary, tool call, permission decision and file
the agent writes, per stage, as one JSON-lines file per engagement.

Event schema (one JSON object per line; `type` decides the other fields):
  run_start        run_id, engagement, model, plugin, config
  stage_start      stage, title, scenario_date, files [{path, sha256, bytes}]
  user_prompt      text
  session_init     data (tools, skills, plugins reported by Claude Code)
  assistant_text   text, parent_tool_use_id
  thinking         text (reasoning summary), parent_tool_use_id
  tool_use         id, name, input, parent_tool_use_id
  tool_result      tool_use_id, content (truncated), is_error, chars
  permission       tool, input, decision (allow|deny), source (guard|isolation|reviewer|default), reason
  file_change      path, op (added|modified|deleted), bytes, sha256, snapshot
  reviewer_action  action, journal_id, by, result
  harness_note     text
  stage_end        stage, cost_usd, usage, num_turns, duration_ms, is_error, result
  error            text
  run_end          status
"""
from __future__ import annotations

import dataclasses
import hashlib
import json
import shutil
import time
from pathlib import Path
from typing import Any

MAX_RESULT_CHARS = 30000
TEXT_SUFFIXES = {".md", ".txt", ".csv", ".json", ".html", ".htm", ".py", ".yaml", ".yml", ".eml", ".log", ".css", ".tsv"}


def _jsonable(o: Any) -> Any:
    if dataclasses.is_dataclass(o) and not isinstance(o, type):
        return {k: _jsonable(v) for k, v in dataclasses.asdict(o).items()}
    if isinstance(o, dict):
        return {str(k): _jsonable(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_jsonable(v) for v in o]
    if isinstance(o, (str, int, float, bool)) or o is None:
        return o
    return repr(o)


class TraceWriter:
    def __init__(self, out_dir: Path, run_id: str, engagement: str):
        self.dir = out_dir
        self.dir.mkdir(parents=True, exist_ok=True)
        self.run_id, self.engagement = run_id, engagement
        self.events_path = self.dir / "events.jsonl"
        self.raw_path = self.dir / "raw_messages.jsonl"
        self.seq = 0
        self.stage: str | None = None
        self._f = self.events_path.open("a", encoding="utf-8")
        self._raw = self.raw_path.open("a", encoding="utf-8")

    def emit(self, type_: str, **fields: Any) -> dict:
        self.seq += 1
        ev = {"seq": self.seq, "ts": round(time.time(), 3), "run_id": self.run_id,
              "engagement": self.engagement, "stage": self.stage, "type": type_}
        ev.update(_jsonable(fields))
        if ev.get("type") == "tool_result" and isinstance(ev.get("content"), str):
            ev["chars"] = len(ev["content"])
            if len(ev["content"]) > MAX_RESULT_CHARS:
                ev["content"] = ev["content"][:MAX_RESULT_CHARS] + f"\n...[truncated {ev['chars'] - MAX_RESULT_CHARS} chars]"
        self._f.write(json.dumps(ev, ensure_ascii=False) + "\n")
        self._f.flush()
        return ev

    def raw(self, msg: Any) -> None:
        self._raw.write(json.dumps({"stage": self.stage, "ts": time.time(), "kind": type(msg).__name__,
                                    "msg": _jsonable(msg)}, ensure_ascii=False) + "\n")
        self._raw.flush()

    def close(self) -> None:
        self._f.close()
        self._raw.close()


# ---------------- workspace file snapshots ----------------
def scan(root: Path, skip: tuple[str, ...] = ("inbox",)) -> dict[str, tuple[str, int]]:
    out = {}
    for p in root.rglob("*"):
        if not p.is_file():
            continue
        rel = p.relative_to(root).as_posix()
        if rel.split("/")[0] in skip or "__pycache__" in rel:
            continue
        b = p.read_bytes()
        out[rel] = (hashlib.sha256(b).hexdigest(), len(b))
    return out


def snapshot_changes(trace: TraceWriter, workspace: Path, before: dict, stage_dir_name: str) -> dict:
    """Emit file_change events for everything the agent added or changed in the stage, and copy
    the changed files into the trace folder so the viewer can show them later."""
    after = scan(workspace)
    snap_root = trace.dir / "files" / stage_dir_name
    for rel, (h, n) in sorted(after.items()):
        op = "added" if rel not in before else ("modified" if before[rel][0] != h else None)
        if not op:
            continue
        dst = snap_root / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(workspace / rel, dst)
        trace.emit("file_change", path=rel, op=op, bytes=n, sha256=h,
                   snapshot=str(dst.relative_to(trace.dir).as_posix()))
    for rel in sorted(set(before) - set(after)):
        trace.emit("file_change", path=rel, op="deleted", bytes=0, sha256="", snapshot="")
    return after


def read_events(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
