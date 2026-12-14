# Chapter 5: debugging scenario

A deliberately broken copy of real course code, a symptom you can reproduce offline, and checks that pass once you fix it. Every output below is the real output of the command above it. Run on 2026-12-14, macOS (Darwin x86_64), Python 3.15.2, pytest 9.2.0, from the repository root. No Azure call is made.

## An empty allow-list blocks every tool

**Files.** Broken: `exercises/ch05/debug/broken_ch05_allow_list.py` (a copy of `solutions/ch05/ch05_approval_solution.py` with one change in `tool_allowed`). Reproduce: `exercises/ch05/debug/reproduce_ch05.py`. Checks: `exercises/ch05/debug/test_ch05_debug_allow_list.py`.

**Symptom.** The MCP tool configuration has `allowed_tools: []`. The chapter says an omitted or empty list allows all tools of the server, but the gate records `not_allowed` for `create_booking`.

**Reproduce** (from the repository root; on Windows use `python` the same way, not run on Windows):

```bash
python exercises/ch05/debug/reproduce_ch05.py
```

Output:

```text
tool_allowed([], 'create_booking') -> False
outcome: not_allowed
```

**Run the checks:**

```bash
python -m pytest -q exercises/ch05/debug
```

Output (the failure lines and the summary; the full report also shows each traceback):

```text
test_tool_allowed[allowed1-True]: AssertionError: assert False is True
test_empty_allow_list_with_never_runs_the_call: AssertionError: assert 'not_allowed' == 'executed'
FAILED exercises/ch05/debug/test_ch05_debug_allow_list.py::test_tool_allowed[allowed1-True]
FAILED exercises/ch05/debug/test_ch05_debug_allow_list.py::test_empty_allow_list_with_never_runs_the_call
2 failed, 3 passed in 0.04s
```

The debug folders are skipped by a plain `python -m pytest -q exercises/chNN` or `solutions/chNN` run (see the root `conftest.py`), so those recorded counts are unchanged. Name the `debug` folder to run these checks.

**Hint.** `None` and `[]` must give the same answer. Which test in `tool_allowed` treats them differently?

<details><summary>Fix</summary>

Treat both `None` and an empty list as "no restriction": `if not allowed_tools: return True`. An empty list does not mean "no tools".

The change, from the broken file to `solutions/ch05/debug/fixed_ch05_allow_list.py`:

```diff
--- exercises/ch05/debug/broken_ch05_allow_list.py
+++ solutions/ch05/debug/fixed_ch05_allow_list.py
@@ (lines around the change) @@
 
 def tool_allowed(allowed_tools: Sequence[str] | None, tool_name: str) -> bool:
-    if allowed_tools is None:                # no allow-list: every tool the server exposes
+    if not allowed_tools:                    # None or [] allows every tool the server exposes
         return True
     return tool_name in allowed_tools
```

After the fix:

```bash
python solutions/ch05/debug/reproduce_ch05_fixed.py
```

```text
tool_allowed([], 'create_booking') -> True
outcome: executed
```

```bash
python -m pytest -q solutions/ch05/debug
```

```text
5 passed in 0.02s
```

</details>
