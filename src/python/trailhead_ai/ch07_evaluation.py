"""Chapter 7 offline helpers: evaluation arithmetic and observability arithmetic without Azure.

Standard library only. Nothing here calls Azure or a model. Each function mirrors a definition
or a response shape from the documentation:

- f1_score:            precision, recall and F1 over shared words (the F1 Score evaluator's definition).
- unsupported_numbers: a tiny deterministic check for numbers that are not in the context.
                       It is a teaching stand-in, NOT the Groundedness evaluator (that one uses a judge model).
- usage_totals:        token analytics from the `usage` object of Responses API results.
- estimate_cost:       tokens times a price you supply (prices change; none are stored here).
- time_to_last_token:  the documented latency formula TTLT = TTFT + TBT x tokens generated.
- latency_breakdown:   per-step share of a trace, from spans with a start and an end time.
- indexer_health:      a verdict from the documented Get Indexer Status response shape.

The reflection loop and the pass-rate calculation are the chapter exercise (exercises/ch07, solutions/ch07).
"""
from __future__ import annotations

import re
from collections import Counter


def _words(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+(?:\.[0-9]+)?", text.lower())


def f1_score(response: str, ground_truth: str) -> dict[str, float]:
    """Token-overlap precision, recall and F1 between a response and the ground truth.

    Precision = shared words / words in the response.
    Recall    = shared words / words in the ground truth.
    F1        = harmonic mean of the two (0.0 when nothing is shared).
    """
    response_words = _words(response)
    truth_words = _words(ground_truth)
    shared = sum((Counter(response_words) & Counter(truth_words)).values())
    if shared == 0:
        return {"precision": 0.0, "recall": 0.0, "f1": 0.0}
    precision = shared / len(response_words)
    recall = shared / len(truth_words)
    return {"precision": precision, "recall": recall, "f1": 2 * precision * recall / (precision + recall)}


def unsupported_numbers(response: str, context: str) -> list[str]:
    """Numbers that appear in the response but nowhere in the context, in order of appearance.

    A fabricated price or percentage is the cheapest fabrication to catch. This check finds
    nothing else: a wrong sentence without a number passes it.
    """
    in_context = set(re.findall(r"\d+(?:\.\d+)?", context))
    missing: list[str] = []
    for number in re.findall(r"\d+(?:\.\d+)?", response):
        if number not in in_context and number not in missing:
            missing.append(number)
    return missing


def usage_totals(usages: list[dict]) -> dict[str, int]:
    """Add up the `usage` objects of several Responses API results.

    Documented shape: {"input_tokens", "input_tokens_details": {"cached_tokens"},
    "output_tokens", "output_tokens_details": {"reasoning_tokens"}}. Reasoning tokens are part
    of the output tokens: they are billed as output but never appear in the message text.
    """
    totals = {"requests": 0, "input_tokens": 0, "cached_tokens": 0, "output_tokens": 0, "reasoning_tokens": 0}
    for usage in usages:
        totals["requests"] += 1
        totals["input_tokens"] += usage.get("input_tokens", 0)
        totals["cached_tokens"] += (usage.get("input_tokens_details") or {}).get("cached_tokens", 0)
        totals["output_tokens"] += usage.get("output_tokens", 0)
        totals["reasoning_tokens"] += (usage.get("output_tokens_details") or {}).get("reasoning_tokens", 0)
    totals["visible_output_tokens"] = totals["output_tokens"] - totals["reasoning_tokens"]
    totals["total_tokens"] = totals["input_tokens"] + totals["output_tokens"]
    return totals


def estimate_cost(totals: dict[str, int], input_price_per_million: float, output_price_per_million: float) -> float:
    """Tokens times your own price list. Look the prices up; they change and are not stored here."""
    if input_price_per_million < 0 or output_price_per_million < 0:
        raise ValueError("prices cannot be negative")
    return (
        totals["input_tokens"] * input_price_per_million + totals["output_tokens"] * output_price_per_million
    ) / 1_000_000


def time_to_last_token(ttft_ms: float, tbt_ms: float, tokens_generated: int) -> float:
    """TTLT = TTFT + (TBT x tokens generated), all times in milliseconds."""
    if tokens_generated < 0:
        raise ValueError("tokens_generated cannot be negative")
    return ttft_ms + tbt_ms * tokens_generated


def latency_breakdown(spans: list[dict]) -> list[dict]:
    """Duration and share of the total for each child span of a trace, slowest first.

    Each span is {"name", "start_ms", "end_ms", "parent"}. Exactly one span has parent None:
    the root, whose duration is the total. Shares are fractions of that total.
    """
    roots = [s for s in spans if s.get("parent") is None]
    if len(roots) != 1:
        raise ValueError("a trace needs exactly one root span")
    total = roots[0]["end_ms"] - roots[0]["start_ms"]
    if total <= 0:
        raise ValueError("the root span must have a positive duration")
    rows = []
    for span in spans:
        if span.get("parent") == roots[0]["name"]:
            duration = span["end_ms"] - span["start_ms"]
            rows.append({"name": span["name"], "duration_ms": duration, "share": duration / total})
    return sorted(rows, key=lambda row: (-row["duration_ms"], row["name"]))


def indexer_health(status: dict, max_failed_ratio: float = 0.0) -> dict:
    """Turn a Get Indexer Status response into a short verdict.

    Documented fields: top-level "status" describes the indexer ("running" means available, not
    "a run is active"; "error" is an indexer-level problem). "lastResult.status" describes one
    execution: "inProgress", "success", "transientFailure" or "reset". "itemsProcessed" and
    "itemsFailed" count the items of that execution.
    """
    last = status.get("lastResult") or {}
    processed = last.get("itemsProcessed", 0)
    failed = last.get("itemsFailed", 0)
    attempted = processed + failed
    failed_ratio = failed / attempted if attempted else 0.0
    reasons = []
    if status.get("status") == "error":
        reasons.append("indexer-level error")
    if not last:
        reasons.append("no execution yet")
    elif last.get("status") == "inProgress":
        reasons.append("a run is still in progress")
    elif last.get("status") != "success":
        reasons.append(f"last run ended as {last.get('status')}")
    if failed_ratio > max_failed_ratio:
        reasons.append(f"{failed} of {attempted} items failed")
    return {
        "healthy": not reasons,
        "items_processed": processed,
        "items_failed": failed,
        "failed_ratio": failed_ratio,
        "reasons": reasons,
    }
