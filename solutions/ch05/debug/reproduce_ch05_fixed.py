"""Reproduce the chapter 5 debugging scenario with fixed_ch05_allow_list.py. Run from the repository root:
    python solutions/ch05/debug/reproduce_ch05_fixed.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "src" / "python"))

import fixed_ch05_allow_list as MOD  # noqa: E402

CALL = {"id": "mcpr_001", "server_label": "trailhead-bookings", "name": "create_booking",
        "arguments": {"sku": "TG-TENT-4", "days": 3}}
record = MOD.review_tool_call(CALL, {"allowed_tools": [], "require_approval": "never"},
                              lambda call: True, "trace-7f3a", "2027-01-15T09:30:00Z")
print("tool_allowed([], 'create_booking') ->", MOD.tool_allowed([], "create_booking"))
print("outcome:", record["outcome"])
