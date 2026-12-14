"""DEBUGGING EXERCISE, chapter 1: a deliberately broken copy of solutions/ch01/ch01_chooser_solution.py.

One line of `choose` (or the lines around it) differs from the checked solution. Do not use this
file as a reference. Read exercises/ch01/DEBUGGING.md, reproduce the symptom, fix the bug in this file,
then run from the repository root:  python -m pytest -q exercises/ch01/debug
Offline only: standard library and the course helpers. No Azure call.
"""
from __future__ import annotations

from trailhead_ai.ch01_service_chooser import TABLE, Option, validate_needs


def choose(needs: set[str], table: tuple[Option, ...] = TABLE, top: int = 3) -> list[Option]:
    """Return at most `top` options that match at least one need, best match first."""
    wanted = validate_needs(needs, table)
    if top < 1:
        raise ValueError("top must be 1 or more")
    scored = [(len(option.signals & wanted), position, option) for position, option in enumerate(table)]
    matches = [item for item in scored if item[0] > 0]
    matches.sort(key=lambda item: (item[0], item[1]))  # score first, then table order
    return [option for _, _, option in matches[:top]]


def explain(needs: set[str], table: tuple[Option, ...] = TABLE, top: int = 3) -> str:
    """One line per chosen option: rank, service, matched signals, documented boundary."""
    wanted = validate_needs(needs, table)
    lines = []
    for rank, option in enumerate(choose(wanted, table, top), start=1):
        matched = ", ".join(sorted(option.signals & wanted))
        lines.append(f"{rank}. {option.service} | matched: {matched} | boundary: {option.boundary}")
    return "\n".join(lines)


if __name__ == "__main__":
    # Example (from the repository root, macOS or Linux shell):
    #   PYTHONPATH=src/python python solutions/ch01/ch01_chooser_solution.py ground_on_org_content citations
    import sys

    print(explain(set(sys.argv[1:])))
