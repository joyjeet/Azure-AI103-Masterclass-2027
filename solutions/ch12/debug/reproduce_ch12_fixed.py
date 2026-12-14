"""Reproduce the chapter 12 debugging scenario with fixed_ch12_array_items.py. Run from the repository root:
    python solutions/ch12/debug/reproduce_ch12_fixed.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "src" / "python"))

import fixed_ch12_array_items as MOD  # noqa: E402

LINE = {"type": "object", "properties": {"sku": {"type": "string"}, "days": {"type": "integer"}}, "required": ["sku"]}
SCHEMA = {"type": "object", "properties": {"lines": {"type": "array", "items": LINE}},
          "required": ["lines"], "additionalProperties": False}
print(MOD.check_strict_schema(SCHEMA))
