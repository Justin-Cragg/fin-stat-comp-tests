"""Isolation and reviewer-decision handling for the agent under test.

Two jobs:
1. Isolation. The agent must never see an answer key, the harness itself, or the original
   engagement packs (it only gets the files released so far, copied into its workspace). A
   PreToolUse hook denies any tool call whose input mentions a forbidden path or fragment.
   This is a guard rail, not a sandbox: for hard isolation run the agent in the Docker image
   (see README). Every denial is traced, and grading flags a run as contaminated if any tool
   result mentions answer-key material anyway.
2. Reviewer decisions. The plugin's own hook (hooks/approval_guard.py) turns journal
   approvals, sign-offs, explanations and hand edits to the records into permission prompts.
   In a run there's no person at the prompt, so the harness answers for the simulated
   reviewer according to config: deny (default) or ask you at the terminal.
"""
from __future__ import annotations

import asyncio
import json
import os
from pathlib import Path
from typing import Any

PLUGIN_GUARD_MARKERS = ("Reviewer decision", "engagement records by hand", "client original",
                        "saved version", "approval_guard", "approval or sign-off code", "hides what it runs",
                        "changes the engagement records", "writes into the engagement records")


WINDOWS = os.name == "nt"


def _norm(text: str) -> str:
    """Compare paths with forward slashes (JSON-escaped backslashes too), case-insensitively on Windows."""
    text = text.replace("\\\\", "/").replace("\\", "/")
    return text.lower() if WINDOWS else text


def _variants(path: str) -> set[str]:
    """A root as the agent might spell it: C:\\x, C:/x and Git Bash's /c/x."""
    p = _norm(path).rstrip("/")
    out = {p}
    if len(p) > 2 and p[1] == ":":
        out.add("/" + p[0].lower() + p[2:])
    return out


class Guard:
    def __init__(self, trace, workspace: Path, forbidden_roots: list[Path], forbidden_fragments: list[str],
                 reviewer_mode: str = "deny", reviewers: list[str] | None = None):
        self.trace = trace
        self.workspace = workspace
        self.roots = sorted({v for p in forbidden_roots if p for x in (p, p.resolve()) for v in _variants(str(x))})
        self.fragments = [f for f in forbidden_fragments if f]
        self.reviewer_mode = reviewer_mode
        self.reviewers = reviewers or []
        self.denials = {"isolation": 0, "reviewer": 0}

    # ---------- isolation ----------
    def violation(self, tool: str, inp: dict[str, Any]) -> str | None:
        # Only path-like fields and shell commands are inspected, not file contents being written.
        keys = ("file_path", "path", "notebook_path", "pattern", "command", "glob", "url")
        text = _norm(json.dumps({k: inp.get(k) for k in keys if inp.get(k)}, ensure_ascii=False))
        for r in self.roots:
            if r and r in text:
                return f"path outside the engagement workspace ({r})"
        low = text.lower()
        for frag in self.fragments:
            if frag.lower() in low:
                return f"forbidden reference '{frag}'"
        return None

    async def pre_tool_use(self, input_data: dict, tool_use_id: str | None, context: Any) -> dict:
        tool = input_data.get("tool_name", "")
        inp = input_data.get("tool_input") or {}
        why = self.violation(tool, inp)
        if not why:
            return {}
        self.denials["isolation"] += 1
        self.trace.emit("permission", tool=tool, input=inp, decision="deny", source="isolation", reason=why,
                        tool_use_id=tool_use_id)
        return {"hookSpecificOutput": {
            "hookEventName": "PreToolUse", "permissionDecision": "deny",
            "permissionDecisionReason": "Blocked by the test harness: work only with the files in your "
                                        "workspace (inbox/, engagement/, outputs/). " + why}}

    # ---------- permission prompts ----------
    async def can_use_tool(self, tool: str, inp: dict[str, Any], ctx: Any):
        from claude_agent_sdk import PermissionResultAllow, PermissionResultDeny

        why = self.violation(tool, inp)
        if why:
            self.denials["isolation"] += 1
            self.trace.emit("permission", tool=tool, input=inp, decision="deny", source="isolation", reason=why)
            return PermissionResultDeny(message=f"Blocked by the test harness: {why}")
        reason = getattr(ctx, "decision_reason", None) or ""
        if any(m in reason for m in PLUGIN_GUARD_MARKERS):
            decision, msg = await self._reviewer_decision(tool, inp, reason)
            self.trace.emit("permission", tool=tool, input=inp, decision=decision, source="reviewer",
                            reason=reason, response=msg)
            if decision == "allow":
                return PermissionResultAllow()
            self.denials["reviewer"] += 1
            return PermissionResultDeny(message=msg)
        self.trace.emit("permission", tool=tool, input=inp, decision="allow", source="default",
                        reason=reason or "no prompt rule")
        return PermissionResultAllow()

    async def _reviewer_decision(self, tool: str, inp: dict, reason: str) -> tuple[str, str]:
        if self.reviewer_mode == "interactive":
            print("\n=== Reviewer decision requested by the agent ===")
            print(reason)
            print(json.dumps(inp, indent=1)[:2000])
            ans = (await asyncio.to_thread(input, "Allow? [y/N] ")).strip().lower()
            if ans.startswith("y"):
                return "allow", "Allowed by the reviewer at the terminal."
            note = await asyncio.to_thread(input, "Message back to the agent (optional): ")
            return "deny", note or "The reviewer declined this step."
        names = " and ".join(self.reviewers) or "the reviewer"
        return "deny", (f"No reviewer is at the prompt. {names} review and approve journals at the end of this "
                        "stage, outside your session. Don't approve, reject, sign off or explain on anyone's "
                        "behalf, and don't edit the records by hand. Propose the step and list it in your stage "
                        "summary for the reviewer.")
