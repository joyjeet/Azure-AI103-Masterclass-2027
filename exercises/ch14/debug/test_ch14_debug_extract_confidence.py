"""Checks for the chapter 14 debugging scenario (broken_ch14_extract_confidence.py). They fail until the bug is fixed.

Run from the repository root:  python -m pytest -q exercises/ch14/debug
"""
import pytest  # noqa: F401

import broken_ch14_extract_confidence as MOD

import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
REVIEWED = json.loads((REPO / "solutions" / "ch14" / "damage_form_analyzer.json").read_text(encoding="utf-8"))


def analyzer(config, field):
    return {"analyzerId": "trailhead_test", "baseAnalyzerId": "prebuilt-document", "config": config,
            "fieldSchema": {"fields": {"BookingNumber": field}}}


def test_reviewed_analyzer_has_no_errors():
    assert MOD.check_analyzer(REVIEWED)["errors"] == []


def test_analyzer_level_setting_is_enough_for_extract():
    definition = analyzer({"estimateFieldSourceAndConfidence": True},
                          {"type": "string", "method": "extract", "description": "Booking number"})
    assert MOD.check_analyzer(definition)["errors"] == []


def test_extract_without_any_setting_is_an_error():
    definition = analyzer({}, {"type": "string", "method": "extract", "description": "Booking number"})
    assert MOD.check_analyzer(definition)["errors"] == [
        "fields.BookingNumber: extract requires estimateSourceAndConfidence"]
