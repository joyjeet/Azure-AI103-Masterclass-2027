# Chapter 3: debugging scenario

A deliberately broken copy of real course code, a symptom you can reproduce offline, and checks that pass once you fix it. Every output below is the real output of the command above it. Run on 2026-12-14, macOS (Darwin x86_64), Python 3.15.2, pytest 9.2.0, from the repository root. No Azure call is made.

## temperature=0.0 disappears from the request

**Files.** Broken: `exercises/ch03/debug/broken_ch03_request.py` (a copy of `solutions/ch03/ch03_request_solution.py` with one change in `build_request`). Reproduce: `exercises/ch03/debug/reproduce_ch03.py`. Checks: `exercises/ch03/debug/test_ch03_debug_request.py`.

**Symptom.** For repeatable answers a learner asks for `temperature=0.0`. The request dictionary that would be sent has no `temperature` key, so the service default would be used instead.

**Reproduce** (from the repository root; on Windows use `python` the same way, not run on Windows):

```bash
python exercises/ch03/debug/reproduce_ch03.py
```

Output:

```text
{
  "model": "trailhead-chat",
  "instructions": "You answer questions about Trailhead Gear Rentals. Answer in one sentence.",
  "input": "Question: Is fuel included with the stove?"
}
```

**Run the checks:**

```bash
python -m pytest -q exercises/ch03/debug
```

Output (the failure lines and the summary; the full report also shows each traceback):

```text
test_temperature_zero_is_sent: KeyError: 'temperature'
FAILED exercises/ch03/debug/test_ch03_debug_request.py::test_temperature_zero_is_sent
1 failed, 2 passed in 0.04s
```

The debug folders are skipped by a plain `python -m pytest -q exercises/chNN` or `solutions/chNN` run (see the root `conftest.py`), so those recorded counts are unchanged. Name the `debug` folder to run these checks.

**Hint.** Which values of a float are falsy in Python? Compare the check for `temperature` with the check for `top_p` a few lines below.

<details><summary>Fix</summary>

Test for `None`, not for truthiness: `if temperature is not None:`. 0.0 is a valid temperature (the documented range is 0 to 2) but it is falsy, so `if temperature:` skips it.

The change, from the broken file to `solutions/ch03/debug/fixed_ch03_request.py`:

```diff
--- exercises/ch03/debug/broken_ch03_request.py
+++ solutions/ch03/debug/fixed_ch03_request.py
@@ (lines around the change) @@
         "input": build_input(parts),
     }
-    if temperature:
+    if temperature is not None:
         request["temperature"] = temperature
     if top_p is not None:
```

After the fix:

```bash
python solutions/ch03/debug/reproduce_ch03_fixed.py
```

```text
{
  "model": "trailhead-chat",
  "instructions": "You answer questions about Trailhead Gear Rentals. Answer in one sentence.",
  "input": "Question: Is fuel included with the stove?",
  "temperature": 0.0
}
```

```bash
python -m pytest -q solutions/ch03/debug
```

```text
3 passed in 0.02s
```

</details>
