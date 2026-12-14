"""Chapter 7 exercise starter: a pass rate and a self-critique (maker-checker) loop.

Fill in the two functions. Run the tests from the repository root:

    python -m pytest -q exercises/ch07

The tests fail until both functions are implemented. Standard library only. No model is called:
the tests pass in a fake maker and a deterministic checker.
"""
from __future__ import annotations

from typing import Callable


def pass_rate(scores: list[int], threshold: int = 3) -> float:
    """Share of scores that pass. A score passes when it is at or above the threshold.

    Return a fraction between 0.0 and 1.0. Raise ValueError for an empty list.
    """
    raise NotImplementedError("TODO: count the passing scores")


def reflection_loop(
    maker: Callable[[str | None], str],
    checker: Callable[[str], list[str]],
    max_iterations: int = 3,
) -> dict:
    """Draft, check, revise, with an iteration cap.

    - Call maker(None) for the first draft.
    - Call checker(draft). It returns a list of problems; an empty list means approved.
    - If there are problems and iterations remain, call maker(feedback), where feedback is
      the problems joined with "; ", and check again.
    - Stop when the checker approves or when max_iterations drafts were made.

    Return {"answer": last draft, "approved": bool, "iterations": number of drafts made,
    "escalate": True when the cap was reached without approval, "history": list of the
    problem lists, one per draft}. Raise ValueError when max_iterations is less than 1.
    """
    raise NotImplementedError("TODO: implement the loop with a cap and a fallback")
