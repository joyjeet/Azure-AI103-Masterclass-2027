# NOT YET RUN: written from the documentation on 2026-12-14; no Azure resource was used. Run and capture during production.
# Follows: https://learn.microsoft.com/en-us/agent-framework/agents/observability (page date 2026-12-11)
#          https://learn.microsoft.com/en-us/agent-framework/workflows/observability (page date 2026-11-10)
# Resources: a Microsoft Foundry project and one chat model deployment. Sign in with `az login`.
#            No Application Insights resource is needed: spans go to the console.
# Packages: agent-framework-foundry, agent-framework-orchestrations and azure-identity.
# Cost class: low: cents (two short model calls).
# Clean-up: nothing is created in Azure.
"""Print the OpenTelemetry spans of a two-agent sequential workflow to the console.

Look for the workflow span, one executor span per agent, and the model calls inside them.
Sensitive data (prompts, tool arguments, results) stays out of the spans unless you turn it on,
so leave ENABLE_SENSITIVE_DATA unset for this lab.
"""
import asyncio
import os

from agent_framework.foundry import FoundryChatClient
from agent_framework.observability import configure_otel_providers
from agent_framework.orchestrations import SequentialBuilder
from azure.identity import DefaultAzureCredential

# ENABLE_CONSOLE_EXPORTERS=true turns on console output for telemetry (default false).
os.environ.setdefault("ENABLE_CONSOLE_EXPORTERS", "true")
configure_otel_providers()


async def main() -> None:
    client = FoundryChatClient(
        project_endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"],
        model=os.environ["MODEL_DEPLOYMENT_NAME"],
        credential=DefaultAzureCredential(),
    )
    policy = client.as_agent(name="policy", instructions="State the cancellation rule that applies, in one sentence.")
    reply = client.as_agent(name="reply", instructions="Turn the rule into a friendly one-sentence reply.")
    workflow = SequentialBuilder(participants=[policy, reply]).build()
    events = await workflow.run("I cancel 9 days before pick-up. What happens to my deposit?")
    for output in events.get_outputs():
        for message in output.messages:
            print(f"[{message.author_name or 'assistant'}] {message.text}")


if __name__ == "__main__":
    asyncio.run(main())
