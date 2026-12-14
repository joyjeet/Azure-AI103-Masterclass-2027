"""DEBUGGING EXERCISE, chapter 5: the fixed file. Its code is the same as solutions/ch05/ch05_approval_solution.py.

Compare it with exercises/ch05/debug/broken_ch05_allow_list.py. Check it from the repository root:
    python -m pytest -q solutions/ch05/debug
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
