"""Import this first in a chapter 9 lab script: it makes the course helpers importable.

`python labs/ch09/<script>.py` puts only labs/ch09 on the import path. This module adds src/python (the
trailhead_ai package) and solutions/ch09 (the checked exercise solution).
"""
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
for folder in (REPO / "src" / "python", REPO / "solutions" / "ch09"):
    if str(folder) not in sys.path:
        sys.path.insert(0, str(folder))
