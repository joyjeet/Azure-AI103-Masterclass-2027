"""Chapter 9 offline helpers: a hybrid rules-plus-model router, tools with approval modes, and trace arithmetic.

Runs without Azure (standard library only). Nothing here calls a model: the "model" is a function you pass in.

What the shapes follow:
- A tool carries an approval mode, "always_require" or "never_require", as in the Microsoft Agent Framework
  `@tool(approval_mode=...)` decorator
  (https://learn.microsoft.com/en-us/agent-framework/agents/tools/tool-approval, page date 2026-12-04).
- An approval request names the tool call it is about, and an approval response answers one request by its id,
  as the `mcp_approval_request` / `mcp_approval_response` items of Foundry Agent Service do
  (https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/model-context-protocol).
- Span names `invoke_agent`, `invoke_workflow` and `execute_tool` are the OpenTelemetry GenAI names listed in
  https://learn.microsoft.com/en-us/azure/foundry/observability/concepts/trace-agent-concept. The sample spans
  below are invented for the fictional company; they are not captured telemetry.

The refund rules are those of data/docs/rental_policy.md (fictional company).
"""
from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal
from typing import Any, Callable, Mapping, Sequence

ALWAYS_REQUIRE = "always_require"
NEVER_REQUIRE = "never_require"

ROUTES = ("quote", "policy", "refund", "human")

# Rules run first, in this order. The first rule with a matching keyword decides the route.
ROUTING_RULES: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("human", ("complaint", "injury", "injured", "lawyer")),
    ("refund", ("refund", "cancel", "money back")),
    ("quote", ("price", "quote", "how much", "cost")),
    ("policy", ("policy", "late fee", "deposit", "cleaning")),
)


def route_request(text: str, classify: Callable[[str], str] | None = None) -> dict[str, str]:
    """Pick the specialist for one customer message: rules first, the model only as a fallback.

    Returns {"route": <one of ROUTES>, "decided_by": "rule" | "model" | "fallback"}.
    `classify` stands in for a model call. Its answer is used only when it is one of ROUTES;
    anything else, or an exception, sends the message to a person.
    """
    lowered = text.lower()
    for route, keywords in ROUTING_RULES:
        if any(keyword in lowered for keyword in keywords):
            return {"route": route, "decided_by": "rule"}
    if classify is not None:
        try:
            label = str(classify(text)).strip().lower()
        except Exception:  # a failed model call must not lose the customer
            label = ""
        if label in ROUTES:
            return {"route": label, "decided_by": "model"}
    return {"route": "human", "decided_by": "fallback"}


def _money(value: Decimal) -> float:
    return float(value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def cancellation_refund(deposit_eur: float, hours_before_pickup: float) -> dict[str, Any]:
    """Rules engine: the share of the deposit that the rental policy refunds. No model is involved."""
    if deposit_eur < 0 or hours_before_pickup < 0:
        return {"error": "deposit_eur and hours_before_pickup must not be negative"}
    if hours_before_pickup > 7 * 24:
        share, rule = Decimal("1"), "more than 7 days before pick-up: full refund"
    elif hours_before_pickup >= 48:
        share, rule = Decimal("0.5"), "between 7 days and 48 hours: half of the deposit"
    else:
        share, rule = Decimal("0"), "less than 48 hours: no refund"
    return {"refund_eur": _money(Decimal(str(deposit_eur)) * share), "rule": rule}


REFUND_LEDGER: list[dict[str, Any]] = []


def issue_refund(booking_id: str, amount_eur: float) -> dict[str, Any]:
    """A consequential action (it moves money). Here it only appends to REFUND_LEDGER."""
    if amount_eur <= 0:
        return {"error": "amount_eur must be greater than 0"}
    REFUND_LEDGER.append({"booking_id": booking_id, "amount_eur": amount_eur})
    return {"status": "refunded", "booking_id": booking_id, "amount_eur": amount_eur}


ToolRegistry = Mapping[str, tuple[str, Callable[..., dict[str, Any]]]]

# tool name -> (approval mode, function)
REGISTRY: dict[str, tuple[str, Callable[..., dict[str, Any]]]] = {
    "cancellation_refund": (NEVER_REQUIRE, cancellation_refund),
    "issue_refund": (ALWAYS_REQUIRE, issue_refund),
}


def needs_approval(name: str, registry: ToolRegistry = REGISTRY) -> bool:
    """True when a person must approve the call. An unknown approval mode counts as "always_require"."""
    mode, _function = registry[name]
    return mode != NEVER_REQUIRE


def approval_request_id(call_id: str) -> str:
    """The id of the approval request that belongs to one tool call."""
    return f"apr_{call_id}"


def run_sequential(steps: Sequence[tuple[str, Callable[[Any], Any]]], first_input: Any,
                   max_steps: int = 10) -> dict[str, Any]:
    """Run named steps in order; each step receives the output of the step before it.

    Stops at the first step that raises and reports where. `max_steps` is a safeguard against a
    pipeline that grew without anyone noticing.
    """
    if len(steps) > max_steps:
        return {"status": "refused", "error": f"{len(steps)} steps exceed max_steps={max_steps}", "trail": []}
    value, trail = first_input, []
    for name, step in steps:
        try:
            value = step(value)
        except Exception as error:
            trail.append({"step": name, "status": "error", "error_type": type(error).__name__})
            return {"status": "failed", "failed_step": name, "trail": trail}
        trail.append({"step": name, "status": "ok"})
    return {"status": "completed", "output": value, "trail": trail}


# Invented spans for three runs of the refund workflow (not captured telemetry).
SAMPLE_SPANS: list[dict[str, Any]] = [
    {"trace_id": "t1", "name": "invoke_workflow refund_desk", "status": "ok", "duration_ms": 4200},
    {"trace_id": "t1", "name": "invoke_agent triage", "status": "ok", "duration_ms": 900},
    {"trace_id": "t1", "name": "execute_tool cancellation_refund", "status": "ok", "duration_ms": 12},
    {"trace_id": "t1", "name": "execute_tool issue_refund", "status": "ok", "duration_ms": 310},
    {"trace_id": "t2", "name": "invoke_workflow refund_desk", "status": "error", "duration_ms": 11800},
    {"trace_id": "t2", "name": "invoke_agent triage", "status": "ok", "duration_ms": 950},
    {"trace_id": "t2", "name": "execute_tool cancellation_refund", "status": "ok", "duration_ms": 11},
    {"trace_id": "t2", "name": "execute_tool issue_refund", "status": "error", "duration_ms": 10000,
     "error_type": "timeout"},
    {"trace_id": "t3", "name": "invoke_workflow refund_desk", "status": "error", "duration_ms": 2100},
    {"trace_id": "t3", "name": "invoke_agent triage", "status": "ok", "duration_ms": 880},
    {"trace_id": "t3", "name": "execute_tool cancellation_refund", "status": "error", "duration_ms": 9,
     "error_type": "invalid_arguments"},
    {"trace_id": "t4", "name": "invoke_workflow refund_desk", "status": "error", "duration_ms": 12050},
    {"trace_id": "t4", "name": "invoke_agent triage", "status": "ok", "duration_ms": 910},
    {"trace_id": "t4", "name": "execute_tool cancellation_refund", "status": "ok", "duration_ms": 10},
    {"trace_id": "t4", "name": "execute_tool issue_refund", "status": "error", "duration_ms": 10000,
     "error_type": "timeout"},
]


def analyse_spans(spans: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """Error analysis over spans: run success rate, tool success rates and the failure clusters.

    A run is the span whose name starts with "invoke_workflow" (one per trace_id). Tool spans start with
    "execute_tool ". Rates are fractions rounded to 2 decimals.
    Clusters group failed tool spans by (tool, error_type), largest first.
    """
    runs = [s for s in spans if s["name"].startswith("invoke_workflow")]
    tools: dict[str, dict[str, int]] = {}
    clusters: dict[tuple[str, str], int] = {}
    for span in spans:
        if not span["name"].startswith("execute_tool "):
            continue
        tool = span["name"].split(" ", 1)[1]
        counts = tools.setdefault(tool, {"calls": 0, "errors": 0})
        counts["calls"] += 1
        if span["status"] == "error":
            counts["errors"] += 1
            key = (tool, span.get("error_type", "unknown"))
            clusters[key] = clusters.get(key, 0) + 1
    ok_runs = sum(1 for s in runs if s["status"] == "ok")
    return {
        "runs": len(runs),
        "run_success_rate": round(ok_runs / len(runs), 2) if runs else None,
        "tool_success_rate": {
            tool: round((c["calls"] - c["errors"]) / c["calls"], 2) for tool, c in sorted(tools.items())
        },
        "clusters": [
            {"tool": tool, "error_type": error_type, "count": count}
            for (tool, error_type), count in sorted(clusters.items(), key=lambda item: (-item[1], item[0]))
        ],
    }
