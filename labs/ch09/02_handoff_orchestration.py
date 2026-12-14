# NOT YET RUN: written from the documentation on 2026-12-14; no Azure resource was used. Run and capture during production.
# Follows: https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/handoff (page date 2026-10-15)
# Resources: a Microsoft Foundry project and one chat model deployment. Sign in with `az login`.
# Packages: agent-framework-foundry, agent-framework-orchestrations and azure-identity.
# Cost class: low: cents (short model calls; one more per turn you type).
# Clean-up: nothing is created in Azure. Type an empty line to end the conversation.
"""Handoff: a triage agent passes the conversation to a quote, policy or refund specialist.

Handoff is interactive. When an agent answers without handing off, the workflow asks you for the next input.
"""
import asyncio
import os

from agent_framework.foundry import FoundryChatClient
from agent_framework.orchestrations import HandoffAgentUserRequest, HandoffBuilder
from azure.identity import DefaultAzureCredential

MAX_TURNS = 6  # a safeguard: end the conversation instead of bouncing between agents


def collect_requests(events) -> list:
    pending = []
    for event in events:
        if event.type == "request_info" and isinstance(event.data, HandoffAgentUserRequest):
            pending.append(event)
            print(f"\n[{event.executor_id} is waiting for you]")
            for message in event.data.agent_response.messages[-2:]:
                print(f"{message.author_name}: {message.text}")
    return pending


async def main() -> None:
    client = FoundryChatClient(
        project_endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"],
        model=os.environ["MODEL_DEPLOYMENT_NAME"],
        credential=DefaultAzureCredential(),
    )
    triage = client.as_agent(
        name="triage_agent",
        description="Routes a rental question to the right specialist.",
        instructions="You are front-desk triage for Trailhead Gear Rentals. Hand off to the right specialist.",
    )
    quote = client.as_agent(
        name="quote_agent",
        description="Answers price questions.",
        instructions="You answer rental price questions. If the question is not about price, hand back to triage.",
    )
    policy = client.as_agent(
        name="policy_agent",
        description="Explains the rental policy.",
        instructions="You explain deposits, late fees and cancellations. Hand off refunds to the refund agent.",
    )
    refund = client.as_agent(
        name="refund_agent",
        description="Handles refund requests.",
        instructions="You handle refund requests. Ask for the booking id if it is missing.",
    )

    workflow = (
        HandoffBuilder(name="trailhead_front_desk", participants=[triage, quote, policy, refund])
        .with_start_agent(triage)
        # Triage cannot route straight to refunds; only the policy agent can.
        .add_handoff(triage, [quote, policy])
        .add_handoff(policy, [refund, triage])
        .add_handoff(quote, [triage])
        .add_handoff(refund, [triage])
        .build()
    )

    events = [event async for event in workflow.run("I need to cancel booking B-1001.", stream=True)]
    pending = collect_requests(events)
    turns = 0
    while pending and turns < MAX_TURNS:
        user_input = input("You: ").strip()
        if not user_input:
            responses = {request.request_id: HandoffAgentUserRequest.terminate() for request in pending}
        else:
            responses = {request.request_id: HandoffAgentUserRequest.create_response(user_input) for request in pending}
        events = [event async for event in workflow.run(responses=responses, stream=True)]
        pending = collect_requests(events)
        turns += 1


if __name__ == "__main__":
    asyncio.run(main())
