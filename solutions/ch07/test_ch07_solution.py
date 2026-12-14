"""Tests for the chapter 7 reference solution and for the offline helper module."""
import json
from pathlib import Path

import pytest

import ch07_reflection_solution as solution
from trailhead_ai import ch07_evaluation as helper

CONTEXT = "Tents must be returned dry. A wet tent incurs a drying fee of 12 euros."
EVAL_DATA = Path(__file__).resolve().parents[2] / "labs" / "ch07" / "eval_data.jsonl"


def checker(draft):
    return [f"number {n} is not in the sources" for n in helper.unsupported_numbers(draft, CONTEXT)]


def scripted_maker(drafts):
    calls = []

    def maker(feedback):
        calls.append(feedback)
        return drafts[min(len(calls), len(drafts)) - 1]

    maker.calls = calls
    return maker


# --- Exercise: pass rate and reflection loop --------------------------------------------------

def test_pass_rate_uses_at_or_above_threshold():
    assert solution.pass_rate([5, 4, 3, 2]) == pytest.approx(0.75)
    assert solution.pass_rate([5, 4, 3, 2], threshold=4) == pytest.approx(0.5)


def test_pass_rate_rejects_empty_input():
    with pytest.raises(ValueError):
        solution.pass_rate([])


def test_good_first_draft_is_approved_without_revision():
    maker = scripted_maker(["A wet tent incurs a drying fee of 12 euros."])
    result = solution.reflection_loop(maker, checker)
    assert result["approved"] is True and result["iterations"] == 1 and result["escalate"] is False
    assert maker.calls == [None]


def test_bad_draft_is_revised_with_feedback():
    maker = scripted_maker(["The drying fee is 30 euros.", "The drying fee is 12 euros."])
    result = solution.reflection_loop(maker, checker)
    assert result["answer"] == "The drying fee is 12 euros."
    assert result["approved"] is True and result["iterations"] == 2
    assert maker.calls == [None, "number 30 is not in the sources"]
    assert result["history"] == [["number 30 is not in the sources"], []]


def test_cap_stops_the_loop_and_escalates():
    maker = scripted_maker(["The drying fee is 30 euros."])
    result = solution.reflection_loop(maker, checker, max_iterations=3)
    assert result["approved"] is False and result["escalate"] is True
    assert result["iterations"] == 3 and len(maker.calls) == 3


def test_cap_must_be_positive():
    with pytest.raises(ValueError):
        solution.reflection_loop(lambda feedback: "x", checker, max_iterations=0)


# --- Helper: F1 and the fabricated-number check ------------------------------------------------

def test_f1_of_identical_text_is_one():
    assert helper.f1_score("12 euros", "12 euros") == {"precision": 1.0, "recall": 1.0, "f1": 1.0}


def test_f1_precision_and_recall_differ():
    scores = helper.f1_score("the fee is 12 euros", "12 euros")
    assert scores["precision"] == pytest.approx(2 / 5)
    assert scores["recall"] == pytest.approx(1.0)
    assert scores["f1"] == pytest.approx(2 * 0.4 * 1.0 / 1.4)


def test_f1_without_overlap_is_zero():
    assert helper.f1_score("kayak", "tent")["f1"] == 0.0


def test_eval_data_rows_have_the_evaluator_fields():
    rows = [json.loads(line) for line in EVAL_DATA.read_text(encoding="utf-8").splitlines()]
    assert len(rows) == 4
    assert all(set(row) == {"query", "context", "response", "ground_truth"} for row in rows)


def test_number_check_finds_the_fabricated_row_only():
    rows = [json.loads(line) for line in EVAL_DATA.read_text(encoding="utf-8").splitlines()]
    flagged = [helper.unsupported_numbers(row["response"], row["context"] + " " + row["query"]) for row in rows]
    assert flagged == [[], [], ["30", "5"], []]


def test_number_check_misses_an_off_topic_answer():
    rows = [json.loads(line) for line in EVAL_DATA.read_text(encoding="utf-8").splitlines()]
    off_topic = rows[3]
    assert helper.unsupported_numbers(off_topic["response"], off_topic["context"]) == []
    # The only shared word is "are", so the token overlap with the expected answer is low.
    assert helper.f1_score(off_topic["response"], off_topic["ground_truth"])["f1"] == pytest.approx(2 / 17)


# --- Helper: tokens, cost, latency --------------------------------------------------------------

USAGES = [
    {"input_tokens": 75, "input_tokens_details": {"cached_tokens": 0},
     "output_tokens": 1186, "output_tokens_details": {"reasoning_tokens": 1024}},
    {"input_tokens": 925, "input_tokens_details": {"cached_tokens": 500},
     "output_tokens": 114, "output_tokens_details": {"reasoning_tokens": 0}},
]


def test_usage_totals_separate_reasoning_from_visible_output():
    totals = helper.usage_totals(USAGES)
    assert totals == {
        "requests": 2, "input_tokens": 1000, "cached_tokens": 500, "output_tokens": 1300,
        "reasoning_tokens": 1024, "visible_output_tokens": 276, "total_tokens": 2300,
    }


def test_usage_totals_accept_missing_details():
    assert helper.usage_totals([{"input_tokens": 10, "output_tokens": 5}])["reasoning_tokens"] == 0


def test_estimate_cost_is_tokens_times_price():
    totals = helper.usage_totals(USAGES)
    assert helper.estimate_cost(totals, input_price_per_million=2.0, output_price_per_million=10.0) == pytest.approx(0.015)
    with pytest.raises(ValueError):
        helper.estimate_cost(totals, -1.0, 1.0)


def test_latency_formula():
    assert helper.time_to_last_token(ttft_ms=400, tbt_ms=20, tokens_generated=100) == 2400
    assert helper.time_to_last_token(ttft_ms=400, tbt_ms=20, tokens_generated=300) == 6400
    with pytest.raises(ValueError):
        helper.time_to_last_token(400, 20, -1)


SPANS = [
    {"name": "answer_question", "start_ms": 0, "end_ms": 2000, "parent": None},
    {"name": "embed_query", "start_ms": 0, "end_ms": 100, "parent": "answer_question"},
    {"name": "search_index", "start_ms": 100, "end_ms": 400, "parent": "answer_question"},
    {"name": "generate", "start_ms": 400, "end_ms": 2000, "parent": "answer_question"},
]


def test_latency_breakdown_sorts_slowest_first():
    rows = helper.latency_breakdown(SPANS)
    assert [row["name"] for row in rows] == ["generate", "search_index", "embed_query"]
    assert rows[0]["duration_ms"] == 1600 and rows[0]["share"] == pytest.approx(0.8)
    assert sum(row["share"] for row in rows) == pytest.approx(1.0)


def test_latency_breakdown_needs_one_root():
    with pytest.raises(ValueError):
        helper.latency_breakdown(SPANS[1:])


# --- Helper: indexer health ---------------------------------------------------------------------

def status(overall="running", last_status="success", processed=11, failed=0):
    return {"status": overall, "lastResult": {"status": last_status, "errorMessage": None, "errors": [],
                                              "itemsProcessed": processed, "itemsFailed": failed}}


def test_successful_run_is_healthy():
    verdict = helper.indexer_health(status())
    assert verdict["healthy"] is True and verdict["items_processed"] == 11 and verdict["reasons"] == []


def test_failed_items_make_the_indexer_unhealthy_even_when_the_run_succeeded():
    verdict = helper.indexer_health(status(processed=9, failed=1))
    assert verdict["healthy"] is False
    assert verdict["failed_ratio"] == pytest.approx(0.1)
    assert verdict["reasons"] == ["1 of 10 items failed"]
    assert helper.indexer_health(status(processed=9, failed=1), max_failed_ratio=0.2)["healthy"] is True


def test_overall_running_does_not_hide_a_failed_last_run():
    verdict = helper.indexer_health(status(last_status="transientFailure", processed=0, failed=0))
    assert verdict["healthy"] is False and verdict["reasons"] == ["last run ended as transientFailure"]


def test_in_progress_and_missing_runs_are_reported():
    assert helper.indexer_health(status(last_status="inProgress"))["reasons"] == ["a run is still in progress"]
    assert helper.indexer_health({"status": "running", "lastResult": None})["reasons"] == ["no execution yet"]
    assert "indexer-level error" in helper.indexer_health(status(overall="error"))["reasons"]
