# Chapter 6: debugging scenario

A deliberately broken copy of real course code, a symptom you can reproduce offline, and checks that pass once you fix it. Every output below is the real output of the command above it. Run on 2026-12-14, macOS (Darwin x86_64), Python 3.15.2, pytest 9.2.0, from the repository root. No Azure call is made.

## RRF scores are slightly too high

**Files.** Broken: `exercises/ch06/debug/broken_ch06_rrf.py` (a copy of `solutions/ch06/ch06_rrf_solution.py` with one change in `rrf_fuse`). Reproduce: `exercises/ch06/debug/reproduce_ch06.py`. Checks: `exercises/ch06/debug/test_ch06_debug_rrf.py`.

**Symptom.** The fused order looks right, but the top score does not match the hand calculation from the chapter (1/(rank + 60) with ranks starting at 1).

**Reproduce** (from the repository root; on Windows use `python` the same way, not run on Windows):

```bash
python exercises/ch06/debug/reproduce_ch06.py
```

Output:

```text
c  0.032796
a  0.016667
b  0.016393
d  0.016393
expected top score 1/63 + 1/61 = 0.032266
```

**Run the checks:**

```bash
python -m pytest -q exercises/ch06/debug
```

Output (the failure lines and the summary; the full report also shows each traceback):

```text
test_first_place_scores_one_over_61: assert 0.016666666666666666 == 0.01639344262295082 ± 1.6e-08
test_document_in_both_lists: AssertionError: assert ('c', 0.03279569892473118) == ('c', 0.03226...696 ± 3.2e-08)
test_k_equal_to_one: AssertionError: assert [('a', 1.0)] == [('a', 0.5 ± 5.0e-07)]
FAILED exercises/ch06/debug/test_ch06_debug_rrf.py::test_first_place_scores_one_over_61
FAILED exercises/ch06/debug/test_ch06_debug_rrf.py::test_document_in_both_lists
FAILED exercises/ch06/debug/test_ch06_debug_rrf.py::test_k_equal_to_one - Ass...
3 failed in 0.04s
```

The debug folders are skipped by a plain `python -m pytest -q exercises/chNN` or `solutions/chNN` run (see the root `conftest.py`), so those recorded counts are unchanged. Name the `debug` folder to run these checks.

**Hint.** What is the first value `enumerate` produces when no `start` is given? Compute the score of a first-place document with that value.

<details><summary>Fix</summary>

Ranks start at 1: `enumerate(ranking, start=1)`. With ranks from 0 every term is 1/(rank + 60) for a rank one too small. The order often stays the same, so a test that checks only the order passes; only a test that checks the score finds the bug.

The change, from the broken file to `solutions/ch06/debug/fixed_ch06_rrf.py`:

```diff
--- exercises/ch06/debug/broken_ch06_rrf.py
+++ solutions/ch06/debug/fixed_ch06_rrf.py
@@ (lines around the change) @@
     scores: dict[str, float] = {}
     for ranking in rankings:
-        for rank, doc_id in enumerate(ranking):
+        for rank, doc_id in enumerate(ranking, start=1):
             scores[doc_id] = scores.get(doc_id, 0.0) + 1.0 / (rank + k)
     return sorted(scores.items(), key=lambda pair: (-pair[1], pair[0]))
```

After the fix:

```bash
python solutions/ch06/debug/reproduce_ch06_fixed.py
```

```text
c  0.032266
a  0.016393
b  0.016129
d  0.016129
expected top score 1/63 + 1/61 = 0.032266
```

```bash
python -m pytest -q solutions/ch06/debug
```

```text
3 passed in 0.02s
```

</details>
