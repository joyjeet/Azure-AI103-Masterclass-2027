# Chapter 6 exercise: fuse a keyword ranking and a vector ranking

**Goal.** Implement Reciprocal Rank Fusion (RRF), the method a hybrid query uses to merge a keyword
ranking and a vector ranking, and use it to search the Trailhead documents offline.

No Azure resource is needed. Standard library only.

## Task
1. Open `exercises/ch06/starter_ch06_rrf.py`.
2. Implement `rrf_fuse(rankings, k=60)`:
   - every list gives each of its ids the score `1 / (rank + k)`; `rank` is the 1-based position;
   - add the scores of an id across the lists;
   - return `(id, score)` pairs, highest score first; break ties by id in alphabetical order.
3. Implement `hybrid_search(query, corpus, top=3, k_nearest=5)`:
   - call `keyword_rank(query, corpus)` and `vector_rank(query, corpus, k=k_nearest)` from
     `trailhead_ai.ch06_retrieval`;
   - fuse the two lists with `rrf_fuse`;
   - return the ids of the first `top` results.
4. Run `python -m pytest -q exercises/ch06` from the repository root until all 6 tests pass.
5. Answer in your notes: for the query `overdue gear charge`, the keyword ranking puts `faq-1` first.
   Why does the fused ranking put `rental_policy-3` first?

## Rules
- Do not change the tests or `src/python/trailhead_ai/ch06_retrieval.py`.
- Do not sort by the raw keyword count or the cosine value. RRF uses positions only.
- Keep `k` a parameter. It is the RRF constant, not the number of nearest neighbours.

## Hints
- `enumerate(ranking, start=1)` gives the 1-based rank.
- A dictionary from id to running total is enough.
- `sorted(items, key=lambda pair: (-pair[1], pair[0]))` sorts by score, then by id.

## Check your work
The reference solution and its recorded test run are in `solutions/ch06/`.

`keyword_rank` and `vector_rank` are small teaching stand-ins. They are not the BM25 algorithm and not an
embedding model. The fusion step is the real formula from the documentation.
