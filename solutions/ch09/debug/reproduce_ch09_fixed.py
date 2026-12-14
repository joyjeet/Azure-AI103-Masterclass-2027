"""Reproduce the chapter 9 debugging scenario with fixed_ch09_approval_gate.py. Run from the repository root:
    python solutions/ch09/debug/reproduce_ch09_fixed.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "src" / "python"))

import fixed_ch09_approval_gate as MOD  # noqa: E402

from trailhead_ai.ch09_orchestration import REFUND_LEDGER

PAY = {"call_id": "c2", "name": "issue_refund", "arguments": {"booking_id": "B-1001", "amount_eur": 44.98}}
result = MOD.process_tool_calls([PAY], approvals=[{"approval_request_id": "apr_c2", "approve": False}])
for output in result["outputs"]:
    print("output:", output)
for entry in result["audit"]:
    print("audit: ", entry)
print("ledger:", REFUND_LEDGER)
