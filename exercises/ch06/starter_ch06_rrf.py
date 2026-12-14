"""Chapter 6 exercise starter: Reciprocal Rank Fusion and a small hybrid search.

Fill in the two functions. Run the tests from the repository root:

    python -m pytest -q exercises/ch06

The tests fail until both functions are implemented. Standard library only.
"""
from __future__ import annotations

from trailhead_ai.ch06_retrieval import Chunk, keyword_rank, vector_rank


def rrf_fuse(rankings: list[list[str]], k: int = 60) -> list[tuple[str, float]]:
    """Merge several ranked lists of ids into one list of (id, score), best first.

    Each list contributes 1 / (rank + k) for every id it contains, where rank is the
    1-based position of the id in that list. The scores of an id are added together.
    Sort by score, highest first. Break ties by id in alphabetical order.
    """
    raise NotImplementedError("TODO: implement Reciprocal Rank Fusion")


def hybrid_search(query: str, corpus: list[Chunk], top: int = 3, k_nearest: int = 5) -> list[str]:
    """Return the ids of the `top` best chunks for the query.

    Run keyword_rank and vector_rank (with k=k_nearest) on the same query, fuse the two
    rankings with rrf_fuse, and return only the ids of the first `top` results.
    """
    raise NotImplementedError("TODO: run both rankings and fuse them")
