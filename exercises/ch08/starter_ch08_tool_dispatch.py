"""Chapter 8 exercise starter: answer the function calls of one model response.

Fill in dispatch_function_calls. Run the tests from the repository root:

    python -m pytest -q exercises/ch08

The item shapes follow
https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/function-calling:
the response output can contain several `function_call` items (`name`, `arguments` as a JSON string, `call_id`),
and the application returns one `function_call_output` item per call with the matching `call_id`.
Standard library only. Do not call Azure.
"""
from __future__ import annotations

import json
from typing import Any, Mapping, Sequence

from trailhead_ai.ch08_agent_tools import REGISTRY, ToolRegistry, validate_arguments


def dispatch_function_calls(output_items: Sequence[Mapping[str, Any]],
                            registry: ToolRegistry = REGISTRY) -> list[dict[str, str]]:
    """Return one function_call_output item for every function_call item, in the same order.

    Each result is {"type": "function_call_output", "call_id": <same id>, "output": <JSON string>}.

    Rules:
    1. Skip items whose type is not "function_call".
    2. Unknown tool name: output {"error": "unknown tool '<name>'"}.
    3. Arguments that are not valid JSON: output {"error": "arguments are not valid JSON"}.
    4. Arguments that fail validate_arguments(schema, arguments): output {"error": "<problems joined by '; '>"}
       and do NOT run the function.
    5. Otherwise run the function with the arguments and output its return value.
    Never raise for rules 2 to 4: the model needs an output for every call_id.
    """
    raise NotImplementedError("TODO: implement dispatch_function_calls")
