# NOT YET RUN: written from the documentation on 2026-12-14; no Azure resource was used. Run and capture during production.
# Follows: https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/sequential (page date 2026-10-23)
#          https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/concurrent (page date 2026-10-22)
# Resources: a Microsoft Foundry project and one chat model deployment. Sign in with `az login`.
# Packages: agent-framework-foundry, agent-framework-orchestrations and azure-identity
#           (agent_framework.orchestrations is provided by agent-framework-orchestrations).
# Cost class: low: cents (a handful of short model calls).
# Clean-up: nothing is created in Azure; the agents exist only in this process.
"""Two orchestration patterns over the same Trailhead agents.

sequential: intake -> policy -> reply. Each agent builds on the one before it.
concurrent: gear, safety and policy advisers answer the same request in parallel.

    python labs/ch09/01_sequential_and_concurrent.py sequential
    python labs/ch09/01_sequential_and_concurrent.py concurrent
"""
import asyncio
import os
import sys

from agent_framework import AgentResponse
from agent_framework.foundry import FoundryChatClient
from agent_framework.orchestrations import ConcurrentBuilder, SequentialBuilder
from azure.identity import DefaultAzureCredential

REQUEST = "Booking B-1001: I must cancel my kayak rental. Pick-up is in 9 days and I paid a 44.98 euro deposit."


def make_client() -> FoundryChatClient:
    return FoundryChatClient(
        project_endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"],
        model=os.environ["MODEL_DEPLOYMENT_NAME"],
        credential=DefaultAzureCredential(),
    )


def print_final(events) -> None:
    outputs = events.get_outputs()
    if not outputs:
        print("The workflow produced no output.")
        return
    final: AgentResponse = outputs[0]
    for message in final.messages:
        print(f"[{message.author_name or 'assistant'}]\n{message.text}\n")


async def sequential(client: FoundryChatClient) -> None:
    intake = client.as_agent(
        name="intake",
        instructions="Extract the booking id, the deposit and the time before pick-up. Answer as three short lines.",
    )
    policy = client.as_agent(
        name="policy",
        instructions=(
            "Apply this rule to the facts you are given. More than 7 days before pick-up: full deposit refund. "
            "Between 7 days and 48 hours: half. Less than 48 hours: none. State the refund amount and the rule."
        ),
    )
    reply = client.as_agent(
        name="reply",
        instructions="Write a three-sentence reply to the customer from the facts and the decision. Add nothing new.",
    )
    # Order matters: agents run strictly in the order of the participants list.
    workflow = SequentialBuilder(participants=[intake, policy, reply]).build()
    print_final(await workflow.run(REQUEST))


async def concurrent(client: FoundryChatClient) -> None:
    gear = client.as_agent(name="gear", instructions="Suggest gear for the trip in two bullet points.")
    safety = client.as_agent(name="safety", instructions="Give two safety reminders for the trip.")
    policy = client.as_agent(name="policy", instructions="Name two rental policy points the customer should know.")
    # The default aggregator returns one AgentResponse with one assistant message per participant.
    workflow = ConcurrentBuilder(participants=[gear, safety, policy]).build()
    print_final(await workflow.run("Two people, three days of kayaking in early spring."))


async def main() -> None:
    pattern = sys.argv[1] if len(sys.argv) > 1 else "sequential"
    client = make_client()
    if pattern == "sequential":
        await sequential(client)
    elif pattern == "concurrent":
        await concurrent(client)
    else:
        raise SystemExit("Use: sequential | concurrent")


if __name__ == "__main__":
    asyncio.run(main())
