"""Chapter 13 exercise starter: word error rate (WER). Read exercises/ch13/README.md first. Standard library only."""
from __future__ import annotations

import re


def normalise(text):
    """Lower-case the text and keep only letters, digits and apostrophes, so that punctuation is not an error."""
    return re.sub(r"[^a-z0-9' ]+", " ", text.lower()).split()


def word_error_rate(reference, hypothesis):
    """Compare a recognition result (hypothesis) with a human transcript (reference).

    Return a dictionary with these keys:
      substitutions, deletions, insertions   word counts of the cheapest alignment
      reference_words                        N, the number of words in the normalised reference
      wer                                    (I + D + S) / N as a fraction
      percent                                wer * 100 rounded to one decimal
    Raise ValueError when the reference has no words.
    When several alignments cost the same, prefer a substitution, then a deletion, then an insertion
    (walk back from the end of both word lists).
    """
    raise NotImplementedError("write word_error_rate")


def better_model(reference, base_hypothesis, custom_hypothesis):
    """Return "custom", "base" or "tie" for one utterance, by comparing the two word error rates."""
    raise NotImplementedError("write better_model")
