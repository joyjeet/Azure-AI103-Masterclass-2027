"""Offline acceptance checks for the Trailhead assistant capstone. Standard library only; no Azure calls.

Usage, from the repository root:
    python capstone/acceptance_checks.py capstone/submission

The checks read the four evidence files that capstone/README.md asks for. They verify the form of the evidence and
what can be verified offline (quotes exist in the sources, approvals precede writes, thresholds are met). They cannot
verify that your Azure resources exist or that a recorded response came from a model; the rubric covers that by review.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SOURCES = REPO / "data"
WRITE_TOOLS = ("apply_fee", "create_booking", "issue_refund")      # consequential: need a person's approval
MODALITIES = ("vision", "text", "speech", "document")
MIN_ANSWERS = 5
MIN_EVAL_ROWS = 5
REQUIRED_METRICS = ("groundedness", "relevance")


def _squash(text):
    return " ".join(text.split()).lower()


def _jsonl(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def _source_text(name):
    for folder in (SOURCES / "docs", SOURCES):
        path = folder / name
        if path.is_file() and path.resolve().is_relative_to(SOURCES.resolve()):
            return path.read_text(encoding="utf-8")
    return None


def check_grounding(submission):
    """Every answer cites a source file of the course data with a quote that occurs in it; one question is refused."""
    problems = []
    answers = _jsonl(submission / "answers.jsonl")
    if len(answers) < MIN_ANSWERS:
        problems.append(f"{len(answers)} answers, at least {MIN_ANSWERS} required")
    refused = [a for a in answers if a.get("refused")]
    if not refused:
        problems.append("no out-of-scope question with refused: true")
    for answer in answers:
        label = answer.get("id", "?")
        citations = answer.get("citations") or []
        if answer.get("refused"):
            if citations:
                problems.append(f"{label}: a refused answer must not cite sources")
            continue
        if not str(answer.get("answer", "")).strip():
            problems.append(f"{label}: empty answer")
        if not citations:
            problems.append(f"{label}: no citation")
        for cite in citations:
            text = _source_text(str(cite.get("source", "")))
            if text is None:
                problems.append(f"{label}: unknown source {cite.get('source')!r}")
            elif not cite.get("quote") or _squash(cite["quote"]) not in _squash(text):
                problems.append(f"{label}: quote not found in {cite['source']}")
    return problems


def check_agent(submission):
    """Read tools run freely; write tools run only after an approval; a rejected call is not executed."""
    problems = []
    log = _jsonl(submission / "tool_log.jsonl")
    reads = [e for e in log if e.get("tool") not in WRITE_TOOLS and e.get("executed")]
    writes = [e for e in log if e.get("tool") in WRITE_TOOLS]
    if not reads:
        problems.append("no executed read-only tool call")
    if not any(e.get("executed") and (e.get("approval") or {}).get("decision") == "approved" for e in writes):
        problems.append("no approved and executed write tool call")
    if not any((e.get("approval") or {}).get("decision") == "rejected" for e in writes):
        problems.append("no rejected write tool call")
    for event in writes:
        label = f"step {event.get('step', '?')} {event.get('tool')}"
        approval = event.get("approval") or {}
        if event.get("executed") and approval.get("decision") != "approved":
            problems.append(f"{label}: executed without approval")
        if approval and not str(approval.get("by", "")).strip():
            problems.append(f"{label}: approval does not say who decided")
    return problems


def check_evaluation(submission):
    """Groundedness and relevance are measured on at least five rows, meet their thresholds, and failures are analysed."""
    problems = []
    report = json.loads((submission / "evaluation.json").read_text(encoding="utf-8"))
    if report.get("dataset_size", 0) < MIN_EVAL_ROWS:
        problems.append(f"dataset_size {report.get('dataset_size', 0)}, at least {MIN_EVAL_ROWS} required")
    metrics = report.get("metrics") or {}
    for name in REQUIRED_METRICS:
        metric = metrics.get(name)
        if not metric:
            problems.append(f"metric {name} is missing")
            continue
        score, threshold = metric.get("score"), metric.get("threshold")
        if not isinstance(score, (int, float)) or not isinstance(threshold, (int, float)):
            problems.append(f"metric {name}: score and threshold must be numbers")
        elif score < threshold:
            problems.append(f"metric {name}: score {score} is below your threshold {threshold}")
    analysis = report.get("error_analysis")
    if not isinstance(analysis, list) or not analysis:
        problems.append("error_analysis is empty: describe at least one weak or failed row")
    else:
        for row in analysis:
            if not row.get("row") or not str(row.get("finding", "")).strip() or not str(row.get("action", "")).strip():
                problems.append("error_analysis: each entry needs row, finding and action")
                break
    return problems


def check_modality(submission):
    """One modality (vision, text, speech or document) with an input file in the submission and a recorded output."""
    problems = []
    record = json.loads((submission / "modality.json").read_text(encoding="utf-8"))
    if record.get("modality") not in MODALITIES:
        problems.append("modality must be one of " + ", ".join(MODALITIES))
    input_file = str(record.get("input_file", ""))
    path = (submission / input_file).resolve()
    if not input_file or not path.is_file() or not path.is_relative_to(submission.resolve()):
        problems.append("input_file must be a file inside the submission folder")
    if not str(record.get("output", "")).strip():
        problems.append("output is empty")
    if record.get("used_by") not in ("answer", "tool"):
        problems.append('used_by must be "answer" or "tool"')
    return problems


CHECKS = (
    ("grounding", "answers.jsonl", check_grounding),
    ("agent and approval gate", "tool_log.jsonl", check_agent),
    ("evaluation", "evaluation.json", check_evaluation),
    ("modality", "modality.json", check_modality),
)


def run_checks(submission):
    """Return `[(name, passed, problems)]` for the four checks."""
    submission = Path(submission)
    results = []
    for name, filename, check in CHECKS:
        if not (submission / filename).is_file():
            results.append((name, False, [f"{filename} is missing"]))
            continue
        try:
            problems = check(submission)
        except (ValueError, KeyError, TypeError, AttributeError) as error:
            problems = [f"{filename} cannot be read: {error}"]
        results.append((name, not problems, problems))
    return results


def main(argv):
    if len(argv) != 2:
        print("usage: python capstone/acceptance_checks.py <submission folder>")
        return 2
    results = run_checks(argv[1])
    for name, passed, problems in results:
        print(("PASS " if passed else "FAIL ") + name)
        for problem in problems:
            print("     - " + problem)
    passed = sum(1 for _, ok, _ in results if ok)
    print(f"{passed} of {len(results)} checks passed")
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
