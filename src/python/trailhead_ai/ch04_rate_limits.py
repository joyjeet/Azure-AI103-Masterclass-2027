"""Chapter 4 offline helpers: quota arithmetic, rate-limit headers and request cost.

Runs without Azure (standard library only). The header names and the quota model follow
https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/quota (page date 2026-05-04):
quota is a pool of tokens per minute (TPM) per subscription, region, model and deployment type; each
deployment takes a share of it; a requests-per-minute (RPM) limit is derived from the TPM share.
Prices are parameters of the caller. This module contains no real price.
"""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Mapping

# The documentation example for older chat models: 1 unit of capacity = 6 RPM and 1,000 TPM.
# The ratio varies by model, so it is a parameter everywhere below.
DEFAULT_RPM_PER_UNIT = 6
DEFAULT_TPM_PER_UNIT = 1000


class RateLimited(Exception):
    """Stands in for an HTTP 429 response in the offline exercise."""

    def __init__(self, message: str = "Rate limit is exceeded", headers: Mapping[str, str] | None = None):
        super().__init__(message)
        self.message = message
        self.headers = dict(headers or {})


@dataclass(frozen=True)
class RateLimitInfo:
    limit_requests: int | None
    limit_tokens: int | None
    remaining_requests: int | None
    remaining_tokens: int | None
    retry_after_ms: int | None


def rpm_for_tpm(tpm: int, rpm_per_unit: int = DEFAULT_RPM_PER_UNIT, tpm_per_unit: int = DEFAULT_TPM_PER_UNIT) -> int:
    """Return the RPM limit that goes with a TPM assignment for a given capacity-unit ratio."""
    if tpm < 0 or tpm % tpm_per_unit:
        raise ValueError(f"TPM must be a non-negative multiple of {tpm_per_unit}")
    return tpm // tpm_per_unit * rpm_per_unit


def allocated_tpm(deployments: Mapping[str, int]) -> int:
    """Sum the TPM assigned to the deployments of one model in one region."""
    return sum(deployments.values())


def remaining_quota(quota_tpm: int, deployments: Mapping[str, int]) -> int:
    """Quota that is still free to assign. Raises ValueError when the deployments exceed the quota."""
    left = quota_tpm - allocated_tpm(deployments)
    if left < 0:
        raise ValueError(f"deployments use {allocated_tpm(deployments)} TPM but the quota is {quota_tpm}")
    return left


def can_deploy(quota_tpm: int, deployments: Mapping[str, int], new_tpm: int) -> bool:
    """True when a new deployment of new_tpm fits into the free quota."""
    return new_tpm <= remaining_quota(quota_tpm, deployments)


def _to_int(value: str | None) -> int | None:
    try:
        return int(str(value).strip())
    except (TypeError, ValueError):
        return None


def parse_rate_headers(headers: Mapping[str, str]) -> RateLimitInfo:
    """Read the documented rate-limit response headers. Header names are matched without case."""
    low = {k.lower(): v for k, v in headers.items()}
    return RateLimitInfo(
        limit_requests=_to_int(low.get("x-ratelimit-limit-requests")),
        limit_tokens=_to_int(low.get("x-ratelimit-limit-tokens")),
        remaining_requests=_to_int(low.get("x-ratelimit-remaining-requests")),
        remaining_tokens=_to_int(low.get("x-ratelimit-remaining-tokens")),
        retry_after_ms=_to_int(low.get("retry-after-ms")),
    )


def near_limit(info: RateLimitInfo, threshold: float = 0.1) -> bool:
    """True when the remaining requests or tokens are at or below threshold (a share of the limit)."""
    pairs = ((info.remaining_requests, info.limit_requests), (info.remaining_tokens, info.limit_tokens))
    return any(rem is not None and lim and rem / lim <= threshold for rem, lim in pairs)


def request_cost(input_tokens: int, output_tokens: int, input_price_per_million: Decimal,
                 output_price_per_million: Decimal) -> Decimal:
    """Pay-per-token cost of one request. Pass your own current prices; none are stored here."""
    million = Decimal(1_000_000)
    return (Decimal(input_tokens) * input_price_per_million + Decimal(output_tokens) * output_price_per_million) / million
