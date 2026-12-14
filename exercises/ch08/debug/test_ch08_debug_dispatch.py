"""Checks for the chapter 8 debugging scenario (broken_ch08_dispatch.py). They fail until the bug is fixed.

Run from the repository root:  python -m pytest -q exercises/ch08/debug
"""
import pytest  # noqa: F401

import broken_ch08_dispatch as MOD

import json

ITEMS = [
    {"type": "function_call", "call_id": "call_a", "name": "get_product", "arguments": '{"sku": "TG-STOVE-1"}'},
    {"type": "function_call", "call_id": "call_b", "name": "get_product", "arguments": "{'sku': 'TG-TENT-2'}"},
]


def test_every_call_gets_an_output_even_with_bad_json():
    results = MOD.dispatch_function_calls(ITEMS)
    assert [result["call_id"] for result in results] == ["call_a", "call_b"]


def test_bad_json_becomes_an_error_payload():
    results = MOD.dispatch_function_calls(ITEMS)
    assert json.loads(results[1]["output"]) == {"error": "arguments are not valid JSON"}


def test_good_call_still_runs():
    results = MOD.dispatch_function_calls(ITEMS)
    assert "error" not in json.loads(results[0]["output"])
