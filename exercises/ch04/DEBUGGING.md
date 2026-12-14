# Chapter 4: debugging scenario

A deliberately broken copy of real course code, a symptom you can reproduce offline, and checks that pass once you fix it. Every output below is the real output of the command above it. Run on 2026-12-14, macOS (Darwin x86_64), Python 3.15.2, pytest 9.2.0, from the repository root. No Azure call is made.

## The retry loop gives up one call too early

**Files.** Broken: `exercises/ch04/debug/broken_ch04_retry.py` (a copy of `solutions/ch04/ch04_retry_solution.py` with one change in `call_with_retry`). Reproduce: `exercises/ch04/debug/reproduce_ch04.py`. Checks: `exercises/ch04/debug/test_ch04_debug_retry.py`.

**Symptom.** With `max_retries=2` the caller expects the first call plus two retries, three calls in total. The loop stops after two calls and still reports "after 2 retries".

**Reproduce** (from the repository root; on Windows use `python` the same way, not run on Windows):

```bash
python exercises/ch04/debug/reproduce_ch04.py
```

Output:

```text
RetriesExhausted: still rate limited after 2 retries
calls made: 2
```

**Run the checks:**

```bash
python -m pytest -q exercises/ch04/debug
```

Output (the failure lines and the summary; the full report also shows each traceback):

```text
test_two_retries_mean_three_calls: assert (2, 1) == (3, 2)
test_success_on_the_last_allowed_retry: trailhead_ai.ch04_rate_limits.RateLimited: Rate limit is exceeded
FAILED exercises/ch04/debug/test_ch04_debug_retry.py::test_two_retries_mean_three_calls
FAILED exercises/ch04/debug/test_ch04_debug_retry.py::test_success_on_the_last_allowed_retry
2 failed, 1 passed in 0.04s
```

The debug folders are skipped by a plain `python -m pytest -q exercises/chNN` or `solutions/chNN` run (see the root `conftest.py`), so those recorded counts are unchanged. Name the `debug` folder to run these checks.

**Hint.** Count `retries` by hand for an always-failing call. After the second failure, what is `retries`, and does the comparison let a second retry happen?

<details><summary>Fix</summary>

Give up only when the count is larger than the maximum: `if retries > max_retries:`. With `>=` the last allowed retry is never made, and the error message overstates how many retries happened.

The change, from the broken file to `solutions/ch04/debug/fixed_ch04_retry.py`:

```diff
--- exercises/ch04/debug/broken_ch04_retry.py
+++ solutions/ch04/debug/fixed_ch04_retry.py
@@ (lines around the change) @@
         except RateLimited as err:                      # only a 429 is retried
             retries += 1
-            if retries >= max_retries:
+            if retries > max_retries:
                 raise RetriesExhausted(f"still rate limited after {max_retries} retries") from err
             sleep(retry_delay_ms(retries, err.headers, rand=rand) / 1000)
```

After the fix:

```bash
python solutions/ch04/debug/reproduce_ch04_fixed.py
```

```text
RetriesExhausted: still rate limited after 2 retries
calls made: 3
```

```bash
python -m pytest -q solutions/ch04/debug
```

```text
3 passed in 0.02s
```

</details>
