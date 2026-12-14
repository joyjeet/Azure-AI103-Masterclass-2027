# Chapter 9: code-reading exercises

Read the code, answer the question on paper, then open the answer. Every snippet is copied exactly from the file and line range named above it. Every answer was checked by running the command shown under it; the output is the real output of that run. Run on 2026-12-14, macOS (Darwin x86_64), Python 3.15.2, pytest 9.2.0, from the repository root. No Azure call is made.

Commands use the macOS/Linux shell form. On Windows PowerShell set the path first, for example `$env:PYTHONPATH = "src/python;solutions/ch04"`, then run `python` and paste the lines (not run on Windows).

## 1. Rules before the model

`src/python/trailhead_ai/ch09_orchestration.py`, lines 37-55:

```python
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
```

**Question.** Predict the three results: `route_request("I was injured and I want a refund")`, `route_request("Where is my tent?", classify=lambda t: "Shipping")` and `route_request("Where is my tent?", classify=lambda t: " Policy ")`.

<details><summary>Answer</summary>

**Answer.** `{'route': 'human', 'decided_by': 'rule'}`, `{'route': 'human', 'decided_by': 'fallback'}`, `{'route': 'policy', 'decided_by': 'model'}`.

**Why.** The message contains both "injured" and "refund"; the human rule is first in `ROUTING_RULES`, so it wins and the model is never asked. "Shipping" is not one of `ROUTES`, so line 55 sends the customer to a person. " Policy " is stripped and lower-cased on line 50, so it becomes a valid route decided by the model.

**Check it** (from the repository root):

```bash
PYTHONPATH=src/python python - <<'EOF'
from trailhead_ai.ch09_orchestration import route_request
print(route_request("I was injured and I want a refund"))
print(route_request("Where is my tent?", classify=lambda t: "Shipping"))
print(route_request("Where is my tent?", classify=lambda t: " Policy "))
EOF
```

Output:

```text
{'route': 'human', 'decided_by': 'rule'}
{'route': 'human', 'decided_by': 'fallback'}
{'route': 'policy', 'decided_by': 'model'}
```

</details>

## 2. The 7-day boundary

`src/python/trailhead_ai/ch09_orchestration.py`, lines 62-72:

```python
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
```

**Question.** A customer cancels exactly 168 hours (7 days) before pick-up with a 44.98 euro deposit. What is refunded? And at 169 hours and at 48 hours?

<details><summary>Answer</summary>

**Answer.** At 168 hours: 22.49 euros (half). At 169 hours: 44.98 (full). At 48 hours: 22.49 (half).

**Why.** Line 66 uses `>` for the 7-day rule: exactly 168 hours is not more than 7 days, so it falls to the next rule. Line 68 uses `>=`, so exactly 48 hours still gets half. The boundaries match the policy wording "more than 7 days" and "between 7 days and 48 hours".

**Check it** (from the repository root):

```bash
PYTHONPATH=src/python python - <<'EOF'
from trailhead_ai.ch09_orchestration import cancellation_refund
for hours in (169, 168, 48):
    print(hours, cancellation_refund(44.98, hours))
EOF
```

Output:

```text
169 {'refund_eur': 44.98, 'rule': 'more than 7 days before pick-up: full refund'}
168 {'refund_eur': 22.49, 'rule': 'between 7 days and 48 hours: half of the deposit'}
48 {'refund_eur': 22.49, 'rule': 'between 7 days and 48 hours: half of the deposit'}
```

</details>

## 3. Error analysis over spans

`src/python/trailhead_ai/ch09_orchestration.py`, lines 149-180:

```python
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
```

**Question.** Run `analyse_spans(SAMPLE_SPANS)` (the invented spans at lines 127-146). What is the run success rate, and which failure cluster is first?

<details><summary>Answer</summary>

**Answer.** `run_success_rate` is 0.25 (1 of 4 runs), and the first cluster is `issue_refund` / `timeout` with 2 failures.

**Why.** Only trace t1 has a workflow span with status `ok`. Tool rates: `cancellation_refund` failed once in 4 calls (0.75), `issue_refund` failed twice in 3 calls (0.33). Clusters are sorted by count, largest first (line 178), so the timeout of the refund tool is where an engineer looks first. The spans are invented sample data, not captured telemetry.

**Check it** (from the repository root):

```bash
PYTHONPATH=src/python python - <<'EOF'
from trailhead_ai.ch09_orchestration import SAMPLE_SPANS, analyse_spans
print(analyse_spans(SAMPLE_SPANS))
EOF
```

Output:

```text
{'runs': 4, 'run_success_rate': 0.25, 'tool_success_rate': {'cancellation_refund': 0.75, 'issue_refund': 0.33}, 'clusters': [{'tool': 'issue_refund', 'error_type': 'timeout', 'count': 2}, {'tool': 'cancellation_refund', 'error_type': 'invalid_arguments', 'count': 1}]}
```

</details>
