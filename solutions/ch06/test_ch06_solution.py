"""Tests for the chapter 6 reference solution and for the offline helper module."""
import pytest

import ch06_rrf_solution as solution
from trailhead_ai import ch06_retrieval as helper


# --- Reciprocal Rank Fusion -------------------------------------------------------------

def test_single_list_keeps_its_order():
    fused = solution.rrf_fuse([["a", "b", "c"]])
    assert [doc for doc, _ in fused] == ["a", "b", "c"]
    assert fused[0][1] == pytest.approx(1 / 61)


def test_document_in_both_lists_wins():
    fused = solution.rrf_fuse([["a", "b", "c"], ["c", "d"]])
    assert fused[0][0] == "c"
    assert fused[0][1] == pytest.approx(1 / 63 + 1 / 61)


def test_ties_are_broken_by_id():
    assert [doc for doc, _ in solution.rrf_fuse([["b"], ["a"]])] == ["a", "b"]


def test_k_changes_the_scores():
    assert solution.rrf_fuse([["a"]], k=1) == [("a", pytest.approx(0.5))]


def test_score_is_bounded_by_number_of_lists():
    fused = solution.rrf_fuse([["a"], ["a"], ["a"]])
    assert fused[0][1] == pytest.approx(3 / 61)


def test_hybrid_finds_the_late_fee_rule():
    corpus = helper.load_corpus()
    assert helper.keyword_rank("overdue gear charge", corpus)[0] == "faq-1"
    assert solution.hybrid_search("overdue gear charge", corpus, top=1) == ["rental_policy-3"]


def test_hybrid_answers_when_no_keyword_matches():
    corpus = helper.load_corpus()
    question = "Can I get my money back if I cancel?"
    assert helper.keyword_rank(question, corpus) == []
    assert solution.hybrid_search(question, corpus) == ["rental_policy-4"]


# --- Chunking ---------------------------------------------------------------------------

def test_chunks_respect_the_maximum_and_overlap():
    text = (helper.DOCS / "rental_policy.md").read_text(encoding="utf-8")
    chunks = helper.chunk_text(text, max_len=300, overlap=50)
    assert len(chunks) == 4
    assert all(len(c) <= 300 for c in chunks)
    for previous, current in zip(chunks, chunks[1:]):
        assert current.startswith(previous[-50:])


def test_chunks_lose_no_text():
    text = (helper.DOCS / "rental_policy.md").read_text(encoding="utf-8")
    assert helper.join_chunks(helper.chunk_text(text, 300, 50), 50) == text


def test_short_text_is_one_chunk():
    assert helper.chunk_text("Tents must be returned dry.", max_len=300, overlap=50) == ["Tents must be returned dry."]


@pytest.mark.parametrize("max_len, overlap", [(0, 0), (100, 50), (100, -1)])
def test_invalid_chunk_settings_are_rejected(max_len, overlap):
    with pytest.raises(ValueError):
        helper.chunk_text("some text", max_len=max_len, overlap=overlap)


# --- Corpus, vectors, prompt, custom skill ---------------------------------------------------

def test_corpus_has_stable_ids():
    corpus = helper.load_corpus()
    assert len(corpus) == 19
    assert corpus[0].id == "damage_and_cleaning-1"
    late = next(c for c in corpus if c.id == "rental_policy-3")
    assert late.title == "Late returns" and "150 percent" in late.text


def test_cosine_similarity_basics():
    assert helper.cosine_similarity([1.0, 0.0], [1.0, 0.0]) == pytest.approx(1.0)
    assert helper.cosine_similarity([1.0, 0.0], [0.0, 1.0]) == pytest.approx(0.0)
    assert helper.cosine_similarity([0.0, 0.0], [1.0, 1.0]) == 0.0
    with pytest.raises(ValueError):
        helper.cosine_similarity([1.0], [1.0, 2.0])


def test_grounded_prompt_contains_sources_and_refuses_empty_grounding():
    corpus = helper.load_corpus()
    late = [c for c in corpus if c.id == "rental_policy-3"]
    prompt = helper.build_grounded_prompt("What is the late fee?", late)
    assert "[rental_policy-3] Late returns:" in prompt
    assert "Query: What is the late fee?" in prompt
    with pytest.raises(ValueError):
        helper.build_grounded_prompt("What is the late fee?", [])


def test_custom_skill_response_follows_the_contract():
    request = {"values": [
        {"recordId": "0", "data": {"text": "The Ember canister stove is for outdoor use."}},
        {"recordId": "1", "data": {}},
    ]}

    def find_products(data):
        return {"mentionsStove": "stove" in data["text"].lower()}

    response = helper.custom_skill_response(request, find_products)
    assert [v["recordId"] for v in response["values"]] == ["0", "1"]
    assert response["values"][0] == {"recordId": "0", "data": {"mentionsStove": True}, "errors": None, "warnings": None}
    assert response["values"][1]["data"] == {}
    assert response["values"][1]["errors"] == [{"message": "'text'"}]
