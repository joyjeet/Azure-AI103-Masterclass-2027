"""Chapter 5 exercise solution: an approval gate for agent tool calls that writes an audit record.

The two settings follow the MCP tool reference of Foundry Agent Service
(https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/model-context-protocol):
- allowed_tools: omitted or an empty list means ALL tools of the server; a nonempty list restricts access.
- require_approval: "always" (also the default), "never", {"never": [...]} or {"always": [...]}.
The audit record is this course's design. The documentation asks you to log approvals and tool calls.
"""
from __future__ import annotations

from typing import Callable, Mapping, Sequence

EXECUTED = "executed"
DENIED = "denied"
NOT_ALLOWED = "not_allowed"


def tool_allowed(allowed_tools: Sequence[str] | None, tool_name: str) -> bool:
    if not allowed_tools:                    # None or [] allows every tool the server exposes
        return True
    return tool_name in allowed_tools


def needs_approval(require_approval: str | Mapping[str, Sequence[str]] | None, tool_name: str) -> bool:
    if require_approval is None or require_approval == "always":
        return True
    if require_approval == "never":
        return False
    if isinstance(require_approval, Mapping) and len(require_approval) == 1:
        if "never" in require_approval:      # the listed tools skip approval, every other tool needs it
            return tool_name not in require_approval["never"]
        if "always" in require_approval:     # only the listed tools need approval
            return tool_name in require_approval["always"]
    raise ValueError(f"unsupported require_approval value: {require_approval!r}")


def review_tool_call(call: Mapping, config: Mapping, approver: Callable[[Mapping], bool],
                     trace_id: str, timestamp: str) -> dict:
    """Decide one proposed tool call and return the audit record for it.

    call: {"id": approval request id, "server_label": ..., "name": tool name, "arguments": {...}}
    config: {"allowed_tools": [...] or None, "require_approval": ...}
    approver: asked only when the tool is allowed and approval is required.
    """
    name = call["name"]
    record = {
        "trace_id": trace_id,
        "timestamp": timestamp,
        "approval_request_id": call["id"],
        "server_label": call["server_label"],
        "tool": name,
        "arguments": dict(call.get("arguments") or {}),
        "approval_required": False,
        "approved": None,
    }
    if not tool_allowed(config.get("allowed_tools"), name):
        record["outcome"] = NOT_ALLOWED
        return record
    record["approval_required"] = needs_approval(config.get("require_approval"), name)
    if record["approval_required"]:
        record["approved"] = bool(approver(call))
        record["outcome"] = EXECUTED if record["approved"] else DENIED
    else:
        record["outcome"] = EXECUTED
    return record
