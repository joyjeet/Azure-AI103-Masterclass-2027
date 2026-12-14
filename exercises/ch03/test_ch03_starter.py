"""The same checks as the solution, run against your starter file. They fail until you finish the exercise."""
import starter_ch03_request as MODULE

import pytest

from trailhead_ai.ch03_generation import (
    FIXTURE_COMPLETED,
    FIXTURE_INCOMPLETE,
    REASONING_UNSUPPORTED,
    TEMPERATURE_MAX,
    TEMPERATURE_MIN,
    Outcome,
    PromptParts,
)

build_input = MODULE.build_input
build_request = MODULE.build_request
summarize_response = MODULE.summarize_response

INSTRUCTIONS = "You answer questions about Trailhead Gear Rentals. Answer in one sentence."
BASIC = PromptParts(instructions=INSTRUCTIONS, primary_content="Is fuel included with the stove?")
FULL = PromptParts(
    instructions=INSTRUCTIONS,
    primary_content="  Is fuel included with the stove? ",
    examples=(("Do you deliver?", "Yes, within 25 km of a shop for a flat fee."),),
    supporting_content="Fuel canisters are sold separately.\n",
    cue="Answer:",
)


# --- helper module (these pass before you start) ---
def test_helper_temperature_range():
    assert (TEMPERATURE_MIN, TEMPERATURE_MAX) == (0.0, 2.0)


def test_helper_reasoning_unsupported_list():
    assert REASONING_UNSUPPORTED[:2] == ("temperature", "top_p")
    assert "max_tokens" in REASONING_UNSUPPORTED and "max_output_tokens" not in REASONING_UNSUPPORTED


def test_helper_visible_output_tokens():
    assert Outcome(True, "", "x", 10, 50, 40).visible_output_tokens == 10


# --- build_input ---
def test_input_question_only():
    assert build_input(BASIC) == "Question: Is fuel included with the stove?"


def test_input_all_components_in_order():
    assert build_input(FULL) == (
        "Context:\n---\nFuel canisters are sold separately.\n---\n\n"
        "Question: Do you deliver?\nAnswer: Yes, within 25 km of a shop for a flat fee.\n\n"
        "Question: Is fuel included with the stove?\nAnswer:"
    )


def test_input_cue_is_last_line():
    assert build_input(FULL).splitlines()[-1] == "Answer:"


def test_input_two_examples_keep_order():
    parts = PromptParts(INSTRUCTIONS, "Third?", examples=(("First?", "One."), ("Second?", "Two.")))
    text = build_input(parts)
    assert text.index("First?") < text.index("Second?") < text.index("Third?")
    assert text.count("\n\n") == 2


def test_input_instructions_are_not_repeated_in_input():
    assert INSTRUCTIONS not in build_input(FULL)


@pytest.mark.parametrize("blank", ["", "   ", "\n"])
def test_input_rejects_blank_primary_content(blank):
    with pytest.raises(ValueError, match="primary_content"):
        build_input(PromptParts(INSTRUCTIONS, blank))


# --- build_request ---
def test_request_minimal_keys():
    request = build_request("trailhead-chat", BASIC)
    assert request == {
        "model": "trailhead-chat",
        "instructions": INSTRUCTIONS,
        "input": "Question: Is fuel included with the stove?",
    }


def test_request_model_is_the_deployment_name_stripped():
    assert build_request(" trailhead-chat ", BASIC)["model"] == "trailhead-chat"


def test_request_with_temperature_and_limit():
    request = build_request("trailhead-chat", FULL, temperature=0.2, max_output_tokens=200)
    assert request["temperature"] == 0.2 and request["max_output_tokens"] == 200
    assert "top_p" not in request
    assert request["input"].endswith("Answer:")


def test_request_with_top_p_only():
    request = build_request("trailhead-chat", BASIC, top_p=0.9)
    assert request["top_p"] == 0.9 and "temperature" not in request


@pytest.mark.parametrize("value", [0.0, 0, 1.0, 2.0])
def test_request_accepts_temperature_at_the_bounds(value):
    assert build_request("trailhead-chat", BASIC, temperature=value)["temperature"] == value


@pytest.mark.parametrize("value", [-0.1, 2.1, 20])
def test_request_rejects_temperature_out_of_range(value):
    with pytest.raises(ValueError, match="temperature"):
        build_request("trailhead-chat", BASIC, temperature=value)


def test_request_rejects_temperature_and_top_p_together():
    with pytest.raises(ValueError, match="not both"):
        build_request("trailhead-chat", BASIC, temperature=0.2, top_p=0.9)


@pytest.mark.parametrize("name", ["temperature", "top_p"])
def test_request_rejects_sampling_parameters_for_reasoning_models(name):
    with pytest.raises(ValueError, match=f"{name}.*reasoning"):
        build_request("trailhead-reasoner", BASIC, reasoning_model=True, **{name: 0.5})


def test_request_reasoning_model_keeps_max_output_tokens():
    request = build_request("trailhead-reasoner", BASIC, max_output_tokens=4000, reasoning_model=True)
    assert request["max_output_tokens"] == 4000
    assert "reasoning_model" not in request and "max_tokens" not in request


@pytest.mark.parametrize("value", [0, -5, True])
def test_request_rejects_bad_max_output_tokens(value):
    with pytest.raises(ValueError, match="max_output_tokens"):
        build_request("trailhead-chat", BASIC, max_output_tokens=value)


def test_request_rejects_blank_deployment():
    with pytest.raises(ValueError, match="deployment"):
        build_request("  ", BASIC)


def test_request_rejects_blank_instructions():
    with pytest.raises(ValueError, match="instructions"):
        build_request("trailhead-chat", PromptParts("", "Is fuel included?"))


# --- summarize_response ---
def test_summary_of_completed_response():
    outcome = summarize_response(FIXTURE_COMPLETED)
    assert outcome == Outcome(True, "", "No. Fuel canisters are sold separately.", 120, 210, 192)
    assert outcome.visible_output_tokens == 18


def test_summary_of_incomplete_response():
    outcome = summarize_response(FIXTURE_INCOMPLETE)
    assert outcome.complete is False
    assert outcome.reason == "max_output_tokens"
    assert outcome.text == ""
    assert outcome.reasoning_tokens == outcome.output_tokens == 64


def test_summary_joins_several_text_parts():
    payload = {
        "status": "completed",
        "output": [
            {"type": "message", "content": [{"type": "output_text", "text": "No. "}, {"type": "refusal", "refusal": "x"}]},
            {"type": "message", "content": [{"type": "output_text", "text": "Sold separately."}]},
        ],
        "usage": {"input_tokens": 5, "output_tokens": 6},
    }
    outcome = summarize_response(payload)
    assert outcome.text == "No. Sold separately."
    assert outcome.reasoning_tokens == 0 and outcome.visible_output_tokens == 6


def test_summary_without_usage():
    outcome = summarize_response({"status": "completed", "output": []})
    assert (outcome.input_tokens, outcome.output_tokens, outcome.text) == (0, 0, "")


@pytest.mark.parametrize("status", ["failed", None, "queued"])
def test_summary_rejects_other_status(status):
    with pytest.raises(ValueError, match="status"):
        summarize_response({"status": status, "output": []})


def test_fixtures_are_not_modified():
    before = repr(FIXTURE_COMPLETED) + repr(FIXTURE_INCOMPLETE)
    summarize_response(FIXTURE_COMPLETED)
    summarize_response(FIXTURE_INCOMPLETE)
    assert before == repr(FIXTURE_COMPLETED) + repr(FIXTURE_INCOMPLETE)
