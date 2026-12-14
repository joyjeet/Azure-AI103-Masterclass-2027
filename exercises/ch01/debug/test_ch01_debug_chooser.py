"""Checks for the chapter 1 debugging scenario (broken_ch01_chooser.py). They fail until the bug is fixed.

Run from the repository root:  python -m pytest -q exercises/ch01/debug
"""
import pytest  # noqa: F401

import broken_ch01_chooser as MOD

def test_best_match_comes_first():
    assert [option.id for option in MOD.choose({"agent", "custom_code"})] == ["hosted_agent", "prompt_agent"]


def test_equal_scores_keep_table_order():
    assert [option.id for option in MOD.choose({"agent"})] == ["prompt_agent", "hosted_agent"]


def test_explain_puts_the_best_match_on_line_one():
    assert MOD.explain({"agent", "custom_code"}).splitlines()[0].startswith("1. Hosted agent")
