# NOT YET RUN: written from the documentation on 2026-12-14; no Azure resource was used. Run and capture during production.
# Follows: https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/memory-usage (page date 2026-10-06)
# Memory in Foundry Agent Service is a PREVIEW feature: names and behaviour can change. Check the page before recording.
# Resources: a Microsoft Foundry project in a region that supports memory, one chat model deployment and one
#            embedding model deployment. The project's managed identity needs the Foundry User role on the resource.
# Cost class: low: cents (chat and embedding tokens used by memory extraction).
# Clean-up: the script deletes both conversations, the agent version and the memory store.
"""Long-term memory: a preference stated in one conversation is recalled in a new conversation."""
import os

import ch08_lab_paths  # noqa: F401  (makes trailhead_ai importable)
import time

from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import (
    MemorySearchPreviewTool,
    MemoryStoreDefaultDefinition,
    MemoryStoreDefaultOptions,
    PromptAgentDefinition,
)
from azure.identity import DefaultAzureCredential

from trailhead_ai.ch08_agent_tools import AGENT_INSTRUCTIONS

MEMORY_STORE_NAME = "trailhead_customer_memory"
SCOPE = "customer_demo_001"  # one isolated collection of memories per scope; use a stable id per customer

project_client = AIProjectClient(
    endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"],
    credential=DefaultAzureCredential(),
)

memory_store = project_client.beta.memory_stores.create(
    name=MEMORY_STORE_NAME,
    definition=MemoryStoreDefaultDefinition(
        chat_model=os.environ["MODEL_DEPLOYMENT_NAME"],
        embedding_model=os.environ["EMBEDDING_DEPLOYMENT_NAME"],
        options=MemoryStoreDefaultOptions(
            chat_summary_enabled=True,
            user_profile_enabled=True,
            user_profile_details="Gear preferences and group size. Avoid sensitive data such as payment details.",
        ),
    ),
    description="Preferences of Trailhead customers (fictional).",
)

tool = MemorySearchPreviewTool(
    memory_store_name=memory_store.name,
    scope=SCOPE,
    update_delay=1,  # seconds of inactivity before memories are written; the documented default is 300
)
agent = project_client.agents.create_version(
    agent_name="trailhead-assistant-with-memory",
    definition=PromptAgentDefinition(
        model=os.environ["MODEL_DEPLOYMENT_NAME"],
        instructions=AGENT_INSTRUCTIONS,
        tools=[tool],
    ),
)

openai_client = project_client.get_openai_client()
agent_reference = {"agent_reference": {"name": agent.name, "type": "agent_reference"}}

first = openai_client.conversations.create()
response = openai_client.responses.create(
    conversation=first.id,
    input="I always camp with my dog, so I need a tent with spare floor space.",
    extra_body=agent_reference,
)
print(response.output_text)

print("Waiting for the memory update...")
time.sleep(65)

# A NEW conversation: the earlier messages are not in its history. Only memory can supply the preference.
second = openai_client.conversations.create()
response = openai_client.responses.create(
    conversation=second.id,
    input="Which tent should I book for next weekend?",
    extra_body=agent_reference,
)
print(response.output_text)

# Clean up.
openai_client.conversations.delete(conversation_id=first.id)
openai_client.conversations.delete(conversation_id=second.id)
project_client.agents.delete_version(agent_name=agent.name, agent_version=agent.version)
project_client.beta.memory_stores.delete(MEMORY_STORE_NAME)
