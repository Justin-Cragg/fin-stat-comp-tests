"""Stage manifests: which client files are released to the agent at each stage.

A human works an engagement as information arrives: the engagement letter and last year's
accounts first, then the trial balance and schedules, then answers to queries, corrected
files and late emails. Each engagement YAML lists its stages and the files released in each.
Files matching `withhold` (answer keys, READMEs that describe the answers) are never released.
"""
from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass, field
from pathlib import Path


def _translate(pattern: str) -> str:
    """Glob to regex for paths with forward slashes: ** crosses folders, * and ? don't, [..] is a class.

    (glob.translate does this from Python 3.13; this keeps the harness working on 3.10+.)
    """
    out, i, n = [], 0, len(pattern)
    while i < n:
        c = pattern[i]
        if pattern.startswith("**/", i):
            out.append("(?:.*/)?"); i += 3
        elif pattern.startswith("**", i):
            out.append(".*"); i += 2
        elif c == "*":
            out.append("[^/]*"); i += 1
        elif c == "?":
            out.append("[^/]"); i += 1
        elif c == "[":
            j = pattern.find("]", i + 1)
            if j == -1:
                out.append(re.escape(c)); i += 1
            else:
                body = pattern[i + 1:j]
                if body.startswith("!"):
                    body = "^" + body[1:]
                out.append("[" + body.replace("\\", "\\\\") + "]"); i = j + 1
        else:
            out.append(re.escape(c)); i += 1
    return "(?s:" + "".join(out) + r")\Z"


def _rx(pattern: str) -> re.Pattern:
    return re.compile(_translate(pattern))


def _match(rel: str, patterns: list[str]) -> bool:
    return any(_rx(p).match(rel) for p in patterns or [])


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


@dataclass
class Stage:
    index: int
    id: str
    title: str
    scenario_date: str
    prompt: str
    files: list[str] = field(default_factory=list)   # relative to the engagement source dir


@dataclass
class StagePlan:
    engagement: str
    source: Path
    stages: list[Stage]
    withheld: list[str]
    unreleased: list[str]
    problems: list[str]

    def file_hashes(self) -> dict[str, str]:
        return {rel: sha256(self.source / rel) for s in self.stages for rel in s.files}


def all_files(source: Path) -> list[str]:
    return sorted(str(p.relative_to(source).as_posix()) for p in source.rglob("*")
                  if p.is_file() and "__pycache__" not in p.parts and p.name != ".DS_Store")


def plan(manifest: dict, source: Path) -> StagePlan:
    files = all_files(source)
    withhold = manifest.get("withhold", [])
    withheld = [f for f in files if _match(f, withhold)]
    released: dict[str, str] = {}
    problems: list[str] = []
    stages: list[Stage] = []
    for i, s in enumerate(manifest["stages"], 1):
        pats = s.get("release") or []
        later = s.get("withhold_in_stage") or []
        chosen = []
        for pat in pats:
            hits = [f for f in files if _rx(pat).match(f)]
            if not hits:
                problems.append(f"stage {s['id']}: pattern {pat!r} matches no file")
            for f in hits:
                if f in withheld or _match(f, later):
                    continue
                if f in released:
                    # A wildcard pattern simply skips files that arrived earlier ("the rest of
                    # the folder"); naming the same file explicitly twice is a manifest error.
                    if released[f] != s["id"] and not any(c in pat for c in "*?["):
                        problems.append(f"{f} released twice ({released[f]} and {s['id']})")
                    continue
                released[f] = s["id"]
                chosen.append(f)
        stages.append(Stage(i, s["id"], s["title"], str(s.get("scenario_date", "")), s["prompt"].strip(),
                            sorted(chosen)))
    unreleased = [f for f in files if f not in released and f not in withheld]
    # Safety: nothing from the answer key may ever be scheduled.
    ak = manifest.get("answer_key_dir")
    for f in released:
        if ak and f.startswith(ak.rstrip("/") + "/"):
            problems.append(f"ANSWER KEY FILE SCHEDULED FOR RELEASE: {f}")
    return StagePlan(manifest["id"], source, stages, withheld, unreleased, problems)
