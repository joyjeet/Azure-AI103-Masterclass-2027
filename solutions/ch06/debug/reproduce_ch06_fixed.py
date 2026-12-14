"""Reproduce the chapter 6 debugging scenario with fixed_ch06_rrf.py. Run from the repository root:
    python solutions/ch06/debug/reproduce_ch06_fixed.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "src" / "python"))

import fixed_ch06_rrf as MOD  # noqa: E402

for doc_id, score in MOD.rrf_fuse([["a", "b", "c"], ["c", "d"]]):
    print(f"{doc_id}  {score:.6f}")
print("expected top score 1/63 + 1/61 =", f"{1 / 63 + 1 / 61:.6f}")
