"""Tests for the chapter 14 analyzer definition checker (starter: these fail until you complete the function)."""
import json
from pathlib import Path

from starter_analyzer_check import check_analyzer

REPO = Path(__file__).resolve().parents[2]
GOOD = json.loads((REPO / "solutions" / "ch14" / "damage_form_analyzer.json").read_text())
DRAFT = json.loads((REPO / "exercises" / "ch14" / "draft_damage_form_analyzer.json").read_text())


def analyzer(fields, **config):
    return {"analyzerId": "test_analyzer", "baseAnalyzerId": "prebuilt-document", "config": config,
            "fieldSchema": {"fields": fields}}


def test_reviewed_definition_passes():
    assert check_analyzer(GOOD) == {"errors": [], "warnings": []}


def test_draft_definition_reports_every_problem():
    report = check_analyzer(DRAFT)
    assert report["errors"] == [
        "analyzerId: use letters, numbers, dots or underscores",
        "baseAnalyzerId: must be one of prebuilt-document, prebuilt-audio, prebuilt-video, prebuilt-image",
        "fields.BookingNumber: extract requires estimateSourceAndConfidence",
        "fields.Findings: array needs items",
        "fields.Summary: method must be one of generate, extract, classify",
        "fields.TotalFeesEur: extract requires estimateSourceAndConfidence",
        "fields.TotalFeesEur: type must be one of string, number, boolean, date, object, array",
    ]
    assert report["warnings"] == [
        "fields.DamageType: classify works best with an enum",
        "fields.DamageType: no description",
    ]


def test_extract_accepts_the_field_setting_or_the_analyzer_setting():
    field = {"type": "string", "method": "extract", "description": "x"}
    assert check_analyzer(analyzer({"A": field}))["errors"] == ["fields.A: extract requires estimateSourceAndConfidence"]
    assert check_analyzer(analyzer({"A": field}, estimateFieldSourceAndConfidence=True))["errors"] == []
    assert check_analyzer(analyzer({"A": field | {"estimateSourceAndConfidence": True}}))["errors"] == []


def test_the_field_setting_overrides_the_analyzer_setting():
    field = {"type": "string", "method": "extract", "description": "x", "estimateSourceAndConfidence": False}
    report = check_analyzer(analyzer({"A": field}, estimateFieldSourceAndConfidence=True))
    assert report["errors"] == ["fields.A: extract requires estimateSourceAndConfidence"]


def test_a_missing_method_is_allowed():
    assert check_analyzer(analyzer({"A": {"type": "date", "description": "x"}})) == {"errors": [], "warnings": []}


def test_prebuilt_names_are_reserved():
    definition = analyzer({}) | {"analyzerId": "prebuilt-invoice"}
    assert check_analyzer(definition)["errors"] == [
        "analyzerId: must not use a prebuilt analyzer name",
        "analyzerId: use letters, numbers, dots or underscores",
    ]


def test_object_and_array_children_are_checked_with_their_paths():
    fields = {"Lines": {"type": "array", "description": "x", "items": {"type": "object", "properties": {
        "Fee": {"type": "money"}, "Tags": {"type": "array"}}}},
        "Empty": {"type": "object", "description": "x"}}
    assert check_analyzer(analyzer(fields))["errors"] == [
        "fields.Empty: object needs properties",
        "fields.Lines[].Fee: type must be one of string, number, boolean, date, object, array",
        "fields.Lines[].Tags: array needs items",
    ]


def test_deep_nesting_is_a_warning_not_an_error():
    level4 = {"type": "object", "properties": {"D": {"type": "string"}}}
    fields = {"A": {"type": "object", "description": "x", "properties": {
        "B": {"type": "object", "properties": {"C": level4}}}}}
    assert check_analyzer(analyzer(fields)) == {"errors": [], "warnings": ["fields.A.B.C.D: nested deeper than 3 levels"]}
