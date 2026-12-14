# Chapter 14 sources (all read on 2026-12-14; "page date" is the page's `updated_at` value)

| URL | Page date | What was taken from it |
|---|---|---|
| https://learn.microsoft.com/en-us/azure/ai-services/content-understanding/overview | 2026-12-04 | What Content Understanding is; the statement that Document Intelligence and Content Understanding form one platform |
| https://learn.microsoft.com/en-us/azure/ai-services/content-understanding/document/overview | 2026-10-19 | Content extraction (text, handwriting, selection marks, barcodes, formulas), structure analysis (paragraphs, tables, sections), grounded field extraction, confidence |
| https://learn.microsoft.com/en-us/azure/ai-services/content-understanding/concepts/prebuilt-analyzers | 2026-10-30 | `prebuilt-read` (OCR without layout), `prebuilt-layout`, `prebuilt-documentSearch` (recommended for RAG ingestion), domain analyzers |
| https://learn.microsoft.com/en-us/azure/ai-services/content-understanding/concepts/analyzer-reference | 2026-10-19 | Analyzer definition: `analyzerId` characters, the four base analyzers, `config` options, `models` are model names, field types, methods generate/extract/classify, the extract requirement, items and properties, nesting guidance, descriptions as prompts |
| https://learn.microsoft.com/en-us/azure/ai-services/content-understanding/document/markdown | 2026-10-19 | Markdown representation: HTML tables, selection mark characters, LaTeX formulas, image syntax for figures, page comments |
| https://learn.microsoft.com/en-us/azure/ai-services/content-understanding/quickstart/use-rest-api | 2026-10-19 | Python client: `ContentUnderstandingClient`, `begin_analyze`, `AnalysisInput(url=...)`, `contents[0].markdown`, `fields.get(...)` with `.value`, `.confidence`, `.source`; the REST result shape; the sample invoice URL |
| https://learn.microsoft.com/en-us/azure/ai-services/content-understanding/tutorial/create-custom-analyzer | 2026-10-30 | `ContentFieldSchema`, `ContentFieldDefinition`, `ContentFieldType`, `GenerationMethod`, `ContentAnalyzerConfig`, `ContentAnalyzer`, `begin_create_analyzer`, `delete_analyzer`; the model names used in `models` |
| https://learn.microsoft.com/en-us/azure/ai-services/content-understanding/tutorial/build-rag-solution | 2026-11-17 | The RAG steps: analyzers, extraction, preprocessing, embedding and indexing, chunk retrieval |
| https://learn.microsoft.com/en-us/azure/ai-services/content-understanding/concepts/best-practices | 2026-11-17 | Confidence thresholds by field criticality (0.90, 0.80, 0.70); only document analyzers support confidence scores |
| https://learn.microsoft.com/en-us/azure/ai-services/content-understanding/choosing-right-ai-tool | 2026-12-04 | Content Understanding versus Document Intelligence versus a build-your-own pipeline; existing Document Intelligence workloads unchanged |
| https://github.com/Azure/azure-sdk-for-python/blob/main/sdk/contentunderstanding/azure-ai-contentunderstanding/README.md | read 2026-12-14 (main branch) | `DefaultAzureCredential` with the client, the Cognitive Services User role note, the one-time default model deployment set-up, `begin_analyze_binary(analyzer_id=, binary_input=)` |
| https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/ai-103 | 2026-11-30 | Skills measured as of April 16, 2026; passing score 700; domain weights; GA and preview note; exam sandbox; practice assessment; English version updated first; annual expiry and free renewal |
| https://learn.microsoft.com/en-us/credentials/certifications/azure-ai-apps-and-agents-developer-associate/ | 2026-12-02 | 100 minutes; proctored; may contain interactive components |

## Not confirmed, therefore not taught or asked
- The exact error the service returns for each mistake in the draft analyzer definition (the checker's messages are the course's own).
- Whether an `analyzerId` that starts with `prebuilt-` is rejected by the service; the checker treats it as an error to avoid a name clash.
- The exact format of the `source` string beyond "page and position", and how confidence is calibrated.
- The number and types of exam questions; neither official page states them.
- Outline versus product today: the current analyzer reference describes a preview "agentic" workflow for analyzers; this chapter does not teach it.
