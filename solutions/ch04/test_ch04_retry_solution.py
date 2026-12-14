"""Tests for the chapter 4 exercise. The same checks exist beside the starter (they fail until you finish it)."""
import pytest

import ch04_retry_solution as impl
from trailhead_ai.ch04_rate_limits import RateLimited


def test_retry_after_ms_header_wins():
    assert impl.retry_delay_ms(3, {"retry-after-ms": "2000"}) == 2000


def test_header_name_is_case_insensitive():
    assert impl.retry_delay_ms(1, {"Retry-After-Ms": "750"}) == 750


def test_backoff_doubles_without_header():
    low = [impl.retry_delay_ms(n, rand=lambda: 0.0) for n in (1, 2, 3, 4)]
    high = [impl.retry_delay_ms(n, rand=lambda: 1.0) for n in (1, 2, 3, 4)]
    assert low == [500, 1000, 2000, 4000]
    assert high == [1000, 2000, 4000, 8000]


def test_backoff_is_capped():
    assert impl.retry_delay_ms(20, rand=lambda: 1.0) == 60_000
    assert impl.retry_delay_ms(20, cap_ms=10_000, rand=lambda: 0.0) == 5_000


def test_invalid_header_falls_back_to_backoff():
    assert impl.retry_delay_ms(2, {"retry-after-ms": "soon"}, rand=lambda: 1.0) == 2000


def test_attempt_must_start_at_one():
    with pytest.raises(ValueError):
        impl.retry_delay_ms(0)


@pytest.mark.parametrize("message, effective, configured, expected", [
    ("Requests to the deployment have been limited", None, None, "rate_limit"),
    ("Rate limit is exceeded. Try again later.", 30000, 30000, "rate_limit"),
    ("The service is temporarily unable to process your request", None, None, "capacity"),
    ("System is experiencing high demand", 10000, 30000, "capacity"),
    ("Rate limit is exceeded", 12000, 30000, "temporary_adjustment"),
    ("Something else", None, None, "unknown"),
])
def test_classify_429(message, effective, configured, expected):
    assert impl.classify_429(message, effective, configured) == expected


def test_call_succeeds_after_two_429s_and_sleeps_the_hinted_time():
    calls, sleeps = [], []

    def flaky():
        calls.append(1)
        if len(calls) < 3:
            raise RateLimited(headers={"retry-after-ms": "1500"})
        return "ok"

    assert impl.call_with_retry(flaky, max_retries=5, sleep=sleeps.append) == "ok"
    assert len(calls) == 3
    assert sleeps == [1.5, 1.5]


def test_call_uses_backoff_when_no_header():
    sleeps = []
    state = {"n": 0}

    def flaky():
        state["n"] += 1
        if state["n"] <= 3:
            raise RateLimited()
        return state["n"]

    assert impl.call_with_retry(flaky, sleep=sleeps.append, rand=lambda: 1.0) == 4
    assert sleeps == [1.0, 2.0, 4.0]


def test_call_gives_up_after_max_retries():
    calls, sleeps = [], []

    def always_limited():
        calls.append(1)
        raise RateLimited()

    with pytest.raises(impl.RetriesExhausted) as info:
        impl.call_with_retry(always_limited, max_retries=2, sleep=sleeps.append, rand=lambda: 0.0)
    assert len(calls) == 3                      # the first call plus two retries
    assert len(sleeps) == 2
    assert isinstance(info.value.__cause__, RateLimited)


def test_other_errors_are_not_retried():
    calls, sleeps = [], []

    def broken():
        calls.append(1)
        raise PermissionError("401 PermissionDenied")

    with pytest.raises(PermissionError):
        impl.call_with_retry(broken, sleep=sleeps.append)
    assert len(calls) == 1 and sleeps == []
