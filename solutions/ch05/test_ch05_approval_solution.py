"""Tests for the chapter 5 exercise. The same checks exist beside the starter (they fail until you finish it)."""
import pytest

import ch05_approval_solution as impl

CALL = {"id": "mcpr_001", "server_label": "trailhead-bookings", "name": "create_booking",
        "arguments": {"sku": "TG-TENT-4", "days": 3}}


def approver_that_records(answer, asked):
    def approver(call):
        asked.append(call["name"])
        return answer
    return approver


@pytest.mark.parametrize("allowed, name, expected", [
    (None, "create_booking", True),
    ([], "create_booking", True),                    # an empty list allows all tools, not zero
    (["search_catalog"], "search_catalog", True),
    (["search_catalog"], "create_booking", False),
])
def test_tool_allowed(allowed, name, expected):
    assert impl.tool_allowed(allowed, name) is expected


@pytest.mark.parametrize("setting, name, expected", [
    (None, "search_catalog", True),                  # the default is "always"
    ("always", "search_catalog", True),
    ("never", "create_booking", False),
    ({"never": ["search_catalog"]}, "search_catalog", False),
    ({"never": ["search_catalog"]}, "create_booking", True),
    ({"always": ["create_booking"]}, "create_booking", True),
    ({"always": ["create_booking"]}, "search_catalog", False),
])
def test_needs_approval(setting, name, expected):
    assert impl.needs_approval(setting, name) is expected


@pytest.mark.parametrize("bad", ["sometimes", {"maybe": ["x"]}, {"never": [], "always": []}, 5])
def test_unknown_approval_setting_is_an_error(bad):
    with pytest.raises(ValueError):
        impl.needs_approval(bad, "create_booking")


def test_approved_call_is_executed_and_fully_recorded():
    asked = []
    record = impl.review_tool_call(CALL, {"allowed_tools": ["search_catalog", "create_booking"]},
                                   approver_that_records(True, asked), "trace-7f3a", "2027-01-15T09:30:00Z")
    assert asked == ["create_booking"]
    assert record == {
        "trace_id": "trace-7f3a",
        "timestamp": "2027-01-15T09:30:00Z",
        "approval_request_id": "mcpr_001",
        "server_label": "trailhead-bookings",
        "tool": "create_booking",
        "arguments": {"sku": "TG-TENT-4", "days": 3},
        "approval_required": True,
        "approved": True,
        "outcome": "executed",
    }


def test_rejected_call_is_denied():
    asked = []
    record = impl.review_tool_call(CALL, {"require_approval": "always"}, approver_that_records(False, asked),
                                   "t1", "2027-01-15T09:31:00Z")
    assert asked == ["create_booking"]
    assert (record["approval_required"], record["approved"], record["outcome"]) == (True, False, "denied")


def test_tool_outside_the_allow_list_is_never_shown_to_the_approver():
    asked = []
    record = impl.review_tool_call(CALL, {"allowed_tools": ["search_catalog"], "require_approval": "never"},
                                   approver_that_records(True, asked), "t2", "2027-01-15T09:32:00Z")
    assert asked == []
    assert (record["approval_required"], record["approved"], record["outcome"]) == (False, None, "not_allowed")


def test_read_only_tool_can_skip_approval():
    asked = []
    call = {"id": "mcpr_002", "server_label": "trailhead-bookings", "name": "search_catalog", "arguments": {}}
    record = impl.review_tool_call(call, {"require_approval": {"never": ["search_catalog"]}},
                                   approver_that_records(False, asked), "t3", "2027-01-15T09:33:00Z")
    assert asked == []
    assert (record["approval_required"], record["approved"], record["outcome"]) == (False, None, "executed")


def test_record_does_not_share_the_arguments_object():
    record = impl.review_tool_call(CALL, {"require_approval": "never"}, lambda call: True, "t4", "2027-01-15T09:34:00Z")
    record["arguments"]["days"] = 99
    assert CALL["arguments"]["days"] == 3
