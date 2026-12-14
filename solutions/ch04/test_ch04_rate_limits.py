"""Tests for the chapter 4 offline helpers (quota arithmetic, rate-limit headers, request cost)."""
from decimal import Decimal

import pytest

from trailhead_ai import ch04_rate_limits as rl


def test_rpm_follows_the_documented_example_ratio():
    assert rl.rpm_for_tpm(30_000) == 180            # 30 units x 6 RPM
    assert rl.rpm_for_tpm(10_000, rpm_per_unit=1) == 10


def test_tpm_must_be_a_multiple_of_the_unit():
    with pytest.raises(ValueError):
        rl.rpm_for_tpm(1_500)


def test_quota_is_a_pool_shared_by_deployments():
    deployments = {"chat-prod": 120_000, "chat-dev": 30_000}
    assert rl.allocated_tpm(deployments) == 150_000
    assert rl.remaining_quota(240_000, deployments) == 90_000
    assert rl.can_deploy(240_000, deployments, 90_000) is True
    assert rl.can_deploy(240_000, deployments, 91_000) is False


def test_over_allocation_is_an_error():
    with pytest.raises(ValueError):
        rl.remaining_quota(100_000, {"a": 60_000, "b": 50_000})


def test_parse_rate_headers_reads_documented_names():
    info = rl.parse_rate_headers({
        "x-ratelimit-limit-requests": "60",
        "x-ratelimit-limit-tokens": "150000",
        "X-RateLimit-Remaining-Requests": "59",
        "x-ratelimit-remaining-tokens": "149984",
    })
    assert info == rl.RateLimitInfo(60, 150000, 59, 149984, None)
    assert rl.near_limit(info) is False


def test_near_limit_and_retry_after():
    info = rl.parse_rate_headers({"x-ratelimit-limit-tokens": "150000", "x-ratelimit-remaining-tokens": "9000",
                                  "retry-after-ms": "2000"})
    assert info.retry_after_ms == 2000
    assert rl.near_limit(info) is True
    assert rl.near_limit(info, threshold=0.05) is False


def test_missing_or_bad_headers_become_none():
    info = rl.parse_rate_headers({"retry-after-ms": "soon"})
    assert info.retry_after_ms is None and info.limit_tokens is None
    assert rl.near_limit(info) is False


def test_request_cost_uses_the_prices_you_pass():
    cost = rl.request_cost(1_200, 300, Decimal("2.00"), Decimal("8.00"))    # invented example prices
    assert cost == Decimal("0.0048")


def test_rate_limited_carries_headers():
    err = rl.RateLimited("Rate limit is exceeded", {"retry-after-ms": "10"})
    assert err.headers == {"retry-after-ms": "10"} and "exceeded" in err.message
