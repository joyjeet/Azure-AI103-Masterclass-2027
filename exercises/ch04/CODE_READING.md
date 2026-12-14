# Chapter 4: code-reading exercises

Read the code, answer the question on paper, then open the answer. Every snippet is copied exactly from the file and line range named above it. Every answer was checked by running the command shown under it; the output is the real output of that run. Run on 2026-12-14, macOS (Darwin x86_64), Python 3.15.2, pytest 9.2.0, from the repository root. No Azure call is made.

Commands use the macOS/Linux shell form. On Windows PowerShell set the path first, for example `$env:PYTHONPATH = "src/python;solutions/ch04"`, then run `python` and paste the lines (not run on Windows).

## 1. Three delays

`solutions/ch04/ch04_retry_solution.py`, lines 26-34:

```python
def retry_delay_ms(attempt: int, headers: Mapping[str, str] | None = None, base_ms: int = 1000,
                   cap_ms: int = 60_000, rand: Callable[[], float] = random.random) -> int:
    if attempt < 1:
        raise ValueError("attempt starts at 1")
    hinted = parse_rate_headers(headers or {}).retry_after_ms
    if hinted is not None and hinted >= 0:
        return hinted                                   # the service knows best when capacity returns
    backoff = min(cap_ms, base_ms * 2 ** (attempt - 1))
    return int(backoff / 2 + rand() * backoff / 2)
```

**Question.** Predict the three values: `retry_delay_ms(3, {"Retry-After-Ms": "0"})`, `retry_delay_ms(7, rand=lambda: 0.5)` and `retry_delay_ms(2, {"retry-after-ms": "-5"}, rand=lambda: 0.0)`.

<details><summary>Answer</summary>

**Answer.** `0`, `45000` and `1000`.

**Why.** Call 1: the header name is matched without case (`parse_rate_headers` lower-cases names), and a hint of 0 passes the `>= 0` test on line 31, so the function returns 0 and the caller retries at once. Call 2: there is no header; `1000 * 2 ** 6` is 64,000, capped to 60,000 on line 33; line 34 returns half of it plus `0.5 *` the other half: 30,000 + 15,000 = 45,000. Call 3: -5 fails the `>= 0` test, so the backoff is used: `1000 * 2 ** 1` = 2,000, and with `rand` returning 0 the result is the fixed half, 1,000.

**Check it** (from the repository root):

```bash
PYTHONPATH=src/python:solutions/ch04 python - <<'EOF'
from ch04_retry_solution import retry_delay_ms
print(retry_delay_ms(3, {"Retry-After-Ms": "0"}))
print(retry_delay_ms(7, rand=lambda: 0.5))
print(retry_delay_ms(2, {"retry-after-ms": "-5"}, rand=lambda: 0.0))
EOF
```

Output:

```text
0
45000
1000
```

</details>

## 2. Two signals in one 429

`solutions/ch04/ch04_retry_solution.py`, lines 37-45:

```python
def classify_429(message: str, effective_limit_tokens: int | None = None, configured_tpm: int | None = None) -> str:
    text = (message or "").lower()
    if "temporarily unable to process" in text or "high demand" in text:
        return CAPACITY
    if effective_limit_tokens is not None and configured_tpm is not None and effective_limit_tokens < configured_tpm:
        return TEMPORARY_ADJUSTMENT
    if "have been limited" in text or "rate limit is exceeded" in text:
        return RATE_LIMIT
    return UNKNOWN
```

**Question.** `classify_429("Rate limit is exceeded. System is experiencing high demand", 12000, 30000)`: the message names a rate limit, the effective limit is below the configured TPM, and the text mentions high demand. Which class is returned and why?

<details><summary>Answer</summary>

**Answer.** `capacity`.

**Why.** The checks run in order and the first match wins. Line 39 looks for "temporarily unable to process" or "high demand" before anything else, so the capacity signal wins over the temporary-adjustment check (line 41) and the rate-limit text (line 43). The order encodes a decision: when the service says it is short of capacity, that is the most useful thing to report.

**Check it** (from the repository root):

```bash
PYTHONPATH=src/python:solutions/ch04 python - <<'EOF'
from ch04_retry_solution import classify_429
print(classify_429("Rate limit is exceeded. System is experiencing high demand", 12000, 30000))
EOF
```

Output:

```text
capacity
```

</details>

## 3. Exactly at the threshold

`src/python/trailhead_ai/ch04_rate_limits.py`, lines 71-86:

```python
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
```

**Question.** The headers say `x-ratelimit-limit-tokens: 30000` and `x-ratelimit-remaining-tokens: 3000`. Is `near_limit` True or False with the default threshold? And with 3001 remaining? What stops a division by zero when a limit is 0?

<details><summary>Answer</summary>

**Answer.** 3000 remaining: `True`. 3001 remaining: `False`. A limit of 0 returns `False` instead of dividing by zero.

**Why.** 3,000 / 30,000 is exactly 0.1, and line 86 uses `<=`, so the threshold itself counts as near the limit; 3,001 / 30,000 is just above it. In `rem is not None and lim and rem / lim <= threshold`, a limit of 0 is falsy, so `and` stops before the division.

**Check it** (from the repository root):

```bash
PYTHONPATH=src/python python - <<'EOF'
from trailhead_ai.ch04_rate_limits import near_limit, parse_rate_headers
for remaining in ("3000", "3001"):
    info = parse_rate_headers({"x-ratelimit-limit-tokens": "30000", "x-ratelimit-remaining-tokens": remaining})
    print(remaining, near_limit(info))
print("limit 0:", near_limit(parse_rate_headers({"x-ratelimit-limit-tokens": "0", "x-ratelimit-remaining-tokens": "0"})))
EOF
```

Output:

```text
3000 True
3001 False
limit 0: False
```

</details>
