# Chapter 7: code-reading exercises

Read the code, answer the question on paper, then open the answer. Every snippet is copied exactly from the file and line range named above it. Every answer was checked by running the command shown under it; the output is the real output of that run. Run on 2026-12-14, macOS (Darwin x86_64), Python 3.15.2, pytest 9.2.0, from the repository root. No Azure call is made.

Commands use the macOS/Linux shell form. On Windows PowerShell set the path first, for example `$env:PYTHONPATH = "src/python;solutions/ch04"`, then run `python` and paste the lines (not run on Windows).

## 1. Numbers the context does not contain

`src/python/trailhead_ai/ch07_evaluation.py`, lines 44-55:

```python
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
```

**Question.** What does `unsupported_numbers("Pay 12.50 euros, or 12 euros for members, within 30 days.", "The drying fee is 12 euros.")` return?

<details><summary>Answer</summary>

**Answer.** `['12.50', '30']`.

**Why.** The regular expression `\d+(?:\.\d+)?` reads `12.50` as one number, and the context contains only `12`, so `12.50` is unsupported. `12` is in the context. `30` is not. Line 53 also skips duplicates. The check would miss a wrong sentence without numbers: it is a teaching stand-in, not the Groundedness evaluator.

**Check it** (from the repository root):

```bash
PYTHONPATH=src/python python - <<'EOF'
from trailhead_ai.ch07_evaluation import unsupported_numbers
print(unsupported_numbers("Pay 12.50 euros, or 12 euros for members, within 30 days.", "The drying fee is 12 euros."))
EOF
```

Output:

```text
['12.50', '30']
```

</details>

## 2. A maker that never improves

`solutions/ch07/ch07_reflection_solution.py`, lines 20-38:

```python
def reflection_loop(
    maker: Callable[[str | None], str],
    checker: Callable[[str], list[str]],
    max_iterations: int = 3,
) -> dict:
    """Draft, check, revise. Stop on approval or at the cap; at the cap, ask for escalation."""
    if max_iterations < 1:
        raise ValueError("max_iterations must be at least 1")
    history: list[list[str]] = []
    feedback: str | None = None
    answer = ""
    for iteration in range(1, max_iterations + 1):
        answer = maker(feedback)
        problems = checker(answer)
        history.append(problems)
        if not problems:
            return {"answer": answer, "approved": True, "iterations": iteration, "escalate": False, "history": history}
        feedback = "; ".join(problems)
    return {"answer": answer, "approved": False, "iterations": max_iterations, "escalate": True, "history": history}
```

**Question.** The maker always returns `"The drying fee is 30 euros."` and the checker reports numbers missing from `"A wet tent incurs a drying fee of 12 euros."`. With `max_iterations=2`, what feedback does the maker receive on each call, and what does the loop return?

<details><summary>Answer</summary>

**Answer.** The maker receives `None` on the first call and `'number 30 is not in the sources'` on the second. The loop returns `approved: False`, `iterations: 2`, `escalate: True` and a history with the same problem twice.

**Why.** Line 29 starts with no feedback. After the first check, line 37 joins the problems into the feedback string for the next draft. The draft never changes, so the checker never approves, and after `max_iterations` the loop stops and returns the last answer with `escalate: True` (line 38): the cap plus a hand-off to a person is the documented fallback of a maker-checker loop.

**Check it** (from the repository root):

```bash
PYTHONPATH=src/python:solutions/ch07 python - <<'EOF'
from trailhead_ai.ch07_evaluation import unsupported_numbers
from ch07_reflection_solution import reflection_loop
context = "A wet tent incurs a drying fee of 12 euros."
received = []


def maker(feedback):
    received.append(feedback)
    return "The drying fee is 30 euros."


result = reflection_loop(maker, lambda draft: [f"number {n} is not in the sources" for n in unsupported_numbers(draft, context)],
                         max_iterations=2)
print("feedback received:", received)
print(result)
EOF
```

Output:

```text
feedback received: [None, 'number 30 is not in the sources']
{'answer': 'The drying fee is 30 euros.', 'approved': False, 'iterations': 2, 'escalate': True, 'history': [['number 30 is not in the sources'], ['number 30 is not in the sources']]}
```

</details>

## 3. An indexer that never ran

`src/python/trailhead_ai/ch07_evaluation.py`, lines 113-143:

```python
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
```

**Question.** What is the verdict of `indexer_health({"status": "error", "lastResult": None})`? How many reasons, in which order?

<details><summary>Answer</summary>

**Answer.** `healthy: False` with two reasons, in this order: `indexer-level error`, then `no execution yet`.

**Why.** Line 127 checks the top-level status first. `lastResult` is None, so `last` becomes `{}`; line 129 adds "no execution yet". With no items attempted, `failed_ratio` is 0.0, so no ratio reason is added. Top-level `running` would only mean that the indexer is available.

**Check it** (from the repository root):

```bash
PYTHONPATH=src/python python - <<'EOF'
from trailhead_ai.ch07_evaluation import indexer_health
print(indexer_health({"status": "error", "lastResult": None}))
EOF
```

Output:

```text
{'healthy': False, 'items_processed': 0, 'items_failed': 0, 'failed_ratio': 0.0, 'reasons': ['indexer-level error', 'no execution yet']}
```

</details>
