"""Tests for the chapter 9 helpers: hybrid routing, refund rules, the sequential runner and trace arithmetic."""
from trailhead_ai.ch09_orchestration import (
    ALWAYS_REQUIRE, NEVER_REQUIRE, REGISTRY, SAMPLE_SPANS, analyse_spans, approval_request_id,
    cancellation_refund, needs_approval, route_request, run_sequential,
)


def test_a_rule_decides_without_calling_the_model():
    called = []
    result = route_request("How much is the kayak for a week?", classify=lambda text: called.append(text) or "policy")
    assert result == {"route": "quote", "decided_by": "rule"}
    assert called == []


def test_rule_order_puts_a_complaint_before_a_refund():
    assert route_request("I want a refund and I will call my lawyer")["route"] == "human"


def test_the_model_decides_only_when_no_rule_matches():
    result = route_request("Is the bear canister allowed in the park?", classify=lambda text: "Policy ")
    assert result == {"route": "policy", "decided_by": "model"}


def test_an_unknown_model_label_goes_to_a_person():
    result = route_request("Tell me a joke", classify=lambda text: "entertainment")
    assert result == {"route": "human", "decided_by": "fallback"}


def test_a_failing_model_call_goes_to_a_person():
    def broken(text):
        raise TimeoutError("model did not answer")
    assert route_request("Tell me a joke", classify=broken) == {"route": "human", "decided_by": "fallback"}


def test_no_model_and_no_rule_goes_to_a_person():
    assert route_request("Hello")["decided_by"] == "fallback"


def test_refund_rules_follow_the_rental_policy():
    assert cancellation_refund(44.98, 200)["refund_eur"] == 44.98
    assert cancellation_refund(44.98, 168)["refund_eur"] == 22.49
    assert cancellation_refund(44.98, 48)["refund_eur"] == 22.49
    assert cancellation_refund(44.98, 47.5)["refund_eur"] == 0.0
    assert "error" in cancellation_refund(-1, 10)


def test_approval_modes_of_the_course_tools():
    assert REGISTRY["cancellation_refund"][0] == NEVER_REQUIRE
    assert REGISTRY["issue_refund"][0] == ALWAYS_REQUIRE
    assert needs_approval("issue_refund") is True
    assert needs_approval("cancellation_refund") is False


def test_an_unknown_approval_mode_fails_closed():
    registry = {"export_data": ("sometimes", lambda: {})}
    assert needs_approval("export_data", registry) is True


def test_approval_request_id_is_bound_to_the_call():
    assert approval_request_id("call_7") == "apr_call_7"


def test_sequential_steps_pass_their_output_on():
    result = run_sequential([("upper", str.upper), ("exclaim", lambda value: value + "!")], "ok")
    assert result["status"] == "completed"
    assert result["output"] == "OK!"
    assert [entry["step"] for entry in result["trail"]] == ["upper", "exclaim"]


def test_sequential_run_stops_at_the_failing_step():
    ran = []

    def fail(value):
        raise ValueError("bad input")
    result = run_sequential([("parse", fail), ("send", lambda value: ran.append(value))], "x")
    assert result["status"] == "failed"
    assert result["failed_step"] == "parse"
    assert result["trail"] == [{"step": "parse", "status": "error", "error_type": "ValueError"}]
    assert ran == []


def test_sequential_run_refuses_more_steps_than_the_limit():
    result = run_sequential([("a", str), ("b", str), ("c", str)], "x", max_steps=2)
    assert result["status"] == "refused"


def test_trace_analysis_of_the_sample_spans():
    report = analyse_spans(SAMPLE_SPANS)
    assert report["runs"] == 4
    assert report["run_success_rate"] == 0.25
    assert report["tool_success_rate"] == {"cancellation_refund": 0.75, "issue_refund": 0.33}
    assert report["clusters"][0] == {"tool": "issue_refund", "error_type": "timeout", "count": 2}
    assert report["clusters"][1] == {"tool": "cancellation_refund", "error_type": "invalid_arguments", "count": 1}


def test_trace_analysis_of_no_spans():
    assert analyse_spans([]) == {"runs": 0, "run_success_rate": None, "tool_success_rate": {}, "clusters": []}
