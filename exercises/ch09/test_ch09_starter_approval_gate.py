"""Tests for the chapter 9 exercise starter. They fail until you implement process_tool_calls."""
from starter_ch09_approval_gate import process_tool_calls
import pytest

from trailhead_ai.ch09_orchestration import REFUND_LEDGER


@pytest.fixture(autouse=True)
def empty_ledger():
    REFUND_LEDGER.clear()
    yield
    REFUND_LEDGER.clear()


REFUND_CALC = {"call_id": "c1", "name": "cancellation_refund",
               "arguments": {"deposit_eur": 44.98, "hours_before_pickup": 200}}
REFUND_PAY = {"call_id": "c2", "name": "issue_refund", "arguments": {"booking_id": "B-1001", "amount_eur": 44.98}}


def test_a_never_require_tool_runs_at_once():
    result = process_tool_calls([REFUND_CALC])
    assert result["outputs"] == [{"call_id": "c1", "output": {
        "refund_eur": 44.98, "rule": "more than 7 days before pick-up: full refund"}}]
    assert result["pending"] == []
    assert result["audit"] == [{"call_id": "c1", "name": "cancellation_refund", "decision": "auto"}]


def test_an_always_require_tool_waits_for_a_person():
    result = process_tool_calls([REFUND_PAY])
    assert result["outputs"] == []
    assert result["pending"] == [{"type": "approval_request", "id": "apr_c2", "name": "issue_refund",
                                  "arguments": {"booking_id": "B-1001", "amount_eur": 44.98}}]
    assert result["audit"] == [{"call_id": "c2", "name": "issue_refund", "decision": "pending"}]
    assert REFUND_LEDGER == []


def test_an_approved_call_runs():
    result = process_tool_calls([REFUND_PAY], approvals=[{"approval_request_id": "apr_c2", "approve": True}])
    assert result["outputs"][0]["output"]["status"] == "refunded"
    assert result["pending"] == []
    assert result["audit"][0]["decision"] == "approved"
    assert REFUND_LEDGER == [{"booking_id": "B-1001", "amount_eur": 44.98}]


def test_a_rejected_call_does_not_run_and_still_gets_an_output():
    result = process_tool_calls([REFUND_PAY], approvals=[{"approval_request_id": "apr_c2", "approve": False}])
    assert result["outputs"] == [{"call_id": "c2", "output": {"error": "rejected by reviewer"}}]
    assert result["audit"][0]["decision"] == "rejected"
    assert REFUND_LEDGER == []


def test_an_approval_for_another_request_does_not_unlock_the_call():
    result = process_tool_calls([REFUND_PAY], approvals=[{"approval_request_id": "apr_c9", "approve": True}])
    assert [p["id"] for p in result["pending"]] == ["apr_c2"]
    assert result["ignored_approvals"] == [{"approval_request_id": "apr_c9"}]
    assert REFUND_LEDGER == []


def test_mixed_calls_keep_their_order_and_only_the_gated_one_waits():
    result = process_tool_calls([REFUND_CALC, REFUND_PAY])
    assert [o["call_id"] for o in result["outputs"]] == ["c1"]
    assert [p["id"] for p in result["pending"]] == ["apr_c2"]
    assert [a["decision"] for a in result["audit"]] == ["auto", "pending"]


def test_an_unknown_tool_is_an_error_output_not_an_exception():
    result = process_tool_calls([{"call_id": "c3", "name": "delete_customer", "arguments": {}}])
    assert result["outputs"] == [{"call_id": "c3", "output": {"error": "unknown tool 'delete_customer'"}}]
    assert result["audit"] == [{"call_id": "c3", "name": "delete_customer", "decision": "unknown_tool"}]


def test_an_unknown_approval_mode_is_treated_as_always_require():
    ran = []
    registry = {"export_data": ("sometimes", lambda: ran.append(1) or {"ok": True})}
    result = process_tool_calls([{"call_id": "c4", "name": "export_data", "arguments": {}}], registry=registry)
    assert [p["id"] for p in result["pending"]] == ["apr_c4"]
    assert ran == []


def test_the_pending_request_holds_a_copy_of_the_arguments():
    result = process_tool_calls([REFUND_PAY])
    result["pending"][0]["arguments"]["amount_eur"] = 9999
    assert REFUND_PAY["arguments"]["amount_eur"] == 44.98
