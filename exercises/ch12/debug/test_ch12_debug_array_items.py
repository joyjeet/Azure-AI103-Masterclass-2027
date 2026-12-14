"""Checks for the chapter 12 debugging scenario (broken_ch12_array_items.py). They fail until the bug is fixed.

Run from the repository root:  python -m pytest -q exercises/ch12/debug
"""
import pytest  # noqa: F401

import broken_ch12_array_items as MOD

LINE = {"type": "object", "properties": {"sku": {"type": "string"}, "days": {"type": "integer"}}, "required": ["sku"]}
SCHEMA = {"type": "object", "properties": {"lines": {"type": "array", "items": LINE}},
          "required": ["lines"], "additionalProperties": False}


def test_objects_inside_arrays_are_checked():
    assert sorted(MOD.check_strict_schema(SCHEMA)) == [
        "$.lines[]: additionalProperties must be false",
        "$.lines[]: not in required: days",
    ]


def test_keywords_inside_array_items_are_checked():
    schema = {"type": "object", "properties": {"codes": {"type": "array", "items": {"type": "string", "pattern": "^TG-"}}},
              "required": ["codes"], "additionalProperties": False}
    assert MOD.check_strict_schema(schema) == ["$.codes[]: keyword pattern is not supported for string"]
