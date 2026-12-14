"""DEBUGGING EXERCISE, chapter 4: a deliberately broken copy of solutions/ch04/ch04_retry_solution.py.

One line of `call_with_retry` (or the lines around it) differs from the checked solution. Do not use this
file as a reference. Read exercises/ch04/DEBUGGING.md, reproduce the symptom, fix the bug in this file,
then run from the repository root:  python -m pytest -q exercises/ch04/debug
Offline only: standard library and the course helpers. No Azure call.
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
    if attempt < 1:
        raise ValueError("attempt starts at 1")
    hinted = parse_rate_headers(headers or {}).retry_after_ms
    if hinted is not None and hinted >= 0:
        return hinted                                   # the service knows best when capacity returns
    backoff = min(cap_ms, base_ms * 2 ** (attempt - 1))
    return int(backoff / 2 + rand() * backoff / 2)


def classify_429(message: str, effective_limit_tokens: int | None = None, configured_tpm: int | None = None) -> str:
    text = (message or "").lower()
    if "temporarily unable to process" in text or "high demand" in text:
        return CAPACITY
    if effective_limit_tokens is not None and configured_tpm is not None and effective_limit_tokens < configured_tpm:
        return TEMPORARY_ADJUSTMENT
    if "have been limited" in text or "rate limit is exceeded" in text:
        return RATE_LIMIT
    return UNKNOWN


def call_with_retry(func: Callable[[], object], max_retries: int = 5, sleep: Callable[[float], None] = time.sleep,
                    rand: Callable[[], float] = random.random) -> object:
    retries = 0
    while True:
        try:
            return func()
        except RateLimited as err:                      # only a 429 is retried
            retries += 1
            if retries >= max_retries:
                raise RetriesExhausted(f"still rate limited after {max_retries} retries") from err
            sleep(retry_delay_ms(retries, err.headers, rand=rand) / 1000)
