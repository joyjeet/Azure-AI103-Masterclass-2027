# Chapter 12: code-reading exercises

Read the code, answer the question on paper, then open the answer. Every snippet is copied exactly from the file and line range named above it. Every answer was checked by running the command shown under it; the output is the real output of that run. Run on 2026-12-14, macOS (Darwin x86_64), Python 3.15.2, pytest 9.2.0, from the repository root. No Azure call is made.

Commands use the macOS/Linux shell form. On Windows PowerShell set the path first, for example `$env:PYTHONPATH = "src/python;solutions/ch04"`, then run `python` and paste the lines (not run on Windows).

## 1. The caller chooses the threshold

`src/python/trailhead_ai/ch12_text_analysis.py`, lines 50-58:

```python
def moderation_decision(categories_analysis, block_at=4):
    """Turn an Analyze text result into the application's decision.

    The API returns severities and does not block anything by itself. The caller chooses the threshold.
    With the default four-level output the severities are 0, 2, 4 and 6.
    """
    reasons = sorted(c["category"] for c in categories_analysis if c["severity"] >= block_at)
    highest = max((c["severity"] for c in categories_analysis), default=0)
    return {"blocked": bool(reasons), "reasons": reasons, "highest_severity": highest}
```

**Question.** An Analyze text result has Hate 2, Violence 4 and Sexual 6. What does `moderation_decision(...)` return with the default `block_at=4`, and with `block_at=6`?

<details><summary>Answer</summary>

**Answer.** `block_at=4`: `{'blocked': True, 'reasons': ['Sexual', 'Violence'], 'highest_severity': 6}`. `block_at=6`: only `['Sexual']`.

**Why.** The service returns severities; the application decides. Line 56 keeps the categories at or above the threshold and sorts them by name, so Sexual comes before Violence. `highest_severity` ignores the threshold.

**Check it** (from the repository root):

```bash
PYTHONPATH=src/python python - <<'EOF'
from trailhead_ai.ch12_text_analysis import moderation_decision
result = [{"category": "Hate", "severity": 2}, {"category": "Violence", "severity": 4}, {"category": "Sexual", "severity": 6}]
print(moderation_decision(result))
print(moderation_decision(result, block_at=6))
EOF
```

Output:

```text
{'blocked': True, 'reasons': ['Sexual', 'Violence'], 'highest_severity': 6}
{'blocked': True, 'reasons': ['Sexual'], 'highest_severity': 6}
```

</details>

## 2. Tone needs a model deployment

`src/python/trailhead_ai/ch12_text_analysis.py`, lines 14-42:

```python
def build_translate_request(texts, to, source=None, deployment=None, tone=None):
    """Build the JSON body of a 2026-06-06 translate call.

    `to` is a list of target language codes. Leave `deployment` empty for neural machine translation;
    pass the name of a language model deployment for LLM translation. This helper allows `tone` only
    together with a model deployment, because the documentation describes tone as a control of
    generative-model translation.
    """
    if not texts or not to:
        raise ValueError("at least one text and one target language are required")
    if tone is not None and tone not in TONES:
        raise ValueError(f"tone must be one of {TONES}")
    if tone is not None and deployment in (None, NMT_DEPLOYMENT):
        raise ValueError("tone needs a language model deployment")
    inputs = []
    for text in texts:
        targets = []
        for language in to:
            target = {"language": language}
            if deployment:
                target["deploymentName"] = deployment
            if tone:
                target["tone"] = tone
            targets.append(target)
        item = {"text": text, "targets": targets}
        if source:
            item["language"] = source  # omitted: the service detects the source language
        inputs.append(item)
    return {"inputs": inputs}
```

**Question.** Which of these calls raise, and what body does the last one build? (1) `build_translate_request(["Your tent is ready."], ["fr"], tone="formal")`, (2) the same with `deployment="general"`, (3) the same with `deployment="trailhead-translate"` (a fictional deployment name).

<details><summary>Answer</summary>

**Answer.** Calls 1 and 2 raise `ValueError: tone needs a language model deployment`. Call 3 returns `{'inputs': [{'text': 'Your tent is ready.', 'targets': [{'language': 'fr', 'deploymentName': 'trailhead-translate', 'tone': 'formal'}]}]}`.

**Why.** Line 26 treats both no deployment and the reserved name `general` (neural machine translation) as "no language model". With a model deployment, each target gets `deploymentName` and `tone`. No source language was given, so `language` is left out and the service detects it.

**Check it** (from the repository root):

```bash
PYTHONPATH=src/python python - <<'EOF'
from trailhead_ai.ch12_text_analysis import build_translate_request
for deployment in (None, "general", "trailhead-translate"):
    try:
        print(build_translate_request(["Your tent is ready."], ["fr"], deployment=deployment, tone="formal"))
    except ValueError as error:
        print(f"ValueError: {error}")
EOF
```

Output:

```text
ValueError: tone needs a language model deployment
ValueError: tone needs a language model deployment
{'inputs': [{'text': 'Your tent is ready.', 'targets': [{'language': 'fr', 'deploymentName': 'trailhead-translate', 'tone': 'formal'}]}]}
```

</details>

## 3. Offsets and lengths

`src/python/trailhead_ai/ch12_text_analysis.py`, lines 61-70:

```python
def redact(text, entities, mask="*"):
    """Mask every detected entity, using the `offset` and `length` the PII result reports."""
    chars = list(text)
    for entity in entities:
        start = entity["offset"]
        end = start + entity["length"]
        if start < 0 or end > len(chars):
            raise ValueError("entity span is outside the text")
        chars[start:end] = mask * entity["length"]
    return "".join(chars)
```

**Question.** What does `redact("Call Ana on 555-0100 today", [{"offset": 5, "length": 3}, {"offset": 12, "length": 8}])` return? What happens with an entity at offset 20 and length 10?

<details><summary>Answer</summary>

**Answer.** `Call *** on ******** today`; the second call raises `ValueError: entity span is outside the text`.

**Why.** Each entity replaces `length` characters starting at `offset` with the mask, so the text keeps its length and the other offsets stay valid. Offset 20 + length 10 = 30 is beyond the 26 characters of the text, so line 67 refuses instead of masking the wrong part.

**Check it** (from the repository root):

```bash
PYTHONPATH=src/python python - <<'EOF'
from trailhead_ai.ch12_text_analysis import redact
print(redact("Call Ana on 555-0100 today", [{"offset": 5, "length": 3}, {"offset": 12, "length": 8}]))
try:
    redact("Call Ana on 555-0100 today", [{"offset": 20, "length": 10}])
except ValueError as error:
    print(f"ValueError: {error}")
EOF
```

Output:

```text
Call *** on ******** today
ValueError: entity span is outside the text
```

</details>
