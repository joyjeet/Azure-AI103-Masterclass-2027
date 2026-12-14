# Chapter 5 exercise: an approval gate with an audit record

**Goal.** Implement the tool-access and approval rules of an agent's MCP tool, and write one audit record per
proposed tool call. Everything runs offline.

Trailhead Gear Rentals gives its assistant two tools on a booking server: `search_catalog` (read only) and
`create_booking` (writes data). The team wants three things: the agent may use only listed tools, a person approves
every call that changes data, and each decision leaves a record that an auditor can read later.

## Your task
Open `exercises/ch05/starter_ch05_approval.py` and implement:

1. `tool_allowed(allowed_tools, tool_name)`
2. `needs_approval(require_approval, tool_name)`
3. `review_tool_call(call, config, approver, trace_id, timestamp)`

The docstrings state the exact rules. They follow the documented meaning of `allowed_tools` and `require_approval`
for the MCP tool of Foundry Agent Service.

## Run
From the repository root:

```
python -m pytest -q exercises/ch05
```

All 20 tests fail before you start. You are done when all 20 pass.

## Constraints
- Standard library only. No network calls.
- Do not change the tests.
- Never ask the approver about a tool that is not allowed, or about a call that needs no approval.
- The audit record must not share the `arguments` object with the incoming call (copy it).

## Hints
- An empty `allowed_tools` list allows every tool. This is the documented behaviour, and it surprises people.
- When `require_approval` is missing, the default is `"always"`.
- `{"never": [...]}` lists the tools that skip approval; every other tool still needs it.

## Then answer in your notes
1. Which of the two tools would you put in `{"never": [...]}`, and why not the other one?
2. Your record contains `trace_id` and `approval_request_id`. What can an auditor do with each?
3. The tool arguments are stored in the record. What must never appear in them, according to the tracing guidance?

The reference solution is `solutions/ch05/ch05_approval_solution.py`; the recorded test run is in
`solutions/ch05/VERIFIED.md`.
