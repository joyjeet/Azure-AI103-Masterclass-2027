# Chapter 9: what was verified

Run on 2026-12-14, macOS (Darwin x86_64), Python 3.15.2, pytest 9.2.0.

## Offline code (run)
Command, from the repository root (`course_repo/`):
```
python -m pytest -q -p no:cacheprovider solutions/ch09
```
Last lines of the real output:
```
........................                                                 [100%]
24 passed in 0.07s
```
What the 24 tests assert:
- `test_ch09_orchestration.py` (15 tests): `route_request` lets a keyword rule decide without calling the model
  function, applies the rules in order, uses the model label only when no rule matches and the label is a known
  route, and sends unknown labels, failed model calls and unmatched messages to a person;
  `cancellation_refund` returns the amounts of `data/docs/rental_policy.md` (full above 7 days, half from
  7 days down to 48 hours, nothing below 48 hours); the two course tools carry the expected approval modes and an
  unknown mode counts as approval required; `run_sequential` passes outputs on, stops at the failing step and
  refuses more steps than its limit; `analyse_spans` reports, for the invented sample spans, 4 runs, a run
  success rate of 0.25, tool success rates of 0.75 and 0.33 and the timeout cluster first.
- `test_ch09_approval_gate_solution.py` (9 tests): a `never_require` tool runs at once; an `always_require` tool
  produces an approval request and does not run; an approved call runs; a rejected call does not run and still
  gets an error output; an approval for another request id unlocks nothing and is reported as ignored; mixed
  calls keep their order; an unknown tool becomes an error output; an unknown approval mode waits for approval;
  the approval request holds a copy of the arguments.

## The exercise starter (run; it is meant to fail)
```
python -m pytest -q -p no:cacheprovider exercises/ch09
```
Last line of the real output:
```
9 failed in 0.08s
```
Every failure is the `NotImplementedError` raised on line 41 of `exercises/ch09/starter_ch09_approval_gate.py`.

## Azure labs (NOT run)
`labs/ch09/01_sequential_and_concurrent.py`, `02_handoff_orchestration.py`, `03_tool_approval.py`,
`04_trace_workflow.py`, `05_scheduled_trace_evaluation.py` and `06_model_router_agent.py` were written from the
documentation listed in `labs/ch09/SOURCES.md`. No Azure resource was created and none of them was executed.
Checked here: each file compiles (`python -m py_compile`). Not checked: every call into `agent_framework`,
`azure-ai-projects` and `azure-identity`, because those packages are not installed here and need a Foundry
project. To confirm when the labs are recorded: the package that provides `agent_framework.orchestrations`;
`FoundryChatClient` with `DefaultAzureCredential` (the pages show `AzureCliCredential`); the event and request
attributes used in `02_handoff_orchestration.py` and `03_tool_approval.py`; and how to remove the evaluation rule
that `05_scheduled_trace_evaluation.py` creates (the script leaves it active; clean-up is a portal step).

The sample spans in `trailhead_ai/ch09_orchestration.py` are invented for the fictional company. They are not
captured telemetry.
