# Chapter 7 sources (all fetched 2026-12-14)

| Official URL | Page date (ms.date) | What was taken from it |
|---|---|---|
| https://learn.microsoft.com/en-us/azure/foundry/concepts/observability | 2026-10-15 | Three capabilities (evaluation, monitoring, tracing); evaluators as scoring methods; lifecycle stages; continuous and scheduled evaluation; drift; alerts |
| https://learn.microsoft.com/en-us/azure/foundry/concepts/built-in-evaluators | 2026-09-09 | Evaluator families and one-line purposes (general purpose, textual similarity, RAG, risk and safety, agent) |
| https://learn.microsoft.com/en-us/azure/foundry/concepts/evaluation-evaluators/rag-evaluators | 2026-06-02 | Groundedness (precision) versus Response Completeness (recall); Retrieval and Document Retrieval as process evaluation; required inputs; 1 to 5 scale, default threshold 3, pass at or above; `testing_criteria` shape; `{{item.field}}` mapping |
| https://learn.microsoft.com/en-us/azure/foundry/concepts/evaluation-evaluators/general-purpose-evaluators | 2026-09-25 | Coherence and fluency measure writing quality independent of factual correctness |
| https://learn.microsoft.com/en-us/azure/foundry/concepts/evaluation-evaluators/textual-similarity-evaluators | 2026-09-25 | F1 definition (precision and recall over shared words); Similarity is judge-based; algorithmic metrics need no deployment |
| https://learn.microsoft.com/en-us/azure/foundry/concepts/evaluation-evaluators/risk-safety-evaluators | 2026-09-25 | Risk and safety evaluators, including Indirect Attack (XPIA) and Ungrounded Attributes |
| https://learn.microsoft.com/en-us/azure/foundry/concepts/evaluation-evaluators/custom-evaluators | 2026-11-11 | Built-in and custom evaluators can run in one evaluation |
| https://learn.microsoft.com/en-us/azure/foundry/how-to/develop/cloud-evaluation | 2026-10-30 | Client setup (`AIProjectClient`, `get_openai_client`), imports, Foundry User role, role rename note |
| https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation-datasets | 2026-08-26 | `DataSourceConfigCustom`, `TestingCriterionAzureAIEvaluator`, `evals.create`, `evals.runs.create`, inline `file_content` data |
| https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation-results | 2026-10-30 | Runs are asynchronous; polling loop; `output_items.list`; `report_url`; aggregate `result_counts` and `pass_rate` |
| https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/continuous-scheduled-evaluation | 2026-11-11 | Scheduled versus continuous evaluation; results on the agent's Monitor tab; judge model; project managed identity needs Foundry User |
| https://learn.microsoft.com/en-us/azure/foundry/observability/concepts/trace-agent-concept | 2026-08-28 | Traces, spans, attributes, semantic conventions, exporters; what tracing captures; Application Insights storage |
| https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/trace-agent-setup | 2026-07-31 | Server-side tracing after connecting Application Insights; portal path; roles to view traces |
| https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/trace-agent-client-side | 2026-09-03 | `AZURE_EXPERIMENTAL_ENABLE_GENAI_TRACING`, `AIProjectInstrumentor().instrument()`, console exporter, `configure_azure_monitor`, `project.telemetry.get_application_insights_connection_string()`, content recording variable and its warning, `@trace_function` |
| https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard | 2026-11-11 | Monitor tab: token usage, latency, run success rate, evaluation metrics, red teaming results; data lives in Application Insights |
| https://learn.microsoft.com/en-us/azure/foundry/foundry-models/how-to/monitor-models | 2026-09-08 | Azure Monitor metrics for model deployments are collected automatically; Metrics tab; metric families (requests, latency, usage); Monitoring Reader |
| https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/latency | 2026-05-14 | TTLT = TTFT + (TBT x tokens generated); check output tokens before calling a latency regression; lower `max_tokens` |
| https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/reasoning | 2026-12-03 | Reasoning tokens are billed as output and reported in `output_tokens_details.reasoning_tokens`; reasoning summary parameter; raw reasoning is not exposed |
| https://learn.microsoft.com/en-us/azure/foundry/openai/concepts/prompt-engineering | 2026-05-13 | Chain of thought prompting: step-by-step responses reduce inaccuracy and make the response easier to assess |
| https://learn.microsoft.com/en-us/azure/architecture/ai-ml/guide/ai-agent-design-patterns | 2026-02-12 | Maker-checker loops (also called evaluator-optimizer, critic or reflection loops): acceptance criteria, iteration cap, fallback such as escalation |
| https://learn.microsoft.com/en-us/azure/search/monitor-azure-cognitive-search | 2026-06-02 | Platform metrics are automatic; resource logs need a diagnostic setting; activity log is control plane |
| https://learn.microsoft.com/en-us/azure/search/search-monitor-queries | 2026-11-09 | Search latency, queries per second, throttled queries percentage; query strings need resource logging (`AzureDiagnostics`, `Query.Search`) |
| https://learn.microsoft.com/en-us/azure/search/monitor-azure-cognitive-search-data-reference | 2026-11-09 | Metric names, including documents processed count and skill execution count |
| https://learn.microsoft.com/en-us/azure/search/search-howto-monitor-indexers | 2026-11-06 | Indexer status meanings (overall `running` versus `lastResult.status`), `itemsProcessed`, `itemsFailed`, success with failed documents, token scope |
| https://learn.microsoft.com/en-us/python/api/azure-search-documents/azure.search.documents.indexes.searchindexclient | reference, updated 2026-12-04 | `get_index_statistics` |
| https://learn.microsoft.com/en-us/python/api/azure-search-documents/azure.search.documents.searchclient | reference, updated 2026-12-09 | `get_document_count` |

Conflict between two official pages: the evaluator reference pages name the judge parameter `deployment_name`
in `initialization_parameters`; the dataset how-to shows `{"model": ...}`. The lab follows the evaluator pages and
no question asks about it.

Not verified, so not taught as fact: evaluator regional availability, trace retention periods as a stable number,
prices, and a product feature named "explanation tooling" or a dedicated "drift" metric (the documentation speaks of
scheduled evaluation "to detect system drift").
