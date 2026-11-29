"""Placeholder backend for Claude Managed Agents.

The harness is built so the agent loop is the only part that changes when the agent moves to
Anthropic-hosted sessions. A Managed Agents backend would:

1. Create the agent once (model, system prompt from prompts.system_prompt, the plugin's skills
   uploaded as Skills, bash/file tools) and store its id in config.
2. Per engagement, create a session whose container mounts the workspace (released files are
   uploaded per stage with the Files API, so later batches stay hidden until their stage).
3. Per stage, send the stage message as a user.message and stream session events, mapping
   agent messages, thinking, tool_use and tool_result events into the same trace events the
   Agent SDK backend writes (see tracing.py), so the viewer and graders need no change.
4. Handle reviewer decisions with the session's tool-confirmation flow (always_ask permission
   policy on the engine's approve/signoff/explain commands) using guard.Guard's policy.
5. At the end, download the container's engagement/ and outputs/ folders into the run's
   workspace_final/ so the deterministic graders read the plugin records as they do locally.

Not implemented yet: run with backend agent_sdk locally, then port when the API key and
Managed Agents access are in place.
"""
from __future__ import annotations

from .base import Backend


class ManagedAgentsBackend(Backend):
    async def __aenter__(self):
        raise SystemExit("The managed_agents backend is a design stub. Use backend: agent_sdk (or mock) for now. "
                         "See finharness/backends/managed_agents.py for the porting plan.")
