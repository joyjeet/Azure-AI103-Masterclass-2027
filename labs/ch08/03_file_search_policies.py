# NOT YET RUN: written from the documentation on 2026-12-14; no Azure resource was used. Run and capture during production.
# Follows: https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/file-search (page date 2026-12-05)
# Resources: a Microsoft Foundry project (basic or standard agent setup) and one chat model deployment.
#            Roles: Foundry User on the project; Storage Blob Data Contributor on the project's storage account.
# Cost class: low: cents (file search has charges beyond model tokens; four small Markdown files).
# Clean-up: the script deletes the agent version and the vector store it created.
"""Ground the rental assistant in the policy documents with the file search tool."""
import os

import ch08_lab_paths  # noqa: F401  (makes trailhead_ai importable)

from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import FileSearchTool, PromptAgentDefinition
from azure.identity import DefaultAzureCredential

from trailhead_ai.ch08_agent_tools import AGENT_INSTRUCTIONS
from trailhead_ai.paths import DOCS

project = AIProjectClient(
    endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"],
    credential=DefaultAzureCredential(),
)
openai = project.get_openai_client()

# Upload the four policy files to a vector store and wait until each one is ingested.
vector_store = openai.vector_stores.create(name="TrailheadPolicies")
for path in sorted(DOCS.glob("*.md")):
    with path.open("rb") as file_handle:
        openai.vector_stores.files.upload_and_poll(vector_store_id=vector_store.id, file=file_handle)
    print(f"Ingested {path.name}")

agent = project.agents.create_version(
    agent_name="trailhead-policy-assistant",
    definition=PromptAgentDefinition(
        model=os.environ["MODEL_DEPLOYMENT_NAME"],
        instructions=AGENT_INSTRUCTIONS + " Use file search before you answer a policy question.",
        tools=[FileSearchTool(vector_store_ids=[vector_store.id])],
    ),
    description="Answers Trailhead policy questions from the uploaded documents.",
)

conversation = openai.conversations.create()
response = openai.responses.create(
    conversation=conversation.id,
    input="What is the fee for returning a tent wet?",
    extra_body={"agent_reference": {"name": agent.name, "type": "agent_reference"}},
)
for item in response.output:
    if item.type == "file_search_call":
        print(f"[Tool] File search: status={item.status}")
print(response.output_text)

# Clean up.
project.agents.delete_version(agent_name=agent.name, agent_version=agent.version)
openai.vector_stores.delete(vector_store.id)
