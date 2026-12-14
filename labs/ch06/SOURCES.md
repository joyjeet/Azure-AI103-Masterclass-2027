# Chapter 6 sources (all fetched 2026-12-14)

Naming note: the Azure AI Search documentation is now titled "Foundry IQ (Azure AI Search)". The exam outline says
"semantic search, hybrid search, and vector search" and does not name the service.

| Official URL | Page date (ms.date) | What was taken from it |
|---|---|---|
| https://learn.microsoft.com/en-us/azure/search/retrieval-augmented-generation-overview | 2026-12-11 | Classic RAG versus agentic retrieval; when to use each; content preparation; hybrid plus semantic ranking for relevance |
| https://learn.microsoft.com/en-us/azure/foundry/concepts/retrieval-augmented-generation | 2026-08-21 | Retrieve, augment, generate; what an index is for; RAG versus fine-tuning; treat retrieved content as untrusted; cost and latency |
| https://github.com/Azure-Samples/azure-search-classic-rag (quickstarts/python/Quickstart-rag.ipynb) | last commit 2025-12-12 | The grounded prompt pattern and the search-then-chat code shape used in `04_rag_answer.py` |
| https://learn.microsoft.com/en-us/azure/search/search-get-started-vector?pivots=python | 2026-07-21 | Index schema classes, `vector_search_dimensions`, `VectorizedQuery`, hybrid and semantic hybrid queries, `upload_documents`, roles |
| https://github.com/Azure-Samples/azure-search-python-samples (Quickstart-Vector-Search notebook) | last commit 2026-09-14 | `VectorSearch`, `HnswAlgorithmConfiguration`, `VectorSearchProfile`, `SemanticConfiguration`, `create_or_update_index` |
| https://learn.microsoft.com/en-us/azure/search/vector-search-how-to-create-index | 2026-11-09 | Vector field rules: `dimensions`, `vectorSearchProfile`, searchable true; not filterable, facetable or sortable |
| https://learn.microsoft.com/en-us/azure/search/hybrid-search-ranking | 2026-11-09 | RRF formula `1/(rank + k)`, k separate from nearest-neighbour k, score ranges, `@search.rerankerScore` reported separately |
| https://learn.microsoft.com/en-us/azure/search/hybrid-search-how-to-query | 2026-12-11 | Python hybrid query; `top` versus `k`; `maxTextRecallSize` is preview (not taught as stable) |
| https://learn.microsoft.com/en-us/azure/search/semantic-search-overview | 2026-08-05 | Semantic ranker reranks the top 50, uses text only, returns captions and answers |
| https://learn.microsoft.com/en-us/azure/search/semantic-how-to-configure | 2026-11-09 | Semantic configuration: title, content and keywords fields; can be added without a rebuild |
| https://learn.microsoft.com/en-us/azure/search/semantic-how-to-query-request | 2026-11-09 | `queryType=semantic` needs a semantic configuration; empty or `*` search gives no semantic ranking |
| https://learn.microsoft.com/en-us/azure/search/search-get-started-semantic?pivots=python | 2026-07-14 | Python result key `@search.reranker_score`, `query_caption`, `query_answer`, `get_answers()` |
| https://learn.microsoft.com/en-us/azure/search/vector-search-integrated-vectorization | 2026-11-23 | Integrated vectorization: indexer + skillset (chunking, embedding skill) + vectorizer at query time; vectorizer must match the model |
| https://learn.microsoft.com/en-us/azure/search/search-how-to-integrated-vectorization | 2026-11-25 | REST bodies for data source, Text Split, Azure OpenAI Embedding skill, indexer; token scope `https://search.azure.com/.default`; `kind: text` vector query |
| https://learn.microsoft.com/en-us/azure/search/search-indexer-overview | 2026-11-09 | Indexer stages (document cracking, field mappings, skillset execution), supported sources, change detection, push model alternative |
| https://learn.microsoft.com/en-us/azure/search/search-howto-create-indexers | 2026-11-24 | An indexer runs immediately when created unless `disabled` is true |
| https://learn.microsoft.com/en-us/azure/search/cognitive-search-concept-intro | 2026-06-08 | AI enrichment: built-in skills, custom skills, enriched document, output field mappings, knowledge store |
| https://learn.microsoft.com/en-us/azure/search/cognitive-search-predefined-skills | 2026-11-23 | Skill categories (built-in, custom, utility) and the list of skills |
| https://learn.microsoft.com/en-us/azure/search/cognitive-search-skill-ocr | 2026-11-18 | OCR skill: input `/document/normalized_images/*`, outputs `text` and `layoutText`, Text Merge sample, move to Document Intelligence Read, 20 documents per indexer per day without an attached resource |
| https://learn.microsoft.com/en-us/azure/search/cognitive-search-concept-image-scenarios | 2026-02-27 | `imageAction` (`generateNormalizedImages`), `parsingMode` default, extra charge for image extraction |
| https://learn.microsoft.com/en-us/azure/search/cognitive-search-skill-textsplit | 2026-01-07 | `textSplitMode`, `maximumPageLength` (300 to 50000, default 5000), `pageOverlapLength`, output `textItems`, not billable |
| https://learn.microsoft.com/en-us/azure/search/cognitive-search-skill-document-intelligence-layout | 2026-08-08 | Document Layout skill: Markdown output, header depth, `oneToMany`, limits |
| https://learn.microsoft.com/en-us/azure/search/multimodal-search-overview | 2026-11-23 | Multimodal pipeline; Document Extraction versus Content Understanding skill; Layout skill "remains supported for existing pipelines", Content Understanding skill for new skillsets; GenAI Prompt skill verbalizes images |
| https://learn.microsoft.com/en-us/azure/search/cognitive-search-custom-skill-web-api | 2026-11-25 | Custom Web API skill request and response contract (`values`, `recordId`, `data`, `errors`, `warnings`), retries, https only, timeout default 30 seconds |
| https://learn.microsoft.com/en-us/azure/search/search-how-to-define-index-projections | 2026-11-09 | One-to-many indexing, `parentKeyFieldName`, `projectionMode` `skipIndexingParentDocuments`, key field with keyword analyzer |
| https://learn.microsoft.com/en-us/azure/search/search-howto-managed-identities-storage | 2026-11-09 | `ResourceId=...;` connection string and Storage Blob Data Reader for a keyless blob data source |
| https://learn.microsoft.com/en-us/azure/search/search-howto-monitor-indexers | 2026-11-06 | Get Indexer Status response fields used at the end of `05_ocr_indexer_pipeline.py` |
| https://learn.microsoft.com/en-us/azure/search/agentic-retrieval-overview | 2026-11-23 | Knowledge base, knowledge source, retrieve action, query planning, parallel subqueries, added latency |
| https://learn.microsoft.com/en-us/azure/ai-services/content-understanding/overview | 2026-10-29 | Content Understanding ingests documents, images, audio and video for search and RAG |
| https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/embeddings | 2026-07-22 | Keyless `embeddings.create` with the OpenAI client, v1 endpoint, scope `https://ai.azure.com/.default` |
| https://learn.microsoft.com/en-us/azure/foundry/how-to/develop/sdk-overview | 2026-10-06 | "The project endpoint used by the Foundry SDK doesn't currently route embedding requests" |
| https://learn.microsoft.com/en-us/azure/foundry/quickstarts/get-started-code | 2026-12-02 | `AIProjectClient`, `get_openai_client()`, `responses.create` |
| https://learn.microsoft.com/en-us/python/api/azure-search-documents/azure.search.documents.indexes.searchindexerclient | reference, updated 2026-12-09 | `delete_indexer`, `delete_skillset`, `delete_data_source_connection` used in `06_cleanup.py` |

Not verified, so not taught as fact: preview parameters (`maxTextRecallSize`, `countAndFacetMode`, `strictPostFilter`),
exact regional availability, prices and the free allowance of semantic ranker.
