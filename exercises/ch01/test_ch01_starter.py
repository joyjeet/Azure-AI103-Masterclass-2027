"""The same checks as the solution, run against your starter file. They fail until you finish the exercise."""
import starter_ch01_chooser as MODULE

import re

import pytest

from trailhead_ai.ch01_service_chooser import TABLE, Option, known_signals, validate_needs

choose = MODULE.choose
explain = MODULE.explain


def ids(options):
    return [option.id for option in options]


# --- the table itself -------------------------------------------------------------------

def test_table_rows_are_unique_and_sourced():
    assert len({option.id for option in TABLE}) == len(TABLE) == 15
    for option in TABLE:
        assert option.signals, option.id
        assert option.boundary.endswith("."), option.id
        assert option.source.startswith("https://learn.microsoft.com/en-us/azure/"), option.id
        for signal in option.signals:
            assert re.fullmatch(r"[a-z][a-z_]*", signal), signal


def test_validate_needs_rejects_empty_and_unknown():
    with pytest.raises(ValueError, match="empty"):
        validate_needs(set())
    with pytest.raises(ValueError, match="unknown needs: blockchain, quantum"):
        validate_needs({"agent", "quantum", "blockchain"})
    assert validate_needs({"agent"}) == frozenset({"agent"})
    assert "citations" in known_signals()


# --- choose() ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "needs, first",
    [
        ({"prompt_only", "no_tools"}, "model_call"),
        ({"ground_on_org_content", "citations"}, "foundry_iq"),
        ({"few_uploaded_files"}, "file_search"),
        ({"remember_user", "across_sessions"}, "memory"),
        ({"govern_tools_centrally", "share_tools"}, "toolbox"),
        ({"multi_agent", "multi_stage"}, "workflows"),
        ({"documents_to_fields", "markdown_for_rag"}, "content_understanding"),
        ({"speech_to_text"}, "speech"),
        ({"translate_text"}, "translator"),
        ({"mixed_difficulty_prompts"}, "model_router"),
        ({"quality_gap_after_prompting_and_retrieval"}, "fine_tuning"),
        ({"similarity_search", "multilingual_match"}, "vector_search"),
        ({"exact_terms_and_meaning", "single_query_retrieval"}, "hybrid_semantic"),
    ],
)
def test_best_match_per_scenario(needs, first):
    assert choose(needs)[0].id == first


def test_agent_needs_rank_prompt_agent_before_hosted_agent():
    # The assistant needs tools and nobody wants to run a container: 3 matches against 1.
    assert ids(choose({"agent", "tools", "no_runtime_to_manage"})) == ["prompt_agent", "hosted_agent"]


def test_custom_code_ranks_hosted_agent_first():
    assert ids(choose({"agent", "custom_code"})) == ["hosted_agent", "prompt_agent"]


def test_equal_scores_keep_table_order():
    # "agent" alone matches both agent rows once; prompt_agent comes first in the table.
    assert ids(choose({"agent"})) == ["prompt_agent", "hosted_agent"]
    assert ids(choose({"few_uploaded_files", "remember_user", "citations"})) == ["foundry_iq", "file_search", "memory"]


def test_zero_score_rows_are_dropped_and_top_limits_the_list():
    result = choose({"speech_to_text", "translate_text", "citations", "agent"}, top=2)
    assert ids(result) == ["prompt_agent", "hosted_agent"]
    assert all(isinstance(option, Option) for option in result)
    assert len(choose({"translate_text"}, top=5)) == 1


def test_choose_validates_input():
    with pytest.raises(ValueError):
        choose(set())
    with pytest.raises(ValueError, match="unknown needs: teleport"):
        choose({"agent", "teleport"})
    with pytest.raises(ValueError, match="top"):
        choose({"agent"}, top=0)


def test_choose_accepts_a_custom_table():
    small = (
        Option("a", "Service A", frozenset({"x"}), "Boundary A.", "https://learn.microsoft.com/en-us/azure/a"),
        Option("b", "Service B", frozenset({"x", "y"}), "Boundary B.", "https://learn.microsoft.com/en-us/azure/b"),
    )
    assert ids(choose({"x", "y"}, table=small)) == ["b", "a"]
    with pytest.raises(ValueError, match="unknown needs: agent"):
        choose({"agent"}, table=small)


# --- explain() --------------------------------------------------------------------------

def test_explain_lines():
    text = explain({"ground_on_org_content", "citations", "few_uploaded_files"}, top=2)
    assert text.split("\n") == [
        "1. Foundry IQ knowledge base (Azure AI Search, agentic retrieval) | matched: citations, ground_on_org_content"
        " | boundary: If you only need a few uploaded files, file search is lighter weight.",
        "2. File search tool | matched: few_uploaded_files"
        " | boundary: To ground on curated organizational content, use a Foundry IQ knowledge base.",
    ]


def test_explain_validates_input():
    with pytest.raises(ValueError):
        explain(set())
