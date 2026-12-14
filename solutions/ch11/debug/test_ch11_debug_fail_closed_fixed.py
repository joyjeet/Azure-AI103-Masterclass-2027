"""Checks for the chapter 11 debugging scenario (fixed_ch11_fail_closed.py). They pass: this is the fixed file.

Run from the repository root:  python -m pytest -q solutions/ch11/debug
"""
import pytest  # noqa: F401

import fixed_ch11_fail_closed as MOD

CLEAN_SHIELD = {"documentsAnalysis": [{"attackDetected": False}]}
CLEAN_MODERATION = {"categoriesAnalysis": [{"category": "Violence", "severity": 0}]}


def test_missing_moderation_result_goes_to_review():
    assert MOD.gate_image({}, CLEAN_SHIELD) == {"action": "review", "reasons": ["moderation result missing"]}


def test_missing_shield_result_goes_to_review():
    assert MOD.gate_image(CLEAN_MODERATION, {}) == {"action": "review", "reasons": ["shield result missing"]}


def test_two_clean_results_are_allowed():
    assert MOD.gate_image(CLEAN_MODERATION, CLEAN_SHIELD) == {"action": "allow", "reasons": []}
