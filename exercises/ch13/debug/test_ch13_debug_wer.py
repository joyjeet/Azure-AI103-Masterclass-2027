"""Checks for the chapter 13 debugging scenario (broken_ch13_wer.py). They fail until the bug is fixed.

Run from the repository root:  python -m pytest -q exercises/ch13/debug
"""
import pytest  # noqa: F401

import broken_ch13_wer as MOD

def test_one_deletion_in_nine_reference_words():
    result = MOD.word_error_rate("The late fee is capped at the replacement value",
                                 "the late fee is capped at replacement value")
    assert (result["deletions"], result["reference_words"], result["percent"]) == (1, 9, 11.1)


def test_empty_hypothesis_is_one_hundred_percent():
    assert MOD.word_error_rate("return the kayak", "")["wer"] == 1.0


def test_insertions_can_push_wer_above_one():
    assert MOD.word_error_rate("stove", "the stove is on the table")["percent"] == 500.0
