"""Agent backends. Each one runs a stage prompt and writes normalised events to the trace.

- agent_sdk: Claude Agent SDK (Claude Code as a library), runs locally. Default.
- mock: no model calls. Drives the plugin's engine with a scripted agent so the whole harness
  (staging, reviewer, tracing, grading, viewer) can be dry-run without an API key.
- managed_agents: placeholder for Claude Managed Agents (see README "Moving off your laptop").
"""
from __future__ import annotations


def get_backend(name: str):
    if name == "agent_sdk":
        from .agent_sdk import AgentSDKBackend
        return AgentSDKBackend
    if name == "mock":
        from .mock import MockBackend
        return MockBackend
    if name == "managed_agents":
        from .managed_agents import ManagedAgentsBackend
        return ManagedAgentsBackend
    raise SystemExit(f"Unknown backend {name!r}")
