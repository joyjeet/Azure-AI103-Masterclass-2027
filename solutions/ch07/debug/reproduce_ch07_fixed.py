"""Reproduce the chapter 7 debugging scenario with fixed_ch07_pass_rate.py. Run from the repository root:
    python solutions/ch07/debug/reproduce_ch07_fixed.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "src" / "python"))

import fixed_ch07_pass_rate as MOD  # noqa: E402

print("pass_rate([5, 4, 3, 2])              ->", MOD.pass_rate([5, 4, 3, 2]))
print("pass_rate([5, 4, 3, 2], threshold=4) ->", MOD.pass_rate([5, 4, 3, 2], threshold=4))
