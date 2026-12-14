# Chapter 12: what was run

Run on 2026-12-14, macOS, Python 3.15.2, pytest 9.2.0, from `Azure_AI103_Certification_2027/course_repo`.
The interpreter named in the authoring brief (`JoyTechVideoPersonalBranding/.venv/bin/python`) has no pytest
installed, so the commands were run with the sprint's scratchpad virtual environment (Python 3.15.2, pytest 9.2.0).
`<python>` below stands for that interpreter.

## Solution and helper tests
Command: `<python> -m pytest -q -p no:cacheprovider solutions/ch12`
```
.................                                                        [100%]
17 passed in 0.18s
```
Command: `<python> -m pytest -q -p no:cacheprovider solutions/ch12/test_ch12_strict_schema.py`
```
9 passed in 0.05s
```

## Starter (fails by design until the learner completes it)
Command: `<python> -m pytest -q -p no:cacheprovider exercises/ch12`
```
9 failed in 0.08s
```

## Schema checker on the draft and on the repaired schema
Command: `<python> solutions/ch12/strict_schema.py exercises/ch12/draft_damage_report_schema.json` (exit status 1)
```
$.pole_sections: keyword minimum is not supported for integer
$.sku: keyword pattern is not supported for string
$.topics: keyword maxItems is not supported for array
$: additionalProperties must be false
$: not in required: pole_sections, sku, topics
5 problem(s)
```
Command: `<python> solutions/ch12/strict_schema.py solutions/ch12/damage_report_schema.json` (exit status 0)
```
no problems
0 problem(s)
```

## Not run
`labs/ch12/01_structured_extraction.py`, `02_language_entities_pii_sentiment.py`, `03_content_safety_text.py` and
`04_translate_text.py` need Azure resources. They were written from the documentation and only compiled
(`python -m py_compile`). No Azure resource was created and no output is recorded for them. The checker encodes the
documented schema rules; it was not compared with the live service, which may reject further constructs.
