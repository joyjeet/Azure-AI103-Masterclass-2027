"""Reproduce the chapter 13 debugging scenario with fixed_ch13_wer.py. Run from the repository root:
    python solutions/ch13/debug/reproduce_ch13_fixed.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "src" / "python"))

import fixed_ch13_wer as MOD  # noqa: E402

reference = "The late fee is capped at the replacement value"
hypothesis = "the late fee is capped at replacement value"
print(MOD.word_error_rate(reference, hypothesis))
try:
    print(MOD.word_error_rate("return the kayak", ""))
except Exception as error:
    print(f"{type(error).__name__}: {error}")
