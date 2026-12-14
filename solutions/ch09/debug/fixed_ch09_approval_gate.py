"""DEBUGGING EXERCISE, chapter 9: the fixed file. Its code is the same as solutions/ch09/ch09_approval_gate_solution.py.

Compare it with exercises/ch09/debug/broken_ch09_approval_gate.py. Check it from the repository root:
    python -m pytest -q solutions/ch09/debug
"""
from __future__ import annotations

from typing import Any, Mapping, Sequence

from trailhead_ai.ch09_orchestration import REGISTRY, ToolRegistry, approval_request_id, needs_approval


def process_tool_calls(calls: Sequence[Mapping[str, Any]],
                       approvals: Sequence[Mapping[str, Any]] = (),
                       registry: ToolRegistry = REGISTRY) -> dict[str, list[dict[str, Any]]]:
    """Run the calls that may run; ask for approval for the others; never run a rejected call."""
    decisions = {a["approval_request_id"]: bool(a["approve"]) for a in approvals}
    outputs: list[dict[str, Any]] = []
    pending: list[dict[str, Any]] = []
    audit: list[dict[str, Any]] = []
    used: set[str] = set()

    for call in calls:
        call_id, name, arguments = call["call_id"], call["name"], call["arguments"]
        if name not in registry:
            outputs.append({"call_id": call_id, "output": {"error": f"unknown tool '{name}'"}})
            audit.append({"call_id": call_id, "name": name, "decision": "unknown_tool"})
            continue
        _mode, function = registry[name]
        if needs_approval(name, registry):
            request_id = approval_request_id(call_id)
            if request_id not in decisions:
                pending.append({"type": "approval_request", "id": request_id,
                                "name": name, "arguments": dict(arguments)})
                audit.append({"call_id": call_id, "name": name, "decision": "pending"})
                continue
            used.add(request_id)
            if not decisions[request_id]:
                outputs.append({"call_id": call_id, "output": {"error": "rejected by reviewer"}})
                audit.append({"call_id": call_id, "name": name, "decision": "rejected"})
                continue
            decision = "approved"
        else:
            decision = "auto"
        outputs.append({"call_id": call_id, "output": function(**arguments)})
        audit.append({"call_id": call_id, "name": name, "decision": decision})

    ignored = [a["approval_request_id"] for a in approvals if a["approval_request_id"] not in used]
    return {"outputs": outputs, "pending": pending, "audit": audit,
            "ignored_approvals": [{"approval_request_id": i} for i in ignored]}
