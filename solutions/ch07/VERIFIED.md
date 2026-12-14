# Chapter 7: what was run, and what was not

Run on 2026-12-14 on macOS with Python 3.11.15 and pytest 9.2.0, from the `course_repo` folder.
(The interpreter named in the authoring brief has no pytest installed, so the system Python 3.11 was used:
`/usr/local/opt/python@3.11/bin/python3.11`. The commands below show it as `python`.)

## Reference solution and offline helper: run, passed

```
$ python -m pytest -q -p no:cacheprovider solutions/ch07
......................                                                   [100%]
22 passed in 0.05s
```

The 22 tests cover `solutions/ch07/ch07_reflection_solution.py` (pass rate, capped reflection loop) and
`src/python/trailhead_ai/ch07_evaluation.py` (F1 arithmetic, fabricated-number check on
`labs/ch07/eval_data.jsonl`, token totals from the documented usage shape, cost arithmetic, the latency formula,
a span latency breakdown and the indexer health verdict from the documented status shape).

## Starter: run, fails by design

```
$ python -m pytest -q -p no:cacheprovider exercises/ch07
=========================== short test summary info ============================
FAILED exercises/ch07/test_ch07_starter.py::test_pass_rate_uses_at_or_above_threshold
FAILED exercises/ch07/test_ch07_starter.py::test_pass_rate_rejects_empty_input
FAILED exercises/ch07/test_ch07_starter.py::test_good_first_draft_is_approved_without_revision
FAILED exercises/ch07/test_ch07_starter.py::test_bad_draft_is_revised_with_feedback
FAILED exercises/ch07/test_ch07_starter.py::test_cap_stops_the_loop_and_escalates
FAILED exercises/ch07/test_ch07_starter.py::test_cap_must_be_positive - NotIm...
6 failed in 0.06s
```

## Solution script output: run

```
$ PYTHONPATH=src/python python solutions/ch07/ch07_reflection_solution.py
answer: A wet tent incurs a drying fee of 12 euros.
approved: True
iterations: 2
escalate: False
history: [['number 30 is not in the sources'], []]
pass rate of scores [5, 4, 2, 1] at threshold 3: 0.5
```

The maker in this run is a scripted list of two drafts and the checker is the fabricated-number rule. No model was
called. The rule is a teaching stand-in, not the Groundedness evaluator.

## Not run
Every script under `labs/ch07/` calls Azure (Foundry evaluations, model deployments, Application Insights, Azure AI
Search). None was run: no Azure resource was created for this draft. They were checked only for Python syntax
(`ast.parse`). Run and capture them during production. `labs/ch07/eval_data.jsonl` is author-written sample data:
row 3 contains a deliberately fabricated price and row 4 a deliberately off-topic answer.
