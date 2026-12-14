"""Reproduce the chapter 11 debugging scenario with fixed_ch11_fail_closed.py. Run from the repository root:
    python solutions/ch11/debug/reproduce_ch11_fixed.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "src" / "python"))

import fixed_ch11_fail_closed as MOD  # noqa: E402

CLEAN_SHIELD = {"documentsAnalysis": [{"attackDetected": False}]}
CLEAN_MODERATION = {"categoriesAnalysis": [{"category": "Violence", "severity": 0}]}
print("moderation missing:", MOD.gate_image({}, CLEAN_SHIELD))
print("shield missing    :", MOD.gate_image(CLEAN_MODERATION, {}))
