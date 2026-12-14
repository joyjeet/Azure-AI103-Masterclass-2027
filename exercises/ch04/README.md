# Chapter 4 exercise: wait the right time after an HTTP 429

**Goal.** Implement the retry decisions that the quota documentation describes, without calling Azure.

Trailhead Gear Rentals runs its assistant on a Standard (pay-per-token) deployment. On busy mornings some requests
come back with HTTP 429. The team wants a small, tested piece of logic that (1) waits the time the service asks for,
(2) falls back to exponential backoff with jitter, (3) stops after a fixed number of retries and (4) names the kind
of 429, because each kind needs a different action.

## Your task
Open `exercises/ch04/starter_ch04_retry.py` and implement:

1. `retry_delay_ms(attempt, headers, base_ms, cap_ms, rand)`
2. `classify_429(message, effective_limit_tokens, configured_tpm)`
3. `call_with_retry(func, max_retries, sleep, rand)`

The docstrings state the exact rules. `RateLimited` (the stand-in for a 429 response) and `parse_rate_headers` come
from `src/python/trailhead_ai/ch04_rate_limits.py`.

## Run
From the repository root:

```
python -m pytest -q exercises/ch04
```

All 16 tests fail before you start. You are done when all 16 pass.

## Constraints
- Standard library only. No network calls and no real `time.sleep` in tests (the tests pass their own `sleep`).
- Do not change the tests or the helper module.
- Retry only `RateLimited`. A permission error must not be retried.

## Hints
- The header name is `retry-after-ms`. `parse_rate_headers` already matches names without case and returns `None`
  for a value that is not a number.
- `2 ** (attempt - 1)` gives 1, 2, 4, 8 for attempts 1 to 4.
- Count retries, not calls: `max_retries=2` allows three calls in total.

## Then answer in your notes
1. Why should a client prefer `retry-after-ms` over its own backoff value?
2. A 429 says "Rate limit is exceeded", and `x-ratelimit-limit-tokens` is lower than the TPM you configured. Is a
   quota increase request the right first action? Why not?
3. Which deployment type does the documentation recommend when a workload needs consistent throughput?

The reference solution is `solutions/ch04/ch04_retry_solution.py`; the recorded test run is in
`solutions/ch04/VERIFIED.md`.
