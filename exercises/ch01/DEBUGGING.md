# Chapter 1: debugging scenario

A deliberately broken copy of real course code, a symptom you can reproduce offline, and checks that pass once you fix it. Every output below is the real output of the command above it. Run on 2026-12-14, macOS (Darwin x86_64), Python 3.15.2, pytest 9.2.0, from the repository root. No Azure call is made.

## The worst match is listed first

**Files.** Broken: `exercises/ch01/debug/broken_ch01_chooser.py` (a copy of `solutions/ch01/ch01_chooser_solution.py` with one change in `choose`). Reproduce: `exercises/ch01/debug/reproduce_ch01.py`. Checks: `exercises/ch01/debug/test_ch01_debug_chooser.py`.

**Symptom.** A learner adds the ranking to the chapter 1 chooser. For the needs `agent` and `custom_code`, the chapter says the hosted agent is the better fit, but the explanation lists the prompt agent first.

**Reproduce** (from the repository root; on Windows use `python` the same way, not run on Windows):

```bash
python exercises/ch01/debug/reproduce_ch01.py
```

Output:

```text
1. Prompt agent (Foundry Agent Service) | matched: agent | boundary: If you need custom code or a container, use hosted agents instead.
2. Hosted agent (Foundry Agent Service) | matched: agent, custom_code | boundary: If instructions and tools are enough, prompt agents are simpler.
```

**Run the checks:**

```bash
python -m pytest -q exercises/ch01/debug
```

Output (the failure lines and the summary; the full report also shows each traceback):

```text
test_best_match_comes_first: AssertionError: assert ['prompt_agen...hosted_agent'] == ['hosted_agen...prompt_agent']
test_explain_puts_the_best_match_on_line_one: AssertionError: assert False
FAILED exercises/ch01/debug/test_ch01_debug_chooser.py::test_best_match_comes_first
FAILED exercises/ch01/debug/test_ch01_debug_chooser.py::test_explain_puts_the_best_match_on_line_one
2 failed, 1 passed in 0.04s
```

The debug folders are skipped by a plain `python -m pytest -q exercises/chNN` or `solutions/chNN` run (see the root `conftest.py`), so those recorded counts are unchanged. Name the `debug` folder to run these checks.

**Hint.** Both rows match. Compare the scores in the `matched:` column with the order of the lines. What does `sort` do with a key that is not negated?

<details><summary>Fix</summary>

The sort key must be `(-score, position)`: highest score first, then table order. Without the minus sign the list is sorted from the lowest score up. The table-order tie-break still works, which is why a test with equal scores passes and hides the bug.

The change, from the broken file to `solutions/ch01/debug/fixed_ch01_chooser.py`:

```diff
--- exercises/ch01/debug/broken_ch01_chooser.py
+++ solutions/ch01/debug/fixed_ch01_chooser.py
@@ (lines around the change) @@
     scored = [(len(option.signals & wanted), position, option) for position, option in enumerate(table)]
     matches = [item for item in scored if item[0] > 0]
-    matches.sort(key=lambda item: (item[0], item[1]))  # score first, then table order
+    matches.sort(key=lambda item: (-item[0], item[1]))  # score first, then table order
     return [option for _, _, option in matches[:top]]
 
```

After the fix:

```bash
python solutions/ch01/debug/reproduce_ch01_fixed.py
```

```text
1. Hosted agent (Foundry Agent Service) | matched: agent, custom_code | boundary: If instructions and tools are enough, prompt agents are simpler.
2. Prompt agent (Foundry Agent Service) | matched: agent | boundary: If you need custom code or a container, use hosted agents instead.
```

```bash
python -m pytest -q solutions/ch01/debug
```

```text
3 passed in 0.02s
```

</details>
