"""Reproduce the chapter 14 debugging scenario with broken_ch14_extract_confidence.py. Run from the repository root:
    python exercises/ch14/debug/reproduce_ch14.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "src" / "python"))

import broken_ch14_extract_confidence as MOD  # noqa: E402

import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
definition = json.loads((REPO / "solutions" / "ch14" / "damage_form_analyzer.json").read_text(encoding="utf-8"))
print(MOD.check_analyzer(definition))
