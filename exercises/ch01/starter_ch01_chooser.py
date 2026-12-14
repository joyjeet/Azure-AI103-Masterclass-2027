"""Chapter 1 exercise starter: rank Foundry services for a set of needs.

Complete the two functions. Do not edit trailhead_ai/ch01_service_chooser.py.
Run from the repository root:  python -m pytest -q exercises/ch01
"""
from __future__ import annotations

from trailhead_ai.ch01_service_chooser import TABLE, Option, validate_needs


def choose(needs: set[str], table: tuple[Option, ...] = TABLE, top: int = 3) -> list[Option]:
    """Return at most `top` options that match at least one need, best match first.

    Rules:
    1. Call validate_needs first (it raises ValueError for empty or unknown needs).
    2. The score of an option is the number of its signals that are in `needs`.
    3. Drop options with score 0.
    4. Sort by score, highest first. Options with the same score keep their table order.
    5. Raise ValueError if `top` is smaller than 1.
    """
    raise NotImplementedError("exercise: implement choose()")


def explain(needs: set[str], table: tuple[Option, ...] = TABLE, top: int = 3) -> str:
    """Return one line per chosen option, joined with newlines:

    "<rank>. <service> | matched: <matched signals, sorted, comma+space separated> | boundary: <boundary>"
    """
    raise NotImplementedError("exercise: implement explain()")
