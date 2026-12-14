# Chapter 12 exercise: write the strict-schema checker

Structured outputs accept only a subset of JSON Schema. A schema that breaks a rule is rejected by the service, after
you have already built the request. In this exercise you write a small function that finds the violations offline.
No Azure resource is needed.

## Task
1. Open `starter_strict_schema.py` and complete `check_strict_schema(schema)`. It returns a list of strings in the
   form `<path>: <message>`. The docstring gives the exact paths and messages.
2. Run the tests from the repository root: `python -m pytest -q -p no:cacheprovider exercises/ch12`.
   They report `9 failed` before you start and `9 passed` when the function is complete.
3. Run your function on `draft_damage_report_schema.json`. It must report five problems.
4. Repair the draft schema until the list is empty. Keep every field. For each change, write one sentence that names
   the rule it satisfies.
5. Decide where the three constraints you had to remove (the SKU pattern, `minimum` and `maxItems`) are enforced now:
   in the instructions, or in code that runs after the model call.

## Rules to implement (from the documentation, read 2026-12-14)
- The root is an object and cannot be `anyOf`.
- Every object sets `additionalProperties` to `false`.
- Every property of an object is listed in `required`. An optional value is a union with `null`.
- Unsupported keywords: see `UNSUPPORTED` in the starter.
- At most 100 object properties in total, at most five levels of nesting. This course counts the root object as
  level 1; the documentation does not define the counting more precisely.

Source: https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/structured-outputs (JSON Schema support and limitations)

## Check your work
`python -m pytest -q -p no:cacheprovider solutions/ch12` runs the reference solution and the helper tests.
The reference schema is `solutions/ch12/damage_report_schema.json`.
