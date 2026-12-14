# Chapter 12 sources (all read on 2026-12-14; "page date" is the page's `updated_at` value)

| URL | Page date | What was taken from it |
|---|---|---|
| https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/structured-outputs | 2026-08-24 | Structured outputs versus JSON mode; `response_format` and `text.format`; `responses.parse(..., text_format=Model)` and `output_parsed`; schema limits (all fields required, `additionalProperties: false`, union with null, unsupported keywords, 100 properties, five levels, root not `anyOf`); `strict: true` for function calling; no parallel tool calls |
| https://learn.microsoft.com/en-us/azure/foundry/how-to/develop/sdk-overview | 2026-10-19 | `AIProjectClient(endpoint, credential=DefaultAzureCredential())` and `get_openai_client()`; the OpenAI-compatible client targets the Responses API |
| https://learn.microsoft.com/en-us/azure/ai-services/language-service/overview | 2026-11-23 | Feature list; split into core capabilities and legacy capabilities; Azure Language MCP server |
| https://learn.microsoft.com/en-us/azure/ai-services/language-service/named-entity-recognition/quickstart | 2026-11-24 | `recognize_entities` and the entity fields |
| https://learn.microsoft.com/en-us/azure/ai-services/language-service/personally-identifiable-information/quickstart | 2026-11-24 | `recognize_pii_entities`, `redacted_text`, entity `offset` and `length` |
| https://learn.microsoft.com/en-us/azure/ai-services/language-service/personally-identifiable-information/overview | 2026-11-24 | PII detection is a core capability; text, conversation and document PII |
| https://learn.microsoft.com/en-us/azure/ai-services/language-service/sentiment-opinion-mining/quickstart | 2026-11-24 | `analyze_sentiment(documents, show_opinion_mining=True)`, targets and assessments |
| https://learn.microsoft.com/en-us/azure/ai-services/language-service/sentiment-opinion-mining/overview | 2026-11-24 | Labels and confidence scores; retirement notice (31 March 2029) |
| https://learn.microsoft.com/en-us/azure/ai-services/language-service/summarization/overview | 2026-11-24 | Extractive and abstractive summarization; retirement notice (31 March 2029) |
| https://learn.microsoft.com/en-us/azure/ai-services/language-service/key-phrase-extraction/overview | 2026-11-24 | Retirement notice (31 March 2029) |
| https://learn.microsoft.com/en-us/azure/ai-services/language-service/custom-named-entity-recognition/overview | 2026-11-24 | Custom NER as a core capability for domain entities |
| https://github.com/Azure/azure-sdk-for-python/blob/main/sdk/textanalytics/azure-ai-textanalytics/README.md | repository main branch | `TextAnalyticsClient(endpoint, credential=DefaultAzureCredential())` |
| https://learn.microsoft.com/en-us/azure/ai-services/content-safety/overview | 2026-11-30 | Feature table (Analyze text, Prompt Shields, protected material, task adherence); guardrails in Foundry versus the standalone APIs |
| https://learn.microsoft.com/en-us/azure/ai-services/content-safety/quickstart-text | 2026-11-30 | `ContentSafetyClient.analyze_text`, `AnalyzeTextOptions`, `categories_analysis`, severity levels 0, 2, 4, 6 |
| https://github.com/Azure/azure-sdk-for-python/blob/main/sdk/contentsafety/azure-ai-contentsafety/README.md | repository main branch | `ContentSafetyClient(endpoint, DefaultAzureCredential())`; Cognitive Services User role |
| https://learn.microsoft.com/en-us/azure/ai-services/content-safety/concepts/jailbreak-detection | 2026-11-24 | User prompt attacks and document attacks; do not send the system prompt; the API does not block by itself |
| https://learn.microsoft.com/en-us/azure/foundry/guardrails/guardrails-overview | 2026-12-12 | Guardrail controls and the four intervention points |
| https://learn.microsoft.com/en-us/azure/ai-services/translator/text-translation/overview | 2026-12-07 | NMT or LLM model choice, tone and gender controls, adaptive custom translation, billing by characters or tokens, routing advice |
| https://learn.microsoft.com/en-us/azure/ai-services/translator/text-translation/2026-06-06/translate-api | 2026-11-24 | Request and response shape; `targets.deploymentName` (`general` = NMT), `tone`, `referenceTextPairs`, `adaptiveDatasetId`, `allowFallback`; source language autodetection; no LLM translation with a private endpoint |
| https://learn.microsoft.com/en-us/azure/ai-services/translator/text-translation/2026-06-06/rest-api-guide | 2026-11-24 | Minimal request and response example; LLM translation needs a Foundry resource |
| https://learn.microsoft.com/en-us/azure/ai-services/translator/how-to/microsoft-entra-id-auth | 2026-11-24 | Token scope `https://cognitiveservices.azure.com/.default`, custom domain endpoint, Cognitive Services User role |
| https://learn.microsoft.com/en-us/azure/foundry/fine-tuning/overview | 2026-11-17 | When training helps; it does not replace retrieval or safety controls; held-out evaluation |
| https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/ai-103 | 2026-11-30 | Wording of objectives D4.1 to D4.4 |

Not confirmed, and therefore not taught as fact: whether `tone` is rejected or ignored on an NMT target (the helper
refuses it locally as a design choice); how the service counts "levels of nesting" in a schema.
