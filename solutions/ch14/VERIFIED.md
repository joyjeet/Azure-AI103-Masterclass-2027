# Chapter 14: what was run

Run on 2026-12-14, macOS, Python 3.15.2, pytest 9.2.0, from `Azure_AI103_Certification_2027/course_repo`.
The interpreter named in the authoring brief (`JoyTechVideoPersonalBranding/.venv/bin/python`) has no pytest
installed, so the commands were run with the sprint's scratchpad virtual environment (Python 3.15.2, pytest 9.2.0).
`<python>` below stands for that interpreter.

## Solution and helper tests
Command: `<python> -m pytest -q -p no:cacheprovider solutions/ch14`
```
...............                                                          [100%]
15 passed in 0.04s
```
Command: `<python> -m pytest -q -p no:cacheprovider solutions/ch14/test_ch14_documents.py`
```
7 passed in 0.02s
```
Command: `<python> -m pytest -q -p no:cacheprovider solutions/ch14/test_ch14_analyzer_check.py`
```
8 passed in 0.01s
```

## Starter (fails by design until the learner completes it)
Command: `<python> -m pytest -q -p no:cacheprovider exercises/ch14`
```
8 failed in 0.07s
```

## Analyzer checker on the draft and on the repaired definition
Command: `<python> solutions/ch14/analyzer_check.py exercises/ch14/draft_damage_form_analyzer.json` (exit status 1)
```
ERROR analyzerId: use letters, numbers, dots or underscores
ERROR baseAnalyzerId: must be one of prebuilt-document, prebuilt-audio, prebuilt-video, prebuilt-image
ERROR fields.BookingNumber: extract requires estimateSourceAndConfidence
ERROR fields.Findings: array needs items
ERROR fields.Summary: method must be one of generate, extract, classify
ERROR fields.TotalFeesEur: extract requires estimateSourceAndConfidence
ERROR fields.TotalFeesEur: type must be one of string, number, boolean, date, object, array
WARNING fields.DamageType: classify works best with an enum
WARNING fields.DamageType: no description
7 error(s), 2 warning(s)
```
Command: `<python> solutions/ch14/analyzer_check.py solutions/ch14/damage_form_analyzer.json` (exit status 0)
```
0 error(s), 0 warning(s)
```

## Capstone acceptance checks
Command: `<python> -m pytest -q -p no:cacheprovider capstone`
```
...........                                                              [100%]
11 passed in 0.09s
```
Command: `<python> capstone/acceptance_checks.py capstone/sample_submission` (exit status 0)
```
PASS grounding
PASS agent and approval gate
PASS evaluation
PASS modality
4 of 4 checks passed
```

## Not run
- `labs/ch14/01_analyze_document.py` and `labs/ch14/02_custom_analyzer.py` were written from the documentation.
  They compile (`python -m py_compile`), but no Azure resource was used and no output of theirs is recorded anywhere.
- `labs/ch14/fixtures/damage_form_result.json` and everything under `capstone/sample_submission/` were written by the
  course author in the documented or required shape. They are not output of Content Understanding, of a model or of
  an evaluation run.
- The analyzer checker encodes the analyzer reference page; it was not compared with the live service.
- Nothing was run on Windows or Linux.
