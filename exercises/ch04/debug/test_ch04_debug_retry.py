"""Checks for the chapter 4 debugging scenario (broken_ch04_retry.py). They fail until the bug is fixed.

Run from the repository root:  python -m pytest -q exercises/ch04/debug
"""
import pytest  # noqa: F401

import broken_ch04_retry as MOD

from trailhead_ai.ch04_rate_limits import RateLimited


def count_calls(max_retries):
    calls, sleeps = [], []

    def always_limited():
        calls.append(1)
        raise RateLimited()

    with pytest.raises(MOD.RetriesExhausted):
        MOD.call_with_retry(always_limited, max_retries=max_retries, sleep=sleeps.append, rand=lambda: 0.0)
    return len(calls), len(sleeps)


def test_two_retries_mean_three_calls():
    assert count_calls(2) == (3, 2)


def test_zero_retries_mean_one_call():
    assert count_calls(0) == (1, 0)


def test_success_on_the_last_allowed_retry():
    state = {"n": 0}

    def flaky():
        state["n"] += 1
        if state["n"] <= 2:
            raise RateLimited()
        return "ok"

    assert MOD.call_with_retry(flaky, max_retries=2, sleep=lambda seconds: None) == "ok"
