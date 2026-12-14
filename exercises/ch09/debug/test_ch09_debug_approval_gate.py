"""Checks for the chapter 9 debugging scenario (broken_ch09_approval_gate.py). They fail until the bug is fixed.

Run from the repository root:  python -m pytest -q exercises/ch09/debug
"""
import pytest  # noqa: F401

import broken_ch09_approval_gate as MOD

from trailhead_ai.ch09_orchestration import REFUND_LEDGER

PAY = {"call_id": "c2", "name": "issue_refund", "arguments": {"booking_id": "B-1001", "amount_eur": 44.98}}
REJECT = [{"approval_request_id": "apr_c2", "approve": False}]


@pytest.fixture(autouse=True)
def empty_ledger():
    REFUND_LEDGER.clear()
    yield
    REFUND_LEDGER.clear()


def test_a_rejected_call_never_runs():
    MOD.process_tool_calls([PAY], approvals=REJECT)
    assert REFUND_LEDGER == []


def test_a_rejected_call_has_exactly_one_output():
    result = MOD.process_tool_calls([PAY], approvals=REJECT)
    assert result["outputs"] == [{"call_id": "c2", "output": {"error": "rejected by reviewer"}}]
    assert result["audit"] == [{"call_id": "c2", "name": "issue_refund", "decision": "rejected"}]


def test_an_approved_call_still_runs():
    result = MOD.process_tool_calls([PAY], approvals=[{"approval_request_id": "apr_c2", "approve": True}])
    assert result["outputs"][0]["output"]["status"] == "refunded"
    assert len(REFUND_LEDGER) == 1
