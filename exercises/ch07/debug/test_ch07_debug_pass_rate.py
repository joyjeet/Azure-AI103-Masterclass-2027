"""Checks for the chapter 7 debugging scenario (broken_ch07_pass_rate.py). They fail until the bug is fixed.

Run from the repository root:  python -m pytest -q exercises/ch07/debug
"""
import pytest  # noqa: F401

import broken_ch07_pass_rate as MOD

def test_a_score_equal_to_the_threshold_passes():
    assert MOD.pass_rate([3]) == 1.0


def test_default_threshold_three():
    assert MOD.pass_rate([5, 4, 3, 2]) == pytest.approx(0.75)


def test_threshold_four():
    assert MOD.pass_rate([5, 4, 3, 2], threshold=4) == pytest.approx(0.5)
