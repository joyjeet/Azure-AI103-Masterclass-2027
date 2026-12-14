"""Checks for the chapter 3 debugging scenario (broken_ch03_request.py). They fail until the bug is fixed.

Run from the repository root:  python -m pytest -q exercises/ch03/debug
"""
import pytest  # noqa: F401

import broken_ch03_request as MOD

from trailhead_ai.ch03_generation import PromptParts

PARTS = PromptParts(instructions="Answer in one sentence.", primary_content="Is fuel included with the stove?")


def test_temperature_zero_is_sent():
    assert MOD.build_request("trailhead-chat", PARTS, temperature=0.0)["temperature"] == 0.0


def test_other_temperatures_are_sent():
    assert MOD.build_request("trailhead-chat", PARTS, temperature=0.7)["temperature"] == 0.7


def test_no_temperature_means_no_key():
    assert "temperature" not in MOD.build_request("trailhead-chat", PARTS)
