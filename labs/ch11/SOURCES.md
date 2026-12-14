# Chapter 11 sources (all fetched 2026-12-14)

| URL | Page date (`updated_at`) | What was taken from it |
|---|---|---|
| https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/gpt-with-vision | 2026-11-24 | Chat Completions with a content array (`text`, `image_url`), data URL for a local image, `detail` values, `max_tokens` warning, `finish_reason` values, image limits, troubleshooting |
| https://learn.microsoft.com/en-us/azure/foundry/openai/concepts/gpt-4-v-prompt-engineering | 2026-11-24 | Prompt guidance: context, task, output format, "based on only what is visible", request explanations |
| https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/dall-e | 2026-11-24 | Keyless `OpenAI` client pattern reused in `describe_image.py` |
| https://support.microsoft.com/en-us/office/everything-you-need-to-know-to-write-effective-alt-text-df98f884-ca3d-456c-807b-1a1fa82f5dc2 | not shown on the page | Alt text rules: content and purpose, a sentence or two, no "image of", do not repeat surrounding text, charts convey the insight |
| https://www.w3.org/WAI/tutorials/images/tips/ and https://www.w3.org/WAI/tutorials/images/complex/ | not shown on the page | Most important information first, concise alt text, two-part alternative (short plus long description) for complex images. W3C is not a vendor page; it is the body that publishes the accessibility guidelines the outline refers to |
| https://learn.microsoft.com/en-us/style-guide/accessibility/alternative-text | 2026-10-15 (updated_at, fetched 2026-12-14) | "Limit the length to 150 characters. If an image is complex, consider including a detailed description in the surrounding text or in linked content." Microsoft source for ch11 Q6 (answer A unchanged) |
| https://learn.microsoft.com/en-us/azure/ai-services/content-understanding/overview | 2026-12-04 | Analyzer components, field methods (extract for documents only), segmentation, guardrail inheritance |
| https://learn.microsoft.com/en-us/azure/ai-services/content-understanding/quickstart/use-rest-api | 2026-10-19 | Python SDK: `ContentUnderstandingClient`, `begin_analyze`, `AnalysisInput`, result `contents`, `fields`, video segment properties; REST result JSON for image and video |
| https://learn.microsoft.com/en-us/azure/ai-services/content-understanding/tutorial/create-custom-analyzer | 2026-10-30 | Custom image and video analyzer definitions (JSON and Python models), `begin_create_analyzer` |
| https://github.com/Azure/azure-sdk-for-python/tree/main/sdk/contentunderstanding/azure-ai-contentunderstanding/samples | repository main | `DefaultAzureCredential` with the client, `begin_analyze_binary(binary_input=...)`, `delete_analyzer` |
| https://learn.microsoft.com/en-us/azure/ai-services/content-understanding/concepts/prebuilt-analyzers | 2026-10-30 | Base analyzers, `prebuilt-imageSearch`, `prebuilt-videoSearch`, `prebuilt-read` |
| https://learn.microsoft.com/en-us/azure/ai-services/content-understanding/concepts/analyzer-reference | 2026-10-19 | `fieldSchema`, methods, `config` options per content type, `workflow` |
| https://learn.microsoft.com/en-us/azure/ai-services/content-understanding/video/overview | 2026-10-19 | Content extraction and field extraction stages, `enableSegment`, `contentCategories`, whole-video compliance use case, frame sampling limits |
| https://learn.microsoft.com/en-us/azure/ai-services/content-understanding/concepts/agentic-mode | 2026-10-19 | Pro mode existed only in a retired preview API; agentic mode replaces it; document analyzers only |
| https://learn.microsoft.com/en-us/azure/ai-services/content-understanding/whats-new | 2026-12-04 | May 2025 entry: `standard` and `pro` modes, pro limited to documents |
| https://learn.microsoft.com/en-us/azure/ai-services/content-understanding/concepts/guardrails | 2026-10-19 | `result.warnings`, `HarmfulContentDetected`, `HarmfulContentFiltered`, Succeeded with empty fields, human review |
| https://learn.microsoft.com/en-us/azure/ai-services/content-safety/quickstart-image | 2026-11-30 | `image:analyze` request and `categoriesAnalysis` response, severities 0, 2, 4, 6, Python SDK call |
| https://github.com/Azure/azure-sdk-for-python/tree/main/sdk/contentsafety/azure-ai-contentsafety | repository main | `ContentSafetyClient(endpoint, DefaultAzureCredential())`, Cognitive Services User role |
| https://learn.microsoft.com/en-us/azure/ai-services/content-safety/concepts/jailbreak-detection | 2026-11-24 | User prompt attacks and document attacks, do not send the system prompt, the API reports and the app decides |
| https://learn.microsoft.com/en-us/azure/ai-services/content-safety/quickstart-jailbreak | 2026-11-30 | `text:shieldPrompt` body (`userPrompt`, `documents`) and response (`attackDetected`) |
| https://learn.microsoft.com/en-us/azure/ai-services/content-safety/quickstart-multimodal | 2026-11-30 | The image-with-text API retires 2027-04-30; recommended replacement: image analysis, OCR, then text analysis |
| https://learn.microsoft.com/en-us/azure/ai-services/content-safety/concepts/custom-categories | 2026-11-24 | Custom categories retirement notices (not taught as available) |
| https://learn.microsoft.com/en-us/azure/ai-services/computer-vision/overview-image-analysis and .../migration-options | 2026-10-19 | Image Analysis 3.2 and 4.0 deprecated, shutdown 2028-09-25; alternatives |
| https://learn.microsoft.com/en-us/azure/ai-services/computer-vision/concept-object-detection-40 | 2026-10-19 | Object detection result with `boundingBox` in pixels |
| https://learn.microsoft.com/en-us/python/api/azure-ai-vision-imageanalysis/azure.ai.vision.imageanalysis.models.imageboundingbox | 2025-04-04 | `ImageBoundingBox`: "x: X-coordinate of the top left point of the area, in pixels" (and the same for `y`); source of the top-left rule in Q11 |
| https://learn.microsoft.com/en-us/azure/ai-services/authentication | 2026-11-24 | Bearer token header and the `https://cognitiveservices.azure.com/` resource for Foundry Tools |
| https://learn.microsoft.com/en-us/azure/foundry/guardrails/guardrails-overview | 2026-12-12 | Guardrails use Content Safety classifiers; intervention points (further reading) |

## Notes for the reviewer
- No official page describes one built-in detector for prompt injection inside images. The chapter teaches the
  pipeline that the documentation supports piece by piece: OCR, then Prompt Shields on the text in `documents`.
- The object detection page does not state on that page that `x`, `y` is the top-left corner; question
  AI103-11-Q11 gives it as a premise.
- The guardrails overview names blocking levels in a way that differs from older content filter pages. The
  chapter asks no question about blocking level names.
