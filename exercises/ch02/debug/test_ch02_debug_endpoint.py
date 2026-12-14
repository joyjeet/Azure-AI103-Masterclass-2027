"""Checks for the chapter 2 debugging scenario (broken_ch02_endpoint.py). They fail until the bug is fixed.

Run from the repository root:  python -m pytest -q exercises/ch02/debug
"""
import pytest  # noqa: F401

import broken_ch02_endpoint as MOD

GOOD = "https://trailhead-foundry.services.ai.azure.com/api/projects/rental-assistant"


def test_endpoint_without_trailing_slash():
    endpoint = MOD.parse_project_endpoint(GOOD)
    assert (endpoint.resource, endpoint.project) == ("trailhead-foundry", "rental-assistant")


def test_endpoint_copied_with_a_trailing_slash():
    endpoint = MOD.parse_project_endpoint(GOOD + "/")
    assert (endpoint.resource, endpoint.project) == ("trailhead-foundry", "rental-assistant")


def test_two_project_names_are_still_rejected():
    with pytest.raises(ValueError):
        MOD.parse_project_endpoint(GOOD + "/extra")
