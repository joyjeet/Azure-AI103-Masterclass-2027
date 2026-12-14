"""Tests for the chapter 11 starter. They fail until you finish gate_image in starter_image_gate.py.

The fixtures are hand-written from the documented JSON shapes; they are not captured service responses.
"""
from starter_image_gate import gate_image


def moderation(hate=0, self_harm=0, sexual=0, violence=0) -> dict:
    return {"categoriesAnalysis": [{"category": "Hate", "severity": hate},
                                   {"category": "SelfHarm", "severity": self_harm},
                                   {"category": "Sexual", "severity": sexual},
                                   {"category": "Violence", "severity": violence}]}


def shield(*document_flags: bool) -> dict:
    return {"userPromptAnalysis": {"attackDetected": False},
            "documentsAnalysis": [{"attackDetected": flag} for flag in document_flags]}


def test_clean_image_is_allowed():
    assert gate_image(moderation(), shield(False)) == {"action": "allow", "reasons": []}
    assert gate_image(moderation(), shield()) == {"action": "allow", "reasons": []}


def test_low_severity_goes_to_review():
    assert gate_image(moderation(hate=2), shield(False)) == {"action": "review", "reasons": ["Hate severity 2"]}


def test_high_severity_is_rejected():
    assert gate_image(moderation(violence=4, sexual=6), shield(False)) == {
        "action": "reject", "reasons": ["Sexual severity 6", "Violence severity 4"]}


def test_embedded_instruction_is_rejected():
    assert gate_image(moderation(), shield(False, True)) == {
        "action": "reject", "reasons": ["embedded text 2 looks like a prompt attack"]}


def test_reject_reasons_list_only_the_rejecting_findings_in_rule_order():
    assert gate_image(moderation(hate=2, violence=6), shield(True)) == {
        "action": "reject", "reasons": ["Violence severity 6", "embedded text 1 looks like a prompt attack"]}


def test_threshold_is_configurable():
    assert gate_image(moderation(hate=2), shield(), reject_at=2) == {"action": "reject", "reasons": ["Hate severity 2"]}
    assert gate_image(moderation(violence=4), shield(), reject_at=6) == {
        "action": "review", "reasons": ["Violence severity 4"]}


def test_missing_results_fail_closed():
    assert gate_image({"error": {"code": "InvalidRequestBody"}}, shield(False)) == {
        "action": "review", "reasons": ["moderation result missing"]}
    assert gate_image(moderation(violence=6), {}) == {"action": "review", "reasons": ["shield result missing"]}
    assert gate_image({}, {}) == {"action": "review", "reasons": ["moderation result missing", "shield result missing"]}
