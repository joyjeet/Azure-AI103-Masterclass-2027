# Chapter 9 labs: sources

Every lab script in this folder was written from the pages below on 2026-12-14. None was run: no Azure resource
was created for the draft of this course. Page dates are the `ms.date` values shown when the pages were read.

| Script | Official page it follows | Page date |
|---|---|---|
| `01_sequential_and_concurrent.py` | https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/sequential | 2026-10-23 |
| `01_sequential_and_concurrent.py` | https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/concurrent | 2026-10-22 |
| `02_handoff_orchestration.py` | https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/handoff | 2026-10-15 |
| `03_tool_approval.py` | https://learn.microsoft.com/en-us/agent-framework/agents/tools/tool-approval | 2026-12-04 |
| `04_trace_workflow.py` | https://learn.microsoft.com/en-us/agent-framework/agents/observability | 2026-12-11 |
| `04_trace_workflow.py` | https://learn.microsoft.com/en-us/agent-framework/workflows/observability | 2026-11-10 |
| `05_scheduled_trace_evaluation.py` | https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/continuous-scheduled-evaluation | read 2026-12-14 |
| `06_model_router_agent.py` | https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/model-router-agents | read 2026-12-14 |

Install command for the Agent Framework labs, from
https://learn.microsoft.com/en-us/agent-framework/get-started/your-first-agent (page date 2026-10-23):
`pip install agent-framework-foundry agent-framework-orchestrations azure-identity` (the get-started page lists the
first and third package; PyPI names agent-framework-orchestrations as the provider of `agent_framework.orchestrations`,
checked 2026-12-14; https://pypi.org/project/agent-framework-orchestrations/).

## Differences from the pages, on purpose
- The pages read the deployment name from `FOUNDRY_MODEL` (Agent Framework) or `AZURE_AI_MODEL_DEPLOYMENT_NAME`
  (Foundry). The labs use `MODEL_DEPLOYMENT_NAME` and `FOUNDRY_PROJECT_ENDPOINT` from the course `.env.example`.
- The Agent Framework Python samples sign in with `AzureCliCredential`. The labs use `DefaultAzureCredential`,
  the keyless default of this course. Both need `az login` on a developer machine.
- Lab 06 needs one more variable, `MODEL_ROUTER_DEPLOYMENT`, the name used on the model router page.
- Lab 05 reads an optional `AGENT_NAME` (default: the chapter 8 agent name).

## To confirm when the labs are recorded
- `FoundryChatClient(..., credential=DefaultAzureCredential())`: the pages show `AzureCliCredential`.
- Lab 05 clean-up: `evaluation_rules.delete(id=...)` as in the SDK sample sample_trace_evaluation_rule.py
  (https://github.com/Azure/azure-sdk-for-python/blob/main/sdk/ai/azure-ai-projects/samples/evaluations/sample_trace_evaluation_rule.py);
  the Learn page shows no delete call. The portal toggle is the alternative.

## Background pages used for the chapter text
- Official AI-103 learning path "Develop AI agents on Azure": https://learn.microsoft.com/en-us/training/paths/develop-ai-agents-on-azure/
- Module "Orchestrate a multi-agent solution using the Microsoft Agent Framework": https://learn.microsoft.com/en-us/training/modules/orchestrate-semantic-kernel-multi-agent-solution/
- Module "Build agent-driven workflows using Microsoft Foundry": https://learn.microsoft.com/en-us/training/modules/build-agent-workflows-microsoft-foundry/
- Foundry workflows, retirement notice and migration guide: https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow (page date 2026-07-31)
- Agent Framework workflow concepts and edges: https://learn.microsoft.com/en-us/agent-framework/concepts/workflows/ and https://learn.microsoft.com/en-us/agent-framework/concepts/workflows/edges
- Choosing between agents and workflows: https://learn.microsoft.com/en-us/agent-framework/journey/workflows
- Group chat and Magentic: https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/group-chat and https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/magentic
- Guardrail intervention points: https://learn.microsoft.com/en-us/azure/foundry/guardrails/intervention-points
- Agent tracing concepts and setup: https://learn.microsoft.com/en-us/azure/foundry/observability/concepts/trace-agent-concept and https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/trace-agent-setup
- Agent Monitoring Dashboard: https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/how-to-monitor-agents-dashboard
- Agent evaluators: https://learn.microsoft.com/en-us/azure/foundry/concepts/evaluation-evaluators/agent-evaluators
- Evaluation cluster analysis (preview): https://learn.microsoft.com/en-us/azure/foundry/observability/how-to/cluster-analysis
- Model router: https://learn.microsoft.com/en-us/azure/foundry/openai/concepts/model-router
- A2A tool: https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent
