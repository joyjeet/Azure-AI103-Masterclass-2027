# NOT YET RUN: written from the documentation on 2026-12-14; no Azure resource was used. Run and capture during production.
# Follows: https://learn.microsoft.com/en-us/agent-framework/agents/tools/tool-approval (page date 2026-12-04)
# Resources: a Microsoft Foundry project and one chat model deployment. Sign in with `az login`.
# Packages: agent-framework-foundry and azure-identity.
# Cost class: low: cents (a few short model calls).
# Clean-up: nothing is created in Azure. The refund is simulated: it only appends to a list in memory.
"""Human in the loop: the refund tool does not run until you approve the exact call."""
import asyncio
import os
from typing import Annotated

import ch09_lab_paths  # noqa: F401  (makes trailhead_ai importable)

from agent_framework import Agent, Message, tool
from agent_framework.foundry import FoundryChatClient
from azure.identity import DefaultAzureCredential

from trailhead_ai import ch09_orchestration as rules


@tool(approval_mode="never_require")
def cancellation_refund(
    deposit_eur: Annotated[float, "Deposit that was paid, in euros"],
    hours_before_pickup: Annotated[float, "Hours between the cancellation and the pick-up"],
) -> str:
    """Calculate the deposit refund from the rental policy. Read-only."""
    return str(rules.cancellation_refund(deposit_eur, hours_before_pickup))


@tool(approval_mode="always_require")
def issue_refund(
    booking_id: Annotated[str, "Booking id, for example B-1001"],
    amount_eur: Annotated[float, "Amount to refund, in euros"],
) -> str:
    """Pay a refund to the customer. Moves money, so a person must approve every call."""
    return str(rules.issue_refund(booking_id, amount_eur))


async def main() -> None:
    agent = Agent(
        client=FoundryChatClient(
            project_endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"],
            model=os.environ["MODEL_DEPLOYMENT_NAME"],
            credential=DefaultAzureCredential(),
        ),
        name="refund_agent",
        instructions=(
            "You handle cancellations for Trailhead Gear Rentals. First calculate the refund with "
            "cancellation_refund. Then pay exactly that amount with issue_refund. Never invent an amount."
        ),
        tools=[cancellation_refund, issue_refund],
    )
    # The approval response must come back in the same session as the request.
    session = agent.create_session()
    result = await agent.run(
        "Cancel booking B-1001. The deposit was 44.98 euros and pick-up is in 200 hours.",
        session=session,
    )
    while result.user_input_requests:
        answers = []
        for request in result.user_input_requests:
            if request.function_call is None:
                continue
            print(f"\nApproval needed: {request.function_call.name}({request.function_call.arguments})")
            approved = input("Approve? (y/n): ").strip().lower() == "y"
            answers.append(Message(role="user", contents=[request.to_function_approval_response(approved)]))
        result = await agent.run(answers, session=session)
    print(f"\n{result.text}")
    print(f"Refund ledger: {rules.REFUND_LEDGER}")


if __name__ == "__main__":
    asyncio.run(main())
