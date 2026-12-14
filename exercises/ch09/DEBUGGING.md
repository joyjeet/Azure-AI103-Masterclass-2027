# Chapter 9: debugging scenario

A deliberately broken copy of real course code, a symptom you can reproduce offline, and checks that pass once you fix it. Every output below is the real output of the command above it. Run on 2026-12-14, macOS (Darwin x86_64), Python 3.15.2, pytest 9.2.0, from the repository root. No Azure call is made.

## A rejected refund is paid anyway

**Files.** Broken: `exercises/ch09/debug/broken_ch09_approval_gate.py` (a copy of `solutions/ch09/ch09_approval_gate_solution.py` with one change in `process_tool_calls`). Reproduce: `exercises/ch09/debug/reproduce_ch09.py`. Checks: `exercises/ch09/debug/test_ch09_debug_approval_gate.py`.

**Symptom.** A reviewer rejects the `issue_refund` call. The result contains the rejection, but also a second output for the same call with status `refunded`, and the refund ledger has an entry.

**Reproduce** (from the repository root; on Windows use `python` the same way, not run on Windows):

```bash
python exercises/ch09/debug/reproduce_ch09.py
```

Output:

```text
output: {'call_id': 'c2', 'output': {'error': 'rejected by reviewer'}}
output: {'call_id': 'c2', 'output': {'status': 'refunded', 'booking_id': 'B-1001', 'amount_eur': 44.98}}
audit:  {'call_id': 'c2', 'name': 'issue_refund', 'decision': 'rejected'}
audit:  {'call_id': 'c2', 'name': 'issue_refund', 'decision': 'approved'}
ledger: [{'booking_id': 'B-1001', 'amount_eur': 44.98}]
```

**Run the checks:**

```bash
python -m pytest -q exercises/ch09/debug
```

Output (the failure lines and the summary; the full report also shows each traceback):

```text
test_a_rejected_call_never_runs: AssertionError: assert [{'booking_id..._eur': 44.98}] == []
test_a_rejected_call_has_exactly_one_output: AssertionError: assert [{'call_id': ...eur': 44.98}}] == [{'call_id': ...y reviewer'}}]
FAILED exercises/ch09/debug/test_ch09_debug_approval_gate.py::test_a_rejected_call_never_runs
FAILED exercises/ch09/debug/test_ch09_debug_approval_gate.py::test_a_rejected_call_has_exactly_one_output
2 failed, 1 passed in 0.04s
```

The debug folders are skipped by a plain `python -m pytest -q exercises/chNN` or `solutions/chNN` run (see the root `conftest.py`), so those recorded counts are unchanged. Name the `debug` folder to run these checks.

**Hint.** Follow the code after the rejection is recorded. Which statement should stop this iteration of the loop?

<details><summary>Fix</summary>

Add `continue` after recording the rejection. Without it, execution falls through to `decision = "approved"` and the function runs. This is the most important line of an approval gate: a rejected call must never reach the tool.

The change, from the broken file to `solutions/ch09/debug/fixed_ch09_approval_gate.py`:

```diff
--- exercises/ch09/debug/broken_ch09_approval_gate.py
+++ solutions/ch09/debug/fixed_ch09_approval_gate.py
@@ (lines around the change) @@
                 outputs.append({"call_id": call_id, "output": {"error": "rejected by reviewer"}})
                 audit.append({"call_id": call_id, "name": name, "decision": "rejected"})
+                continue
             decision = "approved"
         else:
```

After the fix:

```bash
python solutions/ch09/debug/reproduce_ch09_fixed.py
```

```text
output: {'call_id': 'c2', 'output': {'error': 'rejected by reviewer'}}
audit:  {'call_id': 'c2', 'name': 'issue_refund', 'decision': 'rejected'}
ledger: []
```

```bash
python -m pytest -q solutions/ch09/debug
```

```text
3 passed in 0.01s
```

</details>
