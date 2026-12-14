# Chapter 11: code-reading exercises

Read the code, answer the question on paper, then open the answer. Every snippet is copied exactly from the file and line range named above it. Every answer was checked by running the command shown under it; the output is the real output of that run. Run on 2026-12-14, macOS (Darwin x86_64), Python 3.15.2, pytest 9.2.0, from the repository root. No Azure call is made.

Commands use the macOS/Linux shell form. On Windows PowerShell set the path first, for example `$env:PYTHONPATH = "src/python;solutions/ch04"`, then run `python` and paste the lines (not run on Windows).

## 1. Alt text checks

`src/python/trailhead_ai/ch11_visual_checks.py`, lines 33-47:

```python
def check_alt_text(alt_text: str, surrounding_text: str = "") -> list[str]:
    """Return the problems of an alt text (an empty list means it passes the three checks)."""
    text = " ".join(alt_text.split())
    if not text:
        return ["alt text is empty"]
    problems = []
    lowered = text.lower()
    opening = re.sub(r"^(an?|the)\s+", "", lowered)
    if opening.startswith(REFERRING_PHRASES):
        problems.append("do not start with a phrase that refers to the image itself")
    if len(re.findall(r"[.!?](?:\s|$)", text)) > 2:
        problems.append("longer than two sentences: keep the alt text short and move detail to a long description")
    if lowered.rstrip(".") in " ".join(surrounding_text.lower().split()):
        problems.append("repeats the surrounding text")
    return problems
```

**Question.** Which problems does `check_alt_text` report for `"A photo of a two-person tent on a ridge."`? And for `"Two-person tent on a ridge."` when the surrounding text is `"Two-person tent on a ridge. Sleeps two."`?

<details><summary>Answer</summary>

**Answer.** The first alt text gets `['do not start with a phrase that refers to the image itself']`; the second gets `['repeats the surrounding text']`.

**Why.** Line 40 removes a leading article, so "A photo of" becomes "photo of", which is in `REFERRING_PHRASES`. For the second call the alt text (without its final full stop) occurs inside the surrounding text, so a screen reader user would hear it twice.

**Check it** (from the repository root):

```bash
PYTHONPATH=src/python python - <<'EOF'
from trailhead_ai.ch11_visual_checks import check_alt_text
print(check_alt_text("A photo of a two-person tent on a ridge."))
print(check_alt_text("Two-person tent on a ridge.", "Two-person tent on a ridge. Sleeps two."))
EOF
```

Output:

```text
['do not start with a phrase that refers to the image itself']
['repeats the surrounding text']
```

</details>

## 2. Review or reject?

`solutions/ch11/image_gate.py`, lines 5-21:

```python
def gate_image(moderation: dict, shield: dict, reject_at: int = 4) -> dict:
    """Combine an image moderation response and a Prompt Shields response into one decision."""
    missing = []
    if "categoriesAnalysis" not in moderation:
        missing.append("moderation result missing")
    if "documentsAnalysis" not in shield:
        missing.append("shield result missing")
    if missing:
        return {"action": "review", "reasons": missing}        # fail closed: no result is not a clean result

    reasons = [f"{category} severity {severity}" for category, severity in flagged_categories(moderation, reject_at)]
    reasons += [f"embedded text {position} looks like a prompt attack" for position in attacked_documents(shield)]
    if reasons:
        return {"action": "reject", "reasons": reasons}

    reasons = [f"{category} severity {severity}" for category, severity in flagged_categories(moderation, 1)]
    return {"action": "review" if reasons else "allow", "reasons": reasons}
```

**Question.** Predict the decision for a photo with Violence severity 2 and a clean shield result, and for Violence severity 4 with an attack detected in the second embedded text.

<details><summary>Answer</summary>

**Answer.** Severity 2: `{'action': 'review', 'reasons': ['Violence severity 2']}`. Severity 4 with an attack: `{'action': 'reject', 'reasons': ['Violence severity 4', 'embedded text 2 looks like a prompt attack']}`.

**Why.** With `reject_at=4`, severity 2 is not rejected, but the second pass (line 20) flags anything at severity 1 or more for review. With severity 4 and `attackDetected` on the second document, both reasons are collected before the decision, and positions are 1-based.

**Check it** (from the repository root):

```bash
PYTHONPATH=src/python:solutions/ch11 python - <<'EOF'
from image_gate import gate_image
def moderation(violence):
    return {"categoriesAnalysis": [{"category": "Hate", "severity": 0}, {"category": "Violence", "severity": violence}]}
print(gate_image(moderation(2), {"documentsAnalysis": [{"attackDetected": False}]}))
print(gate_image(moderation(4), {"documentsAnalysis": [{"attackDetected": False}, {"attackDetected": True}]}))
EOF
```

Output:

```text
{'action': 'review', 'reasons': ['Violence severity 2']}
{'action': 'reject', 'reasons': ['Violence severity 4', 'embedded text 2 looks like a prompt attack']}
```

</details>
