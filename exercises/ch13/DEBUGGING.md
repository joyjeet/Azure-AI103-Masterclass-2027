# Chapter 13: debugging scenario

A deliberately broken copy of real course code, a symptom you can reproduce offline, and checks that pass once you fix it. Every output below is the real output of the command above it. Run on 2026-12-14, macOS (Darwin x86_64), Python 3.15.2, pytest 9.2.0, from the repository root. No Azure call is made.

## WER is divided by the wrong word count

**Files.** Broken: `exercises/ch13/debug/broken_ch13_wer.py` (a copy of `solutions/ch13/wer.py` with one change in `word_error_rate`). Reproduce: `exercises/ch13/debug/reproduce_ch13.py`. Checks: `exercises/ch13/debug/test_ch13_debug_wer.py`.

**Symptom.** For one deleted word in a nine-word reference the WER should be 1/9 (11.1 percent), but the code reports 12.5 percent. An empty recognition result crashes with ZeroDivisionError.

**Reproduce** (from the repository root; on Windows use `python` the same way, not run on Windows):

```bash
python exercises/ch13/debug/reproduce_ch13.py
```

Output:

```text
{'substitutions': 0, 'deletions': 1, 'insertions': 0, 'reference_words': 9, 'wer': 0.125, 'percent': 12.5}
ZeroDivisionError: division by zero
```

**Run the checks:**

```bash
python -m pytest -q exercises/ch13/debug
```

Output (the failure lines and the summary; the full report also shows each traceback):

```text
test_one_deletion_in_nine_reference_words: assert (1, 9, 12.5) == (1, 9, 11.1)
test_empty_hypothesis_is_one_hundred_percent: ZeroDivisionError: division by zero
test_insertions_can_push_wer_above_one: assert 83.3 == 500.0
FAILED exercises/ch13/debug/test_ch13_debug_wer.py::test_one_deletion_in_nine_reference_words
FAILED exercises/ch13/debug/test_ch13_debug_wer.py::test_empty_hypothesis_is_one_hundred_percent
FAILED exercises/ch13/debug/test_ch13_debug_wer.py::test_insertions_can_push_wer_above_one
3 failed in 0.04s
```

The debug folders are skipped by a plain `python -m pytest -q exercises/chNN` or `solutions/chNN` run (see the root `conftest.py`), so those recorded counts are unchanged. Name the `debug` folder to run these checks.

**Hint.** WER = (I + D + S) / N. Which transcript is N counted from?

<details><summary>Fix</summary>

Divide by the number of words in the human-labelled reference: `wer = (s + d + ins) / len(ref)`. The reference is never empty (the function raises earlier), so the division is safe, and a result can legitimately exceed 100 percent when there are many insertions.

The change, from the broken file to `solutions/ch13/debug/fixed_ch13_wer.py`:

```diff
--- exercises/ch13/debug/broken_ch13_wer.py
+++ solutions/ch13/debug/fixed_ch13_wer.py
@@ (lines around the change) @@
             ins += 1
             j -= 1
-    wer = (s + d + ins) / len(hyp)
+    wer = (s + d + ins) / len(ref)
     return {"substitutions": s, "deletions": d, "insertions": ins, "reference_words": len(ref),
             "wer": wer, "percent": round(wer * 100, 1)}
```

After the fix:

```bash
python solutions/ch13/debug/reproduce_ch13_fixed.py
```

```text
{'substitutions': 0, 'deletions': 1, 'insertions': 0, 'reference_words': 9, 'wer': 0.1111111111111111, 'percent': 11.1}
{'substitutions': 0, 'deletions': 3, 'insertions': 0, 'reference_words': 3, 'wer': 1.0, 'percent': 100.0}
```

```bash
python -m pytest -q solutions/ch13/debug
```

```text
3 passed in 0.02s
```

</details>
