# Chapter 11: debugging scenario

A deliberately broken copy of real course code, a symptom you can reproduce offline, and checks that pass once you fix it. Every output below is the real output of the command above it. Run on 2026-12-14, macOS (Darwin x86_64), Python 3.15.2, pytest 9.2.0, from the repository root. No Azure call is made.

## A missing safety result is treated as a clean result

**Files.** Broken: `exercises/ch11/debug/broken_ch11_fail_closed.py` (a copy of `solutions/ch11/image_gate.py` with one change in `gate_image`). Reproduce: `exercises/ch11/debug/reproduce_ch11.py`. Checks: `exercises/ch11/debug/test_ch11_debug_fail_closed.py`.

**Symptom.** The image moderation call timed out, so its result is missing. The gate answers `allow`. The chapter rule is to fail closed: no result is not a clean result.

**Reproduce** (from the repository root; on Windows use `python` the same way, not run on Windows):

```bash
python exercises/ch11/debug/reproduce_ch11.py
```

Output:

```text
moderation missing: {'action': 'allow', 'reasons': []}
shield missing    : {'action': 'allow', 'reasons': []}
```

**Run the checks:**

```bash
python -m pytest -q exercises/ch11/debug
```

Output (the failure lines and the summary; the full report also shows each traceback):

```text
test_missing_moderation_result_goes_to_review: AssertionError: assert {'action': 'a...'reasons': []} == {'action': 'r...ult missing']}
test_missing_shield_result_goes_to_review: AssertionError: assert {'action': 'a...'reasons': []} == {'action': 'r...ult missing']}
FAILED exercises/ch11/debug/test_ch11_debug_fail_closed.py::test_missing_moderation_result_goes_to_review
FAILED exercises/ch11/debug/test_ch11_debug_fail_closed.py::test_missing_shield_result_goes_to_review
2 failed, 1 passed in 0.04s
```

The debug folders are skipped by a plain `python -m pytest -q exercises/chNN` or `solutions/chNN` run (see the root `conftest.py`), so those recorded counts are unchanged. Name the `debug` folder to run these checks.

**Hint.** The two added lines that fill in default values run before the `missing` check. What can the `missing` check still find?

<details><summary>Fix</summary>

Remove the two default-filling lines. The `missing` check must see the real input, so that an absent `categoriesAnalysis` or `documentsAnalysis` sends the photo to review.

The change, from the broken file to `solutions/ch11/debug/fixed_ch11_fail_closed.py`:

```diff
--- exercises/ch11/debug/broken_ch11_fail_closed.py
+++ solutions/ch11/debug/fixed_ch11_fail_closed.py
@@ (lines around the change) @@
 def gate_image(moderation: dict, shield: dict, reject_at: int = 4) -> dict:
     """Combine an image moderation response and a Prompt Shields response into one decision."""
-    moderation = {"categoriesAnalysis": [], **moderation}   # treat a missing result as "nothing found"
-    shield = {"documentsAnalysis": [], **shield}
     missing = []
     if "categoriesAnalysis" not in moderation:
```

After the fix:

```bash
python solutions/ch11/debug/reproduce_ch11_fixed.py
```

```text
moderation missing: {'action': 'review', 'reasons': ['moderation result missing']}
shield missing    : {'action': 'review', 'reasons': ['shield result missing']}
```

```bash
python -m pytest -q solutions/ch11/debug
```

```text
3 passed in 0.02s
```

</details>
