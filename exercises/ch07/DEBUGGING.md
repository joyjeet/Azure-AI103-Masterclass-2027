# Chapter 7: debugging scenario

A deliberately broken copy of real course code, a symptom you can reproduce offline, and checks that pass once you fix it. Every output below is the real output of the command above it. Run on 2026-12-14, macOS (Darwin x86_64), Python 3.15.2, pytest 9.2.0, from the repository root. No Azure call is made.

## A score equal to the threshold counts as a failure

**Files.** Broken: `exercises/ch07/debug/broken_ch07_pass_rate.py` (a copy of `solutions/ch07/ch07_reflection_solution.py` with one change in `pass_rate`). Reproduce: `exercises/ch07/debug/reproduce_ch07.py`. Checks: `exercises/ch07/debug/test_ch07_debug_pass_rate.py`.

**Symptom.** The evaluator documentation says that scores at or above the threshold pass. For scores 5, 4, 3, 2 with threshold 3 the pass rate should be 0.75, but the code reports 0.5.

**Reproduce** (from the repository root; on Windows use `python` the same way, not run on Windows):

```bash
python exercises/ch07/debug/reproduce_ch07.py
```

Output:

```text
pass_rate([5, 4, 3, 2])              -> 0.5
pass_rate([5, 4, 3, 2], threshold=4) -> 0.25
```

**Run the checks:**

```bash
python -m pytest -q exercises/ch07/debug
```

Output (the failure lines and the summary; the full report also shows each traceback):

```text
test_a_score_equal_to_the_threshold_passes: assert 0.0 == 1.0
test_default_threshold_three: assert 0.5 == 0.75 ± 7.5e-07
test_threshold_four: assert 0.25 == 0.5 ± 5.0e-07
FAILED exercises/ch07/debug/test_ch07_debug_pass_rate.py::test_a_score_equal_to_the_threshold_passes
FAILED exercises/ch07/debug/test_ch07_debug_pass_rate.py::test_default_threshold_three
FAILED exercises/ch07/debug/test_ch07_debug_pass_rate.py::test_threshold_four
3 failed in 0.04s
```

The debug folders are skipped by a plain `python -m pytest -q exercises/chNN` or `solutions/chNN` run (see the root `conftest.py`), so those recorded counts are unchanged. Name the `debug` folder to run these checks.

**Hint.** Which of the four scores is treated differently from the documentation? Look at the comparison operator.

<details><summary>Fix</summary>

Use `score >= threshold`. Boundary values are where `>` and `>=` differ, so the tests check a score exactly at the threshold.

The change, from the broken file to `solutions/ch07/debug/fixed_ch07_pass_rate.py`:

```diff
--- exercises/ch07/debug/broken_ch07_pass_rate.py
+++ solutions/ch07/debug/fixed_ch07_pass_rate.py
@@ (lines around the change) @@
     if not scores:
         raise ValueError("no scores to summarize")
-    return sum(1 for score in scores if score > threshold) / len(scores)
+    return sum(1 for score in scores if score >= threshold) / len(scores)
 
 
```

After the fix:

```bash
python solutions/ch07/debug/reproduce_ch07_fixed.py
```

```text
pass_rate([5, 4, 3, 2])              -> 0.75
pass_rate([5, 4, 3, 2], threshold=4) -> 0.5
```

```bash
python -m pytest -q solutions/ch07/debug
```

```text
3 passed in 0.01s
```

</details>
