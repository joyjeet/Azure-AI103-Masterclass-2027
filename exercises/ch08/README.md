# Chapter 8 exercise: answer every function call

**Goal:** implement the dispatcher that turns the `function_call` items of one model response into
`function_call_output` items. This is the part of function calling that runs in *your* application.

No Azure resource is needed. Standard library only.

## The task
Open `exercises/ch08/starter_ch08_tool_dispatch.py` and implement `dispatch_function_calls(output_items, registry)`.

A model response can contain several output items. The ones with `"type": "function_call"` look like this
(shape from the Microsoft Foundry function-calling documentation):

```json
{"type": "function_call", "call_id": "call_1", "name": "quote_rental",
 "arguments": "{\"sku\": \"TG-KAYAK-1\", \"days\": 7, \"member\": true}"}
```

For each of them return one item:

```json
{"type": "function_call_output", "call_id": "call_1", "output": "<JSON string with the result>"}
```

Rules:
1. Skip items whose type is not `function_call` (messages, `file_search_call`, ...).
2. Keep the order of the calls and reuse each `call_id` exactly.
3. Unknown tool name: output `{"error": "unknown tool '<name>'"}`.
4. `arguments` that are not valid JSON: output `{"error": "arguments are not valid JSON"}`.
5. Arguments that fail `validate_arguments(schema, arguments)`: output `{"error": "<problems joined by '; '>"}`
   and do **not** run the function.
6. Otherwise call the function with the arguments and output its return value.
7. Never raise for rules 3 to 5. The model needs an output for every `call_id`.

The tools, their schemas and `validate_arguments` are in `src/python/trailhead_ai/ch08_agent_tools.py`.
`REGISTRY` maps a tool name to a pair: `(schema, python_function)`.

## Run the tests
From the repository root:

```
python -m pytest -q exercises/ch08
```

Before you start, all 9 tests fail with `NotImplementedError`. You are done when the last line reads `9 passed`.

## Constraints
- Do not edit the tests or `ch08_agent_tools.py`.
- The `output` value must be a JSON **string** (`json.dumps`), not a dictionary.
- Do not call Azure.

## Hints
- Parse `arguments` inside `try` / `except json.JSONDecodeError`.
- Use `continue` after you append an error output, so the function does not run.
- A bad call must not stop the next call in the same response.

## Then try it with a real agent (optional, costs money)
`labs/ch08/02_function_calling.py` uses the checked solution. Point its import at your own file to run your
dispatcher against a Microsoft Foundry agent. That script was written from the documentation and has not been run
for the draft of this course.

## Solution
`solutions/ch08/ch08_tool_dispatch_solution.py`, with the recorded test run in `solutions/ch08/VERIFIED.md`.
