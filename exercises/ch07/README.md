# Chapter 7 exercise: a pass rate and a self-critique loop with a cap

**Goal.** Implement the two small pieces of logic behind this chapter: how evaluator scores become a pass
rate, and how a reflection (maker-checker) loop revises a draft until a checker approves it or a cap is reached.

No Azure resource and no model are needed. The tests use a scripted "maker" and a deterministic checker.

## Task
1. Open `exercises/ch07/starter_ch07_reflection.py`.
2. Implement `pass_rate(scores, threshold=3)`: a score passes when it is **at or above** the threshold.
   Return passed / total. Raise `ValueError` for an empty list.
3. Implement `reflection_loop(maker, checker, max_iterations=3)`:
   - `maker(None)` returns the first draft; `maker(feedback)` returns a revision;
   - `checker(draft)` returns a list of problems; an empty list means approved;
   - feedback is the problems joined with `"; "`;
   - stop on approval or after `max_iterations` drafts;
   - return `answer`, `approved`, `iterations`, `escalate` and `history` as the docstring describes.
4. Run `python -m pytest -q exercises/ch07` from the repository root until all 6 tests pass.
5. Answer in your notes: why does the loop need a cap, and what should happen when the cap is reached?

## Rules
- Do not change the tests or `src/python/trailhead_ai/ch07_evaluation.py`.
- Do not call the maker again after the checker approved a draft.
- When the cap is reached, return the last draft with `escalate` set to `True`. Do not raise an exception.

## Hints
- A `for` loop over `range(max_iterations)` with an early `return` is enough.
- Keep the feedback in a variable that starts as `None`.
- `sum(1 for s in scores if s >= threshold)` counts the passes.

## Check your work
The reference solution and its recorded test run are in `solutions/ch07/`.

The checker in the tests only finds numbers that are missing from the sources. It is a teaching stand-in, not
the Groundedness evaluator, which uses a judge model.
