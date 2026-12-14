"""DEBUGGING EXERCISE, chapter 7: a deliberately broken copy of solutions/ch07/ch07_reflection_solution.py.

One line of `pass_rate` (or the lines around it) differs from the checked solution. Do not use this
file as a reference. Read exercises/ch07/DEBUGGING.md, reproduce the symptom, fix the bug in this file,
then run from the repository root:  python -m pytest -q exercises/ch07/debug
Offline only: standard library and the course helpers. No Azure call.
"""
from __future__ import annotations

from typing import Callable


def pass_rate(scores: list[int], threshold: int = 3) -> float:
    """Share of scores at or above the threshold."""
    if not scores:
        raise ValueError("no scores to summarize")
    return sum(1 for score in scores if score > threshold) / len(scores)


def reflection_loop(
    maker: Callable[[str | None], str],
    checker: Callable[[str], list[str]],
    max_iterations: int = 3,
) -> dict:
    """Draft, check, revise. Stop on approval or at the cap; at the cap, ask for escalation."""
    if max_iterations < 1:
        raise ValueError("max_iterations must be at least 1")
    history: list[list[str]] = []
    feedback: str | None = None
    answer = ""
    for iteration in range(1, max_iterations + 1):
        answer = maker(feedback)
        problems = checker(answer)
        history.append(problems)
        if not problems:
            return {"answer": answer, "approved": True, "iterations": iteration, "escalate": False, "history": history}
        feedback = "; ".join(problems)
    return {"answer": answer, "approved": False, "iterations": max_iterations, "escalate": True, "history": history}


if __name__ == "__main__":
    from trailhead_ai.ch07_evaluation import unsupported_numbers

    context = "Tents must be returned dry. A wet tent incurs a drying fee of 12 euros."
    drafts = iter(["A wet tent costs 30 euros.", "A wet tent incurs a drying fee of 12 euros."])
    result = reflection_loop(
        maker=lambda feedback: next(drafts),
        checker=lambda draft: [f"number {n} is not in the sources" for n in unsupported_numbers(draft, context)],
    )
    for key, value in result.items():
        print(f"{key}: {value}")
    print("pass rate of scores [5, 4, 2, 1] at threshold 3:", pass_rate([5, 4, 2, 1]))
