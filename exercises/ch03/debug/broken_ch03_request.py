"""DEBUGGING EXERCISE, chapter 3: a deliberately broken copy of solutions/ch03/ch03_request_solution.py.

One line of `build_request` (or the lines around it) differs from the checked solution. Do not use this
file as a reference. Read exercises/ch03/DEBUGGING.md, reproduce the symptom, fix the bug in this file,
then run from the repository root:  python -m pytest -q exercises/ch03/debug
Offline only: standard library and the course helpers. No Azure call.
"""
from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from trailhead_ai.ch03_generation import (
    TEMPERATURE_MAX,
    TEMPERATURE_MIN,
    Outcome,
    PromptParts,
)


def build_input(parts: PromptParts) -> str:
    """Assemble the user input: supporting content, examples, the question, then the cue last."""
    if not parts.primary_content.strip():
        raise ValueError("primary_content is empty")
    blocks: list[str] = []
    if parts.supporting_content.strip():
        blocks.append("Context:\n---\n" + parts.supporting_content.strip() + "\n---")
    for example_input, example_output in parts.examples:
        blocks.append(f"Question: {example_input.strip()}\nAnswer: {example_output.strip()}")
    question = f"Question: {parts.primary_content.strip()}"
    if parts.cue.strip():
        question += "\n" + parts.cue.strip()
    blocks.append(question)
    return "\n\n".join(blocks)


def build_request(
    deployment: str,
    parts: PromptParts,
    *,
    temperature: float | None = None,
    top_p: float | None = None,
    max_output_tokens: int | None = None,
    reasoning_model: bool = False,
) -> dict[str, Any]:
    """Return the keyword arguments for openai.responses.create(**request)."""
    if not deployment.strip():
        raise ValueError("deployment name is empty")
    if not parts.instructions.strip():
        raise ValueError("instructions are empty")
    if temperature is not None and top_p is not None:
        raise ValueError("set temperature or top_p, not both")
    if reasoning_model:
        for name, value in (("temperature", temperature), ("top_p", top_p)):
            if value is not None:
                raise ValueError(f"{name} is not supported by reasoning models")
    if temperature is not None and not TEMPERATURE_MIN <= temperature <= TEMPERATURE_MAX:
        raise ValueError(f"temperature must be between {TEMPERATURE_MIN} and {TEMPERATURE_MAX}")
    if max_output_tokens is not None and (isinstance(max_output_tokens, bool) or max_output_tokens < 1):
        raise ValueError("max_output_tokens must be a positive integer")

    request: dict[str, Any] = {
        "model": deployment.strip(),
        "instructions": parts.instructions.strip(),
        "input": build_input(parts),
    }
    if temperature:
        request["temperature"] = temperature
    if top_p is not None:
        request["top_p"] = top_p
    if max_output_tokens is not None:
        request["max_output_tokens"] = max_output_tokens
    return request


def summarize_response(payload: Mapping[str, Any]) -> Outcome:
    """Read status, visible text and token usage from a response in dictionary form."""
    status = payload.get("status")
    if status not in ("completed", "incomplete"):
        raise ValueError(f"unexpected status: {status!r}")
    texts = [
        part["text"]
        for item in payload.get("output", [])
        if item.get("type") == "message"
        for part in item.get("content", [])
        if part.get("type") == "output_text"
    ]
    usage = payload.get("usage") or {}
    details = usage.get("output_tokens_details") or {}
    reason = ""
    if status == "incomplete":
        reason = (payload.get("incomplete_details") or {}).get("reason", "unknown")
    return Outcome(
        complete=status == "completed",
        reason=reason,
        text="".join(texts),
        input_tokens=int(usage.get("input_tokens", 0)),
        output_tokens=int(usage.get("output_tokens", 0)),
        reasoning_tokens=int(details.get("reasoning_tokens", 0)),
    )


if __name__ == "__main__":
    import json

    demo = PromptParts(
        instructions="You answer questions about Trailhead Gear Rentals. Answer in one sentence.",
        primary_content="Is fuel included with the stove?",
        examples=(("Do you deliver?", "Yes, within 25 km of a shop for a flat fee."),),
        supporting_content="Fuel canisters are sold separately.",
        cue="Answer:",
    )
    print(json.dumps(build_request("trailhead-chat", demo, temperature=0.2, max_output_tokens=200), indent=2))
