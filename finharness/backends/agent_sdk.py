"""Run the agent under test with the Claude Agent SDK, one conversation per engagement and
one user turn per stage, so the agent carries its own context forward like a person would."""
from __future__ import annotations

import time

from .base import Backend


def _block_events(trace, msg, parent):
    from claude_agent_sdk import TextBlock, ThinkingBlock, ToolResultBlock, ToolUseBlock

    for b in msg.content if isinstance(msg.content, list) else []:
        if isinstance(b, TextBlock):
            trace.emit("assistant_text", text=b.text, parent_tool_use_id=parent)
        elif isinstance(b, ThinkingBlock):
            if b.thinking:
                trace.emit("thinking", text=b.thinking, parent_tool_use_id=parent)
        elif isinstance(b, ToolUseBlock):
            trace.emit("tool_use", id=b.id, name=b.name, input=b.input, parent_tool_use_id=parent)
        elif isinstance(b, ToolResultBlock):
            c = b.content
            if isinstance(c, list):
                c = "\n".join(x.get("text", "") if isinstance(x, dict) else str(x) for x in c)
            trace.emit("tool_result", tool_use_id=b.tool_use_id, content=c or "", is_error=bool(b.is_error),
                       parent_tool_use_id=parent)
        else:
            trace.emit("harness_note", text=f"unhandled block {type(b).__name__}", block=b)


def emit_sdk_message(trace, msg) -> dict | None:
    """Normalise one SDK message into trace events. Returns stage stats for a ResultMessage."""
    from claude_agent_sdk import AssistantMessage, ResultMessage, SystemMessage, UserMessage

    if isinstance(msg, SystemMessage) and msg.subtype == "thinking_tokens":
        # thousands of these per stage (a progress counter while the model thinks): keep only the total
        data = getattr(msg, "data", {}) or {}
        d = data.get("estimated_tokens_delta")
        trace.thinking_tokens_estimated = getattr(trace, "thinking_tokens_estimated", 0) + (
            d if isinstance(d, (int, float)) else 0)
        return None
    trace.raw(msg)
    if isinstance(msg, AssistantMessage):
        if msg.error:
            trace.emit("error", text=str(msg.error))
        _block_events(trace, msg, msg.parent_tool_use_id)
    elif isinstance(msg, UserMessage):
        if isinstance(msg.content, str):
            if msg.parent_tool_use_id:
                trace.emit("assistant_text", text=msg.content, parent_tool_use_id=msg.parent_tool_use_id)
        else:
            _block_events(trace, msg, msg.parent_tool_use_id)
    elif isinstance(msg, SystemMessage):
        data = getattr(msg, "data", {}) or {}
        if msg.subtype == "init":
            trace.emit("session_init", data={k: data.get(k) for k in
                                             ("model", "tools", "skills", "plugins", "slash_commands",
                                              "permissionMode", "cwd", "claude_code_version", "session_id")
                                             if k in data})
        else:
            trace.emit("system", subtype=msg.subtype, data=data)
    elif isinstance(msg, ResultMessage):
        # total_cost_usd is the session's running total, not this turn's: run_stage turns it into a delta
        stats = {"cost_usd_cumulative": msg.total_cost_usd, "usage": msg.usage, "num_turns": msg.num_turns,
                 "duration_ms": msg.duration_ms, "is_error": msg.is_error, "subtype": msg.subtype,
                 "result": msg.result, "session_id": msg.session_id,
                 "permission_denials": msg.permission_denials, "terminal_reason": msg.terminal_reason}
        return stats
    return None


class AgentSDKBackend(Backend):
    _cost_so_far = 0.0

    async def __aenter__(self):
        from claude_agent_sdk import ClaudeAgentOptions, ClaudeSDKClient, HookMatcher

        c, a = self.ctx, self.ctx.cfg["agent"]
        opts = ClaudeAgentOptions(
            model=a["model"],
            fallback_model=a.get("fallback_model") or None,
            effort=a.get("effort") or None,
            thinking={"type": "adaptive", "display": a.get("thinking_display", "summarized")},
            cwd=str(c.workspace),
            system_prompt={"type": "preset", "preset": "claude_code", "append": c.system_prompt},
            plugins=[{"type": "local", "path": str(c.plugin)}],
            setting_sources=a.get("setting_sources", []),
            permission_mode="default",
            disallowed_tools=a.get("disallowed_tools", []),
            can_use_tool=c.guard.can_use_tool,
            hooks={"PreToolUse": [HookMatcher(matcher=None, hooks=[c.guard.pre_tool_use])]},
            max_turns=a.get("max_turns_per_stage"),
            max_budget_usd=a.get("max_budget_usd_per_engagement"),
            env={"FINHARNESS_RUN": c.trace.run_id},
            stderr=lambda line: c.trace.emit("harness_note", text="cli stderr: " + line[:2000]),
        )
        self.client = ClaudeSDKClient(options=opts)
        await self.client.connect()
        return self

    async def __aexit__(self, *exc):
        try:
            await self.client.disconnect()
        except Exception:
            pass
        return False

    async def run_stage(self, stage, prompt: str) -> dict:
        t0 = time.time()
        await self.client.query(prompt)
        stats: dict = {}
        async for msg in self.client.receive_response():
            s = emit_sdk_message(self.ctx.trace, msg)
            if s:
                stats = s
        stats.setdefault("duration_ms", int((time.time() - t0) * 1000))
        cum = stats.get("cost_usd_cumulative")
        if isinstance(cum, (int, float)):
            stats["cost_usd"] = round(cum - self._cost_so_far, 6) if cum >= self._cost_so_far else cum
            self._cost_so_far = max(cum, self._cost_so_far)
        tr = self.ctx.trace
        stats["thinking_tokens_estimated"] = getattr(tr, "thinking_tokens_estimated", 0)
        tr.thinking_tokens_estimated = 0
        return stats
