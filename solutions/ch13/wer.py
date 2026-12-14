"""Chapter 13 exercise solution: word error rate (WER), the metric used to evaluate a speech to text model.

Definition from "Test accuracy of a custom speech model" (read 2026-12-14):
WER = (I + D + S) / N, where N is the number of words in the human-labelled reference transcript,
I = insertions (words wrongly added), D = deletions (words not detected), S = substitutions.
The portal shows the value multiplied by 100; the REST API and the Speech CLI do not multiply it.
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
    wer = (s + d + ins) / len(ref)
    return {"substitutions": s, "deletions": d, "insertions": ins, "reference_words": len(ref),
            "wer": wer, "percent": round(wer * 100, 1)}


def better_model(reference, base_hypothesis, custom_hypothesis):
    """Return "custom", "base" or "tie" for one utterance, by comparing the two word error rates."""
    base = word_error_rate(reference, base_hypothesis)["wer"]
    custom = word_error_rate(reference, custom_hypothesis)["wer"]
    if custom < base:
        return "custom"
    return "base" if base < custom else "tie"
