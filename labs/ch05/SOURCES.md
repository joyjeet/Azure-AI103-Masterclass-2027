# Chapter 5 sources (official pages, fetched 2026-12-13; canonical URLs after redirects)

| URL | Page date (ms.date) | What this chapter takes from it |
|---|---|---|
| https://learn.microsoft.com/en-us/azure/foundry/guardrails/guardrails-overview | 2026-12-11 | Guardrail = named collection of controls (risk, intervention point, action); four intervention points; risk and action applicability for models and agents; blocking levels Off, Low, Medium, High; agent guardrail overrides the model guardrail for prompt agents; default guardrail; groundedness detection (preview) retirement notice |
| https://learn.microsoft.com/en-us/azure/foundry/guardrails/intervention-points | 2026-03-02 | Examples per intervention point; indirect attack at tool response; tools that support moderation |
| https://learn.microsoft.com/en-us/azure/foundry/guardrails/how-to-create-guardrails | 2026-10-15 | Portal path Build > Guardrails > Create Guardrail; assign to models and agents; Try in Playground; REST name RAI policy, `raiPolicyName`, `rai_config.rai_policy_name`; annotation fields |
| https://learn.microsoft.com/en-us/azure/foundry/openai/concepts/content-filter-prompt-shields | 2026-09-08 | User prompt attacks and document attacks; defaults; do not send the system prompt to Prompt Shields; what Prompt Shields do not decide |
| https://learn.microsoft.com/en-us/azure/foundry-classic/foundry-models/concepts/content-filter | 2026-08-04 (classic documentation set) | Response shapes: HTTP 400 with code `content_filter`; `finish_reason` `content_filter`; `content_filter_results` error when filters did not run |
| https://learn.microsoft.com/en-us/azure/ai-services/content-safety/quickstart-text | 2025-11-21 | `ContentSafetyClient.analyze_text`, `AnalyzeTextOptions`, `categories_analysis`, severity per category; role needed |
| https://github.com/Azure/azure-sdk-for-python/tree/main/sdk/contentsafety/azure-ai-contentsafety | README on main, read 2026-12-13 | `ContentSafetyClient(endpoint, DefaultAzureCredential())` |
| https://learn.microsoft.com/en-us/azure/foundry/concepts/evaluation-evaluators/risk-safety-evaluators | 2026-09-25 | Evaluator names (`builtin.violence` and others); no model deployment needed; 0-7 scale, default threshold 3, pass when score is at or below the threshold; `reason` field; defect rate; agent-only preview evaluators |
| https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation | 2026-10-30 | Client setup and the three steps of a cloud evaluation |
| https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation-datasets | 2026-08-26 | Inline `file_content` data, `evals.create`, `evals.runs.create`, `data_mapping` |
| https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cloud-evaluation-results | 2026-10-30 | Polling loop, `output_items`, result schema (label, score, threshold, reason) |
| https://learn.microsoft.com/en-us/azure/foundry/concepts/ai-red-teaming-agent | 2026-08-19 | Automated adversarial scans, attack success rate, when to run |
| https://learn.microsoft.com/en-us/azure/foundry/observability/concepts/trace-agent-concept | 2026-08-28 | Traces, spans, attributes; what tracing captures; stored in Application Insights |
| https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/trace-agent-setup | 2026-07-31 | Connect Application Insights; server-side tracing without code changes; Log Analytics Reader; security and privacy of trace data; conversation, response and trace ids |
| https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/model-context-protocol | 2026-12-10 | `require_approval` values and default; `allowed_tools` (empty list allows all); `mcp_approval_request` and `mcp_approval_response` in the same conversation; best practices; Python sample |
| https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/function-calling | 2026-12-05 | The app executes function calls; ask for user confirmation before actions that change data |
| https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow | 2026-07-31 | Human in the loop node (preview) for approvals and questions |
| https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/agent-identity | 2026-12-09 | Agent identity in Microsoft Entra ID; starts without permissions; grant least privilege on the target service |
| https://learn.microsoft.com/en-us/azure/foundry/control-plane/overview | 2026-11-10 | Foundry governance (earlier name Foundry Control Plane): identity, access policies, cost, guardrails; visibility is not enforcement |
| https://learn.microsoft.com/en-us/azure/foundry-classic/openai/concepts/content-credentials | 2026-01-30 (classic documentation set) | Content Credentials (C2PA manifest) on generated images as provenance metadata |
| https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/ai-103 | skills as of 2026-04-16 | Objective wording for D1.13 to D1.16 |

## Differences found between sources
- The outline says "safety filters". The new portal calls them guardrails and controls; the REST API calls a
  guardrail an RAI policy. The classic pages still say content filters.
- The outline says "oversight modes". No current page uses that term. The chapter maps it to the documented
  approval settings (`require_approval`), human-in-the-loop workflow steps and client-side function execution.
- Tool call and tool response intervention points, guardrails for agents and workflows are in preview.
- Groundedness detection (preview) in guardrails has a published retirement date (2027-04-30); the chapter does
  not teach it as a filter to rely on.
- The Responses API article documents `BadRequestError` with `error.code == "content_filter"` for a blocked
  prompt. No page was found that documents an exception class for Chat Completions, so this lab reads the HTTP
  status and error code over REST.
