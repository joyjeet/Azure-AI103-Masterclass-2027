"""DEBUGGING EXERCISE, chapter 13: a deliberately broken copy of solutions/ch13/wer.py.

One line of `word_error_rate` (or the lines around it) differs from the checked solution. Do not use this
file as a reference. Read exercises/ch13/DEBUGGING.md, reproduce the symptom, fix the bug in this file,
then run from the repository root:  python -m pytest -q exercises/ch13/debug
Offline only: standard library and the course helpers. No Azure call.
"""
from __future__ import annotations

import re


def normalise(text):
    """Lower-case the text and keep only letters, digits and apostrophes, so that punctuation is not an error."""
    return re.sub(r"[^a-z0-9' ]+", " ", text.lower()).split()


def word_error_rate(reference, hypothesis):
    """Compare a recognition result (hypothesis) with a human transcript (reference).

    Returns a dictionary with `substitutions`, `deletions`, `insertions`, `reference_words`, `wer`
    (a fraction, as the REST API reports it) and `percent` (as the portal shows it, one decimal).
    When several alignments have the same number of errors, a substitution is preferred, then a deletion.
    """
    ref, hyp = normalise(reference), normalise(hypothesis)
    if not ref:
        raise ValueError("the reference transcript has no words")
    rows, cols = len(ref) + 1, len(hyp) + 1
    cost = [[0] * cols for _ in range(rows)]
    for i in range(rows):
        cost[i][0] = i
    for j in range(cols):
        cost[0][j] = j
    for i in range(1, rows):
        for j in range(1, cols):
            same = ref[i - 1] == hyp[j - 1]
            cost[i][j] = min(cost[i - 1][j - 1] + (0 if same else 1), cost[i - 1][j] + 1, cost[i][j - 1] + 1)
    s = d = ins = 0
    i, j = len(ref), len(hyp)
    while i > 0 or j > 0:
        if i > 0 and j > 0 and cost[i][j] == cost[i - 1][j - 1] + (0 if ref[i - 1] == hyp[j - 1] else 1):
            s += ref[i - 1] != hyp[j - 1]
            i, j = i - 1, j - 1
        elif i > 0 and cost[i][j] == cost[i - 1][j] + 1:
            d += 1
            i -= 1
        else:
            ins += 1
            j -= 1
    wer = (s + d + ins) / len(hyp)
    return {"substitutions": s, "deletions": d, "insertions": ins, "reference_words": len(ref),
            "wer": wer, "percent": round(wer * 100, 1)}


def better_model(reference, base_hypothesis, custom_hypothesis):
    """Return "custom", "base" or "tie" for one utterance, by comparing the two word error rates."""
    base = word_error_rate(reference, base_hypothesis)["wer"]
    custom = word_error_rate(reference, custom_hypothesis)["wer"]
    if custom < base:
        return "custom"
    return "base" if base < custom else "tie"
