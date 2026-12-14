# Chapter 12: debugging scenario

A deliberately broken copy of real course code, a symptom you can reproduce offline, and checks that pass once you fix it. Every output below is the real output of the command above it. Run on 2026-12-14, macOS (Darwin x86_64), Python 3.15.2, pytest 9.2.0, from the repository root. No Azure call is made.

## Objects inside arrays are never checked

**Files.** Broken: `exercises/ch12/debug/broken_ch12_array_items.py` (a copy of `solutions/ch12/strict_schema.py` with one change in `_walk`). Reproduce: `exercises/ch12/debug/reproduce_ch12.py`. Checks: `exercises/ch12/debug/test_ch12_debug_array_items.py`.

**Symptom.** A schema has an array of line items, each an object without `additionalProperties: false` and with an optional property missing from `required`. The checker reports no problems, but structured outputs would not accept the schema.

**Reproduce** (from the repository root; on Windows use `python` the same way, not run on Windows):

```bash
python exercises/ch12/debug/reproduce_ch12.py
```

Output:

```text
[]
```

**Run the checks:**

```bash
python -m pytest -q exercises/ch12/debug
```

Output (the failure lines and the summary; the full report also shows each traceback):

```text
test_objects_inside_arrays_are_checked: AssertionError: assert [] == ['$.lines[]: ...quired: days']
test_keywords_inside_array_items_are_checked: AssertionError: assert [] == ['$.codes[]: ...d for string']
FAILED exercises/ch12/debug/test_ch12_debug_array_items.py::test_objects_inside_arrays_are_checked
FAILED exercises/ch12/debug/test_ch12_debug_array_items.py::test_keywords_inside_array_items_are_checked
2 failed in 0.04s
```

The debug folders are skipped by a plain `python -m pytest -q exercises/chNN` or `solutions/chNN` run (see the root `conftest.py`), so those recorded counts are unchanged. Name the `debug` folder to run these checks.

**Hint.** `_walk` recurses into `properties` and into `anyOf`. Which other place can hold a nested schema?

<details><summary>Fix</summary>

Recurse into `items` of an array: `if "array" in types and isinstance(node.get("items"), dict): _walk(node["items"], f"{path}[]", depth, problems, counter)`. Every nested schema location must be walked, or its rules are skipped silently.

The change, from the broken file to `solutions/ch12/debug/fixed_ch12_array_items.py`:

```diff
--- exercises/ch12/debug/broken_ch12_array_items.py
+++ solutions/ch12/debug/fixed_ch12_array_items.py
@@ (lines around the change) @@
         for name, child in properties.items():
             _walk(child, f"{path}.{name}", depth + 1, problems, counter)
+    if "array" in types and isinstance(node.get("items"), dict):
+        _walk(node["items"], f"{path}[]", depth, problems, counter)
     for index, option in enumerate(node.get("anyOf", [])):
         _walk(option, f"{path}.anyOf[{index}]", depth, problems, counter)
```

After the fix:

```bash
python solutions/ch12/debug/reproduce_ch12_fixed.py
```

```text
['$.lines[]: additionalProperties must be false', '$.lines[]: not in required: days']
```

```bash
python -m pytest -q solutions/ch12/debug
```

```text
2 passed in 0.01s
```

</details>
