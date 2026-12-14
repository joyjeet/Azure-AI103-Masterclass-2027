"""Reproduce the chapter 4 debugging scenario with fixed_ch04_retry.py. Run from the repository root:
    python solutions/ch04/debug/reproduce_ch04_fixed.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "src" / "python"))

import fixed_ch04_retry as MOD  # noqa: E402

from trailhead_ai.ch04_rate_limits import RateLimited

calls = []


def always_limited():
    calls.append(1)
    raise RateLimited()


try:
    MOD.call_with_retry(always_limited, max_retries=2, sleep=lambda seconds: None, rand=lambda: 0.0)
except MOD.RetriesExhausted as error:
    print(f"{type(error).__name__}: {error}")
print("calls made:", len(calls))
