# Chapter 8: debugging scenario

A deliberately broken copy of real course code, a symptom you can reproduce offline, and checks that pass once you fix it. Every output below is the real output of the command above it. Run on 2026-12-14, macOS (Darwin x86_64), Python 3.15.2, pytest 9.2.0, from the repository root. No Azure call is made.

## One malformed tool call crashes the whole turn

**Files.** Broken: `exercises/ch08/debug/broken_ch08_dispatch.py` (a copy of `solutions/ch08/ch08_tool_dispatch_solution.py` with one change in `dispatch_function_calls`). Reproduce: `exercises/ch08/debug/reproduce_ch08.py`. Checks: `exercises/ch08/debug/test_ch08_debug_dispatch.py`.

**Symptom.** The model returns two function calls in one response. The second has arguments written with single quotes, which is not valid JSON. Instead of an error output for that call, the dispatcher raises, and no output at all is sent back, not even for the valid first call.

**Reproduce** (from the repository root; on Windows use `python` the same way, not run on Windows):

```bash
python exercises/ch08/debug/reproduce_ch08.py
```

Output:

```text
JSONDecodeError: Expecting property name enclosed in double quotes: line 1 column 2 (char 1)
```

The reproduce script catches the exception and prints its type and message; without the `try` the program stops with a traceback ending in the same `JSONDecodeError` line.

**Run the checks:**

```bash
python -m pytest -q exercises/ch08/debug
```

Output (the failure lines and the summary; the full report also shows each traceback):

```text
test_every_call_gets_an_output_even_with_bad_json: json.decoder.JSONDecodeError: Expecting property name enclosed in double quotes: line 1 column 2 (char 1)
test_bad_json_becomes_an_error_payload: json.decoder.JSONDecodeError: Expecting property name enclosed in double quotes: line 1 column 2 (char 1)
test_good_call_still_runs: json.decoder.JSONDecodeError: Expecting property name enclosed in double quotes: line 1 column 2 (char 1)
FAILED exercises/ch08/debug/test_ch08_debug_dispatch.py::test_every_call_gets_an_output_even_with_bad_json
FAILED exercises/ch08/debug/test_ch08_debug_dispatch.py::test_bad_json_becomes_an_error_payload
FAILED exercises/ch08/debug/test_ch08_debug_dispatch.py::test_good_call_still_runs
3 failed in 0.08s
```

The debug folders are skipped by a plain `python -m pytest -q exercises/chNN` or `solutions/chNN` run (see the root `conftest.py`), so those recorded counts are unchanged. Name the `debug` folder to run these checks.

**Hint.** The docstring says "A problem never raises". Which line can raise when `arguments` is not valid JSON?

<details><summary>Fix</summary>

Wrap `json.loads` in `try` / `except json.JSONDecodeError` and append an `{"error": "arguments are not valid JSON"}` output for that `call_id`, then continue. Every `function_call` item then gets exactly one `function_call_output` with the matching `call_id`, and the model can explain the problem.

The change, from the broken file to `solutions/ch08/debug/fixed_ch08_dispatch.py`:

```diff
--- exercises/ch08/debug/broken_ch08_dispatch.py
+++ solutions/ch08/debug/fixed_ch08_dispatch.py
@@ (lines around the change) @@
             continue
         schema, function = registry[name]
-        arguments = json.loads(item.get("arguments") or "{}")
+        try:
+            arguments = json.loads(item.get("arguments") or "{}")
+        except json.JSONDecodeError:
+            results.append(_output(call_id, {"error": "arguments are not valid JSON"}))
+            continue
         if not isinstance(arguments, dict):
             results.append(_output(call_id, {"error": "arguments must be a JSON object"}))
```

After the fix:

```bash
python solutions/ch08/debug/reproduce_ch08_fixed.py
```

```text
call_a {"sku": "TG-STOVE-1", "name": "Ember canister stove", "categ
call_b {"error": "arguments are not valid JSON"}
```

```bash
python -m pytest -q solutions/ch08/debug
```

```text
3 passed in 0.03s
```

</details>
