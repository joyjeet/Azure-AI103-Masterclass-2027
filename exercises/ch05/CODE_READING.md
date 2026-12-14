# Chapter 5: code-reading exercises

Read the code, answer the question on paper, then open the answer. Every snippet is copied exactly from the file and line range named above it. Every answer was checked by running the command shown under it; the output is the real output of that run. Run on 2026-12-14, macOS (Darwin x86_64), Python 3.15.2, pytest 9.2.0, from the repository root. No Azure call is made.

Commands use the macOS/Linux shell form. On Windows PowerShell set the path first, for example `$env:PYTHONPATH = "src/python;solutions/ch04"`, then run `python` and paste the lines (not run on Windows).

## 1. Blocking levels

`src/python/trailhead_ai/ch05_safety.py`, lines 18-39:

```python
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
```

**Question.** Predict `is_blocked("medium", "low")`, `is_blocked("Low", "HIGH")` and `is_blocked("low", "off")`.

<details><summary>Answer</summary>

**Answer.** `False True False`.

**Why.** Blocking level `low` is the least restrictive and blocks only `high`, so medium content passes. Line 34 lower-cases both arguments, so `"Low"` and `"HIGH"` are valid; level `high` blocks low, medium and high. Level `off` blocks nothing (an empty frozenset).

**Check it** (from the repository root):

```bash
PYTHONPATH=src/python python - <<'EOF'
from trailhead_ai.ch05_safety import is_blocked
print(is_blocked("medium", "low"), is_blocked("Low", "HIGH"), is_blocked("low", "off"))
EOF
```

Output:

```text
False True False
```

</details>

## 2. A mapping with two keys

`solutions/ch05/ch05_approval_solution.py`, lines 24-34:

```python
def needs_approval(require_approval: str | Mapping[str, Sequence[str]] | None, tool_name: str) -> bool:
    if require_approval is None or require_approval == "always":
        return True
    if require_approval == "never":
        return False
    if isinstance(require_approval, Mapping) and len(require_approval) == 1:
        if "never" in require_approval:      # the listed tools skip approval, every other tool needs it
            return tool_name not in require_approval["never"]
        if "always" in require_approval:     # only the listed tools need approval
            return tool_name in require_approval["always"]
    raise ValueError(f"unsupported require_approval value: {require_approval!r}")
```

**Question.** What does `needs_approval({"never": ["search_catalog"], "always": ["create_booking"]}, "create_booking")` do?

<details><summary>Answer</summary>

**Answer.** It raises `ValueError: unsupported require_approval value: {'never': ['search_catalog'], 'always': ['create_booking']}`.

**Why.** Line 29 accepts a mapping only when it has exactly one key. A mapping with both `never` and `always` falls through to line 34. Raising is deliberate: an approval setting the code does not understand must not be guessed, because a wrong guess could let a consequential tool run without a person.

**Check it** (from the repository root):

```bash
PYTHONPATH=src/python:solutions/ch05 python - <<'EOF'
from ch05_approval_solution import needs_approval
try:
    print(needs_approval({"never": ["search_catalog"], "always": ["create_booking"]}, "create_booking"))
except ValueError as error:
    print(f"ValueError: {error}")
EOF
```

Output:

```text
ValueError: unsupported require_approval value: {'never': ['search_catalog'], 'always': ['create_booking']}
```

</details>

## 3. HTTP 200 is not the whole story

`src/python/trailhead_ai/ch05_safety.py`, lines 42-58:

```python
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
```

**Question.** A chat completions call returns HTTP 200, `finish_reason` is `stop`, and the choice's `content_filter_results` contains an `error` object (the hand-written fixture below, in the documented shape). What does `classify_completion` return?

<details><summary>Answer</summary>

**Answer.** `filter_not_applied`.

**Why.** Line 51 needs HTTP 400 and error code `content_filter`, so it does not match. Line 54 needs a `finish_reason` of `content_filter`; this one is `stop`. Line 56 finds the `error` key inside `content_filter_results`: the filters did not run for this choice. A 200 response alone does not prove that the content was checked.

**Check it** (from the repository root):

```bash
PYTHONPATH=src/python python - <<'EOF'
from trailhead_ai.ch05_safety import classify_completion
body = {"choices": [{"finish_reason": "stop",
                     "content_filter_results": {"error": {"code": "content_filter_error", "message": "..."}}}]}
print(classify_completion(200, body))
EOF
```

Output:

```text
filter_not_applied
```

</details>
