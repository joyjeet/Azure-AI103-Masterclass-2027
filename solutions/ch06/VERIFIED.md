# Chapter 6: what was run, and what was not

Run on 2026-12-14 on macOS with Python 3.11.15 and pytest 9.2.0, from the `course_repo` folder.
(The interpreter named in the authoring brief has no pytest installed, so the system Python 3.11 was used:
`/usr/local/opt/python@3.11/bin/python3.11`. The commands below show it as `python`.)

## Reference solution and offline helper: run, passed

```
$ python -m pytest -q -p no:cacheprovider solutions/ch06
.................                                                        [100%]
17 passed in 0.06s
```

The 17 tests cover `solutions/ch06/ch06_rrf_solution.py` (Reciprocal Rank Fusion, hybrid search) and
`src/python/trailhead_ai/ch06_retrieval.py` (chunking with overlap, corpus loading, cosine similarity, grounded
prompt, Custom Web API skill response contract).

## Starter: run, fails by design

```
$ python -m pytest -q -p no:cacheprovider exercises/ch06
=========================== short test summary info ============================
FAILED exercises/ch06/test_ch06_starter.py::test_single_list_keeps_its_order
FAILED exercises/ch06/test_ch06_starter.py::test_document_in_both_lists_wins
FAILED exercises/ch06/test_ch06_starter.py::test_ties_are_broken_by_id - NotI...
FAILED exercises/ch06/test_ch06_starter.py::test_k_changes_the_scores - NotIm...
FAILED exercises/ch06/test_ch06_starter.py::test_hybrid_finds_the_late_fee_rule
FAILED exercises/ch06/test_ch06_starter.py::test_hybrid_answers_when_no_keyword_matches
6 failed in 0.13s
```

## Solution script output: run

```
$ PYTHONPATH=src/python python solutions/ch06/ch06_rrf_solution.py
overdue gear charge
  keyword: ['faq-1', 'rental_policy-1', 'rental_policy-3']
  vector:  ['rental_policy-3']
  fused:   rental_policy-3  0.03227
  fused:   faq-1  0.01639
  fused:   rental_policy-1  0.01613
Can I get my money back if I cancel?
  keyword: []
  vector:  ['rental_policy-4']
  fused:   rental_policy-4  0.01639
```

`keyword_rank` and `vector_rank` are teaching stand-ins (a term count and a hand-made concept vector). They are
not BM25 and not an embedding model, so these rankings say nothing about what Azure AI Search returns.

## Not run
Every script under `labs/ch06/` calls Azure (Azure AI Search, model deployments, Blob Storage). None was run:
no Azure resource was created for this draft. They were checked only for Python syntax (`ast.parse`). Run and
capture them during production.
