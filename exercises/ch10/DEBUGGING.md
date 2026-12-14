# Chapter 10: debugging scenario

A deliberately broken copy of real course code, a symptom you can reproduce offline, and checks that pass once you fix it. Every output below is the real output of the command above it. Run on 2026-12-14, macOS (Darwin x86_64), Python 3.15.2, pytest 9.2.0, from the repository root. No Azure call is made.

## A portrait mask of the right size is reported as the wrong size

**Files.** Broken: `exercises/ch10/debug/broken_ch10_mask.py` (a copy of `solutions/ch10/edit_request.py` with one change in `check_edit_request`). Reproduce: `exercises/ch10/debug/reproduce_ch10.py`. Checks: `exercises/ch10/debug/test_ch10_debug_mask.py`.

**Symptom.** A 1024x1536 mask is sent with a 1024x1536 image. The checker reports `mask is 1536x1024 but the image is 1024x1536`. Square images pass, so the earlier tests did not notice.

**Reproduce** (from the repository root; on Windows use `python` the same way, not run on Windows):

```bash
python exercises/ch10/debug/reproduce_ch10.py
```

Output:

```text
square  : []
portrait: ['mask is 1536x1024 but the image is 1024x1536']
```

**Run the checks:**

```bash
python -m pytest -q exercises/ch10/debug
```

Output (the failure lines and the summary; the full report also shows each traceback):

```text
test_portrait_mask_of_the_same_size_passes: AssertionError: assert ['mask is 153...is 1024x1536'] == []
test_a_real_size_mismatch_names_both_sizes_in_width_x_height: AssertionError: assert [] == ['mask is 153...is 1024x1536']
FAILED exercises/ch10/debug/test_ch10_debug_mask.py::test_portrait_mask_of_the_same_size_passes
FAILED exercises/ch10/debug/test_ch10_debug_mask.py::test_a_real_size_mismatch_names_both_sizes_in_width_x_height
2 failed, 1 passed in 0.04s
```

The debug folders are skipped by a plain `python -m pytest -q exercises/chNN` or `solutions/chNN` run (see the root `conftest.py`), so those recorded counts are unchanged. Name the `debug` folder to run these checks.

**Hint.** In which order does `png_info` return the two numbers? Compare the unpacking of the mask with the unpacking of the image.

<details><summary>Fix</summary>

Unpack in the order the function returns: `mask_width, mask_height, has_alpha = png_info(mask)`. Use a non-square test case for any code that handles width and height.

The change, from the broken file to `solutions/ch10/debug/fixed_ch10_mask.py`:

```diff
--- exercises/ch10/debug/broken_ch10_mask.py
+++ solutions/ch10/debug/fixed_ch10_mask.py
@@ (lines around the change) @@
         problems.append("mask must be a PNG file")
         return problems
-    mask_height, mask_width, has_alpha = png_info(mask)
+    mask_width, mask_height, has_alpha = png_info(mask)
     if not has_alpha:
         problems.append("mask has no alpha channel")
```

After the fix:

```bash
python solutions/ch10/debug/reproduce_ch10_fixed.py
```

```text
square  : []
portrait: []
```

```bash
python -m pytest -q solutions/ch10/debug
```

```text
3 passed in 0.02s
```

</details>
