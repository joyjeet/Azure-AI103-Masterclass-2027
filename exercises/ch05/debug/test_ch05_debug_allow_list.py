"""Checks for the chapter 5 debugging scenario (broken_ch05_allow_list.py). They fail until the bug is fixed.

Run from the repository root:  python -m pytest -q exercises/ch05/debug
"""
import pytest  # noqa: F401

import broken_ch05_allow_list as MOD

CALL = {"id": "mcpr_001", "server_label": "trailhead-bookings", "name": "create_booking",
        "arguments": {"sku": "TG-TENT-4", "days": 3}}


@pytest.mark.parametrize("allowed, expected", [
    (None, True),
    ([], True),                         # an empty list allows all tools, not zero
    (["search_catalog"], False),
    (["create_booking"], True),
])
def test_tool_allowed(allowed, expected):
    assert MOD.tool_allowed(allowed, "create_booking") is expected


def test_empty_allow_list_with_never_runs_the_call():
    record = MOD.review_tool_call(CALL, {"allowed_tools": [], "require_approval": "never"},
                                  lambda call: True, "trace-7f3a", "2027-01-15T09:30:00Z")
    assert record["outcome"] == "executed"
