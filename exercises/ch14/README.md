# Chapter 14 exercise: check an analyzer definition before you create it

A Content Understanding custom analyzer is a JSON definition. A mistake in it is found only when you call the service.
In this exercise you write a checker for the rules of the analyzer reference, so that the mistakes are found offline.
No Azure resource is needed.

## Rules (from the analyzer reference, read 2026-12-14)
- `analyzerId`: letters, numbers, dots or underscores. Do not use a name that starts with `prebuilt-`.
- `baseAnalyzerId`: one of `prebuilt-document`, `prebuilt-audio`, `prebuilt-video`, `prebuilt-image`.
- Field `type`: `string`, `number`, `boolean`, `date`, `object` or `array`.
- Field `method`: `generate`, `extract` or `classify`. It may be left out; the service then chooses.
- `extract` requires `estimateSourceAndConfidence: true` for the field. The field value overrides
  `config.estimateFieldSourceAndConfidence` of the analyzer.
- An `array` field defines `items`; an `object` field defines `properties`.
- Guidance, reported as warnings: give every top-level field a description (the model reads it as a prompt), give a
  `classify` field an `enum`, and avoid nesting deeper than three levels.

## Task
1. Complete `check_analyzer` in `starter_analyzer_check.py`. The docstring lists the exact messages.
2. Run the tests from the repository root: `python -m pytest -q -p no:cacheprovider exercises/ch14`.
   They fail (8 failed) until the function is complete.
3. Repair `draft_damage_form_analyzer.json` until your checker reports no error and no warning. Keep the five field
   names. Note for each change which rule it satisfies.
4. Decide which of the five fields are critical for Trailhead (a wrong value costs money) and would need the 0.90
   review threshold from the best-practices page.

## Limits
The checker encodes the documentation. It was not compared with the live service, which may accept or reject more
than these rules describe. The starter tests under `exercises/` fail by design; the reference solution and its tests
are in `solutions/ch14/`.
