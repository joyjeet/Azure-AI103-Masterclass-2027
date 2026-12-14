"""DEBUGGING EXERCISE, chapter 6: the fixed file. Its code is the same as solutions/ch06/ch06_rrf_solution.py.

Compare it with exercises/ch06/debug/broken_ch06_rrf.py. Check it from the repository root:
    python -m pytest -q solutions/ch06/debug
"""
from __future__ import annotations

from trailhead_ai.ch06_retrieval import Chunk, keyword_rank, vector_rank


def rrf_fuse(rankings: list[list[str]], k: int = 60) -> list[tuple[str, float]]:
    """Merge several ranked lists of ids into one list of (id, score), best first."""
    scores: dict[str, float] = {}
    for ranking in rankings:
        for rank, doc_id in enumerate(ranking, start=1):
            scores[doc_id] = scores.get(doc_id, 0.0) + 1.0 / (rank + k)
    return sorted(scores.items(), key=lambda pair: (-pair[1], pair[0]))


def hybrid_search(query: str, corpus: list[Chunk], top: int = 3, k_nearest: int = 5) -> list[str]:
    """Run the keyword and the vector ranking on one query and fuse them with RRF."""
    by_keyword = keyword_rank(query, corpus)
    by_vector = vector_rank(query, corpus, k=k_nearest)
    fused = rrf_fuse([by_keyword, by_vector])
    return [doc_id for doc_id, _ in fused[:top]]


if __name__ == "__main__":
    from trailhead_ai.ch06_retrieval import load_corpus

    docs = load_corpus()
    for question in ("overdue gear charge", "Can I get my money back if I cancel?"):
        print(question)
        print("  keyword:", keyword_rank(question, docs))
        print("  vector: ", vector_rank(question, docs))
        for doc_id, score in rrf_fuse([keyword_rank(question, docs), vector_rank(question, docs)])[:3]:
            print(f"  fused:   {doc_id}  {score:.5f}")
