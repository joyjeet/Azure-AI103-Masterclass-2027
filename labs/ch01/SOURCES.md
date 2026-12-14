# Chapter 1 sources (all fetched 2026-12-14; the date is each page's own `updated_at` value)

| Official page | Page date | What chapter 1 takes from it |
|---|---|---|
| https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/ai-103 | 2026-11-30 | Skills measured as of April 16, 2026; five domains and weights; audience profile (Python experience); passing score 700; "most questions cover GA features, preview features may appear if commonly used" |
| https://learn.microsoft.com/en-us/credentials/certifications/azure-ai-apps-and-agents-developer-associate/ | 2026-12-02 | Certification name (Azure AI Apps and Agents Developer Associate); 100 minutes; proctored; may contain interactive components |
| https://learn.microsoft.com/en-us/azure/foundry/what-is-foundry | 2026-12-12 | What Foundry is; prompt agent versus hosted agent; the "Evolution of Foundry" table (brand names, Foundry Tools, Responses API, Foundry resource with projects, `azure-ai-projects` 2.x) |
| https://learn.microsoft.com/en-us/azure/foundry/concepts/capabilities | 2026-11-17 | The product and capability map: "when to use it" and the boundary sentence for each capability (source of most rows in `ch01_service_chooser.py`) |
| https://learn.microsoft.com/en-us/azure/foundry/concepts/foundry-models-overview | 2026-11-24 | Model catalog categories (foundation, reasoning, small language, multimodal, domain-specific, industry); models sold by Azure versus partner and community models; catalog filters; model card tabs; leaderboard and Compare models |
| https://learn.microsoft.com/en-us/azure/foundry/openai/concepts/model-router | 2026-12-03 | Model router: one deployment that routes simple prompts to small, fast models and demanding prompts to frontier models; routing modes Balanced, Quality, Cost |
| https://learn.microsoft.com/en-us/azure/ai-services/what-are-ai-services | 2026-11-24 | Foundry Tools (formerly Azure AI services): the list of services; prebuilt APIs with their own SDKs |
| https://learn.microsoft.com/en-us/azure/ai-services/content-understanding/overview | 2026-12-04 | Content Understanding: a Foundry Tool for documents, images, audio and video; Markdown or schema-aligned JSON output with confidence scores and grounding |
| https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/what-is-foundry-iq | 2026-11-17 | "Azure AI Search is now Foundry IQ"; knowledge base, knowledge sources, agentic retrieval; permission-aware answers with citations |
| https://learn.microsoft.com/en-us/azure/search/retrieval-augmented-generation-overview | 2026-12-11 | Agentic retrieval versus the classic RAG pattern (hybrid search plus semantic ranking); latency trade-off |
| https://learn.microsoft.com/en-us/azure/search/agentic-retrieval-overview | 2026-11-24 | Query planning, parallel subqueries, semantic reranking, added latency |
| https://learn.microsoft.com/en-us/azure/search/vector-search-overview | 2026-11-17 | What vector search matches; integrated vectorization versus pushing prevectorized content |
| https://learn.microsoft.com/en-us/azure/search/hybrid-search-overview | 2026-11-17 | Hybrid query = `search` + `vectorQueries` in one request, run in parallel, merged with Reciprocal Rank Fusion; keyword search is better for product codes, jargon, dates and names |
| https://learn.microsoft.com/en-us/azure/search/semantic-search-overview | 2026-11-17 | Semantic ranker: secondary (L2) ranking over BM25 or RRF results; captions and answers |
| https://learn.microsoft.com/en-us/azure/search/search-what-is-azure-search | 2026-11-17 | Push method versus pull method (indexers); "LLMs and agents don't require vectors" |
| https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/what-is-memory | 2026-11-30 | Memory (preview): long-term memory across sessions; three memory types; the guidance "memory versus Foundry IQ knowledge base versus file search" |
| https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview | 2026-12-09 | Toolbox: tools defined once behind one MCP-compatible endpoint; central authentication, governance, versioning |
| https://learn.microsoft.com/en-us/azure/foundry/agents/overview | 2026-12-08 | Agent types (prompt, voice-based prompt, hosted); built-in tools (web search, file search, code interpreter, memory) and custom tools (functions, OpenAPI, MCP) |
| https://learn.microsoft.com/en-us/azure/foundry/quickstarts/get-started-code | 2026-12-02 | The model call used in `labs/ch01/compare_models.py` |
| https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/reasoning | 2026-12-03 | The documented `usage` object (`input_tokens`, `output_tokens`, `total_tokens`) printed by the lab |

Not taken from any page: prices, quotas, model names and version numbers are not taught as facts and are not asked about.
