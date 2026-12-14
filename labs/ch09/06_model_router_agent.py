# NOT YET RUN: written from the documentation on 2026-12-14; no Azure resource was used. Run and capture during production.
# Follows: https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/model-router-agents
# Resources: a Microsoft Foundry project in a region that supports model router, and a model router deployment.
#            Sign in with `az login`. Set MODEL_ROUTER_DEPLOYMENT to the deployment name.
# Cost class: low: cents (two short calls; model router adds a routing fee to the selected model's usage).
# Clean-up: the script deletes the agent version it created. Delete the model router deployment in the portal
#           when you no longer need it.
"""One model name, several models: print which model served each call of a prompt agent."""
import os

from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import PromptAgentDefinition
from azure.identity import DefaultAzureCredential

AGENT_NAME = "trailhead-router-demo"
PROMPTS = [
    "Say hello in five words.",
    "A customer cancels 60 hours before pick-up after paying a 44.98 euro deposit. The policy refunds half of "
    "the deposit between 7 days and 48 hours before pick-up. Explain the refund step by step.",
]

with AIProjectClient(
    endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"],
    credential=DefaultAzureCredential(),
) as project:
    agent = project.agents.create_version(
        agent_name=AGENT_NAME,
        definition=PromptAgentDefinition(
            model=os.environ["MODEL_ROUTER_DEPLOYMENT"],
            instructions="You are the rental assistant of Trailhead Gear Rentals. Be brief.",
        ),
    )
    openai_client = project.get_openai_client()
    agent_reference = {"agent_reference": {"name": agent.name, "type": "agent_reference"}}
    try:
        for prompt in PROMPTS:
            response = openai_client.responses.create(input=prompt, extra_body=agent_reference)
            # response.model names the model that served this call. Log it in your own application.
            print(f"Model: {response.model}\n{response.output_text}\n")
    finally:
        project.agents.delete_version(agent_name=agent.name, agent_version=agent.version)
        print("Agent version deleted.")
