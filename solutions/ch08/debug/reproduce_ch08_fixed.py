"""Reproduce the chapter 8 debugging scenario with fixed_ch08_dispatch.py. Run from the repository root:
    python solutions/ch08/debug/reproduce_ch08_fixed.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "src" / "python"))

import fixed_ch08_dispatch as MOD  # noqa: E402

items = [
    {"type": "function_call", "call_id": "call_a", "name": "get_product", "arguments": '{"sku": "TG-STOVE-1"}'},
    {"type": "function_call", "call_id": "call_b", "name": "get_product", "arguments": "{'sku': 'TG-TENT-2'}"},
]
try:
    for result in MOD.dispatch_function_calls(items):
        print(result["call_id"], result["output"][:60])
except Exception as error:
    print(f"{type(error).__name__}: {error}")
