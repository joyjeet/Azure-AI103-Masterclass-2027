"""Chapter 3 exercise: build a Responses API request from prompt components and read the result.

Complete the three functions. Run the checks from the repository root:
    python -m pytest -q exercises/ch03
Nothing here contacts Azure. The request is a plain dictionary of keyword arguments.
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
    """Assemble the user input text. Blocks are joined by one empty line, in this order:

    1. supporting content, if any:   "Context:\n---\n<text>\n---"
    2. one block per example:        "Question: <input>\nAnswer: <output>"
    3. the primary content:          "Question: <text>", and the cue on the next line if there is one
    Strip surrounding spaces from every part. Raise ValueError("primary_content is empty") if it is blank.
    """
    raise NotImplementedError("exercise: implement build_input")


def build_request(
    deployment: str,
    parts: PromptParts,
    *,
    temperature: float | None = None,
    top_p: float | None = None,
    max_output_tokens: int | None = None,
    reasoning_model: bool = False,
) -> dict[str, Any]:
    """Return the keyword arguments for openai.responses.create(**request).

    Keys: "model" (the deployment name), "instructions", "input" (from build_input), and each of
    "temperature", "top_p", "max_output_tokens" only when a value was given.
    Raise ValueError with a message that contains the quoted words when:
    - the deployment name is blank                      -> "deployment"
    - the instructions are blank                        -> "instructions"
    - temperature and top_p are both given              -> "not both"
    - reasoning_model is True and temperature or top_p is given -> the parameter name and "reasoning"
    - temperature is outside TEMPERATURE_MIN..TEMPERATURE_MAX   -> "temperature"
    - max_output_tokens is not a positive integer       -> "max_output_tokens"
    """
    raise NotImplementedError("exercise: implement build_request")


def summarize_response(payload: Mapping[str, Any]) -> Outcome:
    """Read a response in dictionary form (see FIXTURE_COMPLETED and FIXTURE_INCOMPLETE).

    - complete: status == "completed"; any status other than "completed" or "incomplete" -> ValueError
    - reason: incomplete_details.reason for an incomplete response, otherwise ""
    - text: the text of every content part of type "output_text" in output items of type "message", joined
    - input_tokens, output_tokens from usage; reasoning_tokens from usage.output_tokens_details (0 if absent)
    """
    raise NotImplementedError("exercise: implement summarize_response")
