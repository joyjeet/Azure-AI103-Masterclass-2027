"""Chapter 1 offline helper: a "choose the service" table for Microsoft Foundry.

Runs without Azure. The table was written for this course from the public documentation
(each row names its source page; checked 2026-12-14). It is a study aid for exam objectives
D1.1 to D1.4, not an official decision tree. The "boundary" text of a row is the documented
point where another option fits better.

The exercise for chapter 1 (exercises/ch01) asks you to write the ranking function that
reads this table. A checked solution is in solutions/ch01.
"""
from __future__ import annotations

from dataclasses import dataclass

LEARN = "https://learn.microsoft.com/en-us/azure"
CAPABILITY_MAP = f"{LEARN}/foundry/concepts/capabilities"


@dataclass(frozen=True)
class Option:
    """One row of the table: a Foundry service or capability and the needs that point to it."""

    id: str
    service: str
    signals: frozenset[str]
    boundary: str
    source: str


def _row(id: str, service: str, signals: tuple[str, ...], boundary: str, source: str) -> Option:
    return Option(id, service, frozenset(signals), boundary, source)


TABLE: tuple[Option, ...] = (
    _row("model_call", "Foundry Models through the Responses API (one model call)",
         ("prompt_only", "no_tools"),
         "Add an agent later only if you need tools or orchestration.",
         CAPABILITY_MAP),
    _row("prompt_agent", "Prompt agent (Foundry Agent Service)",
         ("agent", "tools", "no_runtime_to_manage"),
         "If you need custom code or a container, use hosted agents instead.",
         CAPABILITY_MAP),
    _row("hosted_agent", "Hosted agent (Foundry Agent Service)",
         ("agent", "custom_code", "own_framework"),
         "If instructions and tools are enough, prompt agents are simpler.",
         CAPABILITY_MAP),
    _row("workflows", "Workflows (Foundry Agent Service)",
         ("multi_agent", "multi_stage"),
         "If a single agent with tools can finish the job, stay simpler.",
         CAPABILITY_MAP),
    _row("foundry_iq", "Foundry IQ knowledge base (Azure AI Search, agentic retrieval)",
         ("ground_on_org_content", "multi_source", "citations", "permission_aware"),
         "If you only need a few uploaded files, file search is lighter weight.",
         f"{LEARN}/foundry/agents/concepts/what-is-foundry-iq"),
    _row("file_search", "File search tool",
         ("few_uploaded_files", "user_documents"),
         "To ground on curated organizational content, use a Foundry IQ knowledge base.",
         f"{LEARN}/foundry/agents/concepts/what-is-memory"),
    _row("memory", "Memory (preview, Foundry Agent Service)",
         ("remember_user", "across_sessions"),
         "If each request stands alone, skip it.",
         f"{LEARN}/foundry/agents/concepts/what-is-memory"),
    _row("toolbox", "Toolbox (one MCP-compatible endpoint for tools)",
         ("give_agent_actions", "govern_tools_centrally", "share_tools"),
         "If the agent only needs your own data, start with Foundry IQ (Azure AI Search).",
         f"{LEARN}/foundry/agents/concepts/toolbox-overview"),
    _row("hybrid_semantic", "Hybrid search with semantic ranking (classic RAG on Azure AI Search)",
         ("single_query_retrieval", "exact_terms_and_meaning", "control_the_index"),
         "For questions with several asks, agentic retrieval plans subqueries, with added latency.",
         f"{LEARN}/search/retrieval-augmented-generation-overview"),
    _row("vector_search", "Vector search (Azure AI Search)",
         ("similarity_search", "multilingual_match", "image_and_text_search"),
         "Product codes, jargon, dates and names often match better by keyword; hybrid runs both.",
         f"{LEARN}/search/vector-search-overview"),
    _row("content_understanding", "Azure Content Understanding in Foundry Tools",
         ("documents_to_fields", "multimodal_ingestion", "markdown_for_rag"),
         "It prepares content. Retrieval over the result is a search or knowledge-base task.",
         f"{LEARN}/ai-services/content-understanding/overview"),
    _row("speech", "Azure Speech in Foundry Tools",
         ("speech_to_text", "text_to_speech"),
         "A prebuilt service with its own SDK and endpoint, not a model deployment.",
         f"{LEARN}/ai-services/what-are-ai-services"),
    _row("translator", "Azure Translator in Foundry Tools",
         ("translate_text",),
         "A prebuilt service with its own SDK and endpoint, not a model deployment.",
         f"{LEARN}/ai-services/what-are-ai-services"),
    _row("model_router", "Model router (one deployment that picks a model per prompt)",
         ("mixed_difficulty_prompts", "lower_cost_same_quality"),
         "Routing modes (Balanced, Quality, Cost) shift the trade-off; the response names the model used.",
         f"{LEARN}/foundry/openai/concepts/model-router"),
    _row("fine_tuning", "Fine-tuning a model on your own data",
         ("quality_gap_after_prompting_and_retrieval",),
         "If the gap is missing context, use retrieval instead.",
         CAPABILITY_MAP),
)


def known_signals(table: tuple[Option, ...] = TABLE) -> frozenset[str]:
    """Every need the table understands."""
    return frozenset(s for option in table for s in option.signals)


def validate_needs(needs: set[str] | frozenset[str], table: tuple[Option, ...] = TABLE) -> frozenset[str]:
    """Return the needs as a frozenset, or raise ValueError for an empty or unknown set."""
    wanted = frozenset(needs)
    if not wanted:
        raise ValueError("needs is empty: name at least one need")
    unknown = sorted(wanted - known_signals(table))
    if unknown:
        raise ValueError("unknown needs: " + ", ".join(unknown))
    return wanted
