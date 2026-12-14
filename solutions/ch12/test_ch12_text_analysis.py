"""Tests for the chapter 12 offline helpers in trailhead_ai.ch12_text_analysis."""
import pytest

from trailhead_ai.ch12_text_analysis import build_translate_request, moderation_decision, parse_translate_response, redact


def test_nmt_request_has_no_deployment_and_lets_the_service_detect_the_source():
    body = build_translate_request(["A wet tent incurs a drying fee of 12 euros."], ["de", "fr"])
    assert body == {"inputs": [{"text": "A wet tent incurs a drying fee of 12 euros.",
                                "targets": [{"language": "de"}, {"language": "fr"}]}]}


def test_llm_request_carries_deployment_tone_and_source_language():
    body = build_translate_request(["Tents must be returned dry."], ["de"], source="en", deployment="chat-deployment", tone="formal")
    assert body["inputs"][0]["language"] == "en"
    assert body["inputs"][0]["targets"] == [{"language": "de", "deploymentName": "chat-deployment", "tone": "formal"}]


def test_tone_needs_a_model_deployment():
    with pytest.raises(ValueError, match="tone needs a language model deployment"):
        build_translate_request(["Hello"], ["de"], tone="formal")
    with pytest.raises(ValueError, match="tone must be one of"):
        build_translate_request(["Hello"], ["de"], deployment="chat-deployment", tone="friendly")


def test_empty_request_is_rejected():
    with pytest.raises(ValueError):
        build_translate_request([], ["de"])
    with pytest.raises(ValueError):
        build_translate_request(["Hello"], [])


def test_parse_translate_response_keeps_input_order():
    response = {"value": [
        {"translations": [{"language": "en", "sourceCharacters": 4, "text": "Hello"}]},
        {"translations": [{"language": "en", "text": "Thanks"}, {"language": "de", "text": "Danke"}]},
    ]}
    assert parse_translate_response(response) == [{"en": "Hello"}, {"en": "Thanks", "de": "Danke"}]


def test_moderation_decision_blocks_at_the_callers_threshold():
    analysis = [{"category": "Hate", "severity": 2}, {"category": "SelfHarm", "severity": 0},
                {"category": "Sexual", "severity": 0}, {"category": "Violence", "severity": 4}]
    assert moderation_decision(analysis) == {"blocked": True, "reasons": ["Violence"], "highest_severity": 4}
    assert moderation_decision(analysis, block_at=2)["reasons"] == ["Hate", "Violence"]
    assert moderation_decision(analysis, block_at=6) == {"blocked": False, "reasons": [], "highest_severity": 4}
    assert moderation_decision([]) == {"blocked": False, "reasons": [], "highest_severity": 0}


def test_redact_masks_by_offset_and_length():
    text = "Call Mara on 555-0100 about the tent."
    entities = [{"category": "Person", "offset": 5, "length": 4}, {"category": "PhoneNumber", "offset": 13, "length": 8}]
    assert redact(text, entities) == "Call **** on ******** about the tent."
    assert len(redact(text, entities)) == len(text)


def test_redact_rejects_a_span_outside_the_text():
    with pytest.raises(ValueError):
        redact("short", [{"offset": 3, "length": 10}])
