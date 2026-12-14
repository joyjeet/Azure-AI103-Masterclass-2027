"""Tests for the chapter 8 exercise starter. They fail until dispatch_function_calls is implemented."""
from starter_ch08_tool_dispatch import dispatch_function_calls
from trailhead_ai.ch08_agent_tools import REGISTRY
import json


def call(call_id, name, arguments):
    return {"type": "function_call", "call_id": call_id, "name": name,
            "arguments": arguments if isinstance(arguments, str) else json.dumps(arguments)}


def payload(result):
    return json.loads(result["output"])


def test_one_call_returns_one_output_with_the_same_call_id():
    results = dispatch_function_calls([call("call_1", "get_product", {"sku": "TG-BEAR-1"})])
    assert len(results) == 1
    assert results[0]["type"] == "function_call_output"
    assert results[0]["call_id"] == "call_1"
    assert isinstance(results[0]["output"], str)
    assert payload(results[0])["name"] == "Canyon bear canister"


def test_two_calls_in_one_response_keep_their_order_and_ids():
    results = dispatch_function_calls([
        call("call_a", "quote_rental", {"sku": "TG-KAYAK-1", "days": 7, "member": True}),
        call("call_b", "get_product", {"sku": "TG-STOVE-1"}),
    ])
    assert [r["call_id"] for r in results] == ["call_a", "call_b"]
    assert payload(results[0])["price_eur"] == 224.91
    assert payload(results[1])["daily_rate_eur"] == 5


def test_other_item_types_are_skipped():
    items = [
        {"type": "file_search_call", "id": "fs_1", "status": "completed"},
        call("call_1", "get_product", {"sku": "TG-GPS-1"}),
        {"type": "message", "content": [{"type": "output_text", "text": "One moment."}]},
    ]
    results = dispatch_function_calls(items)
    assert [r["call_id"] for r in results] == ["call_1"]


def test_no_function_calls_means_no_outputs():
    assert dispatch_function_calls([{"type": "message", "content": []}]) == []


def test_unknown_tool_becomes_an_error_output():
    results = dispatch_function_calls([call("call_1", "cancel_booking", {"booking": "B-1"})])
    assert payload(results[0]) == {"error": "unknown tool 'cancel_booking'"}


def test_invalid_json_becomes_an_error_output():
    results = dispatch_function_calls([call("call_1", "get_product", "{sku: TG-TENT-2")])
    assert payload(results[0]) == {"error": "arguments are not valid JSON"}


def test_invalid_arguments_do_not_run_the_function():
    ran = []
    schema = REGISTRY["quote_rental"][0]
    registry = {"quote_rental": (schema, lambda **kwargs: ran.append(kwargs) or {"ok": True})}
    results = dispatch_function_calls([call("call_1", "quote_rental", {"sku": "TG-TENT-2", "days": "three"})],
                                      registry)
    assert ran == []
    assert payload(results[0]) == {
        "error": "missing required argument 'member'; argument 'days' must be of type integer"}


def test_a_bad_call_does_not_block_a_good_call():
    results = dispatch_function_calls([
        call("call_1", "quote_rental", {"sku": "TG-TENT-2", "days": 0, "member": False}),
        call("call_2", "quote_rental", {"sku": "TG-TENT-2", "days": 3, "member": True}),
    ])
    assert payload(results[0]) == {"error": "argument 'days' must be at least 1"}
    assert payload(results[1])["price_eur"] == 48.6
    assert payload(results[1])["deposit_eur"] == 10.0


def test_custom_registry_is_used():
    schema = REGISTRY["get_product"][0]
    registry = {"get_product": (schema, lambda sku: {"sku": sku, "source": "test"})}
    results = dispatch_function_calls([call("call_9", "get_product", {"sku": "X"})], registry)
    assert payload(results[0]) == {"sku": "X", "source": "test"}
