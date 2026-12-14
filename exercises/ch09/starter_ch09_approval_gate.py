"""Chapter 9 exercise starter: run tool calls behind an approval gate.

Fill in process_tool_calls. Run the tests from the repository root:

    python -m pytest -q exercises/ch09

The idea follows the human-in-the-loop pattern of the Microsoft Agent Framework
(https://learn.microsoft.com/en-us/agent-framework/agents/tools/tool-approval): a tool marked
"always_require" does not run until a person answers the approval request for that call.
Standard library only. Do not call Azure.
"""
from __future__ import annotations

from typing import Any, Mapping, Sequence

from trailhead_ai.ch09_orchestration import REGISTRY, ToolRegistry, approval_request_id, needs_approval


def process_tool_calls(calls: Sequence[Mapping[str, Any]],
                       approvals: Sequence[Mapping[str, Any]] = (),
                       registry: ToolRegistry = REGISTRY) -> dict[str, list[dict[str, Any]]]:
    """Return {"outputs": [...], "pending": [...], "audit": [...], "ignored_approvals": [...]}.

    A call is {"call_id": str, "name": str, "arguments": dict}.
    An approval is {"approval_request_id": str, "approve": bool}.

    For each call, in order:
    1. Unknown tool name: output {"error": "unknown tool '<name>'"}; audit decision "unknown_tool".
    2. needs_approval(name, registry) is False: run the function; audit decision "auto".
    3. Approval needed and no approval with id approval_request_id(call_id): do NOT run. Add
       {"type": "approval_request", "id": <request id>, "name": name, "arguments": <copy of arguments>}
       to "pending"; audit decision "pending"; no output.
    4. Approval needed and approve is True: run the function; audit decision "approved".
    5. Approval needed and approve is False: do NOT run. Output {"error": "rejected by reviewer"};
       audit decision "rejected".

    An output is {"call_id": <same id>, "output": <dict>}. An audit entry is
    {"call_id": ..., "name": ..., "decision": ...}. Approvals that were not used for a gated call are
    listed in "ignored_approvals" as {"approval_request_id": ...}.
    """
    raise NotImplementedError("TODO: implement process_tool_calls")
