"""Chapter 4 exercise starter: decide how long to wait after an HTTP 429, and why it happened.

Fill in the three functions. Run the tests from the repository root:

    python -m pytest -q exercises/ch04

Rules come from https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/quota
(sections "Implement retry logic with exponential backoff" and "Types of 429 errors").
Standard library only. Do not call Azure.
"""
from __future__ import annotations

import random
import time
from typing import Callable, Mapping

from trailhead_ai.ch04_rate_limits import RateLimited, parse_rate_headers

RATE_LIMIT = "rate_limit"
CAPACITY = "capacity"
TEMPORARY_ADJUSTMENT = "temporary_adjustment"
UNKNOWN = "unknown"


class RetriesExhausted(Exception):
    """Raised when every allowed retry also ended in RateLimited."""


def retry_delay_ms(attempt: int, headers: Mapping[str, str] | None = None, base_ms: int = 1000,
                   cap_ms: int = 60_000, rand: Callable[[], float] = random.random) -> int:
    """Milliseconds to wait before retry number `attempt` (1 for the first retry).

    1. If the response carries a valid `retry-after-ms` header, return that value.
    2. Otherwise: backoff = min(cap_ms, base_ms * 2 ** (attempt - 1)), and the result is
       int(backoff / 2 + rand() * backoff / 2), so the wait is between half the backoff and the backoff.
    Raise ValueError when attempt is smaller than 1.
    """
    raise NotImplementedError("TODO: implement retry_delay_ms")


def classify_429(message: str, effective_limit_tokens: int | None = None, configured_tpm: int | None = None) -> str:
    """Name the documented kind of 429.

    - CAPACITY when the message contains "temporarily unable to process" or "high demand".
    - TEMPORARY_ADJUSTMENT when both numbers are given and the effective limit from the
      `x-ratelimit-limit-tokens` header is lower than the configured TPM.
    - RATE_LIMIT when the message contains "have been limited" or "rate limit is exceeded".
    - UNKNOWN otherwise.
    Check in this order and ignore upper and lower case.
    """
    raise NotImplementedError("TODO: implement classify_429")


def call_with_retry(func: Callable[[], object], max_retries: int = 5, sleep: Callable[[float], None] = time.sleep,
                    rand: Callable[[], float] = random.random) -> object:
    """Call func. On RateLimited wait retry_delay_ms(...) (converted to seconds) and call again.

    Allow at most max_retries retries. After that raise RetriesExhausted from the last RateLimited.
    Any other exception must leave the function at once, without a retry.
    """
    raise NotImplementedError("TODO: implement call_with_retry")
