# Chapter 8: what was verified

Run on 2026-12-14, macOS (Darwin x86_64), Python 3.15.2, pytest 9.2.0.

## Offline code (run)
Command, from the repository root (`course_repo/`):
```
python -m pytest -q -p no:cacheprovider solutions/ch08
```
Last lines of the real output:
```
........................                                                 [100%]
24 passed in 0.06s
```
What the 24 tests assert:
- `test_ch08_agent_tools.py` (15 tests): the two course tool schemas pass `validate_tool_schema`; the checker
  reports a strict schema without `additionalProperties: false`, a strict schema with a property missing from
  `required`, a `required` entry that is not a property, missing descriptions and a bad name; `validate_arguments`
  reports missing, wrongly typed, unexpected and below-minimum arguments and keeps booleans apart from integers;
  `get_product` and `quote_rental` return the values of `data/catalog.json` and `data/docs/rental_policy.md`
  (for example TG-KAYAK-1, 7 days, member: price 224.91, deposit 44.98) and return errors instead of raising.
- `test_ch08_tool_dispatch_solution.py` (9 tests): one output per `function_call` with the same `call_id` and order;
  other item types are skipped; an unknown tool, invalid JSON and invalid arguments become error payloads; invalid
  arguments do not run the function; a bad call does not block a good call in the same response.

## The exercise starter (run; it is meant to fail)
```
python -m pytest -q -p no:cacheprovider exercises/ch08
```
Last line of the real output:
```
9 failed in 0.09s
```
Every failure is the `NotImplementedError` raised on line 36 of `exercises/ch08/starter_ch08_tool_dispatch.py`.

## Azure labs (NOT run)
`labs/ch08/01_agent_and_conversation.py`, `02_function_calling.py`, `03_file_search_policies.py`, `04_memory.py`
and `05_search_tools.py` were written from the documentation listed in `labs/ch08/SOURCES.md`. No Azure resource
was created and none of them was executed. Checked here: each file compiles (`python -m py_compile`), and the
course imports they use (`ch08_lab_paths`, `trailhead_ai.ch08_agent_tools`, `ch08_tool_dispatch_solution`) resolve.
Not checked: every call into `azure-ai-projects`, `azure-identity` and the OpenAI client, because those packages
are not installed here and need a Foundry project. In particular, `item.model_dump()` in `02_function_calling.py`
and `project_client.beta.memory_stores` (preview) must be confirmed against the installed SDK when the labs are
recorded.
