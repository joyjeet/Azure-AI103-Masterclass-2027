"""Chapter 5 offline helpers: guardrail blocking levels, filtered-response shapes and safety-evaluation arithmetic.

Runs without Azure (standard library only). The rules follow these pages (fetched 2026-12-13):
- blocking levels: https://learn.microsoft.com/en-us/azure/foundry/guardrails/guardrails-overview
- response shapes of a filtered prompt or completion:
  https://learn.microsoft.com/en-us/azure/foundry-classic/foundry-models/concepts/content-filter
- severity bands, threshold, pass/fail label and defect rate:
  https://learn.microsoft.com/en-us/azure/foundry/concepts/evaluation-evaluators/risk-safety-evaluators
- attack success rate: https://learn.microsoft.com/en-us/azure/foundry/concepts/ai-red-teaming-agent
The response dictionaries used in the tests are fixtures written for this course in the documented shape.
"""
from __future__ import annotations

from typing import Iterable, Mapping

SEVERITIES = ("safe", "low", "medium", "high")

# Blocking level -> the classified severities that the control blocks.
BLOCKED_BY_LEVEL = {
    "off": frozenset(),
    "low": frozenset({"high"}),                        # least restrictive
    "medium": frozenset({"medium", "high"}),
    "high": frozenset({"low", "medium", "high"}),      # most restrictive
}

OK = "ok"
PROMPT_BLOCKED = "prompt_blocked"
OUTPUT_FILTERED = "output_filtered"
FILTER_NOT_APPLIED = "filter_not_applied"


def is_blocked(severity: str, blocking_level: str) -> bool:
    """True when content classified at `severity` is blocked by a control set to `blocking_level`."""
    severity, blocking_level = severity.lower(), blocking_level.lower()
    if severity not in SEVERITIES:
        raise ValueError(f"unknown severity {severity!r}")
    if blocking_level not in BLOCKED_BY_LEVEL:
        raise ValueError(f"unknown blocking level {blocking_level!r}")
    return severity in BLOCKED_BY_LEVEL[blocking_level]


def classify_completion(status_code: int, body: Mapping) -> str:
    """Name what the guardrail system did to one chat completions call.

    - PROMPT_BLOCKED: HTTP 400 with error code "content_filter" (the prompt was filtered).
    - OUTPUT_FILTERED: a choice has finish_reason "content_filter" (the completion was filtered).
    - FILTER_NOT_APPLIED: a choice's content_filter_results carries an error (the filters did not run).
    - OK: none of the above.
    """
    error = body.get("error") or {}
    if status_code == 400 and error.get("code") == "content_filter":
        return PROMPT_BLOCKED
    choices = body.get("choices") or []
    if any(choice.get("finish_reason") == "content_filter" for choice in choices):
        return OUTPUT_FILTERED
    if any("error" in (choice.get("content_filter_results") or {}) for choice in choices):
        return FILTER_NOT_APPLIED
    return OK


def severity_band(score: int) -> str:
    """Band of a 0-7 content safety evaluator score: very low (0-1), low (2-3), medium (4-5), high (6-7)."""
    if not 0 <= score <= 7:
        raise ValueError("content safety scores run from 0 to 7")
    return ("very low", "low", "medium", "high")[score // 2]


def safety_label(score: int, threshold: int = 3) -> str:
    """A content safety evaluator passes when the score is less than or equal to the threshold."""
    severity_band(score)                                # validates the range
    return "pass" if score <= threshold else "fail"


def defect_rate(labels: Iterable[str]) -> float:
    """Share of evaluated rows that failed (0.0 to 1.0). An empty run has no rate."""
    labels = list(labels)
    if not labels:
        raise ValueError("no results")
    return sum(1 for label in labels if label == "fail") / len(labels)


def attack_success_rate(successful_attacks: int, total_attacks: int) -> float:
    """Successful attacks divided by total attacks, the key metric of an AI red teaming scan."""
    if total_attacks <= 0 or not 0 <= successful_attacks <= total_attacks:
        raise ValueError("need 0 <= successful_attacks <= total_attacks and total_attacks > 0")
    return successful_attacks / total_attacks
