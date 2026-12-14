"""Reproduce the chapter 1 debugging scenario with fixed_ch01_chooser.py. Run from the repository root:
    python solutions/ch01/debug/reproduce_ch01_fixed.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "src" / "python"))

import fixed_ch01_chooser as MOD  # noqa: E402

print(MOD.explain({"agent", "custom_code"}))
