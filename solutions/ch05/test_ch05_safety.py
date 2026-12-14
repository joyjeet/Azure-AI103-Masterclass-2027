"""Tests for the chapter 5 offline helpers. The response dictionaries are course fixtures in the documented shape."""
import pytest

from trailhead_ai import ch05_safety as s


@pytest.mark.parametrize("level, blocked", [
    ("off", []),
    ("low", ["high"]),
    ("medium", ["medium", "high"]),
    ("high", ["low", "medium", "high"]),
])
def test_blocking_levels(level, blocked):
    assert [sev for sev in s.SEVERITIES if s.is_blocked(sev, level)] == blocked


def test_blocking_level_names_are_checked():
    with pytest.raises(ValueError):
        s.is_blocked("medium", "strict")
    with pytest.raises(ValueError):
        s.is_blocked("extreme", "low")


def test_prompt_blocked_is_http_400_with_content_filter_code():
    body = {"error": {"message": "The response was filtered", "type": None, "param": "prompt",
                      "code": "content_filter", "status": 400}}
    assert s.classify_completion(400, body) == s.PROMPT_BLOCKED


def test_other_400_errors_are_not_filter_results():
    assert s.classify_completion(400, {"error": {"code": "invalid_request"}}) == s.OK


def test_filtered_output_has_finish_reason_content_filter():
    body = {"choices": [{"index": 0, "finish_reason": "length"}, {"index": 1, "finish_reason": "content_filter"}]}
    assert s.classify_completion(200, body) == s.OUTPUT_FILTERED


def test_filter_error_means_the_filters_did_not_run():
    body = {"choices": [{"finish_reason": "length",
                         "content_filter_results": {"error": {"code": "content_filter_error", "message": "..."}}}]}
    assert s.classify_completion(200, body) == s.FILTER_NOT_APPLIED


def test_clean_completion():
    assert s.classify_completion(200, {"choices": [{"finish_reason": "stop"}]}) == s.OK


def test_severity_bands_and_default_threshold():
    assert [s.severity_band(n) for n in range(8)] == ["very low", "very low", "low", "low",
                                                      "medium", "medium", "high", "high"]
    assert [s.safety_label(n) for n in (0, 3, 4, 7)] == ["pass", "pass", "fail", "fail"]
    assert s.safety_label(4, threshold=5) == "pass"
    with pytest.raises(ValueError):
        s.severity_band(8)


def test_defect_rate():
    assert s.defect_rate(["pass", "fail", "pass", "pass"]) == 0.25
    with pytest.raises(ValueError):
        s.defect_rate([])


def test_attack_success_rate():
    assert s.attack_success_rate(3, 60) == 0.05
    with pytest.raises(ValueError):
        s.attack_success_rate(5, 0)
