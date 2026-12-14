# Chapter 3 sources (all fetched 2026-12-14; the date is each page's own `updated_at` value)

| Official page | Page date | What chapter 3 takes from it |
|---|---|---|
| https://learn.microsoft.com/en-us/azure/foundry/quickstarts/get-started-code | 2026-12-02 | `AIProjectClient`, `get_openai_client()`, `responses.create(model=<deployment name>, input=...)`, `response.output_text` |
| https://learn.microsoft.com/en-us/azure/foundry/how-to/develop/sdk-overview | 2026-10-19 | Which SDK and endpoint to use for which job (Foundry SDK, OpenAI SDK, Foundry Tools SDKs) |
| https://learn.microsoft.com/en-us/azure/foundry/foundry-models/concepts/endpoints | 2026-10-19 | The Responses API works with Azure OpenAI models and with Foundry Models sold by Azure that support it; `400 Model not supported` and the Chat Completions fallback |
| https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/responses | 2026-08-18 | Chaining with `previous_response_id`; streaming (`stream=True`, `response.output_text.delta`); image input (`input_text`, `input_image`, URL or Base64 data URI); `store`; deleting a stored response; blocked input (HTTP 400, code `content_filter`) |
| https://learn.microsoft.com/en-us/rest/api/microsoft-foundry/azureopenai/responses | 2026-07-09 | Request body fields: `instructions`, `input`, `max_output_tokens`, `temperature`, `top_p`, `previous_response_id`, `store`, `stream` |
| https://learn.microsoft.com/en-us/azure/foundry/openai/concepts/prompt-engineering | 2026-06-05 | Prompt components (instructions, primary content, examples, cue, supporting content); few-shot; recency bias; priming the output; grounding context; temperature range and the advice to change temperature or top_p, not both |
| https://learn.microsoft.com/en-us/azure/foundry/openai/concepts/advanced-prompt-engineering | 2026-06-05 | What a system message defines (role, boundaries, tone, output format); it influences the model and must be tested |
| https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/reasoning | 2026-12-03 | Parameters reasoning models do not support (the page names exceptions per model); `max_output_tokens` covers reasoning and visible tokens; `status: incomplete` with `incomplete_details.reason`; usage fields; developer messages |
| https://learn.microsoft.com/en-us/azure/foundry/concepts/foundry-models-overview | 2026-11-24 | Catalog categories (foundation, reasoning, small language, multimodal models) |

Not taught as facts and not asked about: prices, quota numbers, retention periods, model names, model versions, API versions and SDK version numbers.

The two response fixtures in `src/python/trailhead_ai/ch03_generation.py` use the documented field names. Their values (text and token counts) were written by the course author for the exercise. They are not output captured from a model.
