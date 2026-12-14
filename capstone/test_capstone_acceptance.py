"""Tests for the capstone acceptance checks: the sample submission passes, and each broken variant fails one check."""
import json
import shutil
from pathlib import Path

import pytest

from acceptance_checks import main, run_checks

SAMPLE = Path(__file__).resolve().parent / "sample_submission"


@pytest.fixture
def submission(tmp_path):
    target = tmp_path / "submission"
    shutil.copytree(SAMPLE, target)
    return target


def failed(submission):
    return {name: problems for name, passed, problems in run_checks(submission) if not passed}


def rewrite_jsonl(path, change):
    rows = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
    path.write_text("\n".join(json.dumps(row) for row in change(rows)) + "\n")


def test_sample_submission_passes(capsys):
    assert all(passed for _, passed, _ in run_checks(SAMPLE))
    assert main(["acceptance_checks.py", str(SAMPLE)]) == 0
    assert capsys.readouterr().out.strip().endswith("4 of 4 checks passed")


def test_missing_files_fail_every_check(tmp_path):
    results = run_checks(tmp_path)
    assert [passed for _, passed, _ in results] == [False] * 4
    assert results[0][2] == ["answers.jsonl is missing"]


def test_an_invented_quote_fails_grounding(submission):
    def change(rows):
        rows[0]["citations"][0]["quote"] = "A wet tent incurs a drying fee of 20 euros."
        return rows
    rewrite_jsonl(submission / "answers.jsonl", change)
    assert failed(submission) == {"grounding": ["q1: quote not found in damage_and_cleaning.md"]}


def test_a_source_outside_the_course_data_fails_grounding(submission):
    def change(rows):
        rows[1]["citations"] = [{"source": "../README.md", "quote": "Trailhead"}]
        return rows
    rewrite_jsonl(submission / "answers.jsonl", change)
    assert failed(submission) == {"grounding": ["q2: unknown source '../README.md'"]}


def test_grounding_needs_citations_a_refusal_and_enough_answers(submission):
    def change(rows):
        rows[3]["citations"] = []
        return rows[:5]
    rewrite_jsonl(submission / "answers.jsonl", change)
    assert failed(submission)["grounding"] == ["no out-of-scope question with refused: true", "q4: no citation"]
    rewrite_jsonl(submission / "answers.jsonl", lambda rows: rows[:2])
    assert "2 answers, at least 5 required" in failed(submission)["grounding"]


def test_a_write_without_approval_fails_the_gate(submission):
    def change(rows):
        rows[2]["approval"] = None
        return rows
    rewrite_jsonl(submission / "tool_log.jsonl", change)
    assert failed(submission) == {"agent and approval gate": [
        "no approved and executed write tool call", "step 3 apply_fee: executed without approval"]}


def test_a_rejected_write_must_not_run_and_an_approval_names_a_person(submission):
    def change(rows):
        rows[3]["executed"] = True
        rows[2]["approval"]["by"] = " "
        return rows
    rewrite_jsonl(submission / "tool_log.jsonl", change)
    assert failed(submission)["agent and approval gate"] == [
        "step 3 apply_fee: approval does not say who decided", "step 4 issue_refund: executed without approval"]


def test_the_log_needs_a_read_an_approved_write_and_a_rejected_write(submission):
    rewrite_jsonl(submission / "tool_log.jsonl", lambda rows: rows[2:3])
    assert failed(submission)["agent and approval gate"] == ["no executed read-only tool call", "no rejected write tool call"]


def test_evaluation_below_threshold_or_without_analysis_fails(submission):
    path = submission / "evaluation.json"
    report = json.loads(path.read_text())
    report["metrics"]["groundedness"]["score"] = 3.1
    del report["metrics"]["relevance"]
    report["error_analysis"] = []
    report["dataset_size"] = 3
    path.write_text(json.dumps(report))
    assert failed(submission)["evaluation"] == [
        "dataset_size 3, at least 5 required",
        "metric groundedness: score 3.1 is below your threshold 4.0",
        "metric relevance is missing",
        "error_analysis is empty: describe at least one weak or failed row",
    ]


def test_modality_needs_a_known_kind_an_input_inside_the_folder_and_an_output(submission):
    path = submission / "modality.json"
    path.write_text(json.dumps({"modality": "smell", "input_file": "../../outside.txt", "output": "", "used_by": "nobody"}))
    assert failed(submission)["modality"] == [
        "modality must be one of vision, text, speech, document",
        "input_file must be a file inside the submission folder",
        "output is empty",
        'used_by must be "answer" or "tool"',
    ]


def test_unreadable_json_is_reported_not_raised(submission):
    (submission / "evaluation.json").write_text("{not json")
    assert failed(submission)["evaluation"][0].startswith("evaluation.json cannot be read")
