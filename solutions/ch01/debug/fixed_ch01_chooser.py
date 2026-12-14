"""DEBUGGING EXERCISE, chapter 1: the fixed file. Its code is the same as solutions/ch01/ch01_chooser_solution.py.

Compare it with exercises/ch01/debug/broken_ch01_chooser.py. Check it from the repository root:
    python -m pytest -q solutions/ch01/debug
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
    matches.sort(key=lambda item: (-item[0], item[1]))  # score first, then table order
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
