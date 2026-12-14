# Chapter 14: debugging scenario

A deliberately broken copy of real course code, a symptom you can reproduce offline, and checks that pass once you fix it. Every output below is the real output of the command above it. Run on 2026-12-14, macOS (Darwin x86_64), Python 3.15.2, pytest 9.2.0, from the repository root. No Azure call is made.

## Extract fields are rejected although the analyzer enables confidence

**Files.** Broken: `exercises/ch14/debug/broken_ch14_extract_confidence.py` (a copy of `solutions/ch14/analyzer_check.py` with one change in `_check_field`). Reproduce: `exercises/ch14/debug/reproduce_ch14.py`. Checks: `exercises/ch14/debug/test_ch14_debug_extract_confidence.py`.

**Symptom.** The reviewed analyzer `solutions/ch14/damage_form_analyzer.json` sets `estimateFieldSourceAndConfidence: true` in `config`. The checker still reports that both `extract` fields require `estimateSourceAndConfidence`.

**Reproduce** (from the repository root; on Windows use `python` the same way, not run on Windows):

```bash
python exercises/ch14/debug/reproduce_ch14.py
```

Output:

```text
{'errors': ['fields.BookingNumber: extract requires estimateSourceAndConfidence', 'fields.TotalFeesEur: extract requires estimateSourceAndConfidence'], 'warnings': []}
```

**Run the checks:**

```bash
python -m pytest -q exercises/ch14/debug
```

Output (the failure lines and the summary; the full report also shows each traceback):

```text
test_reviewed_analyzer_has_no_errors: AssertionError: assert ['fields.Book...ndConfidence'] == []
test_analyzer_level_setting_is_enough_for_extract: AssertionError: assert ['fields.Book...ndConfidence'] == []
FAILED exercises/ch14/debug/test_ch14_debug_extract_confidence.py::test_reviewed_analyzer_has_no_errors
FAILED exercises/ch14/debug/test_ch14_debug_extract_confidence.py::test_analyzer_level_setting_is_enough_for_extract
2 failed, 1 passed in 0.05s
```

The debug folders are skipped by a plain `python -m pytest -q exercises/chNN` or `solutions/chNN` run (see the root `conftest.py`), so those recorded counts are unchanged. Name the `debug` folder to run these checks.

**Hint.** Where can the setting be switched on: per field, per analyzer, or both? Which of the two does the broken line read?

<details><summary>Fix</summary>

Fall back to the analyzer-level setting when the field does not set its own: `field.get("estimateSourceAndConfidence", analyzer_level)`. A field that sets the value explicitly still overrides the analyzer.

The change, from the broken file to `solutions/ch14/debug/fixed_ch14_extract_confidence.py`:

```diff
--- exercises/ch14/debug/broken_ch14_extract_confidence.py
+++ solutions/ch14/debug/fixed_ch14_extract_confidence.py
@@ (lines around the change) @@
     if method is not None and method not in METHODS:
         errors.append(f"{path}: method must be one of " + ", ".join(METHODS))
-    if method == "extract" and not field.get("estimateSourceAndConfidence"):
+    if method == "extract" and not field.get("estimateSourceAndConfidence", analyzer_level):
         errors.append(f"{path}: extract requires estimateSourceAndConfidence")
     if method == "classify" and not field.get("enum"):
```

After the fix:

```bash
python solutions/ch14/debug/reproduce_ch14_fixed.py
```

```text
{'errors': [], 'warnings': []}
```

```bash
python -m pytest -q solutions/ch14/debug
```

```text
3 passed in 0.01s
```

</details>
