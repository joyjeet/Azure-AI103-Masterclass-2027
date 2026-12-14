# NOT YET RUN: written from the documentation on 2026-12-14; no Azure resource was used. Run and capture during production.
# Follows: https://learn.microsoft.com/en-us/azure/foundry/agents/quickstarts/prompt-agent (page date 2026-12-03)
#          https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/runtime-components
# Resources: a Microsoft Foundry project and one chat model deployment. Sign in with `az login`.
# Cost class: low: cents (a few short model calls).
# Clean-up: the script deletes the conversation and the agent version it created.
"""Create the Trailhead rental assistant as a prompt agent and hold a two-turn conversation."""
import os

import ch08_lab_paths  # noqa: F401  (makes trailhead_ai importable)

from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import PromptAgentDefinition
from azure.identity import DefaultAzureCredential

from trailhead_ai.ch08_agent_tools import AGENT_INSTRUCTIONS

AGENT_NAME = "trailhead-rental-assistant"

project = AIProjectClient(
    endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"],
    credential=DefaultAzureCredential(),
)

# An agent is a named, versioned definition: model + instructions (+ tools). Saving creates a new version.
agent = project.agents.create_version(
    agent_name=AGENT_NAME,
    definition=PromptAgentDefinition(
        model=os.environ["MODEL_DEPLOYMENT_NAME"],
        instructions=AGENT_INSTRUCTIONS,
    ),
)
print(f"Agent created (name: {agent.name}, version: {agent.version})")

# An OpenAI client that is bound to this agent.
openai = project.get_openai_client(agent_name=agent.name)

# A conversation keeps the history on the service side, so the second turn can say "it".
conversation = openai.conversations.create()
response = openai.responses.create(
    conversation=conversation.id,
    input="Which tent fits two people and a dog?",
)
print(response.output_text)

response = openai.responses.create(
    conversation=conversation.id,
    input="Can I pick it up the evening before my trip?",
)
print(response.output_text)

# Clean up.
openai.conversations.delete(conversation_id=conversation.id)
project.agents.delete_version(agent_name=agent.name, agent_version=agent.version)
print("Conversation and agent version deleted")
