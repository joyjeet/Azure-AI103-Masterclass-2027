# Chapter 8 sources

Official pages fetched on 2026-12-14 (date shown by the page as `ms.date`). Product facts in the chapter come from
these pages, not from memory.

| Page | Page date | What was taken from it |
|---|---|---|
| https://learn.microsoft.com/en-us/azure/foundry/agents/overview | 2026-12-08 | Agent Service components; agent types (prompt, voice-based prompt, hosted) |
| https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents | 2026-11-04 | Parts of a prompt agent definition; what instructions describe; versions; when to use a hosted agent instead |
| https://learn.microsoft.com/en-us/azure/foundry/agents/quickstarts/prompt-agent | 2026-12-03 | `AIProjectClient`, `PromptAgentDefinition`, `agents.create_version`, `get_openai_client(agent_name=...)`, `conversations.create`, `responses.create(conversation=...)` (lab 01) |
| https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/runtime-components | 2026-11-18 | Agent, conversation, response; `previous_response_id`; `store=False`; conversation items; retention by setup; agents identified by name and version |
| https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/function-calling | 2026-12-05 | The five-step pattern; `FunctionTool(name, parameters, description, strict)`; `function_call` and `function_call_output` with `call_id`; the 10-minute run expiry; the portal limit; security notes; troubleshooting table (lab 02, exercise) |
| https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/structured-outputs | 2026-08-24 | Strict mode: all fields required, `additionalProperties: false`, optional through a union with null, no parallel function calls |
| https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/tool-best-practice | 2026-12-10 | `tool_choice` values auto, required, none; tool instructions; treat tool output as untrusted; tool needs model and region support |
| https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search | 2026-12-05 | `vector_stores.create`, `files.upload_and_poll`, `FileSearchTool(vector_store_ids=...)`, `agent_reference` in `extra_body`, required roles, extra charges (lab 03) |
| https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/ai-search | 2026-12-11 | "Foundry IQ (Azure AI Search)" naming; `AzureAISearchTool`, `AzureAISearchToolResource`, `AISearchIndexResource`; required `project_connection_id` and `index_name`; optional `top_k` (default 5), `query_type` (default `vector_semantic_hybrid`), `filter`; `tool_choice="required"`; `url_citation` annotations (lab 05) |
| https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/foundry-iq-connect | 2026-12-11 | Knowledge base through MCP; `MCPTool(server_label, server_url, require_approval, allowed_tools, project_connection_id)`; `knowledge_base_retrieve`; RemoteTool project connection; instruction template (lab 05) |
| https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/model-context-protocol | 2026-12-10 | `allowed_tools` (an empty list allows all tools); `require_approval` values and default; untrusted tool descriptions |
| https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/openapi | 2026-12-10 | OpenAPI 3.0 and 3.1; `operationId` per operation; anonymous, API key and project managed identity through a project connection; change announced for 2027-01-08 |
| https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview | 2026-12-08 | Toolbox: one MCP-compatible endpoint, central authentication, versioning |
| https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/what-is-memory | 2026-06-02 (updated 2026-11-30) | Short-term versus long-term memory; extraction, consolidation, retrieval; memory types; when to use memory, a knowledge base or file search; security risks; preview status |
| https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/memory-usage | 2026-10-06 | `scope`; `MemoryStoreDefaultDefinition`, `MemoryStoreDefaultOptions`, `beta.memory_stores.create`/`delete`, `MemorySearchPreviewTool(memory_store_name, scope, update_delay)` (lab 04) |
| https://learn.microsoft.com/en-us/training/modules/build-agent-with-custom-tools/ | 2026-10-16 | Official AI-103 learning path module: custom tool options (function calling, Azure Functions, OpenAPI, Logic Apps) |
| https://learn.microsoft.com/en-us/training/modules/introduction-foundry-iq/ | 2026-05-29 | Official module: knowledge bases shared by several agents; retrieval instructions |
| https://learn.microsoft.com/en-us/training/modules/develop-ai-agent-with-semantic-kernel/ | 2026-07-14 | Official module: Microsoft Agent Framework single agents, sessions, function tools, tool approval (taught in chapter 9) |
| https://learn.microsoft.com/en-us/training/paths/develop-ai-agents-on-azure/ | 2026-12-09 | The module list of the official "Develop AI agents on Azure" learning path |

## Differences between the Learn modules and the current documentation (noted, not asked about)
- The Learn module "Develop AI agents with Microsoft Foundry and Visual Studio Code" lists an "Azure AI Search" tool;
  the documentation writes "Foundry IQ (Azure AI Search)". The Python class name is `AzureAISearchTool` in both.
- The Learn module on custom tools says OpenAPI 3.0; the documentation says 3.0 and 3.1.
- The Learn module on Foundry IQ passes `extra_body={"agent": {...}}`; the documentation samples pass
  `extra_body={"agent_reference": {...}}` or bind the client with `get_openai_client(agent_name=...)`. The labs use
  the documentation form.
- The Learn module sample calls `create_version(name=...)`; the quickstart calls `create_version(agent_name=...)`.
  The labs use the quickstart form.
