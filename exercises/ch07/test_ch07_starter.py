"""Tests for the chapter 7 exercise. They fail on the unmodified starter by design."""
import pytest

import starter_ch07_reflection as work
from trailhead_ai.ch07_evaluation import unsupported_numbers

CONTEXT = "Tents must be returned dry. A wet tent incurs a drying fee of 12 euros."


def checker(draft):
    return [f"number {n} is not in the sources" for n in unsupported_numbers(draft, CONTEXT)]


def scripted_maker(drafts):
    calls = []

    def maker(feedback):
        calls.append(feedback)
        return drafts[min(len(calls), len(drafts)) - 1]

    maker.calls = calls
    return maker


def test_pass_rate_uses_at_or_above_threshold():
    assert work.pass_rate([5, 4, 3, 2]) == pytest.approx(0.75)
    assert work.pass_rate([5, 4, 3, 2], threshold=4) == pytest.approx(0.5)


def test_pass_rate_rejects_empty_input():
    with pytest.raises(ValueError):
        work.pass_rate([])


def test_good_first_draft_is_approved_without_revision():
    maker = scripted_maker(["A wet tent incurs a drying fee of 12 euros."])
    result = work.reflection_loop(maker, checker)
    assert result["approved"] is True and result["iterations"] == 1 and result["escalate"] is False
    assert maker.calls == [None]


def test_bad_draft_is_revised_with_feedback():
    maker = scripted_maker(["The drying fee is 30 euros.", "The drying fee is 12 euros."])
    result = work.reflection_loop(maker, checker)
    assert result["answer"] == "The drying fee is 12 euros."
    assert result["approved"] is True and result["iterations"] == 2
    assert maker.calls == [None, "number 30 is not in the sources"]
    assert result["history"] == [["number 30 is not in the sources"], []]


def test_cap_stops_the_loop_and_escalates():
    maker = scripted_maker(["The drying fee is 30 euros."])
    result = work.reflection_loop(maker, checker, max_iterations=3)
    assert result["approved"] is False and result["escalate"] is True
    assert result["iterations"] == 3 and len(maker.calls) == 3


def test_cap_must_be_positive():
    with pytest.raises(ValueError):
        work.reflection_loop(lambda feedback: "x", checker, max_iterations=0)
