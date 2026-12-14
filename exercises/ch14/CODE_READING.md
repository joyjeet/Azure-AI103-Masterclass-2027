# Chapter 14: code-reading exercises

Read the code, answer the question on paper, then open the answer. Every snippet is copied exactly from the file and line range named above it. Every answer was checked by running the command shown under it; the output is the real output of that run. Run on 2026-12-14, macOS (Darwin x86_64), Python 3.15.2, pytest 9.2.0, from the repository root. No Azure call is made.

Commands use the macOS/Linux shell form. On Windows PowerShell set the path first, for example `$env:PYTHONPATH = "src/python;solutions/ch04"`, then run `python` and paste the lines (not run on Windows).

## 1. Page numbers from comments

`src/python/trailhead_ai/ch14_documents.py`, lines 47-59:

```python
def split_pages(markdown):
    """Split document Markdown at page breaks. Returns `[{"page": n, "text": ...}]` with comments removed.

    The page number comes from the `PageNumber` comment when present, otherwise from the position.
    """
    pages = []
    for index, part in enumerate(markdown.split(PAGE_BREAK), start=1):
        match = PAGE_NUMBER.search(part)
        number = int(match.group(1)) if match and match.group(1).isdigit() else index
        text = COMMENT.sub("", part).strip()
        if text:
            pages.append({"page": number, "text": text})
    return pages
```

**Question.** The second page carries `<!-- PageNumber="iv" -->`. What does `split_pages` return for the Markdown below?

<details><summary>Answer</summary>

**Answer.** `[{'page': 1, 'text': '# Damage report'}, {'page': 2, 'text': '## Fees\nTotal fees: 24 EUR'}]`.

**Why.** The Markdown is split at `<!-- PageBreak -->`. Page 1 has a numeric `PageNumber` comment. Page 2's `iv` is not digits, so line 55 falls back to the position, 2. Line 56 removes all HTML comments before the text is stored.

**Check it** (from the repository root):

```bash
PYTHONPATH=src/python python - <<'EOF'
from trailhead_ai.ch14_documents import split_pages
markdown = '<!-- PageNumber="1" -->\n# Damage report\n<!-- PageBreak -->\n<!-- PageNumber="iv" -->\n## Fees\nTotal fees: 24 EUR'
print(split_pages(markdown))
EOF
```

Output:

```text
[{'page': 1, 'text': '# Damage report'}, {'page': 2, 'text': '## Fees\nTotal fees: 24 EUR'}]
```

</details>

## 2. Which fields go to a person?

`src/python/trailhead_ai/ch14_documents.py`, lines 21-44:

```python
def field_value(field):
    """Return the typed value of one field of the REST response, or None when the field has no value."""
    for key in VALUE_KEYS:
        if key in field:
            return field[key]
    return None


def fields_needing_review(fields, criticality, default="important"):
    """List the fields a person should check: no value, no confidence, or a confidence under the threshold.

    `criticality` maps a field name to "critical", "important" or "non_critical".
    Returns `(name, reason)` tuples sorted by name.
    """
    review = []
    for name, field in fields.items():
        threshold = THRESHOLDS[criticality.get(name, default)]
        if field_value(field) is None:
            review.append((name, "no value"))
        elif "confidence" not in field:
            review.append((name, "no confidence score"))
        elif field["confidence"] < threshold:
            review.append((name, f"confidence {field['confidence']:.2f} below {threshold:.2f}"))
    return sorted(review)
```

**Question.** Predict the review list for four fields: `TotalFeesEur` (critical, confidence 0.85), `DamageType` (important by default, confidence 0.85), `Signature` (no `confidence` key) and `Notes` (`valueString` is the empty string, confidence 0.95).

<details><summary>Answer</summary>

**Answer.** `[('Signature', 'no confidence score'), ('TotalFeesEur', 'confidence 0.85 below 0.90')]`.

**Why.** `TotalFeesEur` is critical (threshold 0.90). `DamageType` uses the default `important` threshold, 0.80, so 0.85 passes. `Signature` has a value but no confidence. `Notes` is not flagged: `field_value` returns the empty string, which is not None, so line 38 does not call it "no value", and 0.95 passes. If an empty string should go to a person, that is a rule to add. The list is sorted by name.

**Check it** (from the repository root):

```bash
PYTHONPATH=src/python python - <<'EOF'
from trailhead_ai.ch14_documents import fields_needing_review
fields = {
    "TotalFeesEur": {"type": "number", "valueNumber": 24, "confidence": 0.85},
    "DamageType": {"type": "string", "valueString": "wet_tent", "confidence": 0.85},
    "Signature": {"type": "boolean", "valueBoolean": True},
    "Notes": {"type": "string", "valueString": "", "confidence": 0.95},
}
print(fields_needing_review(fields, {"TotalFeesEur": "critical"}))
EOF
```

Output:

```text
[('Signature', 'no confidence score'), ('TotalFeesEur', 'confidence 0.85 below 0.90')]
```

</details>

## 3. Two errors from one id

`solutions/ch14/analyzer_check.py`, lines 24-38:

```python
def check_analyzer(definition):
    """Return `{"errors": [...], "warnings": [...]}`; each entry is "<path>: <message>", sorted."""
    errors, warnings = [], []
    analyzer_id = definition.get("analyzerId", "")
    if not ANALYZER_ID.match(analyzer_id):
        errors.append("analyzerId: use letters, numbers, dots or underscores")
    if analyzer_id.startswith("prebuilt-"):
        errors.append("analyzerId: must not use a prebuilt analyzer name")
    if definition.get("baseAnalyzerId") not in BASE_ANALYZERS:
        errors.append("baseAnalyzerId: must be one of " + ", ".join(BASE_ANALYZERS))
    analyzer_level = bool(definition.get("config", {}).get("estimateFieldSourceAndConfidence", False))
    fields = definition.get("fieldSchema", {}).get("fields", {})
    for name, field in fields.items():
        _check_field(field, f"fields.{name}", 1, analyzer_level, errors, warnings)
    return {"errors": sorted(errors), "warnings": sorted(warnings)}
```

**Question.** What does `check_analyzer({"analyzerId": "prebuilt-damage", "baseAnalyzerId": "prebuilt-layout"})` report?

<details><summary>Answer</summary>

**Answer.** Three errors, sorted: `analyzerId: must not use a prebuilt analyzer name`, `analyzerId: use letters, numbers, dots or underscores`, `baseAnalyzerId: must be one of prebuilt-document, prebuilt-audio, prebuilt-video, prebuilt-image`.

**Why.** The hyphen in `prebuilt-damage` fails the `analyzerId` pattern (line 28), and the `prebuilt-` prefix is rejected separately (line 30). `prebuilt-layout` is not one of the four base analyzers this checker accepts. With no `fieldSchema`, there are no field errors and no warnings.

**Check it** (from the repository root):

```bash
PYTHONPATH=src/python:solutions/ch14 python - <<'EOF'
from analyzer_check import check_analyzer
print(check_analyzer({"analyzerId": "prebuilt-damage", "baseAnalyzerId": "prebuilt-layout"}))
EOF
```

Output:

```text
{'errors': ['analyzerId: must not use a prebuilt analyzer name', 'analyzerId: use letters, numbers, dots or underscores', 'baseAnalyzerId: must be one of prebuilt-document, prebuilt-audio, prebuilt-video, prebuilt-image'], 'warnings': []}
```

</details>
