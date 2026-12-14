"""DEBUGGING EXERCISE, chapter 8: the fixed file. Its code is the same as solutions/ch08/ch08_tool_dispatch_solution.py.

Compare it with exercises/ch08/debug/broken_ch08_dispatch.py. Check it from the repository root:
    python -m pytest -q solutions/ch08/debug
"""
from __future__ import annotations

import json
from typing import Any, Mapping, Sequence

from trailhead_ai.ch08_agent_tools import REGISTRY, ToolRegistry, validate_arguments


def _output(call_id: str, payload: Mapping[str, Any]) -> dict[str, str]:
    return {"type": "function_call_output", "call_id": call_id, "output": json.dumps(payload)}


def dispatch_function_calls(output_items: Sequence[Mapping[str, Any]],
                            registry: ToolRegistry = REGISTRY) -> list[dict[str, str]]:
    """Return one function_call_output item for every function_call item, in the same order.

    Items of any other type (message, file_search_call, ...) are skipped. A problem never raises: it becomes an
    {"error": "..."} payload, so the model can explain it and the conversation is not left without an output.
    """
    results: list[dict[str, str]] = []
    for item in output_items:
        if item.get("type") != "function_call":
            continue
        call_id = item["call_id"]
        name = item.get("name", "")
        if name not in registry:
            results.append(_output(call_id, {"error": f"unknown tool '{name}'"}))
            continue
        schema, function = registry[name]
        try:
            arguments = json.loads(item.get("arguments") or "{}")
        except json.JSONDecodeError:
            results.append(_output(call_id, {"error": "arguments are not valid JSON"}))
            continue
        if not isinstance(arguments, dict):
            results.append(_output(call_id, {"error": "arguments must be a JSON object"}))
            continue
        problems = validate_arguments(schema, arguments)
        if problems:
            results.append(_output(call_id, {"error": "; ".join(problems)}))
            continue
        results.append(_output(call_id, function(**arguments)))
    return results
