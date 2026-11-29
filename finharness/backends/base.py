"""Shared backend context."""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass
class RunContext:
    cfg: dict
    manifest: dict
    trace: Any            # TraceWriter
    guard: Any            # Guard
    workspace: Path
    plugin: Path          # the per-run copy of the plugin the agent uses
    system_prompt: str
    answer_key: Path | None = None   # only the mock oracle may read it; never the real agent
    mock_mode: str = "oracle"
    extra: dict = field(default_factory=dict)


class Backend:
    def __init__(self, ctx: RunContext):
        self.ctx = ctx

    async def __aenter__(self):
        return self

    async def __aexit__(self, *exc):
        return False

    async def run_stage(self, stage, prompt: str) -> dict:   # returns stage stats
        raise NotImplementedError
