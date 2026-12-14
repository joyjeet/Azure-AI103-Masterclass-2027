"""Chapter 3 helper: prompt components, generation parameters and response fixtures.

Everything here is data for the offline exercise. Nothing contacts Azure.
Sources (fetched 2026-12-14) are listed in labs/ch03/SOURCES.md:
- prompt components and the temperature range: "Prompt engineering techniques"
- parameters that reasoning models do not support, and the incomplete status: "Azure OpenAI reasoning models"
- request and response fields: "Use the Azure OpenAI Responses API"
"""
from __future__ import annotations

from dataclasses import dataclass

# The documented range of the temperature parameter.
TEMPERATURE_MIN = 0.0
TEMPERATURE_MAX = 2.0

# The documentation lists these as not supported by reasoning models, with exceptions it names per model.
# max_tokens belongs to the Chat Completions API; the Responses API uses max_output_tokens.
REASONING_UNSUPPORTED = (
    "temperature",
    "top_p",
    "presence_penalty",
    "frequency_penalty",
    "logprobs",
    "top_logprobs",
    "logit_bias",
    "max_tokens",
)


@dataclass(frozen=True)
class PromptParts:
    """The prompt components named in the prompt engineering article."""

    instructions: str  # what the model should do, and how
    primary_content: str  # the text the model works on (here: the customer question)
    examples: tuple[tuple[str, str], ...] = ()  # few-shot pairs: (input, desired output)
    supporting_content: str = ""  # extra context that influences the answer
    cue: str = ""  # a prefix that starts the output in the desired form


@dataclass(frozen=True)
class Outcome:
    """What an application needs to know about one response."""

    complete: bool
    reason: str  # "" when complete, otherwise incomplete_details.reason
    text: str  # visible output text; can be empty when incomplete
    input_tokens: int
    output_tokens: int
    reasoning_tokens: int

    @property
    def visible_output_tokens(self) -> int:
        return self.output_tokens - self.reasoning_tokens


# Fixtures. The field names follow the response examples in the documentation. The values are
# written by the course author for the exercise; they are NOT output captured from a model.
FIXTURE_COMPLETED = {
    "object": "response",
    "status": "completed",
    "output": [
        {"type": "reasoning", "summary": []},
        {
            "type": "message",
            "role": "assistant",
            "status": "completed",
            "content": [
                {"type": "output_text", "text": "No. Fuel canisters are sold separately.", "annotations": []}
            ],
        },
    ],
    "usage": {
        "input_tokens": 120,
        "input_tokens_details": {"cached_tokens": 0},
        "output_tokens": 210,
        "output_tokens_details": {"reasoning_tokens": 192},
        "total_tokens": 330,
    },
}

FIXTURE_INCOMPLETE = {
    "object": "response",
    "status": "incomplete",
    "incomplete_details": {"reason": "max_output_tokens"},
    "output": [{"type": "reasoning", "summary": []}],
    "usage": {
        "input_tokens": 120,
        "input_tokens_details": {"cached_tokens": 0},
        "output_tokens": 64,
        "output_tokens_details": {"reasoning_tokens": 64},
        "total_tokens": 184,
    },
}
