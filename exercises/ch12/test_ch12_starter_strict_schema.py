"""Tests for the chapter 12 strict-schema checker (starter: these fail until you complete the function)."""
import json
from pathlib import Path

from starter_strict_schema import check_strict_schema

REPO = Path(__file__).resolve().parents[2]
GOOD = json.loads((REPO / "solutions" / "ch12" / "damage_report_schema.json").read_text())
DRAFT = json.loads((REPO / "exercises" / "ch12" / "draft_damage_report_schema.json").read_text())


def obj(properties, **extra):
    return {"type": "object", "properties": properties, "required": list(properties), "additionalProperties": False} | extra


def test_reviewed_schema_passes():
    assert check_strict_schema(GOOD) == []


def test_draft_schema_reports_every_problem():
    assert sorted(check_strict_schema(DRAFT)) == [
        "$.pole_sections: keyword minimum is not supported for integer",
        "$.sku: keyword pattern is not supported for string",
        "$.topics: keyword maxItems is not supported for array",
        "$: additionalProperties must be false",
        "$: not in required: pole_sections, sku, topics",
    ]


def test_additional_properties_must_be_false_not_missing():
    schema = obj({"a": {"type": "string"}})
    del schema["additionalProperties"]
    assert check_strict_schema(schema) == ["$: additionalProperties must be false"]
    schema["additionalProperties"] = True
    assert check_strict_schema(schema) == ["$: additionalProperties must be false"]


def test_optional_value_is_a_union_with_null_and_still_required():
    schema = obj({"unit": {"type": ["string", "null"], "enum": ["F", "C"]}})
    assert check_strict_schema(schema) == []
    schema["required"] = []
    assert check_strict_schema(schema) == ["$: not in required: unit"]


def test_root_cannot_be_any_of():
    problems = check_strict_schema({"anyOf": [obj({"a": {"type": "string"}})]})
    assert "$: the root cannot be anyOf" in problems
    assert "$: the root must be an object" in problems


def test_nested_objects_and_array_items_are_checked():
    line = {"type": "object", "properties": {"sku": {"type": "string"}, "days": {"type": "integer"}}, "required": ["sku"]}
    schema = obj({"lines": {"type": "array", "items": line}})
    assert sorted(check_strict_schema(schema)) == [
        "$.lines[]: additionalProperties must be false",
        "$.lines[]: not in required: days",
    ]


def test_any_of_members_are_checked():
    schema = obj({"fee": {"anyOf": [{"type": "number", "maximum": 500}, {"type": "null"}]}})
    assert check_strict_schema(schema) == ["$.fee.anyOf[0]: keyword maximum is not supported for number"]


def test_nesting_deeper_than_five_levels():
    def nest(levels):
        return obj({"child": nest(levels - 1)}) if levels > 1 else obj({"leaf": {"type": "string"}})
    assert check_strict_schema(nest(5)) == []
    assert check_strict_schema(nest(6)) == ["$.child.child.child.child.child: nesting deeper than 5 levels"]


def test_more_than_one_hundred_properties():
    schema = obj({f"f{i}": {"type": "string"} for i in range(101)})
    assert check_strict_schema(schema) == ["$: 101 object properties, at most 100 allowed"]
    assert check_strict_schema(obj({f"f{i}": {"type": "string"} for i in range(100)})) == []
