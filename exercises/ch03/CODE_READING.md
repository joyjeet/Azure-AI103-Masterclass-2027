# Chapter 3: code-reading exercises

Read the code, answer the question on paper, then open the answer. Every snippet is copied exactly from the file and line range named above it. Every answer was checked by running the command shown under it; the output is the real output of that run. Run on 2026-12-14, macOS (Darwin x86_64), Python 3.15.2, pytest 9.2.0, from the repository root. No Azure call is made.

Commands use the macOS/Linux shell form. On Windows PowerShell set the path first, for example `$env:PYTHONPATH = "src/python;solutions/ch04"`, then run `python` and paste the lines (not run on Windows).

## 1. The order of the prompt components

`solutions/ch03/ch03_request_solution.py`, lines 19-32:

```python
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
```

**Question.** Using the `demo` prompt parts at lines 104-110 of the same file, what exact text does `build_input(demo)` produce? In which order do the supporting content, the example, the question and the cue appear?

<details><summary>Answer</summary>

**Answer.** Supporting content first (between `---` lines, after `Context:`), then the example as a Question/Answer pair, then the real question with the cue `Answer:` last.

**Why.** Line 24 adds the supporting content only when it is not empty. Lines 26-27 add every few-shot example in the same Question/Answer form that the real question uses. Lines 28-31 put the cue on the line after the question, so the cue is the very last text the model reads. Blocks are joined with a blank line (line 32). The instructions are not part of `input`: `build_request` sends them separately.

**Check it** (from the repository root):

```bash
PYTHONPATH=src/python:solutions/ch03 python - <<'EOF'
from trailhead_ai.ch03_generation import PromptParts
from ch03_request_solution import build_input
demo = PromptParts(
    instructions="You answer questions about Trailhead Gear Rentals. Answer in one sentence.",
    primary_content="Is fuel included with the stove?",
    examples=(("Do you deliver?", "Yes, within 25 km of a shop for a flat fee."),),
    supporting_content="Fuel canisters are sold separately.",
    cue="Answer:",
)
print(build_input(demo))
EOF
```

Output:

```text
Context:
---
Fuel canisters are sold separately.
---

Question: Do you deliver?
Answer: Yes, within 25 km of a shop for a flat fee.

Question: Is fuel included with the stove?
Answer:
```

</details>

## 2. Which check fires first?

`solutions/ch03/ch03_request_solution.py`, lines 35-58:

```python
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
```

**Question.** A call sets `temperature=0.2`, `top_p=0.9` and `reasoning_model=True`. Two rules are broken. Which error message does the caller see?

<details><summary>Answer</summary>

**Answer.** `ValueError: set temperature or top_p, not both`.

**Why.** The checks run top to bottom and the first failing one raises. Line 49 (both sampling parameters set) comes before the reasoning-model check on lines 51-54, so the caller never sees "temperature is not supported by reasoning models" for this call. Fixing only that one error and calling again would then raise the reasoning-model error: reading the order of checks tells you how many round trips a caller needs.

**Check it** (from the repository root):

```bash
PYTHONPATH=src/python:solutions/ch03 python - <<'EOF'
from trailhead_ai.ch03_generation import PromptParts
from ch03_request_solution import build_request
parts = PromptParts(instructions="Answer in one sentence.", primary_content="Is fuel included with the stove?")
try:
    build_request("trailhead-chat", parts, temperature=0.2, top_p=0.9, reasoning_model=True)
except ValueError as error:
    print(f"ValueError: {error}")
EOF
```

Output:

```text
ValueError: set temperature or top_p, not both
```

</details>

## 3. An incomplete response

`solutions/ch03/ch03_request_solution.py`, lines 74-98:

```python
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
```

**Question.** What does `summarize_response(FIXTURE_INCOMPLETE)` return? The fixture is at lines 83-95 of `src/python/trailhead_ai/ch03_generation.py`. How many visible output tokens did the response have?

<details><summary>Answer</summary>

**Answer.** `Outcome(complete=False, reason='max_output_tokens', text='', input_tokens=120, output_tokens=64, reasoning_tokens=64)`, and `visible_output_tokens` is 0.

**Why.** The status is `incomplete`, so line 90 reads the reason from `incomplete_details`. The fixture's output holds only a `reasoning` item and no `message`, so the list comprehension on lines 79-85 finds no `output_text` and the text is empty. All 64 output tokens were reasoning tokens: the token budget was spent before any visible answer was written. The fixture values are written by the course author in the documented shape; they are not captured model output.

**Check it** (from the repository root):

```bash
PYTHONPATH=src/python:solutions/ch03 python - <<'EOF'
from trailhead_ai.ch03_generation import FIXTURE_INCOMPLETE
from ch03_request_solution import summarize_response
outcome = summarize_response(FIXTURE_INCOMPLETE)
print(outcome)
print("visible_output_tokens:", outcome.visible_output_tokens)
EOF
```

Output:

```text
Outcome(complete=False, reason='max_output_tokens', text='', input_tokens=120, output_tokens=64, reasoning_tokens=64)
visible_output_tokens: 0
```

</details>
