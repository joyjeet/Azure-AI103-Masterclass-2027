"""Chapter 5 exercise starter: an approval gate for agent tool calls that writes an audit record.

Fill in the three functions. Run the tests from the repository root:

    python -m pytest -q exercises/ch05

The two settings follow the MCP tool reference of Foundry Agent Service
(https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/model-context-protocol):
- allowed_tools: omitted or an empty list means ALL tools of the server; a nonempty list restricts access.
- require_approval: "always" (also the default), "never", {"never": [...]} or {"always": [...]}.
Standard library only. Do not call Azure.
"""
from __future__ import annotations

from typing import Callable, Mapping, Sequence

EXECUTED = "executed"
DENIED = "denied"
NOT_ALLOWED = "not_allowed"


def tool_allowed(allowed_tools: Sequence[str] | None, tool_name: str) -> bool:
    """True when the agent may use the tool. None or an empty list allows every tool."""
    raise NotImplementedError("TODO: implement tool_allowed")


def needs_approval(require_approval: str | Mapping[str, Sequence[str]] | None, tool_name: str) -> bool:
    """True when a person must approve this tool call.

    None or "always": every call needs approval.     "never": no call needs approval.
    {"never": [names]}: the listed tools skip approval; every other tool needs it.
    {"always": [names]}: only the listed tools need approval.
    Any other value: raise ValueError.
    """
    raise NotImplementedError("TODO: implement needs_approval")


def review_tool_call(call: Mapping, config: Mapping, approver: Callable[[Mapping], bool],
                     trace_id: str, timestamp: str) -> dict:
    """Decide one proposed tool call and return the audit record for it.

    call: {"id": approval request id, "server_label": ..., "name": tool name, "arguments": {...}}
    config: {"allowed_tools": [...] or None, "require_approval": ...}

    Return a dict with exactly these keys:
      trace_id, timestamp, approval_request_id, server_label, tool, arguments,
      approval_required (bool), approved (True, False, or None when nobody was asked), outcome.
    Rules:
      1. Tool not allowed -> outcome NOT_ALLOWED, approval_required False, approved None; do not ask the approver.
      2. Allowed and approval required -> ask approver(call); outcome EXECUTED when it returns True, else DENIED.
      3. Allowed and no approval required -> outcome EXECUTED, approved None; do not ask the approver.
    """
    raise NotImplementedError("TODO: implement review_tool_call")
