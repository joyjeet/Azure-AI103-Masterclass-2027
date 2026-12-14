"""Tests for the chapter 6 exercise. They fail on the unmodified starter by design."""
import pytest

import starter_ch06_rrf as work
from trailhead_ai.ch06_retrieval import load_corpus


def test_single_list_keeps_its_order():
    fused = work.rrf_fuse([["a", "b", "c"]])
    assert [doc for doc, _ in fused] == ["a", "b", "c"]
    assert fused[0][1] == pytest.approx(1 / 61)


def test_document_in_both_lists_wins():
    fused = work.rrf_fuse([["a", "b", "c"], ["c", "d"]])
    assert fused[0][0] == "c"
    assert fused[0][1] == pytest.approx(1 / 63 + 1 / 61)


def test_ties_are_broken_by_id():
    fused = work.rrf_fuse([["b"], ["a"]])
    assert [doc for doc, _ in fused] == ["a", "b"]


def test_k_changes_the_scores():
    fused = work.rrf_fuse([["a"]], k=1)
    assert fused == [("a", pytest.approx(0.5))]


def test_hybrid_finds_the_late_fee_rule():
    corpus = load_corpus()
    assert work.hybrid_search("overdue gear charge", corpus, top=1) == ["rental_policy-3"]


def test_hybrid_answers_when_no_keyword_matches():
    corpus = load_corpus()
    assert work.hybrid_search("Can I get my money back if I cancel?", corpus) == ["rental_policy-4"]
