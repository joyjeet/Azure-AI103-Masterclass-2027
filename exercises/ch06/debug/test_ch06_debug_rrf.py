"""Checks for the chapter 6 debugging scenario (broken_ch06_rrf.py). They fail until the bug is fixed.

Run from the repository root:  python -m pytest -q exercises/ch06/debug
"""
import pytest  # noqa: F401

import broken_ch06_rrf as MOD

def test_first_place_scores_one_over_61():
    fused = MOD.rrf_fuse([["a", "b", "c"]])
    assert [doc for doc, _ in fused] == ["a", "b", "c"]
    assert fused[0][1] == pytest.approx(1 / 61)


def test_document_in_both_lists():
    fused = MOD.rrf_fuse([["a", "b", "c"], ["c", "d"]])
    assert fused[0] == ("c", pytest.approx(1 / 63 + 1 / 61))


def test_k_equal_to_one():
    assert MOD.rrf_fuse([["a"]], k=1) == [("a", pytest.approx(0.5))]
