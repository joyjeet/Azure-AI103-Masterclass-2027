# Chapter 9 exercise: an approval gate for tool calls

**Goal:** implement the gate that decides, for every tool call an agent proposes, whether it runs now, waits for a
person, or is refused. This is the safeguard behind a semi-autonomous workflow.

No Azure resource is needed. Standard library only.

## The task
Open `exercises/ch09/starter_ch09_approval_gate.py` and implement
`process_tool_calls(calls, approvals=(), registry=REGISTRY)`.

A call looks like this:

```json
{"call_id": "c2", "name": "issue_refund", "arguments": {"booking_id": "B-1001", "amount_eur": 44.98}}
```

An approval looks like this:

```json
{"approval_request_id": "apr_c2", "approve": true}
```

`REGISTRY` in `src/python/trailhead_ai/ch09_orchestration.py` maps a tool name to a pair:
`(approval mode, python_function)`. `cancellation_refund` is `"never_require"` (read-only arithmetic).
`issue_refund` is `"always_require"` (it moves money).

Return a dictionary with four lists: `outputs`, `pending`, `audit`, `ignored_approvals`.

Rules, for each call in order:
1. Unknown tool name: output `{"error": "unknown tool '<name>'"}`; audit decision `unknown_tool`.
2. `needs_approval(name, registry)` is false: run the function; audit decision `auto`.
3. Approval needed, and no approval with the id `approval_request_id(call_id)`: do **not** run. Add
   `{"type": "approval_request", "id": ..., "name": ..., "arguments": <copy>}` to `pending`; audit decision
   `pending`; no output.
4. Approval needed and `approve` is true: run the function; audit decision `approved`.
5. Approval needed and `approve` is false: do **not** run. Output `{"error": "rejected by reviewer"}`; audit
   decision `rejected`.

An output is `{"call_id": <same id>, "output": <dict>}`. An audit entry is `{"call_id", "name", "decision"}`.
Approvals that were not used for a gated call go to `ignored_approvals` as `{"approval_request_id": ...}`.

## Run the tests
From the repository root:

```
python -m pytest -q exercises/ch09
```

Before you start, all 9 tests fail with `NotImplementedError`. You are done when the last line reads `9 passed`.

## Constraints
- Do not edit the tests or `ch09_orchestration.py`.
- An approval unlocks only the call whose request id it names.
- A rejected or pending call must never reach the function.
- Do not call Azure.

## Hints
- Build a dictionary from request id to decision before the loop.
- Use `continue` after a pending, rejected or unknown call.
- `dict(arguments)` makes the copy for the approval request.
- Keep a set of the request ids you used; the rest are the ignored approvals.

## Then try it with a real agent (optional, costs money)
`labs/ch09/03_tool_approval.py` shows the same idea with the Microsoft Agent Framework: a tool marked
`approval_mode="always_require"` and a loop over `result.user_input_requests`. That script was written from the
documentation and has not been run for the draft of this course.

## Solution
`solutions/ch09/ch09_approval_gate_solution.py`, with the recorded test run in `solutions/ch09/VERIFIED.md`.
