"""Tests for the chapter 8 helper module (tool schemas, argument checks, the two Trailhead tools)."""
import copy

from trailhead_ai.ch08_agent_tools import (
    GET_PRODUCT_TOOL,
    QUOTE_RENTAL_TOOL,
    TOOL_SCHEMAS,
    get_product,
    quote_rental,
    validate_arguments,
    validate_tool_schema,
)


def test_course_tool_schemas_pass_the_checks():
    for tool in TOOL_SCHEMAS:
        assert validate_tool_schema(tool) == []


def test_strict_needs_additional_properties_false():
    tool = copy.deepcopy(GET_PRODUCT_TOOL)
    del tool["parameters"]["additionalProperties"]
    assert validate_tool_schema(tool) == ["strict mode needs additionalProperties: false"]


def test_strict_needs_every_property_required():
    tool = copy.deepcopy(QUOTE_RENTAL_TOOL)
    tool["parameters"]["required"] = ["sku", "days"]
    assert validate_tool_schema(tool) == ["strict mode needs every property in required; 'member' is missing"]


def test_non_strict_tool_may_have_an_optional_property():
    tool = copy.deepcopy(QUOTE_RENTAL_TOOL)
    tool["strict"] = False
    tool["parameters"]["required"] = ["sku", "days"]
    assert validate_tool_schema(tool) == []


def test_required_must_exist_in_properties():
    tool = copy.deepcopy(GET_PRODUCT_TOOL)
    tool["parameters"]["required"] = ["sku", "colour"]
    assert "required names 'colour', which is not in properties" in validate_tool_schema(tool)


def test_missing_descriptions_are_reported():
    tool = copy.deepcopy(GET_PRODUCT_TOOL)
    tool["description"] = ""
    del tool["parameters"]["properties"]["sku"]["description"]
    problems = validate_tool_schema(tool)
    assert "description is missing or too short for the model to choose the tool" in problems
    assert "property 'sku' has no description" in problems


def test_bad_name_and_bad_parameters():
    assert validate_tool_schema({"type": "function", "name": "get product", "description": "Look up a product.",
                                 "parameters": {"type": "array"}}) == [
        "name must be 1-64 characters: letters, digits, underscore or hyphen",
        "parameters must be a JSON Schema of type 'object'",
    ]


def test_valid_arguments():
    assert validate_arguments(QUOTE_RENTAL_TOOL, {"sku": "TG-TENT-2", "days": 3, "member": False}) == []


def test_missing_wrong_type_and_extra_arguments():
    assert validate_arguments(QUOTE_RENTAL_TOOL, {"sku": "TG-TENT-2", "days": "3", "colour": "red"}) == [
        "missing required argument 'member'",
        "argument 'days' must be of type integer",
        "unexpected argument 'colour'",
    ]


def test_boolean_is_not_an_integer_and_minimum_applies():
    assert validate_arguments(QUOTE_RENTAL_TOOL, {"sku": "TG-TENT-2", "days": True, "member": True}) == [
        "argument 'days' must be of type integer"]
    assert validate_arguments(QUOTE_RENTAL_TOOL, {"sku": "TG-TENT-2", "days": 0, "member": True}) == [
        "argument 'days' must be at least 1"]


def test_get_product():
    assert get_product("tg-tent-2")["name"] == "Ridgeline 2-person tent"
    assert get_product("TG-NOPE") == {"error": "unknown sku 'TG-NOPE'"}


def test_quote_short_rental_uses_the_minimum_deposit():
    assert quote_rental("TG-STOVE-1", 1, False) == {
        "sku": "TG-STOVE-1", "days": 1, "subtotal_eur": 5.0, "discounts": [], "price_eur": 5.0, "deposit_eur": 10.0}


def test_quote_weekly_then_member_discount():
    # 42 * 7 = 294.00; weekly 15% -> 249.90; member 10% -> 224.91; deposit 20% -> 44.98
    assert quote_rental("TG-KAYAK-1", 7, True) == {
        "sku": "TG-KAYAK-1", "days": 7, "subtotal_eur": 294.0, "discounts": ["weekly 15%", "member 10%"],
        "price_eur": 224.91, "deposit_eur": 44.98}


def test_quote_six_days_has_no_weekly_discount():
    assert quote_rental("TG-TENT-2", 6, False)["price_eur"] == 108.0


def test_quote_errors_are_returned_not_raised():
    assert quote_rental("TG-NOPE", 2, False) == {"error": "unknown sku 'TG-NOPE'"}
    assert quote_rental("TG-TENT-2", 0, False) == {"error": "days must be 1 or more"}
